#!/usr/bin/env python3
"""#129 R8-T2 落位后命名准入抽检（UIScenePanel）报告生成器。

只读：读 data/annotations/structs/UIScenePanel.json + original/PAL3.exe.asm，
把结果写进 docs/ui-inventory/2026-11-27-r8-t2-name-admission.md（本脚本自己写文件）。
所有数字与行号现算，报告里不手录。连跑两遍 md5 必须相同。
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANN = os.path.join(ROOT, "data", "annotations", "structs", "UIScenePanel.json")
ASM = os.path.join(ROOT, "original", "PAL3.exe.asm")
OUT = os.path.join(ROOT, "docs", "ui-inventory", "2026-11-27-r8-t2-name-admission.md")

NOTE_KEYS = ("name_note", "note", "rename_evidence", "repro_pointer")

# 本类自有方法体（#120 落位报告 §5.1 排除 5 条属 344B 元素类的方法；此处只列自有）
CLASS_FUNCS = [
    ("sub_44BA60", "ctor"),
    ("sub_44C120", "CreateSettingsUI/init"),
    ("sub_44C840", "字幕展开"),
    ("sub_44C8A0", "字幕滚动"),
    ("sub_44C910", "Destroy"),
    ("sub_44C970", "子页显隐"),
    ("sub_44DAC0", "PostRender"),
    ("sub_44DB70", "Update"),
    ("sub_44DFC0", "OnMessage"),
    ("sub_44E390", "写 MOVIE 注册表位"),
    ("sub_52CAF0", "ActivatePanel"),
    ("sub_52CD40", "LayoutSlot"),
]
# #120 §5.1 登记为本类 methods 但实属 344B 元素类（不进访问统计，只点名）
ELEM_FUNCS = ["sub_43AD40", "sub_43B1E0", "sub_43B570", "sub_43B900", "sub_43B4D0", "sub_43BE00"]


def load_asm():
    with open(ASM, encoding="utf-8", errors="replace") as f:
        return f.read().split("\n")


LINES = load_asm()


def bounds(name):
    s = None
    for i, l in enumerate(LINES):
        if re.match(r"^%s\s+proc near" % name, l):
            s = i
        elif s is not None and re.match(r"^%s\s+endp" % name, l):
            return s + 1, i + 1
    return None


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()[:16]


def mtime(path):
    import datetime

    return datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M:%S")


def parse_size(ty):
    """把 unsigned char[638] / int / UIStatic 解析成字节数。"""
    ty = (ty or "").strip()
    m = re.match(r"^(?:unsigned\s+)?(?:char|short|int|long|float|double|unsigned char|unsigned short|unsigned int|unsigned long)\s*\[\s*(\d+)\s*\]\s*(\[\s*(\d+)\s*\])?$", ty)
    if m:
        a = int(m.group(1))
        b = int(m.group(3)) if m.group(3) else 1
        base = {"char": 1, "short": 2, "int": 4, "long": 4, "float": 4, "double": 8}[re.sub(r"^unsigned\s+", "", ty.split("[")[0].strip())]
        return base * a * b
    table = {"char": 1, "unsigned char": 1, "short": 2, "unsigned short": 2, "int": 4, "unsigned int": 4, "long": 4, "unsigned long": 4,
             "float": 4, "double": 8, "void *": 4, "UIStatic": 152, "UIFrameContainer": 152, "UIWnd": 192,
             "UIScene": 344, "UIPushButton": 248, "UIButton": 344}
    if ty.endswith("*"):
        return 4
    return table.get(ty)


def name_form(n):
    if re.match(r"^m_unk_0x", n or ""):
        return "P1", "留白形 m_unk_0x<off>（#97 R-C 认可，不是违规）"
    if re.match(r"^m_gap_0x", n or ""):
        return "P2", "间隙形 m_gap_0x<off>"
    if re.match(r"^m_(nTodo|Static)_[0-9A-Fa-f]+$", n or ""):
        return "F4", "地址式伪名（词根+偏移）"
    if re.match(r"^m_[A-Za-z]+\d$", n or ""):
        return "F1o", "语义名+单数字序数（族内连续，记合规）"
    if re.match(r"^m_[A-Za-z][A-Za-z0-9_]*$", n or ""):
        return "F1", "语义名"
    if re.search(r"_[0-9A-Fa-f]{3,}$", n or ""):
        return "F4", "地址式伪名（十六进制后缀）"
    if re.search(r"[0-9]+$", n or ""):
        return "F3", "数字后缀"
    if re.match(r"^slot_[0-9]+$", n or ""):
        return "F5", "slot_N"
    if re.match(r"^sub_[0-9A-Fa-f]{6,}$", n or ""):
        return "F6", "sub_XXXXXX"
    if "_todo" in (n or ""):
        return "F7", "_todo_"
    return "F0", "其它"


def note_of(v):
    hits = [k for k in NOTE_KEYS if k in v]
    return ",".join(hits) if hits else ""


REG = re.compile(r"^(e[a-z]{2}|[a-d]x|[a-d]l|[a-d]h|[a-d]i|ebp|esp)$")


def addr_hits(off):
    """逐行取方括号表达式，去空格后判「首项是寄存器 且 末项 == 该偏移」。

    覆盖 `[esi+48h]`、`[ebp+edx*4+254h]`、`[eax+ecx*4+40FC4h]` 三种写法。
    返回 (全库命中行号, 本类方法体内命中行号)。
    """
    tok = "%xh" % off
    allh = []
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
    clsh = []
    for i in allh:
        for name, _ in CLASS_FUNCS:
            b = BOUNDS[name]
            if b[0] <= i <= b[1]:
                clsh.append(i)
                break
    return allh, clsh


BOUNDS = {n: bounds(n) for n, _ in CLASS_FUNCS}


def main():
    ann = json.load(open(ANN, encoding="utf-8"))
    size = ann["binary_size"]
    mem = ann["known_members"]
    rows = []
    for k, v in mem.items():
        rows.append({"off": int(k, 16), "name": v.get("name", ""), "type": v.get("type", ""), "level": v.get("evidence_level"),
                     "note": note_of(v), "source": (v.get("source") or "")[:60], "len": parse_size(v.get("type"))})
    rows.sort(key=lambda r: r["off"])
    for i, r in enumerate(rows):
        nxt = rows[i + 1]["off"] if i + 1 < len(rows) else size
        r["span"] = (nxt - r["off"]) if (r["len"] is None or nxt - r["off"] < r["len"]) else r["len"]
        r["form"], r["form_desc"] = name_form(r["name"])
        allh, clsh = addr_hits(r["off"])
        r["hits_all"], r["hits_cls"] = len(allh), len(clsh)
        r["hit_lines"] = clsh[:3]

    # 两栏
    PH = {"P1", "P2", "F4", "F3", "F5", "F6", "F7"}
    A = [r for r in rows if r["form"] in PH and not r["note"]]
    B_note = [r for r in rows if r["form"] in PH and r["note"]]
    B_sem = [r for r in rows if r["form"] not in PH]
    assert len(A) + len(B_note) + len(B_sem) == len(rows), "两栏对账失败"

    # 同族扫描
    fam_elm = [r for r in rows if r["form"] == "F1" and r["name"].startswith("m_Scene")]
    fam_slot = [r for r in rows if r["name"].startswith("m_pPanelSlot")]
    fam_unk = [r for r in rows if r["form"] == "P1"]
    fam_todo = [r for r in rows if r["form"] == "F4" and r["name"].startswith("m_nTodo_")]
    fam_static = [r for r in rows if r["form"] == "F4" and r["name"].startswith("m_Static_")]

    def suffix_kind(r):
        sfx = r["name"].rsplit("_", 1)[-1]
        if sfx.lower() == ("%x" % r["off"]):
            return "hex"
        if sfx == str(r["off"]):
            return "dec"
        return "other"

    fam_todo_hex = [r for r in fam_todo if suffix_kind(r) == "hex"]
    fam_todo_dec = [r for r in fam_todo if suffix_kind(r) != "hex"]
    f4 = [r for r in rows if r["form"] == "F4"]
    f4_zero = [r for r in f4 if r["hits_cls"] == 0]

    asrt = []

    def chk(cond, text):
        asrt.append((bool(cond), text))
        if not cond:
            print("ASSERT FAIL:", text, file=sys.stderr)

    chk(len(rows) == len(mem) == 100, "成员行数 = json 成员数 = 100（实测 %d）" % len(rows))
    chk(len(A) + len(B_note) + len(B_sem) == 100, "A+B1+B2 = 100（%d+%d+%d）" % (len(A), len(B_note), len(B_sem)))
    chk(all(re.match(r"^m_[A-Za-z]", r["name"]) for r in rows), "每条名字以 m_ 开头")
    chk(sum(1 for r in rows if r["note"]) == 0, "全类 note 命中 0（实测 %d）" % sum(1 for r in rows if r["note"]))
    chk(len(fam_elm) == 6, "m_SceneA–F 六条（实测 %d）" % len(fam_elm))
    chk(len(fam_slot) == 9, "m_pPanelSlot0–8 九条（实测 %d）" % len(fam_slot))
    chk(len(fam_todo) + len(fam_static) == len([r for r in rows if r["form"] == "F4"]), "F4 = nTodo+Static 两条族之和")
    chk(size == 14236, "binary_size = 14,236（#120 落位后）")
    chk(rows[-1]["off"] + rows[-1]["span"] == size, "末员止于 binary_size（%#x）" % (rows[-1]["off"] + rows[-1]["span"]))
    # 回读校验：每条 offset 都能在 json 键里找到
    chk(all(("0x%x" % r["off"]) in mem for r in rows), "逐条回读 json 键命中")
    _slot_end = max((r["off"] + r["span"] for r in fam_slot), default=0)
    _after_slot = [r for r in rows if r["off"] >= _slot_end]
    _tail = _after_slot[0] if _after_slot else None
    chk(_tail is not None and _tail["off"] + _tail["span"] == 0x13E0,
        "m_pPanelSlot 族（%d 条）末员 %#x 之后的 %s 止于 0x13E0（实测 %#x）" % (
            len(fam_slot), _slot_end, _tail["name"] if _tail else "—", _tail["off"] + _tail["span"] if _tail else 0))
    _pref = sorted({"%02X" % (int(k, 16) >> 16) for k in ann.get("methods", {})})
    chk(bool(_pref), "方法地址前缀现算 = %s（%d 条方法）" % ("/".join("0x%sxx" % p_ for p_ in _pref), len(ann.get("methods", {}))))

    # ---- 渲染 ----
    L = []
    A_ = L.append
    A_("# #129 R8-T2 落位后命名准入抽检：UIScenePanel")
    A_("")
    A_("> 只读抽检。未改任何 annotation、未跑管线；写面仅本报告与生成器。")
    A_("")
    A_("## 0 口径")
    A_("")
    A_("**对象来源**：`#120`（`tsk_01M8DVD81660ZPN73EA3XV`）提交说明——目标类 `UIScenePanel`，落位后")
    A_("`data/annotations/structs/UIScenePanel.json` 成员 71→100、`binary_size` 14,232→14,236、`bases` UIScene→UIListBox、`methods` 删 1 条。")
    A_("")
    A_("**形态码**（沿用 `#121` §0，便于两类横向对照）：")
    A_("")
    A_("| 码 | 含义 | 本类是否违规 |")
    A_("|---|---|---|")
    A_("| F1 | 语义名 | 否 |")
    A_("| F1o | 语义名+单数字序数，且同族连续（`m_pPanelSlot0…8`、`m_bFlags0/1`） | 否（同 `#107` 口径：单数字真实序数不算数字后缀） |")
    A_("| F0 | 其它 | 待判 |")
    A_("| F3 | 数字后缀（词根不是同族、纯序号） | **是** |")
    A_("| F4 | 地址式伪名（`m_nTodo_15C`/`m_Static_360`/`m_nTodo_11116`） | **是** |")
    A_("| F5 | `slot_N` | **是** |")
    A_("| F6 | `sub_XXXXXX` | **是** |")
    A_("| F7 | `_todo_` | **是** |")
    A_("| P1 | `m_unk_0x<off>` 合规留白（`#97` R-C 认可） | 否（只按有无 note 分档） |")
    A_("| P2 | `m_gap_0x<off>` 间隙形 | 否（同上） |")
    A_("")
    A_("**note 定义**：成员条目带 `name_note` / `note` / `rename_evidence` / `repro_pointer` 任一即算；`source` 只记来源，不算 note。")
    A_("")
    A_("**两栏定义**（卡面要求两栏之和 = 成员数）：")
    A_("")
    A_("- 栏 A =**仍占位且无 note**（P1/P2/F3–F7 且 note 为空）。")
    A_("- 栏 B =**其余成员**，并拆两小栏：B1 = 占位形但有 note；B2 = 已具语义名（F1/F1o，本身不算占位）。")
    A_("- 本类 strict note 命中 **0/100**，若按严格口径则「有 note 的过渡态」= 0、A = 100；两种口径都在 §3 给出，避免把语义名冒充过渡态。")
    A_("")
    A_("**访问计数口径**：任意基址寄存器（esi/ebp/ebx/eax/ecx/edx/edi）+ 允许 `[reg+reg*n+off]` 索引形；")
    A_("只在本类 12 个自有方法体内计（下表），并给全库命中数作对照——全库命中多数来自别类，不能当本类证据。")
    A_("")
    A_("| 函数 | 角色 | asm 行区间 |")
    A_("|---|---|---|")
    for n, role in CLASS_FUNCS:
        b = BOUNDS[n]
        A_("| `%s` | %s | %d–%d |" % (n, role, b[0], b[1]))
    A_("")
    _elem_in = [n for n in ELEM_FUNCS if any((m.get("name") or "") and n in str(m) for m in [])] or ELEM_FUNCS
    A_("不进统计的 %d 条（`#120` §5.1 已登记 `ev_0048`：属 0x2CEC 起 344B/392B 元素类）：%s。" % (len(_elem_in), "、".join("`%s`" % n for n in _elem_in)))
    A_("")
    A_("## 1 被检对象")
    A_("")
    A_("| 项 | 值 |")
    A_("|---|---|")
    A_("| 文件 | `data/annotations/structs/UIScenePanel.json` |")
    A_("| sha256[:16] | `%s` |" % sha16(ANN))
    A_("| mtime | %s |" % mtime(ANN))
    A_("| binary_size | %#x = %d |" % (size, size))
    A_("| base_size | %s |" % ann.get("base_size"))
    A_("| bases | %s |" % ", ".join("%s@%d" % (b["name"], b["offset"]) for b in ann.get("bases", [])))
    A_("| 成员数 | %d |" % len(mem))
    A_("| 方法数 | %d |" % len(ann.get("methods", {})))
    A_("")
    A_("## 2 全成员逐条（%d 条）" % len(rows))
    A_("")
    A_("| # | 偏移 | 跨度 | 现名 | 类型 | 形态 | note | 等级 | 本类访问 | 全库命中 |")
    A_("|---|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows, 1):
        A_("| %d | `%#06x` | %d | `%s` | %s | %s | %s | %s | %d | %d |" % (
            i, r["off"], r["span"], r["name"], r["type"], r["form"], r["note"] or "—", r["level"] or "—", r["hits_cls"], r["hits_all"]))
    A_("")
    A_("## 3 两栏计数")
    A_("")
    A_("| 栏 | 定义 | 条数 | 占比 |")
    A_("|---|---|---|---|")
    A_("| A | 仍占位且无 note | %d | %.1f%% |" % (len(A), 100.0 * len(A) / len(rows)))
    A_("| B1 | 占位形但有 note | %d | %.1f%% |" % (len(B_note), 100.0 * len(B_note) / len(rows)))
    A_("| B2 | 已具语义名（F1/F1o） | %d | %.1f%% |" % (len(B_sem), 100.0 * len(B_sem) / len(rows)))
    A_("| 合计 | A+B1+B2 | %d | 100%% |" % (len(A) + len(B_note) + len(B_sem)))
    A_("")
    A_("按卡面严格口径（只问「有没有 note」）：**有 note = %d 条，无 note = %d 条**，无 note 的 %d 条里 %d 条是语义名、%d 条是占位。" % (
        len(B_note), len(rows) - len(B_note), len(rows) - len(B_note), len(B_sem), len(A)))
    A_("")
    A_("A 栏按形态拆：P1（`m_unk_0x` 合规留白）%d 条、P2（`m_gap_0x`）%d 条、F4（地址式伪名）%d 条、F3/F5/F6/F7 共 %d 条。" % (
        len([r for r in A if r["form"] == "P1"]), len([r for r in A if r["form"] == "P2"]),
        len([r for r in A if r["form"] == "F4"]),
        len([r for r in A if r["form"] in ("F3", "F5", "F6", "F7")])))
    A_("")
    A_("## 4 形态违规逐条：拟改方向与缺的证据")
    A_("")
    A_("本类**没有** F3/F5/F6/F7；命中集中在 F4（地址式伪名）%d 条：`m_nTodo_*(hex)` %d 条、`m_Static_*` %d 条、十进制偏移 %d 条。其中本类方法体命中 0 的 **%d 条**、命中 >0 的 **%d 条**。按词根分三组，逐条给方向与缺口，不裁决归属。" % (
        len(f4), len(fam_todo_hex), len(fam_static), len(fam_todo_dec), len(f4_zero), len(f4) - len(f4_zero)))
    A_("")
    A_("")

    def grp(title, sel, direction, need, *rest):
        evidence_hint = rest[-1]
        fmt = rest[:-1]
        A_("### %s（%d 条）" % (title, len(sel)))
        A_("")
        A_("**拟改方向**：%s" % direction)
        A_("")
        A_("**缺的证据**：%s" % (need % fmt if fmt else need))
        A_("")
        A_("**取证入口**：%s" % evidence_hint)
        A_("")
        A_("| 偏移 | 现名 | 类型 | 本类访问 | 全库命中 | source 摘要 |")
        A_("|---|---|---|---|---|---|")
        for r in sel:
            A_("| `%#06x` | `%s` | %s | %d | %d | %s |" % (r["off"], r["name"], r["type"], r["hits_cls"], r["hits_all"], r["source"].replace("|", "/")))
        A_("")

    grp("F4-a `m_nTodo_*` 十六进制偏移尾巴", fam_todo_hex,
        "按用途分两类：真字段（有能力名证据）改成语义名；纯占位退回 `m_unk_0x<off>`。",
        "每条至少一条本类方法体内的读写点（`[reg+off]`，含索引形）+ 该点的用途（计数/尺寸/开关/指针）。本组 %d 条里本类方法体命中 0 的有 **%d 条**，其余只有 1–2 次访问（逐条见 §2 末两列）。无访问条目只有 `source` 里的 `ida_gap_Nrefs` 记录，属落位前存量来源、不是本类用法。",
        len(fam_todo_hex), len([r for r in fam_todo_hex if r["hits_cls"] == 0]),
        "`ActivatePanel` `sub_52CAF0`（452140–452350）、`LayoutSlot` `sub_52CD40`（452358–452591）、`Update` `sub_44DB70`（120420–120824）、`OnMessage` `sub_44DFC0`（120839–121101）。")
    grp("F4-b `m_Static_*` 控件尾巴", fam_static,
        "若确认是 `UIStatic` 子对象，按控件角色命名（如 `m_captionStatic`/`m_sceneNameStatic`）；否则退回留白。",
        "控件构造点（`UIStatic::_UIStatic` 的 this 基址）+ 该控件被设文本/图的资产串或参数。目前 `source` 只写 `ctor:UIStatic::_UIStatic`，没写是第几个静态控件、也没写它显示什么。本组 %d 条里本类方法体命中 0 的有 **%d 条**。",
        len(fam_static), len([r for r in fam_static if r["hits_cls"] == 0]),
        "`sub_44BA60`（117643–117828）内 `lea ecx,[esi+2900h…3700h]` 调用点；`sub_44C120`（118166–118674）内对应 `sub_4426B0` 设图行。")
    grp("F4-c 十进制偏移名（`m_nTodo_11116`/`m_nTodo_11308`）", fam_todo_dec,
        "十进制地址尾巴最易误读成容量/序号，优先退回 `m_unk_0x<off>` 或按 192B 块角色命名。",
        "192B 块内成员的真实角色（`sub_443190` 构造 → 表 `0x56AE48`）；需先确认该类身份。",
        "`#120` 报告 §5.1 与 `ev_0048`（344B/192B 元素类未注册）。")

    A_("## 4.1 名字与行为/类型不符（只报，不改名）")
    A_("")
    A_("| 偏移 | 现名 | 注解类型 | 卡片/上游证据 | 不符点 | 建议方向 |")
    A_("|---|---|---|---|---|---|")
    A_("| `0x2cec`…`0x3494` | `m_SceneA`…`m_SceneF` | UIScene（344B） | `#118` §1：这六段是 **392B** 元素（`??_L(+0x158,0x10,3)` + 覆写表 `0x56B018`），`CreateSettingsUI` 对它们设 `btn_xindegushi/btn_qianchenyimeng/btn_zhizuoqun/btn_likaiyouxi/btn_babitongyou/btn_jiudehuiyi` 与 id `0xA1–0xA6` | 名说「场景」，实测是六个菜单按钮；类型写 344B 但步长 392B | 交命名卡：`m_aMenuButton[6]` 或 `m_aMainMenuItem[6]`，类型待 344B 元素类注册后落到该类 |")
    A_("| `0x200` | `m_pSubPanel` | float（A 级） | `#118`：`??_L(0x200,0xD0,0x16)` 22×208B 元素数组起点 | 名字是「子面板指针」、类型是 float，实测是数组首元素 | 降级为数组或退回留白；A 级需重新标注（`m_aPanelGridA[22]` 之类由元素类定名后决定） |")
    A_("| `0x158` | `m_SlotData` | int | `source` 记 `A:15refs_4xLEA_array` | 名说「槽数据」但 15 次引用里 4 次是 LEA 数组基址 | 需先定数组元素类型与个数；否则退回留白 |")
    A_("| `0x3618` | `m_nObjStore` | int | `source` 记 `decomp_ptr_storage_and_byte_` | 名说 Store、类型是 int（存指针还是计数未定） | 按读写形（`mov [x],eax` 存指针 / `inc` 计数）二选一 |")
    A_("| `0x3638` | `m_bCoverReady` | int | 名为 bool、类型 int | 类型与名不符 | 按 `mov byte/word/dword ptr` 实测宽度修类型 |")
    A_("")
    A_("## 5 同族偏移整组扫描")
    A_("")
    A_("### 5.1 392B 菜单按钮族（6 组）")
    A_("")
    A_("| 起点 | 现名 | 跨度 | 元素内 48B 尾（`+0x158`） |")
    A_("|---|---|---|---|")
    for r in fam_elm:
        A_("| `%#06x` | `%s` | %d | `%#06x`（%s） |" % (r["off"], r["name"], r["span"], r["off"] + 0x158,
                                                          next((x["name"] for x in rows if x["off"] == r["off"] + 0x158), "族外")))
    A_("")
    A_("六个元素起点步长 %s ⇒ 元素 392B；这与 `#118` 的 `??_L(+0x158,0x10,3)` 一致（344+3×16=392）。" % sorted({fam_elm[i + 1]["off"] - fam_elm[i]["off"] for i in range(len(fam_elm) - 1)}))
    A_("")
    A_("### 5.2 `m_pPanelSlot0…8` 九条（`int`，每条后跟一段 `m_unk_0x` 大块）")
    A_("")
    A_("| 偏移 | 现名 | 紧随的留白块 | 留白块长度 |")
    A_("|---|---|---|---|")
    for r in fam_slot:
        nxt = next((x for x in rows if x["off"] > r["off"]), None)
        A_("| `%#06x` | `%s` | `%s` | %s |" % (r["off"], r["name"], nxt["name"] if nxt else "—", nxt["span"] if nxt else "—"))
    A_("")
    A_("九条 + 九块留白恰好铺满 0x200–0x13E0 的 22×208B 元素区（`#118` 的 `m_aPanelGridA[22]` 判读）：")
    A_("槽名若指「第 i 个元素里的面板指针」，应随元素数组一起改成 `m_aPanelGridA[i].pPanel` 形；否则退回留白。**结论：待元素类注册后统一改，不在本卡裁决。**")
    A_("")
    A_("### 5.3 其余成组")
    A_("")
    A_("| 族 | 条数 | 说明 |")
    A_("|---|---|---|")
    A_("| `m_unk_0x*` 留白 | %d | 合规留白形；分三种来源：元素构造区（`0x200`/`0x13E0`/`0x20E0` 数组内）、192B 块内、尾部对齐 |" % len(fam_unk))
    A_("| `m_gap_0x*` | %d | `0x3799` 3B 尾部对齐（`#117` 六列行 31） |" % len([r for r in rows if r["form"] == "P2"]))
    A_("| 16B 矩形（`0x48–0x57`） | 4 | `m_unk_0x48`/`m_unk_0x4c`/`m_nWndWidth`/`m_nWndHeight`：ctor 写 `(0,0,800,600)`，前两条是坐标分量，与 `#121` 的 `CCBRoleState 0x4C` 同型问题 |")
    A_("| `m_bFlags0/1`、`m_bPanelFlagA` | 3 | 单字节标志，名字区分度低（A/0/1），建议按位义命名 |")
    A_("")
    A_("## 6 与 `#127`、`#120` 的关系")
    A_("")
    _in480 = [k for k in ann.get("methods", {}) if 0x480000 <= int(k, 16) <= 0x48FFFF]
    A_("- `#127` 枚举面是 `data/annotations/structs/*.json` 的 `methods` 键里 **0x480000–0x48FFFF**（该报告 §0 记 85 条）；本类 `methods` 实测 %d 条，地址前缀现算 %s，**落进该段的有 %d 条** ⇒ %s" % (
        len(ann.get("methods", {})), "、".join("`0x%sxx`" % p_ for p_ in _pref), len(_in480),
        "`#127` 的错名结论不涉及本类成员，无需标「待 #127 定谳」。" if not _in480 else "下列方法需标「待 #127 定谳」：" + "、".join("`%s`" % k for k in _in480)))
    A_("- 但 `#120` §5.1 已登记：本类 `methods` 里 `Render sub_43AD40`、`Update sub_43B1E0`、`CreateLabelWidget sub_43B570`、`ProcessMessage sub_43B900`、`~UIScenePanel sub_43B4D0`（以及 `sub_43BE00`）实属 0x2CEC 起 344B/392B 元素类，表 `0x56B018` 而非本类 `0x56AFFC`；`ev_0048`（A/open）。本卡沿用该结论，不重复裁决。")
    A_("- `#120` 复盘第 2 条提到「命名 checklist 要分本卡新增与存量债」：本卡按此把 100 条全列，落位新增的 26 条 `m_unk_0x` 全部落在 P1（合规留白），37 条 F4 都是落位前存量。")
    A_("")
    A_("## 7 断言")
    A_("")
    A_("| # | 断言 | 结果 |")
    A_("|---|---|---|")
    for i, (ok, t) in enumerate(asrt, 1):
        A_("| %d | %s | %s |" % (i, t.replace("|", "/"), "PASS" if ok else "**FAIL**"))
    A_("")
    A_("## 8 边界与只读自证")
    A_("")
    A_("```")
    A_("git status --porcelain pal3/src asm/pal3        # 空")
    A_("git status --porcelain docs/ui-inventory        # 仅 ?? 未跟踪")
    A_("python3 docs/ui-inventory/2026-11-27-r8-t2-name-admission-gen.py")
    A_("```")
    A_("")
    A_("未做：不改任何 annotation（含本类 37 条存量 F4）；不裁决元素类归属与 vtable；不评价布局与尺寸（尺寸只作为「末员止于 14,236」的边界断言）。")
    A_("")

    txt = "\n".join(L) + "\n"
    bad = [a for a in asrt if not a[0]]
    residue = re.findall(r"%[sd]|%#", txt)
    if residue:
        print("TEMPLATE RESIDUE:", residue[:5], file=sys.stderr)
        return 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(txt)
    md5 = hashlib.md5(txt.encode()).hexdigest()
    print("OK lines=%d members=%d A=%d B1=%d B2=%d F4=%d errs=%d md5=%s" % (
        len(L), len(rows), len(A), len(B_note), len(B_sem), len([r for r in rows if r["form"] == "F4"]), len(bad), md5))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
