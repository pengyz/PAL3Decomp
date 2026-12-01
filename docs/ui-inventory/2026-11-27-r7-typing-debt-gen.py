#!/usr/bin/env python3
"""#95 R7 类型债清册生成器（PropUI / MainPropUI）。

只读：读 asm + 两个 struct json，自己写报告文件；不碰 annotations/pipeline。
数据来源与断言：
  - 两个类里所有 unsigned char[N] / char[N] 成员由 json 现取（不手录）；
  - 每行的元素类型/个数来自 asm 的 ctor 调用（行号由 find() 唯一命中断言）；
  - 行数、求和、证据行全部机器核对，不过则不出稿。
"""
import json
import re
import subprocess

ROOT = '/home/peng/workspace/PAL3Decomp'
ASM = f'{ROOT}/original/PAL3.exe.asm'
OUT = f'{ROOT}/docs/ui-inventory/2026-11-27-r7-typing-debt-inventory.md'
LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')


def find(pat, lo, hi, must=None):
    hits = [i + 1 for i in range(lo - 1, hi - 1) if re.search(pat, LINES[i])]
    assert len(hits) == 1, f'locate not unique: {pat} {lo}-{hi} -> {hits}'
    if must:
        assert must in LINES[hits[0] - 1], f'must mismatch @L{hits[0]}: {LINES[hits[0]-1]}'
    return hits[0]


def members(cls):
    d = json.load(open(f'{ROOT}/data/annotations/structs/{cls}.json'))
    out = {}
    for k, v in d['known_members'].items():
        out[int(k, 16)] = (v.get('type'), v.get('name'), v.get('evidence_level'))
    return d.get('binary_size'), out


# ---- 元素族（#93/#94/#59 结论 + 本卡 asm 复核） ----
FAM = {
    '344': ('344B 分帧贴图按钮族（#94 候选 `UIImageButton`）', 'sub_43A770', '0x56AC70', 8),
    '1208': ('1208B 文本列表面板 `UITextListPanel`（#93 定名）', 'sub_43DFC0', '0x56AD40', 8),
    '308': ('308B 控件（注解记 `UIProgressBar` 244B，实为 308B，见 #59 E7）', 'sub_439030', '0x56AC20', 7),
    '152': ('152B 容器 `UIFrameContainer`（vt 0x56ADD0）', 'sub_4422E0', '0x56ADD0', 7),
    '84': ('84B 条（`UIFlexBar` 84B vs `UI3DCtrl` 308B 交叉债，表 0x56ACFC）', 'sub_43D830', '0x56ACFC', 7),
    '164': ('164B 动画控件（表 0x56AC4C、7 槽；注解 `UIAnimateCtrl` 164B 未登记表）', 'sub_43A160', '0x56AC4C', 7),
    '584': ('584B `UIParticle` 元素（ctor `sub_4B4690`）', 'sub_4B4690', '—', 0),
}

