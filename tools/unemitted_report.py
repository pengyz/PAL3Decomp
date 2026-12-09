#!/usr/bin/env python3
"""never_emitted 五桶可复跑报告（#631）。

输入（四类，运行会打印来源与条数）：
  1) data/status/link_unresolved_attribution.json 的 bucket=='never_emitted' 行（48 条）
  2) asm/pal3/decomp/*.json        —— PAL3 decomp 体（key=address）
  3) asm/pal3/ida_structs.json     —— structs methods（key=0xADDR）
  4) data/annotations/functions.json —— 自由函数条目（key=0xADDR）

判据（与 #630 定谳同一套，见 docs/audit/2026-12-10-never-emitted-triage.md）：
  A_relocate   VA 有 PAL3 decomp 体，且该 VA 已有方法/函数条目（现命名可能不同）
  B_need_entry VA 有体但无条目；或无 decomp 但首指令是合法序言
  C_no_body    无 decomp 且首字节落在指令中间（VA 非函数起点）
  D_icf        同一 VA 被 ≥2 个符号引用
  unknown      无 VA/证据不足

输出：--out（默认 data/status/never_emitted_triage.json）。
对账：--check <旧报告.json>，差异分 added/removed/bucket_changed 三类；
      无差异退出 0，有差异退出 2（--compare 为同义旧名，保留兼容）。
只读：不跑 codegen/apply/export，不改 annotations/asm。
"""
import argparse
import collections
import glob
import json
import os
import sys

ROOT = os.environ.get('PAL3_ROOT') or (
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.basename(os.path.dirname(os.path.abspath(__file__))) == 'tools'
    else os.getcwd())

BUCKETS = ('A_relocate', 'B_need_entry', 'C_no_body', 'D_icf', 'unknown')

# 首字节不是函数序言 → VA 不在函数起点（与 #630 同一组 hint）
BAD_FIRST = ('pop ds', 'add byte ptr [eax], al', 'and al, 0x54',
             'fstp dword ptr', 'mov ecx, dword ptr')


def load_attribution(path):
    raw = json.load(open(path, encoding='utf-8'))
    rows = [r for r in raw.get('rows', []) if r.get('bucket') == 'never_emitted']
    return raw, rows


def load_decomp(decomp_dir):
    dec = {}
    for p in glob.glob(os.path.join(decomp_dir, '*.json')):
        try:
            d = json.load(open(p, encoding='utf-8'))
        except Exception:
            continue
        va = d.get('address')
        if va:
            dec[int(va, 16)] = (os.path.basename(p), d.get('name') or '',
                                len(d.get('decompiled_c') or ''))
    return dec


def load_ann(ida_path, functions_path):
    ida = json.load(open(ida_path, encoding='utf-8'))
    funcs = {}
    if os.path.exists(functions_path):
        funcs = {int(k, 16): v
                 for k, v in json.load(open(functions_path, encoding='utf-8')).items()}
    return ida, funcs


def ann_at(va, ida, funcs):
    if va in funcs:
        return 'functions.json', funcs[va].get('name')
    for c, v in ida.items():
        if not isinstance(v, dict):
            continue
        for a, mm in (v.get('methods') or {}).items():
            try:
                if int(a, 16) == va:
                    return f'structs/{c}.json', mm.get('name')
            except Exception:
                pass
    return None, None


def classify(rows, dec, ida, funcs):
    """五桶判定；输入 rows 为 attribution 的 never_emitted 行。"""
    va2 = collections.defaultdict(list)
    for r in rows:
        if r.get('body_va'):
            va2[int(r['body_va'], 16)].append(r)
    out = []
    for r in rows:
        va = int(r['body_va'], 16) if r.get('body_va') else None
        d = dec.get(va) if va else None
        first = (r.get('insns') or [''])[0]
        src, annname = ann_at(va, ida, funcs) if va else (None, None)
        if va is None:
            b, why = 'unknown', '无 VA'
        elif len(va2[va]) > 1:
            b, why = 'D_icf', f'同址{len(va2[va])}符号'
        elif d and d[2] > 20:
            b = 'A_relocate' if src else 'B_need_entry'
            why = f'decomp={d[0]} name={d[1]}'
        elif any(h in first for h in BAD_FIRST):
            b, why = 'C_no_body', '首字节非函数序言（VA 中点/无效）'
        else:
            b, why = 'B_need_entry', '无 decomp 文件（需补条目/重导）'
        out.append({
            'symbol': r['symbol'], 'cls': r.get('class'), 'method': r.get('method'),
            'kind': r.get('kind'), 'refs': r.get('refs'), 'va': r.get('body_va'),
            'unit': r.get('unit'), 'bucket': b, 'why': why, 'first_insn': first,
            'decomp': (d[0] if d else None), 'decomp_name': (d[1] if d else None),
            'ann_src': src, 'ann_name': annname,
            'same_va_symbols': [x['symbol'] for x in va2[va]] if va else [],
        })
    out.sort(key=lambda x: x['symbol'])
    return out


