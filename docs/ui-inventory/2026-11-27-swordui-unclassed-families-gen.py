#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#94 SwordUI 四个未名尺寸族（344B/556B/1208B/40B）类身份与语义取证 —— 报告生成器（只读）
口径：段/#70 §1 78 段；族=该段构造器；元素数由构造形式推出（单/数组）。
断言不过不出稿；脚本自己写报告文件。
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
SRC70 = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-swordui-ui-semantics.md')
SRC69 = os.path.join(ROOT, 'docs/audit/2026-11-27-swordui-landing-oracle.md')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-swordui-unclassed-families.md')
ANNO = os.path.join(ROOT, 'data/annotations/structs/SwordUI.json')

ASM_LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')


def region(lo, hi):
    return ASM_LINES[lo - 1:hi]


def find(pat, lo, hi, n=1):
    """在 [lo,hi] 窗口内找第 n 个匹配行，返回全局行号；必须命中。"""
    hits = [lo + i for i, ln in enumerate(region(lo, hi)) if re.search(pat, ln)]
    assert hits, 'MISS: %s in [%d,%d]' % (pat, lo, hi)
    return hits[n - 1]


def must(pat, lo, hi):
    hits = [(lo + i, ln) for i, ln in enumerate(region(lo, hi)) if re.search(pat, ln)]
    assert hits, 'MUST MISS: %s in [%d,%d]' % (pat, lo, hi)
    return hits[0]


# ---------- 解析 #70 §1 78 段 ----------
rows = []
for ln in open(SRC70, encoding='utf-8'):
    m = re.match(r'^\|\s*(\d+)\s*\|\s*(0x[0-9A-Fa-f]+)[–\-](0x[0-9A-Fa-f]+)\s*\|\s*([\d,]+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(\d+)\s*\|', ln)
    if m:
        rows.append(dict(no=int(m.group(1)), start=int(m.group(2), 16), end=int(m.group(3), 16),
                         length=int(m.group(4).replace(',', '')), ctor=m.group(5).strip(),
                         form=m.group(6).strip(), inst=int(m.group(7))))
assert len(rows) == 78, 'span rows=%d' % len(rows)
assert rows[0]['start'] == 0 and rows[-1]['end'] == 0x62588
assert sum(r['length'] for r in rows) == 402824
for a, b in zip(rows, rows[1:]):
    assert a['end'] == b['start']

# ---------- 族识别 ----------
FAM = {
    '344': dict(name='344B', ctor='sub_43A770', vt='0x56AC70'),
    '556': dict(name='556B', ctor='sub_4A6730', vt='—（无表，数据对象）'),
    '1208': dict(name='1208B', ctor='sub_43DFC0', vt='0x56AD40'),
    '40': dict(name='40B', ctor='sub_40CC60', vt='—（无表，数据对象）'),
}


def fam_of(r):
    f = r['form']
    if '344B' in f:
        return '344'
    if 'PurgeEffect' in f:
        return '556'
    if '1,208B' in f:
        return '1208'
    if 'Inventory' in f:
        return '40'
    return None


fam_rows = {k: [] for k in FAM}
for r in rows:
    k = fam_of(r)
    if k:
        fam_rows[k].append(r)

ELEM = {'344': 344, '556': 428, '1208': 1208, '40': 40}
counts = {}
for k, rs in fam_rows.items():
    counts[k] = sum(r['inst'] for r in rs)
assert counts == {'344': 34, '556': 1, '1208': 6, '40': 1}, counts
span_bytes = {k: sum(r['length'] for r in rs) for k, rs in fam_rows.items()}
elem_bytes = {k: counts[k] * ELEM[k] for k in FAM}
assert elem_bytes['344'] == 34 * 344 == 11696
assert elem_bytes['1208'] == 6 * 1208 == 7248

# ---------- SwordUI 注解成员名（按段起点匹配） ----------
anno = json.load(open(ANNO, encoding='utf-8'))
km = {int(k, 16): v for k, v in anno['known_members'].items()}
def anno_name(off):
    v = km.get(off)
    return v['name'] if v else '—'

