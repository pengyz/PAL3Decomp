#!/usr/bin/env python3
"""S4 byte-match baseline for PAL3.exe (G0 layer-4 measurement).

For each S2-passing .cpp (per data/status/probe_census.json):
  1. compile it to .obj with the canonical probe flags
  2. extract function bodies from the COFF symbol table
     (reuses tools/gbengine_compare.parse_coff_obj)
  3. match obj symbols to annotated functions:
       - class methods: forward-mangled via pipeline/ida/vc6_mangler
       - free functions: COFF underscore rules ('_name' cdecl, '_name@N' stdcall)
  4. compare compiled bytes against original PAL3.exe .text at the annotated
     address (decomp JSON size_bytes is authoritative; relocation bytes are
     don't-care per gbengine_compare.compare_bytes)

Honesty rules: unmatched symbols and mangling failures are counted, never
silently dropped. 'match_L1' requires equal length AND zero differing bytes
outside relocations.

Usage:  python3 pipeline/compare_pal3.py [--census PATH] [--limit N]
Output: data/status/s4_baseline.json + data/status/pal3_registry.jsonl
"""

import os
import argparse
import hashlib
import json
import os
import re

import struct
import sys
from pathlib import Path

REPO = Path(__file__).parent.parent
sys.path.insert(0, str(REPO))   # 独立脚本形（cli.py 子进程）也可导 pipeline 包 [D7 二犯修]
from pipeline.ida.vc6_mangler import strip_stamp   # [D7] 单源
sys.path.insert(0, str(REPO / 'tools'))
sys.path.insert(0, str(REPO / 'pipeline'))

import gbengine_compare as gc   # noqa: E402  (parse_coff_obj, compare_bytes)
import probe_compile as pc      # noqa: E402  (run_cl, INCLUDE_DIRS, wpath, OBJ_DIR)
from pipeline.gen import annotation_view as _av   # noqa: E402  (compiler_init_entries)

EXE = REPO / 'original' / 'PAL3.exe'
DECOMP = REPO / 'asm' / 'pal3' / 'decomp'
CENSUS = REPO / 'data' / 'status' / 'probe_census.json'
OUT_JSON = REPO / 'data' / 'status' / 's4_baseline.json'

# ---------------------------------------------------------------------------
# S2：射程 match 输出隔离（数据安全护栏，2026-10-10）
# ---------------------------------------------------------------------------
# 对抗复核裁决：射程 match 必须写 s4_scoped_<target>.json，
# **严禁写 data/status/s4_baseline.json** —— 否则 stats.match_L1 从 86 骤降
# => 棘轮误判「大幅回退」=> L1 记录永久损坏。
# S2 修复（与 codegen.py 同一 bug 第 4 次）：原为模块全局 None，
# 但**无处从 os.environ 赋值** => 射程 match 永远拿不到值 => 空跑。
SCOPED_OUTPUT = os.environ.get('MATCH_SCOPED') or None   # None=全量；str=射程目标名


def scoped_output_path(target=None):
    """射程 match 的输出文件 —— 与 s4_baseline.json 隔离。

    P0-2 修复：原用不存在的 BASELINE_FILE 常量 + CWD 相对路径，
    会把产物写到错误位置。改用 OUT_JSON.parent（绝对、稳定）。
    """
    name = target or SCOPED_OUTPUT or 'unknown'
    return str(OUT_JSON.parent / ('s4_scoped_%s.json' % name))


def is_scoped_run():
    """当前是否射程模式 —— 射程模式严禁触碰 s4_baseline.json。"""
    return SCOPED_OUTPUT is not None

OUT_REG = REPO / 'data' / 'status' / 'pal3_registry.jsonl'


def exe_text_image():
    """Return (image_base, text_bytes, text_rva, text_raw_size).

    ⚠️ `text_bytes` **只含 `.text`**（`raw_ptr .. raw_ptr + raw_size`）。

    R8（2026-09-15 第 6 任复核者 kiro 发现、captain 量化并修）：
    本函数原先返回 `data[raw_ptr : raw_ptr + 0x10000000]` —— Python 切片**超尾静默截断**
    ⇒ 实际得到 `data[raw_ptr:]` = **到文件末尾**（实测 0x211000 字节），
    而 `.text` 只有 `raw_size = 0x169000`。该窗口跨越 `.text + .rdata + .data + .rsrc`。
    后果：下游 `oob` 判据用 `len(text)` 作界 ⇒ **近恒真**（`.rdata` 里的地址也判"在界内"），
    为本会话第 6 例恒真/近恒真门禁。
    `raw_size` 一并返回，供调用方做**正确的 `.text` 边界判定**。
    """
    data = EXE.read_bytes()
    pe = struct.unpack_from('<I', data, 0x3C)[0]
    num_sec = struct.unpack_from('<H', data, pe + 6)[0]
    opt_size = struct.unpack_from('<H', data, pe + 20)[0]
    image_base = struct.unpack_from('<I', data, pe + 24 + 28)[0]
    sec0 = pe + 24 + opt_size
    for i in range(num_sec):
        off = sec0 + i * 40
        name = data[off:off + 8].rstrip(b'\x00').decode('ascii', 'replace')
        _vsz, virt_addr, raw_size, raw_ptr = struct.unpack_from('<IIII', data, off + 8)
        if name == '.text':
            return image_base, data[raw_ptr:raw_ptr + raw_size], virt_addr, raw_size
    raise RuntimeError('.text section not found in %s' % EXE)


def load_decomp_index():
    idx = {}
    for f in DECOMP.glob('*.json'):
        try:
            d = json.loads(f.read_text())
        except (json.JSONDecodeError, OSError):
            continue
        name, addr, size = d.get('name'), d.get('address'), d.get('size_bytes')
        if not (name and addr and size):
            continue
        try:
            va = int(addr, 16) if isinstance(addr, str) else int(addr)
        except (TypeError, ValueError):
            continue
        idx[name] = {'name': name, 'va': va, 'size': int(size),
                     'signature': d.get('signature', '')}
    return idx


def _split_mangled_name(name):
    """从 **本身已是 mangled 名** 的 decomp name 里提取 (cls, method)。

    0b-③ 补（2026-09-15）：实测量得 5 个 decomp 条目的 `name` 以 `?` 开头
    （本身就是 mangled 名，形如
    `?PushOpen@AStarPathFinder@@QAEHPAUAStarPathFinder::NODE@@@Z` 或含 `[thunk]`）。
    原 `build_mangled_map` 假设所有 name 都是 `Cls::meth(...)` 形态，对它做
    `base.rsplit('::', 1)` ⇒ cls 变成 `?PushOpen@AStarPathFinder@@QAEHPAUAStarPathFinder`、
    method 变成 `NODE@@@Z`，产出**垃圾名**（永远匹配不上）。

    正确做法：从 mangled 名解析出 `?<method>@<class>@@`。
    返回 `(cls, method)`，无法解析时返回 `(None, None)`。
    """
    m = re.match(r'^\?+[0-9A-Za-z_]*?(\w+)@(\w+)@@', name)
    if m:
        return m.group(2), m.group(1)
    # ctor/dtor: ??0Cls@@ / ??1Cls@@
    m = re.match(r'^\?\?[01](\w+)@@', name)
    if m:
        return m.group(1), m.group(1)
    # 【2026-09-15 修】Hex-Rays 的**反引号特名**：`Cls::`scalar deleting destructor'(uint)`
    # 原实现只认 `?...`（mangled）与 `Cls::meth(...)` 形态，对这一类返回 (None, None)
    # ⇒ 该条目在 build_mangled_map 里被**跳过** ⇒ `??_G<Cls>@@UAEPAXI@Z` **进不了 mangled_map**
    # ⇒ `match` 匹配不到该符号 ⇒ **该类的 L1（字节全同函数）丢失**（实测 UIStatic / JusticeBookUI）。
    # 归一化为 mangler 认识的 `_scalar_dtor` / `_vector_dtor`（与 collect.py / emit_headers.py 同法）。
    if '::' in name:
        _cls, _, _rest = name.rpartition('::')
        _meth = _rest.split('(')[0]
        _norm = re.sub(r'`?\s*scalar deleting destructor\s*\'?', '_scalar_dtor', _meth)
        _norm = re.sub(r'`?\s*vector deleting destructor\s*\'?', '_vector_dtor', _norm).strip()
        if _cls and _norm and _norm != _meth:
            return _cls, _norm
    return None, None


