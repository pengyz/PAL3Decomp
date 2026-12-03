#!/usr/bin/env python3
"""census_struct_holes.py — 结构体空洞普查（W2 字段普查目标面，常备审计器）。

用户裁定（2026-11-25）：
  1. **对齐 pad 是默认**：VC6 编译器在成员间自动插的对齐填充不是空洞，
     不需要手动 _gap_ 填充，也不计入普查目标面。空洞 = 超出自然对齐
     填充的溢出部分（自然对齐语义实测与字面"4B 对齐"读法总差仅 4B——
     对抗复核 2026-11-25 #10 定谳）。
  2. **无名字豁免**：dword_/byte_/unk_ 型成员照常计入覆盖面——它们正是
     语义化欠账，不是豁免对象。（"豁免"仅指语义词+序号后缀名
     （m_pSubTab1 / m_btnPar2 / tab1 形，约 300 员）在伪语义分类时算
     语义名——那是分类器判定规则，与本普查无关。）

空洞判据（v3，含对抗复核四修）：
  - 成员间 gap = next.offset - prev_end；自然 pad = 对齐 next 成员所需
    字节数（VC6: char 族 1 / short 族 2 / 其余含指针 4 / double·__int64 8）；
    hole = gap - pad（仅溢出计洞，区间起点 = prev_end + pad）。
  - 尾洞 = 最后覆盖末端 → binary_size；先扣 struct 自身对齐取整
    （**含 bases 对齐**——gbSnow 案：基类 double 成员抬派生类对齐到 8）。
  - **已知拼写表**：Win32 ABI 定尺寸拼写（tagRECT16/tagPOINT8/_GUID16/
    ULONG 等）直接解析——GRPinput ULONG[270] 案 154 成员 16KB 伪洞根源。
  - **offset 闭合兜底**：类型仍不可估的成员用下一已知成员偏移闭合作业
    面积（注解偏移=真值，非猜测）；成员记入 meta.unresolved（欠账可见）。
  - **vptr 槽**：有 vtables 注解（多态确证）的类 [0,4) 是 vptr 槽不计洞。
  - bases 基类子对象区计覆盖；overlay 孪生（union 变体类）单列不计目标面。
  - 已注解 _gap_* 成员 = 显式填充声明，计入覆盖。

用法:
  python3 tools/census_struct_holes.py                 # 全量普查
  python3 tools/census_struct_holes.py --class RoleSystem
输出: data/status/struct_holes_20261125.json（≥4B 洞才入清单；含 _meta）
"""
import json
import re
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRUCT_DIR = os.path.join(ROOT, 'data', 'annotations', 'structs')
OUT_PATH = os.path.join(ROOT, 'data', 'status', 'struct_holes_20261125.json')

# ---- VC6 类型尺寸/对齐（#pragma pack 默认 8，32 位指针/整型 4B） ----
_SIZE1 = {'char', 'signed char', 'unsigned char', 'int8', 'uint8', 'bool',
          'BYTE', '_BYTE', 'unchar', 'boolean', 'UINT8', 'BOOLEAN'}
_SIZE2 = {'short', 'unsigned short', '__int16', 'WORD', '_WORD', 'wchar_t',
          'int16', 'uint16', 'ATOM'}
_SIZE8 = {'__int64', 'unsigned __int64', 'double', 'LONGLONG', 'ULONGLONG',
          '_QWORD', 'long double'}
# 4B 定尺寸拼写：Win32 ABI 固定别名（ULONG 案对抗复核 #2）
_SIZE4 = {'int', 'unsigned int', 'signed int', 'long', 'unsigned long',
          'signed long', 'int32', 'uint32', 'DWORD', '_DWORD', 'uint', 'UINT',
          'UINT32', 'ULONG', 'ULONG32', 'DWORD32', 'HANDLE', 'HMODULE',
          'HINSTANCE', 'HWND', 'HDC', 'HBITMAP', 'HRESULT', 'SCODE',
          'WPARAM', 'LPARAM', 'LRESULT', 'COLORREF', 'BOOL', 'FLOAT',
          'float', 'PVOID', 'LPVOID', 'LONG', 'ULONG_PTR', 'DWORD_PTR',
          'SIZE_T', 'SSIZE_T', 'ENUMTYPE'}
