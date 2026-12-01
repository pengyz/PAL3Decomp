#!/usr/bin/env python3
"""#97 R7 正名计划生成器：把 #93/#94/#95/#86/#91 合并成给实施用的命名卡清单。

只读：本脚本不读 annotation、不跑管线；数据是五份底稿的结论条目，
写入 docs/ui-inventory/2026-11-27-r7-rename-plan.md（脚本自己写文件）。
断言：行数/字段齐备/命名铁律（禁 slot_/sub_/地址式/数字后缀/_todo_）/
     同族合并宿主数/卡片三件齐备/每条证据指针带卡号。
"""
import re
import subprocess

ROOT = '/home/peng/workspace/PAL3Decomp'
OUT = f'{ROOT}/docs/ui-inventory/2026-11-27-r7-rename-plan.md'

# 宿主类, 偏移/位置, 现名, 拟定语义名, 证据等级, 证据指针, 可否立即改
ROWS = [
    ('344B 分帧贴图按钮族（表 0x56AC70，跨 5 类）',
     'SwordUI 0x5E98(9页签)/0x2BBA4/0x2BD34[5]/0x2C6E4[5]/0x2D390/0x2D4E8/0x5D9EC[5]/0x61294[6]；'
     'PropUI 0x4874/0x65EC/0x6744/0x6BD0/0x6D3C/0x6EA4；MainPropUI 0x3378C[5]/0x341E4[5]；'
     'EquipUI 0x2C48C[6]；RoleStatePanel +0x508/0x660/0x7B8/0x910/0xA68/0xBC0',
     '无（SwordUI 写 `unsigned char[344]`；MainPropUI 写 `UIButton[5]`（错）；EquipUI `0x2C48C` 写 `unsigned char[6][344]`——`UIPushButton[6]` 在 `0x2CC9C`，是 6×248 的另一族，不在本行）',
     '`UIImageButton`（候选，未定谳）',
     'B+', '#94 §1/§2.5（L91303/L91327/L91334/L91371/L91473/L91522）；#86 §2 段48；#95 行 `0x3378C`/`0x341E4`（L212744/L212770）；#93 §3（0x2C48C 澄清）',
     '需补证（类名需 IDA UDT）。定谳前**保持 `unsigned char[344]`（数组形 `uchar[N][344]`）并在 source 标「类名挂账：0x56AC70 未定名」**，不新建地址式类名'),
    ('1,208B 文本列表面板（表 0x56AD40，跨 4 类）',
     'PropUI 0x6104；MainPropUI 0x35144；EquipUI 0x2DB10[6]；SwordUI 0x5F360[6]',
     'PropUI `m_propListBox uchar[1208]`；MainPropUI `m_itemList uchar[1208]`；EquipUI `uchar[6][1208]`；SwordUI `m_WeaponList uchar[1208]`',
     '`UITextListPanel`', 'A-',
     '#93 §2（ctor L96953、表 L97036、行结构 +0x1B4、行数 +0x1B0、顶行 +0x45C、选中 +0x460、滚动 +0x50、Render 逐行绘字）；#94 §3',
     '是（成员类型可改；类名先引用候选并写 name_note）'),
    ('556B = `PurgeEffect`(428B) + 128B 待核',
     'SwordUI 0x5D718', '`m_PurgeEffect uchar[556]`', '`PurgeEffect` + 尾 128B 留白', 'B',
     '#94 §2（ctor L243867：两 gbImage2D 200B @+4/+0xCC、尾字段 L243903 ⇒ 0x1AC=428）；#70 段 45 长 556', '需补证（尾 128B 无写点证据）'),
    ('40B 背包数据对象', 'SwordUI 0x61AA8', '`m_unk_0x61AA8 uchar[40]`', '`Inventory`', 'A-',
     '#94 §4（ctor L18251：vector@0、m_curtype@0x10=-1 L18269、vector@0x14、m_money@0x24 ⇒ 0x28=40 逐字段吻合）', '是'),
    ('164B 动画控件（表 0x56AC4C）', 'PropUI 0x49CC', '`m_categoryWord uchar[164]`', '`UIAnimateCtrl`（候选）', 'B-',
     '#95 行 `0x49CC`（ctor `sub_43A160` L90636：基类 L90656、写表 L90665；表 0x56AC4C@L535628 七槽）', '需补证（注解 `UIAnimateCtrl` 未登记该表，需 IDA UDT 复核）'),
    ('308B 控件（表 0x56AC20）', 'PropUI 0x5328', '`m_modelView uchar[308]`', '`UIProgressBar`（308B 定义）', 'A-',
     '#59 E7（ctor `sub_439030` 末笔 `[esi+130h]` L88886、三实例步长 0x134）；#95 行 `0x5328`', '是（但注解 `UIProgressBar.binary_size=244` 要同卡改，否则类型装不下）'),
    ('84B 条（表 0x56ACFC；与 308B `UI3DCtrl` 交叉债）',
     'PropUI 0x4778；MainPropUI 0x348A0；SwordUI 0x5D944/0x5D998/0x5E1D4',
     '`m_frameBar uchar[84]` / `uchar[84]` / `uchar[84]`', '`UIFlexBar`（暂定）', 'B-',
     '#95 行 `0x4778`/`0x348A0`；#72 §6（SwordUI 三处 84B）；#76/#73 待定谳', '禁改（先裁 84 vs 308，见 K4）'),
    ('17,504B 数据块（非元素数组）', 'PropUI 0x58', '`m_PropData uchar[17504]`', '留白（待核记录步长）', 'C',
     '#95 行 `0x58`（ctor L163220 起三段清零：L163230/L163236/L163238）', '需补证（扫读者求步长，有步长才拆）'),
    ('28B 尾块', 'PropUI 0x70B4', '`m_unk_0x70B4 uchar[28]`', '首 dword int + 24B 留白', 'C',
     '#95 行 `0x70B4`（`mov [esi+70B4h],ebx` L163354；交换序列 L165217/165223/165230）', '需补证'),
    ('264B 字段区', 'MainPropUI 0x60', '`uchar[264]`', '待核（rc + 两字符串 + 标量）', 'C',
     '#95 行 `0x60`（`sub_4909F0` 对 0x60–0x168 无写点；证据行 L212597–L212602）', '需补证（读 InitNPCs/DisplayCaption 写点）'),
    ('24B 标志区', 'MainPropUI 0x168', '`m_pageFlags uchar[24]`', '`m_pageFlags` + 拆 5 字段（+0x168/+0x16F/+0x170/+0x174/+0x178）', 'B-',
     '#95 行 `0x168`（L212599–L212602 写 `[168h]/[16Fh]/[170h]/[174h]`，`[178h]=7`）', '需补证（先按 #91 严格口径重数读写）'),
    ('5×9,980B 复合记录 + 16B 尾', 'MainPropUI 0x25B8C', '`m_pageRecords uchar[49916]`', '留白（元素结构待拆）', 'C',
     '#95 行 `0x25B8C`（`??_L(26FCh,5,sub_490E90)` L212680；元素 ctor 内建 ~28 子对象 L212867–212989）', '需补证（另开元素级拆分卡）'),
    ('5×852B 记录', 'MainPropUI 0x32190', '`m_slotRecords uchar[4260]`', '留白（记录字段待拆）', 'C',
     '#95 行 `0x32190`（内联循环 L212696、步长 `add ebp,354h` L212735）', '需补证'),
    ('140B 字段区', 'MainPropUI 0x25B00', '`uchar[140]`', '首 dword int + 136B 留白', 'C',
     '#95 行 `0x25B00`（仅 3 处 dword 写：L213414/L238050/L262564）', '需补证'),
    ('真留白段（不建成员）', 'PropUI 292B/12 段；MainPropUI 0x32180/0x341D4/0x35600 各 16B', '无（census 洞）',
     '留白（不落成员）', 'A', '#71（292B→10 落 2 留，落成员 164B）；#95 §2（三处 16B 全库 0 引用）', '禁改（不建成员）'),
    ('七槽槽 4（无 `proc` 起点）', 'SwordUI vtable 0x56F29C 槽4 `sub_445B90`', '无', '待核', 'C',
     '#86 §2（槽4 与基类同实现、asm 无 `sub_445B90 proc`；槽0/3/4 分别被 68/27/75 张表登记）', '需补证（查该地址是否落在别函数体内）'),
    ('访问口径受影响的条目（不新名，先重取证）',
     'MainPropUI 0x13700 池 / 0x35A1C / 0x33234；LineupUI 0x25AD8 / 两粒子池「零访问」；PropUI 0x701C',
     '现有描述（引用上游计数）', '不拟名', '待核', '#91 §1/§5（严格口径 S 与文本口径 N 差异；9 行两口径都复现不出）', '禁改（先按 #91 重取证）'),
]

