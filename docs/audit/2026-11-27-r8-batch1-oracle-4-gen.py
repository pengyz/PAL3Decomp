#!/usr/bin/env python3
"""MainEquipUI oracle 生成器/回读校验（#132）。
只读 data/annotations 与 data/status；断言 76 员 / 40 洞 / 10,148B / 209,008B。
"""
import json, sys, hashlib

ANN = 'data/annotations/structs/MainEquipUI.json'
CEN = 'data/status/struct_holes_20261125.json'
REP = 'docs/audit/2026-11-27-r8-batch1-oracle-4.md'

def main():
    j = json.load(open(ANN))
    c = json.load(open(CEN))
    cls = [x for x in (c['classes'] if isinstance(c['classes'], list) else c['classes'].values())
           if x['cls'] == 'MainEquipUI'][0]
    holes = [(int(a, 16), int(b, 16), n) for a, b, n in cls['holes']]
    assert j['binary_size'] == 209008, j['binary_size']
    assert len(j['known_members']) == 76
    assert len(holes) == 40, len(holes)
    assert sum(n for _, _, n in holes) == 10148
    for a, b, n in holes:
        assert b - a == n
    # ctor 段长求和（与报告 §2 同一分解）
    seg = [72, 16, 8, 8, 256, 4 * 1188, 157708, 60, 84] + [152] * 5 + [164] + [152] * 7 + [152 * 10, 152, 152 * 4] + [1208] + [344] * 3 + [1368] * 3 + [316, 56] + [584 * 60, 20]
    assert sum(seg) == 209008, sum(seg)
    # 报告回读：40 行表 + 尺寸行
    txt = open(REP, encoding='utf-8').read()
    rows = [l for l in txt.splitlines() if l.startswith('| ') and '| `0x' in l and l.count('|') >= 7]
    print('report table rows', len(rows))
    assert len(rows) >= 40, len(rows)
    print('ann md5', hashlib.md5(open(ANN, 'rb').read()).hexdigest())
    print('report md5', hashlib.md5(txt.encode()).hexdigest())
    print('PASS 76 members / 40 holes / 10148B / 209008B / seg-sum', sum(seg))
    return 0

if __name__ == '__main__':
    sys.exit(main())
