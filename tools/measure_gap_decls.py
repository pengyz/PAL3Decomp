#!/usr/bin/env python3
"""数生成头里的 `_gap_*` / `_tail_*` 声明字节。

存在的理由：同一个「洞/填充」数字在文档里出现过 140,228B/1,161 条与
933,099B/1,394 条两个版本，差别只在「是否把 `_tail_*` 计入」和「是否按类过滤」。
基线只允许一种口径，所以把它固化成脚本：默认两种都打，输出 JSON 供基线引用。

用法：
  python3 tools/measure_gap_decls.py              # 人读
  python3 tools/measure_gap_decls.py --json       # 机器读（写 baseline 用）
"""
from __future__ import annotations

import argparse
import glob
import json
import re

_ROOT = "pal3/src"
_RE_GAP = re.compile(r"\b_gap_[0-9a-fA-F_]*\[(\d+)\]")
_RE_TAIL = re.compile(r"\b_tail_[0-9a-fA-F_]*\[(\d+)\]")


def measure(root: str = _ROOT) -> dict:
    gap_b = tail_b = 0
    gap_n = tail_n = 0
    per_file = {}
    for path in sorted(glob.glob(root + "/**/*.h", recursive=True)):
        text = open(path, encoding="utf-8", errors="ignore").read()
        g = [int(m.group(1)) for m in _RE_GAP.finditer(text)]
        t = [int(m.group(1)) for m in _RE_TAIL.finditer(text)]
        if g or t:
            per_file[path] = {"gap_bytes": sum(g), "gap_n": len(g),
                              "tail_bytes": sum(t), "tail_n": len(t)}
        gap_b += sum(g)
        gap_n += len(g)
        tail_b += sum(t)
        tail_n += len(t)
    return {
        "gap_bytes": gap_b, "gap_n": gap_n,
        "tail_bytes": tail_b, "tail_n": tail_n,
        "total_bytes": gap_b + tail_b, "total_n": gap_n + tail_n,
        "files": len(per_file),
        "per_file": per_file,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=_ROOT)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = measure(a.root)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    print("_gap_  : %d B / %d 条" % (r["gap_bytes"], r["gap_n"]))
    print("_tail_ : %d B / %d 条" % (r["tail_bytes"], r["tail_n"]))
    print("合计   : %d B / %d 条（%d 个文件）" % (r["total_bytes"], r["total_n"], r["files"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