# ---------- 证据行 ----------
E = {}
E['ctor344'] = find(r'sub_43A770      proc near', 91290, 91310)
E['ctor344_child'] = find(r'call    sub_445EA0', 91310, 91340)
E['ctor344_lea_child'] = find(r'lea     ecx, \[esi\+74h\]', 91310, 91340)
E['ctor344_vt'] = find(r'mov     dword ptr \[esi\], offset off_56AC70', 91310, 91340)
E['ctor344_cap'] = find(r'lea     edi, \[esi\+0D4h\]', 91310, 91340)
E['ctor344_rep'] = find(r'rep stosd', 91310, 91340)
E['dtor344'] = find(r'sub_43A810      proc near', 91380, 91420)
E['dtor344_vt'] = find(r'mov     dword ptr \[esi\], offset off_56AC70', 91390, 91420)
E['child_widget'] = find(r'sub_43A870      proc near', 91420, 91470)
E['tga_fmt'] = find(r'offset aSDTga', 91470, 91560)
E['set154'] = find(r'mov     byte ptr \[esi\+154h\], 1', 91470, 91520)
E['fileexist'] = find(r'FileExistNum', 91470, 91560)
E['vtac70_slot0'] = find(r'off_56AC70      dd offset sub_445E70', 535620, 535650)
E['render344'] = find(r'sub_43AD40      proc near', 91930, 91960)
E['render344_scale'] = find(r'fsub    dword ptr \[esi\+48h\]', 91960, 92000)
E['ctor556'] = find(r'sub_4A6730      proc near', 243850, 243880)
E['ctor556_img1'] = find(r'lea     ecx, \[esi\+4\]', 243870, 243900)
E['ctor556_img2'] = find(r'lea     ecx, \[esi\+0CCh\]', 243870, 243900)
E['ctor556_tail'] = find(r'mov     \[esi\+1A8h\], bl', 243870, 243910)
E['ctor1208'] = find(r'sub_43DFC0      proc near', 96940, 96970)
E['ctor1208_vt'] = find(r'offset off_56AD40', 97020, 97050)
E['ctor40'] = find(r'sub_40CC60      proc near', 18240, 18260)
E['ctor40_minus1'] = find(r'mov     dword ptr \[eax\+10h\], 0FFFFFFFFh', 18255, 18270)
E['alloc'] = find(r'push    62588h', 240540, 240560)
E['ctor_store'] = find(r'mov     \[esi\+2AFC8h\], eax', 240560, 240580)

# 元素实参（数组/单）：344 的 19 次直接 call + 4 组 ??_L
ctor_txt = region(244740, 245139)
n_direct_344 = sum(1 for ln in ctor_txt if re.search(r'call    sub_43A770', ln))
n_direct_1208 = sum(1 for ln in ctor_txt if re.search(r'call    sub_43DFC0', ln))
assert n_direct_344 == 19, n_direct_344
assert n_direct_1208 == 6, n_direct_1208
# 344 数组：push 158h 的 ??_L 组
arr_344 = [(i + 244740, ln.strip()) for i, ln in enumerate(ctor_txt) if re.search(r'push    158h', ln)]
assert len(arr_344) == 3, len(arr_344)
assert n_direct_344 + 5 * len(arr_344) == 34, 'elem total'

# ---------- 角色判定文字（每条带证据指针） ----------
ROLE = {
    '344': dict(
        cls='未注解类（表 0x56AC70；注解库无任何类登记此表）',
        role='分帧贴图按钮（图文按钮）：基类 UIWnd + 68B 贴图数组子对象 @+0x74 + 3 帧贴图指针 @+0xB8/+0xBC/+0xC0（可选第 4 帧）+ 128B 标题缓冲 @+0xD4',
        cand='`UIImageButton`（分帧贴图按钮）',
        lvl='A-',
    ),
    '556': dict(
        cls='`PurgeEffect`（注解 428B，无表；+4 / +0xCC 两个 gbImage2D 各 200B）',
        role='提纯（purge）特效对象：源/目标两张 2D 图像 + 条目编号 + EffectItem 向量；非控件、不直接接收输入',
        cand='沿用 `PurgeEffect`（不新起名）；段多出的 128B 单列待核',
        lvl='B',
    ),
    '1208': dict(
        cls='`UITextListPanel`（#93 定名：可滚动文本列表面板；表 0x56AD40）',
        role='文本列表面板：8×84B 行结构 @+0x1B4(b) + 行数 @+0x1B0 + 顶行 @+0x45C + 选中 @+0x460(-1) + 滚动状态 @+0x50 + Render 逐行绘字',
        cand='沿用 `UITextListPanel`（#93 结论，不另起名）',
        lvl='A-',
    ),
    '40': dict(
        cls='`Inventory`（注解 40B，无表：m_items 向量 @0 / m_curtype @0x10=-1 / m_typeitems 向量 @0x14 / m_money @0x24）',
        role='背包数据对象（非控件）：两个物品向量 + 当前分类 + 金钱；由宿主读写，自身不绘制',
        cand='沿用 `Inventory`（不新起名）',
        lvl='B',
    ),
}