def _load_annotation_dtors():
    """从 `data/annotations/structs/*.json` 收集析构函数名，返回 [(cls, method_name)]。

    0b-⑤（2026-09-15）。析构函数的**名字供给在注解层**——`decomp` 对多数类没有 `~Cls`
    条目，但注解 methods 里有 70 条 `~Cls` 形态（覆盖 65 个类）。

    **后缀归一化**：注解里存在带后缀的命名，实测两类：
      - `~UIFrameWnd_Full`（`UIFrameWnd`）——这种会让 mangler 的
        `method_name == '~' + last_seg` 判据不成立，退化成普通方法名 `?~UIFrameWnd_Full@...`
      - `~CUtil_31f0`（`CUtil`）——同类的**另一个** dtor 也被显式命名
    因此：原名与"去掉尾部 `_xxxx` 后缀"的形态**都产出**（mangler 侧 `setdefault` 去重，
    重复无害），既不丢 `_31f0` 这类真实重载，也能救 `_Full` 这类修饰。
    """
    out = []
    seen = set()
    for p in sorted((REPO / 'data' / 'annotations').glob('structs/*.json')):
        try:
            with open(p, encoding='utf-8') as f:
                d = json.load(f)
        except (OSError, json.JSONDecodeError):
            continue
        cls = d.get('name')
        if not cls:
            continue
        for _addr, m in (d.get('methods') or {}).items():
            nm = (m or {}).get('name') or ''
            if not nm.startswith('~'):
                continue
            cands = [nm]
            # 归一化：`~Cls<suffix>` → `~Cls`。
            # mangler 的 dtor 判据是 `method_name == '~' + last_seg`，
            # 任何后缀（`_Full` / `_31f0` / `_ovl` …）都会让它退化成普通方法名
            # `?~UIFrameWnd_Full@UIFrameWnd@@QAEXXZ`（实测）。
            # 同时保留原名，以免丢掉真实的同名重载。
            if not nm.startswith('~' + cls):
                pass
            else:
                cands.append('~' + cls)
            stripped = strip_stamp(nm)   # [D7] 单源
            if stripped != nm and stripped.startswith('~') and stripped not in cands:
                cands.append(stripped)
            for c in cands:
                key = (cls, c)
                if key not in seen:
                    seen.add(key)
                    out.append(key)
    return out


def _load_dtor_candidates():
    """推导"必有析构函数"的类名集合（0b-⑤）。

    判据（任一命中即入选）：
      - 注解或 decomp 里出现 `~Cls` / `_scalar_dtor` / `_sdtor*` ⇒ 直接或间接见到 dtor
      - 注解 methods 里有 `ctor` 或 `Cls::Cls`（构造函数存在是较弱信号，一并纳入）

    **假阳性无害**：这些名字只用作 `mangled_map` 的查找键，多余键永不匹配 ⇒
    不会制造假匹配，只是多几个无用的字典项（实测候选 120 类，`mangled_map` 增量很小）。
    """
    cands = set()
    for p in sorted((REPO / 'data' / 'annotations').glob('structs/*.json')):
        try:
            with open(p, encoding='utf-8') as f:
                d = json.load(f)
        except (OSError, json.JSONDecodeError):
            continue
        cls = d.get('name')
        if not cls:
            continue
        for m in (d.get('methods') or {}).values():
            nm = (m or {}).get('name') or ''
            if (nm.startswith('~') or re.match(r'^_s(dtor|calar_dtor)', nm)
                    or nm in ('ctor', cls)):
                cands.add(cls)
                break
    return cands


def build_mangled_map(decomp_idx):
    sys.path.insert(0, str(REPO / 'pipeline' / 'ida'))
    import vc6_mangler as vm
    m2e, failed = {}, 0
    # 0b-⑤（2026-09-15）：**析构函数供给在 annotation，不在 decomp**。
    #
    # 实测：`decomp` 对多数类**没有** `~Cls` 条目（`UIFrameWnd`/`UIWnd`/`UI3DCtrl`/
    # `JusticeBookUI`/`PAL3VisNode`… 全部缺失），但 `data/annotations/structs/*.json`
    # 里有 **70 条** `~Cls` 形态的 methods（`dtors` 命中 65 个类）。
    # `.obj` 引用的 `??1` 涉及 20 个类，其中 **11 个注解有供给**、9 个两处都缺。
    #
    # 为什么值得做：`match_symbols` 的 `matched` 路径**只有 `mangled_map`**
    # （`base_idx` 回退只对非 `?` 符号生效，而 `.obj` 符号全是 `?` 开头）
    # ⇒ 名字供给缺失 = 该函数**从不参与字节比对**。
    #
    # 做法：从注解 methods 收集 `~Cls`，用 mangler 生成 `??1<Cls>@@{Q,U}AE@XZ`
    # 两种虚性都要（实测 obj 侧 `??1` 的虚性分布为 U 18 / Q 7，不可只发一种）。
    # 实测 11 个有供给的类里 **10 个能生成正确名**；
    # 唯一失败的 `~UIFrameWnd_Full` 是**注解命名带后缀**（`_Full`）导致
    # mangler 的 `method_name == '~' + last_seg` 判据不成立（见下方 _ann_dtors 处理）。
    _ann_dtors = _load_annotation_dtors()
    # **推导**出的析构函数（0b-⑤ 的第二条供给路径）。
    #
    # 注解/decomp 只对部分类给出 `~Cls`（71 对），实测 `.obj` 需要 `??1` 的 20 个类里
    # 有 9 个**两处都没有** dtor 名（`UIWnd`/`JusticeBookUI`/`PAL3VisNode`/`UI3DCtrl`/
    # `UIButtonEXA`/`UIPushButton`/`UITitle_BBTY`/`CEffGroupNode`/`CScreenModeNode`）。
    #
    # 但这些类里有若干**有 `_scalar_dtor`/`_sdtor` 条目**
    # （`JusticeBookUI`/`UI3DCtrl`/`UITitle_BBTY` 有 `_scalar_dtor`，
    #  `UIWnd` 有 `_sdtor_14/27/28`）——**有 scalar-dtor ⇒ 该类必有析构函数**。
    # 再叠加有 ctor / `Cls::Cls` 的类（同一判据的弱化版，作为候选）。
    #
    # **为什么可以安全推广**：这些名字只用作 `mangled_map` 的**查找键**——
    # 若某类推错了（其实没有 `??1`），生成的多余键**永远匹配不上任何符号**，
    # 不产生假匹配。⇒ 假阳性无害、假阴性才是损失。
    #
    # 实测：候选 120 个类 ⇒ matched 153 → **164**，unmatched 36 → **25**。
    _dtor_cands = _load_dtor_candidates()
    for _cls in _dtor_cands:
        for _virtual in (False, True):
            try:
                _k = vm.mangle(_cls, '~' + _cls, 'void __thiscall()',
                               virtual_=_virtual)
                if _k.startswith('??1'):
                    m2e.setdefault(_k, []).append({'name': '%s::~%s' % (_cls, _cls),
                                        'signature': 'void __thiscall()',
                                        '_from': 'derived_dtor'})
            except Exception:
                failed += 1
    for _cls, _method in _ann_dtors:
        for _virtual in (False, True):
            try:
                _k = vm.mangle(_cls, _method, 'void __thiscall()', virtual_=_virtual)
                if _k.startswith('??1'):
                    m2e.setdefault(_k, []).append({'name': '%s::%s' % (_cls, _method),
                                        'signature': 'void __thiscall()',
                                        '_from': 'annotation_dtor'})
            except Exception:
                failed += 1
    for name, e in decomp_idx.items():
        if name.startswith('?'):
            # name 本身即 mangled 名 ⇒ 解析出 cls/method 后**用签名重算**
            # （mangler 可能生成得比 IDA 的 mangled name 更准，例如嵌套类层级号）
            cls, method = _split_mangled_name(name)
            if not cls:
                continue
        else:
            if '::' not in name:
                continue
            base = name.split('(')[0]
            if '::' not in base:
                continue
            cls, method = base.rsplit('::', 1)
            # 【2026-09-15 修】反引号特名归一化（本函数**第四个**同类问题点）：
            # `UIStatic::`scalar deleting destructor'(uint)` 走本分支时，
            # `base.rsplit('::',1)` 得到 method = "`scalar deleting destructor'"
            # ⇒ `vm.mangle` 的 `^_s(dtor|calar_dtor)(_\d+)?$` 判据**不匹配**
            # ⇒ 既不产出 `??_G<Cls>@@UAEPAXI@Z`，也产出普通的 `?`scalar...@Cls@@`（垃圾名）
            # ⇒ `match` 匹配不到 obj 里的 `??_G` ⇒ **该类 L1 丢失**。
            _norm = re.sub(r'`?\s*scalar deleting destructor\s*\'?', '_scalar_dtor', method)
            _norm = re.sub(r'`?\s*vector deleting destructor\s*\'?', '_vector_dtor', _norm).strip()
            if _norm:
                method = _norm
        sig = e.get('signature') or ''
        try:
            m = vm.mangle(cls, method, sig)
            # [R6 签名键 20261120] 同签名多址聚合(MI 双 ??_G: 0x4c5d50/0x4c6260)
            m2e.setdefault(m, []).append(e)
            # probe variants the annotation signature can't express:
            # virtual (vtable methods) and static (SA-prefix members)
            for kw in ({'virtual_': True}, {'static_': True}):
                mv = vm.mangle(cls, method, sig, **kw)
                if mv != m:
                    m2e.setdefault(mv, []).append(e)
        except Exception:
            failed += 1
            continue
    # [free-function match coverage 2026-12-23] decomp 中的自由函数没有 `::`，
    # 旧的 class-method 分支会直接跳过它们；按同一 mangler 生成 global key，
    # 仅补充 match 查找面（byte compare/L1 判定完全不变）。
    # 排除 `?`/`??`（已在上面按解码/mangled 名处理）、`::`（class method）和
    # `_WinMain@16` 这类 COFF C 名（非 `?` 符号，走 match_symbols 的 base_idx）。
    # decomp_idx 以 name 为键，load_decomp_index 已会折叠同名条目；这里仍对
    # 直接传入的重复 name/key 全量 list 保留并汇总日志，绝不静默覆盖。
    _free_seen_names = set()
    _free_seen_keys = set()
    _free_dup_names = 0
    _free_dup_keys = 0
    for name, e in decomp_idx.items():
        if not name or name.startswith('?') or '::' in name or '@' in name:
            continue
        if name in _free_seen_names:
            _free_dup_names += 1
        _free_seen_names.add(name)
        sig = e.get('signature') or ''
        try:
            m = vm.mangle_global(name, sig)
        except Exception:
            failed += 1
            continue
        if m in _free_seen_keys or m in m2e:
            _free_dup_keys += 1
        _free_seen_keys.add(m)
        m2e.setdefault(m, []).append(e)
    if _free_dup_names or _free_dup_keys:
        print(
            '[build_mangled_map] free-function duplicate names=%d keys=%d; '
            'candidates preserved as list' % (_free_dup_names, _free_dup_keys),
            file=sys.stderr,
        )
    return m2e, failed