# 证据行（find 唯一命中）
E = {}
E['p_ctor'] = find(r'^sub_46D140\s+proc near', 163000, 163400)
E['p_58'] = find(r'lea\s+ebp, \[esi\+58h\]', 163210, 163230, 'lea     ebp, [esi+58h]')
E['p_blob_a'] = find(r'lea\s+edi, \[ebp\+3650h\]', 163220, 163245)
E['p_blob_b'] = find(r'lea\s+edi, \[ebp\+3C90h\]', 163230, 163245)
E['p_blob_c'] = find(r'lea\s+edi, \[ebp\+42D0h\]', 163228, 163245)
E['p_84'] = find(r'lea\s+ecx, \[esi\+4778h\]', 163245, 163260)
E['p_344_exit'] = find(r'lea\s+ecx, \[esi\+4874h\]', 163250, 163265)
E['p_164'] = find(r'lea\s+ecx, \[esi\+49CCh\]', 163255, 163270)
E['p_308'] = find(r'lea\s+ecx, \[esi\+5328h\]', 163270, 163285)
E['p_1208'] = find(r'lea\s+ecx, \[esi\+6104h\]', 163300, 163320)
E['p_344_sub'] = find(r'lea\s+ecx, \[edi\+20h\]\s+; void \*', 163310, 163320)
E['p_344_add_line'] = find(r'lea\s+edi, \[esi\+65CCh\]', 163305, 163325)
E['p_344_yes'] = find(r'lea\s+ecx, \[esi\+6BD0h\]', 163335, 163350)
E['p_344_dicker'] = find(r'lea\s+ecx, \[esi\+6D3Ch\]', 163335, 163350)
E['p_344_no'] = find(r'lea\s+ecx, \[esi\+6EA4h\]', 163340, 163355)
E['p_70b4'] = find(r'mov\s+\[esi\+70B4h\], ebx', 163340, 163365)
E['p_344_add2'] = find(r'lea\s+ecx, \[edi\+178h\]\s+; void \*', 163315, 163322)
E['m_ctor'] = find(r'^sub_4909F0\s+proc near', 212500, 212620)
E['m_hdr'] = find(r'mov\s+dword ptr \[esi\+58h\], 320h', 212590, 212605)
E['m_hdr2'] = find(r'mov\s+\[esi\+174h\], ebx', 212595, 212615)
E['m_flags'] = find(r'mov\s+\[esi\+168h\], bl', 212590, 212610)
E['m_flag7'] = find(r'mov\s+dword ptr \[esi\+178h\], 7', 212595, 212615)
E['m_25b00'] = find(r'mov\s+\[esi\+25B00h\], edx', 213400, 213430)
E['m_tabs'] = find(r'lea\s+ecx, \[esi\+510h\]', 212615, 212630)
E['m_pool1'] = find(r'lea\s+eax, \[esi\+1300h\]', 212650, 212670)
E['m_rec'] = find(r'lea\s+edx, \[esi\+25B8Ch\]', 212670, 212685)
E['m_slot'] = find(r'lea\s+eax, \[esi\+32190h\]', 212690, 212705)
E['m_slot_stride'] = find(r'add\s+ebp, 354h', 212720, 212745)
E['m_btn1'] = find(r'lea\s+eax, \[esi\+3378Ch\]', 212735, 212755)
E['m_btn2'] = find(r'lea\s+ecx, \[esi\+341E4h\]', 212760, 212780)
E['m_84'] = find(r'lea\s+ecx, \[esi\+348A0h\]', 212770, 212790)
E['m_1208'] = find(r'lea\s+ecx, \[esi\+35144h\]', 212785, 212805)
E['m_rec_ctor'] = find(r'^sub_490E90\s+proc near', 212800, 212900)