# Win32 ABI 定尺寸结构
_FIXED_STRUCT = {'tagRECT': 16, 'RECT': 16, '_GUID': 16, 'GUID': 16,
                 'IID': 16, 'CLSID': 16, 'tagPOINT': 8, 'POINT': 8,
                 'tagSIZE': 8, 'SIZE': 8, 'FILETIME': 8,
                 'LARGE_INTEGER': 8, 'ULARGE_INTEGER': 8}
# 枚举名数据源 = data/annotations/enums.json（禁前缀猜——tag* 是结构前缀
# 非枚举，v3 自伤案：'tag' 入枚举正则令 tagCPKTable 4×32768 → CPK 768KB 伪洞）
_ENUMS_PATH = os.path.join(ROOT, 'data', 'annotations', 'enums.json')
_ENUM_NAMES = None    # 惰性加载


def _enum_names():
    global _ENUM_NAMES
    if _ENUM_NAMES is None:
        names = set()
        try:
            d = json.load(open(_ENUMS_PATH, encoding='utf-8'))
            names.update(d.keys())
        except Exception:
            pass
        _ENUM_NAMES = names
    return _ENUM_NAMES

_ARRAY_RX = re.compile(r'\[\s*(0x[0-9a-fA-F]+|\d+)\s*\]\s*$')
_VARIANT_KEYS = ('union', 'variants', 'oneof')
_STRUCT_KEYS = ('struct', 'layout')


def _type_table():
    """名字 → binary_size（注解结构全量）。"""
    table = {}
    for f in glob.glob(os.path.join(STRUCT_DIR, '*.json')):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        bs = d.get('binary_size')
        name = d.get('name') or os.path.basename(f)[:-5]
        if isinstance(bs, int) and bs > 0:
            table[name] = bs
    return table


def _prim_size(t):
    if '*' in t:
        return 4
    base = t.strip()
    if base in _SIZE1:
        return 1
    if base in _SIZE2:
        return 2
    if base in _SIZE8:
        return 8
    if base in _SIZE4:
        return 4
    if base in _FIXED_STRUCT:
        return _FIXED_STRUCT[base]
    if base.startswith('enum ') or base in _enum_names():
        return 4                            # 枚举：enums.json 权威（禁前缀猜）
    return None


def _inline_struct_size(entries, table, stack):
    """{'struct':[{offset,name,type},...]} 内联布局尺寸（offset 精确闭合）。"""
    end = 0
    for e in entries:
        if not isinstance(e, dict):
            continue
        off = e.get('offset', 0) or 0
        n = type_size(e.get('type'), table, stack)
        if n is None:
            return None
        end = max(end, int(off) + n)
    return end if end else None


def type_size(t, table, stack=()):
    """注解类型表达式 → 字节数。None = 不可估（调用方走 offset 闭合兜底）。"""
    if isinstance(t, dict):
        for k in _VARIANT_KEYS:
            if k in t:
                sizes = [type_size(v.get('type'), table, stack + ('U',))
                         for v in t[k] if isinstance(v, dict)]
                sizes = [s for s in sizes if s is not None]
                return max(sizes) if sizes else None
        for k in _STRUCT_KEYS:
            if k in t:
                return _inline_struct_size(t[k], table, stack + ('S',))
        if 'type' in t:                       # 嵌套包装
            return type_size(t['type'], table, stack)
        return None
    if not isinstance(t, str):
        return None
    t = t.strip()
    m = _ARRAY_RX.search(t)
    if m:
        n = int(m.group(1), 0)
        base = t[:m.start()].strip()
        el = type_size(base, table, stack)
        return el * n if el is not None else None
    p = _prim_size(t)
    if p is not None:
        return p
    if t in table:
        if t in stack:
            return 4                          # 循环引用守卫
        return table[t]
    return None


