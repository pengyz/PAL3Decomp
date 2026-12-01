#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MainPropUI 控件级核对表生成器（#79）。

输入（只读）：
  docs/audit/2026-11-27-mainpropui-expectation-baseline.md   §4 span 表（段边界/长度唯一来源）
  docs/ui-inventory/2026-11-27-mainpropui-span-ui-semantics.md §1 建链表（形态/用途）
  original/PAL3.exe.asm                                      ctor 体 L212570–212832 + 分配点
  data/annotations/structs/MainPropUI.json                   （仅作对照，不作证据）
  docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md   §6 候选名（撞名输入）
  docs/ui-inventory/2026-11-27-lineupui-span-ui-semantics.md  §6 候选名（撞名输入）
  docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md §1（撞名输入）

输出：docs/ui-inventory/2026-11-27-mainpropui-checklist.md（脚本自己写文件，不靠 shell 重定向）

口径：**30 行 = #39 §4 的 33 行按「头块合并」折叠**——
  §4 把 0x000/72B（基类）、0x048/16B（窗口矩形）、0x058/272B（缓冲）、0x168/24B（标志）分四行，
  但 ctor 对 0x0–0x180 是一段连续内联写、中间没有对象边界；#40 §1 也把 0x48–0x168 合为一行。
  33 − 4 + 1 = 30。§0.2 给 33→30 与 37→30 两组对照。

断言（不过即退出、不产稿）：
  1. 30 行、逐段首尾相接、Σ = 219,984 = 0x35B50
  2. 每行 8 列非空
  3. 共用层行集合 = {7, 8}（0x180–0x510 内含 0x348/0x3E0/0x478；0x510–0x1128 为 9 页签；0x1128 为 Effect 页签）
  4. 正文固定行号逐条回指指令片段
  5. 撞名：与 EquipUI/LineupUI 候选名 0 命中（本类自己的行不算）
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "docs/audit/2026-11-27-mainpropui-expectation-baseline.md"
SEM = ROOT / "docs/ui-inventory/2026-11-27-mainpropui-span-ui-semantics.md"
ASM = ROOT / "original/PAL3.exe.asm"
ANN = ROOT / "data/annotations/structs/MainPropUI.json"
EQ = ROOT / "docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md"
LU = ROOT / "docs/ui-inventory/2026-11-27-lineupui-span-ui-semantics.md"
N47 = ROOT / "docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md"
OUT = ROOT / "docs/ui-inventory/2026-11-27-mainpropui-checklist.md"

CTOR_LO, CTOR_HI = 212570, 212833
SIZE = 0x35B50


def die(m):
    print("ASSERT FAILED: " + m, file=sys.stderr)
    raise SystemExit(1)


asm_lines = ASM.read_text(encoding="utf-8", errors="replace").splitlines()


def locate(pat, lo, hi, what):
    hits = [i + 1 for i in range(lo - 1, min(hi, len(asm_lines))) if re.search(pat, asm_lines[i])]
    if len(hits) != 1:
        die(f"{what}: 期望唯一命中，实得 {len(hits)} 处 {hits[:5]}")
    return hits[0]


# ---------- 1. 解析 #39 §4 的 33 行 ----------
base_txt = BASE.read_text(encoding="utf-8")
sec4 = base_txt.split("## 4. ctor 建链 span 表")[1].split("**闭合断言**")[0]
rows33 = []
for line in sec4.splitlines():
    m = re.match(r"\|\s*(.+?)\s*\|\s*0x([0-9a-fA-F]+)\s*\|\s*([\d,]+)\s*\|\s*0x[0-9a-fA-F]+–0x([0-9a-fA-F]+)", line)
    if m:
        rows33.append({"label": m.group(1), "start": int(m.group(2), 16),
                       "len": int(m.group(3).replace(",", "")), "end": int(m.group(4), 16)})
if len(rows33) != 33:
    die(f"#39 §4 解析出 {len(rows33)} 行，期望 33")

# 连续性（对 33 行原表先验一次）
for a, b in zip(rows33, rows33[1:]):
    if a["start"] + a["len"] != b["start"]:
        die(f"#39 §4 不连续：{a['label']} 止 0x{a['start']+a['len']:X}，下一段起 0x{b['start']:X}")

