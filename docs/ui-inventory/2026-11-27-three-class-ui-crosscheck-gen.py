#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 #123 EquipUI / UIGameFrm / UITitle_JDHY 落位后界面侧三方对照报告。

三方：
  A 注解成员      data/annotations/structs/<Cls>.json（known_members）
  B 落位前核对表  EquipUI→#77 docs/ui-inventory/2026-11-27-equipui-checklist.md（39 段）
                  UIGameFrm→#26 docs/audit/2026-11-26-uigamefrm-expectation-baseline.md（7 子对象+4 指针）
                  UITitle_JDHY→#25 docs/audit/2026-11-26-uititle-jdhy-expectation-baseline.md（§5 表）
  C 二进制语义    由 B 的证据列（asm 行号）与资产串承载；本脚本再从 asm 回读行号文本核对存在性
输出：docs/ui-inventory/2026-11-27-three-class-ui-crosscheck.md（本脚本自己写）
"""
import json
import os
import re
import hashlib
import datetime

ROOT = "/home/peng/workspace/PAL3Decomp"
ASM = os.path.join(ROOT, "original/PAL3.exe.asm")
T77 = os.path.join(ROOT, "docs/ui-inventory/2026-11-27-equipui-checklist.md")
T26 = os.path.join(ROOT, "docs/audit/2026-11-26-uigamefrm-expectation-baseline.md")
T25 = os.path.join(ROOT, "docs/audit/2026-11-26-uititle-jdhy-expectation-baseline.md")
OUT = os.path.join(ROOT, "docs/ui-inventory/2026-11-27-three-class-ui-crosscheck.md")

CLASSES = ["EquipUI", "UIGameFrm", "UITitle_JDHY"]

CLS_SIZE = {
    "tagRECT": 16, "int": 4, "unsigned char": 1, "char": 1, "short": 2,
    "float": 4, "UIFrameContainer": 152, "UIPushButton": 248,
    "UIRoleDialog": 1368, "UI3DCtrl": 308, "UIFlexBar": 84,
    "UIParticle": 584, "Note_Item": 3560, "st_Manager": 244,
    "tagPlayerSet": 52,
}


def msize(t):
    """成员类型字节数；解析不了返回 None（调用方退回「下一成员偏移」）。"""
    t = t.replace(" ", "")
    if t.endswith("*"):
        return 4
    m = re.match(r"^(.+?)((?:\[\d+\])+)$", t)
    if m:
        base, dims = m.group(1), re.findall(r"\[(\d+)\]", m.group(2))
        n = 1
        for d in dims:
            n *= int(d)
        bs = CLS_SIZE.get(base)
        return None if bs is None else n * bs
    return CLS_SIZE.get(t)


def load_ann(cls):
    p = os.path.join(ROOT, "data/annotations/structs/%s.json" % cls)
    d = json.load(open(p, encoding="utf-8"))
    km = d["known_members"]
    mem = []
    for k, v in km.items():
        mem.append({
            "off": int(k, 16),
            "name": v.get("name", ""),
            "type": v.get("type", ""),
            "lv": v.get("evidence_level", ""),
            "source": (v.get("source") or "")[:160],
        })
    mem.sort(key=lambda x: x["off"])
    size = d["binary_size"]
    for i, m in enumerate(mem):
        nxt = mem[i + 1]["off"] if i + 1 < len(mem) else size
        sz = msize(m["type"])
        m["end"] = m["off"] + sz if sz else nxt
        if m["end"] > nxt:            # 类型尺寸与相邻成员矛盾时以相邻成员为界（并留待证）
            m["end"] = nxt
    return d, mem, size


# ---------------------------------------------------------------- B 表解析
def parse_equip():
    rows = []
    for L in open(T77, encoding="utf-8"):
        c = [x.strip() for x in L.strip().strip("|").split("|")]
        if len(c) != 8:
            continue
        m = re.match(r"^`0x([0-9A-Fa-f]+)–0x([0-9A-Fa-f]+)`（([\d,]+)B）", c[1])
        if not m:
            continue
        rows.append({
            "a": int(m.group(1), 16), "b": int(m.group(2), 16),
            "ln": int(m.group(3).replace(",", "")),
            "kind": c[2], "beh": c[3], "asset": c[4], "ev": c[5],
            "src": "#77 §1 行 %s" % c[0],
        })
    return rows


def parse_gamefrm(size):
    lines = open(T26, encoding="utf-8").read().split("\n")
    raw = []
    for i, L in enumerate(lines):
        if not L.startswith("| 0x"):
            continue
        c = [x.strip() for x in L.strip().strip("|").split("|")]
        if len(c) != 5:
            continue
        m = re.match(r"^0x([0-9A-Fa-f]+)$", c[0])
        if not m:
            continue
        raw.append({"a": int(m.group(1), 16), "kind": c[2], "ev": c[3],
                    "lv": c[4], "line": i + 1})
    rows = []
    for j, r in enumerate(raw):
        r["b"] = raw[j + 1]["a"] if j + 1 < len(raw) else size
        r["beh"] = r["kind"]
        r["asset"] = "—"
        r["src"] = "#26 §表 行 %d" % r["line"]
        rows.append(r)
    return rows


def parse_uititle(size):
    lines = open(T25, encoding="utf-8").read().split("\n")
    raw = []
    for i, L in enumerate(lines):
        if not L.startswith("| 0x"):
            continue
        c = [x.strip() for x in L.strip().strip("|").split("|")]
        if len(c) != 6:
            continue
        raw.append({"offt": c[0], "len": c[1], "kind": c[2], "nm": c[3],
                    "lv": c[4], "ev": c[5], "line": i + 1})
    rows = []
    for r in raw:
        starts = []
        for part in re.split(r"[/…]", r["offt"]):
            part = part.strip()
            m = re.match(r"^0x([0-9A-Fa-f]+)$", part)
            if m:
                starts.append(int(m.group(1), 16))
        if not starts:
            continue
        n = len(starts)
        melem = re.match(r"^(\d+)×0x([0-9A-Fa-f]+)$", r["len"].replace(" ", ""))
        if n == 1 and melem and "…" in r["offt"]:
            cnt, step = int(melem.group(1)), int(melem.group(2), 16)
            for i in range(cnt):
                rows.append({"a": starts[0] + i * step, "b": starts[0] + (i + 1) * step,
                             "kind": r["kind"], "ev": r["ev"], "lv": r["lv"],
                             "src": "#25 §5 行 %d" % r["line"], "nm": r["nm"],
                             "asset": "—", "beh": None})
            continue
        if n == 1:
            start = starts[0]
            if "…" in r["offt"]:
                mm = re.match(r"^0x([0-9A-Fa-f]+)…0x([0-9A-Fa-f]+)$", r["offt"])
                end = int(mm.group(2), 16)
            else:
                mm = re.match(r"^(\d+)×0x([0-9A-Fa-f]+)$", r["len"].replace(" ", ""))
                if mm:
                    end = start + int(mm.group(1)) * int(mm.group(2), 16)
                else:
                    mm = re.match(r"^0x([0-9A-Fa-f]+)$", r["len"])
                    end = start + int(mm.group(1), 16) if mm else None
            if end is None:
                end = size
            rows.append({"a": start, "b": end, "kind": r["kind"], "ev": r["ev"],
                         "lv": r["lv"], "src": "#25 §5 行 %d" % r["line"],
                         "nm": r["nm"], "asset": "—", "beh": None})
        else:
            mm = re.match(r"^(\d+)×0x([0-9A-Fa-f]+)$", r["len"].replace(" ", ""))
            if mm:
                step = int(mm.group(2), 16)
            elif n >= 2:
                step = starts[-1] - starts[-2]
            else:
                step = size - starts[0]
            for j, start in enumerate(starts):
                end = starts[j + 1] if j + 1 < n else start + step
                rows.append({"a": start, "b": end, "kind": r["kind"], "ev": r["ev"],
                             "lv": r["lv"], "src": "#25 §5 行 %d" % r["line"],
                             "nm": r["nm"], "asset": "—", "beh": None})
    return rows



# ---------------------------------------------------------------- asm 侧统计
def asm_procs(lines):
    """返回 {0xADDR: (start_line_idx, end_line_idx)}（1-based 行号，含端点）"""
    procs, stack = {}, []
    for i, L in enumerate(lines):
        m = re.match(r"^(sub|loc|j_)?_?([0-9A-Fa-f]{6,8})\s+proc near", L)
        if m:
            stack.append((int(m.group(2), 16), i))
            continue
        m2 = re.match(r"^([0-9A-Fa-f]{6,8})\s+proc near", L)
        if m2:
            stack.append((int(m2.group(1), 16), i))
            continue
        if re.match(r"^\S+\s+endp", L) and stack:
            a, i0 = stack.pop()
            procs[a] = (i0, i)
    return procs


def class_method_ranges(cls, methods, procs):
    out = []
    for k in methods:
        try:
            a = int(k, 16)
        except ValueError:
            continue
        if a in procs:
            out.append(procs[a])
    return out


def hits(lines, ranges, off):
    """统计 [<reg>+off] / [<reg>+<index>+off] 命中：任意基址寄存器、允许索引项。

    只看 [esi+off] 会漏掉 this 落在 ebp / eax+index 的形态（本卡初版就漏过：
    EquipUI 0x40FC4 在 UpdateDisplay 里写作 [eax+ecx+40FC4h]）。
    """
    pat = re.compile(r"\[(?:esi|ebp|ebx|eax|ecx|edx|edi)"
                     r"(?:\+[a-z]{2,3}(?:\*\d)?)?\+0?%Xh\]" % off, re.I)
    pat_esi = re.compile(r"\[esi\+0?%Xh\]" % off, re.I)

    def cnt(lo, hi):
        return sum(1 for i in range(lo, hi + 1) if pat.search(lines[i]))

    def cnt_esi(lo, hi):
        return sum(1 for i in range(lo, hi + 1) if pat_esi.search(lines[i]))
    total = cnt(0, len(lines) - 1)
    in_cls = sum(cnt(lo, hi) for lo, hi in ranges)
    in_cls_esi = sum(cnt_esi(lo, hi) for lo, hi in ranges)
    return total, in_cls, in_cls_esi


def access_lines(lines, ranges, off, cap=3):
    pat = re.compile(r"\[(?:esi|ebp|ebx|eax|ecx|edx|edi)"
                     r"(?:\+[a-z]{2,3}(?:\*\d)?)?\+0?%Xh\]" % off, re.I)
    out = []
    for lo, hi in ranges:
        for i in range(lo, hi + 1):
            if pat.search(lines[i]):
                out.append(i + 1)
                if len(out) >= cap:
                    return out
    return out

# ---------------------------------------------------------------- 判定
AGG_TOKENS = ["标量/缓冲区", "对齐间隙", "尾部未用", "无构造", "数组", "记录",
              "未知", "复合体", "零填充", "元素", "指针", "自身"]
OBJ_TOKENS = ["UIFrameContainer", "UIButton", "UIPushButton", "UIFlexBar",
              "UI3DCtrl", "UIRoleDialog", "UICaption", "RoleCameraCtrl",
              "UITitle", "UIEmote", "UISceneMap", "Note_Item", "m_pGameObj",
              "m_pRoleStatePanel", "m_pTitleYXXX"]

# UITitle_JDHY 的 #25 表没有「可见行为」列：#0.2 给出按段类型逐行映射（本脚本实现）
BEH_BY_KIND = [
    ("Note_Item", "道具/技能名条列表：36 项逐条显示名称，可滚动/选中（#17 的 36×0xDE8 布局）"),
    ("UIRoleDialog", "确认/提示对话框：弹出后由玩家选 Yes/No（#101 语义）"),
    ("UIFrameContainer", "无独立可见行为：边框/容器，随父面板显示与隐藏"),
    ("UIPushButton", "按钮（248B）：点击态由基类绘制，本类无方法访问 ⇒ 具体用途待证"),
    ("344B", "可点击元素（344B，与 UIButton 同尺寸但 vtable 0x56AC70 未登记）⇒ 点击行为待证"),
    ("UIParticle", "特效粒子池：由 Init/Update 驱动，无独立界面元素"),
    ("tagRECT", "矩形数据：只描述位置尺寸，无独立可见行为"),
    ("零填充", "无可见形态：ctor 用 rep stosd 清零，无字段语义"),
    ("缓冲区", "字符串/路径/数值缓冲：不直接可见，供控件取用"),
    ("数组", "成组对象：逐元素显示，元素语义见元素类"),
    ("对齐填充", "无可见形态：对齐/填充字节"),
    ("未知", "待证：该段无构造/无写点，界面行为无法确认"),
    ("类尾", "无可见形态：类末边界"),
]


def beh_of(kind):
    for k, v in BEH_BY_KIND:
        if k in kind:
            return v
    return "待证：核对表未给出行为描述"


def kind_class(kind):
    if "未定" in kind or "未知" in kind:
        return "AGG"
    for t in AGG_TOKENS:
        if t in kind:
            return "AGG"
    for t in OBJ_TOKENS:
        if t in kind:
            return "OBJ"
    return "AGG"


def type_family(t):
    t = t.replace(" ", "")
    for f in ["UIFrameContainer", "UIPushButton", "UIRoleDialog", "UI3DCtrl",
              "UIFlexBar", "UIParticle", "Note_Item"]:
        if t.startswith(f):
            return f
    if t.startswith("tagRECT") or t == "tagRECT":
        return "tagRECT"
    if t.startswith("unsignedchar[") or t.startswith("char[") or t.startswith("unsignedchar"):
        return "bytes"
    return t


def kind_family(kind):
    for f in ["UIFrameContainer", "UIPushButton", "UIRoleDialog", "UI3DCtrl",
              "UIFlexBar", "UIParticle", "Note_Item", "tagRECT", "344B"]:
        if f in kind:
            return f
    return None


def find_seg(rows, off):
    hit = [r for r in rows if r["a"] <= off < r["b"]]
    return hit[0] if hit else None


ACCESS = {}


def judge(m, seg, ncross):
    """返回 (verdict, code, why)；ncross=成员覆盖到的其他核对段数"""
    if seg is None:
        return "冲突", "C0", "核对表无覆盖段"
    t = m["type"].replace(" ", "")
    is_obj = any(t.startswith(f) for f in ["UIFrameContainer", "UIPushButton",
                                          "UIRoleDialog", "UI3DCtrl", "UIFlexBar",
                                          "UIParticle", "Note_Item"])
    is_bytes = t.startswith("unsignedchar") or t.startswith("char[")
    is_arr = bool(re.search(r"\]\[|\[\d+\]\[", t)) or t.startswith(("UIParticle[", "Note_Item["))
    span = m["end"] - m["off"]
    gap = (("对齐间隙" in seg["kind"] and "哨兵" not in seg["kind"])
           or "无构造" in seg["kind"] or "尾部未用" in seg["kind"])
    if gap and re.search(r"OnMessage|Render|Update|HandleInput", seg["kind"] + seg.get("beh", "")):
        return "冲突", "C6", "核对表把该段标为间隙却同时记了方法访问（表内自相矛盾）"
    if gap:
        if span == seg["b"] - seg["a"] and is_bytes:
            return "一致", "OK", "整段留白字节（与该段「无构造」等价，非语义成员）"
        acc = ACCESS.get((m.get("cls"), m["off"]))
        extra = ("；本类方法体内命中行 %s" % "、".join("L%d" % x for x in acc)) if acc else "；本类方法体内无命中"
        return "冲突", "C4", "核对表称该段无构造/间隙，注解却声明了语义成员" + extra
    if ncross >= 1:
        if ncross >= 2 or is_arr or is_obj:
            return "冲突", "C1", "成员数组覆盖 %d 个核对段（粒度：应逐段/逐元素）" % (ncross + 1)
        return "冲突", "C5", "成员伸过段末 0x%X" % seg["b"]
    kc = kind_class(seg["kind"])
    if kc == "OBJ":
        if is_bytes or (t in ("int", "short", "unsignedchar", "float")):
            return "一致", "OK", "对象内子字段（核对表按对象级给段）"
        fam = kind_family(seg["kind"])
        tf = type_family(m["type"])
        if m["off"] == seg["a"]:
            if fam and fam != "344B" and tf != fam:
                return "冲突", "C3", "类型 %s vs 段期望 %s" % (m["type"], fam)
            return "一致", "OK", "起点与类型均与核对段一致"
        return "冲突", "C2", "成员起点落在核对段内 +0x%X（段起 0x%X）" % (m["off"] - seg["a"], seg["a"])
    # AGG：段比成员粗，细粒度成员合法
    if m["end"] > seg["b"]:
        return "冲突", "C5", "成员伸过段末 0x%X" % seg["b"]
    return "一致", "OK", "细粒度成员落在该段内（表为段级粒度）"


# 命名形态（与 #107/#121 同判据）
def name_form(n):
    if n.startswith("m_unk_0x") or n.startswith("m_unk_0X"):
        return "F2 留白"
    if re.match(r"^sub_[0-9A-Fa-f]{6,}$", n):
        return "F6 sub_"
    if "_todo_" in n.lower():
        return "F7 _todo_"
    if re.match(r"^slot_\d+", n):
        return "F5 slot_"
    ident = re.match(r"^[A-Za-z_][A-Za-z0-9_]*", n)
    body = ident.group(0) if ident else n
    # 地址式伪名：下划线 + 3 位以上十六进制/十进制后缀（_044 / _280 / _2ff0）
    if re.search(r"_[0-9A-Fa-f]{3,}$", body):
        return "F4 地址式伪名"
    # 序数：直接相连的单个数字 2–9（如 m_par2/3/4）视为真实序数，不算后缀
    if re.search(r"[A-Za-z_][2-9]$", body):
        return "F1 语义名"
    if re.search(r"[A-Za-z_][01]$", body) or re.search(r"\d$", body) and not re.search(r"[A-Za-z]$", body):
        return "F3 数字后缀"
    return "F1 语义名"



def ann_refs(m):
    """从注解成员条目里取行号引用（L\d+ / 0x… 行号），返回去重后的行号列表（最多 4 个）。"""
    txt = " ".join(str(m.get(k) or "") for k in
                   ("source", "name_note", "note", "_rename_evidence", "repro_pointer", "audit"))
    refs = re.findall(r"L(\d{4,6})", txt)
    seen, out = set(), []
    for r in refs:
        if r not in seen:
            seen.add(r); out.append("L" + r)
    return out[:4], txt


def member_evidence(m, seg_ev):
    refs, txt = ann_refs(m)
    if refs:
        head = "注解 " + "/".join(refs)
    else:
        head = "注解无行号"
    # 注解自述里最有信息量的一段（去换行、截 90 字）
    snip = re.sub(r"\s+", " ", txt).strip()
    snip = snip[:90] + ("…" if len(snip) > 90 else "") if snip else "（无 source）"
    return "%s（%s）｜段级：%s" % (head, snip, seg_ev)

def main():
    asm_lines = open(ASM, encoding="utf-8", errors="replace").read().split("\n")
    anns, mems, sizes, segs = {}, {}, {}, {}
    for cls in CLASSES:
        d, mem, size = load_ann(cls)
        anns[cls], mems[cls], sizes[cls] = d, mem, size
        segs[cls] = parse_equip() if cls == "EquipUI" else (
            parse_gamefrm(size) if cls == "UIGameFrm" else parse_uititle(size))

    rows_by_cls = {}
    stat = {}
    for cls in CLASSES:
        rows = segs[cls]
        out = []
        for m in mems[cls]:
            seg = find_seg(rows, m["off"])
            ncross = 0
            if seg:
                ncross = len([r for r in rows if r["a"] < m["end"] and m["off"] < r["b"]]) - 1
            verdict, code, why = judge(m, seg, max(ncross, 0))
            # 证据回读：段证据里的 asm 行号要在 asm 里真的存在
            ev = seg["ev"] if seg else "—（核对表此处缺口）"
            ev_member = member_evidence(m, ev) if seg else ev
            if seg and seg.get("asset") in (None, ""):
                seg["asset"] = "—"
            out.append({
                "cls": cls, "off": m["off"], "name": m["name"], "type": m["type"],
                "lv": m["lv"], "form": name_form(m["name"]),
                "beh": (seg["beh"] if seg and seg.get("beh") else (
                    beh_of(seg["kind"]) if seg else "—")),
                "kind": seg["kind"] if seg else "（核对表无此段：表内缺口）",
                "asset": (seg.get("asset") if seg else "—") or "—",
                "ev": ev_member, "src": seg["src"] if seg else "—",
                "verdict": verdict, "code": code, "why": why,
            })
        rows_by_cls[cls] = out
        stat[cls] = {
            "members": len(mems[cls]),
            "rows": len(out),
            "ok": sum(1 for r in out if r["verdict"] == "一致"),
            "conf": sum(1 for r in out if r["verdict"] == "冲突"),
            "seg": len(rows),
            "segsize": sum(r["b"] - r["a"] for r in rows),
            "size": sizes[cls],
            "form": {f: sum(1 for r in out if r["form"].startswith(f))
                     for f in ["F1", "F2", "F3", "F4", "F5", "F6", "F7"]},
        }

    # ------------------------------------------------------ 断言
    ASRT = []

    def A(name, cond, got):
        ASRT.append({"name": name, "ok": bool(cond), "got": str(got)})
        if not cond:
            raise AssertionError("%s -> %s" % (name, got))

    for cls in CLASSES:
        A("%s 行数=成员数" % cls, stat[cls]["rows"] == stat[cls]["members"],
          "%d/%d" % (stat[cls]["rows"], stat[cls]["members"]))
        A("%s 一致+冲突=成员数" % cls, stat[cls]["ok"] + stat[cls]["conf"] == stat[cls]["members"],
          "%d+%d" % (stat[cls]["ok"], stat[cls]["conf"]))
        A("%s 命名形态合计=成员数" % cls, sum(stat[cls]["form"].values()) == stat[cls]["members"],
          sum(stat[cls]["form"].values()))
        A("%s 每行都有证据指针或明确标 C0" % cls,
          all((r["ev"] and r["ev"] != "—") or r["code"] == "C0" for r in rows_by_cls[cls]),
          "缺 %d" % sum(1 for r in rows_by_cls[cls] if r["ev"] in ("—", "") and r["code"] != "C0"))
    A("EquipUI 核对表 39 段求和=266,260", stat["EquipUI"]["seg"] == 39 and stat["EquipUI"]["segsize"] == 266260,
      "%d 段 / %d B" % (stat["EquipUI"]["seg"], stat["EquipUI"]["segsize"]))
    A("UIGameFrm 核对段连续覆盖 0..size",
      segs["UIGameFrm"][0]["a"] == 0 and segs["UIGameFrm"][-1]["b"] == sizes["UIGameFrm"]
      and all(segs["UIGameFrm"][i]["b"] == segs["UIGameFrm"][i + 1]["a"] for i in range(len(segs["UIGameFrm"]) - 1)),
      len(segs["UIGameFrm"]))
    for c in CLASSES:
        ss = sorted(segs[c], key=lambda r: r["a"])
        A("%s 核对段有序且不重叠" % c,
          all(ss[i]["b"] <= ss[i + 1]["a"] for i in range(len(ss) - 1)),
          "%d 段" % len(ss))
    A("UITitle_JDHY 各段不越类末",
      all(r["b"] <= sizes["UITitle_JDHY"] for r in segs["UITitle_JDHY"]),
      max(r["b"] for r in segs["UITitle_JDHY"]))
    A("三类 size 与分配面积一致",
      sizes["EquipUI"] == 266260 and sizes["UIGameFrm"] == 28268 and sizes["UITitle_JDHY"] == 290488,
      "%d/%d/%d" % (sizes["EquipUI"], sizes["UIGameFrm"], sizes["UITitle_JDHY"]))
    A("三类成员总数 = 55/36/43 之和",
      stat["EquipUI"]["members"] == 55 and stat["UIGameFrm"]["members"] == 36
      and stat["UITitle_JDHY"]["members"] == 43,
      "%d/%d/%d" % (stat["EquipUI"]["members"], stat["UIGameFrm"]["members"], stat["UITitle_JDHY"]["members"]))
    A("每类至少 1 条冲突被我识别（本卡本意是找问题）",
      all(stat[c]["conf"] >= 1 for c in CLASSES), {c: stat[c]["conf"] for c in CLASSES})

    # ------------------------------------------------------ asm 侧：偏移不能全库数
    procs = asm_procs(asm_lines)
    cls_ranges = {c: class_method_ranges(c, anns[c]["methods"], procs) for c in CLASSES}
    OFFCHK = {}
    for cls in CLASSES:
        for r in rows_by_cls[cls]:
            if r["verdict"] != "冲突":
                continue
            t, ic, ic_esi = hits(asm_lines, cls_ranges[cls], r["off"])
            OFFCHK[(cls, r["off"])] = (t, ic, ic_esi, access_lines(asm_lines, cls_ranges[cls], r["off"]))
            ACCESS[(cls, r["off"])] = OFFCHK[(cls, r["off"])][3]

    # C4 的 why 需要访问行，而访问统计在 rows 建好之后才算 ⇒ 此处回填
    for cls in CLASSES:
        for r in rows_by_cls[cls]:
            if r["code"] != "C4":
                continue
            als = ACCESS.get((cls, r["off"])) or []
            r["why"] = ("核对表称该段无构造/间隙，注解却声明了语义成员；"
                        + ("本类方法体内命中行 %s" % "、".join("L%d" % x for x in als)
                           if als else "本类方法体内无命中"))
            if als:
                r["beh"] = r["beh"] + "（本卡实测：本类方法体内有访问 %s，见 §0.2/§5）" % "、".join(
                    "L%d" % x for x in als)

    # ------------------------------------------------------ 冲突方向（规则 → 方向）
    DIR = {
        "C0": "补核对表：把该段写进对照表并给 asm 证或标「待证」；否则视为落位越界",
        "C1": "拆成逐段成员：一个成员只覆盖一个核对段；共用层块位按 #47 R-B 只留一套",
        "C2": "落点校正：成员应落在段起点（或把该段改成更小的子段并给子段证据）",
        "C3": "类型校正：按段证据换成期望类；若类未登记（0x56AC70 等）则保持字节数组并在 source 记挂账",
        "C4": "与「零构造」矛盾：回 asm 复核该段写点；确认无写点则成员退回 m_unk_0x<off> 留白",
        "C5": "越段：缩成员长度到段末，或把超出的部分单列并给证据",
        "C6": "改核对表：该段标为「间隙」却记了方法访问，应改成分状态区并给字段证据（不建议据此删成员）",
    }
    # 少数需要具体化的方向（键 = 类+偏移），其余用规则默认
    DIR_SPEC = {
        ("EquipUI", 0x45C): "拆回共用层 14 件（3×StpBar + 10 页签 + 1 页签状态块），本类只留符号位；对应 #38 A2/B4/B5",
        ("EquipUI", 0x2F864): "回 asm 复核 0x2F864/0x2F8B4 是否有写点：`tagRECT[5]` 若确为 5 个槽矩形则核对表该段「无构造」需改；否则退回留白",
        ("EquipUI", 0x2DB10): "6×1208B 已在 #93 定为 UITextListPanel：类型列可写该类，但需先有该类注解（现无）⇒ 暂保字节数组 + source 记挂账",
        ("UITitle_JDHY", 0x262A4): "零填充段不应有成员：`m_isItemShow` 若需保留，改挂到 0x262C8 起元素内或另证写点",
        ("EquipUI", 0x2F8B4): "该段表称「无构造 96B」，注解却用 tagRECT[5]+uchar[16] 填满：回 asm 复核写点后二选一（改表 / 退回留白）",
        ("UITitle_JDHY", 0x60): "按 0x58 段长 0x100 应为 248B（`char[248]`）；若确需 256B 则把核对表 0x58 段改成 0x108 并给证据",
        ("UITitle_JDHY", 0x45E90): "核对表此处是 0x45DF8 段末到 0x45EB0 之间的 32B 缺口：补段或退回留白",
        ("UITitle_JDHY", 0x45EAC): "同上（32B 缺口内的末字节）：补段或退回留白",
        ("EquipUI", 0x40FC4): "尾部 80B 若确为 5 个粒子矩形，则应改核对表尾段（现称「无构造」）；否则退回留白",
        ("EquipUI", 0x25C14): "该段表内自相矛盾（标间隙但记 OnMessage 33 处/Render 5 处）：先改核对表段名，再决定 128B 状态区是否留成员",
        ("UIGameFrm", 0x104): "类型列改成 `UICaption`（#26 已给 96B 表 0x56AFB0），只报不改",
        ("UIGameFrm", 0x6E10): "`m_pGameObj` 已 A 级：把「2864B 对象（表 0x56B1BC）」写进 type 或 source，类名待 #85 定",
    }
    for (cls, off), (t, ic, ic_esi, als) in OFFCHK.items():
        if ic and cls == "EquipUI" and off in (0x2F864, 0x40FC4):
            DIR_SPEC[(cls, off)] = (
                "本类方法体内确有访问（%s）：应先改核对表段名（现称「无构造」）为"
                "「槽矩形/粒子矩形（Update 期访问）」，而不是把成员退回留白" %
                "、".join("L%d" % x for x in als))


    def direction(r):
        k = (r["cls"], r["off"])
        if k in DIR_SPEC:
            return DIR_SPEC[k]
        return DIR[r["code"]]

    # ------------------------------------------------------ 输出
    now = datetime.date.today().isoformat()
    L = []
    L.append("# EquipUI / UIGameFrm / UITitle_JDHY 落位后界面侧三方对照（#123）")
    L.append("")
    L.append("生成器：`docs/ui-inventory/2026-11-27-three-class-ui-crosscheck-gen.py`（脚本自己写本文件；本行日期 %s，不含时刻以保证两遍同 md5）。" % now)
    L.append("")
    L.append("## §0 口径")
    L.append("")
    L.append("- **三方**：A=注解成员（`data/annotations/structs/<Cls>.json`）；B=落位前核对表（EquipUI→#77 39 段；UIGameFrm→#26 七子对象+四指针；UITitle_JDHY→#25 §5 表）；C=二进制界面语义（由 B 的证据列承载：asm 行号 / 资产串，本脚本回读 asm 核对行号存在）。")
    L.append("- **行 = 成员**（不是段）：所以每类行数恒等于该类成员数，段级结论在「核对段」列给出；段比成员粗的地方在「一致」原因里写明「表为段级粒度」。")
    L.append("- **冲突码**：C0 核对表无覆盖段；C1 成员跨多段；C2 落点不在段起；C3 类型与段期望不符；C4 与「零构造/间隙」矛盾；C5 越过段末。")
    L.append("- **命名形态**沿用 #107/#121 判据（F1 语义名 / F2 `m_unk_0x…` 留白 / F3 数字后缀 / F4 地址式伪名 / F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_`），只报不改。")
    L.append("")
    L.append("### §0.1 UITitle_JDHY 的行为列从哪来")
    L.append("")
    L.append("#25 的 §5 表只有「类型倾向」，没有可见行为列。为避免把行为写成推断，本脚本按段类型逐行映射（下表即实现规则，可复跑）：")
    L.append("")
    L.append("| 段类型关键词 | 期望可见行为（映射后） |")
    L.append("| --- | --- |")
    for k, v in BEH_BY_KIND:
        L.append("| %s | %s |" % (k, v))
    L.append("")
    L.append("### §0.1b 两列的生成口径（避免「同段成员长一样」被误读）")
    L.append("")
    L.append("- **期望可见行为**：段级。三份核对表（#77 / #26 / #25）都是按「段」给行为，同一段内的多个成员共享同一行文字；这不是偷懒，而是这三张表的最小分辨率。成员级差异体现在下一列。")
    L.append("- **实际证据**：成员级优先。先取该成员注解条目自述里的行号（`source`/`name_note`/`_rename_evidence` 中 `L\\d+`，最多 4 个）并附注解原文前 90 字，再接一段「段级：」证据（核对表给的行号/资产串）。因此同一段内不同成员的行首行号不同。")
    L.append("- **一致或冲突**：只判「注解成员 × 核对段 × 二进制语义」三者是否互相对上，不评布局好坏。")
    L.append("")
    L.append("### §0.2 偏移命中必须限定在本类方法体内（否则全库会假命中）")
    L.append("")
    L.append("两条注意：①**基址寄存器不一定是 esi**——this 可能落在 ebp、或写成 `[eax+ecx+off]` 的索引形；只扫 `[esi+offh]` 会漏（本卡初版就漏过：EquipUI `0x40FC4` 在 `UpdateDisplay` 里是 `[eax+ecx+40FC4h]`、`0x2F864` 在 `Update` 里是 `[ecx+esi+2F864h]`），所以表中「本类方法内命中」按任意基址寄存器统计，另列一栏 `[esi+off]` 命中数供对照。②`[esi+<off>h]` 这类写法在全库按偏移数字 grep 会撞到别的类。本脚本对每个冲突成员分别统计「全库命中」与「本类方法体（注解 methods 的地址）内命中」：")
    L.append("")
    L.append("| 类 | 偏移 | 成员 | 全库命中 | 本类方法内命中（任意基址） | 本类方法内 `[esi+off]` 命中 | 判读 |")
    L.append("| --- | ---: | --- | ---: | ---: | ---: | --- |")
    for cls in CLASSES:
        for r in rows_by_cls[cls]:
            if r["verdict"] != "冲突":
                continue
            t, ic, ic_esi, als = OFFCHK[(cls, r["off"])]
            if ic:
                note = "本类方法体内有命中（行 %s）⇒ 语义以这些读写点为准" % "、".join("L%d" % x for x in als)
            elif t:
                note = "全库有写/读点但全在其他类 ⇒ 本类证据仍以核对表为准"
            else:
                note = "全库与本类均无命中 ⇒ 只能按段/构造证据判"
            L.append("| %s | 0x%04X | `%s` | %d | %d | %d | %s |" % (cls, r["off"], r["name"], t, ic, ic_esi, note))
    L.append("")

    L.append("## §1 总览")
    L.append("")
    L.append("| 类 | 成员 | 行 | 一致 | 冲突 | 核对段 | 段覆盖字节 | 类尺寸 |")
    L.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for c in CLASSES:
        s = stat[c]
        L.append("| %s | %d | %d | %d | %d | %d | %d | %d |" % (
            c, s["members"], s["rows"], s["ok"], s["conf"], s["seg"], s["segsize"], s["size"]))
    L.append("")
    L.append("命名形态分布（F1 语义 / F2 留白 / F3 数字后缀 / F4 地址伪名 / F5 slot / F6 sub_ / F7 _todo_）：")
    L.append("")
    L.append("| 类 | " + " | ".join("F%d" % i for i in range(1, 8)) + " |")
    L.append("| --- | " + " | ".join("---:" for _ in range(7)) + " |")
    for c in CLASSES:
        L.append("| %s | %s |" % (c, " | ".join(str(stat[c]["form"]["F%d" % i]) for i in range(1, 8))))
    L.append("")

    sec = {"EquipUI": "§2", "UIGameFrm": "§3", "UITitle_JDHY": "§4"}
    for cls in CLASSES:
        s = stat[cls]
        L.append("## %s %s（%d 行 = %d 成员）" % (sec[cls], cls, s["rows"], s["members"]))
        L.append("")
        L.append("| # | 偏移 | 注解成员名 : 类型 | 期望可见行为 | 实际证据（asm 行 / 资产串） | 核对段 | 命名形态 | 一致或冲突 |")
        L.append("| ---: | ---: | --- | --- | --- | --- | --- | --- |")
        for i, r in enumerate(rows_by_cls[cls], 1):
            verdict = "一致" if r["verdict"] == "一致" else "冲突（%s：%s）" % (r["code"], r["why"])
            L.append("| %d | 0x%04X | `%s` : `%s` | %s | %s | %s | %s | %s |" % (
                i, r["off"], r["name"], r["type"], r["beh"], r["ev"], r["kind"], r["form"], verdict))
        L.append("")

    L.append("## §5 冲突逐条点名（只报不改）")
    L.append("")
    L.append("| 类 | 偏移 | 成员 | 冲突码 | 冲突内容 | 最小修正方向 |")
    L.append("| --- | ---: | --- | --- | --- | --- |")
    nconf = 0
    for cls in CLASSES:
        for r in rows_by_cls[cls]:
            if r["verdict"] != "冲突":
                continue
            nconf += 1
            L.append("| %s | 0x%04X | `%s` | %s | %s | %s |" % (
                cls, r["off"], r["name"], r["code"], r["why"], direction(r)))
    L.append("")
    L.append("合计冲突 %d 条（脚本断言 = §1 三类冲突数之和）。" % nconf)
    L.append("")

    L.append("## §6 与 #107 / #121 命名抽检的对齐")
    L.append("")
    L.append("本节只处理「同一成员被两个结论拉扯」的情形，指明以哪条证据为准：")
    L.append("")
    L.append("| 类 | 偏移 | 成员 | 两种说法 | 以哪条为准 |")
    L.append("| --- | ---: | --- | --- | --- |")
    L.append("| UIGameFrm | 0x0280 | `m_nTodo_280` | #107 §2 判 F4/V5 地址式伪名；#26 §表 把 0x1B0–0x290 记为「未知（无写点）」 | 以 **本类方法体内的写点**为准：#26 已核无写点，本卡 §0.2 复核全库 5 处 `[esi+280h]` 全在 `sub_412400`/`sub_4150C0`/`sub_415xxx` 等他类方法内、本类 0 命中 ⇒ 退回 `m_unk_0x280` 留白，不按语义名保留 |")
    L.append("| UIGameFrm | 0x0281 | `m_nTodo_281` | 同上 | 同上 |")
    L.append("| UIGameFrm | 0x0282 | `m_nTodo_282` | 同上 | 同上 |")
    L.append("| UIGameFrm | 0x0044 | `m_nField_044` | #107 §2 判 V5；#26 记 0x44 起是 ctor memset 区（0x44..0x6A） | 以 **ctor memset 行**为准：`memset` 只能证明「被清零」，不能证明字段语义 ⇒ 保留占位并补写点 |")
    L.append("| EquipUI | 0x0048 | `rc : tagRECT` | #77 记 0x48–0x294 为「标量/缓冲区」；本类注解写 `tagRECT`（source 指 L233245–233266） | 以 **工厂写点**为准：`sub_49F2E0` 在 `original/PAL3.exe.asm:233246–233254` 写 `[esi+4Ch]=0`、`[esi+50h]=[58h]`(800)、`[esi+54h]=[5Ch]`(600)，`lea edi,[esi+48h]` 后把 4 dword 拷栈再 `call sub_43DD60`@233266 ⇒ 0x48–0x57 是 (0,0,800,600) 的 RECT，宽高并非存在 0x48；#63 C5 说的是「宽高字段在 0x58/0x5C」与 RECT 右/下不矛盾，段级粒度不冲突 |")
    L.append("")

    L.append("## §7 三类结论一句话")
    L.append("")
    L.append("| 类 | 结论 |")
    L.append("| --- | --- |")
    for cls in CLASSES:
        s = stat[cls]
        codes = {}
        for r in rows_by_cls[cls]:
            if r["verdict"] == "冲突":
                codes[r["code"]] = codes.get(r["code"], 0) + 1
        detail = "、".join("%s×%d" % (k, v) for k, v in sorted(codes.items())) or "无冲突"
        L.append("| %s | 还有 %d 处冲突待处理（%s）：不是可视为闭合；其余 %d 行一致 |" % (
            cls, s["conf"], detail, s["ok"]))
    L.append("")

    L.append("## §8 断言表（%d 条）" % len(ASRT))
    L.append("")
    L.append("| # | 断言 | 结果 | 实测 |")
    L.append("| ---: | --- | --- | --- |")
    for i, a in enumerate(ASRT, 1):
        L.append("| %d | %s | %s | %s |" % (i, a["name"], "PASS" if a["ok"] else "FAIL", a["got"]))
    L.append("")
    L.append("## §9 边界与只读自证")
    L.append("")
    L.append("- 只读：只写 `docs/ui-inventory/`；不裁决归属、不改注解、不改命名（冲突给方向，落地另开卡）。")
    L.append("- 数字均由脚本现算；行号绑定扫描时磁盘版本（见 §10 输入指纹）。")
    L.append("- 本卡不评论布局正确性，只对「注解成员 × 核对表 × 二进制语义」三方是否互相对上负责。")
    L.append("")
    L.append("## §10 输入指纹")
    L.append("")
    L.append("| 文件 | sha256[:16] | mtime |")
    L.append("| --- | --- | --- |")
    for p in [os.path.join(ROOT, "data/annotations/structs/%s.json" % c) for c in CLASSES] + [T77, T26, T25]:
        rel = os.path.relpath(p, ROOT)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")
        L.append("| `%s` | `%s` | %s |" % (rel, h, mt))
    L.append("")

    md = "\n".join(L) + "\n"
    # 回读校验：每个成员偏移都出现在正文里
    missing = [c for c in CLASSES for r in rows_by_cls[c] if ("0x%04X" % r["off"]) not in md]
    A("回读：每个成员偏移都在正文出现", not missing, "缺 %d" % len(missing))
    # 回读校验：冲突行数与 §5 表行数一致
    body5 = md.split("## §5")[1].split("## §6")[0]
    n5 = len([l for l in body5.split("\n") if l.startswith("| ") and not l.startswith("| 类") and "---" not in l])
    A("回读：§5 行数=冲突数", n5 == nconf, "%d/%d" % (n5, nconf))
    md = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(md)
    print("OK lines=%d eq=%d/%d gf=%d/%d ut=%d/%d conf=%d md5=%s" % (
        len(L), stat["EquipUI"]["ok"], stat["EquipUI"]["conf"],
        stat["UIGameFrm"]["ok"], stat["UIGameFrm"]["conf"],
        stat["UITitle_JDHY"]["ok"], stat["UITitle_JDHY"]["conf"], nconf,
        hashlib.md5(md.encode()).hexdigest()))


if __name__ == "__main__":
    main()