# ---------- 组装报告 ----------
L = []
A = L.append
A('# SwordUI 四个未名尺寸族（344B/556B/1208B/40B）类身份与语义取证（#94）')
A('')
A('> **一句话结论**：四族里 **2 族本来就有类名**（556B=`PurgeEffect` 428B、40B=`Inventory` 40B，注解已登记、只是落位时按几何写了 `unsigned char[N]`）、'
  '**1 族由 #93 刚定名**（1208B=`UITextListPanel`），**只有 344B 族是真未名**——表 `0x56AC70` 在注解库里没有任何类登记，'
  '它是「分帧贴图按钮」（基类 UIWnd + 68B 贴图数组子对象 + 3~4 帧贴图 + 128B 标题缓冲），SwordUI 里 34 个实例全部是这一族。')
A('')
A('## §0 口径与只读声明')
A('')
A('- **段口径**：#70 §1 的 78 段（`docs/ui-inventory/2026-11-27-swordui-ui-semantics.md` 逐行解析，脚本断言 78 行、首尾相接、Σ=402,824）。')
A('- **族口径**：段的构造器 + 形态列判族；元素数取该段「实例」列（单对象 1 / `??_L` 数组为元素数）。')
A('- **元素尺寸**：取元素 ctor 的**写偏移上界**与数组步长（两条独立证据，见 §2–§5），不沿用别卡记忆。')
A('- **四级标注**：`A`=指令+资产串双证；`A-`=指令直证（结构/数量/偏移）；`B`=指令+名字线索；`C`=仅几何。')
A('- **不做的事**：不裁决类名归属（只给候选）、不改 `data/annotations/`、不跑 `pipeline/cli.py`。')
A('')
A('## §1 四族总表')
A('')
A('| 族 | 元素 ctor（asm 行） | 写哪张 vtable | 元素尺寸证据 | 元素数 | 段（#70 段号） | 角色判定 | 语义名候选 | 级 |')
A('|---|---|---|---:|---:|---|---|---|---|')
for k in ('344', '556', '1208', '40'):
    f = FAM[k]
    rs = fam_rows[k]
    segtxt = '、'.join(str(r['no']) for r in rs)
    sizeev = {'344': 'ctor 最高写 `+0xD4`+128B rep stosd ⇒ 0x154；数组步长 0x158=344',
              '556': '两个 gbImage2D(200B) @+4/@+0xCC + 尾字段 @+0x1A8 ⇒ 0x1AC=428（注解一致）',
              '1208': 'ctor 最高写 `+0x4B4` dword ⇒ 0x4B8=1,208；数组步长 0x4B8（#93）',
              '40': 'ctor 写至 `+0x24` dword ⇒ 0x28=40（注解一致）'}[k]
    A('| %s | `%s`（L%d） | %s | %s | %d | %s | %s | %s | %s |' % (
        f['name'], f['ctor'], {'344': E['ctor344'], '556': E['ctor556'], '1208': E['ctor1208'], '40': E['ctor40']}[k],
        f['vt'], sizeev, counts[k], segtxt, ROLE[k]['role'].split('：')[0], ROLE[k]['cand'], ROLE[k]['lvl']))