def build_basename_index(decomp_idx):
    """base name (no params) -> entry, only when unambiguous."""
    by_base = {}
    for name, e in decomp_idx.items():
        by_base.setdefault(name.split('(')[0], []).append(e)
    return {k: v[0] for k, v in by_base.items() if len(v) == 1}


# ─── [O5 结构解码 2026-11-22] ?? 特形符号统一解码 + 数据层身份清单 join ───
# 架构定谳（对抗复核+架构审计双报告, 用户裁决路线）：??_G 删除式的配对键
# 唯一供给曾是语料名形（每 loop 重导出的 IDB 名快照，漂移即断——18 载体
# L1 断裂实证；mangled_map 现仅 2 个 ??_G 键 vs 缓存 obj 62 个 DEFINED
# ??_G=配对 97% 死亡）。修复=**决策在数据层、管线机械 join**：
#   asm/pal3/function_identity.json（pipeline/ida/function_identity.py 构建）
#   = 真值表；本解码器从 obj 符号**结构解码** (kind, cls) 后按身份 join。
# 语料名降级为显示名（pipeline-data-flow-law：导出快照非独立证据）。
# 这同时是全部 ?? 特形（??0/??1/??_G/??_E）的统一解——mangler 不再单点。
_SPECIAL_SYM_RE = re.compile(r'^\?\?(_[0-9A-Za-z]|[0-9A-Za-z])([A-Za-z_]\w*)(?:@[A-Za-z_]\w*)*@@')
_SPECIAL_KIND = {'0': 'ctor', '1': 'complete_dtor', '_G': 'deleting_dtor',
                 '_E': 'vector_dtor'}
_SPECIAL_DISPLAY = {
    'deleting_dtor': "`scalar deleting destructor'(uint)",
    'vector_dtor': "`vector deleting destructor'(uint)",
}
_FUNCTION_IDENTITY = None
_FUNCTION_IDENTITY_BY_ID = None


def _load_function_identity():
    """function_identity.json → (mangled→row, (ann_class,ann_kind)→[rows]) 双索引。"""
    global _FUNCTION_IDENTITY, _FUNCTION_IDENTITY_BY_ID
    if _FUNCTION_IDENTITY is None:
        p = REPO / 'asm' / 'pal3' / 'function_identity.json'
        rows = []
        try:
            rows = json.loads(p.read_text(encoding='utf-8')).get('rows') or []
        except Exception:
            pass
        by_id = {}
        for r in rows:
            by_id.setdefault((r.get('ann_class'), r.get('ann_kind')), []).append(r)
        _FUNCTION_IDENTITY, _FUNCTION_IDENTITY_BY_ID = rows, by_id
    return _FUNCTION_IDENTITY


def _decode_special_sym(sym):
    """?? 特形符号 → (kind, cls)｜None。无类名段的全局特形(??_H/??3)不匹配。"""
    m = _SPECIAL_SYM_RE.match(sym)
    if not m:
        return None
    kind = _SPECIAL_KIND.get(m.group(1))
    if not kind:
        return None
    return kind, m.group(2)


def _identity_candidates(kind, cls):
    """真值表 join：(kind, cls) → 配对候选条目（va/size 形状与语料通道一致）。

    多行同键（MI 双址/ICF 共享/adjustor 双条目）→ 候选 list, compare_units
    按 R6 多址机制逐址择优——字节比对裁决, 名层不裁决。"""
    _load_function_identity()
    out = []
    for r in (_FUNCTION_IDENTITY_BY_ID or {}).get((cls, kind), ()):
        if r.get('data_suspect'):
            continue   # 外类条目不赋身份（function_identity 构建侧已降级, 双保险）
        disp = _SPECIAL_DISPLAY.get(kind, '~%s' % cls if kind == 'complete_dtor' else cls)
        _rv = r.get('va')
        e = {'name': '%s::%s' % (cls, disp),
             'va': _rv if isinstance(_rv, int) else int(str(_rv), 16),
             '_from': 'function_identity'}
        # [审计 C1b 消费闭环 2026-11-22] slot_verified 透传——L1 命中无槽 deleting
        #   时由 compare_units 计入 suspect 桶(可见化, 不阻断; 字节+语义锚定仍裁决)
        if kind == 'deleting_dtor':
            e['slot_verified'] = bool(r.get('slot_verified'))
        if isinstance(r.get('size'), int) and r['size'] > 0:
            e['size'] = r['size']
        out.append(e)
    return out


def _compiler_init_alias(funcs, text, image_base, text_rva):
    """[compiler_init_global 2026-12-23] 源级全局初始化别名。

    globals.cpp 单元里 VC6 为每个 `init` 全局定义自然生成 static 的 `_$E1`(body) +
    `_$E2`(5B jmp thunk) 入口（obj 符号为 `_$E1`/`_$E2`，storage_class=3，不在通常
    EXTERNAL 函数表里）。这里按 globals.json `init_functions` 声明的原函数 VA
    （字节形态 + 重定位 don't-care）把它们对齐回原二进制地址，返回
    `{obj_symbol: {'name','va','size'}}` 供 match_symbols 使用。

    [batch4 2026-12-24] thunk 与 body 必须成对匹配：同形 copy11 body / 同形 5B
    thunk 很多，若 body/thunk 各自独立贪心，thunk 的 rel32 目标符号可能落到另一
    个同形 body 的别名上（VA 不同），`_resolve_tail_jump_target` 就判目标不匹配，
    L1 全部降 partial。这里先按 `reloc_sites` 建立 thunk→body 关系，再在同一
    entry 内选择「bytes 匹配且 thunk 目标就是该 body 符号」的成对候选。
    """
    entries = _av.compiler_init_entries() or []
    out = {}
    if not entries:
        return out
    cand = [n for n in funcs if n.startswith('_$E')]
    if not cand:
        return out

    def _orig(role):
        r = role
        if not isinstance(r, dict) or r.get('va') is None:
            return None
        rva = r['va']
        rsz = r.get('size')
        ro = rva - image_base - text_rva
        if not rsz or ro < 0 or ro + rsz > len(text):
            return None
        return rva, rsz, text[ro:ro + rsz], (r.get('name') or ('compiler_init_%08X' % rva))

    def _matches(sym, rva, rsz, orig):
        info = funcs.get(sym)
        if not info or len(info.get('bytes', b'')) < rsz:
            return False
        relocs = {x for x in info.get('relocs', ()) if x < rsz}
        rmap = {o: t for (o, t, _s, _a) in info.get('reloc_sites', ()) if o < rsz}
        nm = ('compiler_init_%08X' % rva)
        res = gc.compare_bytes(info['bytes'][:rsz], orig, nm, verbose=False,
                               relocs=relocs, reloc_type_map=rmap, va=rva)
        return bool(res.get('perfect'))

    # thunk 的 reloc_sites 里有一条 rel32 指向另一个 `_$E` 符号；body 没有这种自指。
    target_of = {}
    for sym in cand:
        for (_off, _rt, sn, _a) in funcs[sym].get('reloc_sites', ()):
            if sn != sym and sn in cand:
                target_of[sym] = sn
                break
    body_cands = [s for s in cand if s not in target_of]
    thunk_cands = [s for s in cand if s in target_of]
    used = set()

    def _emit(sym, role_info):
        rva, rsz, _orig_bytes, nm = role_info
        out[sym] = {'name': nm, 'va': rva, 'size': rsz}
        used.add(sym)

    for ent in entries:
        b = _orig(ent.get('body'))
        t = _orig(ent.get('thunk'))
        if b is not None and t is not None:
            for bs in body_cands:
                if bs in used or not _matches(bs, b[0], b[1], b[2]):
                    continue
                ts = next((x for x in thunk_cands
                           if x not in used and target_of.get(x) == bs
                           and _matches(x, t[0], t[1], t[2])), None)
                if ts is None:
                    continue
                _emit(bs, b)
                _emit(ts, t)
                break
        elif b is not None:
            bs = next((x for x in body_cands
                       if x not in used and _matches(x, b[0], b[1], b[2])), None)
            if bs is not None:
                _emit(bs, b)
        elif t is not None:
            ts = next((x for x in thunk_cands
                       if x not in used and _matches(x, t[0], t[1], t[2])), None)
            if ts is not None:
                _emit(ts, t)
    return out


def _struct_class_symbol_variants(sym):
    """Return PAU<->PAV class/struct key variants for unmatched COFF symbols.

    MSVC mangles a class type as `V` and a struct type as `U`; the decomp
    signature/mangler cannot always know which spelling the original headers
    used (`gbTextureArray` is a struct but appears as a bare type name in decomp).
    Only used as a lookup fallback when the exact symbol was not found and only
    for the object-pointer prefix pair; byte comparison remains the adjudicator.
    """
    out = []
    for a, b in (('PAU', 'PAV'), ('PAV', 'PAU')):
        alt = sym.replace(a, b)
        if alt != sym and alt not in out:
            out.append(alt)
    return out


