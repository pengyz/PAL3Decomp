#!/usr/bin/env python3
"""按根因类型扫描 partial 函数的结构性字节缺口（参数数量 / 字段偏移 / 缺字段等）。

目标：不是按 n_diff 盲扫，而是把 `s4_diff_detail.json` 里的原/编译函数字节
双边反汇编、指令对齐，把每个差异归因到可检验的类别：

- param_count      : `ret imm` 不同（被调方清栈字节数不同 ⇒ 栈参数量/调用约定不一致），
                     并对照注解 sig_model 的预期栈字节数
- field_offset     : 同一基址/索引/尺寸的内存操作数，位移不同（字段偏移漂移）
- field_missing    : 成员访问一侧变成绝对地址（常见 `[0]`），注解字段/全局缺失
- field_width      : 内存操作数宽度不同（dword/qword），字段/全局类型宽度不符
- stack_frame      : esp/ebp 基址的内存位移不同（栈帧/参数槽位移）
- global_symbol    : 立即数/绝对内存引用差异涉及已知全局/常量地址
- branch_signedness: 条件跳转 signed/unsigned 对（jl/jb 等），类型符号性差异
- tail_flow        : 函数尾控制流不一致（一侧 ret/尾跳，另一侧非终止指令）
- call_boundary    : 调用/跳转 thunk、IAT 边界等
- branch_condition : 同族条件跳转语义不同（je/jbe 等），非 signedness 对
- register_choice / encoding_order / constant_imm / operand_shape / instruction_flow
                   : 非结构性或暂不可归因差异（仍保留，供对抗复核）
- truncated / length_longer / incomplete_tail
                   : 编译体窗口长度/反汇编完整性（length_longer = 编译体长于原函数窗口）

候选分层：
- clean   : 存在结构类别证据，且没有噪声/截断/不完整尾指令、compiled_len==size、
            n_diff<=--max-candidate-diff。这是可进入候选批的清单。
- noisy   : 有结构类别证据但混有噪声或长度异常，列入 JSON 供对抗复核，不进候选批。

只读分析，不修改任何注解/源码/基线；输出 JSON 与按类别汇总的候选清单。
"""
from __future__ import annotations

import argparse
import collections
import difflib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DETAIL = ROOT / 'data/status/s4_diff_detail.json'
DEFAULT_OUT = ROOT / 'data/status/byte_structural_gap_candidates.json'
DEFAULT_STRUCTS = ROOT / 'data/annotations/structs'
DEFAULT_FUNCTIONS = ROOT / 'data/annotations/functions.json'
DEFAULT_GLOBALS = ROOT / 'data/annotations/globals.json'
DEFAULT_LITERAL_POOL = ROOT / 'data/annotations/literal_pool.json'
DEFAULT_IDA_STRUCTS = ROOT / 'asm/pal3/ida_structs.json'

try:
    import capstone
    from capstone.x86 import X86_OP_IMM, X86_OP_MEM, X86_OP_REG
except Exception as _e:  # pragma: no cover
    raise SystemExit('capstone is required: %s' % _e)

JCC = {'je', 'jne', 'jl', 'jle', 'jg', 'jge', 'jb', 'jbe', 'ja', 'jae',
       'js', 'jns', 'jo', 'jno', 'jp', 'jnp'}
SIGNED_PAIRS = {}
for _a, _b in (('jl', 'jb'), ('jle', 'jbe'), ('jg', 'ja'), ('jge', 'jae')):
    SIGNED_PAIRS[_a] = _b
    SIGNED_PAIRS[_b] = _a

# category -> (中文说明, 优先级, 是否结构候选)
CATEGORIES = {
    'param_count': ('参数数量/调用约定（ret N）', 'high', True),
    'field_offset': ('字段偏移', 'high', True),
    'field_missing': ('字段/成员缺失（成员引用变绝对地址）', 'high', True),
    'field_width': ('字段/全局宽度', 'high', True),
    'stack_frame': ('栈帧/参数槽位移', 'medium', True),
    'global_symbol': ('全局/常量符号引用', 'medium', True),
    'branch_signedness': ('比较/条件跳转符号性', 'medium', True),
    'tail_flow': ('函数尾控制流不一致（剥除 nop/int3 后）', 'low', False),
    'call_boundary': ('调用/跳转边界（thunk/IAT）', 'excluded', False),
    'branch_condition': ('条件跳转条件不同（非符号性）', 'excluded', False),
    'register_choice': ('寄存器选择', 'excluded', False),
    'encoding_order': ('寻址编码顺序（语义等价）', 'excluded', False),
    'constant_imm': ('普通立即数', 'low', False),
    'operand_shape': ('操作数形状', 'low', False),
    'instruction_flow': ('指令流形状', 'low', False),
    'missing_instr': ('编译体缺少原指令', 'low', False),
    'extra_instr': ('编译体多出指令', 'low', False),
    'truncated': ('长度截断（编译体短于原函数）', 'excluded', False),
    'length_longer': ('编译体长于原函数（大小增长）', 'low', False),
    'window_truncated': ('输入窗口被截断（原/编译字节不完整）', 'excluded', False),
    'incomplete_tail': ('编译体反汇编尾部不完整（短函数异常）', 'excluded', False),
    'incomplete_orig': ('原函数反汇编尾部不完整', 'excluded', False),
    'other': ('其他', 'low', False),
}
STRUCTURAL_CATEGORIES = {k for k, v in CATEGORIES.items() if v[2]}
NOISE_CATEGORIES = {
    'truncated', 'window_truncated', 'incomplete_tail', 'incomplete_orig',
    'missing_instr', 'extra_instr', 'instruction_flow', 'operand_shape',
    'call_boundary', 'register_choice', 'encoding_order', 'constant_imm',
    'branch_condition', 'tail_flow', 'length_longer', 'other',
}
PRIO_ORDER = {'high': 0, 'medium': 1, 'low': 2, 'excluded': 3}
# root-cause 优先序：参数/字段结构差异优先于级联的栈帧/符号/尾流
PRIMARY_ORDER = {
    'param_count': 0, 'field_offset': 1, 'field_missing': 2, 'field_width': 3,
    'branch_signedness': 4, 'stack_frame': 5, 'global_symbol': 6,
    'tail_flow': 7,
}


def _load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError, json.JSONDecodeError):
        return default


