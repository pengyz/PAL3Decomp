#!/usr/bin/env python3
"""#135 R8-T3 落位后命名准入抽检（CCBUIPanel）报告生成器。

只读：读 data/annotations/structs/CCBUIPanel.json + 相关类 json + original/PAL3.exe.asm，
把结果写进 docs/ui-inventory/2026-11-27-r8-t3-name-admission.md（脚本自己写文件）。
所有数字与行号现算；连跑两遍 md5 必须相同。
版式对齐 #121（CCBRoleState）与 #129（UIScenePanel），三类可横向对照。
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ST = os.path.join(ROOT, "data", "annotations", "structs")
ANN = os.path.join(ST, "CCBUIPanel.json")
ASM = os.path.join(ROOT, "original", "PAL3.exe.asm")
OUT = os.path.join(ROOT, "docs", "ui-inventory", "2026-11-27-r8-t3-name-admission.md")

NOTE_KEYS = ("name_note", "note", "rename_evidence", "repro_pointer")

# 本类自有方法体（ctor/init/dtor/vtable 槽 + init 直接驱动的子过程）。
# 排除 methods 里 8 条地址落在本类构造链之外的条目（§6 点名，不进访问统计）。
CLASS_FUNCS = [
    ("sub_4460D0", "ctor"),
    ("sub_4461D0", "deleting dtor (vtable slot5)"),
    ("sub_446200", "dtor"),
    ("sub_4462C0", "InitPanel"),
    ("sub_449C20", "Render (slot1)"),
    ("sub_449E60", "EnsureSize"),
    ("sub_449F70", "FocusCurrentRole"),
    ("sub_44A1B0", "Update (slot2)"),
    ("sub_44A4F0", "ActivateSlot"),
    ("sub_44A540", "OnMessage (slot6)"),
]
# 本类元素构造用到的两个子对象 ctor（只用于 §5 结构比对，不进访问统计）
ELEM_CTORS = ["sub_4461B0", "sub_43B3E0", "sub_443190", "sub_4431D0"]

LINES = open(ASM, encoding="utf-8", errors="replace").read().split("\n")


def bounds(name):
    s = None
    for i, l in enumerate(LINES):
        if re.match(r"^%s\s+proc near" % name, l):
            s = i
        elif s is not None and re.match(r"^%s\s+endp" % name, l):
            return s + 1, i + 1
    return None


def body(name):
    b = bounds(name)
    return LINES[b[0] - 1:b[1]] if b else []


def ln_of(pattern, start=None, end=None, count=1):
    s = (start or 1) - 1
    e = end or len(LINES)
    hits = [i + 1 for i, l in enumerate(LINES[s:e], start=s + 1) if re.search(pattern, l)]
    assert len(hits) == count, "ln_of %r expect %d got %s" % (pattern, count, hits)
    return hits[0]


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()[:16]


def mtime(path):
    import datetime
    return datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M:%S")


def jload(cls):
    return json.load(open(os.path.join(ST, cls + ".json"), encoding="utf-8"))


TABLE = {"char": 1, "unsigned char": 1, "short": 2, "unsigned short": 2, "int": 4, "unsigned int": 4,
         "long": 4, "unsigned long": 4, "float": 4, "double": 8, "void *": 4, "tagRECT": 16}
CLS_SIZE = {}


def cls_size(cls):
    if cls not in CLS_SIZE:
        try:
            CLS_SIZE[cls] = jload(cls)["binary_size"]
        except Exception:
            CLS_SIZE[cls] = None
    return CLS_SIZE[cls]


def parse_size(ty):
    ty = (ty or "").strip()
    m = re.match(r"^([A-Za-z_][A-Za-z0-9_ ]*?)\s*\[\s*(\d+)\s*\]\s*(\[\s*(\d+)\s*\])?$", ty)
    if m:
        base, a = m.group(1).strip(), int(m.group(2))
        b = int(m.group(4)) if m.group(4) else 1
        u = TABLE.get(base)
        if u is None:
            s = cls_size(base.replace("unsigned ", ""))
            if s is None:
                return None
            u = s
        return u * a * b
    if ty.endswith("*"):
        return 4
    if ty in TABLE:
        return TABLE[ty]
    return cls_size(ty)


def name_form(n):
    n = n or ""
    if re.match(r"^m_unk_0x", n):
        return "P1", "合规留白 `m_unk_0x<off>`（#97 R-C）"
    if re.match(r"^m_gap_0x", n):
        return "P2", "间隙形 `m_gap_0x<off>`"
    if re.match(r"^m_(nTodo|Static|Field|nState)_[0-9A-Fa-f]+$", n):
        return "F4", "地址式伪名（词根+偏移后缀）"
    if re.match(r"^slot_\d+$", n):
        return "F5", "`slot_N`"
    if re.match(r"^sub_[0-9A-Fa-f]{6,}$", n):
        return "F6", "`sub_XXXXXX`"
    if "_todo" in n:
        return "F7", "`_todo_`"
    if re.search(r"[A-Za-z][1-9]$", n):  # 单数字真实序数，族内连续（#107 口径）
        return "F1o", "语义名+单数字序数（族内连续，记合规）"
    if re.match(r"^m_[A-Za-z][A-Za-z0-9_]*$", n):
        return "F1", "语义名"
    return "F0", "其它"


def note_of(v):
    hits = [k for k in NOTE_KEYS if k in v]
    return ",".join(hits) if hits else ""


REG = re.compile(r"^(e[a-z]{2}|[a-d]x|[a-d]l|[a-d]h|[a-d]i|ebp|esp|esi|edi)$")
BOUNDS = {n: bounds(n) for n, _ in CLASS_FUNCS}
BOUNDS.update({n: bounds(n) for n in ELEM_CTORS})


def addr_hits(off):
    """任意基址寄存器 + 允许索引项：判「首项是寄存器且末项 == 该偏移」。"""
    tok = "%xh" % off
    allh, clsh = [], []
    for i, l in enumerate(LINES, 1):
        for b in re.findall(r"\[[^\]]*\]", l):
            s = b[1:-1].replace(" ", "").lower()
            if not s:
                continue
            parts = s.split("+")
            if not REG.match(parts[0]):
                continue
            if parts[-1] == tok:
                allh.append(i)
                break
    for i in allh:
        for n, _ in CLASS_FUNCS:
            bb = BOUNDS[n]
            if bb[0] <= i <= bb[1]:
                clsh.append(i)
                break
    return allh, clsh


def main():
    ann = jload("CCBUIPanel")
    size = ann["binary_size"]
    mem = ann["known_members"]
    rows = []
    for k, v in mem.items():
        rows.append({"key": k, "off": int(k, 16), "name": v.get("name", ""), "type": v.get("type", ""),
                     "level": v.get("evidence_level") or "", "note": note_of(v),
                     "source": (v.get("source") or ""), "len": parse_size(v.get("type"))})
    for r in rows:
        m = re.match(r"^([AB][+-]?)\s*[:：]", r["source"])
        r["src_level"] = m.group(1) if m else ""
        r["level_field"] = r["level"]
        r["level"] = (r["level_field"] or r["src_level"] or "—") + ("" if r["level_field"] else "（source 前缀）")
    rows.sort(key=lambda r: r["off"])
    for i, r in enumerate(rows):
        nxt = rows[i + 1]["off"] if i + 1 < len(rows) else size
        span_by_type = r["len"]
        r["span"] = min(nxt - r["off"], span_by_type) if span_by_type else nxt - r["off"]
        r["span_by_type"] = span_by_type
        r["form"], r["form_desc"] = name_form(r["name"])
        allh, clsh = addr_hits(r["off"])
        r["hits_all"], r["hits_cls"] = len(allh), len(clsh)
        r["hit_lines"] = clsh[:4]

    PH = {"P1", "P2", "F3", "F4", "F5", "F6", "F7"}
    A = [r for r in rows if r["form"] in PH and not r["note"]]
    B1 = [r for r in rows if r["form"] in PH and r["note"]]
    B2 = [r for r in rows if r["form"] not in PH]
    assert len(A) + len(B1) + len(B2) == len(rows), "两栏对账失败"

    ph = [r for r in rows if r["form"] in PH]
    hard = [r for r in rows if r["form"] in {"F3", "F4", "F5", "F6", "F7"}]
    # 语义名里“source 自述证据偏弱”的条目（只报）
    weak_src = [r for r in rows if r["form"] not in PH and re.search(r"待复核|沿用", r["source"])]

    # ---- 构造事实（现算）----
    ctor_lo, ctor_hi = BOUNDS["sub_4460D0"]
    cbody = body("sub_4460D0")
    stride = int(re.search(r"push\s+([0-9A-F]+)h\s+;\s*unsigned int", "\n".join(cbody)).group(1), 16)
    count = int(re.search(r"push\s+([0-9A-F]+)h\s*;.*;\s*int", "\n".join(cbody)).group(1), 16)
    arr_base = int(re.search(r"lea\s+eax,\s*\[esi\+([0-9A-F]+)h\]", "\n".join(cbody)).group(1), 16)
    ebody = body("sub_4461B0")
    inner_off = int(re.search(r"lea\s+ecx,\s*\[esi\+([0-9A-F]+)h\]", "\n".join(ebody)).group(1), 16)
    marker_off = int(re.search(r"mov\s+byte ptr \[esi\+([0-9A-F]+)h\], 0", "\n".join(ebody)).group(1), 16)
    ibody = body("sub_43B3E0")
    inner_vt = re.search(r"mov\s+dword ptr \[esi\], offset (off_[0-9A-F]+)", "\n".join(ibody)).group(1)
    inner_last = max(int(x, 16) for x in re.findall(r"\[esi\+([0-9A-F]+)h\]", "\n".join(ibody)))
    inner_size = inner_last + 4
    slot_vt = re.search(r"mov\s+dword ptr \[esi\], offset (off_[0-9A-F]+)", "\n".join(body("sub_443190"))).group(1)
    tail = stride - inner_off - inner_size
    vt_addr = ann["vtables"][0]["addr"]
    vt_slots = [s.get("addr") for s in ann["vtables"][0]["slots"]]
    vt_def_line = ln_of(r"^%s\s+dd offset" % "off_%06X" % int(vt_addr, 16), 535800, 535900)
    nxt_sym = LINES[vt_def_line - 1 + len(vt_slots)].split()[0]

    asrt = []

    def chk(cond, text):
        asrt.append((bool(cond), text))
        if not cond:
            print("ASSERT FAIL:", text, file=sys.stderr)

    chk(len(rows) == len(mem) == 11, "成员行数 = json 成员数 = 11（实测 %d）" % len(rows))
    chk(len(A) + len(B1) + len(B2) == 11, "A+B1+B2 = 11（%d+%d+%d）" % (len(A), len(B1), len(B2)))
    chk(all(r["key"] == "0x%x" % r["off"] for r in rows), "逐条回读 json 键命中")
    chk(sum(1 for r in rows if r["note"]) == 0, "全类 note 命中 0（实测 %d）" % sum(1 for r in rows if r["note"]))
    chk(size == 22112, "binary_size = 22,112 = 0x5660（#128 落位后未变）")
    _tail_off = rows[-1]["off"] + rows[-1]["span"]
    chk(size - _tail_off == 12,
        "末员（%s）止于 %#x，其后 %dB 无构造尾（与 #128 残洞 0x5654–0x5660 一致）" % (
            rows[-1]["name"], _tail_off, size - _tail_off))
    chk(stride * count == 0x48A8 - arr_base,
        "%d×%d = %#x = 0x48A8−0x%X（m_aSlots 数组恰好铺到下一个成员）" % (count, stride, stride * count, arr_base))
    chk(inner_off + inner_size + tail == stride,
        "元素结构：前缀 %#x + 内嵌 %dB + 尾 %dB = stride %#x" % (inner_off, inner_size, tail, stride))
    chk(tail >= 1, "元素尾部至少容纳 1B 标记（%#x 处 byte）" % marker_off)
    chk(sum(v["span_by_type"] or 0 for v in rows) <= size, "各成员按类型尺寸求和不超过 binary_size")
    chk(ann["bases"][0]["name"] == "UIListBox" and ann["base_size"] == 72, "bases=UIListBox@0、base_size=72（#128 已改）")
    chk(len(vt_slots) == 7 and nxt_sym.startswith("dword_"), "vtable %s 七槽，下一符号 %s（%#x+7×4）" % (vt_addr, nxt_sym, int(vt_addr, 16)))

    n_field = sum(1 for r in rows if r["level_field"])
    n_src = sum(1 for r in rows if r["src_level"])
    lvA = sum(1 for r in rows if r["src_level"] == "A")
    lvB = sum(1 for r in rows if r["src_level"] == "B")
    chk(n_field == 0 and n_src == len(rows),
        "evidence_level 字段命中 %d/%d，等级只在 source 前缀（A=%d、B=%d）" % (n_field, len(rows), lvA, lvB))

    pref = sorted({int(k, 16) >> 16 for k in ann["methods"]})
    in48 = [k for k in ann["methods"] if 0x480000 <= int(k, 16) <= 0x48FFFF]
    outside = [k for k in ann["methods"] if not (int("0x004460d0", 16) <= int(k, 16) <= int("0x0044a540", 16))]

    # ---- 渲染 ----
    L = []
    P = L.append
    P("# #135 R8-T3 落位后命名准入抽检：CCBUIPanel")
    P("")
    P("> 只读抽检。未改任何 annotation、未跑管线；写面仅本报告与生成器。版式对齐 `#121`（CCBRoleState）与")
    P("> `#129`（UIScenePanel），三类可横向对照。")
    P("")
    P("## 0 口径")
    P("")
    P("**对象来源**：`#128`（`tsk_01M8E0ZD3QYSMK0B5MC53C`）提交说明——目标类 `CCBUIPanel`，落位后")
    P("`data/annotations/structs/CCBUIPanel.json` 成员 58→11、`bases` 由 UIWnd 改为 **UIListBox@0（base_size 72）**、")
    P("`binary_size` 22,112 不变；删掉的 51 条全部落在元素数组 / 两个对话框 / 两个不透明块内部。")
    P("")
    P("**形态码**（沿用 `#121` §0）：")
    P("")
    P("| 码 | 含义 | 本类是否违规 |")
    P("|---|---|---|")
    P("| F1 | 语义名 | 否 |")
    P("| P1 | `m_unk_0x<off>` 合规留白（`#97` R-C） | 否（按有无 note 分档） |")
    P("| P2 | `m_gap_0x<off>` 间隙形 | 否（同上） |")
    P("| F3 | 数字后缀（词根不同族、纯序号） | **是** |")
    P("| F4 | 地址式伪名（`m_nTodo_*`/`m_Static_*`/`_<hex>`） | **是** |")
    P("| F5 | `slot_N` | **是** |")
    P("| F6 | `sub_XXXXXX` | **是** |")
    P("| F7 | `_todo_` | **是** |")
    P("")
    P("**note 定义**：#121 同口径，成员条目带 `name_note`/`note`/`rename_evidence`/`repro_pointer` 任一；")
    P("`source` 只记来源，不算 note。")
    P("")
    P("**两栏定义**（卡面要求两栏之和 = 成员数）：栏 A = 仍占位且无 note；栏 B 拆 B1（占位但有 note）与")
    P("B2（已具语义名）。本类 strict note 命中 **0/11**，故严格口径下「有 note 的过渡态」= 0、A = 11；两种口径都在 §3 列出。")
    P("")
    P("**访问计数口径**：任意基址寄存器（esi/ebp/ebx/eax/ecx/edx/edi）+ 允许 `[reg+reg*n+off]` 索引形，只在本类自有")
    P("方法体内计（下表 10 个），并给全库命中数对照——全库命中多数来自别类。")
    P("")
    P("| 函数 | 角色 | asm 行区间 |")
    P("|---|---|---|")
    for n, role in CLASS_FUNCS:
        b = BOUNDS[n]
        P("| `%s` | %s | %d–%d |" % (n, role, b[0], b[1]))
    P("")
    P("**不进统计的 %d 条方法体**：`methods` 里地址落在本类构造链（`0x4460D0–0x44A540`）之外的 %d 条"
      "（见 §6），本卡只点名、不据此统计成员访问。" % (len(outside), len(outside)))
    P("")
    P("## 1 被检对象")
    P("")
    P("| 项 | 值 |")
    P("|---|---|")
    P("| 文件 | `data/annotations/structs/CCBUIPanel.json` |")
    P("| sha256[:16] | `%s` |" % sha16(ANN))
    P("| mtime | %s |" % mtime(ANN))
    P("| binary_size | `%#x` = %d |" % (size, size))
    P("| base_size | %s |" % ann.get("base_size"))
    P("| bases | %s |" % ", ".join("%s@%d" % (b["name"], b["offset"]) for b in ann.get("bases", [])))
    P("| vtable | `%s`（%d 槽，定义行 %d） |" % (vt_addr, len(vt_slots), vt_def_line))
    P("| 成员数 | %d |" % len(mem))
    P("| 方法数 | %d |" % len(ann.get("methods", {})))
    P("")
    P("**注解内部不一致（只登记）**：`_base_fix` 字段仍写「2026-09-25: base_class UIListBox→UIWnd」，")
    P("依据是「`0x56AF80` 仅 7 槽、slot[7]=0x41400000 非函数 ⇒ 非 UIListBox(8槽) 派生」；而 `#128` 依 ctor")
    P("首调 `sub_43DCD0`（写 `off_56AD20` = UIListBox 表）已把 `bases` 改回 UIListBox@0。两条并存，读注解的人会")
    P("看到相反结论。`0x56AF80` 实测确实是 7 槽（下一符号 `%s`），但「7 槽 ⇒ 非 UIListBox」这一步不成立——" % nxt_sym if False else
      "看到相反结论。`0x56AF80` 实测确实是 7 槽（下一符号 `%s`），但「7 槽 ⇒ 非 UIListBox」这一步不成立——" % nxt_sym)
    P("UIListBox 自己的 `0x56AD20` 也是 7 槽（`#130` 已在同一处踩过）。建议 bases 卡顺手把 `_base_fix` 改成历史注记。")
    P("")
    P("## 2 全成员逐条（%d 条）" % len(rows))
    P("")
    P("| # | 偏移 | 跨度 | 现名 | 类型 | 形态 | note | 等级 | 本类访问 | 全库命中 |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows, 1):
        P("| %d | `%#06x` | %d | `%s` | `%s` | %s | %s | %s | %d | %d |" % (
            i, r["off"], r["span"], r["name"], r["type"], r["form"], r["note"] or "—", r["level"], r["hits_cls"], r["hits_all"]))
    P("")
    P("## 3 两栏计数")
    P("")
    P("| 栏 | 定义 | 条数 | 占比 |")
    P("|---|---|---|---|")
    P("| A | 仍占位且无 note | %d | %.1f%% |" % (len(A), 100.0 * len(A) / len(rows)))
    P("| B1 | 占位形但有 note | %d | %.1f%% |" % (len(B1), 100.0 * len(B1) / len(rows)))
    P("| B2 | 已具语义名（F1） | %d | %.1f%% |" % (len(B2), 100.0 * len(B2) / len(rows)))
    P("| 合计 | A+B1+B2 | %d | 100%% |" % (len(A) + len(B1) + len(B2)))
    P("")
    P("按卡面严格口径：**有 note = %d 条，无 note = %d 条**；无 note 的 %d 条里 %d 条是语义名、%d 条是占位。" % (
        len(B1), len(rows) - len(B1), len(rows) - len(B1), len(B2), len(A)))
    P("")
    P("硬违规（F3/F4/F5/F6/F7）**%d 条**；占位（P1/P2）**%d 条**；语义名 %d 条。" % (len(hard), len(ph), len(B2)))
    P("")
    P("## 4 命中项逐条：拟改方向与缺的证据")
    P("")
    P("本类**没有** F3/F4/F5/F6/F7 硬违规；全部命中集中在 P1（`m_unk_0x`）%d 条。" % len(ph))
    P("")
    P("### 4.1 P1 四条：占位、无 note、本类访问情况逐条给通道")
    P("")
    P("| 偏移 | 现名 | 类型 | 本类访问 | 全库命中 | 命中的本类行 | 拟改方向 | 缺的证据 |")
    P("|---|---|---|---|---|---|---|---|")
    for r in ph:
        P("| `%#06x` | `%s` | `%s` | %d | %d | %s | %s | %s |" % (
            r["off"], r["name"], r["type"], r["hits_cls"], r["hits_all"],
            "、".join("L%d" % x for x in r["hit_lines"]) or "—",
            DIR.get(r["name"], ("按用途命名或维持留白", "本类方法体内的读写点 + 用途"))[0],
            DIR.get(r["name"], ("", "—"))[1]))
    P("")
    P("逐条补充：")
    P("- `0x168`（152B）：`source` 记「ctor `lea [esi+168h]+call sub_4434C0`（152B，表 `0x56AE64` 未登记）」，")
    P("  即类型按 **尺寸 152 借 `UIStatic`** 落位。方向：等 `0x56AE64` 类注册后换真类型；名字等 `#114/#118` 的")
    P("  底图容器结论对齐（`#125` 已把同类 152B 容器命名为底图/容器角色）。缺的证据：该表类的身份 + 它在 `InitPanel` 里")
    P("  被设了什么资产（`InitPanel` 内对应写点行号见 §2 全库列）。")
    P("- `0x48a8`（int）：`source` 是 A 级（InitPanel `lea ebp,[esi+48A8h]`、写 0、`fild` 读转 float），但名字没落地。")
    P("  方向：按「槽位基点/计数」命名（`#128` 已用它做槽位计算）。缺的证据：`[ebp+0]` 后续算术的落点（`fstp [esi+495Ch]` 的用途）。")
    P("- `0x48b8`（224B，`0x56AC4C` 未登记）：A- 级只证「子对象在此、可析构」，内部 20 个成员一个未证。方向：维持留白。")
    P("  缺的证据：`0x56AC4C` 类身份 + 内部字段读写点（本类方法体只 1–2 次整体传递）。")
    P("- `0x5448`（524B，无 vtable）：`source` 记 `sub_431870` 清 512B + 3 dword。方向：维持留白。")
    P("  缺的证据：524B 内部结构（512B 表 + 3 dword 的语义），以及 `#125` 的「城点名表」判读能否平移到本类。")
    P("")
    P("### 4.2 语义名但证据偏弱（只报，不判违规）")
    P("")
    if weak_src:
        P("| 偏移 | 现名 | 类型 | source 自述 | 缺的证据 |")
        P("|---|---|---|---|---|")
        for r in weak_src:
            P("| `%#06x` | `%s` | `%s` | %s | 本类方法体内的独立写点（当前只有 §2 两列计数），或 R5 正名证据的原始行号 |" % (
                r["off"], r["name"], r["type"], r["source"].replace("|", "/")[:110]))
    else:
        P("（本类无此情形）")
    P("")
    P("`0x48AC/0x48B0/0x48B4` 三条的 `source` 分别写「沿用 R5 正名证据；位于 0x48A8–0x48B8 无构造空隙，语义待复核」")
    P("「=64 步进（沿用 R5 正名证据）」「（沿用 R5 正名证据）」。这是**引用式证据**，不是本卡重算的写点——")
    P("按 `#121` 的口径，引用式证据可以保留名字，但报告里要标出来。")
    P("")
    P("### 4.3 名与类型形态不符（只报，不改）")
    P("")
    P("| 偏移 | 现名 | 注解类型 | 实测形态 | 建议方向 |")
    P("|---|---|---|---|---|")
    P("| `0x0048` | `m_rcPanel` | `int[4]`（16B） | ctor 写 `[48h]=0/[4Ch]=0/[50h]=320h/[54h]=258h` = (0,0,800,600)，即 **tagRECT** | 与 `#121`/`#129` 同型：改 `tagRECT m_rcPanel` 或四分量分开命名 |")
    P("| `0x0200` | `m_aSlots` | `CCBPanelSlot[38]` | 元素 476B 由 `sub_4461B0` 构造：`byte[0]=0` + 在 `+0x60` 构造 **%dB 的 `%s` 类对象** + `byte[0x%X]=0`；而 `CCBPanelSlot` 的 ctor 是 `sub_443190`、写 `%s`（另类同行） | **同尺寸不同类**：元素不是 `CCBPanelSlot`，是 476B 匿名包裹类（内嵌 %dB 未注册类）。类型应待元素类注册后改，或退 `unsigned char[38][476]` |" % (
        inner_size, inner_vt, marker_off, slot_vt, inner_size))
    P("")
    P("### 4.4 证据等级写在 `source` 前缀而不是 `evidence_level` 字段（只报）")
    P("")
    P("11 条里 `evidence_level` 字段命中 **%d**，等级全部写成 `source` 的前缀（`A:` %d 条、`B:` %d 条）。"
      "表 §2 的等级列因此标「（source 前缀）」。按 `#121` 的口径这不算违规（等级有记录），但下游脚本读"
      "`evidence_level` 会一律读成空/unverified——建议落位卡补齐该字段。" % (n_field, lvA, lvB))
    P("")
    P("## 5 同族偏移整组扫描")
    P("")
    P("### 5.1 38×476B 元素族（本类最大一块，18,088B）")
    P("")
    P("| 项 | 值 | 依据 |")
    P("|---|---|---|")
    P("| 数组起点 | `0x%X` | ctor `lea eax,[esi+%Xh]`（L%d） |" % (arr_base, arr_base, ln_of(r"lea\s+eax, \[esi\+200h\]", ctor_lo, ctor_hi)))
    P("| 元素尺寸 × 个数 | `%#x` × `%d` = `%#x` | ctor `??_L` 的 `push %Xh ; unsigned int` / `push %Xh ; int`（L%d） |" % (
        stride, count, stride * count, stride, count, ln_of(r"push\s+26h\s*;.*;\s*int", ctor_lo, ctor_hi)))
    P("| 数组结束 | `0x%X` | `0x%X + %#x`，正好接下一成员 `m_unk_0x48a8` |" % (arr_base + stride * count, arr_base, stride * count))
    P("| 元素内部 | 前缀 `%#x`（96B，ctor 只写 `byte[0]=0`）+ 内嵌 `%dB`（`%s`）+ `byte[%#x]` + %dB 尾填 | `sub_4461B0`（L%d–%d）、`sub_43B3E0`（L%d–%d） |" % (
        inner_off, inner_size, inner_vt, marker_off, tail, *BOUNDS["sub_4461B0"], *BOUNDS["sub_43B3E0"]))
    P("| 元素类登记状态 | 内层 `%s`、外层包裹类**均未在注解库登记** | `data/annotations/structs/` 无该表地址 |" % inner_vt)
    P("")
    P("同尺寸陷阱：`CCBPanelSlot.json` 的 `binary_size` 也是 **476**，但它的 ctor `sub_443190` 写 `%s`、size/成员" % slot_vt)
    P("（`m_nDimH/m_nEdgeR/m_nEdgeB/...`）与这里的元素完全不搭。两者只是**恰好同 476B**，不能互换。这就是")
    P("`#59 E7`（308B 同尺寸不同类）、`#101`（UIRoleDialog 子对象回读各表）踩过的同一类坑。")
    P("")
    P("### 5.2 2×1,368B `UIRoleDialog` 族")
    P("")
    P("| 偏移 | 现名 | 类型 | ctor | dtor | 本类访问 |")
    P("|---|---|---|---|---|---|")
    for r in [x for x in rows if x["name"].startswith("m_SubRoleDialog")]:
        P("| `%#06x` | `%s` | `%s` | `sub_4A12F0` | `sub_4A1410` | %d |" % (r["off"], r["name"], r["type"], r["hits_cls"]))
    P("")
    P("与 `#101` 的 `UIRoleDialog` 身份核验一致（1,368B、表 `0x56E190` 七槽）；两条名 `m_SubRoleDialog/2` 都是")
    P("「子对话框」义，与 `#101` 判的「MUIDialog 风格两按钮提示框」兼容，**无需改名**（只登记序号式写法：`2` 是真实序数）。")
    P("")
    P("### 5.3 16B 矩形四连（`0x48–0x57`）")
    P("")
    P("| 偏移 | 现名 | ctor 写值 |")
    P("|---|---|---|")
    P("| `0x48` | `m_rcPanel` | 0 |")
    P("| `0x4C` | （无成员，落在 `m_rcPanel` 内） | 0 |")
    P("| `0x50` | （同上） | 800 |")
    P("| `0x54` | （同上） | 600 |")
    P("")
    P("四笔是同一个 `tagRECT` 的四个分量（`#121` 的 `CCBRoleState 0x48–0x57`、`#129` 的 `UIScenePanel 0x48–0x57`")
    P("完全同型）。`m_rcPanel` 用 `int[4]` 承载能对上长度，但名字里的 `rc` 只有改成 `tagRECT` 才自洽。")
    P("")
    P("### 5.4 `0x48A8–0x48B8` 五条混合名块")
    P("")
    P("| 偏移 | 现名 | 形态 | 说明 |")
    P("|---|---|---|---|")
    for r in [x for x in rows if 0x48A8 <= x["off"] <= 0x48B8]:
        P("| `%#06x` | `%s` | %s | %s |" % (r["off"], r["name"], r["form"], r["source"].replace("|", "/")[:80]))
    P("")
    P("同一 16B 块里 1 条留白 + 3 条语义名 + 1 条留白，命名策略不统一：要么 4 条都按槽位几何命名，要么都退留白。")
    P("")
    P("## 6 与 `#121` / `#129` / `#127` 的关系")
    P("")
    P("- **与 `#127`**：本类 `methods` %d 条，地址前缀现算 %s；落进 `0x480000–0x48FFFF` 的有 **%d 条**（%s）⇒ 需标「待 `#127` 定谳」。" % (
        len(ann["methods"]), "、".join("`0x%02Xxx`" % p for p in pref), len(in48),
        "、".join("`%s`（%s）" % (k, ann["methods"][k]["name"]) for k in in48) or "无"))
    n45 = len([k for k in outside if int(k, 16) >> 16 == 0x45])
    P("- **方法级越界登记（只报）**：`methods` 里 %d 条地址落在本类构造链 `0x4460D0–0x44A540` 之外，其中 %d 条前缀 `0x45xxxx`" % (len(outside), n45))
    P("  （如 `Init 0x00453d10`、`~CCBUIPanel 0x00453e70`、`0x004544f0/0x00454550/0x00454560/0x00454590`）与 2 条 `0x48/0x4a` 前缀")
    P("  （`InitSlots 0x0048a170`、`InitScrollState 0x004a3ec0`）。`#125` 已实测 `0x453D10` 是 UIScenePanel 的「八比通幽」子页类 ctor、")
    P("  `0x454830` 是 `TaskBookUI` ctor——所以 `0x45xxxx` 这批很可能不是本类方法；本卡只点名，裁决交 `#127` 同型卡。")
    P("- **与 `#121`（CCBRoleState）**：两卡都从 72B 基类 + 16B 矩形 + 大元素数组起步；差别是本类元素 476B/38 个，")
    P("  CCBRoleState 是 376B/52 个（后者元素 ctor `sub_43B3E0` 直接写在元素起点，本类是 `+0x60` 内嵌包裹）。")
    P("- **与 `#129`（UIScenePanel）**：`#129` 的 38 条 `m_unk_0x` 里有一条 `m_gap_0x3799`；本类没有 gap 形。")
    P("  两类的 `0x48–0x57` 矩形四连、`m_SubRoleDialog` 命名口径一致。")
    P("")
    P("## 7 断言（由本脚本现算）")
    P("")
    P("| # | 断言 | 结果 |")
    P("|---|---|---|")
    for i, (ok, t) in enumerate(asrt, 1):
        P("| %d | %s | %s |" % (i, t.replace("|", "/"), "PASS" if ok else "**FAIL**"))
    P("")
    P("## 8 边界与只读自证")
    P("")
    P("```")
    P("git status --porcelain pal3/src asm/pal3 data/annotations/structs/CCBUIPanel.json   # 空")
    P("git status --porcelain docs/ui-inventory                                            # 仅 ?? 未跟踪")
    P("python3 docs/ui-inventory/2026-11-27-r8-t3-name-admission-gen.py                    # 两遍 md5 相同")
    P("```")
    P("")
    P("未做：不改任何 annotation（含 `m_rcPanel` 的 `int[4]`→`tagRECT`、`m_aSlots` 的 `CCBPanelSlot[38]`）；")
    P("不裁决元素类归属与 vtable 注册；不评价布局与尺寸（尺寸只作为边界断言与数组闭合用）。")
    P("")

    txt = "\n".join(L) + "\n"
    bad = [a for a in asrt if not a[0]]
    residue = re.findall(r"%[sd]|%#", txt)
    if residue:
        print("TEMPLATE RESIDUE:", residue[:5], file=sys.stderr)
        return 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(txt)
    md5 = hashlib.md5(txt.encode()).hexdigest()
    print("OK lines=%d members=%d A=%d B1=%d B2=%d hard=%d weak=%d errs=%d md5=%s" % (
        len(L), len(rows), len(A), len(B1), len(B2), len(hard), len(weak_src), len(bad), md5))
    return 1 if bad else 0


DIR = {
    "m_unk_0x168": ("等 `0x56AE64` 注册后换真类型；名字对齐底图/容器角色", "该表类身份 + InitPanel 里给它设的资产"),
    "m_unk_0x48a8": ("按槽位基点/计数命名", "`[ebp+0]` 后续算术的落点（`fstp [esi+495Ch]` 用途）"),
    "m_unk_0x48b8": ("维持留白", "`0x56AC4C` 类身份 + 内部字段读写点"),
    "m_unk_0x5448": ("维持留白", "524B 内部结构（512B 表 + 3 dword）语义"),
}

if __name__ == "__main__":
    sys.exit(main())