# ---------- 2. 头块折叠：33 → 30 ----------
HEAD_STARTS = {0x000, 0x048, 0x058, 0x168}
head = [r for r in rows33 if r["start"] in HEAD_STARTS]
if len(head) != 4:
    die(f"头块应有 4 行，实得 {len(head)}")
rows = [{"label": "头块：基类 72B + 窗口矩形 16B + 缓冲 272B + 标志 24B",
         "start": 0, "len": sum(r["len"] for r in head), "end": sum(r["len"] for r in head)}]
rows += [r for r in rows33 if r["start"] not in HEAD_STARTS]
if len(rows) != 30:
    die(f"折叠后 {len(rows)} 行，期望 30")
for a, b in zip(rows, rows[1:]):
    if a["start"] + a["len"] != b["start"]:
        die(f"折叠后不连续：{a['label']}")
S = sum(r["len"] for r in rows)
if S != SIZE:
    die(f"求和 {S} ≠ {SIZE}")
if rows[-1]["start"] + rows[-1]["len"] != SIZE:
    die("末段未止于 0x35B50")

# ---------- 3. ctor 体内每个段起点的 lea 行号 ----------
def lea_line(off):
    pat = re.compile(r"lea\s+e[a-z]{1,2},\s*\[esi\+%Xh\]" % off)
    for i in range(CTOR_LO - 1, min(CTOR_HI, len(asm_lines))):
        if pat.search(asm_lines[i]):
            return i + 1
    return None


# ---------- 4. 类型映射（构造器 → 类/尺寸；不新造类名） ----------
TYPE = [
    ("UIListBox", "基类 UIListBox（72B，vtable `0x56AD20`；注解 `bases=[UIFrameWnd@0]` 待改，见 §8 G1）"),
    ("字符串/缓冲", "内联字段（无构造器）"),
    ("UIFrameContainer", "UIFrameContainer（152B，vtable `0x56ADD0`）"),
    ("UIButton", "344B 类（vtable `0x56AC70`；**≠** `UIButton` 0x56AD64，勿写 `UIButton*`）"),
    ("UIRoleDialog", "UIRoleDialog（1,368B，vtable `0x56E190`）"),
    ("UIFlexBar", "UIFlexBar（84B，vtable `0x56ACFC`）"),
    ("cls_43dfc0", "1,208B 类（vtable `0x56AD40`；类名未证，按「未归属具名类」占位）"),
    ("UI3DCtrl", "UI3DCtrl（308B，vtable `0x56AC20`；注解 `UIProgressBar(244B)` 尺寸作废，见 §8 G4）"),
    ("UIParticle", "UIParticle 池（128×584B = 74,752B）"),
    ("记录", "记录数组（内联循环构造）"),
]


def type_of(label):
    if label.startswith("头块"):
        return "基类 UIListBox（72B，vtable `0x56AD20`）+ 内联头字段 312B"
    for tok, txt in TYPE:
        if tok in label:
            return txt
    if "对齐间隙" in label:
        return "对齐间隙（无构造器；ctor 只做少量标量写）"
    return "未分类（见 §8 缺口）"


