#!/usr/bin/env python3
"""#177 UICoverFrm 六个旧类方法收口（按 #166 定谳重挂）。

- UICoverFrm.methods 删除 6 条（0x0044c8a0/0x0044c840/0x0044db50/0x0044ff20/0x00527230/0x00527370）
- UIScenePanel.methods 增 3 条（UpdateAnimation/SetDefaultValues/SetCoverTexture）
- UIGameFrm.methods  增 1 条（FindActiveSlot）
- SkillUI.methods    增 2 条（UpdateClouds/ResetStarFrames）

幂等：目标类已存在同地址则跳过写入；源类已无该地址则跳过删除。
无参 = DRY-RUN，--apply 才写盘。
"""
import json
import os
import sys

def _find_root():
    d = os.path.abspath(os.getcwd())
    while d != "/":
        if os.path.isdir(os.path.join(d, "data", "annotations", "structs")):
            return d
        d = os.path.dirname(d)
    raise SystemExit("找不到仓库根（data/annotations/structs）")

ROOT = _find_root()

SRC = "UICoverFrm"
MOVES = {
    "0x0044c8a0": ("UIScenePanel", "UpdateAnimation",
                   "调用者 sub_44DB70=UIScenePanel::StopAllSounds(表 0x56B004) 在 asm:120649 以 mov ecx,esi 调用；体访问 0x36E8/0x36EC/0x36F4/0x36F8/0x36FC/0x3700/0x3798，均落 UIScenePanel(14,236=0x379C) 内；UICoverFrm 仅 0x329C"),
    "0x0044c840": ("UIScenePanel", "SetDefaultValues",
                   "调用点 asm:120701(sub_44DB70 UIScenePanel::StopAllSounds) 与 asm:120933(sub_44DFC0 表 0x56B004 槽4 OnMessage)，均 mov ecx,esi；体写 0x36E8..0x36FC/0x3700(UIStatic)/0x3798(uchar)"),
    "0x0044db50": ("UIScenePanel", "SetCoverTexture",
                   "体写 [ecx+3648h]=1 与 [ecx+364Ch]=eax，0x364C=UIScenePanel.m_pCoverTexture；调用点 asm:131266 ecx=[esi+14C0] → asm:131270 call"),
    "0x0044ff20": ("UIGameFrm", "FindActiveSlot",
                   "唯一调用点 sub_437210+31：mov ecx,offset dword_DB9FD0(g_gamefrm) → call；体 lea [ecx+3908h]/add 8E0h/cmp eax,6，UIGameFrm 有 UIEmote[6]@0x38D0 stride0x8E0，尺寸 28,268"),
    "0x00527230": ("SkillUI", "UpdateClouds",
                   "调用者 sub_526A40 是 SkillUI vtable 0x5706CC 槽6 OnMessage，入口 mov esi,ecx 后 mov ecx,esi 调用；体访问 0x3AA0/0x3AA4/0x3AA8/0x3AAA/0x3AAC/0x3AB0/0x3AB8，SkillUI 有 m_nSlotInitialMode@0x3AAC/m_nSlotMode@0x3AB8"),
    "0x00527370": ("SkillUI", "ResetStarFrames",
                   "同 sub_526A40(SkillUI OnMessage) mov ecx,esi 调用；体访问 0x3AAA/0x3AAC/0x1820，SkillUI 有 m_nSlotInitialMode@0x3AAC/m_animState[8]@0x1820"),
}
INDENT = {"UICoverFrm": 2, "UIScenePanel": 1, "UIGameFrm": 1, "SkillUI": 1}


def path(cls):
    return os.path.join(ROOT, "data", "annotations", "structs", cls + ".json")


def load(cls):
    with open(path(cls), encoding="utf-8") as f:
        return json.load(f)


def dump(cls, doc):
    with open(path(cls), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=INDENT[cls])
        f.write("\n")


def main():
    apply = "--apply" in sys.argv
    src = load(SRC)
    targets = {cls: load(cls) for cls in ("UIScenePanel", "UIGameFrm", "SkillUI")}

    print("[before]")
    print("  %-14s methods=%d" % (SRC, len(src["methods"])))
    for cls, doc in targets.items():
        print("  %-14s methods=%d" % (cls, len(doc["methods"])))

    moved = []
    for va, (cls, name, evidence) in MOVES.items():
        entry = src["methods"].get(va)
        if entry is None:
            print("[skip] %s 已不在 %s.methods" % (va, SRC))
        else:
            assert entry.get("name") == name, (va, entry.get("name"), name)
        tgt = targets[cls]["methods"]
        if va in tgt:
            print("[skip] %s 已在 %s.methods" % (va, cls))
        else:
            assert entry is not None, "源条目缺失且目标不存在: %s" % va
            new = dict(entry)
            new["name"] = name
            new["evidence_level"] = "A-"
            new["evidence"] = "#166 定谳 + #177 执行：" + evidence
            note = new.get("sig_note", "")
            new["sig_note"] = (note + " | #177 重挂：原挂 UICoverFrm 系旧 14,952B 模型残留（max disp ≥0x329C），按 #166 §2 迁入 " + cls).strip(" |")
            tgt[va] = new
        moved.append((va, cls, name))
    for va in MOVES:
        src["methods"].pop(va, None)

    print("[after]")
    print("  %-14s methods=%d" % (SRC, len(src["methods"])))
    for cls, doc in targets.items():
        print("  %-14s methods=%d" % (cls, len(doc["methods"])))
    print("[plan] " + "; ".join("%s %s → %s" % (va, name, cls) for va, cls, name in moved))

    if not apply:
        print("[DRY-RUN] 未写盘；加 --apply 落盘")
        return 0
    dump(SRC, src)
    for cls, doc in targets.items():
        dump(cls, doc)
    print("[APPLIED] 4 个文件已写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
