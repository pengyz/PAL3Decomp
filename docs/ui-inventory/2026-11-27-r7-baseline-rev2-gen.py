#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#66 R7 四类控件级核对基线表 rev2 生成器（可复跑）

用法（仓库根目录）：
    python3 docs/ui-inventory/2026-11-27-r7-baseline-rev2-gen.py > docs/ui-inventory/2026-11-27-r7-baseline-rev2.md

数据来源分两层：
  ① 四类分区表：复用 rev1 生成器（2026-11-27-r7-widget-baseline-gen.py）的解析器与投影函数，
     不复制、不改写底稿投影规则 → rev2 与 rev1 的表格骨架保证同源。
  ② #63 的七条上游变更：写在本文件 CHANGE_LOG 里；每条的证据行号**在生成时从 asm 搜索得到**
     （不手录行号），搜不到或命中不唯一即 AssertionError 退出、不产出报告。

自检（任一不满足即退出）：
  A. 四类段长求和 = 真 sizeof（28892 / 219984 / 266260 / 162772）
  B. 表行数 30 / 37 / 48 / 45，且每行字段数 = 表头字段数（6）
  C. #63 七条变更各自至少有一条 asm 证据命中（C1/C2/C5/C7/C8 直接回读 asm；C3/C4 回读 dispatch 行）
  D. LineupUI 的 128×584 两片必须是两行，基址分别为 0x1258 / 0x13658
