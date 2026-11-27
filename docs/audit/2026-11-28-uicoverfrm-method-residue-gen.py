#!/usr/bin/env python3
"""#166 UICoverFrm 六个旧类方法残留定谳：语料引用计数 + 结论表（只读，脚本生成）。

输出 Markdown 表；断言 6 行、每个方法 max disp>=0x329C、无 vtable 槽。
"""
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANN = os.path.join(ROOT, "data/annotations/structs/UICoverFrm.json")

# (地址, 方法名, 目标类, 目标类证据1, 证据2)
METHODS = [
    ("0x44C8A0", "UpdateAnimation", "UIScenePanel",
     "caller 0x44DB70=UIScenePanel::StopAllSounds，`mov ecx,esi` 调用",
     "本类成员 0x36E8/0x36EC/0x36F4/0x36F8/0x36FC/0x3700/0x3798 均在 UIScenePanel(14,236) 内"),
    ("0x44C840", "SetDefaultValues", "UIScenePanel",
     "caller 0x44DB70（同上）与 0x44DFC0（表 0x56B004 槽4 OnMessage），均 `mov ecx,esi`",
     "写 0x36E8..0x36FC、0x3700 UIStatic、0x3798 uchar；UIScenePanel 同名成员在册"),
    ("0x44DB50", "SetCoverTexture", "UIScenePanel",
     "体写 `[ecx+3648h]=1`、`[ecx+364Ch]=eax`；0x364C=UIScenePanel::m_pCoverTexture",
     "调用者 0x454590 以 `ecx=[esi+14C0]` 传入，宿主为 UIScenePanel 持有对象；max 0x364C < 0x379C"),
    ("0x44FF20", "FindActiveSlot", "UIGameFrm",
     "调用点 `mov ecx,offset dword_DB9FD0`（g_gamefrm）",
     "体从 +0x3908 按 +0x8E0 扫 6 槽返回 +0x38D0；UIGameFrm::UIEmote[6]@0x38D0 6×0x8E0=13,632"),
    ("0x527230", "UpdateClouds", "SkillUI",
     "caller 0x526A40=SkillUI vtable 0x5706CC 槽6 OnMessage（raw 0x5706E4=0x526A40），`mov ecx,esi`",
     "体访问 0x3AA0/0x3AA4/0x3AA8/0x3AAA/0x3AAC/0x3AB0/0x3AB8；SkillUI 有 0x3AAC m_nSlotInitialMode、0x3AB8 m_nSlotMode"),
    ("0x527370", "ResetStarFrames", "SkillUI",
     "caller 0x526A40（同一 vtable 槽）`mov ecx,esi`",
     "体访问 0x3AAA/0x3AAC/0x1820；SkillUI 有 m_nSlotInitialMode@0x3AAC、m_animState[8]@0x1820"),
]
ROOTS = ["asm/pal3/decomp", "pal3/src"]
ASM = os.path.join(ROOT, "original/PAL3.exe.asm")
EXPECT_MAX = {"0x44C8A0": 0x3798, "0x44C840": 0x3798, "0x44DB50": 0x364C,
              "0x44FF20": 0x3908, "0x527230": 0x3AAC, "0x527370": 0x3AAA}


def asm_max_disp(addr):
    text = open(ASM, encoding="utf-8", errors="ignore").read()
    pat = re.compile(r"^sub_%s\s+proc\b" % addr[2:].upper(), re.M)
    m = pat.search(text)
    assert m, "asm 缺 proc " + addr
    end = text.find("endp", m.end())
    body = text[m.start():end]
    vals = [int(x, 16) for x in re.findall(r"\+([0-9A-Fa-f]+)h\s*\]", body)]
    return max(vals) if vals else 0


def corpus_files(name):
    pat = re.compile(r"UICoverFrm::" + re.escape(name) + r"\b")
    hits = []
    for root in ROOTS:
        base = os.path.join(ROOT, root)
        for dp, _, files in os.walk(base):
            for f in files:
                if not f.endswith((".json", ".cpp", ".h")):
                    continue
                p = os.path.join(dp, f)
                try:
                    text = open(p, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                n = len(pat.findall(text))
                if n:
                    hits.append((os.path.relpath(p, ROOT), n))
    return sorted(hits)


def corpus_counts(name):
    hits = corpus_files(name)
    dec = sum(n for p, n in hits if p.startswith("asm/"))
    src = sum(n for p, n in hits if p.startswith("pal3/"))
    return dec, src


def _unused(name):
    pat = re.compile(r"UICoverFrm::" + re.escape(name) + r"\b")
    dec = src = 0
    for root in ROOTS:
        base = os.path.join(ROOT, root)
        for dp, _, files in os.walk(base):
            for f in files:
                if not f.endswith((".json", ".cpp", ".h")):
                    continue
                try:
                    text = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                n = len(pat.findall(text))
                if root.startswith("asm/"):
                    dec += n
                else:
                    src += n
    return dec, src


def main():
    ann = json.load(open(ANN, encoding="utf-8"))
    methods = ann.get("methods") or {}
    by_addr = {}
    for key, m in (methods.items() if isinstance(methods, dict) else []):
        addr = m.get("addr", key)
        by_addr[int(addr, 16) if isinstance(addr, str) else int(addr)] = m
    rows = []
    for addr, name, cls, ev1, ev2 in METHODS:
        m = by_addr.get(int(addr, 16))
        assert m, "annotation 缺方法 " + addr
        assert m.get("name") == name, (addr, m.get("name"))
        max_disp = asm_max_disp(addr)
        assert max_disp == EXPECT_MAX[addr], (name, hex(max_disp))
        assert max_disp >= 0x329C, (name, hex(max_disp))
        slots = [v for v in (m.get("vtable_slots") or [])]
        assert not slots, (name, slots)
        dec, src = corpus_counts(name)
        rows.append((addr, name, max_disp, cls, dec, src, ev1, ev2))
    assert len(rows) == 6
    lines = [
        "| 地址 | 方法 | max disp | ≥0x329C | vtable 槽 | 语料 UICoverFrm:: 次数（decomp / pal3/src） | 定谳 | 目标类证据 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for addr, name, max_disp, cls, dec, src, ev1, ev2 in rows:
        lines.append("| %s | %s | 0x%X | 是 | 无 | %d / %d | 重挂 %s | %s；%s |" %
                     (addr, name, max_disp, dec, src, cls, ev1, ev2))
    table = "\n".join(lines)
    print("METHODS 6  ALL_GE_329C True  ALL_NO_SLOT True")
    print(table)
    print("TABLE_MD5", hashlib.md5(table.encode("utf-8")).hexdigest())
    print("\n### 语料文件清单（仅 asm/pal3/decomp 与 pal3/src）")
    for addr, name, *_ in rows:
        print("\n**%s %s**" % (addr, name))
        for p, n in corpus_files(name):
            print("- `%s` × %d" % (p, n))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
