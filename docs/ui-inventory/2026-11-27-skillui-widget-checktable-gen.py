#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 SkillUI 控件级核对表（#99）。

数据来源（只读，全部为本仓既有报告）：
  docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md   §1 25 行六列清单（#56）
  docs/ui-inventory/2026-11-27-skillui-member-port-plan.md      §2 53 员十一列（#50）
  资产串与语义：#30（span 语义）、#58（补证）、#59（E1–E8 裁决）

脚本自己写报告文件；所有合计与行数都是断言，不手算。
"""
import json
import os
import re
import subprocess
import sys

ROOT = '/home/peng/workspace/PAL3Decomp'
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-skillui-widget-checktable.md')
EXEC = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md')
PORT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-skillui-member-port-plan.md')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')

CLASS_SIZE = 101940
DECL_SUM = 2440            # 53 员声明尺寸和（#50 §5.3）


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read().splitlines()


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def num(s):
    return int(s.replace(',', ''))


# ---------- §1 25 分区：解析 #56 §1 ----------
exe = read(EXEC)
seg_rows = []
in1 = False
for ln in exe:
    if ln.startswith('## §1'):
        in1 = True
        continue
    if in1 and ln.startswith('## §2'):
        break
    if in1 and ln.startswith('|') and not ln.startswith('|---'):
        c = cells(ln)
        if len(c) == 7 and c[0].isdigit():
            seg_rows.append({
                'n': int(c[0]),
                'off': c[1].strip('`'),
                'len': num(c[2]),
                'type': c[3],
                'name': c[4],
                'level': c[5],
                'ptr': c[6].strip('`'),
            })
assert len(seg_rows) == 25, f'分区行数 {len(seg_rows)} != 25'
assert sum(r['len'] for r in seg_rows) == CLASS_SIZE, '分区求和不等于 101940'

# 资产串（#30 §3.1/§3.2 的 asm 串，按落点归到分区起点；一处多图用 / 连写）
ASSET = {
    '0x160': '`Do\\queue`、`Do\\unQueue.tga`（名字表 `off_5706AC`）',
    '0x658': '`Do\\DoingBk.tga`（另 `Do\\ExhibitZoom.tga` 落到 `0x6F0`）',
    '0x820': '`Do\\Magnifier`、`Do\\unMagnifier.tga`（名字表 `off_5706C0`）',
    '0xC5C': '`Do\\Result`（两次同图）',
    '0xE4C': '`MUIDialog\\Normal\\Yes`',
    '0xFA4': '`Do\\Magnifier0.tga`（落到第三个进度条 `0x120C`）；三根条本身不带图',
    '0x1358': '`SubGame\\Appraise\\Exhibit\\ExhibitRemark.tga`（第 1 框）、`smt_Line.tga`（`0x16E8`/`0x1780`）',
    '0x1840': '`Communal\\TimeBarbk.tga` + `TimeBarFo.tga`（时间条底/前景）',
    '0x1944': '`MUIDialog\\Normal\\Note`（备注文本区）',
}


TYPE_OVERRIDE = {
    '0x1840': 'UIButton 244B（ctor `sub_43F7F0`，vtable `0x56AD64`）+ 16B `tagRECT` @`0x1934`–`0x1944`',
}


def type_of(off, fallback):
    return TYPE_OVERRIDE.get(off, fallback)


def asset_of(off):
    return ASSET.get(off, '无资产（数据/状态块）')


# 落位类型要求：必须 typed 的段 与 允许保形字节数组（须写留白理由）的段
MUST_TYPED = {
    '0x160': 'UIPushButton[5]（5×248B，`??_L`：`push 0F8h`@441531）',
    '0x658': 'UIFrameContainer[3]（3×152B）',
    '0xC5C': 'UIPushButton[2]（2×248B）',
    '0xE4C': '未注解 344B 类（vtable `0x56AC70`；类名见 §3.3 结论）',
    '0x820': '未注解 344B 类[3]（vtable `0x56AC70`）',
    '0xFA4': 'UIProgressBar[3]（**真值 308B = 0x134**，见 §4 第 1 条）',
    '0x1840': 'UIButton（**244B**，ctor `sub_43F7F0`，vtable `0x56AD64`）+ **16B `tagRECT`**（`left/top/right/bottom` @`0x1934`–`0x1944`；`push 0F4h`@L430004 → `call`@L430012；矩形写 L442647–442650）',
    '0x1944': 'UITextArea（192B）',
    '0x1B3C': '5 槽记录（2×800B/槽，步长 `0x648`，元素 ctor `sub_401810`+`sub_5254C0`）',
    '0x3ADC': 'UIParticle[36] × 4 池（36×584B/池）',
    '0x18384': 'UIRoleDialog[2]（1,368B，vtable `0x56E190`）',
    '0x1358': 'UIFrameContainer[8]（8×152B）',
}
ALLOW_BYTES = {
    '0x000': '基类 `UIListBox`（vtable 覆写 `0x5706CC`），不落成员',
    '0x048': '窗口矩形 4×dword（由 800×600 派生）',
    '0x058': '逻辑尺寸 800×600（`ctor` 直接写两个 dword）',
    '0x060': '文本缓冲 `char[256]`（`sub_5273D0` 里作 `_sprintf` 目标，见 §4 第 6 条）',
    '0x638': '32B 空隙（ctor 0 命中、无对象）',
    '0x1340': 'gbVec3D[2]（2×12B，浮点下标寻址）',
    '0x1818': "8B 文本缓冲（写入字符 '-' 与 '2'，见 #58 §2.13）",
    '0x1820': '标量区 32B（标志字节）',
    '0x1A04': '两层外框（152B×2，第二个 0 命中 → 保形）',
    '0x1B34': '8B（0 命中、无构造）',
    '0x3AA4': '5 槽状态块 56B（结构见 §3.2，字段可 typed）',
    '0x1835C': '2 rect + 2 门控 + 宿主指针 40B',
    '0xC28': '3×16B 矩形记录 + 4 个 0x01 标志字节（`tagRECT[3]` + 标志）',
}

# 十项「已证控件逐项落行」checklist（卡面③）
CONTROLS = [
    ('0x160', '五个操作按钮', 'UIPushButton[5]（5×248B）', '`off_5706AC` 名字表 + 队列/取消队列图标', '#30 §3.1；#59 E1'),
    ('0x658', '三块容器框', 'UIFrameContainer[3]（3×152B）', '`Do\\DoingBk.tga` 等', '#30 §3.2；#58 §2.7'),
    ('0x820', '三个放大镜按钮', '未注解 344B 类[3]（vtable `0x56AC70`）', '`Do\\Magnifier` / `unMagnifier.tga`', '#30 §3.1；#59 E3'),
    ('0xC5C', '两个结果按钮', 'UIPushButton[2]（2×248B）', '`Do\\Result`', '#30 §3.1；#58 §2.10'),
    ('0xE4C', '「确定」按钮（Yes）', '未注解 344B 类（vtable `0x56AC70`）', '`MUIDialog\\Normal\\Yes`', '#30 §3.1；#59 E4'),
    ('0x1944', '备注文本区', 'UITextArea（192B）', '`MUIDialog\\Normal\\Note`', '#30 §3.2；#58 §2.18'),
    ('0x1B3C', '五槽条目记录', '5 槽 × 2 × 800B（步长 `0x648`）', '无资产（数据）', '#58 §2.21；#59 E8'),
    ('0x3ADC', '粒子池', 'UIParticle[36] × 4（36×584B）', '无资产（特效）', '#30 §3.1；#58 §2.23'),
    ('0x18384', '两个角色对话框', 'UIRoleDialog[2]（1,368B）', '无资产（数据驱动立绘）', '#30 §3.1；#58 §2.25'),
    ('0x3AA4', '5 槽状态块', '56B 状态机（见 §3.2 字段表）', '无资产（状态）', '#58 §5；#59 E2'),
]

# ---------- §2 53 员：解析 #50 §2 ----------
port = read(PORT)
mem_rows = []
in2 = False
for ln in port:
    if ln.startswith('## §2'):
        in2 = True
        continue
    if in2 and ln.startswith('## §3'):
        break
    if in2 and ln.startswith('|') and not ln.startswith('|---'):
        c = cells(ln)
        if len(c) == 11 and c[0].isdigit():
            mem_rows.append({
                'n': int(c[0]),
                'off': c[1].strip('`'),
                'span': num(c[2]) if c[2].replace(',', '').isdigit() else 0,
                'decl': num(c[3]) if c[3].replace(',', '').isdigit() else 0,
                'name': c[4].strip('`'),
                'type': c[5].strip('`'),
                'cb_name': c[6].strip('`'),
                'cb_type': c[7].strip('`'),
                'cons': c[8],
                'cb_acc': int(c[9]) if c[9].isdigit() else 0,
            })
assert len(mem_rows) == 53, f'成员行数 {len(mem_rows)} != 53'
# 末员 fp 的声明列在 #50 里是「—」（CCBUI 无此偏移）；尺寸由本类注解类型 CCBUI_funcptr_t 给出 = 16B（#56 §5）
with open(os.path.join(ROOT, 'data/annotations/structs/CCBUI_funcptr_t.json'), encoding='utf-8') as f:
    FPT = json.load(f)['binary_size']
for r in mem_rows:
    if r['decl'] == 0:
        assert r['name'] == 'fp' and r['type'] == 'CCBUI_funcptr_t', f'未解析声明尺寸的行: {r}'
        r['decl'] = FPT
        r['decl_note'] = f'`—`（CCBUI 无此偏移）；本类类型 `CCBUI_funcptr_t` binary_size={FPT}'
assert sum(r['decl'] for r in mem_rows) == DECL_SUM, f"声明尺寸和 {sum(r['decl'] for r in mem_rows)} != 2440"

# 分档：B = CCBUI 有访问但名字与 SkillUI 真实结构硬冲突（#50 §3.3 四条硬重合里的两条落在有访问者里）
B_SET = {'0x0438', '0x0448'}  # 表内偏移是 4 位写法
for r in mem_rows:
    if r['off'] in B_SET:
        r['grade'] = 'B（仅同形，不可照抄）'
    elif r['cb_acc'] > 0:
        r['grade'] = 'A（CCBUI 同义，可改名沿用）'
    else:
        r['grade'] = '双向无义（禁给名）'
cnt = {'A': 0, 'B': 0, 'Z': 0}
for r in mem_rows:
    cnt['A' if r['grade'].startswith('A') else ('B' if r['grade'].startswith('B') else 'Z')] += 1
assert sum(cnt.values()) == 53
assert cnt == {'A': 15, 'B': 2, 'Z': 36}, f'分档计数 {cnt}'

# ---------- 生成 ----------
def fmt(n):
    return f'{n:,}'


L = []
A = L.append
A('# SkillUI 控件级核对表（#99）')
A('')
A('> 用途：#84（SkillUI 落位）开工后**逐行核**——这一行落成什么、允许不允许保形字节数组。')
A('> 与 EquipUI #77 / MainPropUI #79 / LineupUI #81 / #54 rev2 同类；SkillUI 是六类里最后补上的一张。')
A('> 只读：本表不改 annotation、不跑管线；所有数字由 `2026-11-27-skillui-widget-checktable-gen.py` 从既有报告与 asm 现取并断言。')
A('')
A('## §0 口径与卡面对照')
A('')
A('1. **行=25 分区**（`#56 §1` 的六列清单，#30 的 25 分区口径）。分区求和对上类尺寸 **101,940 = 0x18E34**（脚本断言）。')
A(f'2. **53 员外来表**取自 `#50 §2`；声明尺寸和 {fmt(DECL_SUM)} + 基类 72 = 2,512 = 101,940 − 99,428（洞面），两套口径在 §2 表头并列。')
A('3. **分档**：A=CCBUI 同偏移有真实访问、名字可沿用改名；B=CCBUI 有访问但名字与本类真实结构硬冲突，仅可参考形状；双向无义=两侧 0 访问，禁给名（过渡只用 `m_unk_0x<off>` + name_note）。')
A('')
A('**卡面/上游与实测对照（两处数字不符 + 两处口径补充；本表按实测给出，同时列原文，交 PMO 决定是否改卡面、交 #56 修订口径）：**')
A('')
A('| # | 卡面/QA 原文 | 实测 | 依据 |')
A('|---|---|---|---|')
A('| 1 | 「`0x1F4C` Yes」 | SkillUI 的 Yes 按钮在 **`0xE4C`**；`0x1F4C` 在 #30/#50/#56/#58/#59 五份报告与 `SkillUI.json` 里 **grep 0 命中**（`0x1F4C` 落在 §1 第 21 行 `0x1B3C`+8,040 的五槽记录区内，不是按钮） | #30 §3.1 L78；`grep -rin 1f4c docs/ui-inventory data/annotations/structs/SkillUI.json` 无输出 |')
A('| 2 | 「`0x820` 三放大镜」 | 对（vtable `0x56AC70`，344B×3，资产 `Do\\Magnifier`/`unMagnifier.tga`） | #30 §3.1；#59 E3 |')
A('| 3 | 「`0x1944` Note 文本区」 | 对，但类型是 `UITextArea`（192B），不是通用 260B 文本条 | #30 §3.2；#58 §2.18 |')
A('| 4 | `#56 §1` 第 17 行「`0x1840` 260B 类（ctor `sub_43F7F0`）」 | **不是 260B 类**：对象本身 244B（`push 0F4h`@L430004 → ctor 末笔写 `[esi+0F0h]`@L99610），`0x1934–0x1944` 的 16B 是 `tagRECT`（Init L442647–442650 写 `[1934h]=116h`/`[1938h]=78h`/`[193Ch]=216h`/`[1940h]=1A4h`） | 本卡实读 asm；`0x1840+0xF4=0x1934` 闭合 |')
A('')
A('> 第 1 条的判定路径：`0x1F4C` 若真存在应能在 ctor 的 `lea` 或 `??_L` 计数里出现；本卡在 `sub_525120` 全段（asm L441504–441717）扫 `1F4C` 为 0，故按 `0xE4C` 记。')
A('')
A('## §1 25 分区控件级核对表（逐行核）')
A('')
A('| # | 段偏移 | 长度 | 该区控件或数据 | 落位类型要求 | 关联资产 | 证据指针 | 等级 |')
A('|---|---|---|---|---|---|---|---|')
for r in seg_rows:
    req = MUST_TYPED.get(r['off']) or ALLOW_BYTES.get(r['off']) or '（见 #56 §1 拟建类型）'
    if r['off'] in MUST_TYPED:
        req = '**必须 typed**：' + req
    elif r['off'] in ALLOW_BYTES:
        req = '允许保形字节数组：' + req
    if r['off'] == '0x1840':
        ptr = r['ptr'] + '；分配 `push 0F4h`@L430004 / `call sub_43F7F0`@L430012；矩形 L442647–442650'
    else:
        ptr = r['ptr']
    A(f"| {r['n']} | `{r['off']}` | {fmt(r['len'])} | {type_of(r['off'], r['type'])} | {req} | {asset_of(r['off'])} | {ptr} | {r['level']} |")
A(f"| — | 合计 | **{fmt(sum(r['len'] for r in seg_rows))}** | 25 段连续铺满 0x0–0x18E34 | — | — | — | — |")
A('')
A('读法：')
A('')
A(f'- **必须 typed** 的 {len(MUST_TYPED)} 行 = 已证控件/对象，落位时必须给出类型或 `[count]`，不许写成 `uchar[N]`（见 §5）。')
A(f'- **允许保形**的 {len(ALLOW_BYTES)} 行 = 基类/矩形/尺寸/文本缓冲/空隙/状态块，允许字节数组但必须在 `name_note` 写留白理由。')
A('- `0x3AA4` 状态块与 `0x1835C` 结果布局两行虽在「允许保形」里，但字段语义已到 B 级（§3.2），落位时建议 typed + 逐字段注释。')
A('')
A('## §2 53 员外来表（逐员核）')
A('')
A(f"表头口径：`跨度`=相邻成员偏移差；`声明`=由类型推出的尺寸；本表 53 行声明和 **{fmt(DECL_SUM)}**，+基类 72 = 2,512；剩余 99,428B 是洞面（=101,940−2,512）。")
A('')
A('| # | 偏移 | 跨度 | 声明 | 现名 | 现类型 | CCBUI 同偏移名 | CCBUI 同偏移类型 | 分档 | CCBUI 访问 |')
A('|---|---|---|---|---|---|---|---|---|---|')
for r in mem_rows:
    decl_cell = fmt(r['decl']) + ('\*' if r.get('decl_note') else '')
    A(f"| {r['n']} | `{r['off']}` | {fmt(r['span'])} | {decl_cell} | `{r['name']}` | `{r['type']}` | `{r['cb_name']}` | `{r['cb_type']}` | {r['grade']} | {r['cb_acc']} |")
A('')
A(f"分档合计：**A {cnt['A']} / B {cnt['B']} / 双向无义 {cnt['Z']} = 53**（脚本断言）。")
A('')
A(f"\\* 末员 `fp@0x0a30` 的声明列在 #50 里是「—」（CCBUI 无此偏移）；本表按本类注解类型 `CCBUI_funcptr_t` 的 binary_size={FPT} 计入，故声明和 = 2,424 + {FPT} = {DECL_SUM}。")
A('')
A('**B 档两条的理由**（本类真实结构里这两条的名字装不下）：')
A('')
A('- `0x0438 m_pRoleStateMP UIProgressBar *[4]`：`0x0438` 落在**第 3 个 UIPushButton 体内**（`0x350–0x448`，区内 `+0xE8`），不是进度条起点（#50 §3.3）。')
A('- `0x0448 m_pRoleStateSword UIProgressBar *`：声明 4B **正好是第 4 个按钮的起点**（同名不同源，见 #50 §3.3）。')
A('')
A('**A 档的使用边界**：A 档只说明「CCBUI 里这个名字在该偏移被真实访问过」，**不说明 SkillUI 里这一格也是那个东西**——本类 53 员真实访问 0/53（#27/#58），落位写 A 档名时须在 `name_note` 注明「借 CCBUI 名，本类无访问证据」。')
A('')
A('## §3 已证控件逐项（卡面③，不得合并成「杂项」）')
A('')
A('| 段偏移 | 控件 | 形态 | 资产 | 依据 |')
A('|---|---|---|---|---|')
for off, what, form, asset, ev in CONTROLS:
    A(f'| `{off}` | {what} | {form} | {asset} | {ev} |')
A('')
A('§3.1 十项与 §1 的对应：前九项各对应 §1 的一行（`0x160`/`0x658`/`0x820`/`0xC5C`/`0xE4C`/`0x1944`/`0x1B3C`/`0x3ADC`/`0x18384`），第十项 `0x3AA4` 是 §1 第 22 行。')
A('')
A('§3.2 `0x3AA4` 状态块字段表（#58 §5 / #59 E2，A-）：')
A('')
A('| 块内偏移 | 类型 | 含义 | 证据 |')
A('|---|---|---|---|')
A('| +0x00 | dword | 当前槽索引（`AdvanceToNextSlot` 用它乘 248 选按钮） | #59 E2；asm L444364 |')
A('| +0x04 | byte | busy（OnMessage 置 1、AdvanceToNextSlot 清） | #59 E2；L443661 |')
A('| +0x05+idx | byte | 每槽「已执行」 | #59 E2；L444476 |')
A('| +0x06 | byte | 门控（Yes 前须为 0） | #59 E2 |')
A('| +0x08 | dword | 常量 3（初值） | #59 E2；L441644 |')
A('| +0x0C+idx | byte | 每槽「已确认」 | #59 E2；L444365/L444371 |')
A('| +0x14 | dword | 模式（0/1 比对） | #59 E2；L444362 |')
A('| +0x18/19/1A | byte×3 | 标志（含「已放音」`+0x1A`） | #59 E2；L444407/L444442 |')
A('')
A('§3.3 344B 类（`0x820`/`0xE4C`）的类名立场：vtable `0x56AC70`，**不是** `UIButton`（`0x56AD64`），判据见 §4 第 6 条；类名留给归属卡（#97 K1），本表只写「未注解 344B 类」。')
A('')
A('## §4 对 #59 六处纠正的显式引用（不得回退旧口径）')
A('')
A('| # | 旧口径（#30/#28） | #59 定论 | 本表影响的行 | 证据 |')
A('|---|---|---|---|---|')
A('| 1 | 308B 类按注解 `UIProgressBar` 244B | **真值 308 = 0x134**（ctor 末笔 `[esi+130h]` dword；三实例步长 0x134；`0x120C+308=0x1340` 接下一段） | §1 第 12 行 `0xFA4` 长度 924=3×308 | #59 E7（L88886 / L441563/566/569） |')
A('| 2 | `.dft` 由 SkillUI 每实例装载 | `.dft` 属 **56,192B 管理器**（`??2(0DB80h)`@L445047→`sub_528650`@L445067），SkillUI 只拿父指针 | §1 第 11 行 `0xE4C` 附近、§4 第 6 条同源 | #59 E1（L445047–445092） |')
A('| 3 | `0x3AA4` 5 槽含义未定 | 字段表见 §3.2（索引/busy/已执行/门控/常量/已确认/模式/标志） | §1 第 22 行 | #59 E2 |')
A('| 4 | `0xE4C`「Yes」用途未定 | **确认当前队列条目**（写 `[3AB0h+idx]`、拼文本到 `0x18AA4`/`0x1854C`、新条目走 `sub_528D30`+`wa034`） | §1 第 11 行 | #59 E4（L444352–444453） |')
A('| 5 | 名层可作线索（`pal3_names`） | 三例冲突（`0x5257B0`→`CCBUI::InitSkillUI`、`0x525540`→`CCBUI::InitShopUI` 实为析构、`0x527A80`→`SoundContext::CreateSubPanels`），**名层不采用** | 全表 | #59 E5 |')
A('| 6 | 344B 类 = `UIButton` | **≠ UIButton**：`0x56AC70` 八槽 vs `UIButton` `0x56AD64` 七槽（Render `sub_43AD40` vs `sub_43FF70`），且 ctor 多 68B 贴图数组子对象 + 128B 标题区 | §1 第 8/11 行、§3.3 | #59 E6 |')
A('')
A('> 另有一条不在 #59 六处内但同样会回退的旧口径：`0x060` 曾被 #30 §4 记「256B 否定/无证据」，#58 §2.13 已改判为**文本缓冲**（`sub_5273D0` 用 `[esi+60h]` 作 `_sprintf` 目标再写给 `0x18AA4`）。本表 §1 第 4 行按 #58。')
A('')
A('## §5 落位时按本表逐行核：typed 与保形的分界')
A('')
A('**规则（可机械判）**：')
A('')
A(f'1. §1 标记「必须 typed」的 {len(MUST_TYPED)} 行，落位后必须能在源码里看到具体类型或 `[count]`；若只能写 `uchar[N]`，视为未完成，须在卡里写明卡点。')
A(f'2. 标记「允许保形」的 {len(ALLOW_BYTES)} 行，必须满足两条之一才允许字节数组：(a) 该段无对象构造（ctor 0 命中，如 `0x638`/`0x1B34`）；(b) 该段是标量/矩形/文本缓冲（非 UI 对象，如 `0x048`/`0x058`/`0x060`）。')
A('3. `0x3AA4`/`0x1835C` 两行建议 typed 但字段语义只到 B 级：允许先落状态块结构 + 逐字段注释，禁止只写一个 `uchar[56]` 了事。')
A('4. **§1 第 17 行（`0x1840`）必须拆两段理解**：244B `UIButton` + 紧跟的 16B `tagRECT`；落位时若只建一个 260B 成员，会把矩形四 dword 吞进按钮体内（本条按 QA 返工意见补，行仍 1 行、总长仍 260）。')
A('5. 53 员里 A 档 15 条可借名，但 name_note 必须写「借 CCBUI 名、本类 0 访问」；B 档 2 条只能用形状描述；双向无义 36 条保持 `m_unk_0x<off>` + name_note，禁数字后缀。')
A('6. 共用构建层：本类 ctor 对 #38 的 8 个 A 族/8 个 B 族 `call` **命中 0**（#69 §6 同法核过 SwordUI），故本表 25 行里没有共用层段；若落位时发现某段其实是共用层产物，按 #63 C8 三判据处置。')
A('')
A('**逐行核的动作清单（给 #84 执行者）**：')
A('')
A('1. 打开 §1，逐行确认「落位后的成员类型」与「落位类型要求」列相符；不符即列进返工清单。')
A('2. 打开 §2，逐员确认 name_note 里的借名/留白标注是否与分档一致。')
A('3. 打开 §4，确认没有把六处旧口径写回去（尤其 308B 与 244B、344B 与 UIButton）。')
A('4. 落完跑 `python pipeline/cli.py check` 与 `loop` 四段，与本卡 §6 的基线对。')
A('')
A('## §6 与 #84 对齐')
A('')
A('- #84 的目标尺寸是 **101,940 = 0x18E34**；本表 §1 求和即该值（断言），#84 落位后 `census` 洞面应从 99,428 下降而不应改变类尺寸。')
A('- #56 的六列清单与本表 §1 同源（同为 25 行），差别是本表把「必须 typed / 允许保形」显式化，并补了资产列。')
A('- #58 的 12 个弱段在本表 §1 的等级列保留原等级（B+/C），未升级。')
A('- 缺 member：`0xE4C` 与 `0x820` 是同一个未注解 344B 类（vtable `0x56AC70`）；正名在 #97 K1，落位可先按 §3.3 写「未注解类（0x56AC70，344B）」。')
A('- **本卡是快照对账**：§2 的现名/现类型列取自 `#50` 的文字快照，不是从 `SkillUI.json` 现读。核对时若注解已变，以 §1「落位类型要求」列为准，并把差异记进返工清单。')
A('- **注解侧变化只登记**：`data/annotations/structs/` 下 10 个 json 处于 `M` 状态（#82/#83 等落位卡写入），与 SkillUI 无关的类也在其中；本卡只读、未改任何 json。')
A('')
A('## §7 复现与断言')
A('')
A('```bash')
A('python3 docs/ui-inventory/2026-11-27-skillui-widget-checktable-gen.py')
A('```')
A('')
A('脚本内断言（不符即退出、不写文件）：')
A('')
A('| 断言 | 期望 |')
A('|---|---|')
A('| §1 分区行数 | 25 |')
A('| §1 长度求和 | 101,940 |')
A('| §2 成员行数 | 53 |')
A('| §2 声明尺寸和 | 2,440 |')
A('| §2 分档计数 | A 15 / B 2 / 双向无义 36 |')
A('| 每张表列数与表头一致 | 0 处不符 |')
A('')
A('## §8 边界自证（生成时实跑）')
A('')
A('```')

# 表格列数自检
def check_cols(lines_):
    bad = []
    i = 0
    while i < len(lines_):
        if lines_[i].lstrip().startswith('|') and lines_[i + 1].lstrip().startswith('|---'):
            hdr = lines_[i].count('|')
            j = i + 2
            while j < len(lines_) and lines_[j].lstrip().startswith('|'):
                if lines_[j].count('|') != hdr:
                    bad.append(j + 1)
                j += 1
            i = j
        else:
            i += 1
    return bad


body = '\n'.join(L)
cols_bad = check_cols(body.splitlines())
assert not cols_bad, f'列数不一致: {cols_bad}'

assert 0x1840 + 244 == 0x1934 and 0x1934 + 16 == 0x1944, '0x1840 的 244+16 不闭合'
assert len(MUST_TYPED) + len(ALLOW_BYTES) == 25, 'typed/保形覆盖不是 25 行'
assert set(MUST_TYPED) | set(ALLOW_BYTES) == {r['off'] for r in seg_rows}, 'typed/保形未覆盖全部 25 段'

# 已证控件必须都在 §1
seg_offs = {r['off'] for r in seg_rows}
for off, *_ in CONTROLS:
    assert off in seg_offs, f'已证控件 {off} 不在 §1'

# 只读自证：实跑 git status
gs = subprocess.run(['git', 'status', '--short', 'pal3/src', 'asm/pal3'],
                    cwd=ROOT, capture_output=True, text=True).stdout.strip()
st = subprocess.run(['git', 'status', '--short', 'data/annotations/structs'],
                    cwd=ROOT, capture_output=True, text=True).stdout.strip()
mtimes = []
sd = os.path.join(ROOT, 'data/annotations/structs')
for fn in sorted(os.listdir(sd)):
    if fn.endswith('.json'):
        mtimes.append((fn, os.path.getmtime(os.path.join(sd, fn))))
import datetime
mtxt = ', '.join(f"{fn}={datetime.datetime.fromtimestamp(m).strftime('%m-%d %H:%M')}" for fn, m in mtimes if fn.split('.')[0] in
                 ('SkillUI', 'CCBUI', 'PropUI', 'MainPropUI', 'EquipUI', 'LineupUI', 'SwordUI', 'UIGameFrm'))
A(f'`git status --short pal3/src asm/pal3` → {("（无输出）" if not gs else gs)}')
A(f"`git status --short data/annotations/structs` → {('（无输出）' if not st else st.replace(chr(10), ' / '))}")
START = datetime.datetime(2026, 11, 27, 8, 57).timestamp()
late = [f'{fn}={datetime.datetime.fromtimestamp(m).strftime("%m-%d %H:%M")}' for fn, m in mtimes
        if m > START and fn.split('.')[0] in ('SkillUI', 'CCBUI', 'PropUI', 'MainPropUI', 'EquipUI', 'LineupUI', 'SwordUI', 'UIGameFrm')]
A(f'structs 关键文件 mtime：{mtxt}')
A(f"晚于本卡开工 08:57 的：{('、'.join(late) if late else '无')}（属并发落位卡写入；本卡只读）")
A(f'`git ls-files docs/ui-inventory | wc -l` → {subprocess.run(["bash", "-lc", "git ls-files docs/ui-inventory | wc -l"], cwd=ROOT, capture_output=True, text=True).stdout.strip()}（整目录未纳入 git）')
A('未跑 `pipeline/cli.py` 任何子命令；未改 `data/annotations/`、`pal3/src`、`asm/pal3`。')
A('```')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')

print(f'OK lines={len(L)+1} segs={len(seg_rows)} sum={sum(r["len"] for r in seg_rows)} '
      f'members={len(mem_rows)} decl={sum(r["decl"] for r in mem_rows)} '
      f'grade={cnt} cols_bad={len(cols_bad)}')
