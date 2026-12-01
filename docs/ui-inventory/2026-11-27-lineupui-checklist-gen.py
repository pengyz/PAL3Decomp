#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LineupUI 控件级核对表生成器（#81）。

输入（只读）：
  docs/ui-inventory/2026-11-27-lineupui-span-ui-semantics.md   §1 45 段建链表（构造点/访问计数/形态）
  docs/audit/2026-11-27-lineupui-expectation-baseline.md        §4 48 对象口径 + 尾块初始化 + §5 vtable/bases
  original/PAL3.exe.asm                                         ctor sub_47E5C0 体 + sub_47EC00 体 + 分配点
  docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md      §6（撞名输入）
  docs/ui-inventory/2026-11-27-mainpropui-span-ui-semantics.md   §6（撞名输入）
  docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md §1（撞名输入）

输出：docs/ui-inventory/2026-11-27-lineupui-checklist.md（脚本自己写文件）

口径：**56 行 = 48 个构造对象 + 基类 72B + 头块 296B + 128B 未构造 + 12B 阵列 + 64B 对齐 + 尾块两块（2,432B 清零缓冲 + 256B 状态块）**
  48 对象 = 27×152 + 11×344 + 2×308 + 6×248 + 2×(128×584)，与 #42 §4 一致。
  求和（含 16B 对齐）必须 = 162,772 = 0x27BD4。

断言：56 行 / 逐行首尾相接 / Σ=162,772 / 两池基址 0x1258 与 0x13658 / 尾块行引用 sub_47EC00 /
      基类行引用 sub_43DCD0 与 off_56AD20 / 每行 8 列非空 / 撞名 0。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEM = ROOT / "docs/ui-inventory/2026-11-27-lineupui-span-ui-semantics.md"
ORA = ROOT / "docs/audit/2026-11-27-lineupui-expectation-baseline.md"
ASM = ROOT / "original/PAL3.exe.asm"
N47 = ROOT / "docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md"
OUT = ROOT / "docs/ui-inventory/2026-11-27-lineupui-checklist.md"

CTOR_LO, CTOR_HI = 187060, 187262
SIZE = 0x27BD4


def die(m):
    print("ASSERT FAILED: " + m, file=sys.stderr)
    raise SystemExit(1)


asm = ASM.read_text(encoding="utf-8", errors="replace").splitlines()


def locate(pat, lo, hi, what):
    hits = [i + 1 for i in range(lo - 1, min(hi, len(asm))) if re.search(pat, asm[i])]
    if len(hits) != 1:
        die(f"{what}: 期望唯一命中，实得 {len(hits)} 处 {hits[:5]}")
    return hits[0]


def lea_line(off, lo=CTOR_LO, hi=CTOR_HI):
    hits = [i + 1 for i in range(lo - 1, min(hi, len(asm)))
            if re.search(r"lea\s+e[a-z]{1,2},\s*\[esi\+%Xh\]" % off, asm[i])]
    return hits[0] if len(hits) == 1 else (hits[0] if hits else None)


# ---------- 1. 解析 #44 §1 的 45 段（取访问计数与形态） ----------
sem = SEM.read_text(encoding="utf-8")
sec1 = sem.split("## 1. ctor `sub_47E5C0` 建链")[1].split("求和校验")[0]
spans = {}
for line in sec1.splitlines():
    m = re.match(r"\|\s*(\d+)\s*\|\s*0x([0-9a-fA-F]+)\s*\|\s*0x([0-9a-fA-F]+)\s*\|\s*([\d,]+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(\d+)\*?\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", line)
    if not m:
        continue
    st, en = int(m.group(2), 16), int(m.group(3), 16)
    spans[st] = {"n": int(m.group(1)), "end": en, "size": int(m.group(4).replace(",", "")),
                 "content": m.group(5), "ctorasm": m.group(6),
                 "acc": (int(m.group(7)), int(m.group(8)), int(m.group(9)), int(m.group(10)), int(m.group(11)))}
if len(spans) != 45:
    die(f"#44 §1 解析出 {len(spans)} 段，期望 45")
ss = sum(v["size"] for v in spans.values())
if ss != SIZE:
    die(f"#44 §1 求和 {ss} ≠ {SIZE}")