CARDS = [
    ('K1 344B 族类名定名', 'data/annotations/structs/（SwordUI/PropUI/MainPropUI/EquipUI/RoleStatePanel）+ docs/audit/',
     '#94 结论 + IDA UDT 读 0x56AC70 的字段布局；#93 的 0x2C48C 澄清',
     'check 0 new；loop 四段 rc=0；match L1 不降（≥193）；census 不涨；五类同名同表同 size'),
    ('K2 1,208B `UITextListPanel` 落名与内部字段', 'data/annotations/structs/（四类）',
     '#93（8×84B 行结构/行数/顶行/选中/滚动）', 'check 0 new；loop 四段 rc=0；L1 不降；census 不涨；四宿主成员名与内部字段名统一'),
    ('K3 556B `PurgeEffect` 与尾 128B', 'data/annotations/structs/SwordUI', '#94（428B 闭合）', 'check 0 new；loop rc=0；L1 不降；census 不涨；尾 128B 标留白不建成员'),
    ('K4 84B vs 308B 交叉债裁决', 'data/annotations/structs/ + docs/audit/',
     '#76/#73（UIFlexBar 84 vs UI3DCtrl 308）', 'check 0 new；loop rc=0；L1 不降；census 不涨；四类 84B 成员类型一致'),
    ('K5 类型退化成员拆元素结构', 'data/annotations/structs/（PropUI/MainPropUI）',
     '#95（0x58/0x49CC/0x70B4；0x60/0x168/0x25B8C/0x32190/0x25B00）', 'check 0 new；loop rc=0；L1 不降；census 不涨；每段元素级 ctor/步长有 asm 证据'),
    ('K6 访问口径复核后的重取证', 'docs/ui-inventory/（只改报告）', '#91 §1/§5',
     '报告内每条给 S/N 两值；不改 annotation（本卡不改）'),
    ('K7 真留白登记', 'data/status/ + docs/audit/（非本卡写面）', '#71 + #95 §2',
     'census 洞面不涨；留白段不建成员；缺口表登记 offset/长度/无证据理由'),
]

