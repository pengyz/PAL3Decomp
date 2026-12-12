#!/usr/bin/env python3
"""globals 只来自注解：globals.h 与 data/annotations/globals.json 双向对账（#696）。

守卫语义（与 #689 生成路径一致：header 只从注解发射）：
- `header_only`（**差集**）：`globals.h` 里有 `extern`、注解（含 skip 墓碑）里却**没有任何同名声明的条目**
  ——这只能是合成/手工 extern，属必须清零的合成残留。
- `skip_but_emitted`（advisory）：注解标了 skip/deleted，但 header 仍发射（注解的 skip 语义与 type 不一致）。
- `annotation_unemitted`（advisory）：注解非 skip，但 `globals.h` 没有该名（其 VA 不在导出层，header 不发射）。

用法：
    python3 tools/globals_no_synthesis.py            # 人读
    python3 tools/globals_no_synthesis.py --check    # 差集（header_only）非空即 exit 1
    python3 tools/globals_no_synthesis.py --json data/status/globals_no_synthesis.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, Iterable, List

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GLOBALS_H = ROOT / "pal3/src/globals.h"
DEFAULT_GLOBALS_JSON = ROOT / "data/annotations/globals.json"

_EXTERN_RE = re.compile(r"^\s*extern\s+(.+?)\b([A-Za-z_]\w*)\s*(\[[^\]]*\])?\s*;")


def parse_extern_names(text: str) -> List[str]:
    """从 globals.h 文本提取 extern 声明名（保持声明顺序，去重）。"""
    seen: set[str] = set()
    out: List[str] = []
    for line in text.splitlines():
        m = _EXTERN_RE.match(line)
        if not m:
            continue
        name = m.group(2)
        if name in seen:
            continue
        seen.add(name)
        out.append(name)
    return out


def is_annotation_skip(entry: dict) -> bool:
    """注解条目是否 skip（type=skip/exclude 或 skip/deleted 布尔）。"""
    if not isinstance(entry, dict):
        return False
    t = entry.get("type")
    if isinstance(t, str) and t.strip().lower() in {"skip", "exclude"}:
        return True
    return bool(entry.get("skip")) or bool(entry.get("deleted"))


def load_annotations(path: Path) -> Dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    entries = data.get("entries") if isinstance(data, dict) else None
    if isinstance(entries, dict):
        return entries
    if isinstance(data, dict):
        return {k: v for k, v in data.items() if isinstance(v, dict)}
    raise ValueError(f"无法识别注解结构：{path}")


def build_sets(entries: Dict[str, dict]):
    """返回 (all_names, active_names, skip_names)。"""
    all_names: Dict[str, str] = {}
    active: Dict[str, str] = {}
    skip: set[str] = set()
    for va, e in entries.items():
        if not isinstance(e, dict):
            continue
        name = e.get("name")
        if not isinstance(name, str) or not name:
            continue
        all_names[name] = va
        if is_annotation_skip(e):
            skip.add(name)
        else:
            active[name] = va
    return all_names, active, skip


def compare(header_names: Iterable[str], entries: Dict[str, dict]) -> dict:
    h = list(dict.fromkeys(header_names))
    all_names, active, skip = build_sets(entries)
    hset = set(h)
    header_only = sorted(hset - set(all_names))
    skip_but_emitted = sorted(hset & skip)
    annotation_unemitted = sorted(set(active) - hset)
    return {
        "globals_h_count": len(h),
        "annotation_count": len(all_names),
        "annotation_active_count": len(active),
        "annotation_skip_count": len(skip),
        "header_only": header_only,
        "skip_but_emitted": skip_but_emitted,
        "annotation_unemitted": annotation_unemitted,
        "diff_total": len(header_only),
    }


def run(globals_h: Path, globals_json: Path) -> dict:
    header_names = parse_extern_names(globals_h.read_text(encoding="utf-8", errors="replace"))
    entries = load_annotations(globals_json)
    result = compare(header_names, entries)
    result["globals_h"] = str(globals_h)
    result["globals_json"] = str(globals_json)
    return result


def format_report(result: dict) -> str:
    lines = [
        "globals.h=%d 注解=%d 差集=%d (skip=%d, 未发射=%d)"
        % (
            result["globals_h_count"],
            result["annotation_count"],
            result["diff_total"],
            result["annotation_skip_count"],
            len(result["annotation_unemitted"]),
        ),
    ]
    if result["header_only"]:
        lines.append("[header_only] globals.h 有而注解无（合成/手工 extern，必须清零）：")
        lines.extend("  " + n for n in result["header_only"])
    if result["skip_but_emitted"]:
        lines.append("[skip_but_emitted] 注解 skip/deleted 但 header 仍发射（advisory）：")
        lines.extend("  " + n for n in result["skip_but_emitted"])
    if result["annotation_unemitted"]:
        lines.append("[annotation_unemitted] 注解非 skip 而 header 无（VA 不在导出层，advisory）：")
        lines.extend("  " + n for n in result["annotation_unemitted"])
    lines.append("✅ globals.h ⊆ globals.json（差集 0）" if result["diff_total"] == 0
                 else "❌ 存在合成/手工 extern：%d 条" % result["diff_total"])
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="globals.h 与注解的双向对账（globals 只来自注解守卫）")
    ap.add_argument("--globals-h", default=str(DEFAULT_GLOBALS_H))
    ap.add_argument("--globals-json", default=str(DEFAULT_GLOBALS_JSON))
    ap.add_argument("--json", default=None, help="结果写入 JSON")
    ap.add_argument("--check", action="store_true", help="差集非空时 exit 1")
    args = ap.parse_args(argv)

    result = run(Path(args.globals_h), Path(args.globals_json))
    print(format_report(result))
    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 1 if args.check and result["diff_total"] != 0 else 0


if __name__ == "__main__":
    sys.exit(main())