def _va(value):
    if isinstance(value, int):
        return value
    if not isinstance(value, str) or not value:
        return None
    try:
        return int(value, 0)
    except ValueError:
        try:
            return int(value, 16)
        except ValueError:
            return None


def _strip_type(t):
    if not isinstance(t, str):
        return ''
    t = t.strip()
    t = re.sub(r'\b(const|volatile|struct|class|enum|typename)\b', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def _type_size(t, class_info):
    """Best-effort C type size for sig_model stack-byte expectation (None if unknown)."""
    if not isinstance(t, str) or not t.strip():
        return None
    s = _strip_type(t)
    # 数组/多维数组必须优先于指针判定：char *[8] 是 8 个指针 (32B)，不是 4B 指针。
    m = re.search(r'\[\s*(\d+)\s*\]\s*$', s)
    if m:
        base = _type_size(s[:m.start()].strip(), class_info)
        if base is None:
            return None
        return base * int(m.group(1))
    if '*' in s or '&' in s or re.search(r'\b(HANDLE|HWND|HDC|HMODULE|LPVOID|PVOID|DWORD|ULONG|UINT|LONG|size_t|intptr_t|uintptr_t|pointer)\b', s):
        return 4
    s = s.replace('unsigned ', 'unsigned ').strip()
    if s in ('void', 'VOID'):
        return 4  # MSVC void in a parameter slot is 4 bytes
    low = s.lower()
    if low in ('char', 'signed char', 'unsigned char', 'bool', '_BOOL', 'byte', 'int8_t', 'uint8_t'):
        return 1
    if low in ('short', 'unsigned short', 'wchar_t', 'int16_t', 'uint16_t'):
        return 2
    if low in ('int', 'unsigned int', 'long', 'unsigned long', 'float', 'int32_t', 'uint32_t'):
        return 4
    if low in ('double', '__int64', 'long long', 'unsigned __int64', 'unsigned long long', 'int64_t', 'uint64_t'):
        return 8
    # annotated struct/class size
    info = class_info.get(s)
    if isinstance(info, dict):
        bs = info.get('binary_size')
        if isinstance(bs, int) and bs > 0:
            return bs
        if isinstance(bs, str):
            v = _va(bs)
            if v:
                return v
    # common abbreviations
    if s.endswith('*') or s.endswith('&'):
        return 4
    return None


def load_annotations(structs_dir, functions_path, globals_path, literal_pool_path, ida_structs_path):
    class_info = {}
    va_methods = {}
    for p in sorted(Path(structs_dir).glob('*.json')):
        d = _load_json(p, None)
        if not isinstance(d, dict):
            continue
        cls = d.get('name') or p.stem
        class_info[cls] = d
        methods = d.get('methods') or {}
        if isinstance(methods, dict):
            items = list(methods.items())
        elif isinstance(methods, list):
            items = [(m.get('va') or m.get('address') or '', m) for m in methods if isinstance(m, dict)]
        else:
            items = []
        for k, m in items:
            if not isinstance(m, dict):
                continue
            v = _va(k)
            if v is None:
                v = _va(m.get('va') or m.get('address'))
            if v is not None:
                va_methods.setdefault(v, []).append({
                    'class': cls,
                    'method': m,
                    'key': k,
                    'name': m.get('name') or m.get('method') or '',
                })
    funcs = _load_json(functions_path, {})
    func_map = {}
    if isinstance(funcs, dict):
        for k, v in funcs.items():
            vv = _va(k)
            if vv is not None and isinstance(v, dict):
                func_map[vv] = v
                va_methods.setdefault(vv, []).append({
                    'class': None,
                    'method': v,
                    'key': k,
                    'name': v.get('name') or '',
                })
    globals_map = {}
    g = _load_json(globals_path, {})
    if isinstance(g, dict):
        for k, v in g.items():
            vv = _va(k)
            if vv is not None and isinstance(v, dict):
                globals_map[vv] = v
    ida = _load_json(ida_structs_path, {})
    if isinstance(ida, dict):
        for k, v in (ida.get('_globals') or {}).items():
            vv = _va(k)
            if vv is not None and isinstance(v, dict) and vv not in globals_map:
                globals_map[vv] = v
    pool = _load_json(literal_pool_path, {})
    entries = pool.get('entries') if isinstance(pool, dict) else None
    if isinstance(entries, dict):
        for k, v in entries.items():
            vv = _va(k)
            if vv is not None and vv not in globals_map:
                globals_map[vv] = v if isinstance(v, dict) else {'name': str(v)}
    return class_info, va_methods, func_map, globals_map


def _member_offset(key, member):
    if isinstance(member, dict):
        o = member.get('offset')
        if isinstance(o, int):
            return o
    if isinstance(key, str):
        try:
            return int(key, 0)
        except ValueError:
            try:
                return int(key, 16)
            except ValueError:
                return None
    return key if isinstance(key, int) else None


def flatten_members(cls, class_info, seen=None):
    if seen is None:
        seen = set()
    if cls in seen or cls not in class_info:
        return {}
    seen.add(cls)
    info = class_info[cls]
    out = {}
    bases = info.get('bases') or []
    if isinstance(bases, list):
        for b in bases:
            if isinstance(b, dict):
                bn = b.get('name')
                boff = b.get('offset') if isinstance(b.get('offset'), int) else 0
            elif isinstance(b, str):
                bn, boff = b, 0
            else:
                continue
            if bn in class_info:
                for off, m in flatten_members(bn, class_info, set(seen)).items():
                    out.setdefault(off + boff, m)
    km = info.get('known_members') or {}
    if isinstance(km, dict):
        for k, m in km.items():
            off = _member_offset(k, m)
            if isinstance(off, int):
                out[off] = m if isinstance(m, dict) else {'name': str(m)}
    return out


def resolve_function(item, va_methods, func_map, class_info):
    v = _va(item.get('va'))
    anns = va_methods.get(v, []) if v is not None else []
    # prefer structured method entries with sig_model / matching name
    ann = None
    if anns:
        def score(a):
            m = a['method']
            s = 0
            if isinstance(m.get('sig_model'), dict):
                s += 4
            if a.get('class'):
                s += 1
            nm = a.get('name') or ''
            if nm and nm in (item.get('name') or ''):
                s += 3
            return s
        ann = max(anns, key=score)
    owner = None
    method = None
    if ann:
        owner = ann.get('class')
        method = ann.get('method')
    if not owner and isinstance(item.get('name'), str) and '::' in item['name']:
        owner = item['name'].split('::', 1)[0]
    sig = method.get('sig_model') if isinstance(method, dict) else None
    if not isinstance(sig, dict) and v in func_map:
        sig = func_map[v].get('sig_model')
    members = flatten_members(owner, class_info) if owner else {}
    return {
        'owner_class': owner,
        'method_name': (method.get('name') if isinstance(method, dict) else None),
        'annotation_kind': 'struct_method' if (ann and ann.get('class')) else ('function' if ann else None),
        'sig_model': sig if isinstance(sig, dict) else None,
        'members': members,
    }


def expected_ret_bytes(sig_model, class_info):
    if not isinstance(sig_model, dict):
        return None
    cc = (sig_model.get('cc') or '').lower()
    if not cc:
        cc = 'cdecl'
    params = sig_model.get('params') or []
    if not isinstance(params, list):
        return None
    sizes = []
    for p in params:
        t = p.get('type') if isinstance(p, dict) else None
        sz = _type_size(t, class_info)
        if sz is None:
            return None
        sizes.append(sz)
    if cc in ('cdecl',):
        return 0
    if cc in ('thiscall', 'stdcall'):
        return sum(sizes)
    if cc == 'fastcall':
        # first two int-sized args in registers, rest cleaned by callee
        return sum(sizes[2:]) if len(sizes) >= 2 else 0
    return None


def _ins_operand(op, ins, reg_name):
    t = op.type
    if t == X86_OP_REG:
        return {'kind': 'reg', 'name': reg_name(op.reg), 'size': op.size}
    if t == X86_OP_IMM:
        val = int(op.imm) & 0xffffffff
        return {'kind': 'imm', 'value': val, 'size': op.size}
    if t == X86_OP_MEM:
        m = op.mem
        return {
            'kind': 'mem',
            'base': reg_name(m.base) if m.base else None,
            'index': reg_name(m.index) if m.index else None,
            'scale': int(m.scale) if m.index else 1,
            'disp': int(m.disp),
            'size': op.size,
        }
    return {'kind': 'other', 'type': int(t)}


def disasm(code):
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    out = []
    for ins in md.disasm(code, 0):
        ops = []
        reg_name = ins.reg_name
        for op in ins.operands:
            ops.append(_ins_operand(op, ins, reg_name))
        out.append({
            'addr': ins.address,
            'size': ins.size,
            'bytes': bytes(ins.bytes),
            'mnemonic': ins.mnemonic,
            'op_str': ins.op_str,
            'ops': ops,
            # capstone x86 引用位置（相对指令起始的字节偏移/长度），用于 reloc 掩码判定
            'disp_off': getattr(ins, 'disp_offset', 0) or 0,
            'disp_len': getattr(ins, 'disp_size', 0) or 0,
            'imm_off': getattr(ins, 'imm_offset', 0) or 0,
            'imm_len': getattr(ins, 'imm_size', 0) or 0,
        })
    return out


def _op_key(op):
    if op['kind'] == 'reg':
        return ('r', op['name'])
    if op['kind'] == 'imm':
        return ('i', op['value'])
    if op['kind'] == 'mem':
        return ('m', op['base'], op['index'], op['scale'], op['disp'], op['size'])
    return ('?', op.get('type'))


def _align_key(ins):
    # exact key: equal blocks are genuinely equal; different instructions land in replace blocks
    m = ins['mnemonic']
    if m in JCC:
        mk = 'jcc:' + m
    else:
        mk = m
    return (mk, tuple(_op_key(o) for o in ins['ops']))


def _overlaps(ins, diffs):
    a, b = ins['addr'], ins['addr'] + ins['size']
    return any(a <= d < b for d in diffs)


def _ret_imm(ins):
    if ins['mnemonic'] != 'ret':
        return None
    if ins['ops'] and ins['ops'][0].get('kind') == 'imm':
        return int(ins['ops'][0].get('value') or 0)
    return 0


def _swap_addr_equiv(a, b):
    if a['base'] is None or b['base'] is None:
        return False
    if a.get('index') is None or b.get('index') is None:
        return False
    if a['disp'] != b['disp'] or a['size'] != b['size']:
        return False
    if a.get('scale', 1) != 1 or b.get('scale', 1) != 1:
        return False
    return a['base'] == b['index'] and a['index'] == b['base']


def _lookup_member(members, disp):
    if not isinstance(members, dict):
        return None
    for off, m in members.items():
        if off == disp:
            if isinstance(m, dict):
                return {'offset': disp, 'name': m.get('name'), 'type': m.get('type')}
            return {'offset': disp, 'name': str(m), 'type': None}
    return None


def _lookup_global(globals_map, val):
    v = int(val)
    if v > 0x80000000:
        v2 = v - 0x100000000
        if v2 in globals_map:
            v = v2
    g = globals_map.get(v)
    if g is None:
        return None
    return {'va': '0x%08x' % (v & 0xffffffff), 'name': g.get('name'), 'type': g.get('type')}


def _reloc_hits(ins, off, ln, reloc_offsets):
    """指令内的 disp/imm 字节是否被 COFF 重定位覆盖（覆盖时 comp 字节是 0，不可比）。"""
    if not reloc_offsets or not ins or not ln:
        return False
    base = ins['addr'] + int(off or 0)
    return any((base + k) in reloc_offsets for k in range(int(ln)))


def classify_pair(a, b, diffs, meta, globals_map, reloc_offsets=None):
    """Return list of {category, detail} for one aligned instruction pair (a=orig, b=ours)."""
    out = []
    rel = reloc_offsets or set()

    def add(cat, detail):
        out.append({'category': cat, 'detail': detail})

    if a is None and b is None:
        return out
    if a is None:
        add('extra_instr', {'ours': '%s %s' % (b['mnemonic'], b['op_str'])})
        return out
    if b is None:
        add('missing_instr', {'orig': '%s %s' % (a['mnemonic'], a['op_str'])})
        return out

    ma, mb = a['mnemonic'], b['mnemonic']
    if ma != mb:
        if ma in JCC and mb in JCC:
            if SIGNED_PAIRS.get(ma) == mb:
                add('branch_signedness', {
                    'orig': '%s %s' % (ma, a['op_str']),
                    'ours': '%s %s' % (mb, b['op_str']),
                    'offset': a['addr'],
                })
            else:
                add('branch_condition', {
                    'orig': '%s %s' % (ma, a['op_str']),
                    'ours': '%s %s' % (mb, b['op_str']),
                    'offset': a['addr'],
                })
        elif (ma in ('jmp', 'call') or mb in ('jmp', 'call')):
            add('call_boundary', {'orig': '%s %s' % (ma, a['op_str']),
                                  'ours': '%s %s' % (mb, b['op_str']), 'offset': a['addr']})
        else:
            add('instruction_flow', {'orig': '%s %s' % (ma, a['op_str']),
                                     'ours': '%s %s' % (mb, b['op_str']), 'offset': a['addr']})
        return out

    # same mnemonic
    if ma == 'ret':
        oa, ob = _ret_imm(a), _ret_imm(b)
        if oa != ob:
            add('param_count', {'orig_ret': oa, 'ours_ret': ob, 'offset': a['addr'],
                                'orig': 'ret %s' % oa, 'ours': 'ret %s' % ob})
        return out

    ops_a, ops_b = a['ops'], b['ops']
    if len(ops_a) != len(ops_b):
        add('operand_shape', {'orig': '%s %s' % (ma, a['op_str']),
                              'ours': '%s %s' % (mb, b['op_str']), 'offset': a['addr']})
        return out

    for oa, ob in zip(ops_a, ops_b):
        if oa['kind'] != ob['kind']:
            add('operand_shape', {'orig': '%s %s' % (ma, a['op_str']),
                                  'ours': '%s %s' % (mb, b['op_str']), 'offset': a['addr']})
            continue
        if oa['kind'] == 'mem':
            ba, bb = oa.get('base'), ob.get('base')
            ia, ib = oa.get('index'), ob.get('index')
            sa, sb = oa.get('scale', 1), ob.get('scale', 1)
            da, db = oa.get('disp'), ob.get('disp')
            za, zb = oa.get('size'), ob.get('size')
            # reloc 站点是编译产物 .obj 的字节偏移；只有 comp 端才可能因未回填而变 0。
            # 原始二进制不会被 reloc 覆盖，不能把同一偏移的 orig 字节误当 reloc 字节。
            rel_a = False
            rel_b = _reloc_hits(b, b.get('disp_off'), b.get('disp_len'), rel)
            if za != zb:
                member = _lookup_member(meta.get('members'), da)
                add('field_width', {
                    'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                    'offset': a['addr'], 'orig_width': za, 'ours_width': zb,
                    'member': member, 'owner_class': meta.get('owner_class'),
                    'orig_reloc_disp': rel_a, 'ours_reloc_disp': rel_b,
                })
                continue
            # address equivalence: same address components but base/index order swapped
            if _swap_addr_equiv(oa, ob):
                add('encoding_order', {'orig': '%s %s' % (ma, a['op_str']),
                                       'ours': '%s %s' % (mb, b['op_str']), 'offset': a['addr']})
                continue
            if ba != bb or ia != ib or sa != sb:
                # 一侧为绝对地址、另一侧为寄存器基址：成员/基址丢失（不要求绝对侧 disp==0）
                if (ba is None) != (bb is None) or (ia is None) != (ib is None):
                    reg_side_is_orig = ba is not None or ia is not None
                    member_disp = da if reg_side_is_orig else db
                    member = _lookup_member(meta.get('members'), member_disp)
                    add('field_missing', {
                        'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                        'offset': a['addr'], 'orig_disp': da, 'ours_disp': db,
                        'member': member, 'owner_class': meta.get('owner_class'),
                        'orig_reloc_disp': rel_a, 'ours_reloc_disp': rel_b,
                    })
                else:
                    # base/index 名称都非空但不同（含 scale）→ 寄存器选择/寻址形状
                    add('register_choice', {
                        'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                        'offset': a['addr'], 'orig_base': ba, 'ours_base': bb,
                        'orig_index': ia, 'ours_index': ib,
                    })
                continue
            if da != db:
                if rel_a or rel_b:
                    # 重定位覆盖的 disp 差异（通常是 0 vs 目标地址）不算结构缺口
                    continue
                if ba in ('esp', 'ebp') or ia in ('esp', 'ebp'):
                    add('stack_frame', {
                        'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                        'offset': a['addr'], 'orig_disp': da, 'ours_disp': db,
                    })
                elif ba is None and ia is None:
                    g = _lookup_global(globals_map, da) or _lookup_global(globals_map, db)
                    if g is not None:
                        add('global_symbol', {
                            'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                            'offset': a['addr'], 'globals': g,
                        })
                    else:
                        add('constant_imm', {
                            'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                            'offset': a['addr'], 'orig_disp': da, 'ours_disp': db,
                        })
                else:
                    member_a = _lookup_member(meta.get('members'), da)
                    member_b = _lookup_member(meta.get('members'), db)
                    add('field_offset', {
                        'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                        'offset': a['addr'], 'orig_disp': da, 'ours_disp': db,
                        'delta': (db - da) if isinstance(da, int) and isinstance(db, int) else None,
                        'member_at_orig': member_a, 'member_at_ours': member_b,
                        'owner_class': meta.get('owner_class'),
                    })
                continue
            # disp equal, base/index same; nothing left (operand key equality)
        elif oa['kind'] == 'imm':
            va, vb = oa.get('value'), ob.get('value')
            if va != vb:
                if ma in ('call', 'jmp') or ma in JCC:
                    # direct branch/call target is relocation-covered (don't-care in L1);
                    # jcc 相对目标随代码长度变化，不是独立根因
                    continue
                if _reloc_hits(b, b.get('imm_off'), b.get('imm_len'), rel):
                    # 重定位覆盖的编译端立即数（comp 端为 0）不可比；orig 端不按 reloc 掩码
                    continue
                g = _lookup_global(globals_map, va) or _lookup_global(globals_map, vb)
                if g is not None:
                    add('global_symbol', {
                        'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                        'offset': a['addr'], 'globals': g, 'orig_imm': va, 'ours_imm': vb,
                    })
                else:
                    add('constant_imm', {
                        'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                        'offset': a['addr'], 'orig_imm': va, 'ours_imm': vb,
                    })
        elif oa['kind'] == 'reg':
            if oa.get('name') != ob.get('name'):
                add('register_choice', {
                    'orig': '%s %s' % (ma, a['op_str']), 'ours': '%s %s' % (mb, b['op_str']),
                    'offset': a['addr'],
                })
    return out


def _pair_replace(orig, ours):
    """对齐 replace 块：同长度且助记符序列一致时直接配对，否则按助记符序列做 LCS 对齐。"""
    if len(orig) == len(ours) and [x['mnemonic'] for x in orig] == [x['mnemonic'] for x in ours]:
        return list(zip(orig, ours))
    sm = difflib.SequenceMatcher(
        a=[x['mnemonic'] for x in orig],
        b=[x['mnemonic'] for x in ours],
        autojunk=False,
    )
    pairs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or tag == 'replace':
            n = min(i2 - i1, j2 - j1)
            pairs += list(zip(orig[i1:i1 + n], ours[j1:j1 + n]))
            pairs += [(x, None) for x in orig[i1 + n:i2]]
            pairs += [(None, x) for x in ours[j1 + n:j2]]
        elif tag == 'delete':
            pairs += [(x, None) for x in orig[i1:i2]]
        else:
            pairs += [(None, x) for x in ours[j1:j2]]
    return pairs


def _disasm_complete(ins, code_len):
    if not ins:
        return code_len == 0
    end = ins[-1]['addr'] + ins[-1]['size']
    return end == code_len


def _effective_ins(ins):
    """跳过尾部 nop/int3 对齐填充后的最后一条真实指令。"""
    for x in reversed(ins or []):
        if x.get('mnemonic') not in ('nop', 'int3'):
            return x
    return None


def _terminal_kind(ins):
    if not ins:
        return None
    m = ins['mnemonic']
    if m == 'ret':
        return 'ret'
    if m in ('jmp', 'ljmp'):
        return 'jmp'
    if m in ('int3', 'hlt', 'ud2'):
        return m
    return None


def _flow_categories(orig_ins, comp_ins, orig_code_len, comp_code_len,
                     comp_true_len=None, orig_true_len=None):
    """返回函数级尾部/长度类别 -> detail。

    参数：
      orig_ins/comp_ins: 对实际参与比较的字节反汇编出的指令列表；
      orig_code_len/comp_code_len: 这两份指令字节的长度（窗口长度）；
      orig_true_len/comp_true_len: 真实函数长度（orig=size；comp 来自 COFF bytes，
        去尾部 0x90/0xcc 填充后）。未传时等于 code_len。
    comp_true_len > orig_true_len ⇒ length_longer（大小增长信号，会阻断 clean）。
    窗口被截断（输入 hex 只有前 256B）由 analyze_item 另记 window_truncated。
    """
    if comp_true_len is None:
        comp_true_len = comp_code_len
    if orig_true_len is None:
        orig_true_len = orig_code_len
    out = {}
    orig_complete = _disasm_complete(orig_ins, orig_code_len)
    comp_complete = _disasm_complete(comp_ins, comp_true_len)
    if comp_true_len > orig_true_len:
        out['length_longer'] = {
            'size': orig_true_len,
            'true_compiled_len': comp_true_len,
            'window_len': comp_code_len,
        }
    if not orig_complete:
        out['incomplete_orig'] = {
            'code_len': orig_code_len,
            'decoded_end': (orig_ins[-1]['addr'] + orig_ins[-1]['size']) if orig_ins else 0,
        }
    if not comp_complete:
        if comp_true_len <= orig_true_len:
            out['incomplete_tail'] = {
                'code_len': comp_true_len,
                'decoded_end': (comp_ins[-1]['addr'] + comp_ins[-1]['size']) if comp_ins else 0,
            }
    if orig_complete and comp_complete:
        oi = _effective_ins(orig_ins)
        ci = _effective_ins(comp_ins)
        oa = _terminal_kind(oi)
        ob = _terminal_kind(ci)
        if oa != ob:
            out['tail_flow'] = {
                'orig': ('%s %s' % (oi['mnemonic'], oi['op_str'])) if oi else None,
                'ours': ('%s %s' % (ci['mnemonic'], ci['op_str'])) if ci else None,
                'orig_terminal': oa,
                'ours_terminal': ob,
            }
    return out


def _function_abi_meta(orig_ins, comp_ins, sig, class_info, item):
    orig_ret = next((_ret_imm(x) for x in reversed(orig_ins) if x['mnemonic'] == 'ret'), None)
    comp_ret = next((_ret_imm(x) for x in reversed(comp_ins) if x['mnemonic'] == 'ret'), None)
    exp = expected_ret_bytes(sig, class_info) if sig else None
    return {
        'orig_ret': orig_ret,
        'ours_ret': comp_ret,
        'sig_expected_ret': exp,
        'sig_cc': (sig or {}).get('cc') if isinstance(sig, dict) else None,
    }


def _enrich_from_obj(item, coff_cache):
    """用 row 的 obj+symbol 补齐真实编译长度/重定位（不重跑 match 也可用）。

    s4_diff_detail 的 compiled_len 是 compiled[:size] 窗口长度，comp_hex/orig_hex 截 256B；
    解析 COFF 后取完整字节（去尾部 0x90/0xcc 对齐填充）和 reloc 字节偏移，供
    clean 门禁与 reloc 掩码使用。若数据已由 compare_pal3 扩展字段提供，则直接使用。
    """
    enriched = dict(item)
    if enriched.get('true_compiled_len') is not None and 'reloc_offsets' in enriched:
        true_len = int(enriched['true_compiled_len'])
        full = None
        try:
            if enriched.get('compiled_full_hex'):
                full = bytes.fromhex(enriched['compiled_full_hex'])
            elif 'compiled_tail_hex' in enriched:
                # 兼容旧契约；若 size>256 会缺 [256,size)，下面的完整性校验会回退 COFF
                full = bytes.fromhex(enriched.get('comp_hex') or '') + \
                    bytes.fromhex(enriched.get('compiled_tail_hex') or '')
        except ValueError:
            full = None
        # 新 detail 必须覆盖真实编译体；不完整时不能标 data_source=detail 悄悄用截断字节
        if full is not None and len(full) >= true_len:
            enriched['compiled_full_hex'] = full[:true_len][:65536].hex()
            enriched.setdefault('data_source', 'detail')
            return enriched
        enriched.pop('compiled_full_hex', None)
        enriched['compiled_bytes_truncated'] = True
        # 继续尝试 COFF 兜底
    obj = enriched.get('obj')
    sym = enriched.get('symbol')
    if not obj or not sym or not os.path.exists(obj):
        enriched.setdefault('data_source', 'detail_partial' if enriched.get('compiled_bytes_truncated') else 'window')
        return enriched
    funcs = coff_cache.get(obj)
    if funcs is None:
        try:
            import gbengine_compare as _gc
            funcs = _gc.parse_coff_obj(obj)
        except Exception:
            funcs = {}
        coff_cache[obj] = funcs
    info = funcs.get(sym)
    if info is None:
        cand = [k for k in funcs if k.startswith(sym) or sym.startswith(k)]
        if len(cand) == 1:
            info = funcs[cand[0]]
    if isinstance(info, dict):
        full = bytes(info.get('bytes') or b'')
        stripped = full.rstrip(b'\x90\xcc')
        enriched['true_compiled_len'] = len(stripped)
        # 截到合理上限防异常大函数占内存；分析窗口本身只需要前 size+少量字节
        cap = 65536
        enriched['compiled_full_hex'] = stripped[:cap].hex()
        rels = info.get('relocs')
        if rels is None:
            rels = []
        enriched['reloc_offsets'] = sorted({int(x) for x in rels if 0 <= int(x) < len(stripped)})
        enriched['obj_full_len'] = len(full)
        enriched['compiled_bytes_truncated'] = False
        enriched['data_source'] = 'coff'
    else:
        enriched.setdefault('data_source', 'window')
    return enriched


def analyze_item(item, unit, va_methods, func_map, class_info, globals_map, max_insn=20000,
                 max_candidate_diff=32):
    orig = bytes.fromhex(item.get('orig_hex') or '')
    comp_window = bytes.fromhex(item.get('comp_hex') or '')
    size = int(item.get('size') or len(orig))
    clen = int(item.get('compiled_len') or len(comp_window))
    full_hex = item.get('compiled_full_hex')
    full_comp = bytes.fromhex(full_hex) if full_hex else None
    true_clen = item.get('true_compiled_len')
    if true_clen is None:
        if full_comp is not None:
            true_clen = len(full_comp.rstrip(b'\x90\xcc'))
        else:
            true_clen = clen
    true_clen = int(true_clen)
    reloc_offsets = {int(x) for x in (item.get('reloc_offsets') or [])}
    diffs = [int(x) for x in (item.get('diffs') or [])]
    nd = int(item.get('n_diff') or len(diffs))
    meta = resolve_function(item, va_methods, func_map, class_info)
    orig_ins = disasm(orig) if orig else []
    # 用 COFF 完整字节（去尾部填充）反汇编；没有时退回窗口字节。
    comp_ins_bytes = full_comp if full_comp is not None else comp_window
    comp_ins = disasm(comp_ins_bytes) if comp_ins_bytes else []
    cats = collections.OrderedDict()
    evidence = []
    first_cats = collections.OrderedDict()
    first_evidence = []
    first_off = item.get('first_diff')
    if first_off is not None:
        try:
            first_off = int(first_off)
        except (TypeError, ValueError):
            first_off = None

    def record(cat, detail):
        if cat not in cats:
            cats[cat] = 0
        cats[cat] += 1
        if len(evidence) < 40:
            evidence.append({'category': cat, **detail})

    def _covers_first(a, b):
        if first_off is None or first_off < 0:
            return False
        for ins in (a, b):
            if ins is not None and ins.get('addr', 0) <= first_off < ins.get('addr', 0) + ins.get('size', 0):
                return True
        return False

    def note_first(a, b, classified):
        # 仅第一个差异点所在指令对的归因，供按首差异统计（后续差异可能受前序影响）。
        if first_off is None or first_cats or not _covers_first(a, b):
            return
        for cf in classified:
            cat = cf['category']
            first_cats[cat] = first_cats.get(cat, 0) + 1
            if len(first_evidence) < 8:
                first_evidence.append({'category': cat, **cf['detail']})

    # 输入窗口截断：orig_hex/comp_hex 只有前 256B，或 detail diffs 只保留前 64 项，
    # 或新契约的完整编译字节不完整且 COFF 兜底不可用。
    input_truncated = (len(orig) < size or nd > len(diffs)
                        or bool(item.get('compiled_bytes_truncated')))
    if len(orig) < size:
        record('window_truncated', {
            'reason': 'orig_hex', 'orig_hex_len': len(orig), 'size': size,
        })
    if nd > len(diffs):
        record('window_truncated', {
            'reason': 'diffs', 'n_diff': nd, 'diffs_len': len(diffs),
        })
    if item.get('compiled_bytes_truncated'):
        record('window_truncated', {
            'reason': 'compiled_bytes', 'true_compiled_len': true_clen, 'size': size,
        })
    elif full_comp is None and clen < size:
        record('window_truncated', {
            'reason': 'comp_hex', 'compiled_len': clen, 'size': size,
        })
    for cat, detail in _flow_categories(orig_ins, comp_ins, len(orig),
                                        len(comp_ins_bytes), comp_true_len=true_clen,
                                        orig_true_len=size).items():
        record(cat, detail)
    skipped_large = False
    if len(orig_ins) > max_insn or len(comp_ins) > max_insn:
        skipped_large = True
    else:
        # instructions that overlap actual byte-diff positions; align exact keys then compare replace blocks
        sm = difflib.SequenceMatcher(
            a=[_align_key(x) for x in orig_ins],
            b=[_align_key(x) for x in comp_ins],
            autojunk=False,
        )
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                # equal shape/operands by key; still guard for byte-level diffs (e.g. opcode width)
                for a, b in zip(orig_ins[i1:i2], comp_ins[j1:j2]):
                    if _overlaps(a, diffs) or _overlaps(b, diffs):
                        cfs = classify_pair(a, b, diffs, meta, globals_map, reloc_offsets)
                        note_first(a, b, cfs)
                        for cf in cfs:
                            record(cf['category'], cf['detail'])
                continue
            if tag == 'replace':
                pairs = _pair_replace(orig_ins[i1:i2], comp_ins[j1:j2])
            elif tag == 'delete':
                pairs = [(x, None) for x in orig_ins[i1:i2]]
            else:
                pairs = [(None, x) for x in comp_ins[j1:j2]]
            for a, b in pairs:
                if not ((a is not None and _overlaps(a, diffs)) or (b is not None and _overlaps(b, diffs))):
                    continue
                cfs = classify_pair(a, b, diffs, meta, globals_map, reloc_offsets)
                note_first(a, b, cfs)
                for cf in cfs:
                    record(cf['category'], cf['detail'])

    # function-level ABI check (ret N) even if the ret instruction fell outside paired blocks
    abi = _function_abi_meta(orig_ins, comp_ins, meta.get('sig_model'), class_info, item)
    if abi['orig_ret'] is not None and abi['ours_ret'] is not None and abi['orig_ret'] != abi['ours_ret']:
        if 'param_count' not in cats:
            record('param_count', {
                'orig_ret': abi['orig_ret'], 'ours_ret': abi['ours_ret'],
                'sig_expected_ret': abi['sig_expected_ret'],
                'sig_cc': abi['sig_cc'],
            })
        elif abi['sig_expected_ret'] is not None:
            evidence.append({'category': 'sig_model_check',
                             'sig_expected_ret': abi['sig_expected_ret'],
                             'orig_ret': abi['orig_ret'], 'ours_ret': abi['ours_ret'],
                             'sig_cc': abi['sig_cc']})
    if not cats:
        record('other', {'note': 'no diff site classified'})

    # primary category：按根因优先序（param_count→field_offset→field_missing→field_width→
    # branch_signedness），级联的 stack_frame/global_symbol/tail_flow 后置；同级取计数。
    struct_cats = [c for c in cats if c in STRUCTURAL_CATEGORIES]
    if struct_cats:
        primary = min(struct_cats, key=lambda c: (
            PRIMARY_ORDER.get(c, 97), -cats[c], c))
    else:
        ordered = sorted(cats, key=lambda c: (
            PRIO_ORDER.get(CATEGORIES.get(c, ('', 'low', False))[1], 2), c))
        primary = max(ordered, key=lambda c: (cats[c],
                     -PRIO_ORDER.get(CATEGORIES.get(c, ('', 'low', False))[1], 2)))
    prio = CATEGORIES.get(primary, ('其他', 'low', False))[1]
    if first_cats:
        fstruct = [c for c in first_cats if c in STRUCTURAL_CATEGORIES]
        if fstruct:
            first_primary = min(fstruct, key=lambda c: (
                PRIMARY_ORDER.get(c, 97), -first_cats[c], c))
        else:
            first_primary = min(first_cats, key=lambda c: (
                PRIO_ORDER.get(CATEGORIES.get(c, ('', 'low', False))[1], 2),
                -first_cats[c], c))
    else:
        first_primary = 'other'
        if first_off is not None and not first_cats:
            first_evidence.append({'category': 'other',
                                   'offset': first_off,
                                   'note': 'first diff has no classified instruction pair'})
    has_noise = any(c in NOISE_CATEGORIES for c in cats)
    candidates_clean = (bool(struct_cats) and not has_noise
                        and not skipped_large and not input_truncated
                        and nd <= max_candidate_diff)
    tier = 'clean' if candidates_clean else ('noisy' if struct_cats else None)
    return {
        'file': unit,
        'symbol': item.get('symbol'),
        'name': item.get('name'),
        'va': item.get('va'),
        'size': size,
        'compiled_len': clen,
        'true_compiled_len': true_clen,
        'window_truncated': bool(input_truncated),
        'reloc_count': len(reloc_offsets),
        'data_source': item.get('data_source'),
        'n_diff': nd,
        'first_diff': item.get('first_diff'),
        'owner_class': meta.get('owner_class'),
        'method_name': meta.get('method_name'),
        'annotation_kind': meta.get('annotation_kind'),
        'primary_category': primary,
        'categories': {c: cats[c] for c in sorted(cats)},
        'first_diff_offset': first_off,
        'first_diff_category': first_primary,
        'first_diff_categories': {c: first_cats[c] for c in sorted(first_cats)},
        'first_diff_evidence': first_evidence,
        'structural_candidate': candidates_clean,
        'candidate_tier': tier,
        'priority': prio,
        'evidence': evidence,
        'abi': abi,
        'skipped_large': skipped_large,
        'diff_offsets': diffs[:200],
    }


def _group_member(it):
    """Compact per-member evidence carried by noisy grouping output."""
    return {
        'va': it.get('va'),
        'file': it.get('file'),
        'symbol': it.get('symbol'),
        'name': it.get('name'),
        'n_diff': it.get('n_diff'),
        'first_diff': it.get('first_diff'),
        'first_diff_offset': it.get('first_diff_offset'),
        'first_diff_category': it.get('first_diff_category'),
        'first_diff_categories': it.get('first_diff_categories'),
        'primary_category': it.get('primary_category'),
        'categories': it.get('categories'),
        'abi': it.get('abi'),
        'first_diff_evidence': it.get('first_diff_evidence'),
        'evidence': it.get('evidence'),
    }


def group_noisy_items(items):
    """Group noisy structural items by primary and first-diff category.

    The grouping is read-only and keeps per-member binary attribution evidence
    so a batch can be selected without re-reading the raw detail JSON.
    """
    by_primary = collections.defaultdict(list)
    by_first = collections.defaultdict(list)
    for it in items:
        if it.get('candidate_tier') != 'noisy':
            continue
        member = _group_member(it)
        by_primary[it.get('primary_category') or 'other'].append(member)
        by_first[it.get('first_diff_category') or 'other'].append(member)
    def _pack(groups):
        packed = {}
        for key in sorted(groups):
            members = groups[key]
            members.sort(key=lambda x: (x.get('n_diff') or 0, x.get('va') or '', x.get('name') or ''))
            packed[key] = {'count': len(members), 'members': members}
        return packed
    return {
        'by_primary_category': _pack(by_primary),
        'by_first_diff_category': _pack(by_first),
    }


def analyze(detail_path, structs_dir, functions_path, globals_path, literal_pool_path, ida_structs_path,
            max_insn=20000, max_candidate_diff=32):
    d = _load_json(detail_path, None)
    if not isinstance(d, dict):
        raise SystemExit('cannot read diff detail: %s' % detail_path)
    class_info, va_methods, func_map, globals_map = load_annotations(
        structs_dir, functions_path, globals_path, literal_pool_path, ida_structs_path)
    items = []
    skipped = 0
    coff_cache = {}
    for unit, rows in sorted((d.get('units') or {}).items()):
        for r in rows or []:
            if not isinstance(r, dict):
                skipped += 1
                continue
            if not r.get('orig_hex') or not r.get('comp_hex'):
                skipped += 1
                continue
            r = _enrich_from_obj(r, coff_cache)
            items.append(analyze_item(r, unit, va_methods, func_map, class_info, globals_map,
                                      max_insn=max_insn, max_candidate_diff=max_candidate_diff))
    stats = collections.Counter()
    primary_stats = collections.Counter()
    first_stats = collections.Counter()
    first_clean = collections.defaultdict(list)
    bucket = collections.defaultdict(list)
    by_category = collections.defaultdict(list)
    noisy_bucket = collections.defaultdict(list)
    for it in items:
        for c in it['categories']:
            stats[c] += 1
        primary_stats[it['primary_category']] += 1
        first_stats[it['first_diff_category']] += 1
        if it['candidate_tier'] == 'clean':
            bucket[it['primary_category']].append(it)
            first_clean[it['first_diff_category']].append(it)
            for c in it['categories']:
                if c in STRUCTURAL_CATEGORIES:
                    by_category[c].append(it)
        elif it['candidate_tier'] == 'noisy':
            noisy_bucket[it['primary_category']].append(it)
    for b in list(bucket.values()) + list(by_category.values()) + list(noisy_bucket.values()):
        b.sort(key=lambda x: (x['n_diff'], x['va'] or '', x['name'] or ''))
    clean_items = [x for x in items if x['candidate_tier'] == 'clean']
    noisy_items = [x for x in items if x['candidate_tier'] == 'noisy']
    out = {
        'generated_by': 'tools/byte_structural_gap_candidates.py',
        'source': str(detail_path),
        'source_generated_by': d.get('generated_by'),
        'partial_total': sum(len(v or []) for v in (d.get('units') or {}).values()),
        'analyzed': len(items),
        'skipped': skipped,
        'data_source_stats': dict(collections.Counter(x.get('data_source') for x in items)),
        'category_stats': dict(stats.most_common()),
        'primary_category_stats': dict(primary_stats.most_common()),
        'first_diff_category_stats': dict(first_stats.most_common()),
        'first_diff_clean_by_category': {k: len(v) for k, v in sorted(first_clean.items())},
        'categories': {k: {'label_zh': v[0], 'priority': v[1], 'candidate': v[2]}
                       for k, v in CATEGORIES.items()},
        'candidate_total': len(clean_items),
        'candidate_by_category': {k: len(v) for k, v in sorted(by_category.items())},
        'candidate_buckets': {k: [{'va': x['va'], 'name': x['name'], 'n_diff': x['n_diff']}
                                   for x in v] for k, v in sorted(by_category.items())},
        'noisy_candidate_total': len(noisy_items),
        'noisy_candidate_by_category': {k: len(v) for k, v in sorted(noisy_bucket.items())},
        'noisy_groups': group_noisy_items(noisy_items),
        'noisy_structural_candidates': [x['va'] for x in noisy_items],
        'items': items,
    }
    return out


def print_summary(out):
    print('partial: %d  analyzed: %d  skipped: %d  clean candidates: %d  noisy structural: %d'
          % (out.get('partial_total', 0), out.get('analyzed', 0), out.get('skipped', 0),
             out.get('candidate_total', 0), out.get('noisy_candidate_total', 0)))
    print('%-22s %-8s %s' % ('category', 'count', 'label_zh'))
    for c, n in out.get('category_stats', {}).items():
        cat = out['categories'].get(c, {})
        print('%-22s %-8s %s' % (c, n, cat.get('label_zh', '')))
    print('\nfirst-diff attribution stats (all analyzed):')
    for c, n in out.get('first_diff_category_stats', {}).items():
        print('  %-22s %d' % (c, n))
    print('\nclean candidate by structural category:')
    for c, n in sorted(out.get('candidate_by_category', {}).items()):
        print('  %-20s %d' % (c, n))
    noisy_groups = out.get('noisy_groups') or {}
    print('\nnoisy structural groups (primary category):')
    for c, g in (noisy_groups.get('by_primary_category') or {}).items():
        print('  %-20s %d' % (c, g.get('count', 0)))
    print('\nnoisy structural groups (first-diff category):')
    for c, g in (noisy_groups.get('by_first_diff_category') or {}).items():
        print('  %-20s %d' % (c, g.get('count', 0)))
    print('\ntop clean candidates:')
    cands = [x for x in out.get('items', []) if x.get('candidate_tier') == 'clean']
    cands.sort(key=lambda x: (x.get('n_diff', 0), x.get('va') or ''))
    for x in cands[:60]:
        cats = ','.join('%s:%d' % (c, n) for c, n in x.get('categories', {}).items())
        print('  n=%-4s %-44s %-12s [%s]' % (
            x.get('n_diff'), (x.get('name') or '')[:44], x.get('va'), cats))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--detail', default=str(DEFAULT_DETAIL))
    ap.add_argument('--out', default=str(DEFAULT_OUT))
    ap.add_argument('--structs', default=str(DEFAULT_STRUCTS))
    ap.add_argument('--functions', default=str(DEFAULT_FUNCTIONS))
    ap.add_argument('--globals', default=str(DEFAULT_GLOBALS))
    ap.add_argument('--literal-pool', default=str(DEFAULT_LITERAL_POOL))
    ap.add_argument('--ida-structs', default=str(DEFAULT_IDA_STRUCTS))
    ap.add_argument('--max-insn', type=int, default=20000)
    ap.add_argument('--max-candidate-diff', type=int, default=32)
    ap.add_argument('--quiet', action='store_true')
    args = ap.parse_args(argv)
    out = analyze(args.detail, args.structs, args.functions, args.globals,
                  args.literal_pool, args.ida_structs, max_insn=args.max_insn,
                  max_candidate_diff=args.max_candidate_diff)
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    if not args.quiet:
        print_summary(out)
        print('\n-> %s' % args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