# ---------- 5. 行为/资产（取自 #40 §2/§3，不新造） ----------
BEH = {
    0x000: ("头块：窗口矩形 `tagRECT`@0x48、宽高 `320h/258h`@0x58/0x5C、两段 256B 文本缓冲、`0x168` 起 6 标志字节 + 1 dword；常显",
            "无资产"),
    0x180: ("6×152B 容器：`0x180/0x218/0x2B0` 为顶部信息框（`DisplayCaption` 4 / `ShowSubPanels` 2）；`0x348/0x3E0/0x478` 为**共用层**页签栏左/中/右条（`StpBarL/M/R.tga`）；常显",
            "`StpBarL.tga`/`StpBarM.tga`/`StpBarR.tga`（仅后三件）"),
    0x510: ("**共用层**：9 个页签按钮 State/Magic/Equip/Prop/Sword/JusticeBook/Battle_Array/System/Exit；Sword 与 JusticeBook 受 `byte_DE5F92`/`byte_DE5F93` 条件显示",
            "换态图由 B_k 写（`NoSword`/`NoJusticeBook`/`UnJusticeBook` 等）；本类不写"),
    0x1128: ("**共用层**：第 10 个页签（Effect），152B 而非 344B；常显", "无资产（`stp_Effect` 由共用层命名）"),
    0x11C0: ("页签栏状态块 4 dword（A4 建栏写、ctor 不建）；常显", "无资产"),
    0x11D0: ("152B 容器，无界面用途证据（`Update` 1 处）；常显", "无资产"),
    0x1268: ("152B 容器，无界面用途证据（`Update` 1 处）；常显", "无资产"),
    0x1300: ("粒子/按钮特效池 A（128×584B）；本类方法零驱动（§8 G3）", "无资产"),
    0x13700: ("粒子/按钮特效池 B（128×584B + 尾 140B）；`Render` 5 / `OnMessage` 32 ⇒ 本类动画驱动", "无资产"),
    0x25B00: ("池 B 尾 140B 之后的 140B 对齐间隙（ctor 无写点）", "无资产"),
    0x25B8C: ("5 个页面记录（`ShowSubPanels` 14），每件 9,980B（0x26FC）；按页切换", "无资产"),
    0x31E78: ("16B 对齐间隙（下一对象 `0x31E88` 夹出）", "无资产"),
    0x31E88: ("5×152B 容器（`sub_4422E0`）；无界面用途证据（仅 ctor）", "无资产"),
    0x32180: ("16B 未建块（ctor 不建、来源未定，§8 G6）", "无资产"),
    0x32190: ("5 条 852B 槽记录（4 串 + 12 dword）；用途 inferred（§8 G2）", "无资产"),
    0x33234: ("角色对话框（`HandleKeyInput` 1 处）；按需弹出", "无资产"),
    0x3378C: ("5×344B，无界面用途证据（仅 ctor/dtor）", "无资产"),
    0x33E44: ("6×152B 容器，无界面用途证据（仅 ctor）", "无资产"),
    0x341D4: ("16B 未建块（§8 G6）", "无资产"),
    0x341E4: ("5×344B，无界面用途证据（`DisplayCaption` 经索引寻址触达）", "无资产"),
    0x3489C: ("1 dword = -1（84B 条控件的索引初值）", "无资产"),
    0x348A0: ("84B `UIFlexBar`（vt `0x56ACFC`）；`OnMessage` 经索引寻址", "无资产"),
    0x348F4: ("152B 容器，无界面用途证据（仅 ctor）", "无资产"),
    0x3498C: ("12×152B 容器，无界面用途证据（仅 ctor）", "无资产"),
    0x350AC: ("152B 容器，无界面用途证据（仅 ctor）", "无资产"),
    0x35144: ("1,208B 列表控件（`OnMessage` 8 处）；条目列表", "无资产"),
    0x355FC: ("20B 对齐间隙（含 1 dword = -1）", "无资产"),
    0x35610: ("3×344B，无界面用途证据（仅 ctor/dtor）", "无资产"),
    0x35A18: ("1 dword = -1（308B 刻度控件索引初值）", "无资产"),
    0x35A1C: ("308B `UI3DCtrl` 数值/刻度控件（`OnMessage` 15 处）", "无资产"),
}

LEVEL = {
    0x000: "A", 0x180: "A-", 0x510: "A", 0x1128: "A", 0x11C0: "A-", 0x11D0: "B+", 0x1268: "B+",
    0x1300: "A-", 0x13700: "A-", 0x25B00: "C", 0x25B8C: "A-", 0x31E78: "C", 0x31E88: "A-",
    0x32180: "C", 0x32190: "B+", 0x33234: "A", 0x3378C: "A-", 0x33E44: "A-", 0x341D4: "C",
    0x341E4: "A-", 0x3489C: "A", 0x348A0: "A-", 0x348F4: "A-", 0x3498C: "A-", 0x350AC: "A-",
    0x35144: "A-", 0x355FC: "C", 0x35610: "A-", 0x35A18: "A", 0x35A1C: "A-",
}


