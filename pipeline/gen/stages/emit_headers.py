#!/usr/bin/env python3
"""
Generate C++ header files from IDB struct export + IDA function signatures.

For each class, generates include/pal3/gen/<ClassName>.h containing:
  - Base class inheritance
  - Data members with correct types and offsets (as comments)
  - Method declarations from IDA decomp signatures

Sources:
  - asm/pal3/ida_structs.json: struct/enum definitions (exported from IDB)
  - asm/pal3/decomp/*.json: method signatures
  - data/annotations/: field name overrides and template mappings

NO raw PDB data is read. The IDB export is the single source of truth.
"""

from annotation_view import base_names as _base_names, base_entries as _base_entries, sm_text, struct_by_class as _struct_by_class
import json
import time
import os
import re

import sys
from collections import defaultdict
from pathlib import Path

from pipeline.gen.stages.scope_tree import ScopeTree
from pipeline.gen.type_registry import TypeRegistry
from pipeline.gen.registry import method_signature as _reg_method_signature
from pipeline.gen.stages.collect import get_class_dir
from tools.format_non_slot_decl import format_non_slot_decl as _format_non_slot_decl

# [#585] 槽名映射：A/B 取 #584 映射名；C 按 missing 给结构位名
_SLOT_MAP_CACHE = None
def _slot_name_map():
    global _SLOT_MAP_CACHE
    if _SLOT_MAP_CACHE is not None:
        return _SLOT_MAP_CACHE
    by_addr, by_cls = {}, {}
    try:
        import json as _j, os as _o
        _root = _o.path.dirname(_o.path.dirname(_o.path.dirname(_o.path.dirname(__file__))))
        _d = _j.load(open(_o.path.join(_root, 'data', 'status', 'vtable_slot_naming.json'), encoding='utf-8'))
        for _r in _d.get('rows') or []:
            _a = str(_r.get('slot_addr') or '').lower()
            _c = str(_r.get('class') or '').lower()
            if _a:
                by_addr.setdefault(_a, _r)
                by_cls.setdefault((_c, _a), _r)
    except Exception:
        pass
    _SLOT_MAP_CACHE = (by_cls, by_addr)
    return _SLOT_MAP_CACHE

def _mapped_slot_row(cls_name, slot_addr):
    _by_cls, _by_addr = _slot_name_map()
    _a = str(slot_addr or '').lower()
    return _by_cls.get((str(cls_name).lower(), _a)) or _by_addr.get(_a)

def _mapped_slot_name(cls_name, slot_addr, slot_index):
    _r = _mapped_slot_row(cls_name, slot_addr)
    if not _r:
        return None
    if _r.get('grade') in ('A', 'B') and _r.get('name'):
        return _r.get('name')
    _miss = str(_r.get('missing') or 'c_grade')
    _tag = {'crt_error_stub': '_purevi', 'iat_import_jump': '_import', 'this_adjust_entry': '_adjustor'}.get(_miss, '_unnamed')
    return '%s_%d' % (_tag, int(slot_index))

def _slot_key(addr):
    """归一成方法循环使用的 '%08x' 键。"""
    try:
        return '%08x' % int(str(addr), 16)
    except Exception:
        return str(addr).lower()


def _should_skip_inherited_slot(has_methods, slot_addr, method_addrs):
    """[#717] 继承槽判定：本类 methods 非空且该槽地址不在其中 ⇒ 不发 virtual 声明。

    - 本类 methods 为空（注解未建模）⇒ 保留兜底命名（现状），不跳；
    - 本类 methods 含该地址 ⇒ 本类真覆写/自有，发声明；
    - 本类 methods 非空但不含该地址 ⇒ 继承槽，靠基类声明，跳过。
    """
    if not has_methods:
        return False
    try:
        a = int(str(slot_addr), 16)
    except (ValueError, TypeError):
        return False
    for k in method_addrs or ():
        try:
            if int(str(k), 16) == a:
                return False
        except (ValueError, TypeError):
            continue
    return True

  # G1b 格式函数(20用例钉死)

# [#366] _ns_udts.h 内联 union/struct 的「按值引用」判定——唯一实现。
# 病灶: 旧内联正则只认 `Type name;`，漏掉 `Type name[2];`/`Type name[2][3];`
#  ⇒ 该块被误判为「自含块」排在 byval include 之前 ⇒ C2079 未定义类型。
# 这里把「按值声明」统一成数组感知的形态，两处（byval 类型收集 / 块依赖判定）共用。
_BYVAL_DECL_RE = re.compile(
    r'^\s*(?:const\s+)?([A-Za-z_]\w*)\s+[A-Za-z_]\w*\s*(?:\[[^\]]*\])*\s*;')


def _byval_decl_types(lines, primitives):
    """从文本行里提取按值声明的基础类型（数组感知），排除内建类型。"""
    out = set()
    for ln in lines:
        m = _BYVAL_DECL_RE.match(ln)
        if m and m.group(1) not in primitives:
            out.add(m.group(1))
    return out


def _block_depends_byval(block, byval_needed):
    """块内是否按值引用 byval_needed 中的类型（数组感知）。"""
    for ln in block:
        m = _BYVAL_DECL_RE.match(ln)
        if m and m.group(1) in byval_needed:
            return True
    return False


# Module-level cache for _scalar_dtor detection (populated lazily)
_scalar_dtor_classes = None

# [Windows API 宏冲突 2026-11-15] 方法名与 Windows API 宏同名 → 头顶部 #undef 卫兵
# (主循环与 G1b 段共用; 提升到模块级避免两处定义漂移)
_MACRO_CONFLICT_NAMES = {'CreateDialog', 'CreateWindow', 'DestroyWindow',
                         'LoadMenu', 'LoadBitmap', 'LoadImage', 'LoadCursor',
                         'PostMessage', 'SendMessage', 'DefWindowProc'}

# [G1b 槽地址全局集 2026-11-15] 全语料 vtable 槽地址——槽函数由归属类槽路径声明,
# 派生类继承同名同址函数不得再声明(重复声明=返回型漂移→C2555 大面积事故根因)
_global_slot_addr_cache = None

# [#347] vfptr-slot 静态化成员定义登记: cls -> set((decl_type, member_name))
_VFPTR_STATIC_DEFS = {}


def _vfptr_static_record(cls, decl_type, name):
    _VFPTR_STATIC_DEFS.setdefault(cls, set()).add((str(decl_type).strip(), str(name).strip()))


def render_vfptr_static_defs():
    """[#347] 为 vfptr-slot 静态化成员发射文件作用域定义（static 成员无定义 => LNK2001）。

    输入 = 本轮 header 生成时登记的表；输出 = globals.cpp 尾部追加的行。
    只覆盖**由本生成器改写成 static 的成员**；SDK 头自带的 dllimport 静态成员不在此列。
    """
    if not _VFPTR_STATIC_DEFS:
        return []
    out = ['', '// [#347] vfptr-slot static member definitions (declared static in class headers)']
    for cls in sorted(_VFPTR_STATIC_DEFS):
        _sub = get_class_dir(cls)
        out.append('#include "%s/%s.h"' % (_sub, cls))
    for cls in sorted(_VFPTR_STATIC_DEFS):
        for _typ, _name in sorted(_VFPTR_STATIC_DEFS[cls]):
            out.append('%s %s::%s = 0;' % (_typ, cls, _name))
    return out


def _global_vtable_slot_addrs():
    global _global_slot_addr_cache
    if _global_slot_addr_cache is None:
        import glob as _glob
        _s = set()
        _base = _annview.structs_dir()
        for _p in _glob.glob(os.path.join(_base, '*.json')):
            try:
                _d = json.load(open(_p, encoding='utf-8'))
            except Exception:
                continue
            for _vt in (_d.get('vtables') or []):
                for _sl in (_vt.get('slots') or []):
                    _a = _sl.get('addr')
                    if _a:
                        try:
                            _s.add(int(_a, 16))
                        except Exception:
                            pass
        _global_slot_addr_cache = _s
    return _global_slot_addr_cache


_imported_slot_addr_cache = None

def _imported_slot_addrs():
    """[导入引擎接口族 2026-11-19] imported_dll=true 类的 methods 地址集。

    证据链: gbengine.dll 导出 ?Push@gbMatrixStack@@QAEXXZ(QAEX=成员 __thiscall)
    + ECX 装载(call dword ptr [0x56a578]) → IAT 槽=dllimport 调用的链接器产物,
    非源实体 ⇒ globals.h extern / globals.cpp 定义双跳过(类头
    include/gbengine/gbMatrixStack.h 已声明成员; 11-18"函数指针表"保留裁定被
    导出表证据推翻)。"""
    global _imported_slot_addr_cache
    if _imported_slot_addr_cache is None:
        # [#210 单一真值] imported_dll 类的方法地址集由 store.plan 汇总，
        # 不在两个模块各扫一遍 structs/。
        try:
            from data import store as _store_imp
        except ImportError:
            from pipeline.gen.data import store as _store_imp
        _imported_slot_addr_cache = set(_store_imp.plan.imported_method_addrs())
    return _imported_slot_addr_cache


# [C2501 修 2026-10-19·P2] 合成名→具名顶替映射（渲染层型名置换）
# 机理：export 跳过合成名（task-8 ✓）但成员型仍引旧名 ⇒ C2501 'missing storage-class'
# ×1534 ✗✗ 顶替半闭环——渲染层置换：_inline_X → 具名替身（_origin 源 ✓ 前缀容错）。
_SUPERSEDE_MAP = None


def _get_supersede_map():
    """合成名→具名替身映射（annotation _origin 注记源 ✓ codegen 读注解=已声明例外）。"""
    global _SUPERSEDE_MAP
    if _SUPERSEDE_MAP is None:
        _SUPERSEDE_MAP = {}
        try:
            for _p, _d in _annview.iter_structs(None):
                _orig = str(_d.get('_origin') or '')
                _m = re.search(r'原合成名 ((?:_inline_\S+?|\S+?::\$\S+?))(?=[\s。；;，、）)]|$)', _orig)
                if _m and _d.get('name'):
                    _SUPERSEDE_MAP[_m.group(1)] = _d['name']
                    _SUPERSEDE_MAP[_m.group(1).replace('::$', '__$')] = _d['name']
                    # [C2501 修·基名坍缩] `_inline_X::$hash` 键 ⇒ 亦立 `_inline_X` 基名键
                    # （_origin 只记 hash 形 ✗ 基名形（无 hash）引用于成员型 ⇒ 须坍缩映射 ✓）
                    _base = re.sub(r'::\$[0-9A-Fa-f]+$', '', _m.group(1))
                    _base = re.sub(r'__\$[0-9A-Fa-f]+$', '', _base)
                    if _base and _base not in _SUPERSEDE_MAP:
                        _SUPERSEDE_MAP[_base] = _d['name']
        except Exception:
            pass
    return _SUPERSEDE_MAP


def _supersede_type_name(t):
    """型名顶替（纯函数形）：合成名 → 具名替身（精确+前缀容错）。"""
    if not t:
        return t
    _m = _get_supersede_map()
    _tn = t.replace('::$', '__$')
    if _tn in _m:
        return _m[_tn]
    for _k, _v in _m.items():
        if _tn.startswith(_k.replace('::$', '__$')):
            return _v
    return t


# [C2011 修 2026-10-19·P0-A] ns-decl 声明唯一化登记表（跨头共享）
# 机理：hoist 每头各插同型 decl ⇒ 双头同 TU include ⇒ 'union _inline_X' C2011
# type redefinition ×2081 ✗✗ —— 声明层去重：登记表+共享头（_ns_udts.h）。
_NS_DECL_REGISTRY = {}   # type_name -> (decl_lines, member_line_form)
_NS_REGISTERED_BLOCKS = set()  # [P0-A 修 2026-10-19·更优案] 注册侧块去重（纵深防御）

# [S1 裁决队列 2026-11-24·用户批准② 对抗复核v2] 类型解析失败 fail-loud——
#   未知名禁止静默 class 前置(静默降级公理); 落盘 data/status/adjudication_queue.json
_ADJUDICATION_QUEUE = {}   # name -> {'first_seen_in': cls, 'samples': [sig...]}


def _adjudicate_type(name, cls_name, sample=''):
    _q = _ADJUDICATION_QUEUE.setdefault(name, {'first_seen_in': cls_name, 'samples': []})
    if sample and sample not in _q['samples'] and len(_q['samples']) < 3:
        _q['samples'].append(sample[:120])
    return False


def named_udt_scope_form(type_name, kind, member_name, body_lines):
    """命名内联 UDT 的命名空间作用域提升形（纯函数，R15 单测点）→ (ns_lines, member_line)。

    病灶（2026-10-16 C2228×15）：decomp 局部声明用 IDA 合成名 `union _inline_tagCam_yaw`
    （TU 全局作用域），而发射把同名 UDT **嵌套在类内** ⇒ 跨 TU 裸名解析失败（C2228/C2059）。
    修法=定义提升到命名空间作用域（布局不变等价变换）：类前出 `union _inline_X {…};`
    类内成员改引用 `union _inline_X name;`。仅 `_inline_*` 合法标识符形可提升；
    `Cls::$123` 等合成名/普通类型名维持原渲染（最小 churn）。

    返回 (None, None) 表示不适用（调用方回退现行类内渲染）。
    """
    if not type_name or not type_name.startswith('_inline_'):
        return None, None
    if '::' in type_name or '$' in type_name or not type_name.replace('_', '').isalnum():
        return None, None
    if kind not in ('union', 'struct'):
        return None, None
    ns = ['%s %s {' % (kind, type_name)]
    ns.extend(body_lines)
    ns.append('};')
    member = '%s %s %s;' % (kind, type_name, member_name)
    return ns, member


def hoist_udt_block(block_lines, member_name, cls_name=None):
    """类内命名 UDT 块文本 ⇒ (命名空间 decl 行, 成员行)（纯函数，R15 单测点）。

    输入为发射器产出的类内块（首行 `    <kind> <name>{ // +0x..`，尾行 `    } member;`）。
    布局不变等价变换：body 缩进 8→4，定义包 #pragma pack(push,1)/pop（打包尺寸语义随行）。
    未命名块返回 (None, None)——调用方维持原渲染。
    """
    if not block_lines or len(block_lines) < 3:
        return None, None
    m = re.match(r'^\s+(union|struct)\s+(\S+)\s*\{', block_lines[0])
    if not m:
        return None, None
    kind, type_name = m.group(1), m.group(2)
    body = [re.sub(r'^        ', '    ', l) for l in block_lines[1:-1]]
    ns, member = named_udt_scope_form(type_name, kind, member_name, body)
    if ns is None:
        return None, None
    fwd = []
    # 自引用（body 含本类指针）⇒ hoist 到类前后向引用断裂（2026-10-16 全树 L76 误伤
    # 实锤：`PalScript *` 在 class PalScript 前未声明 ⇒ C2143/C2501 ×140 单元）⇒ 补前向声明
    if cls_name and re.search(r'\b%s\s*\*' % re.escape(cls_name), '\n'.join(body)):
        fwd = ['class %s;' % cls_name]
    return (['#pragma pack(push,1)'] + fwd + ns + ['#pragma pack(pop)'],
            '    ' + member)

def _get_scalar_dtor_classes():
    """Detect classes with _scalar_dtor.

    S0（2026-10-09）：改读缓存 —— 原为扫描 decomp 目录，射程 export 会让输入从全量
    坍缩到 1，导致大量类被误判为「无 _scalar_dtor」，漏插 virtual ~Cls()，
    编译器不发 ??_G，match 匹配不到该符号，L1 静默丢失。
    """
    # S0 修复（对抗复核实证）：原写法 `_scalar_dtor_classes = set()` 后再
    # `return load_header_facts()[...]` 会把模块级缓存**清空为 set()**，
    # 而守卫 `is not None` 对空 set 也为真 ⇒ 第二次调用起永久返回空集
    # ⇒ 30 个生成头丢虚析构（比 v1 缺陷更严重）。正确做法：结果写回模块变量。
    global _scalar_dtor_classes
    if _scalar_dtor_classes is not None:
        return _scalar_dtor_classes
    _scalar_dtor_classes = set(load_header_facts()['scalar_dtor_classes'])
    return _scalar_dtor_classes


def _get_scalar_dtor_classes_scan_impl():
    """S0 前的原扫描实现，保留备查（等价性对照用）。"""
    decomp_dir = PROJECT_ROOT / "asm" / "pal3" / "decomp"
    if not decomp_dir.exists():
        return _scalar_dtor_classes
    for f in sorted(decomp_dir.glob("*.json")):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except:
            continue
        name = d.get('name', '')
        if '::' not in name:
            continue
        cls = name.split('::')[0]
        method = name.split('::', 1)[1].split('(')[0]
        # 【2026-09-15 修】Hex-Rays 的**反引号特名**必须先归一化，否则漏判：
        #   `` `scalar deleting destructor' `` → `_scalar_dtor`
        #   `` `vector deleting destructor' `` → `_vector_dtor`
        # 为什么必须做：`collect.py` 的跳过判据、以及本函数下游的
        # `if cls_name in _get_scalar_dtor_classes() and not _has_dtor:
        #      lines.append("virtual ~%s() {}")` 都依赖这个判定。
        # 漏判的后果（实测）：该类的**显式非虚析构**保留 ⇒ 编译器**不发射 `??_G`**
        #   ⇒ `match` 匹配不到该符号 ⇒ **该类的 L1（字节全同函数）丢失**。
        # 实例：`UIStatic`（其 vtable 槽 5 = 0x004407A0 `` UIStatic::`scalar deleting destructor' ``；
        #   生成头里却是 `~UIStatic();` 非虚 ⇒ 无 `??_G`）。
        from pipeline.gen.normalization import normalize_dtor_name as _ndn_h
        method = _ndn_h(method)  # 单点律收编
        method = re.sub(r'`?\s*vector deleting destructor\s*\'?', '_vector_dtor', method).strip()
        if '_scalar_dtor' in method or '_vector_dtor' in method or method.startswith('_sdtor'):
            _scalar_dtor_classes.add(cls)
    return _scalar_dtor_classes


# Module-level cache for underscore-to-bare typedef aliases (populated lazily)
_underscore_aliases = None  # dict: '_Texture_Info' -> 'Texture_Info', etc.
# [S6 退役 2026-11-24·用户批准③] _UNDERSCORE_TYPES 白名单退役——23 名全有
#   注解 json(注解所有权判真), 2 死条目实锤名单漂移; '_' 一刀切同步退役,
#   判据=should_skip_class 数据驱动。

def _get_underscore_aliases():
    """Detect _X -> X typedef aliases from decomp filename/signal evidence.

    In MSVC 6.0 projects, internal types often carry an underscore prefix
    (e.g. struct _Texture_Info) with a project-level typedef to the bare
    name (typedef _Texture_Info Texture_Info).  The decomp export uses the
    bare name because Hex-Rays resolves the typedef.  We need to emit the
    typedef in the generated header so the code compiles with the same
    naming convention as the original project.
    """
    # S0 修复：同上 —— 结果必须写回模块变量，否则第二次调用起返回空 dict
    global _underscore_aliases
    if _underscore_aliases is not None:
        return _underscore_aliases
    _underscore_aliases = dict(load_header_facts()['underscore_aliases'])
    return _underscore_aliases


def _get_underscore_aliases_scan_impl():
    """S0 前的原扫描实现，保留备查。"""
    ida_structs_file = PROJECT_ROOT / "asm" / "pal3" / "ida_structs.json"
    if not ida_structs_file.exists():
        return _underscore_aliases
    try:
        ida = json.load(open(ida_structs_file, encoding='utf-8'))
    except:
        return _underscore_aliases
    decomp_dir = PROJECT_ROOT / "asm" / "pal3" / "decomp"
    if not decomp_dir.exists():
        return _underscore_aliases
    # Collect bare names from decomp filenames: "Texture_Info_CalculateUV..." -> "Texture_Info"
    bare_in_decomp = set()
    for f in decomp_dir.glob("*.json"):
        fname = f.stem  # e.g. "Texture_Info_CalculateUVint_0053fcf0"
        parts = fname.split('_')
        # Try progressively longer prefixes as the class name
        for i in range(1, min(5, len(parts))):
            candidate = '_'.join(parts[:i])
            if candidate and len(candidate) >= 3:
                bare_in_decomp.add(candidate)
    # Match: for each _-prefixed type in ida_structs, check if bare name appears in decomp
    for type_name in ida:
        if not type_name.startswith('_') or len(type_name) < 4:
            continue
        bare = type_name[1:]  # strip leading underscore
        if bare in bare_in_decomp:
            # Verify it's not a system type (would be blocked by SKIP_PREFIXES)
            if not should_skip_class(type_name):
                _underscore_aliases[type_name] = bare
    return _underscore_aliases


PIPELINE_ROOT = Path(__file__).parent.parent.parent  # pipeline/
PROJECT_ROOT = PIPELINE_ROOT.parent

# 2026-09-20 审计 P1-5：注解直读的**单一读点**。
# 别名用 `_annview`（**不是 `_av`**）：本文件多处函数体内曾有 `import ... as _av`
# 形式的局部导入，会使 `_av` 变成**函数局部名**并遮蔽模块级别名 ⇒ 在函数内更早的位置
# 引用它就会 `UnboundLocalError`（2026-09-20 实测：该错误被 `except Exception: pass`
# 静默吞掉，导致 635 个类的 known_members 覆盖整体失效）。
try:
    import annotation_view as _annview
except ImportError:
    from pipeline.gen import annotation_view as _annview
IDA_STRUCTS_FILE = PROJECT_ROOT / "asm" / "pal3" / "ida_structs.json"
DECOMP_DIR = PROJECT_ROOT / "asm" / "pal3" / "decomp"
OUTPUT_DIR = PROJECT_ROOT / "pal3" / "src"
OVERRIDES_DIR = PROJECT_ROOT / "include" / "pal3" / "overrides"

def _is_enum_header(path, inner):
    """纯函数：头文件内容里是否真的定义了 `enum <inner>`（P0 2026-11-30）。"""
    try:
        txt = path.read_text(encoding='utf-8', errors='replace')
    except Exception:
        return False
    return re.search(r'^\s*(?:typedef\s+)?enum\s+%s\b' % re.escape(inner), txt, re.M) is not None


def _dedupe_header_paths(paths):
    """纯函数：按出现顺序去重 include 的真实头路径。"""
    seen = set()
    out = []
    for p in paths:
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


# ---------------------------------------------------------------------------
# S0：decomp 派生的头决策事实缓存
# ---------------------------------------------------------------------------
# 动机（对抗复核实证 2026-10-09）：本模块有 **4 条** decomp 依赖会「决定头内容」：
#   1) _get_scalar_dtor_classes()  虚析构判定（漏判 => 不发 ??_G => L1 静默丢）
#   2) _get_underscore_aliases()  _X->X typedef 别名
#   3) :2386 虚析构注入的独立复算路径
#   4) _referenced_identifiers() -> _forced_global_entries() 「全局须定义」
# 射程 export 只写 1 个 decomp JSON 会让这 4 条的输入从全量坍缩 => 头决策被污染。
# => 物化成缓存（随全量 export 刷新），本模块改读缓存，与「当前 decomp 目录有几个文件」解耦。
_HEADER_FACTS_PATH = PROJECT_ROOT / "data" / "status" / "_decomp_derived_header_facts.json"


def save_header_facts(facts, path=None):
    """物化 decomp 派生的头决策事实（随全量 export 刷新）。

    facts: {'scalar_dtor_classes': set[str], 'underscore_aliases': dict[str,str],
            'forced_global_names': set[str], 'vptr_inject_classes': set[str]}
    落盘为确定性 JSON（set 排序 + sort_keys）=> 可 diff、可复现。
    """
    p = Path(path) if path else _HEADER_FACTS_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({
        'scalar_dtor_classes': sorted(facts['scalar_dtor_classes']),
        'underscore_aliases': facts['underscore_aliases'],
        'forced_global_names': sorted(facts['forced_global_names']),
        'vptr_inject_classes': sorted(facts['vptr_inject_classes']),
    }, indent=2, sort_keys=True), encoding='utf-8')


def load_header_facts(path=None):
    """读缓存。缺失时**报错退出，不静默回退到目录扫描**。

    回退会掩盖 v1 缺陷：射程 export 只写 1 个 decomp JSON 时，目录扫描会从全量
    坍缩到 1，头决策被污染且无任何告警。
    """
    p = Path(path) if path else _HEADER_FACTS_PATH
    if not p.exists():
        raise RuntimeError(
            '缺少 %s —— 请先跑全量 export 生成缓存（S0）。'
            '禁止回退到 decomp 目录扫描：会让射程 export 污染头决策。' % p)
    d = json.loads(p.read_text(encoding='utf-8'))
    return {
        'scalar_dtor_classes': set(d['scalar_dtor_classes']),
        'underscore_aliases': d['underscore_aliases'],
        'forced_global_names': set(d['forced_global_names']),
        'vptr_inject_classes': set(d['vptr_inject_classes']),
    }


_ida_structs_cache = None  # ida_structs.json (export output, primary source)


def _annotation_global_map():
    """[#689] globals 唯一来源=注解：地址键 → {name,type}（skip/exclude 除外）。

    合成机制退役后，globals.h / globals.cpp 只从 data/annotations/globals.json 出发；
    导出的 _globals 不再直接定义全局。init 仍按地址从 PE/CRT 读取。
    """
    import json as _json689
    path = Path(_annview.annotation_json_path('globals.json'))
    out = {}
    if not path.exists():
        return out
    try:
        raw = _json689.loads(path.read_text(encoding='utf-8'))
    except Exception:
        return out
    for k, v in raw.items():
        if not isinstance(v, dict):
            continue
        typ = v.get('type') or v.get('orig_type')
        nm = v.get('name')
        if not typ or typ in ('skip', 'exclude') or not nm:
            continue
        try:
            ak = '0x%08x' % int(k, 16)
        except Exception:
            continue
        out[ak] = {'name': nm, 'type': typ,
                   'orig_type': v.get('orig_type') or ''}
    # [#689] 注解定「哪些全局存在」，类型优先沿用导出层（与合成退役前文本同型），
    # 导出层缺型/为 skip 时回落到注解型。
    try:
        _exp = _get_ida_structs().get('_globals', {}) or {}
    except Exception:
        _exp = {}
    for _k, _v in _exp.items():
        if not isinstance(_v, dict):
            continue
        _t = str(_v.get('type') or '')
        _ak = '0x%08x' % int(_k, 16)
        if _ak not in out:
            continue
        if _t and _t not in ('skip', 'exclude'):
            out[_ak]['type'] = _t
        else:
            _ot = out[_ak].pop('orig_type', '') or ''
            if _ot:
                out[_ak]['type'] = _ot
    return out

def _get_ida_structs():
    global _ida_structs_cache
    if _ida_structs_cache is not None:
        return _ida_structs_cache
    if IDA_STRUCTS_FILE.exists():
        with open(IDA_STRUCTS_FILE, encoding='utf-8') as f:
            _ida_structs_cache = json.load(f)
    else:
        _ida_structs_cache = {}
    return _ida_structs_cache


# [P3b 别名语义 2026-11-24·用户批准重设计] 标量名唯一来源 = type_aliases.json
#   (POD 扫描启发式已退役——启发式=静默降级温床; N16 门强制 base+evidence)。
# 事故复盘：原实现依赖类处理顺序（P<UIScene 才能排除），且 `_tail_000` 过滤把
# 「唯一成员是合成尾」的4字节类误判为零成员 → 67个typedef，其中19个注解层有methods
# （UISystem/UIManager/SoundSystem/Parent_Data…真类）→ C2371×1147 + 语义破坏。
def _system_type_names():
    """[系统库标记统一消费 2026-11-24 用户裁定] domain_exclude.json types 段
    (系统库名单+前缀)——export/下游头生成统一消费同一标记。"""
    global _system_type_names_cache
    if _system_type_names_cache is not None:
        return _system_type_names_cache
    # [#210 单一真值] 名单/前缀由 data.py 的 store.plan 提供，本模块不再直读文件。
    try:
        from data import store as _store_st
    except ImportError:
        from pipeline.gen.data import store as _store_st
    _names, _prefs = _store_st.plan.system_type_rule()
    _system_type_names_cache = (_names, _prefs)
    return _names, _prefs


_system_type_names_cache = None


def _is_system_type(name):
    _names, _prefs = _system_type_names()
    if name in _names:
        return True
    for _p in _prefs:
        if name.startswith(_p):
            return True
    return False


# [P3b 2026-11-24] _RAW_SLOT_RE/_pod_scalar_names/_pod_has_real_definition 全退役
#   ——POD 扫描判据(启发式)整体废除, 标量名唯一通道 = type_aliases.json。
#   原 6 个消费点(免 class 前置/参数分类)语义等价迁移: "别名表已有名"。

_SCALAR_ALIAS_CACHE = None

_TYPE_REGISTRY_CACHE = None


def get_type_registry():
    """TypeRegistry 进程级单例(P3a 四消费面共用; main() 以 class_roots 重建)。"""
    global _TYPE_REGISTRY_CACHE
    if _TYPE_REGISTRY_CACHE is None:
        try:
            _ida_g = _get_ida_structs() or {}
        except Exception:
            _ida_g = {}
        _TYPE_REGISTRY_CACHE = TypeRegistry.build(PROJECT_ROOT, ida_enums=_ida_g.get('_enums', {}))
    return _TYPE_REGISTRY_CACHE


def _set_type_registry(reg):
    """main() 构建版(含 class_roots)回填单例——P-A5 教训: 函数内裸赋值是局部绑定。"""
    global _TYPE_REGISTRY_CACHE
    _TYPE_REGISTRY_CACHE = reg


def _scalar_alias_names():
    """type_aliases.json 显式别名集(scalar_typedefs.h 唯一写入源)。"""
    global _SCALAR_ALIAS_CACHE
    if _SCALAR_ALIAS_CACHE is None:
        try:
            with open(_annview.annotation_json_path('type_aliases.json'),
                      encoding='utf-8') as _f:
                import json as _j
                _d = _j.load(_f)
            _SCALAR_ALIAS_CACHE = set(k for k in (_d.get('aliases') or {})
                                      if not k.startswith('_'))
        except Exception:
            _SCALAR_ALIAS_CACHE = set()
    return _SCALAR_ALIAS_CACHE


# SDK 类型尺寸（`data/annotations/sdk_types.json`）。
#
# 为什么需要单独一源：`_estimate_member_size` 原先只查 ida_structs.json，
# 而 SDK 类型（`tagRECT` / `tagPOINT` / `_D3DFORMAT` …）**不在** ida_structs 里
# —— 它们由 sdk_types.json 定义（`apply_annotations.py` 的 2b 步消费）。
# 实测：`tagRECT` 在 sdk_types 里 `binary_size=16`，在 ida_structs 里**不存在**，
# 于是 UIWnd 的 `m_rect` 被估成 4 字节、生成头出现错误的 `_gap_014[12]`。
# 2026-09-15 由独立复核 `761ba967` 指出（其 F1），captain 定位到具体缺口。
#
# 本缓存只用于**尺寸估计**，不参与类型发射 ⇒ 修复风险局部化。
_sdk_type_sizes_cache = None

def _get_sdk_type_sizes():
    """返回 {类型名: 字节数}，来源 data/annotations/sdk_types.json。"""
    global _sdk_type_sizes_cache
    if _sdk_type_sizes_cache is not None:
        return _sdk_type_sizes_cache
    out = {}
    # P1-5（第九批）：路径收敛到单一读点；**精确 try 保持原样**（不换成宽捕获原语）
    path = _annview.annotation_json_path('sdk_types.json')
    if os.path.exists(path):
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
            # 兼容 list-of-dict 与 dict 两种形态
            entries = data if isinstance(data, list) else list(data.values())
            for e in entries:
                if not isinstance(e, dict):
                    continue
                nm = e.get('name')
                sz = e.get('binary_size') or e.get('size')
                if nm and isinstance(sz, int) and sz > 0:
                    out[nm] = sz
        except (OSError, json.JSONDecodeError, TypeError):
            out = {}
    _sdk_type_sizes_cache = out
    return out

_header_errors = []
_GLOB_ARRAY_FIX = {}
# [S5 退役 2026-11-24] ORDINAL_MAP/_resolve_ordinal_type 退役——#ordinal 形引用全库=0
#   (apply 程序化 tinfo/DAG 化后消亡), 死码删除(双重定义实锤)。


def _sanitize_filename(name):
    """Sanitize a C++ type name for use as a cross-platform filename."""
    name = name.replace('<', '_').replace('>', '_')
    name = name.replace(':', '_').replace('"', '_')
    name = name.replace('?', '_').replace('*', '_')
    name = name.replace('|', '_').replace('\\', '_').replace('/', '_')
    # Template argument lists introduce commas/spaces/parens — all illegal
    # (and colliding) in filenames; both the file and its #include refs go
    # through here so they stay consistent.
    name = name.replace(',', '_').replace(' ', '_')
    name = name.replace('(', '_').replace(')', '_')
    return name


# [hexrays-only volatile 2026-12-31] 26 个全局的 `volatile` 是防止 Hex-Rays
# 常量折叠的标注手段；原程序是普通标量全局（mov 加载，非 x87 volatile 形）。
# 在生成的 C++ 头/定义里剥掉标量 volatile，保持 IDA/Hex-Rays 侧注解不变。
_SCALAR_VOLATILE_GLOBAL_RE = re.compile(
    r'^(?P<pre>(?:const\s+)?)volatile\s+(?P<base>'
    r'(?:unsigned\s+|signed\s+)?(?:char|short|int|long|float|double|bool)'
    r'|__int(?:8|16|32|64)|BYTE|WORD|DWORD|BOOL|UINT|ULONG|FLOAT|DOUBLE)$'
)


def _strip_source_volatile_scalar(tp):
    s = str(tp).strip()
    m = _SCALAR_VOLATILE_GLOBAL_RE.match(s)
    if not m:
        return tp
    return (m.group('pre') + m.group('base')).strip()


# Primitives that cannot be forward-declared as class in C++
_GLOBALS_PRIMITIVES = {
    'int', 'char', 'float', 'double', 'void', 'long', 'short', 'bool',
    'unsigned', 'signed', 'wchar_t',
    '__int8', '__int16', '__int32', '__int64',
    'unsigned __int8', 'unsigned __int16', 'unsigned __int32', 'unsigned __int64',
    'BYTE', 'WORD', 'DWORD', 'QWORD', 'UINT', 'ULONG', 'BOOL',
    'INT8', 'INT16', 'INT32', 'INT64', 'UINT8', 'UINT16', 'UINT32', 'UINT64',
    'DOUBLE', 'FLOAT', 'LONG', 'SHORT', 'CHAR', 'VOID',
    # [Windows typedef族 2026-11-16] 定义在<windows.h>(globals.h L5已include)
    #   → 编译器已知, 无需class前置声明/extern类型声明
    #   缺失后果: HANDLE/HWND等路由进fwd_classes → class HANDLE; 与typedef冲突(C2040/C2371)
    'HANDLE', 'HCURSOR', 'HINSTANCE', 'HMODULE', 'HDC', 'HGDIOBJ',
    'HWND', 'IID', 'LCID', 'LPCSTR', 'LPCTSTR', 'LPVOID', 'LPTSTR',
    'LPTOP_LEVEL_EXCEPTION_FILTER', 'LRESULT', 'WPARAM', 'LPARAM', 'ATOM',
    'HGLOBAL', 'HLOCAL', 'HACCEL', 'HMENU', 'HICON', 'HBITMAP', 'HBRUSH',
    'HPEN', 'HFONT', 'HRGN', 'HKL', 'HRAWINPUT', 'HRSRC', 'HWINEVENTHOOK',
    'COLORREF', 'SCROLLINFO', 'WINDOWPOS', 'MSG',
    # [系统头类型 2026-11-16] ida_types.h/windows.h定义, 编译器已知
    'size_t', 'time_t', 'uintptr_t', 'intptr_t', 'va_list',
}


def _ann_struct_path(name):
    """[修正 2026-11-16] 检查注解struct文件存在性(data/annotations/structs/X.json)。
    旧实现查 ida_structs.json 名字集——名字错配时(RoleCameraCtrl vs RoleCamera)
    误判不存在 → include/fwd 双缺 → C2146。[消失分支根因修复]"""
    import os as _os
    _p = _annview.struct_path(name)
    return _p if _os.path.exists(_p) else None


# 2026-09-20 审计（P1-5 收尾）：此处原有 `load_annotations_data()` —— 一道
# "调用即抛 RuntimeError"的**绊线**，用来宣称"codegen 禁止读 annotation"。
# 但它**从未被任何代码调用**（全仓 grep 只有定义本身）⇒ 是**永远不会触发的假防护**，
# 且其宣称的"绝对禁止"与事实相反：本文件确有 10 处注解直读（审计 §2/§3），
# 属于**已声明的例外**（取舍理由见 `pipeline/ida/export_full.py` 头部的
# `[t4-DECLARED-EXCEPTION]` 声明块）。
#
# **实际生效的规则（可检查、非假防护）**：
#   codegen 侧对 `data/annotations/**` 的读取**必须经单一读点**
#   `pipeline/gen/annotation_view.py`（`iter_structs` / `struct_by_class` /
#   `template_bases` / `annotation_json_path` / `load_annotation_json` …）。
#   该文件的 10 处直读已于 2026-09-20 全部收敛到它，且每处都过了
#   "逻辑/路径等价 + `codegen all` 产物 `diff -r` 字节相同"两道验证。
# 旧绊线已删除：留着它只会给人"红线已被机械封死"的错觉。


_GLOBAL_SIG_BY_ADDR = None




def _add_varargs(sig):
    """声明参数表末尾补 `...`（无参 void→...）。支持行尾 `// 注释`。幂等。"""
    if '...' in sig:
        return sig
    code, sep, comment = sig.partition('//')
    m = re.search(r'\(([^()]*)\)\s*;\s*$', code)
    if not m:
        return sig
    inner = m.group(1).strip()
    if inner in ('', 'void'):
        inner = '...'
    else:
        inner = inner + ', ...'
    new_code = code[:m.start(1)] + inner + code[m.end(1):]
    if sep:
        return new_code + ' ' + sep + comment
    return new_code





_VARARGS_ADDRS_CACHE = None


def _varargs_addr_set():
    global _VARARGS_ADDRS_CACHE
    if _VARARGS_ADDRS_CACHE is None:
        try:
            from data import store as _st_va
            _n, _a, _p = _annview.varargs_index(store=_st_va)
            _VARARGS_ADDRS_CACHE = {str(x).lower().replace('0x', '') for x in _a}
        except Exception:
            _VARARGS_ADDRS_CACHE = set()
    return _VARARGS_ADDRS_CACHE

_DECOMP_SIG_BY_ADDR = None

def _decomp_sig_by_addr():
    """#571: decomp JSON 的 address→signature（仅签名，用于占位注解回落）。"""
    global _DECOMP_SIG_BY_ADDR
    if _DECOMP_SIG_BY_ADDR is not None:
        return _DECOMP_SIG_BY_ADDR
    m = {}
    try:
        for f in sorted(DECOMP_DIR.glob("*.json")):
            try:
                with open(f, 'r', encoding='utf-8') as fh:
                    d = json.load(fh)
            except Exception:
                continue
            a = str(d.get('address') or '').lower()
            sig = d.get('signature') or ''
            if a and sig.strip() and a not in m:
                m[a] = sig
    except Exception:
        pass
    _DECOMP_SIG_BY_ADDR = m
    return m


def _global_sig_by_addr():
    """[地址级签名统一 2026-11-17] sig退役裁定(2026-11-14"签名一致性走地址级统一")
    的发射器落地: 一地址一签名, methods条目=真值。全局映射从ida_structs(export透传)
    全类methods构建——槽声明签名不再per-class独立回退(链不一致=C2555根因)。
    同址多类条目签名分歧时取排序首类(确定性), 分歧本身由C9/CXX门禁追债。"""
    global _GLOBAL_SIG_BY_ADDR
    if _GLOBAL_SIG_BY_ADDR is not None:
        return _GLOBAL_SIG_BY_ADDR
    m = {}
    try:
        _is = _get_ida_structs() or {}
        for _cls in sorted(_is.keys()):
            for _a, _me in ((_is.get(_cls) or {}).get('methods') or {}).items():
                k = str(_a).lower()
                s = sm_text(_me)  # [导出层sig退役迁移 2026-11-18]
                if s and k not in m:
                    m[k] = s
    except Exception:
        pass
    _GLOBAL_SIG_BY_ADDR = m
    return m


_FAMILY_CACHE = None
_DECOMP_REAL_ADDRS = None


def _family_graph():
    """[方案D 2026-11-17] bases无向连通分量={cls: frozenset(家族)}。
    跨链同名(UIWnd::Update vs CEffObj::Update)由家族隔离天然解决。"""
    global _FAMILY_CACHE
    if _FAMILY_CACHE is not None:
        return _FAMILY_CACHE
    _is = _get_ida_structs() or {}
    adj = {}
    for cls, info in _is.items():
        if not isinstance(info, dict):
            continue  # [P2a 留痕段守卫] _shadowed(list) 等非条目段
        names = []
        for b in (info.get('bases') or []):
            bn = b.get('name') if isinstance(b, dict) else b
            if bn:
                names.append(bn)
        adj.setdefault(cls, set()).update(names)
        for bn in names:
            adj.setdefault(bn, set()).add(cls)
    fam = {}
    seen = set()
    for start in sorted(_is.keys()):
        if start in seen or start.startswith('_'):
            continue   # [P2a 留痕段守卫] _shadowed(list) 等非条目段不入族图
        comp = set()
        stack = [start]
        while stack:
            cur = stack.pop()
            if cur in comp:
                continue
            comp.add(cur)
            seen.add(cur)
            stack.extend(set(adj.get(cur, ())) - comp)
        for c in comp:
            fam[c] = frozenset(comp)
    _FAMILY_CACHE = fam
    return fam


def _decomp_real_body_addrs():
    """有真体的地址集: 语料按址存在且size>4且非纯ret N(折叠桩体无返回型证据)。"""
    global _DECOMP_REAL_ADDRS
    if _DECOMP_REAL_ADDRS is not None:
        return _DECOMP_REAL_ADDRS
    import glob as _g
    real = set()
    for fp in _g.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))))), 'asm', 'pal3', 'decomp', '*.json')):
        m = re.search(r'_([0-9a-fA-F]{8})\.json$', fp)
        try:
            d = json.load(open(fp, encoding='utf-8'))
        except Exception:
            continue
        addr = str(d.get('address') or '').lower()
        if not addr.startswith('0x'):
            if m:
                addr = '0x' + m.group(1).lower()
            else:
                continue
        sz = d.get('size_bytes') or 0
        body = (d.get('decompiled_c') or '')
        if sz > 4 and not re.match(r'^[\s\S]{0,40}ret\b', body):
            real.add(addr)
        elif sz == 3 and 'return' in body:
            # [3字节真体 2026-11-18] return 0型微体(OnTest@0x4c0500=char实证):
            #   显式return语句=有返回型证据, 不同于无语句纯ret桩(C2555×536票源闭合)
            real.add(addr)
    _DECOMP_REAL_ADDRS = real
    return real


def _norm_ret_cmp(sig):
    """返回型比较键: 仅取返回型token, BOOL≡int typedef归一。
    (C2555判据=返回型; 参数文本分歧随获胜签名串, 不阻塞投票一致性)"""
    m = re.match(r'^(virtual\s+)?([\w:]+(?:\s*\*)?)', str(sig or ''))
    ret = m.group(2) if m else str(sig or '')
    return re.sub(r'\bBOOL\b', 'int', ret, count=1)


def _family_slot_sig(cls_name, slot_name, slot_addr):
    """发射槽声明用: 族投票→仅返回型token(参数从地址条目组合防污染)。"""
    _fam_sig = _family_slot_sig_full(cls_name, slot_name, slot_addr)
    if not _fam_sig:
        return None
    _m = re.match(r'^(virtual\s+)?([\w:]+(?:\s*\*)?)', _fam_sig)
    return _m.group(2) if _m else None


def _family_slot_sig_full(cls_name, slot_name, slot_addr):
    """[方案D 2026-11-17] 槽声明签名=族内同名条目三档加权投票。
    折叠载体边界例外不做数据字段做派生规则: 签名键=(继承家族, 槽名)。
    桩位条目(地址==槽址/own_slot_backfill)禁票; 无票→None回退地址级(纯桩链零变更)。"""
    fam = _family_graph().get(cls_name)
    if not fam:
        return None
    real = _decomp_real_body_addrs()
    votes = []  # (tier, sig, cls)
    for c in sorted(fam):
        for a, e in ((_get_ida_structs() or {}).get(c) or {}).get('methods', {}).items():
            nm = str(e.get('name') or '').split('::')[-1]
            if nm != slot_name:
                continue
            sig = sm_text(e)   # [导出层sig退役迁移 2026-11-18] T3后条目只
                               # 有sig_model; 票源直读退役字段=全族读空=C2555×536
            if not sig:
                continue
            if str(a).lower() == str(slot_addr).lower() and str(a).lower() not in real:
                continue  # 桩位自身禁票——仅无真体条目; 真体在手者有票权
                         # (OnTest@0x4c0500=char return 0真体实证, C2555×536)
            if 'own_slot_backfill' in str(e.get('source') or ''):
                continue  # 桩位回填禁票(CEffSParticle::Update BOOL实证)
            if str(a).lower() not in real:
                continue  # 无真体=无返回型证据
            ev = str(e.get('evidence_level') or '')
            tier = 1 if (ev in ('verified', 'binary_vtable_slot', 'chain_unified') or ev.startswith('manual')) else 2
            votes.append((tier, sig, c))
    if not votes:
        return None
    return _family_vote_sig(votes)


def _family_vote_sig(votes):
    """投票裁决: tier1优先, 返回型归一多数决(分歧=None门禁追债), 平票取排序首类。
    [参数污染防线 2026-11-17] 返回完整获胜签名——调用方按需取返回token或全串
    (发射槽声明=返回token×地址条目参数; 注解链统一=全串)。"""
    t1 = [v for v in votes if v[0] == 1]
    t2 = [v for v in votes if v[0] == 2]
    use = t1 if t1 else t2
    keys = {_norm_ret_cmp(s) for _t, s, _c in use}
    if len(keys) > 1:
        return None  # 真体票分歧→门禁追债, 不猜
    for _t, s, _c in sorted(use, key=lambda x: x[2]):
        if _norm_ret_cmp(s) in keys:
            return s
    return None



def _json_dump_line(s):
    import json as _j
    return _j.dumps({'line': s}, ensure_ascii=False) + '\n'


def class_vtable_slots(cls_name, with_addr=False, vtables=None, methods=None):
    """返回该类的虚表 slot 短名列表（按 vtable 顺序，跨多张表去重）。

    名字按 slot 地址从该类 methods -> functions 解析（Trust by address）。
    当 with_addr=True 时，返回 list of (addr_hex_str, short_name) 对。
    
    vtables/methods: from ida_structs.json (export output).
    If not provided, fallback to annotation data (architecture debt path).
    """
    if vtables is None or methods is None:
        _is = _get_ida_structs().get(cls_name)
        if not _is or not _is.get('vtables'):
            return [] if not with_addr else []
        vtables = _is['vtables']
        methods = _is.get('methods', {})
        functions = {}
    else:
        functions = {}
    if with_addr:
        items = []
        seen_addrs = set()
        for vt in vtables:
            for slot in vt.get('slots', []):
                addr = slot.get('addr', '')
                if addr in seen_addrs:
                    continue
                seen_addrs.add(addr)
                entry = methods.get(addr) or functions.get(addr) or {}
                raw = entry.get('name', '')
                short = raw.split('::')[-1] if '::' in raw else raw
                if short and addr:
                    items.append((addr, short))
        return items
    names = []
    for vt in vtables:
        for slot in vt.get('slots', []):
            addr = slot.get('addr', '')
            entry = methods.get(addr) or functions.get(addr) or {}
            raw = entry.get('name', '')
            short = raw.split('::')[-1] if '::' in raw else raw
            if short:
                names.append(short)
    return names


# [P1b 域排除收敛 2026-11-24·用户批准重设计] SKIP_CLASSES/SDK_PLATFORM_TYPES
#   硬编码集退役——全部内容已并入 data/annotations/domain_exclude.json types 段
#   (system_names/prefixes/suffixes)，消费统一走 should_skip_class 数据驱动路径。
#   本集仅保留 gbengine 头自动侦测（外部项目头=数据源非硬编码，下方扫描填充）。

# Auto-detect classes defined in gbengine headers
_GBENGINE_DIR = Path(__file__).parent.parent.parent.parent / "include" / "gbengine"

# F53（第 105 轮）：gbengine 头用 `class GBAPI Foo` / `struct __declspec(dllimport) Foo`
# 声明导出类型。扫描类型名时必须跳过导出宏/declspec，否则该类型不再被认作 gbengine 类型，
# codegen 会为它再生成一份 pal3 侧头文件 ⇒ 与 include/gbengine 里的定义冲突（C2011）。
# [S7 去重 2026-11-24] _EXPORT_MACROS 单一定义点 = pipeline/gen/type_registry.py
from pipeline.gen.type_registry import _EXPORT_MACROS

# [模板形直呼 2026-11-24·用户裁定] 实例别名 typedef 垫片退役——语料按模板形
#   (template-id)直呼。映射: 打平名 → (template_id_cb形, 定义头文件名)。
#   数据源: templates.json instantiations(gbSingleton) + template_bases.json
#   (CTaskTpl 族 20 条, 成员指针实参→_Xxx_cb typedef 形=特化头在册形)。
_TEMPLATE_CALLFORM = None


def _template_callform_map():
    global _TEMPLATE_CALLFORM
    if _TEMPLATE_CALLFORM is not None:
        return _TEMPLATE_CALLFORM
    _m = {}
    try:
        _tb = json.load(open(_annview.template_bases_path(),
                             encoding='utf-8'))
        for _flat, _info in _tb.items():
            if _flat.startswith('_') or not isinstance(_info, dict):
                continue
            _expr = _info.get('template') or ''
            if '<' not in _expr:
                continue
            # 成员指针实参 → _Cls_cb typedef 名(与特化头发射同式)
            _mm = re.search(r'\(\s*__thiscall\s+(\w+)\s*::\s*\*', _expr)
            _cls_cb = _mm.group(1) if _mm else None
            if _cls_cb:
                # 整个成员指针类型(含返回类型前缀)→_Cls_cb(特化头在册形)
                _tid = re.sub(r'[\w\s]+\s*\(\s*__thiscall\s+\w+\s*::\s*\*\s*\)\s*\([^)]*\)',
                              '_%s_cb' % _cls_cb, _expr)
                _tid = re.sub(r'\s+', ' ', _tid)
            else:
                _tid = re.sub(r'\s+', ' ', _expr)
            _m[_flat] = {'template_id': _tid,
                         'def_header': '%s.h' % _sanitize_filename(_flat)}
    except Exception:
        pass
    try:
        _tj = json.load(open(_annview.annotation_json_path('templates.json'),
                             encoding='utf-8'))
        for _flat, _info in (_tj.get('instantiations') or {}).items():
            _tname = _info.get('template') or ''
            _args = _info.get('args') or []
            _m.setdefault(_flat, {
                'template_id': '%s<%s>' % (_tname, ', '.join(_args)),
                'def_header': '%s.h' % _sanitize_filename(_flat),
            })
    except Exception:
        pass
    _TEMPLATE_CALLFORM = _m
    return _m


def _callform_by_tid():
    """template_id → entry 反查(include 循环用)。"""
    global _CALLFORM_BY_TID
    if _CALLFORM_BY_TID is None:
        _CALLFORM_BY_TID = {v['template_id']: v
                            for v in _template_callform_map().values()}
    return _CALLFORM_BY_TID


def _callform_cb_names():
    """全部调用形里的 _Xxx_cb typedef 名集(数据驱动, 非命名约定猜测)。"""
    global _CALLFORM_CB_NAMES
    if _CALLFORM_CB_NAMES is None:
        _s = set()
        for _v in _template_callform_map().values():
            for _tok in re.findall(r'\b_(?:\w+)_cb\b', _v['template_id']):
                _s.add(_tok)
        _CALLFORM_CB_NAMES = _s
    return _CALLFORM_CB_NAMES


_CALLFORM_BY_TID = None
_CALLFORM_CB_NAMES = None
_CLASS_DECL_RE = re.compile(r'^(?:class|struct|enum)\s+(\w+)')




def _get_vtable_addr(cls_name):
    """从 annotation vtables[0].addr 获取 vtable 地址。"""
    try:
        _d = _get_ida_structs().get(cls_name, {})
        vts = _d.get('vtables') or []
        if vts and isinstance(vts[0], dict):
            return vts[0].get('addr')
    except: pass
    # 回退到 annotation 文件
    try:
        _p = _annview.struct_path(cls_name)
        import json as _json
        _d = _json.load(open(_p, encoding='utf-8'))
        vts = _d.get('vtables') or []
        if vts and isinstance(vts[0], dict):
            return vts[0].get('addr')
    except: pass
    return None

def _read_vtable_from_binary(vt_addr, max_slots=64):
    # [退役 2026-11-14 用户裁定] 管线读二进制=越权(双管线共享标注律)。
    # vtable槽位唯一数据源 = 注解vtables(经export透传至ida_structs)。
    # 二进制读取仅存在于审计工具(tools/vtable_mapper等, 其职责=对照二进制验证注解)。
    raise NotImplementedError('pipeline must not read the binary; use annotation vtables via ida_structs')


def _class_decl_name(line):
    """`line` 声明的类型名；容忍 `__declspec(...)` 与导出宏前缀。"""
    s = re.sub(r'__declspec\s*\([^)]*\)\s*', '', line)
    for _mac in _EXPORT_MACROS:
        s = re.sub(r'^(class|struct|enum)\s+%s\s+' % _mac, r'\1 ', s)
    _m = _CLASS_DECL_RE.match(s)
    return _m.group(1) if _m else None


# [语义分歧定谳 20261122 → P1b 收敛 20261124] 头碰撞卫生与域排除语义统一:
#   「跳过的从头到尾都是系统库」(用户裁定 20261124)——gbengine 头侦测保留为
#   数据源(外部项目头在 include 树 ⇒ 本地头禁发防 C2011, CPK.h 案实证)。
#   类名级事实归 domain_exclude.types.system_names + classes 显式清单,
#   本扫描=增量防线(新增 gbengine 头自动进集)。

# 枚举识别（2026-09-23）：MSVC6 无 sized enum ⇒ **枚举恒为 int（4 字节）**。
# `ida_structs.json` 把枚举记为 size=1 是 **IDB 枚举导入伪影** ✗（实测：UIStaticFlex 的
# `gbFontType m_fonttype@0xA0` 被当成 1 字节后插 `_gap_0A1[3]` ⇒ 与 4 字节枚举本体碰撞
# ⇒ 后续成员整体 +4 ✗ 并沿 DAG 传播）。知识源（数据层，非估计器特判 ✓）：
#   ① `data/annotations/enums.json`（66 项，values 已登记）
#   ② `include/gbengine/*.h` 的 `enum` 声明（gbengine 是独立项目，源码在本仓 ✓✓）
# 证据：W4 mangled（`?SetFontType@UIPushButton@@QAEXW4gbFontType@@@Z`）+ 步长
# （m_fonttype@0x4C → m_state@0x50 → m_texarray@0x54 均为 4）+ MSVC6 ABI。
_ANNOTATION_ENUMS_PATH = Path(_annview.annotation_json_path('enums.json'))
_ANNOTATION_ENUMS = None

_GBENGINE_ENUMS = set()
if _GBENGINE_DIR.exists():
    for _hf in _GBENGINE_DIR.glob("*.h"):
        with open(_hf, 'r', encoding='utf-8', errors='replace') as _fh:
            for _line in _fh:
                _m = re.match(r'enum\s+(\w+)', _line.strip())
                if _m:
                    _GBENGINE_ENUMS.add(_m.group(1))


def _get_annotation_enums():
    global _ANNOTATION_ENUMS
    if _ANNOTATION_ENUMS is None:
        try:
            import json as _json
            with open(_ANNOTATION_ENUMS_PATH, 'r', encoding='utf-8') as _f:
                _ANNOTATION_ENUMS = set(_json.load(_f).keys())
            # 嵌套枚举键（`Cls::ENUM`）同时按 `::` 后缀索引 ⇒ 成员类型只写短名也能命中 ✓
            _ANNOTATION_ENUMS |= {k.rsplit('::', 1)[-1] for k in _ANNOTATION_ENUMS if '::' in k}
        except Exception:
            _ANNOTATION_ENUMS = set()
    return _ANNOTATION_ENUMS


def _is_known_enum(t):
    """该类型名是否为已知枚举（enums.json 或 gbengine 头）✓"""
    t = (t or '').strip()
    if '::' in t:
        t = t.rsplit('::', 1)[-1].strip()
    return (t in _get_annotation_enums() or t in _GBENGINE_ENUMS
            or t in _get_nested_enum_index()[0])

# [R462 2026-12-05] 嵌套枚举（structs/<Cls>.json#nested_types.kind=enum）与壳类：
#   `UIPUSHBUTTON_STATE` 这类枚举只登记在类注解里，旧 `_is_known_enum` 不认 ⇒
#   `_estimate_member_size` 落到 ida_structs 的 size=1 记录，按 1B 计并插 `_gap_0XX[3]`。
#   同源壳类（`<Cls>_<Enum>`，binary_size=4、无成员）是导出展平的伪类，按 enum 别名处理，
#   不单独发 class 头；多类同名壳=数据冲突，生成期直接报错（不静默）。
_NESTED_ENUM_NAMES = None
_NESTED_ENUM_SHELLS = None
_NESTED_ENUM_CONFLICTS = None


def _build_nested_enum_index(structs):
    """structs: {cls: ann_dict} → (enum_names set, shells {shell: cls}, conflicts {shell: [cls]})"""
    names, shells, conflicts = set(), {}, {}
    seen = {}  # short -> (owner, sorted(values))
    for cls, d in (structs or {}).items():
        nt = (d or {}).get('nested_types') or {}
        for nname, nv in nt.items():
            if not isinstance(nv, dict) or nv.get('kind') != 'enum':
                continue
            short = nname.rsplit('::', 1)[-1]
            names.add(short)
            names.add('%s::%s' % (cls, short))
            shells['%s_%s' % (cls, short)] = cls
            vals = tuple(sorted((nv.get('values') or {}).items()))
            if short in seen and seen[short] != (cls, vals):
                if seen[short][1] != vals:
                    conflicts.setdefault(short, sorted({seen[short][0], cls}))
            else:
                seen[short] = (cls, vals)
    return names, shells, conflicts


def _get_nested_enum_index():
    global _NESTED_ENUM_NAMES, _NESTED_ENUM_SHELLS, _NESTED_ENUM_CONFLICTS
    if _NESTED_ENUM_NAMES is None:
        structs = {}
        try:
            import annotation_view as _annview
        except ImportError:
            from pipeline.gen import annotation_view as _annview
        try:
            for _p, _d in _annview.iter_structs(None):
                _cls = _p.rsplit('/', 1)[-1][:-5] if _p.endswith('.json') else _p
                structs[_cls] = _d
        except Exception:
            structs = {}
        _NESTED_ENUM_NAMES, _NESTED_ENUM_SHELLS, _NESTED_ENUM_CONFLICTS = _build_nested_enum_index(structs)
        if _NESTED_ENUM_CONFLICTS:
            raise RuntimeError('nested-enum shell conflict: %s' % sorted(_NESTED_ENUM_CONFLICTS))
    return _NESTED_ENUM_NAMES, _NESTED_ENUM_SHELLS


def _is_nested_enum_shell(name):
    _names, shells = _get_nested_enum_index()
    return (name or '') in shells


def _packed_inline_size(data, _depth=0):
    """inline union/struct 的 **pack(1) 打包尺寸**（W4-C0b；复核 c34f38aa A1 公式，
    复核 6dc45d18 全语料 A/B：953/956 逐字节等价 + SceneMgr 404→402 唯一修正 + 21 记录全表）：
    - union = max(子打包尺寸)；struct = **max(offset + 子打包尺寸)**（非求和——
      内部空洞由发射器 _gap 填充后等价）；
    - 数组 = 各维积 × 元素（hex 维含 0X 大写）；
    - **具名类型查自身 size**（禁递归求和：tagTeamSlotsBOverlay 成员和 607 vs 真实 800 实证）；
    - `_inline_*`/`::$` 合成类型按 data_members 递归打包（export size 可能是自然对齐值：
      _inline_SceneMgr_ 404 vs 402 ⇒ `_gap_C812[54]` 虚报 2B）；dict 型 type 直接递归（P1-1）。
    返回整数字节；无 data_members ⇒ None（调用方回退 export size）。
    共享承诺（复核 6dc45d18 Q8 修订为将来时）：**待守卫 add_member 落地时须复用本函数**
    （推荐抽叶子模块 pipeline/gen/inline_size.py + ida 表参数注入 + 同函数断言测试；
    现在时承诺已撤——tools 反向 import 有双模块身份分裂风险）。"""
    if _depth > 8:                      # P2-3 递归护栏（真实 synth 引用图无环，防御性）
        return None
    dms = (data or {}).get('data_members') or []
    if not dms:
        return None
    is_union = (data or {}).get('kind') == 'union'
    ida = _get_ida_structs()
    total = 0
    for d in dms:
        if not isinstance(d, dict):     # P1-2 附件（6dc45d18）：非 dict 成员项防崩
            continue
        off = d.get('offset', 0) or 0
        t_raw = d.get('type') or 'int'
        if isinstance(t_raw, dict):     # P1-1：dict 型 type = 注解 inline union 形态，直接递归
            sub0 = _packed_inline_size(t_raw, _depth + 1)
            sz0 = sub0 if sub0 is not None else 4
            total = max(total, sz0) if is_union else max(total, off + sz0)
            continue
        t = str(t_raw).strip()
        n = 1
        dims = re.findall(r'\[(?:0[xX][0-9a-fA-F]+|\d+)\]', t)   # P3-2：0X 大写维
        if dims:
            t = re.sub(r'\[(?:0[xX][0-9a-fA-F]+|\d+)\]', '', t).strip()
            for dd in dims:
                n *= int(dd[1:-1], 0)
        # P1-2（6dc45d18）：查表前去 `struct `/`union `/`class ` 前缀；键序=精确→
        # 展平(X::Y→X_Y，真实语料 C2DSpark_tagSpark 是展平键)→base 后缀。
        t_norm = re.sub(r'^(?:struct|union|class)\s+', '', t).strip()
        base_norm = t_norm.rsplit('::', 1)[-1] if '::' in t_norm else t_norm
        rec = ida.get(t_norm) or ida.get(t_norm.replace('::', '_')) \
            or ida.get(base_norm) or {}
        synth = t_norm.startswith('_inline_') or '::$' in t_norm
        _sz_raw = rec.get('size')
        _sz_ok = isinstance(_sz_raw, int) or (isinstance(_sz_raw, str) and _sz_raw.isdigit())
        if _sz_ok and not synth:
            sz = int(_sz_raw) * n            # 具名类型查表（禁递归求和）
        elif rec.get('data_members'):
            sub = _packed_inline_size(rec, _depth + 1)
            sz = (int(_sz_raw) if (_sz_ok and sub is None) else (sub or 4)) * n
        elif _sz_ok:                         # P2-1：synth 有 size 无成员 ⇒ size 回退
            sz = int(_sz_raw) * n
        else:
            sz = _type_extent(t_raw)         # P3-1：'?' 等非法 size 不进 int()（_sz_ok 拦）
        total = max(total, sz) if is_union else max(total, off + sz)
    return total or None


def _type_extent(t):
    """类型的**完整字节数**（含数组维度）✓

    2026-09-23（PalScript +224 漂移根因）：内联体记账原先用 `_estimate_member_size(t)`，
    它对 `float[48]` 只返回元素尺寸 4 ⇒ 记账超前 ⇒ 之后的 gap 与数组尾部**重叠**
    ⇒ pack(1) 顺序布局被撑大 ✗。这里必须乘上全部数组维度。
    """
    t = (t or '').strip()
    n = 1
    dims = re.findall(r'\[(?:0x[0-9a-fA-F]+|\d+)\]', t)
    if dims:
        t = re.sub(r'\[(?:0x[0-9a-fA-F]+|\d+)\]', '', t).strip()
        for d in dims:
            n *= int(d[1:-1], 0)
    return _estimate_member_size(t) * n


# [P1b 2026-11-24] SKIP_PREFIXES/SDK_PLATFORM_TYPES 已退役——内容并入
#   domain_exclude.json types.system_prefixes / system_names，见 should_skip_class。


def _nested_kind(cls_name, nested_name):
    """[R76 修 2026-10-22] 查嵌套类型 kind（enum/struct/union）。

    用于嵌套前向声明按 kind 分派（enum 发 enum，struct/union 发 struct）。
    数据源：data/annotations/structs/<cls>.json 的 nested_types.<name>.kind
    """
    try:
        import annotation_view as _annview
    except ImportError:
        from pipeline.gen import annotation_view as _annview
    try:
        _d = _annview.struct_by_class(cls_name) or {}
        _nt = (_d.get('nested_types') or {}).get(nested_name) or {}
        return _nt.get('kind') or 'struct'
    except Exception:
        return 'struct'


_SYSTEM_TYPES_CACHE = None


_MAPPED_INSTS_CACHE = None


def _mapped_instantiations():
    """templates.json instantiations keys - ownership beats system prefix."""
    global _MAPPED_INSTS_CACHE
    if _MAPPED_INSTS_CACHE is not None:
        return _MAPPED_INSTS_CACHE
    _names = set()
    try:
        import json as _j
        _d = _j.load(open(_annview.annotation_json_path('templates.json'),
                          encoding='utf-8'))
        _names = set((_d.get('instantiations') or {}).keys())
    except Exception:
        pass
    _MAPPED_INSTS_CACHE = _names
    return _names


def should_skip_class(name):
    """Check if a class name should be skipped (system/library type).

    [P1b 域排除收敛 2026-11-24·用户批准重设计] 唯一数据源 =
    domain_exclude.json types 段 + gbengine 头自动侦测（外部数据源）。
    硬编码 SKIP_CLASSES/SKIP_PREFIXES/SDK_PLATFORM_TYPES 三集已退役。
    语义统一裁定（用户 20261124）：跳过的从头到尾都是系统库——头碰撞卫生
    与域排除不再两表分权。

    Note: :: names are NOT skipped here — they are nested types handled
    by the scope tree and filtered in the main generation loop.
    """
    if not name or len(name) <= 1:
        return True
    # [mapping-table-ownership 20261124] mapped instantiation classes are NOT
    # skipped - their declarations come from the mapping-table consumption path
    # (template def + alias header); system prefixes ('gb' etc.) do not block
    if name in _mapped_instantiations():
        return False
    # [#210 单一真值] 类级排除判定只在 data.py 的 store.plan 实现：
    #   class_exclusions(121) + domain types + gbengine 头扫描 + _inline_ 合成名。
    try:
        from data import store as _store_cls
    except ImportError:
        from pipeline.gen.data import store as _store_cls
    return _store_cls.plan.is_excluded_class(name)

# Type mapping for header output (includes IDA internal type names)
# [#364 单一映射点] 表内容只在 pipeline/gen/type_names.py 维护，本文件仅别名导入。
try:
    from type_names import HEADER_REMAP as TYPE_REMAP, normalize_ida_int_types
except ImportError:  # 以 pipeline/gen 为包导入时
    from pipeline.gen.type_names import HEADER_REMAP as TYPE_REMAP, normalize_ida_int_types


def parse_signature(sig):
    """Parse IDA signature into (return_type, calling_conv, params_str, ret_right).

    For normal functions: ret_right is ''.
    For functions returning function pointers (e.g.
      "int (__thiscall *__thiscall(Class *this, int a2))(char *, int)"),
    ret_right contains the trailing parameter list of the returned fp type.
    """
    if not sig:
        return 'int', '', '', ''
    # F69（第 121 轮）：IDA/PDB 的 **thunk 渲染**会带反引号包装，例如
    #   "[thunk]:class GetCGEntry `public: static class GetCGEntry * ()"
    # 原样发射 ⇒ 生成头里出现**非法声明行**（含 `[thunk]:`、反引号 0x60、`public:`）
    # 实测代价（对发布基线）：PalScriptMgr.cpp +18、ScriptVM.cpp +6 条
    #   `C2039 'GetCGEntry' : is not a member of 'CG_Entry'`，
    # 外加同一行的解析连锁错误 C2059 syntax error '['、C2334、C2018 unknown character 0x60、
    # C2146、C2501 —— 单行合计约 30 条（这正是共享单元错误数 +21 的主要来源）。
    # 处理：取最后一个反引号之后的部分（真正的声明），再去掉访问修饰与 [thunk]: 前缀。
    if '`' in sig:
        sig = sig.rsplit('`', 1)[-1]
    sig = re.sub(r'^\s*\[thunk\]\s*:[^ ]*\s*', '', sig)
    sig = re.sub(r'^\s*(public|protected|private)\s*:\s*', '', sig)
    # Normalize IDA __hidden this marker: apply_annotations writes method types as
    # `Cls *__hidden this` (IDA's official this-argument spelling, adopted as
    # definite by Hex-Rays). Codegen consumes the equivalent `Cls *this` form.
    sig = re.sub(r'\b__hidden\s+', '', sig)
    # Normalize Hex-Rays struct-return sret param: `Cls *__return_ptr retstr`
    # (VC6 struct returns use the hidden pointer implicitly — the sret spelling
    # is an IDA type-system artifact, not a real parameter).
    from pipeline.gen.normalization import strip_return_ptr as _srp_h
    if '__return_ptr' in sig:
        sig = _srp_h(sig)  # 单点律收编
        # The sret spelling means the function returns `Cls` BY VALUE:
        # Hex-Rays shows the return as `Cls *` pointing at the sret buffer.
        # Drop exactly one '*' from the return type (segment before first '(').
        p0 = sig.find('(')
        ret_seg = sig[:p0]
        j = ret_seg.rstrip().rfind('*')
        if j != -1:
            sig = sig[:j] + sig[j+1:]
    # Strip IDA __attribute__ annotations from signature
    sig = re.sub(r'\s*__attribute__\s*\(\([^()]*(?:\([^()]*\)[^()]*)*\)\)', '', sig)
    # Strip __noreturn (VC6 doesn't support it; functions are noreturn by analysis)
    # 2026-10-14 T145：原正则 `\b__noreturn\s*(?=\()` **只匹配 `__noreturn(` 形**，
    # 漏掉 `void __noreturn Cls::M()` 声明符形 ⇒ RenderTarget2.cpp:3260
    # C2143/C2182/C1004 三错（同族遮蔽）。实测 `\b__noreturn\b\s*` 后三错消失。
    sig = re.sub(r'\b__noreturn\b\s*', '', sig)

    # Detect function-pointer return type: "... *CC(params)(fp_params)"
    fp_match = re.search(r'\*\s*(__thiscall|__cdecl|__stdcall|__fastcall)\s*\(', sig)
    if fp_match:
        cc = fp_match.group(1)
        ret_left = sig[:fp_match.start()+1]  # up to and including '*'
        # Find matching ')' for the '(' at end of fp_match
        paren_start = fp_match.end() - 1
        depth = 0
        paren_end = paren_start
        for i in range(paren_start, len(sig)):
            if sig[i] == '(':
                depth += 1
            elif sig[i] == ')':
                depth -= 1
                if depth == 0:
                    paren_end = i
                    break
        params = sig[paren_start+1:paren_end]
        ret_right = sig[paren_end+1:]
        return ret_left, cc, params, ret_right

    cc_match = re.search(r'(__thiscall|__cdecl|__stdcall|__fastcall)', sig)
    paren_match = re.search(r'\(', sig)

    if cc_match and paren_match:
        cc = cc_match.group(1)
        ret = sig[:cc_match.start()].rstrip()
        if not ret:
            ret = 'int'
        params = sig[paren_match.start()+1:sig.rfind(')')]
        return ret, cc, params, ''

    if paren_match:
        ret = sig[:paren_match.start()].rstrip()
        if not ret:
            ret = 'int'
        params = sig[paren_match.start()+1:sig.rfind(')')]
        return ret, '__cdecl', params, ''

    return 'int', '', '', ''


def split_params(params_str):
    """Split comma-separated params respecting nested parens/templates."""
    result = []
    depth = 0
    current = ''
    for ch in params_str:
        if ch == ',' and depth == 0:
            result.append(current.strip())
            current = ''
        else:
            if ch in '(<':
                depth += 1
            elif ch in ')>':
                depth -= 1
            current += ch
    if current.strip():
        result.append(current.strip())
    return result


def _parse_mangled_class_qual(rest):
    """Extract qualified class name from MSVC mangled qualifier chain.
    
    'NODE@AStarPathFinder@@...' -> 'AStarPathFinder::NODE'
    'UIWnd@@...' -> 'UIWnd'
    """
    qual_end = rest.find('@@')
    if qual_end <= 0:
        return None
    class_qual = rest[:qual_end]
    classes = [c for c in class_qual.split('@') if c]
    if not classes:
        return None
    classes.reverse()  # innermost first → outermost first
    return '::'.join(classes)


def demangle_name(mangled):
    """Extract (ClassName, MethodName) from MSVC mangled name.

    Formats:
      ?Method@Class@@...               -> (Class, Method)
      ?Method@Inner@Outer@@...         -> (Outer::Inner, Method)
      ??0Class@@...                    -> (Class, Class)   [ctor]
      ??0Inner@Outer@@...              -> (Outer::Inner, Outer::Inner) [nested ctor]
      ??1Class@@...                    -> (Class, ~Class)  [dtor]
    """
    if not mangled.startswith('?'):
        return None

    inner = mangled[1:]  # strip leading ?

    # Ctor/dtor: starts with ?0 or ?1 after the leading ?
    if inner.startswith('?0') or inner.startswith('?1'):
        code = inner[1]
        rest = inner[2:]
        cls = _parse_mangled_class_qual(rest)
        if not cls:
            return None
        if any(c in cls for c in ('$', '<', '?')):
            return None
        if code == '0':
            return cls, cls.split('::')[-1]  # short name (NODE for AStarPathFinder::NODE)
        else:
            return cls, '~' + cls.split('::')[-1]

    # Regular method: Method@Class(s)@...
    at_pos = inner.find('@')
    if at_pos <= 0:
        return None
    method = inner[:at_pos]
    rest = inner[at_pos+1:]

    cls = _parse_mangled_class_qual(rest)
    if not cls:
        return None

    if not method or '$' in method or '<' in method:
        return None
    # Strip leading ? from mangled method names (e.g. ??_CEffGrid -> _CEffGrid)
    method = method.lstrip('?')
    if not method or not (method[0].isalpha() or method[0] in ('~', '_')):
        return None

    return cls, method



# [T4·修法D 2026-10-28] 合成物判定接线（地址级闸）——读点 annotation_view
from pipeline.gen.tables import is_synthesized_member as _is_synthesized_member
_SK = None


def _skip_addr_set():
    """[T4 收窄] 仅合成物命名址（is_synthesized_member 命中其 skip 名）——
    按址罩全 skip 会误杀 legacy decl（_nearby_/_init_ 等 C2039 实证）。"""
    global _SK
    if _SK is None:
        # [#210 单一真值] 地址级排除只查 store.plan（三份真源 2014 条）；
        # 合成名收窄保留在调用点（_is_synthesized_member），此处不再读旧 skip 存储。
        try:
            from data import store as _store_sk
        except ImportError:
            from pipeline.gen.data import store as _store_sk
        # 与旧 skip_functions 同口径：只对「合成物命名址」启用地址级跳过
        # （按址罩全会误杀 legacy decl，T4 收窄结论不变）；name 来自
        # entity_decisions 的 payload，exclude 仍由 store.plan 单源判定。
        _SK = {a for a, _r in _store_sk.plan.exclusion_addrs().items()
               if _is_synthesized_member((_r or {}).get('name', ''))}
    return _SK

def _norm_addr_key(a):
    try:
        return '0x%08x' % int(str(a), 16)
    except (ValueError, TypeError):
        return str(a).lower()


def _phantom_ctor_should_skip(method, cls, addr, bodies_norm):
    """[#566] 两判据：method==cls（ctor）且 addr 无真体（bodies_norm）。缺一不可。"""
    if not method or method != cls:
        return False
    try:
        return ('0x%x' % int(addr, 0)) not in bodies_norm
    except (TypeError, ValueError):
        return False


def collect_methods():
    """Collect all class methods from decomp JSONs."""
    classes = defaultdict(list)
    seen_addrs = set()
    # [#501 2026-12-06] 类成员方法签名唯一推导点：本函数内所有来源都走 registry.method_signature
    _ann_method_map = {}
    try:
        for _jf_am, _ad_am in _annview.iter_structs(directory=_annview.structs_dir()):
            _c_am = _ad_am.get('name', '')
            for _a_am, _m_am in (_ad_am.get('methods') or {}).items():
                if isinstance(_m_am, dict):
                    _ann_method_map[(_c_am, _norm_addr_key(_a_am))] = _m_am
    except Exception as _e_am:
        print('[REG501-ERR] annotation method map: %s' % str(_e_am)[:100])
    try:
        from data import store as _st_cm_va
        _va_names_cm, _va_addrs_cm, _va_pairs_cm = _annview.varargs_index(store=_st_cm_va)
    except Exception:
        _va_names_cm, _va_addrs_cm, _va_pairs_cm = set(), set(), set()

    # Primary source: decomp JSONs
    _bad_json = 0
    for f in sorted(DECOMP_DIR.glob("*.json")):
        try:
            with open(f, 'r', encoding='utf-8') as fh:
                d = json.load(fh)
        except Exception as _e_h:
            # Top1-② (2026-11-10): 头侧与体侧(collect.py [collect-ERR] 同款)对称
            # 修复——坏 JSON 静默 continue = 声明丢失无根因信号(对抗复核 D3 实锤)
            _bad_json += 1
            print("  [collect-ERR][header] %s: %s" % (f.name, _e_h))
            continue

        name = d.get('name', '')
        addr = d.get('address', '')


        cls = None
        method = None

        # Try demangling first (handles ?Method@Class@@ format)
        if name.startswith('?'):
            result = demangle_name(name)
            if result:
                cls, method = result
        # Then try ClassName::Method format
        elif '::' in name and not name.startswith('sub_'):
            if '`' not in name:
                parts = name.rsplit('::', 1)
                cls = parts[0]
                method = parts[1].split('(')[0] if '(' in parts[1] else parts[1]
                if '?' in method:
                    # Mangled name (destructor/constructor with @ chars).
                    # Demangle instead of skipping so the header gets the clean name.
                    _result = demangle_name(method if method.startswith('?') else '?' + method.lstrip('?'))
                    if _result:
                        _, method = _result

        if (not cls or not method) and addr:
            # [R91 2026-10-24·重归属战役 1b-头侧] 裸名收编：地址已路由（reattrib 门
            # 通过）⇒ 按归属类发头声明，**sig 用 decomp 形**；ida_structs 补充经下方
            # seen_addrs 让位 ⇒ 消除复核 A 实证的 ~30/59 头-体签名冲突（C2371/C2556 根）。
            try:
                from data import store as _store_r91
                _r91 = (getattr(_store_r91, 'routed_free', None) or {}).get(int(str(addr), 16))
            except (ValueError, ImportError, AttributeError):
                _r91 = None
            if _r91:
                cls, method = _r91
        if not cls or not method:
            continue
        sig = _reg_method_signature(cls, method, addr, source='decomp', decomp_entry=d,
                                    ann_entry=_ann_method_map.get((cls, _norm_addr_key(addr))))
        if str(addr).lower().replace('0x', '') in _va_addrs_cm and sig and '...' not in sig:
            sig = _add_varargs(sig)
        # P-A5h (2026-11-09): structs annotation methods[addr].name 覆盖 decomp 错名。
        # 与 stages/collect.py P-A5 同源裁决（头/体名字必须同源——否则体改名而
        # 头无声明 → C2039 is not a member，UIListBox Destroy_thunk_3de90 实证）。
        try:
            import annotation_view as _avh
            from data import store as _store_p5h
            _sph = _avh.struct_by_class(cls, store=_store_p5h)
            _anh = (_sph.get('methods', {}) or {}).get(addr) if _sph else None
            if _anh is None and _sph:
                _auh = str(addr).upper().replace('0X', '0x')
                for _kh, _vh in (_sph.get('methods', {}) or {}).items():
                    if str(_kh).upper() == _auh:
                        _anh = _vh
                        break
            _anh_name = _anh.get('name') if isinstance(_anh, dict) else None
            # [P0-3闭合 2026-11-17 T3] 注解名覆盖条件与 collect.py P-A5 对称化:
            # 注解名存在即覆盖(注解=唯一真值; 旧thunk限定=头体漂移C2039复发病灶)
            if _anh_name and _anh_name != method:
                method = _anh_name
        except Exception as _e5h:
            print('[P5H-EXC] %s: %s' % (addr, _e5h))
        # [T23-F1 退役 2026-11-19 N18 dtor 源级化] 删除形 dtor 名保持 ~Cls
        # （名槽=可推导标签, N18 律）；形态信息在注解 flags(deleting)。
        _is_del_dtor = False
        if method.startswith('~'):
            _sm = re.search(r'\((.*)\)\s*$', sig or '')
            _spl = [x.strip() for x in (_sm.group(1).split(',') if _sm else []) if x.strip()]
            _nonthis = [x for x in _spl if not re.search(r'\bthis\s*$', x)]
            if _nonthis:
                _is_del_dtor = True
        # Strip _misattrib_ prefix (same as collect.py)
        if cls.startswith('_misattrib_'):
            cls = cls[len('_misattrib_'):]
        # Skip only invalid/synthetic names; class filtering (system types,
        # nested types) is handled at output time in main().
        if not cls or '$' in cls or '<' in cls or not (cls[0].isalpha() or cls[0] == '_'):
            continue
        # Skip compiler-generated _scalar_dtor functions (handled by virtual ~ClassName())
        if not _is_del_dtor and _is_synthesized_member(method):   # [T4·修法D] 分类器接线
            seen_addrs.add(addr)
            continue
        if ' ' in method or '`' in method:
            continue
        # [__ovl_ 剥离退役 2026-11-04] 戳归一已下沉 annotation 层（撞名如实显形）。
        # 发射层不再剥戳/防撞——同名多址直接进 classes，由 cxx_gate/preflight 在数据层报真撞名；
        # 原「剥前防撞」守卫与 emit_cpp 盲剥判据不一致（声明侧防/定义侧剥）= C2084 分叉病灶。
        classes[cls].append((method, sig, addr))
        seen_addrs.add(addr)

    # Supplement: add methods from ida_structs.json that lack decomp JSONs
    # (tiny helpers like PopStack whose Hex-Rays decomp is too small to export)
    _ida_s = _get_ida_structs()
    # [#566] 幻影 ctor 抑制（默认关，PAL3_ENABLE_566_PHANTOM=1 开启）：
    # 判据①注解/IDA 有 Cls::Cls；②该 VA 无 decomp 体（_decomp_real_body_addrs）。
    # 缺一不可：只看地址会把真 ctor 误杀；只看名会把有体 ctor 误杀。
    _phantom_566 = bool(os.environ.get('PAL3_ENABLE_566_PHANTOM'))
    _bodies_566 = {str(a).lower() for a in _decomp_real_body_addrs()} if _phantom_566 else set()
    for _sname, _sinfo in _ida_s.items():
        if not isinstance(_sinfo, dict) or not _sinfo.get('methods'):
            continue
        # [S6 判据切换 2026-11-24·用户批准③] '_' 一刀切+白名单退役——
        #   统一走 should_skip_class(系统库∧伪影判定, 数据驱动)
        if should_skip_class(_sname):
            continue
        if '<' in _sname or '$' in _sname:
            continue
        for _addr_str, _minfo in _sinfo['methods'].items():
            if _addr_str in seen_addrs:
                continue
            _method = _minfo.get('name', '')
            if '::' in _method:
                _method = _method.rsplit('::', 1)[-1]
            _sig = _reg_method_signature(_sname, _method, _addr_str, source='annotation', ann_entry=_minfo)
            if _is_synthesized_member(_method) or _addr_str in _skip_addr_set():
                continue   # [T4·修法D] supplement 闸：合成物声明禁复活
            # Skip vtable-only (destructor-style) placeholders
            if not _method or '__vec_dtor' in _method:
                continue
            if _phantom_566 and _phantom_ctor_should_skip(_method, _sname, _addr_str, _bodies_566):
                continue
            classes[_sname].append((_method, _sig, _addr_str))
            seen_addrs.add(_addr_str)

    # [#270] sig_model.varargs=true ⇒ 方法声明补 `...`（跨来源统一，最后一步）。
    try:
        _va_names, _va_addrs, _va_cm = _annview.varargs_index(store=store)
        for _cname, _lst in classes.items():
            for _idx, (_m, _sg, _a) in enumerate(_lst):
                if not _sg or '...' in _sg:
                    continue
                if (_cname, _m) in _va_cm or str(_a).lower() in _va_addrs:
                    _lst[_idx] = (_m, _add_varargs(_sg), _a)
    except Exception:
        pass

    # Supplement: add methods from annotation known_methods
    # (virtual methods that lack decomp JSONs, e.g. UIWnd::OnMessage)
    # NOTE: Don't check seen_addrs — annotation known_methods are manually
    # curated and may reference the same address as a different class's method
    # (e.g. UIWnd::OnMessage at 0x445D10 = CGameData::OnMessage impl).
    # P1-5（第九批）：路径枚举收敛到 _annview.iter_structs（同样"排序 + 静默跳过坏文件"）
    _ann_dir = _annview.structs_dir()
    if os.path.isdir(_ann_dir):
        for _jf, _ad in _annview.iter_structs(directory=_ann_dir):
            _ann_cls = _ad.get('name', '')
            if not _ann_cls:
                continue
            _km = _ad.get('known_methods', {})
            if not _km:
                continue
            for _slot, _minfo in _km.items():
                if not isinstance(_minfo, dict):
                    continue
                _method = _minfo.get('name', '')
                _sig = _reg_method_signature(_ann_cls, _method, _minfo.get('address', ''), source='annotation', ann_entry=_minfo)
                _addr = _minfo.get('address', '')
                if not _method or not _addr:
                    continue
                if _is_synthesized_member(_method) or _addr in _skip_addr_set():
                    continue   # [T4·修法D] known_methods supplement 闸
                if _phantom_566 and _phantom_ctor_should_skip(_method, _ann_cls, _addr, _bodies_566):
                    continue
                # Check if this method already exists in this class
                _existing = [m for m, _, _ in classes.get(_ann_cls, []) if m == _method]
                if _existing:
                    continue
                classes[_ann_cls].append((_method, _sig, _addr))

    if _bad_json:
        print('[collect-ERR][header] %d bad decomp JSON(s) skipped — declarations lost' % _bad_json)
    return classes


def simplify_stl_type(t, cls_name=None):
    """Simplify IDA-exported full STL type to short compilable form.

    std::vector<T,std::allocator<T>> → vector<T>
    std::queue<T,std::deque<T,std::allocator<T>>> → queue<T>
    std::basic_string<char,std::char_traits<char>,std::allocator<char>> → string
    """
    # Iteratively simplify until stable
    for _ in range(5):
        prev = t
        # Remove std::allocator<...> parameter (always default)
        t = re.sub(r',\s*std::allocator<[^<>]*(?:<[^<>]*>)?[^<>]*>\s*', '', t)
        # Remove std::deque<T> second param in queue/stack (default container)
        t = re.sub(r',\s*std::deque<([^<>]+)>\s*', '', t)
        # std::basic_string<char,std::char_traits<char>> → std::string
        t = re.sub(r'std::basic_string<char,\s*std::char_traits<char>\s*>', 'std::string', t)
        t = re.sub(r'std::basic_string<char>', 'std::string', t)
        if t == prev:
            break
    # Strip std:: prefix (pal3_stl.h has 'using namespace std')
    t = t.replace('std::', '')
    # Strip own class prefix for nested types inside class body
    if cls_name:
        t = re.sub(r'\b%s::' % re.escape(cls_name), '', t)
    # [C2501 修 2026-10-19·P2] 合成名→具名顶替（渲染层置换 ✓ 闭环收口）
    t = _supersede_type_name(t)
    # Clean up extra spaces
    t = re.sub(r'\s+', ' ', t).strip()
    # Remove trailing space before >
    t = re.sub(r'\s+>', '>', t)
    return t


# STL/模板成员尺寸 —— **本工具链实测**（2026-09-22；不是猜）
# 为什么必须：`_estimate_member_size` 原先对无法识别的类型一律 `return 4` ✗
#   ⇒ `std::vector<int>`（真实 16）被当 4 ⇒ tail/gap 链错位
#   ⇒ 实测 `UIListBox` 尺寸 1220 vs 注解 1208（**+12**），而它**被 26 个类按值内嵌** ⇒ 沿 DAG 传播 ✗
# 实测命令与结果（MSVC6 SP0 + 本仓 `pal3_stl.h` shim）：
#   vector<int>=16 · string=16 · stack<int>=48 · queue<int>=48 · deque<int>=48 · list<int>=12 ·
#   map<int,int>=4096 · set<int>=4096（map/set 是 shim 的自定义实现 ⇒ 大但真实 ✓）
_STL_MEMBER_SIZES = {
    'vector': 16, 'string': 16, 'basic_string': 16,
    'list': 12, 'stack': 48, 'queue': 48, 'deque': 48,
    'map': 4096, 'set': 4096, 'multimap': 4096, 'multiset': 4096,
}



def _type_has_8byte_alignment(mtype):
    """Return True when a member type forces 8-byte class alignment (VC6)."""
    if isinstance(mtype, dict):
        return False
    t = normalize_ida_int_types(str(mtype)).strip()
    if '*' in t:
        return False
    t = re.sub(r'\[[^\]]*\]', '', t)
    toks = set(re.findall(r'[A-Za-z_]\w*', t))
    return bool(toks & {'double', '__int64', 'int64'})


def _estimate_member_size(mtype):
    """Estimate size of a member from its type string."""
    # 2026-12-19: ida_structs/内联 UDT 可能给出 `signed __int16` 等 IDA 拼写；
    # 不做归一化时下面精确匹配表全部落空，默认按 4 字节估计，导致后续 gap 错位
    # （PalScript::m_RoleSlotArray.overlay.m_EncampSound 被编译到 +0x36a 而非 +0x36c）。
    mtype = normalize_ida_int_types(str(mtype))
    # F68（第 120 轮）：**数组必须先于指针判断**。
    # 原实现首行是 `if '*' in mtype: return 4`，于是 `gbTexture *[16]` 被判成 4 字节
    # （只算一个指针，忽略 16 个元素）⇒ 循环的 gap 决策据此多补 60 字节。
    # 实测（编译期探针 + 生成头）：`UITextureArray` 的 `m_ptex[16]`（64 字节）后又被补了
    # `char _gap_004[60]; // +0x4`，使其 `m_num` 由注解 0x40 被推到 0x7C（+60）、
    # 类尺寸 0x80（注解 0x44）—— 这就是本会话最后追到的"尺寸错类型级联链"的**唯一根**：
    # UIListBox +96 ⇐ UIScrollBar +96 ⇐ `m_texarray`(UITextureArray) +96 ⇐ 本行。
    # 数组分支内部会 `_estimate_member_size(base)` 递归，指针基类型仍返回 4 ✓。
    arr_match = re.search(r'\[((?:0x[0-9a-fA-F]+|\d+))\](?:\[((?:0x[0-9a-fA-F]+|\d+))\])?$', mtype)
    if arr_match:
        base = mtype[:arr_match.start()].strip()
        count_str = arr_match.group(1)
        count = int(count_str, 16) if count_str.startswith('0x') else int(count_str)
        count2_str = arr_match.group(2)
        count2 = int(count2_str, 16) if count2_str and count2_str.startswith('0x') else (int(count2_str) if count2_str else 1)
        return _estimate_member_size(base) * count * count2
    # Pointer types (after arrays: `T *[N]` is an array of pointers, not a pointer)
    if '*' in mtype:
        return 4
    # Known sizes
    t = mtype.strip()
    if t in ('char', 'signed char', 'unsigned char', 'BYTE', '_BYTE', 'bool'):
        return 1
    if t in ('short', 'unsigned short', 'signed short', 'WORD', '_WORD', 'wchar_t'):
        return 2
    if t in ('int', 'unsigned int', 'signed int', 'long', 'unsigned long', 'DWORD',
             '_DWORD', 'UINT', 'LONG', 'BOOL', 'HRESULT', 'float', 'HWND',
             'HANDLE', 'HINSTANCE', 'HDC', 'LPVOID'):
        return 4
    if t in ('double', '__int64', 'LONGLONG', 'ULONGLONG'):
        return 8
    # Strip nested class prefix: C2DSpark::tagSpark -> tagSpark
    if '::' in t:
        t = t.rsplit('::', 1)[-1]
    # 枚举恒 4 字节（MSVC6 ABI；ida_structs 的 size=1 是 IDB 导入伪影 ✗，见 _GBENGINE_ENUMS 处注释）
    if _is_known_enum(t):
        return 4
    # Struct/class 尺寸来源必须**穷尽**，否则 gap 决策会系统性错。
    #
    # F1（2026-09-15 独立复核 `761ba967` 发现，captain 定位并修正）：
    # 本处原先**只**查 `_get_ida_structs()`（= `asm/pal3/ida_structs.json`），有两个缺口：
    #   ① 键名失配：该文件用的是 `'size'`，而这里读 `'binary_size'` ⇒ 即便命中该文件也拿不到值；
    #   ② 来源不全：**全管线没有任何地方读 `data/annotations/sdk_types.json`**
    #      ⇒ SDK 类型（如 `tagRECT`，sdk_types 里 `binary_size=16`）在此无处可查，返回 4。
    # 实证（UIWnd）：注解成员偏移 `[0,4,8,12,16,32,...]`（与 ida_structs 完全一致），
    # `m_rect` 为 `tagRECT` 且下一成员在 +32 ⇒ 它实占 16 字节；但因②被判为 4 字节，
    # 生成头里出现 `char _gap_014[12]; // +0x14` 这种**错误补齐**，后续 gap 链随之错位。
    #
    # 修复：按 `ida_structs['size']` → 注解 `binary_size` → `sdk_types['binary_size']` 依次查。
    # 仅影响 **尺寸估计**（gap/偏移决策），不改变类型发射，故风险局部化。
    try:
        ann = _get_ida_structs()
        ann_s = ann.get(t, {})
        sz = ann_s.get('size') or ann_s.get('binary_size')
        if sz and sz != '?':
            return int(sz)
    except Exception:
        pass
    try:
        sdk = _get_sdk_type_sizes()
        sz = sdk.get(t)
        if sz:
            return int(sz)
    except Exception:
        pass
    # STL/模板成员：用**实测**尺寸（见 `_STL_MEMBER_SIZES` 注释）✓
    _base = t.split('<')[0].strip().split('::')[-1].strip()
    if _base in _STL_MEMBER_SIZES:
        return _STL_MEMBER_SIZES[_base]
    # Default: assume 4 bytes (int-sized)
    return 4


def _emit_nested_struct(scope_node, nested_methods, is_data, parent_name, indent=4):
    """Recursively emit nested struct/enum definition with members + methods.
    
    Args:
        scope_node: ScopeNode whose children to emit
        nested_methods: dict of {short_name: [(method_name, sig, addr), ...]}
        is_data: ida_structs.json data dict
        parent_name: parent class name (for this param stripping)
        indent: base indentation level (4 per nesting level)
    
    Returns:
        list of lines (str) for the nested struct/enum definition(s)
    """
    _reg = get_type_registry()
    lines = []
    for _child in scope_node.children:
        _nt_full = _child.full_name
        _indent = " " * indent

        # [R-4 2026-11-24·用户批准重设计] 嵌套枚举值源 = registry(注解唯一真相,
        #   保号值直写)。IDB _enums 不再是值源(NUMSTATE 丢失/u64 伪影教训)。
        #   registry 无条目且无结构内容 → 不渲染(gbengine 头/裁决队列所有;
        #   空壳渲染=伪值静默降级, 废除)。
        _reg_e = _reg.enum_entry(_nt_full) or _reg.by_short(_child.short_name)
        _nt_struct = is_data.get(_nt_full, {})
        _nt_members = _nt_struct.get('data_members', [])
        _nt_methods = (nested_methods or {}).get(_child.short_name, [])
        if _reg_e is not None and _reg_e.get('values'):
            lines.append("")
            lines.append("%senum %s {" % (_indent, _child.short_name))
            for _vk in sorted(_reg_e['values'].keys(),
                             key=lambda k: _reg_e['values'][k]):
                _vv = _reg_e['values'][_vk]
                lines.append("%s    %s = %s," % (_indent, _vk, _vv))
            lines.append("%s};" % _indent)
        elif _nt_members or _nt_struct.get('size'):
            # Emit as struct (original logic)
            
            lines.append("")
            lines.append("%sstruct %s {" % (_indent, _child.short_name))
            
            # Members
            if _nt_members:
                for _dm in _nt_members:
                    _t = _dm.get('type', 'int')
                    _n = _dm.get('name', '')
                    _t = re.sub(r'\b' + re.escape(parent_name) + r'::', '', _t)
                    _arr = re.search(r'(\[.*\])$', _t)
                    if _arr:
                        _t = _t[:_arr.start()].strip()
                        _n = _n + _arr.group(1)
                    lines.append("%s    %s %s;" % (_indent, _t, _n))
            elif _nt_struct.get('size'):
                _sz = _nt_struct['size']
                lines.append("%s    unsigned char _pad[%d];" % (_indent, _sz))
            
            # Methods
            if _nt_methods:
                if _nt_members or _nt_struct.get('size'):
                    lines.append("")
                _seen = set()
                for _mname, _msig, _maddr in _nt_methods:
                    _mn = _mname.split('::')[-1]
                    _ret, _cc, _params, _ret_right = parse_signature(_msig)
                    if '__thiscall' in _cc and _params:
                        _plist = split_params(_params)
                        if _plist and (re.search(r'\*(\w+\s+)?this\b', _plist[0])
                                       or _plist[0].startswith(parent_name + ' ')):
                            _plist = _plist[1:]
                        _params = ', '.join(_plist)
                    if _ret:
                        _d = "%s %s(%s)" % (_ret, _mn, _params)
                        if _ret_right:
                            _d = "%s %s(%s)%s" % (_ret, _mn, _params, _ret_right)
                    else:
                        _d = "%s(%s)" % (_mn, _params)
                    if _d not in _seen:
                        _seen.add(_d)
                        lines.append("%s    %s; // %s" % (_indent, _d, _maddr))
                lines.append("")
            
            # Recursive
            if _child.children:
                lines.extend(_emit_nested_struct(_child, nested_methods, is_data,
                                                  parent_name, indent + 4))
            
            lines.append("%s};" % _indent)
    
    return lines



# vptr 成员的命名（注解用 `__vftable`；IDA 导出里有的是 `_vftable`）—— 2026-09-21
_VPTR_MEMBER_NAMES = ('__vftable', '_vftable', '__vfptr', '_vfptr')


def _offset0_is_vptr_member(cls_name):
    """注解是否**已在 offset 0 计入 vptr**（即 offset0 的成员是 vptr 本身）。

    为什么需要（2026-09-21 实测，`tools/audit_type_layout.py` 的编译器裁判发现）：
      * `vtables` 存在、offset0 = `__vftable`/`_vftable` ⇒ 注入虚析构**正确**
        （`CGameData`/`RoleSystem`/`UIWnd` 等 30 个类：审计 **0 冲突** ✓）
      * `vtables` 缺失、offset0 是**数据成员**（`SceneMgr.m_pGfxMgr` / `CCBCamControl.m_CCT` /
        `CCBRoleState.m_sCombatDialog`）⇒ 注入虚析构会**引入 vptr 并覆盖该成员**，
        使**全部成员偏移 +4** ✗（审计显示 `N/N` 全成员冲突）
    实测因果：删掉 `SceneMgr` 那行注入后 `SceneMgr::Create` 字节匹配 **25.5% → 80.6%** ✓
    """
    s = _get_ida_structs().get(cls_name) or {}
    # ① 注解声明了 vtables ⇒ 布局已计入 vptr ✓
    if s.get('vtables'):
        return True
    # ② offset0 本身是 vptr 成员（`data_members` 不含 vptr，真正的 vptr 在 `_variants['0']`）
    for dm in (s.get('data_members') or []):
        if isinstance(dm, dict):
            try:
                off = int(dm.get('offset') or -1)
            except (TypeError, ValueError):
                off = -1
            if off == 0 and str(dm.get('name') or '') in _VPTR_MEMBER_NAMES:
                return True
    v = (s.get('_variants') or {}).get('0')
    if isinstance(v, dict) and str(v.get('name') or '') in _VPTR_MEMBER_NAMES:
        return True
    return False


import os as _os_annotations

def _vfptr_slot_marked(cls_name):
    """注解 offset0 成员是否带 vfptr_slot 标记（取证后的显式声明，优先级最高）✓"""
    try:
        _p = _annview.struct_path(cls_name)
        ann = json.load(open(_p, encoding='utf-8'))
        for k, v in (ann.get('known_members') or {}).items():
            if int(k, 16) == 0 and isinstance(v, dict) and v.get('vfptr_slot'):
                return True
    except Exception:
        pass
    return False


def _offset0_vptr_placeholder(cls_name):
    """offset0 成员是否恰为**标准 vptr 占位**（vptr 名 ∧ void* ∧ 无 vtable 槽）✓

    2026-09-23（CEff* 家族注入门）：只对"占位可被 F59 幻影清除机制精确移除"的类注入
    虚析构 —— 上一轮宽门把 +0 成员不是 void* 型 vptr 占位的类也注入了 ⇒ 占位数据 +
    隐式 vptr 双占 ⇒ S2 0/205 灾难 ✗（已回退）。影响面实测 52 类，全为 CEff* 家族 ✓
    """
    s = _get_ida_structs().get(cls_name) or {}
    if s.get('vtables'):
        return False
    cand = None
    for dm in (s.get('data_members') or []):
        if isinstance(dm, dict) and int(dm.get('offset') or -1) == 0:
            cand = dm
            break
    if cand is None:
        v = (s.get('_variants') or {}).get('0')
        if isinstance(v, dict):
            cand = v
    return bool(cand) and str(cand.get('name') or '') in _VPTR_MEMBER_NAMES \
        and str(cand.get('type') or '') == 'void *'


_dup_reports = []   # [真重复collect 2026-11-17] generate_header全程收集, main末尾统一assert(APPLY_GATE_OFF可关)




def _amend_varargs_in_lines(lines, va_set=None):
    """[#270] 头文件行级兜底：含 `//0x<addr>` 且该址注解 varargs=true ⇒ 参数表补 `...`。

    va_set 仅供单测注入；None 时走 store 派生集合。
    """
    _va = _varargs_addr_set() if va_set is None else set(va_set)
    if not _va:
        return lines
    _out = []
    for _l in lines:
        _m = re.search(r'//\s*(0x[0-9a-fA-F]+)', _l)
        if _m and '...' not in _l:
            try:
                _k = '%x' % int(_m.group(1), 16)
            except ValueError:
                _k = _m.group(1).lower().replace('0x', '')
            if _k in _va:
                _l = _add_varargs(_l)
        _out.append(_l)
    return _out


def _needs_default_ctor_decl(cls_name, base_names):
    """[#639] 无 ctor 注解的派生类若基类无默认 ctor（SDK 基类常见），隐式默认
    ctor 被删 ⇒ 构造点 C2512。补一条默认 ctor 声明，让派生类的合成 ctor 可编译。

    [2026-12-17 修正] 基类判定不能只看「有无 ctor 注解」：注解类无 ctor 注解
    ⇒ 生成头不声明 ctor ⇒ 编译器合成隐式默认 ctor（UIDialog : UIWnd 自身有
    默认 ctor 注解，UIDialog 的合成默认 ctor 可用），旧判据据此误补
    MUIDialog(); 声明（无定义 ⇒ link 未解析 ??0MUIDialog@@QAE@XZ）。
    改为递归判定基类是否可默认构造：
      · 有默认 ctor 注解 → 可
      · 有 ctor 注解但全带参 → 不可
      · 无 ctor 注解 → 其 bases 全部可默认构造则可；无 bases → 可
      · 域排除/手写 SDK 头（should_skip_class）或无注解 → 保守按不可（维持原行为）
    """
    try:
        ann = _annview.struct_by_class(cls_name) or {}

        _short = cls_name.split('::')[-1]

        def _has_default_ctor(entry, owner=None):
            _own = (owner or cls_name).split('::')[-1]
            for _m in (entry.get('methods') or {}).values():
                if not isinstance(_m, dict) or not _m.get('name'):
                    continue
                _n = str(_m.get('name'))
                if _n not in (_own, 'ctor', _own + '::' + _own):
                    continue
                _sm = _m.get('sig_model') or {}
                _ps = _sm.get('params')
                if not _ps and not _sm.get('varargs'):
                    return True
                if not _sm:
                    return True
            return False

        def _base_constructible(name, _seen=()):
            if name in _seen:
                return False
            if should_skip_class(name):
                return False
            _ba = _annview.struct_by_class(name)
            if _ba is None:
                return False
            _own = name.split('::')[-1]
            if _has_default_ctor(_ba, name):
                return True
            for _m in (_ba.get('methods') or {}).values():
                if not isinstance(_m, dict):
                    continue
                _n = str(_m.get('name') or '')
                if _n in (_own, 'ctor', _own + '::' + _own) \
                        or 'ctor' in (_m.get('flags') or []):
                    return False
            _bases = [str(_b.get('name')) for _b in (_ba.get('bases') or [])
                      if isinstance(_b, dict) and _b.get('name')]
            if not _bases:
                return True
            return all(_base_constructible(_b, _seen + (name,)) for _b in _bases)

        # 已声明任意 ctor（含带参 ctor）的类不得再补默认 ctor 声明：
        # 否则会造出二进制不存在的重载（RoleCamera(gbGfxManager*) 场景），
        # 且掩藏真实基构造初始化需求。
        for _m in (ann.get('methods') or {}).values():
            if not isinstance(_m, dict):
                continue
            _n = str(_m.get('name') or '')
            if _n in (_short, 'ctor', _short + '::' + _short) \
                    or 'ctor' in (_m.get('flags') or []):
                return False
        if _has_default_ctor(ann) or not base_names:
            return False
        for _b in base_names:
            if not _base_constructible(_b):
                return True
        return False
    except Exception:
        return False

def generate_header(cls_name, ida_struct, methods, known_classes=None, enum_names=None,
                    colliding_enums=None, template_expr=None, template_param_count=0,
                    nested_types=None, nested_methods=None, scope_node=None):
    """Generate a complete header for one class.
    
    ida_struct: struct definition from ida_structs.json (export output, NOT raw PDB).
                Contains data_members, size, bases from IDB after annotation apply.
    methods:    function definitions collected from decomp JSONs.
    """
    seen_methods = set()  # populated by the method-decl loop below; also read by the scalar-wrapper ctor block
    # [C阶段 flags化 2026-11-17 用户裁定] ctor/dtor 身份唯一决策源=注解flags字段
    #   (B阶段迁移: 254 dtor + 137 ctor, 证据链逐条)。名字形态推断退役。
    _flags_dtor_addrs = set()
    # [继承槽所有权 2026-11-17 assert首猎#4] 被覆写的继承槽归方法循环(自有址)——
    #   槽循环只发未被覆写的继承槽+自有槽。CCBResultWindow OnMessage实证:
    #   覆写@0x5195e0 + 继承槽@0x445d10 双声明。
    _corpus_method_names = {str(_m0) for _m0, _s0, _a0 in (methods or [])}
    _corpus_addr_set = {str(_a0).lower() for _m0, _s0, _a0 in (methods or []) if _a0}
    _flags_ctor_addrs = set()
    has_dtor_decl = False   # [所有权唯一化 2026-11-17] 槽位循环dtor分支置位; 方法循环查它
    try:
        for _fa, _fm in ((_annview.struct_by_class(cls_name) or {}).get('methods') or {}).items():
            if isinstance(_fm, dict):
                _fl = _fm.get('flags') or []
                if 'dtor' in _fl:
                    _flags_dtor_addrs.add(str(_fa).lower())
                if 'ctor' in _fl:
                    _flags_ctor_addrs.add(str(_fa).lower())
        # [T1善后 2026-11-18] 槽级身份flags——折叠载体条目退役(N17唯一所有者)后,
        #   dtor身份注解落槽记录(vtable_slot.flags); 消费端同权读取(铁律3 flags唯一决策源)
        for _vt_f in ((_annview.struct_by_class(cls_name) or {}).get('vtables') or []):
            for _sl_f in (_vt_f.get('slots') or []):
                if isinstance(_sl_f, dict) and 'dtor' in (_sl_f.get('flags') or []):
                    _flags_dtor_addrs.add(str(_sl_f.get('addr') or '').lower())
    except Exception:
        pass
    lines = ["#pragma once"]

    # [模板映射消费 20261124] mapped 模板实例化:
    #   发模板定义(一次)+实例化别名头 —— 声明还原, 不走普通 struct 渲染
    try:
        _tpl_map = json.load(open(_annview.annotation_json_path('templates.json'),
                                  encoding='utf-8'))
        _inst = _tpl_map.get('instantiations', {}).get(cls_name)
    except Exception:
        _inst = None
    if _inst is not None:
        _tdef = (_tpl_map.get('templates', {}).get(_inst.get('template', '')) or {}).get('decl_lines') or []
        _args = _inst.get('args') or []
        _full = ', '.join(_args)
        _alias = _inst.get('alias') or cls_name
        _lines = ['#pragma once',
                  '// [模板还原 20261124] %s<%s> → %s (映射表消费)' % (
                      _inst.get('template', ''), _full, cls_name),
                  '#include "pal3/ida_defs.h"', '']
        _lines.extend(_tdef)
        # [模板形直呼 2026-11-24·用户裁定] 别名 typedef 垫片退役(默认不再发);
        #   templates.json instantiation 显式 "alias": true 才发(数据驱动)。
        if _inst.get('alias'):
            _lines.append('typedef %s<%s> %s;' % (_inst['template'], _full, _alias))
        return '\n'.join(_amend_varargs_in_lines(_lines)) + '\n'

    # [P3b POD 早退退役 2026-11-24] 无成员伪类不再 typedef 化(静默降级废除):
    #   枚举伪影→registry 枚举头(R-4); RTTI 真结构→按真成员渲染(暴露原则);
    #   标量别名→type_aliases.json 唯一通道。真值渲染或显式留痕, 无第三态。
    lines.append('// Auto-generated: %s' % (
        template_expr if template_expr else cls_name))
    # standalone-compile base: Win32 primitives + Hex-Rays ttl aliases
    lines.append('#include "pal3/ida_types.h"')
    lines.append("")

    # Overlay annotation known_members on top of ida_struct data for naming AND
    # typing (annotations are the source of truth for usage-evidenced member
    # retypes). Default ON after the 2026-09-13 reconciliation pass (NameSys
    # bitset/UIStatic.m_text aligned to export; rich union specs guarded);
    # opt out with PAL3_HEADER_OVERLAY=0. Str type/name specs only — rich
    # dict specs (union/nested layouts) belong to apply_annotations/IDA.
    _overlaid = None
    if os.environ.get('PAL3_HEADER_OVERLAY', '1') != '0' \
            and ida_struct and ida_struct.get('data_members'):
        _overlaid = list(ida_struct['data_members'])
        try:
            _ann_json = _annview.struct_by_class(cls_name)
            _ann_km = {}
            if _ann_json:
                _ann_km = _ann_json.get('known_members', {}) or {}
            if _ann_km:
                _ann_sinfo = ida_struct
                _base_size = _ann_sinfo.get('base_size', 0) or 0
                # Annotation offsets are absolute, ida_struct offsets are relative
                # to derived start. Union variants use '<off>_<n>' keys (12, 12_1,
                # ...) — match them to same-offset export members in variant order
                # instead of int()ing the whole key ('12_1' would parse as 121).
                _ann_by_off = defaultdict(list)
                for k, v in _ann_km.items():
                    _km = re.match(r'^(\d+)(?:_(\d+))?$', str(k))
                    if not _km:
                        continue
                    _off = max(0, int(_km.group(1)) - _base_size)
                    _vi = int(_km.group(2)) if _km.group(2) else 0
                    _ann_by_off[_off].append((_vi, v))
                for _off in _ann_by_off:
                    _ann_by_off[_off].sort(key=lambda t: t[0])
                for _m in _overlaid:
                    _moff = _m.get('offset', -1)
                    _entries = _ann_by_off.get(_moff)
                    if _entries:
                        _vi, _ao = _entries.pop(0)
                        # Rich annotation specs (union dicts, nested struct
                        # lists, template idioms like std::bitset<>) belong to
                        # apply_annotations/IDA, not the simple header emitter
                        # — applying them here renders invalid C++.
                        if not isinstance(_ao, dict):
                            continue
                        if isinstance(_ao.get('type'), str):
                            _m['type'] = _ao['type']
                        if isinstance(_ao.get('name'), str) and _ao['name']:
                            _m['name'] = _ao['name']
        except Exception as _ovl_e:
            # P1-5 诊断（临时）：原先这里是 `except Exception: pass`，
            # 会把"覆盖逻辑整体失效"这类事故**静默吞掉**。改为出声以定位。
            import sys as _ovl_sys
            print('[OVERLAY-DIAG] %s: overlay block raised %s: %s'
                  % (cls_name, type(_ovl_e).__name__, _ovl_e), file=_ovl_sys.stderr)

    # Embed colliding enums (case-insensitive FS collision) before class definition
    if colliding_enums:
        for ename, edata in colliding_enums:
            values = edata.get('values', {})
            lines.append('enum %s {' % ename)
            for vname, vval in sorted(values.items(), key=lambda x: int(x[1])):
                lines.append('    %s = %s,' % (vname, vval))
            lines.append('};')
            lines.append('')

    # Analyze references: include vs forward declare
    include_types = set()  # need full definition (value members, inheritance)
    fwd_types = set()      # pointer only, forward declare suffices

    PRIMITIVES = {'int', 'char', 'float', 'double', 'unsigned', 'void', 'long',
                  'short', 'bool', 'BYTE', 'WORD', 'DWORD', 'UINT', 'HRESULT',
                  '__int64', 'unsigned char', 'unsigned int', 'unsigned long',
                  'unsigned short', 'unsigned __int64', 'wchar_t',
                  '__int8', '__int16', '__int32', 'unsigned __int8',
                  'unsigned __int16', 'unsigned __int32',
                  '_BYTE', '_WORD', '_DWORD', '_QWORD', '_UNKNOWN',
                  'CHAR', 'WCHAR', 'LONG', 'ULONG', 'INT', 'UINT',
                  'BOOL', 'SIZE_T', 'size_t', 'LPCSTR', 'LPSTR',
                  'LPCWSTR', 'LPWSTR', 'LPVOID',
                  'const', 'signed', 'unsigned __int8',
                  'struct', 'class', 'enum', 'union', 'static', 'extern',
                  'virtual', 'inline', 'register', 'volatile', 'mutable',
                  '__thiscall', '__cdecl', '__stdcall', '__fastcall'}

    # [S5 退役 2026-11-24·用户批准v2] WINDOWS_CRT_TYPES 硬编码集退役——
    #   数据源 = registry external 域(sdk_types provided_by 迁册 + prelude 扫描)。
    #   局部名保留使 ~30 消费点零改动; 等价性=五集合并集 ⊆ registry.external
    #   机械断言 + S2 读数/头 diff 把关。
    SYSTEM_TYPES = set(get_type_registry().external.keys())

    # gbengine types — have headers in include/gbengine/, need include or fwd-declare
    # Build mapping: type_name -> header file path (relative to include/)
    GBENGINE_HEADER_DIR = PROJECT_ROOT / "include" / "gbengine"
    _gbengine_type_to_header = {}
    if GBENGINE_HEADER_DIR.exists():
        for hf in GBENGINE_HEADER_DIR.glob("*.h"):
            with open(hf, 'r', encoding='utf-8', errors='replace') as fh:
                for line in fh:
                    name = _class_decl_name(line)
                    if name:
                        header_path = "gbengine/%s" % hf.name
                        is_definition = ('{' in line or ':' in line)
                        # Prefer headers with full definitions over forward declarations
                        if name not in _gbengine_type_to_header or is_definition:
                            _gbengine_type_to_header[name] = header_path

    # Inheritance -> include (simplify template names same as in class declaration)
    try:
        _ann_base_ref = _get_ida_structs()
        _ann_base_info = _ann_base_ref.get(cls_name, {})
        # [真相源迁移 2026-10-20] 只读 `bases`（base_class 已废弃删除）
        _base_list = _base_names(_ann_base_info)
        for b in _base_list:
            if b in _template_callform_map():
                continue   # [模板形直呼] 打平名→定义头 include 由基类循环供给
            bname = b.split('<')[0] if '<' in b else b
            if '::' not in bname:
                include_types.add(bname)
    except:
        pass



    # Load template map early — needed for data member analysis below
    _template_map = {}
    # 2026-09-20 审计 P1-5（第七批）：收敛到单一读点 annotation_view。
    # 语义保持：同样先 `exists` 守卫、同样**不捕获异常**（损坏时抛出）。
    if os.path.exists(_annview.template_bases_path()):
        _tpl_data = _annview.template_bases()
        for _k, _v in _tpl_data.items():
            if not _k.startswith('_'):
                _template_map[_k] = _v['template']

    # Scan annotation data_members for type references (includes/forward-decls)
    needs_stl = False
    try:
        ann_data_ref = _get_ida_structs()
        ann_struct_ref = ann_data_ref.get(cls_name, {})
        ann_variants = ann_struct_ref.get('_variants', {})
        for m in ann_struct_ref.get('data_members', []):
            mtype = m.get('type', '')
            # Restore annotation-preserved array type for include scanning
            _restored = ann_variants.get(str(m.get('offset','')), {}).get('type', '') if m.get('offset') is not None else ''
            if _restored and '[' in _restored and _restored.count('[') <= 1:
                _elem = _restored.split('[')[0].strip()
                if _elem not in PRIMITIVES and _elem not in SYSTEM_TYPES and _get_ida_structs().get(_elem, {}).get('data_members'):
                    mtype = _restored
            is_ptr = '*' in mtype
            # Detect STL template usage → need pal3_stl.h
            if '<' in mtype and ('std::' in mtype or any(
                    kw in mtype for kw in ('vector<', 'queue<', 'deque<', 'list<',
                                           'stack<', 'map<', 'string<', 'bitset<'))):
                needs_stl = True
                # Extract template argument types for include/fwd-declare
                # e.g. std::vector<ArcScene,...> → ArcScene needs include
                arg_types = re.findall(r'<\s*([A-Za-z_]\w*)', mtype)
                for at in arg_types:
                    if at == cls_name or at in PRIMITIVES or at in SYSTEM_TYPES:
                        continue
                    if at in ('std', 'char', 'float', 'int', 'unsigned'):
                        continue
                    # Template args used by value inside container → need full def
                    if at + ' *' not in mtype:
                        include_types.add(at)
                    else:
                        fwd_types.add(at)
                continue
            base = re.sub(r'\[(?:0x[0-9a-fA-F]+|\d+)\]', '', mtype).replace('*', '').strip()
            # [C2501 修 2026-10-19·include 面] 顶替前置：合成名→具名后再分类
            # （原按合成名分类 ⇒ 顶替后名**未入 include 面** ✗ C2501 missing
            # storage-class ×1534——值员需全定义非前向 ✓ include_types 走）
            base = _supersede_type_name(base)
            if not base or base == cls_name or base in PRIMITIVES or base in SYSTEM_TYPES:
                continue
            # 2026-09-26：嵌套限定类型（如 CParticleSystem::EmitterAttribute、
            # PlayerMgr::PoisonState）此前被直接跳过——既不 include 也不前向声明，
            # 导致 CEmitter.h/KeyFrame.h/ArcLocale.h S1 失败（C2146/C2501）。
            # 嵌套类型必须随容器完整定义（值成员需要定义，指针成员的
            # `struct Cls::Nested;` 前向声明语法也不可用）⇒ include 容器头。
            # 注意：此处不能调用 _valid_type_name（它在本函数后段才定义，
            # NameError 会被外层 except: pass 静默吞掉整个扫描）⇒ 内联校验。
            if '::' in base:
                cont = base.split('::')[0].strip()
                if (cont and cont != cls_name and cont not in PRIMITIVES
                        and cont not in SYSTEM_TYPES
                        and re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', cont)
                        and '$' not in cont):
                    include_types.add(cont)
                continue
            if '<' in base:
                continue
            if base.startswith('_inline_'):
                continue
            if is_ptr:
                fwd_types.add(base)
            else:
                if base.startswith('_inline_'):
                    continue
                include_types.add(base)
        # Also scan _variants type references for include resolution
        for _v_off, _v_info in ann_variants.items():
            for _vv in _v_info.get('_variants', []):
                _vt = _vv.get('type', '')
                if _vt and _vt != 'struct' and _vt not in PRIMITIVES and _vt not in SYSTEM_TYPES and _valid_type_name(_vt):
                    include_types.add(_vt)
        # Also scan _inline_ types for member type references (for inline rendering)
        for m in ann_struct_ref.get('data_members', []):
            mtype = m.get('type', '')
            if not mtype.startswith('_inline_'):
                continue
            _inline_data = _get_ida_structs().get(mtype, {})
            for _idm in _inline_data.get('data_members', []):
                _it = _idm.get('type', '')
                if _it.startswith('$') or _it.startswith('_inline_'):
                    continue
                _base = re.sub(r'\[(?:0x[0-9a-fA-F]+|\d+)\]', '', _it).replace('*', '').strip()
                if _base and _base not in PRIMITIVES and _base not in SYSTEM_TYPES and _valid_type_name(_base):
                    include_types.add(_base)
    except:
        pass

    # Also scan method signatures for type references (all pointer/ref -> fwd_types)
    # Use annotation-overridden signatures when available, since decomp JSON signatures
    # may be stripped/simplified (e.g. "virtual void(char*)" losing original types).
    _ann_sigs_by_addr = {}
    try:
        _ann_md = _get_ida_structs()
        _ann_ms = _ann_md.get(cls_name, {}).get('methods', {})
        # [导出层sig退役迁移 2026-11-18] export schema已signature→sig_model
        #   (子agent T3), 本扫描源直读signature读空 ⇒ fwd声明全丢(C2061回归,
        #   Actor/tagActionCommand实证)。切sm_text结构化渲染。
        for _k, _v in _ann_ms.items():
            _ann_sigs_by_addr[_k] = sm_text(_v)
    except:
        pass

    if methods:
        for method_name, sig, addr in methods:
            # Scan BOTH signature sources: the collected (decomp) sig that the
            # renderer will actually print, and the annotation override. They
            # can diverge; scanning only one risks missing a type that the
            # other source renders (e.g. RunEffGroup's CEffSParticle param).
            # Extra forward declarations are legal C++ — a superset is safe.
            _sigs_to_scan = [sig]
            _ann_s = _ann_sigs_by_addr.get(addr, '')
            if _ann_s:
                _sigs_to_scan.append(_ann_s)
            for _scan_sig in _sigs_to_scan:
                all_types_in_sig = re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*)\b\s*\*', _scan_sig)
                for t in all_types_in_sig:
                    if t == cls_name or t in PRIMITIVES or t in SYSTEM_TYPES:
                        continue
                    if '::' in t or '<' in t:
                        continue
                    fwd_types.add(t)
                # Also check return type (non-pointer custom types)
                ret_match = re.match(r'^(?:static\s+)?(\w+)\s', _scan_sig)
                if ret_match:
                    rt = ret_match.group(1)
                    if rt not in PRIMITIVES and rt not in SYSTEM_TYPES and rt != cls_name and rt != 'void':
                        fwd_types.add(rt)   # [S1 修] 声明侧按值返回只需前置(C++ 标准);
                                            #   include 语义=定义/值员; 前版致循环 include
                                            #   (CCBFiveNimbusWindow↔UIFrameWnd C2504×230)
                # [R-5 2026-11-24·用户批准重设计] 按值参数逐参 token 化入
                #   include/fwd 面——旧正则只匹配 `Type *` 指针形, 按值参数
                #   (ECBStageTaskState 实证)不入接线 = C2061×46 族根因。
                #   按值语义 ⇒ include_types(完整定义); 解析失败跳过(容错不掩盖)。
                try:
                    _ret2, _cc2, _params2, _rr2 = parse_signature(_scan_sig)
                    if _params2:
                        for _pt in split_params(_params2):
                            _bt = re.sub(r'\[[^\]]*\]', '', _pt)
                            _bt = re.sub(r'\b(?:const|unsigned|signed|struct|class|enum|union|volatile)\b',
                                         '', _bt)
                            _bm = re.match(r'\s*([A-Za-z_][A-Za-z0-9_]*)', _bt.strip())
                            if not _bm:
                                continue
                            _bt = _bm.group(1)
                            if (_bt == cls_name or _bt in PRIMITIVES
                                    or _bt in SYSTEM_TYPES or '::' in _bt or '<' in _bt):
                                continue
                            fwd_types.add(_bt)   # [S1 修] 声明侧按值参数只需前置
                except Exception:
                    pass

    # Don't forward-declare what we're including
    fwd_types -= include_types
    # Remove system types from both sets
    include_types -= SYSTEM_TYPES
    fwd_types -= SYSTEM_TYPES
    # Remove invalid identifiers (anonymous PDB types like $S28, keywords, etc.)
    def _valid_type_name(t):
        return bool(re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', t)) and '$' not in t
    include_types = {t for t in include_types if _valid_type_name(t)}
    fwd_types = {t for t in fwd_types if _valid_type_name(t)}

    # Resolve include paths: gbengine types -> "gbengine/xxx.h", pal3 gen types -> "xxx.h"
    # Types needing full definition but no header -> demote to fwd_types
    if known_classes is not None:
        # [R-5 2026-11-24] TYPE_HEADER_MAP 纯内存解析——registry 命中(枚举恒
        #   include/gbengine/类根)或 known_classes(本次运行确定发射头集)。
        #   文件系统探测退役(上轮 stale 产物判真=运行间状态依赖病灶)。
        # [S1 external 域 2026-11-24·用户批准②] resolve() 五域单点:
        #   external+prelude 契约 → 抑制(恒可见); external+系统头 → 条件 include
        #   (<d3dx9.h> 形); 未命中 → 裁决队列(fail-loud, 禁静默 demote——
        #   class LPPOINT; C2040 全 TU 毒化根因)。
        resolved_includes = set()
        _reg_r = get_type_registry()
        for t in include_types:
            _dom, _info = _reg_r.resolve(t)
            if _dom == 'external':
                if _reg_r.header_for(t) is not None:
                    resolved_includes.add(t)   # <d3dx9.h> 形条件 include
                continue   # prelude 契约: 抑制
            if _dom is not None or t in known_classes:
                resolved_includes.add(t)
            else:
                fwd_types.add(t)
        include_types = resolved_includes

    # gbengine types: always include full header instead of forward-declaring
    # This ensures the generated code can access gbengine struct members.
    for _t in list(fwd_types):
        if _t in _gbengine_type_to_header:
            fwd_types.discard(_t)
            include_types.add(_t)

    # Emit includes — [R-5] 头路径 = registry.header_for(TYPE_HEADER_MAP),
    #   自含 include 守卫(嵌套枚举容器头=本文件时跳过)。
    _reg_inc = get_type_registry()
    _self_hdr_rel = '%s/%s.h' % (get_class_dir(cls_name), cls_name)
    if needs_stl:
        lines.append('#include "pal3/pal3_stl.h"')
    _emitted_inc = set()
    for t in sorted(include_types):
        _hp = _reg_inc.header_for(t)
        if _hp is None:
            _hp = '%s/%s.h' % (get_class_dir(t), t)
        if _hp == _self_hdr_rel:
            continue
        if _hp in _emitted_inc:
            continue   # [P0 2026-11-30] 同一真实头路径只 include 一次（多个类型共头）
        _emitted_inc.add(_hp)
        lines.append('#include "%s"' % _hp)
    if include_types or needs_stl:
        lines.append("")

    # Enums can't be forward-declared in VC6 — promote to include
    #   [R-5] 路径 = registry(嵌套枚举→容器头; 平铺枚举→独立头; gbengine→外部头)
    if enum_names:
        enum_fwd = fwd_types & enum_names
        for t in sorted(enum_fwd):
            _hp = _reg_inc.header_for(t)
            if _hp is None:
                _hp = '%s/%s.h' % (get_class_dir(t), t)
            if _hp != _self_hdr_rel and _hp not in _emitted_inc:
                _emitted_inc.add(_hp)
                lines.append('#include "%s"' % _hp)
        fwd_types -= enum_fwd

    # DirectX D3DX system types: extern SDK types, not game classes.
    # Forward-declaring them is wrong (by-value members need full
    # definitions) — include the SDK header instead.
    _D3DX_TYPES = {'D3DXVECTOR2', 'D3DXVECTOR3', 'D3DXVECTOR4', 'D3DXMATRIX',
                   'D3DXCOLOR', 'D3DXQUATERNION', 'D3DXPLANE',
                   'D3DCOLORVALUE', 'D3DCOLOR'}
    _d3dx_needed = (fwd_types | include_types) & _D3DX_TYPES
    fwd_types -= _D3DX_TYPES
    include_types -= _D3DX_TYPES
    if _d3dx_needed:
        lines.append('#include <d3dx9.h>')

    # Emit forward declarations for class types
    # [C2143 修 2026-10-19] **嵌套型排除**：类内嵌套定义（如 AStarPathFinder::NODE）
    # 不得全局前向声明——MSVC6 不允许同名 class/struct 前向声明与嵌套定义混用
    # （`class NODE;` 全局 vs `struct NODE` 嵌套 ⇒ NODE* 解析失败 C2143 · 213 文件 L7）。
    _nested_names = {n.split('::')[-1] for n in (nested_types or [])}
    fwd_types = {t for t in fwd_types if t.split('::')[-1] not in _nested_names}
    # [C2371 修 2026-11-17] POD标量typedef型排除：scalar_typedefs.h已有typedef
    # （经ida_types.h全域可见），再发 `class X;` ⇒ C2371 redefinition; different basic types
    fwd_types = {t for t in fwd_types if t not in _scalar_alias_names()}
    # [S1 fwd gate 2026-11-24·用户批准②] 三规则:
    #   external typedef/macro/enum → 抑制(prelude 已供, class 前置必炸 C2040);
    #   external class → 前置合法(接口类先例);
    #   其余名 → known_classes ∪ 注解 json 名集才可前置, 未命中 = 裁决队列
    #   (fail-loud)而非静默发射——静默降级公理。
    _reg_f = get_type_registry()
    _emitted_fwd = []
    for t in sorted(fwd_types):
        _dom, _ = _reg_f.resolve(t)
        if _dom == 'external':
            if _reg_f.external_kind(t) in ('typedef', 'macro', 'enum'):
                continue   # 恒可见/前置必炸——抑制
            # class-kind: 前置合法, 放行
        elif ((known_classes is not None and t not in known_classes)
              and _ann_struct_path(t) is None):
            _adjudicate_type(t, cls_name, sample='fwd-face in %s' % cls_name)
            continue   # 未知名: 裁决队列, 不静默前置
        lines.append("class %s;" % t)
        _emitted_fwd.append(t)
    if _emitted_fwd:
        lines.append("")

    # Class declaration with inheritance
    # Source 1: PDB base_classes (supports MI, with template reverse-mapping)
    # Source 2: annotations.json base_class field (fallback)
    bases_str = ""
    base_names = []

    # Load template reverse map: concrete_name → template_expression
    # (may already be populated early for data member analysis)
    try:
        template_map = _template_map
    except NameError:
        template_map = {}
        # 2026-09-20 审计 P1-5（第七批）：同上，收敛到 annotation_view（语义保持）。
        if os.path.exists(_annview.template_bases_path()):
            _tpl_data = _annview.template_bases()
            for _k, _v in _tpl_data.items():
                if not _k.startswith('_'):
                    template_map[_k] = _v['template']

    # Load annotation base_class (primary source for inheritance)
    _ann_base = None
    try:
        _ann_data = _get_ida_structs()
        _is_entry = _ann_data.get(cls_name, {})
        _ann_base = _is_entry.get('bases')
        if isinstance(_ann_base, list) and _ann_base and isinstance(_ann_base[0], dict):
            _ann_base = [b['name'] for b in _ann_base if 'name' in b]
    except:
        pass

    # Guard: IDB-side base names drift (e.g. '_BYTE[7676]' when the TIL
    # mislabels a base type). Only accept valid C++ identifiers that name a
    # known emitted class — anything else came from IDB type pollution and
    # would produce unresolvable includes.
    def _classify_base_kind(b):
        """基类名 kind 分派（纯函数，R15 单测点）——2026-10-17 codegen 结构生成修复。

        病灶：`_inline_*` 型（内联 union/struct）被误渲染为基类 `: public _inline_X`
        （_known_base_name 护不住——_inline_X.h 生成头存在 ✓ 蒙混过检）。
        kind 分派：`_inline_` 前缀 ⇒ **overlay 成员形**（`union {...} name;` 包装）
        非基类 ⇒ 其余 ⇒ base 继承形 ✓ 等价变换（同布局）。
        """
        if not b:
            return 'invalid'
        if b.startswith('_inline_'):
            return 'inline-overlay'
        return 'base'

    def _known_base_name(b):
        # Deterministic: consult the in-memory class universe (export +
        # annotations), never disk state. The old file-existence check made
        # emission depend on generation order (UIStatic sorts before UIWnd;
        # whether UIWnd.h existed on disk at that moment decided the base),
        # producing run-to-run flapping headers.
        if not b or not re.match(r'^[A-Za-z_]\w*$', b):
            return False
        if b in _get_ida_structs() or _ann_struct_path(b) is not None:
            return True
        return any((OUTPUT_DIR / d / ('%s.h' % b)).exists()
                   for d in ('', 'Misc', 'Combat', 'UI', 'Effect', 'Scene',
                             'Role', 'GameBase', 'Render', 'Data',
                             'MiniGame', 'Script'))

    if _ann_base:
        if isinstance(_ann_base, list):
            resolved = []
            for b in _ann_base:
                if _classify_base_kind(b) == 'inline-overlay':
                    continue  # [kind 分派 2026-10-17] _inline_* 走 overlay 成员形（非基类）
                if b in template_map:
                    resolved.append(template_map[b])
                elif _known_base_name(b):
                    resolved.append(b)
            base_names.extend(resolved)
        else:
            if _classify_base_kind(_ann_base) != 'inline-overlay':
                if _ann_base in template_map:
                    base_names.append(template_map[_ann_base])
                elif _known_base_name(_ann_base):
                    base_names.append(_ann_base)
                gb_path = _gbengine_type_to_header.get(_ann_base)
                if gb_path:
                    inc_line = '#include "%s"' % gb_path

    # Annotation-layer base_class fallback: annotations are the source of
    # truth — the export 'bases' field drifts (TIL mislabels like
    # '_BYTE[7676]') and loses relationships the annotations record. This
    # is emission-side inheritance only: no IDB derivatization, no
    # apply/export roundtrip, so the flattened-member shift risk of the
    # apply path does not apply here.
    try:
        _ann_json_base = None
        # P1-5（第八批）：收敛到 _annview.struct_by_class（exists 由原语内部处理）
        _cls_ann = _annview.struct_by_class(cls_name)
        if _cls_ann:
            _ann_json_base = _base_names(_cls_ann) or None
        if _ann_json_base and not base_names:
            for _b in _ann_json_base:
                if _classify_base_kind(_b) == 'inline-overlay':
                    continue  # [kind 分派 2026-10-17·第三路补] _inline_* 走 overlay 成员形
                if _b in template_map:
                    _b = template_map[_b]
                if _b in base_names:
                    continue
                _gb = _gbengine_type_to_header.get(_b)
                if _known_base_name(_b) or _gb:
                    # _known_base_name covers classes we emit ourselves;
                    # _gbengine_type_to_header covers external gbengine
                    # bases whose headers live in include/gbengine/
                    base_names.append(_b)
                    if _gb:
                        _inc = '#include "%s"' % _gb
                        if _inc not in lines:
                            lines.insert(0, _inc)
    except Exception:
        pass

    def _sanitize_template_base(name, _cls, allow_alias=True):
        if '<' not in name:
            return name
        # Reverse-lookup first: an exact template_bases.json form has a
        # concrete typedef alias whose wrapper header declares it via a
        # pre-declared callback typedef (_X_cb). Using the alias keeps the
        # base a real instantiation (decomp qualified names resolve) instead
        # of the void* form (which is a DIFFERENT type -> C2039/C2653 on
        # this->Alias::member access).
        if allow_alias:
            # [模板形直呼 2026-11-24·用户裁定] 别名 typedef 垫片退役——
            #   反查打平名→cb 形 template-id(CTaskTpl<tagEffTaskParam, _Xxx_cb>)。
            #   _Xxx_cb typedef 在特化定义头顶部, 无自引用问题(旧 void* hack 此处
            #   不再需要)。idempotent: cb 形再入无 member-pointer 文本→原样返回。
            _cf = _template_callform_map()
            for _k, _v in template_map.items():
                if _v == name and _k in _cf:
                    return _cf[_k]['template_id']
            for _k, _ci in _cf.items():
                if _ci['template_id'] == name:
                    return name
        p = (r'[\w\s]+\s*\(\s*__thiscall\s+' + re.escape(_cls)
             + r'\s*::\s*\*\s*\)\s*\([\w\s,]*\)')
        return re.sub(p, 'void*', name)

    # Generate includes for all base classes
    for _b_i, _b_raw in enumerate(base_names):
        # normalize raw template forms to their concrete alias BEFORE use —
        # this loop runs before the dedup-stage normalization below, and the
        # alias (not the raw form) is what has a wrapper header defining it
        if '<' in _b_raw:
            base_names[_b_i] = _sanitize_template_base(_b_raw, cls_name)
    for b in base_names:
        if b in SYSTEM_TYPES:
            continue
        # [模板形直呼 2026-11-24] wrapper(别名垫片头)退役——基类为模板形时
        #   include 其定义头(特化头: _Xxx_cb typedef+特化体都在场)。
        _ci = _template_callform_map().get(b) or _callform_by_tid().get(b)
        if _ci:
            _sub = get_class_dir(_ci['def_header'][:-2]) or 'Misc'
            _def_inc = '#include "%s/%s"' % (_sub, _ci['def_header'])
            if _def_inc not in lines:
                lines.insert(0, _def_inc)
        if '<' in b:
            base_inc = b.split('<')[0]
            if '$' in base_inc or ':' in base_inc:
                continue
            # Also resolve template parameter types
            # [模板形直呼] _Xxx_cb 成员指针 typedef 由定义头供给——class 前置
            #   会 C2371 冲突; 数据驱动排除(调用形映射的 cb 名集, 非命名约定猜测)
            _cb_names = _callform_cb_names()
            inner = b[b.find('<')+1:b.rfind('>')]
            for param in re.findall(r'[A-Za-z_]\w+', inner):
                if param in _cb_names:
                    continue
                if len(param) > 1 and param not in PRIMITIVES and param not in SYSTEM_TYPES and param != cls_name:
                    gb_path = _gbengine_type_to_header.get(param, '')
                    if gb_path:
                        inc_line = '#include "%s"' % gb_path
                        if inc_line not in lines:
                            lines.insert(0, inc_line)
                    elif param in known_classes or _ann_struct_path(param):
                        _sub = get_class_dir(param)
                        if _sub:
                            inc_line = '#include "%s/%s.h"' % (_sub, param)
                        else:
                            inc_line = '#include "%s.h"' % param
                        if inc_line not in lines:
                            lines.insert(0, inc_line)
                    else:
                        # [C2371修 2026-11-17] POD typedef型排除(scalar_typedefs.h已有,
                        #   ida_types.h全域可见)——对抗复核P1-1漏接点
                        if param in _scalar_alias_names():
                            continue
                        fwd_line = 'class %s;' % param
                        if fwd_line not in lines:
                            lines.insert(0, fwd_line)
        else:
            base_inc = b
        if '$' in base_inc or ':' in base_inc:
            continue
        gb_path = _gbengine_type_to_header.get(base_inc, '')
        if gb_path:
            inc_line = '#include "%s"' % gb_path
        else:
            _sub = get_class_dir(base_inc)
            if _sub:
                inc_line = '#include "%s/%s.h"' % (_sub, base_inc)
            else:
                inc_line = '#include "%s.h"' % base_inc
        if inc_line not in lines:
            lines.insert(0, inc_line)

    # Sanitize template base class expressions for MSVC6 compatibility.
    # MSVC6 cannot parse member function pointer types that reference the
    # class being defined (incomplete type) when used as template arguments
    # in base class specs. Replace such self-referencing types with void*.
    # These callback types are only forwarded to forward-declared template
    # pointers (e.g. MainTask<T, Callback>*), so void* is ABI-safe.

    if base_names:
        # Normalize base_names FIRST: raw template forms reverse-map to
        # their concrete alias (wrapper header declares the _X_cb typedef).
        # Both the class declaration AND the include loop must see the
        # alias — previously only the display string was sanitized, so
        # includes pulled the bare primary template header and TUs could
        # not resolve this->Alias::member (C2653/C2039).
        _norm = []
        for b in base_names:
            if '<' in b:
                b = _sanitize_template_base(b, cls_name)
            _norm.append(b)
        base_names = _norm
        # Deduplicate base classes after sanitization (PDB + annotation
        # may list the same template instantiation under different names).
        seen = set()
        unique_bases = []
        for b in base_names:
            s = _sanitize_template_base(b, cls_name)
            if s not in seen:
                seen.add(s)
                unique_bases.append(b)
        base_names = unique_bases

        bases_str = " : " + ", ".join(
            "public %s" % _sanitize_template_base(b, cls_name) for b in base_names
        )

    # [ALIGN 修 2026-10-19] 类级 pack(1) 自动判定
    # 病灶：注解忠实于 IDA 字节级布局（实测 tagCmdDataDestRoleView：binary_size=11，
    #   成员 `_pad_7 _BYTE[7]` @0 后紧跟 `void * pDestRoleOverlay` @+7），但生成器默认
    #   按 MSVC 自然对齐发射 ⇒ 指针被推到 +8 ⇒ 实际 sizeof=12 ≠ 注解/二进制 11 ✗✗
    #   （该 struct 由 `_inline_` 合成型「去 inline 化」搬移而来，原有 pack(1) 上下文丢失）。
    # 修法：判定存在「非自然对齐成员」时，在类定义外层发 #pragma pack(push,1)/pop
    #   ⇒ 发射偏移与注解字节偏移一致（等价变换：仅恢复原打包语义，不改任何成员/偏移）。
    _need_pack = False
    try:
        _pk_ann = _annview.struct_by_class(cls_name) or {}
        # 显式声明优先（与 check_annotations 同源判据，避免两处分叉）
        _decl_pack = _pk_ann.get('pack')
        if isinstance(_decl_pack, int) and _decl_pack <= 1:
            _need_pack = True
        for _off_s, _m in (_pk_ann.get('known_members') or {}).items():
            if _need_pack:
                break
            if not str(_off_s).isdigit() or not isinstance(_m, dict):
                continue
            _o = int(_off_s)
            if _o == 0:
                continue
            _nm = str(_m.get('name') or '')
            if _nm.startswith('_pad_') or _nm.startswith('_gap_'):
                continue
            _ty = _m.get('type')
            if isinstance(_ty, dict):
                continue  # type=object：对齐由内层自带 pack 处理
            if 'overlap' in str(_m.get('source', '')).lower():
                continue
            _ts = str(_ty)
            if ('*' in _ts and _o % 4 != 0) or (
                    any(_ts.startswith(_p) for _p in
                        ('short', 'unsigned short', 'WORD', '_WORD'))
                    and _o % 2 != 0):
                _need_pack = True
                break
    except Exception:
        _need_pack = False
    _pk_open_idx = len(lines)

    # Determine keyword: union only if ANNOTATION explicitly marks is_union
    # (IDA TIL may misdetect some PDB types as union)
    _ann_is_union = False
    try:
        _ann_check = _get_ida_structs()
        _ann_is_union = _ann_check.get(cls_name, {}).get('is_union', False)
    except:
        pass
    if _ann_is_union:
        lines.append("union %s {" % cls_name)
    elif template_expr:
        # MSVC6 can't parse member function pointer types inline in template args.
        # Use a typedef + forward decl to make the argument a simple identifier.
        _td_mfp = re.search(r'__thiscall\s+(\w+)\s*::\s*\*', template_expr)
        if _td_mfp:
            _td_cls = _td_mfp.group(1)
            # Extract the full member function pointer type string
            _td_full = re.search(r'[\w\s]+\s*\(\s*__thiscall\s+\w+\s*::\s*\*\s*\)\s*\([\w\s,]*\)', template_expr)
            if _td_full:
                _td_type_raw = _td_full.group(0).strip()
                _td_name = '_{}_cb'.format(_td_cls)
                # Replace the raw form (WITH __thiscall) BEFORE stripping —
                # the stripped form no longer appears in template_expr, so
                # strip-then-replace silently misses and the class line keeps
                # the raw member-pointer (C4234 on MSVC6).
                _td_expr = template_expr.replace(_td_type_raw, _td_name)
                # MSVC6 rejects explicit __thiscall on member-pointer
                # declarators (C4234); member functions already default to
                # __thiscall so dropping it is semantics-preserving.
                _td_type = re.sub(r'\b__thiscall\s+', '', _td_type_raw)
                _td_type_named = re.sub(r'\*\)', '*%s)' % _td_name, _td_type, 1)
                # [C2371修 2026-11-17] POD typedef型不发class前置(对抗复核P1-1)。
                #   正常输入下成员指针模板类已被template_bases证据源判真类,
                #   此守卫防矛盾输入(POD名出现在成员指针模板=注解层错误)。
                if _td_cls not in _scalar_alias_names():
                    lines.append('class %s;' % _td_cls)
                lines.append('typedef %s;' % _td_type_named)
                _base_tpl = template_expr.split('<')[0]
                _sub = get_class_dir(_base_tpl)
                if _sub:
                    _inc = '#include "%s/%s.h"' % (_sub, _base_tpl)
                else:
                    _inc = '#include "%s.h"' % _base_tpl
                if _inc not in lines:
                    lines.insert(0, _inc)
                # Include simple template parameter types (e.g. tagEffTaskParam)
                for _tp in re.findall(r'\w+', template_expr.split('<', 1)[1].split(',')[0]):
                    if _tp and _tp != _base_tpl and _tp not in PRIMITIVES and _tp not in SYSTEM_TYPES:
                        _sub = get_class_dir(_tp)
                        if _sub:
                            _inc2 = '#include "%s/%s.h"' % (_sub, _tp)
                        else:
                            _inc2 = '#include "%s.h"' % _tp
                        if _inc2 not in lines:
                            lines.insert(0, _inc2)
                lines.append("template<>")
                lines.append("class %s%s {" % (_sanitize_template_base(_td_expr, cls_name, allow_alias=False), bases_str))
            else:
                lines.append("template<>")
                lines.append("class %s%s {" % (_sanitize_template_base(template_expr, cls_name, allow_alias=False), bases_str))
        else:
            lines.append("template<>")
            lines.append("class %s%s {" % (_sanitize_template_base(template_expr, cls_name, allow_alias=False), bases_str))
    elif template_param_count > 0:
        _params = ', '.join('typename T%d' % (i+1) for i in range(template_param_count))
        lines.append("template<%s>" % _params)
        lines.append("class %s%s {" % (cls_name, bases_str))
    else:
        lines.append("class %s%s {" % (cls_name, bases_str))
    # [R-4 2026-11-24·用户批准重设计] 类内嵌套前向声明**永不发射**:
    #   VC6 无 enum fwd(enum X; 硬非法——R76 形态废除); struct/union 定义恒在
    #   类体内(紧随本行之后渲染), 前向冗余且是 C2011 风险源(UIPUSHBUTTON_STATE
    #   struct fwd + enum def 同 TU 实证 ×61)。
    lines.append("public:")
    import os as _os639d
    if (_os639d.environ.get('PAL3_DISABLE_639_CTORDECL') != '1'
            and _needs_default_ctor_decl(cls_name, base_names)):
        lines.append('    %s();' % cls_name)

    # Virtual methods from vtable (must be first, order matches vtable layout)
    vtable_method_names = set()  # track names declared via vtable (including inherited)
    try:
        def _collect_base_vtable_names(class_name, visited=None):
            if visited is None:
                visited = set()
            if class_name in visited:
                return set()
            visited.add(class_name)
            names = set(re.sub(r'[^a-zA-Z0-9_]', '_', n) for n in class_vtable_slots(class_name))
            # Get base_class from ida_structs (primary) or annotation (fallback)
            _is_entry = _get_ida_structs().get(class_name, {})
            # [真相源迁移 2026-10-20] 只读 `bases`
            base = _base_names(_is_entry)
            if not base:
                try:
                    base = _base_names(_get_ida_structs().get(class_name, {}))
                except Exception:
                    pass
            if base:
                for b in base:
                    names |= _collect_base_vtable_names(b, visited)
            return names

        for bn in base_names:
            vtable_method_names |= _collect_base_vtable_names(bn)

        # Also include known_methods from annotation as vtable methods
        # P1-5（第八批）：收敛到 _annview.struct_by_class（保留本处 try 容错）
        _ann_data = _annview.struct_by_class(cls_name)
        if _ann_data:
            try:
                for _slot, _minfo in _ann_data.get('known_methods', {}).items():
                    if isinstance(_minfo, dict) and _minfo.get('name'):
                        vtable_method_names.add(_minfo['name'])
            except:
                pass

        own_slots = class_vtable_slots(cls_name)
        if own_slots and not base_names:
            lines.append("    // vtable (%d methods, order matches binary layout)" % len(own_slots))
            seen_vnames = set()
            for raw in own_slots:
                short = re.sub(r'[^a-zA-Z0-9_]', '_', raw)
                if short in seen_vnames:
                    continue
                seen_vnames.add(short)
                vtable_method_names.add(short)
            lines.append("")
    except:
        pass

    # [R-4 2026-11-24] B 路指针成员嵌套 fwd 退役——嵌套定义已在类体上方渲染,
    #   fwd 冗余; registry 无内容的嵌套名不渲染也不前向(gbengine/裁决所有)。

    # Nested type definitions (before data members so types are known)
    if scope_node and scope_node.children:
        _is_data_for_nested = _get_ida_structs()
        lines.extend(_emit_nested_struct(scope_node, nested_methods,
                                          _is_data_for_nested, cls_name, indent=4))

    # Data members
    # Determine base class size to skip inherited members
    base_size = 0
    ann_data = {}
    if base_names:
        try:
            ann_data = _get_ida_structs()
            ann_struct = ann_data.get(cls_name, {})
            base_size = ann_struct.get('base_size', 0)
            # F18 修正（2026-09-19）：`base_size` 在**导出数据里恒不存在**
            # （实测 1031 个条目 **0 个**有该键）⇒ 原实现等于恒 0 ⇒ 把真实基类子对象当成
            # "只有 vptr(4 字节)"，在其上重复补 `char _gap_00X[base_size-4]`，
            # 其后每个成员实际偏移 = 注解值 + (base_size-4)。
            # 唯一可靠来源是导出里的 `bases[]`（176 个类都有）+ 各基类自身的 `size`：
            #     base_size = max(b.offset + size(b.name))
            for _b in (ann_struct.get('bases') or []):
                _bn = _b.get('name', '')
                _bo = int(_b.get('offset', 0) or 0)
                _bsz = int((ann_data.get(_bn, {}) or {}).get('size', 0) or 0)
                base_size = max(base_size, _bo + _bsz)
        except:
            pass
        # [vptr/base offset] export 的 bases 常丢失非零基偏移（如 RoleCamera 的
        # gbCamera@4 导出成 0）。真实基偏移来自 annotation_view.base_entries，
        # 用它重算 base_size，避免 header 在基类区再插 4B gap 使后续成员 +4。
        try:
            for _ab in _base_entries(_struct_by_class(cls_name)):
                _abn = _ab.get('name', '')
                _abo = int(_ab.get('offset', 0) or 0)
                _absz = int((ann_data.get(_abn, {}) or {}).get('size', 0) or 0)
                if _abo + _absz > base_size:
                    base_size = _abo + _absz
        except Exception:
            pass
        # （原 F18 的注解回退块已删除：① codegen 不应读 data/annotations/；
        #   ② 其中的 `binary_size` 回退是死代码——导出里没有该键。改用上面的 `bases[]` 推导。）

    # ida_structs.json 已经是 PDB + annotation 合并后的 IDB 导出，
    # 字段名已由 apply_annotations.py 写入 IDB。codegen 不应跨阶段
    # 重新读取 annotation——idb_structs.json 就是权威数据源。
    # 仅当 IDB 没有 data_members（巨型稀疏结构体，IDA 无法创建所有成员）
    # 时，回退到 annotation known_members。
    try:
        _ann_d = _get_ida_structs()
        _ann_s = _ann_d.get(cls_name, {})
    except:
        _ann_s = {}

    # dtor 存在性（尾部 vptr 预留与虚析构注入共用；必须在 try 块之前定义 ✓）
    _has_dtor = any(m for m, _, _ in (methods or []) if m == '~' + cls_name)
    # 注入判定提前（成员循环需要用它决定 +0 成员是否走 static 槽位形式 ✓）。
    # ⚠️ 模板特化（template_expr）跳过注入：`virtual ~扁平名()` 与特化类名不匹配 ⇒ C2523 ✗
    _will_inject_vptr = (not _has_dtor) and not template_expr and (
        _vfptr_slot_marked(cls_name)
        or (_offset0_is_vptr_member(cls_name) and (
            cls_name in _get_scalar_dtor_classes()
            or _offset0_vptr_placeholder(cls_name))))
    # [R94c 2026-10-25·门拆分] _vfptr_reserved：static 占位 + 尾部预留用；
    # 与 dtor 注入正交——_has_dtor 本意管虚析构注入（防 C2535），
    # 不该连带否决占位/预留（CEffect 实证：~CEffect 短路 vfptr_slot 标记）。
    # Generate members from annotation known_members (sole source of truth)
    try:
        ann_data_fb = _get_ida_structs()
        ann_struct_fb = ann_data_fb.get(cls_name, {})
        # ★ 枚举尺寸修正（2026-09-24）：MSVC6 enum = int(4B)；ida size=1 是 IDB 导入伪影 ✗
        # （实测 EffModeParam.ePos/tagShowItem.eKind：1 字节枚举类 ⇒ 后续成员整体 −3 ✗）
        if _is_known_enum(cls_name) and ann_struct_fb.get('size') == 1:
            ann_struct_fb = dict(ann_struct_fb, size=4)
        # Convert data_members list to offset-keyed dict of lists for member iteration
        # (same-offset members = union variants)
        ann_members = {}
        if os.environ.get('PAL3_DEBUG_MERGE'):
            sys.stderr.write('DEBUG_MERGE %s ann_struct=%s ann_struct_fb=%s\n' % (
                cls_name, str(ann_struct)[:80] if ann_struct else 'None',
                str(ann_struct_fb)[:80] if ann_struct_fb else 'None'))
            sys.stderr.write('DEBUG_MERGE known_members=%s data_members=%s\n' % (
                len(ann_struct.get('known_members') or {}) if ann_struct else 0,
                len(ann_struct_fb.get('data_members') or []) if ann_struct_fb else 0))
        for _dm in ann_struct_fb.get('data_members', []):
            _off = str(_dm.get('offset', 0))
            ann_members.setdefault(_off, []).append(_dm)
        ann_size = ann_struct_fb.get('size')
        if ann_members or ann_size:
            start_off = base_size
            # [vptr-only tail 2026-12-20] IDA export synthesizes `_tail_000[4]` at +0
            # for a vtable class with size 4 and no data members (TextureLibBase 实测：
            # 头里 _tail_000[4] + 编译器隐式 vptr ⇒ sizeof 8 vs binary_size 4，+4）。
            # vptr 由编译器隐式提供并占据 [0,4)，该尾占位不得再作为数据成员发射。
            _vt_for_tail = bool(ann_struct_fb.get('vtables')) or bool(class_vtable_slots(cls_name))
            if _vt_for_tail and int(ann_size or 0) == 4 and ann_members and \
                    all(int(o) == 0 for o in ann_members) and \
                    all(str(_dm.get('name', '')).startswith('_tail_')
                        for _gs in ann_members.values() for _dm in _gs):
                ann_members = {}
                start_off = max(start_off, 4)
            # P1（2026-09-19，长线计划）：**补发射 +0 的 vptr**。
            # 实测链条：注解在 `known_members['0']` 标了 `__vftable`（source=vtable_fix），
            # 但 IDB 结构的 `data_members` 里**没有** offset 0（UIWnd 从 offset 4 起）⇒ 这里只能
            # 填 `char _gap_000[4]`，而 `stage3_cleanup` 仍在 .cpp 里发射 `__vftable` 访问
            # ⇒ 80 个类的头都缺 vptr、29 个文件 150 行编译失败（C2039/C2227）。
            # 判据：该类有 vtable 槽 **且** 首个成员不在 +0（若 +0 已有真实成员则不动）。
            # 这是**加性**改动：填掉原本的 gap，类尺寸不变。
            if base_size < 8 and class_vtable_slots(cls_name) and \
                    (not ann_members or min(int(o) for o in ann_members) > 0):
                # vfptr 由编译器隐式提供（virtual 方法 ⇒ 自动 vptr@0）——不手动声明 ✗
                start_off = max(start_off, 4)
            sorted_offsets = sorted(ann_members, key=lambda x: int(x))

            def _emit_member(m, off, mname, mtype):
                # [P1 dict 分派 2026-10-19] **变体层发射**（C2039 ×54 根因 ✓）：
                # `type: {"struct": [...]}`/`{"union": [...]}` dict 形须展开为 inline
                # 结构体发射——原走字符串路（dict 当型名 ✗✗ 变体层丢 ⇒ C2039）。
                # 参考 L2362（同偏移多员 union 发射 pack(1)）+ L2422（kind 分派）。
                if isinstance(mtype, dict):
                    _vk = 'union' if 'union' in mtype else 'struct'
                    _variants = mtype.get(_vk) or []
                    if os.environ.get('PAL3_DEBUG_UNION'):
                        sys.stderr.write('DEBUG_UNION %s off=0x%X name=%s vk=%s variants=%d\n' % (
                            cls_name, off, mname, _vk, len(_variants)))
                        for _vi, _vv in enumerate(_variants):
                            sys.stderr.write('  [%d] name=%s type=%s=%s\n' % (
                                _vi, _vv.get('name') if isinstance(_vv,dict) else '?',
                                type(_vv.get('type')).__name__ if isinstance(_vv,dict) else '?',
                                str(_vv.get('type'))[:60] if isinstance(_vv,dict) else '?'))
                    _out = []
                    _out.append("    %s {" % _vk)
                    for _v in _variants:
                        _vn = _v.get('name', '')
                        _vt = _v.get('type', 'int')
                        if isinstance(_vt, dict):
                            # 嵌套（R15 例三）：递归展开
                            _nk = 'union' if 'union' in _vt else 'struct'
                            _out.append("        %s {" % _nk)
                            for _nv in _vt.get(_nk) or []:
                                _out.append("            %s %s;" % (_nv.get('type', 'int'), _nv.get('name', '')))
                            _out.append("        } %s;" % _vn)
                        else:
                            _out.append("        %s %s;" % (_vt, _vn))
                    _out.append("    } %s; // +0x%X" % (mname, off))
                    return '\n'.join(_out)
                # [C2501 修 2026-10-19·P2] 员型合成名→具名顶替（单点覆盖 ✓）
                mtype = _supersede_type_name(mtype)
                """Emit a single member line (with type remap + function pointer fix)."""
                # [2026-12-03] 先把 `__int8/16/32`（含 signed/unsigned 前缀）收敛到标准 C
                # 拼写，再走 TYPE_REMAP。否则 `signed __int16` 会被 TYPE_REMAP 里的
                # `__int16 -> WORD` 切成 `signed WORD`（windows.h 的 WORD 是 typedef，
                # 不能带 signed）⇒ C2146 级联，2026-12-03 18:40 全树 229 单元全红。
                mtype = normalize_ida_int_types(mtype)
                # Remap IDA internal types to C types
                for ida_type, c_type in TYPE_REMAP.items():
                    if re.search(r'(?:^|\s)' + re.escape(ida_type) + r'(?=\s|$|\[|\*)', mtype):
                        mtype = mtype.replace(ida_type, c_type)
                # Fix C99 flexible array
                mtype = re.sub(r'\[\]', '[1]', mtype)
                # MSVC6 拒绝函数指针声明符上的显式 __thiscall（C4234）——
                # 与下方 template_expr 路径同款规则：剥掉即语义保持
                # （指针尺寸/ABI 不变，调用点自带约定）。2026-09-26：
                # tagNewItem.h/CCBEditor.h S1 失败根因。置于 arr_match 之前
                # ⇒ 数组型函数指针成员（`int (__thiscall *fn[4])(...)`）同样覆盖。
                mtype = re.sub(r'\b__thiscall\s+\*', '*', mtype)
                comment = m.get('comment', '') or m.get('description', '')
                if comment:
                    lines.append("    // %s" % comment)
                arr_match = re.search(r'(\[(?:0x[0-9a-fA-F]+|\d+)\](?:\[(?:0x[0-9a-fA-F]+|\d+)\])*)$', mtype)
                if arr_match:
                    arr_part = arr_match.group(1)
                    base_type = mtype[:arr_match.start()].rstrip()
                    lines.append("    %s %s%s; // +0x%X" % (base_type, mname, arr_part, off))
                else:
                    # Fix function pointer member syntax:
                    # "int (__thiscall *)(void)" → "int (*name)(void)"
                    _fp_match = re.search(r'\(([^)]*\*)\)\s*\(', mtype)
                    if _fp_match:
                        _inner = _fp_match.group(1)
                        _star_pos = _inner.rfind('*')
                        mtype = mtype[:_fp_match.start(1)] + _inner[:_star_pos] + '*' + mname + mtype[_fp_match.end(1):]
                        lines.append("    %s; // +0x%X" % (mtype, off))
                    else:
                        lines.append("    %s %s; // +0x%X" % (mtype, mname, off))
                return _estimate_member_size(mtype)

            # ===== 单一记账 + 补白提顶（2026-09-21，第 4 次尝试；F63/F65 均因"在分支里补"而失败）=====
            # 原状：补白逻辑在循环中部、其后还有三条 `continue` 分支 ⇒ 走分支的成员**跳过补白** ✗；
            # 且 `if off < start_off: continue` 会在**前一个成员估算尺寸偏大**时把成员**整条丢掉** ✗
            #（实测：RoleSystem 的按值 `UIWnd` 之后未补 pad ⇒ 其后全部成员 −16；SceneMgr 继承 −16 且尾部再 −24）
            # 现改为**在循环顶部统一补白**（任何分支之前）⇒ 三类分支都不再绕过 ✓
            # 并**不再跳过**任何成员（估算偏大只告警，不丢成员）✓
            _vfptr_reserved = _will_inject_vptr or (
                _vfptr_slot_marked(cls_name) and not template_expr)
            _skip_vptr_gap = False
            # VC6 aligns the first data member after the implicit vptr to the
            # class alignment.  For 8-byte-aligned classes (double/__int64)
            # that is +8, not +4: don't emit a synthetic _gap_004[4] there
            # (it would occupy +8 and push m_eKind/m_bActive/... to +12/+16;
            # CEffect 0x3c028 layout evidence, ev-0622).
            _has_implicit_vptr = _vfptr_reserved or bool(class_vtable_slots(cls_name)) or bool(ann_struct_fb.get('vtables'))
            if _has_implicit_vptr and base_size == 0 and start_off == 4:
                _positive_offs = [int(o) for o in ann_members if int(o) > 0]
                _has_8align = any(
                    _type_has_8byte_alignment(_dm.get('type'))
                    for _gs in ann_members.values() for _dm in _gs
                    if not str(_dm.get('name', '')).startswith(('_gap_', '_pad_')))
                if _has_8align and _positive_offs and min(_positive_offs) >= 8:
                    start_off = 8
            for off_str in sorted_offsets:
                group = ann_members[off_str]
                off = int(off_str)
                # ★ static 槽位形式（2026-09-23，CEff* 家族）：注入虚析构的类，其 +0 的
                # vptr 占位成员改为 static（不占对象字节）⇒ 编译器隐式 vptr 独占 +0，
                # 既有 `X->__vftable` 引用仍可编译（F59 同型先例 ✓）
                if _vfptr_reserved and off == 0 and len(group) == 1 and (
                        str(group[0].get('name')) in _VPTR_MEMBER_NAMES
                        or str(group[0].get('name')).startswith(('m_nTodo_', '_todo_'))
                        or _vfptr_slot_marked(cls_name)):
                    lines.append("    static %s %s; // +0x0 (vfptr slot; 布局由编译器隐式 vfptr 提供)"
                                 % (group[0].get('type', 'void *'), group[0].get('name')))
                    _vfptr_static_record(cls_name, str(group[0].get('type', 'void *')),
                                         str(group[0].get('name')))
                    start_off = max(start_off, 4)
                    # [R70 P0-1 修法 2026-10-21] 承认隐式 vptr 4 字节，**跳过冗余 gap**
                    # 机理（verifier R69 wine cl 隔离 5 结构）：
                    #   static 占位=0 · 隐式 vptr=+4 · gap_001[3]=+3 ⇒ 编译前区 7 vs 声明 4
                    #   「static 排除⇒−4」方向错，膨胀主导=隐式 vptr(+4)
                    # 修法：static 占位后，跳过 off<4 的 gap 成员（隐式 vptr 已覆盖 +0..+3）
                    _skip_vptr_gap = True
                    continue
                # [R70 P0-1 修法] 跳过隐式 vptr 区的冗余 gap
                if _skip_vptr_gap and off < 4 and (
                        str(group[0].get('name', '')).startswith(('_gap_', '_pad_'))):
                    continue  # 隐式 vptr 已覆盖 +0..+3，gap 冗余
                _skip_vptr_gap = False
                if off > start_off:
                    _gap = off - start_off
                    lines.append("    char _gap_%03X[%d]; // +0x%X" % (start_off, _gap, start_off))
                    start_off = off
                elif off < start_off:
                    # 估算尺寸偏大 ⇒ 记账超前。**不丢成员**；告警留痕，交由审计工具裁决 ✓
                    sys.stderr.write('[emit] %s: member at +0x%X is behind bookkeeping '
                                     '(start_off=0x%X, +0x%X) — 不跳过，交由布局审计裁决\n'
                                     % (cls_name, off, start_off, start_off - off))
                if len(group) > 1:
                    # Union: multiple variants at same offset
                    if off > start_off:
                        gap_size = off - start_off
                        lines.append("    char _gap_%03X[%d]; // +0x%X" % (start_off, gap_size, start_off))
                    # 2026-09-21：注解的内联 union/struct 描述的是**字节级布局**（IDA 视图），
                    # 其成员偏移可能不满足 C++ 的自然对齐（实测 SceneMgr 的 +0xC67E：
                    # `int[100]` 相对偏移 2 ⇒ 编译器把联合体推到 0xC680 并内部补白 ⇒ 其后全部 +4）。
                    # 按 1 字节打包才能复现注解的字节级偏移 ✓（外层中央补白会吸收余量）
                    lines.append("#pragma pack(push,1)")
                    lines.append("    union { // +0x%X" % off)
                    union_sizes = []
                    for m in group:
                        mname = (m.get('name') or ('' if _keep_anonymous(m)
                                                   else '_field_%04X' % off))   # 匿名 union/struct 保持匿名（内层名提升）
                        _sz = _emit_member(m, off, mname, m.get('type', 'int'))
                        _mt = str(m.get('type', 'int'))
                        if _mt.startswith('_inline_') or '::$' in _mt:
                            # 2073 顺带对齐（复核 c34f38aa）：合成类型的打包尺寸
                            _sz = _packed_inline_size(_get_ida_structs().get(_mt, {})) or _sz
                        union_sizes.append(_sz)
                    lines.append("    };")
                    lines.append("#pragma pack(pop)")
                    member_size = max(union_sizes, default=4)
                    start_off = off + member_size
                    continue

                m = group[0]
                mname = (m.get('name') or ('' if _keep_anonymous(m)
                                           else '_field_%04X' % int(off_str)))   # 匿名 union/struct 保持匿名（tagCmdData bDestRole 提升实证）
                mtype = m.get('type', 'int')
                _ann_var = _get_ida_structs().get(cls_name, {}).get('_variants', {}).get(off_str, {}).get('type', '')
                if _ann_var and '[' in _ann_var and _ann_var.count('[') <= 1:
                    _elem = _ann_var.split('[')[0].strip()
                    if _elem not in PRIMITIVES and _elem not in SYSTEM_TYPES:
                        if _get_ida_structs().get(_elem, {}).get('data_members'):
                            mtype = _ann_var
                off = int(off_str)
                # Inline UDTs: render union/struct definition inline
                if mtype.startswith('_inline_') or '::_inline_' in mtype or '::$' in mtype:
                    _inline_type_name = mtype.split('::')[0] if '::' in mtype else mtype
                    _inline_data = _get_ida_structs().get(_inline_type_name, {})
                    _inline_dms = _inline_data.get('data_members', [])
                    _inline_includes = set()
                    def _collect_includes(t, s):
                        if t and not t.startswith('$') and not t.startswith('_inline_') and '::' not in t:
                            _b = re.sub(r'\[(?:0x[0-9a-fA-F]+|\d+)\]', '', t).replace('*', '').strip()
                            if _b and _b not in PRIMITIVES and _b not in SYSTEM_TYPES and _valid_type_name(_b):
                                s.add(_b)
                        elif isinstance(t, str) and '::' in t:
                            _inner = _get_ida_structs().get(t, {})
                            for _im in _inner.get('data_members', []):
                                _collect_includes(_im.get('type', ''), s)
                    for _idm in _inline_dms:
                        _collect_includes(_idm.get('type', ''), _inline_includes)
                    if _inline_includes:
                        _insert_at = 0
                        for _i, _l in enumerate(lines):
                            if _l.startswith('#include') or _l.startswith('#pragma') or _l.strip() == '':
                                continue
                            if _l.strip().startswith('class ') or _l.strip().startswith('struct ') or _l.strip().startswith('union '):
                                _insert_at = _i
                                break
                            _insert_at = _i + 1
                        for _inc in sorted(_inline_includes):
                            _sub = get_class_dir(_inc)
                            _il = '#include "%s/%s.h"' % (_sub, _inc)
                            if _il not in lines:
                                lines.insert(_insert_at, _il)
                    if _inline_dms:
                        _kind = "union" if _inline_data.get('kind') == 'union' else "struct"
                        # F65（第 113 轮，**已回退**）：本 inline UDT 分支原先不补 gap（其余 union/struct
                        # 分支都有），实测补齐后**确实把 SceneMgr 的 −26 修掉了**（头里出现
                        # `char _gap_C664[26]; // +0xC664`），但**同时把更早的区域推多了**：
                        # offset 工具复测 deltas 由 {−22,−20,+4} 变成 **{4,20,22,24}**、sizeof 0xE55C
                        # （注解 0xE544，+24），首个漂移 `m_pCCBStageRoleFind` ann=0x2B54 → 0x2B68(+20)。
                        # ⇒ 本分支的**尺寸记账另有问题**（内联体的 `member_size`/`start_off` 推进方式），
                        # 必须与 gap 一起解决，否则按下葫芦浮起瓢。第 114 轮从这里继续。
                        lines.append("#pragma pack(push,1)")   # 同上：按字节级布局打包
                        # [F-CG#21 2026-10-15] 内联 struct 带类型名：decomp 的 cast 用
                        # 类型名 `_inline_MUIDialog_m_btRc`（ida_structs 里该成员 type 实名）
                        # ⇒ 匿名内联 struct 在 TU 里无此名 ⇒ C2059（MUIDialog.h:28 族）。
                        # 等价变换（布局不变）：`struct _inline_MUIDialog_m_btRc {…} m_btRc;`。
                        # 仅对**合法标识符**名（纯 `_inline_*` 无 `::`/`$`）加名——
                        # 合成名（`Cls::$123` 等）保持匿名（最小 churn）。
                        _tn = _inline_type_name if (
                            _inline_type_name.startswith('_inline_')
                            and '::' not in _inline_type_name
                            and '$' not in _inline_type_name) else ''
                        _blk_start = len(lines)
                        lines.append("    %s %s{ // +0x%X"
                                     % (_kind, (_tn + ' ') if _tn else '', off))
                        _inner_prev = off
                        for _idm in _inline_dms:
                            _ioff = _idm.get('offset', 0)
                            _iab = off + _ioff
                            if _iab > _inner_prev:
                                lines.append("        char _gap_%03X[%d]; // +0x%X" % (_inner_prev, _iab - _inner_prev, _inner_prev))
                            _it = _idm.get('type', 'int')
                            _in = (_idm.get('name') or ('' if _keep_anonymous(_idm)
                                                         else '_in_%03X' % (_idm.get('offset', 0))))   # 匿名变体保持匿名
                            _it_full = _it
                            if isinstance(_it, str) and ('::' in _it):
                                _inner_data = _get_ida_structs().get(_it, {})
                                _inner_dms = _inner_data.get('data_members', [])
                                if _inner_dms:
                                    _ink = "union" if _inner_data.get('kind') == 'union' else "struct"
                                    lines.append("        %s {" % _ink)
                                    _iip = _iab
                                    for _iidm in _inner_dms:
                                        _iio = _iidm.get('offset', 0)
                                        _iiab = _iab + _iio
                                        if _iiab > _iip:
                                            lines.append("            char _gap_%03X[%d];" % (_iip, _iiab - _iip))
                                        _iit = _iidm.get('type', 'int')
                                        _iin = (_iidm.get('name') or ('' if _keep_anonymous(_iidm)
                                                                      else '_iin_%03X' % (_iidm.get('offset', 0))))   # 匿名变体保持匿名
                                        _iit_full = _iit
                                        _iarr = re.search(r'^(.*?)((?:\[(?:0x[0-9a-fA-F]+|\d+)\])+)$', _iit)
                                        if _iarr:
                                            _iit = _iarr.group(1).strip()
                                            _ia = _iarr.group(2)
                                            lines.append("            %s %s%s; // +0x%X" % (_iit, _iin, _ia, _iiab))
                                        else:
                                            lines.append("            %s %s; // +0x%X" % (_iit, _iin, _iiab))
                                        _iip = _iiab + _type_extent(_iit_full)
                                    lines.append("        } %s;" % _in)
                                    _inner_prev = _iab + (_packed_inline_size(_inner_data)
                                                         or _inner_data.get('size', 4))   # W4-C0b
                                    continue
                            _arr = re.search(r'^(.*?)((?:\[(?:0x[0-9a-fA-F]+|\d+)\])+)$', _it)
                            if _arr:
                                _it = _arr.group(1).strip()
                                _ia = _arr.group(2)
                                lines.append("        %s %s%s; // +0x%X" % (_it, _in, _ia, _iab))
                            else:
                                lines.append("        %s %s; // +0x%X" % (_it, _in, _iab))
                            _inner_prev = _iab + _type_extent(_it_full)
                        lines.append("    } %s;" % mname)
                        # [CCCTData emit 命名 2026-10-16 verifier] 命名 UDT 提升到命名
                        # 空间作用域（R15 纯函数 hoist_udt_block）：decomp 局部声明在 TU
                        # 全局作用域引用 `union _inline_tagCam_yaw`，类内嵌套名解析失败
                        # （C2228×15）；布局不变等价变换（pack(1) 语义随行）。
                        if _tn:
                            _ns_lines, _mem_line = hoist_udt_block(lines[_blk_start:], mname, cls_name=cls_name)
                            # [C2501 修·P2 hoist 面] 合成名→具名顶替（ns decl+员行双置换 ✓
                            # 纯函数保持净——顶替在调用点应用）
                            if _ns_lines:
                                _ns_lines = [_supersede_type_name(_l) for _l in _ns_lines]
                                _mem_line = _supersede_type_name(_mem_line)
                            if _ns_lines:
                                del lines[_blk_start:]
                                lines.append(_mem_line)
                                # [C2011 修·P0-A] **登记不插入**：decl 入登记表（跨头共享
                                # _ns_udts.h）——原每头各插 ⇒ C2011 type redefinition ✗
                                # [P0-A 注册侧去重] 同块只注册一次（第一键持块 ✓）
                                _blk_key = tuple(_ns_lines)
                                if _blk_key not in _NS_REGISTERED_BLOCKS:
                                    _NS_REGISTERED_BLOCKS.add(_blk_key)
                                    for _dl in _ns_lines:
                                        _dm = re.match(r'^(?:class|union|struct)\s+(\w+)', _dl)
                                        if _dm and _dm.group(1) not in _NS_DECL_REGISTRY:
                                            _NS_DECL_REGISTRY[_dm.group(1)] = _ns_lines
                                # 本头改 include 共享头（decl 唯一 ✓ #pragma once 防重）
                                if '#include "pal3/gen/_ns_udts.h"' not in lines:
                                    _ins_at = 0
                                    for _j2, _l2 in enumerate(lines):
                                        if _l2.startswith('#include'):
                                            _ins_at = _j2 + 1
                                    lines.insert(_ins_at, '#include "pal3/gen/_ns_udts.h"')
                        lines.append("#pragma pack(pop)")
                        member_size = _packed_inline_size(_inline_data) \
                            or _inline_data.get('size', 4)   # W4-C0b：打包尺寸（402 非 404）
                        start_off = off + member_size
                        continue
                # Skip vfptr at +0 for classes with vtables (compiler-generated)
                if mname == 'vfptr' and off == 0 and class_vtable_slots(cls_name):
                    start_off = off + 4
                    continue
                # Insert gap padding before this member if needed
                if off > start_off:
                    gap_size = off - start_off
                    lines.append("    char _gap_%03X[%d]; // +0x%X" % (start_off, gap_size, start_off))
                # Full type restoration: annotation stores real C++ types,
                # codegen outputs them directly (no flatten for IDA limitations)
                if '<' in mtype or 'std::' in mtype:
                    simplified = simplify_stl_type(mtype, cls_name)
                    # Self-referencing nested types (e.g. queue<Common_State> inside
                    # SceneObj where Common_State = SceneObj::Common_State) need the
                    # nested type declared first. Since we don't have its layout,
                    # fall back to char[N] for these cases only.
                    original_has_self_ref = (cls_name + '::') in mtype
                    if original_has_self_ref:
                        _skeys = sorted(ann_members, key=lambda x: int(x))
                        try:
                            _idx = _skeys.index(off_str)
                        except ValueError:
                            _idx = -1
                        if _idx >= 0 and _idx + 1 < len(_skeys):
                            next_off = int(_skeys[_idx + 1])
                        else:
                            next_off = int(ann_size) if ann_size and ann_size != '?' else off + 4
                        msize = next_off - off
                        if msize > 0:
                            lines.append("    char %s[%d]; // +0x%X %s" % (mname, msize, off, simplified))
                        else:
                            lines.append("    int %s; // +0x%X %s" % (mname, off, simplified))
                        member_size = msize if msize > 0 else 4
                        start_off = off + member_size
                        continue
                    mtype = simplified
                elif '::' in mtype:
                    # Strip own class prefix for nested types
                    mtype = re.sub(r'^%s::' % re.escape(cls_name), '', mtype)
                    # After stripping, check if inner type name matches a flattened
                    # nested type (ClassName_InnerType). If the annotation stores it
                    # as SimpleName, the flattened type used for the generated header
                    # is ClassName_SimpleName.
                    _inner = mtype.strip()
                    _flat = '%s_%s' % (cls_name, _inner)
                    # [P0 2026-11-30] 只认「头里真有 enum <inner>」的平铺头：
                    # 类属枚举跟类走后不再单独发平铺头；残留的 class 桩曾让
                    # 本重写把成员改名成不存在的扁平类型（UIButton_UIBUTTON_STATE）。
                    _flat_hdr = None
                    for _d in ('', 'Misc', 'Combat', 'UI', 'Effect', 'Scene', 'Role', 'GameBase', 'Render', 'Data', 'MiniGame', 'Script'):
                        _cand = (OUTPUT_DIR / _d / ('%s.h' % _flat)) if _d else (OUTPUT_DIR / ('%s.h' % _flat))
                        if _cand.exists():
                            _flat_hdr = _cand
                            break
                    if _flat_hdr is not None:
                        if _is_enum_header(_flat_hdr, _inner):
                            mtype = _flat
                        elif os.environ.get('PAL3_STRICT_FLAT_ENUM', '1') != '0':
                            raise SystemExit('flat header %s exists but has no enum %s' % (_flat_hdr, _inner))
                # Check for _variants (union with alternative views)
                # Read from ida_structs.json (passed through by export_full.py)
                _ida_variants = _get_ida_structs().get(cls_name, {}).get('_variants', {})
                _field_variants = _ida_variants.get(off_str, {}).get('_variants', [])
                if not _field_variants:
                    _field_variants = _ida_variants.get(str(off), {}).get('_variants', [])
                if not _field_variants:
                    _field_variants = _ida_variants.get('0x%X' % off, {}).get('_variants', [])
                if _field_variants:
                    # F63（第 111 轮，**未生效/已回退**）：本分支与上面的多成员 union 分支不同，
                    # 原先不补 gap。按 sibling 分支的写法补了 `if off > start_off` 的 gap，
                    # 但对 SceneMgr **没有生效**（`m_nRoleCount` 仍编到 0xE0CC，注解 0xE0E0，−20）。
                    # 进一步定位：SceneMgr.json 的 `known_members` 在 0xC660..0xC6A0 只有 `m_nTodo_C660`
                    # (0xC660)，而 +0xC67E 的联合只存在于 IDA `_variants`；且该分支发射的内部 gap 名是
                    # **十进制**（`char _gap_50814[2]` = 0xC67E），说明 offset **键格式混用（十进制/十六进制）**，
                    # 外层的 `sorted_offsets` 与 `_variants.get(off_str)` 都按**字符串**处理
                    # ⇒ 排序/查找会错位，`start_off` 记账随之漂移。正解是把所有 offset 键统一成 int
                    # （排序 + 查找都用 int），再用 offsetof 探针复核。**本轮不做**（需整段重构 + 全量回归）。
                    lines.append("    union { // +0x%X" % off)
                    _emit_member(m, off, mname, mtype)
                    for v in _field_variants:
                        ref_type = v.get('type', '')
                        if ref_type == 'struct':
                            lines.append("        struct {")
                            _inner_prev = off
                            for mem in sorted(v.get('_members', []), key=lambda x: int(x['offset'], 0)):
                                _abs = int(mem['offset'], 0)
                                if _abs > _inner_prev:
                                    lines.append("            char _gap_%03X[%d];" % (_inner_prev, _abs - _inner_prev))
                                _t = mem.get('type', 'int')
                                _n = mem.get('name', '?')
                                _t_full = _t
                                _arr = re.search(r'^(.*?)((?:\[(?:0x[0-9a-fA-F]+|\d+)\])+)$', _t)
                                if _arr:
                                    _t = _arr.group(1).strip()
                                    _a = _arr.group(2)
                                    lines.append("            %s %s%s; // +0x%X" % (_t, _n, _a, _abs))
                                else:
                                    lines.append("            %s %s; // +0x%X" % (_t, _n, _abs))
                                _inner_prev = _abs + _type_extent(_t_full)
                            lines.append("        };")
                        else:
                            lines.append("        %s __%s;" % (ref_type, ref_type))
                    lines.append("    };")
                    # Union takes max space of all variants
                    _union_sizes = [_estimate_member_size(mtype)]
                    for v in _field_variants:
                        if v.get('type') == 'struct':
                            vs = 0
                            for mem in v.get('_members', []):
                                e = int(mem['offset'], 0) + _estimate_member_size(mem.get('type','int'))
                                vs = max(vs, e - off)
                            _union_sizes.append(vs)
                        else:
                            rd = _get_ida_structs().get(v['type'], {})
                            _union_sizes.append(rd.get('size', 0))
                    member_size = max(_union_sizes)
                    start_off = off + member_size
                    continue
                member_size = _emit_member(m, off, mname, mtype)
                start_off = off + member_size
            # Tail padding to reach total size
            if ann_size and ann_size != '?' and int(ann_size) > start_off:
                # ★ vptr 预留（2026-09-23）：注入虚析构的类，编译器隐式 vptr 独占 +0
                # ⇒ 尾部从 4 起算（total−4），否则类尺寸 +4 ✗（CEff* 家族实测）
                if _vfptr_reserved:
                    start_off = max(start_off, 4)
                if template_expr and _offset0_vptr_placeholder(cls_name):
                    lines.append("    static void * __vftable; // +0x0 (vfptr slot; 引用兼容，无存储)")
                    _vfptr_static_record(cls_name, 'void *', '__vftable')
                tail_size = int(ann_size) - start_off
                if tail_size > 0:
                    lines.append("    char _tail_%03X[%d]; // +0x%X" % (start_off, tail_size, start_off))
            if ann_size and ann_size != '?':
                lines.append("    // total size: 0x%X (%d)" % (int(ann_size), int(ann_size)))
            lines.append("")
    except Exception as e:
        import traceback; traceback.print_exc()

    # Auto-generate virtual destructor for classes that had _scalar_dtor
    # filtered out (compiler generates it automatically from the declaration).
    # Scan decomp JSONs to detect _scalar_dtor (same logic as data.py)
    # BUT only if the class doesn't already have an explicit destructor.
    # ⚠️ 2026-09-21：注入虚析构会**引入 vptr** ⇒ 只有注解**已计入 vptr**（offset0 是 vptr 成员）
    # 时才允许注入；否则会覆盖 offset0 的数据成员、把全部成员偏移推 +4 ✗
    # （实测：SceneMgr 删掉注入后 Create 25.5%→80.6%；审计 N/N 全成员冲突即此症）
    # 2026-09-23：拓宽 ②——offset0 恰为 void* 型 vptr 占位（无 vtable 槽）的纯载体类
    # （CEff* 家族）也注入；占位行由 F59 幻影清除机制移除，vptr 独占 +0 ✓
    # ⚠️ 模板特化类（template_expr 非空）跳过注入：注入的 `virtual ~扁平名()`
    # 与特化类名（CTaskTpl<...>）不匹配 ⇒ C2523 ×446 全库崩 ✗（2026-09-23 实测）。
    # 特化类的 36 字节按数据发射本就与二进制布局等价（其虚调用经 ret-N 槽号机制发射）✓
    # [真重复assert首猎#5修 2026-11-18] 注入dtor与槽循环dtor声明互斥——
    #   槽位flags判定有dtor槽时, 槽循环将发 `virtual ~Cls();`(带vptr等效),
    #   注入再发 `virtual ~Cls() {}` = C2535双析构(CEffgbParticle/RenderTarget3/
    #   UIFrameWnd 实证, 阻断220单元)。
    _slot_dtor_pending = any(
        str((_sl.get('addr') or '')).lower() in _flags_dtor_addrs
        for _vt_i in ((_annview.struct_by_class(cls_name) or {}).get('vtables') or [])
        for _sl in (_vt_i.get('slots') or []))
    if _will_inject_vptr and not _slot_dtor_pending:
        lines.append("    virtual ~%s() {}" % cls_name)
        lines.append("")

    # [每槽位置发射 2026-11-14] vtable声明按槽位顺序逐位发射——C++槽位=声明序,
    # 同址多槽(0x401800×4/0x4AF760×4)必须逐位独立声明, methods列表排序无法表达。
    # 名字/签名 = 注解vtables slots的canonical字段(正名账); 回退 methods名/slot_{位置}。
    # 叶slot0(删除式dtor)由注入~X或dtor槽规则接管, 此处跳过。
    # [真重复assert首猎#5修 2026-11-18] 槽名集先行初始化(槽循环登记生效名→方法循环守卫消费)
    _slot_names_by_addr = {}
    try:
        # [去越权 2026-11-14] 数据源 = ida_structs(export透传注解vtables, 合法上游)。
        # 退役 _read_vtable_from_binary(管线读二进制=越权) 与 true_vtable_map 依赖:
        # 注解 slots 有序列表本身就是表边界(15条=15槽), 无需任何走读。
        _is_vts = ((_ann_s or {}).get('vtables') or [])
        # [D8 全表声明 20261121] 「只发主表」(2026-11-14 parked)退役——MI 第二表
        # 自有方法槽(如 UIScene vtables[1] Render/CheckMouseHit/ReleaseTexture/
        # CreateScrollWidget)永不声明 ⇒ 定义侧 C2039 慢性病(UIScene 80错主体)。
        # C2535 防护改为: ①按址去重(_slot_decl_addrs, 既有) ②按名去重(_slot_decl_names
        # 新增——同名槽=同源方法(MI 双表指同一 override), 一名一声明) ③corpus
        # 所有权守卫(基址基名槽照旧跳过)。
        _vt_slots_flat = []
        _slot_decl_addrs = set()   # [声明按址发射 2026-11-17] 已发声明地址集
        _slot_decl_names = set()   # [D8 20261121] 已发声明名集(C2535 防护)
        # [真重复assert首猎#5修 2026-11-18] 槽名集前置初始化(槽循环登记生效名,
        #   方法循环守卫消费——原初始化在方法循环段=槽循环期不可见)
        _slot_names_by_addr = {}
        if _is_vts:
            for _vt_all in _is_vts:
                _vt_slots_flat.extend(_vt_all.get('slots') or [])
        def _norm_addr(_a):
            _a = str(_a)
            return '0x%08x' % int(_a, 16) if _a.lower().startswith('0x') else _a
        _all_vtable_slots_self = [(_norm_addr(_s0['addr']), None)
                                  for _s0 in _vt_slots_flat if _s0.get('addr')]
        _methods_by_addr = {}
        for _mn0, _ms0, _ma0 in (methods or []):
            _k0 = _ma0.lower() if isinstance(_ma0, str) else hex(_ma0)
            _methods_by_addr.setdefault(_k0, {'name': _mn0, 'signature': _ms0})
        if os.environ.get('PAL3_DEBUG_SLOT'):
            sys.stderr.write('DEBUG_SLOT %s: methods=%d flat=%d vtslots=%d\n' % (
                cls_name, len(methods or []), len(_vt_slots_flat), len(_all_vtable_slots_self)))
            if _vt_slots_flat:
                sys.stderr.write('  flat[1]=%r\n' % (_vt_slots_flat[1],))
        _slot_decls_emitted = True
        # [签名类型前向声明 2026-11-14] 槽位签名引用的类类型若无声明 ⇒ C2061。
        # 冗余前向声明合法C++ ⇒ 对全部指针参数类型无条件发射 class X;(排除内建/自身)。
        _builtin_t = {'void','char','int','float','double','long','short','bool','unsigned','signed',
                      'BYTE','WORD','DWORD','UINT','ULONG','BOOL','_BYTE','_WORD','_DWORD','size_t',
                      # [ev_0418] 调用约定关键字不是类名:this-call fnptr 参类型进槽签名扫描
                      #   ⇒ class __thiscall; 非法前向声明(C4234×13 头)
                      '__thiscall','__cdecl','__stdcall','__fastcall'}
        # [前向声明源修正 2026-11-16] 扫描源=已解析签名(methods条目, 产品层):
        #   旧源=槽sig(sig降维已清→读空→前向声明全丢→UIItem C2143阻塞223单元)
        _fwd_needed = []
        for _sl0 in _vt_slots_flat:
            _a0 = str(_sl0.get('addr') or '').lower()
            # [槽签正名优先 2026-11-16] 扫描源并集: 注解裁决形(ida_structs methods.signature)
            # + decomp 原始串 + 槽sig —— 前向声明是并集敏感(冗余合法), 非优先级敏感
            _sig_src = '%s %s %s %s %s' % (
                _annview.sm_text(((_ann_s or {}).get('methods') or {}).get(_a0) or {}),
                (_methods_by_addr.get(_a0) or {}).get('signature') or '',
                _global_sig_by_addr().get(_a0) or '',
                _family_slot_sig(cls_name, str((_sl0.get('name') or '')).split('::')[-1], _a0) or '',
                _annview.sm_text(_sl0) if isinstance(_sl0, dict) else '')
            for _t0 in re.findall(r'([A-Za-z_]\w*)\s*\*', _sig_src):
                if _t0 not in _builtin_t and _t0 != cls_name and _t0 not in _fwd_needed:
                    _fwd_needed.append(_t0)
        for _t0 in _fwd_needed:
            # [排除POD typedef类型 2026-11-17/对抗复核P1-2] 用预扫描集(确定性,
            #   三证据源)——旧增量_POD_TYPEDEFS_SET: ①顺序依赖(ASCII序大写类
            #   先于gb*类生成时typedef未入表) ②正则`typedef \w+`对多词基类型
            #   (unsigned char/__int64)不匹配, 61/112名漏保护(gbVFile实测)
            if _t0 in _scalar_alias_names():
                continue
            lines.insert(0, '')
            lines.insert(0, 'class %s;' % _t0)
        for _vi, _sn in enumerate(_all_vtable_slots_self):
            _slot_addr_hex = _sn[0]
            _sl = _vt_slots_flat[_vi] if _vi < len(_vt_slots_flat) else {}
            _nm = _sl.get('name')
            _sg = ''
            _m0 = _methods_by_addr.get(_slot_addr_hex.lower())
            # [继承槽回退 2026-11-16] 自有methods缺该址 → 祖先链行走(C7v3同推导原则):
            #   多槽同名地址(如CEffObj 0x4AF760四名)的继承槽, 派生类methods无条目,
            #   旧回退落占位符void() → C2555链雪崩(CEffgbParticle实证)
            if not _m0:
                try:
                    _ai_fb = int(_slot_addr_hex, 16)
                except (ValueError, TypeError):
                    _ai_fb = None
                if _ai_fb is not None:
                    _cur_fb = _ann_s or {}
                    _seen_fb = set()
                    _cur_fb2 = _cur_fb
                    # [对抗复核修复 2026-11-16] ida_structs条目无'name'键(0/1172实证)
                    #   ⇒ get('name')恒None ⇒ 首轮_seen_fb={None} ⇒ 第二轮祖先必命中None
                    #   ⇒ 环路在任何真实祖先处死断(CEffgbParticle slot9回退失效根因)。
                    #   改用dict对象身份(id)作visited键, 与'name'字段存在性解耦。
                    while _cur_fb2 and id(_cur_fb2) not in _seen_fb:
                        _seen_fb.add(id(_cur_fb2))
                        _bm = (_cur_fb2.get('methods') or {})
                        _hit_fb = None
                        for _kfb in _bm:
                            try:
                                if int(_kfb, 16) == _ai_fb:
                                    _hit_fb = _bm[_kfb]; break
                            except (ValueError, TypeError):
                                pass
                        if _hit_fb is not None:
                            _m0 = _hit_fb
                            break
                        _nb = None
                        for _bfb in (_cur_fb2.get('bases') or []):
                            _bnfb = _bfb.get('name') if isinstance(_bfb, dict) else _bfb
                            if _bnfb:
                                _nb = _bnfb; break
                        if not _nb:
                            break
                        _cur_fb2 = _get_ida_structs().get(_nb) or {}
            _mrow = _mapped_slot_row(cls_name, _slot_addr_hex)
            if _mrow and str(_mrow.get('name') or '').startswith('~'):
                continue
            if not _nm:
                _nm = (_m0 or {}).get('name') or _mapped_slot_name(cls_name, _slot_addr_hex, _vi)
            # [pure virtual 2026-12-20] 抽象基类纯虚槽(0x55434f=_purecall): 注解以
            #   slot.pure_virtual + slot.sig_model 显式建模 (不发明无体 virtual 声明;
            #   声明带 = 0 后派生类才有可覆盖的抽象契约, 编译器不再要求本类定义体)。
            #   槽级 opt-in: 未标 pure_virtual 的普通槽保持原行为。
            if isinstance(_sl, dict) and _sl.get('pure_virtual'):
                _pnm = _sl.get('name') or (_m0 or {}).get('name') \
                    or _mapped_slot_name(cls_name, _slot_addr_hex, _vi)
                _psg = _annview.sm_text(_sl)
                if not _psg and isinstance(_m0, dict):
                    _psg = _annview.sm_text(_m0)
                if not _psg:
                    raise RuntimeError(
                        'generate_header(%s): 纯虚槽%s 缺 sig_model（纯虚声明无签名可发）'
                        % (cls_name, _slot_addr_hex))
                if '::' in str(_pnm):
                    _pnm = str(_pnm).split('::')[-1]
                if not re.match(r'^[A-Za-z_]\w*$', str(_pnm)):
                    _pnm = _mapped_slot_name(cls_name, _slot_addr_hex, _vi) or ('_unnamed_%d' % _vi)
                _slot_names_by_addr.setdefault(
                    _slot_key(_slot_addr_hex), set()).add(str(_pnm))
                if _slot_addr_hex.lower() in _slot_decl_addrs:
                    continue
                if _pnm in _slot_decl_names:
                    continue
                _pret, _pcc, _ppar, _pright = parse_signature(_psg)
                _pret = re.sub(r'\bvirtual\b', '', _pret).strip()
                if _ppar and re.match(r'^\s*[\w:]\w*[\s\*&]+this\s*,?\s*', _ppar):
                    _ppar = re.sub(r'^\s*[\w:]\w*[\s\*&]+this\s*,?\s*', '', _ppar)
                else:
                    _ppar = re.sub(r'(^|\()\s*this\s*,\s*', r'\1', _ppar)
                _slot_decl_names.add(_pnm)
                _slot_decl_addrs.add(_slot_addr_hex.lower())
                lines.append('    virtual %s %s(%s)%s = 0; // slot%d %s' % (
                    _pret, _pnm, _ppar, _pright or '', _vi, _slot_addr_hex))
                continue
            # [adjustor thunk 不声明 2026-12-19] 调整 thunk 是编译器产物（sub ecx,N; jmp target）：
            # 生成的 C++ 类里不能声明一个无定义的虚函数去占位；目标函数在基类/本类已有声明。
            # 跳过槽声明（登记名集让方法循环的同址同名守卫一并跳过），
            # 不改动目标函数声明/布局。CEffSParticle/CEffShock/CEffgbParticle 四槽实证。
            _m_ann0 = {}
            try:
                _m_ann0 = (((_ann_s or {}).get('methods') or {}).get(
                    '0x%08x' % int(_slot_addr_hex, 16)) or {})
            except (ValueError, TypeError):
                pass
            if isinstance(_m_ann0, dict) and str(_m_ann0.get('role') or '') == 'adjustor_thunk':
                for _tn in (_nm, _m_ann0.get('name'), (_m0 or {}).get('name'), _sl.get('name')):
                    if _tn:
                        _slot_names_by_addr.setdefault(
                            _slot_key(_slot_addr_hex), set()).add(str(_tn).split('::')[-1])
                continue
            # [#717] 继承槽：本类 methods 非空但无该地址 ⇒ 不发声明，靠基类（env 回退）
            if os.environ.get('PAL3_DISABLE_INHERIT_SLOT_SKIP') != '1' and _should_skip_inherited_slot(
                    bool(_methods_by_addr), _slot_addr_hex, list(_methods_by_addr.keys())):
                _slot_names_by_addr.setdefault(_slot_key(_slot_addr_hex), set()).add(_nm)
                continue
            # [dtor判定前置 2026-11-17 复核P0-C1] ~Cls/_scalar_dtor形必须先于合法标识符
            # 守卫处理——守卫把'~UIWnd'改写slot_5导致dtor分支死代码(C2555×56根因)。
            # dtor槽发射析构声明后continue, 永不进守卫/签名链。
            _dtor_form0 = re.match(r'^(~|_sdtor_|_scalar_dtor|.*scalar_deleting)', str(_nm) or '')
            # [推断退役 2026-11-17 用户裁定] 发射唯一决策源=flags; 名字形态降级为
            #   检测器——名形命中而flags缺失=注解数据bug, assert显形(兜底逻辑→assert)
            if str(_slot_addr_hex).lower() in _flags_dtor_addrs:
                # 2026-12-16 PSWO：槽0 0x44ab40 名 ~UICaption（flags dtor）是派生类
                #   dtor 的 adjustor thunk（sub ecx,0x44; jmp 0x44a7d0），不是本类
                #   析构声明；本类 methods 该址条目只有 decomp 名 sub_44AB40
                #   （PalScriptWaitObj_sub_44AB40_0044ab40.json），不是 ~Cls。
                #   因此判据=槽名与 methods 名都不是本类 dtor（~Cls）⇒ 外来 dtor
                #   槽，发 inline 空体占槽位（保持槽序与 slot 注释号）。
                #   对照 CameraCtrl 槽0 名 ~GameObject 但 methods 有 0x41cba0
                #   ~CameraCtrl（~Cls）⇒ 走正常声明。
                if (str(_nm or '').startswith('~') and str(_nm or '') != '~' + cls_name
                        and str((_m0 or {}).get('name') or '') != '~' + cls_name):
                    if not has_dtor_decl:
                        lines.append("    virtual ~%s() {}" % cls_name)
                        has_dtor_decl = True
                    continue
                # [一类一析构声明 2026-11-17] ??1真析构+??_G删除析构都是独立函数但
                #   源码级只声明一次——删除析构是编译器产物不入源(源模型)。第二个
                #   dtor形地址跳过发射(非静默: 一类一析构是C++结构真相)。
                if not has_dtor_decl:
                    lines.append("    virtual ~%s();" % cls_name)
                    has_dtor_decl = True
                continue
            if _dtor_form0:
                raise RuntimeError(
                    'generate_header(%s): 槽%s 名呈dtor形态(%r)但flags缺dtor——'
                    '身份标注缺失(注解bug), 先修flags再跑' % (cls_name, _slot_addr_hex, str(_nm)[:40]))
            # [合法标识符守卫 2026-11-14] 槽名带作用域前缀(旧普查'CCBPanelSlot::X'形)
            # = 非法C++标识符 ⇒ 剥前缀取尾段; 剥后非标识符 ⇒ 回退slot_{位置}
            if '::' in str(_nm):
                _nm = str(_nm).split('::')[-1]
            if not re.match(r'^[A-Za-z_]\w*$', str(_nm)):
                _nm = _mapped_slot_name(cls_name, _slot_addr_hex, _vi) or ('_unnamed_%d' % _vi)
            # [D8 按名去重 20261121] 同名槽=同源方法(MI 双表指同一 override)——
            # 一名一声明(C2535 防护; RoleSystem::AllocSlotData 双声明实证同根因)。
            # dtor 槽已由上方 has_dtor_decl 所有权处理, 不入本集。
            # [登记先行 20261121] _slot_names_by_addr 必须对**所有**到访槽登记
            #   (含被 corpus/去重 continue 的槽)——方法循环守卫按 (址,名) 双键消费,
            #   漏登记=方法循环重声明(CEffgbParticle RenderEffectPass 实证)。
            _slot_names_by_addr.setdefault(
                _slot_key(_slot_addr_hex), set()).add(_nm)
            if not _sg:
                # [槽签正名优先 2026-11-16] 优先级链修正: 槽sig(槽位契约) → 注解裁决形
                # (ida_structs methods.signature = 正名账 canonical render(sig_model))
                # → decomp 原始串(Hex-Rays 未裁决形, 含垃圾返回型+this泄漏) → 占位符。
                # 旧链槽sig→decomp 使 decomp 垃圾形压过注解裁决: UIWnd::Render
                # decomp='virtual int __thiscall(RoleCameraCtrl *this)' vs 注解 void 双证
                # ⇒ 基类发 int / 派生发 void = C2555×2955 断点环。无新字符串形态:
                # 消费注解层已落盘的 signature 字符串本身。
                # [地址级签名统一 2026-11-17] 退役slot.sig不再读取; 全局映射命中
                # = 一地址一签名(methods条目=真值), 链一致性由结构保证而非数据填充。
                # [按名族投票全签名 2026-11-17] 折叠载体四名各自签名不同(float/int),
                # 地址条目参数组合对折叠载体天然不足 → 槽声明=按名投票获胜全签名
                # (P0修复后各chain_unified条目参数=pre编译态/个数=census, 投票胜者干净);
                # 无票回退地址条目组合(纯桩链零变更)。
                # [本类自有契约优先 2026-11-18 真重复assert#5修] 槽址在本类methods有
                #   条目(sig_model非pending)⇒槽契约=本类条目sig_model——族投票按"名"
                #   跨类取签, 会把派生自有覆盖签名(SaleUI Update(CCBUI**,int))压成
                #   基类桩形(void()) ⇒ 与方法循环同名同参双声明(真重复实证)。
                #   投票仍服务无本类条目的槽(折叠载体多契约)。
                try:
                    _own_key = '0x%08x' % int(str(_slot_addr_hex), 16)   # [hex归一化] 长形键(methods键形0x%08x)
                except (ValueError, TypeError):
                    _own_key = str(_slot_addr_hex).lower()
                _own_e = (((_ann_s or {}).get('methods') or {}).get(_own_key) or {})
                _own_sig = _annview.sm_text(_own_e) if isinstance(_own_e, dict) else ''
                # [571] 注解占位签(sig_inferred)不得压过 decomp 真形：CEffModel::UpdateFrameAdjustor
                # 注解 sig_model=void()（占位）但 decomp=void(int,CEffect*,float) ⇒ 头/定义 C2511。
                # 占位条目直接放弃本类优先，落回族投票/全局 decomp 签。
                if isinstance(_own_e, dict) and _own_e.get('sig_inferred'):
                    _own_sig = ''
                    import os as _os571
                    if _os571.environ.get('PAL3_DISABLE_571_SIGMODEL') != '1':
                        _dsig571 = _decomp_sig_by_addr().get(str(_slot_addr_hex).lower())
                        if _dsig571:
                            _own_sig = _dsig571
                if _own_sig:
                    _sg = _own_sig
                else:
                    _fam_full = _family_slot_sig_full(cls_name, _nm, _slot_addr_hex)
                    if _fam_full:
                        _sg = _fam_full
                    else:
                        _ret_vote = _family_slot_sig(cls_name, _nm, _slot_addr_hex)
                        _base_sig = _global_sig_by_addr().get(_slot_addr_hex.lower()) \
                            or sm_text(((_ann_s or {}).get('methods') or {}).get(_slot_addr_hex.lower()) or {}) \
                            or sm_text(_m0 or {}) or ''
                        if _ret_vote and _base_sig:
                            _mb = re.match(r'^(virtual\s+)?([\w:]+(?:\s*\*)?)\s*(.*)$', _base_sig)
                            if _mb:
                                _sg = '%s%s %s' % (_mb.group(1) or '', _ret_vote, _mb.group(3) or '__thiscall()')
                            else:
                                _sg = '%s __thiscall()' % _ret_vote
                        elif _ret_vote:
                            _sg = '%s __thiscall()' % _ret_vote
                        else:
                            _sg = _base_sig or 'void __thiscall()'
            # [dtor已在守卫前发射并continue——此处不可达]
            _ret0, _cc0, _par0, _ret_right0 = parse_signature(_sg)
            _ret0 = re.sub(r'\bvirtual\b', '', _ret0).strip()
            # [this泄漏规范化 2026-11-14] Hex-Rays 泄漏的显式 this 形态两种:
            #   '(this, int a2)' 裸this / '(class UIWnd *this, tagRECT *...)' 带类型this
            # 通用规范化 = 剥第一个参数(当其为 this 形: 以 *this 结尾), 与P-A系同职责
            if _par0 and re.match(r'^\s*[\w:]\w*[\s\*&]+this\s*,?\s*', _par0):
                _par0 = re.sub(r'^\s*[\w:]\w*[\s\*&]+this\s*,?\s*', '', _par0)
            else:
                _par0 = re.sub(r'(^|\()\s*this\s*,\s*', r'\1', _par0)
            # [ev_0410] vtable 槽声明路径同样须把 `__thiscall (*)(...)` 参数转成员指针形:
            # VC6 无法拼写该类型(C4234), 而定义侧 stage4 `_fix_member_fn_callbacks` 已转
            # `int (Cls::*)(...)` ⇒ 头/定义不一致 C2511(CEffSParticle::ForwardToCallee
            # 0x004c2850 实测; 方法循环 4116 区已有同一改写, 槽路径此前漏掉)。
            if _par0 and '__thiscall' in _par0:
                from pipeline.gen.sig_resolve import rewrite_thiscall_fnptr_param  # [TOS C6]
                _par0 = ', '.join(
                    rewrite_thiscall_fnptr_param(p, cls_name) if '__thiscall' in p else p
                    for p in split_params(_par0))
            # [声明按址发射 2026-11-17 assert首猎] 折叠载体多槽同址(slot0/slot7同址
            #   实证)——一函数一声明, 声明按唯一址发射; 槽布局由vtable注释块记录,
            #   声明重复=生产者按槽而非按址(真重复assert首例CCBFiveNimbusWindow)。
            if _slot_addr_hex.lower() in _slot_decl_addrs:
                continue
            # [继承槽所有权] 槽址非自有方法址 且 槽名被corpus覆写 ⇒ 方法循环所有, 跳过
            if (_nm in _corpus_method_names
                    and str(_slot_addr_hex).lower() not in _corpus_addr_set):
                continue
            # [D8 按名去重 20261121] 同名槽=同源方法(MI 双表指同一 override)——
            #   一名一声明(C2535 防护)。置于 corpus/址守卫后: 仅**实际发射**的槽
            #   占名(corpus 跳过槽不占名——其名未声明, 同名自有槽仍需声明:
            #   UIScene Render 案: t0 基址槽被 corpus 跳过, t1 自有槽须发)。
            if str(_slot_addr_hex).lower() not in _flags_dtor_addrs:
                if _nm in _slot_decl_names:
                    continue
                _slot_decl_names.add(_nm)
            _slot_decl_addrs.add(_slot_addr_hex.lower())
            # [真重复assert首猎#5修 2026-11-18] 登记槽循环"生效名"(未名槽回退链
            #   methods名/slot_N)→_slot_names_by_addr——方法循环同名防重复守卫
            #   依赖此集; 未名槽回退名不登记=守卫漏配(Object slot_unk_* 实证)
            try:
                _slot_names_by_addr.setdefault(
                    '%08x' % int(_slot_addr_hex, 16), set()
                ).add(str(_nm).split('::')[-1])
            except (ValueError, TypeError):
                pass
            lines.append("    virtual %s %s(%s)%s; // slot%d %s" % (
                _ret0, _nm, _par0, _ret_right0 or '', _vi, _slot_addr_hex))
        lines.append("")
    except Exception as _e_slot:
        import traceback; traceback.print_exc()
        _slot_decls_emitted = False

    # Methods (deduplicate by name+params to avoid C2535)
    # Pre-compute opaque type info (needed before method loop to suppress ctor decl)
    _is_opaque = False
    _ann_for_check = _get_ida_structs()
    _check_struct = _ann_for_check.get(cls_name, {})
    _check_size = _check_struct.get('binary_size') or 0
    _check_members = _check_struct.get('data_members', [])
    if _check_size and _check_size <= 16 and len(_check_members) == 0:
        _is_opaque = True
    if methods:
        # Sort: vtable methods first (in slot order by address), then non-vtable by addr
        _vtable_addr_order = {}
        # [去越权 2026-11-14] 数据源 = export透传的注解vtables(逐字段等值纪律)。
        # 退役二进制读取——"annotation可能不完整"的时代已结束(正名账落地, 每槽addr/name/sig齐备)。
        _is_vts_main = ((_ann_s or {}).get('vtables') or [])
        _all_vtable_slots = []
        for _vt1 in _is_vts_main:
            for _s1 in (_vt1.get('slots') or []):
                if _s1.get('addr'):
                    _all_vtable_slots.append((_norm_addr(_s1['addr']), _s1.get('name')))
        if not _all_vtable_slots:
            _all_vtable_slots = class_vtable_slots(cls_name, with_addr=True)
        for _vi, _sn in enumerate(_all_vtable_slots):
            _vtable_addr_order[int(_sn[0], 16)] = _vi

        # ★ vtable 映射完整性：确保每个 vtable 槽位都有对应的 virtual 声明。
        # 缺失的槽位（地址不在 methods 列表中）补占位条目，
        # 否则编译器 vtable 槽位数 < 二进制 vtable 槽位数 ⇒ 布局/调用不匹配 ✗
        _method_addrs = set()
        for _mn, _ms, _ma in methods:
            try:
                _method_addrs.add(int(_ma, 16) if isinstance(_ma, str) else _ma)
            except (ValueError, TypeError):
                pass
        # [每槽位置发射 2026-11-14] vtable槽声明由槽位块逐位发射(含占位),
        # 旧 completion 占位机制整体退役(其产物被 _vt_covered 跳过=死代码)。
        # 方法列表只含注解methods条目 —— 非虚表方法在此后循环发射。

        def _method_sort_key(item):
            _addr = int(item[2], 16) if isinstance(item[2], str) else item[2]
            if _addr in _vtable_addr_order:
                return (0, _vtable_addr_order[_addr], _addr)
            return (1, 0, _addr)
        # Add undef guards for Windows API macros that conflict with method names
        _MACRO_CONFLICTS = _MACRO_CONFLICT_NAMES
        _conflict_undefs = []
        for _mn, _ms, _ma in methods:
            if _mn in _MACRO_CONFLICTS:
                _ul = '#ifdef %s\n#undef %s\n#endif' % (_mn, _mn)
                if _ul not in _conflict_undefs:
                    _conflict_undefs.append(_ul)
        if _conflict_undefs:
            for _ul in reversed(_conflict_undefs):
                lines.insert(1, '')
                lines.insert(1, _ul)

        seen_methods = set()
        # [hex归一化 2026-11-14] hex()产短形(0x4c0620)而方法条目长形(0x004c0620) ⇒ 集合永不匹配 ⇒ 跳过失效
        _vt_covered = set(('%08x' % int(_sn[0], 16)) for _sn in (_all_vtable_slots or []) if _sn[0]) if _slot_decls_emitted else set()
        # [折叠别名声明 2026-11-17] 槽址→槽名集: 折叠载体一址多名(NullCallback等址级
        # 别名≠槽链名) → methods条目名不在槽名集=别名声明, 不跳过(C2039修复);
        # 同名条目仍跳过(防C2535双声明)
        # [真重复assert首猎#5修 2026-11-18] 显式槽名并入槽循环已登记的生效名集(只增不覆)
        for _sn0 in (_all_vtable_slots or []):
            if _sn0[0]:
                _k0 = '%08x' % int(_sn0[0], 16)
                _slot_names_by_addr.setdefault(_k0, set()).add(str(_sn0[1] or '').split('::')[-1])
        for method_name, sig, addr in sorted(methods, key=_method_sort_key):
            try:
                _al0 = ('%08x' % int(addr, 16)) if isinstance(addr, str) else ('%08x' % addr)
            except (ValueError, TypeError):
                _al0 = str(addr).lower()
            if _al0 in _vt_covered and method_name in _slot_names_by_addr.get(_al0, ()):
                continue  # [每槽位置发射+折叠别名豁免 2026-11-17] 同名槽址=已逐位声明;
                # 异名条目(NullCallback等址级别名)=合法折叠别名声明, 放行
            # Strip Hex-Rays annotations before parsing: __userpurge/@<eax>/@<ecx>
            sig = re.sub(r'@<\w+>', '', sig)
            sig = re.sub(r'\s*__userpurge\s*', ' ', sig)
            sig = re.sub(r'\s*__usercall\s*', ' ', sig)
            # NOTE: signature comes from decomp JSON (cfunc.type.dstr()).
            # Do NOT override with annotation pass-through — that would
            # reintroduce .h/.cpp type mismatches (C2556).
            # Type corrections must go through: annotate→SetType→IDB→re-export.
            if not sig.strip():
                # [空sig采信sig_model 2026-11-18] corpus无条目(仅注解声明)时,
                #   旧路径sig=''→parse空→cc=''→is_static=True→'static int X();'
                #   错形(GetRoleAI/GetRoleNum实证)。sig_model是注解真值, 渲染采信。
                _sm_e = (((_ann_s or {}).get('methods') or {}).get(str(addr).lower()) or {})
                _sm_t = sm_text(_sm_e) if isinstance(_sm_e, dict) else ''
                if _sm_t:
                    sig = _sm_t
            ret, cc, params, ret_right = parse_signature(sig)

            # [推断退役 2026-11-17] 发射唯一决策源=flags; 名字形态=检测器(assert)
            is_ctor = isinstance(addr, str) and addr.lower() in _flags_ctor_addrs
            is_dtor = isinstance(addr, str) and addr.lower() in _flags_dtor_addrs
            if not is_ctor and method_name == cls_name:
                raise RuntimeError(
                    'generate_header(%s): 方法名=类名(ctor形)但flags缺ctor @%s——'
                    '身份标注缺失, 先修flags' % (cls_name, addr))
            if not is_dtor and method_name.startswith('~'):
                raise RuntimeError(
                    'generate_header(%s): 方法名呈dtor形(%r)但flags缺dtor @%s——'
                    '身份标注缺失, 先修flags' % (cls_name, method_name[:30], addr))
            # [生产者不相交化 2026-11-17 flags化+所有权唯一化] dtor所有权=槽位循环
            #   是否已发(has_dtor_decl)——比_vt_covered覆盖完整姓更本质(所有者即置位者)。
            _is_dtor_slot_owned = has_dtor_decl
            _has_ovl = re.search(r'__ovl_[0-9a-fA-F]+$', method_name)
            is_thiscall = '__thiscall' in cc
            # Also treat as thiscall if params contain '*this' (IDA sometimes omits __thiscall)
            if not is_thiscall and '*this' in params:
                is_thiscall = True
            is_static = not is_thiscall and not is_ctor and not is_dtor
            # P-A16 (2026-11-10): annotation methods 的 static 签名覆盖 decomp 的 __thiscall
            # (Hex-Rays decomp JSON 永远报 __thiscall 因为 IDA 归属到类; 但纯 dlgproc 等
            #  this=0 的函数实际是 static——annotation 层已修正, 头/体需跟随)
            try:
                # [L-DLGPROC 路径修 2026-11-11] 原 dirname^3 拼 PROJECT/pipeline/data/...
                #   (少一层)——路径恒不存在, static 覆盖静默失效。修: annotation_view
                #   单点读(R98 单点律, 同文件 P-A5h 先例)。
                import annotation_view as _av16
                from data import store as _store16
                _s16 = _av16.struct_by_class(cls_name, store=_store16)
                _au = str(addr).upper().replace('0X', '0x')
                _am = None
                if _s16:
                    _am = (_s16.get('methods', {}) or {}).get(_au)
                    if _am is None:
                        for _mk, _mv in (_s16.get('methods', {}) or {}).items():
                            if str(_mk).upper() == _au:
                                _am = _mv; break
                if _am and 'static' in (_am.get('flags') or []):
                    # [static→flags 迁移 20261123·用户裁定] static 字段退役,
                    #   flags 唯一决策源(N23 门禁 static+thiscall 矛盾拒准入,
                    #   在库 static 条目 cc 必为 cdecl/stdcall ⇒ 成员静态形)
                    is_static = True
                    is_thiscall = False
            except Exception as _e16:
                print('[P-A16-EXC] %s %s: %s' % (cls_name, addr, str(_e16)[:80])[:120])

            # Strip register annotations
            # ★ vtable 槽位方法必须 virtual（2026-09-25）
            _addr_int_vt = int(addr, 16) if isinstance(addr, str) else addr
            # [sig_model参数采信 2026-11-18] 方法循环params来自decomp签名解析
            #   (hexrays渲染), 但sig_model params是注解层真值——当sig_model有
            #   非pending参数时, 参数个数采信sig_model(修C2660参数个数不匹配族)
            _sig_params_count = None
            _sm_e2 = (((_annview.struct_by_class(cls_name) or {}).get('methods') or {}).get(str(addr).lower() if isinstance(addr, str) else addr) or {})
            _sm2 = _sm_e2.get('sig_model') or {} if isinstance(_sm_e2, dict) else {}
            if _sm2 and not _sm2.get('pending') and _sm2.get('params') is not None:
                _sig_params_count = len(_sm2['params'])
            _is_vt_method = _addr_int_vt in _vtable_addr_order
            if _is_vt_method:
                is_static = False  # vtable 方法不可能是 static

            params = re.sub(r'@<\w+>', '', params)

            # Remove this pointer from params (always first param for __thiscall)
            # Only if params actually contain 'ClassName *this' — annotation sigs now omit it.
            if is_thiscall and params:
                param_list = split_params(params)
                if param_list and (re.search(r'\*(\w+\s+)?this\b', param_list[0])
                                   or param_list[0].startswith(cls_name + ' ')):
                    param_list = param_list[1:]
                params = ', '.join(param_list)
                # [sig_model参数采信 2026-11-18] sig_model有非pending参数时，
                #   参数个数采信sig_model(修正decomp签名解析的参数个数偏差)
                if _sig_params_count is not None:
                    _cur_pl = split_params(params) if params else []
                    if len(_cur_pl) != _sig_params_count and len(_cur_pl) > _sig_params_count:
                        params = ', '.join(_cur_pl[:_sig_params_count])

            # Fix invalid parameter names (starting with digit or 'this' keyword)
            if params:
                from pipeline.gen.sig_resolve import rewrite_thiscall_fnptr_param  # [TOS C6]
                def _fix_param(p):
                    p = p.strip()
                    # thiscall fn-ptr params → member-pointer form (VC6
                    # cannot spell the fn-ptr form; callback class is the
                    # enclosing method's class per binary evidence)
                    if '__thiscall' in p:
                        p = rewrite_thiscall_fnptr_param(p, cls_name)
                    m = re.match(r'^(.+?[\s\*])(\d\w*)$', p)
                    if m:
                        return '%s a_%s' % (m.group(1), m.group(2))
                    # 'this' is a C++ keyword — rename to '_this'
                    if re.match(r'^(.+[\s\*])this$', p):
                        return '%s_this' % p
                    return p
                param_list = split_params(params)
                param_list = [_fix_param(p) for p in param_list]
                # Deduplicate parameter names (IDA sometimes gives same name to different params)
                seen_names = {}
                for idx, p in enumerate(param_list):
                    m = re.match(r'^(.+[\s\*])(\w+)$', p.strip())
                    if m:
                        pname = m.group(2)
                        if pname in seen_names:
                            param_list[idx] = '%s%s%d' % (m.group(1), pname, idx)
                        seen_names[pname] = idx
                params = ', '.join(param_list)

            # Skip invalid method names and calling conventions
            if '`' in method_name or ' ' in method_name or '?' in method_name:
                continue
            if 'vtbl_' in ret or 'vtbl_' in params or '__vftable' in sig:
                lines.append("    // [IDA_VTABLE] %s; // %s" % (method_name, addr))
                continue
            if '__userpurge' in sig or '__usercall' in sig:
                lines.append("    // [IDA_USERPURGE] %s; // %s" % (method_name, addr))
                continue
            if '@<' in sig:
                lines.append("    // [IDA_REGPARAM] %s; // %s" % (method_name, addr))
                continue

            # VC6 supports __thiscall in function pointer type declarations.
            # Keep calling conventions intact. Only rename 'this' to '_this'.
            if sig.count('(') > 2:
                def _fix_nested_this(m):
                    return m.group(0).replace(' this', ' _this').replace('*this', '*_this')
                params = re.sub(r'\([^)]*\bthis\b[^)]*\)', _fix_nested_this, params)

            # Build declaration, wrapping method name in () when it conflicts
            # with a Windows function-like macro (e.g. CreateDialog) to prevent
            # preprocessor expansion. Wrap in a separate function for clarity.
            # [dtor槽规则 2026-11-14] MSVC: virtual ~X() 占 vtable slot0; 二进制 slot0
            # = 删除式dtor(定谳 dtor_slot_adjudication_20261114)。注入dtor存在的类,
            # 其 slot0 的删除式dtor方法(_sdtor_*/scalar_deleting/~X 形)改发**非虚**——
            # 否则双dtor位 ⇒ 全表+1错位(首轮复核风险#4实证, CEffQuake.h 13条对15槽)。
            # 无注入dtor的类(如抽象基 CEffObj)slot0 方法保持 virtual 占位。
            def _safe_method_name(name):
                _MACRO_CONFLICTS = {'CreateDialog', 'CreateWindow', 'DestroyWindow',
                                    'LoadMenu', 'LoadBitmap', 'LoadImage', 'LoadCursor',
                                    'PostMessage', 'SendMessage', 'DefWindowProc'}
                return '(%s)' % name if name in _MACRO_CONFLICTS else name
            _mn = _safe_method_name(method_name)
            if is_ctor:
                if _is_opaque:
                    continue  # opaque type generates its own ctor body
                # [ctor参数采信sig_model 2026-11-18] sig_model params=[](RET判据
                #   retn裸=零参)时, 强制发无参ctor——decomp签名的按值参数是
                #   hexrays鬼影(CCBStageCam Buffer实证, RET n=裸=零参)
                _sm_addr = str(addr).lower() if isinstance(addr, str) else ''
                _sm_entry = (((_annview.struct_by_class(cls_name) or {})
                              .get('methods') or {}).get(_sm_addr) or {})
                _sm_p = (_sm_entry.get('sig_model') or {}).get('params')
                if sm_text(_sm_entry) and _sm_p == []:
                    decl = "    %s();" % cls_name
                else:
                    decl = "    %s(%s);" % (cls_name, params)
            elif is_dtor:
                # [生产者不相交化 2026-11-17] 槽位循环(:3188)是虚dtor唯一所有者
                #   (_dtor_form0 分支已发 virtual ~Cls();)——本分支只发**非槽**dtor。
                #   槽已覆盖再发=真重复(1081条账本实证, 抽样200/200)。判据: 该方法
                #   地址已入 _vt_covered, 或方法名即 ~Cls 形(槽循环按名判定, 此处
                #   按名对齐同一所有权)。
                if _is_dtor_slot_owned:
                    continue
                if _has_ovl:
                    decl = "    %s();" % method_name
                else:
                    decl = "    ~%s();" % cls_name
            elif ret_right:
                if is_static:
                    ret = re.sub(r'\bvirtual\b', '', ret).strip()
                    # IDA [thunk] 签名自带 'static'（如 GetCGEntry）——is_static 分支
                    # 已显式加 static，不剥会成 `static static`（C2159，CG_Entry.h）。
                    ret = re.sub(r'\bstatic\b\s*', '', ret).strip()
                    # [static cc 拼写 20261123] static 成员默认 __cdecl 隐含,
                    #   cc=stdcall 必须显拼——否则取函数指针赋 DLGPROC 型形参时
                    #   fnptr 类型 cdecl≠stdcall(WINDOWS.H) ⇒ C2664
                    #   (CCBStageCam::DlgProc CreateDialogParamA 实证)。
                    #   [VC6 形 20261123·晚] cc 须放返回型**之后**名之前——
                    #   `static __stdcall T * f()` 触发 C2165(can't modify
                    #   pointers to data, IsTaskValidButNotFinish 28 单元实证);
                    #   `static T * __stdcall f()` 为 VC6 安全形。
                    _cc_kw = '__stdcall ' if '__stdcall' in (cc or '') else ''
                    decl = "    static %s %s%s(%s)%s;" % (ret, _cc_kw, _mn, params, ret_right)
                else:
                    # [每槽位置发射 2026-11-14 / 生产者不相交化 2026-11-17] vtable地址
                    # 已由槽位块按址声明——地址已覆盖且名与槽名匹配 ⇒ 槽位块所有, 跳过
                    # (原代码只调virtual前缀从不跳过=双发射根源, CCBResultWindow
                    # OnMessage assert首猎实证)。别名(名不匹配)=折叠兄弟直调入口, 保留。
                    if (_addr_int_vt in _vt_covered) and (
                            _mn in _slot_names_by_addr.get('%08x' % _addr_int_vt, set())):
                        continue
                    _is_alias = (_addr_int_vt in _vt_covered) and (
                        _mn not in _slot_names_by_addr.get('%08x' % _addr_int_vt, set()))
                    if _is_alias:
                        # [折叠别名非virtual 2026-11-17] 别名=同址折叠的直调入口(复核P1-3),
                        # virtual前缀=幻影虚表条目(C++布局虚函数数>二进制槽数)
                        decl = "    %s %s(%s)%s;" % (ret, _mn, params, ret_right)
                    elif _addr_int_vt in _vtable_addr_order and not ret.startswith('virtual'):
                        decl = "    virtual %s %s(%s)%s;" % (ret, _mn, params, ret_right)
                    else:
                        decl = "    %s %s(%s)%s;" % (ret, _mn, params, ret_right)
            elif is_static:
                ret = re.sub(r'\bvirtual\b', '', ret).strip()
                ret = re.sub(r'\bstatic\b\s*', '', ret).strip()
                _cc_kw = '__stdcall ' if '__stdcall' in (cc or '') else ''
                decl = "    static %s %s%s(%s);" % (ret, _cc_kw, _mn, params)
            else:
                # vtable 方法强制 virtual（编译器 vptr 分发）——slot0 dtor 由槽位块/注解non_virtual处理
                # [生产者不相交化 2026-11-17] 同上: 地址覆盖+名匹配 ⇒ 槽位块所有, 跳过
                if (_addr_int_vt in _vt_covered) and (
                        _mn in _slot_names_by_addr.get('%08x' % _addr_int_vt, set())):
                    continue
                _is_alias = (_addr_int_vt in _vt_covered) and (
                    _mn not in _slot_names_by_addr.get('%08x' % _addr_int_vt, set()))
                if _is_alias:
                    decl = "    %s %s(%s);" % (ret, _mn, params)
                elif _addr_int_vt in _vtable_addr_order and not ret.startswith('virtual'):
                    decl = "    virtual %s %s(%s);" % (ret, _mn, params)
                else:
                    decl = "    %s %s(%s);" % (ret, _mn, params)

            # Virtual override: method inherited from base vtable but this class has its own impl.
            # Don't add virtual keyword — subclasses may have different return types (C2555 risk).
            if method_name in vtable_method_names:
                pass

            # Detect duplicate declarations
            def _strip_param_names(p_str):
                parts = split_params(p_str)
                stripped = []
                for p in parts:
                    p = p.strip()
                    m2 = re.match(r'^(.+[\s\*])(\w+)$', p)
                    stripped.append(m2.group(1).strip() if m2 else p)
                return ', '.join(stripped)

            # Dtor with address suffix (e.g. ~UIWnd_ef50): compiler-generated sdtor thunk, skip
            if is_dtor and method_name != '~%s' % cls_name:
                continue

            if is_dtor:
                if _has_ovl:
                    method_key = "%s()" % method_name
                else:
                    method_key = "~%s()" % cls_name
            elif is_ctor:
                method_key = "%s(%s)" % (cls_name, _strip_param_names(params))
            else:
                method_key = "%s(%s)" % (method_name, _strip_param_names(params))
            if method_key in seen_methods:
                _header_errors.append(
                    "DUPLICATE METHOD: %s::%s (addr=%s)" % (cls_name, method_key, addr))
                continue
            seen_methods.add(method_key)

            # [#246 数据化] 伪类型→真类型映射读 hardcode_policies.json
            #   （原写死 stdiobuf / std::ios_base；emit_cpp fwd 侧同表）。
            import hardcode_policies as _hp
            for _old_t, _new_t in _hp.type_aliases().items():
                decl = decl.replace(_old_t + ' *', _new_t + ' *')
                decl = decl.replace(_old_t, _new_t)
            if addr and str(addr).lower().replace('0x', '') in _varargs_addr_set() and '...' not in decl:
                decl = _add_varargs(decl)
            lines.append("%s // %s" % (decl, addr))

    # If class has parameterized ctor but no default ctor, add one
    # (skip for opaque structs which get their own ctor below)
    _ann_for_ctor = _get_ida_structs()
    _ctor_struct = _ann_for_ctor.get(cls_name, {})
    _ctor_size = _ctor_struct.get('binary_size') or 0
    _ctor_members = _ctor_struct.get('data_members', [])
    _is_opaque = (_ctor_size and _ctor_size <= 16 and len(_ctor_members) == 0)
    if methods and not _is_opaque:
        has_param_ctor = any(k.startswith(cls_name + '(') and k != cls_name + '()' for k in seen_methods)
        has_default_ctor = (cls_name + '()') in seen_methods
        if has_param_ctor and not has_default_ctor:
            # Not auto-generating a default constructor — if a class has parameterized
            # constructors only, there's a reason (e.g. gbCamera needs gbGfxManager*).
            # An empty default ctor would silently construct an invalid object.
            pass

    # For opaque scalar-wrapper structs (size <= 16, no real members —
    # _tail_* fill entries don't count), emit converting constructors.
    # Hex-Rays renders enum-like 1/2/4-byte IDA structs as classes, and its
    # output contains C-style casts like (tagEffClass)nVal which MSVC6 only
    # accepts when Cls has a Cls(int) constructor.
    # The default ctor body is EMPTY (zero codegen at /Od) — it exists only
    # because the user ctor suppresses the implicit one, which would break
    # local/array decls like `UIManager v[4];`. NO memset — that would inject
    # real initialization code at every declaration site.
    _isd_opaque = _get_ida_structs().get(cls_name, {})
    _isd_size = _isd_opaque.get('size') or 0
    if _isd_size == 1 and _is_known_enum(cls_name):
        _isd_size = 4   # MSVC6 enum = int(4B)；IDA size=1 伪影 ✗
    _isd_real_members = [m for m in (_isd_opaque.get('data_members') or [])
                         if not str(m.get('name', '')).startswith('_tail')]
    if _isd_size and _isd_size <= 16 and not _isd_real_members:
        _ctor_body = {
            1: "*(char*)this = (char)v",
            2: "*(short*)this = (short)v",
            4: "*(int*)this = v",
            8: "*(__int64*)this = (__int64)v",
        }.get(_isd_size)
        if _ctor_body:
            if (cls_name + '()') not in seen_methods:
                lines.append("    // Scalar-wrapper: ctors for IDA (Cls)int casts (no init code)")
                lines.append("    %s() {}" % cls_name)
            if (cls_name + '(int)') not in seen_methods:
                lines.append("    %s(int v) { %s; }" % (cls_name, _ctor_body))
            lines.append("")

    # Emit annotated operators (known_methods).
    # NOTE: the scalar-wrapper block above no longer emits operator int/=, so
    # no cross-block dedup flags are needed — the flags below only dedupe
    # within this loop.
    # P1-5（第八批）：收敛到 _annview.struct_by_class
    _ann_file_data = _annview.struct_by_class(cls_name)
    _has_op_int = False
    _has_op_assign = False
    _has_op_subscript = False
    if _ann_file_data:
        try:
            _ann_data = _ann_file_data
            for _slot, _minfo in _ann_data.get('known_methods', {}).items():
                if not isinstance(_minfo, dict):
                    continue
                if _minfo.get('name') == 'operator int' and not _has_op_int:
                    _first_member = None
                    for _off, _mi in _ann_data.get('known_members', {}).items():
                        if _off == '0' or _off == '0x0':
                            _first_member = _mi.get('name', 'Data')
                            break
                    _interim0 = _first_member and _first_member.startswith('_tail_')
                    if _first_member and not _interim0:
                        lines.append("    operator int() const { return %s; }" % _first_member)
                    else:
                        # [F2a 2026-11-18 复核员裁定] 偏移0成员是_tail_*interim数组
                        #   (语义未普查挂账态)→按字节读4字节对象, 与IDA (int)壳值等价;
                        #   return _tail_000(char[4])不可转int=C2440×7单元根因
                        lines.append("    operator int() const { return *(int*)this; }")
                    _has_op_int = True
                elif _minfo.get('name') == 'operator=' and not _has_op_assign:
                    _first_member = None
                    for _off, _mi in _ann_data.get('known_members', {}).items():
                        if _off == '0' or _off == '0x0':
                            _first_member = _mi.get('name', 'Data')
                            break
                    if _first_member:
                        lines.append("    void operator=(int v) { %s = v; }" % _first_member)
                    else:
                        lines.append("    void operator=(int v) { *(int*)this = v; }")
                    _has_op_assign = True
                elif _minfo.get('name') == 'operator[]' and not _has_op_subscript:
                    # Find a pointer member to use as array base
                    _ptr_member = None
                    for _off, _mi in _ann_data.get('known_members', {}).items():
                        _mt = str(_mi.get('type', ''))
                        if '*' in _mt and 'char' not in _mt:
                            _ptr_member = _mi.get('name')
                            break
                    if _ptr_member:
                        lines.append("    int& operator[](int i) { return ((int*)%s)[i]; }" % _ptr_member)
                    else:
                        lines.append("    int& operator[](int i) { return ((int*)this)[i]; }")
                    _has_op_subscript = True
        except:
            pass

    lines.append("};")
    lines.append("")

    # [ALIGN 修 2026-10-19] 类级 pack(1) 收口（判定见本函数上方 _need_pack）
    if _need_pack:
        lines.insert(_pk_open_idx, '#pragma pack(push,1)')
        lines.append('#pragma pack(pop)')

    # Emit typedef for underscore-prefixed types that had a bare-name alias
    # in the original project (e.g. typedef _Texture_Info Texture_Info;).
    _aliases = _get_underscore_aliases()
    if cls_name in _aliases:
        lines.append("typedef %s %s;" % (cls_name, _aliases[cls_name]))
        lines.append("")

    # P1(a) 修正（2026-09-19，长线计划第 1 条）：**声明了 virtual 方法的类不能再有 +0 占位**。
    # MSVC 会为有虚函数的类在 +0 隐式放入 vfptr；此时再显式发射一个 4 字节占位
    # （`void * __vftable;` 或 `char _gap_000[4];`），它会被挤到 +4，**其后每个成员都偏 4 字节**。
    # 实测（独立复核）：编译 `pal3/src/Misc/AStarPathFinder.cpp` 与二进制对比，
    # `AStarPathFinder::FindInOpen` 只差 2/34 字节（`8B 49 08` vs `8B 49 04`）= 94.1%，
    # 与 registry 记录的 94.1% 完全吻合。
    # 占位当初是为了让 `.cpp` 里残留的 `X->__vftable` 能编译；但那些站点本来就产不出字节忠实的
    # 代码（真修法是按二进制槽号发射虚调用），按"字节匹配 > 编译通过"的优先级，此处以布局正确为准。
    if any('virtual ' in _l for _l in lines):
        # 2026-09-23（CEff* 家族）：占位行不再**删除**而改为 **static 化** ——
        # 删除会让 .cpp 里既有 `X->__vftable` 引用编译失败（C2039，实测 +69 ✗）；
        # static 成员不占对象字节 ⇒ 布局效果与删除相同，且引用可编译（F59 先例 ✓）
        _ph = re.compile(r'^(\s*)(void \* __vftable;|char _gap_000\[4\];)\s*// \+0x0\s*$')
        _rewritten = []
        for _l in lines:
            _m = _ph.match(_l)
            _rewritten.append(
                '%sstatic %s // +0x0 (vfptr slot; 布局由编译器隐式 vfptr 提供)' % (_m.group(1), _m.group(2))
                if _m else _l)
        lines = _rewritten

        # F59（第 108 轮）：同型错位的**另一半**——注解在 +0 标的是一个"真实成员"（不是占位符）。
        # 有虚函数 + 注解带 vtable（本函数自己会发射 `// vtable (N methods…)`）⇒ 二进制里 +0 就是
        # 编译器隐式 vfptr；若头里再声明一个 +0 数据成员，它会被挤到 +4，**其后每个成员整体偏 4**。
        # 实测（编译期 offsetof 探针）：TextureLib `m_szPathBuf` 0xC→0x10、`m_nTexWidth` 0xB8→0xBC、
        # `m_Image` 0xCC→0xD0、`sizeof` 0x214→0x218；而二进制 `TextureLib::LoadTexture` @0x4A6930
        # 首条即 `8B B1 CC 00 00 00`（lea esi,[ecx+0xcc]）⇒ 注解偏移是**绝对**的。
        # 直接删该成员会让生成代码里大量 `X->成员` 引用编译不过（实测 S2 73→72、L1 37→36），
        # 因此改为把它声明成 **static 成员**：C++ 允许 `obj->静态成员`（VC6 实测可编译），
        # 而静态成员**不占对象字节** ⇒ 编译器隐式 vfptr 独占 +0，其后成员偏移全部归位，
        # 且所有既有引用仍可编译。语义上那些站点本来就是 vfptr 访问（真修法是按槽号发射虚调用）。
        # F62（第 110 轮）：尝试把门放宽到"类声明了 virtual"（理由：只要类有虚函数，MSVC 必然在 +0
        # 插入 vfptr，与注解是否带 vtable 无关；实测 SceneMgr 的 `_scalar_dtor` @0x004CD930 里有
        # `mov dword ptr [esi], 0x56f9b4`（写 .rdata vtable）⇒ 它确实是多态类）。
        # **但实测该放宽会让成员偏移更差**：`SceneMgr::ClearInactiveRoles` 里 `m_nRoleCount` 的
        # 读偏移由 −4（0xe0cc vs 原始 0xe0e0）恶化到 **−24（0xe0c8）** ⇒ 说明 `static` 别名会打乱
        # 生成器的 `_gap_` 记账（后续 gap 填充少算/多算），必须先修 gap 记账才能真正放宽。
        # 故本轮回退到 F59 的窄门（仅"注解带 vtable"的类），F63 待做。
        if any('// vtable (' in _l for _l in lines) or ann_struct_fb.get('vtables'):
            _m0 = re.compile(r'^(\s+)([A-Za-z_][\w:<>,\*&\s]*?[\w\]\*&])\s*(;\s*// \+0x0\s*)$')
            _rewritten = []
            _static_rewritten = False
            for _l in lines:
                _m = _m0.match(_l)
                if _m and not _l.lstrip().startswith('static '):
                    _l = '%sstatic %s; // +0x0 (vfptr slot; 布局由编译器隐式 vfptr 提供)' % (
                        _m.group(1), _m.group(2))
                    _mt, _mn = str(_m.group(2)).rsplit(None, 1)
                    _vfptr_static_record(cls_name, _mt, _mn)
                    _static_rewritten = True
                # [R71 P0-1 修法 2026-10-22] 删冗余 gap（隐式 vptr 已覆盖 +0..+3）
                # 机理（verifier R69 wine cl 隔离 5 结构）：
                #   static 占位=0 · 隐式 vptr=+4 · gap_001[3]=+3 ⇒ 编译前区 7 vs 声明 4
                # 修法：只要类有 static vptr 行，就删 +0x1..+0x3 的 gap
                if any('vfptr slot' in _x for _x in _rewritten):
                    _gap_re = re.compile(r'^\s+char _gap_00[123]\[\d+\];\s*// \+0x[123]\s*$')
                    if _gap_re.match(_l):
                        continue  # 删冗余 gap
                _rewritten.append(_l)
            lines = _rewritten

    # [G1b non-slot 过滤 2026-11-15] 移除非槽方法声明行(G1b non-slot标记)
    lines = [l for l in lines if '[G1b non-slot]' not in l]
    # [真重复断言 2026-11-17 用户裁定] 声明去重机制整体退役——真重复=annotation
    # 数据双归属或发射生产者不相交性被破坏, 必须 fail-loud 显形逐例溯源,
    # 静默折叠=掩盖数据病(v2裸名键曾吃掉890条Cls(int v)构造+17条默认构造,
    # 账本g1b_dropped_lines_20261117.jsonl 3828行实证)。
    # 键=(名, 归一参数)——形参名剥离(签名同一性不参看形参名, C2535判据同型),
    # 返回类型不入键(C++返回类型不参与重载, int f()/bool f()=非法重声明)。
    # virtual不入键(virtual ~Cls(); 与 ~Cls(); 同一函数)。
    def _norm_decl_key(_ln):
        _code = _ln.split('//')[0].strip()
        _m = re.match(
            r'^\s*(?:(?:virtual|static|inline|explicit)\s+)*'
            r'(?:[\w:<>&\*\s]+?\s+)?'
            r'(~?[A-Za-z_]\w*|operator\s+(?:[^\s(]+\(\)|[^\s(]+))\s*'
            r'\(([^)]*)\)\s*(const)?\s*(?:noexcept)?\s*(?:=\s*\w+)?\s*(?:;|\{)?\s*$',
            _code)
        if not _m:
            return None
        _name = re.sub(r'\s+', '', _m.group(1))
        _TYPE_KW = {'int', 'char', 'short', 'long', 'float', 'double', 'bool',
                    'void', 'unsigned', 'signed', 'const', 'BYTE', 'WORD', 'DWORD',
                    'UINT', 'BOOL', 'HANDLE', 'HWND', 'LPARAM', 'WPARAM', 'LRESULT',
                    'LPSTR', 'LPCSTR', 'SIZE_T', 'size_t', '_BYTE', '_WORD',
                    '_DWORD', '_QWORD'}
        _pn = []
        _params_raw = _m.group(2) or ''
        for _p in (_params_raw.split(',') if _params_raw.strip() else []):
            _toks = _p.split()
            if len(_toks) >= 2 and not _toks[-1].rstrip('*&') in _TYPE_KW:
                _toks = _toks[:-1]   # 尾token非类型关键字=形参名, 剥
            _pn.append(''.join(_toks))
        return (_name, ','.join(_pn))
    _decl_keys = {}
    for _l in lines:
        _k = _norm_decl_key(_l)
        if _k is None:
            continue
        if _k in _decl_keys:
            # [#585] 槽位块已按映射名声明（注释含 // slot），方法循环的同签声明去重
            if '// slot' in _decl_keys[_k]:
                continue
            _dup_reports.append(
                'generate_header(%s): (归一键=%r) 已发[%s] 再发[%s]'
                % (cls_name, _k, _decl_keys[_k], _l.strip()))
            continue   # [collect模式 2026-11-17 用户裁定] 全程收集, main末尾统一assert
        _decl_keys[_k] = _l.strip()[:100]
    # [G1b non-slot declaration 2026-11-15 v2] 非槽自有方法头声明——插入类体闭合 }; 之前
    # 事故复盘(AStarPathFinder.h C2588/C2146): v1 三缺陷——
    #   ①追加在类闭合 } 之后(全局作用域→C2588)  ②已声明探测正则漏检 ~dtor/多token返回(NODE * X())/unsigned __int8
    #   ③内联重implement格式化→名字重复拼接(ret name name())
    # v2: 复用 tools/format_non_slot_decl(20用例钉死行为, dtor/ctor 由工具拒绝)。
    try:
        _g1b_path = _annview.struct_path(cls_name)
        _g1b_data = {}
        if os.path.exists(_g1b_path):
            _g1b_data = json.load(open(_g1b_path, encoding='utf-8'))
        _g1b_ms = _g1b_data.get('methods') or {}
        if _g1b_ms:
            # 类体闭合位置: 反向扫最后一个 '};' (类闭合后只追加 typedef/pack(pop), 无 '};')
            _close_idx = None
            for _i in range(len(lines) - 1, -1, -1):
                if lines[_i].strip() == '};':
                    _close_idx = _i
                    break
            if _close_idx is not None:
                # 已声明探测: 类体内任意 '标识符(' 形态(兼容 ~dtor/NODE * X()/unsigned __int8 X())
                _already = set()
                for _l2 in lines[:_close_idx]:
                    _already.update(re.findall(r'([~A-Za-z_]\w*)\s*\(', _l2.split('//')[0]))
                    # [括号包裹防宏形 2026-11-18] _safe_method_name输出'(Name)'
                    # (CreateDialog撞Windows宏族)——findall常规模式漏检→G1b重复
                    # 声明(C2556/C2371双声明, UIRoleSelectDialog实证)
                    _already.update(re.findall(r'\(([A-Za-z_]\w*)\)\s*\(', _l2.split('//')[0]))
                _slot_addrs = _global_vtable_slot_addrs()
                _g1b_new = []
                for _ga, _gm in sorted(_g1b_ms.items()):
                    _gn = str(_gm.get('name') or '')
                    _gs = sm_text(_gm)  # [导出层sig退役迁移 2026-11-18]
                    try:
                        _is_decl_only = ('0x%08x' % int(_ga, 16)) in store.plan.declaration_only_addrs()
                    except Exception:
                        _is_decl_only = False
                    _g1b_cls = _g1b_data.get('name') or cls_name
                    import json as _j_g1b
                    # 遗留（#210 裁定接受）：声明分支直读 imported_dll，非排除判定；排除判定已走 store.plan
                    _is_dll = _j_g1b.loads(open(_g1b_path, encoding='utf-8').read()).get('imported_dll')
                    if not _gn or not _gs:
                        continue
                    if _is_decl_only and not _is_dll:
                        continue  # 借用体垃圾: 不发声明(头由emit常规产出)
                    # declaration_only+imported_dll=导入引擎类: 声明合法(链接期DLL符号)
                    try:
                        if int(_ga, 16) in _slot_addrs:
                            continue  # 槽函数: 归属类槽路径已声明, 派生类继承勿重声明(C2555根因)
                    except Exception:
                        pass
                    if 'operator' in _gn:
                        continue  # operator 走专用 inline 发射路径(3200-3227), 声明会C2535
                    if '`' in _gn:
                        continue  # 编译器生成名(`scalar deleting destructor'/vcall/adjustor)——
                                  # 槽0 dtor 专用路径发射, 源码层声明非法(C2018 backtick)
                    if _gn in _already:
                        continue  # 已在头中(槽位/方法循环/dtor路径)
                    _decl = _format_non_slot_decl(_gn, _gs, cls_name)
                    if not _decl:
                        continue
                    _g1b_new.append('    {}; // [G1b] 0x{}'.format(_decl, _ga[-8:]))
                if _g1b_new:
                    # [宏冲突卫兵 2026-11-15] G1b 名与 Windows API 宏同名(CreateDialog等)
                    # → 主循环卫兵只对 methods 列表发射, G1b 补的声明同样需要
                    _g1b_macros = [n for n in _MACRO_CONFLICT_NAMES
                                   if any(n in l for l in _g1b_new)]
                    # [undef定位修 2026-11-18] 原insert(1)把undef放在头首——
                    #   windows.h在其后的include链中重新定义宏→类体声明再被撕
                    #   (UIRoleSelectDialog.h C2556×3实证: CreateDialog宏复活)。
                    #   修正: undef插到最后一个#include之后(windows.h已展开,
                    #   宏已定义, undef才真正生效); 保留多重def检查防顺序变化。
                    _last_inc = max((i for i, x in enumerate(lines[:_close_idx])
                                     if x.startswith('#include ')), default=0)
                    for _ul in reversed(_g1b_macros):
                        lines.insert(_last_inc + 1, '')
                        lines.insert(_last_inc + 1, '#ifdef %s\n#undef %s\n#endif' % (_ul, _ul))
                    lines[_close_idx:_close_idx] = _g1b_new + ['']
    except Exception:
        import traceback; traceback.print_exc()  # G1b 失败不阻塞头生成

    # [守卫序修复 2026-11-18] insert(0)家族把inc/fwd挤到#pragma once之前
    #   (守卫失效形态: 多头include时fwd区重复展开→C2501雪崩, MainEquipUI.h等
    #   实证)。重排: pragma once与include区之后、类体之前的所有行保持相对序
    #   移入守卫内。
    try:
        _pi = lines.index('#pragma once')
        _head = lines[:_pi]
        _rest = lines[_pi:]
        _moved = [x for x in _head if x.strip() and not x.startswith('//')]
        # 头注释留在pragma前(无副作用), 结构行(inc/fwd)移入守卫内紧随pragma
        _keep_head = [x for x in _head if x not in _moved]
        lines = _keep_head + _rest[:1] + _moved + _rest[1:]
    except ValueError:
        pass
    return '\n'.join(_amend_varargs_in_lines(lines))


def main():
    _VFPTR_STATIC_DEFS.clear()
    # Load export data (ida_structs.json) — the ONLY legitimate source for struct info
    _is_data = _get_ida_structs()
    # [P2a 留痕段守卫] _shadowed(list)/_enum_divergence(dict) 等非条目段跳过
    _is_entries = {k: v for k, v in _is_data.items()
                   if not k.startswith('_') and isinstance(v, dict)}
    vtable_classes = set(name for name, sinfo in _is_entries.items()
                         if sinfo.get('vtables'))
    ann_structs = set(name for name, sinfo in _is_entries.items()
                      if sinfo.get('data_members') or sinfo.get('size', 0))

    # Collect methods from decomp JSONs (function bodies with class attribution)
    methods_by_class = collect_methods()
    # [P3b POD 预扫描退役 2026-11-24] _pod_scalar_names 机制整体废除——
    #   decomp methods 真类不再需要从启发式名单剔除(无名单可剔)。

    # Load struct definitions from export output (ida_structs.json).
    # This is the legitimate data source for codegen — it's the export stage's output,
    # containing IDB type information after annotations have been applied.
    ida_classes = {}
    ida_enums = {}
    _skipped_enum_shells = []
    if IDA_STRUCTS_FILE.exists():
        ida_data = json.load(open(IDA_STRUCTS_FILE, encoding='utf-8'))

    # Extract enums from special _enums section
    if '_enums' in ida_data:
        ida_enums = ida_data.get('_enums', {})

        if isinstance(ida_data, dict):
            for sname, s in ida_data.items():
                if not isinstance(s, dict):
                    continue
                size = s.get('size', 0)
                if not sname:
                    continue
                # [S6 判据切换 2026-11-24·用户批准③] '_' 一刀切+白名单退役——
                #   should_skip_class 数据驱动(系统库∧伪影), 注解真类自动放行。
                if _is_nested_enum_shell(sname):
                    _skipped_enum_shells.append(sname)
                    continue
                if should_skip_class(sname):
                    continue
                if size <= 0 or size == 0xFFFFFFFFFFFFFFFF:
                    continue
                if should_skip_class(sname):
                    continue
                if '$' in sname or ':' in sname or '?' in sname or '<' in sname:
                    continue
                if not sname[0].isalpha() and sname[0] != '_':
                    continue
                ida_classes[sname] = s

    if _skipped_enum_shells:
        print('[ENUM-SHELL] skipped %d nested-enum shell classes: %s'
              % (len(_skipped_enum_shells), ', '.join(sorted(_skipped_enum_shells)[:8])))
    # Generate headers
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Build scope tree from ida_structs.json for type-to-header mapping.
    scope_tree = ScopeTree()
    try:
        from data import store as _store_scope
    except ImportError:
        from pipeline.gen.data import store as _store_scope
    _roots, _root_prefixes = _store_scope.plan.system_class_roots()
    scope_tree.build(_is_data if isinstance(_is_data, dict) else {},
                     _roots, _root_prefixes, ida_enums=ida_enums)

    # [P3a TypeRegistry 2026-11-24·用户批准重设计] 单一类型注册表——注解枚举
    #   唯一真相 + gbengine 域 + 别名表。IDB _enums 对账只报不改(面2):
    #   无主枚举 adjudication-required 呈报(渲染不生成), 大小写同盘名构建期呈报。
    _registry = TypeRegistry.build(
        PROJECT_ROOT, ida_enums=ida_enums,
        class_roots=[n.full_name for n in scope_tree.roots])
    _set_type_registry(_registry)  # main 构建版(含 class_roots)回填单例
    for _nm in sorted(_registry.adjudication_required):
        print('[adjudication-required] IDB 枚举无主(注解/gbengine 均无): %s '
              '——不渲染, 待定谳(enums.json 或 domain_exclude)' % _nm)
    for _low, _ns in sorted(_registry.case_collisions.items()):
        print('[case-collision] 大小写同盘名(注册表构建期呈报): %s' % ', '.join(_ns))

    # Build all_classes from export + decomp + annotation (for complete coverage)
    all_classes = set(ida_classes.keys()) | set(methods_by_class.keys()) | vtable_classes | ann_structs
    # Filter: only non-skipped roots (skip :: names they belong in parent scope tree)
    all_classes = {c for c in all_classes
                   if '::' not in c          # nested types handled by scope tree
                   or scope_tree.find(c) is None}  # safety: not in tree? let it pass
    # [R462] 嵌套枚举壳类（<Cls>_<Enum>）不单独发头：枚举已随 owner 类一体发射
    all_classes = {c for c in all_classes if not _is_nested_enum_shell(c)}

    # Counters
    generated = 0

    def colliding_enums_for(cls_name, enum_names, enum_by_lower, embedded_enums):
        """Check for enum name collisions with this class."""
        result = []
        for ename, edata in enum_by_lower.get(cls_name.lower(), []):
            if ename in embedded_enums:
                continue
            if ename == cls_name:
                if cls_name in methods_by_class:
                    result.append((ename, edata))
            else:
                result.append((ename, edata))
                embedded_enums.add(ename)
        return result

    # Load template reverse map: concrete class -> template expression
    # Classes in this map are template instantiations whose headers should NOT
    # be generated (they use the template definition instead).
    _template_concrete = set()
    # 2026-09-20 审计 P1-5（第七批）：收敛到单一读点 annotation_view。
    # 语义保持：同样先 `exists` 守卫、同样**不捕获异常**（损坏时抛出）。
    if os.path.exists(_annview.template_bases_path()):
        _tpl_data = _annview.template_bases()
        for _k, _v in _tpl_data.items():
            if not _k.startswith('_'):
                _template_concrete.add(_k)

    # Build template_classes from ida_structs (export output, has template instantiations)
    template_classes = {}
    for sname, s in ida_classes.items():
        if '<' in sname:
            base_name = sname.split('<')[0]
            if base_name and '::' not in base_name and s.get('size', 0) > 1:
                template_classes[base_name] = s

    # Build template param count for base template names
    _tpl_param_count = {}
    for _k, _v in _tpl_data.items():
        if _k.startswith('_') or not isinstance(_v, dict):
            continue
        _t = _v.get('template', '')
        if '<' in _t:
            _base = _t.split('<')[0]
            _inner = _t[_t.find('<')+1:_t.rfind('>')]
            _depth = 0
            _count = 1
            for _c in _inner:
                if _c == '<': _depth += 1
                elif _c == '>': _depth -= 1
                elif _c == ',' and _depth == 0: _count += 1
            _tpl_param_count[_base] = _count

    # Pre-compute set of all class names that will have headers generated
    classes_with_headers = set()
    for cls_name in all_classes:
        if should_skip_class(cls_name):
            continue
        if '<' in cls_name or '::' in cls_name:
            continue
        ann_for_cls = _is_data.get(cls_name, {})
        methods_list = methods_by_class.get(cls_name, [])
        has_members = bool(ann_for_cls.get('data_members')) and bool(ann_for_cls.get('size'))
        has_methods = len(methods_list) >= 1
        ann_s = _is_data.get(cls_name, {})
        has_ann = bool(ann_s.get('data_members'))
        has_ann_sz = bool(ann_s.get('size'))
        if has_members or has_methods or has_ann or has_ann_sz:
            classes_with_headers.add(cls_name)
    # Also include template stubs and enums
    for base_name in template_classes:
        if not should_skip_class(base_name):
            classes_with_headers.add(base_name)
    # [P3a 枚举源切换 2026-11-24] 枚举面 = registry(注解唯一真相)。
    #   IDB _enums 不再是枚举发射源(对账面已呈报无主名); GAME_ENUMS_UNDERSCORE
    #   等首字符猜测机件随源切换一并废除(registry 命中即发射)。
    enum_names = set()
    enum_by_name = {}  # name -> {values: {name: val}}
    for _ename, _e in _registry.enums.items():
        if _e['form'] != 'flat' or not _e['values']:
            continue
        if should_skip_class(_ename):
            continue
        classes_with_headers.add(_ename)
        enum_names.add(_ename)
        enum_by_name[_ename] = {'name': _ename, 'values': _e['values']}

    # Build case-insensitive enum lookup for collision detection
    enum_by_lower = {}
    for ename, edata in enum_by_name.items():
        enum_by_lower.setdefault(ename.lower(), []).append((ename, edata))

    embedded_enums = set()  # enum names already embedded in a class header

    # [R-6 产物集先知 2026-11-24·用户批准重设计] 一次 codegen 运行的全部头产物
    #   写点即登记; 清理=现存−expected−基建名单; manifest 落盘
    #   (运行间无顺序依赖, 清理不用启发式)。
    expected_outputs = set()

    _shim_names = set()
    for cls_name in sorted(all_classes):
        if should_skip_class(cls_name):
            continue
        # [#477] SDK 手写头已定义同名 union（CPKTableU 实证）⇒ 不再发孤立伪类单元；
        # 注解 inline union 的变体由 global_overlap.union_member_path 折算。
        if _sdk_defines_union(cls_name):
            continue
        # :: names are nested types — emitted inside parent via scope tree
        if '::' in cls_name:
            continue
        # [#555] `_inline_*`/`::$hash` 合成类型由 _ns_udts.h 提升发射（union/struct 成员形），
        # 不能再发独立 `class _inline_X {…}` 头：与 union 定义同名 ⇒ C2011/C2027
        # （_inline_PalScript_m_RoleSlotArray 实证）。判据只看合成名形态，无类名特例。
        if is_synthetic_inline_type(cls_name):
            continue
        # [2026-12-02 嵌套枚举不独立成类单元] 类属枚举只在 owner 类内发射；
        #   IDB 导出把它当顶层 UDT 时，不再生成 class + char _tail_000[1] 伪类
        #   （UIPUSHBUTTON_STATE.h 实证；C2065 的真正修法在 stage4 值限定）。
        _ne = get_type_registry().enum_entry(cls_name)
        if (_ne is not None and _ne.get('form') == 'nested'
                and _ne.get('owner_cls') and _ne['owner_cls'] != cls_name):
            continue
        # Generate template specialization headers for concrete template instantiations
        if cls_name in _template_concrete:
            _tpl_expr = _tpl_data.get(cls_name, {}).get('template', '')
            if _tpl_expr:
                methods = methods_by_class.get(cls_name, [])
                ann_struct = _is_data.get(cls_name, {})
                has_members = bool(ann_struct.get('data_members'))
                has_vtable = bool(ann_struct.get('vtables'))
                has_size = bool(ann_struct.get('size'))
                if has_members or has_vtable or has_size:
                    content = generate_header(cls_name, ann_struct, methods,
                        classes_with_headers, enum_names, template_expr=_tpl_expr,
                        colliding_enums=colliding_enums_for(cls_name, enum_names, enum_by_lower, embedded_enums))
                    _tpl_subdir = get_class_dir(cls_name)
                    _tpl_subdir_path = OUTPUT_DIR / _tpl_subdir
                    _tpl_subdir_path.mkdir(parents=True, exist_ok=True)
                    # [用户裁定 2026-11-24] 定义头文件名=实例类名(规则与非模板
                    #   文件一致: get_class_dir/<类名>.h)——扁平化长名退役
                    output_path = _tpl_subdir_path / ("%s.h" % _sanitize_filename(cls_name))
                    with open(output_path, 'w', encoding='utf-8') as f:
                        # [#364 单一映射点] 头文件全文统一拼写（__int8/16/32→标准 C）
                        try:
                            from type_names import normalize_ida_int_types as _n_tn
                        except ImportError:
                            from pipeline.gen.type_names import normalize_ida_int_types as _n_tn
                        f.write(_n_tn(content))
                    expected_outputs.add(str(output_path))
                    generated += 1
                    # [模板形直呼 2026-11-24·用户裁定] 短别名 typedef 垫片头退役——
                    #   语料按模板形直呼(emit_cpp 调用形替换+头基类替换), 消费方
                    #   include 定义头(特化头)。fallback 文件不再产出。
                    continue
            continue
        ann_struct = _is_data.get(cls_name, {})
        methods = methods_by_class.get(cls_name, [])

        # Collect nested type methods via scope tree (recursive depth walk)
        _nested_type_methods = {}
        _root = scope_tree.find(cls_name)
        if _root:
            def _collect_deep(node):
                for _child in node.children:
                    _nt_full = _child.full_name
                    _nt_m = methods_by_class.get(_nt_full, [])
                    if _nt_m:
                        _nested_type_methods[_child.short_name] = _nt_m
                    _collect_deep(_child)  # recurse deeper
            _collect_deep(_root)

        # Skip if no useful content (but keep if has vtable or annotation members)
        has_members = bool(ann_struct.get('data_members')) and bool(ann_struct.get('size'))
        has_methods = len(methods) >= 1
        has_vtable = bool(ann_struct.get('vtables'))
        has_ann_members = bool(ann_struct.get('data_members'))
        has_ann_size = bool(ann_struct.get('size'))
        if not has_members and not has_methods and not has_vtable and not has_ann_members and not has_ann_size:
            continue

        # Embed enums that would collide with this class header on disk:
        # - case-insensitive match (UIEMOTE vs UIEmote) — Windows FS collision
        # - exact same name but class has real content (ECBRoleSpecState)
        colliding_enums = []
        for ename, edata in enum_by_lower.get(cls_name.lower(), []):
            if ename == cls_name:
                # Same name: only embed if class has methods (otherwise let enum win)
                if has_methods:
                    colliding_enums.append((ename, edata))
                    embedded_enums.add(ename)
            else:
                # Case-insensitive collision: always embed
                colliding_enums.append((ename, edata))
                embedded_enums.add(ename)

        content = generate_header(cls_name, _is_data.get(cls_name, {}), methods, classes_with_headers, enum_names,
                                  colliding_enums=colliding_enums,
                                  nested_types=[c.short_name for c in _root.children] if _root else [],
                                  nested_methods=_nested_type_methods,
                                  scope_node=_root,
                                  template_param_count=_tpl_param_count.get(cls_name, 0))
        _subdir = get_class_dir(cls_name)
        _subdir_path = OUTPUT_DIR / _subdir
        _subdir_path.mkdir(parents=True, exist_ok=True)
        output_path = _subdir_path / ("%s.h" % _sanitize_filename(cls_name))
        with open(output_path, 'w', encoding='utf-8') as f:
            # [#364 单一映射点] 头文件全文统一拼写（__int8/16/32→标准 C）
            try:
                from type_names import normalize_ida_int_types as _n_tn2
            except ImportError:
                from pipeline.gen.type_names import normalize_ida_int_types as _n_tn2
            f.write(_n_tn2(content))
        expected_outputs.add(str(output_path))
        # [C2143 根治·T56 #13 修 2026-10-19] **include 垫片**（非全副本！）
        # 全副本镜像=C2011 新源（双定义 ×213 TU ×20 类 ✗✗ 我的 C2143 修引入）——
        # 垫片形：include/pal3/gen/X.h = `#include` 指向 pal3/src/ 权威件（单定义 ✓）。
        _mirror_dir = PROJECT_ROOT / 'include' / 'pal3' / 'gen'
        try:
            _mirror_dir.mkdir(parents=True, exist_ok=True)
            _mirror_path = _mirror_dir / ("%s.h" % _sanitize_filename(cls_name))
            _rel = os.path.relpath(output_path, _mirror_dir).replace(os.sep, '/')
            with open(_mirror_path, 'w', encoding='utf-8') as f:
                f.write('#pragma once\n')
                f.write('// C2143 shim: canonical = pal3/src (single-definition guard)\n')
                f.write('#include "%s"\n' % _rel)
            _shim_names.add(_mirror_path.name)
        except Exception:
            pass  # 垫片失败不阻主产物（pal3/src/ 权威 ✓）
        generated += 1

    # [#603] 裁剪悬空垫片：只保留本轮写出的 shim（旧类头已不在，垫片即悬空）。
    _mirror_pruned = 0
    try:
        for _mp in (_mirror_dir).glob('*.h'):
            if _mp.name in _shim_names:
                continue
            try:
                _txt = _mp.read_text(encoding='utf-8', errors='ignore')
            except Exception:
                _txt = ''
            # 旧全副本/悬空垫片一并裁剪：镜像目录唯一合法产物=本轮 shim。
            try:
                _mp.unlink(); _mirror_pruned += 1
            except Exception:
                pass
        if _mirror_pruned:
            print('  [603] pruned dangling shims: %d (kept %d)' % (_mirror_pruned, len(_shim_names)))
    except Exception:
        pass

    # Generate enum headers — [P3a] registry(注解唯一真相)供源, 保号值直写。
    #   (旧源 ida_structs.json._enums + GAME_ENUMS_UNDERSCORE 白名单退役;
    #    IDB 独有游戏枚举已 E-1 定谳入 enums.json——_BGM/_BIGMAP_ELEMENT/_FLIP)
    enum_count = 0
    for name in sorted(_registry.flat_enum_names()):
        _eflat = _registry.enums[name]
        values = _eflat['values']
        if not values:
            continue
        if should_skip_class(name):
            continue

        lines = ['#pragma once', '// Auto-generated: %s enum (annotation enums.json)' % name, '',
                 '#include "pal3/ida_types.h"', '']
        lines.append('enum %s {' % name)
        sorted_vals = sorted(values.items(), key=lambda x: x[1])
        for vname, vval in sorted_vals:
            lines.append('    %s = %s,' % (vname, vval))
        lines.append('};')
        lines.append('')

        _edir = get_class_dir(name)
        _edir_path = OUTPUT_DIR / _edir if _edir else OUTPUT_DIR
        _edir_path.mkdir(parents=True, exist_ok=True)
        out_path = _edir_path / ('%s.h' % name)
        # Skip if already embedded in a class header during class generation
        if name in embedded_enums:
            enum_count += 1
            continue
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        expected_outputs.add(str(out_path))
        enum_count += 1

    # Generate template class stubs (simplified, non-template version)
    tmpl_count = 0
    for base_name, tc in sorted(template_classes.items()):
        if should_skip_class(base_name):
            continue
        # Skip if already generated as a normal class
        out_path = OUTPUT_DIR / ('%s.h' % base_name)
        if out_path.exists():
            continue

        members = tc.get('data_members', [])
        size = tc.get('size', 0)
        if not members or size <= 1:
            continue

        lines = ['#pragma once']
        lines.append('// Auto-generated: %s (template class, simplified)' % base_name)
        lines.append('#include "pal3/ida_types.h"')
        lines.append('// Original: %s' % tc.get('name', base_name))
        lines.append('// Size: 0x%X (%d bytes) from IDB' % (size, size))
        lines.append('')
        lines.append('class %s {' % base_name)
        lines.append('public:')
        for m in members:
            mname = (m.get('name') or ('' if _keep_anonymous(m)
                                       else '_unk_%04X' % m.get('offset', 0)))   # 匿名 union/struct 保持匿名
            mtype = m.get('type', 'int')
            moffset = m.get('offset', 0)
            # Simplify template types in members
            if '<' in mtype:
                mtype = 'void *'
            lines.append('    %s %s; // +0x%X' % (mtype, mname, moffset))
        lines.append('    // total size: 0x%X (%d)' % (size, size))
        lines.append('};')
        lines.append('')

        with open(out_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        expected_outputs.add(str(out_path))
        tmpl_count += 1

    # Clean stale headers — [R-6 差集清理 2026-11-24·用户批准重设计]
    #   正判据 = 本次未产出的 .h 一律清掉(2026-10-20 级联教训);
    #   模板实例化头已入 expected(写点即登记, 保守回退条件消失);
    #   基建名单(手写/非产出)显式排除; 差集逐条日志 + manifest 落盘。
    _INFRA_HEADERS = {'globals.h', 'globals.cpp', 'free_functions.h',
                      'free_functions.cpp', 'scalar_typedefs.h', '_ns_udts.h'}
    stale_removed = 0
    _stale_names = []
    for hf in OUTPUT_DIR.rglob("*.h"):
        if str(hf) in expected_outputs or hf.name in _INFRA_HEADERS:
            continue
        hf.unlink()
        stale_removed += 1
        _stale_names.append(str(hf.relative_to(OUTPUT_DIR)))
    if _stale_names:
        print('  [cleanup] %d 个陈旧头移除(差集): %s%s'
              % (stale_removed, ', '.join(_stale_names[:10]),
                 ' ...' if len(_stale_names) > 10 else ''))
    with open(OUTPUT_DIR / '_manifest.json', 'w', encoding='utf-8') as _mf:
        json.dump({'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                   'expected_outputs': sorted(expected_outputs),
                   'stale_removed': _stale_names}, _mf, ensure_ascii=False, indent=1)

    # [C2011 修 2026-10-19·P0-A] 共享 ns-decl 头写出（声明层唯一化收口）
    try:
        if _NS_DECL_REGISTRY:
            # [C2501/C2143 修 2026-10-19] 前向声明补齐
            # 病灶：ns-UDT 块内指针引用外部类（RoleSystem/CEffMgr…）而本头无前向声明
            #   ⇒ 全局作用域解析失败 ⇒ C2501 missing type specifiers ×214 +
            #      C2143 missing ';' before '*' ×214（全 214 TU 同点 L100）。
            # 修法：序列化块文本 → 扫描 `Type *` 引用 → 排除本文件已定义型/builtin
            #   ⇒ 头首写 `class X;`（声明层补全，不改任何布局/语义 · 等价变换 ✓）
            _written = set()
            _ordered_blocks = []
            for _k in sorted(_NS_DECL_REGISTRY):
                _block = tuple(_NS_DECL_REGISTRY[_k])
                if _block in _written:
                    continue
                _written.add(_block)
                _ordered_blocks.append(_NS_DECL_REGISTRY[_k])
            _all_lines = [x for _b in _ordered_blocks for x in _b]

            import re as _re_fwd
            _defined_here = set(_re_fwd.findall(
                r'^\s*(?:struct|union)\s+(\w+)\s*\{', '\n'.join(_all_lines), _re_fwd.M))
            _ptr_types = set(_re_fwd.findall(r'\b(\w+)\s*\*', '\n'.join(_all_lines)))
            _builtin = {
                'void', 'char', 'int', 'float', 'double', 'short', 'long',
                'unsigned', 'signed', 'bool', '_BYTE', '_WORD', '_DWORD',
                '_QWORD', '__int8', '__int16', '__int32', '__int64', 'wchar_t',
            }
            _fwd_needed = sorted(
                t for t in ((_ptr_types - _defined_here) - _builtin)
                if not should_skip_class(t)   # SDK 型来自 ida_types.h，勿再声明
                and t not in _scalar_alias_names())  # [P3b] 别名表型(scalar_typedefs.h 已供名)
            _fwd_lines = ['class %s;' % _t for _t in _fwd_needed]

            # [C2146 修 2026-10-19] 按值引用类型须**完整定义**（前向声明不够）
            # 病灶：块内 `tagTeamSlotsBOverlay combat;`（按值 union 员）而本头无其定义
            #   ⇒ C2146 missing ';' before identifier 'combat' ×218 + 后续 C2501 级联。
            # 修法：扫描 `Type name;`（无 `*`）→ 排除本文件已定义型/builtin
            #   ⇒ 头首 `#include "<sub>/<Type>.h"`（含 #pragma once 防重 ✓）。
            # [C1083 修 2026-10-23·Task4 实测] 前向声明行 `class X;` 被本扫描误读为
            #   **型名 class** ⇒ 生成 `#include "Misc/class.h"` ⇒ C1083 ×214（全 TU）。
            #   修：剔除声明关键字（class/struct/union/enum）。
            _byval_types = _byval_decl_types(_all_lines, _builtin) - {
                'class', 'struct', 'union', 'enum'}
            # SDK/系统型（tagRECT 等）定义在 ida_types.h 链上 ⇒ 无需生成头 include
            _byval_needed = sorted(
                t for t in (((_byval_types - _defined_here) - _builtin) - set(_fwd_needed))
                if not should_skip_class(t))
            _byval_inc = []
            for _t in _byval_needed:
                # [R88 修 2026-10-23·修②②] member 型去 struct/class 前缀
                # 对抗复核 54c89355：struct gbNodeMsgObj::$X 等异形产生假 include
                _t_clean = _t
                for _p in ('struct ', 'class ', 'union ', 'enum '):
                    if _t_clean.startswith(_p):
                        _t_clean = _t_clean[len(_p):]
                        break
                _sub = get_class_dir(_t_clean)
                if _sub:
                    _byval_inc.append('#include "%s/%s.h"' % (_sub, _t_clean))
                else:
                    _byval_inc.append('#include "%s.h"' % _t_clean)

            # [C2079 修 2026-10-23·Task4 实测] include↔hoist 循环序。
            # 病灶：byval include（Misc/RoleAttRemarkSkills.h）置头，而被 include 的类头
            #   自身引用**后置** hoist 块型（RoleAttRemarkSkills.skillCount →
            #   `_inline_RoleAttRemarkSkills_skillCount`）⇒ include 先于块体 ⇒
            #   C2079 'skillCount' uses undefined struct ×214（全 TU）。
            # 修法：分层发射——自含块（byval 依赖 ∉ include 集）→ byval includes → 依赖块。
            #   约束：include 目标只可依赖自含块（现语料唯一环 RoleAttRemarkSkills ✓ 实测
            #   清零）；更深环（include 目标依赖非自含块）不在本层覆盖，由 probe C2079 门禁暴露。
            def _block_byval_deps(_blk):
                return {
                    _m.group(1)
                    for _bl in _blk
                    for _m in [_BYVAL_DECL_RE.match(_bl)]
                    if _m and _m.group(1) in set(_byval_needed)}
            _leaf_blocks = [b for b in _ordered_blocks
                            if not _block_depends_byval(b, set(_byval_needed))]
            _dep_blocks = [b for b in _ordered_blocks
                           if _block_depends_byval(b, set(_byval_needed))]
            # [守卫替代 pragma once 20261123] 双址镜像(include/pal3/gen + pal3/src)
            #   同内容不同路径——#pragma once 按路径去重, 跨路径双 include 不防
            #   (RoleAttRemarkSkills.h 内嵌 "pal3/gen/_ns_udts.h" 又被
            #   pal3/src/_ns_udts.h 收入 ⇒ s1 TU 内全类型 C2011, RoleSystem
            #   union m_animStateU 落地日显形)。宏守卫跨路径幂等。
            _head = ['#ifndef PAL3_NS_UDTS_H_',
                     '#define PAL3_NS_UDTS_H_',
                     '#include "pal3/ida_types.h"',
                     '// Auto-generated: shared ns-scope UDT declarations (C2011 dedup)']
            if _fwd_lines:
                _head.append('// Forward declarations for types referenced by pointer below')
                _head.extend(_fwd_lines)
            _payload = _head + [x for _b in _leaf_blocks for x in _b]
            if _byval_inc:
                _payload.append('// Full definitions required by by-value members below')
                _payload.extend(_byval_inc)
            _payload += [x for _b in _dep_blocks for x in _b]
            _payload.append('#endif  // PAL3_NS_UDTS_H_')

            # 双址写出（主子 include/pal3/gen + 镜像 pal3/src，C2143 根治同法 ✓）
            for _target in (PROJECT_ROOT / 'include' / 'pal3' / 'gen' / '_ns_udts.h',
                            OUTPUT_DIR / '_ns_udts.h'):
                _target.parent.mkdir(parents=True, exist_ok=True)
                with open(_target, 'w', encoding='utf-8') as _f:
                    _f.write('\n'.join(_payload) + '\n')
            print("[C2011] ns-decls: %d unique blocks, %d byval-inc, %d fwd-decls -> _ns_udts.h"
                  % (len(_ordered_blocks), len(_byval_inc), len(_fwd_lines)))
    except Exception as _e:
        print("[C2011] ns-decl shared header write failed: %s" % _e)
    print("Generated %d header files in %s" % (generated, OUTPUT_DIR))

    # [真重复统一assert 2026-11-17 用户裁定] collect全程收集→此处集中裁决;
    #   APPLY_GATE_OFF=既有环境开关复用(房规)——关闭=打印清单不阻断(调试域)
    if _dup_reports:
        _full = ('真重复声明 %d 条(逐例溯源修生产者, 禁止静默折叠):\n  '
                 + '\n  '.join(_dup_reports[:40])
                 + ('\n  ...(共%d条)' % len(_dup_reports) if len(_dup_reports) > 40 else ''))
        if os.environ.get('APPLY_GATE_OFF'):
            print('[DUP-COLLECT][GATE-OFF] %s' % _full)
        else:
            raise RuntimeError(_full)
    print("  With annotation layout: %d" % len(all_classes))
    print("  With methods: %d" % sum(1 for c in all_classes if c in methods_by_class and methods_by_class[c]))
    print("  Enums: %d" % enum_count)
    print("  Template stubs: %d" % tmpl_count)
    if stale_removed:
        print("  Cleaned %d stale headers" % stale_removed)

    # [S1 裁决队列落盘 2026-11-24·用户批准②] fail-loud: stderr 硬报警 + 台账落盘
    #   恒写(空=清空陈旧残留, 文件恒反映当前运行状态)
    if _ADJUDICATION_QUEUE:
        import sys as _sys
        _sys.stderr.write('[adjudication-queue] %d 个未知名走裁决队列(静默 class 前置已废除): %s\n'
                          % (len(_ADJUDICATION_QUEUE),
                             ', '.join(sorted(_ADJUDICATION_QUEUE)[:12])))
    with open(PROJECT_ROOT / 'data' / 'status' / 'adjudication_queue.json', 'w',
              encoding='utf-8') as _qf:
        json.dump({'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                   'queue': _ADJUDICATION_QUEUE}, _qf, ensure_ascii=False, indent=1)

    # --- Generate globals.h from annotations ---
    generate_globals()

    # 【2026-09-15 撤除】vtbl_defs.h 方案已废弃（方向错误：vtable 是编译器内部机制，
    # 不应在反编译产物里暴露）。不留生成调用，避免它重新生成残留文件。
    # 正确的方向见 data/status/_cleanup_a2_vtable_dispatch_feasibility.md：
    # 把 `vftable->Method(...)` 解析回源码级方法调用（复用 stage3 既有的
    # _decode_vtbl_call / _resolve_vtbl_method / _vtbl_stub_names）。

    # --- Generate globals.cpp from annotations ---
    generate_globals_cpp()


_DECOMP_SCAN_DIR = PROJECT_ROOT / 'asm' / 'pal3' / 'decomp'
_REFERENCED_CACHE = None
_IDA_NAME_ADDR_RE = re.compile(r'^(?:dword|byte|word|qword|off|unk|flt)_([0-9A-Fa-f]{6,8})$')


def _keep_anonymous(m):
    """匿名聚合体判定（2026-09-28 tagCmdData bDestRole 回归实证）：
    空名的 inline union/struct 成员是**故意匿名**（内层名提升到外层类作用域）——
    合成名字会切断提升。聚合体形态：type 是 dict，或 `_inline_*`/`::$` 递归引用名
    （导出把 dict 归一成字符串引用形，isinstance 判不出）。"""
    t = m.get('type')
    return isinstance(t, dict) or (isinstance(t, str) and
                                   (t.startswith('_inline_') or '::$' in t))


def _strip_off_const_env(globs):
    """[#677 2026-12-11] env 开关：PAL3_NO_OFF_CONST=1 时把 off_* 全局的
    "const " 前缀剥掉（回退本批 const 化），其它类型不动。"""
    if os.environ.get('PAL3_NO_OFF_CONST') != '1':
        return
    for _g in (globs or {}).values():
        if not isinstance(_g, dict):
            continue
        if not str(_g.get('name', '')).startswith('off_'):
            continue
        for _k in ('type', 'orig_type'):
            _t = _g.get(_k)
            if isinstance(_t, str) and _t.startswith('const '):
                _g[_k] = _t[len('const '):]


def _prefix_type(name):
    """Type for IDA-convention data names (used when resurrecting silenced
    globals the decompiler still references)."""
    if re.match(r'^a[A-Z]', name):
        return 'char[]'
    if name.startswith('dword_'):
        return 'int'
    if name.startswith('byte_'):
        return 'unsigned char'
    if name.startswith('word_'):
        return 'unsigned short'
    if name.startswith('qword_'):
        return '__int64'
    if name.startswith('off_'):
        return 'void *'
    if name.startswith('flt_'):
        return 'float'
    if name.startswith('unk_'):
        return 'int'
    return None


def _referenced_identifiers():
    """All identifiers appearing in decomp bodies (upstream truth of what the
    emitted sources will reference)."""
    global _REFERENCED_CACHE
    if _REFERENCED_CACHE is not None:
        return _REFERENCED_CACHE
    import glob as _glob
    tok = re.compile(r'\b[a-zA-Z_]\w*\b')
    names = set()
    for f in _glob.glob(str(_DECOMP_SCAN_DIR / '*.json')):
        try:
            d = json.loads(Path(f).read_text(encoding='utf-8', errors='replace'))
        except (json.JSONDecodeError, OSError):
            continue
        names.update(tok.findall(d.get('decompiled_c', '')))
    _REFERENCED_CACHE = names
    return names


def _interior_member_resolvable(addr, name=None):
    """stage4 会把该名字改写成容器成员路径吗？（= 外部可退役判据）

    v2 修正：不再自判 offset 命中（那比 stage4 的真实解析弱——byte 前缀 ×
    int 成员等前缀语义不匹配时 stage4 返回 None，退役过冲产生 C2065），
    直接调用 stage4 自己的解析器。解析成功 ⇒ 改写后裸名不再被引用 ⇒ 可退役。
    """
    # 与同文件 stage4 引用（:2419）同款导入路径——双路径 import 会创建
    # 第二个模块实例（store 空载）⇒ 解析恒 None ⇒ 退役全停摆
    from pipeline.gen.sig_resolve import try_struct_member_resolution  # [TOS C6]
    # name 提供 prefix 语义（byte_/dword_/…）；仅有地址时按 dword_ 保守尝试
    prefix_name = name or ('dword_%X' % addr)
    return try_struct_member_resolution(prefix_name) is not None


_ANN_GLOBAL_TYPE_CACHE = None


def _ann_global_type_map(data):
    """[F-TAB 2026-10-15] globals.json → {addr: 复活型}（纯函数，R15 单测点）。

    规则（W3 类型源律的合成路径扩展）：`orig_type`（墓碑原类型）优先，
    其次非 skip 的 `type`；skip 无 orig_type ⇒ 不入表（回退名字启发）。
    """
    out = {}
    # [#677 2026-12-11] env 开关只影响全局 const 前缀（off_* 的 const 化回退），
    # 不影响其它类型：PAL3_NO_OFF_CONST=1 时把 off_* 条目的 "const T" 剥成 "T"。
    _no_off_const = os.environ.get('PAL3_NO_OFF_CONST') == '1'
    for _a, _e in (data or {}).items():
        if not isinstance(_e, dict):
            continue
        _t = _e.get('orig_type') or _e.get('type')
        if _no_off_const and _t and _t.startswith('const ') and str(_e.get('name', '')).startswith('off_'):
            _t = _t[len('const '):]
        if _t and _t not in ('skip', 'exclude'):
            try:
                out[int(_a, 16)] = _t
            except (ValueError, TypeError):
                pass
    return out


def _ann_global_type(addr):
    """globals.json 显式型（复活型解析源 · W3 类型源律扩展）。

    合成路径（_forced_global_entries）此前对 IDA 式名字一律 `_prefix_type`
    ⇒ `off_*`→**void\\* 标量**，吞掉注解里的数组形（实测 off_5AC098 标量
    `extern void *` 与就地 `extern void *off_5AC098[]` 相撞 C2372 + 下标
    C2036/C2664 共 3 错）。查不到 ⇒ None（调用方回退 _prefix_type）。
    """
    global _ANN_GLOBAL_TYPE_CACHE
    if _ANN_GLOBAL_TYPE_CACHE is None:
        try:
            _p = _annview.annotation_json_path('globals.json')
            _data = json.loads(open(_p, encoding='utf-8').read()) if os.path.exists(_p) else {}
        except Exception:
            _data = {}
        _ANN_GLOBAL_TYPE_CACHE = _ann_global_type_map(_data)
    return _ANN_GLOBAL_TYPE_CACHE.get(addr)


def _merge_forced_refs(cached, glb_names, refs, disabled=False):
    """[#551] 头决策缓存 ∪ 当前 decomp 引用（只增不减）。

    缓存 (_decomp_derived_header_facts.json) 是某次全量 export 的快照；之后
    重导出会改 decomp 名字（如 dword_DBA134 → g_textBoxManager），缓存不随之
    刷新 ⇒ 新名不进 forced ⇒ C2065。这里只把「当前 decomp 里出现且存在于
    _globs 的名字」并入，集合不会收缩；env 关时退回纯缓存。
    """
    out = set(cached)
    if not disabled:
        out |= (set(refs) & set(glb_names))
    return out


def _dump_synth_freeze(forced_names, extra_entries):
    """#663 A-1：把本次 forced 合成面冻结到 data/status/synth_globals_freeze.json。

    默认行为不变（只写旁路产物，不参与发射）。env PAL3_DISABLE_FREEZE_DUMP=1 关闭。
    """
    import json as _json
    import os as _os
    import re as _re
    import time as _time
    if _os.environ.get('PAL3_DISABLE_FREEZE_DUMP') == '1':
        return
    try:
        from pipeline.config import PROJECT_ROOT as _PR
        _out = _PR / 'data' / 'status' / 'synth_globals_freeze.json'
        _decomp = _PR / 'asm' / 'pal3' / 'decomp'
        _names = sorted(set(forced_names))
        _pat = {n: _re.compile(r'(?<![A-Za-z0-9_])' + _re.escape(n) + r'(?![A-Za-z0-9_])')
                for n in _names}
        _refs = {n: [] for n in _names}
        if _decomp.is_dir():
            for _f in _decomp.glob('*.json'):
                try:
                    _txt = _f.read_text(encoding='utf-8', errors='replace')
                except Exception:
                    continue
                for _n, _p in _pat.items():
                    if _p.search(_txt):
                        _refs[_n].append(_f.name)
        _rows = []
        _extra_map = {}
        for _addr, _info in extra_entries:
            _extra_map[_info.get('name')] = (('0x%08x' % int(_addr, 16)), _info.get('type'))
        for _n in _names:
            _va, _t = _extra_map.get(_n, ('', ''))
            _rows.append({'name': _n, 'va': _va, 'type': _t,
                          'synthesized': bool(_va),
                          'referenced_by': _refs.get(_n, [])})
        _payload = {
            'generated_at': _time.strftime('%Y-%m-%dT%H:%M:%S+08:00'),
            'git_head': _os.popen('git -C %s rev-parse HEAD' % _PR).read().strip(),
            'criterion': 'forced_names = decomp 引用名 ∩ (IDA _globals ∪ IDA 形名)；extra = 不在 export 的合成定义',
            'count': len(_rows),
            'ref_count': sum(len(r['referenced_by']) for r in _rows),
            'rows': _rows,
        }
        _out.write_text(_json.dumps(_payload, ensure_ascii=False, indent=1), encoding='utf-8')
        print('  [Freeze] synth globals frozen: %d (%s)' % (len(_rows), _out))
    except Exception as _e:
        print('  [Freeze] skip (%s)' % _e)



_LITERAL_POOL_VAS_CACHE = None


def _literal_pool_vas():
    """#673：literal_pool 覆盖的 VA 集合（生成层关门：这些 VA 不再产生 globals 定义/extern）。

    取舍：选生成层而非导出层——导出层同样单点，但会让 export 产物依赖
    literal_pool.json 的内容；生成层只在 globals 消费点过滤，不污染 export。
    env `PAL3_DISABLE_LITERAL_POOL_GATE=1` 回退（本函数返回空集）。
    """
    global _LITERAL_POOL_VAS_CACHE
    import os as _os673
    if _os673.environ.get('PAL3_DISABLE_LITERAL_POOL_GATE') == '1':
        return set()
    if _LITERAL_POOL_VAS_CACHE is not None:
        return _LITERAL_POOL_VAS_CACHE
    _s = set()
    try:
        _p = Path(_annview.annotation_json_path('literal_pool.json'))
        _d = json.loads(_p.read_text(encoding='utf-8'))
        _entries = _d.get('entries', {})
        _keys = _entries.keys() if isinstance(_entries, dict) else (
            [_e.get('va') for _e in _entries] if isinstance(_entries, list) else [])
        for _k in _keys:
            if isinstance(_k, int):
                _s.add(_k)
            elif isinstance(_k, str):
                _s.add(int(_k, 16))
    except Exception:
        _s = set()
    _LITERAL_POOL_VAS_CACHE = _s
    return _s

def _read_c_string(exe_data, addr):
    """NUL-terminated string at VA (image base 0x400000, identity mapping)."""
    if exe_data is None:
        return None
    off = addr - 0x400000
    if off < 0 or off >= len(exe_data):
        return None
    end = exe_data.find(b'\x00', off)
    if end < 0 or end - off > 4096:
        return None
    raw = exe_data[off:end]
    out = []
    for b in raw:
        if b == 0x22:
            out.append('\\"')
        elif b == 0x5C:
            out.append('\\\\')
        elif b == 0x0A:
            out.append('\\n')
        elif 0x20 <= b < 0x7F:
            out.append(chr(b))
        else:
            out.append('\\%o' % b)  # P-A9c: 八进制转义(VC6 \x 十六进制贪婪,\x846X 实证 C2022)
    return ''.join(out)


def generate_globals():
    """Generate include/pal3/globals.h from ida_structs.json globals + binary initial values."""
    import struct as _st

    _is_data = _get_ida_structs()
    _export_globs = _annotation_global_map()  # [#689] 只从注解
    if not _export_globs:
        return
    if os.environ.get('PAL3_DISABLE_457_GLOBALS'):
        globs = _export_globs
        if not globs:
            return
        _skip_merge = True
    else:
        _skip_merge = False
    # [#457] globals 双源合并：导出 ∪ 注解（导出优先，注解独有按 evidence 分级）
    import json as _json_g
    from pipeline.gen.data import merge_globals as _merge_globals
    _ann_gp = _annview.annotation_json_path('globals.json')
    _ann_globs = _json_g.loads(open(_ann_gp, encoding='utf-8').read()) if os.path.exists(_ann_gp) else {}
    try:
        _ref_names = set(load_header_facts().get('forced_global_names') or ())
    except Exception:
        _ref_names = set()
    globs = _export_globs if _skip_merge else _merge_globals(_export_globs, _ann_globs, _ref_names)
    _strip_off_const_env(globs)
    try:
        # [574] 只对「decomp/树里有 sizeof(Name) 使用」的全局保留有界数组，避免 C2117 字符串字面量；env PAL3_ENABLE_574_ABS=1
        if os.environ.get('PAL3_ENABLE_574_ABS') != '1':
            raise RuntimeError('574 off')
        _sizeof_names = set()
        try:
            for _sp in (PROJECT_ROOT / 'pal3' / 'src').rglob('*.cpp'):
                _txt = _sp.read_text(encoding='utf-8', errors='ignore')
                _sizeof_names.update(re.findall(r'sizeof\s*\(\s*([A-Za-z_]\w*)\s*\)', _txt))
            import glob as _glob574
            for _dp in _glob574.glob(str(PROJECT_ROOT / 'asm' / 'pal3' / 'decomp' / '*.json')):
                try:
                    _dt = open(_dp, encoding='utf-8', errors='ignore').read()
                except Exception:
                    continue
                _sizeof_names.update(re.findall(r'sizeof\s*\(\s*([A-Za-z_]\w*)\s*\)', _dt))
        except Exception:
            _sizeof_names = set()
        for _a, _e in (_ann_globs or {}).items():
            _t = str((_e or {}).get('type') or '')
            _m = re.search(r'\[(\d+)\]', _t)
            _nm = (_e or {}).get('name')
            if _m and _nm and _nm in _sizeof_names:
                _GLOB_ARRAY_FIX[_nm] = _m.group(1)
    except Exception:
        pass

    exe_path = PROJECT_ROOT / "original" / "PAL3.exe"
    exe_data = open(exe_path, 'rb').read() if exe_path.exists() else None

    # PE section info for reading initial values
    DATA_VA = 0x580000
    RDATA_VA = 0x56A000
    RDATA_END = 0x57F178
    BSS_START = 0xBF0000  # approximate: .bss starts around here (uninitialized)

    def read_init_value(addr, typ):
        """Read initial value from .data section of binary."""
        if exe_data is None:
            return None
        foff = addr - 0x400000
        if foff < 0 or foff + 8 > len(exe_data):
            return None
        # .rdata and .data have file backing; .bss does not
        if addr >= BSS_START:
            return None  # uninitialized, default 0
        if 'float' in typ:
            val = _st.unpack_from('<f', exe_data, foff)[0]
            if val == 0.0:
                return None  # skip zero-init (default)
            if val == int(val) and abs(val) < 1e6:
                return '%d.0f' % int(val)
            return _fmt_float32(val)
        if 'double' in typ:
            val = _st.unpack_from('<d', exe_data, foff)[0]
            if val == 0.0:
                return None
            return '%.15g' % val
        if any(t in typ for t in ['int', 'DWORD', 'LONG', 'UINT', 'BOOL', 'unsigned long']):
            val = _st.unpack_from('<I', exe_data, foff)[0]
            if val == 0:
                return None
            if val > 0x7FFFFFFF:
                return '0x%X' % val
            return str(val)
        return None

    # Sort by address
    sorted_globs = sorted(globs.items(), key=lambda x: int(x[0], 16))

    # Filter out "phantom" globals that fall within a larger struct's range
    # (they're actually struct fields, not independent variables)
    _phantom_count = 0
    _phantom_log = []
    _instances = []  # (base, end, name, type) from _globals with known struct types
    for _addr_s, _ginfo in globs.items():
        _gtype = _ginfo.get('type', '')
        _stinfo = _is_data.get(_gtype, {})
        _sz = _stinfo.get('size', 0)
        if _sz > 0:
            _dms = _stinfo.get('data_members', [])
            _instances.append((int(_addr_s, 16), int(_addr_s, 16) + _sz, _ginfo.get('name', ''), _gtype, _dms))
    _phantom_forced, _phantom_extra = set(), []  # [#689] 合成退役
    _filtered = []
    for _addr_s, _ginfo in sorted_globs:
        _addr = int(_addr_s, 16)
        # P-A6 (2026-11-09): forced 名是 decomp 引用的 **IDA 默认名**(dword_56F22C 等)。
        # 条目语义改名后(g_HelpNoteIdxCol2)新名不在 forced——但 decomp 引用经过
        # globals_map 改写(引用侧已用新名)而 phantom 过滤仍按旧名判 → extern 被滤。
        # 判定补 IDA 默认名维度(按地址推 dword_/byte_/off_ 等前缀名)。
        _ida_default_names = set()
        for _pfx in ('dword', 'byte', 'word', 'flt', 'off', 'stru', 'unk', 'asc', 'qword'):
            _ida_default_names.add('%s_%X' % (_pfx, _addr))
        if _ginfo.get('name') in _phantom_forced or (_ida_default_names & _phantom_forced):
            _filtered.append((_addr_s, _ginfo))
            continue
        # [#457] 注解带证据的条目是刻意的独立全局，不按结构体内部幻影过滤
        if _ginfo.get('_ann_evidence'):
            _filtered.append((_addr_s, _ginfo))
            continue
        _phantom = False
        for _base, _end, _pname, _ptype, _dms in _instances:
            if _base < _addr < _end:
                # Skip if the global has its own struct_instance (not a phantom)
                if any(b == _addr for b, e, _, _, _ in _instances):
                    break
                _offset = _addr - _base
                for _dm in _dms:
                    if _dm.get('offset') == _offset:
                        _phantom = True
                        break
                if _phantom:
                    _phantom_count += 1
                    _phantom_log.append(_ginfo.get('name', _addr_s))
                    break
        if not _phantom:
            _filtered.append((_addr_s, _ginfo))
    sorted_globs = _filtered
    if _phantom_count:
        print("  Phantom globals skipped: %d (%s)" % (_phantom_count, ', '.join(_phantom_log[:10])))
        if _phantom_count > 10:
            print("    ... and %d more" % (_phantom_count - 10))

    # Filter out .rdata vtable/offset/string entries (compiler-generated)
    # Done at export layer (export_full.py marks them type=skip)
    _vtable_filtered = list(sorted_globs)

    # Load annotations to filter type=skip entries — unless the decompiler
    # still references the name (skip governs renaming, not silencing)
    _forced_names, _extra_entries = set(), []  # [#689] 合成退役
    _dump_synth_freeze(_forced_names, _extra_entries)
    # P1-5（第九批）：路径收敛到单一读点；**保留原语义**（此处无 try ⇒ 出错即抛）
    _ann_path = _annview.annotation_json_path('globals.json')
    if os.path.exists(_ann_path):
        _ann_data = json.loads(open(_ann_path, encoding='utf-8').read())
        _ann_skipped = 0
        _ann_filtered = []
        _pool_vas_h = _literal_pool_vas()
        for _addr_s, _ginfo in sorted_globs:
            _addr = int(_addr_s, 16)
            _ann_key = ('0x%08X' % _addr).lower()  # [KEYCASE 20261123] 注解键规范小写, 查找侧归一(大写键查找=迁移前旧病, 41文件归一后全断链实录)
            _ann_entry = _ann_data.get(_ann_key, {})
            # [#689] 注解显式非 skip ⇒ 必发，不被 literal_pool 池门静默
            _ann_explicit = bool(_ann_entry.get('name')) and                 _ann_entry.get('type') not in ('skip', 'exclude')
            if _addr in _pool_vas_h and not _ann_explicit and _ginfo.get('name') not in _forced_names:
                _ann_skipped += 1
                continue
            if _ann_entry.get('type') in ('skip', 'exclude') \
                    and _ginfo.get('name') not in _forced_names:
                _ann_skipped += 1
                continue
            # Override name from globals.json if available (but not type - too risky)
            if _ann_entry.get('name'):
                _ginfo['name'] = _ann_entry['name']
            # [R93 2026-10-25] ptr_table 类目放开类型覆盖（scoped opt-in）：
            # off_* 表全局被兜成 void* 标量 ⇒ off_X[0] 取 void 元素 ⇒ C2440
            # 'void'→'char*' ×12（8 表，2026-10-25 普查）。skip 型走 orig_type
            # 复活路径（W3，无需此处）；仅非 skip 且 category=ptr_table 且
            # 注解显式 type 时覆盖（0x005707D0 const char * 策展形场景）。
            if _ann_entry.get('category') == 'ptr_table' or \
                    _ann_entry.get('evidence_level') == 'use_site_majority':
                # 统一取型：orig_type（墓碑）优先；非 skip 的策展 type 次之；
                # 注解 skip 但 export 非 skip（兜底 void* 形）也用 orig_type 覆盖
                # （两域 skip 不同源：export 的 void* ≠ 注解 skip 语义，0x0056C548 实证）
                # [L-VAR 2026-11-11] 证据门控扩容：evidence_level=use_site_majority
                # （全树使用点语境取证定谳，extract_lvar_candidates.py 取证流程产物）
                # 与 ptr_table 同级放行——原政策门"but not type - too risky"保留
                # 对无证据条目的拦截，有证据条目不再被静默丢弃
                # （nIndex int / off_56B97C const char* 两实证）
                _t93 = _ann_entry.get('orig_type') or (
                    _ann_entry.get('type') if _ann_entry.get('type') not in ('skip', 'exclude') else None)
                if _t93:
                    _ginfo['type'] = _t93
                # use_site_majority 说明调用点真实引用该全局，不能按 literal-only 跳过，
                # 否则 stage5 恢复的 load 会在 globals.h 缺 extern 声明 (C2065)。
                if _ann_entry.get('evidence_level') == 'use_site_majority':
                    _ginfo['_forced'] = True
            # G1 分区：category 字段随注解流入（发射分区用；globals.cpp 不消费）
            if _ann_entry.get('category'):
                _ginfo['category'] = _ann_entry['category']
            # [ev_0438] 导入数据全局：声明侧发 dllimport extern，定义侧跳过本地定义
            if _ann_entry.get('imported_dll'):
                _ginfo['imported_dll'] = True
            # 墓碑原类型传导（复活型解析源——W3 类型源律）
            if _ann_entry.get('orig_type'):
                _ginfo['orig_type'] = _ann_entry['orig_type']
            _ann_filtered.append((_addr_s, _ginfo))
        sorted_globs = _ann_filtered
        if _ann_skipped:
            print("  Annotation-skipped globals: %d" % _ann_skipped)

    # Merge synthesized entries for referenced IDA-pattern names missing
    # from the export entirely (byte_C11748, off_5D8A3C, ...)
    _have = {g.get('name') for _, g in sorted_globs}
    for _addr_s, _ginfo in _extra_entries:
        if _ginfo['name'] not in _have:
            # 债4 (2026-11-10): 合成条目并入后补 annotation name 覆盖
            # (与上方 _ann_filtered 循环同键同语义——语义改名的引用改写
            #  靠 globals_map,头 extern 若仍用合成 IDA 名 → 名字分叉 C2065)
            _ann_key_h = ('0x%08X' % int(_addr_s, 16)).lower()  # [KEYCASE 20261123] 同上
            _ann_e_h = _ann_data.get(_ann_key_h, {})
            if _ann_e_h.get('name'):
                _ginfo = dict(_ginfo, name=_ann_e_h['name'])
                _have.add(_ginfo['name'])
            sorted_globs.append((_addr_s, _ginfo))
    # 重算 _have(覆盖可能引入新名)
    _have = {g.get('name') for _, g in sorted_globs}
    # same-name globals at multiple addresses would emit conflicting externs
    # (C2040): first address wins
    _dedup, _seen_names = [], set()
    for _addr_s, _ginfo in sorted_globs:
        _nm = _ginfo.get('name')
        if _nm in _seen_names:
            continue
        _seen_names.add(_nm)
        _dedup.append((_addr_s, _ginfo))
    sorted_globs = _dedup
    # [#542] 字面量全局统一跳过：声明面/定义面共用单点判定
    from pipeline.gen.data import store as _store_lit
    from pipeline.gen.literal_globals import is_literal_only_global as _is_lit_only
    sorted_globs = [(a, g) for (a, g) in sorted_globs
                    if not _is_lit_only(g.get('name'), _store_lit.literals,
                                        info=g)]
    # N2（fcce0c24）：类别图回退**在 _extra_entries 合成之后**——否则合成条目永远拿不到类别
    # （UNCLASSIFIED 364 事故根因）；顺序=注解 category → 合成合并 → 类别图回退 → 分区。
    _catmap_path = os.path.join(os.path.dirname(_ann_path), '..', 'status', 'global_categories.json')
    _catmap = {}
    if os.path.exists(_catmap_path):
        try:
            _catmap = json.loads(open(_catmap_path, encoding='utf-8').read())
        except Exception:
            _catmap = {}
    if _catmap:
        for _addr_s, _ginfo in sorted_globs:
            if not _ginfo.get('category'):
                _c = _catmap.get(('0x%08X' % int(_addr_s, 16)).lower())  # [KEYCASE 20261123] 同上
                if _c:
                    _ginfo['category'] = _c
    # **组内保持地址序**；globals.cpp 定义序不动（:3763 地址序）⇒ CRT/静态初始化序不变。
    _SECTION_ORDER = {'game_state': 0, 'anchor_object': 1, 'function_static': 2,
                      'const_data': 3, 'ptr_table': 4, 'string_literal': 5,
                      'unreferenced': 6, 'object_interior': 6, 'pending': 7}
    _SECTION_NAMES = {0: 'GAME STATE（可变全局——真变量面）', 1: 'GLOBAL OBJECTS（锚对象本体）',
                      2: 'FUNCTION STATICS', 3: 'CONST DATA（只读数据/初值）',
                      4: 'POINTER TABLES（vtable/跳转/导入槽）', 5: 'STRING LITERALS（字面量）',
                      6: 'UNREFERENCED / TABLE FRAGMENTS', 7: 'UNCLASSIFIED'}

    def _sect_of(gi):
        return _SECTION_ORDER.get(gi.get('category'), 8)
    sorted_globs = sorted(sorted_globs, key=lambda x: (_sect_of(x[1]), int(x[0], 16)))
    _cur_sect = [None]

    # Generate globals.h (extern declarations)
    h_lines = [
        '#pragma once',
        '// PAL3 global variables with known types',
        '// Auto-generated from pipeline/data/annotations/globals.json',
        '',
        '#include <windows.h>',
        '#include "pal3/ida_types.h"',
        '#ifndef _PVFV',
        'typedef void (__cdecl *_PVFV)(void);',
        '#endif',
        '',
        '// %d typed globals' % len(sorted_globs),
        '',
    ]

    # includes_needed: types that need full definition (#include header)
    # fwd_classes: types that only need forward declaration (pointers only)
    includes_needed = set()
    fwd_classes = set()
    gen_header_dir = OUTPUT_DIR

    def extract_base_type(t):
        """Extract base type name from a type string."""
        b = t.replace('const ', '').replace('*', '').replace('[]', '').strip()
        return re.sub(r'\[(?:0x[0-9a-fA-F]+|\d+)\]', '', b).strip()

    # [vftable跳过判据 2026-11-18] 注解vtables全量地址集(13类碰撞extern实证)
    # [表项并入 2026-11-18] slot函数址也是vtable域(0x56a244 Rotate等10项extern
    #   泄漏实证: 函数指针表成员extern在C++不可访问=导出泄漏)
    # [键形统一 2026-11-18] 全部归一为int(globals键'0x56a244'与vtables键
    #   '0x0056a244'异形——N1键形归一律, 不归一必漏判)
    _known_class_names = {k for k in _is_data.keys() if isinstance(k, str) and not k.startswith('_')}
    _vtable_covered_addrs = set()
    for _cls_e in _is_data.values():
        if isinstance(_cls_e, dict):
            for _vt_e in (_cls_e.get('vtables') or []):
                try:
                    _vtable_covered_addrs.add(int(str(_vt_e.get('addr')), 16))
                except (ValueError, TypeError):
                    pass
                for _sl in (_vt_e.get('slots') or []):
                    try:
                        _vtable_covered_addrs.add(int(str(_sl.get('addr')), 16))
                    except (ValueError, TypeError):
                        pass
            for _mk in (_cls_e.get('methods') or {}):
                try:
                    _vtable_covered_addrs.add(int(str(_mk), 16))
                except (ValueError, TypeError):
                    pass

    for addr_str, g in sorted_globs:
        name = g.get('name', '')
        typ = g.get('type', 'int')
        if not name:
            continue
        # [vftable extern 跳过 2026-11-18 用户裁定] 正常C++不可访问vptr(编译器
        #   隐式管理), extern类名vtable=导出泄漏且与类名碰撞(13例: extern
        #   vtbl_0056b200 SceneObj; 绑死类名⇒class SceneObj;前置声明失效→
        #   C2501×100单元)。注解vtables[addr]已记录全部虚表址=真值在手,
        #   命中即跳过声明(零信息损失)。双保险判据: ①type前缀vtbl_ ②地址∈注解vtables
        if str(typ).startswith('vtbl_'):
            continue
        # [分治终版 2026-11-18] vtable域址分两类:
        #  ①基址类名碰撞(SceneObj族): extern类名绑死前置声明→跳过(用户裁定)
        #  ②裸方法名指针项(Rotate/Push族): 无碰撞+原始源码真形态(DLL导入函数
        #    指针表调用, IAT项0xffffffff实证)→保留extern合法形(__thiscall * NAME)
        # [②裁定推翻 2026-11-19] gbengine.dll 导出表实证 ?Push@gbMatrixStack@@QAEXXZ
        #  (QAEX=成员__thiscall) + ECX 装载(mov ecx,edi; call [0x56a578]) →
        #  源级=dllimport 成员调用, IAT 槽=链接器产物非源实体 ⇒ extern 跳过
        #  (类头 include/gbengine/gbMatrixStack.h 已声明成员; 调用方 bare 形由
        #  stage5 rewrite_import_method_calls 改写成员调用)。
        try:
            if int(addr_str, 16) in _vtable_covered_addrs and name in _known_class_names:
                continue  # ①类名碰撞跳过; ②方法名项走通用渲染(__thiscall合法形)
        except (ValueError, TypeError):
            pass
        try:
            if int(addr_str, 16) in _imported_slot_addrs():
                continue  # [导入引擎接口族 2026-11-19] IAT 槽非源实体
        except (ValueError, TypeError):
            pass
        _s = _sect_of(g)
        if _s != _cur_sect[0]:
            _cur_sect[0] = _s
            h_lines.append('')
            h_lines.append('// ==== %s ====' % _SECTION_NAMES.get(_s, 'UNCLASSIFIED'))
        # noreturn array 变体 (P-A18-na): `void (__noreturn *[6])()` → `void (*NAME[6])()`
        _nt_arr = re.match(r'^(\w+)\s*\(__noreturn\s*\*\s*\[(\d+)\]\)\s*\(\)', typ)
        if _nt_arr:
            h_lines.append('extern %s (*%s[%s])(); // %s' % (_nt_arr.group(1), name, _nt_arr.group(2), addr_str))
            continue

        # [#357] 分解视图不在头里重复声明（引用侧已改写成 owner.member）
        # [#457] 但注解带证据的独立全局若引用侧未完成改写，仍需 extern；
        # 它是同址别名符号，不新增存储（g_apSceneScriptPtrs 实证）。
        if int(addr_str, 16) in _decomposed_global_addrs() and not g.get('_ann_evidence'):
            continue
        if typ in ('skip', 'exclude'):
            # export-layer skip — resurrect when the decompiler references
            # the name（W3 类型源律：墓碑 orig_type 优先 → 名字启发仅最后回退——
            # 头/定义两侧必须同源解析，否则 extern int vs 定义 void*/int[5] 相撞 C2040）
            # P-A6b (2026-11-09): forced 名是 IDA 默认名(dword_56F22C)；语义改名后
            # (g_HelpNoteIdxCol2)复活判定按名失配 → extern 消失。补地址维度判定。
            # [对抗复核修正 2026-11-09 深夜] P-A5g 曾把查找键改大写(%08X)——
            # 构建侧(:4412) ann 字典键全为小写(:08x) → 查找永不命中 → cpp 链
            # orig_type 复活失效(+5 C2040/C2371 实证)。此处恢复小写查找，
            # 复活对账用地址维度(IDA 默认名族，大小写无关——键族按 int 地址生成)。
            _addr_int = int(addr_str, 16)
            _ida_names = {'%s_%x' % (p, _addr_int) for p in
                          ('dword', 'byte', 'word', 'flt', 'off', 'stru', 'unk', 'asc', 'qword')}
            _forced_lower = {n.lower() for n in _forced_names}
            if name in _forced_names or (_ida_names & _forced_lower):
                typ = g.get('orig_type') or _prefix_type(name) or 'int'
                g = dict(g, type=typ)
            else:
                continue  # known-unnameable: don't emit extern declaration
        # P-A8 (2026-11-09): aXxx(IDA 字符串数组惯例)同源类型校正——cpp 定义链
        # (generate_globals_cpp, 判据同款 ^a[A-Z])按 exe 字符串发 char[] 定义,
        # h 侧若按 export 的 int 发 extern → 头 int vs 定义 char[] = C2040
        # (aQ07 实证: globals.h:1944 extern int vs globals.cpp:320 char aQ07[])。
        if re.match(r'^a[A-Z]', name) and typ == 'int':
            typ = 'char[]'
            g = dict(g, type=typ)

        # Skip globals with :: in type (PDB artifacts like Concurrency::details::VirtualProcessor)
        # These types don't exist in VC6 and cause C2653 errors
        if '::' in typ:
            continue

        # Skip WinAPI function pointer globals (loaded via GetProcAddress) that are
        # already declared in <windows.h>. Re-declaring them causes C2372 redefinition.
        # Also avoids VC6-incompatible types like LSTATUS, __noreturn in these decls.
        # (Mangled/non-C-identifier names are already filtered at export layer.)
        if '__stdcall' in typ and '*)' in typ:
            continue

        # [ev_0438] gbengine.dll 导入数据全局（如 g_pVFileSys）：源级 dllimport，
        # 调用点须经 IAT 间接访问（8B 0D <abs> / 89 01），不是本地定义+直接寻址。
        if g.get('imported_dll') and '*' in typ:
            h_lines.append('extern __declspec(dllimport) %s %s; // %s'
                           % (typ, name, addr_str))
            continue

        typ = _strip_source_volatile_scalar(typ)
        base_typ = extract_base_type(typ)
        is_pointer_only = '*' in typ and '[' not in typ
        has_header = any((gen_header_dir / d / ("%s.h" % base_typ)).exists()
                         for d in ('', 'Misc', 'Combat', 'UI', 'Effect', 'Scene',
                                   'Role', 'GameBase', 'Render', 'Data', 'MiniGame', 'Script'))
        has_struct = _ann_struct_path(base_typ) is not None

        # Track types needing full definition vs forward declaration
        # Skip primitive types — they cannot be forward-declared as class
        if not (base_typ in _GLOBALS_PRIMITIVES):
            # [严格模式 2026-11-16 用户裁定"ann_struct_path不存在→明确停止并报具体错误"]
            #   四分支: include(头+注解齐) / 硬停(头有但export缺=撕裂快照) /
            #   fwd声明兜底(其余) / [头也无]=纯外部类型, fwd声明
            if has_header and has_struct and not is_pointer_only:
                includes_needed.add(base_typ)
            elif has_header and not has_struct and not is_pointer_only:
                # 严格模式硬停: 头文件在但export无此struct=撕裂快照/export漏导出
                import sys as _sys_sm
                _err = ('[STRICT-MODE] globals条目 %s (addr=%s): 头文件 %s/%s.h 存在 '
                        '但 ida_structs 无 "%s" 条目 → export 不完整/名字错配 → 中止。'
                        '修复: 重跑 export 或补齐注解↔IDA struct 名字映射'
                        % (name, addr_str, gen_header_dir, base_typ, base_typ))
                print(_err, file=_sys_sm.stderr)
                raise SystemExit(_err)
            elif has_struct:
                # 有注解struct但无头文件 → cpp生成失败/跳过 → 前向声明兜底
                fwd_classes.add(base_typ)
            else:
                # 头与注解均无 → 纯外部类型(非本项目类), 前向声明
                fwd_classes.add(base_typ)

        # [C2372 修 2026-12-02 #320] 字符串字面量全局：定义侧 generate_globals_cpp
        # 对名字 ^a[A-Z] 一律发 `char NAME[] = "...";`，声明侧若照 IDA 的 `char *`
        # 发 `extern char * NAME;` 即 C2372(redefinition; different types)，globals.cpp
        # 2 条实证(aDatascriptComb/aDatascriptComb_0)。声明与定义必须同源判据。
        if re.match(r'^a[A-Z]', name) and typ.strip() in ('char *', 'char*'):
            typ = 'char[]'
            g = dict(g, type=typ)

        # Emit extern declaration with correct C syntax
        # Split array type: "unsigned __int8[768]" -> base="unsigned __int8", arr="[768]"

        # P-A9 (2026-11-09): char 数组 extern 无界化——IDA 尺寸注解未计 NUL
        # (extern char byte_583A1C[3] vs 定义 " %s"=4字节 → C2117 ×11 实证)。
        # extern 数组声明不分配存储,无界 [] 合法;sizeof 依赖全树零命中(已验证)。
        _marr = re.match(r'^(char\s*)\[[^\]]*\](.*)$', typ)
        if _marr:
            # [574] 非字符串字面量数组且有注解数值尺寸：保留有界声明（sizeof 需要，CEffMgr g_EffTable）
            _n574 = None if re.match(r'^a[A-Z]', name) else _GLOB_ARRAY_FIX.get(name)
            if not _n574:
                typ = _marr.group(1) + '[]' + _marr.group(2)
                g = dict(g, type=typ)

        arr_match = re.match(r'^([\w\s]+?)((?:\[[^\]]*\])+)$', typ)
        ptr_arr_match = re.match(r'^(.+\*)\s*(\[\d+\])$', typ)

        # P-A18 (2026-11-10): fn-ptr 类型 `int (*)()` 需要把名字注入括号内
        # ——`extern int (*)() off_6090A8;` 是非法 C++（C2059 ×9305 级联实证）。
        # 正确形态: `extern int (*off_6090A8)();`
        # P-A18 v3: fn-ptr 全面处理——所有形态归一为 `ret (*name)(args)` 或 `ret (*name[N])(args)`
        # 判据: typ 含 `(*)` 或 `(__cdecl *)` 或 `(__noreturn *`
        # [L-VAR 2026-11-12] IAT 数据槽函数型归一——apply 的 IAT 白名单把槽型
        #   存为裸函数型(IDA 规范化剥指针层, 'void __thiscall(void*,...)' 实证),
        #   extern 数据声明直接贴 = C2062 全树。归一: `RET __thiscall(ARGS)`(无*)
        #   => `extern RET (__thiscall** )NAME(ARGS);` —— 槽=fn-ptr 的指针, VC6
        #   合法(约定保持由 IDB 侧消费, 头侧只需合法形)。
        _mfn = re.match(r'^(.*?)\s*__(thiscall|stdcall|cdecl)\((.*)\)$', typ)
        # [指针返回放宽 2026-11-18] ret含*(gbMatrix4 * __thiscall(...))同样合法
        #   ——旧判据'*' not in挡掉指针返回型→GetTop族渲染坏(gbMatrix4 *__thiscall
        #   (this) GetTop双名错位实证)
        if _mfn:
            _cc = _mfn.group(2)
            _r = _mfn.group(1).strip() or 'void'
            # [__前缀+形参卫生 2026-11-18] '(thiscall** )'丢下划线非法C++
            #   且'** )NAME'名字外置非法。合法形: 'RET (__cc * )(ARGS)'——名由
            #   通用分支'%s (*%s)%s;'插成'( __thiscall * Rotate )(args)'。
            #   形参表'__hidden this'非法(隐藏this非真参数)剥除。
            _p_clean = re.sub(r'[\w\s:*&]+__hidden\s+this\s*,?\s*', '', _mfn.group(3))
            _p_clean = re.sub(r'^,\s*', '', _p_clean.strip()).strip()
            # [名占位形态 2026-11-18] 函数指针变量名必须在(* NAME)内——
            #   '%s'名字占位由通用'%s %s;'分支替换(名后置非法C2059实证)
            typ = '%s (__%s * #NAME# )(%s)' % (_r, _cc, _p_clean)
            g = dict(g, type=typ)
        if re.search(r'\(\s*(?:__cdecl\s+|__noreturn\s+)*\*\s*\)', typ) or re.search(r'\(\s*(?:__cdecl\s+|__noreturn\s+)*\*\s*\w*\s*\)', typ):
            _ret = re.match(r'^(.*?)\(\s*(?:__cdecl\s+|__noreturn\s+)*\*\s*\)', typ)
            _ret_clean = re.sub(r'\b(__noreturn|__cdecl)\b\s*', '', _ret.group(1)).strip() if _ret else ''
            _args = re.search(r'\)\s*(\(.*\))\s*$', typ)
            _arr_size = re.search(r'\[\s*(\d+)\s*\]', typ)
            _r = _ret_clean if _ret_clean else 'int'
            if _arr_size:
                h_lines.append('extern void (*%s[%s])(); // %s' % (name, _arr_size.group(1), addr_str))
            else:
                _a = _args.group(1) if _args else '()'
                h_lines.append('extern %s (*%s)%s; // %s' % (_r, name, _a, addr_str))
        elif ptr_arr_match:
            base, arr = ptr_arr_match.group(1).strip(), ptr_arr_match.group(2)
            h_lines.append('extern %s %s%s; // %s' % (base, name, arr, addr_str))
        elif arr_match and '*' not in typ:
            base, arr = arr_match.group(1).strip(), arr_match.group(2)
            base = base.replace('#NAME#', name)  # [fnptr名占位]
            h_lines.append('extern %s %s%s; // %s' % (base, name, arr, addr_str))
        elif '[]' in typ:
            base = typ.replace('[]', '').strip()
            _n574 = _GLOB_ARRAY_FIX.get(name)
            if _n574:
                h_lines.append('extern %s %s[%s]; // %s' % (base, name, _n574, addr_str))
            else:
                h_lines.append('extern %s %s[]; // %s' % (base, name, addr_str))
        elif '*' in typ:
            _typ2 = typ.replace('#NAME#', name)  # [fnptr名占位替换]
            if '#NAME#' in typ:
                # 名已在占位处(函数指针形: 名必须在(* NAME)内), 不再尾缀
                h_lines.append('extern %s; // %s' % (_typ2, addr_str))
            else:
                h_lines.append('extern %s %s; // %s' % (_typ2, name, addr_str))
        else:
            h_lines.append('extern %s %s; // %s' % (typ, name, addr_str))
        # [531] 同址双名 alias（merge 归一键碰撞时保留旧名 extern，防 C2065）
        for _al in (g.get('_aliases') or ()):
            _an = _al.get('name'); _at = _al.get('type') or 'int'
            if not _an:
                continue
            import re as _re_al
            _am = _re_al.match(r'^(.*?)\[\s*([0-9]*)\s*\]$', _at)
            if _am:
                h_lines.append('extern %s %s[%s]; // %s alias' % (_am.group(1).strip(), _an, _am.group(2), addr_str))
            else:
                h_lines.append('extern %s %s; // %s alias' % (_at, _an, addr_str))

    # NOTE: Globals from annotations globals.json that are not in _globals
    # (because they overlap with larger struct instances like g_SceneMgr)
    # are intentionally NOT declared here as standalone externs.
    # They are "artifacts" — memory that belongs to a containing struct.
    # The overlap resolution in stage4_substitution.py (_resolve_stru_overlap)
    # converts accesses to them into offset expressions at the codegen level.

    # Remove from fwd_classes anything already in includes_needed
    fwd_classes -= includes_needed

    # [模板实例化前向声明 2026-11-24] templates.json instantiations 键——
    #   映射表消费: 模板实例化类(布局未知, 指针形语料为主)
    #   → globals.h 前向声明 230/230 TU 覆盖(子agent复核最小正确方案)
    try:
        _tpl_map = json.load(open(_annview.annotation_json_path('templates.json'),
                                  encoding='utf-8'))
        _enum_hdr_names = set((_get_ida_structs() or {}).get('_enums', {}) or {})
        for _inst_name in (_tpl_map.get('instantiations') or {}):
            if _inst_name in _enum_hdr_names:
                continue
            if _inst_name not in [g for g in h_lines if g.startswith('class ')]:
                h_lines.insert(insert_pos, 'class %s;' % _inst_name)
                insert_pos += 1
    except Exception:
        pass

    # Insert #include for types needing full definition
    insert_pos = 8  # after #include <windows.h> and blank line
    if includes_needed:
        for cls in sorted(includes_needed):
            _sub = get_class_dir(cls)
            if _sub:
                h_lines.insert(insert_pos, '#include "%s/%s.h"' % (_sub, cls))
            else:
                h_lines.insert(insert_pos, '#include "%s.h"' % cls)
            insert_pos += 1
        h_lines.insert(insert_pos, '')
        insert_pos += 1
    # Insert forward declarations for pointer-only types
    # [类型别名/畸形名排除 2026-11-16] fwd_classes三类排除:
    #   a) ida_types.h已知类型别名(WCHAR/_BYTE/_DWORD等) — 编译器已有typedef, class前置=重定义C2371
    #   b) 非法类名(含空格/括号的畸形抽取形) — 非C++标识符
    #   c) Windows typedef族(HANDLE/HWND等, 已在_GLOBALS_PRIMITIVES排除)
    import re as _re_fwd
    # [S5 退役 2026-11-24] _IDA_TYPE_ALIASES 退役——真成员(WCHAR/_BYTE/_WORD/
    #   _DWORD/_QWORD/_PVFV/_UNKNOWN)已被 registry external 域(prelude 扫描+迁册)
    #   覆盖; 垃圾条目('_CF_?'/'char const'/'int const')=调试疤痕(标识符正则本拒)。
    #   同点位已有 _scalar_alias_names gate(数据驱动)。
    _fwd_emitted = []
    if fwd_classes:
        for cls in sorted(fwd_classes):
            if not _re_fwd.match(r'^[A-Za-z_]\w*$', cls) or ' ' in cls:
                continue  # 非法类名(畸形抽取形), 跳过
            _ext_kind = get_type_registry().external_kind(cls)
            if _ext_kind in ('typedef', 'macro', 'enum') or cls in _scalar_alias_names():
                continue  # [S5] external typedef/macro/enum 抑制(前置必炸/已供);
                         #   class-kind 放行(pre-S5 语义: tagPOINT 族前置合法在用)
            if cls in _scalar_alias_names():
                continue  # [P3b] 别名表型(scalar_typedefs.h 已供名)
            h_lines.insert(insert_pos, 'class %s;' % cls)
            _fwd_emitted.append(cls)
            insert_pos += 1
        if _fwd_emitted:
            h_lines.insert(insert_pos, '')

    # [C2440 pmf->int] 共享合法形：pmf/函数指针经 union 取位（MSVC6 允许），
    # 供 stage5 的 _PmfToInt(...) 调用点使用；只定义不自动实例化。
    h_lines.extend([
        '',
        'template<class _PmfT> static unsigned long _PmfToInt(const _PmfT &_p)',
        '{',
        '    union { _PmfT _q; unsigned long _u; } _x;',
        '    _x._q = _p;',
        '    return _x._u;',
        '}',
    ])

    globals_h = OUTPUT_DIR / "globals.h"
    with open(globals_h, 'w', encoding='utf-8') as f:
        f.write('\n'.join(h_lines) + '\n')

    # Top1-③ (2026-11-10): declared_globals 时序修复——codegen all 先 rmtree
    # pal3/src 再 store.load() ⇒ declared_globals 恒空集(消费方 emit_cpp 的
    # undef 消杀/抑制结构性失效,163 条重复 extern 地雷)。globals.h 写盘后
    # 从成品重扫刷新,并同步 pal3/src 副本(globals.h 也发到 pal3/src 侧由
    # 上游管线负责——此处刷新进程内 store 即可, cpp 阶段消费进程内状态)。
    from data import store as _store_g  # Top1-③修正: generate_globals 作用域无 store 名(同 P-A5h 教训)
    import re as _re_g
    _gl_decl = set()
    _gl_path = OUTPUT_DIR / "globals.h"
    if _gl_path.exists():
        for _ln in open(_gl_path, encoding='utf-8', errors='replace'):
            _mg = _re_g.search(r'extern\s+\S.*?\b(\w+)\s*(?:\[|;)', _ln)
            if _mg:
                _gl_decl.add(_mg.group(1))
    _store_g.declared_globals = _gl_decl
    print("  declared_globals refreshed post-emit: %d" % len(_gl_decl))

    print("  Globals: %d in globals.h" % (len(h_lines) - 6))

    if _header_errors:
        print("\n[WARN] Header generation found %d annotation conflicts (deduplicated):" % len(_header_errors))
        for e in _header_errors:
            print("  %s" % e)

_POD_TYPES = {'int', 'float', 'double', 'char', 'short', 'long', 'unsigned',
    'DWORD', 'WORD', 'BYTE', 'BOOL', 'LONG', 'UINT', 'LPCSTR', 'LPVOID',
    'HANDLE', 'HWND', 'HDC', 'HINSTANCE', 'HRESULT', 'LSTATUS',
    'unsigned char', 'unsigned int', 'unsigned long', 'unsigned short',
    'signed char', '__int8', '__int16', '__int32', '__int64',
    'unsigned __int8', 'unsigned __int16', 'unsigned __int32', 'unsigned __int64',
    'size_t', 'wchar_t', 'LPSTR', 'LPBYTE', 'LPDWORD', 'LPCWCH',
    'CHAR', 'TCHAR', 'UCHAR', 'UINT8', 'UINT16', 'UINT32',
    'bool', 'void *', 'const char *', 'const void *',
    '_PVFV', 'COLORREF',
}

def _is_pod_type(tp):
    """Check if a type string represents a POD/fundamental type (not a struct/class)."""
    tp_clean = tp.strip()
    # Strip const/volatile qualifiers
    base = tp_clean
    for q in ('const ', 'volatile ', 'signed '):
        if base.startswith(q):
            base = base[len(q):]
    # Check exact match
    if base in _POD_TYPES or tp_clean in _POD_TYPES:
        return True
    # Check pointer types (T *)
    if tp_clean.endswith('*') or tp_clean.endswith('*const'):
        return True
    # Check function pointer types (contain ( and ))
    if '(' in tp_clean and ')' in tp:
        return True
    # Check if it starts with a known base type
    for prefix in ('unsigned', 'signed', 'int', 'float', 'double', 'char', 'short', 'long',
                   'const char', 'const int', 'const float', 'const double'):
        if tp_clean.startswith(prefix):
            return True
    # Handle pattern: "const TYPE[]" where TYPE is in POD set
    if '[' in tp_clean and tp_clean.endswith(']'):
        no_arr = tp_clean.split('[')[0].strip()
        no_arr = no_arr.replace('const ', '').replace('volatile ', '').strip()
        if no_arr in _POD_TYPES:
            return True
    return False


def _fmt_float32(val):
    """Format a float32 value with enough digits to round-trip exactly."""
    return '%.9gf' % val


def _read_init_array(addr, base_type, n, exe_data):
    """Read N whole-array initializer elements (#217).

    Element width follows the element type: int/DWORD 4B, float 4B (as <f),
    short 2B, double 8B, unsigned char/unsigned __int8 1B.  Trailing zero
    elements are trimmed; an all-zero array returns None so the caller keeps
    `{0}`.  Plain `char` (string arrays are handled separately) and pointer
    element types are deliberately not handled here.
    """
    import struct as _st
    if '*' in base_type:
        return None
    bt = base_type.lower()
    if ('char' in bt or '__int8' in bt):
        if 'unsigned' not in bt:
            return None
    if n <= 1:
        return None
    foff = addr - 0x400000
    if addr >= 0xBF0000 or foff < 0:
        return None
    if ('char' in bt or '__int8' in bt) and 'unsigned' in bt:
        width, fmt, unit = 1, '<B', 1
    elif 'double' in bt:
        width, fmt, unit = 8, '<d', 8
    elif 'float' in bt:
        width, fmt, unit = 4, '<f', 4
    elif 'short' in bt or '__int16' in bt or 'word' in bt:
        width, fmt, unit = 2, '<H', 2
    elif any(t in bt for t in ('int', 'dword', 'long', 'uint', 'bool')):
        width, fmt, unit = 4, '<I', 4
    else:
        return None
    if foff + width * n > len(exe_data):
        return None
    vals = []
    for i in range(n):
        v = _st.unpack_from(fmt, exe_data, foff + i * width)[0]
        vals.append(v)
    last = -1
    for i, v in enumerate(vals):
        if v != 0:
            last = i
    if last < 0:
        return None
    out = []
    for v in vals[:last + 1]:
        if unit == 8:
            out.append('%.15g' % v)
        elif unit == 4 and 'float' in bt:
            if v == int(v):
                out.append('%d.0f' % int(v))
            else:
                out.append(_fmt_float32(v))
        elif unit == 2:
            out.append('0x%X' % v if v > 255 else str(v))
        else:
            out.append('0x%X' % v if v > 0x7FFFFFFF else str(v))
    return ','.join(out)

def _read_init_value(addr, typ, exe_data):
    """Read initial value for a global from PE binary data section.
    Type checks are ordered by size (smallest first) to avoid false matches."""
    import struct as _st
    foff = addr - 0x400000
    bss_start = 0xBF0000
    if foff < 0 or foff + 8 > len(exe_data):
        return None
    if addr >= bss_start:
        return None
    # 1-byte types - check before int/short to avoid 'int' in '__int8' false match
    if ('char' in typ and '*' not in typ and 'unsigned' in typ) or '__int8' in typ:
        val = exe_data[foff]
        if val == 0: return None
        return '0x%02X' % val
    # 2-byte types
    if ('short' in typ or '__int16' in typ or 'WORD' in typ) and '*' not in typ:
        val = _st.unpack_from('<H', exe_data, foff)[0]
        if val == 0: return None
        return '0x%X' % val if val > 255 else str(val)
    # 4-byte float
    if 'float' in typ and '*' not in typ:
        val = _st.unpack_from('<f', exe_data, foff)[0]
        if val == 0.0: return None
        if val == int(val):
            return '%d.0f' % int(val)
        return _fmt_float32(val)
    # 8-byte double
    if 'double' in typ:
        val = _st.unpack_from('<d', exe_data, foff)[0]
        if val == 0.0: return None
        return '%.15g' % val
    # 4-byte integer types
    if any(t in typ for t in ['int', 'DWORD', 'LONG', 'UINT', 'BOOL', 'unsigned long']):
        val = _st.unpack_from('<I', exe_data, foff)[0]
        if val == 0: return None
        if val > 0x7FFFFFFF: return '0x%X' % val
        return str(val)
    # Char array (string) — read actual content from .data section
    # [F-TAB 修 2026-10-15] `*` 必须排除：指针数组型（const char *[]）此前也
    # 命中本路径 ⇒ 定义发成 `T* X[] = "字节串"` ⇒ C2440 ×4（globals.cpp L61/62/
    # 1944/1948，实测 off_56F314/56F328/56BA1C/56D5D8 全中）。
    if 'char' in typ.lower() and ('[' in typ or '[]' in typ) and '*' not in typ:
        raw = exe_data[foff:foff+256]
        null_pos = raw.find(b'\x00')
        if null_pos > 0:
            s = raw[:null_pos]
            if all(32 <= b < 127 for b in s):
                decoded = s.decode('ascii')
                decoded = decoded.replace('\\', '\\\\')
                return '"%s"' % decoded
            else:
                # Mixed content: escape non-printable bytes individually
                esc_map = {ord('\r'): '\\r', ord('\n'): '\\n', ord('\t'): '\\t',
                           ord('\\'): '\\\\', ord('"'): '\\"'}
                result = []
                all_ascii_ctrl = True
                for b in s:
                    if 32 <= b < 127:
                        result.append(chr(b))
                    elif b in esc_map:
                        result.append(esc_map[b])
                    else:
                        all_ascii_ctrl = False
                        result.append('\\x%02X' % b)
                if all_ascii_ctrl:
                    # Only regular ASCII + \r \n \t — keep readable
                    return '"%s"' % ''.join(result)
                # Has non-ASCII bytes: use \x escape with GB2312 comment
                escaped = ''.join('\\x%02X' % b for b in s)
                comment = ''
                try:
                    gb = s.decode('gb2312', errors='replace')
                    if any(ord(c) > 127 for c in gb):
                        comment = ' /* "%s" */' % gb
                except:
                    pass
                return '"%s"%s' % (escaped, comment)
        elif null_pos == 0:
            return None
        return None
    # Pointer / function pointer types — semantic correctness > byte matching
    # Absolute addresses from original binary are invalid in our build.
    if '*' in typ or '(' in typ:
        return None  # always init to NULL / {0}

def _read_crt_init_data():
    """Load pre-computed CRT init values."""
    import json as _json
    paths = [
        PROJECT_ROOT / "asm" / "pal3" / "crt_init_data.json",
        PROJECT_ROOT / "tmp" / "crt_init_values.json",
    ]
    for p in paths:
        if p.exists():
            data = _json.loads(p.read_text(encoding='utf-8'))
            result = {}
            for category in data.values():
                if isinstance(category, dict):
                    for a_s, writes in category.items():
                        if isinstance(writes, list) and writes:
                            w = writes[0]
                            v = w.get('value')
                            if v is not None:
                                result[int(a_s, 16)] = v
            return result
    return {}

_DECOMPOSED_CACHE = {}


def _decomposed_global_addrs():
    """[#357] 分解视图地址集——唯一检测函数 global_overlap.build_overlap_table。
    两态开关：PAL3_NO_GLOBAL_OVERLAP=1 关闭（等价性对照用）。"""
    import os as _os357
    if _os357.environ.get('PAL3_NO_GLOBAL_OVERLAP'):
        return set()
    if not _DECOMPOSED_CACHE:
        from data import store as _st357
        from global_overlap import build_overlap_table
        _DECOMPOSED_CACHE['addrs'] = {row['alias_addr'] for row in build_overlap_table(_st357)}
    return _DECOMPOSED_CACHE['addrs']


def generate_globals_cpp():
    """Generate globals.cpp from ida_structs.json + PE binary + CRT init data."""
    import json as _json, re as _re
    import struct as _st

    _is_data = _get_ida_structs()
    _glbs = _annotation_global_map()  # [#689] 只从注解
    _strip_off_const_env(_glbs)
    if not _glbs:
        return

    exe_path = PROJECT_ROOT / "original" / "PAL3.exe"
    exe_data = open(exe_path, 'rb').read() if exe_path.exists() else None
    
    # Load CRT init data
    crt_iv = _read_crt_init_data()

    # Load annotations for skip filtering
    ann_path = Path(_annview.annotation_json_path('globals.json'))
    ann_raw = _json.loads(ann_path.read_text(encoding='utf-8')) if ann_path.exists() else {}
    # Normalize annotation keys: lowercase hex with 8-digit format
    ann = {}
    for a_s, info in ann_raw.items():
        try:
            ann[f'0x{int(a_s, 16):08x}'] = info
        except:
            ann[a_s] = info
    
    # Determine globals to include
    # Same logic as generate_globals() for filtering
    DATA_VA = 0x580000
    RDATA_VA = 0x56A000
    RDATA_END = 0x57F178
    BSS_START = 0xBF0000

    _forced_names, _extra_entries = set(), []  # [#689] 合成退役

    # [#357] 全局≡成员视图：地址落 owner 范围且偏移命中成员 ⇒ 存储归成员，不建独立对象
    def _should_skip_global(addr, name, typ, ann_info):
        _a = addr if isinstance(addr, int) else int(str(addr), 16)
        # [ev_0438] 导入数据全局无本地存储：由 dllimport extern 声明，IAT 符号由链接器提供
        if ann_info.get('imported_dll'):
            return True
        # [#689] 注解显式非 skip ⇒ 必发定义（合成退役后注解即唯一来源）
        if ann_info.get('type') not in (None, 'skip', 'exclude'):
            return False
        if _a in _literal_pool_vas() and name not in _forced_names:
            return True
        if _a in _decomposed_global_addrs():
            return True
        # [导入引擎接口族 2026-11-19] IAT 槽=dllimport 成员调用的链接器产物,
        # 非源实体——判据**优先于** _forced_names(语料 bare 引用会被 stage5
        # 改写成成员调用消化; 类头已声明成员, 定义缺位合法)
        if addr in _imported_slot_addrs():
            return True
        # [#542] 字面量全局统一跳过（与声明面同一判定点）
        from pipeline.gen.data import store as _store_lit_c
        from pipeline.gen.literal_globals import is_literal_only_global as _is_lit_only_c
        if _is_lit_only_c(name, _store_lit_c.literals, info=info):
            return True
        if name in _forced_names:
            return False  # referenced by decomp bodies: must be defined
        if ann_info.get('type') in ('skip', 'exclude'):
            return True
        # [task-9 2026-10-19·确保生成] **DATA_VA 启发跳撤除**：.rdata 标量（flt_/dword_
        # 等）被代码引用者必声明——原启发跳致 flt_D90060 等被跳 ✗✗ C2065 面
        # （超集安全 ✓ 码内既有原则「Extra forward declarations are legal」）。
        # 仅保留：ann_info type=='skip'（导出层跳 ✓）· 强制名（引用 ✓ 必发）。
        return False
    
    lines = [
        '// Auto-generated globals.cpp',
        '// Generated from ida_structs.json _globals + PE binary + CRT init data',
        '#include "globals.h"',
    ]
    inc = 0
    _emitted_names = set()

    # [batch10 arr4 2026-12-24] 需要保持「目标 init 先于源 const 定义」的条目：
    # VC6 看到 const 定义后会把源值常量折叠成立即数，无法复现原 Init 函数的运行时
    # load；若该 const 在 globals.cpp 中晚于使用点定义，编译期只看到头中的 extern
    # 声明，生成与原二进制一致的 load/add/store 序列。默认地址序遍历不变。
    _globals_ordered = []
    _late_defs = []
    for _as, _inf in sorted(_glbs.items(), key=lambda x: int(x[0], 16)):
        try:
            _akey = '0x%08x' % int(_as, 16)
        except Exception:
            _akey = _as
        if (ann.get(_akey, {}) or {}).get('define_after_init'):
            _late_defs.append((_as, _inf))
        else:
            _globals_ordered.append((_as, _inf))
    _globals_ordered.extend(_extra_entries)
    _globals_ordered.extend(_late_defs)

    for addr_s, info in _globals_ordered:
        addr = int(addr_s, 16)
        nm = info.get('name', '')
        tp = info.get('type', '')
        # [vtbl_ 定义滤除 20261123] .rdata vtable 符号(type=vtbl_ADDR)误入 globals
        # 定义段 ⇒ `vtbl_ADDR NAME;` 无类型声明(全库无 vtbl_ 类型声明域——vtable
        # 是 .rdata 常量非 .data 定义域)。滤除(AStarPathFinder_0@0x56A600 实证)
        if tp.startswith('vtbl_'):
            continue
        ann_key = '0x%08x' % addr  # [对抗复核修正] 构建侧(:4412)键为 :08x 小写——P-A5g 曾改 %08X 大写致查表永不命中(name覆盖/ann skip过滤/orig_type复活三处全灭, +5 C2040/C2371 实证)
        ann_info = ann.get(ann_key, {})
        if info.get('_synthesized'):
            # 债4 (2026-11-10): 合成条目原双路跳过 annotation——但 **name 覆盖**
            # 必须保留(合成名=IDA默认名,语义改名的引用改写靠 globals_map 同键——
            # 定义/引用名字分叉 = C2065)。仅 type/orig_type 维持合成(类型源律)。
            ann_info = {'name': ann_info.get('name', '')} if ann_info else {}
        # P-A5g (2026-11-09): annotation name 覆盖——与头链(phantom 段 L4009)同源。
        # 缺此覆盖 → cpp 定义名(off_5AE380) vs 头 extern 新名(g_pStr_Wa001_005AE380)
        # → C2371/链接断(globals 三链名字同步的最后一条)。
        if (ann_info or {}).get('name'):
            nm = ann_info['name']
        # [L-VAR 2026-11-11] 证据门控类型覆盖（与头链 :4059 同门同源）——
        # 头/定义两侧必须同源解析（W3），否则 extern int vs 定义 char[] = C2040。
        if (ann_info or {}).get('category') == 'ptr_table' or \
                (ann_info or {}).get('evidence_level') == 'use_site_majority':
            _t_lv = (ann_info or {}).get('orig_type') or (
                (ann_info or {}).get('type') if (ann_info or {}).get('type') not in ('skip', 'exclude') else None)
            if _t_lv:
                tp = _t_lv

        if not nm or not tp:
            continue
        # P-A18-gc-na: noreturn array 变体——`void (__noreturn *[6])()`
        _nt_arr_gc = re.match(r'^(\w+)\s*\(__noreturn\s*\*\s*\[(\d+)\]\)\s*\(\)', tp)
        if _nt_arr_gc:
            tp = '%s (*%s[%s])()' % (_nt_arr_gc.group(1), nm, _nt_arr_gc.group(2))
            nm = ''
        # P-A18-gc: fn-ptr 类型归一——`int (__cdecl *)(ARGS)` → `int (*NAME)(ARGS)`
        if re.search(r'\(\s*(?:__cdecl\s+|__noreturn\s+)*\*\s*\)', tp):
            _ret_gc = re.match(r'^(.*?)\(\s*(?:__cdecl\s+|__noreturn\s+)*\*\s*\)', tp)
            _args_gc = re.search(r'\)\s*(\(.*\))\s*$', tp)
            _ret_gc_c = re.sub(r'\b(__noreturn|__cdecl)\b\s*', '', _ret_gc.group(1)).strip() if _ret_gc else 'int'
            _a_gc = _args_gc.group(1) if _args_gc else '()'
            tp = '%s (*%s)%s' % (_ret_gc_c, nm, _a_gc)
            nm = ''  # 名字已在 tp 中, 后续发射不再追加
            # fn-ptr 定义值: int 整数不可直接初始化 fn-ptr → 用 reinterpret_cast
            # (VC6: fn-ptr = int 是 C2440)——定义值来自 PE 数据, 用 union hack
            _fnptr_value_mode = True

        if '__stdcall' in tp and '*)' in tp:
            continue  # WinAPI GetProcAddress pointers: windows.h declares
        if tp in ('skip', 'exclude'):
            if nm not in _forced_names:
                continue
            # 复活型解析（W3 类型源律）：注解 orig_type（墓碑原类型）优先 →
            # 名字启发仅最后回退（pEnd/dword_C057EC 曾被 int 吞 void*/int[5] ⇒ C2664/C2109）
            tp = (ann_info or {}).get('orig_type') or _prefix_type(nm) or 'int'
            info = dict(info, type=tp)
        tp = _strip_source_volatile_scalar(tp)
        if _should_skip_global(addr, nm, tp, ann_info):
            continue
        if nm in _emitted_names:
            continue  # same name at another address: one definition wins
        _emitted_names.add(nm)
        # [compiler_init_global 2026-12-23] 源级动态初始化：globals.json `init` 字段
        # 把编译器生成的 _$E1 body + _$E2 thunk 对还原为 C++ 全局定义
        # （视图见 annotation_view.compiler_init_entries）。pragma 局部关内联 =
        # 在 /O2 /Ob2 下仍保留 5B jmp thunk（VC6 实验：/Ob2 会把 thunk 内联掉）。
        _init_expr = (ann_info or {}).get('init')
        if _init_expr:
            _im = _re.match(r'(.+?)((?:\[[^\]]*\])+)$', tp)
            if _im:
                _itp = '%s %s%s' % (_im.group(1).strip(), nm, _im.group(2))
            else:
                _itp = '%s %s' % (tp, nm)
            lines.append('#pragma inline_depth(0)')
            lines.append('#pragma auto_inline(off)')
            lines.append('extern %s = %s;' % (_itp, _init_expr))
            lines.append('#pragma auto_inline(on)')
            lines.append('#pragma inline_depth()')
            inc += 1
            continue
        # string globals: define from the exe bytes at the address
        if re.match(r'^a[A-Z]', nm) or tp.startswith('char['):
            s = _read_c_string(exe_data, addr)
            if s is not None:
                # `const` 必须与 globals.h 的 extern 声明**一致**：声明侧用注解的
                # 类型原样发（`extern const char X[];`），定义侧过去硬编码成
                # `char X[] = "..."` ⇒ C2373: redefinition; different type modifiers。
                # 实测 45 对不一致（globals.cpp 共 96 个错误）。
                # 判据与声明侧同源：都看注解类型是否带 const。
                _cq = 'const ' if tp.strip().startswith('const') else ''
                lines.append(f'extern {_cq}char {nm}[] = "{s}";')
                inc += 1
                continue
        if not _is_pod_type(tp.split('[')[0].strip()):
            # 2026-09-28 实测：非 POD 路径漏数组拆分 ⇒ `_DWORD[1] dword_X;` 语法错（C2143）
            # ——与下方 POD 路径（:3797）同款拆分对齐。
            _am = _re.match(r'(.+?)((?:\[[^\]]*\])+)$', tp)
            if _am:
                _cq9 = 'const ' if _am.group(1).strip().startswith('const') else ''
                # P-A9b: const 数组无初始化 = C2734(SrcStr 实证);非 const tentative
                # C++ 亦非法但 VC6 容忍——统一补 {0}(零填充=未初始化数据段语义)
                lines.append(('extern ' if _cq9 else '') + ('%s %s%s = {0};' % (_am.group(1).strip(), nm, _am.group(2)) if _cq9 else '%s %s%s;' % (_am.group(1).strip(), nm, _am.group(2))))
            else:
                # P-A9b-2: const 标量无初始化 = C2734(SrcStr/WCHAR 实证——
                # WCHAR 非 POD 走此分支,_am 不匹配标量形态)
                if tp.strip().startswith('const'):
                    lines.append(f'extern {tp} {nm} = {{0}};')
                else:
                    lines.append(f'{tp} {nm};')
            inc += 1
            continue

        # Determine initial value
        iv = None
        if addr in crt_iv:
            iv = '0x%X' % crt_iv[addr]
        elif exe_data:
            iv = _read_init_value(addr, tp, exe_data)

        # Apply to type
        m = _re.match(r'(.+?)((?:\[[^\]]*\])+)$', tp)
        if m:
            base_t = m.group(1).strip()
            arr_t = m.group(2)
            tp_out = f'{base_t} {nm}{arr_t}'
            if exe_data:
                _md = _re.match(r'^\[(\d+)\]$', arr_t)
                if _md:
                    _arr_iv = _read_init_array(addr, base_t, int(_md.group(1)), exe_data)
                    if _arr_iv:
                        iv = _arr_iv
            if iv:
                # [C2440 修 2026-10-19] 数组型全局的标量初值必须**花括号包裹**
                # 病灶：`float g_fHeuristicScale[8] = 1.0f;`（数组 + 标量）
                #   ⇒ C2440 'initializing' cannot convert from 'const float' to 'float [8]' ✗✗
                # 实测 globals.cpp 19 条同族（另 int[] = 0xAC0CAB00 等）。
                # 修法：`{v}`（元素0=已知初值；其余按 C 规则零填充，
                #   与未初始化数据段语义一致 —— 不编造未知元素值 ✓）
                lines.append(f'extern {tp_out} = {{{iv}}};')
            else:
                lines.append(f'extern {tp_out} = {{0}};')
        else:
            tp_out = f'{tp} {nm}'
            if iv:
                # fn-ptr: int 初值需要 reinterpret——VC6 C2440
                if '(*' in tp and ')' in tp:
                    # cast 用完整声明类型: `int (*)(ARGS)` → `((int (*)(ARGS))(iv))`
                    # 提取: 返回类型 + (*) + args
                    _mret = re.match(r'^(.*?)\(\s*(?:__cdecl\s+|__noreturn\s+)*\*(?:\s*\w+)?\s*\)\s*(\(.*\))?$', tp)
                    if _mret:
                        _rt = re.sub(r'\b(__noreturn|__cdecl)\b\s*', '', _mret.group(1)).strip() or 'int'
                        _ar = _mret.group(2) or '()'
                        lines.append(f'extern {tp_out} = ({_rt}(*){_ar})({iv});')
                    else:
                        lines.append(f'extern {tp_out} = (void(*)())({iv});')
                else:
                    lines.append(f'extern {tp_out} = {iv};')
            else:
                lines.append(f'extern {tp_out} = {{0}};')
        inc += 1
    
    lines.append('')
    lines.extend(render_vfptr_static_defs())
    out_path = OUTPUT_DIR / "globals.cpp"
    out_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print("  Globals: %d in globals.cpp" % inc)
    lines.append(f'// {inc} globals defined')
    out_path = OUTPUT_DIR / "globals.cpp"
    out_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print("  Globals: %d in globals.cpp" % inc)

    # [P3b 2026-11-24·用户批准重设计] scalar_typedefs.h 唯一内容 =
    #   type_aliases.json 显式别名(POD 扫描/_POD_TYPEDEFS 增量通道退役)。
    #   产出恒定 = 别名表条目数, 回归可断言。枚举让位/真定义过滤等粘合剂全废
    #   (registry 保证枚举名不入别名表——N16 门强制)。
    _std_path = OUTPUT_DIR / "scalar_typedefs.h"
    _reg_g = get_type_registry()
    with open(_std_path, 'w', encoding='utf-8') as _f:
        _f.write('#pragma once\n')
        _f.write('// Explicit scalar aliases — single channel: data/annotations/type_aliases.json\n')
        _f.write('// (POD scan heuristic retired 2026-11-24; N16 gate enforces base+evidence)\n')
        _f.write('#include "pal3/ida_defs.h"\n')
        for _an in sorted(_reg_g.aliases):
            _ae = _reg_g.aliases[_an]
            _f.write('typedef %s %s;\n' % (_ae.get('base', 'int'), _an))
    print("  Scalar typedefs: %d (type_aliases.json 显式别名唯一通道)" % len(_reg_g.aliases))


_SDK_UNION_DEF_TEXT = None


def is_synthetic_inline_type(cls_name):
    """[#555] 合成内联类型：`_inline_*` 基名或 `Cls::$hash` 变体。

    这类类型不是独立编译单元，声明统一进 `_ns_udts.h`（提升发射）。
    """
    return bool(cls_name) and (
        cls_name.startswith('_inline_') or '::$' in cls_name)


def _sdk_defines_union(type_name):
    """include/ 下 SDK 手写头是否已定义同名 union（#477）。"""
    global _SDK_UNION_DEF_TEXT
    if not type_name:
        return False
    if _SDK_UNION_DEF_TEXT is None:
        parts = []
        for p in (PROJECT_ROOT / 'include').rglob('*.h'):
            try:
                parts.append(p.read_text(encoding='utf-8', errors='ignore'))
            except Exception:
                continue
        _SDK_UNION_DEF_TEXT = '\n'.join(parts)
    return re.search(r'\bunion\s+%s\b' % re.escape(type_name), _SDK_UNION_DEF_TEXT) is not None


def run_header_generation():
    main()

if __name__ == '__main__':
    main()