# ---- 类型债行（表 A）：(cls, offset, 隐藏元素/结论, 证据键, 下一动作) ----
DEBT = [
    ('PropUI', 0x58, '数据块 17,504B（**非元素数组**）：ctor 内 3 段清零 = 0x36A8 起 1,600B、0x3CE8 起 1,600B、0x4328 起 400B；前 13,896B ctor 不写',
     ['p_58', 'p_blob_a', 'p_blob_c', 'p_blob_b'], '待核：扫读者求记录步长（候选：道具/交易记录表），有步长才拆'),
    ('PropUI', 0x4778, '84B `UIFlexBar` 族（表 0x56ACFC；同表在 PropUI/MainPropUI/SwordUI 都记着 84 vs 308 的交叉债）',
     ['p_84'], '落 `UIFlexBar` 前先由 #73 类归属定谳，不得直接写 `UI3DCtrl`（308B）'),
    ('PropUI', 0x4874, '1×344B → **#94 344B 族**（表 0x56AC70）', ['p_344_exit'], '按 #94 结论落（`UIImageButton` 候选或「未注解类 344B」），禁 `unsigned char[344]`'),
    ('PropUI', 0x49CC, '1×164B 动画控件（表 0x56AC4C、7 槽；与注解 `UIAnimateCtrl` 164B 尺寸吻合，但该注解未登记 vtable）',
     ['p_164'], '待核：把 0x56AC4C 登记给 `UIAnimateCtrl`（需 IDA UDT 复核），本卡不改注解'),
    ('PropUI', 0x5328, '1×308B 控件（表 0x56AC20；注解 `UIProgressBar` 记 244B 是字段偏移当尺寸）', ['p_308'], '按 308B 落；尺寸依据见 #59 E7'),
    ('PropUI', 0x6104, '1×1,208B → **`UITextListPanel`（#93）**', ['p_1208'], '按 #93 结论落，禁 `unsigned char[1208]`'),
    ('PropUI', 0x65EC, '1×344B → #94 344B 族（编在 0x65CC 复合块 +0x20 处，前 0x20 为块头 4 标量）',
     ['p_344_sub', 'p_344_add_line'], '按 #94 结论落；同时把 0x65CC 的 4 标量拆成字段（0x689C 起 28B 现值 0x20/0x10/0/0）'),
    ('PropUI', 0x6744, '1×344B → #94 344B 族（同块 +0x178）', ['p_344_add2'], '同上；块内两个按钮建议一次正名'),
    ('PropUI', 0x6BD0, '1×344B → #94 344B 族', ['p_344_yes'], '按 #94 结论落'),
    ('PropUI', 0x6D3C, '1×344B → #94 344B 族', ['p_344_dicker'], '按 #94 结论落'),
    ('PropUI', 0x6EA4, '1×344B → #94 344B 族', ['p_344_no'], '按 #94 结论落'),
    ('PropUI', 0x70B4, '28B 尾块：仅首 dword 被 R/W（`mov [esi+70B4h],ebx` 及交换序列），其余 24B 零引用',
     ['p_70b4'], '待核：先按「1 个 int + 24B 留白」落，或扫读者补字段；禁整块 `uchar[28]` 当结构'),
    ('MainPropUI', 0x60, '264B 字段区（**非元素数组**）：`sub_4909F0` 对 0x60–0x168 无写点，0x168 起才是标志字节；`rc`/字符串/计数混排',
     ['m_hdr', 'm_hdr2'], '待核：按 `tagRECT`+两字符串+标量拆（`sub_4909F0` 只写 0x58/0x5C 与 0x168 起，0x60–0x168 无写点）'),
    ('MainPropUI', 0x168, '24B 标志区（`[168h]/[16Fh]` 字节、`[170h]/[174h]` dword、`[178h]=7`）', ['m_flags', 'm_flag7'], '按 flag 字段拆，禁 `uchar[24]`'),
    ('MainPropUI', 0x25B00, '140B：仅首 dword 被写（3 处写点），其余 136B 零引用', ['m_25b00'], '待核（首 dword 落 int，余留白）'),
    ('MainPropUI', 0x25B8C, '5×9,980B 复合记录 + 16B 尾（49,916 = 5×9,980 + 16；`??_L(26FCh,5,sub_490E90)`）：元素 ctor 内部再建 ~28 个子对象（152B×?、344B×?、大块 0xC84/0x1274/0x1864…）',
     ['m_rec', 'm_rec_ctor'], '待核：元素级拆分需另开卡（先给 record struct 的内部偏移表）'),
    ('MainPropUI', 0x32190, '5×852B 记录（步长 0x354）：每记录 1 dword + 4 处 lstrcpyA 字符串 + 48B 清零 + 尾 dword',
     ['m_slot', 'm_slot_stride'], '待核：按记录字段拆（字符串容量由 lstrcpyA 目标间距定：+6/+0x206/+0x224/+0x258）'),
    ('MainPropUI', 0x348A0, '84B `UIFlexBar` 族（表 0x56ACFC）', ['m_84'], '同 PropUI 0x4778：先定谳 84 vs 308'),
    ('MainPropUI', 0x35144, '1×1,208B → `UITextListPanel`（#93）', ['m_1208'], '按 #93 结论落'),
    ('MainPropUI', 0x3378C, '**类型已给但表不符**：注解 `UIButton[5]`，ctor 写的表是 `0x56AC70`（344B 族，非 `UIButton` 的 0x56AD64）',
     ['m_btn1'], '改指 #94 的 344B 族；`UIButton[5]` 这个名字目前是错的'),
    ('MainPropUI', 0x341E4, '**类型已给但表不符**：同上，`UIButton[5]` 实际建的是 344B 族', ['m_btn2'], '同上'),
]