A('')
A('段长合计（含各段尾部未归类字节）：344B 族 %d B / 556B %d B / 1208B 族 %d B / 40B %d B；四族占 %d 行段。' % (
    span_bytes['344'], span_bytes['556'], span_bytes['1208'], span_bytes['40'],
    sum(len(v) for v in fam_rows.values())))
A('')
# --- §2 344 ---
A('## §2 344B 族（唯一真未名族）')
A('')
A('### 2.1 类身份：表 `0x56AC70` 无任何注解类登记')
A('')
A('- ctor `sub_43A770`（L%d）：`call sub_445AA0`（基类 UIWnd）→ `lea ecx,[esi+74h]` + `call sub_445EA0`（L%d，68B 子对象零初始化）→ `mov [esi+60h],0` / `[esi+0C4h]=0` → `mov dword ptr [esi], offset off_56AC70`（L%d）→ `[esi+0CCh]=1` → `lea edi,[esi+0D4h]` + `rep stosd`(ecx=20h=128B)（L%d）→ `[esi+48h]=[esi+4Ch]=1.0f`、`[esi+0D0h]=1`。' % (
    E['ctor344'], E['ctor344_child'], E['ctor344_vt'], E['ctor344_rep']))
A('- dtor `sub_43A810`（L%d）复写同表，随后 `call sub_43AB00`（Destroy）、`lea ecx,[esi+74h]` + `call sub_445EC0`（子对象 dtor）、`??1ios_base`（基类 dtor）⇒ 结构闭合。' % E['dtor344'])
A('- **表 `0x56AC70` 八槽**（L%d）：`sub_445E70`(基类共用) / `sub_43AD40`(Render) / `sub_43AB20`(Update2) / `sub_43AB00`(Destroy) / `sub_445B90`(基类) / `sub_43A7F0`(deleting dtor) / `sub_445D10`(OnMessage) / `sub_43A870`(CreateChildWidget)。' % E['vtac70_slot0'])
A('- 注解库 grep：`0x56AC70` 只在 EquipUI/RoleStateDialog/SwordUI 等文件的 **source 文本**里出现，**没有任何类的 `vtables.addr` 是它** ⇒ 这是全库范围的未注解类，不是 SwordUI 私有问题。')
A('')
A('### 2.2 界面角色：分帧贴图按钮（图文按钮）')
A('')
A('- **建帧**：`CreateChildWidget`（槽 7 = `sub_43A870`，L%d）用 `_sprintf("%%s%%d.tga")`（L%d）循环 i=0..2，把三帧塞进 `[esi+0B8h]/[esi+0BCh]/[esi+0C0h]`；再探测 `"%%s3.tga"` 是否存在（`FileExistNum`，L%d）决定是否加载第 4 帧；成功路径置 `[esi+154h]=1`（L%d）、`[esi+64h]=1`、`[esi+0C8h]=0`。' % (
    E['child_widget'], E['tga_fmt'], E['fileexist'], E['set154']))
A('- **贴图**：`+0xB8/+0xBC/+0xC0` 三帧 + 可选第 4 帧 ⇒ 典型「常态/悬停/按下(+禁用)」四态贴图按钮；`+0x74` 的 68B 子对象是贴图数组/图元容器（`sub_445EA0` 建、`sub_445EC0` 析构、`sub_445ED0(name,flag)` 追加）。')
A('- **标题**：`+0xD4` 起 128B 在 ctor 中 `rep stosd` 清零 ⇒ 与 `UIButton` 的 `m_caption char[128]` 同形（UIButton 在 `+0xC0`；本类在 `+0xD4`，是**另一布局版本**，不能直接并成一类）。')
A('- **绘制**：Render = 槽 1 `sub_43AD40`（L%d），按 `[esi+18h]/[esi+10h]/[esi+1Ch]` 计算中心，用 `fsub [esi+48h]`（L%d）做缩放 ⇒ 2D 贴图四边绘制，不做文字排版（文字由 `+0xD4` 标题缓冲交给绘制链）。' % (E['render344'], E['render344_scale']))
A('- **完整类角色**：一个「可带标题的分帧贴图按钮」，与页签/槽位/对话框按钮的用法完全一致（见 2.4 的 PDB 名）。')
A('')
A('### 2.3 尺寸 344B 的两条独立证据')
A('')
A('1. ctor 写偏移上界：`+0xD4` 起 128B 清到 `+0x154`，末笔标量 `+0xD0` ⇒ 对象至少 0x154；`+0x154/+0x158` 两个字节在 `CreateChildWidget` 里写 `[esi+154h]=1` ⇒ 对象到 0x158 = **344**。')
A('2. 数组步长 + 计数闭合：ctor 里 3 组 `??_L(158h, 5, sub_43A770)`（`push 158h` 于 L%d/L%d/L%d）+ 19 次直接 `call sub_43A770` ⇒ 19+3×5=34 个实例，元素总字节 34×344=11,696。' % (
    arr_344[0][0], arr_344[1][0], arr_344[2][0]))