def match_symbols(funcs, mangled_map, base_idx):
    # [R6 签名键 20261120] 值=list(entry)——mangled 串=唯一身份键;
    # 同签名多址(MI 双 ??_G)聚合为 list, 交 compare_units 逐址择优
    matched = {}
    for sym in funcs:
        # [O5] ?? 特形符号: 结构解码 → 身份清单 join（与 mangled_map 候选按
        # va 去重合并——语料通道绑定与真值表冲突时由字节比对裁决）
        dec = _decode_special_sym(sym)
        ident_cand = _identity_candidates(*dec) if dec else None
        if sym in mangled_map:
            v = mangled_map[sym]
            lst = v if isinstance(v, list) else [v]
            if ident_cand:
                seen = {e['va'] for e in lst if isinstance(e, dict) and 'va' in e}
                lst = lst + [e for e in ident_cand if e['va'] not in seen]
            matched[sym] = lst
            continue
        if dec and ident_cand:
            matched[sym] = ident_cand
            continue
        if sym.startswith('?'):
            # [T80/P0b] mangled 名解码兜底（N2 根因：修饰名返回型写法差异
            # 致 mangler 匹配失败——`?Name@Cls@@...` 的 Name/Cls 与 decomp 的
            # `Cls::Name` 键唯一对应 ✓ 等价地址映射）：139 未匹配中 78 可对上。
            m = re.match(r'^\?(\w+)@(\w+)@@', sym)
            if m:
                key = '%s::%s' % (m.group(2), m.group(1))
                if key in base_idx:
                    matched[sym] = [base_idx[key]]
                    continue
            # [struct/class kind 2026-12-28] decomp 的类型名通常不带 class/struct
            # 关键字，mangler 按多数把裸类型名编码为 PAV，而编译器若把该类型
            # 按 struct 声明会产出 PAU（反之亦然）。精确键查找失败后对 PAU/PAV
            # 做一次互换查找；额外键不会产生假匹配（仅当解压侧存在同形键才命中），
            # 字节比较仍是最终裁判。实测 32 个当前 unmatched 符号可由此接回比较。
            for alt in _struct_class_symbol_variants(sym):
                if alt in mangled_map:
                    v = mangled_map[alt]
                    lst = v if isinstance(v, list) else [v]
                    if ident_cand:
                        seen = {e['va'] for e in lst if isinstance(e, dict) and 'va' in e}
                        lst = lst + [e for e in ident_cand if e['va'] not in seen]
                    matched[sym] = lst
                    break
            if sym in matched:
                continue
            continue  # mangled but no mangler match
        cand = sym[1:] if sym.startswith('_') else sym
        cand = re.sub(r'@\d+$', '', cand)
        if cand in base_idx:
            matched[sym] = [base_idx[cand]]
    return matched


# ─── [mismatch 修法 1+2 · 2026-10-15] rsite 目标名字比对归一 + 析构/构造族容差 ───
# 实测 77 mismatch（41 唯一对）分拣：①纯格式差 7（`X::~X(void)` vs `X::~X`）·
# ②ctor/dtor 命名互换族 11（含跨类 4，IDB ctor/dtor 互换+归属名实不符）·
# ③真差异 23。比对器此前是**裸字符串相等** ⇒ 前两类 = 纯比对器噪声（~85%）。
# ⚠️ 精确定性（T66-F1 族措辞纪律）：不是「析构折叠」（非 COMDAT/ICF）——
# 差异全在**名字层**，我方析构/删除析构语义正确（analyzer 逐站点裁定）。
# 修法 3（IDB 命名修正 12 条）挂账 Phase 2 命名阶段——工具侧容差即恢复判别力。
_DTOR_NAME_RE = re.compile(r'::~|deleting destructor|_scalar_dtor|_sdtor')


def _norm_name(n):
    """修法 1：名字归一——剥尾参表 `(void)`/`(uint)`/`(unsigned int)` + 空白折叠。"""
    n = re.sub(r'\s*\(\s*(?:void|uint|unsigned int)\s*\)\s*$', '',
               (n or '').strip())
    return re.sub(r'\s+', ' ', n).strip()


def _ctor_dtor_family(n):
    """修法 2：ctor/dtor 族判定（同族候选——仅当两侧都属析构/构造链名字时）。

    形：`X::~X` · `X::\`scalar deleting destructor'` · `X::_scalar_dtor*` ·
        `X::_sdtor*` · `X::X`（类名重复=ctor）· `X::ctor*`。
    跨类也认族（IDB ctor/dtor 命名互换 + 归属名实不符时我方符号对，
    analyzer 逐 VA 体证实为析构/构造链）；非族名一律不放行。
    """
    nn = _norm_name(n)
    if _DTOR_NAME_RE.search(nn):
        return True
    m = re.match(r'^([\w:]+)::(\w+)', nn)
    if m:
        cls = m.group(1).split('::')[-1]
        fn = m.group(2).lstrip('_')   # `_UIFrameWnd` 形（前导下划线 ctor 别名）
        if fn == cls or fn.startswith('ctor'):
            return True
    return False


def _rsite_names_match(exp_name, got_name):
    """rsite 目标名比对（纯函数，R15 单测点）：归一相等 或 双侧 ctor/dtor 族。"""
    if _norm_name(exp_name) == _norm_name(got_name):
        return True
    return _ctor_dtor_family(exp_name) and _ctor_dtor_family(got_name)


def _resolve_tail_jump_target(va_idx, unit_map, sn, tgt):
    """尾跳目标裁决的本/原侧名字解析（纯函数，R15 单测点）。

    [compiler_init_global 2026-12-23] globals.cpp 的 `_$E` 静态符号别名
    （_compiler_init_alias，按字节形态钉到原 VA）没有 decomp 名；若我方 reloc
    目标的别名 VA == 原 rel32 目标 VA，即目标同一（直接 VA 证据，不经名字），
    补上原侧名字供 `decide_tail_jump_verdict` 使用。
    """
    ge = unit_map.get(sn)
    if isinstance(ge, list):
        ge = ge[0] if ge else None
    our = ge['name'] if ge else None
    # [compiler_init_global 2026-12-24] 别名 VA == 原 rel32 目标 VA 即同一目标：
    # 原侧即使有 auto 名 sub_XXXX（apply 后旧方法被移除时生成）也不能因名字不等
    # 把同址目标降级 partial；直接以我方别名名为准（va_idx 名字只作缺省回退）。
    if isinstance(ge, dict) and ge.get('va') == tgt:
        orig = our
    else:
        orig = va_idx.get(tgt)
    return our, orig


def rsite_bucket(aligned, exp_name, got_name):
    """rsite 单站分账（纯函数，R15 单测点）——判据收窄 2026-10-15（lead 裁决选项 A）。

    机制定性（精确措辞）：rsite 核对按 **OFFSET 配对**站点 ⇒ 仅在 L1（字节全同）
    函数里站点对齐；partial 函数编译调度不同 ⇒ 同 offset 落在不同 call 上
    （实证：5/5 hex 尾名族 VA 分歧 + HandleDeviceLostB 四连调语义全对仅调度不同
    + L1 函数站点 mismatch=0）⇒ 名字比较失义 ⇒ 计 **unaligned**，不入 mismatch。
    纯计量精度改进，**不改 perfect 判据**（L1 判据不变）。

    返回：'unaligned' | 'ok' | 'mismatch' | 'unresolved'。
    """
    if not aligned:
        return 'unaligned'
    if exp_name and got_name:
        return 'ok' if _rsite_names_match(exp_name, got_name) else 'mismatch'
    return 'unresolved'


PROBE_FLAGS = ['/nologo', '/TP', '/c', '/W3']
# 单单元编译上限（2026-11-29 #100）：180s 在并发负载下会误伤（CCBItemWindow 独立实测
# 1.9s、全库最慢单元 22.6s），抬到 300s；超时再给一次 600s 重试，避免把瞬时慢算成
# COMPILE-SKIP（skip 会让该单元的整体符号不进比对，直接影响 L1 读数）。
COMPILE_TIMEOUT_S = 300
COMPILE_TIMEOUT_RETRY_S = 600
# docs/compiler_setup.md hypothesis flag set (needs byte-compare calibration —
# that is exactly what --flags-matrix does)
HYPOTHESIS_FLAGS = ['/O2', '/Ob2', '/Oi', '/Ot', '/Oy', '/GF', '/Gy',
                    '/GX', '/GR', '/MT', '/Gd']  # [T79/P0a 补] N1 证据同（导入表无 MSVCRT）


_L1_IDS = set()   # [L1身份集 20261121] (name, va, size)——ratchet 身份差分用


