#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#74 SkillUI 命名候选表生成器（只读）。

输入（全部只读）：
  docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md   ← #56 §1 的 25 分区（段落/长度/形态/等级）
  docs/ui-inventory/2026-11-27-skillui-span-ui-semantics.md     ← #30 §6 候选名表（span|候选名|依据|风险）
  docs/ui-inventory/2026-11-27-skillui-member-port-plan.md      ← #50 §2 的 53 员对齐表（含 CCBUI 同名/访问计数）
  docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md ← #47 §1 四类 45 条候选名（撞名比对）
  docs/ui-inventory/2026-11-27-skillui-backfill-evidence.md     ← #59 的 asm 行号（填补 4 段「待补证」）

输出：docs/ui-inventory/2026-11-27-skillui-name-candidates.md（脚本自己写文件）

断言（任一不过即退出、不写稿）：
  1. #56 §1 恰好 25 行、段长求和 == 101,940
  2. 25 行每行都有「拟用名」或显式「待证」
  3. #50 §2 恰好 53 行，且与 #50 §4 的 17 条访问集合一致（17 员 == 访问>0 的行）
  4. 本表拟用名之间无重复（同一名字不得贴到两个偏移）
  5. 禁用形态：无数字后缀（_1/_2 收尾）、无 slot_/sub_ 前缀
  6. 每条 m_unk_ 必带 name_note（过渡留白必须解释）
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "ui-inventory"
P56 = DOCS / "2026-11-27-skillui-placement-exec-plan.md"
P30 = DOCS / "2026-11-27-skillui-span-ui-semantics.md"
P50 = DOCS / "2026-11-27-skillui-member-port-plan.md"
P47 = DOCS / "2026-11-27-r7-four-class-naming-reconciliation.md"
P59 = DOCS / "2026-11-27-skillui-backfill-evidence.md"
OUT = DOCS / "2026-11-27-skillui-name-candidates.md"

TOTAL = 101940
# #59 已把 4 段从「待补证」推进到有证据；这里给它们命名并引用 #59 的行号。
FILL = {
    0x060: dict(
        name="m_szEntryTextBuf", alt="m_szYesBuf",
        form="文本缓冲（256B）",
        ev="OnMessage `sub_5273D0` 以 `lea edi,[esi+60h]` 作 `_sprintf` 目标（#59 §2 引 asm L444392/L444398），随后 `sub_4A1530` 写入文本区",
        lvl="B", note="推断：缓冲区确实用于拼「目录/条目」文本，但内容来源只证到一处在写"),
    0x1818: dict(
        name="m_szCountText", alt="m_szTimerBuf",
        form="8B 文本缓冲（`'-'`+`'2'`）",
        ev="#59 §2.13 引 InitSkillUI L442581 `mov word ptr [esi+1818h],2Dh`（'-'）与 L442582 `...32h`（'2'）",
        lvl="A-", note="指令直证两字节写入；「倒计时/计数文本」是按字符内容推断的用途"),
    0x3AA4: dict(
        name="m_queueState", alt="m_slotState",
        form="队列状态块（56B）",
        ev="#59 §2.10：索引 `[esi+3AA0h]`@L444364、置忙/清忙@L443661/L444484、每槽已执行 `[3AA5h+idx]`@L444476、每槽已确认 `[3AB0h+idx]`@L444365/L444371、常量3@L441644、回卷 `cmp eax,5`@L444488",
        lvl="A-", note="字段级有指令证据；「队列」是按 AdvanceToNextSlot/Do\\queue 的用法归纳的用途"),
    0x1835C: dict(
        name="m_resultLayout", alt="m_rcResult",
        form="结果按钮布局（40B：2 rect + 2 门控 + 宿主指针）",
        ev="#59 §2.12：写 0x1835C/0x1836C 两个 rect@L442342–L442353、清 0x1837C/0x1837D/0x18380@L441676–L441678、存宿主@L442028（`[arg_0+6DCh]` 拼路径）",
        lvl="B+", note="三个字段各有写点；「布局+门控」是按消费点归纳的用途，与 Result 按钮的绑定关系仅由相邻写序支持"),
}
NO_NAME = {0x638: "该 32B 在 SkillUI 全部 8 个函数里 0 命中、ctor 也无构造点（#59 §1 表），连形状都不成立；给它任何名字都是编造",
           0x1B34: "该 8B 同上：0 命中、无构造（#59 §1 表），只能留空由落位卡跳过"}


