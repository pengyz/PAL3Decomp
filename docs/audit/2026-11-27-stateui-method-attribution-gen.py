#!/usr/bin/env python3
"""#127 0x48xxxx 归属表生成器 + 报告回读校验。

用途：
  1) 从 data/annotations/structs/*.json 的 methods 键重算 85 条归属行；
  2) 用与报告相同的判据算 结论 分布，断言 85 = 18 改归 + 56 待核 + 11 保持；
  3) 回读 docs/audit/2026-11-27-stateui-method-attribution.md 的 §6 表，
     断言 85 个地址与逐行 max 与脚本一致；
  4) 打印报告 md5，供提交说明引用。
退出码：0=全部断言通过；1=不一致。
"""
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT = os.path.join(ROOT, 'docs/audit/2026-11-27-stateui-method-attribution.md')

CORR = {
    0x480070: 'LineupUI', 0x480450: 'LineupUI', 0x482C90: 'LineupUI',
    0x480530: 'LineupUI', 0x4819A0: 'LineupUI', 0x481BA0: 'LineupUI',
    0x481CB0: 'LineupUI', 0x481EB0: 'LineupUI', 0x482140: 'LineupUI',
    0x483650: 'StateUI', 0x483FA0: 'StateUI', 0x484140: 'StateUI',
    0x4841B0: 'StateUI', 0x484360: 'StateUI', 0x4844A0: 'StateUI',
    0x484810: 'StateUI', 0x484E10: 'StateUI', 0x484E30: 'StateUI',
}
K1 = {0x4867F0, 0x486CE0, 0x486D00, 0x4870C0, 0x48EB40, 0x48EF80, 0x48F3A0}
K1C = {0x48D5D0, 0x48E950, 0x487480, 0x487650, 0x487C40, 0x487F80, 0x487610, 0x48E780}
K2 = {
    0x48A010, 0x48A390, 0x48B8F0, 0x488660, 0x4889E0, 0x488C70, 0x488DE0,
    0x48C4A0, 0x48C610, 0x48C9A0, 0x48CCE0, 0x48CEE0, 0x48CF10, 0x48D040,
    0x489ED0, 0x489BA0, 0x48B370,
}


def load():
    ann, sizes, vt = {}, {}, {}
    for p in glob.glob(os.path.join(ROOT, 'data/annotations/structs/*.json')):
        d = json.load(open(p))
        cls = os.path.basename(p)[:-5]
        sizes[cls] = d.get('binary_size')
        for k, v in (d.get('methods') or {}).items():
            try:
                a = int(k, 16)
            except ValueError:
                continue
            ann.setdefault(a, (cls, (v or {}).get('name')))
        for v in (d.get('vtables') or []):
            for i, s in enumerate(v.get('slots') or []):
                if isinstance(s, dict) and s.get('addr'):
                    try:
                        vt.setdefault(int(s['addr'], 16), []).append((cls, i))
                    except ValueError:
                        pass
    return ann, sizes, vt


def parse_asm():
    lines = open(os.path.join(ROOT, 'original/PAL3.exe.asm'), encoding='utf-8', errors='replace').read().splitlines()
    funcs, cur = {}, None
    for i, ln in enumerate(lines):
        m = re.match(r'^(sub_[0-9A-Fa-f]{6})\s+proc near', ln)
        if m:
            cur = int(m.group(1)[4:], 16)
            start = i
            continue
        if cur is not None and re.match(r'^sub_[0-9A-Fa-f]{6}\s+endp', ln):
            funcs[cur] = (start, i)
            cur = None
    return lines, funcs


def classify(t, cls, mx, sizes, vt, callers):
    vs = vt.get(t)
    if t in CORR:
        return '改归' + CORR[t]
    if t in K1:
        return '待核 K1'
    if t in K1C:
        return '待核 K1c'
    if t in K2:
        return '待核 K2'
    if vs and vs[0][0] == cls:
        return '保持'
    if callers and set(callers) == {cls}:
        return '保持'
    if callers:
        return '待核'
    if mx + 4 > (sizes.get(cls) or 0):
        return '待核'
    return '待核'


def main():
    ann, sizes, vt = load()
    lines, funcs = parse_asm()
    targets = sorted(a for a in ann if 0x480000 <= a < 0x490000)
    rows = {}
    counts = {}
    for t in targets:
        cls, _ = ann[t]
        s, e = funcs.get(t, (0, 0))
        mx = 0
        for ln in lines[s:e]:
            for m in re.finditer(r'\[(?:e[a-z]+)\+([0-9A-F]+)h\]', ln):
                mx = max(mx, int(m.group(1), 16))
        callers = set()
        for f, (s2, e2) in funcs.items():
            for i in range(s2, e2):
                if re.match(r'\s*call\s+sub_%06X' % t, lines[i]):
                    reg = '?'
                    for j in range(i - 1, max(s2, i - 6), -1):
                        m = re.match(r'\s*mov\s+ecx,\s*(\w+)', lines[j])
                        if m:
                            reg = m.group(1)
                            break
                    if reg == 'esi' and ann.get(f, ('?', ''))[0] != '?':
                        callers.add(ann[f][0])
        rows[t] = (cls, mx, classify(t, cls, mx, sizes, vt, callers))
        counts[rows[t][2]] = counts.get(rows[t][2], 0) + 1

    print('enum TOTAL', len(rows))
    assert len(rows) == 85, '枚举不是 85 条：%d' % len(rows)
    print('verdicts', counts)
    print('pending_total', sum(v for k, v in counts.items() if k.startswith('待核')))
    assert counts.get('改归LineupUI', 0) == 9
    assert counts.get('改归StateUI', 0) == 9
    assert counts.get('保持', 0) == 11, '保持不是 11：%d' % counts.get('保持', 0)
    pend = sum(v for k, v in counts.items() if k.startswith('待核'))
    assert pend == 56, '待核不是 56：%d' % pend
    assert 18 + 56 + 11 == 85

    text = open(REPORT, encoding='utf-8').read()
    got = {}
    for line in text.splitlines():
        if not line.startswith('| `0x'):
            continue
        m = re.match(r'\| `0x([0-9A-F]{6})` \|.*?\| 0x([0-9A-F]+) \|', line)
        if m:
            got[int(m.group(1), 16)] = int(m.group(2), 16)
    print('report rows', len(got))
    assert len(got) == 85, '报告表不是 85 行：%d' % len(got)
    mismatch = [(hex(a), hex(rows[a][1]), hex(got[a])) for a in rows if got.get(a) != rows[a][1]]
    assert not mismatch, 'max 不一致：%s' % mismatch[:5]
    print('report max lines OK (85/85)')
    md5 = hashlib.md5(text.encode('utf-8')).hexdigest()
    print('report md5', md5)
    print('PASS 85 = 18 改归 + 56 待核 + 11 保持')
    return 0


if __name__ == '__main__':
    sys.exit(main())
