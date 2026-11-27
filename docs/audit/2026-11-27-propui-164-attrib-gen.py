#!/usr/bin/env python3
"""PropUI +164 归因生成器（#146，只读）。

复算核对器 rev3 的 PropUI 归因数字，并断言：
  - 全库 `push 70DCh` 恰好 2 处，两处都跟 `call sub_46D140`
  - 全库 `7180h` 0 命中
  - ctor `sub_46D140` 内对 `[esi+7xxxh]` 的最高写偏移 = 0x70D8
  - struct binary_size - 28892 == 164
  - 164 == 52 + 16 + 96
  - #52 归档为 28,892 / 50 员 / 292B

用法：python3 docs/audit/2026-11-27-propui-164-attrib-gen.py
退出码：0=PASS，1=断言失败。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(ROOT, "original", "PAL3.exe.asm")
STRUCT = os.path.join(ROOT, "data", "annotations", "structs", "PropUI.json")
ARCHIVE = os.path.join(ROOT, "data", "status", "archive",
                       "struct_holes_after_propui_20261127.json")
REPORT = os.path.join(ROOT, "docs", "audit", "2026-11-27-checker-rev3.md")


def fail(msg: str) -> None:
    print("FAIL:", msg)
    raise SystemExit(1)


def main() -> int:
    text = open(ASM, encoding="utf-8", errors="replace").read()
    lines = text.splitlines()

    alloc = [i + 1 for i, ln in enumerate(lines) if re.search(r"\bpush\s+70DCh\b", ln)]
    if len(alloc) != 2:
        fail(f"push 70DCh 期望 2 处，实际 {len(alloc)}: {alloc}")
    for ln in alloc:
        window = "\n".join(lines[ln: ln + 18])
        if "call    sub_46D140" not in window:
            fail(f"asm:{ln} 之后 18 行内没有 call sub_46D140")
    n7180 = sum(1 for ln in lines if "7180h" in ln)
    if n7180 != 0:
        fail(f"7180h 期望 0 命中，实际 {n7180}")

    # ctor 函数体：从 proc 到 endp
    start = next(i for i, ln in enumerate(lines) if ln.startswith("sub_46D140      proc"))
    end = next(i for i, ln in enumerate(lines[start:], start) if ln.startswith("sub_46D140      endp"))
    max_off, max_line = -1, None
    for i in range(start, end):
        for m in re.finditer(r"\[esi\+([0-9A-Fa-f]+)h\]", lines[i]):
            off = int(m.group(1), 16)
            if off > max_off:
                max_off, max_line = off, i + 1
    if max_off != 0x70D8:
        fail(f"ctor 最高写偏移期望 0x70D8，实际 0x{max_off:X} (asm:{max_line})")

    ann = json.load(open(STRUCT, encoding="utf-8"))
    size = ann.get("binary_size")
    diff = size - 28892
    if diff != 164:
        fail(f"struct binary_size={size} 与 28892 差 {diff}，期望 164（B 方案未修 struct）")
    parts = (0x7110 - 0x70DC) + 0x10 + (0x7180 - 0x7120)
    if parts != 164:
        fail(f"52+16+96 期望 164，实际 {parts}")
    mb = (ann.get("known_members") or {}).get("0x7110")
    if not mb or mb.get("name") != "mb_OKRc":
        fail("0x7110 期望 mb_OKRc 成员（struct 未修）")

    arc = json.load(open(ARCHIVE, encoding="utf-8"))
    entry = next((c for c in arc.get("classes") or [] if c.get("cls") == "PropUI"), None)
    if not entry:
        fail("归档中无 PropUI 条目")
    if (entry.get("size"), entry.get("members"), entry.get("hole_bytes")) != (28892, 50, 292):
        fail(f"#52 归档期望 28892/50/292，实际 {entry.get('size')}/{entry.get('members')}/{entry.get('hole_bytes')}")

    md5 = hashlib.md5(open(__file__, "rb").read()).hexdigest()
    print(f"alloc sites: asm:{alloc[0]}, asm:{alloc[1]} (both call sub_46D140)")
    print("7180h hits: 0")
    print(f"ctor max write: 0x{max_off:X} at asm:{max_line}")
    print(f"struct size: {size}; diff vs 28892: {diff} ({'fixed' if diff==0 else 'pending struct fix'})")
    print(f"decompose: 52 + 16 + 96 = {parts}")
    print(f"archive #52: {entry.get('size')}/{entry.get('members')} members/{entry.get('hole_bytes')}B")
    print(f"md5(gen)={md5}")
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
