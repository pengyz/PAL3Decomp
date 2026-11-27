#!/usr/bin/env python3
"""R7/R8 落位回归看板 rev2（只读、零依赖；#126）。

rev2：纳入 R8 已落位两类（CCBRoleState/UIScenePanel），表头收敛为
“类 / 真尺寸 / struct尺寸 / census洞字节 / 成员数 / 判定 / 出处”七列；
数字仍全部脚本生成，出处列由 ORACLE 常量自带。

用途
----
一张表回答「R7/R8 各类现在到底对上没有、差多少」：
真尺寸（ORACLE 单一真值源，#65 errata 对齐） / 当前 struct 的 binary_size / 最新 census 的洞字节 /
成员数 / 核对器判定，并给出每列的出处（struct 文件、census 快照、出处卡）。

数据来源（全部脚本读取，不手录）
--------------------------------
- 真尺寸与出处卡：本目录 check_class.py 的 ORACLE 常量表（#65 已与
  docs/audit/2026-11-27-r7-oracle-errata.md 的真值表逐项对齐）。
- 当前尺寸/成员数：data/annotations/structs/<Cls>.json 的 binary_size 与 known_members。
- 洞字节：data/status/struct_holes*.json 里 mtime 最新的一份（按 cls 索引）。

退出码契约
----------
0  没有任何「偏差需修」；未落位类显示「待落位」，census 无条目显示「无条目」。
    （未落位 ≠ 偏差，缺失洞数据 ≠ 0，也不会显示 PASS。）
1  至少一个类「偏差需修」（尺寸不符，或已落位但洞超上限/洞缺失）。
2  运行错误（找不到 struct 文件或 census 快照）。

用法
----
    python3 tools/r7_check/landing_board.py
    python3 tools/r7_check/landing_board.py --json
    python3 tools/r7_check/landing_board.py --structs-dir /tmp/copy   # 自测用

只读：不写 data/、不跑 codegen/probe/match。
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_class as cc  # noqa: E402  (同目录单文件，零第三方依赖)


def build_rows(structs_dir: str) -> list[dict]:
    census_path, census = cc.latest_census()
    cidx = cc.census_index(census)
    census_mtime = os.path.getmtime(census_path)
    rows = []
    for cls in cc.ORACLE:
        try:
            rec = cc.check_one(cls, cidx, census_mtime, structs_dir)
        except SystemExit as exc:
            # 缺 struct 文件不吞成「-」或 PASS：显式记偏差，让看板与 rc 都看得见。
            rows.append(
                {
                    "cls": cls,
                    "oracle_sizeof": cc.ORACLE[cls]["sizeof"],
                    "struct_size": None,
                    "diff": None,
                    "hole_bytes": None,
                    "hole_display": "无条目",
                    "members": 0,
                    "verdict": "偏差需修",
                    "notes": [f"缺少 struct 文件: {exc}"],
                    "struct_file": os.path.join(structs_dir, f"{cls}.json"),
                    "census_file": os.path.relpath(census_path, cc.ROOT),
                    "census_mtime": census_mtime,
                    "truth_source": cc.ORACLE[cls]["source"],
                }
            )
            continue
        rows.append(
            {
                "cls": cls,
                "oracle_sizeof": rec["oracle"],
                "struct_size": rec["size"],
                "diff": rec["diff"],
                "hole_bytes": rec["hole_bytes"],
                "hole_display": "无条目" if rec["hole_bytes"] is None else str(rec["hole_bytes"]),
                "members": rec["members"],
                "verdict": rec["verdict"],
                "notes": rec["notes"],
                "struct_file": rec["annotation"],
                "census_file": os.path.relpath(census_path, cc.ROOT),
                "census_mtime": census_mtime,
                "truth_source": rec["source"],
            }
        )
    return rows


def render(rows: list[dict]) -> str:
    header = (
        "类",
        "真尺寸",
        "struct尺寸",
        "census洞字节",
        "成员数",
        "判定",
        "出处",
    )
    body = []
    for r in rows:
        origin = f"{r['truth_source']}；{r['struct_file']}"
        body.append(
            (
                r["cls"],
                str(r["oracle_sizeof"]),
                "-" if r["struct_size"] is None else str(r["struct_size"]),
                r["hole_display"],
                str(r["members"]),
                r["verdict"] + (f" ({'; '.join(r['notes'])})" if r["notes"] else ""),
                origin,
            )
        )
    widths = [max(len(header[i]), *(len(row[i]) for row in body)) for i in range(len(header))]
    lines = ["  ".join(header[i].ljust(widths[i]) for i in range(len(header)))]
    lines.append("  ".join("-" * widths[i] for i in range(len(header))))
    for row in body:
        lines.append("  ".join(row[i].ljust(widths[i]) for i in range(len(header))))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="R7 落位回归看板（只读）")
    ap.add_argument("--json", action="store_true", help="输出 JSON（仍只读）")
    ap.add_argument(
        "--structs-dir",
        default=cc.STRUCTS,
        help="注解目录（默认 data/annotations/structs；自测时可指向临时副本）",
    )
    args = ap.parse_args(argv)

    if not os.path.isdir(args.structs_dir):
        print(f"结构目录不存在: {args.structs_dir}", file=sys.stderr)
        return 2

    rows = build_rows(args.structs_dir)
    census_path, _ = cc.latest_census()

    if args.json:
        payload = {
            "census": os.path.relpath(census_path, cc.ROOT),
            "census_mtime": os.path.getmtime(census_path),
            "rows": rows,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"census: {os.path.relpath(census_path, cc.ROOT)} (mtime {cc.datetime.datetime.fromtimestamp(os.path.getmtime(census_path)).isoformat(sep=' ')[:19]})")
        print(render(rows))
        passed = sum(1 for r in rows if r["verdict"] == "PASS")
        landed_wait = sum(1 for r in rows if r["verdict"] == "待落位")
        bad = [r["cls"] for r in rows if r["verdict"] == "偏差需修"]
        print(f"\n汇总: {len(rows)} 类 · PASS {passed}，待落位 {landed_wait}，偏差需修 {len(bad)}")
        if bad:
            print(f"偏差需修: {', '.join(bad)} (rc=1)")

    return 1 if any(r["verdict"] == "偏差需修" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
