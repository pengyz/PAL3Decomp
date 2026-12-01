#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R8 第八类 oracle 生成器：UITitle_ArcSave (0xFA4 / 4004B)
断言：分配立即数唯一、ctor 分段和=4004、census 洞段和=2644、
      census 洞覆盖/真无证据分解、六列清单和=4004。
"""
import hashlib, json, os, re, sys
ROOT = os.environ.get('PAL3_ROOT', '/home/peng/workspace/PAL3Decomp')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
CENSUS = os.path.join(ROOT, 'data/status/struct_holes_20261125.json')
CLS = 'UITitle_ArcSave'
TARGET = 4004
SEGMENTS = [
    ('0x0',   72,   'base',      'UIListBox',            'A',  'ctor L182795 sub_43DCD0 -> off_56AD20; bases 注解 UIFrameWnd 错'),
    ('0x48',  16,   'member',    'tagRECT',              'A-', 'InitEquipScreen L183000-183003 写 48/4C/50/54'),
    ('0x58',  24,   'member',    None,                   'B',  'ctor L182824-182829 写 58/5C/60/64/68/6C 六常量；语义未证'),
    ('0x70',  8,    'gap',       None,                   'C',  '无写点：扫描 ctor/dtor/Init/Render/Update/OnMessage/HideAll'),
    ('0x78',  4,    'member',    None,                   'B',  'HideAll L182941/182947 读清零；InitEquipScreen L183252 写'),
    ('0x7c',  4,    'member',    None,                   'B',  'ctor L182830 写0；Render L183485/Update L183519 读'),
    ('0x80',  152,  'subobject', 'UIFrameContainer',     'A-', 'ctor L182796-182798 sub_4422E0（表0x56ADD0）'),
    ('0x118', 152,  'subobject', 'UIFrameContainer',     'A-', 'ctor L182799-182801 sub_4422E0'),
    ('0x1b0', 456,  'subobject', 'UIFrameContainer[3]',  'A-', 'ctor L182802-182809 ??_L(0x98,3,sub_4422E0,sub_442390)'),
    ('0x378', 1032, 'subobject', None,                   'C',  'ctor L182810-182818 三次 sub_43A770(344B/表0x56AC70 未注册；类型待补证)'),
    ('0x780', 2068, 'subobject', None,                   'C',  'ctor L182819-182821 sub_44B850；尺寸=下一段 0xF94 定界，内部布局未证'),
    ('0xf94', 4,    'member',    None,                   'B',  'ctor L182831 写0；本类其余方法 0 访问'),
    ('0xf98', 8,    'gap',       None,                   'C',  '无写点：0xF94 dword 后到 0xFA0 byte 前'),
    ('0xfa0', 1,    'member',    None,                   'B',  'ctor L182832 写1；InitEquipScreen 多处读（L183028/042/059/079/131/176）'),
    ('0xfa1', 3,    'pad',       None,                   'align', '尾对齐 pad；census v3 尾 pad 不计洞'),
]

def parse_range(line):
    m = re.search(r'\+([0-9A-Fa-f]+)h', line)
    return int(m.group(1), 16) if m else None

def main():
    asm = open(ASM, encoding='utf-8', errors='ignore').read().splitlines()
    alloc = [(i + 1, l.strip()) for i, l in enumerate(asm) if re.search(r'push\s+0FA4h', l, re.I)]
    assert len(alloc) == 1, f'alloc count {len(alloc)} != 1'
    assert alloc[0][0] == 123322, alloc[0]
    ctor = [l.strip() for l in asm[182776:182839]]
    assert any('call    sub_47BBF0' in l for l in asm[123320:123340]), 'factory call missing'
    # ctor 写界
    maxw = 0
    for l in ctor:
        off = parse_range(l)
        if off is not None and ('mov' in l or 'lea' in l):
            maxw = max(maxw, off)
    assert maxw == 0xfa0, hex(maxw)
    # 分段和
    total = sum(s[1] for s in SEGMENTS)
    assert total == TARGET, total
    # 洞面（census 当前模型）
    d = json.load(open(CENSUS))
    ent = next(c for c in d['classes'] if c['cls'] == CLS)
    holes = ent['holes']
    hole_sum = sum(h[2] for h in holes)
    assert hole_sum == ent['hole_bytes'] == 2644, (hole_sum, ent['hole_bytes'])
    assert holes == [['0x550', '0xfa4', 2644]], holes
    cov = 0x780 - 0x550 + (0xf94 - 0x780) + 4 + 1  # buttons tail + object + field + byte
    gap = 8
    pad = 3
    assert cov + gap + pad == 2644, (cov, gap, pad)
    true_gap = 8 + 8
    print(f'ALLOC={len(alloc)} line={alloc[0][0]}')
    print('SEGMENTS=%d SUM=%d TARGET=%d' % (len(SEGMENTS), total, TARGET))
    print(f'CENSUS_HOLE_SUM={hole_sum} COVERED={cov} GAP={gap} PAD={pad}')
    print(f'TRUE_GAPS={true_gap} (0x70-0x78 8 + 0xF98-0xFA0 8); tail pad=3 excluded by census v3')
    rows = []
    for off, ln, kind, typ, lvl, ev in SEGMENTS:
        rows.append('| %s | %d | %s | %s | %s | %s |' % (off, ln, kind, typ or '待补证', lvl, ev))
    table = '\n'.join(rows)
    print(table)
    print('TABLE_MD5', hashlib.md5(table.encode()).hexdigest())
    print('PASS')

if __name__ == '__main__':
    sys.exit(main())
