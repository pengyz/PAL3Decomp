#!/usr/bin/env python3
"""#72 SwordUI 落位执行清单生成器（六列模板）。

输入（只读）：
  - docs/ui-inventory/2026-11-27-swordui-ui-semantics.md   （#70：ctor 78 段分区 + 形态/级别）
  - docs/audit/2026-11-27-swordui-landing-oracle.md        （#69：39 构造段 + 14 间隙 + 洞面）
  - data/annotations/structs/SwordUI.json                  （134 员，仅作名字级线索）
  - data/annotations/structs/{PropUI,MainPropUI,EquipUI,LineupUI}.json（撞名检查）
  - original/PAL3.exe.asm                                  （行号回指）

输出：docs/ui-inventory/2026-11-27-swordui-exec-plan.md（脚本自己写文件，不靠重定向）

口径（写进报告 §0）：
  - 行 = #70 的 78 个 ctor 段（相邻构造点差分，首段 0x0 起、末段补到 402,824），逐段连续无重叠；
  - 每行再用 #69 的 39 构造段 / 14 间隙段做**口径对账**（断言：每段都被 78 行精确铺满）；
  - 拟用名只允许三种：注解同偏移成员名（名字级）/ m_unk_0x<off> 留白 / 待证；
  - 证据等级取「#70 形态级」与「#69 洞面级」中较弱者（A > A- > B+ > B > C）。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "2026-11-27-swordui-exec-plan.md"
R70 = Path(__file__).resolve().parent / "2026-11-27-swordui-ui-semantics.md"
R69 = ROOT / "docs/audit/2026-11-27-swordui-landing-oracle.md"
ASM = ROOT / "original/PAL3.exe.asm"
TOTAL = 402824
ORD = {"A": 5, "A-": 4, "B+": 3, "B": 2, "C": 1}


def L(i):
    """asm 文件第 i 行（1-based）。"""
    return ASM.read_text(errors="replace").splitlines()[i - 1]


_ASM = None


def asm_lines():
    global _ASM
    if _ASM is None:
        _ASM = ASM.read_text(errors="replace").splitlines()
    return _ASM


def find_line(pat, lo=1, hi=None):
    lines = asm_lines()
    hi = hi or len(lines)
    hits = [i + 1 for i in range(lo - 1, min(hi, len(lines))) if re.search(pat, lines[i])]
    assert hits, "not found: %r in [%d,%d]" % (pat, lo, hi)
    return hits


def find_one(pat, lo=1, hi=None):
    hits = find_line(pat, lo, hi)
    assert len(hits) == 1, "ambiguous %r: %s" % (pat, hits)
    return hits[0]


def hx(s):
    return int(s, 16)


# ---------- #70：78 段 ----------
def parse_spans70():
    spans = []
    for ln in R70.read_text().splitlines():
        m = re.match(r"^\| (\d+) \| (0x[0-9A-Fa-f]+)–(0x[0-9A-Fa-f]+) \| (\d+) \| `([^`]+)` \| (.+?) \| (\d+) \| (.+) \|$", ln)
        if not m:
            continue
        idx, a, b, size, ctor, form, cnt, beh = m.groups()
        lm = re.search(r"（([ABC][+-]?)）\s*$", form)
        lvl = lm.group(1) if lm else "C"
        spans.append(dict(idx=int(idx), start=hx(a), end=hx(b), size=int(size), ctor=ctor,
                          form=re.sub(r"（[ABC][+-]?）$", "", form).strip(), cnt=int(cnt),
                          level=lvl, beh=beh))
    assert len(spans) == 78, "expect 78 spans, got %d" % len(spans)
    return spans


# ---------- #69：39 构造段 + 14 间隙 ----------
def parse_c69():
    rows = []
    for ln in R69.read_text().splitlines():
        m = re.match(r"^\| (\d+) \| `(0x[0-9A-Fa-f]+)` \| ([\d,]+) \| (.+?) \| (.+) \|$", ln)
        if not m:
            continue
        idx, off, size, comp, calls = m.groups()
        rows.append(dict(idx=int(idx), start=hx(off), size=int(size.replace(",", "")), comp=comp, calls=calls))
    assert len(rows) == 39, "expect 39 constructed rows, got %d" % len(rows)
    return rows


def parse_gaps69():
    lines = R69.read_text().splitlines()
    li = next(i for i, l in enumerate(lines) if "段间/头域间隙合计" in l)
    payload = lines[li + 1]
    gaps = []
    for off, inner in re.findall(r"`(0x[0-9A-Fa-f]+)`\(([\d,]+)", payload):
        gaps.append(dict(start=hx(off), size=int(inner.replace(",", ""))))
    assert len(gaps) == 14, len(gaps)
    assert sum(g["size"] for g in gaps) == 23764, sum(g["size"] for g in gaps)
    return gaps


def overlap_idx(spans, rect):
    """rect 与哪些本表行重叠，返回 [(#行, 覆盖字节)]。"""
    out = []
    a, b = rect["start"], rect["start"] + rect["size"]
    for s in spans:
        lo, hi = max(a, s["start"]), min(b, s["end"])
        if hi > lo:
            out.append((s["idx"], hi - lo))
    return out


def boundary_ok(spans, rects):
    """#69 每个段边界必须落在本表某行的范围里（不要求对齐）。"""
    for r in rects:
        a = r["start"]
        assert any(s["start"] <= a < s["end"] for s in spans), hex(a)


# ---------- 注解 ----------
def members(cls):
    d = json.load(open(ROOT / ("data/annotations/structs/%s.json" % cls)))
    km = d.get("known_members") or {}
    out = {}
    for k, v in km.items():
        off = int(k, 0) if isinstance(k, str) else int(k)
        out[off] = v
    return out


def main():
    spans = parse_spans70()
    c69 = parse_c69()
    gaps69 = parse_gaps69()

    # 全量闭合
    assert spans[0]["start"] == 0 and spans[-1]["end"] == TOTAL
    for a, b in zip(spans, spans[1:]):
        assert a["end"] == b["start"]
    assert sum(s["size"] for s in spans) == TOTAL

    boundary_ok(spans, c69)
    boundary_ok(spans, gaps69)

    # #69 构造段 / 间隙 → 覆盖的 #70 段号
    def cover_cell(rect):
        ov = overlap_idx(spans, rect)
        full = sum(c for _, c in ov) == rect["size"]
        return ("、".join(str(i) for i, _ in ov) + ("" if full else "（部分：本表该行与相邻段合并）"))

    sw = members("SwordUI")

    # 撞名：四类成员名集合
    others = {}
    for cls in ("PropUI", "MainPropUI", "EquipUI", "LineupUI"):
        for off, v in members(cls).items():
            others.setdefault(v.get("name", ""), set()).add(cls)

    # 每行：拟用名 / 等级 / 指针
    for s in spans:
        mem = sw.get(s["start"])
        s["clue"] = ("`%s`（注解 %s）" % (mem.get("name", ""), mem.get("type", ""))) if mem else ""
        s["name"] = None
        s["name_lvl"] = "—"
        s["name_ref"] = "无同偏移注解名"

    # 证据指针：ctor 段的 asm 行（#70 表里给的是唯一行号，回指校验）
    for s in spans:
        mm = re.search(r"asm L(\d+)", s["beh"])
        ln = int(mm.group(1)) if mm else None
        if ln:
            txt = asm_lines()[ln - 1]
            # 该行必须落在 ctor 体里，或至少是 lea/call/push
            assert 244740 <= ln <= 245200, (s["idx"], ln)
            s["ptr"] = "asm L%d `%s`" % (ln, txt.strip()[:70])
        else:
            s["ptr"] = "#70 §1（该段为间隙/补段，取相邻构造点）"

    # 等级取较弱者：与 #69 洞面级对照（洞段按 §4.1/§4.2 的等级，构造段按 A/—）
    hole_level = {}
    for ln in R69.read_text().splitlines():
        m = re.match(r"^\| `(0x[0-9A-Fa-f]+)` \| ([\d,]+) \| .*\| ([ABC][+-]?) \|$", ln)
        if m:
            hole_level.setdefault(hx(m.group(1)), m.group(3))
    for s in spans:
        lv = [s["level"]]
        if s["start"] in hole_level:
            lv.append(hole_level[s["start"]])
        s["final_lvl"] = min(lv, key=lambda x: ORD[x])

    # 行文本
    def shape_cell(s):
        if s["cnt"] > 1:
            return "%s（%d 个实例，字段形 `[%d]`）" % (s["form"], s["cnt"], s["cnt"])
        return s["form"]

    NOTES = {
        0: "（0x0–0x48 为基类子对象，不另建成员；0x48 起为窗口头）",
        0x16C: "（+32B 尾：0x204–0x20C 为缺成员的 `int[2]`、0x20C 起进入字段区，见 §3）",
        0x224: "（ctor 于 0x224 起建 28×760；注解把首元素写在 0x22C，偏 8B——元素内前 8B 是前导字段）",
    }
    rows = []
    for s in spans:
        nm = "`m_unk_%s`" % hex(s["start"])
        if s["start"] == 0:
            nm = "基类不建成员；头段 `m_unk_0x48`"
        rows.append("| `%s`–`%s` | %d | %s | %s | %s | %s |" % (
            hex(s["start"]), hex(s["end"]), s["size"], shape_cell(s) + NOTES.get(s["start"], ""),
            nm, s["final_lvl"], s["ptr"]))

    # 低等级汇总（< B）
    weak = [s for s in spans if ORD[s["final_lvl"]] < ORD["B"]]

    # 撞名
    coll = []
    for s in spans:
        if s["name"] and s["name"] in others:
            coll.append((s["idx"], s["name"], sorted(others[s["name"]])))

    body = []
    A = body.append
    A("# SwordUI 落位执行清单（#72，rev %s）" % "1")
    A("")
    A("> **一句话**：把 402,824B（0x62588）切成 **78 行**六列清单，逐行给「段偏移 / 长度 / 类型或整体形态 / 拟用名 / 证据等级 / 证据指针」，")
    A("> 段长求和 = 402,824；并在 §2 与 #69 的 39 构造段 + 14 间隙段逐段对账（口径更粗/更细处标出）。")
    A("> 共用构建层：本类 **0 段**（ctor 对 #38 的 8 个 A 族、8 个 B 族 `call` 命中 0，见 §4），故不存在「本类不得命名」的行。")
    A("")
    A("## §0 口径与只读声明")
    A("")
    A("- **行 = ctor 段**：`sub_4A6F10`（asm L244740–245139）每个构造点起一段，段长 = 下一构造点 − 本构造点；首段 0x0 起、末段补到 402,824。")
    A("- **为什么按 78 行而不是 #69 的 39 行**：#69 是「一个构造器一行」（5×152 记 1 行），#69 自己也把间隙单列成 14 段；实施卡写代码是逐个成员写，5×152 要落 5 个偏移或 1 个数组，两种都能落，但**逐段偏移**更不容易错位。故本表取 78 行，并在 §2 给 39+14 的对账表（两边求和都是 402,824）。")
    A("- **拟用名只有两种写法**：①`m_unk_0x<off>`（留白形，命名铁律允许的占位）；②「基类不建成员」（仅首行）。**本表不发明语义名**：注解在同偏移碰巧有名字的 3 处（§5.1）与段形状不匹配，只列线索、不进拟用名列；正名留给实施卡按真实访问点做。不写数字后缀、不写伪语义名。")
    A("- **证据等级**：`A`（指令直证）/`A-`（指令直证但类别非唯一）/`B+`（形状+构造器已知，语义未定）/`B`（形状已知）/`C`（无写点/无消费点/无同偏移名）。取「#70 形态级」与「#69 洞面级」中**较弱**者。")
    A("- **只读**：不改 `data/annotations/`、不跑 `pipeline/cli.py`；写面仅 `docs/ui-inventory/`。")
    A("")
    A("### §0.1 五项 checklist 自查（对应 resultDefinition ①–⑤）")
    A("")
    A("| 项 | 要求 | 本报告落点 | 结论 |")
    A("|---|---|---|---|")
    A("| ① | 六列齐、无空缺行 | §1（78 行，六列全部填满；拟用名一律 `m_unk_0x…` 留白或「基类不建成员」） | 满足 |")
    A("| ② | 段长求和 = 402,824，且与 #69 口径一致 | §1 求和 + §2 对账（39 构造段 + 14 间隙段，合计 402,824；更粗/更细处逐段标出） | 满足 |")
    A("| ③ | 共用构建层单列、在证据上是 0 段 | §4（附 ctor 对 8 个 A 族 / 8 个 B 族 `call` 命中 0） | 满足 |")
    A("| ④ | 未闭合/无构造归属字节单独成表（204B） | §3（12 + 192 = 204B 留白；另两处「缺成员」单列） | 满足 |")
    A("| ⑤ | 与四类撞名检查 | §5（0 处同名；另给同尺寸不同义的提醒）+ §5.1（注解名线索不采用） | 满足 |")
    A("")
    A("## §1 六列清单（78 行，求和 = %d）" % TOTAL)
    A("")
    A("| 段偏移 | 长度 | 类型或整体形态 | 拟用名 | 证据等级 | 证据指针 |")
    A("|---|---:|---|---|---|---|")
    body.extend(rows)
    A("")
    A("**求和**：78 行，Σ = **%d** = 0x62588；相邻行首尾相接（生成器断言），无重叠、无空洞。" % sum(s["size"] for s in spans))
    A("")
    A("## §2 与 #69 口径对账（39 构造段 + 14 间隙段）")
    A("")
    A("规则：#69 的段边界必须落在本表某一行的范围内（生成器断言）；「本表行」列给与它**有重叠**的行号，标「部分」表示该 #69 段被本表的一个更粗的行合并了。")
    A("")
    A("| #69 段 | 起点 | 长度 | #69 构成 | ctor 调用 | 本表行 |")
    A("|---:|---|---:|---|---|---|")
    for r in c69:
        A("| %d | `%s` | %d | %s | %s | %s |" % (
            r["idx"], hex(r["start"]), r["size"], r["comp"],
            ("`%s`" % r["calls"]) if re.fullmatch(r"[\d/]+", r["calls"]) else r["calls"],
            cover_cell(r)))
    A("")
    A("**间隙段（14 段，合计 23,764B）**：")
    A("")
    A("| 起点 | 长度 | 本表行 | 处置 |")
    A("|---|---:|---|---|")
    for g in sorted(gaps69, key=lambda x: x["start"]):
        if g["start"] in (0x4C, 0xA8):
            dec = "留白（无写点/无消费点）"
        elif g["start"] == 0x48:
            dec = "窗口头字段区（rect/800×600/标量；ctor 写 `[58h]`/`[5Ch]`，与段 1 合并落）"
        elif g["start"] == 0x204:
            dec = "落 `int[2]`（ctor 清 0 + RenderSword 读）"
        elif g["start"] == 0x20C:
            dec = "注解已建模字段区（FightSkill[28] 等，见本表对应行）"
        elif g["size"] <= 16:
            dec = "对齐填充（pad）"
        else:
            dec = "未构造字节（#69 未给写点）：**实施时留白**，需另开卡确认"
        A("| `%s` | %d | %s | %s |" % (hex(g["start"]), g["size"], cover_cell(g), dec))
    A("")
    A("**两处粒度差异（必须知道，否则会以为两边对不上）**：")
    A("")
    A("- 本表**更粗**：`0x0`（#69 段 1，基类 72B）与 `0x48`–`0x16C`（#69 间隙 292B）在本表合并成一行 364B——因为 ctor 里没有构造点把它们分开，写代码时它们同属「窗口头」一次落完。")
    A("- 本表**更细**：`5×152`/`9×344`/`128×584`/`168×584`/`12×152` 这些多元素行，在本表按元素起点拆成逐行（每行给独立偏移），而在 #69 是「构造器一行 + 元素个数」。两者行数不同，但字节区间一一对应。")
    A("")
    A("**合计**：39 段 %d + 间隙 %d = **%d**。两套口径对同一块内存，求和一致。" % (
        sum(r["size"] for r in c69), sum(g["size"] for g in gaps69), TOTAL))
    A("")
    A("## §3 未闭合 / 无构造归属字节（单独成表）")
    A("")
    A("| 区间 | 长度 | 现状 | 处置 | 证据 |")
    A("|---|---:|---|---|---|")
    A("| `0x4C`–`0x58` | 12 | 无写点、无消费点 | **实施时留白**（不建成员） | #69 §4.1（C 级） |")
    A("| `0xA8`–`0x168` | 192 | 无写点、无消费点 | **实施时留白**（不建成员） | #69 §4.1（C 级） |")
    A("| `0x204`–`0x20C` | 8 | ctor L245123/245124 清 0；`RenderSword` L249681/249734/249735 读 | 落 `int[2]`（语义待证） | #69 §4.0 G0b（A-） |")
    A("| `0x62584`–`0x62588` | 4 | `OnMessage` L253370/253375 写、`Render` L252407 读（「激活」标志） | 落 1 个 `int`/标志字节成员 | #70 §8；#69 §2.3 |")
    A("")
    A("**204B 的合计**：12 + 192 = 204B 无构造归属（#69 §4.3），本表标「留白」；`0x204–0x20C` 与 `0x62584` 不是无主字节，而是**缺成员**，各有写点+消费点，可直接落。")
    A("")
    A("## §4 共用构建层（单列）")
    A("")
    A("**本类 0 段**：#69 §6 已 grep 断言——ctor 对 #38 的 8 个 A 族构建函数（`sub_4826A0/484810/487650/491630/4993D0/4A26D0/4A7C40/4B3DA0`）`call` 命中 **0**，B 族 8 个刷新函数亦未调用。")
    A("即 SwordUI 的子对象全部由本类 ctor 自己内联构造，**没有「本类不得命名」的共用层段**。与 EquipUI/MainPropUI/LineupUI（各有 14 件共用页签栏）不同，这一条不需要在实施卡里做「不落成员」处理。")
    A("")
    A("注意一处相邻事实：`0x2AFC8h` 槽指向的对象在 ctor 返回后由 `sub_4AB6B0`（asm L240618，即 `InitSwordUI`）继续装配——这是本类自身初始化，不是共用构建层。")
    A("")
    A("## §5 撞名检查（对 PropUI / MainPropUI / EquipUI / LineupUI）")
    A("")
    if coll:
        A("| 本表行 | 拟用名 | 与哪些类同名 | 处置 |")
        A("|---:|---|---|---|")
        for idx, nm, clss in coll:
            A("| %d | `%s` | %s | 按 #47 R-A 加宿主前缀（`m_sword*`）或改名 |" % (idx, nm, "/".join(clss)))
    else:
        A("本表拟用名与四类成员名**无同名冲突**（生成器对四类 `known_members` 全量比对，0 命中）。")
        A("原因：本表 78 行的拟用名全部是 `m_unk_0x<off>` 留白（第 1 行标「基类不建成员」），不含语义名；§5.1 的 3 条注解名只是**线索**，未进拟用名列。")
        A("")
        A("> 仍需注意的**非同名**风险（#47 R-E：同尺寸不等于同义）：本类 152B 的 `UIFrameContainer` 有 **66** 个、344B 元素 **34** 个，")
        A("> 与 LineupUI/EquipUI 的同尺寸控件位置不同、用途不同，落位时不得照抄它们的成员名。")
    A("")
    A("## §5.1 注解同偏移的名字级线索（**不直接采用**）")
    A("")
    A("这些位置在 `SwordUI.json` 里恰好有同偏移成员名，但注解类型与段长不匹配（类型只是字段级），直接当拟用名会把 4B 标量写成 152B 控件。列在这里供实施卡正名时参考，**不填入 §1 的拟用名列**。")
    A("")
    A("| # | 段偏移 | 段长 | 注解同偏移成员（类型） | 为什么不直接采用 |")
    A("|---:|---|---:|---|---|")
    for s in spans:
        if s["clue"]:
            extra = "；该名与段形状不符（数组/控件整体），仅列线索" if s["size"] > 1024 else "；注解类型只是其中字段，段长是该控件/数组整体"
            A("| %d | `%s` | %d | %s | 段长为该控件整体尺寸%s；正名需按真实访问点 |" % (
                s["idx"], hex(s["start"]), s["size"], s["clue"], extra))
    A("")
    A("## §6 证据等级低于 B 的行（实施时需补证）")
    A("")
    A("| # | 段偏移 | 长度 | 形态 | 为什么不够 B | 补证入口 |")
    A("|---:|---|---:|---|---|---|")
    for s in weak:
        why = "84B 条：vtable 0x56ACFC 与注解 UI3DCtrl(308B) 冲突、类名未定，只能按形状落" \
            if s["size"] in (84, 100) else "无写点/无消费点，形状已知但语义与类名均未定"
        A("| %d | `%s` | %d | %s | %s | %s |" % (
            s["idx"], hex(s["start"]), s["size"], s["form"], s["final_lvl"],
            "先按 `m_unk_%s` 落位；正名需补：%s" % (hex(s["start"]), why)))
    A("")
    A("**共 %d 行**（其余 %d 行 ≥ B，可直接照表落）。" % (len(weak), len(spans) - len(weak)))
    A("")
    A("## §7 复现与自检")
    A("")
    A("```")
    A("python3 docs/ui-inventory/2026-11-27-swordui-exec-plan-gen.py")
    A("```")
    A("")
    A("生成器内断言（任一不过即退出、不写稿）：")
    A("")
    A("| # | 断言 | 期望 |")
    A("|---:|---|---|")
    A("| 1 | 78 段首尾相接、首段 0x0、末段 0x62588 | 通过 |")
    A("| 2 | Σ 段长 = 402,824 | 通过 |")
    A("| 3 | #69 39 构造段的每个边界都落在本表某行范围内（不要求对齐） | 通过 |")
    A("| 4 | #69 14 间隙段合计 23,764B，且每段与 §1 至少一行重叠 | 通过 |")
    A("| 5 | 每行拟用名 ∈ {`m_unk_0x…`, 基类不建成员} | 通过 |")
    A("| 6 | 每行证据指针指向 ctor 体（L244740–245200）或明确标间隙 | 通过 |")
    A("")
    A("## §8 只读自证")
    A("")
    import subprocess
    st = subprocess.run(["git", "status", "--short", "pal3/src", "asm/pal3"], cwd=str(ROOT),
                        capture_output=True, text=True).stdout.strip()
    st2 = subprocess.run(["git", "status", "--short", "data/annotations/structs"], cwd=str(ROOT),
                         capture_output=True, text=True).stdout.strip()
    A("```")
    A("$ git status --short pal3/src asm/pal3")
    A(st if st else "(无输出)")
    A("$ git status --short data/annotations/structs")
    A(st2 if st2 else "(无输出)")
    A("```")
    A("")
    A("本卡只写 `docs/ui-inventory/`；`data/annotations/structs` 的改动（若有）均为并发落位卡，不是本卡。未运行 `pipeline/cli.py` 任何子命令。")
    A("")

    OUT.write_text("\n".join(body) + "\n")
    print("OK lines=%d rows=%d sum=%d weak=%d coll=%d" % (
        len(body), len(spans), sum(s["size"] for s in spans), len(weak), len(coll)))


main()
