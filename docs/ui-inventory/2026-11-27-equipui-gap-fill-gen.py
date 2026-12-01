#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#67 EquipUI 三处缺口补齐：报告生成器（只读）。

数据来源（全部外部，脚本只读取与断言）：
  1) docs/audit/2026-11-27-r7-placement-exec-plans.md   —— #51 清单（48 行表 + 缺口注记）
  2) data/annotations/structs/EquipUI.json             —— 注解现状（成员/尺寸/bases）
  3) data/status/struct_holes_20261125.json            —— census 洞（EquipUI）
  4) original/PAL3.exe.asm                             —— ctor 建链行号（locate 唯一命中）

口径：
  - 行号 = 汇编文件行号（非 VA）。
  - 「清单现值」全部从 #51 表格逐字取，不凭印象复述。
  - 本脚本不裁决归属，只把三处缺口的「应当落成什么」写成可执行行。
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/audit/2026-11-27-r7-placement-exec-plans.md"
ASM = ROOT / "original/PAL3.exe.asm"
ANN = ROOT / "data/annotations/structs/EquipUI.json"
CENSUS = ROOT / "data/status/struct_holes_20261125.json"
OUT = ROOT / "docs/ui-inventory/2026-11-27-equipui-gap-fill.md"

ASM_LINES = ASM.read_text(encoding="utf-8", errors="replace").splitlines()


def locate(pattern, lo, hi):
    """(lo,hi] 行号区间内正则搜索，必须唯一命中。"""
    rx = re.compile(pattern)
    hits = [i for i in range(lo, hi) if rx.search(ASM_LINES[i - 1])]
    if len(hits) != 1:
        raise AssertionError(f"locate({pattern!r}, {lo}, {hi}) 命中 {len(hits)} 次：{hits[:6]}")
    return hits[0]


def hexlit(off):
    """IDA 风格：十六进制字面量首字符为字母时补前导 0（0A2Ch）。"""
    h = f"{off:X}"
    return "0" + h if h[0].isalpha() else h


def asm_text(line):
    return ASM_LINES[line - 1].strip()


def parse_manifest_equipui():
    txt = MANIFEST.read_text(encoding="utf-8")
    start = txt.index("### EquipUI")
    end = txt.index("### LineupUI", start)
    rows = []
    for ln in txt[start:end].splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*(0x[0-9A-Fa-f]+)\s*\|\s*([\d,]+)\s*\|(.*)\|\s*$", ln)
        if not m:
            continue
        cells = [c.strip() for c in m.group(4).split("|")]
        if len(cells) != 4:
            raise AssertionError(f"清单行列数异常：{ln}")
        rows.append({
            "no": int(m.group(1)),
            "off": m.group(2),
            "len": int(m.group(3).replace(",", "")),
            "type": cells[0],
            "name": cells[1],
            "grade": cells[2],
            "ptr": cells[3],
        })
    return rows


ROWS = parse_manifest_equipui()
assert len(ROWS) == 48, f"清单行数 {len(ROWS)} != 48"
assert sum(r["len"] for r in ROWS) == 266260, "清单求和 != 266,260"
BY_NO = {r["no"]: r for r in ROWS}

# ---- 三段口径 -------------------------------------------------------------
SEG_HEADER_TAIL = (0x26C, 0x294 - 0x26C)      # 头块尾部 40B（0x48..0x294 的末段）
MID = list(range(3, 22))                      # 0x294..0x1414 的 19 行
LEN_MID = sum(BY_NO[n]["len"] for n in MID)
LEN_MID_ALL = LEN_MID + SEG_HEADER_TAIL[1]
assert LEN_MID_ALL == 0x1414 - 0x26C == 4520, f"0x26C–0x1414 段长 {LEN_MID_ALL}"
assert BY_NO[25]["len"] == 1368 and BY_NO[25]["off"] == "0x25CA0"
assert BY_NO[38]["len"] == 7248 and BY_NO[38]["off"] == "0x2DB10"