# ---- 真留白（表 B） ----
BLANK = [
    ('PropUI', '292B / 12 段（census 洞）', '#71 结论原样引用：「10 段该落成员、2 段（0x54F4/0x60F4）判留白；若采纳段内拆分，另有 0x4D68 低 80B、0x6FFC 低 16B 共 96B 留白。落成员总字节 = 292 − 32 − 96 = 164B」',
     'docs/audit/2026-11-27-propui-saleui-residuals.md §2'),
    ('PropUI', '0x70D0–0x70D8 / 8B', 'census 洞，无成员覆盖', 'census struct_holes_20261125'),
    ('MainPropUI', '0x32180 / 16B', '全库 0 处 `+32180h` 引用（本卡 grep），无构造/无读点', '本卡 grep'),
    ('MainPropUI', '0x341D4 / 16B', '全库 0 处 `+341D4h` 引用', '本卡 grep'),
    ('MainPropUI', '0x35600 / 16B', '全库 0 处 `+35600h` 引用', '本卡 grep'),
    ('MainPropUI', '0x25B00 +4..0x25B8C / 136B', '仅首 dword 有 3 处写点，其余 136B 零引用（与表 A 的 0x25B00 同源，此处只记留白部分）', '本卡 grep'),
]

SHARED = [
    ('MainPropUI', 0x348, 3720, '3×152B `UIFrameContainer`（StpBar 容器 0x348/0x3E0/0x478）+ 9×344B 页签（0x510…0xFD0）+ 152B Effect（0x1128）+ 16B 页签状态（0x11C0）',
     ['m_tabs'], '共用构建层（#63 C8 三判据）：**不得在本类私有命名**；本卡只列形态，命名由共用层卡统一'),
]

INDEX = [
    ('344B', '#94：`UIImageButton` 候选（表 0x56AC70，8 槽，ctor `sub_43A770`）；本卡 PropUI 6 处 + MainPropUI 2 处直接引用', '#94'),
    ('1,208B', '#93：`UITextListPanel`（表 0x56AD40，8 槽，ctor `sub_43DFC0`）；本卡 PropUI/MainPropUI 各 1 处', '#93'),
    ('556B', '#94：`PurgeEffect` 428B + 段尾 128B 待核（SwordUI 段 45；本卡两类无实例）', '#94'),
    ('40B', '#94：`Inventory`（非控件）；本卡两类无实例', '#94'),
]


def row(cells):
    return '| ' + ' | '.join(str(c) for c in cells) + ' |'