def type_align(t, table, stack=()):
    """VC6 成员对齐：char 族 1 / short 族 2 / double·__int64 8 / 其余 4。
    数组继承元素对齐；注解结构取其成员+基类最大对齐（含循环守卫）。"""
    if t in stack:
        return 4
    if isinstance(t, dict):
        for k in _VARIANT_KEYS:
            if k in t:
                als = [type_align(v.get('type'), table, stack)
                       for v in t[k] if isinstance(v, dict)]
                als = [a for a in als if a]
                return max(als) if als else 4
        for k in _STRUCT_KEYS:
            if k in t:
                als = [type_align(e.get('type'), table, stack + (t,))
                       for e in t[k] if isinstance(e, dict)]
                als = [a for a in als if a]
                return max(als) if als else 4
        if 'type' in t:
            return type_align(t['type'], table, stack)
        return 4
    if not isinstance(t, str):
        return 4
    t = t.strip()
    m = _ARRAY_RX.search(t)
    if m:
        return type_align(t[:m.start()].strip(), table, stack)
    base = t.rstrip('*').strip()
    if '*' in t:
        return 4
    if base in _SIZE1:
        return 1
    if base in _SIZE2:
        return 2
    if base in _SIZE8:
        return 8
    if base in table:
        if base in stack:
            return 4
        sub = _load_struct(base)
        if sub is not None:
            al = 1
            for off, mem in _member_list(sub, table):
                a = type_align(mem.get('type'), table, stack + (base,))
                al = max(al, a)
            for b in sub.get('bases') or []:   # 基类对齐可抬派生类对齐
                al = max(al, type_align(b.get('name'), table,
                                        stack + (base,)))
            return al
    return 4


_STRUCT_CACHE = {}


def _load_struct(name):
    if name not in _STRUCT_CACHE:
        path = os.path.join(STRUCT_DIR, name + '.json')
        _STRUCT_CACHE[name] = json.load(open(path, encoding='utf-8')) \
            if os.path.exists(path) else False
    return _STRUCT_CACHE[name] or None


def _member_list(d, table):
    """known_members → [(offset, entry)] 排序。"""
    out = []
    for k, v in (d.get('known_members') or {}).items():
        try:
            off = int(k, 16) if isinstance(k, str) else int(k)
        except ValueError:
            continue
        if isinstance(v, dict):
            out.append((off, v))
    return sorted(out, key=lambda x: x[0])


def member_end(off, mem, table):
    """成员末端（None=类型不可估，由调用方 offset 闭合）。"""
    return type_size(mem.get('type'), table)


def _overlay_twins():
    """union 变体引用的类名集合——overlay 视图类，其全跨度字节由宿主
    union 兄弟成员覆盖（tagCpkAudioOvl 案例），不计入目标面。"""
    twins = set()
    for f in glob.glob(os.path.join(STRUCT_DIR, '*.json')):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        for _, mem in _member_list(d, {}):
            t = mem.get('type')
            if isinstance(t, dict):
                for k in _VARIANT_KEYS:
                    for v in t.get(k) or []:
                        if isinstance(v, dict) and isinstance(v.get('type'), str):
                            twins.add(v['type'].split('[')[0].strip())
    return twins