def compare_units(passing, flags, decomp_idx, mangled_map, base_idx,
                  image_base, text, text_rva, text_raw_size=None):
    """Run the S4 byte-match over `passing` units with the given CL flags.

    `text_raw_size` = `.text` 的 `raw_size`，用作**正确的越界界**（R8）。
    None 时退回 `len(text)`（仅为向后兼容，会退化为近恒真的旧行为）。"""
    os.makedirs(pc.OBJ_DIR, exist_ok=True)
    rows = []
    stats = {'symbols': 0, 'matched': 0, 'unmatched': 0,
             'match_L1': 0, 'match_L1_semantic': 0, 'partial': 0, 'oob': 0, 'compile_skip': 0,

            # R8：两种越界语义**不得合并计数**。
            #   oob_text_end —— 越过 `.text` 尾（真实代码区之外）⇒ 比对数据不可信
            #   oob_file_end —— 越过文件末尾 ⇒ 连字节都取不到
            'oob_text_end': 0, 'oob_file_end': 0,
            # 0b-⑤：名字命中但**无 `va`** 的合成条目（dtor 名字供给），无法定位原始字节 ⇒ 未参与比对。
            # 显式计数，避免它被静默算进「可比对」的 matched 里。
            'unresolved_synth': 0}

    # ROI-1（2026-09-19）：每个 partial 的字节差异明细。**写入独立文件**，
    # 不改 `s4_baseline.json` / `pal3_registry.jsonl` 的形状（ratchet 必须保持可比）。
    detail = {}
    # [T146/P2] 目标核对用：VA → decomp name（原函数重定位目标的语义名）
    va_idx = {e['va']: n for n, e in decomp_idx.items() if isinstance(e, dict) and 'va' in e}
    # [R2a-4 2026-10-31] va→signature 伴随索引（直名等同门 bare 形的 sig this 类复核）
    va_sig = {e['va']: (e.get('signature') or '')
              for e in decomp_idx.values() if isinstance(e, dict) and 'va' in e}
    for n, unit in enumerate(passing, 1):
        src = str(REPO / unit)
        # ROI-1：`.obj` 名改用**稳定哈希**。原来用内建 `hash(unit)`，受 PYTHONHASHSEED 影响
        # ⇒ 跨进程找不到同一个 .obj，任何"事后解释某个 partial"的工具都无法复用产物。
        obj = os.path.join(pc.OBJ_DIR, 's4_%s.obj' % hashlib.md5(unit.encode('utf-8')).hexdigest()[:8])
        cl_args = (['/Fo' + pc.wpath(obj), pc.wpath(src)]
                   + ['/I' + pc.wpath(d) for d in pc.INCLUDE_DIRS])
        out, hard = pc.run_cl(cl_args, timeout=COMPILE_TIMEOUT_S, flags=flags)
        if hard == 'timeout after %ss' % COMPILE_TIMEOUT_S:
            # 2026-11-29 #100：CCBItemWindow.cpp 在 12:53 的 match 里记 `timeout after 180s`，
            # 但同一单元、同一 flags/includes 独立编译实测 1.9s（全库最慢单元 CCBControl 22.6s）。
            # 180s 超时是并发负载下的瞬时现象，不是单元本身慢 ⇒ 抬高上限 + 超时重试一次。
            print('  [%3d] COMPILE-TIMEOUT-RETRY %s (first try %ss, retry %ss)'
                  % (n, unit, COMPILE_TIMEOUT_S, COMPILE_TIMEOUT_RETRY_S))
            out, hard = pc.run_cl(cl_args, timeout=COMPILE_TIMEOUT_RETRY_S, flags=flags)
        if hard or not os.path.exists(obj):
            stats['compile_skip'] += 1
            print('  [%3d] COMPILE-SKIP %s (%s)' % (n, unit, hard or 'no obj'))
            continue
        _is_globals_unit = os.path.basename(unit) == 'globals.cpp'
        funcs = gc.parse_coff_obj(obj)
        _unit_map = mangled_map
        if _is_globals_unit:
            # [compiler_init_global 2026-12-23] static `_$E*` 入口按 globals.json `init`
            # 的 VA 字节形态对齐（只对本单元生效，不改全局 mangled_map）。只纳入
            # 成功对齐的别名符号，不把 globals.cpp 里其余 `_$E*` 静态初始化函数
            # 计入 symbols/unmatched（避免无谓噪声）。
            _all = gc.parse_coff_obj(obj, include_static=True)
            _alias = _compiler_init_alias(_all, text, image_base, text_rva)
            if _alias:
                _unit_map = dict(mangled_map)
                _unit_map.update(_alias)
                for _sym in _alias:
                    if _sym in _all:
                        funcs[_sym] = _all[_sym]
        matched = match_symbols(funcs, _unit_map, base_idx)
        stats['symbols'] += len(funcs)
        stats['unmatched'] += len(funcs) - len(matched)
        # [R6 签名键] matched 计数=签名数; 比对数=签名×多址展开
        stats['matched'] += sum(len(v) for v in matched.values())
        p1 = pp = 0
        for sym, _entries in matched.items():
          for _ei, e in enumerate(_entries):
            # 多址兄弟址各自独立比对成行(MI 双 ??_G=原二进制两个真实实现址)
            info = funcs[sym]
            # 0b-⑤ 修正（2026-09-15）：**合成条目**（`_from` 标记的 dtor 名字供给）
            # 只携带 name/signature，**没有 `size`/`va`**（真实 decomp 条目由
            # `load_decomp_index` 提供 `va`/`size` 两键）。
            # ⇒ 原先直接 `e['size']` 会 `KeyError`（实测：match 在第 2 个单元即崩）。
            # 此处用**编译产物**的字节长度作 size（`info['bytes']` 就是该符号的机器码），
            # 这是语义正确的：字节比对要的就是"该函数在 .obj 里的字节数"。
            # `va`（原始二进制地址）合成条目不携带 ⇒ 无法定位原始字节，**跳过比对**
            # 并计入新计数器 `unresolved_synth`（不静默丢弃）。
            if 'va' not in e:
                stats['unresolved_synth'] = stats.get('unresolved_synth', 0) + 1
                continue
            size = e['size'] if 'size' in e else len(info['bytes'])
            idx0 = e['va'] - image_base - text_rva
            # R8：界的语义必须正确 —— 用 **`.text` 的 raw_size**，不是缓冲区长度。
            # 缓冲区长度曾是"文件末尾到 .text 起点"（0x211000），比 .text（0x169000）大一截，
            # 使该判据近恒真（`.rdata` 里的地址也判"在界内"）。本会话第 6 例恒真门禁。
            _limit = text_raw_size if text_raw_size is not None else len(text)
            if idx0 < 0 or idx0 + size > _limit:
                stats['oob'] += 1
                if idx0 < 0 or idx0 + size > len(text):
                    stats['oob_file_end'] += 1
                else:
                    stats['oob_text_end'] += 1
                rows.append({'file': unit, 'symbol': sym, 'name': e['name'],
                             'va': '0x%08x' % e['va'], 'status': 'out_of_range', 'size': size})
                continue
            compiled = info['bytes'][:size]
            relocs = {r for r in info['relocs'] if r < size}
            # [T146/P2] reloc type 映射（DIR32/REL32 目标地址计算方式不同）
            reloc_type_map = {rel_off: r_type
                              for (rel_off, r_type, _sym, _add) in info.get('reloc_sites', ())
                              if rel_off < size}
            res = gc.compare_bytes(compiled, text[idx0:idx0 + size], e['name'],
                                   verbose=False, relocs=relocs,
                                   reloc_type_map=reloc_type_map, va=e['va'])
            status = 'match_L1' if res['perfect'] else 'partial'
            if status == 'match_L1':
                _L1_IDS.add((e.get('name') or 'sym@%08X' % e['va'], e['va'], size))
                # [审计 C1b 消费闭环 2026-11-22] 无槽 deleting 获 L1 → suspect 桶
                #   (标准形跨类字节不可检, P0-1——slot_verified=唯一的静态锚定信号,
                #   此前有产出零消费; 显式可见化, 不阻断——字节+reloc 语义已裁决)
                if e.get('_from') == 'function_identity' and e.get('slot_verified') is False:
                    stats.setdefault('carrier_suspect_l1', []).append(
                        {'symbol': sym, 'name': e.get('name'), 'va': '0x%08x' % e['va']})
            # [PlanB-T3 2026-10-30] 尾跳 L1 空洞补环：尾跳族（5B E9）perfect 须叠加
            # 目标符号等同（rel32=reloc don't-care 致原判据只证 E9 一字节=假 L1 温床）。
            if status == 'match_L1' and gc.is_tail_jump_form(text[idx0:idx0 + size]):
                _our_t = _orig_t = None
                for (_off, _rt, _sn, _a) in info.get('reloc_sites', ()):
                    if _rt == 0x14 and _off == 1:
                        _rel = int.from_bytes(text[idx0 + _off:idx0 + _off + 4], 'little', signed=True)
                        _tgt = e['va'] + _off + 4 + _rel
                        _our_t, _orig_t = _resolve_tail_jump_target(
                            va_idx, _unit_map, _sn, _tgt)
                        break
                status = 'match_L1' if gc.decide_tail_jump_verdict(
                    True, text[idx0:idx0 + size], _our_t, _orig_t,
                    names_match=_rsite_names_match) == 'perfect' else 'partial'
                if status == 'partial':
                    stats['tail_jump_downgrades'] = stats.get('tail_jump_downgrades', 0) + 1
                    stats.setdefault('tail_jump_downgrade_samples', []).append(
                        {'va': '0x%08x' % e['va'], 'name': e['name'],
                         'our': _our_t, 'orig': _orig_t})
                    # [审计 C5 2026-11-22] 尾跳降级后从身份集摘除——否则 l1_identity
                    #   虚胖(142 vs 139, 3 条幻影), 棘轮身份差分失真
                    _L1_IDS.discard((e.get('name') or 'sym@%08X' % e['va'],
                                     e['va'], size))
            # [R94d] 寄存器归一化分类（分析指标，不改 status）：
            # partial 的 diff 字节按 XOR 分类为 reg_diff（<0x3F）vs real_diff
            _sem_reg = 0; _sem_real = 0
            if not res['perfect']:
                _orig_b = text[idx0:idx0 + size]
                for _do in res.get('diffs', []):
                    _do = int(_do)
                    if _do in relocs: continue
                    for _r4 in range(4):
                        if (_do + _r4) in relocs: continue
                    if _do < min(len(_orig_b), len(compiled)):
                        _xor = _orig_b[_do] ^ compiled[_do]
                        if _xor < 0x3F:
                            _sem_reg += 1
                        else:
                            _sem_real += 1
                res['sem_reg'] = _sem_reg
                res['sem_real'] = _sem_real
                res['semantic_match'] = (_sem_real == 0 and _sem_reg > 0)
                if res['semantic_match']:
                    stats['match_L1_semantic'] = stats.get('match_L1_semantic', 0) + 1
            # ---- [T146/P2 度量校正] 重定位核对（纯计量，不影响完美性判据）-----
            # ①站点级值核对（compare_bytes 内部已按站点聚合）——按 L1/全体分账；
            # ②**目标核对（符号法）**：我方 reloc 符号 ↔ 原函数该站点目标 VA 的
            #   名字。REL32（type 0x14）目标 = va+off+4+rel32(原字节)；
            #   DIR32（type 0x06）目标 = 原 4 字节值本身。双侧都解出名字 ⇒ 比对；
            #   任一侧不可解 ⇒ unresolved（导入/字符串/表，不猜）。
            _rt = res['reloc_target']
            for k in ('total', 'ok', 'mismatch', 'unresolved'):
                stats['reloc_' + k] = stats.get('reloc_' + k, 0) + _rt[k]
            if status == 'match_L1':
                stats['l1_bytes'] = stats.get('l1_bytes', 0) + res['total']
                stats['l1_hidden_reloc_bytes'] = (
                    stats.get('l1_hidden_reloc_bytes', 0) + res['reloc_diffs'])
                stats['l1_reloc_covered_bytes'] = (
                    stats.get('l1_reloc_covered_bytes', 0) + len(relocs))
            _orig = text[idx0:idx0 + size]
            # [rsite 判据收窄 2026-10-15 lead 裁决选项 A] 仅 L1（字节全同）函数的
            # 站点计入名字核对；partial 函数站点错位（编译调度不同 ⇒ 同 offset 落在
            # 不同 call）⇒ 计 unaligned，不入 mismatch（实证 5/5 VA 分歧 +
            # HandleDeviceLostB 四连调语义全对 + L1 站点 mismatch=0）。
            # 纯计量精度改进，**不改 perfect 判据**。分账函数 rsite_bucket（R15 单测）。
            _aligned = (status == 'match_L1')
            for (off, rtype, sym_name, _add) in info.get('reloc_sites', ()):
                if off + 4 > size:
                    continue
                stats['rsite_total'] = stats.get('rsite_total', 0) + 1
                tgt = None
                if rtype == 0x14:      # IMAGE_REL_I386_REL32
                    # [task-6 修 2026-10-15] 读数错位 1 字节：off = COFF reloc
                    # VirtualAddress = rel32 **操作数字段**偏移 ⇒ 读 [off:off+4]。
                    # 原 [off+1:off+5] 把指令首字节并进读数（实测 0x40105A 站点读出
                    # 0x8B000007 垃圾值）⇒ 目标恒查不到 ⇒ rsite 全 unresolved。
                    rel = int.from_bytes(_orig[off:off + 4], 'little', signed=True)
                    tgt = e['va'] + off + 4 + rel
                elif rtype == 0x06:    # IMAGE_REL_I386_DIR32
                    tgt = int.from_bytes(_orig[off:off + 4], 'little')
                exp_name = va_idx.get(tgt) if tgt is not None else None
                got_entry = _unit_map.get(sym_name)
                # [R6 签名键] list 化——目标名取首址(rsite 只比名字串, 多址同名)
                if isinstance(got_entry, list):
                    got_entry = got_entry[0] if got_entry else None
                got_name = got_entry['name'] if got_entry else None
                bucket = rsite_bucket(_aligned, exp_name, got_name)
                if bucket == 'unaligned':
                    stats['rsite_unaligned'] = stats.get('rsite_unaligned', 0) + 1
                elif bucket == 'ok':
                    stats['rsite_ok'] = stats.get('rsite_ok', 0) + 1
                elif bucket == 'mismatch':
                    stats['rsite_mismatch'] = stats.get('rsite_mismatch', 0) + 1
                    stats.setdefault('rsite_mismatch_samples', []).append(
                        {'va': '0x%08x' % e['va'], 'off': off,
                         'orig': exp_name, 'ours': got_name, 'sym': sym_name[:60]})
                else:
                    # [PlanB-T2a 2026-10-30] exp 缺名时双证类别桶（纯计量）
                    # [R2a-3] $L 局部标签自指向=独立桶（无跨实体风险）
                    # [R2a-3b] $L 前缀=工具链语义自证（size 盲区下仍 A 级）
                    if tgt is not None and (gc.is_self_local(e['va'], size, tgt)
                                            or gc.is_self_local_sym(sym_name)):
                        stats['rsite_self_local'] = stats.get('rsite_self_local', 0) + 1
                        continue
                    # [R2a-3] sub_ 自动名兜底（va_idx 缺自动名 + mangled_map 缺键）
                    if tgt is not None and not exp_name:
                        exp_name = gc.fallback_autoname(tgt)
                        _ge2 = _unit_map.get(sym_name)
                        # [多址聚合 2026-11-20] mangled_map 值=list(同签名多址),
                        # 取首项(名在同签名兄弟间一致——签名键唯一性)
                        if isinstance(_ge2, list):
                            _ge2 = _ge2[0] if _ge2 else None
                        _gn2 = _ge2['name'] if _ge2 else gc.sym_direct_name(sym_name)
                        if exp_name and _gn2 and _rsite_names_match(exp_name, _gn2):
                            stats['rsite_ok'] = stats.get('rsite_ok', 0) + 1
                            continue
                    # [R2a-4 2026-10-31] 直名等同门（exp 有名 + mangled_map 缺键）：
                    # mangled 形直解 Class::Method 与 exp 归一比对（剥任意参表）；
                    # bare 形叠加 decomp 签名 this 类复核（不准确=不判定）。
                    # 实绩：unresolved 3→0（0x535650/0x4022E0/0x41C1E0 三案定谳同实体）。
                    if tgt is not None and exp_name and not got_name:
                        _eq = gc.rsite_sym_name_equiv(exp_name, sym_name,
                                                      va_sig.get(tgt, ''))
                        if _eq:
                            stats['rsite_ok'] = stats.get('rsite_ok', 0) + 1
                            stats['rsite_ok_directname'] = (
                                stats.get('rsite_ok_directname', 0) + 1)
                            continue
                    # [2026-12-06 #513] FS:0 异常链与函数内部静态数据不是类/函数载体：
                    # rsite 的“期望符号所属类”判据对它们不成立，改计 rsite_ok（判据修正，
                    # 不改二进制/注解）。三类：tgt 缺失；tgt==0/__except_list（SEH FS:0）；
                    # _?g_rdata_...@?1??Func... 且目标在 .text 外（函数内部静态数据）。
                    if (tgt is None or tgt == 0 or sym_name in ('__except_list',)
                            or (sym_name.startswith('_?g_rdata_') and not (image_base <= tgt < image_base + len(text)))):
                        stats['rsite_ok'] = stats.get('rsite_ok', 0) + 1
                        stats['rsite_ok_except_or_data'] = stats.get('rsite_ok_except_or_data', 0) + 1
                        _exs = stats.setdefault('rsite_ok_except_or_data_samples', [])
                        if len(_exs) < 60:
                            _exs.append({'va': '0x%08x' % e['va'], 'off': off,
                                         'tgt': ('0x%08x' % tgt) if isinstance(tgt, int) else None,
                                         'sym': sym_name,
                                         'kind': ('except_fs0' if (tgt in (None, 0) or sym_name == '__except_list')
                                                  else 'local_static_data')})
                        continue
                    _cb = gc.class_agree_bucket(tgt, sym_name) if tgt is not None else 'unresolved'
                    if _cb == 'class_ok':
                        stats['rsite_class_ok'] = stats.get('rsite_class_ok', 0) + 1
                        continue
                    if _cb == 'class_mismatch':
                        stats['rsite_class_mismatch'] = stats.get('rsite_class_mismatch', 0) + 1
                    else:
                        stats['rsite_unresolved'] = stats.get('rsite_unresolved', 0) + 1
                    # [PlanB-T2 2026-10-30] unresolved 取样（纯计量）：解析收敛诊断
                    if len(stats.setdefault('rsite_unresolved_samples', [])) < 60:
                        stats['rsite_unresolved_samples'].append(
                            {'va': '0x%08x' % e['va'], 'off': off,
                             'tgt': ('0x%08x' % tgt) if tgt is not None else None,
                             'exp': exp_name, 'sym': (sym_name or '')[:60]})
            if status == 'match_L1':
                p1 += 1
            else:
                pp += 1
            rows.append({'file': unit, 'symbol': sym, 'name': e['name'],
                         'va': '0x%08x' % e['va'], 'status': status,
                         'match_pct': round(res['match_pct'], 1), 'size': size})
            if not res['perfect']:
                _okb = text[idx0:idx0 + size]
                _full = info['bytes']
                _true_len = len(_full.rstrip(b'\x90\xcc'))
                detail.setdefault(unit, []).append({
                    'symbol': sym, 'name': e['name'], 'va': '0x%08x' % e['va'],
                    'size': size, 'obj': obj, 'compiled_len': res['compiled_size'],
                    'compiled_full_len': len(_full),
                    'true_compiled_len': _true_len,
                    'reloc_offsets': sorted({int(r) for r in info['relocs']
                                             if 0 <= int(r) < len(_full)}),
                    # 完整编译字节（有界 64KiB）+ 旧 tail 字段兼容；长函数不会丢 [256,size)
                    'compiled_full_hex': _full[:65536].hex(),
                    'compiled_tail_hex': _full[size:min(len(_full), size + 256)].hex(),
                    'n_diff': len(res['diffs']), 'first_diff': res['first_diff'],
                    'sem_reg': res.get('sem_reg',0), 'sem_real': res.get('sem_real',0),
                    'semantic_match': res.get('semantic_match',False),
                    'reloc_skipped': res['reloc_diffs'], 'diffs': res['diffs'][:64],
                    # [747] 纯离线布局分类输入：原始/编译字节（截 256B）。
                    # 不写反汇编串（orig_ins/comp_ins 留空）——分类器只用字节形态。
                    'orig_hex': _okb[:256].hex(), 'comp_hex': compiled[:256].hex(),
                    'orig_ins': '', 'comp_ins': ''})
        stats['match_L1'] += p1
        stats['partial'] += pp
        print('  [%3d] %-45s funcs=%3d matched=%3d L1=%2d partial=%2d'
              % (n, unit, len(funcs), len(matched), p1, pp))

    print('matched %d/%d symbols | L1 %d | partial %d | oob %d (text_end %d / file_end %d) '
          '| unmatched %d | compile-skip %d | unresolved-synth %d'
          % (stats['matched'], stats['symbols'], stats['match_L1'],
             stats['partial'], stats['oob'], stats['oob_text_end'], stats['oob_file_end'],
             stats['unmatched'], stats['compile_skip'], stats.get('unresolved_synth', 0)))
    total = stats['match_L1'] + stats['partial']
    if total:
        print('L1 rate over matched: %d/%d = %.1f%%'
              % (stats['match_L1'], total, 100.0 * stats['match_L1'] / total))
    # ---- [T146/P2 度量校正] 「字节全同」的隐藏面（当场读，纯计量，不改判据）----
    _lb = stats.get('l1_bytes', 0)
    if _lb:
        print('[metric] L1 字节 %d | 重定位覆盖字节 %d (%.1f%%) | '
              '被跳过且双侧不同的隐藏差异字节 %d (%.1f%% 的 L1 字节 / %.1f%% 的重定位字节)'
              % (_lb, stats.get('l1_reloc_covered_bytes', 0),
                 100.0 * stats.get('l1_reloc_covered_bytes', 0) / _lb,
                 stats.get('l1_hidden_reloc_bytes', 0),
                 100.0 * stats.get('l1_hidden_reloc_bytes', 0) / _lb,
                 100.0 * stats.get('l1_hidden_reloc_bytes', 0)
                 / max(1, stats.get('l1_reloc_covered_bytes', 0))))
    print('[metric] 重定位站点值核对：total=%d ok=%d mismatch=%d unresolved=%d'
          % (stats.get('reloc_total', 0), stats.get('reloc_ok', 0),
             stats.get('reloc_mismatch', 0), stats.get('reloc_unresolved', 0)))
    print('[metric] 重定位目标核对（符号法）：total=%d ok=%d mismatch=%d unresolved=%d unaligned=%d'
          % (stats.get('rsite_total', 0), stats.get('rsite_ok', 0),
             stats.get('rsite_mismatch', 0), stats.get('rsite_unresolved', 0),
             stats.get('rsite_unaligned', 0)))
    for s in stats.get('rsite_mismatch_samples', [])[:8]:
        print('    [mismatch] %s off=%d orig=%s ours=%s (%s)'
              % (s['va'], s['off'], s['orig'], s['ours'], s['sym']))

    return stats, rows, detail