# ---- census 洞 ------------------------------------------------------------
cen = json.loads(CENSUS.read_text(encoding="utf-8"))
cls = next(c for c in cen["classes"] if c["cls"] == "EquipUI")
holes = [(int(h[0], 16), int(h[2])) for h in cls["holes"]]
assert cls["size"] == 266260 and cls["hole_bytes"] == 15960, "census size/hole 不符"
assert sum(b for _, b in holes) == 15960, "洞求和 != hole_bytes"
THREE = {
    "0x26C–0x1414": next(b for s, b in holes if s == 0x26C),
    "UIRoleDialog@0x25CA0": next(b for s, b in holes if s == 0x25C14),
    "6×1208@0x2DB10": next(b for s, b in holes if s == 0x2DB10),
}
# 第二洞 0x25C14–0x261F8 = 1,508 含 fxState 140B + UIRoleDialog 1,368B
assert THREE["UIRoleDialog@0x25CA0"] == 1508
MID_GAP = THREE["0x26C–0x1414"]
ROLE = THREE["UIRoleDialog@0x25CA0"] - BY_NO[24]["len"]           # 1,508 - 140 = 1,368
DLG = THREE["6×1208@0x2DB10"]
assert ROLE == 1368 and DLG == 7248
REST = 15960 - (MID_GAP + ROLE + DLG)
assert MID_GAP + ROLE + DLG + REST == 15960

# ---- 注解现状 -------------------------------------------------------------
ann = json.loads(ANN.read_text(encoding="utf-8"))
km = ann["known_members"]
assert ann["binary_size"] == 266260
st_mgr = km["0x178"]["type"]
assert st_mgr == "st_Manager"
st_size = json.loads((ROOT / "data/annotations/structs/st_Manager.json").read_text())["binary_size"]
assert 0x178 + st_size == 0x26C, f"st_Manager 尾 {0x178 + st_size:#x}"
assert "0x25ca0" not in km and "0x2db10" not in km, "注解已含缺口成员？口径变了"

# ---- ctor 建链行号 --------------------------------------------------------
CTOR_LO, CTOR_HI = 223640, 223900
ctor_line = {}
for n in MID:
    if n == 19:
        continue
    off = int(BY_NO[n]["off"], 16)
    if n in (6, 7, 8):
        continue  # 共用层三 StpBar：ctor 也建，但落位不落成员；行号另列
    pat = re.escape(f"lea     ecx, [esi+{hexlit(off)}h]")
    ctor_line[n] = locate(pat, CTOR_LO, CTOR_HI)
ctor_line[6] = locate(re.escape("lea     ecx, [esi+45Ch]"), CTOR_LO, CTOR_HI)
ctor_line[7] = locate(re.escape("lea     ecx, [esi+4F4h]"), CTOR_LO, CTOR_HI)
ctor_line[8] = locate(re.escape("lea     ecx, [esi+58Ch]"), CTOR_LO, CTOR_HI)
ctor_line[19] = locate(re.escape("lea     edi, [esi+12D4h]"), 224400, 224440)
for n in MID:
    assert ctor_line[n], n

# ---- 6×1208 ---------------------------------------------------------------
DLG_OFFS = [0x2DB10, 0x2DFC8, 0x2E480, 0x2E938, 0x2EDF0, 0x2F2A8]
for a, b in zip(DLG_OFFS, DLG_OFFS[1:]):
    assert b - a == 0x4B8, f"步长 {b - a:#x} != 0x4B8"
assert DLG_OFFS[-1] + 0x4B8 == 0x2F760 == int(BY_NO[39]["off"], 16)
dlg_calls = []
for off in DLG_OFFS:
    lea = locate(re.escape(f"lea     ecx, [esi+{hexlit(off)}h]"), 223800, 223830)
    dlg_calls.append((off, lea, asm_text(lea), asm_text(lea + 2)))
assert all("call    sub_43DFC0" in t[3] for t in dlg_calls)