def census_class(d, table, only=None):
    """→ dict（holes=[[start,end,bytes],...] 对齐 pad 已扣除）或 None。

    覆盖面 = 成员区间 ∪ bases 基类子对象区间；未知类型成员用下一已知
    成员偏移闭合（注解偏移=真值），成员记入 unresolved。
    """
    name = d.get('name') or '?'
    if only and name != only:
        return None
    bs = d.get('binary_size')
    if not isinstance(bs, int) or bs <= 0:
        return None
    mems = _member_list(d, table)
    unresolved = []
    ivals = []
    for i, (off, mem) in enumerate(mems):
        n = member_end(off, mem, table)
        if n is None or n <= 0:
            # offset 闭合兜底：下一已知成员偏移（或 binary_size）
            nxt = mems[i + 1][0] if i + 1 < len(mems) else bs
            end = min(nxt, bs)
            unresolved.append('%s@%s %s' % (
                mem.get('name') or '?', hex(off), json.dumps(mem.get('type'))[:60]))
        else:
            end = off + n
        ivals.append((off, end, type_align(mem.get('type'), table)))
    n_base = 0
    base_aligns = []
    for b in d.get('bases') or []:
        bn, boff = b.get('name'), b.get('offset', 0)
        bsz = table.get(bn)
        if bsz:
            ivals.append((int(boff), int(boff) + bsz, 4))
            base_aligns.append(type_align(bn, table))
            n_base += 1
    # vptr 槽：多态确证（vtables 注解在册）类 [0,4) 不计洞
    has_vtable = bool(d.get('vtables'))
    holes = []
    if not ivals:
        holes.append(['0x0', hex(bs), bs])
    else:
        ivals.sort()
        prev_end = 0
        for off, end, align in ivals:
            if off > prev_end:
                pad = (align - (prev_end % align)) % align
                hole = off - prev_end - pad
                if hole > 0:
                    holes.append([hex(prev_end + pad), hex(off), hole])
            prev_end = max(prev_end, end)
        # 尾洞：先扣 struct 对齐取整（成员∪基类对齐最大值）
        aligns = base_aligns + [type_align(mem.get('type'), table)
                                for _, mem in mems]
        sa = max(aligns) if aligns else 4
        tail_pad = (sa - (prev_end % sa)) % sa
        if bs > prev_end + tail_pad:
            holes.append([hex(prev_end + tail_pad), hex(bs),
                          bs - prev_end - tail_pad])
    if has_vtable:                             # vptr 槽扣除
        holes = [h for h in holes
                 if not (h[0] in ('0x0', '0') and int(h[1], 16) == 4)]
    hb = sum(h[2] for h in holes)
    if not holes or hb < 4:
        return None
    r = {'cls': name, 'size': bs, 'members': len(mems), 'bases': n_base,
         'holes': holes, 'hole_bytes': hb, 'total_holes': len(holes)}
    if unresolved:
        r['unresolved_types'] = unresolved
    if has_vtable:
        r['vptr_slot_exempt'] = True
    return r


# ---- arena（不写表区）与真洞拆分（2026-11-29 #102） ----
# 判据（可复核，非写死类名）：
#   A1 洞位于类尾且 end==class.size？（或任何洞）——不单独作判据，仅作候选说明。
#   A2 对象级零填证据：decomp 语料中存在 `memset(this, 0, IMM)`，且
#      class_size <= IMM <= class_size*1.05 —— 即零初始化尺寸略大/等于
#      声明尺寸 ⇒ 声明外仍有被整体清零的保留区。
#   A3 洞区间内没有 `this + 0xNN` 形态的裸偏移写（写表/写成员会留下）。
#   同时满足 A2+A3 的洞 = arena；其余 = true（并记 reason；证据不足单列）。
DECOMP_DIR = os.path.join(ROOT, 'asm', 'pal3', 'decomp')
ARENA_REG_PATH = os.path.join(ROOT, 'data', 'status',
                              'struct_holes_arena_registry_20261129.json')
_OBJ_ZERO = re.compile(
    r'memset\(\s*&?this\s*,\s*0\s*,\s*(0x[0-9a-fA-F]+|\d+)u?\s*\)')
_RAW_WRITE = re.compile(r'this\s*\+\s*0x([0-9a-fA-F]+)')
# A3 扩展（2026-11-29 rev4，#102 返工）：变量/指针步长的表写也要认。
# 证据形态（asm/pal3/decomp 原文）：
#   v8 = (char *)this + 2632 * v5;            ← 对象数组步进
#   (char *)this + 60 * nVal;                 ← 变量步长
#   *((_DWORD *)v2 + 43) = 2;                 ← v2 来自 this 的步进指针
#   memset(v2 + 184, 0, 0xA00u);              ← 指针 + 常量写
_STRIDE_BASE = re.compile(
    r'\(\s*char\s*\*\s*\)\s*this\s*\+\s*'
    r'(?:(?P<base>0x[0-9a-fA-F]+|[0-9]+)\s*\+\s*)?'
    r'(?:(?P<k>0x[0-9a-fA-F]+|[0-9]+)\s*\*)?\s*[A-Za-z_]')