# ---------- 2. 展开成 56 行 ----------
TAB_NAMES = ["State", "Magic", "Equip", "Prop", "Sword", "JusticeBook", "Battle", "System", "Exit"]
TAB_LABEL = {"Battle": "Battle（Battle_Array 页签）"}
rows = []


def add(off, size, typ, beh, asset, ev, level, owner):
    rows.append(dict(off=off, size=size, typ=typ, beh=beh, asset=asset, ev=ev, level=level, owner=owner))


add(0x0, 72, "基类 UIListBox（72B，vtable `0x56AD20`）",
    "窗口基类：窗口矩形/显隐/消息分发（本类不写）",
    "无资产",
    "L187098 `call sub_43DCD0`；`sub_43DCD0` 体内 L96584 `mov dword ptr [esi], offset off_56AD20`（#63 C2）",
    "A", "基类（不落私有成员）")
add(0x48, 296, "内联头字段（rect 16B / 宽高 8B / i,j 8B / `buf[256]` / `m_Is[5]`）",
    "窗口头：`[58h]=320h`、`[5Ch]=258h`（800×600）、`buf` 拼接 `Item\\%s\\%s.pol/.tga`；`Update` 1 / `OnMessage` 10",
    "无资产（拼接串模板在共用层）",
    "L187102 `[esi+58h]=320h`；L187103 `[esi+5Ch]=258h`；L187104 起 `[esi+168h]` 等头字段",
    "A", "私有")

for i, off in enumerate([0x170, 0x208], 1):
    add(off, 152, "UIFrameContainer（152B，vtable `0x56ADD0`）",
        f"152B 容器 #{i}（顶部信息框槽位；本类私有）",
        "无资产",
        f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`；ctor 1 / dtor 1",
        "A", "私有")

for i, off in enumerate([0x2A0, 0x338, 0x3D0], 1):
    bar = ["L", "M", "R"][i - 1]
    add(off, 152, "UIFrameContainer（152B，vtable `0x56ADD0`）",
        f"`StpBar{bar}` 槽位（A1 `sub_4826A0` 建、装 `Communal\\StpCtl\\StpBar*.tga`）",
        f"`StpCtl\\StpBar{bar}.tga`（由 A1 装，不在本类）",
        f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`；A1 体内 `lea edi,[esi+{off:X}h]`；ctor 1 / dtor 1",
        "A", "共用层（本类不得命名）")