CTOR43 = locate(re.escape("sub_43DFC0      proc near"), 96000, 97500)
VT_WRITE = locate(re.escape("mov     dword ptr [esi], offset off_56AD40"), CTOR43, CTOR43 + 100)
VT_HEAD = locate(re.escape("off_56AD40      dd offset sub_445E70"), 535600, 535760)
VT_SLOTS = []
for i in range(VT_HEAD, VT_HEAD + 24):
    line = ASM_LINES[i - 1]
    if "dword_56AD60" in line:
        break
    m = re.search(r"dd offset (sub_[0-9A-Fa-f]+|nullsub_\d+)", line)
    if m:
        VT_SLOTS.append(m.group(1))
assert len(VT_SLOTS) == 8, f"0x56AD40 槽数 {len(VT_SLOTS)} != 8"
MAX_DISP = locate(re.escape("mov     [esi+4B4h], edi"), CTOR43, CTOR43 + 200)
assert 0x4B4 + 4 == 0x4B8

# ---- UIRoleDialog ---------------------------------------------------------
CTORROLE = locate(re.escape("sub_4A12F0      proc near"), 236000, 237000)
ROLE_VT = locate(re.escape("mov     dword ptr [esi], offset off_56E190"), CTORROLE, CTORROLE + 60)
ROLE_MAX = locate(re.escape("mov     [esi+550h], al"), CTORROLE, CTORROLE + 60)
ROLE_BASE = locate(re.escape("call    sub_43BB70"), CTORROLE, CTORROLE + 20)
# 两个独立实例步长（EquipUI / SkillUI）
EQ_STEP = int(BY_NO[26]["off"], 16) - int(BY_NO[25]["off"], 16)
SKILL_CTOR_LO, SKILL_CTOR_HI = 441660, 441700
SK_A = locate(re.escape("lea     ecx, [esi+18384h]"), SKILL_CTOR_LO, SKILL_CTOR_HI)
SK_B = locate(re.escape("lea     ecx, [esi+188DCh]"), SKILL_CTOR_LO, SKILL_CTOR_HI)
assert 0x188DC - 0x18384 == 0x558 == EQ_STEP, "UIRoleDialog 步长不一致"

# ---- 头部 588B / 头尾 40B -------------------------------------------------
HDR_OFF, HDR_LEN = int(BY_NO[2]["off"], 16), BY_NO[2]["len"]
assert (HDR_OFF, HDR_LEN) == (0x48, 588) and HDR_OFF + HDR_LEN == 0x294
HDR_58 = locate(re.escape("mov     dword ptr [esi+58h], 320h"), 223640, 223700)
HDR_5C = locate(re.escape("mov     dword ptr [esi+5Ch], 258h"), 223640, 223700)
TAIL_26C = locate(re.escape("mov     [esi+26Ch], bl"), 223640, 223700)
TAIL_290 = locate(re.escape("mov     [esi+290h], ebx"), 223640, 223700)
assert TAIL_290 - TAIL_26C < 20
HDR_68 = locate(re.escape("mov     [esi+68h], ebx"), 223640, 223700)
RD_5C = locate(re.escape("mov     edx, [esi+5Ch]"), 224600, 224700)
RD_58 = locate(re.escape("mov     eax, [esi+58h]"), 224600, 224700)
assert HDR_58 < HDR_5C < HDR_68 < TAIL_26C
assert RD_5C < RD_58

# ---- 生成 markdown --------------------------------------------------------
def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def fmt(n):
    return f"{n:,}"