def diff_reports(old_rows, new_rows):
    """三类差异：symbol 只在旧=removed、只在新增=added、两边都在但桶不同=bucket_changed。"""
    old = {r['symbol']: r['bucket'] for r in old_rows}
    new = {r['symbol']: r['bucket'] for r in new_rows}
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(s for s in set(old) & set(new) if old[s] != new[s])
    return {'added': added, 'removed': removed, 'bucket_changed': changed,
            'old_count': len(old), 'new_count': len(new)}


def build_report(source, rows, out_rows):
    cnt = collections.Counter(x['bucket'] for x in out_rows)
    return {
        'source': source,
        'total_never_emitted': len(rows),
        'bucket_counts': {k: cnt.get(k, 0) for k in BUCKETS},
        'rows': out_rows,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--input', default=os.path.join(
        ROOT, 'data/status/link_unresolved_attribution.json'))
    ap.add_argument('--decomp-dir', default=os.path.join(ROOT, 'asm/pal3/decomp'))
    ap.add_argument('--ida', default=os.path.join(ROOT, 'asm/pal3/ida_structs.json'))
    ap.add_argument('--functions', default=os.path.join(
        ROOT, 'data/annotations/functions.json'))
    ap.add_argument('--out', default=os.path.join(
        ROOT, 'data/status/never_emitted_triage.json'))
    ap.add_argument('--check', '--compare', dest='check', default=None,
                    help='与旧报告逐符号对账；有差异退出 2')
    ap.add_argument('--json', action='store_true', help='stdout 只输出 JSON')
    a = ap.parse_args(argv)

    raw, rows = load_attribution(a.input)
    dec = load_decomp(a.decomp_dir)
    ida, funcs = load_ann(a.ida, a.functions)
    print(f'[inputs] attribution={a.input} rows={len(rows)}')
    print(f'[inputs] decomp={a.decomp_dir} files={len(dec)}')
    print(f'[inputs] ida_structs={a.ida} classes={sum(1 for v in ida.values() if isinstance(v, dict))}')
    print(f'[inputs] functions={a.functions} entries={len(funcs)}')

    out_rows = classify(rows, dec, ida, funcs)
    res = build_report(a.input, rows, out_rows)
    text = json.dumps(res, ensure_ascii=False, indent=1, sort_keys=True)

    if not a.json:
        print(f"total={len(rows)} buckets={res['bucket_counts']}")
        for x in out_rows:
            refs = x['refs'] or 0
            print(f"{x['bucket']:14s} {x['va']} refs={refs:<3d} {x['symbol'][:64]}")
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(text + '\n')
        if not a.json:
            print(f'[out] {a.out} sha256={_sha(text + chr(10))}')

    rc = 0
    if a.check:
        old_rows = json.load(open(a.check, encoding='utf-8'))['rows']
        d = diff_reports(old_rows, out_rows)
        print(f"[check] old={d['old_count']} new={d['new_count']} "
              f"added={len(d['added'])} removed={len(d['removed'])} "
              f"bucket_changed={len(d['bucket_changed'])}")
        for k in ('added', 'removed', 'bucket_changed'):
            for s in d[k][:20]:
                print(f'  {k}: {s}')
        rc = 0 if not (d['added'] or d['removed'] or d['bucket_changed']) else 2
    return rc


def _sha(s):
    import hashlib
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


if __name__ == '__main__':
    sys.exit(main())