"""
import importlib.util
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
ASM = BASE.parent.parent / 'original' / 'PAL3.exe.asm'

_spec = importlib.util.spec_from_file_location('r7base', BASE / '2026-11-27-r7-widget-baseline-gen.py')
r7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r7)

ASM_LINES = ASM.read_text(encoding='utf-8', errors='replace').splitlines()


def locate(pat, lo, hi):
    """在 asm 行号区间 [lo, hi] 内搜 pat，必须唯一命中；返回 (行号, 原文)。"""
    rx = re.compile(pat)
    hits = [(i, ASM_LINES[i - 1]) for i in range(lo, hi + 1) if rx.search(ASM_LINES[i - 1])]
    assert len(hits) == 1, f'{pat} in {lo}-{hi}: {len(hits)} hits'
    return hits[0]


# ---- #63 七条上游变更（证据在生成时从 asm 定位） -------------------------------
EVID = {
    # C1 两片池的分配现场
    'c1_pool1_n': locate(r'push\s+80h', 187150, 187165),
    'c1_pool1_base': locate(r'lea\s+eax, \[esi\+1258h\]', 187150, 187165),
    'c1_pool1_stride': locate(r'push\s+248h', 187155, 187163),
    'c1_pool2_n': locate(r'push\s+80h', 187162, 187180),
    'c1_pool2_base': locate(r'lea\s+ecx, \[esi\+13658h\]', 187160, 187180),
    'c1_pool2_stride': locate(r'push\s+248h', 187166, 187175),
    # C1 索引形态：组号×16 + 序号，再 ×73×8 = ×584
    'c1_group': locate(r'mov\s+eax, \[esi\+25AE0h\]', 188492, 188500),
    'c1_shl': locate(r'shl\s+eax, 4', 188486, 188500),
    'c1_elem': locate(r'lea\s+ecx, \[esi\+edx\*8\+1258h\]', 188490, 188510),
    'c1_cmp16': locate(r'cmp\s+edi, 10h', 188525, 188540),
    'c1_on': locate(r'lea\s+eax, \[esi\+25AD8h\]', 187235, 187250),
    'c1_cur': locate(r'mov\s+\[esi\+25AE0h\], ebx', 187240, 187255),
    # C2 bases：ctor 首调 → 被调函数体写 UIListBox 表
    'c2_ctor_first': locate(r'call\s+sub_43DCD0', 187090, 187105),
    'c2_uiwnd': locate(r'call\s+sub_445AA0', 96570, 96595),
    'c2_vt': locate(r'mov\s+dword ptr \[esi\], offset off_56AD20', 96570, 96595),
    # C8 共用层：A5 的 wrapper 以宿主为 this
    'c8_wrapper': locate(r'call\s+sub_49F2E0', 240600, 240620),
    # C3：InitEquipUI 的 this 是 402,824B 宿主
    'c3_dispatch': locate(r'call\s+sub_4AB6B0', 240600, 240625),
    'c3_asset': locate(r'SwordRemark\.tga', 250500, 250520),
    # C4：四方法的调用点分属三宿主 + ShowPage 唯一调用点
    'c4_settab': locate(r'call\s+sub_48A2F0', 240810, 240830),
    'c4_bigmap': locate(r'call\s+sub_4945C0', 240810, 240830),
    'c4_equip': locate(r'call\s+sub_49E840', 240810, 240830),
    'c4_seltab0': locate(r'call\s+sub_484E70', 240810, 240830),
    'c4_showpage': locate(r'call\s+sub_484D20', 197530, 197560),
    # C5：EquipUI 宽高在 +0x58/+0x5C
    'c5_w': locate(r'mov\s+dword ptr \[esi\+58h\], 320h', 223660, 223675),
    'c5_h': locate(r'mov\s+dword ptr \[esi\+5Ch\], 258h', 223660, 223675),
    # C7：344B 元素 ctor 写自己的表
    'c7_vt': locate(r'mov\s+dword ptr \[esi\], offset off_56AC70', 91320, 91345),
}


def L(key):
    return EVID[key][0]


CHANGE_LOG = [
    ('C1', '#63', '#44 段 21/22 只写「两片 128 元素池」，未给形状与索引；注解 `m_btnPar UIParticle[16][7]` / `m_btnPar2` 为 112×584',
     '段 21/22 补齐形状：两池各 **128**（`push 80h`），基址 `0x1258` / `0x13658`，间隔 74,752B；索引 = **组×16+序号**再×584（`shl eax,4`、`cmp edi,10h`）；补组开关 `_parGroupOn[8]@0x25AD8`、组号 `_curParGroup@0x25AE0`。注解 112 形状作废。',
     f'asm L{L("c1_pool1_n")}/L{L("c1_pool1_base")}/L{L("c1_pool1_stride")}、L{L("c1_pool2_n")}/L{L("c1_pool2_base")}/L{L("c1_pool2_stride")}；L{L("c1_shl")}/L{L("c1_elem")}/L{L("c1_cmp16")}；L{L("c1_on")}/L{L("c1_cur")}'),
    ('C2', '#63', 'rev1 §0 未写 bases 口径；注解 LineupUI `bases=UIFrameWnd@0`',
     '表头新增 bases 口径表：LineupUI 注解现值 `UIFrameWnd@0`，**#63 结论应为 `UIListBox@0`**（ctor 首调写 `off_56AD20`）；两基类同 72B ⇒ sizeof 与 mangle 不变，差异只在 Render 链。',
     f'asm L{L("c2_ctor_first")}（ctor 首调）、L{L("c2_uiwnd")}–L{L("c2_vt")}（被调函数体写 `off_56AD20`）'),
    ('C8', '#63', '#54 §5.1 判据「若该类 `ctor` 里没有 `call A_k`，则该段属共用层」',
     '删除该判据，换成三条（见 §5.1）：① `A_k` 写这些偏移且 `A_k` 不是该宿主方法；② `A5` 由 wrapper `sub_49F2E0` 以宿主为 `this` 调用；③ 同一套控件在三宿主偏移各异。',
     f'asm L{L("c8_wrapper")}（A5 wrapper）；#38 §A/§B 表；#63 §7'),
    ('C3', '#63（原 #43 G1）', 'rev1 §3 未提 `InitEquipUI` 的归属',
     '§3 增注：`InitEquipUI@0x4AB6B0` 的调用点 `ecx` 是 `[esi+2AFC8h]`（402,824B 宿主 / SwordUI），体内资产是 `SwordRemark.tga` ⇒ **不属 EquipUI**，落位时不得写进 EquipUI 方法表。',
     f'asm L{L("c3_dispatch")}（dispatch 行）、L{L("c3_asset")}（体内资产）'),
    ('C4', '#63（原 #43 G2）', 'rev1 §3 未提四方法的调用点宿主',
     '§3 增注：`SelectTab0`→`[2AFB8h]`、`SetSubTab`→`[2AFBCh]`、`SelectBigMapTab0`→`[2AFC0h]`、`ShowPage` 唯一调用在 `sub_485DF0` 体内；EquipUI 自用的页签切换是 `sub_49E840`（`setSubTab2`，保留）。',
     f'asm L{L("c4_settab")}/L{L("c4_bigmap")}/L{L("c4_equip")}/L{L("c4_seltab0")}、L{L("c4_showpage")}'),
    ('C5', '#63（原 #43 §5）', 'rev1 §3 行 2 的类型列只写「rect(0x58)=800×600」，未点明 0x48/0x4C 无写点',
     '§3 行 2 增注：#63 定宽高真值在 `0x58`/`0x5C`（`320h`/`258h`=800×600），注解 `bkWndX/Y@0x48/0x4C` 无写点 ⇒ 按 588B 头块整块落，不要单独删两条留碎片。',
     f'asm L{L("c5_w")}/L{L("c5_h")}'),
    ('C7', '#63（原 #51 row32 备注）', '构造器速查只写 `sub_43A770`「344B 按钮控件（vt 0x56AC70）」',
     '补：元素 ctor **确实写自己的表** `0x56AC70`（不是「未写 vtable」），但它与 `UIButton` 的 `0x56AD64` 不同 ⇒ 落位仍**不能**写 `UIButton*`。',
     f'asm L{L("c7_vt")}；#63 §6'),
]

BASES = [
    ('PropUI', '`UIFrameWnd@0`（72B）', '未涉（#63 未改）', '—', '#37 §1:L36'),
    ('MainPropUI', '`UIFrameWnd@0`（72B）', '未涉（#63 未改）', '—', '#40 §1'),
    ('EquipUI', '`UIListBox@0`（72B）', '一致（注解已正确）', '—', '`EquipUI.json` bases'),
    ('LineupUI', '`UIFrameWnd@0`（72B）', '**`UIListBox@0`**（#63 C2）',
     '两基类同 72B ⇒ sizeof / mangle 不变；差异在 Render 链（`UIListBox::Render` `0x43DDF0`）',
     f'asm L{L("c2_vt")}；#63 §4'),
]


def equip_content_map():
    """EquipUI 底稿 §1 的「内容」列（rev1 解析时被丢掉）；按起点偏移建索引，供 rev2 并回类型列。"""
    m = {}
    for ln in (BASE / '2026-11-27-equipui-span-ui-semantics.md').read_text(encoding='utf-8').splitlines():
        if not ln.startswith('|'):
            continue
        c = [x.strip() for x in ln.strip().strip('|').split('|')]
        if len(c) < 11 or not c[0].isdigit():
            continue
        st = re.match(r'\s*`?\s*0x([0-9A-Fa-f]+)', c[1])
        if st:
            m[int(st.group(1), 16)] = c[6]
    return m


def patch_rows(data):
    """LineupUI 段 21/22 补 #63 C1 的形状与索引；EquipUI 并回「内容」列（行不动）。"""
    em = equip_content_map()
    for r in data['EquipUI']:
        con = (em.get(r['start']) or '').strip()
        if con and con not in ('—', '') and con not in (r['type'] or ''):
            r['type'] = (r['type'] or '') + '：' + con
    rows = data['LineupUI']

    # 段 1（基类）：底稿按 #44 旧口径写 `基类 UIFrameWnd (sub_43DCD0)`，与 §0.1 表头 / §0.7 的
    # bases 结论（#63 C2：UIListBox@0）冲突。核对卡按行取类型，故此处必须改成本版结论，
    # 旧值降为注记，避免「表头写 UIListBox、行里写 UIFrameWnd」两套值同时可被引用。
    r1 = [r for r in rows if r['start'] == 0]
    assert len(r1) == 1, 'LineupUI 段 1（0x0000）必须唯一'
    r1[0]['type'] = ('基类 **UIListBox@0**（72B；`sub_43DCD0`→`sub_445AA0` 写 `off_56AD20`）')
    r1[0]['note'] = ('（**#63 C2**：注解 `UIFrameWnd@0` 作废；两基类同 72B ⇒ sizeof/mangle 不变，'
                     '差异只在 Render 链走 `UIListBox::Render` 0x43DDF0）')
    r1[0]['ctor_asm'] = ('%d（`call sub_43DCD0`）；%d/%d（`sub_445AA0` 后写 `off_56AD20`）'
                         % (187101, L('c2_uiwnd'), L('c2_vt')))
    assert not any('UIFrameWnd' in (r.get('type') or '') for r in rows), \
        'LineupUI 表内不得再出现 UIFrameWnd 作为类型值'

    r21 = [r for r in rows if r['start'] == 0x1258]
    r22 = [r for r in rows if r['start'] == 0x13658]
    assert len(r21) == 1 and len(r22) == 1, 'LineupUI 0x1258/0x13658 必须各一行'
    assert r21[0]['length'] == 74752 and r22[0]['length'] == 74752
    r21[0]['note'] = ('（**#63 C1**：`push 80h`×128，索引=组×16+序号；'
                      '组开关 `0x25AD8` / 组号 `0x25AE0`；注解 `m_btnPar[16][7]`=112 形状不符）')
    r22[0]['note'] = '（**#63 C1**：与第一片同形、基址 `0x13658`）'
    data['LineupUI'] = rows
    return data


