#!/usr/bin/env python3
"""Classify link_census unresolved symbols into five buckets (read-only).

Buckets (fixed order):
  1 crt_boundary        CRT / RTTI / compiler runtime / WinMain
  2 unit_not_linked     definition found in a unit whose S2 status is fail
  3 declared_undefined  no definition: annotation has the method, annotation lacks it, or no codegen emission
  4 signature_mismatch  definition found in an ok+S2-linked unit but the mangled signature still differs
  5 engine_sdk_boundary __imp_ imports / gbengine SDK classes / Win32-D3DX externs

Default census is data/status/link_census.json.  If the live census no longer
has the card's 999 unique symbols (a concurrent window may re-link), --census
auto falls back to `git show HEAD:data/status/link_census.json` and records the
fallback in meta.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CENSUS = REPO / 'data/status/link_census.json'
OUT = REPO / 'data/status/link_unresolved_buckets.json'
STATUS = REPO / 'data/status/probe_census.json'

CRT_NAMES = ('_atexit', '_malloc', '_free', '__purecall', '__CxxFrameHandler',
             '__chkesp', '_fltused', '__security_cookie', '_NtCurrentTeb',
             '_WinMain@16')
CRT_PREFIX = ('_TI', '_CT', '_chk', '__')
SDK_PREFIX = ('_D3DX',)

RE_METHOD = re.compile(r'\b([A-Za-z_]\w*)::(~?[A-Za-z_]\w*)\s*\(')
RE_GLOBAL_DEF = re.compile(r'^\s*(?:[\w:<>,\*&]+\s+)+([A-Za-z_]\w*)\s*\(')


def strip_sym(raw: str) -> str:
    s = raw.strip()
    if s.startswith('(') and s.endswith(')'):
        s = s[1:-1]
    if s.startswith('unresolved external symbol '):
        s = s.split('symbol ', 1)[1]
    return s.strip()


def parse_sym(sym: str):
    """Return (class_or_None, method_or_None)."""
    if sym.startswith('??'):
        m = re.match(r'\?\?([0-9])@([^@]+)@@', sym)
        if m:
            cls = m.group(2)
            return cls, ('~' + cls if m.group(1) == '1' else cls)
        return None, None
    m = re.match(r'\?([^@]+)@([^@]+)@@', sym)
    if m:
        return m.group(2), m.group(1)
    m = re.match(r'\?([^@]+)@@', sym)
    if m:
        return None, m.group(1)
    return None, None


def load_census(which: str):
    meta = {}
    if which == 'head':
        text = subprocess.run(['git', 'show', 'HEAD:data/status/link_census.json'],
                              cwd=REPO, text=True, capture_output=True, check=True).stdout
        return json.loads(text), {'census_source': 'HEAD'}
    d = json.loads(CENSUS.read_text())
    meta = {'census_source': str(CENSUS), 'generated_at': d.get('generated_at'),
            'unique': len(d.get('unresolved') or {})}
    if which == 'auto' and len(d.get('unresolved') or {}) != 999:
        try:
            text = subprocess.run(['git', 'show', 'HEAD:data/status/link_census.json'],
                                  cwd=REPO, text=True, capture_output=True, check=True).stdout
            h = json.loads(text)
            if len(h.get('unresolved') or {}) == 999:
                meta['fallback_head_999'] = True
                meta['live_unique'] = len(d.get('unresolved') or {})
                meta['census_source'] = 'HEAD (live census unique != 999)'
                return h, meta
        except subprocess.CalledProcessError:
            pass
        # HEAD may also have moved; find the most recent commit with 999
        try:
            commits = subprocess.run(['git','log','--format=%H','-20','--','data/status/link_census.json'],
                                     cwd=REPO,text=True,capture_output=True,check=True).stdout.split()
            for c in commits:
                txt = subprocess.run(['git','show',c+':data/status/link_census.json'],
                                     cwd=REPO,text=True,capture_output=True,check=True).stdout
                h = json.loads(txt)
                if len(h.get('unresolved') or {}) == 999:
                    meta['fallback_history_999'] = c
                    meta['live_unique'] = len(d.get('unresolved') or {})
                    meta['census_source'] = 'history commit %s (999)' % c[:12]
                    return h, meta
        except subprocess.CalledProcessError:
            pass
    return d, meta


def build_registry():
    reg = defaultdict(dict)
    class_file = {}
    for f in sorted((REPO / 'data/annotations/structs').glob('*.json')):
        try:
            x = json.loads(f.read_text())
        except Exception:
            continue
        cls = x.get('name') or f.stem
        class_file[cls] = f.relative_to(REPO).as_posix()
        lines = f.read_text(errors='ignore').splitlines()
        for key in ('methods', 'known_methods'):
            for va, m in (x.get(key) or {}).items():
                name = m.get('name') if isinstance(m, dict) else None
                if not name:
                    continue
                ln = next((i + 1 for i, line in enumerate(lines)
                           if re.search(r'"name"\s*:\s*"%s"' % re.escape(name), line)), None)
                reg[cls][name] = {'va': va, 'ref': class_file[cls] + (':%d' % ln if ln else ''),
                                  'sig_model': m.get('sig_model') or {},
                                  'sig_note': m.get('sig_note') or ''}
    return reg, class_file


def scan_definitions():
    """class::method -> [(file,line)]; global name -> [(file,line)]."""
    defs = defaultdict(list)
    for f in sorted((REPO / 'pal3/src').rglob('*.cpp')):
        rel = f.relative_to(REPO).as_posix()
        lines = f.read_text(errors='ignore').splitlines()
        for i, line in enumerate(lines):
            for m in RE_METHOD.finditer(line):
                cls, meth = m.group(1), m.group(2)
                pre = line[:m.start()]
                if '->' in pre or re.search(r'\.\s*$', pre) or pre.strip().endswith('('):
                    continue
                tail = line[m.end():]
                nxt = lines[i + 1] if i + 1 < len(lines) else ''
                if '{' not in tail and not nxt.lstrip().startswith('{'):
                    continue
                defs[cls + '::' + meth].append((rel, i + 1))
            m = RE_GLOBAL_DEF.match(line)
            if m:
                tail = line[m.end():]
                nxt = lines[i + 1] if i + 1 < len(lines) else ''
                if '{' in tail or nxt.lstrip().startswith('{'):
                    defs[m.group(1)].append((rel, i + 1))
    return defs


def scan_uses(names):
    """method/global -> first source reference file:line (best effort)."""
    want = set(n for n in names if n)
    first = {}
    for f in sorted((REPO / 'pal3/src').rglob('*.cpp')):
        rel = f.relative_to(REPO).as_posix()
        for i, line in enumerate(f.read_text(errors='ignore').splitlines()):
            for n in want:
                if n in line and n not in first:
                    first[n] = rel + ':%d' % (i + 1)
        if len(first) == len(want):
            break
    return first


def load_status():
    try:
        d = json.loads(STATUS.read_text())
        return {r['unit']: r.get('status') for r in d.get('s2', {}).get('results', [])}
    except Exception:
        return {}


def classify(census, reg, class_file, defs, status, census_ref=None):
    raw = census.get('unresolved') or {}
    rows = []
    for raw_sym, sites in raw.items():
        sym = strip_sym(raw_sym)
        cls, meth = parse_sym(sym)
        row = {'symbol': sym, 'raw_symbol': raw_sym, 'class': cls, 'method': meth,
               'ref_sites': len(sites),
               'census_ref': (census_ref or {}).get(raw_sym)}
        if sym.startswith('__imp_'):
            bucket, reason = 'engine_sdk_boundary', '导入库 thunk（__imp_）未链接'
        elif sym.startswith('?_TI') or sym.startswith('?_CT') or sym.startswith(CRT_PREFIX) or sym in CRT_NAMES:
            bucket, reason = 'crt_boundary', 'CRT/RTTI/编译器运行时/WinMain'
        elif sym.startswith(SDK_PREFIX):
            bucket, reason = 'engine_sdk_boundary', 'DirectX/Win32 外部符号'
        elif cls and cls.startswith('gb'):
            bucket, reason = 'engine_sdk_boundary', 'gbengine SDK 类（无 repo 实现）'
        else:
            key = (cls + '::' + meth) if cls else meth
            ann = reg.get(cls, {}).get(meth) if cls else None
            sig_note = (ann or {}).get('sig_model') and ''
            full_ann = None
            if cls and cls in reg and meth in reg[cls]:
                full_ann = reg[cls][meth]
            note = (full_ann or {}).get('sig_model') or {}
            # sig_note is not stored in reg; load from class file text later? keep def path primary
            defs_here = defs.get(key, [])
            if defs_here:
                bad = [(f, l) for f, l in defs_here if status.get(f) != 'ok']
                if bad:
                    bucket, reason = 'unit_not_linked', '定义存在但所属单元 S2 fail/未链接'
                    row['definition'] = '%s:%d' % bad[0]
                else:
                    bucket, reason = 'signature_mismatch', '定义在 ok 单元，mangled 仍不匹配'
                    row['definition'] = '%s:%d' % defs_here[0]
            else:
                bucket, reason = 'declared_undefined', '无定义'
                if cls and cls in reg and meth in reg[cls]:
                    row['annotation_ref'] = reg[cls][meth]['ref']
                    row['sig_model'] = reg[cls][meth].get('sig_model')
                    row['sig_note'] = reg[cls][meth].get('sig_note')
                    row['suggestion'] = '注解有条目、生成/链接无定义（codegen 漏发或声明未定义）'
                elif cls and cls in reg:
                    row['annotation_ref'] = (class_file.get(cls) or '') + ':1'
                    row['suggestion'] = '注解缺方法条目（按类注册表补方法/注释）'
                elif cls:
                    row['suggestion'] = '类未注册或 SDK 埋点（先确认归属）'
                else:
                    row['suggestion'] = '全局函数/外部符号（注解缺全局条目或 codegen 漏发）'
        row['bucket'] = bucket
        row['reason'] = reason
        ev = (row.get('annotation_ref') or row.get('source_ref')
              or row.get('definition') or row.get('census_ref'))
        if ev and ev.startswith('link_census:'):
            ev = 'data/status/link_census.json' + ev[len('link_census'):]
        row['evidence_file_line'] = ev
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--census', choices=['auto', 'live', 'head'], default='auto')
    ap.add_argument('--json-out', default=str(OUT))
    args = ap.parse_args()
    census, meta = load_census(args.census)
    reg, class_file = build_registry()
    defs = scan_definitions()
    status = load_status()
    src = meta.get('census_source','')
    text = None
    if src.startswith('history commit '):
        commit = src.split('history commit ')[1].split()[0]
        text = subprocess.run(['git','show',commit+':data/status/link_census.json'],
                              cwd=REPO,text=True,capture_output=True,check=True).stdout
    elif CENSUS.exists():
        text = CENSUS.read_text()
    census_ref = {}
    if text:
        for i, line in enumerate(text.splitlines(), 1):
            for raw_sym in (census.get('unresolved') or {}):
                if json.dumps(raw_sym)[1:-1] in line or raw_sym in line:
                    census_ref.setdefault(raw_sym, 'link_census:%d' % i)
    rows = classify(census, reg, class_file, defs, status, census_ref)
    uses = scan_uses({r['method'] for r in rows if r['method']})
    for r in rows:
        if r['bucket'] == 'declared_undefined' and r['method'] and r['method'] in uses:
            r['source_ref'] = uses[r['method']]
    counts = Counter(r['bucket'] for r in rows)
    order = ['crt_boundary', 'unit_not_linked', 'declared_undefined',
             'signature_mismatch', 'engine_sdk_boundary']
    out = {
        'meta': {'census': meta, 'total': len(rows),
                 'counts': {k: counts.get(k, 0) for k in order},
                 'sum': sum(counts.get(k, 0) for k in order),
                 'rule': 'one symbol -> one bucket; precedence CRT > __imp_ > gb > def/status > no-def'},
        'buckets': {k: [r for r in rows if r['bucket'] == k] for k in order},
    }
    Path(args.json_out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
    print('census:', meta)
    print('TOTAL unique=%d  buckets=%s  SUM=%d' % (
        len(rows), out['meta']['counts'], out['meta']['sum']))
    for k in order:
        reps = out['buckets'][k][:3]
        print('  %-20s %4d  e.g. %s' % (k, counts.get(k, 0),
              ', '.join(r['symbol'][:55] for r in reps)))


if __name__ == '__main__':
    main()