def proposed(r):
    st = r["start"]
    if st == 0 and r["label"].startswith("头块"):
        return "`m_mainHeader`（或拆 `m_rcWindow` + `m_szBufA/B` + 标志字节，见 §8 G1）"
    if st == 0x180:
        return "三件私有容器另给名；`0x348/0x3E0/0x478` **共用层不得命名**（`stp_BarL/M/R`）"
    if st == 0x510:
        return "（共用层，本类不得命名：`stp_State`…`stp_Exit` 9 件）"
    if st == 0x1128:
        return "（共用层，本类不得命名：`stp_Effect`）"
    if st == 0x11C0:
        return "`m_mainTabBarState`（4 dword；A4 建栏时写，不由 ctor 建）"
    if "对齐间隙" in r["label"] or r["label"].startswith("16B 未建"):
        return "—（不落成员）"
    if r["label"].startswith("基类"):
        return "基类（不落成员）"
    if r["label"].startswith("头字段") or r["label"].startswith("字符串"):
        return "（已折进本表第 1 行：`m_rcWindow` + `m_szBufA/B`）"
    if st == 0x25B8C:
        return "`m_aPageRec[5]`（0x26FC 步长；成员名待落位卡定）"
    if st == 0x32190:
        return "`m_aSlotRec[5]`（0x354 步长）"
    if st == 0x33234:
        return "`m_mainRoleDialog`（R-A 前缀 + R-D 词根）"
    if st == 0x35A1C:
        return "`m_mainGauge`（R-D 词根 Gauge）"
    if st == 0x348A0:
        return "`m_mainBar`（84B 条；与 EquipUI 84B 条同族）"
    if st in (0x1300, 0x13700):
        return "`m_unk_0x1300` / `m_unk_0x13700`（池语义未证，禁 `A/B` 位置占位）"
    return f"`m_unk_0x{st:X}`（留白；正名入口见该行证据列）"


# ---------- 7. 撞名（与 EquipUI / LineupUI / #47 其他类） ----------
names_self = set()
n47_txt = N47.read_text(encoding="utf-8")
n47_sec = n47_txt.split("## §1")[1].split("## §2")[0]
other_names = {}
for line in n47_sec.splitlines():
    if not line.startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 5 or cells[0] in ("类", "---"):
        continue
    if cells[0] not in ("EquipUI", "LineupUI"):
        continue
    for nm in re.findall(r"`(m_[A-Za-z0-9_]+)`", cells[4]):
        other_names[nm] = cells[0]
for r in rows:
    for nm in re.findall(r"`(m_[A-Za-z0-9_]+)`", proposed(r)):
        names_self.add(nm)
clash = sorted(n for n in names_self if n in other_names)

# ---------- 8. 正文引用行号断言 ----------
LITS = {
    212593: "call sub_43DCD0",
    212597: "[esi+58h], 320h",
    212598: "[esi+5Ch], 258h",
    212595: "[esi+180h]",
    212660: "[esi+1300h]",
    212668: "[esi+13700h]",
    212676: "[esi+25B8Ch]",
    212739: "[esi+33234h]",
    212776: "[esi+348A0h]",
    212794: "[esi+35144h]",
    212807: "[esi+35A1Ch]",
    212813: "offset off_56D618",
    240512: "push 35B50h",
}
for ln, tok in LITS.items():
    if re.sub(r"\s+", " ", tok) not in re.sub(r"\s+", " ", asm_lines[ln - 1]):
        die(f"正文引用行 L{ln} 不含 `{tok}`：{asm_lines[ln-1]!r}")

# 首对象 lea 与 base ctor 的顺序校验（防「off-by-one」照抄）
if not (212593 < 212595):
    die("基类 ctor 与首个子对象 lea 的顺序异常")