def rows_md2(cls, rows):
    """rev1 rows_md + 类型列追加 note（note 只进类型列，不进「期望可见行为」的显示段）。"""
    out = []
    for r in rows:
        flat = dict(r)
        flat['type'] = r.get('type', '')
        v = r7.visible_of(flat)
        t = (r.get('type') or '') + (r.get('note') or '')
        ptr = f"{r7.DOC_NAME[cls]} §1:L{r['line1']}"
        if r.get('line2'):
            ptr += f"/§2:L{r['line2']}"
        if r.get('ctor_asm'):
            ptr += f"；asm {r['ctor_asm']}"
        aset = '、'.join(f'`{a}`' for a in r['assets']) if r['assets'] else '无资产'
        owner = r.get('owner', '') or ''
        if '共用层' in owner:
            t = '**【' + owner + '】**' + t
        elif cls == 'MainPropUI' and '共用层' in (r.get('purpose') or ''):
            t = '**【共用层 A4】**' + t
        out.append(f"| {r['n']} | `{r7.fmt_off(r['start'])}–{r7.fmt_off(r['end'])}`（{r['length'] or 0:,}B） | {t} | {v} | {aset} | {ptr} |")
    return '\n'.join(out)


def main():
    data = {}
    for cls, fn in r7.PARSERS.items():
        rows = fn()
        s = sum(r['length'] or 0 for r in rows)
        assert s == r7.EXPECT[cls], f'{cls} sum {s} != {r7.EXPECT[cls]}'
        for r in rows:
            r['cls'] = cls
        data[cls] = r7.carry_forward(rows)
    data = patch_rows(data)

    # 行数断言（rev2 与 rev1 同源，故行数不变）
    assert {c: len(data[c]) for c in data} == {'PropUI': 30, 'MainPropUI': 37, 'EquipUI': 48, 'LineupUI': 45}

    out = []
    out.append('# R7 四类落位核对基线表 **rev2**（并入 #63 的七条上游变更）')
    out.append('')
    out.append('> 任务 #66 `tsk_01M8CSK67AAMNDYA2BYGS4`｜执行人 知微（UX 设计 / mem_ux）｜写面 `docs/ui-inventory/`')
    out.append('> 生成器：`docs/ui-inventory/2026-11-27-r7-baseline-rev2-gen.py`（复用 #54 rev1 解析器；#63 证据行号生成时从 asm 搜索）')
    out.append('> 基线：`docs/ui-inventory/2026-11-27-r7-widget-verification-baseline.md`（#54 rev1，389 行）')
    out.append('')
    out.append('## 这一版改了什么（先看这段）')
    out.append('')
    out.append('rev1 的表格骨架、四类段长与 §6 对账**全部保留**（解析器直接复用 rev1，不复制投影规则），rev2 只做四件事：')
    out.append('')
    out.append('1. **把 #63 的七条上游变更逐条落到表里**（§0.6 有来源卡 / 原内容 / 新内容 / 依据行号七行；表格侧受影响的是 LineupUI 段 21/22、EquipUI 段 2 与 §3 增注、构造器速查 `sub_43A770`、§5.1 判据）。')
    out.append('2. **表头补 bases 口径**（§0.7）：四类的注解现值与 #63 结论并列；LineupUI 这一行是本版唯一「注解与结论不一致」的类（注解 `UIFrameWnd@0`，结论 `UIListBox@0`）。')
    out.append('3. **共用层判据换掉**：rev1 §5.1 的「ctor 里有没有 `call A_k`」被 #63 C8 证伪（四个 ctor 都不直接调 A 族），换成三条可核的判据。')
    out.append('4. **EquipUI 表补回「内容」列**：rev1 解析 EquipUI 时只取了构造器列，底稿的「内容」列（数组形状、`rect(0x58)=800×600`、`m_unk_…` 字节数组等）被丢掉；rev2 按起点偏移并回，行数与偏移不变（这条是纠 rev1 的投影缺列，不是新增证据）。')
    out.append('')
    out.append('**一处需要说清的事实**：卡面说「LineupUI 的 C1 要拆成两行」，但 rev1 的 §4 **已经**是两行（段 21 `0x1258–0x13658`、段 22 `0x13658–0x25A58`，各 74,752B）。所以本版**没有做「一行拆两行」的假动作**，而是补上 rev1 缺的东西——每片的**形状与索引证据**（128 而非 112、组×16+序号、两个新字段 `0x25AD8/0x25AE0`），并把注解 112 形状标为作废。行数因此仍是 45（不是 46）。')
    out.append('')

    # §0（沿用 rev1，追加 0.6 / 0.7）
    head = r7.HEAD
    head = head.replace('# R7 四类落位核对基线表（控件级：段 → 期望类型 → 可见行为 → 关联资产）\n', '')
    head = head.replace('> 任务 #54 `tsk_01M8CM8NC51YCJ9T5NZ3HY`', '> 任务 #66（rev2；rev1 = #54 `tsk_01M8CM8NC51YCJ9T5NZ3HY`）')
    head = head.replace('> 本文件 §1–§4、§6 由 `docs/ui-inventory/2026-11-27-r7-widget-baseline-gen.py` 从四份语义底稿机械投影生成（勿手改表格）；',
                        '> §1–§4、§6 由 `2026-11-27-r7-baseline-rev2-gen.py` 复用 rev1 解析器生成（勿手改表格）；§0.6/§0.7 是本版新增；')
    head = '\n'.join(l for l in head.splitlines() if not l.startswith('> '))
    head = head.replace('- **共用层行**（§5 的 14 件）不走①②③核「是否该落成私有成员」，而走 §5 的判据：该类 `ctor` 里有没有调用 `A_k`。',
                        '- **共用层行**（§5 的 14 件）不走①②③核「是否该落成私有成员」，而走 §5.1 的三条判据（写入者 / wrapper / 三宿主对照）——**不是**看 ctor 里有没有 `call A_k`（#63 C8 已证伪）。')
    head = head.replace('| `sub_43A770` | 344B | 按钮/页签控件（vt `0x56AC70`） | #37 §2:L81；#44 §2:L98 |',
                        '| `sub_43A770` | 344B | 按钮/页签（vt `0x56AC70`；**#63 C7**：元素 ctor **写自己的表**，但与 `UIButton` 的 `0x56AD64` 不同 ⇒ 仍不能写 `UIButton*`） | #37 §2:L81；#44 §2:L98；asm L%d |' % L('c7_vt'))
    # 构造器速查的 `sub_43DCD0` 不能写成「UIListBox / UIFrameWnd 二选一随宿主」：宿主基类由 ctor 首调写哪张表决定，
    # LineupUI 已实测为 UIListBox（#63 C2），EquipUI 注解亦为 UIListBox；PropUI/MainPropUI 仍为 UIFrameWnd。
    head = head.replace('| `sub_43DCD0` | 72B | 基类子对象（`UIListBox` / `UIFrameWnd` 族，随宿主） | #37 §1:L36（`vtable 0x56AD20`）；#44 §1:L27 |',
                        '| `sub_43DCD0` | 72B | 基类子对象（宿主基类由 ctor 首调写哪张表决定：**LineupUI / EquipUI = `UIListBox`**（#63 C2；EquipUI 注解一致），PropUI / MainPropUI = `UIFrameWnd`；两者同 72B） | #37 §1:L36（`vtable 0x56AD20`）；#44 §1:L27；asm L%d/L%d |' % (L('c2_uiwnd'), L('c2_vt')))
    out.append(head.rstrip())
    out.append('')

    out.append('### 0.6 #63 七条上游变更落表清单（来源卡 / 原内容 / 新内容 / 依据行号）')
    out.append('')
    out.append('| # | 变更 | 来源卡 | 原行/原口径 | rev2 新内容 | 依据（生成时回读 asm 得到行号） |')
    out.append('|---:|---|---|---|---|---|')
    for k, src, old, new, ev in CHANGE_LOG:
        out.append(f'| {k} | {k} | {src} | {old} | {new} | {ev} |')
    out.append('')
    out.append('读法：七条里 C1/C2/C5/C7/C8 直接影响表格单元格或 §5 判据，C3/C4 影响的是「这段字节该不该写进某类方法表」，故以 §3 增注形式落（表格本身没有方法列）。')
    out.append('')
    out.append('来源卡说明：七条全部出自 #63（它汇总了 #44/#43/#51/#54 的旧结论）。**本轮没有 #62/#61 的落表变更**——#62 是「落地 vs oracle 逐段对账」卡，其结论只进 §6 的三套口径说明（PropUI 洞 292B、SaleUI 洞 0B 等读数），不改变本表任何一行；#61（MainPropUI 落位）仍在进行中，注解已改、census 待重跑，故本表 MainPropUI 37 行仍是落位前的投影，等它落完再另开核对卡比对。')
    out.append('')

    out.append('### 0.7 bases 口径（注解现值 vs #63 结论）')
    out.append('')
    out.append('| 类 | 注解 bases（现值） | #63 结论 | 尺寸/mangle 影响 | 依据 |')
    out.append('|---|---|---|---|---|')
    for row in BASES:
        out.append('| ' + ' | '.join(row) + ' |')
    out.append('')
    out.append('落位提醒：核对器（`tools/r7_check/check_class.py`）**不查 bases**（#64 已声明查不出这类），所以「LineupUI bases 应为 UIListBox@0」这件事只能靠本表 + #63 报告传递；实施卡删改 bases 时以 asm `L96584` 的写表指令为准。')
    out.append('')

    titles = {
        'PropUI': 'PropUI（R7-T1 首个落位类，真 sizeof 28,892 = 0x70DC）',
        'MainPropUI': 'MainPropUI（真 sizeof 219,984 = 0x35B50）',
        'EquipUI': 'EquipUI（真 sizeof 266,260 = 0x41014）',
        'LineupUI': 'LineupUI（真 sizeof 162,772 = 0x27BD4；**bases 结论 UIListBox@0**）',
    }
    sec = {'PropUI': '1', 'MainPropUI': '2', 'EquipUI': '3', 'LineupUI': '4'}
    for cls in ('PropUI', 'MainPropUI', 'EquipUI', 'LineupUI'):
        rows = data[cls]
        out.append(f"## §{sec[cls]} {titles[cls]}：{len(rows)} 行")
        out.append('')
        out.append('| # | 段偏移（长度） | 期望类型或矢量尺寸 | 期望可见行为（何时出现/显示什么/条件隐藏） | 关联资产串 | 证据指针（底稿行号 / asm 行） |')
        out.append('|---:|---|---|---|---|---|')
        # EquipUI 段 2 增注（C5）
        if cls == 'EquipUI':
            for r in rows:
                if r['start'] == 0x48:
                    r['type'] = (r['type'] or '') + ('（**#63 C5**：宽高真值在 `0x58`/`0x5C`=`320h`/`258h`；'
                                                     '注解 `bkWndX/Y@0x48/0x4C` 无写点 ⇒ 按 588B 头块整块落）')
        out.append(rows_md2(cls, rows))
        out.append('')
        if cls == 'EquipUI':
            out.append('**§3 增注（#63 C3/C4：方法归属，不影响段表；落位时按此排除）**')
            out.append('')
            out.append(f"- `InitEquipUI@0x4AB6B0` 的调用点 `ecx` 是 `[esi+2AFC8h]`=402,824B 宿主（SwordUI），体内资产 `SwordRemark.tga` ⇒ **不属 EquipUI**（asm L{L('c3_dispatch')} / L{L('c3_asset')}）。")
            out.append(f"- 四方法调用点分属三宿主：`SelectTab0`→`[2AFB8h]`、`SetSubTab`→`[2AFBCh]`、`SelectBigMapTab0`→`[2AFC0h]`、`ShowPage` 唯一调用在 `sub_485DF0` 体内（asm L{L('c4_seltab0')}/L{L('c4_settab')}/L{L('c4_bigmap')}/L{L('c4_showpage')}）。")
            out.append(f"- EquipUI 自用的页签切换是 `sub_49E840`（注解 `setSubTab2`，**保留**；asm L{L('c4_equip')}）。")
            out.append('')
        if cls == 'LineupUI':
            out.append('**§4 增注（#63 C1/C2）**：段 21/22 是两个独立 128 元素池（各 74,752B，首尾相接 `0x1258→0x13658→0x25A58`），不是注解的 112×584；元素索引 = `组号×16+序号` 再 ×584，组号来自 `0x25AE0`、组开关在 `0x25AD8`（8 组）。bases 按 #63 应为 `UIListBox@0`。')
            out.append('')

    # §5 共用层（判据换三条）
    out.append('## §5 共用构建层：落位时不应成为该类私有成员（单列）')
    out.append('')
    out.append('### 5.1 判据（#63 C8 三条；旧的「ctor 里有没有 `call A_k`」已作废）')
    out.append('')
    out.append('1. **写入者判据**：该偏移由 #38 的 `A_k`（建栏）/ `B_k`（刷态）写入，且 `A_k` 不是该宿主类的成员方法（即它是独立函数，以宿主 `this` 被调用）。')
    out.append(f"2. **wrapper 判据**：`A5` 由 wrapper `sub_49F2E0` 以宿主为 `this` 调用（asm L{L('c8_wrapper')}）；`B4⊂A4`、`B5⊂A5`、`B1⊂A1` 的偏移包含关系唯一（#38 §B 表）。")
    out.append('3. **三宿主对照判据**：同一套控件在三个宿主的偏移**互相不同**（MainPropUI `0x348/0x3E0/0x478`、EquipUI `0x45C/0x4F4/0x58C`、LineupUI `0x2A0/0x338/0x3D0`）⇒ 它们是「同一控件的三份实例」，不能落成任一类私有成员。')
    out.append('')
    out.append('> 为什么旧判据错了：四个类的 ctor（`sub_47E5C0` / `sub_482ED0` / `sub_4867F0` / `sub_498820`）体内**都没有** `call A_k`——建栏发生在组装方（wrapper）里，不是 ctor 里。用「ctor 有没有 call」判层，会把 14 件全判成私有。')
    out.append('')
    out.append('### 5.2 14 件共用控件 × 三类实测偏移（PropUI 无此层）')
    out.append('')
    out.append('| # | 共用件 | 类型 | MainPropUI（A4 `sub_491630`） | EquipUI（A5 `sub_4993D0`） | LineupUI（A1 `sub_4826A0`） |')
    out.append('|---:|---|---|---|---|---|')
    names = ['StpBarL', 'StpBarM', 'StpBarR'] + r7.TABS
    for i, nm in enumerate(names):
        if i < 3:
            vals = [r7.SHARED[c]['bar'][i] for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
            typ = '152B 容器（页签栏底条）'
        elif nm == 'Effect':
            vals = [r7.SHARED[c]['eff'] for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
            typ = '152B 容器（第 10 个页签）'
        else:
            vals = ['0x%04X' % (int(r7.SHARED[c]['tab'], 16) + 344 * (i - 3)) for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
            typ = '344B 按钮（页签，`sub_43A770`）'
        out.append(f"| {i + 1} | `{nm}` | {typ} | `{vals[0]}` | `{vals[1]}` | `{vals[2]}` |")
    out.append(f"| 14 | 页签状态块 | 16B（4 dword） | `{r7.SHARED['MainPropUI']['st']}` | `{r7.SHARED['EquipUI']['st']}` | `{r7.SHARED['LineupUI']['st']}` |")
    out.append('')
    out.append('### 5.3 PropUI 的例外（不入 14 件）')
    out.append('')
    for ln in [
        '- PropUI `ctor` `sub_46D140` 的 30 段里**没有** `StpCtl` 族构建调用，也没有 3×底条/10×页签/状态块 ⇒ PropUI 不拥有页签栏（#37 §1 全表无 `StpCtl` 资产）。',
        '- PropUI 段 4（`0x4874`，344B）引用了 `StpCtl\\Exit` 资产串，但构建量是 `sub_43A770` + `[esi+4874h]` 私有对象、`call [eax+1Ch]` 带 id `202h`（#37 §2 块 4）⇒ 这是**私有的退出按钮**，与共用层 `Exit` 页签（`A_k` 建）同名不同源，落位按私有成员处理。',
        '- 同理 `Exit` 资产串在 #38 表里记 12 个宿主（A1–A8 + 4 个其它建栏函数）⇒ 单凭资产串不能判层，必须看写入者（§5.1 第 1 条）。',
    ]:
        out.append(ln)
    out.append('')
    out.append('### 5.4 共用层页签的换态资产（B_k 写，落在各宿主页签上）')
    out.append('')
    out.append('| 页签 | 换态资产串 | 写者 | MainPropUI | EquipUI | LineupUI |')
    out.append('|---|---|---|---|---|---|')
    swap = {'State': ('UnState.tga', 'B6'), 'Magic': ('UnMagic.tga', 'B3'), 'Equip': ('UnEquip.tga', 'B4'),
            'Prop': ('UnProp.tga', 'B5'), 'Sword': ('NoSword.tga', 'B1/B7'),
            'JusticeBook': ('NoJusticeBook.tga / UnJusticeBook.tga', 'B1'), 'Battle_Array': ('UnBattle_Array.tga', 'B2'),
            'System': ('UnSystem.tga', 'B8')}
    for i, nm in enumerate(r7.TABS):
        if nm not in swap:
            continue
        asi, bk = swap[nm]
        vals = ['0x%04X' % (int(r7.SHARED[c]['tab'], 16) + 344 * i) for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
        out.append(f"| `{nm}`（按钮） | `{asi}` | {bk}（#38 §B 表） | `{vals[0]}` | `{vals[1]}` | `{vals[2]}` |")
    out.append('')
    out.append('读法：这些资产串**不落在私有段的资产列**，而是共用层 `B_k` 对页签的换图——所以「某类私有段资产为空」不等于该类无资产。LineupUI 的资产串全部在共用层（`NoSword`/`NoJusticeBook`）与借用类 `Item\\%s\\%s.pol`/`Sale_Grid.tga`（#44 §5 G1）里，故 §4 的私有段资产列为「无资产」是真实读数。')
    out.append('')

    # §6
    out.append('## §6 行数对账（卡面期望 vs 本表 vs 底稿 vs 执行清单）')
    out.append('')
    out.append('| 类 | 卡面期望（oracle 口径） | oracle 段/对象数 | 本表行数（=底稿段数） | 其中含对象构造 | 非对象段（内联/未建/标量尾） | #48/#51 清单行数 | 段长求和 |')
    out.append('|---|---|---:|---:|---:|---|---:|---|')
    expect = {'PropUI': '28 构造点', 'MainPropUI': '30 段', 'EquipUI': '39 段', 'LineupUI': '48 对象 + 尾块'}
    for cls in ('PropUI', 'MainPropUI', 'EquipUI', 'LineupUI'):
        rows = data[cls]
        c = [r for r in rows if r7.constructed(r)]
        nc = [r for r in rows if not r7.constructed(r)]
        ncs = '、'.join(f"#{r['n']} `{r7.fmt_off(r['start'])}`" for r in nc) or '—'
        out.append(f"| {cls} | {expect[cls]}（{r7.ORACLE[cls][1]}） | {r7.ORACLE[cls][0]} | {len(rows)} | {len(c)} | {ncs} | {r7.MANIFEST[cls]} | {sum(r['length'] or 0 for r in rows):,} |")
    out.append('')
    out.append('读法：本表行 = 底稿段；oracle 段数（#36/#39/#41/#42）与底稿段数的差异来自**数组/间隙/内联块的拆分粒度**，不是尺寸争议（四类求和均与真 `sizeof` 一致）。')
    out.append('')
    out.append('对象数比行数大时（如 LineupUI：oracle 48 对象 vs 本表 42 个含构造行），原因是底稿把「同一构造器连续多份」记成一行（5×152 记 1 段、6×248 记 1 段等）；**粒子池不在此列**——rev1 起就是两行（段 21/22），本版只补形状证据。对象总数仍等于各行的「尺寸×数量」之和。')
    out.append('')
    out.append('与执行清单的对应：#51 三份清单（37/48/45 行）与底稿段逐段对齐，可整行互查；#48 PropUI 清单是字段级更细切法（48 行，段 1 = 基类 `0x0000` 72B），与本表 30 段按「段偏移 + asm 行号」部分对应，不可按行号序比。验收一律以「段偏移 + asm 行号」为键。')
    out.append('')

    # §7 复现 + 自检
    out.append('## §7 复现与自检')
    out.append('')
    out.append('```bash')
    out.append('cd /home/peng/workspace/PAL3Decomp')
    out.append('python3 docs/ui-inventory/2026-11-27-r7-baseline-rev2-gen.py > /tmp/r7base2.md   # 断言不过即非零退出、不产稿')
    out.append("awk '/^## §1 /{f=1} /^## §2 /{f=2} /^## §3 /{f=3} /^## §4 /{f=4} /^## §5/{f=0} f && /^\\| [0-9]/{c[f]++} END{for(i=1;i<=4;i++) print i, c[i]}' /tmp/r7base2.md")
    out.append('```')
    out.append('')
    out.append('| 断言 | 期望 |')
    out.append('|---|---|')
    out.append('| 四类段长求和 | 28,892 / 219,984 / 266,260 / 162,772（= 真 sizeof） |')
    out.append('| 分表行数 | 30 / 37 / 48 / 45 |')
    out.append('| 每行字段数 | = 表头字段数（6）；不自洽即退出 |')
    out.append('| #63 七条变更的 asm 证据 | 每条至少 1 个命中；`locate()` 要求区间内唯一命中 |')
    out.append('| LineupUI 两片池 | 必须两行、基址 `0x1258` / `0x13658`、各 74,752B |')
    out.append('')
    out.append('本次实跑定位到的证据行号（由 `locate()` 从 `original/PAL3.exe.asm` 搜得，不是手写的）：')
    out.append('')
    out.append('| 键 | asm 行 | 原文（截断） |')
    out.append('|---|---:|---|')
    for k, (ln, txt) in EVID.items():
        out.append(f"| `{k}` | {ln} | `{' '.join(txt.split())[:78]}` |")
    out.append('')

    # §8 自证（生成时实跑只读 git 命令，照抄输出）
    import subprocess
    def git(*args):
        return subprocess.run(['git'] + list(args), cwd=str(BASE.parent.parent),
                              capture_output=True, text=True).stdout.strip()
    out.append('## §8 只读自证（生成时实跑，照抄输出）')
    out.append('')
    out.append('```text')
    out.append('$ git status --short pal3/src asm/pal3')
    out.append(git('status', '--short', 'pal3/src', 'asm/pal3') or '(无输出)')
    out.append('')
    out.append('$ git status --short data/annotations/structs')
    out.append(git('status', '--short', 'data/annotations/structs') or '(无输出)')
    out.append('')
    out.append('$ git status --short docs/ui-inventory | head -5')
    out.append(git('status', '--short', 'docs/ui-inventory') or '(无输出)')
    out.append('```')
    out.append('')
    out.append('读法：本卡写面只有 `docs/ui-inventory/`；`pal3/src` / `asm/pal3` 必须无输出；`data/annotations/structs` 若有 `M`，逐个对 mtime 判断是否为并发卡的落位工作树（本报告不改注解）。')
    out.append('')

    tail9 = ('## §9' + r7.TAIL7.split('## §9', 1)[1]).replace(
        'docs/ui-inventory/2026-11-27-r7-widget-baseline-gen.py',
        'docs/ui-inventory/2026-11-27-r7-baseline-rev2-gen.py').rstrip()
    tail9 += (
        '\n| G7 | LineupUI 注解 `m_btnPar[16][7]@0x197C` / `m_btnPar2@0x11C7C` 仍是 112 形状（#63 C1 已判作废） | 落位卡若照注解填会与 ctor 的 128 冲突 | 实施卡按 §4 段 21/22 的 128 落；annotation 侧由 #63 的后续落位卡删改 |'
        '\n| G8 | EquipUI 方法表仍含 `InitEquipUI@0x4AB6B0` 等五条错归方法（#63 C3/C4） | 注解方法表与 asm dispatch 不一致 | 由 EquipUI 落位卡按 §3 增注删/移；本表只给判据不给结论 |'
        '\n| G9 | `tools/r7_check/check_class.py` 不查 bases（#64 声明） | LineupUI 的 bases 错不会被核对器拦住 | 核对时人工对 §0.7；bases 变更以 asm L%d 为准 |' % L('c2_vt'))
    out.append(tail9)
    out.append('')

    # 字段数自检：逐张表（连续 | 行成块）校验每行竖线数 = 表头竖线数
    text = '\n'.join(out)
    bad, block_head, block_pipes = [], None, None
    for i, ln in enumerate(text.splitlines(), 1):
        if ln.startswith('|'):
            p = ln.count('|')
            if block_head is None:
                block_head, block_pipes = i, p
            elif p != block_pipes:
                bad.append((i, p, block_pipes))
        else:
            block_head, block_pipes = None, None
    assert not bad, f'字段数不一致（行, 本行竖线, 表头竖线）: {bad[:5]}'
    sys.stdout.write(text + '\n')


if __name__ == '__main__':
    main()
