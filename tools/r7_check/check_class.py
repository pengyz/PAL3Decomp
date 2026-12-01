#!/usr/bin/env python3
"""R7/R8 落位第三方核对器（只读）。

rev6（#195）：入表 UITitle_ArcSave（真尺寸 4,004=0xFA4 / 15 段 / UIListBox@0 / base 72，
             落位提交 e28ba5b59；census 无条目时按既有口径判「待落位」，不当 0/PASS）；
rev5（#166）：入表 UICoverFrm（真尺寸 12,956 / 17 段 / UIListBox@0 / base_size 72 / vtable 0x570830，落位提交 14ba2cd40）；
并新增 base_size 常量核对（仅对声明 base_size 的类）。
rev4（#160）：入表 StateUI（真尺寸 171,244=0x29CEC，ctor sub_482ED0，#158/T6）；
同时把 已落位但漏表的 UITitle 补入（9,520，ctor sub_44AB90，#145 落位 + #154 核对）；
StateUI 落位前注解仍是 162,000 旧值，因此当前输出「偏差 -9,244」而非 PASS；落位后差分归零时
按「待落位」口径走（census 无条目不得当 0/PASS）。
rev3（#146）：扩入 R8 已落位两类 CCBUIPanel(#128) / MainEquipUI(#133/#134)；
UIScenePanel 洞上限按 #131 实测 285 修正；PropUI +164 归因为「struct 多算」并输出 size_note
（oracle 28,892 保持真值，struct 的 mb_OKRc@0x7110 越界 + 尾界 0x7180 待 annotation 修正卡）。
rev2（#126）：扩入 R8 已落位两类 CCBRoleState(#116) / UIScenePanel(#120)；
补充“census 无条目不得判 PASS”“落位后 census 陈旧只判尺寸/结构、洞面标未核”两条口径。

用法:
    python3 tools/r7_check/check_class.py PropUI
    python3 tools/r7_check/check_class.py --all
    python3 tools/r7_check/check_class.py PropUI --json

只读：读取 data/annotations/structs/<Cls>.json 与 data/status/struct_holes*.json，
不写任何文件、不调用 pipeline/cli.py。

判定口径（rev2）:
    PASS        尺寸 == oracle 真尺寸，且声明的 bases/vtable 与注解一致；
                洞面仅在 census 新鲜时核 max_holes，census 陈旧时 notes 标「洞面未核」。
    待落位      落位卡未验收；或 census 无该条目（洞面未知，不得当 0/PASS）。
    偏差需修    尺寸不符、bases/vtable 不符、或已落位且 census 新鲜时洞字节超上限。
    段数        oracle 构造段数（来自数据卡底稿），脚本无法从注解反算 ctor 段数，
                故只打印期望值，供人工对照；成员数由注解 known_members 直接统计。
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STRUCTS = os.path.join(ROOT, "data", "annotations", "structs")
STATUS = os.path.join(ROOT, "data", "status")

# oracle 真尺寸 / 构造段数：取自已定稿的底稿，禁止现场猜。
# segments 是"构造段/构造点"口径，来自各 oracle 报告的 ctor 建链表。
# landed: 该类的落位卡是否已验收；max_holes 是落位卡宣称的洞字节上限。
# 未落位类只核对尺寸/段数，判「待落位」，避免把「尺寸正好对」误读成落地完成。
# 勘误合并（#65）：本表尺寸/段数/洞上限已与 docs/audit/2026-11-27-r7-oracle-errata.md
# 的真值表逐项对齐。oracle 自身的描述性勘误（PropUI 0x68A8/0x4D68/0x70D0、SaleUI
# 0x10564、LineupUI 128×584 等）不改这三个数字，但实施/验收引用细节时以该报告为准。
ORACLE = {
    "PropUI": {"sizeof": 28892, "segments": 39, "landed": True, "max_holes": 1500,
               "source": "#36 oracle + #48 清单；#52 落位（洞≤1,500B）",
               "size_note": "struct多算164B(mb_OKRc@0x7110越界+尾界0x7180)，待annotation修正卡恢复50员A池/292B"},
    "MainPropUI": {"sizeof": 219984, "segments": 30, "landed": False, "max_holes": None,
                   "source": "#39 oracle + #51 清单"},
    "EquipUI": {"sizeof": 266260, "segments": 39, "landed": False, "max_holes": None,
                "source": "#41 oracle + #51 清单"},
    "LineupUI": {"sizeof": 162772, "segments": 48, "landed": False, "max_holes": None,
                 "source": "#42 oracle + #51 清单（48 对象+尾块）"},
    "SkillUI": {"sizeof": 101940, "segments": 25, "landed": False, "max_holes": None,
                "source": "#56 分区底稿"},
    "SwordUI": {"sizeof": 402824, "segments": 39, "landed": False, "max_holes": None,
                "source": "#69 SwordUI oracle + #60 定名（表 0x56F29C）；#75 落位卡",
                "bases": ("UIListBox", 0), "vtable": 0x0056F29C},
    # R8 首批（#113 排序第一/第二）：#116/#120 已落位；表地址来自各自 ctor 写表点。
    "CCBRoleState": {"sizeof": 20568, "segments": 21, "landed": True, "max_holes": 4486,
                     "source": "#115 21段 oracle + #116 落位（表 0x56B364）；#122 第三方核对",
                     "bases": ("UIListBox", 0), "vtable": 0x0056B364},
    "UIScenePanel": {"sizeof": 14236, "segments": 28, "landed": True, "max_holes": 285,
                     "source": "#117 28段 oracle + #120 落位（表 0x56AFFC，QA rev10 修正）；#131 残洞285/7",
                     "bases": ("UIListBox", 0), "vtable": 0x0056AFFC},
    # R8-T3/T4：#128/#136 核对 CCBUIPanel；#133/#134 落位、#140 双卡核对 MainEquipUI。
    "CCBUIPanel": {"sizeof": 22112, "segments": 11, "landed": True, "max_holes": 284,
                   "source": "#124 11段 oracle + #128 落位 + #136 第三方核对（表 0x56AF80）",
                   "bases": ("UIListBox", 0), "vtable": 0x0056AF80},
    "MainEquipUI": {"sizeof": 209008, "segments": 40, "landed": True, "max_holes": 10148,
                    "source": "#132 40段 oracle + #133/#134 落位 + #140 双卡核对（表 0x56B820）",
                    "bases": ("UIListBox", 0), "vtable": 0x0056B820},
    # R8 第五类：#145 已落位（工作树 35 员/9520/UIWnd@0），#154 第三方核对。
    "UITitle": {"sizeof": 9520, "segments": 24, "landed": True, "max_holes": 18,
                "source": "#143 24段 oracle + #145 落位 + #154 第三方核对（表 0x56AFD4）",
                "bases": ("UIWnd", 0), "vtable": 0x0056AFD4, "ctor": "0x44AB90"},
    # R8 第七类：真尺寸来自 #158（T6）；落位卡尚未开工，注解仍旧值 162,000。
    "StateUI": {"sizeof": 171244, "segments": 27, "landed": False, "max_holes": None,
                "source": "#158 27段 oracle（T6，StateUI，scope 扩展）；注解 162,000 为旧值",
                "ctor": "0x482ED0", "bases": ("UIListBox", 0), "vtable": 0x0056BA30},
    # R8-T6：#155 17段 oracle；落位提交 14ba2cd40（#164 补两段长度/base_size 后）。
    # 残洞 2 段/1,064B（0x48–0x46C 的 C 段 1,060B + 0x5D4 尾隙 4B），不设更紧上限。
    "UICoverFrm": {"sizeof": 12956, "segments": 17, "landed": True, "max_holes": 1064,
                   "source": "#155 17段 oracle + #164 第三方核对 + 落位提交 14ba2cd40（表 0x570830）",
                   "ctor": "0x52BA10", "bases": ("UIListBox", 0),
                   "base_size": 72, "vtable": 0x00570830},
    # R8-T8：#192 15 行 oracle；#193 落位 e28ba5b59（F94 指针 / F98 拆两 float / 0x70–0x78 8B 留白）。
    "UITitle_ArcSave": {"sizeof": 4004, "segments": 15, "landed": True, "max_holes": 0,
                        "source": "#192 15行 oracle + #193 落位 e28ba5b59（表 0x56B850；census 无条目=0洞类）",
                        "ctor": "0x47BBF0", "bases": ("UIListBox", 0), "base_size": 72,
                        "vtable": 0x0056B850},
}

# R8-T4 结束时应当已在表内的落位类（#146 覆盖闭环；缺类直接报错，不静默跳过）。
R8_LANDED = ("CCBRoleState", "UIScenePanel", "CCBUIPanel", "MainEquipUI", "UITitle", "UICoverFrm", "UITitle_ArcSave")

HEADER = ("类", "oracle尺寸", "注解sizeof", "差额", "成员数", "oracle段数", "census洞字节", "判定")

import datetime


def latest_census() -> tuple[str, dict]:
    paths = glob.glob(os.path.join(STATUS, "struct_holes*.json"))
    if not paths:
        raise SystemExit("找不到 data/status/struct_holes*.json")
    path = max(paths, key=os.path.getmtime)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return path, data


def census_index(data: dict) -> dict[str, dict]:
    classes = data.get("classes") or []
    return {c.get("cls"): c for c in classes if isinstance(c, dict)}


def load_annotation(cls: str, structs_dir: str) -> tuple[dict, str, float]:
    path = os.path.join(structs_dir, cls + ".json")
    if not os.path.exists(path):
        raise SystemExit(f"缺少注解文件: {os.path.relpath(path, ROOT)}")
    with open(path, encoding="utf-8") as f:
        ann = json.load(f)
    return ann, path, os.path.getmtime(path)


def check_one(cls: str, cidx: dict[str, dict], census_mtime: float, structs_dir: str) -> dict:
    oracle = ORACLE.get(cls)
    if oracle is None:
        raise SystemExit(f"未知类 {cls}；可用: {', '.join(sorted(ORACLE))}")
    ann, path, ann_mtime = load_annotation(cls, structs_dir)
    size = ann.get("binary_size")
    members = ann.get("known_members") or {}
    n_members = len(members) if hasattr(members, "__len__") else 0

    entry = cidx.get(cls)
    hole_bytes = entry.get("hole_bytes") if entry else None
    n_holes = entry.get("total_holes") if entry else None

    diff = None if size is None else size - oracle["sizeof"]
    census_stale = entry is not None and ann_mtime > census_mtime
    notes = []
    if diff != 0:
        verdict = "偏差需修"
        notes.append("尺寸差=%+d" % diff if diff is not None else "注解无 binary_size")
        if oracle.get("size_note"):
            notes.append(oracle["size_note"])
    elif not oracle["landed"]:
        verdict = "待落位"
        if entry is None:
            notes.append("census无条目，洞面未核")
    elif entry is None:
        # 无 census 条目时洞面未知：不得当 0 或 PASS（#126 口径）。
        verdict = "待落位"
        notes.append("census无条目，洞面未核")
    elif census_stale:
        # 落位后注解已改、census 仍是落位前快照：只判尺寸/结构，洞面不核也不当 0。
        verdict = "PASS"
        notes.append("census陈旧(落位后未刷新)，洞面未核")
    elif oracle["max_holes"] is not None and (hole_bytes is None or hole_bytes > oracle["max_holes"]):
        verdict = "偏差需修"
        notes.append("洞字节=%s > 上限 %d" % (fmt(hole_bytes), oracle["max_holes"]))
    else:
        verdict = "PASS"

    # 结构身份核对（只对声明了 bases/vtable 的类启用；#80 起 SwordUI）。
    exp_bases = oracle.get("bases")
    exp_base_size = oracle.get("base_size")
    exp_vtable = oracle.get("vtable")
    ann_bases = [b for b in (ann.get("bases") or []) if isinstance(b, dict)]
    ann_vtables = [v for v in (ann.get("vtables") or []) if isinstance(v, dict)]
    if exp_bases:
        want_name, want_off = exp_bases
        if not any(b.get("name") == want_name and b.get("offset") == want_off for b in ann_bases):
            verdict = "偏差需修"
            notes.append("bases≠%s@%d" % (want_name, want_off))
    if exp_base_size is not None and ann.get("base_size") != exp_base_size:
        verdict = "偏差需修"
        notes.append("base_size=%s≠%d" % (ann.get("base_size"), exp_base_size))
    if exp_vtable is not None:
        got = []
        for v in ann_vtables:
            try:
                got.append(int(v.get("addr"), 16))
            except (TypeError, ValueError):
                pass
        if exp_vtable not in got:
            verdict = "偏差需修"
            notes.append("vtable≠0x%X" % exp_vtable)

    return {
        "cls": cls,
        "oracle": oracle["sizeof"],
        "size": size,
        "diff": diff,
        "members": n_members,
        "oracle_segments": oracle["segments"],
        "hole_bytes": hole_bytes,
        "total_holes": n_holes,
        "verdict": verdict,
        "notes": notes,
        "annotation": os.path.relpath(path, ROOT),
        "source": oracle["source"],
    }


def fmt(value) -> str:
    return "-" if value is None else str(value)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="R7 落位第三方核对器（只读）")
    ap.add_argument("cls", nargs="?", help="类名，如 PropUI；配合 --all 可省略")
    ap.add_argument("--all", action="store_true", help="跑常量表里全部类")
    ap.add_argument("--json", action="store_true", help="输出 JSON（仍只读）")
    ap.add_argument("--structs-dir", default=STRUCTS,
                    help="注解目录（默认 data/annotations/structs；自测时可指向临时副本）")
    args = ap.parse_args(argv)

    if args.all:
        missing = [c for c in R8_LANDED if c not in ORACLE]
        if missing:
            raise SystemExit("R8 已落位类未入表: " + ", ".join(missing))
        targets = sorted(ORACLE)
    else:
        targets = [args.cls] if args.cls else []
    if not targets:
        ap.error("给一个类名，或用 --all")

    census_path, census = latest_census()
    cidx = census_index(census)
    census_mtime = os.path.getmtime(census_path)

    rows = [check_one(c, cidx, census_mtime, args.structs_dir) for c in targets]

    if args.json:
        json.dump(
            {
                "census": os.path.relpath(census_path, ROOT),
                "census_mtime": census_mtime,
                "rows": rows,
            },
            sys.stdout,
            ensure_ascii=False,
            indent=2,
        )
        print()
    else:
        widths = [max(len(h), 6) for h in HEADER]
        print("census: %s (mtime %s)" % (
            os.path.relpath(census_path, ROOT),
            datetime.datetime.fromtimestamp(census_mtime).strftime("%Y-%m-%d %H:%M:%S")))
        print("  ".join(h.ljust(w) for h, w in zip(HEADER, widths)))
        print("  ".join("-" * w for w in widths))
        for r in rows:
            cells = [
                r["cls"],
                fmt(r["oracle"]),
                fmt(r["size"]),
                ("%+d" % r["diff"]) if r["diff"] is not None else "-",
                fmt(r["members"]),
                fmt(r["oracle_segments"]),
                fmt(r["hole_bytes"]),
                r["verdict"] + (" (" + ",".join(r["notes"]) + ")" if r["notes"] else ""),
            ]
            print("  ".join(str(c).ljust(w) for c, w in zip(cells, widths)))

    counts = {}
    for r in rows:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    fails = [r for r in rows if r["verdict"] == "偏差需修"]
    if not args.json:
        print()
        print("汇总: %d 类 · %s" % (
            len(rows),
            "，".join("%s %d" % (k, v) for k, v in sorted(counts.items()))))
        for r in rows:
            ctor = ORACLE[r["cls"]].get("ctor")
            print("  %-10s oracle=%d 段数=%d%s 出处=%s" % (
                r["cls"], r["oracle"], r["oracle_segments"],
                (" ctor=%s" % ctor) if ctor else "", r["source"]))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