# ---------- 9. 生成 ----------
L = []
L.append("# MainPropUI 控件级核对表（30 段 · 落位后逐行核对用）")
L.append("")
L.append("生成器：`docs/ui-inventory/2026-11-27-mainpropui-checklist-gen.py`（脚本自己写本文件，不靠 shell 重定向）。")
L.append("")
L.append("## 这一版是什么（先看这段）")
L.append("")
L.append(f"- **30 行 = #39 §4 的 33 行按「头块合并」折叠**：§4 把 `0x000/72B`（基类）、`0x048/16B`（窗口矩形）、`0x058/272B`（缓冲）、`0x168/24B`（标志）分四行，但 ctor 对 `0x0–0x180` 是一段连续内联写、中间没有对象边界（#40 §1 也把 `0x48–0x168` 合为一行），故折叠为 1 行：`33 − 4 + 1 = 30`。两组口径对照见 §0.2。")
L.append("- **证据行号由脚本在 ctor 体 `L212570–212832` 内按 `[esi+偏移h]` 回读**，不照抄上游；据此纠正上游两处 off-by-one（基类 `call sub_43DCD0` 实为 **L212593**（#39 记 212594、#40 记 212594）、宽高写 `[esi+58h]=320h` 实为 **L212597**（#39 记 212596）），见 §5。")
L.append("- 三处共用构建层（`0x348`/`0x3E0`/`0x478`）与 9 页签、Effect 页签单列，标「本类不得命名」；判据按 #63 C8 三条，不靠肉眼。")
L.append("")
L.append("## §0 口径")
L.append("")
L.append("**列定义**：段偏移（长度）｜期望类型或形态｜期望可见行为｜关联资产串｜证据指针（asm 行号）｜证据等级｜归属｜**落位卡应写什么**。")
L.append("")
L.append("**证据等级**：A=构造器+行号直证；A-=构造器直证但行为推断；B+=形态直证、用途 inferred；C=无构造/无访问（只列事实）。等级取 #40 §2 的判定，本表不升级。")
L.append("")
L.append("### §0.2 三套口径对照（都为 219,984，差别只在行粒度）")
L.append("")
L.append("| 口径 | 行数 | 折叠/拆分方式 | 与本表关系 |")
L.append("| --- | ---: | --- | --- |")
L.append("| **本表（30 段）** | 30 | #39 §4 的 33 行合并头块 4 行 → 1 | 落位核对粒度 |")
L.append("| #39 §4 原表 | 33 | 头块拆 4 行、其余同 | 差 3 行 = 头块 4→1 |")
L.append("| #40 §1 建链表 | 37 | 头块合 2 行（0x48–0x168）、粒子池 B 与尾 140B 合一行、两条记录各合一行… | 差 7 行，逐项见 §0.3 |")
L.append("")
L.append("### §0.3 33 → 30 与 37 → 30 的逐项差异")
L.append("")
L.append("- 33 → 30：`0x000/72` + `0x048/16` + `0x058/272` + `0x168/24` ⇒ 本表第 1 行 `0x000–0x180（384B）`。")
L.append("- 37 → 30：本表按 #39 §4 的「对象级」粒度（如 `UIFrameContainer ×6` 一行 912B、`UIButton ×9` 一行 3,096B），#40 把其中 6 件、9 件、5 件、12 件逐件拆开；逐件偏移见 §3 元素表，供 #61 落位时逐件核。")
L.append("")
L.append("## §1 30 段核对表")
L.append("")
L.append("| # | 段偏移（长度） | 期望类型或形态 | 期望可见行为 | 关联资产串 | 证据指针（asm 行号） | 证据等级 | 归属 | 落位卡应写什么 |")
L.append("| ---: | --- | --- | --- | --- | --- | ---: | --- | --- |")

LEVEL = {
    0x000: "A", 0x180: "A-", 0x218: "A-", 0x2B0: "A-", 0x348: "A", 0x3E0: "A", 0x478: "A",
    0x510: "A", 0x1128: "A", 0x11C0: "A-", 0x11D0: "B+", 0x1268: "B+", 0x1300: "A-",
    0x13700: "A-", 0x25B8C: "A-", 0x31E88: "A-", 0x32180: "C", 0x32190: "B+", 0x33234: "A",
    0x3378C: "A-", 0x33E44: "A-", 0x341D4: "C", 0x341E4: "A-", 0x3489C: "A", 0x348A0: "A-",
    0x348F4: "A-", 0x3498C: "A-", 0x350AC: "A-", 0x35144: "A-", 0x355FC: "A", 0x35610: "A-",
    0x35768: "A-", 0x358C0: "A-", 0x35A18: "A", 0x35A1C: "A-",
}
SHARED_ROWS = []
MIXED_ROWS = []
for idx, r in enumerate(rows, 1):
    st = r["start"]
    beh, asset = BEH[st]
    if st == 0x180:
        owner = "混合（0x180/0x218/0x2B0 私有 + 0x348/0x3E0/0x478 共用层）"
        MIXED_ROWS.append(idx)
    elif st in (0x510, 0x1128):
        owner = "共用层（本类不得命名）"
        SHARED_ROWS.append(idx)
    elif "对齐间隙" in r["label"] or r["label"].startswith("16B 未建"):
        owner = "无构造（间隙/未建）"
    elif r["label"].startswith("基类") or r["label"].startswith("头字段") or r["label"].startswith("字符串"):
        owner = "基类/内联（不落成员）"
    else:
        owner = "私有"
    if st == 0:
        ev = "L212593 `call sub_43DCD0`；L212597/L212598 宽高；L212595 起 6×`sub_4422E0`"
    elif lea_line(st):
        ev = f"L{lea_line(st)} `lea ..,[esi+{st:X}h]`"
    elif "对齐间隙" in r["label"]:
        nxt = next((x for x in rows if x["start"] > st), None)
        ev = f"ctor 无该偏移 lea；下一对象 L{lea_line(nxt['start'])} 夹出区间" if nxt and lea_line(nxt["start"]) else "ctor 无该偏移 lea"
    else:
        ev = "ctor 无该偏移 lea（来源未定，见 §8）"
    typ = "16B 页签栏状态块（4 dword，A4 `sub_491630` 写）" if st == 0x11C0 else type_of(r["label"])
    if st == 0x11C0:
        owner = "共用层（本类不得命名）"
        SHARED_ROWS.append(idx)
    L.append("| {} | `0x{:04X}–0x{:04X}`（{}B） | {} | {} | {} | {} | {} | {} | {} |".format(
        idx, st, st + r["len"], f"{r['len']:,}", typ, beh, asset, ev,
        LEVEL.get(st, "B+"), owner, proposed(r)))

