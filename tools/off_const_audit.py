#!/usr/bin/env python3
"""`off_` 指针 const 化审计（#677 前置，#645/#676 之后的可复跑版）。

判据：一个 `off_*` 全局只要满足
  (a) globals.json 里类型**不是** `const`开头；
  (b) 在所有 PAL3 decomp 体里**只被读**、从没作为左值被写
      （`name = ...` / `name +=/-=` / `name++` / `++name` / `name = NULL` 等）；
就判「可 const 化」，进候选清单。

输入（运行打印来源与条数）：
  data/annotations/globals.json
  asm/pal3/decomp/*.json

输出（--out，默认 data/status/off_ptr_const_audit.json）：
  {generated_at, globals_total, off_total, off_nonconst, candidates:[...], blocked_write:[...], unreferenced:[...]}

只读：不跑 codegen/apply/export，不改 annotations/asm。
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.environ.get('PAL3_ROOT') or (
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.basename(os.path.dirname(os.path.abspath(__file__))) == 'tools'
    else os.getcwd())

GLOBALS = os.path.join(ROOT, 'data', 'annotations', 'globals.json')
DECOMP = os.path.join(ROOT, 'asm', 'pal3', 'decomp', '*.json')
DEFAULT_OUT = os.path.join(ROOT, 'data', 'status', 'off_ptr_const_audit.json')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=DEFAULT_OUT)
    ap.add_argument('--globals', default=GLOBALS)
    ap.add_argument('--decomp', default=DECOMP)
    args = ap.parse_args(argv)

    table = json.load(open(args.globals, encoding='utf-8'))
    entries = table.get('globals', table)
    if not isinstance(entries, dict):
        print('[off-const] globals.json 形态不支持', file=sys.stderr)
        return 1

    off = {}
    for addr, e in entries.items():
        if not isinstance(e, dict):
            continue
        name = str(e.get('name') or '')
        if not name.startswith('off_'):
            continue
        off[name] = {
            'address': addr,
            'type': e.get('type'),
            'const': str(e.get('type') or '').lstrip().startswith('const'),
            'reads': 0,
            'writes': 0,
            'read_in': [],
            'write_in': [],
        }
    print('[off-const] globals=%d / off_=%d / 非const=%d'
          % (len(entries), len(off), sum(1 for v in off.values() if not v['const'])))

    files = sorted(glob.glob(args.decomp))
    print('[off-const] decomp 文件=%d' % len(files))
    names = sorted(off)
    if not names:
        return 0
    pat_read = re.compile(r'(?<![A-Za-z0-9_])(%s)(?![A-Za-z0-9_])' % '|'.join(map(re.escape, names)))
    # 左值形：name = / name += / name -= / name++ / ++name / name-- / --name
    pat_write = re.compile(
        r'(?<![A-Za-z0-9_])(%s)\s*(?:=(?!=)|\+=|-=|\*=|/=|\|=|&=|\^=|<<=|>>=|\+\+|--)'
        r'|(?:\+\+|--)\s*(%s)(?![A-Za-z0-9_])' % ('|'.join(map(re.escape, names)),
                                                   '|'.join(map(re.escape, names))))

    scanned = 0
    for fp in files:
        try:
            d = json.load(open(fp, encoding='utf-8'))
        except Exception:
            continue
        body = d.get('decompiled_c') or d.get('decompiled') or ''
        if not body:
            continue
        scanned += 1
        fn = d.get('name') or os.path.basename(fp)
        for m in pat_read.finditer(body):
            nm = m.group(1)
            if nm in off:
                off[nm]['reads'] += 1
                if len(off[nm]['read_in']) < 3:
                    off[nm]['read_in'].append(fn)
        for m in pat_write.finditer(body):
            nm = m.group(1) or m.group(2)
            if nm in off:
                off[nm]['writes'] += 1
                if len(off[nm]['write_in']) < 3:
                    off[nm]['write_in'].append(fn)
    print('[off-const] 扫描体=%d' % scanned)

    cand, blocked, unref, pool = [], [], [], []
    for nm in names:
        v = off[nm]
        row = {'address': v['address'], 'name': nm, 'type': v['type']}
        if v['const']:
            continue
        if str(v['type']).strip() == 'skip':
            # skip=字面量池条目（不产生定义），const 化无意义；单列统计
            v and pool.append(nm)
            continue
        if v['reads'] == 0 and v['writes'] == 0:
            unref.append(row)
        elif v['writes'] == 0:
            row['reads'] = v['reads']
            row['read_in'] = v['read_in']
            cand.append(row)
        else:
            row['writes'] = v['writes']
            row['write_in'] = v['write_in']
            blocked.append(row)

    out = {
        'generated_at': datetime.datetime.now().isoformat(timespec='seconds'),
        'globals_total': len(entries),
        'off_total': len(off),
        'off_const': sum(1 for v in off.values() if v['const']),
        'off_nonconst': len(off) - sum(1 for v in off.values() if v['const']),
        'candidates': sorted(cand, key=lambda r: r['name']),
        'blocked_write': sorted(blocked, key=lambda r: r['name']),
        'unreferenced': sorted(unref, key=lambda r: r['name']),
        'literal_pool_entries': len(pool),
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('[off-const] candidates=%d blocked_write=%d unreferenced=%d -> %s'
          % (len(cand), len(blocked), len(unref), os.path.relpath(args.out, ROOT)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
