#!/usr/bin/env python3
"""#155 R8 第六类 oracle 生成器：UICoverFrm 段表/洞面/六列清单。
只读 asm/census/annotation；输出可复跑断言与表 md5。"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASM = ROOT / 'original/PAL3.exe.asm'
CENSUS = ROOT / 'data/status/struct_holes_20261125.json'
ANN = ROOT / 'data/annotations/structs/UICoverFrm.json'

SEG = [
    (0x0000, 72,   'UIListBox 基类',        'UIListBox',       '基类子对象',      'A', 'ctor L450731 call sub_43DCD0'),
    (0x0048, 8,    '窗口矩形占位（无写点）', '待补证',          '—',               'C', '跨度 0x48–0x50=8B；ctor 无写点；扫描面见 §2'),
    (0x0050, 272,  '窗口尺寸+缓冲前段',      'uchar[272]',      '—',               'C', '跨度 0x50–0x160=272B；L450735/L450736 仅写 [58h]/[5Ch]'),
    (0x0160, 524,  '清零缓冲块',            'uchar[524]',      '—',               'C', '跨度 0x160–0x36C=524B；L450737 call sub_431870（512B 清 + [200h..]）'),
    (0x036C, 256,  '未证段（无写点）',       '待补证',          '—',               'C', '跨度 0x36C–0x46C=256B；0 命中；扫描面见 §2'),
    (0x046C, 28,   '布局标量块',            'int[6]+uchar[4]', 'm_layoutParams',  'A', 'L450740 一簇写 46Ch/470h/474h/478h/47Ch/480h/484h/485h/487h'),
    (0x0488, 152,  '容器',                  'UIFrameContainer','m_frameA',        'A-','ctor 同型 152B/表 0x56ADD0；L450751'),
    (0x0520, 180,  '控件对象',              '待补证',          'm_unk_0x520',     'B', 'L450754 call sub_442E10（写表 0x56AE10）'),
    (0x05D8, 608,  '4×152B 容器数组',       'UIFrameContainer[4]','m_frames',     'A-','L450758 `??_L(0x5D8,0x98,4)`'),
    (0x0838, 16,   '四 int 置 -1',          'int[4]',          'm_invalidIdx',    'A', 'L450789 [838h..847h]=-1'),
    (0x0848, 152,  '容器',                  'UIFrameContainer','m_frameB',        'A-','L450751 call sub_4422E0'),
    (0x08E0, 152,  '容器',                  'UIFrameContainer','m_frameC',        'A-','L450751 call sub_4422E0'),
    (0x0978, 7760, '5×1,552B 云层元素数组', 'uchar[7760]',     'm_cloudElements', 'B', 'L450772 `??_L(0x978,0x610,5)`；元素 ctor sub_52BBD0'),
    (0x27C8, 24,   '状态标量',              'int[5]+uchar[4]', 'm_stateBlock',    'A', 'L450797 一簇写 27C8h/27CCh/27D0h/27D4h/27D8h/27DEh/27D9h'),
    (0x27E0, 1368, '对话框 1',              'UIRoleDialog',    'm_dialogA',       'A-','L450777 call sub_4A12F0'),
    (0x2D38, 1368, '对话框 2',              'UIRoleDialog',    'm_dialogB',       'A-','L450786 call sub_4A12F0'),
    (0x3290, 12,   'Logo/特效状态',         'uchar[12]',       'm_logoState',     'A', 'L450801 [3299h]=1；[3290h]/[3294h] 见方法体'),
]

def main():
    asm = ASM.read_text(errors='ignore').splitlines()
    alloc = [i+1 for i,l in enumerate(asm) if re.search(r'\bpush\s+329Ch\b', l)]
    assert alloc == [450474], alloc
    # write boundary within ctor
    ctor = asm[450711:450809]
    offs = []
    for l in ctor:
        for m in re.finditer(r'\[esi\+([0-9A-Fa-f]+)h\]', l):
            offs.append(int(m.group(1),16))
    assert offs and max(offs) == 0x3299, hex(max(offs))
    assert sum(s[1] for s in SEG) == 12952 == 0x329C - 4
    # continuity with one 4B alignment gap at 0x5D4
    pos = 0
    for off,ln,*_ in SEG:
        assert off in (pos, pos + (4 if pos == 0x5D4 else 0)), (hex(off),hex(pos))
        pos = off + ln
    assert pos == 0x329C
    ann = json.loads(ANN.read_text())
    assert ann['binary_size'] == 14952
    assert ann['binary_size'] - 12956 == 1996 == 0x7CC
    d = json.loads(CENSUS.read_text())
    c = [x for x in d['classes'] if x['cls'] == 'UICoverFrm'][0]
    inside = [h for h in c['holes'] if int(h[0],16) < 0x329C]
    outside = [h for h in c['holes'] if int(h[0],16) >= 0x329C]
    assert len(inside) == 13 and sum(h[2] for h in inside) == 1049
    assert len(outside) == 7 and sum(h[2] for h in outside) == 1883
    assert sum(h[2] for h in c['holes']) == 2932
    # six-column table
    lines = ['| 段偏移 | 长度 | 类型 | 拟用名 | 证据等级 | 证据指针 |','|---|---:|---|---|---|---|']
    for off,ln,role,typ,name,lvl,ev in SEG:
        t = typ if lvl in ('A','A-','B') else '待补证'
        n = name if lvl in ('A','A-','B') else '—'
        lines.append(f'| `0x{off:04X}` | {ln} | {t} | {n} | {lvl} | {ev} |')
    table = '\n'.join(lines)
    digest = hashlib.md5(table.encode()).hexdigest()
    print(table)
    print(f'SEGMENTS {len(SEG)} SUM {sum(s[1] for s in SEG)}')
    print(f'HOLES inside {len(inside)}/{sum(h[2] for h in inside)} outside {len(outside)}/{sum(h[2] for h in outside)} total {sum(h[2] for h in c["holes"])}')
    print(f'ALLOC {alloc[0]} WRITE_MAX 0x{max(offs):X} TABLE_MD5 {digest}')
    assert len(SEG) >= 5

if __name__ == '__main__':
    main()
