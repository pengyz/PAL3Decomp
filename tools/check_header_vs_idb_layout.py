#!/usr/bin/env python3
"""#760 头-注解布局一致性扫描：对比 include/gbengine/*.h 与 asm/pal3/ida_structs.json。

用法：
  python3 tools/check_header_vs_idb_layout.py [--json out] [--top N]

口径（本次扫描）：
- 只看 gbengine 头里 `class/struct NAME` 且 IDB 有同名结构（size>0）的类。
- header_size 取自头内 `sizeof(NAME) = 0x…` / `sizeof(NAME)==0x…` 注释或断言；取不到记 None（不参与排名）。
- 成员偏移取自 `// +0xNNNN` 行尾注释；与 IDB 成员按名字对齐，输出首个 offset 不一致的成员。
- 差异字节 = |header_size - idb_size|（None 不参与）。
"""
from __future__ import annotations
import argparse, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDB = ROOT / 'asm/pal3/ida_structs.json'
INC = ROOT / 'include/gbengine'

def load_idb():
    d = json.load(open(IDB))
    s = d.get('structs') or d
    out = {}
    for name, v in s.items():
        if not isinstance(v, dict):
            continue
        size = v.get('size') or 0
        members = {}
        for m in (v.get('data_members') or []):
            off = m.get('offset'); nm = m.get('name')
            if isinstance(off, int) and nm:
                members[nm] = off
        out[name] = {'size': size, 'members': members}
    return out

CLASS_RE = re.compile(r'^(?:class|struct)\s+(?:GBAPI\s+)?(\w+)\s*(?::[^{]*)?\{')
SIZE_RE = re.compile(r'sizeof\s*\(\s*(\w+)\s*\)\s*(?:==|=|≈|~)\s*(0x[0-9A-Fa-f]+)')
OFF_RE = re.compile(r'//\s*\+0x([0-9A-Fa-f]{2,8})\b')
NAME_RE = re.compile(r'([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*;')


WINECL = ROOT / 'tools/wine_cl.sh'
WINELINK = ROOT / 'tools/wine_link.sh'
INCLUDE = ROOT / 'tools/compilers/msvc6.0/Include'
VC6LIB = ROOT / 'tools/vc6/Lib'
VC6INC = ROOT / 'tools/vc6/Include'

def probe_sizes(names, headers):
    """用 MSVC6 编译探针取真实 sizeof；失败返回 {}。"""
    import subprocess, tempfile, os
    src = tempfile.NamedTemporaryFile('w', suffix='.cpp', delete=False, dir='/tmp')
    exe = src.name + '.exe'
    src.write('#include <stdio.h>\n')
    for h in headers:
        src.write(f'#include "{h}"\n')
    src.write('int main(){\n')
    for n in names:
        src.write(f'  printf("%s %d\\n", "{n}", (int)sizeof({n}));\n')
    src.write('  return 0;\n}\n')
    src.close()
    obj = src.name + '.obj'
    try:
        r = subprocess.run(['bash', str(WINECL), '/c', '/nologo', f'/I{INCLUDE}', f'/I{VC6INC}', f'/I{ROOT / "include"}', src.name, f'/Fo{obj}'], capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            return {}
        r = subprocess.run(['bash', str(WINELINK), '/nologo', f'/LIBPATH:{VC6LIB}', f'/out:{exe}', obj], capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            return {}
        r = subprocess.run(['wine', exe], capture_output=True, text=True, timeout=120)
        out = {}
        for line in r.stdout.splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[1].isdigit():
                out[parts[0]] = int(parts[1])
        return out
    except Exception:
        return {}
    finally:
        for f in (src.name, obj, exe):
            try: os.unlink(f)
            except OSError: pass

def scan():
    idb = load_idb()
    rows = []
    candidates = []
    for p in sorted(INC.rglob('*.h')):
        lines = p.read_text(encoding='utf-8', errors='replace').splitlines()
        i = 0
        while i < len(lines):
            m = CLASS_RE.match(lines[i].strip())
            if not m:
                i += 1; continue
            name = m.group(1)
            body = []
            depth = lines[i].count('{') - lines[i].count('}')
            j = i + 1
            while j < len(lines):
                depth += lines[j].count('{') - lines[j].count('}')
                body.append((j + 1, lines[j]))
                if depth <= 0:
                    break
                j += 1
            if name in idb and idb[name]['size'] > 4:
                hsize = None
                for _, bl in body:
                    sm = SIZE_RE.search(bl)
                    if sm and sm.group(1) == name:
                        hsize = int(sm.group(2), 16)
                first_bad = None
                for ln, bl in body:
                    om = OFF_RE.search(bl)
                    if not om:
                        continue
                    off = int(om.group(1), 16)
                    nm = NAME_RE.search(bl)
                    if not nm:
                        continue
                    mem = nm.group(1)
                    idb_off = idb[name]['members'].get(mem)
                    if idb_off is not None and idb_off != off:
                        first_bad = {'member': mem, 'header': off, 'idb': idb_off, 'line': ln}
                        break
                candidates.append({'class': name, 'header_file': str(p.relative_to(ROOT)),
                                   'header_size': hsize, 'idb_size': idb[name]['size'],
                                   'first_mismatch': first_bad})
            i = j + 1
    # 缺 sizeof 注释的类用 MSVC6 探针补
    missing = [c['class'] for c in candidates if c['header_size'] is None]
    headers = sorted({str((ROOT / c['header_file']).relative_to(ROOT / 'include')) for c in candidates})
    if missing:
        probed = probe_sizes(missing, headers)
        for c in candidates:
            if c['header_size'] is None and c['class'] in probed:
                c['header_size'] = probed[c['class']]
    for c in candidates:
        hs = c['header_size']
        if hs is None:
            if c['first_mismatch']:
                rows.append({**c, 'delta': 0})
            continue
        if hs != c['idb_size'] or c['first_mismatch']:
            rows.append({**c, 'delta': abs(hs - c['idb_size'])})
    rows.sort(key=lambda r: (-(r['delta'] or 0), r['class']))
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--top', type=int, default=15)
    a = ap.parse_args()
    rows = scan()
    print(f'# 头-注解布局差异类：{len(rows)}（header_size 可读的 {sum(1 for r in rows if r["header_size"] is not None)} 个）')
    print('| # | class | header | IDB | delta | first_mismatch | file |')
    print('|---|---|---|---|---|---|---|')
    for n, r in enumerate(rows[:a.top], 1):
        fm = r['first_mismatch']
        fm_s = f"{fm['member']} hdr=0x{fm['header']:X} idb=0x{fm['idb']:X} (diff {fm['header']-fm['idb']:+d})" if fm else '-'
        hs = f"0x{r['header_size']:X}" if r['header_size'] is not None else '?'
        print(f"| {n} | {r['class']} | {hs} | 0x{r['idb_size']:X} | {r['delta']} | {fm_s} | {r['header_file']} |")
    if a.json:
        json.dump(rows, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'\n[wrote] {a.json}')

if __name__ == '__main__':
    main()
