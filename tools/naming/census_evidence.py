#!/usr/bin/env python3
"""占位成员证据可得性普查（#111）。

对 data/annotations/structs/*.json 中所有占位成员，统计其在类 decomp 语料里的
访问点，并按 PDB 候选可得性给三态：可定名 / 需IDA / 无访问点。

只读：不写注解、不跑管线。唯一输出由 --out 指定（默认 data/status/placeholder_evidence_census_20261130.json）。
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'naming'))
import suggest as S  # noqa: E402

DECOMP_DIR = os.path.join(ROOT, 'asm', 'pal3', 'decomp')
DISASM = os.path.join(ROOT, 'data', 'status', '_disasm_cache.txt')
DEFAULT_OUT = os.path.join(ROOT, 'data', 'status', 'placeholder_evidence_census_20261130.json')
PLACEHOLDER_TOTAL_EXPECTED = (617, 59)


def placeholder_kind(name):
    for k in ('m_unk_', 'm_nTodo_', 'm_todo_', 'm_nPlaceholder', '_unk_', 'unk_', '_todo_'):
        if name.startswith(k) or (k == '_todo_' and k in name):
            return k
    return 'other'


def load_classes():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'annotations', 'structs', '*.json'))):
        cls = os.path.basename(f)[:-5]
        doc = json.load(open(f))
        members = S.anno_members(doc)
        ph = [m for m in members if S.PLACEHOLDER_RE.search(m['name'] or '')]
        if ph:
            out.append((cls, doc, members, ph))
    return out


def load_decomp_index(class_names):
    """文件名是 <Cls>_<Method...>_<VA>.json，类名本身可能含下划线，按最长类名前缀归属。"""
    names = sorted(class_names, key=len, reverse=True)
    idx = {}
    for f in glob.glob(os.path.join(DECOMP_DIR, '*.json')):
        base = os.path.basename(f)
        cls = None
        for n in names:
            if base.startswith(n + '_'):
                cls = n
                break
        if cls is None:
            continue
        try:
            d = json.load(open(f))
        except Exception:
            continue
        text = d.get('decompiled_c') or ''
        if not text:
            continue
        idx.setdefault(cls, []).append((os.path.relpath(f, ROOT), text))
    return idx


def load_disasm_offsets():
    """全库反汇编里出现过的 `+0xNNN` 偏移集合（大小写不敏感）。"""
    offs = set()
    pat = re.compile(r'\+\s*0x([0-9a-fA-F]+)')
    try:
        with open(DISASM, 'r', errors='ignore') as fh:
            for line in fh:
                for m in pat.finditer(line):
                    offs.add(int(m.group(1), 16))
    except OSError:
        pass
    return offs


def scan_access(cls_files, name):
    """返回 (写, 读, 取址, 命中文件数, evidence_ptr)。"""
    rx = re.compile(r'\b' + re.escape(name) + r'\b', re.I)
    addr_rx = re.compile(r'&\s*(?:this\s*->\s*)?' + re.escape(name) + r'\b', re.I)
    write_rx = re.compile(r'\b' + re.escape(name) + r'\s*(?:\[[^\]]*\])?\s*=(?!=)', re.I)
    aw = rd = ad = 0
    files_hit = 0
    ptr = None
    for path, text in cls_files:
        hits = list(rx.finditer(text))
        if not hits:
            continue
        files_hit += 1
        a = len(addr_rx.findall(text))
        w = len(write_rx.findall(text))
        ad += a
        aw += w
        rd += max(0, len(hits) - a - w)
        if ptr is None:
            line = text.count('\n', 0, hits[0].start()) + 1
            ptr = '%s:%d' % (path, line)
    return aw, rd, ad, files_hit, ptr


def suggest_level_map(rows):
    m = {}
    for r in rows:
        try:
            m[int(r['offset'], 16)] = r
        except (TypeError, ValueError):
            continue
    return m


def classify(row, cls, pdb_names):
    """suggest 行 → (verdict, reason_category)；区分 PDB 不覆盖 / 无同名 / 类型不符。"""
    lvl = (row or {}).get('suggest_level') or ''
    if lvl.startswith('B'):
        return '可定名', 'B_candidate'
    if cls not in pdb_names:
        return '需IDA', 'pdb_not_covered'
    if row is None:
        return '需IDA', 'no_suggest_row'
    if row.get('pdb_name') is None:
        return '需IDA', 'no_same_offset_candidate'
    if row.get('type_match') is False:
        return '需IDA', 'type_mismatch'
    if row.get('width_match') is False or row.get('type_match') is None:
        return '需IDA', 'width_or_type_unproven'
    return '需IDA', 'other'


def build():
    classes = load_classes()
    total_members = sum(len(ph) for _, _, _, ph in classes)
    class_names = [c for c, _, _, _ in classes]
    decomp_idx = load_decomp_index(class_names)
    disasm_offs = load_disasm_offsets()
    pdb_names = S.pdb_names_all()

    members = []
    verdict_count = {'可定名': 0, '需IDA': 0, '无访问点': 0}
    reason_count = {}
    kind_count = {}
    classes_summary = []
    access_any = 0
    B_with_access = 0
    levels_with_access = {}

    for cls, doc, all_members, ph in classes:
        sug = S.build_suggestion(cls)[0] or {'members': []}
        lvl_map = suggest_level_map(sug['members'])
        cls_files = decomp_idx.get(cls, [])
        cls_counts = {'class': cls, 'placeholders': len(ph), 'with_access': 0, 'no_access': 0,
                      'can_name': 0, 'need_ida': 0, 'decomp_files': len(cls_files)}
        for m in ph:
            name, off, typ = m['name'], m['offset'], m['type']
            aw, rd, ad, files_hit, ptr = scan_access(cls_files, name)
            sites = aw + rd + ad
            dis_present = off in disasm_offs
            row = lvl_map.get(off)
            if sites == 0 and not cls_files:
                verdict, reason = '需IDA', 'no_class_decomp_corpus'
            elif sites == 0:
                if dis_present:
                    verdict, reason = '需IDA', 'decomp_zero_but_disasm_offset_present'
                else:
                    verdict, reason = '无访问点', 'decomp_zero_and_disasm_offset_absent'
            else:
                access_any += 1
                verdict, reason = classify(row, cls, pdb_names)
                if row:
                    lvl = row.get('suggest_level') or '?'
                    levels_with_access[lvl] = levels_with_access.get(lvl, 0) + 1
                    if lvl.startswith('B'):
                        B_with_access += 1
            verdict_count[verdict] += 1
            reason_count[reason] = reason_count.get(reason, 0) + 1
            kind = placeholder_kind(name)
            kind_count[kind] = kind_count.get(kind, 0) + 1
            members.append({
                'cls': cls, 'offset': '0x%x' % off, 'name': name, 'kind': kind,
                'access_sites': sites,
                'access_kinds': {'write': aw, 'read': rd, 'address': ad},
                'decomp_files_with_hits': files_hit,
                'evidence_ptr': ptr,
                'disasm_offset_present': dis_present,
                'verdict': verdict, 'reason_category': reason,
                'suggest_level': (row or {}).get('suggest_level'),
                'pdb_candidate': (row or {}).get('pdb_name'),
                'type_match': (row or {}).get('type_match'),
                'width_match': (row or {}).get('width_match'),
            })
            if sites:
                cls_counts['with_access'] += 1
            else:
                cls_counts['no_access'] += 1
            if verdict == '可定名':
                cls_counts['can_name'] += 1
            elif verdict == '需IDA':
                cls_counts['need_ida'] += 1
        classes_summary.append(cls_counts)

    # 原因分类只统计「有访问点」的成员（checklist 3）
    access_reason = {}
    for x in members:
        if x['access_sites']:
            access_reason[x['reason_category']] = access_reason.get(x['reason_category'], 0) + 1

    meta = {
        'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        'source': 'data/annotations/structs/*.json 的 known_members 名称（apply 后 IDA 语料同名）',
        'access_source': 'asm/pal3/decomp/<Cls>_*.json 的 decompiled_c 文本出现次数',
        'disasm_source': 'data/status/_disasm_cache.txt 中 +0xNNN 偏移集合（仅作无访问点的二次旁证）',
        'placeholder_regex': S.PLACEHOLDER_RE.pattern,
        'placeholder_total': total_members,
        'placeholder_classes': len(classes),
        'expected_from_hash_108': {'members': PLACEHOLDER_TOTAL_EXPECTED[0], 'classes': PLACEHOLDER_TOTAL_EXPECTED[1],
                                   'match': (total_members, len(classes)) == PLACEHOLDER_TOTAL_EXPECTED},
        'definitions': {
            'access_sites': '占位名在该类全部 decomp 文件中的出现次数（写+读+取址）',
            '可定名': '有访问点且 suggest 等级为 B/B(待核)（类型+宽度均一致）',
            '需IDA': '有访问点但缺确定性证据；或 decomp 零访问但反汇编存在同偏移形（需 xref 归属）',
            '无访问点': 'decomp 零访问且全库反汇编无该 +offset 形',
            'reason_category': '仅对「有访问点」成员分类：type_mismatch / no_same_offset_candidate / '
                               'pdb_not_covered / width_or_type_unproven / other',
        },
    }
    summary = {
        'verdict': verdict_count,
        'access_reason_categories': access_reason,
        'suggest_levels_with_access': levels_with_access,
        'B_candidates_with_access': B_with_access,
        'members_with_access': access_any,
        'members_without_access': total_members - access_any,
        'kinds': kind_count,
    }
    return {'meta': meta, 'summary': summary, 'classes': classes_summary, 'members': members}


def main(argv=None):
    ap = argparse.ArgumentParser(description='占位成员证据可得性普查（只读）')
    ap.add_argument('--out', default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    data = build()
    with open(args.out, 'w') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    s = data['summary']
    print('[census] members=%d classes=%d 可定名=%d 需IDA=%d 无访问点=%d B_with_access=%d'
          % (data['meta']['placeholder_total'], data['meta']['placeholder_classes'],
             s['verdict']['可定名'], s['verdict']['需IDA'], s['verdict']['无访问点'],
             s['B_candidates_with_access']))
    print('[census] access_reason_categories=%s' % json.dumps(s['access_reason_categories'], ensure_ascii=False))
    print('[census] levels_with_access=%s' % json.dumps(s['suggest_levels_with_access'], ensure_ascii=False))
    print('[census] out=%s' % os.path.relpath(args.out, ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