A('')
A('### 2.4 34 个实例分布（按 #70 段）')
A('')
A('| #70 段 | 偏移段 | 长度 | 构造形式 | 元素数 | 注解成员（段起点） |')
A('|---:|---|---:|---|---:|---|')
for r in fam_rows['344']:
    A('| %d | `0x%X`–`0x%X` | %d | %s | %d | %s |' % (r['no'], r['start'], r['end'], r['length'],
        '单对象 `sub_43A770`' if r['ctor'].strip('`') == 'sub_43A770' else '`??_L` 数组（元素 ctor `sub_43A770`）',
        r['inst'], anno_name(r['start'])))
A('')
A('> 读法：段 10–18 = 9 个页签按钮（State/Magic/Equip/Prop/Sword/JusticeBook/BattleArray/System/Exit）；段 34/40/43/44 = 4 个独立按钮（`m_Yjfx`/`mb_Test`/`m_PositiveBtn`/`m_LunarBtn`）；'
  '段 35/37 = `mb_Positive[5]`/`mb_Lunar[5]`（正/太阴五行按钮）；段 48 = `m_Pushbtn[5]`；段 70–75 = `m_aDlgButtons[6]`（OK/Cancel/排序按钮）。段 34/44/75 长度 400/584/348 是「344 + 未归类尾」，尾字节不属于本族。')
A('')
A('### 2.5 与 #86 的「5 个 344B 按钮」对齐（卡面重点）')
A('')
A('- #86 记录的 `lea edi,[esi+5D9ECh]` + `add edi,158h` ×5 正对应 **#70 段 48（`0x5D9EC`–`0x5E0A4`，5×344）**；`add edi,158h` 与本节 0x158 步长完全一致 ⇒ **同一族，同一结论**：这 5 个就是本族实例（`m_Pushbtn[5]`，1001 分支里 `sub_445E50(1)` 置灰 / `sub_4A9ED0(idx)` 启亮的那组按钮）。')
A('- 因此本卡不需要为「5 个按钮」另起名字：它们与 9 个页签、5+5 正/太阴按钮、6 个对话框按钮同属 344B 族，只是实例用途不同。')
A('')
A('### 2.6 候选名与建议')
A('')
A('- **候选**：`UIImageButton`（分帧贴图按钮）——证据链：①基类 UIWnd；②`+0x74` 68B 贴图数组子对象；③3~4 帧 `"%s%d.tga"` 贴图；④`+0xD4` 128B 标题缓冲；⑤Render 只做四边贴图。')
A('- **不建议**并成 `UIButton`：注解 `UIButton` 是 344B 但表 `0x56AD64`、`m_caption@0xC0`、`m_texarray@0x60`；本类表 `0x56AC70`、标题 `@0xD4`、贴图数组 `@0x74` ⇒ 两套不同布局，视为两个类。')
A('- **落位建议**：类型写「未注解类（表 0x56AC70，344B）」或候选名 + `name_note`；**禁用** `cls_43a770` 一类地址式名。等类名裁决卡（需 IDA UDT 与更广调用面）后再定名。')
A('')
# --- §3 556 ---
A('## §3 556B 族：`PurgeEffect`（428B）+128B 段尾待核')
A('')
A('- ctor `sub_4A6730`（L%d）：`lea ecx,[esi+4]` + `call gbImage2D::gbImage2D`（L%d）→ `lea ecx,[esi+0CCh]` + 同 ctor（L%d）⇒ **两个 200B gbImage2D**（源图/目标图）；尾部 `[198h]=al`（`m_isUpdateMerge`/`EffItem` 区）、`[194h]=0`、`[19Ch]/[1A0h]/[1A4h]=0`、`[1A8h]=bl`（L%d）；`[esi]=0`（**无 vtable**）。' % (
    E['ctor556'], E['ctor556_img1'], E['ctor556_img2'], E['ctor556_tail']))