_STRIDE_GENERIC = [
    re.compile(r'\(\s*char\s*\*\s*\)\s*this\s*\+'),
    re.compile(r'memset\(\s*[A-Za-z_]\w*\s*\+\s*(0x[0-9a-fA-F]+)\s*,'),
    re.compile(r'\*\s*\(\s*\(\s*[A-Za-z_][A-Za-z0-9_ ]*\*\s*\)\s*[A-Za-z_]\w*\s*\+\s*[0-9]+\s*\)\s*='),
]
_decomp_idx = None


def _decomp_files(cls):
    global _decomp_idx
    if _decomp_idx is None:
        _decomp_idx = {}
        for p in glob.glob(os.path.join(DECOMP_DIR, '*.json')):
            b = os.path.basename(p)
            _decomp_idx.setdefault(b.split('_')[0], []).append(p)
    return _decomp_idx.get(cls, [])


def classify_holes(r):
    """逐洞三态：{'arena': [...], 'true': [...]} 并附证据。

    true 里 reason ∈ {'no_object_zero_fill', 'raw_offset_write',
    'no_decomp_entry'}；证据不足按 true 保守计（checklist：不足不算 arena）。
    """
    cls, size = r['cls'], r['size']
    files = _decomp_files(cls)
    fills = []          # (imm, call_text, file)
    raw_offs = []       # (off, file)
    stride_hits = []    # (snippet, file)
    for p in files:
        try:
            j = json.load(open(p, encoding='utf-8'))
        except Exception:
            continue
        c = j.get('decompiled_c') or ''
        for m in _OBJ_ZERO.finditer(c):
            try:
                imm = int(m.group(1), 0)
            except ValueError:
                continue
            fills.append((imm, m.group(0), os.path.basename(p)))
        for m in _RAW_WRITE.finditer(c):
            try:
                raw_offs.append((int(m.group(1), 16), os.path.basename(p)))
            except ValueError:
                pass
        for m in _STRIDE_BASE.finditer(c):
            # 带常量基址/步长的形态：给出保守覆盖区间（索引按 0..255 估）
            k = int(m.group('k'), 0) if m.group('k') else None
            base = int(m.group('base'), 0) if m.group('base') else 0
            hi = base + (k * 255 if k else 0) + 4
            i = max(0, m.start() - 40)
            stride_hits.append((base, hi, os.path.basename(p),
                                c[i:m.end() + 40].replace('\n', ' ')[:180]))
        if not stride_hits:
            for pat in _STRIDE_GENERIC:
                m = pat.search(c)
                if m:
                    i = max(0, m.start() - 40)
                    stride_hits.append((0, None, os.path.basename(p),
                                        c[i:m.end() + 40].replace('\n', ' ')[:180]))
                    break
    oversize = any(imm > int(size * 1.05) for imm, _, _ in fills)
    eq_size = any(imm == size for imm, _, _ in fills)
    obj_fill = None
    for imm, call, f in fills:
        # 必须是「对象级零初始化且略超出声明尺寸」，且覆盖某个尾洞
        # （end==size）。仅等于/小于 size 的 ctor 清零不算证据。
        if size < imm <= int(size * 1.05):
            tails = [h for h in r['holes'] if int(h[1], 16) == size]
            if any(imm >= int(h[1], 16) for h in tails):
                obj_fill = (imm, call, f)
                break
    arena, true = [], []
    for h in r['holes']:
        s, e, b = int(h[0], 16), int(h[1], 16), h[2]
        row = {'start': h[0], 'end': h[1], 'bytes': b}
        if not files:
            row.update(kind='true', reason='no_decomp_entry')
            true.append(row)
            continue
        raw_in = [(o, f) for o, f in raw_offs if s <= o < e]
        if raw_in:
            row.update(kind='true', reason='raw_offset_write',
                       evidence=[{'file': f, 'offset': hex(o)} for o, f in raw_in])
            true.append(row)
            continue
        ov = [h for h in stride_hits
              if h[1] is None or (s < h[1] and e > h[0])]
        if ov:
            # 变量/指针步长写：不能证明洞区间「无写入」，按真洞计（保守）。
            direct = [h for h in ov if h[1] is not None]
            row.update(kind='true',
                       reason=('variable_stride_write' if direct
                               else 'class_has_stride_write(保守)'),
                       evidence=[{'file': h[2], 'range': [hex(h[0]), hex(h[1])]
                                  if h[1] is not None else 'class-level',
                                  'snippet': h[3]} for h in ov[:3]])
            true.append(row)
            continue
        if obj_fill is None or obj_fill[0] < e:
            if oversize:
                reason = 'oversize_zero_fill(>1.05x,声明不足)'
            elif eq_size:
                reason = 'object_zero_fill_equals_declared_size'
            elif fills:
                reason = 'zero_fill_not_covering_tail'
            else:
                reason = 'no_object_zero_fill'
            row.update(kind='true', reason=reason)
            true.append(row)
            continue
        imm, call, f = obj_fill
        all_files = sorted({fp for i, _, fp in fills if size <= i <= int(size * 1.05)})
        row.update(kind='arena', evidence={
            'memset': call, 'imm': imm, 'class_size': size,
            'decomp_files': all_files})
        arena.append(row)
    return {'arena': arena, 'true': true}


