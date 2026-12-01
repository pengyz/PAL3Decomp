#!/usr/bin/env python3
"""R8 第九类 UITitle_YXXX oracle 生成器（只读）。
断言：alloc 唯一(EF8h)/ctor 段和=3832/census 洞 7 段和=1648。
"""
import json, hashlib

SIZE = 0xEF8
SEGMENTS = [
    ("base UIListBox", 0x0, 0x48),
    ("header", 0x48, 0x188),
    ("UITextArea@0x188", 0x188, 0x248),
    ("UIFrameContainer@0x248", 0x248, 0x2E0),
    ("5xUIButton@0x2E0", 0x2E0, 0x998),
    ("UIRoleDialog@0x998", 0x998, 0xEF0),
    ("tail@0xEF0", 0xEF0, SIZE),
]

def main():
    total = 0; prev = 0
    for name, a, b in SEGMENTS:
        assert a == prev, (name, hex(a), hex(prev))
        total += b - a; prev = b
    assert prev == SIZE and total == SIZE, (hex(prev), total)

    d = json.load(open('data/status/struct_holes_20261125.json'))
    c = next(x for x in d['classes'] if x['cls'] == 'UITitle_YXXX')
    holes = c['holes']
    assert c['size'] == SIZE and len(holes) == 7 and c['total_holes'] == 7
    assert sum(h[2] for h in holes) == 1648 == c['hole_bytes']

    md = ["| # | 段 | 起点 | 终点 | 长度 |", "|---:|---|---:|---:|---:|"]
    for i,(name,a,b) in enumerate(SEGMENTS,1):
        md.append(f"| {i} | {name} | 0x{a:X} | 0x{b:X} | {b-a} |")
    table = "\n".join(md)
    print(table)
    print("SEGMENTS", len(SEGMENTS), "SUM", total, hex(total))
    print("HOLES", len(holes), "SUM", sum(h[2] for h in holes))
    print("TABLE_MD5", hashlib.md5(table.encode()).hexdigest())

if __name__ == '__main__':
    main()