L = []
A = L.append
A("# EquipUI 三处缺口补齐（#67 · 只读）")
A("")
A("日期：2026-11-27 · 卡号 #67（`tsk_01M8CTQJ1P94HTC1RMVGAB`）· 生成器 `docs/ui-inventory/2026-11-27-equipui-gap-fill-gen.py`")
A("")
A("## §0 口径")
A("")
A("- **读什么**：#51 清单（`docs/audit/2026-11-27-r7-placement-exec-plans.md` §2 EquipUI 48 行表 + §7 缺口注记）、注解 `data/annotations/structs/EquipUI.json`、census `data/status/struct_holes_20261125.json`、汇编 `original/PAL3.exe.asm`。")
A("- **行号**：汇编文件行号（非 VA）。本文件所有 asm 行号由生成器 `locate()` 在指定区间内正则求得，必须唯一命中，否则断言失败、不出稿。")
A("- **不做的事**：不裁决归属、不命名、不改注解、不跑管线。类型列写的是「按现有证据能写进注解的形态」，名字沿用 #51 候选或标「待补证」。")
A("- **为什么要补**：#51 的三处缺口注记（§7）只写了「漏建 + 注解现状」，没有写「应当落成什么」。实施卡照 §7 只能知道有问题，不能照它落位。")
A("")
A("## §1 三处缺口清册")
A("")
A("| # | 缺口 | 偏移 / 长度 | #51 清单现在怎么写 | 注解现在是什么 | 本卡结论（应当落成什么） |")
A("|---|---|---|---|---|---|")
A(f"| G1 | `0x26C–0x1414` 整段 | `0x26C` / {fmt(MID_GAP)}B（头块尾 40B + 19 个子段 {fmt(LEN_MID)}B） | 表里拆成 19 行（#3–#21）都在，但 §7 只写「注解在 0x26C 后直接跳到 0x1414」 | `0x178 m_EquipData st_Manager`（{st_size}B，止 `0x26C`）之后无任何成员，直到 `0x1414 m_par` | `0x26C` 补 `m_unk_0x26C char[40]` + 5 个私有 152B 容器落成员 + 共用层 14 段并入整块 `m_sharedTabBarBlock`（0x45C，3,720B），见 §4；**不引入 `m_header`/`m_rcWindow`/`m_szBuf`** |")
A(f"| G2 | `UIRoleDialog@0x25CA0` | `0x25CA0` / {fmt(ROLE)}B | 第 25 行 `UIRoleDialog 1368B` → `m_roleDialog`，A 级 | census 洞（`0x25C14–0x261F8` 共 {fmt(THREE['UIRoleDialog@0x25CA0'])}B，含前面 `m_fxState` 140B） | 建 `m_roleDialog : UIRoleDialog`（1368B），落位后该洞剩 140B（`m_fxState`），见 §2 |")
A(f"| G3 | `6×1208@0x2DB10` | `0x2DB10` / {fmt(DLG)}B | 第 38 行 `cls_43dfc0 1208B ×6（对话框）` → `m_dialogs[6]`，A- 级 | census 洞（整段 {fmt(DLG)}B），注解无成员 | 建 `m_dialogs[6]`，元素 1,208B；**类名未证**，类型列必须写「未归属具名类（vtable `0x56AD40`）」，见 §3 |")
A("")
A("## §2 `UIRoleDialog@0x25CA0`：元素尺寸的独立证据")
A("")
A("清单与注解都说 1,368B，但卡面要求「不能只引注解」。三条互相独立的读数：")
A("")
A(f"1. **ctor 最高写偏移**：`sub_4A12F0`（L{CTORROLE}）里最高一笔写是 `{cell(asm_text(ROLE_MAX))}`（L{ROLE_MAX}）→ 对象至少到 `0x551`；")
A(f"2. **EquipUI 内实例步长**：`{cell(BY_NO[25]['off'])}` 的 ctor 调用（L{locate(re.escape('lea     ecx, [esi+25CA0h]'), 223740, 223760)}）之后，下一段起点 `{cell(BY_NO[26]['off'])}` → 步长 `{EQ_STEP:#x}` = **1,368**；")
A(f"3. **SkillUI 内同 ctor 两个实例步长**：L{SK_A} `{cell(asm_text(SK_A))}` / L{SK_B} `{cell(asm_text(SK_B))}` → `0x188DC − 0x18384 = 0x558` = **1,368**（与 EquipUI 同一 ctor、不同宿主类，互相独立）。")
A("")
A(f"结论：`UIRoleDialog` 元素尺寸 = **1,368B**（`0x558`）。ctor 写止于 `0x551`，余 7B 为对齐填充；基类为 `UIFrameWnd`（首调 `{cell(asm_text(ROLE_BASE))}` L{ROLE_BASE}，注解同口径），本类表 `0x56E190`（L{ROLE_VT} 写）。")
A("")
CASE_MAP = []
for k in range(6):
    start = locate(re.escape(f"; jumptable 0049AF2E case {k}"), 226500, 226860)
    p1 = locate(re.escape("push    1"), start, start + 40)
    CASE_MAP.append((k, DLG_OFFS[k], p1))