TARGET = {
    'K1': '0x56AC70 类定名（候选 `UIImageButton`）+ 五类各宿主成员类型统一',
    'K2': '`UITextListPanel` 类 + 四宿主成员与内部字段（行数/顶行/选中/滚动/行结构）',
    'K3': '`PurgeEffect`(428B) + SwordUI 尾 128B 留白',
    'K4': '84B 条类（`UIFlexBar` vs `UI3DCtrl`）裁决 + 四类成员类型一致',
    'K5': 'PropUI/MainPropUI 八段字节成员拆元素结构（或留白；84B 两段归 K4，不计入）',
    'K6': '受影响条目的访问计数重取证（S/N 双值）',
    'K7': '真留白段登记（不建成员）',
}

FORBID = [(r'slot_\d', 'slot_N'), (r'sub_[0-9A-Fa-f]{6}', 'sub_XXXXXX'), (r'_todo_', '_todo_'),
          (r'\bcls_[0-9a-fA-F]{4,6}\b', '地址式类名'), (r'[A-Za-z]+_\d+$', '数字后缀')]


def check(name):
    for pat, why in FORBID:
        assert not re.search(pat, name), f'命名铁律违规（{why}）：{name}'


def main():
    # 现名事实断言：直接读两个 struct json，凡本表引用的现名/类型必须与实况一致
    import json as _json
    eq = _json.load(open(f'{ROOT}/data/annotations/structs/EquipUI.json'))['known_members']
    mp = _json.load(open(f'{ROOT}/data/annotations/structs/MainPropUI.json'))['known_members']
    assert eq['0x2c48c']['type'] == 'unsigned char[6][344]', eq['0x2c48c']
    assert eq['0x2cc9c']['type'] == 'UIPushButton[6]', eq['0x2cc9c']
    assert mp['0x3378c']['type'] == 'UIButton[5]', mp['0x3378c']
    assert mp['0x341e4']['type'] == 'UIButton[5]', mp['0x341e4']
    assert len(ROWS) == 17, len(ROWS)
    assert len(CARDS) == 7, len(CARDS)
    for r in ROWS:
        assert len(r) == 7
        assert all(str(x).strip() for x in r), r
        assert r[6].split('（')[0] in ('是', '需补证', '禁改'), r[6]
        assert '#' in r[5], r[5]
        check(r[3])
    for c in CARDS:
        assert len(c) == 4, c
        assert ('check' in c[3]) or ('不改' in c[3]) or ('留白' in c[3]), c
    # 同族合并宿主数
    assert ROWS[0][1].count('；') >= 3 and 'SwordUI' in ROWS[0][1] and 'EquipUI' in ROWS[0][1]
    assert ROWS[1][1].count('；') == 3, ROWS[1][1]

    L = []
    L.append('# R7 正名计划：把 #93/#94/#95/#86/#91 合并成可执行的命名卡清单（#97）')
    L.append('')
    L.append('> **这份文档是给实施用的输入，不是分析。** 每行 = 一个待正名对象；每张卡 = 一次可提交的 annotation 改动范围。')
    L.append('> 本轮**不改动任何 annotation**、不跑管线，只产出计划。')
    L.append('')
    L.append('## §0 读法与边界')
    L.append('')
    L.append('- **合并规则**：同一元素族跨类出现时**合并成一行**，在「宿主类与偏移」列列出各宿主——避免后续出现「EquipUI 叫 A、SwordUI 叫 B」的分叉。')
    L.append('- **「可否立即改」三档**：`是` = 证据已齐（A/A-），可直接改成员类型与名；`需补证` = 尺寸/角色已定但类名或字段未证，先补一项证据再改；`禁改` = 有前置裁决或口径未重取，动了会制造新错名。')
    L.append('- **证据指针**只指既有底稿的节 + asm 行号，本卡不新造读数。')
    L.append('- **与 #91 对齐**：凡结论只靠「访问次数」支撑的行（池、记录区、待证字段），一律 `需补证` 或 `禁改`——#91 已证上游计数是文本命中口径（N），与严格口径（S）可差到 0 或数倍，9 行两口径都复现不出。')
    L.append('')
    L.append('## §1 主表：待正名对象（17 行）')
    L.append('')
    L.append('| # | 对象（族/宿主） | 宿主类与偏移 | 现名 | 拟定语义名 | 级 | 证据指针 | 可否立即改 |')
    L.append('|---|---|---|---|---|---|---|---|')
    for i, (fam, hosts, cur, new, lv, ev, act) in enumerate(ROWS, 1):
        L.append(f'| {i} | {fam} | {hosts} | {cur} | {new} | {lv} | {ev} | {act} |')
    L.append('')
    L.append('## §2 同族合并说明（防分叉）')
    L.append('')
    L.append('| 族 | 合并的宿主 | 合并理由 |')
    L.append('|---|---|---|')
    L.append('| 344B（表 0x56AC70） | SwordUI 34 个 / PropUI 6 / MainPropUI 10 / EquipUI 6 / RoleStatePanel 6 | 同一 ctor `sub_43A770`、同一张表、同一 0x158 步长；五类里只有 SwordUI 与 RoleStatePanel 类名一致（未名），PropUI/MainPropUI/EquipUI 现名互相矛盾 |')
    L.append('| 1,208B（表 0x56AD40） | PropUI 1 / MainPropUI 1 / EquipUI 6 / SwordUI 6 | 同一 ctor `sub_43DFC0`、同一张表；四类现名四种写法（`m_propListBox`/`m_itemList`/`uchar[6][1208]`/`m_WeaponList`） |')
    L.append('| 84B（表 0x56ACFC） | PropUI 1 / MainPropUI 1 / SwordUI 3 | 同一张表；且在四类都记着「84 vs 308」交叉债（#76/#73） |')
    L.append('')
    L.append('## §3 正名卡拆分建议（7 张）')
    L.append('')
    L.append('| 卡 | 目标类 / 目标范围 | 写面 | 前置依赖 | 验收口径 |')
    L.append('|---|---|---|---|---|')
    for c in CARDS:
        L.append(f'| {c[0]} | {TARGET[c[0].split(" ", 1)[0]]} | {c[1]} | {c[2]} | {c[3]} |')
    L.append('')
    L.append('**依赖顺序**：`K6`（口径重取证）→ `K4`（84 vs 308 裁决）与 `K1`（344B 类名）→ `K2`（1,208B 落名）→ `K3`、`K5`；`K7` 与实施并行（只登记留白，不建成员）。')
    L.append('')
    L.append('## §4 命名铁律自查（逐条）')
    L.append('')
    L.append('| 禁止形态 | 本表是否出现 | 说明 |')
    L.append('|---|---|---|')
    L.append('| 位置序号占位名（`slot` + 序号） | 否 | 拟名列无；槽位问题（槽4）写成「待核」 |')
    L.append('| 函数地址当名字（`sub` + 十六进制） | 否 | asm 地址只出现在**证据指针**列，不在拟名列 |')
    L.append('| 地址式类名（`cls` + 函数地址） | 否 | 计划里明确禁止继续使用；344B 族给候选 `UIImageButton` 并标「未定谳」 |')
    L.append('| 数字后缀（`m_foo_2`） | 否 | 生成器断言拦截 |')
    L.append('| 下划线 todo 式占位 | 否 | 证不出的一律写「待核 + 下一步动作」 |')
    L.append('')
    L.append('## §5 与 #91 口径复核的对齐')
    L.append('')
    L.append('1. **不成立的证据**：凡「该段有 N 次访问」类描述，若上游用的是文本命中口径（只看 `[esi+X]`），在存在重定基（`add esi,imm`）或索引型（`[esi+eax*4+X]`）的函数里会虚高或虚低。**本表的「级」不给这类行 A**。')
    L.append('2. **二值判据的可用边界**：#91 结论是「S 与 N 同为 0 / 同为 >0 时可用」。因此 §1 第 15 行（真留白）仍可判 `禁改`（两口径同 0），而第 12/13/14 行（记录区/字段区）只能是 `需补证`。')
    L.append('3. **须先重取证的条目**（第 17 行）：MainPropUI `0x13700` 池、`0x35A1C`、`0x33234`；LineupUI `0x25AD8`、两粒子池「零访问」；PropUI `0x701C`。这些条目在重取证前不进任何正名卡。')
    L.append('')
    L.append('## §6 本轮边界自证')
    L.append('')
    L.append('- 本卡**不改任何 annotation**、不跑 `pipeline/cli.py`、不写 `data/status/`；写面仅 `docs/ui-inventory/`。')
    L.append('- 所有证据指针指向既有底稿（#93/#94/#95/#86/#91/#71/#59）；本卡不新增 asm 读数。')
    L.append('')
    L.append('```')
    L.append('python3 docs/ui-inventory/2026-11-27-r7-rename-plan-gen.py')
    gs = subprocess.run(['git', 'status', '--short', 'pal3/src', 'asm/pal3'], cwd=ROOT,
                        capture_output=True, text=True).stdout
    L.append('$ git status --short pal3/src asm/pal3')
    L.append(gs.strip() or '(无输出)')
    L.append('```')
    L.append('')
    txt = '\n'.join(L) + '\n'
    name_cells = [r[3] for r in ROWS] + [r[2] for r in ROWS]
    for cell in name_cells:
        for pat, why in FORBID:
            assert not re.search(pat, cell), f'拟名列/现名列出现禁名（{why}）：{cell}'
    open(OUT, 'w', encoding='utf-8').write(txt)
    print(f'OK lines={len(L)} rows={len(ROWS)} cards={len(CARDS)}')


if __name__ == '__main__':
    main()