A('- 注解 `PurgeEffect` 428B 与 ctor 上界 `0x1AC`(428) 一致；但 #70 段 45 长 **556**（`0x5D718`–`0x5D944`）⇒ 多出 **128B**（0x1AC–0x22C）。')
A('- 判定：**族名可用 `PurgeEffect`**（不需要新名）；128B 差额标「待核」，下一步取证动作：在 `0x4A6730` 的调用方（`sub_4A6F10+0x420`）附近找紧随其后的写点（`0x5D8C4`–`0x5D8E0` 有 6 个 dword 清零，属另一对象的 `sub_4A6730` 调用前状态），必要时用 IDA UDT 读回 `PurgeEffect` 真实尺寸。')
A('- 界面角色：提纯（purge）特效对象——两张 2D 图像（源/目标）+ 条目编号 + EffectItem 向量 + 合并标志；**非控件**，由 `sub_4AA320`/`sub_43F650` 等流程读写，不直接接输入。')
A('')
# --- §4 1208 ---
A('## §4 1208B 族：`UITextListPanel`（#93 定名，直接沿用）')
A('')
A('- ctor `sub_43DFC0`（L%d），写表 `0x56AD40`（L%d）；8×84B 行结构 `??_L(8,0x54)` @`+0x1B4`、行数 `+0x1B0`、顶行 `+0x45C`、选中 `+0x460`(=-1)、滚动状态 `+0x50`、Render `sub_43E8A0` 逐行绘字（详见 `docs/ui-inventory/2026-11-27-equipui-0x2db10-six-objects.md`）。' % (E['ctor1208'], E['ctor1208_vt']))
A('- SwordUI 里 6 个实例：段 %s；元素总字节 6×1,208=7,248（段 64 长 1,224 = 1,208+16 尾）。' % '、'.join(str(r['no']) for r in fam_rows['1208']))
A('- 界面角色：**文本列表面板**（可滚动列表 + 行文本 + 选中/顶行），SwordUI 里作为武器/装备/杂项列表的显示面；OnMessage 1008 的 6 个「对话框」正是这 6 个面板（`sub_43F560` 开/关）。')
A('- 名字：**沿用 #93 的 `UITextListPanel`**（同 ctor、同表、同行结构证据），不另起名；落位类型可写 `UITextListPanel[6]`。')
A('')
# --- §5 40 ---
A('## §5 40B 族：`Inventory`（注解已登记，无需新名）')
A('')
A('- ctor `sub_40CC60`（L%d）：`[eax]=cl`、`[4]/[8]/[0Ch]=0`（`m_items` 向量 12B）→ `[eax+10h]=0FFFFFFFFh`（L%d，`m_curtype=-1`）→ `[14h]/[18h]/[1Ch]/[20h]=0`（`m_typeitems` 向量）→ `[24h]=0`（`m_money`）⇒ 0x28=40B，与注解 `Inventory` 40B 逐字段吻合。' % (E['ctor40'], E['ctor40_minus1']))
A('- SwordUI 里 1 个实例：段 %s（`0x61AA8`–`0x61AD0`）。' % '、'.join(str(r['no']) for r in fam_rows['40']))
A('- 界面角色：**背包数据对象**（两个物品向量 + 当前分类 + 金钱），非控件、不绘制；SwordUI 用它承载「装备/杂项」两栏的物品源数据。')
A('- 名字：沿用 `Inventory`；落位类型 `Inventory`（40B），不要写 `unsigned char[40]`。')
A('')
# --- §6 78段对账 ---
A('## §6 与 #70/#72 的 78 段逐段对账（只列四族占用段）')
A('')
A('| 族 | 占用段（#70 段号） | 段数 | 段长合计 | 元素字节合计 | 差额（段尾未归类） |')
A('|---|---|---:|---:|---:|---:|')
for k in ('344', '556', '1208', '40'):
    rs = fam_rows[k]
    A('| %s | %s | %d | %d | %d | %d |' % (FAM[k]['name'], '、'.join(str(r['no']) for r in rs), len(rs),
        span_bytes[k], elem_bytes[k], span_bytes[k] - elem_bytes[k]))