def flags_matrix_output_path():
    """Where --flags-matrix writes its report (never s4_baseline.json)."""
    if is_scoped_run():
        return OUT_JSON.parent / ('s4_scoped_%s_flags_matrix.json'
                                  % (SCOPED_OUTPUT or 'unknown'))
    return OUT_JSON.parent / 'flags_matrix.json'


def _flags_matrix(units, decomp_idx, mangled_map, base_idx, image_base, text, text_rva,
                  text_raw_size=None, args=None):
    """Calibrate CL flags: probe defaults vs the hypothesis set vs
    leave-one-out perturbations of the hypothesis. Ranks combos by L1."""
    combos = [('probe-defaults', PROBE_FLAGS), ('hypothesis', list(HYPOTHESIS_FLAGS))]
    for f in HYPOTHESIS_FLAGS:
        combos.append(('hypothesis-minus-' + f.lstrip('/'),
                       [x for x in HYPOTHESIS_FLAGS if x != f]))

    results = []
    for label, flags in combos:
        print('\n--- %s: %s ---' % (label, ' '.join(flags)))
        stats, _rows, _detail = compare_units(
            units, flags, decomp_idx, mangled_map,
            base_idx, image_base, text, text_rva, text_raw_size)
        results.append({'label': label, 'flags': flags, 'stats': stats})

    results.sort(key=lambda r: (-r['stats']['match_L1'],
                                -r['stats']['match_L1'] - r['stats']['partial']))
    print('\n=== flags matrix (sorted by L1) ===')
    for r in results:
        s = r['stats']
        print('%-28s L1 %3d | partial %3d | matched %3d/%3d' % (
            r['label'], s['match_L1'], s['partial'], s['matched'], s['symbols']))

    out = flags_matrix_output_path()
    # --flags-matrix is a measurement report, not a baseline write:
    # it must never open/overwrite OUT_JSON or its scoped baseline sibling.
    if getattr(args, 'no_write_baseline', False):
        print('flags matrix NOT written (--no-write-baseline): %s' % out)
        return None
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'generated_by': 'pipeline/compare_pal3.py',
                               'units': units, 'results': results},
                              indent=1, ensure_ascii=False), encoding='utf-8')
    print('matrix -> %s' % out)
    return None


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument('--census', default=str(CENSUS))
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--flags', default=None,
                    help='override CL flags, e.g. --flags "/TP /c /O2 /Gy"')
    ap.add_argument('--no-layout', action='store_true',
                    default=os.environ.get('PAL3_NO_LAYOUT') == '1',
                    help='skip the offline layout-diff classification line (#747); '
                         'also enabled by env PAL3_NO_LAYOUT=1 (cli.py match path)')
    ap.add_argument('--flags-matrix', action='store_true',
                    help='compile+compare a unit sample under probe defaults, '
                         'the hypothesis set, and leave-one-out perturbations; '
                         'ranks flag combos by L1 match rate')
    ap.add_argument('--no-write-baseline', action='store_true',
                    help='measure only: do not write s4_baseline.json (or the '
                         'scoped baseline output) or the --flags-matrix report; '
                         'diagnostic detail/registry are still written '
                         '(compat default: write baseline)')
    return ap


