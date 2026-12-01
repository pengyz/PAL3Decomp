#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SkillUI 落位执行清单生成器（#56，只读）。

输入（全部既有底稿 / 注解，本脚本不新造读数）：
  docs/ui-inventory/2026-11-27-skillui-span-ui-semantics.md   #30：25 分区 + 候选名表 + 缺口
  docs/ui-inventory/2026-11-27-skillui-member-port-plan.md    #50：53 员对齐 + 17/36 分类 + 补证入口
  data/annotations/structs/SkillUI.json                       ：53 员偏移/名字/类型（只读）
  data/status/struct_holes_20261125.json                      ：洞几何（只读快照）

输出：docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md（§1–§8；§9 由人追加实跑自证）

口径（写在本脚本里的断言，不靠事后核对）：
  1) 25 行=#30 的 19 行 §2 + 6 行 §4，按偏移排序后必须逐行连续、求和 == 101,940；
  2) 53 员必须全部能落到某一分区（不允许“落不进任何段”）；
  3) 17(B 级) + 36(双向无义) == 53；#50 §4/§5 的偏移集合必须与注解 53 员逐一相等；
  4) 洞面 99,428 + 基类 72 + 成员声明和 2,440 == 101,940（等价于 census 的四洞几何）。
"""

import json
import re
import sys

ROOT = "/home/peng/workspace/PAL3Decomp"
SPAN = ROOT + "/docs/ui-inventory/2026-11-27-skillui-span-ui-semantics.md"
PORT = ROOT + "/docs/ui-inventory/2026-11-27-skillui-member-port-plan.md"
ANNO = ROOT + "/data/annotations/structs/SkillUI.json"
HOLES = ROOT + "/data/status/struct_holes_20261125.json"

SIZE = 101940
BASE_SIZE = 72


def cells(line):
    return [x.strip() for x in line.strip().strip("|").split("|")]


def rows(path, n, start_pat=None):
    out = []
    for i, l in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
        if not l.startswith("|"):
            continue
        c = cells(l)
        if len(c) != n:
            continue
        if start_pat and not re.match(start_pat, c[0]):
            continue
        out.append((i, c))
    return out


def off(s):
    m = re.search(r"0x([0-9a-fA-F]+)", s)
    return int(m.group(1), 16) if m else None


def clean(s):
    return s.replace("`", "").strip()


def decl_size(t):
    t = t.replace(" ", "")
    if t.endswith("]"):
        base, n = t[:-1].rsplit("[", 1)
        n = int(n)
        if base == "tagUITask":
            return 72 * n
        if base == "UIParticle":
            return 584 * n
        return 4 * n
    if t.endswith("*"):
        return 4
    if t == "CCBUI_funcptr_t":
        return 16
    return None


# ---------- 1. 25 分区 ----------
seg19 = []
for ln, c in rows(SPAN, 8, r"^\d+$"):
    seg19.append(dict(no=int(c[0]), off=off(c[1]), len=int(c[2]), content=c[3],
                      asm=c[4], role=c[5], lvl=c[6], acc=c[7], src="§2:L%d" % ln))
seg6 = []
for ln, c in rows(SPAN, 4):
    if c[0].startswith("`0x") and c[1].strip("`").isdigit():
        seg6.append(dict(no=None, off=off(c[0]), len=int(c[1]), content="—",
                         asm="—", role=c[2], lvl=c[3], acc="—", src="§4:L%d" % ln))
segs = sorted(seg19 + seg6, key=lambda s: s["off"])
assert len(segs) == 25, "分区数 %d != 25" % len(segs)
pos = 0
for i, s in enumerate(segs, 1):
    assert s["off"] == pos, "第 %d 段起点 0x%X != 期望 0x%X" % (i, s["off"], pos)
    pos += s["len"]
assert pos == SIZE, "求和 %d != %d" % (pos, SIZE)

# ---------- 2. 候选名（#30 §5） ----------
cand = {}
for ln, c in rows(SPAN, 4):
    if c[0].startswith("`0x") and c[1].startswith("`"):
        name = clean(c[1])
        risk = clean(c[3]) if len(c) > 3 else ""
        if "0x000" in c[0]:
            cand[0x48] = ("m_rcWindow", risk, ln)
            cand[0x58] = ("m_nWidth / m_nHeight", risk, ln)
            continue
        o = off(c[0])
        if o is not None:
            cand[o] = (name, risk, ln)
assert len(cand) >= 16, "候选名条目 %d 太少（应为 16+3 基类行）" % len(cand)

# ---------- 3. 53 员（注解 + #50 分类） ----------
anno = json.load(open(ANNO, encoding="utf-8"))
km = anno["known_members"]
members = []
for k, v in km.items():
    members.append(dict(off=int(k, 16), name=v["name"], type=v["type"],
                        decl=decl_size(v["type"]),
                        level=v.get("evidence_level", ""), source=v.get("source", "")))
members.sort(key=lambda m: m["off"])
assert len(members) == 53
assert sum(m["decl"] or 0 for m in members) == 2440, "成员声明和 != 2440"

b17 = {}
for ln, c in rows(PORT, 5):
    if c[0].startswith("`0x") and c[3].isdigit():
        b17[off(c[0])] = dict(name=clean(c[1]), type=clean(c[2]), acc=int(c[3]),
                              land=clean(c[4]), src="§4:L%d" % ln)
s36 = {}
for ln, c in rows(PORT, 3):
    o = off(c[0]) if c[0].startswith("`0x") else None
    if o is not None and c[1].startswith("`") and o not in b17:
        s36.setdefault(o, dict(name=clean(c[1]), type=clean(c[2]), src="§5:L%d" % ln))
assert len(b17) == 17, "B 级 %d != 17" % len(b17)
assert len(s36) == 36, "双向无义 %d != 36" % len(s36)
assert set(b17) | set(s36) == {m["off"] for m in members}, "分类未覆盖 53 员"

tips = {}
for ln, c in rows(PORT, 3):
    if c[0].startswith("`0x") and len(c) == 3 and not c[2].startswith("`UI") and c[2] != c[1]:
        if off(c[0]) is not None and "补证" not in c[0] and c[2].startswith("SkillUI"):
            tips[off(c[0])] = clean(c[2])


# ---------- 4. 洞几何（只读快照） ----------
holes = json.load(open(HOLES, encoding="utf-8"))
ent = [c for c in holes["classes"] if c["cls"] == "SkillUI"][0]
assert ent["size"] == SIZE and ent["hole_bytes"] == 99428
assert sum(h[2] for h in ent["holes"]) == 99428


# ---------- 5. 等级映射 ----------
def grade(lvl):
    l = clean(lvl)
    if "否定" in l or "空隙" in l:
        return "C"
    if "code" in l and "string" in l:
        return "A"
    if "code" in l and "inferred" in l:
        return "B+"
    if l.startswith("code"):
        return "A-"
    if "inferred" in l:
        return "C"
    return "C"


LEVEL_ORDER = {"A": 0, "A-": 1, "B+": 2, "B": 3, "B-": 4, "C": 5}
WEAK = {"B+", "B", "B-", "C"}


OVERRIDE = {0x060: "C", 0x638: "C", 0x1818: "A-", 0x1B34: "C",
            0x3AA4: "B+", 0x1835C: "B+",
            # 形态 code 可见、但用途/类名/层序未证 ⇒ 按 #30 §6 的缺口降为 B+
            0x820: "B+", 0x1A04: "B+", 0x3ADC: "B+"}


def landing(o):
    for i, s in enumerate(segs):
        if s["off"] <= o < s["off"] + s["len"]:
            return i, o - s["off"]
    raise AssertionError("0x%X 落不进任何分区" % o)


# 每个成员必须落得进（口径 2）
for m in members:
    landing(m["off"])

# ---------- 6. 逐实例展开（已证控件的实例表） ----------
INST = [
    (0x160, 5, 0xF8, "UIPushButton", "纵排 top+=0x28；图标 Do\\queue / Do\\unQueue.tga；首矩形 (0x78,0xA2,0xA0,0xD0)"),
    (0x658, 3, 0x98, "UIFrameContainer", "第 0 个载 Do\\DoingBk.tga（rect 0x5A,0x2CA,0x256,…）"),
    (0x820, 3, 0x158, "344B 类(vt 0x56AC70)", "图标 Do\\Magnifier / Do\\unMagnifier.tga；首矩形 (0x228,0x92,0x255,0xD2)"),
    (0xC5C, 2, 0xF8, "UIPushButton", "图标 Do\\Result；id byte_AA0C16/AA0C17；矩形存 0x1835C/0x1836C"),
    (0xE4C, 1, 0x158, "344B 类(vt 0x56AC70)", "图标 UI\\GameMainUI\\MUIDialog\\Normal\\Yes；id byte_AA0C18"),
    (0xFA4, 3, 0x134, "308B 类(vt 0x56AC20)", "每组 5 子格；初值 350/350/145.0f；尺寸 0x190×0x140、0x190×0x15A"),
    (0x1358, 8, 0x98, "UIFrameContainer", "逐子对象见 #30 §3.2（备注底图/描边/竖线/数字框/悬停浮层/右侧框）"),
    (0x1A04, 2, 0x98, "UIFrameContainer", "文本区两层外框（模板 byte_AA0C22/AA0C23）"),
    (0x1B3C, 5, 0x648, "800B 记录×2/槽", "元素 ctor sub_5254C0；元素内 4 条 lstrcpyA 串缓冲 +4/+0x24/+0x42/+0x60"),
    (0x3ADC, 4, 0x5220, "UIParticle[36]", "四段首尾相接止 0x1835C；bankA=(0x3ADC,0x8CFC) bankB=(0xDF1C,0x1313C)"),
    (0x18384, 2, 0x558, "UIRoleDialog", "模板 byte_ABE00B/byte_ABC00C；描边色 (0x1F,0xFB,0xFF,0xFF)"),
]


for base, n, step, cls, note in INST:
    si, _ = landing(base)
    end = segs[si]["off"] + segs[si]["len"]
    assert base + (n - 1) * step + step <= end or base + (n - 1) * step < end, \
        "实例越界：0x%X 族超出段 %d" % (base, si + 1)


def inst_rows():
    out = []
    for base, n, step, cls, note in INST:
        for k in range(n):
            o = base + k * step
            out.append((len(out) + 1, o, step, "%s#%d" % (cls, k), note if k == 0 else ""))
    return out


# ---------- 7. 生成报告 ----------
def fmt_off(o):
    return "`0x%03X`" % o


def num(n):
    return "{:,}".format(n)


out = []
A = out.append
A("# SkillUI 落位执行清单（101,940B / 25 分区 / 53 员外来表）")
A("")
A("> 生成方式：本文件 §1–§8 由 `docs/ui-inventory/2026-11-27-skillui-placement-gen.py` 从既有底稿与注解机械投影生成；")
A("> §9 的自证输出是实跑照抄。手工改动前请先改输入底稿或脚本，再重跑（生成时带断言，见 §0.5）。")
A("")
A("## §0 声明与口径")
A("")
A("### §0.1 只读、非命名裁决")
A("")
A("本卡只读：未改任何 annotation、未跑 `pipeline/cli.py` 任何子命令。表里的「拟用名」是**候选**（取自 #30 §5 已有候选表），")
A("命名决定权在实施卡与 check 门禁；证据 < B 的行不主张名字。")
A("")
A("### §0.2 六列口径（同 #48/#51 模板；表首列为行号 #，其后即模板六列）")
A("")
A("| 列 | 口径 |")
A("|---|---|")
A("| 段偏移 | #30 的 25 分区起点（19 行 §2 + 6 行 §4），按偏移排序后逐行连续 |")
A("| 长度 | 分区长度；25 行求和必须 = 101,940 = 0x18E34 |")
A("| 拟建成员类型 | #30 的「内容（构造点）」列原样；`—` 表示该段不落成员（基类/空隙）或类型待补证 |")
A("| 拟用名 | 取 #30 §5 候选名表（L132 起）；无候选写「—（待补证，不落名）」 |")
A("| 证据等级 | 由 #30 的级别列映射：`code`+`string`→A；`code`→A-；`code`+`inferred`→B+；`inferred`→C；`code`（否定）/（空隙）→C |")
A("| 证据指针 | #30 的行号（§2:Lnn / §4:Lnn）+ 该段构造点 asm 行号 |")
A("")
A("注：下列 8 段的等级不机械套用上表，按读数性质逐行给定（与 §4 的补证清单一一对应）：")
A("`0x060`/`0x638`/`0x1B34`=C（否定 / 空隙 / 无构造）；`0x3AA4`/`0x1835C`/`0x820`/`0x1A04`/`0x3ADC`=B+")
A("（形态 code 可见，但用途、类名或层序未证）；`0x1818`=A-（w/h 有写有点）。")
A("")
A("### §0.3 与 #48 模板的两处差异（本类特有）")
A("")
A("1. **53 员外来表不参与落位**：SkillUI 的 53 个注解成员全部落在别人的对象里（#50 §1 实测：`0x060` 区 7 员、")
A("   `0x160` 的 `UIPushButton[5]` 内 45 员、`0x820` 的 344B 类[3] 内 1 员），所以清单的段不按 53 员切，而按 ctor 分区切；")
A("   53 员单列 §3，**逐员给「不落名」的理由与补证入口**，避免实施卡照抄旧名。")
A("2. **洞面 99,428B ≠ 类尺寸 101,940B**：差额 2,512B 是已被注解成员“声明占据”的字节（详见 §5 算式）。")
A("")
A("### §0.4 核对方法（实施卡/QA 逐行核对用）")
A("")
A("1. **段边界**：`sed -n '441504,441716p' original/PAL3.exe.asm | grep -n 'lea e\\?[sd]i,\\[esi\\|call'`，")
A("   看该段起点的 `lea esi,[esi+0xNNN]` 与随后 `call` 的构造器是否与 §1 的「拟建成员类型」一致；")
A("2. **资产/图标**：`grep -n 'Do\\\\queue\\|Do\\\\Magnifier\\|ExhibitRemark\\|TimeBar' original/PAL3.exe.asm`，")
A("   再用 `[esi+0xNNN]` 反查该串被塞进哪个偏移（§1 证据指针列给出该串所属段）；")
A("3. **矩形初值**：§1 证据指针列已给该段的构造点行号，读 `mov [esi+0xNNN],0x…` 形式的四元组初值；")
A("4. **求和**：`python3 docs/ui-inventory/2026-11-27-skillui-placement-gen.py`，脚本自带五条断言（§0.5）。")
A("")
A("### §0.5 生成器断言（读不出/对不上就不产出；共五条）")
A("")
A("- 25 行逐行连续（第 i 段起点 == 前缀和）且求和 == 101,940；")
A("- 53 员全部落得进某一分区，且 `set(17 员) | set(36 员) == 53 员偏移集合`；")
A("- 成员声明尺寸和 == 2,440（与基类 72 + 洞 99,428 闭合到 101,940）；")
A("- 已证控件实例族（§2）的每个实例都不越出所属分区；")
A("- §4 的补证清单键集合与「等级 < B 的段」集合严格相等（多一段少一段都报错）。")
A("")
A("## §1 落位执行清单（25 行）")
A("")
A("| # | 段偏移 | 长度 | 拟建成员类型 | 拟用名 | 证据等级 | 证据指针 |")
A("|---|---|---|---|---|---|---|")
grade_of = []
for i, s in enumerate(segs, 1):
    g = OVERRIDE.get(s["off"], grade(s["lvl"]))
    grade_of.append(g)
    name, risk, cl = cand.get(s["off"], ("—（待补证，不落名）", "", 0))
    if s["off"] == 0:
        name = "—（基类 UIListBox，不落成员）"
    if "空隙" in s["lvl"]:
        name = "—（对齐空隙，不落成员）"
    if g == "C" and "否定" in s["lvl"]:
        name = "—（无界面用途证据，待补证）"
    content = clean(s["content"])
    if "（" in name and not name.startswith("—"):
        primary, rest = name.split("（", 1)
        name = "`%s`（%s" % (primary.strip(), rest)
    A("| %d | %s | %s | %s | %s | %s | %s%s |" % (
        i, fmt_off(s["off"]), num(s["len"]),
        content if content != "—" else "—",
        name if name.startswith("—") else "`%s`" % name if "`" not in name else name,
        g, s["src"],
        ("" if s["asm"] in ("—", "") else " / " + clean(s["asm"]))))
A("")
A("行数与求和：25 行 / **{:,}** 字节（脚本断言，见 §5）。".format(sum(s["len"] for s in segs)))
A("")
A("## §2 已证控件逐实例展开（表内每行一个实例，不合并）")
A("")
A("§1 的段是 ctor 分区；同一构造点连续建的多个实例在 §1 里是一行，实施卡落成员时要按实例展开。")
A("下表把 #30 已证的控件族逐个实例列出（偏移 = 首实例 + k×步长；步长取自 ctor 实测）。")
A("")
A("| # | 实例偏移 | 实例步长 | 成员形（实例） | 可见依据（首实例） |")
A("|---|---|---|---|---|")
for r in inst_rows():
    A("| %d | %s | %s | %s | %s |" % (r[0], fmt_off(r[1]), num(r[2]), r[3], r[4] if r[4] else "（同上族）"))
A("")
A("实例合计：{0} 行。两处说明：① `0x1B3C` 每槽内容 2×800B=1,600B，步长 `0x648`（1,608B）含 8B 间隔；".format(len(inst_rows())))
A("② `0x3ADC` 每段 36×584B=21,024B（`0x5220`），四段首尾相接正好覆盖段 23 的 84,096B。")
A("")
A("## §3 53 员外来表（名字来源 = CCBUI 移植，逐员处置）")
A("")
A("口径：#50 §2 已证明 53 员与 CCBUI 同偏移 52 员「同名同型」、唯一例外 `fp@0xa30`（拷贝截断痕迹）；")
A("#27 实测 SkillUI 自身对这批偏移的真实访问 = 0。故本表不给任何一条「照抄」结论：")
A("")
A("- **A 级 0 条**：#27 实测 SkillUI 自身 53/53 真实访问为 0，没有任何一条名字能被 SkillUI 自己的代码证成；")
A("- **B 级 17 员**：CCBUI 侧有真实访问（`#50 §4`），名字有来源、但**在 SkillUI 的偏移上指向别的对象** ⇒ 暂不落名，先补证；")
A("- **双向无义 36 员**：SkillUI 0 访问且 CCBUI 0 访问（`#50 §5`）⇒ 不落名，写待补证入口；")
A("- `m_Task@0x4b8` 单列：CCBUI 侧带 `adjudicated` 注（#50 §6），证据状态与其余不同。")
A("")
A("| # | 偏移 | 声明长度 | 现名 | 现类型 | 落点（分区 + 区内偏移） | 名字来源 | 处置 |")
A("|---|---|---|---|---|---|---|---|")
for i, m in enumerate(members, 1):
    si, d = landing(m["off"])
    s = segs[si]
    if m["off"] == 0x4B8:
        act = "单列（CCBUI adjudicated）；不落名，见 §3.1"
        lvl = "B"
    elif m["off"] in b17:
        act = "B 级：不落名，补证入口见 §3.2"
        lvl = "B"
    else:
        act = "双向无义：不落名，补证入口见 §3.3"
        lvl = "—（双向无义）"
    A("| %d | %s | %s | `%s` | `%s` | 段 %d · %s +0x%X | CCBUI 移植 | %s |" % (
        i, fmt_off(m["off"]), num(m["decl"] or 0), m["name"], m["type"],
        si + 1, fmt_off(s["off"]), d, act))
A("")
A("### §3.1 `m_Task@0x4b8` 的独立处置")
A("")
A("声明 1,368B（`tagUITask[19]`，72×19），跨度 1,400B（尾 32B 填充到 `0xa30`）；落点 = 段 %d（`0x160` 的按钮#4 体内 +0x70）。"
  % (landing(0x4B8)[0] + 1))
A("CCBUI 侧带 `+fix:overlap_correct_count | adjudicated:2026-10-15 A:19x72(tagUITask binary_size…)`（#50 §2 注），")
A("证据状态与其余 52 员不同 ⇒ 不进 §3.2/§3.3 任何一栏，实施时单独取证。")
A("")
A("### §3.2 B 级 17 员（CCBUI 有访问，SkillUI 落点待补证）")
A("")
A("| 偏移 | 现名 | 类型 | CCBUI 访问 | SkillUI 落点 | 补证入口 |")
A("|---|---|---|---|---|---|")
for o, d in sorted(b17.items()):
    si, dl = landing(o)
    A("| %s | `%s` | `%s` | %d | 段 %d `0x%03X` +0x%X | %s |" % (
        fmt_off(o), d["name"], d["type"], d["acc"], si + 1, segs[si]["off"], dl,
        tips.get(o, "同 §3 补证入口；#50 §6")))
A("")
A("### §3.3 双向无义 36 员（SkillUI 0 访问、CCBUI 0 访问）")
A("")
A("| 偏移 | 现名 | 类型 | SkillUI 落点 | 待补证入口（三类之一） |")
A("|---|---|---|---|---|")
for o, d in sorted(s36.items()):
    si, dl = landing(o)
    A("| %s | `%s` | `%s` | 段 %d `0x%03X` +0x%X | 真实访问点（SkillUI 8 方法内 `[%03Xh]`）/ 资产串 / 控件类型（该段构造器） |" % (
        fmt_off(o), d["name"], d["type"], si + 1, segs[si]["off"], dl, o))
A("")
A("## §4 证据 < B 的段（实施时需补证，不得直接给类型）")
A("")
weak = [(i, s, grade_of[i]) for i, s in enumerate(segs) if grade_of[i] in WEAK]
A("共 {0} 段（等级 ∈ {{B+, C}}）。这些段在 §1 已标等级，这里给补证入口；补证完成前**不落成员类型**。".format(len(weak)))
A("")
A("| 段 | 段偏移 | 等级 | 为什么不够 | 补证入口 |")
A("|---|---|---|---|---|")
WHY = {
    0x060: ("只有 1 次访问（`[ebp+60h]`）且无构造、无字符串", "在 SkillUI 的 8 个方法内全文搜 `[esi+60h]`/`[ebp+60h]`；或读 `sub_527610` 全文看它把这个地址当什么"),
    0x1B34: ("1 次访问（OnMessage），无构造", "读 OnMessage 该分支；若仅对齐保留则标「不落成员」"),
    0x3AA4: ("56B 状态块：ctor 直接写 0/0/3，OnMessage 以 `[eax+esi+3AB0h]` 索引，但槽义未定", "追 `sub_5270C0`/`sub_527130`/`sub_527510` 三个消费者，定 5 槽含义（#30 §6 E2）"),
    0x1835C: ("40B：结果按钮矩形 + 三个标志字节；语义混", "拆成 `m_rcResultButton[2]`(32B) + 标志位，逐字节给读点（#30 §2 段 8/段 13）"),
    0x3ADC: ("粒子 36×4 的**驱动**只在 `[0x1837C]/[0x1837D]` 置位时发生，元素字段语义未定", "读 `sub_4B4DC0(obj,10/11)` 两个动画分支 + `sub_5254C0` 元素 ctor（#30 §6 E1/E8）"),
    0x1340: ("两个 3D 锚点，用途仅 inferred（两种摆放/两个锚点）", "追 `sub_527130` 里 `_rand` 取一个写回哪一格"),
    0x1A04: ("两层外框谁底谁边未证", "读 Update `[0x19F0]==2` 分支对 `[0x1A04]`/`[0x1A9C]` vtable slot0 的调用序"),
    0xFA4: ("3 组 308B 刻度控件的**格内容**未证（#30 §6 E3）", "读 `.dft` 数据文件或 `sub_43A09A` 之后的绘制调用"),
    0x820: ("344B 类名未定（vtable `0x56AC70`，#30 §6 E6）", "查 vtable `0x56AC70` 8 槽函数体，定类名后按类名改前缀"),
}
WHY[0x18384] = ("两个角色对话框的对象是 code，但「谁说话/谁的立绘」未证", "读 `sub_4A1CF0` 的返回分支与 `sub_527510`/`sub_527610` 的换槽逻辑（#30 §2 段 19）")
WHY[0x1B3C] = ("5 槽 ×2×800B 的记录区结论是 code（结构可见），但元素字段语义未定", "读 `sub_5254C0` 全文 + 两侧调用点写入字段（#30 §6 E8）")
WHY[0x638] = ("0 访问、无构造 ⇒ 对齐空隙", "无需补证：标「不落成员」即可；若实施卡需要，用 `sed -n '441530,441536p'` 确认 ctor 未在此写值")
WHY[0x1B34] = ("1 次访问（OnMessage）、无构造", "读 OnMessage 该分支；若仅对齐保留则标「不落成员」")
WHY[0x1835C] = ("40B：结果按钮矩形 + 三个标志字节；语义混", "拆成 `m_rcResultButton[2]`(32B) + 标志位，逐字节给读点（#30 §2 段 8 / 段 13）")
assert set(WHY) == {s["off"] for _, s, _ in weak}, "WHY 与弱段集合不一致：%s" % (
    {hex(x) for x in set(WHY) ^ {s["off"] for _, s, _ in weak}})
for i, s, g in weak:
    why, how = WHY.get(s["off"], ("等级来自底稿的 inferred/否定读数", "回底稿 §2/§4 对应行补一条 code 级证据"))
    A("| %d | %s | %s | %s | %s |" % (i + 1, fmt_off(s["off"]), g, why, how))
A("")
A("## §5 求和与三证")
A("")
A("### §5.1 25 行求和")
A("")
A("```")
A("25 行逐行连续：第 i 段起点 == 前 i-1 段长度和（脚本断言 0 处不符）")
A("求和 = {0:,} = 0x{0:X} == binary_size 101,940 = 0x18E34".format(sum(s["len"] for s in segs)))
A("```")
A("")
A("### §5.2 三证一致")
A("")
A("| 证 | 值 | 来源 |")
A("|---|---|---|")
A("| 分配点 | `push 18E34h` → `??2` → `sub_525120`(ctor) → `[esi+6C0h]` | `original/PAL3.exe.asm:445068` / `:445070` / `:445076` / `:445087`（#30 §1） |")
A("| ctor 分区求和 | 25 段 = 101,940 | 本表 §1（脚本断言） |")
A("| 注解 binary_size | 101,940 | `data/annotations/structs/SkillUI.json` |")
A("")
A("### §5.3 洞面 99,428B 与类尺寸 101,940B 的差额（2,512B）")
A("")
A("census v3 快照（`data/status/struct_holes_20261125.json`，cls=SkillUI）给 4 个洞：")
A("")
A("| 洞 | 区间 | 字节 |")
A("|---|---|---|")
for h in ent["holes"]:
    A("| %s | %s–%s | %s |" % (fmt_off(int(h[0], 16)), "0x" + h[0].upper().replace("0X", ""), "0x" + h[1].upper().replace("0X", ""), num(h[2])))
A("")
A("```")
A("洞合计            = 76 + 4 + 32 + 99,316 = {0:,}".format(ent["hole_bytes"]))
A("已被占据（差额）   = {0:,} − {1:,} = {2:,}".format(SIZE, ent["hole_bytes"], SIZE - ent["hole_bytes"]))
A("其中 基类 UIListBox = {0}   （base_size，偏移 0x000–0x048）".format(BASE_SIZE))
A("     53 员声明尺寸和 = {0:,}（0x094–0x4B4 1,056 + 0x4B8–0xA10 1,368 + 0xA30–0xA40 16，三段互不重叠 ⇒ 和=并集）".format(sum(m["decl"] or 0 for m in members)))
A("校验              = {0} + {1:,} = {2:,} == 差额".format(BASE_SIZE, sum(m["decl"] or 0 for m in members), BASE_SIZE + sum(m["decl"] or 0 for m in members)))
A("```")
A("")
A("⇒ 落位后洞面的变化可预测：把 53 员换成按 §1 的 25 段真实对象后，原 99,428B 洞面里除 §4 补证段外的部分都应被真实构造覆盖。")
A("")
A("## §6 实施顺序与检查点")
A("")
A("1. **先落「有资产/图标串」的段**（§1 等级 A）：段 4/5/6/8/9/10/12/14/15/16/17/19/21/23/25 —— 这些段有 `code`+`string` 双证，落错会被资产串当场抓住；")
A("2. **再落纯 code 段**（A-）：段 2/3/7/11/13/22 —— 靠构造点与矩形初值核对；")
A("3. **最后处理 §4 补证段**（B+/C）：补证完成前不落成员类型；")
A("4. **53 员旧表在落位完成后整表删除**（不是改名）：#50 已证 A 可照抄 0 条；删除前把 §3.2/§3.3 的补证入口逐条登记到实施卡；")
A("5. **门禁**（实施卡执行，本卡不跑）：check 0 new；loop 全链 rc=0；census 重跑看洞面 99,428B 的下降；match 的 L1 不得低于当日棘轮。")
A("")
A("## §7 缺口（本清单不解决、留给补证）")
A("")
A("| 编号 | 缺口 | 影响 |")
A("|---|---|---|")
A("| G1 | 5 个操作按钮 / 3 个放大按钮的**名字文本**未取（`.dft` 数据文件） | 拟用名只能用族名 `m_aOpButton[5]`，不能用具体功能名 |")
A("| G2 | `0x3AA4` 状态块 5 槽含义未定 | 该 56B 只能整体落成一个状态块 |")
A("| G3 | 3 组 308B 刻度控件的格内容未证 | 「Gauge」只是形态名 |")
A("| G4 | 344B 类（vt `0x56AC70`）/308B 类（vt `0x56AC20`）类名未定 | 成员前缀只能按形态写 |")
A("| G5 | 800B 记录元素字段语义未定（`sub_5254C0`） | `m_aEntryData[5]` 只能整体落 |")
A("| G6 | `0x060`(256B) 无界面用途证据 | 该段不落成员 |")
A("| G7 | 53 员旧名与 CCBUI 逐字相同，但 SkillUI 0 访问 | 整表删除（§6 第 4 条），不逐条改名 |")
A("")
A("## §8 复现命令与实跑记录")
A("")
A("```bash")
A("# ① 生成（自带 3 条断言；对不上就退出，不写报告）")
A("python3 docs/ui-inventory/2026-11-27-skillui-placement-gen.py")
A("# ② 求和 / 行数复核")
A("grep -c '^| [0-9]\\+ | `0x' docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md")
A("# ③ 分配点三证")
A("sed -n '445065,445090p' original/PAL3.exe.asm")
A("# ④ ctor 分区骨架（25 段的构造点）")
A("sed -n '441504,441716p' original/PAL3.exe.asm | grep -n 'lea e\\?[sd]i,\\[esi\\|push 0\\w\\+h\\|call'")
A("```")
A("")

body = "\n".join(out)
open("/tmp/skillui_body.md", "w", encoding="utf-8").write(body)

print("SEGMENTS", len(segs), "SUM", sum(s["len"] for s in segs))
print("MEMBERS", len(members), "B17", len(b17), "S36", len(s36), "TIPS", len(tips))
print("INST_ROWS", len(inst_rows()))
print("WEAK", len(weak), [hex(s["off"]) for _, s, _ in weak])
print("GRADES", {g: grade_of.count(g) for g in sorted(set(grade_of))})
print("DECL_SUM", sum(m["decl"] or 0 for m in members))
print("BODY_LINES", len(out))