A('')
A('78 段 = 四族占用 %d 段 + 其余 %d 段（基类/头块/152B 容器/848 等其它族）；'
  '四族元素字节合计 %d，占 SwordUI %d 的 %.1f%%。' % (
    sum(len(v) for v in fam_rows.values()), 78 - sum(len(v) for v in fam_rows.values()),
    sum(elem_bytes.values()), 402824, 100.0 * sum(elem_bytes.values()) / 402824))
A('')
A('## §7 未决与下一步')
A('')
A('1. **344B 族类名**：全库未注解（表 0x56AC70 无登记）。候选 `UIImageButton`；定名需另开归属卡，取证动作=①IDA UDT 读回 ctor 字段名；②在 Non-SwordUI 宿主（EquipUI 6×344 页签、RoleStatePanel 6×344）里找同一族的语义实例；③与 `UIButton`(0x56AD64) 的布局差异做成对照表供裁决。')
A('2. **556B 段尾 128B**：`PurgeEffect` 428B 与段 556 差 128B，段内无第二个构造点 ⇒ 或为类真尺寸 556（PDB 428 陈旧）、或为对齐/保留；取证动作=读 `0x5D8C4` 起的 6 个 dword 写点与 `sub_4A6730` 调用方，必要时 IDA UDT。')
A('3. **40B 实例用途**：类名确定（`Inventory`），但它在 SwordUI 里承载哪两栏物品、与 `m_ItemArray Inventory`（旧布局 0x5E458）是否同一对象待核；取证动作=找 `0x61AA8` 的读写者（`OnMessage`/`sub_4AA320` 流程）。')
A('4. **344B 实例用途细分**：9 页签 / 5+5 正太阴 / 5 槽按钮 / 6 对话框按钮的**语义**已由 #86 的 case 分支给出（1001/1002/1008），但「段 34/40/43/44 四个独立按钮」各对应哪个功能未逐一确认，取证动作=按 `[2BBA4h]`/`[2D390h]`/`[5D378h]`/`[5D4D0h]` 的读点回查 OnMessage。')
A('')
A('## §8 复现命令与自检')
A('')
A('```')
A('python3 docs/ui-inventory/2026-11-27-swordui-unclassed-families-gen.py')
A('```')
A('')
A('断言（全部实跑）：78 段解析 / 首尾相接 / Σ=402,824 / 四族元素数 34·1·6·1 / 元素字节 11,696·428·7,248·40 / ctor 直接 call 数 19·6 / `push 158h` 数组 3 处（19 直接 + 3×5 = 34） / 各证据行 `find()` 命中。')
A('')
A('**只读自证**（生成时实跑照抄）：')
A('')
git = subprocess.run(['git', 'status', '--short', 'pal3/src', 'asm/pal3'], cwd=ROOT, capture_output=True, text=True)
A('```')
A('$ git status --short pal3/src asm/pal3')
A(git.stdout.strip() or '(无输出)')
A('```')
A('')
st = subprocess.run(['git', 'status', '--short'], cwd=ROOT, capture_output=True, text=True).stdout.strip().split('\n')
A('`git status --short` 首 20 行：')
A('')
A('```')
A('\n'.join(st[:20]) or '(无输出)')
A('```')
A('')
A('未运行 `pipeline/cli.py` 任何子命令；本卡唯一写面 = `docs/ui-inventory/`（本报告 + 生成器）。')
A('')

open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('OK lines=%d fam=%s elem=%s span=%s direct344=%d direct1208=%d arr344=%d' % (
    len(L), counts, elem_bytes, span_bytes, n_direct_344, n_direct_1208, len(arr_344)))
