#!/usr/bin/env python3
"""语义定名候选生成器（只读）。

用途：给定注解类名，结合 data/annotations/structs/<Cls>.json 与
data/pdb/pdb_v2_export.json，输出每个字段的 PDB 候选名、三条线索命中、
类型/宽度一致性、建议等级（A/B/缺证）以及该类与 PDB 的终局对账行。

只读：不写 data/annotations/，不写 data/pdb/，不跑管线。
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ANNO_DIR = os.path.join(ROOT, 'data', 'annotations', 'structs')
PDB_PATH = os.path.join(ROOT, 'data', 'pdb', 'pdb_v2_export.json')

PLACEHOLDER_RE = re.compile(r'^(m_unk_|m_nTodo_|m_nPlaceholder|_unk_|unk_)', re.I)
PRIM_WIDTH = {
    'char': 1, 'unsigned char': 1, 'signed char': 1, 'bool': 1, '__int8': 1,
    'short': 2, 'unsigned short': 2, '__int16': 2, 'wchar_t': 2,
    'int': 4, 'unsigned int': 4, 'long': 4, 'unsigned long': 4, 'float': 4, '__int32': 4,
    'double': 8, '__int64': 8, 'long long': 8, 'unsigned long long': 8,
}


def width_of_type(text):
    """从注解/PDB 的类型文本估算宽度（字节）；无法估算返回 None。"""
    if not text:
        return None
    t = text.strip()
    m = re.search(r'\[\s*(\d+)\s*\]\s*$', t)
    if m:
        base = t[:m.start()].strip()
        elem = width_of_type(base)
        return int(m.group(1)) * elem if elem else None
    if t.endswith('*') or t.endswith('&'):
        return 4
    if t in PRIM_WIDTH:
        return PRIM_WIDTH[t]
    return None


TYPE_ALIASES = {
    'uint': 'unsigned int', 'unsigned': 'unsigned int', 'dword': 'unsigned int',
    'ulong': 'unsigned int', 'ulong32': 'unsigned int', 'uint32': 'unsigned int',
    'int32': 'int', 'long': 'int', 'long32': 'int', 'boolean': 'bool', 'byte': 'unsigned char',
    'word': 'unsigned short', 'ushort': 'unsigned short', 'lpvoid': 'void *',
}


def canon_type(text):
    """把类型文本归一到 (is_ptr, base) 便于比较；无法解析返回 None。"""
    if not isinstance(text, str) or not text.strip():
        return None
    t = text.strip()
    while t.startswith('const ') or t.startswith('struct ') or t.startswith('class '):
        t = t.split(None, 1)[1].strip()
    is_ptr = t.endswith('*') or t.endswith('&')
    if is_ptr:
        t = t[:-1].strip()
    t = ' '.join(t.lower().split())
    t = TYPE_ALIASES.get(t, t)
    return (is_ptr, t)


def type_match(anno_type, pdb_type):
    """三值：True=一致 / False=不同 / None=不可比。"""
    a = canon_type(anno_type)
    b = canon_type(pdb_type)
    if a is None or b is None:
        return None
    return a == b


def load_anno(cls):
    path = os.path.join(ANNO_DIR, cls + '.json')
    if not os.path.exists(path):
        return None, path
    with open(path, encoding='utf-8') as f:
        return json.load(f), path


def load_pdb_class(cls):
    with open(PDB_PATH, encoding='utf-8') as f:
        pdb = json.load(f)
    best = None
    any_rec = None
    for rec in pdb.get('classes', []):
        if rec.get('name') != cls:
            continue
        any_rec = rec
        members = rec.get('data_members') or []
        if not members:
            continue
        if best is None or len(members) > len(best.get('data_members') or []):
            best = rec
    if best is None:
        return None
    return best


def type_text(t):
    if isinstance(t, str):
        return t
    if isinstance(t, dict):
        for k in ('type', 'name'):
            if isinstance(t.get(k), str):
                return t[k]
        try:
            return json.dumps(t, ensure_ascii=False)
        except Exception:
            return None
    return None


def anno_members(doc):
    km = doc.get('known_members') or {}
    out = []
    if isinstance(km, dict):
        for off, m in km.items():
            try:
                offn = int(str(off), 0)
            except ValueError:
                continue
            out.append({'offset': offn, 'name': m.get('name'), 'type': type_text(m.get('type')),
                        'evidence_level': m.get('evidence_level'), 'source': m.get('source')})
    elif isinstance(km, list):
        for m in km:
            if 'offset' in m:
                out.append({'offset': int(str(m['offset']), 0), 'name': m.get('name'),
                            'type': type_text(m.get('type')), 'evidence_level': m.get('evidence_level'),
                            'source': m.get('source')})
    out.sort(key=lambda x: x['offset'])
    return out


def pdb_members(rec):
    out = []
    for m in (rec.get('data_members') or []):
        try:
            off = int(str(m.get('offset')), 0)
        except (TypeError, ValueError):
            continue
        out.append({'offset': off, 'name': m.get('name'), 'type': m.get('type'),
                    'size': m.get('size'), 'static': m.get('static', False)})
    out.sort(key=lambda x: x['offset'])
    return out


def suggest(cls, as_json=False):
    doc, anno_path = load_anno(cls)
    if doc is None:
        print('error: annotation class not found: %s' % anno_path, file=sys.stderr)
        return 2
    pdb_rec = load_pdb_class(cls)
    am = anno_members(doc)
    pm = pdb_members(pdb_rec) if pdb_rec else []
    in_pdb = pdb_rec is not None

    # 同偏移 / 序号索引
    by_off = {}
    for m in pm:
        by_off.setdefault(m['offset'], []).append(m)
    rows = []
    for i, a in enumerate(am):
        same = by_off.get(a['offset'], [])
        cand = same[0] if same else None
        seq = pm[i] if i < len(pm) else None
        clues = []
        if cand:
            clues.append('同偏移')
        if seq and (not cand or seq['offset'] != a['offset']):
            clues.append('序号')
        aw = width_of_type(a['type'])
        pw = None
        if cand is not None:
            sz = cand['size']
            pw = sz if isinstance(sz, int) and sz > 0 else width_of_type(cand['type'])
        if same:
            width_match = (aw is not None and pw is not None and aw == pw)
        elif seq:
            width_match = (aw is not None and seq['size'] == aw)
        else:
            width_match = None
        ptxt = cand['type'] if cand else (seq['type'] if seq else None)
        teq = type_match(a['type'], ptxt) if cand else None

        if not in_pdb:
            level = '缺证'
            reason = 'PDB 不含该类，候选名不可得'
        elif cand and teq is False:
            level = '缺证'
            reason = '同偏移但类型不同（注解 %s / PDB %s），不得定 B' % (a['type'], ptxt)
        elif cand and width_match is False:
            level = '缺证'
            if aw is None and pw is None:
                reason = '同偏移但两侧宽度都不可比，需二进制取证'
            else:
                reason = '同偏移但宽度不一致（注解 %s / PDB %s）' % (aw, pw)
        elif cand and width_match:
            level = 'B' if PLACEHOLDER_RE.match(a['name'] or '') else 'B(待核)'
            reason = '同偏移、类型一致、宽度一致；B 级需写 name_note'
            if teq is None:
                reason = '同偏移且宽度一致，但类型不可比（注解 %s / PDB %s），需二进制取证' % (a['type'], ptxt)
                level = '缺证'
        elif cand:
            level = '缺证'
            reason = '同偏移但宽度不可比，需二进制取证'
        elif seq and width_match:
            level = '缺证'
            reason = '仅序号对齐（无同偏移），需二进制取证'
        else:
            level = '缺证'
            reason = '无 PDB 对应成员'
        rows.append({
            'offset': '0x%x' % a['offset'],
            'current_name': a['name'],
            'pdb_name': cand['name'] if cand else None,
            'mangled': '-',
            'clues': '+'.join(clues) if clues else '-',
            'anno_type': a['type'],
            'pdb_type': ptxt,
            'type_match': teq,
            'evidence_va_insn': '-',
            'width_annotation': aw,
            'width_pdb': pw,
            'width_match': width_match,
            'suggest_level': level,
            'reason': reason,
            'name_note_template': ('B 级证据链：偏移 0x%x 同偏移命中 PDB 成员 %s；类型 注解=%s / PDB=%s；'
                                   '宽度 注解=%s / PDB=%s；形态与语义推断：<写形态与用途>；仍需补：<VA+指令原文>' % (
                                       a['offset'], cand['name'], a['type'], ptxt, aw, pw)) if level.startswith('B') and cand else None,
        })

    # 终局对账行
    if not in_pdb:
        recon = {'status': 'PDB不覆盖', 'diff_types': []}
    else:
        diffs = []
        amap = {a['offset']: a for a in am}
        pmap = {m['offset']: m for m in pm if not m['static']}
        if any(o not in pmap for o in amap):
            diffs.append('增字段')  # 注解有、PDB 无（#106 口径）
        if any(o not in amap for o in pmap):
            diffs.append('删字段')  # PDB 有、注解无（#106 口径）
        for o in set(amap) & set(pmap):
            aw = width_of_type(amap[o]['type'])
            pw = pmap[o]['size']
            if pw is None or pw == 0:
                pw = width_of_type(pmap[o]['type'])
            if aw is not None and pw is not None and aw != pw:
                diffs.append('类型变')
            if type_match(amap[o]['type'], pmap[o]['type']) is False:
                diffs.append('类型变')
        if set(amap) != set(pmap) and not diffs:
            diffs.append('挪位')
        status = '一致' if not diffs and len(am) == len(pm) else '不一致'
        recon = {'status': status, 'diff_types': sorted(set(diffs))}

    out = {'class': cls, 'in_pdb': in_pdb, 'annotation_path': os.path.relpath(anno_path, ROOT),
           'binary_size_annotation': doc.get('binary_size'),
           'binary_size_pdb': pdb_rec.get('size') if pdb_rec else None,
           'members': rows, 'reconciliation': recon}

    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print('class: %s | in_pdb=%s | annotation_binary_size=%s | pdb_size=%s'
          % (cls, in_pdb, out['binary_size_annotation'], out['binary_size_pdb']))
    print('%-8s %-24s %-22s %-7s %-12s %-20s %-20s %-5s %-7s %-8s %-6s %s'
          % ('offset', 'current', 'pdb_candidate', 'mangled', 'clues', 'anno_type', 'pdb_type',
             'type_eq', 'width', 'level', 'evid', 'reason'))
    for r in rows:
        w = '%s/%s' % ('-' if r['width_annotation'] is None else r['width_annotation'],
                       '-' if r['width_pdb'] is None else r['width_pdb'])
        teq = {True: '是', False: '否', None: '?'}[r['type_match']]
        print('%-8s %-24s %-22s %-7s %-12s %-20s %-20s %-5s %-7s %-8s %-6s %s' % (
            r['offset'], (r['current_name'] or '')[:24], (r['pdb_name'] or '-')[:22], r['mangled'],
            r['clues'], (r['anno_type'] or '-')[:20], (r['pdb_type'] or '-')[:20],
            teq, w, r['suggest_level'], r['evidence_va_insn'], r['reason']))
    print('reconciliation: %s %s' % (out['reconciliation']['status'], ','.join(out['reconciliation']['diff_types']) or '-'))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='suggest.py',
        description='语义定名候选生成器（只读）：对比注解类与 PDB 类，输出成员候选名与建议等级。',
        epilog='示例：python3 tools/naming/suggest.py --class UIStatic；'
               'python3 tools/naming/suggest.py --class UIStatic --json')
    ap.add_argument('--class', dest='cls', help='注解类名（data/annotations/structs/<Cls>.json）')
    ap.add_argument('--json', action='store_true', help='输出机器可读 JSON')
    ap.add_argument('--verify', action='store_true', help='打印 A 级取证所需二进制证据项（只读，不写文件）')
    args = ap.parse_args(argv)
    if args.verify:
        print('A 级取证项（对 PAL3.exe，逐条给 VA 与指令原文）：')
        print('1. 访问形态：mov/lea 含 [reg+<offset>]，记录所在函数 VA 与完整指令；')
        print('2. 宽度闭合：4 字节指针 / 数组元素步进乘数 / 嵌套结构 sizeof；')
        print('3. 访问者方法：调用者 VA、被调用者 VA、成员访问点三者能讲通；')
        print('4. 反证排除：同偏移无第二种类型写入（位型/别名）。')
        print('缺任一项 → 定级 B 或缺证，不得写 A。')
        return 0
    if not args.cls:
        ap.error('--class 必填（除非使用 --verify）')
    return suggest(args.cls, as_json=args.json)


if __name__ == '__main__':
    sys.exit(main())