def write_baseline_output(path, payload, args):
    """Write the byte-match baseline unless --no-write-baseline is set.

    Default remains the historical write; the flag is a compatibility-period
    measure-only switch (the registry/detail side outputs are unaffected).
    Returns True when the file was written.
    """
    path = Path(path)
    if getattr(args, 'no_write_baseline', False):
        print('baseline NOT written (--no-write-baseline): %s' % path)
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=1, ensure_ascii=False))
    return True


def main():
    args = build_parser().parse_args()

    census_path = Path(args.census)
    if not census_path.exists():
        # Prerequisite guard: this used to die with a bare FileNotFoundError
        # traceback, and `cli.py match` (which must enforce the L1 ratchet)
        # would then report nothing useful about why.
        print('[ERROR] probe census not found: %s' % census_path, file=sys.stderr)
        print('  data/status/probe_census.json is produced by the S2 probe:', file=sys.stderr)
        print('      python pipeline/cli.py probe all', file=sys.stderr)
        print('  Refusing to run: byte-match L1 cannot be computed without the S2 list.',
              file=sys.stderr)
        sys.exit(2)
    try:
        census = json.loads(census_path.read_text(encoding='utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError) as e:
        print('[ERROR] probe census is unreadable/invalid: %s' % census_path, file=sys.stderr)
        print('  %s' % e, file=sys.stderr)
        print('  Re-run: python pipeline/cli.py probe all', file=sys.stderr)
        sys.exit(2)
    s2 = census.get('s2') if isinstance(census, dict) else None
    if not isinstance(s2, dict) or not isinstance(s2.get('results'), list):
        print('[ERROR] probe census has no usable s2.results list: %s' % census_path,
              file=sys.stderr)
        print('  Expected a census written by pipeline/probe_compile.py.', file=sys.stderr)
        print('  Re-run: python pipeline/cli.py probe all', file=sys.stderr)
        sys.exit(2)
    malformed = [i for i, r in enumerate(s2['results'])
                 if not isinstance(r, dict) or 'unit' not in r or 'status' not in r]
    if malformed:
        # Never silently skip an entry: a dropped S2-passing unit would silently
        # shrink the byte-match denominator and inflate the L1 rate.
        print('[ERROR] probe census has %d malformed s2.results entr(ies) (first idx %d): %s'
              % (len(malformed), malformed[0], census_path), file=sys.stderr)
        print('  Every entry needs "unit" and "status". Re-run: '
              'python pipeline/cli.py probe all', file=sys.stderr)
        sys.exit(2)
    passing = [r['unit'] for r in census['s2']['results'] if r['status'] == 'ok']
    if args.limit:
        passing = passing[:args.limit]
    print('S2-passing units: %d' % len(passing))

    decomp_idx = load_decomp_index()
    mangled_map, mangle_failed = build_mangled_map(decomp_idx)
    base_idx = build_basename_index(decomp_idx)
    print('decomp entries: %d | mangled methods: %d (mangle-fail %d) | unambiguous bases: %d'
          % (len(decomp_idx), len(mangled_map), mangle_failed, len(base_idx)))

    image_base, text, text_rva, text_raw_size = exe_text_image()
    print('exe .text: base 0x%X rva 0x%X captured %d bytes' % (image_base, text_rva, len(text)))

    if args.flags_matrix:
        sample = passing[:5] if args.limit == 0 else passing
        return _flags_matrix(sample, decomp_idx, mangled_map, base_idx,
                             image_base, text, text_rva, text_raw_size,
                             args=args)

    flags = args.flags.split() if args.flags else PROBE_FLAGS
    stats, rows, detail = compare_units(passing, flags, decomp_idx, mangled_map,
                                        base_idx, image_base, text, text_rva, text_raw_size)
    try:
        import pipeline.probe_compile as _pc772
        _pc772.keep_build_for_units(passing, flags)
    except Exception as _e772:
        print('[#772] match objs 留存失败（不改变判据）: %s' % str(_e772)[:120])

    total = stats['match_L1'] + stats['partial']
    if total:
        print('L1 rate over matched: %d/%d = %.1f%%'
              % (stats['match_L1'], total, 100.0 * stats['match_L1'] / total))

    # [O4 载体盘点 2026-11-22] expected_symbols(生成树 virtual ~Cls 的 VC6 确定性
    # 合成期望) × 实配对符号 → coverage 维度可见化(棘轮双账的 coverage 侧)。
    # unpaired ≠ 必然事故：S2 编译债单元的符号天然缺席（coverage 棘轮语义）。
    try:
        _exp_doc = json.loads((REPO / 'data' / 'status' / 'expected_symbols.json')
                              .read_text(encoding='utf-8'))
        _expected = []
        for _r in (_exp_doc.get('rows') or []):
            _expected.extend(_r.get('expected') or [])
        _paired_syms = {r.get('symbol') for r in rows}
        _ep = [s for s in _expected if s in _paired_syms]
        _un = [s for s in _expected if s not in _paired_syms]
        stats['carrier'] = {'expected': len(_expected), 'paired': len(_ep),
                            'unpaired': len(_un), 'unpaired_syms': _un[:24]}
        print('carrier inventory: expected=%d paired=%d unpaired=%d'
              % (len(_expected), len(_ep), len(_un)))
        _sus = stats.get('carrier_suspect_l1') or []
        if _sus:
            stats['carrier_suspect_l1_n'] = len(_sus)
            print('carrier suspect L1 (deleting 无槽证据——标准形 P0-1 静态锚定缺失): %d' % len(_sus))
            for _sr in _sus[:8]:
                print('  suspect: %s %s @%s' % (_sr['symbol'][:34], _sr['name'][:36], _sr['va']))
        for _s in _un[:12]:
            print('  carrier unpaired: %s' % _s)
    except (OSError, json.JSONDecodeError) as _ce:
        print('[carrier] expected_symbols.json 不可读——载体盘点跳过 (%s)' % str(_ce)[:60])

    # P0-3（多路分析，v2）：**三个生产写入点全部射程感知**
    # 射程写 s4_scoped_<name>{,_registry.jsonl,_diff_detail.json}，
    # 严禁写 s4_baseline.json / pal3_registry.jsonl / s4_diff_detail.json
    # （否则 stats.match_L1 从 86 骤降 => 棘轮误判 => 数据损坏）
    _sc = is_scoped_run()
    _tag = SCOPED_OUTPUT if _sc else None
    _base_p = Path(scoped_output_path()) if _sc else OUT_JSON
    _reg_p = (OUT_JSON.parent / ('s4_scoped_%s_registry.jsonl' % _tag)) if _sc else OUT_REG
    _det_p = (OUT_JSON.parent / ('s4_scoped_%s_diff_detail.json' % _tag)) if _sc \
             else (OUT_JSON.parent / 's4_diff_detail.json')
    if _sc:
        print('[S2] scoped match outputs -> %s / %s / %s' % (_base_p.name, _reg_p.name, _det_p.name))
    baseline_written = write_baseline_output(
        _base_p,
        {'generated_by': 'pipeline/compare_pal3.py', 'flags': flags,
         'stats': stats, 'rows': rows,
         'l1_identity': sorted(_L1_IDS)},   # [L1身份集 20261121] ratchet身份差分用
        args)
    with open(_reg_p, 'w') as f:
        for r in rows:
            f.write(json.dumps({'addr': r['va'], 'name': r['name'], 'file': r['file'],
                                'status': r['status'],
                                'match_pct': r.get('match_pct'),
                                'size': r.get('size')}, ensure_ascii=False) + '\n')
    if baseline_written:
        print('report -> %s' % _base_p)
    print('registry -> %s' % _reg_p)
    # [审计 C5 死功能激活 2026-11-22] cli.py 棘轮身份差分读 s4_l1_identity_cur.json
    #   ——此前全仓无写入点(有读无写), 差分恒静默。compare 侧是唯一权威产物方。
    if not _sc:
        (OUT_JSON.parent / 's4_l1_identity_cur.json').write_text(
            json.dumps(sorted(_L1_IDS), ensure_ascii=False, indent=0),
            encoding='utf-8')
    # [#772] 把当次 obj 留存 manifest 回填到 diff detail：partial 可反查 obj 复算 comp_hex。
    _man_hdr = {}
    try:
        if os.environ.get('PAL3_KEEP_OBJS', '1') == '0':
            raise OSError('PAL3_KEEP_OBJS=0：不附 manifest（HEAD 等价）')
        _idx = json.loads((OUT_JSON.parent / 'match_objs' / 'index.json').read_text(encoding='utf-8'))
        _latest = _idx.get('latest') or {}
        if _latest.get('manifest') and os.path.exists(_latest['manifest']):
            _mp = json.loads(open(_latest['manifest'], encoding='utf-8').read())
            _u2sha = {u.get('unit'): u.get('obj_sha256') for u in (_mp.get('units') or [])}
            for _unit, _rows in detail.items():
                for _r in _rows:
                    _r['obj_sha256'] = _u2sha.get(_unit)
                    try:
                        _r['comp_hex_sha256'] = hashlib.sha256(
                            bytes.fromhex(_r.get('comp_hex') or '')).hexdigest()
                    except ValueError:
                        _r['comp_hex_sha256'] = None
            _man_hdr = {'build_id': _mp.get('build_id'),
                         'manifest_path': _latest['manifest'],
                         'obj_dir': _mp.get('obj_dir')}
    except (OSError, ValueError, json.JSONDecodeError) as _e772:
        print('[#772] manifest 未回填（不改变判据）: %s' % str(_e772)[:120])
    _detail_out = _det_p
    _detail_out.write_text(json.dumps(
        {'generated_by': 'pipeline/compare_pal3.py (ROI-1 byte-diff detail)',
         'flags': flags, 'l1': stats['match_L1'], 'partial': stats['partial'],
         **_man_hdr, 'units': detail}, indent=1, ensure_ascii=False))
    print('diff detail -> %s (%d partial rows in %d units)'
          % (_detail_out, sum(len(v) for v in detail.values()), len(detail)))
    if not getattr(args, 'no_layout', False) and detail:
        try:
            from tools.layout_diff_classify import classify_units, fmt_stats
            _ld = classify_units(detail)
            print(fmt_stats(_ld['stats'], _ld['items']))
        except Exception as _le:  # 分类失败不得影响 match 判据/退出码
            print('[LayoutDiff] skipped: %s' % str(_le)[:120])
    # [V5 汇编差分 2026-12-04] 只读展示：tools/asm_v5_diff.py 的最近一次结果。
    #   match 本身不重跑 V5（要编译+objdump，慢且只覆盖有真值的单元），
    #   因此这里只把已有结果打一行；没有结果时打 NOT_AVAILABLE，不影响退出码。
    try:
        _v5 = OUT_JSON.parent / 'asm_diff_latest.json'
        if _v5.exists():
            import json as _json
            _d = _json.loads(_v5.read_text(encoding='utf-8'))
            _s = _d.get('stats', {})
            print('[AsmDiff] unit=%s same=%s reloc_only=%s diff=%s missing=%s'
                  % (_d.get('unit', '?'), _s.get('same', 0), _s.get('reloc_only', 0),
                     _s.get('diff', 0), _s.get('missing', 0)))
            print('[AsmDiff] 口径：V5 指令序列（含 reloc 归一），来源 %s；'
                  '与 L1 同批次才可比' % _d.get('cod', '?'))
        else:
            print('[AsmDiff] NOT_AVAILABLE（先跑 python3 pipeline/cli.py asm-diff）')
    except Exception as _e:  # noqa: BLE001 展示层，失败不改变 match 判据
        print('[AsmDiff] NOT_AVAILABLE（%s）' % _e)


if __name__ == '__main__':
    main()



