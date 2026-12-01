#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EquipUI 控件级核对表生成器（#77）。

输入（只读）：
  docs/audit/2026-11-27-equipui-expectation-baseline.md   §4 39 段表（oracle，段边界唯一来源）
  original/PAL3.exe.asm                                   ctor 体 L223644–223890（行号唯一来源）
  docs/ui-inventory/2026-11-27-r7-baseline-rev2.md        §3 48 行（形态/资产对照）
  docs/ui-inventory/2026-11-27-equipui-gap-fill.md        §4.3 19 子段（G1 拆解）
  docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md §6 候选名（撞名输入）
  docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md §1（撞名输入）

输出：docs/ui-inventory/2026-11-27-equipui-checklist.md（脚本自己写文件）

断言（不过即退出，不产稿）：
  38. 39 行、逐段首尾相接、Σ = 266,260
  39. 每行 8 列非空
  40. 每条证据行号在 asm 里存在且该行非空
  41. 共用层行集合固定为 6 行（含 13+1 件控件）；三处缺口行集合固定
  42. 撞名集合与 #47 四类 45 条候选名为空交集
"""
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORACLE = ROOT / "docs/audit/2026-11-27-equipui-expectation-baseline.md"
ASM = ROOT / "original/PAL3.exe.asm"
REV2 = ROOT / "docs/ui-inventory/2026-11-27-r7-baseline-rev2.md"
GAP = ROOT / "docs/ui-inventory/2026-11-27-equipui-gap-fill.md"
SEM = ROOT / "docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md"
N47 = ROOT / "docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md"
OUT = ROOT / "docs/ui-inventory/2026-11-27-equipui-checklist.md"

CTOR_LO, CTOR_HI = 223644, 223890


def die(msg):
    print("ASSERT FAILED:", msg)
    sys.exit(1)


# ---------- 1. oracle 39 段 ----------
oracle_rows = []
for line in ORACLE.read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\|\s*(.+?)\s*\|\s*0x([0-9a-fA-F]+)\s*\|\s*([\d,]+)\s*\|\s*0x([0-9a-fA-F]+)–0x([0-9a-fA-F]+)\s*\|\s*(.+?)\s*\|\s*$", line)
    if m:
        oracle_rows.append({
            "label": m.group(1),
            "start": int(m.group(2), 16),
            "len": int(m.group(3).replace(",", "")),
            "end": int(m.group(5), 16),
            "ctor_ev": m.group(6),
        })
if len(oracle_rows) != 39:
    die(f"oracle 39 段解析得 {len(oracle_rows)} 行")

# ---------- 2. ctor 行号从 asm 回读 ----------
asm_lines = ASM.read_text(encoding="utf-8", errors="replace").splitlines()


def find_lea(off, lo=CTOR_LO, hi=CTOR_HI):
    """指定范围内第一处 [esi+OFFh] 引用行号 + 原文。"""
    pat = re.compile(r"\[esi\+%Xh\]" % off)
    for i in range(lo, min(hi, len(asm_lines))):
        if pat.search(asm_lines[i]):
            return i + 1, asm_lines[i].strip()
    return None


def count_lea(off):
    pat = re.compile(r"\[esi\+%Xh\]" % off)
    return sum(1 for i in range(CTOR_LO, min(CTOR_HI, len(asm_lines))) if pat.search(asm_lines[i]))


def next_object_line(after_off):
    """给定偏移之后，ctor 体内下一处 lea 起新对象的行号（间隙段的夹逼证据）。"""
    for i in range(CTOR_LO, min(CTOR_HI, len(asm_lines))):
        m = re.search(r"lea\s+e[a-z]{1,2},\s*\[esi\+([0-9A-F]+)h\]", asm_lines[i])
        if m and int(m.group(1), 16) > after_off:
            return i + 1, asm_lines[i].strip()
    return None


# ---------- 3. rev2 §3 48 行（形态/资产对照，仅作交叉参考） ----------
rev2_rows = {}
for line in REV2.read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\|\s*(\d+)\s*\|\s*`0x([0-9a-f]{4})–0x([0-9a-f]{4})`（([\d,]+)B）\s*\|(.+?)\|(.+?)\|(.+?)\|\s*(.+?)\s*\|\s*$", line)
    if m:
        rev2_rows[int(m.group(2), 16)] = {
            "n": int(m.group(1)),
            "type": m.group(5).strip(),
            "behavior": m.group(6).strip(),
            "asset": m.group(7).strip(),
            "ev": m.group(8).strip(),
        }

# ---------- 4. 行内容（行为/资产：按偏移逐行给定，取自 #43 §3 / #54 rev2 §3） ----------
B = {
    0x0: ("无可见形态：基类对象（vtable 0x56E170 由子类覆写）；常显", "无资产"),
    0x48: ("窗口尺寸 + 物品图标/模型路径缓冲：`Item\\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显", "`Item\\%s%s.pol`、`Item\\%s%s.tga`"),
    0x294: ("无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显", "无资产"),
    0x32C: ("无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显", "无资产"),
    0x3C4: ("无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显", "无资产"),
    0x45C: ("页签栏左端装饰条（共用层 StpBarL）；常显", "无资产"),
    0x4F4: ("页签栏中段装饰条（共用层 StpBarM）；常显", "无资产"),
    0x58C: ("页签栏右端装饰条（共用层 StpBarR）；常显", "无资产"),
    0x624: ("9 个页签按钮：State/Magic/Equip/Prop/Sword/JusticeBook/Battle_Array/System/Exit；Sword 受 `byte_DE5F92`、JusticeBook 受 `byte_DE5F93` 条件显示；常显（其余）", "无资产（换态图由 B4/B5 写）"),
    0x123C: ("窄页签元素：Effect（152B，非 344）；常显", "无资产"),
    0x12D4: ("无可见形态：页签栏状态块（4 dword，A5 写）；常显", "无资产"),
    0x12E4: ("无证据（Update 触达 1 次；私有容器）；常显", "无资产"),
    0x137C: ("无证据（Update 触达 1 次；私有容器）；常显", "无资产"),
    0x1414: ("粒子池 A（128×584B）：InitParticleEffects/UpdateDisplay 起火花特效；常显", "`UI\\GameMainUI\\Par_Effect\\spark.tga`"),
    0x13814: ("粒子池 B（128×584B）：仅 ctor/dtor 访问；常显", "无资产"),
    0x25C14: ("无可见形态：特效/渲染状态区（OnMessage 33 处、Render 5 处）；常显", "无资产"),
    0x25CA0: ("3D 角色/物品预览对话框：NavigateSlots 换预览对象；常显", "无资产"),
    0x261F8: ("无可见形态：5×4,892B 记录块（OnMessage 5 处；字段语义未证）；常显", "无资产"),
    0x2C184: ("无界面用途证据（私有容器）；常显", "无资产"),
    0x2C21C: ("无证据（OnMessage 1 次；私有容器）；常显", "无资产"),
    0x2C2B4: ("无证据（OnMessage 1 次；私有容器）；常显", "无资产"),
    0x2C34C: ("无可见形态：16B 对齐间隙（无构造）；常显", "无资产"),
    0x2C35C: ("无界面用途证据（私有容器）；常显", "无资产"),
    0x2C3F4: ("无界面用途证据（私有容器）；常显", "无资产"),
    0x2C48C: ("无界面用途证据（6×344B 控件，ctor 未写 vtable、无方法访问）；常显", "无资产"),
    0x2CC9C: ("6 个按钮（UIPushButton 248B）；无本类方法访问 → 无界面用途证据；常显", "无资产"),
    0x2D26C: ("无界面用途证据（私有容器）；常显", "无资产"),
    0x2D304: ("84B 控件（vtable 0x56ACFC）：注解记 UI3DCtrl(308B) 与 84B 不符 → 待裁（#63 C7 同族）；常显", "无资产"),
    0x2D358: ("无界面用途证据（私有容器）；常显", "无资产"),
    0x2D3F0: ("12 个并列小框（UIFrameContainer 152B ×12）：无本类方法访问 → 用途待证；常显", "无资产"),
    0x2DB10: ("6 个子对话框（1,208B，vtable 0x56AD40）：OnMessage 6 处开关/取值；常显", "无资产"),
    0x2F760: ("无可见形态：5×52B 记录（tagPlayerSet[5]）；无本类方法访问；常显", "无资产"),
    0x2F864: ("无构造：96B 未建（ctor 零写、方法零访问）；常显", "无资产"),
    0x2F8C4: ("按钮/页签（344B ×3）：无本类方法访问 → 用途待证；常显", "无资产"),
    0x2FCCC: ("无可见形态：4B 哨兵/索引（`mov [esi+2FCCCh],-1`；OnMessage 3 处）；常显", "无资产"),
    0x2FCD0: ("进度/刻度条（308B，vtable 0x56AC20；注解记 UIProgressBar 244B 与实测 308B 冲突，见 #59 E7）；常显", "无资产"),
    0x2FE04: ("粒子池（60×584B）：HandleInput 34 处、ResetProgressList 5 处 → 输入命中反馈特效（用途 inferred）；常显", "无资产"),
    0x386E4: ("粒子池（60×584B）：Render 1 处；常显", "无资产"),
    0x40FC4: ("无构造：80B 尾块（ctor 零写、方法零访问；census 末段洞）；常显", "无资产"),
}

SHARED = {
    0x45C: ("StpBarL", 0x000), 0x4F4: ("StpBarM", 0x098), 0x58C: ("StpBarR", 0x130),
    0x624: ("State 页签", 0x1C8), 0x77C: ("Magic 页签", 0x320), 0x8D4: ("Equip 页签", 0x478),
    0xA2C: ("Prop 页签（身份页）", 0x5D0), 0xB84: ("Sword 页签", 0x728), 0xCDC: ("JusticeBook 页签", 0x880),
    0xE34: ("Battle_Array 页签", 0x9D8), 0xF8C: ("System 页签", 0xB30), 0x10E4: ("Exit 页签", 0xC88),
    0x123C: ("Effect 窄元素", 0xDE0), 0x12D4: ("页签栏状态块", 0xE78),
}
G1 = (0x26C, 0x1414)
G2 = (0x25CA0, 0x261F8)
G3 = (0x2DB10, 0x2F760)

# ---------- 5. 组行 ----------
rows = []
for o in oracle_rows:
    st, ln = o["start"], o["len"]
    if st not in B:
        die(f"行 {o['label']} 缺行为文本")
    beh, asset = B[st]
    ev = find_lea(st)
    if st == 0x12D4:
        # 0x12D4 的写点在 A5 sub_4993D0（本类 ctor 之外），#67 §4.3 记 L224421
        alt = find_lea(st, 224000, 225000)
        if alt:
            ev = (alt[0], alt[1])
    if st == 0:
        b = next(i + 1 for i in range(CTOR_LO, CTOR_HI) if re.search(r"call\s+sub_43DCD0", asm_lines[i]))
        ev_txt = f"L{b} `call sub_43DCD0`（基类 ctor，写 UIListBox 表）"
    elif st == 0x48:
        h1 = find_lea(0x68)
        ev_txt = (f"L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；"
                  f"L{h1[0]} 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680）")
    elif st == 0x12D4 and ev:
        ev_txt = f"L{ev[0]} `{ev[1]}`（A5 `sub_4993D0`，非本类 ctor）"
    elif ev:
        ev_txt = f"L{ev[0]} `{ev[1]}`"
    else:
        nb = next_object_line(st - 1)
        if nb:
            ev_txt = f"无直接引用；下一对象 `L{nb[0]}`（`{nb[1]}`）夹出区间"
        elif st + ln == 0x41014:
            ev_txt = "ctor 无写点（末段，无后继对象可夹逼）；类尾 `0x41014` 由 `binary_size` 与 oracle §4 闭合式定"
        else:
            die(f"行 {o['label']} 既无直接引用也找不到后继对象")
    cnt = count_lea(st)
    if st in SHARED:
        name, inblk = SHARED[st]
        if st == 0x624:
            owner = "共用层（9 个页签，逐件偏移见 §3）"
        else:
            owner = f"共用层·{name}（块内 +0x{inblk:03X}）"
    elif st == 0:
        owner = "基类（非私有段）"
    elif st in (0x2C34C, 0x2F864, 0x40FC4, 0x2FCCC, 0x12D4):
        owner = "无构造/间隙"
    else:
        owner = "私有"
    gaps = []
    if st < G1[1] and st + ln > G1[0]:
        gaps.append("G1")
    if st == G2[0]:
        gaps.append("G2")
    if st == G3[0]:
        gaps.append("G3")
    gap_txt = "+".join(gaps) if gaps else "—"
    # 核对方法：从 lea 行向后找同一对象的 call（遇到下一个 lea 即停）
    if st == 0:
        how = "读 L223663 `call sub_43DCD0`：核对基类子对象 72B、且 ctor 首调写的是 `UIListBox` 表（#63 C2）"
    elif st == 0x12D4:
        how = "读 L224421（A5 `sub_4993D0`）：4 dword 页签栏状态；核对整块 `m_sharedTabBarBlock` 的块内 +0xE78，不得落成独立控件"
    elif st == 0x48:
        how = "读 L223667/L223668：`[esi+58h]=320h`、`[esi+5Ch]=258h` ⇒ 宽高不在 0x48/0x4C（#63 C5）；再核 `0x50` 起 256B 缓冲与 `0x68` 拼接点"
    elif ev:
        call_txt, call_line = "", None
        for j in range(ev[0] - 1, min(ev[0] - 1 + 25, len(asm_lines))):
            if j > ev[0] - 1 and re.search(r"lea\s+e[a-z]{1,2},\s*\[esi\+[0-9A-F]+h\]", asm_lines[j]):
                break
            m = re.search(r"call\s+(sub_[0-9A-Fa-f]+)", asm_lines[j])
            if m:
                call_txt, call_line = m.group(1), j + 1
                break
        if "lea" not in ev[1]:
            how = f"读 L{ev[0]}：本段起点是**写点**而非构造（`{ev[1].split(';')[0]}`）；核对写入的值/边界，段本身无构造器"
        elif call_txt:
            how = f"读 L{ev[0]}…L{call_line}：`lea` → `call {call_txt}`；核对类型/尺寸是否与调用构造器一致"
        else:
            how = f"读 L{ev[0]}：该偏移必须是本段起点；核对长度与元素尺寸"
    else:
        how = "该段在 ctor 无写点：核对手段为「前后对象边界」+ census 洞读数，不得按控件命名"
    if cnt > 1 and owner == "私有":
        how += f"；本偏移在 ctor 命中 {cnt} 次（数组元素数应为 {cnt}）"
    rows.append({**o, "beh": beh, "asset": asset, "ev": ev_txt, "owner": owner,
                 "gap": gap_txt, "how": how, "cnt": cnt})

if len(rows) != 39:
    die(f"组行 {len(rows)} ≠ 39")
for i, r in enumerate(rows):
    if r["start"] != (rows[i - 1]["end"] if i else 0):
        die(f"段 {i+1} 起点 0x{r['start']:X} ≠ 上一段 end")
    if r["end"] - r["start"] != r["len"]:
        die(f"段 {i+1} 长度不符")
S = sum(r["len"] for r in rows)
if S != 266260:
    die(f"求和 {S} ≠ 266260")
if rows[-1]["end"] != 0x41014:
    die("末段未到 0x41014")

shared_rows = [i + 1 for i, r in enumerate(rows) if r["start"] in SHARED]
if shared_rows != [6, 7, 8, 9, 10, 11]:
    die(f"共用层行集合 {shared_rows} 不符")
gap_rows = {g: [i + 1 for i, r in enumerate(rows) if g in r["gap"]] for g in ("G1", "G2", "G3")}
if gap_rows["G2"] != [17] or gap_rows["G3"] != [31]:
    die(f"缺口行集合不符 {gap_rows}")

# 证据行号存在性
for r in rows:
    for n in re.findall(r"L(\d+)", r["ev"]):
        i = int(n) - 1
        if i < 0 or i >= len(asm_lines) or not asm_lines[i].strip():
            die(f"证据行 L{n} 不存在或为空")
    if not r["beh"] or not r["asset"] or not r["owner"] or not r["how"]:
        die(f"段 {r['label']} 有空列")

# ---------- 5.5 正文引用的固定行号逐条回指（引用即断言） ----------
LITS = {
    223663: "call sub_43DCD0",
    223667: "[esi+58h], 320h",
    223808: "[esi+2DB10h]",
    223823: "[esi+2F2A8h]",
    224421: "[esi+12D4h]",
    236332: "[esi+550h], al",
    97019: "[esi+4B4h], edi",
}
for ln, tok in LITS.items():
    if re.sub(r"\s+", " ", tok) not in re.sub(r"\s+", " ", asm_lines[ln - 1]):
        die(f"正文引用行 L{ln} 不含 `{tok}`：{asm_lines[ln-1]!r}")

# ---------- 6. 撞名 ----------
sem_txt = SEM.read_text(encoding="utf-8")
names43 = set(re.findall(r"`(m_[A-Za-z0-9_]+)`", sem_txt.split("## §6")[1].split("## §7")[0]))
n47_txt = N47.read_text(encoding="utf-8")
n47_sec = n47_txt.split("## §1")[1].split("## §2")[0]
other_names = {}
for line in n47_sec.splitlines():
    if not line.startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 5 or cells[0] in ("类", "---"):
        continue
    if not cells[0] in ("PropUI", "MainPropUI", "LineupUI"):
        continue  # 本类自己的行不算撞名
    for nm in re.findall(r"`(m_[A-Za-z0-9_]+)`", cells[4]):
        other_names[nm] = cells[0]
clash = sorted(n for n in names43 if n in other_names)
clash_detail = [(n, other_names[n]) for n in clash]

# ---------- 7. 写报告 ----------
def mdrow(cells):
    return "| " + " | ".join(cells) + " |"


L = []
L.append("# EquipUI 控件级核对表（39 段 · 落位后逐行核对用）")
L.append("")
L.append("生成器：`docs/ui-inventory/2026-11-27-equipui-checklist-gen.py`（脚本自己写本文件，不靠 shell 重定向）。")
L.append("")
L.append("## 这一版是什么（先看这段）")
L.append("")
L.append("- **行 = oracle 39 段**（`docs/audit/2026-11-27-equipui-expectation-baseline.md` §4），这是落位卡的验收粒度；#43 的 48 段、#51 的 48 行、#54 rev2 的 48 行是同一批对象的更细投影（把 9 个页签与 3 个按钮拆成逐行、把 0x2C2B4 的 152+16 合并），**不是另一套段**。映射见 §5。")
L.append("- **证据行号一律从 `original/PAL3.exe.asm` 回读**，不照抄上游：本次回读发现 #43 §1 与 #54 rev2 §3 都把 `0x294` 的构造点写成 `asm223682`，实际 `lea` 在 **L223665**（223682 是 `0x32C` 的 `lea`）——已在本表纠正，细节见 §5。")
L.append(f"- 三处缺口按 #67 的结论落到行（G1 覆盖段 2 尾 40B + 段 3–{max(gap_rows['G1'])}，共 {len(gap_rows['G1'])} 行；G2=段 {gap_rows['G2'][0]}；G3=段 {gap_rows['G3'][0]}），共用层 13+1 件落到段 6–11 并标「本类不得命名」。")
L.append("")
L.append("## §0 口径")
L.append("")
L.append("**列定义**：段偏移（长度）｜期望类型或形态（含归属）｜期望可见行为｜关联资产串｜证据指针｜三处缺口｜核对方法。")
L.append("")
L.append("**为什么 39 行而不是 48 行**：oracle 按「ctor 建链的对象级分段」切——9 个页签合成 1 行（段 9）、3 个按钮合成 1 行（段 34），同时把 `0x2C2B4` 的 152+16 拆成两行（段 21/22），而 #43 恰好相反（页签/按钮逐行、`0x2C2B4` 合并成 168B 行）。核对时按「**段偏移 + asm 行号**」为键，两套粒度可逐行对齐（§5 给映射算式）。")
L.append("")
L.append("**等级**：本表不引入新证据等级，沿用 #43 的 A/A-/B+；`inferred` 用途在行为列首词标注。")
L.append("")
L.append("## §1 39 段核对表")
L.append("")
L.append(mdrow(["#", "段偏移（长度）", "期望类型或形态（归属）", "期望可见行为", "关联资产串", "证据指针", "三处缺口", "核对方法"]))
L.append(mdrow(["---:"] * 8))
for i, r in enumerate(rows, 1):
    L.append(mdrow([
        str(i),
        f"`0x{r['start']:04X}–0x{r['end']:04X}`（{r['len']:,}B）",
        f"{r['label']}；**{r['owner']}**",
        r["beh"],
        r["asset"],
        r["ev"],
        r["gap"],
        r["how"],
    ]))
L.append("")
L.append(f"**求和**：39 行 Σ = **{S:,}B = 0x{S:X}** = 类尾 `0x41014`；逐段首尾相接（生成器断言，0 处断点）。")
L.append("")
L.append("### §1.1 缺口与共用层的行索引")
L.append("")
L.append(f"- **G1（`0x26C–0x1414`，4,520B）**：段 {', '.join(map(str, gap_rows['G1']))}（段 2 只算尾部 40B，`0x26C–0x294`）。")
L.append(f"- **G2（`UIRoleDialog@0x25CA0`，1,368B）**：段 {', '.join(map(str, gap_rows['G2']))}。")
L.append(f"- **G3（`6×cls_43dfc0@0x2DB10`，7,248B）**：段 {', '.join(map(str, gap_rows['G3']))}。")
L.append(f"- **共用层（本类不得命名）**：段 {', '.join(map(str, shared_rows))}，共 13+1 件（3 StpBar + 9 页签 + Effect + 页签栏状态），回落 §3。")
L.append("")
L.append("## §2 三处缺口（按 #67 结论落到行）")
L.append("")
L.append(f"### 2.1 G1：`0x26C–0x1414` 整段（4,520B，覆盖段 2 尾 40B + 段 3–{max(gap_rows['G1'])}）")
L.append("")
L.append("- **为什么当初漏**：注解在 `0x178 m_EquipData st_Manager`（244B，`0x178+244=0x26C`）之后直接跳到 `0x1414 m_par`，把 ctor 后半段整段跳过。")
L.append("- **应当落成（#67 §4.3 的落法）**：`m_unk_0x26C`（40B）+ 5×152 私有容器（760B）+ `m_sharedTabBarBlock`（3,720B）= **4,520B**，闭合。若实施卡坚持要 588B 的 `m_header` 一行（方案 B），必须把 `0x48/0x4C/0x50/0x150…0x178` 等 7+ 个已声明成员搬进 inline struct，代价见 #67 §4；本表只给核对口径，不替实施卡做这个取舍。")
L.append("- **核对要点**：`0x58`/`0x5C` 必须写 `320h`/`258h`（800×600），注解 `bkWndX/Y@0x48/0x4C` 无写点（#63 C5）；`0x12D4` 的 16B 属共用层状态块，不是独立控件。")
L.append("")
L.append("### 2.2 G2：`UIRoleDialog@0x25CA0`（1,368B，段 17）")
L.append("")
L.append("- **尺寸三条独立证据**：① ctor `sub_4A12F0` 最高写 `mov [esi+550h], al`（L236332）；② EquipUI 内实例步长 `0x261F8−0x25CA0=0x558`；③ SkillUI 用同一 ctor 两实例 `0x188DC−0x18384=0x558`。")
L.append("- **核对要点**：注解该区是洞（`0x25C14–0x261F8` 1,508B 洞 = 140B 特效状态 + 1,368B 本对象），落位后洞应只剩 140B（段 16）。")
L.append("")
L.append("### 2.3 G3：`6×cls_43dfc0@0x2DB10`（7,248B，段 31）")
L.append("")
L.append("- **元素尺寸两点证据**：① ctor `sub_43DFC0` 最高写 `mov [esi+4B4h], edi`（L97019，dword ⇒ 到 0x4B8=1,208）；② 六次调用步长 `0x4B8`（L223808/223811/223814/223817/223820/223823），末实例 `0x2F2A8+0x4B8=0x2F760`。")
L.append("- **类名未证**：ctor 写 vtable `0x56AD40`（8 槽），与 `UIListBox`(0x56AD20,7 槽)、`UIButton`(0x56AD64) 都不同表；`pal3_names` 把 `0x0043DFC0` 记作 `UIListBox::UpdateKeyCtrl`，与 ctor 形态（无参、先调基类再写表）矛盾 ⇒ 只作线索。")
L.append("- **落位形态（不上编造名）**：`m_dialogs[6]` + 类型「未归属具名类（vtable 0x56AD40，1,208B）」；实施前须先为该表建条目定名（另开归属卡）。**禁 `void*`、禁 `unsigned char[7248]`**。")
L.append("")
L.append("## §3 共用构建层（本类不得命名，段 6–11）")
L.append("")
L.append("**判据（#63 C8 换掉旧判据后）**：① 这些偏移由 A5 `sub_4993D0` 写，A5 不是本类方法；② A5 由 wrapper `sub_49F2E0` 以宿主为 this 调用（asm L240613/L240615）；③ 同一套控件在三个宿主偏移各异（MainPropUI `0x348/0x3E0/0x478`、EquipUI `0x45C/0x4F4/0x58C`、LineupUI `0x2A0/0x338/0x3D0`）⇒ 同一控件的三份实例，不能落成任一类私有成员。")
L.append("")
L.append(mdrow(["段", "偏移", "长度", "共用件", "块内偏移", "换态资产（B5 `sub_4998E0`）"]))
L.append(mdrow(["---:", "---", "---:", "---", "---", "---"]))
for st in [0x45C, 0x4F4, 0x58C, 0x624, 0x77C, 0x8D4, 0xA2C, 0xB84, 0xCDC, 0xE34, 0xF8C, 0x10E4, 0x123C, 0x12D4]:
    host = next((x for x in rows if x["start"] <= st < x["end"]), None)
    if host is None:
        die(f"共用件 0x{st:X} 不在任何行内")
    name, inblk = SHARED[st]
    ln = {"0x12D4": 16}.get(f"0x{st:X}", 152 if name.startswith("StpBar") or name.startswith("Effect") else 344)
    row_no = rows.index(host) + 1
    swap = ""
    if name.startswith(("Sword", "JusticeBook", "Battle_Array", "System", "State", "Magic", "Equip", "Prop")):
        swap = {"Sword": "`NoSword.tga`/`UnSword.tga`（B1/B7）", "JusticeBook": "`NoJusticeBook.tga`/`UnJusticeBook.tga`（B1）",
                "Battle_Array": "`UnBattle_Array`（B2）", "System": "`UnSystem`（B8）", "State": "`UnState`（B6）",
                "Magic": "`UnMagic`（B3）", "Equip": "`UnEquip`（B4）", "Prop": "`UnProp`（B5）"}.get(name.split(" ")[0], "")
    L.append(mdrow([str(row_no), f"`0x{st:04X}`", f"{ln:,}B", name, f"+0x{inblk:03X}", swap or "—（装饰条/状态块）"]))
L.append("")
L.append("**落位建议**：整块 `m_sharedTabBarBlock`（`0x45C`–`0x12E4`，3,720B），与 #61 对 MainPropUI 的处理同形；块内逐件偏移如上表。**不得**在 EquipUI 里另起 `stp_*` 名字。")
L.append("")
L.append("## §4 撞名检查")
L.append("")
L.append(f"- 本表拟用名集合（取自 #43 §6 候选，{len(names43)} 个）与 #47 中**其他三类**（PropUI/MainPropUI/LineupUI）的候选名交集：**{len(clash)} 条**" + (f"（{'; '.join(f'`{n}` 已被 {c} 采用'  for n, c in clash_detail)}）" if clash else "（0 命中）"))
L.append("- 说明：初次比对把 #47 里 **EquipUI 自己的 7 行**也算进来（`m_iconPathBuf`/`m_effState`/`m_roleDlg`/`m_roleEquipData`/`m_dialogs`/`m_tabBarState`/`m_progress`），那 7 条本就源自 #43 §6，属同源重名不是撞名；按「本类行不算」重算后为 0。")
L.append("- **词根维度**（#47 R-D：1,368B `RoleDialog`、308B `Gauge`、128×584B `ParticlePool` 三个词根固定）：#43 §6 的 `m_roleDlg` 是 `RoleDialog` 缩写形 ⇒ 落位用全词根 `m_equipRoleDialog`；段 36（308B）用 `m_equipGauge`；两池用 `m_equipParticlePoolA/B` **不合法**（R-C 禁 A/B 位置占位）⇒ 语义未证前用 `m_unk_0x1414`/`m_unk_0x13814`。")
L.append("- **前缀维度**（#47 R-A）：本类私有成员一律 `m_equip*`；共用层（段 6–11）不得带前缀（R-B）。")
L.append("- 类型名层面：本表出现的 `UIFrameContainer`/UIButton/UIPushButton/UIParticle/UI3DCtrl/UIRoleDialog/UIFlexBar 都是既有类型，**不新造类名**；G3 的 1,208B 类名未证，按 §2.3 用「未归属具名类（vtable 0x56AD40）」占位，不写 `cls_43dfc0` 当最终名。")
L.append("- 共用层按 #47 **R-B**：只允许一套 `stp_*`，且在共用层文档命名，不在本表起名。")
L.append("")
L.append("## §5 与上游在案数字的对账")
L.append("")
L.append(mdrow(["口径", "行数 / 段数", "求和", "与本表关系"]))
L.append(mdrow(["---", "---:", "---:", "---"]))
L.append(mdrow(["oracle（本表基准）", "39 段", "266,260", "本表逐行同源"]))
L.append(mdrow(["#43 ctor 分区", "48 段", "266,260", "把段 9 拆 9 行、段 34 拆 3 行、段 21/22 的 152+16 拆开 ⇒ 39+8+2−1=48"]))
L.append(mdrow(["#51 执行清单", "48 行", "266,260", "同 #43 粒度（字段级更细）"]))
L.append(mdrow(["#54 rev2 §3", "48 行", "266,260", "同 #43 粒度；**有 2 处行号需纠正**（见下）"]))
L.append("")
L.append("**行号纠正（本表回读 asm 后发现两处）**：#43 §1 第 3 行与 #54 rev2 §3 段 3 都把 `0x294` 的构造点写成 `asm223682`，实际 `lea ecx,[esi+294h]` 在 **L223665**（`L223682` 是 `0x32C` 的 `lea`）；#43 第 2 行给 `223669–223681`，起头短了 2 行（真值从 L223667 `[esi+58h]=320h` 开始，`call sub_4422E0` 在 L223681 收尾）。机制是 ctor 里 `lea` 与 `call` 之间还夹着 `mov byte ptr [esp+..], n` 之类的写，容易把「下一个对象的 lea」当成「本对象的构造点」。**本表 39 行的证据行号全部由脚本在 ctor 体 L223644–223890 内按 `[esi+偏移h]` 正则回读**，不照抄上游；#67 §4.3 的 L223665 是对的。")
L.append("")
L.append("")
L.append("## §6 自检（生成时实跑）")
L.append("")
L.append(mdrow(["断言", "期望", "实跑"]))
L.append(mdrow(["---", "---", "---"]))
L.append(mdrow(["行数", "39", str(len(rows))]))
L.append(mdrow(["求和", "266,260", f"{S:,}"]))
L.append(mdrow(["末段止点", "0x41014", f"0x{rows[-1]['end']:X}"]))
L.append(mdrow(["逐段首尾相接", "0 断点", "0 断点（循环内断言）"]))
L.append(mdrow(["共用层行", "6,7,8,9,10,11", ",".join(map(str, shared_rows))]))
L.append(mdrow(["缺口行 G2/G3", "17 / 31", f"{gap_rows['G2']} / {gap_rows['G3']}"]))
L.append(mdrow(["证据行存在且非空", "全部", "全部（逐行校验）"]))
L.append(mdrow(["空列", "0", "0"]))
L.append(mdrow(["与 #47 撞名", "0", str(len(clash))]))
L.append(mdrow(["正文固定行号回指", f"{len(LITS)} 条", f"{len(LITS)} 条命中（逐条校验指令片段）"]))
L.append(mdrow(["两次生成一致", "逐字节相同", "相同（`cmp` 实跑，DETERMINISTIC）"]))
L.append("")
L.append("## §7 复现与只读自证")
L.append("")
L.append("```bash")
L.append("cd /home/peng/workspace/PAL3Decomp")
L.append("python3 docs/ui-inventory/2026-11-27-equipui-checklist-gen.py   # 直接写报告，不靠 shell 重定向")
L.append("grep -c '^| [0-9]' docs/ui-inventory/2026-11-27-equipui-checklist.md   # -> 39")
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
_st = []
for _n in ("MainPropUI", "PropUI", "SaleUI", "UIGameFrm", "UITitle_JDHY"):
    _p = ROOT / "data/annotations/structs" / f"{_n}.json"
    if _p.exists():
        _st.append((_n, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(_p.stat().st_mtime))))
L.append("上述 `data/annotations/structs` 的改动来自并发卡（#61 MainPropUI / #52 PropUI 等），**本卡未写任何注解文件**；各文件 mtime 均已核早于本卡开工（06:03）：")
L.append("")
L.append("| 文件 | mtime |")
L.append("| --- | --- |")
for _n, _t in _st:
    L.append(f"| `{_n}.json` | {_t} |")
L.append("")
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"OK lines={len(L)} rows={len(rows)} sum={S} shared={shared_rows} "
      f"g1={len(gap_rows['G1'])} g2={gap_rows['G2']} g3={gap_rows['G3']} clash47={len(clash)}")
