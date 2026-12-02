#!/usr/bin/env python3
"""Read-only code-readability census over pal3/src (generated C++).

Six deterministic metrics (regex/parse rules, one line each):
  raw_offset_access    `*(_DWORD/int/float/char *)(... + 0xNN)`, `this + 0xNN`, `ptr + 0xNN`
  pointer_cast         `(Type *)` / `(const char *)` / `reinterpret_cast<...>`
  unnamed_offset_suffix  `m_<name>_<4hex>` and `m_unk_0x<hex>` pseudo-semantic identifiers
  sub_call             `sub_<hex>(` and `unknown_libname_*` calls
  deref_chain          statement with >=2 nested `*( ... )` plus an offset add
  named_member         `->m_` / `.m_` (higher is better)

No writes to pal3/src / pipeline/; only reads files and prints JSON (or --json-out).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PATS = {
    'raw_offset_access': [
        re.compile(r'\*\(\s*(?:_DWORD|_BYTE|_WORD|int|unsigned|float|double|char|DWORD|BYTE|WORD)\s*\*+\s*\)\s*\([^();]*\+\s*0x[0-9a-fA-F]{1,8}'),
        re.compile(r'\b(?:this|\w+)\s*\+\s*0x[0-9a-fA-F]{3,8}\b'),
    ],
    'pointer_cast': [
        re.compile(r'\(\s*(?:const\s+)?[A-Za-z_][\w:]*\s*\*+\s*\)'),
        re.compile(r'\breinterpret_cast\s*<'),
    ],
    'unnamed_offset_suffix': [
        re.compile(r'\bm_[A-Za-z]\w*_[0-9a-fA-F]{4}\b'),
        re.compile(r'\bm_unk_0x[0-9a-fA-F]{3,}\b'),
    ],
    'sub_call': [
        re.compile(r'\bsub_[0-9A-Fa-f]{6,}\s*\('),
        re.compile(r'\bunknown_libname_\w+\s*\('),
    ],
    'deref_chain': [
        re.compile(r'\*\([^;{}]*\*\([^;{}]*\+[^;{}]*\)'),
    ],
    'named_member': [
        re.compile(r'(?:->|\.)\s*m_[A-Za-z]'),
    ],
}


def files():
    out = []
    for d in ('pal3/src',):
        for pat in ('**/*.cpp', '**/*.h'):
            out += glob.glob(os.path.join(ROOT, d, pat), recursive=True)
    return sorted(p for p in set(out) if os.path.isfile(p))


def count(text, pats):
    n = 0
    for p in pats:
        n += len(p.findall(text))
    return n


def unit_name(path):
    rel = os.path.relpath(path, ROOT)
    return os.path.basename(rel)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--json-out', default=None)
    args = ap.parse_args()

    units = {}
    totals = {k: 0 for k in PATS}
    total_lines = 0
    for f in files():
        try:
            text = open(f, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        row = {k: count(text, v) for k, v in PATS.items()}
        row['lines'] = text.count('\n') + 1
        u = unit_name(f)
        if u in units:  # .h and .cpp with same basename: keep both as separate suffix
            u = os.path.relpath(f, ROOT)
        units[u] = row
        total_lines += row['lines']
        for k in PATS:
            totals[k] += row[k]

    try:
        head = subprocess.check_output(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'],
                                       text=True).strip()
    except Exception:
        head = None
    per_kln = {}
    for k, v in totals.items():
        per_kln[k] = round(v * 1000.0 / total_lines, 3) if total_lines else 0.0
    doc = {
        'head': head,
        'root': 'pal3/src',
        'units': dict(sorted(units.items())),
        'totals': totals,
        'total_lines': total_lines,
        'per_kline': per_kln,
    }
    if args.json_out:
        with open(args.json_out, 'w', encoding='utf-8') as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2, sort_keys=True)
            fh.write('\n')
    if args.json or not args.json_out:
        print(json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(',', ':')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