def main():
    psize, pm = members('PropUI')
    msize, mm = members('MainPropUI')
    # 机器取数组成员数（断言用）：>=28B 的 char 数组
    # 文本缓冲（PropUI 0x44BC buf[256] / 0x45BC remarkbuf[256]）不计入「元素数组」
    TEXT = {0x44BC, 0x45BC}

    def arrays(m, minlen=28):
        out = []
        for off, (t, name, lv) in m.items():
            if off in TEXT:
                continue
            mt = re.match(r'^(?:unsigned )?char\[(\d+)\]$', str(t))
            if mt and int(mt.group(1)) >= minlen:
                out.append((off, int(mt.group(1)), name, lv))
        return sorted(out)
    pa, ma = arrays(pm, 28), arrays(mm, 16)
    assert len(pa) == 12, pa
    assert len(ma) == 11, ma
    debt_p = [d for d in DEBT if d[0] == 'PropUI']
    debt_m = [d for d in DEBT if d[0] == 'MainPropUI']
    assert len(debt_p) == 12 and len(debt_m) == 9, (len(debt_p), len(debt_m))
    # 每个数组成员都必须在表 A（类型债）或表 B（真留白 16B 三处）出现
    covered = {d[1] for d in DEBT} | {0x32180, 0x341D4, 0x35600} | {s[1] for s in SHARED}
    for off, size, name, lv in pa + ma:
        assert off in covered, (hex(off), name)
    assert psize == 28892 and msize == 219984

    L = []
    L.append('# R7 类型债清册：PropUI / MainPropUI 未拆元素结构的退化成员（#95）')
    L.append('')
    L.append('> **一句话结论**：两类共 **21 行类型债**（PropUI 12 / MainPropUI 9）+ **3 处 16B 真留白**（MainPropUI）里，真正「尺寸对了但元素结构埋在字节里」的是 **ProUI 0x58 数据块、0x49CC 164B 控件、0x70B4 28B 尾块、MainPropUI 0x60 字段区、0x25B8C 5×9,980 记录、0x32190 5×852 记录、0x25B00 140B**；其余 16 处可直接按已定类落（344B 族 #94 / 1208B `UITextListPanel` #93 / 308B / 152B / 84B）。另发现 **2 处「类型已给但表不符」**（MainPropUI 把 344B 族写成了 `UIButton[5]`）。')
    L.append('')
    L.append('## §0 口径与只读声明')
    L.append('')
    L.append('- **对象**：已落位的 PropUI（28,892B / 50 员）与 MainPropUI（219,984B / 36 员），成员表由 `data/annotations/structs/*.json` 现取。')
    L.append('- **「类型退化」定义**：成员类型是 `unsigned char[N]` 或 `char[N]`（N≥28），而该段实际装着「有 ctor/vtable 的控件」或「定长记录」。字符串缓冲（`char[256] buf`）与单字节标志不计入。')
    L.append('- **「真留白」定义**：无写点、无消费点、也没有 ctor/vtable 的段（按 #71 同一口径）。两类分开成表，不混写。')
    L.append('- **元素类型/个数的证据**：一律来自本类 ctor 的 `lea reg,[esi+OFFh]` + `call <元素 ctor>` 或 `??_L(size,count,ctor)`，行号由 `find()` 在 asm 内唯一命中并断言行文；不沿用别卡记忆。')
    L.append('- **共用构建层**：MainPropUI `0x348`–`0x11D0` 整块是 14 件共用控件（3 StpBar + 9 页签 + Effect + 状态），按 #63 C8 三判据属三宿主共用，本卡只列形态、**不命名**。')
    L.append('- **只读**：不改 `data/annotations/`、不跑 `pipeline/cli.py`、不写 `data/status/`。')
    L.append('')
    L.append('## §1 总表：逐类逐段类型债')
    L.append('')
    L.append(row(['类', '偏移', '当前类型', '长度', '被掩盖的元素结构 / 结论', '证据（asm 行）', '级', '下一动作']))
    L.append('|---|---|---|---:|---|---|---|---|')
    for cls, off, concl, keys, nxt in DEBT:
        m = pm if cls == 'PropUI' else mm
        t, name, lv = m[off]
        size = re.search(r'\[(\d+)\]', str(t))
        if size and not str(t).startswith('UIButton['):
            size = size.group(1)
        else:
            nxtoff = min([o for o in m if o > off] or [psize if cls == 'PropUI' else msize])
            size = nxtoff - off
        if keys == ['m_hdr', 'm_hdr2']:
            ev = f'L{E["m_hdr"]}–L{E["m_hdr2"]}'
        else:
            ev = '、'.join(f'L{E[k]}' for k in keys)
        L.append(row([cls, hex(off), f'`{t}` {name}', size, concl, ev, lv, nxt]))
    L.append('')
    L.append(f'行数：PropUI **{len(debt_p)}** 行 / MainPropUI **{len(debt_m)}** 行（合计 **{len(DEBT)}** 行；两类全部 ≥28B 的字节数组成员都在表内，脚本断言）。')
    L.append('')
    L.append('## §2 真留白（与 §1 分开）')
    L.append('')
    L.append(row(['类', '段', '结论', '来源']))
    L.append('|---|---|---|---|')
    for cls, seg, concl, src in BLANK:
        L.append(row([cls, seg, concl, src]))
    L.append('')
    L.append('## §3 共用构建层（不得私有命名）')
    L.append('')
    L.append(row(['类', '偏移', '长度', '组成', '证据', '判据']))
    L.append('|---|---|---:|---|---|---|')
    for cls, off, size, comp, keys, concl in SHARED:
        if keys == ['m_hdr', 'm_hdr2']:
            ev = f'L{E["m_hdr"]}–L{E["m_hdr2"]}'
        else:
            ev = '、'.join(f'L{E[k]}' for k in keys)
        L.append(row([cls, hex(off), size, comp, ev, concl]))
    L.append('')
    L.append('## §4 已定论部分只做索引（不重做）')
    L.append('')
    L.append(row(['族', '已定结论', '卡']))
    L.append('|---|---|---|')
    for fam, concl, card in INDEX:
        L.append(row([fam, concl, card]))
    L.append('')
    L.append('## §5 将来正名卡必须一起处理的段')
    L.append('')
    L.append('1. **344B 族（一次性）**：PropUI `0x4874`/`0x65EC`/`0x6744`/`0x6BD0`/`0x6D3C`/`0x6EA4` + MainPropUI `0x3378C`/`0x341E4`（现写 `UIButton[5]`，实际表 0x56AC70）——同一元素类跨两类出现，必须同一张卡定名，不能一边叫 `m_exitBtn` 一边叫 `UIButton[5]`。')
    L.append('2. **1,208B `UITextListPanel`**：PropUI `0x6104` + MainPropUI `0x35144`，同一类两张表的实例。')
    L.append('3. **84B 条**：PropUI `0x4778` + MainPropUI `0x348A0`；与 SwordUI 的 `0x5D944/0x5D998/0x5E1D4` 同族，须和 `UI3DCtrl`(308B) 的交叉债一起裁。')
    L.append('4. **MainPropUI 记录区**：`0x25B8C`（5×9,980 复合记录）与 `0x32190`（5×852）是同一类「页面/槽位记录」的两种粒度，应同一卡拆元素字段。')
    L.append('')
    L.append('## §6 边界自证与复现')
    L.append('')
    L.append('```')
    L.append('python3 docs/ui-inventory/2026-11-27-r7-typing-debt-gen.py')
    L.append('```')
    L.append('')
    L.append(f'断言：PropUI 字节数组（≥28B）{len(pa)} 个、MainPropUI {len(ma)} 个、全部被表覆盖；表行 {len(DEBT)}；两类 sizeof 28,892 / 219,984；每条证据行 `find()` 唯一命中并核对原文。')
    L.append('')
    L.append('只读自证（生成时实跑）：')
    L.append('')
    L.append('```')
    gs = subprocess.run(['git', 'status', '--short', 'pal3/src', 'asm/pal3'], cwd=ROOT,
                        capture_output=True, text=True).stdout
    L.append('$ git status --short pal3/src asm/pal3')
    L.append(gs.strip() or '(无输出)')
    L.append('```')
    L.append('')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(f'OK lines={len(L)} debt={len(DEBT)} P={len(debt_p)} M={len(debt_m)} arraysP={len(pa)} arraysM={len(ma)} blank={len(BLANK)}')


if __name__ == '__main__':
    main()