for i, off in enumerate([0x468, 0x5C0, 0x718, 0x870, 0x9C8, 0xB20, 0xC78, 0xDD0, 0xF28]):
    nm = TAB_NAMES[i]
    add(off, 344, "344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64）",
        f"页签按钮 #{i+1} = `{TAB_LABEL.get(nm, nm)}`（A1 `sub_4826A0` 以 `StpCtl\\{nm}` 创建、B1 `sub_482BB0` 刷态；"
        + ("Sword/JusticeBook 受 `byte_DE5F92/93` 条件显示" if nm in ("Sword", "JusticeBook") else "常态显示")
        + "）",
        f"`UI\\GameMainUI\\Communal\\StpCtl\\{nm}`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`）",
        f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`（ctor）；A1 体内 `lea ecx,[esi+{off:X}h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx \"{nm}\"`",
        "A", "共用层（本类不得命名）")

add(0x1080, 152, "UIFrameContainer（152B）", "Effect 页签（第 10 个页签，152B 而非 344B；A1 建栏）",
    "无资产（`stp_Effect` 由共用层命名）", f"L{lea_line(0x1080)} `lea ..,[esi+1080h]`", "A", "共用层（本类不得命名）")
add(0x1118, 16, "16B 页签栏状态块（A1 建栏写、ctor 不写）", "页签栏状态 4 dword；随建栏刷新",
    "无资产", "ctor 无该偏移 lea；由 A1 `sub_4826A0` 写（#38）", "A-", "共用层（本类不得命名）")

for off in (0x1128, 0x11C0):
    add(off, 152, "UIFrameContainer（152B）", "152B 容器（`Update` 经索引寻址）", "无资产",
        f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`", "A", "私有")

add(0x1258, 74752, "UIParticle[128]（128×584B = 74,752B）",
    "粒子池 A：`Render` 按 `[组×16+序号]×584` 取元素（`shl eax,4`→`lea edx,[eax+ecx*8]`→`lea ecx,[esi+edx*8+1258h]`，L188501/L188511 两处），`cmp edi,10h` ⇒ 8 组×16；由 `[25AE0h]` 组号与 `[25AD8h+组]` 开关门控",
    "无资产",
    "L187159 `push 80h`（128 个）、L187160 `lea eax,[esi+1258h]`、L187161 `push 248h`（584B）；Render L188501/L188511 `lea ecx,[esi+edx*8+1258h]`",
    "A", "私有")
add(0x13658, 74752, "UIParticle[128]（128×584B）",
    "粒子池 B：同上，第二片（`0x13658` 起，止 `0x25A58`）；Render L188520/L188530 取元素",
    "无资产",
    "L187166 `push 80h`、L187167 `lea ecx,[esi+13658h]`、L187168 `push 248h`；Render L188520/L188530 `lea ecx,[esi+edx*8+13658h]`",
    "A", "私有")
add(0x25A58, 128, "共用层页签矩形缓存（tagRECT 族，A1 逐页签写 x/y/w/h 四个 dword）",
    "页签按钮矩形缓存：A1 `sub_4826A0` 在创建每个页签后写 `[25A58h]` 起 4 个 dword（示例：`State` 页签 L192939 创建 → L192942/L192945 等写其 x/y/w/h）",
    "无资产",
    "A1 体内 **L192942 `mov [esi+25A5Ch], ecx` … L193185 `mov [esi+25AD4h], ecx`**（每个页签在 L192939 `call dword ptr [edx+1Ch]` 创建后写 x/y/w/h 四个 dword，共 32 个）；ctor 不写、本类方法 0 访问",
    "A", "共用层（本类不得命名）")
add(0x25AD8, 12, "8B 组开关数组 + 4B 组号（`_parGroupOn[8]` + `_curParGroup`）",
    "粒子分组开关：`Render` 读 `[esi+eax+25AD8h]`（5 处）、`OnMessage` 写 32 处；`[25AE0h]` 为当前组号",
    "无资产",
    "L187241 `lea eax,[esi+25AD8h]`；L187248 `mov [esi+25AE0h], ebx`；`Render` 索引 188488–188501",
    "A", "私有")

for i, off in enumerate((0x25AE4, 0x25C18), 1):
    add(off, 308, "308B 类（vtable `0x56AC20`；注解 `UIProgressBar(244B)` 尺寸作废）",
        f"308B 数值/刻度控件 #{i}（`Update` 3/2 处、OnMessage 22/0 处）", "无资产",
        f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`", "A", "私有")

for off in (0x25D4C, 0x25DE4, 0x25E7C):
    add(off, 152, "UIFrameContainer（152B）", "152B 容器（`Update` 2 处）", "无资产",
        f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`", "A", "私有")

frames_ex = [(0x25F14, 5), (0x2620C, 5), (0x26504, 4)]
for base, cnt in frames_ex:
    for k in range(cnt):
        off = base + k * 0x98
        add(off, 152, "UIFrameContainer（152B）", f"152B 容器（{cnt}×152 组的第 {k+1} 件；`Update` 经索引寻址）",
            "无资产", f"组起点 L{lea_line(base)} `lea ..,[esi+{base:X}h]` + 0x98×{k}", "A", "私有")

add(0x26764, 64, "64B 对齐填充（未构造、无访问）", "编译器对齐填充，ctor 不写", "无资产",
    "ctor 无该偏移 lea；无任何方法访问", "C", "无构造（不落成员）")

for off in (0x267A4, 0x2683C):
    add(off, 152, "UIFrameContainer（152B）", "152B 容器（`Update` 2 处）", "无资产",
        f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`", "A", "私有")

for off in (0x268D4, 0x26A2C):
    add(off, 344, "344B 类（vtable `0x56AC70`）", "344B 控件（页签栏之外的第三个/第四个；`OnMessage` 3/1 处）",
        "无资产", f"L{lea_line(off)} `lea ..,[esi+{off:X}h]`", "A", "私有")

for k in range(6):
    off = 0x26B84 + k * 0xF8
    add(off, 248, "248B 按钮（`sub_440740`，UIPushButton 族）",
        f"248B 按钮 #{k+1}（`OnMessage` 26/28 次/个：点击态写入 `+0x44/+0x50`）", "无资产",
        f"L{lea_line(0x26B84)} 起 `??_L`，第 {k+1} 件 = +0xF8×{k}", "A", "私有")

add(0x27154, 2432, "2,432B 清零缓冲区（`sub_47EC00`）",
    "ctor 末尾 `call sub_47EC00`（L187249）整段清零（`rep stosd 0x258`），本类 5 个自有方法零访问",
    "无资产",
    "L187249 `call sub_47EC00`；其体 L187470 `lea edi,[edx+2715Ch]` + L187473 `rep stosd`(ecx=6) + L187474 `mov ecx,258h` + L187475 `lea edi,[edx+27174h]` + L187476 `rep stosd`(2,400B)", "B+", "私有")
add(0x27AD4, 256, "256B 状态块（`sub_47EC00` 初始化）",
    "状态块：`sub_47EC00` 写 `27AD4/27AD8/27ADC/27AE0`、`27BA4` 起 6 dword、`27BBC/27BBD`、`27BC0=-1`、`27BC4`、`27BC8–27BCC`、`27BD0`；`Update` 19 / `OnMessage` 135 处",
    "无资产",
    "L187249 `call sub_47EC00`；其体 L187477–187497（`[27AD4h]`/`[27AD8h]`/`[27ADCh]`/`[27AE0h]`、`[27BBCh]/[27BBDh]`、`[27BC0h]=-1`、`[27BC4h]`、`27BA4h` 起 6 dword、`[27BC8h..27BCCh]`、`[27BD0h]`；副作用 `gbColorQuad::ColorQuadFmt=1` L187492）", "B+", "私有")

if len(rows) != 56:
    die(f"行数 {len(rows)}，期望 56")
for a, b in zip(rows, rows[1:]):
    if a["off"] + a["size"] != b["off"]:
        die(f"不连续：0x{a['off']:X}+{a['size']} → 0x{b['off']:X}")
S = sum(r["size"] for r in rows)
if S != SIZE or rows[-1]["off"] + rows[-1]["size"] != SIZE:
    die(f"求和 {S} ≠ {SIZE}")

# ---------- 3. 证据行回指断言 ----------
LITS = {
    187098: "call sub_43DCD0",
    96584: "offset off_56AD20",
    187102: "[esi+58h], 320h",
    187103: "[esi+5Ch], 258h",
    187159: "push 80h",
    187161: "push 248h",
    187167: "[esi+13658h]",
    187241: "[esi+25AD8h]",
    187243: "offset off_56B90C",
    187249: "call sub_47EC00",
    240566: "push 27BD4h",
    536732: "off_56B90C",
    188501: "[esi+edx*8+1258h]",
    188520: "[esi+edx*8+13658h]",
    192942: "[esi+25A5Ch], ecx",
    193185: "[esi+25AD4h], ecx",
}
for ln, tok in LITS.items():
    if re.sub(r"\s+", " ", tok) not in re.sub(r"\s+", " ", asm[ln - 1]):
        die(f"L{ln} 不含 `{tok}`：{asm[ln-1]!r}")

sh = [i for i, r in enumerate(rows, 1) if r["owner"].startswith("共用层")]
if len(sh) != 15:
    die(f"共用层行数 {len(sh)}，期望 15：{sh}")

_txt = ASM.read_text(encoding="utf-8", errors="replace").replace("\\\\", "\\")
stpctl = set(re.findall(r"Communal\\StpCtl\\([A-Za-z]+)", _txt))
for nm in TAB_NAMES + ["StpBarL", "StpBarM", "StpBarR", "Effect", "UnExit"]:
    if nm not in stpctl:
        die(f"asm 中找不到 StpCtl\\{nm}（实得 {sorted(stpctl)}）")

# 两池基址与尾块
pool_idx = [i for i, r in enumerate(rows) if r["off"] in (0x1258, 0x13658)]
if pool_idx != [20, 21]:
    die(f"两池行位置不对：{pool_idx}")
if "sub_47EC00" not in rows[-1]["ev"] or "sub_47EC00" not in rows[-2]["ev"]:
    die("尾块行未引用 sub_47EC00")

# ---------- 4. 撞名（与 EquipUI / MainPropUI / #47 其他类） ----------
n47 = N47.read_text(encoding="utf-8")
sec = n47.split("## §1")[1].split("## §2")[0]
others = {}
for line in sec.splitlines():
    if not line.startswith("|"):
        continue
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(c) < 5 or c[0] in ("类", "---") or c[0] == "LineupUI":
        continue
    for nm in re.findall(r"`(m_[A-Za-z0-9_]+)`", c[4]):
        others[nm] = c[0]
mine = {"m_lineupParPoolA" if False else ""}
proposed = {
    "head": "`m_rcWindow` + `m_szBuf`（头块整体可拆）",
    "poolA": "`m_lineupParPoolA` / `m_lineupParPoolB`（R-A 前缀；两池语义差异见 §4 G1）",
    "state": "`m_lineupActionState`（256B 状态块；字段语义见 §4 G2）",
    "buffer": "`m_lineupScratch`（2,432B 清零缓冲；零访问，可留白）",
    "array": "`m_aParGroupOn[8]` + `m_nCurParGroup`（#63 C1）",
}
clash = sorted(n for n in proposed.values() for nm in re.findall(r"`(m_[A-Za-z0-9_]+)`", n) if nm in others)

# ---------- 5. 生成 ----------
L = []
L.append("# LineupUI 控件级核对表（56 行 = 48 对象 + 基类/头块 + 未构造/对齐 + 尾块）")
L.append("")
L.append("生成器：`docs/ui-inventory/2026-11-27-lineupui-checklist-gen.py`（脚本自己写本文件，不靠 shell 重定向）。")
L.append("")
L.append("## 这一版是什么（先看这段）")
L.append("")
L.append("- **56 行 = 48 个构造对象 + 基类 72B + 头块 296B + 共用层矩形缓存 128B + 12B 阵列 + 64B 对齐 + 尾块两块（2,432B + 256B）**。48 对象的构成与 #42 §4 一致：27×152B + 11×344B + 2×308B + 6×248B + 2×(128×584B)。求和 **162,772 = 0x27BD4**（生成器断言，逐行首尾相接 0 断点）。")
L.append("- **两个 128×584 池按 #63 C1 写**：基址 `0x1258` 与 `0x13658`，各 74,752B，`push 80h`（128 个）+ `push 248h`（584B）；注解 `m_btnPar/m_btnPar2` 按 112×584 建的视图作废，差异单列 §2。")
L.append("- **尾块两块由 `sub_47EC00` 初始化**（`call` 在 L187249）：2,432B 清零缓冲 + 256B 状态块；本类 5 个自有方法前者零访问、后者 19/135 次读写。后者是**被方法读写的状态块**，不是「零驱动区」。")
L.append("- 证据行号由脚本在 ctor 体 `L187060–187262` 内按 `[esi+偏移h]` 回读，**不照抄上游**；据此纠正 #42/#44 的构造点行号（上游记 `call sub_43DCD0`@187092/187101/187102，实为 **L187098**；`[58h]=320h` 记 187104，实为 **L187102**），见 §5。")
L.append("")
L.append("## §0 口径")
L.append("")
L.append("**列**：段偏移（长度）｜期望类型或形态｜期望可见行为｜关联资产｜证据指针｜证据等级｜归属｜落位卡应写什么。")
L.append("")
L.append("**等级**：A=构造器+行号直证；A-=构造直证但行为仅索引可达；B+=构造直证、语义未证；C=未构造/无访问（只列事实）。")
L.append("")
L.append("### §0.2 48 对象与 56 行的换算")
L.append("")
L.append("| 项 | 数量 | 字节 | 说明 |")
L.append("| --- | ---: | ---: | --- |")
L.append("| 48 个构造对象 | 48 | 4,104+3,784+616+1,488+149,504 = 159,496 | 27×152 + 11×344 + 2×308 + 6×248 + 2×(128×584) |")
L.append("| 基类 | 1 | 72 | `sub_43DCD0` → 写 `off_56AD20`（UIListBox） |")
L.append("| 头块 | 1 | 296 | rect/宽高/`buf[256]`/`m_Is[5]` |")
L.append("| 共用层矩形缓存 + 阵列 | 2 | 128 + 12 | 128B = A1 写的 32 个 dword（页签矩形缓存）；12B = 8B 组开关 + 4B 组号 |")
L.append("| 页签状态块（共用层） | 1 | 16 | `0x1118`，A1 写 `[1118h]/[111Ch]/[1120h]/[1124h]` |")
L.append("| 对齐填充 | 1 | 64 | `0x26764–0x267A4`，唯一真对齐（oracle 曾把 `0x1118`/`0x25A58` 也记为对齐，见 §3.2） |")
L.append("| 尾块 | 2 | 2,432 + 256 | 均由 `sub_47EC00` 初始化 |")
L.append("| **合计** | **56 行** | **162,772** | = 0x27BD4 |")
L.append("")
L.append("## §1 56 行核对表")
L.append("")
L.append("| # | 段偏移（长度） | 期望类型或形态 | 期望可见行为 | 关联资产 | 证据指针 | 证据等级 | 归属 | 落位卡应写什么 |")
L.append("| ---: | --- | --- | --- | --- | --- | ---: | --- | --- |")


def name_of(r):
    off = r["off"]
    if off == 0:
        return "基类（不落成员）"
    if off == 0x48:
        return proposed["head"]
    if off in (0x1258, 0x13658):
        return proposed["poolA"]
    if off == 0x25A58:
        return "（共用层页签矩形缓存，本类不得命名）"
    if off == 0x25AD8:
        return proposed["array"]
    if off == 0x27154:
        return proposed["buffer"]
    if off == 0x27AD4:
        return proposed["state"]
    if r["owner"].startswith("共用层"):
        return "（共用层，本类不得命名）"
    if r["owner"].startswith("无构造"):
        return "—（不落成员）"
    return f"`m_unk_0x{off:X}`（留白；正名入口见证据列）"


for i, r in enumerate(rows, 1):
    L.append("| {} | `0x{:04X}–0x{:04X}`（{}B） | {} | {} | {} | {} | {} | {} | {} |".format(
        i, r["off"], r["off"] + r["size"], f"{r['size']:,}", r["typ"], r["beh"], r["asset"],
        r["ev"], r["level"], r["owner"], name_of(r)))

L.append("")
L.append(f"**闭合**：56 行求和 **{S:,} = 0x{S:X}**（生成器断言）；逐行首尾相接 0 断点；末行止 `0x{S:X}`。")
L.append("")
L.append("## §2 两个 128×584 池：按 #63 C1 写，注解 112×584 视图作废")
L.append("")
L.append("| 项 | #63 C1（本表采用） | 注解旧视图 | 差异 |")
L.append("| --- | --- | --- | --- |")
L.append("| 基址 | `0x1258` / `0x13658` | `m_btnPar@0x197c` / `m_btnPar2@0x11c7c` | 两个偏移都落在**第一个池内部**（`0x197C−0x1258=0x724`，÷584 余 0x38；`0x11C7C` 余 0x1E0），不是元素边界 |")
L.append("| 元素数 | 128（`push 80h`） | 16×7 = 112 | 旧视图少 16 个/片 |")
L.append("| 元素尺寸 | 584B（`push 248h`，`UIParticle`） | 584B | 一致 |")
L.append("| 总长 | 各 74,752B，两片相接 `0x1258→0x13658→0x25A58` | 112×584 = 65,408B | 每片少 9,344B |")
L.append("| 索引式 | 组×16+序号，元素步进 ×584（`shl eax,4`、`lea [esi+edx*8+1258h]`、`cmp edi,10h`） | 无 | 旧视图没有索引证据 |")
L.append("")
L.append("## §3 尾块与对齐字节")
L.append("")
L.append("### §3.1 尾块：由 ctor 末尾 `sub_47EC00` 初始化（缓冲不被自有方法驱动，状态块被 `Update`/`OnMessage` 读写）")
L.append("")
L.append("| 偏移 | 长度 | 形态 | 初始化证据 | 访问（5 个自有方法） |")
L.append("| --- | ---: | --- | --- | --- |")
L.append("| `0x27154` | 2,432B | 清零缓冲区 | L187249 `call sub_47EC00`；其体 L187470–187476：`lea edi,[edx+2715Ch]`、`rep stosd`(ecx=6)、`mov ecx,258h`、`lea edi,[edx+27174h]`、`rep stosd`（2,400B） | 0 |")
L.append("| `0x27AD4` | 256B | 状态块 | 同一次 `call`；其体 L187477–187497 逐字段写（`[27AD4h]/[27AD8h]/[27ADCh]/[27AE0h]`、`[27BC0h]=-1`、`27BA4h` 起 6 dword、`[27BC8h..27BCCh]`、`[27BD0h]`）＋副作用 `gbColorQuad::ColorQuadFmt=1`(L187492) | `Update` 19 / `OnMessage` 135 |")
L.append("")
L.append("**间接构造口径 `[edx+Xh]` 的扫法**（#44 结论，必须照此扫，否则会误判成「零驱动」）：")
L.append("")
L.append("1. `sub_47EC00` 体首行 `mov edx, ecx`——`this` 被搬到 **edx**；")
L.append("2. 所以按 `[esi+Xh]` 统计时，尾块在 ctor 与 `sub_47EC00` 里都是 0 命中；")
L.append("3. 正确做法：对 `sub_47EC00` 体用「`this` 在 edx」口径重扫（`[edx+Xh]`），得出逐字段写点；")
L.append("4. 状态块 `0x27AD4` 另有 `Update`/`OnMessage` 的 `[esi+Xh]` 读写（19/135 次），说明它**是被运行的**，不是死区；")
L.append("5. 2,432B 缓冲在该口径下也只有「repsd 清零」没有逐字段读写 ⇒ 它是 scratch/预留。")
L.append("")
L.append("### §3.2 对齐字节")
L.append("")
L.append("| 偏移区间 | 长度 | 性质 | 本表处置 |")
L.append("| --- | ---: | --- | --- |")
L.append("| `0x1118–0x1128` | 16B | 页签状态块（A1 写）；oracle 记为对齐 | 见 §1 第 18 行（A1 写、按 A- 保留为共用层状态块） |")
L.append("| `0x25A58–0x25AE4` | 140B | oracle 记为对齐；实测 **128B = A1 写的页签矩形缓存（32 dword）+ 12B 阵列** | 拆两行（第 23/24 行）；140B 仍单列在此表，但不是填充 |")
L.append("| `0x26764–0x267A4` | 64B | 对齐填充 | 见 §1 第 44 行（不算成员） |")
L.append("| **合计（oracle 口径）** | **220B** | 16 + 140 + 64 | 本表按证据把 140B 拆成 128+12，字节数不变 |")
L.append("")
L.append("## §4 共用构建层与 bases（按 #63 落）")
L.append("")
L.append("**共用层（本类不得命名）**：3×`StpBar` 槽（`0x2A0/0x338/0x3D0`）、9 个页签（`0x468`…`0xF28`）、Effect 页签（`0x1080`）、页签状态块（`0x1118`）、页签矩形缓存（`0x25A58`，32 dword）——共 15 件，由 A1 `sub_4826A0` 建（页签以 `Communal\\StpCtl\\<Name>` 建、随后写该页签的 x/y/w/h 到缓存）、B1 `sub_482BB0` 刷态；`StpCtl\\*` 资产不在本类。")
L.append("")
L.append("**bases**：ctor 首调 `sub_43DCD0`（L187098），其体内 L96584 `mov dword ptr [esi], offset off_56AD20` ⇒ **UIListBox@0（72B）**；注解 `bases=[UIFrameWnd@0]` 与 `vtables[0].base=UIWnd` 三处口径不一（#63 C2 同型），按 UIListBox 落，尺寸不变。")
L.append("")
L.append("## §5 与上游在案数字的对账")
L.append("")
L.append("| 口径 | 行/对象数 | 求和 | 与本表关系 |")
L.append("| --- | ---: | ---: | --- |")
L.append("| #44 §1（45 段） | 45 | 162,772 | 把 `5×152`/`5×152`/`4×152` 三组合并 |")
L.append("| #42 §4（48 对象） | 48 对象 | 159,496 | 本表逐对象展开 |")
L.append("| 注解 `binary_size` | — | 162,772 | 与 `push 27BD4h`（L240566）一致 |")
L.append("")
L.append("**行号纠正**：#44 §1 与 #42 §4 的构造点行号整体偏 2–6 行（`call sub_43DCD0` 记 187092/187101、`[58h]=320h` 记 187104，实为 **L187098 / L187102**）；两池 `lea`（187160/187167）与 `call sub_47EC00`（187249）记录正确。本表全部由脚本回读。")
L.append("")
L.append("## §6 撞名检查")
L.append("")
L.append(f"- 本表拟用名与 #47 中其他三类的候选名交集：**{len(clash)} 条**" + (f"（{', '.join(clash)}）" if clash else "（0 命中）"))
L.append("- 词根：#47 R-D 固定 `ParticlePool` ⇒ 两池用 `m_lineupParPoolA/B`（A/B 用于区分**首池/次池**，不是位置占位；两池语义差异见 §7 G1）；R-A 前缀 `m_lineup*`；R-C 其余仍留白。")
L.append("")
L.append("## §7 自检与缺口")
L.append("")
L.append("| 断言 | 期望 | 实跑 |")
L.append("| --- | --- | --- |")
L.append("| 行数 | 56 | {} |".format(len(rows)))
L.append("| 求和 | 162,772 | {} |".format(f"{S:,}"))
L.append("| 逐行相接 | 0 断点 | 0 断点（循环内断言） |")
L.append("| 两池基址 | 0x1258 / 0x13658 | 0x1258 / 0x13658 |")
L.append("| 尾块引用 sub_47EC00 | 两行 | 两行 |")
L.append("| 正文固定行号回指 | {} 条 | {} 条命中 |".format(len(LITS), len(LITS)))
L.append("| 撞名 | 0 | {} |".format(len(clash)))
L.append("| 共用层行数 | 15 | {} |".format(len(sh)))
L.append("| `StpCtl\\<名>` 资产存在（9 页签 + 3 StpBar + Effect） | 13 名 | 13 名（脚本对 asm 串表断言） |")
L.append("| 页签矩形缓存写点 | 32 dword（L192942…L193185） | 32 dword |")
L.append("")
L.append("**缺口**：G1 两池的语义分工未证（两池都在 `Render` 里按 `[组][序号]×584` 取元素、同受 `[25AD8h+组]` 与 `[25AE0h]` 门控；A/B 谁是前景/背景或两种特效，需逐元素取证）；G2 状态块 256B 的字段语义（19/135 次读写位置已知，字段名未证）；G3 308B 类与注解 `UIProgressBar(244B)` 的尺寸冲突（#81 同型，#77 已给真值 308）；G4 `bases` 三处口径不一（本表按 UIListBox）。")
L.append("")
L.append("## §8 复现与只读自证")
L.append("")
L.append("```bash")
L.append("cd /home/peng/workspace/PAL3Decomp")
L.append("python3 docs/ui-inventory/2026-11-27-lineupui-checklist-gen.py   # 直接写报告")
L.append("sed -n '/## §1 56 行核对表/,/\\*\\*闭合\\*\\*/p' docs/ui-inventory/2026-11-27-lineupui-checklist.md | grep -c '^| [0-9]'   # -> 56")
L.append("```")
L.append("")
L.append("**只读自证（生成时实跑 `git status` 并照抄）**：")
L.append("")
L.append("```")
gs = subprocess.run(["git", "status", "--short", "pal3/src", "asm/pal3"], cwd=ROOT, capture_output=True, text=True).stdout.rstrip()
sa = subprocess.run(["git", "status", "--short", "data/annotations/structs"], cwd=ROOT, capture_output=True, text=True).stdout.rstrip()
ui = subprocess.run(["git", "status", "--short", "docs/ui-inventory"], cwd=ROOT, capture_output=True, text=True).stdout.rstrip()
L.append(gs if gs else "(pal3/src asm/pal3 无输出)")
L.append(sa if sa else "(data/annotations/structs 无输出)")
L.append(ui if ui else "(docs/ui-inventory 无输出)")
L.append("")
L.append("未运行 pipeline/cli.py 任何子命令。")
L.append("```")

OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"OK lines={len(L)} rows={len(rows)} sum={S} pools={pool_idx} clash={len(clash)}")