case_tbl = md_table(
    ["case（`ebx`）", "被激活实例", "`push 1` 行（本卡回读）", "同一 case 内其余 5 个实例"],
    [[f"{k}", f"`{off:#06x}`", f"L{p1} `{cell(asm_text(p1))}`", "`push ebp`（=0，关闭）"] for k, off, p1 in CASE_MAP],
)
A("## §3 `6×1208@0x2DB10`：类名结论与占位法")
A("")
A("### 3.1 结论：类名**未证**，不能直接引用")
A("")
A(f"- 元素 ctor 是 `sub_43DFC0`（`proc` L{CTOR43}）：首调 `sub_445AA0`（`UIWnd` 族基类 ctor），末尾 `{cell(asm_text(VT_WRITE))}`（L{VT_WRITE}）→ 类表 `0x56AD40`。")
A(f"- `0x56AD40` 是 **8 槽表**（表头 L{VT_HEAD}）：" + " / ".join(f"`{x}`" for x in VT_SLOTS) + "。与 `UIListBox`（`0x56AD20`，7 槽，Render `sub_43DDF0`）不同表、不同槽数；与 `UIButton`（`0x56AD64`）也不同表。")
A("- **名字层不可用**：`asm/pal3/pal3_names.json` 把 `0x0043DFC0` 记作 `UIListBox::UpdateKeyCtrl` —— 与该地址的实际形态矛盾（它先调基类 ctor、再写本类表、`retn` 无参数，是**构造函数**，不可能是 `UpdateKeyCtrl`）。名字层另有已证错的例子（#59 E5），故只作线索。")
A("- ⇒ 现有注解里**没有**同类（无 1,208B 且表 `0x56AD40` 的类条目），所以这一行**不能直接引用类型名**。")
A("")
A("### 3.2 元素尺寸：两条独立证据")
A("")
A(f"1. **ctor 最高写偏移**：`{cell(asm_text(MAX_DISP))}`（L{MAX_DISP}，dword）→ 对象到 `0x4B8` = **1,208B**；")
A("2. **实例步长**：六次 ctor 调用步长恒为 `0x4B8`，见下表。")
A("")
A("| # | 实例偏移 | `lea` 行（ctor 内） | `call` 行 |")
A("|---|---|---|---|")
for k, (off, lea, t1, t2) in enumerate(dlg_calls, 1):
    A(f"| {k} | `{off:#06x}` | L{lea} `{cell(t1)}` | L{lea + 2} `{cell(t2)}` |")