def split_and_registry(results, total_hb):
    """逐洞三态拆分并写 registry；返回 reg dict。"""
    arena_bytes = true_bytes = 0
    arena_n = true_n = 0
    arena_classes = []
    for r in results:
        c = classify_holes(r)
        r['holes_split'] = c
        ab = sum(h['bytes'] for h in c['arena'])
        tb = sum(h['bytes'] for h in c['true'])
        r['arena_bytes'], r['true_bytes'] = ab, tb
        arena_bytes += ab
        true_bytes += tb
        arena_n += len(c['arena'])
        true_n += len(c['true'])
        if ab:
            arena_classes.append(r['cls'])
    reg = {
        '_meta': {
            'rule': ('arena=尾部洞(end==size)被对象级零初始化覆盖：decomp 语料中'
                     '存在 memset(this,0,IMM) 且 class_size<IMM<=class_size*1.05，'
                     '并覆盖某个尾洞；且洞区间没有任何写入证据（this+0xNN 裸偏移、'
                     '(char*)this+N*expr 变量步长、指针派生写 memset(p+N)、'
                     '间址 *((T*)p+k)=）。其余计 true（no_object_zero_fill/'
                     'raw_offset_write/variable_stride_write/no_decomp_entry；'
                     '证据不足不冒充 arena）'),
            'generated_by': 'tools/census_struct_holes.py',
            'inputs': {'structs': 'data/annotations/structs/*.json',
                       'decomp': 'asm/pal3/decomp/*.json'},
            'total_hole_bytes': total_hb,
            'arena_holes_bytes': arena_bytes,
            'true_holes_bytes': true_bytes,
            'arena_holes': arena_n, 'true_holes': true_n,
            'arena_classes': arena_classes,
            'classes_with_holes': len(results),
            'consistency': ('true+arena==total'
                            if true_bytes + arena_bytes == total_hb else 'MISMATCH'),
        },
        'classes': [{'cls': r['cls'], 'size': r['size'],
                     'hole_bytes': r['hole_bytes'],
                     'arena_bytes': r['arena_bytes'],
                     'true_bytes': r['true_bytes'],
                     'holes': r['holes_split']['arena'] + r['holes_split']['true']}
                    for r in results],
    }
    os.makedirs(os.path.dirname(ARENA_REG_PATH), exist_ok=True)
    json.dump(reg, open(ARENA_REG_PATH, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('[arena split] arena=%d处/%dB/%d类 | true=%d处/%dB | 合计=%dB (%s)' % (
        arena_n, arena_bytes, len(arena_classes), true_n, true_bytes, total_hb,
        reg['_meta']['consistency']))
    if arena_classes:
        print('[arena classes] ' + ', '.join(arena_classes))
    print('-> %s' % ARENA_REG_PATH)
    return reg


def main():
    only = None
    if '-h' in sys.argv or '--help' in sys.argv:
        # 真 help：绝不触发全量重算/覆盖 census（2026-11-29 rev4，#102 返工）。
        print('usage: python3 tools/census_struct_holes.py '
              '[--split-only] [--class NAME]')
        print('  --split-only  只读 data/status/struct_holes_20261125.json 做 '
              'arena/true 拆分，不重算、不覆盖')
        print('  --class NAME  只普查一个类')
        print('  (默认)        全量重算并覆盖 data/status/struct_holes_20261125.json')
        return
    if '--split-only' in sys.argv:
        # 只对既有 census 做 arena/true 拆分（不重算、不改写 holes JSON）。
        # 用于基线冻结时：拆的是 11-25 口径，避免注解树漂移污染拆分口径。
        base = json.load(open(OUT_PATH, encoding='utf-8'))
        results = base['classes']
        total_hb = base['_meta']['total_hole_bytes']
        reg = split_and_registry(results, total_hb)
        print('split-only: %d classes / total %dB' % (len(results), total_hb))
        return
    if '--class' in sys.argv:
        only = sys.argv[sys.argv.index('--class') + 1]
    table = _type_table()
    twin_names = _overlay_twins()
    results = []
    for f in sorted(glob.glob(os.path.join(STRUCT_DIR, '*.json'))):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        r = census_class(d, table, only)
        if r:
            results.append(r)
    results.sort(key=lambda x: -x['hole_bytes'])
    twin_rows = [r for r in results if r['cls'] in twin_names]
    results = [r for r in results if r['cls'] not in twin_names]
    total_hb = sum(r['hole_bytes'] for r in results)
    reg = split_and_registry(results, total_hb)
    n_unresolved = sum(len(r.get('unresolved_types') or []) for r in results)
    n_vptr = sum(1 for r in results if r.get('vptr_slot_exempt'))
    out = {'_meta': {
        'rule': 'v3 对齐感知+四修：成员间/尾部 pad（VC6 char1/short2/其余4/'
                'double8）扣除后仅溢出计洞；尾部对齐含 bases；Win32 定尺寸'
                '拼写表；未知类型 offset 闭合兜底（unresolved 记账）；多态'
                '确证类 vptr 槽 [0,4) 豁免；无名字豁免；overlay 孪生单列',
        'classes_with_holes': len(results),
        'total_hole_bytes': total_hb,
        'total_holes': sum(r['total_holes'] for r in results),
        'unresolved_type_members': n_unresolved,
        'vptr_exempt_classes': n_vptr,
        'overlay_twin_bytes': sum(r['hole_bytes'] for r in twin_rows),
        'overlay_twins': [r['cls'] for r in twin_rows],
    }}
    out.update({'classes': results})
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    json.dump(out, open(OUT_PATH, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('-> %s' % OUT_PATH)
    print('含洞类 %d | 总空洞 %d 处 | %d KB (%.2f MB) | unresolved=%d vptr豁免=%d' % (
        len(results), out['_meta']['total_holes'],
        total_hb // 1024, total_hb / 1048576, n_unresolved, n_vptr))
    if twin_rows:
        print('overlay 孪生(单列): %s = %d KB' % (
            ','.join(r['cls'] for r in twin_rows),
            out['_meta']['overlay_twin_bytes'] // 1024))
    for r in results[:20]:
        print('  %-24s size=%-9d holes=%-3d %6d KB%s' % (
            r['cls'], r['size'], r['total_holes'], r['hole_bytes'] // 1024,
            ' (unresolved:%d)' % len(r['unresolved_types'])
            if r.get('unresolved_types') else ''))


if __name__ == '__main__':
    main()


# ---------------------------------------------------------------------------
# [2026-12-03 #351] 注解-only 结构洞扫描（check_annotations 的 [Holes] 段复用本函数）
# 口径（Human 拍板 B）：只读 structs/*.json 的 known_members+binary_size（缺则
# ida_structs.size 兜底并标 size_source），不读 asm/pal3/decomp。三类计数，不做语义分类。
# ---------------------------------------------------------------------------
import re as _re_351


def _merge_intervals_351(intervals):
    out = []
    for s0, e0 in sorted(intervals):
        if e0 <= s0:
            continue
        if out and s0 <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e0)
        else:
            out.append([s0, e0])
    return out


def _ida_sizes_351(ida_path=None):
    path = ida_path or os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), 'asm', 'pal3', 'ida_structs.json')
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception:
        return {}
    return {k: v['size'] for k, v in d.items()
            if isinstance(v, dict) and isinstance(v.get('size'), int)}


def scan_annotation_holes_class(d, table, ida_sizes=None):
    """单个 struct：三类计数。返回 None（无 known_members）。"""
    cls = d.get('class_name') or d.get('name')
    members = _member_list(d, table)
    if not members:
        return None
    size = d.get('binary_size')
    source = 'binary_size'
    if not isinstance(size, int):
        size = (ida_sizes or {}).get(cls)
        source = 'ida_structs' if isinstance(size, int) else 'unknown'
    if not isinstance(size, int) or size <= 0:
        return {'cls': cls, 'size': None, 'size_source': 'unknown',
                'uncovered_bytes': None, 'tail_padding': None,
                'uncovered_interior': 0, 'interior_bytes': 0, 'holes': [],
                'members': len(members)}
    covered = []
    for off, mem in members:
        _sz = member_end(off, mem, table)
        end = off + _sz if isinstance(_sz, int) else None
        if isinstance(end, int) and end > off:
            covered.append([off, min(end, size)])
    covered = _merge_intervals_351(covered)
    uncovered = max(0, size - sum(e - s0 for s0, e in covered))
    last_end = covered[-1][1] if covered else 0
    align = 4
    for _, mem in members:
        try:
            a = type_align(mem.get('type'), table)
        except Exception:
            a = 1
        if isinstance(a, int) and a > align:
            align = a
    tail_pad = min(uncovered, (align - (last_end % align)) % align) if last_end else 0
    holes, cur = [], 0
    for s0, e0 in covered:
        if s0 > cur and s0 < last_end:
            holes.append((cur, min(s0, size)))
        cur = max(cur, e0)
    holes = [(a, b) for a, b in holes if b > a]
    return {'cls': cls, 'size': size, 'size_source': source,
            'uncovered_bytes': uncovered, 'tail_padding': tail_pad,
            'uncovered_interior': len(holes), 'interior_bytes': sum(b - a for a, b in holes),
            'holes': holes, 'members': len(members)}


def scan_annotation_holes(structs_dir=None, ida_path=None, only=None):
    """全库注解-only 扫描；返回 {'classes':[...], 'summary':{...}}。"""
    structs_dir = structs_dir or os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), 'data', 'annotations', 'structs')
    table = _type_table()
    ida_sizes = _ida_sizes_351(ida_path)
    rows = []
    for fn in sorted(os.listdir(structs_dir)):
        if not fn.endswith('.json'):
            continue
        try:
            d = json.load(open(os.path.join(structs_dir, fn), encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        cls = d.get('class_name') or d.get('name') or fn[:-5]
        if only and cls != only:
            continue
        r = scan_annotation_holes_class(d, table, ida_sizes)
        if r:
            rows.append(r)
    rows.sort(key=lambda r: (-(r.get('uncovered_bytes') or 0), r['cls']))
    summary = {
        'classes': len(rows),
        'uncovered_bytes': sum(r.get('uncovered_bytes') or 0 for r in rows),
        'tail_padding': sum(r.get('tail_padding') or 0 for r in rows),
        'uncovered_interior': sum(r.get('uncovered_interior') or 0 for r in rows),
        'interior_bytes': sum(r.get('interior_bytes') or 0 for r in rows),
        'size_unknown': sum(1 for r in rows if r.get('size') is None),
        'size_source_ida': sum(1 for r in rows if r.get('size_source') == 'ida_structs'),
    }
    return {'classes': rows, 'summary': summary}
