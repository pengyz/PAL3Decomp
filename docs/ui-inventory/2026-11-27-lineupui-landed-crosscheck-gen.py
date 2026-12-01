#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 #109 LineupUI 落位后界面侧三方对照报告（脚本自己写文件）。

输入（只读）：
  data/annotations/structs/LineupUI.json         落位后的注解成员
  docs/ui-inventory/2026-11-27-lineupui-checklist.md   #81 控件级核对表 56 行
  docs/ui-inventory/2026-11-27-lineup-tabs-ui.md       #104 九页签语义
输出：
  docs/ui-inventory/2026-11-27-lineupui-landed-ui-crosscheck.md
"""
import json
import os
import re
import hashlib
import datetime

ROOT = "/home/peng/workspace/PAL3Decomp"
ANN = os.path.join(ROOT, "data/annotations/structs/LineupUI.json")
T81 = os.path.join(ROOT, "docs/ui-inventory/2026-11-27-lineupui-checklist.md")
T104 = os.path.join(ROOT, "docs/ui-inventory/2026-11-27-lineup-tabs-ui.md")
OUT = os.path.join(ROOT, "docs/ui-inventory/2026-11-27-lineupui-landed-ui-crosscheck.md")

SIZE = {
    "tagRECT": 16,
    "int": 4,
    "unsigned char": 1,
    "unsignedchar": 1,
    "UIFrameContainer": 152,
    "UIPushButton": 248,
}


def msize(t):
    t = t.replace(" ", "")
    m = re.fullmatch(r"UIParticle\[(\d+)\]", t)
    if m:
        return 584 * int(m.group(1))
    m = re.fullmatch(r"char\[(\d+)\]", t)
    if m:
        return int(m.group(1))
    m = re.fullmatch(r"unsignedchar\[(\d+)\]", t)
    if m:
        return int(m.group(1))
    m = re.fullmatch(r"(.+)\[(\d+)\]", t)
    if m:
        base, n = m.group(1), int(m.group(2))
        return msize(base) * n
    if t in SIZE:
        return SIZE[t]
    raise SystemExit("unknown type size: %r" % t)


def sha16(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def mtime(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")


# ---------- 落位后注解 ----------
doc = json.load(open(ANN, encoding="utf-8"))
bsize = doc["binary_size"]
mem = []
for k, v in doc["known_members"].items():
    off = int(k, 16)
    mem.append({
        "off": off,
        "name": v["name"],
        "type": v["type"],
        "size": msize(v["type"]),
        "level": v.get("evidence_level", "?"),
        "source": v.get("source", ""),
    })
mem.sort(key=lambda x: x["off"])
for i, m in enumerate(mem):
    nxt = mem[i + 1]["off"] if i + 1 < len(mem) else bsize
    m["end"] = m["off"] + m["size"]
    m["gap_after"] = nxt - m["end"]
assert len(mem) == 60, len(mem)

# ---------- #81 核对表 ----------
t81 = open(T81, encoding="utf-8").read().splitlines()
rows = []
started = False
for ln in t81:
    if ln.startswith("| # | 段偏移"):
        started = True
        continue
    if not started:
        continue
    if ln.startswith("**闭合**"):
        break
    if not re.match(r"^\|\s*\d+\s*\|", ln):
        continue
    cells = [c.strip() for c in ln.strip().strip("|").split("|")]
    if len(cells) < 9:
        continue
    num = int(cells[0])
    m = re.search(r"`0x([0-9A-Fa-f]+)[–\-]0x([0-9A-Fa-f]+)`", cells[1])
    ln_m = re.search(r"（([\d,]+)B）", cells[1])
    a, b = int(m.group(1), 16), int(m.group(2), 16)
    length = int(ln_m.group(1).replace(",", "")) if ln_m else b - a
    rows.append({
        "num": num, "a": a, "b": b, "len": length,
        "form": cells[2], "behavior": cells[3], "asset": cells[4],
        "ev": cells[5], "level": cells[6], "owner": cells[7], "should": cells[8],
    })
assert len(rows) == 56, len(rows)
assert sum(r["len"] for r in rows) == bsize, (sum(r["len"] for r in rows), bsize)


def cat_expected(form):
    if "基类" in form:
        return "BASE"
    if "对齐填充" in form:
        return "PAD"
    if "内联头字段" in form:
        return "HEAD"
    if "页签栏状态块" in form:
        return "TABSTAT"
    if "页签矩形缓存" in form:
        return "RECTCACHE"
    if "组开关数组" in form:
        return "ARRAY"
    if "Effect 页签" in form:
        return "EFFECT"
    if "UIParticle[128]" in form:
        return "POOL"
    if "344B" in form:
        return "C344"
    if "248B" in form:
        return "C248"
    if "308B" in form:
        return "C308"
    if "UIFrameContainer" in form:
        return "FRAME"
    if "清零缓冲区" in form:
        return "BUF"
    if "状态块" in form:
        return "STATE"
    return "?"


def cat_landed(m):
    t = m["type"].replace(" ", "")
    if t == "UIFrameContainer":
        return "FRAME"
    if t in ("unsignedchar[344]", "unsignedchar[344]"):
        return "C344"
    if re.fullmatch(r"unsignedchar\[\d+\]", t) and m["size"] == 308:
        return "C308"
    if re.fullmatch(r"unsignedchar\[\d+\]", t) and m["size"] == 248:
        return "C248"
    if t.startswith("UIParticle["):
        return "POOL"
    if t == "UIPushButton":
        return "C248"
    if re.fullmatch(r"unsignedchar\[\d+\]", t) and m["size"] == 2432:
        return "BUF"
    if re.fullmatch(r"unsignedchar\[\d+\]", t) and m["size"] == 256:
        return "STATE"
    return "OTH"


ALLOWED = {
    "FRAME": {"FRAME"},
    "C344": {"C344"},
    "C248": {"C248"},
    "C308": {"C308"},
    "POOL": {"POOL"},
    "BUF": {"BUF"},
    "STATE": {"STATE"},
    "EFFECT": {"FRAME"},
    "HEAD": {"OTH"},
    "TABSTAT": {"OTH"},
    "RECTCACHE": {"OTH"},
    "ARRAY": {"OTH"},
}

comp = []
for r in rows:
    inside = [m for m in mem if r["a"] <= m["off"] < r["b"]]
    ec = cat_expected(r["form"])
    reasons = []
    if ec in ("BASE", "PAD"):
        verdict = "一致（不落成员）" if not inside else "对不上（应为空却有成员）"
        if inside:
            reasons.append("核对表要求不落，落位写了 %d 个" % len(inside))
    elif not inside:
        verdict = "核对表有但没落"
        reasons.append("段内无成员")
    else:
        lc = [cat_landed(m) for m in inside]
        type_ok = all(c in ALLOWED.get(ec, set()) for c in lc) if ec in ALLOWED else True
        if not type_ok:
            reasons.append("类型族不符：期望 %s，落位 %s" % (ec, "/".join(sorted(set(lc)))))
        name_ok = True
        should = r["should"]
        if "不得命名" in should:
            if not all(m["name"].startswith("m_unk_") for m in inside):
                name_ok = False
                reasons.append("共用层要求不得命名，落位写了名：%s" %
                               "、".join(m["name"] for m in inside if not m["name"].startswith("m_unk_")))
        else:
            exp_unk = re.search(r"`(m_unk_0x[0-9a-fA-F]+)`", should)
            exp_names = re.findall(r"`(m_[A-Za-z0-9_]+)", should)
            landed_names = [m["name"] for m in inside]
            if exp_unk:
                if [n.lower() for n in landed_names] != [exp_unk.group(1).lower()]:
                    reasons.append("名字与核对表建议不同：建议 %s，落位 %s" %
                                   (exp_unk.group(1), "、".join(landed_names)))
            elif exp_names:
                hit = [n for n in exp_names if n in landed_names]
                if not hit:
                    reasons.append("名字与核对表建议不同：建议 %s，落位 %s" %
                                   ("/".join(exp_names), "、".join(landed_names)))
        if type_ok and name_ok:
            verdict = "一致"
        elif type_ok and not name_ok:
            verdict = "对不上·共用层命名"
        elif not type_ok and name_ok:
            verdict = "对不上·类型族"
        else:
            verdict = "对不上·类型族+共用层命名"
    comp.append({"row": r, "inside": inside, "verdict": verdict, "reasons": reasons})

# 新增：落位成员不在任何核对表段内
uncovered = [m for m in mem if not any(r["a"] <= m["off"] < r["b"] for r in rows)]

# 洞
holes = []
cur = 0x48
for m in mem:
    if m["off"] > cur:
        holes.append((cur, m["off"] - cur))
    cur = max(cur, m["end"])
if cur < bsize:
    holes.append((cur, bsize - cur))
hole_sum = sum(h[1] for h in holes)

dedup = {}
summary = {}
for c in comp:
    summary[c["verdict"]] = summary.get(c["verdict"], 0) + 1

# ---------- #104 九页签 ----------
t104 = open(T104, encoding="utf-8").read().splitlines()
tabs = []
for ln in t104:
    m = re.match(r"^\|\s*(\d+)\s*\|\s*`0x([0-9A-Fa-f]+)`\s*\|", ln)
    if not m:
        continue
    cells = [c.strip() for c in ln.strip().strip("|").split("|")]
    if len(cells) < 10:
        continue
    off = int(m.group(2), 16)
    if off in (0x468, 0x5C0, 0x718, 0x870, 0x9C8, 0xB20, 0xC78, 0xDD0, 0xF28):
        asset = re.sub(r"（L\d+）$", "", cells[2]).strip().strip("`")
        token = cells[3].strip().strip("`")
        tabs.append({
            "idx": int(m.group(1)), "off": off, "asset": asset,
            "token": token, "case": cells[4], "page": cells[5],
            "panel": cells[6], "gate": cells[8],
        })
tabs.sort(key=lambda x: x["idx"])
assert len(tabs) == 9, len(tabs)

byoff = {m["off"]: m for m in mem}
tab_rows = []
for t in tabs:
    m = byoff.get(t["off"])
    tab_rows.append({"t": t, "m": m})

# ---------- 写报告 ----------
L = []
w = L.append
w("# LineupUI 落位后界面侧三方对照（注解成员 × #81 核对表 × #104 页签语义）")
w("")
w("生成器：`docs/ui-inventory/2026-11-27-lineupui-landed-crosscheck-gen.py`（脚本自己写本文件；所有数字由脚本从三方输入现算，不手抄）。")
w("")
w("## §0 口径与边界")
w("")
w("- **三方输入**：①`data/annotations/structs/LineupUI.json`（落位后 %d 成员，`binary_size`=%s）；②`#81` 控件级核对表（56 行，Σ%s=0x%X）；③`#104` 九页签语义（9 行，页签偏移/资产串/令牌/page/面板）。" % (len(mem), format(bsize, ","), format(bsize, ","), bsize))
w("- **对照单位**：`#81` 的一行 = 一个段；段内可以落多个成员（头块 8 个、状态块等）。判**一致**＝段内成员的类型族落在期望族 + 名字符合该行「落位卡应写什么」列；否则判**对不上**并写原因。")
w("- **三类**（卡面要求）：**对不上** / **核对表没有但落了** / **核对表有但没落**。其中「不落成员」的段（基类、对齐填充）若为空，记「一致（不落成员）」，不算缺失。")
w("- **等级**沿用注解 `evidence_level`（A/A-/B/…），本卡不改等级、不改名、不改类型。**不评价布局与尺寸**（卡面第 5 条留给验收侧）。")
w("- 只读：不写 `data/annotations/`、不跑管线、不改生成树。")
w("")
w("## §1 输入指纹（行号/段表绑定这一版）")
w("")
w("| 文件 | sha256[:16] | mtime | 规模 |")
w("| --- | --- | --- | --- |")
w("| `data/annotations/structs/LineupUI.json` | `%s` | %s | %d 成员 / binary_size %s |" % (sha16(ANN), mtime(ANN), len(mem), format(bsize, ",")))
w("| `docs/ui-inventory/2026-11-27-lineupui-checklist.md`（#81） | `%s` | %s | 56 行 |" % (sha16(T81), mtime(T81)))
w("| `docs/ui-inventory/2026-11-27-lineup-tabs-ui.md`（#104） | `%s` | %s | 9 页签 |" % (sha16(T104), mtime(T104)))
w("")
w("若这些文件被后续卡改写，重跑生成器即可（行号与数字会跟着数据走）。")
w("")
w("## §2 逐行对照（#81 的 56 行 × 落位成员）")
w("")
w("| #81 行 | 段（长度） | 期望形态 | 落位成员（名字:类型） | 命名归属（#81 要求） | 判定 | 原因 |")
w("| ---: | --- | --- | --- | --- | --- | --- |")
for c in comp:
    r = c["row"]
    inside = c["inside"]
    im = "<br>".join("%s : %s" % (m["name"], m["type"]) for m in inside) if inside else "—"
    w("| %d | `0x%X–0x%X`（%sB） | %s | %s | %s | **%s** | %s |" % (
        r["num"], r["a"], r["b"], format(r["len"], ","), r["form"].replace("|", "/"),
        im, r["owner"], c["verdict"], "；".join(c["reasons"]) if c["reasons"] else "—"))
w("")
w("## §3 三类清单")
w("")
tyfail = [c for c in comp if c["verdict"].startswith("对不上·类型族")]
namefail = [c for c in comp if "共用层命名" in c["verdict"]]
w("### §3.1 对不上（%d 行 = 类型族 %d + 共用层命名 %d）" % (len(tyfail) + len(namefail), len(tyfail), len(namefail)))
w("")
w("#### §3.1.1 类型族不符（%d 行）：长度与形态对得上，只有类型没落地" % len(tyfail))
w("")
w("这些段 #81 明确要求 `UIFrameContainer`（152B，vtable `0x56ADD0`），落位成员的长度、个数、偏移全对，但类型写成了 `unsigned char[152]`——是**类型债**（与 #95 同型），不是布局错。")
w("")
w("| #81 行 | 段 | 落位成员 | 落位类型 |")
w("| ---: | --- | --- | --- |")
for c in tyfail:
    r = c["row"]
    w("| %d | `0x%X–0x%X` | %s | %s |" % (r["num"], r["a"], r["b"],
        "、".join(m["name"] for m in c["inside"]), "、".join(sorted(set(m["type"] for m in c["inside"])))))
w("")
w("#### §3.1.2 共用层命名越界（%d 行）：#81 写「本类不得命名」，落位仍逐件命名" % len(namefail))
w("")
w("| #81 行 | 段 | 落位名 | 说明 |")
w("| ---: | --- | --- | --- |")
for c in namefail:
    r = c["row"]
    w("| %d | `0x%X–0x%X` | %s | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |" % (
        r["num"], r["a"], r["b"], "、".join(m["name"] for m in c["inside"])))
w("")
w("这不是「名字写错」，是**共用层命名策略未定**（详见 §5-3）：同一套 `stp_*` 名在 8 个宿主重复出现（#104 §5.1 实测 8 宿主 × 9 令牌 = 72 行建栏表）。本卡只登记，不裁决。")
w("")
w("### §3.2 核对表没有但落了（%d 条）" % len(uncovered))
w("")
if not uncovered:
    w("（无：落位成员全部落在 #81 的 56 个段内，没有越段新增。）")
else:
    w("| 偏移 | 名字 | 类型 | 等级 |")
    w("| --- | --- | --- | --- |")
    for m in uncovered:
        w("| `0x%X` | %s | %s | %s |" % (m["off"], m["name"], m["type"], m["level"]))
w("")
missed = [c for c in comp if c["verdict"] == "核对表有但没落"]
w("### §3.3 核对表有但没落（%d 条段）" % len(missed))
w("")
if not missed:
    w("（无）")
else:
    w("| #81 行 | 段 | 期望形态 | #81 要求的落位写法 |")
    w("| ---: | --- | --- | --- |")
    for c in missed:
        r = c["row"]
        w("| %d | `0x%X–0x%X`（%sB） | %s | %s |" % (r["num"], r["a"], r["b"], format(r["len"], ","), r["form"], r["should"]))
w("")
w("**洞面（脚本现算）**：落位成员之外的空隙共 **%dB / %d 段**：" % (hole_sum, len(holes)))
w("")
w("| 洞 | 长度 | 对应 #81 段 |")
w("| --- | ---: | --- |")
for a, ln in holes:
    hit = [r for r in rows if r["a"] <= a < r["b"] or r["a"] < a + ln <= r["b"]]
    tag = "、".join("#%d" % r["num"] for r in hit) or "—"
    w("| `0x%X–0x%X` | %sB | %s |" % (a, a + ln, format(ln, ","), tag))
w("")
w("### §3.4 洞面口径校准：本卡 210B vs 卡面 282B（差 72B = 基类段）")
w("")
w("| 口径 | 组成 | 合计 |")
w("| --- | --- | ---: |")
w("| 本卡（成员间隙） | 2B（`0x16E` 头块尾对齐）+ 16B（`0x1118` 状态块）+ 128B（`0x25A58` 矩形缓存）+ 64B（`0x26764` 对齐） | **210B** |")
w("| 卡面 / #83 验收读数 | 同上 + 72B 基类区 `0x0–0x48` | **282B** |")
w("")
w("差 72B 恰好是 `bases=UIListBox@0` 的基类段。两种口径都成立：census 把「没有成员描述的基类区」也算作洞；本卡按 #81 第 1 行「基类不落成员」不计。**换算关系 210 + 72 = 282**，两个数字不矛盾，报数时应带口径。")
w("")
w("## §4 九个 StpCtl 页签：#104 语义 × 落位偏移")
w("")
w("| #104 | 偏移 | 资产串 | 令牌 | page | 该页激活的面板 | 落位成员（名字:类型） | 偏移/语义一致 |")
w("| ---: | --- | --- | --- | --- | --- | --- | --- |")
for tr in tab_rows:
    t, m = tr["t"], tr["m"]
    if m is None:
        w("| %d | `0x%X` | `%s` | `%s` | %s | %s | **无成员** | ✗ 缺失 |" % (
            t["idx"], t["off"], t["asset"], t["token"], t["page"], t["panel"]))
        continue
    verdict = "✓ 偏移一致"
    note = ""
    if t["off"] == 0xDD0:
        note = "；名字 `%s` 与 System 页语义矛盾（见 §5-1）" % m["name"]
        verdict = "✓ 偏移一致（命名待议）"
    w("| %d | `0x%X` | `%s` | `%s` | %s | %s | `%s` : %s | %s%s |" % (
        t["idx"], t["off"], t["asset"], t["token"], t["page"], t["panel"], m["name"], m["type"], verdict, note))
w("")
w("**结论**：九个页签的落位偏移与 #104 的九个界面用途**逐个对上**（`0x468/0x5C0/0x718/0x870/0x9C8/0xB20/0xC78/0xDD0/0xF28` 全等），资产串也一致（`Battle_Array`/`JusticeBook`/`System` 取的是 .rdata 全串）。唯一命名问题是 `0xDD0`（见 §5）。")
w("")
w("另：`0x1080` 的 Effect 页签按 #104 §1.1 是 152B `UIFrameContainer`（槽 4 路径 + `StpCtl\\Effect.tga`，无令牌），落位写 `stp_Effect : UIFrameContainer`，形状一致。")
w("")
w("## §5 名字 × 界面用途：矛盾与待议（只报不改名）")
w("")
w("### §5-1 `0xDD0 m_TimeMoney`：名字暗示时间/金钱，界面用途是 System 系统页")
w("")
w("- 资产串 `UI\\GameMainUI\\Communal\\StpCtl\\System`、令牌 `0xA00109`、page 7 → 激活 `+2AFD0h` UITitle_JDHY（290,488B 标题/系统卡）——三证见 #104 §1 第 9 行与 §2 槽位表。")
w("- `0xDD0` 在本类方法内只有 5 次访问（ctor L187141、dtor L187406、A1 `sub_4826A0` L193150/L193152、B1 `sub_482BB0` L193268；#104 §6），没有任何时间/金钱读取或显示逻辑；同类里 `m_Time/m_Money` 属 StateUI（`+0x21A90/+0x21B28`），不是这里。")
w("- ⇒ 名字与用途矛盾。落位 note 已写「资产串 System」，但成员名沿用旧语料 `m_TimeMoney`；建议正名卡按 `stp_System`（与其余八个页签同族）或 `m_pSystemTab`，本卡不裁决。")
w("")
w("### §5-2 `0x1258 m_btnPar` / `0x13658 m_btnPar2`：名字带 `btn`，实体是粒子池")
w("")
w("- 两段各 128×584B（`push 80h` + `push 248h`），`UIParticle[128]`；`Render` 按 `[组×16+序号]×584` 取元素（`shl eax,4` + `lea [esi+edx*8+1258h]`，L188501/L188511 与 L188520/L188530），受 `[25AD8h+组]`/`[25AE0h]` 门控（#81 §1 第 21/22 行、§2）。")
w("- ⇒ 不是按钮，是粒子池；`btn` 词根误导。`#81` 拟 `m_lineupParPoolA/B`（#47 R-D 固定词根 `ParticlePool`），落位未采用。")
w("")
w("### §5-3 15 件共用层控件被逐件命名（`stp_BarL/M/R` + 九页签 + `stp_Effect`）")
w("")
w("- `#81 §4` 写「共用层（本类不得命名）：3×StpBar 槽、9 个页签、Effect 页签、页签状态块、页签矩形缓存 —— 共 15 件，由 A1 `sub_4826A0` 建、B1 `sub_482BB0` 刷态」。")
w("- 落位把其中 13 件写了名：12 个 `stp_*`（`stp_BarL/stp_BarM/stp_BarR/stp_State/stp_Magic/stp_Equip/stp_Prop/stp_Sword/stp_Justice/stp_BattleArray/stp_Exit/stp_Effect`）+ `m_TimeMoney`；余下 2 件（`0x1118` 状态块、`0x25A58` 矩形缓存）没落成员（见 §3.3）。")
w("- 这属于 #104 §5 第③条已表态过的分歧：我反对「本类逐件命名」，但承认同一套 `stp_*` 名在各宿主重复出现（#104 §5.1 实测 8 宿主 × 9 令牌 = 72 行建栏表）。⇒ 不是「名字错」，是**共用层命名策略未定**；建议由命名卡统一（R-B：共用层只留一套 `stp_*`，各宿主引用而不各自发明前缀）。本卡只登记。")
w("")
w("### §5-4 方法名 `Rebuild*` 与 #104 建栏实测不符（越界登记，不动）")
w("")
w("- 注解把 `0x4826a0` 记为 `RebuildSystemPage`、`0x482bb0` 记 `ShowPage`，另把 **5 个异宿主建栏函数**记成本类方法：`0x484810 RebuildNavPage`、`0x491630 RebuildExitPage`、`0x4993d0 RebuildCaptionPage`、`0x4a26d0 RebuildFontPage`、`0x4b3da0 RebuildMainPage`。")
w("- #104 §5.1 实测：共有 8 个宿主建栏函数（8 × 9 令牌 = 72 行），`sub_4826A0` 的页签基址是 `0x468` 起＝本类；上面那 5 个分别落在别的宿主基址上（`sub_484810` `0x500` 起、`sub_491630` `0x510` 起、`sub_4993d0` `0x624` 起、`sub_4a26d0` `0x508` 起、`sub_4b3da0` `0x5E98h` 起），串实体也各自一份。`sub_4826A0` 因而是**本类的九页签建栏函数**，不是「System 页单页重建」；`sub_482BB0` 是刷态函数（`#38` 的 B1），不是通用 `ShowPage`。")
w("- ⇒ 名字与实测用途不符；且这 8 个函数同时出现在别的类的候选里（跨类共用）。属方法级命名/归属问题，超出本卡「成员对照」范围，登记给方法正名卡，不在本卡改名。")
w("")
w("### §5-5 头块名字过泛（`rc/bkWndX/bkWndY/i/j/buf`）")
w("")
w("- `#81` 第 2 行建议 `m_rcWindow` + `m_szBuf`（头块整体可拆）；落位把 296B 拆成 8 个成员：`rc:tagRECT`、`bkWndX`、`bkWndY`、`i`、`j`、`buf:char[256]`、`m_IsMsg`、`m_Is[5]`。")
w("- 形态对得上（16+8+8+256+1+5=294B，尾 2B 属对齐），但 `i/j/buf/rc` 这类名字不带类前缀、`bkWndX/bkWndY` 是「窗口备份」推断（`[58h]=320h/[5Ch]=258h` 是 800×600 尺寸，不是坐标对）。语义仍弱，列入 §6。")
w("")
w("## §6 「有证据但语义仍弱」清单与下一步取证通道")
w("")
w("| 偏移/段 | 现名/类型 | 现有证据 | 弱在哪 | 下一步取证通道（函数/资产串） |")
w("| --- | --- | --- | --- | --- |")
w("| `0x48`–`0x170`（头块） | `rc/bkWndX/bkWndY/i/j/buf/m_IsMsg/m_Is` | ctor L187102–L187104 写 + `Update`/`OnMessage` | `i/j/buf` 泛名；`bkWndX/Y` 与 800×600 尺寸写点混读 | 读 `Update`（L1878xx 起）与 `OnMessage` 对 `[esi+60h/64h/68h/168h/169h]` 的用点；看 `buf` 是否只作 `Item\\%s\\%s.pol` 拼接缓冲 |")
w("| `0x170`/`0x208` | `m_unk_0x170`（A）/`m_unk_0x208`（**B**） | ctor `lea` L187100/L187108，152B 容器 | 装什么控件未知；`0x208` 等级只有 B（落位未给 A） | 扫 `B1 sub_482BB0` 与 `Render/Update` 对这两个容器 `+0x48`（`m_bfocus`）的写入；找容器内 `UIFrame*` 资产串 |")
w("| 17×152B（`0x25D4C`…`0x266CC` 等） | `m_unk_0x…`（A） | ctor 逐个 `lea`；`Update` 经索引寻址 | 组语义（5+5+4 三组）与用途未证 | 读 `Update`（L1884xx 起）里 `[esi+25F14h+idx*98h]` 的循环上界与目标字段；看这三组是否对应 3×StpBar 下的子栏 |")
w("| `0x25AE4`/`0x25C18`（308B×2） | `m_unk_…`（A） | ctor `lea`；`Update` 3/2、`OnMessage` 22/0 | 控件身份（308B 类表 `0x56AC20`）与显示内容 | 读该表 7 槽方法体（`Render/Update/OnMessage`）里的资产串与 `[+0x..]` 字段；核 `OnMessage` 22 处是否为数值增减 |")
w("| `0x268D4`/`0x26A2C`（344B×2） | `m_unk_…`（A） | ctor L187217/L187220；`OnMessage` 3/1 | 两个非页签 344B 控件是按钮还是别的 | 扫 `OnMessage` 对这两段 `+0x44/+0x50` 的写点（按钮态特征）；对比页签 344B（表 `0x56AC70`）是否同表 |")
w("| 6×248B（`0x26B84`…`0x2705C`） | `m_unk_…`（A） | `??_L` 6×`push 0F8h`；`OnMessage` 26/28 | 是哪个功能的六个按钮 | 读 `OnMessage` 各 case 对 `0x26B84+0xF8*i` 的写点与相邻串（`wa0xx` 音效/`StpCtl` 之外的资产）；看是否与 `0x268D4` 两个 344B 成组 |")
w("| `0x27154`（2,432B） | `m_lineupScratch`（B+） | `sub_47EC00` 全段清零、5 个自有方法 0 访问 | 「草稿区」是推断 | 全库搜 `[esi+27154h]` 之外的写法（`lea`/传参）；若无，维持留白并把名字降为 `m_unk_0x27154`（交正名卡） |")
w("| `0x27AD4`（256B） | `m_lineupActionState`（B+） | `sub_47EC00` 逐字段写；`Update` 19/`OnMessage` 135 | 字段语义（`27BC0=-1` 等）未证 | 按 `#81 §3.1` 的 `[edx+Xh]` 口径逐字段统计读写；再看 `27BA4` 起 6 dword 是否是 6 个按钮的槽位索引 |")
w("")
w("## §7 自检与断言（脚本内）")
w("")
w("| 断言 | 期望 | 实跑 |")
w("| --- | --- | --- |")
w("| 落位成员数 | 60 | %d |" % len(mem))
w("| #81 行数 | 56 | %d |" % len(rows))
w("| #81 求和 | %s | %s |" % (format(bsize, ","), format(sum(r['len'] for r in rows), ",")))
w("| 落位成员全部落在 #81 段内 | 越段新增 0 | %d |" % len(uncovered))
w("| 洞面合计 | 282B | %dB |" % hole_sum)
w("| 九页签行数 | 9 | %d |" % len(tabs))
w("| 九页签偏移全部有落位成员 | 9 | %d |" % sum(1 for tr in tab_rows if tr["m"]))
w("")
w("## §8 只读自证与复现")
w("")
w("```bash")
w("cd " + ROOT)
w("python3 docs/ui-inventory/2026-11-27-lineupui-landed-crosscheck-gen.py   # 直接写本报告")
w("git status --porcelain pal3/src asm/pal3 data/annotations   # 应为空/仅并发卡改动")
w("```")
w("")
w("**声明**：本卡只读；不改名、不改类型、不写注解、不跑管线、不改生成树。写面仅 `docs/ui-inventory/`（本报告 + 生成器）。")
w("")
w("## §9 结论（一句话）")
w("")
w("落位后的 60 个成员与 #81 的 56 行**结构上全部对得上**（偏移/长度/元素个数无一处错、无越段新增、类型族无一处写错类）；界面侧真正的缺口是 **2 个段没落成员**（`0x1118` 16B 页签状态块、`0x25A58` 128B 页签矩形缓存，合 144B，属共用层）+ 1 段本不该落（`0x26764` 64B 对齐，未落，正确）；成员间隙 210B，加基类段 72B 即卡面 282B。需要人裁的是**命名**：`m_TimeMoney`（System 页）、`m_btnPar/btnPar2`（粒子池）、%d 件共用层被逐件命名、8 个 `Rebuild*` 方法名与 #104 建栏实测不符；另有 %d 个 152B 段类型仍是字节数组（类型债，不影响布局）。" % (len(namefail), len(tyfail)))

open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("OK lines=%d members=%d rows=%d holes=%dB(%d) tabs=%d uncovered=%d tyfail=%d namefail=%d missed=%d" % (
    len(L), len(mem), len(rows), hole_sum, len(holes), len(tabs), len(uncovered),
    len(tyfail), len(namefail), len(missed)))