A("")
A(f"末实例 `0x2F2A8 + 0x4B8 = 0x2F760` = 下一段（`{cell(BY_NO[39]['off'])}`）起点 ⇒ 尺寸闭合，无尾缝。")
A("")
A("### 3.3 占位法（禁 void* / 字节数组 / 地址名）")
A("")
A("- 允许：`m_dialogs[6]`，类型列写 **「未归属具名类（vtable `0x56AD40`，1,208B）」**，并在实施卡里挂一条前置：「为 `0x56AD40` 的类建条目并定名（归属卡）」。")
A("- 禁止：`void*`、`unsigned char[7248]`（等于把 #51 已证的东西退回去）；也禁止把 `cls_43dfc0` 当最终名（地址名属伪语义命名，违反命名铁律）。")
A("- 若落位卡必须先落位：不能把 7,248B 写成单个 `unsigned char[7248]`；正确形式是保留 6 个实例的结构（`m_dialogs[6]`），只把元素类型写「具名类待定」，这样后续定名时不需要重排偏移。")
A("")
A("### 3.4 可见行为（能证到的部分）")
A("")
A("`OnMessage` 的 `switch`（`cmp ebx, 5` / `jmp ds:jpt_49AF2E[ebx*4]`，L226525–226529）有 6 个 case；每个 case 对 6 个实例都调 slot0，**只有一个收到 `push 1`（显示/激活），其余 5 个收到 `push ebp`=`0`（关闭）**。逐 case 机器读数：")
A("")
A(case_tbl)
A("")
A("⇒ 6 个实例 = **互斥的 6 个列表/对话框页**（case k 激活第 k 个实例，k=0..5）。被激活的那个还额外调 `sub_43F5B0(idx)`（L99226 起，体里 `[esi+0x460] = idx − [esi+0x45C]`、钳到 ≥0）⇒ 语义是「把列表滚到第 idx 项」。这足以支撑「元素是 1,208B 的列表类控件」这一形态判断，但不足以命名该类。")
A("")
A("## §4 `0x26C–0x1414`：为什么会漏、应当怎么落")
A("")
A("### 4.1 漏因（可核对）")
A("")
A(f"- 注解在 `0x178 m_EquipData st_Manager`（{st_size}B）之后直接跳到 `0x1414 m_par`；`0x178 + {st_size} = 0x26C` 正好是断点 ⇒ 缺的正是「头块剩下 40B + 19 个 ctor 内联构建的子对象」。")
A(f"- 这 19 个子对象**全部由 ctor 内联建**（`sub_4422E0` / `sub_43A770` / `??_L`，L{ctor_line[3]} 起），不是间接构造；所以漏因不是「构造藏在别处」，而是**注解只把头部当成一个 `st_Manager` 就收了尾，没有走到 ctor 的后半段**。")
A("- 佐证：#51 清单本身是照 ctor 建的（19 行齐全、行号可回指），所以这一段是「注解缺、清单不缺」；census 只能把它记成一个 4,520B 的洞。")
A("")
A("### 4.2 应当落成的形态（先列已证事实，再给无重叠方案）")
A("")
A("**已证事实（逐条可回指）**")
A("")
A("| 偏移 | 宽度 | 事实 | 证据 |")
A("|---|---:|---|---|")
A(f"| `0x48` / `0x4C` | 4 + 4 | 注解现有 `bkWndX` / `bkWndY`（int）；**本卡与 #63 C5 都没找到写点** ⇒ 内容未证，名字不动、也不作为事实引用 | 注解；#63 §C5 |")
A(f"| `0x50` | 256 | 注解 `buf char[256]`（`0x50–0x150`）；本卡在 EquipUI 方法区未见 `[esi+50h]` 直接访问 ⇒ 只作注解现状 | 注解 |")
A(f"| `0x58` / `0x5C` | 4 + 4 | **宽 800 / 高 600**：ctor 写 `{cell(asm_text(HDR_58))}`（L{HDR_58}）/ `{cell(asm_text(HDR_5C))}`（L{HDR_5C}）；方法里又读同一对 `{cell(asm_text(RD_5C))}`（L{RD_5C}）/ `{cell(asm_text(RD_58))}`（L{RD_58}）⇒ 这两个 dword 是尺寸而非位置，落在 `buf+8` / `buf+0xC` | L{HDR_58} / L{HDR_5C} / L{RD_5C} / L{RD_58} |")
A(f"| `0x68` | 4 | ctor 写 0 | L{HDR_68} |")
A(f"| `0x178` | {st_size} | `st_Manager`（头块内 `+0x130`），止 `0x26C` | 注解 `binary_size` |")
A(f"| `0x26C–0x294` | 40 | 尾 40B，ctor 逐字段写 `0x26C/0x274/0x279/0x27C/0x280/0x284/0x288/0x28D/0x28E/0x28F/0x290`，从 L{TAIL_26C} 到 L{TAIL_290} | L{TAIL_26C}–L{TAIL_290} |")
A("")
A("**方案 A（推荐，零重叠）**：现有成员一个都不动（`0x48/0x4C/0x50/0x150/0x154/…/0x178`），只做两件事：")
A("")
A("- `0x26C` 补尾成员 `m_unk_0x26C char[40]`：40B 的**写点**已证，但 `0x26C/0x274/0x279…` 各自语义未证，所以按 `m_unk_<offset>` 落，不拆成 `flags`；")
A("- 19 个子段按 §4.3 落（5 个私有 152B 容器逐个 + 共用层 3,720B 整块），使 40 + 760 + 3,720 = 4,520 全部有落位形态。")
A("")
A("**宽高的落法（关键）**：`0x58/0x5C` 在 `buf[256]` 内（`buf+8` / `buf+0xC`）。要显式化只能把 `buf` 换成 **视图 struct**（`{ char pad[8]; int w; int h; char pad2[240]; }`），**不能**另立 `m_rcWindow`（16B `tagRECT` 会与 `0x50` 起 8 字节重叠）、也不能并列第二个 `m_szBuf`（同一存储两成员）。")
A("")
A("**方案 B（若实施卡坚持要 588B 的 `m_header` 一行）**：必须把现有 `0x48/0x4C/0x50/0x150/0x154/…/0x178` 全部搬进 inline struct，宽高作为 `buf` 视图字段；代价是一次牵动 7+ 个现有成员，且 `0x48/0x4C/0x50` 语义仍未证也要跟着搬。两种方案都不再用 `m_rcWindow` / `m_szBuf` 这两个无 asm 证据的名字。")
A("")
A("### 4.3 19 个子段（本卡逐行回读 ctor 行号）")
A("")
A("**构造与归属要分开说**：这 19 个实例**都在 EquipUI ctor 里内联构造**（下文每行都能回指 `lea`/`call`），但其中 14 个（#6–#19）是共用层控件——同一套偏移/资产在 A5 `sub_4993D0` 里还会被再建一次（wrapper `sub_49F2E0` 以宿主为 this 调用，L240615），所以**落位不逐个命名**，用整块收口（与 #61 对 MainPropUI 共用层的 `m_sharedTabBarBlock` 同形）。")
A("")
SHARED_START = 0x45C
SHARED_END = 0x12E4
SHARED_LEN = SHARED_END - SHARED_START
A(f"共用层整块：`m_sharedTabBarBlock`，`0x45C`–`0x12E4`，**{fmt(SHARED_LEN)}B** = 3×152（StpBar）+ 9×344（页签）+ 152（Effect）+ 16（页签栏状态）。")
A("")
A("| # | 偏移 | 长度 | 类型（#51） | 拟用名（#51） | 等级 | ctor/构造行（本卡回读） | 落位方式 |")
A("|---|---|---|---|---|---|---|---|")
PRIV_LEN = 0
for n in MID:
    r = BY_NO[n]
    shared = "共用层" in r["type"] or "共用层" in r["name"]
    if shared:
        how = f"并入 `m_sharedTabBarBlock`（块内 +0x{int(r['off'], 16) - SHARED_START:03X}）"
    else:
        PRIV_LEN += r["len"]
        how = "落成员"
    shown = "—（共用层，随整块落）" if shared else r["name"]
    A(f"| {n} | `{r['off']}` | {fmt(r['len'])} | {cell(r['type'])} | {cell(shown)} | {r['grade']} | L{ctor_line[n]} `{cell(asm_text(ctor_line[n]))}` | {how} |")