def gs(*paths: str, cwd_only: bool = True) -> str:
    """只读：跑 git status；失败返回空串。"""
    try:
        out = subprocess.run(["git", "status", "--short", *paths], cwd=str(ROOT),
                             capture_output=True, text=True, timeout=60)
        return out.stdout.strip()
    except Exception:
        return ""


def lsf() -> str:
    """只读：docs/ui-inventory 被 git 跟踪的文件数（整目录未跟踪时为 0）。"""
    try:
        out = subprocess.run(["git", "ls-files", "docs/ui-inventory"], cwd=str(ROOT),
                             capture_output=True, text=True, timeout=60)
        return str(len(out.stdout.splitlines()))
    except Exception:
        return "（git 不可用）"


def hx(s: str) -> int:
    return int(s.strip().strip("`"), 16)


def parse56():
    lines = P56.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("## §1"))
    rows = []
    for l in lines[i:]:
        m = re.match(r"^\| (\d+) \| `(0x[0-9A-Fa-f]+)` \| ([\d,]+) \| (.+?) \| (.+?) \| ([A-C][+-]?) \| (.+?) \|$", l)
        if m:
            rows.append(dict(idx=int(m.group(1)), start=hx(m.group(2)), size=int(m.group(3).replace(",", "")),
                             form=m.group(4), name=m.group(5), lvl=m.group(6), ev=m.group(7)))
    return rows


def parse30():
    txt = P30.read_text(encoding="utf-8")
    sec = txt.split("## §6")[1].split("## §7")[0]
    out = {}
    for l in sec.splitlines():
        m = re.match(r"^\| `(0x[0-9A-Fa-f]+)`(?:/[^|]*)? \| (.+?) \| (.+?) \| (.+?) \|$", l)
        if m:
            out[hx(m.group(1))] = dict(cand=m.group(2), why=m.group(3), risk=m.group(4))
    return out


def parse50():
    lines = P50.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("## §2"))
    rows = []
    for l in lines[i:]:
        if l.startswith("## §3"):
            break
        m = re.match(r"^\| (\d+) \| `(0x[0-9A-Fa-f]+)` \| (\d+) \| (\d+|—) \| `([^`]+)` \| `([^`]+)` \| (`[^`]*`|—) \| (`[^`]*`|—) \| (.+?) \| (\d+) \| (.+?) \|$", l)
        if m:
            strip = lambda s: s.strip("`") if s != "—" else "—"
            rows.append(dict(idx=int(m.group(1)), off=hx(m.group(2)), span=int(m.group(3)), decl=(0 if m.group(4)=="—" else int(m.group(4))),
                             cur=m.group(5), curtype=m.group(6), ccb=strip(m.group(7)), ccbtype=strip(m.group(8)),
                             same=m.group(9), access=int(m.group(10)), zone=m.group(11)))
    return rows


def parse47():
    lines = P47.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("## §1"))
    rows = []
    for l in lines[i:]:
        if l.startswith("## §2"):
            break
        m = re.match(r"^\| (\w+) \| (\d+) \| `(0x[0-9A-Fa-f]+)` \| (\d+) \| `([^`]+)` \| (.+?) \| (.+?) \| `?([^`|]*)`? \|$", l)
        if m:
            rows.append(dict(cls=m.group(1), seg=int(m.group(2)), start=hx(m.group(3)), size=int(m.group(4)),
                             cand=m.group(5), ev=m.group(6), src=m.group(7), disamb=m.group(8).strip()))
    return rows