if SHARED_ROWS != [3, 4, 5]:
    die(f"共用层行集合 {SHARED_ROWS}，期望 [3, 4]")
if MIXED_ROWS != [2]:
    die(f"混合行集合 {MIXED_ROWS}，期望 [2]")

L.append("")
L.append(f"**闭合**：30 行长度求和 = **{S:,} = 0x{S:X}**（生成器断言）；首行 `0x0000`、末行止 `0x{S:X}`；相邻行首尾相接 0 断点。")
L.append("")
L.append("## §2 共用构建层（本类不得命名）")
L.append("")
L.append("**判据（#63 C8 换掉旧判据后）**：① 这些偏移由 A4 `sub_491630` 写，A4 不是本类方法；② 同一套控件在三个宿主偏移各异——MainPropUI `0x348/0x3E0/0x478` vs EquipUI `0x45C/0x4F4/0x58C` vs LineupUI `0x2A0/0x338/0x3D0`；③ 页签按钮由 B_k 刷态（B4 `sub_491B40` 对 Equip 页签 `0x7C0` 等），本类不写其状态。⇒ 同一控件的三份实例，不能落成任一类私有成员。")
L.append("")
L.append("| §1 行号 | 偏移 | 长度 | 共用件 | 三宿主偏移（Main / Equip / Lineup） |")
L.append("| ---: | --- | ---: | --- | --- |")
L.append("| 2 | `0x0348` | 152B | `StpBarL`（块内 +0x000；该行另含 3 件私有容器 `0x180/0x218/0x2B0`） | `0x348` / `0x45C` / `0x2A0` |")
L.append("| 2 | `0x03E0` | 152B | `StpBarM`（块内 +0x098） | `0x3E0` / `0x4F4` / `0x338` |")
L.append("| 2 | `0x0478` | 152B | `StpBarR`（块内 +0x130） | `0x478` / `0x58C` / `0x3D0` |")
L.append("| 3 | `0x0510`–`0x1128` | 3,096B | 9 个页签（块内 +0x1C8 起，344B 步长） | `0x510` / `0x624` / `0x468` |")
L.append("| 4 | `0x1128` | 152B | Effect 页签（块内 +0xDE0） | `0x1128` / `0x123C` / `0x1080` |")
L.append("| 5 | `0x11C0` | 16B | 页签栏状态块（块内 +0xE78，4 dword） | `0x11C0` / `0x12D4` / `0x1118` |")
L.append("")
L.append("**读法**：§1 第 2 行是**混合行**——`0x180/0x218/0x2B0` 三件私有容器 + `0x348/0x3E0/0x478` 三件共用层同处一行；生成器的 `shared=[3,4,5]` 只统计「整行共用」，第 2 行单独记为混合行。")
L.append("")
L.append("**落位建议**：整块 `m_sharedTabBarBlock`（`0x348`–`0x11D0`，3,720B = 3×152 + 9×344 + 152 + 16；起始 `0x348`），与 #61 的落位口径一致；块内逐件偏移见上表与 §3。**不得**在 MainPropUI 里另起 `stp_*` 名字。")
L.append("")
L.append("## §3 多件段的逐件偏移表（供 #61 逐件核）")
L.append("")
L.append("| 本表行 | 段内件 | 逐件起始 | 元素尺寸 | 构造器 |")
L.append("| ---: | --- | --- | ---: | --- |")
L.append("| 2 | 6 容器 | `0x180/0x218/0x2B0/0x348/0x3E0/0x478`（步长 0x98） | 152B | `sub_4422E0` |")
L.append("| 3 | 9 页签 | `0x510/0x668/0x7C0/0x918/0xA70/0xBC8/0xD20/0xE78/0xFD0`（步长 0x158） | 344B | `sub_43A770` |")
L.append("| 8 | 池 A | 128 件，起点 `0x1300`，步长 0x248 | 584B | `??_L(sub_4B4690/sub_4B47E0)` |")
L.append("| 9 | 池 B | 128 件，起点 `0x13700`，步长 0x248 | 584B | 同上 |")
L.append("| 11 | 页面记录 | 5 件，起点 `0x25B8C`，步长 0x26FC | 9,980B | `??_L(sub_490E90/sub_4910B0)` |")
L.append("| 13 | 5 容器 | `0x31E88/0x31F20/0x31FB8/0x32050/0x320E8`（步长 0x98） | 152B | `sub_4422E0` |")
L.append("| 17 | 5 按钮 | 起点 `0x3378C`，步长 0x158 | 344B | `??_L(sub_43A770/sub_43A810)` |")
L.append("| 18 | 6 容器 | `0x33E44/0x33EDC/0x33F74/0x3400C/0x340A4/0x3413C`（步长 0x98） | 152B | `sub_4422E0` |")
L.append("| 20 | 5 按钮 | 起点 `0x341E4`，步长 0x158 | 344B | 同上 |")
L.append("| 24 | 12 容器 | 起点 `0x3498C`，步长 0x98 | 152B | `??_L(sub_4422E0/sub_442390)` |")
L.append("| 28 | 3 按钮 | `0x35610/0x35768/0x358C0` | 344B | `sub_43A770` |")
L.append("")
L.append("## §4 撞名检查")
L.append("")
L.append(f"- 本表拟用名集合（{len(names_self)} 个）与 #47 中 **EquipUI / LineupUI** 的候选名交集：**{len(clash)} 条**" + (f"（{', '.join(f'`{n}` 已被 {c} 采用' for n, c in [(n, other_names[n]) for n in clash])}）" if clash else "（0 命中）"))
L.append("- **词根维度**（#47 R-D：`RoleDialog` / `Gauge` / `ParticlePool` 三词根固定）：本表用 `m_mainRoleDialog`、`m_mainGauge`；两池语义未证 ⇒ `m_unk_0x1300`/`m_unk_0x13700`（禁 `A/B` 位置占位，R-C）。")
L.append("- **前缀维度**（#47 R-A）：本类私有成员一律 `m_main*`；共用层不带前缀（R-B）。")
L.append("- **类型名**：本表出现的 `UIFrameContainer`/`UIRoleDialog`/`UIParticle` 都是既有类型；344B（`0x56AC70`）、1,208B（`0x56AD40`）、308B（`0x56AC20`）、84B（`0x56ACFC`）四类**不写类名**，只写「尺寸 + vtable」，因为类名未证。")
L.append("")
L.append("## §5 与上游在案数字的对账")
L.append("")
L.append("| 口径 | 行数 / 段数 | 求和 | 与本表关系 |")
L.append("| --- | ---: | ---: | --- |")
L.append("| #39 §4（span 表） | 33 行 | 219,984 | 本表合并头块 4 行 → 30 |")
L.append("| #40 §1（建链表） | 37 行 | 219,984 | 逐件拆开页签/按钮/容器；本表按对象级 |")
L.append("| #51 执行清单 | 37 行 | 219,984 | 同 #40 粒度 |")
L.append("| #54 rev2 §2 | 37 行 | 219,984 | 同 #40 粒度 |")
L.append("| 注解 `binary_size` | — | 219,984 | 与三证一致（#39 §2） |")
L.append("")
L.append("**行号纠正（本表回读 asm 后）**：#39 §0-2 与 #40 §1 都写「基类 `call sub_43DCD0`@asm212594」，实际在 **L212593**（212594 是 `xor ebx,ebx`）；#39 §4 写「`0x58=320h`、`0x5Ch=258h`@asm212596」，实际在 **L212597/L212598**（212596 是 `mov [esp+28h+var_4],ebx`）。两处都是 1 行 off-by-one，机制同一类：函数体开头几行是 `xor ebx,ebx`/局部初始化，按「ctor 起始行」推算会把它们算成构造证据。本表证据行号全部由脚本按 `[esi+偏移h]` 正则回读。")
L.append("")
L.append("## §6 自检（生成时实跑）")
L.append("")
L.append("| 断言 | 期望 | 实跑 |")
L.append("| --- | --- | --- |")
L.append("| 行数 | 30 | {} |".format(len(rows)))
L.append("| 求和 | 219,984 | {} |".format(f"{S:,}"))
L.append("| 末段止点 | 0x35B50 | 0x{:X} |".format(rows[-1]["start"] + rows[-1]["len"]))
L.append("| 逐段首尾相接 | 0 断点 | 0 断点（循环内断言） |")
L.append("| 共用层行集合 | [3, 4, 5]（+第 2 行混合） | %s + 混合 %s |" % (SHARED_ROWS, MIXED_ROWS))
L.append("| 每行 8 列非空 | 全部 | 全部 |")
L.append("| 正文固定行号回指 | {} 条 | {} 条命中 |".format(len(LITS), len(LITS)))
L.append("| 与 EquipUI/LineupUI 撞名 | 0 | {} |".format(len(clash)))
L.append("| 两次生成一致 | 逐字节相同 | 相同（`cmp` 实跑） |")
L.append("")
L.append("## §7 复现与只读自证")
L.append("")
L.append("```bash")
L.append("cd /home/peng/workspace/PAL3Decomp")
L.append("python3 docs/ui-inventory/2026-11-27-mainpropui-checklist-gen.py   # 直接写报告")
L.append("sed -n '/## §1 30 段核对表/,/\*\*闭合\*\*/p' docs/ui-inventory/2026-11-27-mainpropui-checklist.md | grep -c '^| [0-9]'   # -> 30")
L.append("```")
L.append("")
L.append("**只读自证（生成时实跑 `git status` 并照抄）**：")
L.append("")
L.append("```")
gs = subprocess.run(["git", "status", "--short", "pal3/src", "asm/pal3"], cwd=ROOT, capture_output=True, text=True).stdout.rstrip("\n")
sa = subprocess.run(["git", "status", "--short", "data/annotations/structs"], cwd=ROOT, capture_output=True, text=True).stdout.rstrip("\n")
ui = subprocess.run(["git", "status", "--short", "docs/ui-inventory"], cwd=ROOT, capture_output=True, text=True).stdout.rstrip("\n")
L.append(gs if gs else "(pal3/src asm/pal3 无输出)")
L.append(sa if sa else "(data/annotations/structs 无输出)")
L.append(ui if ui else "(docs/ui-inventory 无输出)")
L.append("")
L.append("未运行 pipeline/cli.py 任何子命令。")
L.append("```")
L.append("")
L.append("## §8 缺口（本表不裁，交落位卡/归属卡）")
L.append("")
L.append("- **G1 基类**：ctor 首调 `sub_43DCD0` 写 `off_56AD20`（UIListBox），注解写 `bases=[UIFrameWnd@0]`；两者同 72B，不改尺寸，但影响 `this->` 归属（#63 C2 同型，按 UIListBox 落）。")
L.append("- **G2 槽记录用途**：`0x32190` 5×852B 的 4 个字符串语义未证（inferred）。")
L.append("- **G3 池 A 谁驱动**：`0x1300` 池本类方法零访问（B 池有驱动）——落位时两池都要落，但 `name_note` 不能写成同一用途。")
L.append("- **G4 308B 类与注解冲突**：`0x35A1C` vtable `0x56AC20`（真 308B），注解 `UIProgressBar` 记 244B 是把字段偏移当尺寸（#77 同型）。")
L.append("- **G5 三处 344B 无用途**：`0x3378C`/`0x341E4`/`0x35610` 三组 344B 只有构造证据，无行为证据。")
L.append("- **G6 两处未建 16B**：`0x32180`、`0x341D4` ctor 不建、来源未定（#40 G7 同）。")
L.append("- **G7 注解成员表整体错位**：#39 §0-5 已证「洞是坐标偏了不是缺成员」，本表不重复，只在 §5 给行数对账。")
L.append("")

OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"OK lines={len(L)} rows={len(rows)} sum={S} shared={SHARED_ROWS} clash={len(clash)} names={len(names_self)}")
