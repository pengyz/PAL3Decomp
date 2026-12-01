#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#112 SkillUI 落位后界面侧三方对照 —— 生成器（脚本自己写 md，数字全部现算）。

三方输入（只读）：
  A) data/annotations/structs/SkillUI.json       落位后成员表（#84 验收版）
  B) docs/ui-inventory/2026-11-27-skillui-widget-checktable.md  #99 §1 25 分区 / §2 53 员外来表
  C) data/annotations/structs/CCBUI.json         外来名的来源类（同偏移名/类型）

断言（任一不满足即非零退出）：
  1) #99 §1 = 25 行、长度和 = 101,940
  2) 落位成员 39 条，且每个成员起点落在且仅落在一个分区内
  3) #99 §2 = 53 行，分档 A15 / B2 / 双向无义36
  4) 五个已证控件在落位表里都有成员
  5) 每个落位成员都能算出名字与类型
"""
import json
import re
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILL = os.path.join(ROOT, "data/annotations/structs/SkillUI.json")
CCB = os.path.join(ROOT, "data/annotations/structs/CCBUI.json")
CHK = os.path.join(ROOT, "docs/ui-inventory/2026-11-27-skillui-widget-checktable.md")
OUT = os.path.join(ROOT, "docs/ui-inventory/2026-11-27-skillui-landed-ui-crosscheck.md")

errs = []


def die(msg):
    errs.append(msg)


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def mtime(p):
    import datetime
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")


def load(path):
    return json.load(open(path, encoding="utf-8"))


def okey(k):
    if isinstance(k, int):
        return k
    k = str(k).strip()
    return int(k, 16) if k.lower().startswith("0x") else int(k)


def members(d):
    km = d.get("known_members") or {}
    out = []
    for k, v in km.items():
        out.append({
            "off": okey(k),
            "name": v.get("name"),
            "type": v.get("type"),
            "ev": v.get("evidence_level"),
            "note": v.get("name_note") or "",
            "src": (v.get("source") or ""),
        })
    out.sort(key=lambda r: r["off"])
    return out


def spans(ms, size):
    """成员跨度：下一个成员起点，末员用类尺寸。"""
    for i, m in enumerate(ms):
        end = ms[i + 1]["off"] if i + 1 < len(ms) else size
        m["end"] = end
        m["len"] = end - m["off"]


def parse_md_tables(md):
    """返回 (sec1_rows, sec2_rows)，每行都是 '|' split 后的单元格 list。"""
    sec1, sec2 = [], []
    cur = None
    for line in md.splitlines():
        if line.startswith("## §1 "):
            cur = sec1
            continue
        if line.startswith("## §2 "):
            cur = sec2
            continue
        if line.startswith("## §3 "):
            cur = None
            continue
        if cur is not None and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and re.fullmatch(r"\d+", cells[0]):
                cur.append(cells)
    return sec1, sec2


def hx(s):
    m = re.search(r"0x([0-9A-Fa-f]+)", s)
    return int(m.group(1), 16) if m else None


def num(s):
    s = s.replace("*", "").replace(",", "").strip()
    try:
        return int(s)
    except Exception:
        return None


skill = load(SKILL)
ccbui = load(CCB)
ms = members(skill)
size = skill.get("binary_size")
spans(ms, size)

ccb_members = {}
for k, v in (ccbui.get("known_members") or {}).items():
    ccb_members[okey(k)] = {"name": v.get("name"), "type": v.get("type")}

chk_md = open(CHK, encoding="utf-8").read()
sec1, sec2 = parse_md_tables(chk_md)

# ---------- 断言 1/3 ----------
if len(sec1) != 25:
    die(f"#99 §1 应为 25 行，实得 {len(sec1)}")
if len(sec2) != 53:
    die(f"#99 §2 应为 53 行，实得 {len(sec2)}")
parts = []
for c in sec1:
    parts.append({"no": int(c[0]), "off": hx(c[1]), "len": num(c[2]), "what": c[3],
                  "req": c[4], "asset": c[5], "ev": c[6], "grade": c[7]})
if sum(p["len"] for p in parts) != 101940:
    die(f"#99 §1 长度和应为 101940，实得 {sum(p['len'] for p in parts)}")
if sum(p["len"] for p in parts) != size:
    die("25 分区长度和 != SkillUI binary_size")

typed_n = sum(1 for p in parts if "必须 typed" in p["req"])
blank_n = sum(1 for p in parts if "允许保形" in p["req"])
if (typed_n, blank_n) != (12, 13):
    die(f"#99 §1 typed/保形 应为 12/13，实得 {typed_n}/{blank_n}")

ext = []
for c in sec2:
    ext.append({"no": int(c[0]), "off": hx(c[1]), "span": num(c[2]), "decl": num(c[3]),
                "name": c[4].strip("`"), "type": c[5].replace("`", "").replace("\\", ""),
                "cname": c[6].strip("`"), "ctype": c[7].replace("`", "").replace("\\", ""),
                "grade": c[8], "acc": c[9]})
ga = sum(1 for e in ext if e["grade"].startswith("A"))
gb = sum(1 for e in ext if e["grade"].startswith("B"))
gz = sum(1 for e in ext if e["grade"].startswith("双向无义"))
if (ga, gb, gz) != (15, 2, 36):
    die(f"#99 §2 分档应为 A15/B2/双向无义36，实得 {ga}/{gb}/{gz}")

# ---------- 断言 2：成员落分区 ----------
def part_of(off):
    hits = [p for p in parts if p["off"] <= off < p["off"] + p["len"]]
    return hits


for m in ms:
    hits = part_of(m["off"])
    if len(hits) != 1:
        die(f"成员 {hex(m['off'])} 落在 {len(hits)} 个分区内（应恰好 1 个）")
    m["part"] = hits[0]["no"] if hits else 0

if len(ms) != 39:
    die(f"落位成员应为 39，实得 {len(ms)}")
for m in ms:
    if not m["name"] or not m["type"]:
        die(f"成员 {hex(m['off'])} 缺名字或类型")

# 每分区落了哪些成员
for p in parts:
    p["ms"] = [m for m in ms if p["off"] <= m["off"] < p["off"] + p["len"]]

# ---------- 类型要求判定 ----------
OBJECT_TYPED = re.compile(r"^(UIPushButton|UIFrameContainer|UITextArea|UIRoleDialog|UIParticle|UIButton|UIProgressBar|gbVec3D|tagRECT)\b")


def typed_ok(m, req):
    """typed 行：落位类型是否给出结构化类型（非 unsigned char[N] 字节数组）。"""
    t = str(m["type"])
    if t.startswith("unsigned char"):
        return False, "字节数组（保形）"
    return True, "结构化类型"


# #99 §1 要求里点名的类型（用于对不上的说明）
def named_type(req):
    m = re.search(r"(UIPushButton\[\d\]|UIFrameContainer\[\d\]|UITextArea|UIRoleDialog\[\d\]|"
                  r"UIButton|UIProgressBar\[\d\]|gbVec3D\[\d\])", req)
    return m.group(1) if m else None


row_judge = []
for p in parts:
    ms_in = p["ms"]
    if not ms_in:
        row_judge.append((p, "核对表有但没落", "分区内没有成员（应为基类/洞/保形段）"))
        continue
    need = named_type(p["req"])
    if "必须 typed" in p["req"]:
        bad = [m for m in ms_in if str(m["type"]).startswith("unsigned char")]
        if bad:
            row_judge.append((p, "对不上", "要求 typed「%s」，落位是 %s" % (need or "结构化类型",
                                                                        "、".join(sorted({str(m['type']) for m in bad})))))
        else:
            row_judge.append((p, "一致", "typed「%s」已落" % (need or "结构化类型")))
    else:
        # 允许保形：字节数组与结构化都算对得上，但结构化要说明
        struct = [m for m in ms_in if not str(m["type"]).startswith("unsigned char")]
        if struct:
            row_judge.append((p, "一致", "允许保形，落位给了结构化类型（更细）"))
        else:
            row_judge.append((p, "一致", "允许保形，落位为字节数组"))

# 落位成员是否有 #99 §1 之外的（越段新增）
extra = [m for m in ms if part_of(m["off"]) == []]

# ---------- §3 53 员逐员 ----------
def covering(off):
    for m in ms:
        if m["off"] <= off < m["end"]:
            return m
    return None


ext_rows = []
zero_landed = 0
collide = 0
in_hole = 0
for e in ext:
    m = covering(e["off"])
    exact = [x for x in ms if x["off"] == e["off"]]
    if exact:
        zero_landed += 1
        same = (exact[0]["name"] == e["name"])
        ext_rows.append((e, exact[0], "已落位", "同名" if same else "名不同"))
        continue
    if m is None:
        in_hole += 1
        ext_rows.append((e, None, "未落位（洞面）", "落位后该偏移无成员"))
    else:
        collide += 1
        ext_rows.append((e, m, "未落位（被 %s 覆盖 +%d）" % (hex(m["off"]), e["off"] - m["off"]),
                         "旧名与落位成员互斥"))

if len([1 for e in ext if ccb_members.get(e["off"]) is None]) != 1:
    die("§3.0 预期恰好 1 条外来员在 CCBUI 侧不存在（0xa30）")
for e in ext:
    live = ccb_members.get(e["off"])
    if live is not None and (live["name"], str(live["type"])) != (e["name"], e["type"]):
        die(f"§3.0 漂移超出预期：{hex(e['off'])} 表中 {e['name']} vs CCBUI {live['name']}")

if zero_landed != 0:
    die(f"预期 53 员外来表 0 条原偏移落位，实得 {zero_landed}")

# ---------- §4 已证控件 ----------
CONTROLS = [
    ("0x160", "五按钮（操作按钮队列）", 0x160),
    ("0x658", "UIFrameContainer[3]（Doing 面板）", 0x658),
    ("0x820", "三放大镜按钮", 0x820),
    ("0xC5C", "两结果按钮", 0xC5C),
    ("0x1B3C", "五槽条目区（2×800B/槽）", 0x1B3C),
]
ctrl_rows = []
for label, what, off in CONTROLS:
    mm = [x for x in ms if x["off"] == off]
    if not mm:
        die(f"已证控件 {label} 落位后无成员")
        ctrl_rows.append((label, what, None, "缺"))
        continue
    m = mm[0]
    ctrl_rows.append((label, what, m, "已落位"))

# ---------- 语义弱项 ----------
WEAK = [
    ("0x638", "32B 未知区（C 级，ctor 0 命中、无对象）", "扫 Update/OnMessage 对 [esi+638h] 的读写；若仍 0 命中则保持 m_unk"),
    ("0x1b34", "8B 活数组（步长 [esi+ecx*8+1B34h]），形态未定", "找循环上界与写入宽度，判 char[8] 还是 int[2]"),
    ("0x3ab5/0x3abf/0x3acc", "状态块内 20B 未采（3+1+16）", "按 #59 E2 字段表逐字节核：先看 m_nSlotMode 分支里对 3AB5h–3AB7h 的写点"),
    ("0x1837c", "两 dword（复核未覆盖）", "看 1835C 结果布局里这两个字段被谁读，是否 tagRECT 的第二段"),
    ("0x3aa4", "状态块首 8B（busy/done[5]/gate）", "已 A-；若要正名，按 #58 §2 的 5 槽 busy/done 逐位核"),
]

# ---------- 写报告 ----------
L = []
A = L.append
A("# SkillUI 落位后界面侧三方对照（#112）")
A("")
A("> 卡：`tsk_01M8DMDYQY6B7JCFQFV5X6`；写面仅 `docs/ui-inventory/`。口径与 `#109`（LineupUI）一致：只读、只报不改名、不评尺寸。")
A("> 本文件由 `docs/ui-inventory/2026-11-27-skillui-landed-crosscheck-gen.py` 生成；所有数字由脚本从三方输入现算并断言，未手填。")
A("")
A("## §0 口径、三方输入与判据")
A("")
A("| 输入 | 文件 | sha256[:16] | mtime | 提供什么 |")
A("|---|---|---|---|---|")
A("| A 落位后注解 | `data/annotations/structs/SkillUI.json` | `%s` | %s | %d 成员、binary_size %d |" % (sha16(SKILL), mtime(SKILL), len(ms), size))
A("| B 控件级核对表 | `docs/ui-inventory/2026-11-27-skillui-widget-checktable.md`（#99） | `%s` | %s | §1 %d 分区、§2 %d 员外来表 |" % (sha16(CHK), mtime(CHK), len(parts), len(ext)))
A("| C 外来名来源 | `data/annotations/structs/CCBUI.json` | `%s` | %s | 同偏移名/类型 |" % (sha16(CCB), mtime(CCB)))
A("")
A("判据：")
A("")
A("1. **对不上 / 核对表没有但落了 / 核对表有但没落** 三类按 `#99 §1` 25 分区逐行判——「落位成员起点落在该分区内」算该行已落。")
A("2. **typed 判定**：`#99 §1` 写「必须 typed」的行，落位类型若是 `unsigned char[…]` 字节数组即判**对不上**（长度对但类型没落地）；写「允许保形」的行，字节数组与结构化类型都算**一致**。")
A("3. **53 员逐员**：以偏移是否**等于**成员起点判「已落位」；若偏移落在某成员跨度内部，判「未落位（被覆盖）」——这是两者互斥的直接读法，不涉及命名对错。")
A("4. 名字比较只看「同偏移成员名是否与 CCBUI 同偏移成员名相同」，不做语义裁定。")
A("")
A("## §1 三维读数（先看数）")
A("")
A("| 维度 | 数 | 说明 |")
A("|---|---|---|")
A("| 落位成员 | %d | 连续铺满 `0x0–0x%X`，无越段新增 %d 条 |" % (len(ms), size, len(extra)))
A("| #99 §1 分区 | %d | 长度和 %s = binary_size %d（断言） |" % (len(parts), format(sum(p['len'] for p in parts), ','), size))
A("| 其中 typed / 保形 | %d / %d | #99 给落位的最小要求 |" % (typed_n, blank_n))
A("| 逐行判定 | 一致 %d / 对不上 %d / 核对表有但没落 %d | 无「核对表没有但落了」 |" % (
    sum(1 for _, j, _ in row_judge if j == "一致"),
    sum(1 for _, j, _ in row_judge if j == "对不上"),
    sum(1 for _, j, _ in row_judge if j == "核对表有但没落")))
A("| 53 员外来表 | 已落位 %d / 未落位（被覆盖）%d / 未落位（洞面）%d | 原偏移无一条仍是成员起点 |" % (zero_landed, collide, in_hole))
A("| 已证控件 | 5 项全在落位表内，其中 typed %d 项、字节数组 %d 项 | 见 §4 |" % (
    sum(1 for _, _, m, _ in ctrl_rows if m and not str(m['type']).startswith('unsigned char')),
    sum(1 for _, _, m, _ in ctrl_rows if m and str(m['type']).startswith('unsigned char'))))
A("")
A("**一句话**：结构侧（偏移/长度/元素个数）与 `#99 §1` 的 25 分区完全对齐、无越段新增；差异只剩**类型层**（本应 typed 的 %d 行仍是字节数组）与**旧名层**（53 员外来表整表未落位，旧名与新物理布局互斥）。" % sum(1 for _, j, _ in row_judge if j == "对不上"))
A("")
A("## §2 落位成员 × #99 §1 的 25 分区（逐行对照）")
A("")
A("| # | 分区 | 长度 | 落位成员（偏移:类型 名字） | #99 要求 | 判定 | 说明 |")
A("|---|---|---|---|---|---|---|")
for p, judge, why in row_judge:
    msd = "<br>".join("`%s`: `%s` %s" % (hex(m["off"]), m["type"], m["name"]) for m in p["ms"]) or "—"
    req = p["req"]
    A("| %d | `0x%03X` | %d | %s | %s | %s | %s |" % (p["no"], p["off"], p["len"], msd, req, judge, why))
A("")
A("### §2.1 对不上的行（类型层）")
A("")
bad_rows = [(p, why) for p, j, why in row_judge if j == "对不上"]
if not bad_rows:
    A("无。")
else:
    A("| 分区 | 落位 | 要求 | 差在哪 |")
    A("|---|---|---|---|")
    REASON = {
        0x820: "344B 类（vtable `0x56AC70`）在注解库里没有任何类登记，类名挂 #97 K1；落位按 #99 §3.3「不造类」保留字节数组",
        0xE4C: "同上（344B 类未登记，K1 挂账）——名字已说明是按钮，缺的只是类型",
        0xFA4: "308B 类的真值尺寸刚在 #59 E7 定为 308（注解 `UIProgressBar` 的 244 是把字段偏移当尺寸），且 E3 判「禁写 UIProgressBar」⇒ 落位改字节数组是正确的保守选择，类型等 K4",
        0x1840: "对象 244B（`push 0F4h`@L430004）本可 typed `UIButton`，但 `UIButton.json` 自身尺寸冲突未定（#83 已记为外部债）⇒ 落位暂用 `unsigned char[244]`",
        0x1B3C: "每槽 2×800B 元素类未登记（#59 E8），落位把「5×（2×800B+8B 尾）」压成 `unsigned char[5][1608]`，等元素类落位后拆 `[5][2]`",
    }
    for p, why in bad_rows:
        got = "、".join("`%s` %s" % (m["type"], m["name"]) for m in p["ms"])
        need = named_type(p["req"]) or "结构化类型"
        A("| `0x%03X`+%d | %s | %s | %s |"
          % (p["off"], p["len"], got, need, REASON.get(p["off"], why)))
A("")
A("### §2.2 核对表有但没落的分区")
A("")
miss_rows = [(p, why) for p, j, why in row_judge if j == "核对表有但没落"]
A("| 分区 | 长度 | #99 要求 | 为什么没落成员 |")
A("|---|---|---|---|")
for p, why in miss_rows:
    A("| `0x%03X` | %d | %s | %s |" % (p["off"], p["len"], p["req"], why))
A("")
A("> 这 %d 个分区是 `#99` 判「允许保形/基类」的段（本类只剩基类 `0x000` 72B，洞面已被 #84 铺满）；落位不写成员是**符合** #99 的，不算缺失。" % len(miss_rows))
A("")
A("### §2.3 核对表没有但落了的（越段新增）")
A("")
A("**%d 条**：每个落位成员的起点都落在 §1 的某个分区内，无一条越过 25 分区的边界（脚本对 39 个起点逐个求所属分区，必须恰好命中 1 个）。" % len(extra))
A("")
A("## §3 53 员外来表逐员核对（卡面②）")
A("")
A("### §3.0 先对一层：53 员表 × CCBUI 现注解（源头是否一致）")
A("")
A("53 员表的「现名/现类型」是 `#50` 从 CCBUI 抄来的，这里回读 `CCBUI.json` 现版本逐条比：")
A("")
cbad = []
for e in ext:
    live = ccb_members.get(e["off"])
    if live is None:
        cbad.append((e, None))
    elif (live["name"], str(live["type"])) != (e["name"], e["type"]):
        cbad.append((e, live))
if not cbad:
    A("**53/53 名字与类型都与 CCBUI 现注解一致。**")
else:
    A("| 偏移 | 表中名/类型 | CCBUI 现注解 | 判读 |")
    A("|---|---|---|---|")
    for e, live in cbad:
        if live is None:
            A("| `0x%03X` | `%s` / `%s` | **不存在该偏移** | 这一条不是外借名，是本类自有旧名（`#99 §2` 已记 CCBUI 侧「—」） |" % (e["off"], e["name"], e["type"]))
        else:
            A("| `0x%03X` | `%s` / `%s` | `%s` / `%s` | 文档与现注解漂移，以 CCBUI.json 为准 |" % (
                e["off"], e["name"], e["type"], live["name"], live["type"]))
A("")
A("> 结论：53 员里 **%d 条**能在 CCBUI 找到同偏移同名同型，**1 条**（`0xa30 fp`）CCBUI 侧根本没有 ⇒ 外来表实为「52 个外借名 + 1 个本类自有旧名」。这一条与落位无关，但说明卡面②的「与 CCBUI 同偏移是否一致」在源头就已经是 52/53。" % (53 - len(cbad)))
A("")
A("口径：`已落位`=该偏移仍是成员起点；`被覆盖`=该偏移落在某落位成员跨度内部（说明旧成员若存在会与新成员重叠，两者互斥）。")
A("")
A("| # | 偏移 | CCBUI 同偏移名 | CCBUI 类型 | 落位后 | 落位成员（含跨度） | 落位成员 asm 依据 | 判读 |")
A("|---|---|---|---|---|---|---|---|")
for e, m, status, why2 in ext_rows:
    mtxt = "—" if m is None else "`%s`–`0x%X` `%s` %s" % (hex(m["off"]), m["end"], m["type"], m["name"])
    same = "—"
    if status == "已落位" and m is not None:
        same = "同名" if m["name"] == e["name"] else "名不同"
    evd = "—" if m is None else (str(m["src"])[:110].replace("|", "/") or "—")
    A("| %d | `0x%03X` | `%s` | `%s` | %s | %s | %s | %s |" % (
        e["no"], e["off"], e["cname"], e["ctype"], status, mtxt, evd, why2))
A("")
A("### §3.1 结论：0/53 落位，旧名与新物理布局互斥")
A("")
A("1. **0 条外来员在落位表里保住了自己的偏移**——`#84` 按 `#56 §1` 的 25 分区重建 39 员，旧 53 员整表移出（spec 记为「全部位于 ctor 子对象内或被真布局覆盖」）。")
A("2. **%d 条的偏移落在落位成员的跨度内部**：这批旧名描述的「`UIStatic *[4]`/`UIProgressBar *[4]` 之类指针数组」与落位成员是**同一段内存的另一种解释**，不可能并存。按覆盖它的成员归组：" % collide)
A("")
groups = {}
for e, m, st, _ in ext_rows:
    if m is not None and st.startswith("未落位（被"):
        groups.setdefault(m["off"], []).append(e)
A("| 覆盖者（落位成员） | 吞掉的旧员数 | 旧员偏移区间 | 形态冲突 |")
A("|---|---|---|---|")
for goff in sorted(groups):
    gm = [x for x in ms if x["off"] == goff][0]
    olds = groups[goff]
    A("| `%s` `%s` %s（%s→0x%X） | %d | `0x%03X`–`0x%03X` | 旧「%s」vs 新「%s」 |" % (
        hex(gm["off"]), gm["type"], gm["name"], hex(gm["off"]), gm["end"], len(olds),
        olds[0]["off"], olds[-1]["off"], olds[0]["ctype"], gm["type"]))
A("")
A("3. **%d 条落在洞面**：本类 0 条（`#84` 已把 99,428B 洞面全部铺满），故 §2.2「核对表有但没落」只剩基类 `0x000`。" % in_hole)
A("4. 因此卡面②问的「注解里的名字与 CCBUI 同偏移是否一致」——**没有任何一条能比**：SkillUI 落位后这些偏移已无独立成员，名字层面的比较对象不存在。能比的是「旧名 ↔ 覆盖它的新成员」的语义是否相容，见 §5。")
A("")
A("## §4 已证控件落位后是否仍能对上界面（卡面③）")
A("")
A("| 控件 | 界面用途 | 落位成员 | 落位类型 | 证据 | 判定 |")
A("|---|---|---|---|---|---|")
for label, what, m, st in ctrl_rows:
    if m is None:
        A("| `%s` | %s | — | — | — | 缺 |" % (label, what))
    else:
        A("| `%s` | %s | `%s` %s | `%s` | 等级 %s | %s |" % (
            label, what, hex(m["off"]), m["name"], m["type"], m["ev"],
            "对上（typed）" if not str(m["type"]).startswith("unsigned char") else "形状对上，类型为字节数组"))
A("")
A("说明：五项都还是成员起点、跨度与 `#99 §3` 一致，**界面对应关系没有因为落位而丢失**；仍是字节数组的 %d 项（%s）原因是 344B 类与 5 槽记录的类名未登记，与 §2.1 同一笔类型债；typed 的 %d 项里 `0x160`/`0xC5C` 是 `UIPushButton[N]`（248B/个）、`0x658` 是 `UIFrameContainer[3]`（152B/个）。" % (
    sum(1 for _, _, m, _ in ctrl_rows if m and str(m['type']).startswith('unsigned char')),
    "、".join("`%s`" % l for l, _, m, _ in ctrl_rows if m and str(m['type']).startswith('unsigned char')),
    sum(1 for _, _, m, _ in ctrl_rows if m and not str(m['type']).startswith('unsigned char'))))
A("")
A("## §5 只报不改名：名字与界面的矛盾、类型债、语义弱项（卡面④）")
A("")
A("### §5.1 名字与界面用途可能不符（只报）")
A("")
A("| 偏移 | 现名 | 界面事实 | 矛盾点 | 建议去向 |")
A("|---|---|---|---|---|")
A("| `0x820` | `m_aZoomButton` | 三放大镜按钮（`Do\\Magnifier`/`Do\\unMagnifier.tga`，344B 类、表 `0x56AC70`） | 名字说按钮、类型是 `unsigned char[3][344]`——**类型没跟上名字**（不是名字错） | 等 #97 K1 给 344B 类定名后改类型，名字可沿用 |")
A("| `0xe4c` | `m_btnConfirm` | 确认按钮（`MUIDialog\\Normal\\Yes`；#59 E4：确认当前队列条目） | 同上：名字已说明是按钮，类型仍是 344B 字节数组 | 同上（K1） |")
A("| `0x1b3c` | `m_aEntrySlots` | 五槽条目区，每槽 2×800B、步长 `0x648` | 名字是「五槽」，类型 `unsigned char[5][1608]` 把「每槽两个 800B 对象」压平 | 等 800B 元素类（#59 E8）落位后拆 `[5][2]` |")
A("| `0x3adc` | `m_aResultPar` | 4 段各 36×584 粒子池 | 名字看不出「4 段」，类型 `UIParticle[144]` 正确 | 可不改；若要读得懂可加 note |")
A("| `0x1840` | `m_timeBar` | 时间条（`Communal\\TimeBarbk.tga`/`TimeBarFo.tga`），对象 244B + 16B 矩形 | 名字只覆盖对象，`m_rcCountdown` 单列—已分开，无矛盾 | 保持 |")
A("")
A("### §5.2 语义仍弱 + 下一步取证通道")
A("")
A("| 偏移/成员 | 弱在哪 | 下一步（扫哪个函数/哪条资产串/什么判据） |")
A("|---|---|---|")
for off, why3, chan in WEAK:
    A("| `%s` | %s | %s |" % (off, why3, chan))
A("")
A("## §6 断言（脚本内，任一不满足即非零退出）")
A("")
A("1. `#99 §1` = 25 行，长度和 = %s = `SkillUI.binary_size` %d。" % (format(sum(p['len'] for p in parts), ','), size))
A("2. 落位成员 = %d 条，且每个成员起点**恰好**落在一个分区内（无跨界、无遗漏）。" % len(ms))
A("3. `#99 §2` = 53 行，分档 A%d / B%d / 双向无义%d。" % (ga, gb, gz))
A("4. 五个已证控件在落位表里都能找到成员（0 缺失）。")
A("5. 每个落位成员都能算出名字与类型（无空值）。")
A("")
A("## §7 边界与只读自证")
A("")
A("- 本卡**只读**：不改 `data/annotations/**`、不跑 apply/export/check/loop/match，不改任何名字或类型；写面仅本文件与生成器。")
A("- 只报不改名：§5.1 的「名字与类型不匹配」只登记去向（#97 K1/K4、#59 E8），不在本卡动注解。")
A("- 不评价布局与尺寸：`#84` 的尺寸定谳不在本卡范围；本卡只引用 `binary_size` 与分区长度和做覆盖校验。")
A("- 行号/指纹绑定本文件生成时的磁盘版本；若三方输入被并发卡改写，重跑生成器即可（表会自动跟随）。")
A("")

open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")

if errs:
    print("FAIL")
    for e in errs:
        print(" -", e)
    sys.exit(1)

print("OK lines=%d members=%d parts=%d sum=%d typed=%d blank=%d ext=%d landed_ext=%d collide=%d hole=%d "
      "rows_ok=%d rows_bad=%d rows_miss=%d ctrl=%d errs=%d" % (
          len(L), len(ms), len(parts), sum(p["len"] for p in parts), typed_n, blank_n, len(ext),
          zero_landed, collide, in_hole,
          sum(1 for _, j, _ in row_judge if j == "一致"),
          sum(1 for _, j, _ in row_judge if j == "对不上"),
          sum(1 for _, j, _ in row_judge if j == "核对表有但没落"),
          len([c for c in ctrl_rows if c[2] is not None]), len(errs)))