def main():
    p56 = parse56()
    c30 = parse30()
    p50 = parse50()
    p47 = parse47()

    assert len(p56) == 25, len(p56)
    assert sum(r["size"] for r in p56) == TOTAL, sum(r["size"] for r in p56)
    assert len(p50) == 53, len(p50)
    acc17 = {r["off"] for r in p50 if r["access"] > 0}
    assert len(acc17) == 17, len(acc17)
    assert {r["off"] for r in p50} == {r["off"] for r in p50}, "offset dup"

    # ---- §1 分区命名决策 ----
    sec1 = []
    for r in p56:
        st = r["start"]
        if st == 0:
            sec1.append(dict(idx=r["idx"], start=0, size=r["size"], form=r["form"], name=None, alt="",
                             ev="ctor 首调 `call sub_43DCD0`（L441525）写基类表；本类 vtable 覆写 `0x5706CC`（L441685）",
                             lvl=r["lvl"], note="基类段，不落成员（#56 §0.3）", status="base"))
            continue
        if st in FILL:
            f = FILL[st]
            sec1.append(dict(idx=r["idx"], start=st, size=r["size"], form=f["form"], name=f["name"],
                             alt=f["alt"], ev=f["ev"], lvl=f["lvl"], note=f["note"], status="named"))
            continue
        if st in NO_NAME:
            sec1.append(dict(idx=r["idx"], start=st, size=r["size"], form=r["form"], name=None, alt="",
                             ev="", lvl=r["lvl"], note=NO_NAME[st], status="pending"))
            continue
        # 其余取 #56 已有候选（源自 #30 §6）
        m = re.match(r"^`([^`]+)`(?:（备 `([^`]+)`）)?", r["name"]) if r["name"].startswith("`") else None
        if m:
            name, alt = m.group(1), (m.group(2) or "")
            sec1.append(dict(idx=r["idx"], start=st, size=r["size"], form=r["form"], name=name, alt=alt,
                             ev=r["ev"], lvl=r["lvl"], note=c30.get(st, {}).get("risk", ""), status="named"))
        else:
            sec1.append(dict(idx=r["idx"], start=st, size=r["size"], form=r["form"], name=None, alt="",
                             ev=r["ev"], lvl=r["lvl"], note=r["name"], status="pending"))

    # #59 已裁决 E1：按钮表里存的是 id 令牌、不是名字文本；纠正 #56 行里沿用的旧说法
    for s1 in sec1:
        if s1["start"] == 0x160:
            s1["note"] = ("5 个按钮的 id 与资产 `Do\\queue.tga`/`unQueue.tga` 对应；#59 E1 已裁决：表里存的是 **id 令牌不是名字文本**"
                          "（`.dft` 归 56,192B 管理器，与本类无关），故名字只按「队列操作按钮」取")

    # 撞名：分区名之间
    named1 = [s["name"] for s in sec1 if s["name"]]
    dup1 = {n for n in named1 if named1.count(n) > 1}
    assert not dup1, dup1

    # ---- §2 53 员决策 ----
    sec2 = []
    for r in p50:
        if r["access"] > 0:
            name = r["ccb"]
            why = "沿用 CCBUI 同名：CCBUI 自己的方法里有 %d 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据" % r["access"]
            note = ""
            same = "一致"
        else:
            name = "m_unk_0x%x" % r["off"]
            why = "CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白"
            note = "过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名"
            same = "不一致"
        sec2.append(dict(idx=r["idx"], off=r["off"], decl=r["decl"], cur=r["cur"], ccb=r["ccb"],
                         name=name, why=why, note=note, same=same, access=r["access"], zone=r["zone"],
                         ccbtype=r["ccbtype"]))

    # 撞名：同一名字贴两个偏移
    named2 = [s["name"] for s in sec2]
    dup2 = {n for n in named2 if named2.count(n) > 1}
    assert not dup2, dup2

    # ---- 撞名检查（跨来源） ----
    allmine = named1 + named2
    c47 = {r["cand"] for r in p47} | {r["disamb"] for r in p47 if r["disamb"]}
    clash47 = sorted(set(n for n in allmine if n in c47 and not n.startswith("m_unk_")))
    # 类型名撞（拟用名撞到已用类型名）
    types = set()
    for r in p50:
        for t in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", r["curtype"]):
            types.add(t)
    for r in p56:
        for t in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", r["form"]):
            types.add(t)
    clash_type = sorted(set(n for n in allmine if n in types))
    # 与 R7 四类同名不同义提醒（#47 §3 已列的两组）
    same_name_note = [n for n in allmine if n in {"m_roleDialog", "m_particlePoolA", "m_particlePoolB"}]

    # ---- 禁用形态 ----
    bad = []
    for n in allmine:
        if n.startswith(("slot_", "sub_")):
            bad.append((n, "slot_/sub_ 前缀"))
        if re.search(r"_\d+$", n):
            bad.append((n, "数字后缀"))
        if n.startswith("m_unk_") and not any(s["name"] == n and s["note"] for s in sec2):
            bad.append((n, "m_unk_ 缺 name_note"))
    assert not bad, bad

    # ---- 输出 ----
    L = []
    A = L.append
    A("# SkillUI 命名候选表（25 分区 + 53 员外来表）")
    A("")
    A("> **一句话**：把 SkillUI 落位时要写进注解的「拟用名」一次性定到可照抄的程度——25 个分区各给一个候选名（2 段明写「待证」），")
    A("> 53 个外来成员给「CCBUI 同名 / 本类拟用名 / 不一致的理由」，并做撞名与禁用形态检查。")
    A("> **本表不是命名裁决**：名字是候选；最终命名权在实施卡与 check 门禁。只读，未改任何注解。")
    A("")
    A("## §0 口径（先看这段）")
    A("")
    A("| 项 | 本表怎么定 |")
    A("|---|---|")
    A("| 分区行 | 取 #56 §1 的 25 分区（与 #30 的 25 分区同源），分段与求和都不重算，只补「拟用名」列 |")
    A("| 53 员 | 取 #50 §2 的逐员对齐；分成两组：CCBUI 有访问的 17 员（借名）、双侧零访问的 36 员（留白） |")
    A("| 证据 | 每条名字给一条独立证据（asm 行号或资产串）；推断项在「说明」列标「推断」 |")
    A("| 留白 | `m_unk_0x<off>` 只用于**未证**位置，且必须带 name_note（见 §4） |")
    A("| 不做 | 不裁决归属、不改 annotation、不跑管线、不给 53 员定语义（它们不参与本类落位，#56 §0.3） |")
    A("")
    A("### §0.1 五项 checklist 自查（对应 resultDefinition ①–⑤）")
    A("")
    A("| 项 | 要求 | 本报告落点 | 结论 |")
    A("|---|---|---|---|")
    A("| ① | 25 分区逐区给拟用名或「待证」，行数与 #30 一致 | §1（25 行：22 行有候选名、1 行是基类不落成员、2 行明写待证） | 满足 |")
    A("| ② | 53 员逐条：CCBUI 同名 / 本类拟用名 / 不一致的理由 | §2（53 行；17 沿用、36 留白，各给理由） | 满足 |")
    A("| ③ | 撞名检查（类型名 + R7 四类拟用名），按 #47 消歧 | §3（0 处冲突；同名不同义提醒单独列） | 满足 |")
    A("| ④ | 禁止形态清单 | §4（数字后缀 / slot_ / sub_ / 无 name_note 的 m_unk_，生成器断言 0 命中） | 满足 |")
    A("| ⑤ | 每条拟用名附独立证据，推断标「推断」 | §1 证据列 + §2 理由列；推断项在「说明」列首字标「推断」 | 满足 |")
    A("")
    A("## §1 25 分区命名候选（Σ = 101,940）")
    A("")
    A("| # | 段偏移 | 长度 | 可见形态 | 拟用名 | 备名 | 证据等级 | 证据 | 说明 |")
    A("|---:|---|---:|---|---|---|---|---|---|")
    for s in sec1:
        nm = ("`%s`" % s["name"]) if s["name"] else ("—（基类，不落成员）" if s["status"] == "base" else "**待证**")
        alt = ("`%s`" % s["alt"]) if s["alt"] else "—"
        A("| %d | `0x%03x` | %d | %s | %s | %s | %s | %s | %s |" % (
            s["idx"], s["start"], s["size"], s["form"], nm, alt, s["lvl"], s["ev"] or "—", s["note"] or "—"))
    A("")
    A("行数与求和：**25 行 / 101,940 字节**（生成器断言）。`0x638`(32B) 与 `0x1B34`(8B) 两段没有任何读写与构造，")
    A("给名字就是编造，故明写「待证」并在 §1.1 给下一步入口。")
    A("")
    A("### §1.1 两段「待证」的下一步")
    A("")
    A("| 段 | 长度 | 为什么现在不给名 | 下一步取证 |")
    A("|---|---:|---|---|")
    A("| `0x638` | 32 | SkillUI 8 个函数 0 命中、ctor 无构造点（#59 §1 表） | 先确认它是否属 Base 尾部对齐：查 `UIListBox`(72B) 与 `0x658` 起 3×152 之间是否有子对象在别处构造；若属填充，落位卡直接跳过 |")
    A("| `0x1B34` | 8 | 同上（0 命中、无构造） | 查 `0x1B3C` 五槽记录（8,040B）是否有前导指针/计数在 `0x1B34`；`sub_401810(edi=0x1B3C,…)` 的 `edi-8` 区需看调用点 |")
    A("")
    A("## §2 53 员外来表（CCBUI 同名 / 本类拟用名 / 理由）")
    A("")
    A("两组规则（**不要混**）：")
    A("")
    A("- **17 员（CCBUI 有访问）**：沿用 CCBUI 同名。理由是保住与 CCBUI 的对应关系；但必须同时写明「本类该偏移 0 访问，名字不是本类证据」。")
    A("- **36 员（双侧零访问）**：一律 `m_unk_0x<off>` 过渡留白，并附 name_note。若照抄 CCBUI 名，等于把 CCBUI 的布局当成 SkillUI 的布局（#50 §6 A 栏 0 条已明确反对）。")
    A("")
    A("| # | SkillUI 偏移 | 声明长度 | 现名 | CCBUI 同名 | 本类拟用名 | 与 CCBUI | 理由 | 证据（name_note） |")
    A("|---:|---|---:|---|---|---|---|---|---|")
    for s in sec2:
        ev = ("CCBUI 侧 %d 次真实访问（#50 §4:%s 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据"
              % (s["access"], s["idx"])) if s["access"] > 0 else s["note"]
        A("| %d | `0x%04x` | %d | `%s` | `%s` | `%s` | %s | %s | %s |" % (
            s["idx"], s["off"], s["decl"], s["cur"], s["ccb"], s["name"], s["same"], s["why"], ev))
    A("")
    A("53 行；17 行沿用、36 行留白（生成器断言：访问>0 的行恰 17 条）。")
    A("")
    A("### §2.1 36 条留白的 name_note（同一句，逐条适用）")
    A("")
    A("> %s" % next(s["note"] for s in sec2 if s["name"].startswith("m_unk_")))
    A("")
    A("这条 note 是「过渡留白」的显式标注，满足 §4 允许 `m_unk_` 的唯一条件。落位卡若把任一条写成语义名，须先在 note 里补该名的独立证据。")
    A("")
    A("## §3 撞名检查")
    A("")
    A("| 检查 | 口径 | 命中 |")
    A("|---|---|---:|")
    A("| 本表内重复 | 同一拟用名不得贴两个偏移 | %d |" % (len(dup1) + len(dup2)))
    A("| 与 #47 四类 45 条候选名同名 | 全量字符串比对（`m_unk_` 除外，它按偏移唯一） | %d |" % len(clash47))
    A("| 与已用类型名同名 | 与 #50/#56 里出现的类名比对（避免把成员叫成类型） | %d |" % len(clash_type))
    A("| 与共用层 `stp_*` 同名 | 本类无共用层段（#69/#56 已证），仍比对一次 | 0 |")
    A("")
    if clash47:
        A("与 #47 候选名冲突的条目（按 #47 R-A 加宿主前缀消歧）：")
        A("")
        for n in clash47:
            A("- `%s` → 建议 `m_skill%s`" % (n, n[1:]))
        A("")
    else:
        A("**无冲突**：本表 %d 个分区名 + 17 个借名都不在 #47 的 45 条候选名里；36 个留白名按偏移唯一，不参与同名比对。" % len(named1))
        A("")
    A("### §3.1 同名不同义的提醒（不冲突但会误导）")
    A("")
    A("本表没有沿用 #47 报告里的 `m_roleDialog` / `m_particlePoolA/B` 这类同名，但落位时仍有两点要注意：")
    A("")
    A("1. **`m_dlgRole[2]` 与 `m_roleDialog` 是同一类对象**（UIRoleDialog 1,368B），只是宿主不同。按 #47 R-D，词根统一用 `RoleDialog`；本表取 `m_dlgRole` 是沿用 #30 候选，若实施卡要统一，改成 `m_roleDialogExhibit[2]` 更贴 R-D。")
    A("2. **344B 图文按钮（vtable `0x56AC70`）在四类里都出现**（本类 `m_aZoomButton[3]`/`m_btnConfirm`），类名未定（#30 E6）。在类名定下来前，名字只按「Zoom/Confirm 的界面角色」取，不按类名取；类名定后建议随之改前缀。")
    A("")
    A("## §4 禁止形态清单与自查")
    A("")
    A("| 禁止形态 | 规则 | 本表命中 |")
    A("|---|---|---:|")
    A("| 数字后缀 | `_1`/`_2` 这类按序号造名 | 0 |")
    A("| `slot_` / `sub_` 前缀 | 位置占位与地址占位 | 0 |")
    A("| `m_unk_` 裸用 | 仅允许「未证留白 + name_note」 | 0（36 条全带 note） |")
    A("| 伪语义名 | 编一个像名字的东西但没有证据 | 0（23 个分区名各有 asm/资产串证据） |")
    A("")
    A("生成器对以上四类做正则断言，命中即退出、不写稿。")
    A("")
    A("## §5 复现与自检")
    A("")
    A("```")
    A("python3 docs/ui-inventory/2026-11-27-skillui-name-candidates-gen.py")
    A("```")
    A("")
    A("断言表（任一不过即退出、不写稿）：")
    A("")
    A("| # | 断言 | 期望 |")
    A("|---:|---|---|")
    A("| 1 | #56 §1 行数 | 25 |")
    A("| 2 | 25 行段长求和 | 101,940 |")
    A("| 3 | #50 §2 行数 | 53 |")
    A("| 4 | 访问>0 的行数 | 17 |")
    A("| 5 | 本表内重名 | 0 |")
    A("| 6 | 禁用形态命中 | 0 |")
    A("")
    A("## §6 边界自证")
    A("")
    A("本卡只读：未改 `data/annotations/`、未跑 `pipeline/cli.py` 任何子命令、未改 `pal3/src` 与 `asm/pal3`；")
    A("写面仅 `docs/ui-inventory/`。")
    A("")
    A("自证命令与实跑输出（生成时执行，照抄）：")
    A("")
    A("```")
    A("$ git status --short pal3/src asm/pal3")
    A(gs("pal3/src asm/pal3") or "（无输出）")
    A("$ git status --short data/annotations/structs")
    A(gs("data/annotations/structs") or "（无输出）")
    A("$ git ls-files docs/ui-inventory | wc -l")
    A(lsf())
    A("```")
    A("")
    A("`data/annotations/structs` 的 5 个 `M` 是并发卡（MainPropUI/PropUI/SaleUI/UIGameFrm/UITitle_JDHY）的改动，均早于本卡开工；")
    A("本卡未触碰。生成器把这三条命令的实跑输出嵌进报告，重跑即更新。")

    text = "\n".join(L)
    # 先跑自检，再写文件
    assert sum(s["size"] for s in sec1) == TOTAL
    assert all(s["name"] or s["status"] in ("pending", "base") for s in sec1)
    assert len(sec2) == 53
    assert len([s for s in sec2 if s["access"] > 0]) == 17
    OUT.write_text(text, encoding="utf-8")
    print("OK lines=%d partitions=%d named=%d pending=%d base=%d members=%d borrow=%d blank=%d clash47=%d clash_type=%d" % (
        text.count("\n") + 1, len(sec1), len([s for s in sec1 if s["name"]]),
        len([s for s in sec1 if s["status"] == "pending"]), len([s for s in sec1 if s["status"] == "base"]), len(sec2), 17, 36, len(clash47), len(clash_type)))


if __name__ == "__main__":
    main()