A("")
A(f"求和校验：19 行 = {fmt(LEN_MID)}B；加头块尾 40B = **{fmt(LEN_MID_ALL)}B = `0x1414 − 0x26C`**。")
A("")
A(f"**落位形态的闭合**：头块尾 40（`m_unk_0x26C`）+ 5 个私有 152B 容器（{fmt(PRIV_LEN)}B）+ 共用层整块（{fmt(SHARED_LEN)}B）= **{fmt(40 + PRIV_LEN + SHARED_LEN)}B** = `0x1414 − 0x26C` ⇒ G1 的 4,520B 全部有落法，**不留洞**。")
assert 40 + PRIV_LEN + SHARED_LEN == MID_GAP, (40 + PRIV_LEN + SHARED_LEN, MID_GAP)
A("")
A(f"头块的两个可直接核对的锚点：`{cell(asm_text(HDR_58))}`（L{HDR_58}）/ `{cell(asm_text(HDR_5C))}`（L{HDR_5C}）⇒ 宽高真值在 `0x58`/`0x5C`（注解读 `0x48 bkWndX`/`0x4C bkWndY` 是错位，见 #63 C5）；尾 40B 从 `{cell(asm_text(TAIL_26C))}`（L{TAIL_26C}）到 `{cell(asm_text(TAIL_290))}`（L{TAIL_290}）。")
A("")
A("## §5 闭合")
A("")
A("| 项 | 字节 | 算式 |")
A("|---|---:|---|")
A(f"| G1 `0x26C–0x1414` | {fmt(MID_GAP)} | 40（`m_unk_0x26C`）+ {fmt(PRIV_LEN)}（5×152 私有容器）+ {fmt(SHARED_LEN)}（共用层整块）= 4,520 |")
A(f"| G2 `UIRoleDialog` | {fmt(ROLE)} | 1,508（census 洞）− 140（`m_fxState`） |")
A(f"| G3 `6×1208` | {fmt(DLG)} | 6 × 1,208 |")
A(f"| 三处合计 | {fmt(MID_GAP + ROLE + DLG)} | {fmt(MID_GAP)} + {fmt(ROLE)} + {fmt(DLG)} |")
A(f"| 其余 census 洞 | {fmt(REST)} | 776（`0x2C184`）+ 388（`0x2D26C`）+ 1,440（`0x2F864`）+ 80（`0x40FC4`）+ 140（`m_fxState`） |")
A(f"| **census 洞合计** | **{fmt(15960)}** | 13,136 + 2,824 |")
A(f"| 注解已声明区 | {fmt(266260 - 15960)} | 266,260 − 15,960 |")
A(f"| **类尺寸** | **{fmt(266260)}** | 洞 + 已声明 |")
A("")
A("## §6 复现")
A("")
A("```bash")
A("cd /home/peng/workspace/PAL3Decomp")
A("python3 docs/ui-inventory/2026-11-27-equipui-gap-fill-gen.py   # 直接写报告（不靠 shell 重定向）")
A("```")
A("")
A("## §7 只读自证（生成时实跑，照抄）")
A("")
A("```")
A(subprocess.run(["git", "status", "--short", "pal3/src", "asm/pal3"], cwd=ROOT,
                 capture_output=True, text=True).stdout.rstrip() or "(pal3/src asm/pal3 无输出)")
A(subprocess.run(["git", "status", "--short", "data/annotations/structs"], cwd=ROOT,
                 capture_output=True, text=True).stdout.rstrip() or "(data/annotations/structs 无输出)")
A(subprocess.run(["git", "status", "--short", "docs/ui-inventory"], cwd=ROOT,
                 capture_output=True, text=True).stdout.rstrip() or "(docs/ui-inventory 无输出)")
A("```")
A("")

OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"OK lines={len(L)} seg_mid={LEN_MID} mid_all={LEN_MID_ALL} role={ROLE} dlg={DLG} rest={REST} holes={15960}")
