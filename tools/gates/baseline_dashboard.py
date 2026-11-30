#!/usr/bin/env python3
"""四份权威读数的一条命令只读仪表盘（#162）。

只做 open()+read()：不 subprocess、不 os.system、不改基线。
默认不写任何文件；仅 --save/--json-out 显式指定时写一次。

四份权威基线：
  1. data/status/probe_census.json        （s2 编译单元 census）
  2. data/status/s4_baseline.json         （L1 字节匹配基线）
  3. data/status/struct_holes_20261125.json（结构体洞）
     + 伴随 struct_holes_arena_registry_20261129.json（arena/真洞拆分）
  4. data/status/compile_baseline.json    （codegen 后编译快照）

用法：
  python3 tools/gates/baseline_dashboard.py
  python3 tools/gates/baseline_dashboard.py --json
  python3 tools/gates/baseline_dashboard.py --save /tmp/dash.json
  python3 tools/gates/baseline_dashboard.py --against /tmp/dash.json
  python3 tools/gates/baseline_dashboard.py --against /tmp/dash.json --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATUS = os.path.join(REPO, "data", "status")

PROBE = "probe_census.json"
S4 = "s4_baseline.json"
HOLES = "struct_holes_20261125.json"
HOLES_ARENA = "struct_holes_arena_registry_20261129.json"
COMPILE = "compile_baseline.json"

TRAPS = [
    "match 与 compile_regression 会回写基线（同一读法既读亦写），所以本仪表盘只报「读数 + mtime」，不下判语。",
    "probe_census 的 s2 内嵌 results 单元数组（体量大），本工具只取汇总字段，不整字典 dump。",
    "struct_holes 有两套口径：struct_holes_20261125 给总洞，arena_registry 给 arena/真洞拆分；两列并列，不互相替代。",
    "check 的 frozen advisory 与 compile_baseline 的 fail 是两条门禁，不合并成一个数字。",
]


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _mtime(path: str) -> Tuple[float, str]:
    try:
        ts = os.path.getmtime(path)
    except OSError:
        return 0.0, "字段缺失"
    return ts, datetime.fromtimestamp(ts, tz=timezone.utc).astimezone().isoformat(timespec="seconds")


def _get(d: Dict[str, Any], path: str) -> Any:
    cur: Any = d
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


def _metric(d: Dict[str, Any], path: str) -> Dict[str, Any]:
    """取值；缺失时 value=None + missing 说明，不抛错（字段缺失降级）。"""
    v = _get(d, path)
    return {"value": v, "missing": v is None}


def summarize_probe(d: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "s2.total": _metric(d, "s2.total"),
        "s2.ok": _metric(d, "s2.ok"),
        "s2.fail_own": _metric(d, "s2.fail_own"),
        "s2.fail_imported_only": _metric(d, "s2.fail_imported_only"),
        "generated_at": _metric(d, "generated_at"),
        "s2.results_len": {"value": len(d.get("s2", {}).get("results") or []), "missing": False},
        "note": "s2.results 只计长度，不打印内容（口径陷阱 ②）",
    }


def summarize_s4(d: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "stats.match_L1": _metric(d, "stats.match_L1"),
        "stats.match_L1_semantic": _metric(d, "stats.match_L1_semantic"),
        "stats.matched": _metric(d, "stats.matched"),
        "stats.symbols": _metric(d, "stats.symbols"),
        "stats.partial": _metric(d, "stats.partial"),
        "has_rebaseline": {"value": ("rebaseline" in d), "missing": False},
        "top_keys": sorted(d.keys()),
    }


def summarize_holes(d: Dict[str, Any], arena: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    meta = d.get("_meta", {}) if isinstance(d, dict) else {}
    ameta = (arena or {}).get("_meta", {}) if isinstance(arena, dict) else {}
    out = {
        "classes_with_holes": _metric(d, "_meta.classes_with_holes"),
        "total_holes": _metric(d, "_meta.total_holes"),
        "total_hole_bytes": _metric(d, "_meta.total_hole_bytes"),
        "arena_holes": {"value": ameta.get("arena_holes"), "missing": "arena_holes" not in ameta},
        "arena_holes_bytes": {"value": ameta.get("arena_holes_bytes"), "missing": "arena_holes_bytes" not in ameta},
        "true_holes": {"value": ameta.get("true_holes"), "missing": "true_holes" not in ameta},
        "true_holes_bytes": {"value": ameta.get("true_holes_bytes"), "missing": "true_holes_bytes" not in ameta},
        "consistency": {"value": ameta.get("consistency"), "missing": "consistency" not in ameta},
        "columns": ["total(20261125)", "arena_registry(20261129)"],
    }
    if not meta:
        out["meta_missing"] = {"value": True, "missing": False}
        out["top_keys"] = sorted(d.keys()) if isinstance(d, dict) else []
    return out


def summarize_compile(d: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "timestamp": _metric(d, "timestamp"),
        "s2.total": _metric(d, "s2.total"),
        "s2.ok": _metric(d, "s2.ok"),
        "s2.fail_own": _metric(d, "s2.fail_own"),
        "ok_files_len": {"value": len(d.get("ok_files") or []), "missing": "ok_files" not in d},
    }


def _entry(path: str, metrics: Dict[str, Any]) -> Dict[str, Any]:
    if not os.path.isfile(path):
        return {"path": path, "missing_file": True, "metrics": metrics}
    ts, iso = _mtime(path)
    return {
        "path": path,
        "missing_file": False,
        "size": os.path.getsize(path),
        "mtime": ts,
        "mtime_iso": iso,
        "sha256": _sha256(path),
        "metrics": metrics,
    }


def collect(status_dir: str = STATUS) -> Dict[str, Any]:
    """只读收集四份基线（含 struct_holes 的 arena 伴随件）。"""
    p_probe = os.path.join(status_dir, PROBE)
    p_s4 = os.path.join(status_dir, S4)
    p_holes = os.path.join(status_dir, HOLES)
    p_arena = os.path.join(status_dir, HOLES_ARENA)
    p_compile = os.path.join(status_dir, COMPILE)

    def load(path: str) -> Dict[str, Any]:
        if not os.path.isfile(path):
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    probe = load(p_probe)
    s4 = load(p_s4)
    holes = load(p_holes)
    arena = load(p_arena)
    compile_b = load(p_compile)

    return {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "files": {
            "probe_census": _entry(p_probe, summarize_probe(probe)),
            "s4_baseline": _entry(p_s4, summarize_s4(s4)),
            "struct_holes": _entry(p_holes, summarize_holes(holes, arena)),
            "struct_holes_arena": _entry(p_arena, {
                "arena_holes": _metric(arena, "_meta.arena_holes"),
                "arena_holes_bytes": _metric(arena, "_meta.arena_holes_bytes"),
                "true_holes": _metric(arena, "_meta.true_holes"),
                "true_holes_bytes": _metric(arena, "_meta.true_holes_bytes"),
                "consistency": _metric(arena, "_meta.consistency"),
                "note": "仅 arena/真洞拆分口径；总洞看 struct_holes 行",
            }),
            "compile_baseline": _entry(p_compile, summarize_compile(compile_b)),
        },
        "traps": TRAPS,
    }


def _flat(d: Dict[str, Any]) -> Dict[str, Any]:
    """把 snapshot 压平成 key -> value（只取 metrics.*.value）。"""
    out: Dict[str, Any] = {}
    for fname, entry in (d.get("files") or {}).items():
        for mname, m in (entry.get("metrics") or {}).items():
            if isinstance(m, dict) and "value" in m:
                out["%s/%s" % (fname, mname)] = m["value"]
    return out


def diff_snapshots(old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
    """新增/减少/数值变化三类分开列。"""
    a, b = _flat(old), _flat(new)
    added = {k: b[k] for k in sorted(b) if k not in a}
    removed = {k: a[k] for k in sorted(a) if k not in b}
    changed = {k: {"old": a[k], "new": b[k]} for k in sorted(set(a) & set(b)) if a[k] != b[k]}
    return {"added": added, "removed": removed, "changed": changed,
            "counts": {"added": len(added), "removed": len(removed), "changed": len(changed)}}


def build_diff_table(old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
    """把「旧快照 → 新快照」整理成可读表：每行 file/metric/old/new/delta。
    只比 metrics 里同名的标量；文件缺失/新增单独成行。"""
    rows: List[Dict[str, Any]] = []
    old_files = old.get("files") or {}
    new_files = new.get("files") or {}
    for name in sorted(set(old_files) | set(new_files)):
        if name not in old_files:
            rows.append({"file": name, "metric": "<file>", "old": "字段缺失", "new": "存在", "delta": "added"})
            continue
        if name not in new_files:
            rows.append({"file": name, "metric": "<file>", "old": "存在", "new": "字段缺失", "delta": "removed"})
            continue
        om = old_files[name].get("metrics") or {}
        nm = new_files[name].get("metrics") or {}
        for k in sorted(set(om) | set(nm)):
            ov, nv = om.get(k), nm.get(k)
            ov = ov.get("value") if isinstance(ov, dict) and "value" in ov else ov
            nv = nv.get("value") if isinstance(nv, dict) and "value" in nv else nv
            if ov == nv:
                continue
            delta = (nv - ov) if isinstance(ov, (int, float)) and isinstance(nv, (int, float)) else "n/a"
            rows.append({"file": name, "metric": k, "old": ov, "new": nv, "delta": delta})
    return {"against": None, "counts": {"changed": len(rows)}, "rows": rows}


def render_diff(snap: Dict[str, Any]) -> List[str]:
    d = snap.get("diff") or {}
    lines = ["", "== 旧→新差异 =="]
    if not d.get("rows"):
        lines.append("无旧快照（--against 未提供）：%s" % d.get("note", "本次没有可比对的旧读数"))
        return lines
    lines.append("against=%s" % d.get("against"))
    lines.append("%-22s %-28s %-12s %-12s %-8s" % ("file", "metric", "old", "new", "delta"))
    for r in d["rows"]:
        lines.append("%-22s %-28s %-12s %-12s %-8s" % (
            r["file"], r["metric"], str(r["old"]), str(r["new"]), str(r["delta"])))
    return lines


def render_text(snap: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("== 四份权威基线（只读；读数 + mtime，不下判语）==")
    lines.append("generated_at=%s" % snap["generated_at"])
    for name in ["probe_census", "s4_baseline", "struct_holes", "struct_holes_arena", "compile_baseline"]:
        e = snap["files"][name]
        lines.append("")
        lines.append("[%s] %s" % (name, e["path"]))
        if e.get("missing_file"):
            lines.append("  文件缺失（字段缺失降级）")
            continue
        lines.append("  mtime=%s  size=%d  sha256=%s…" % (e["mtime_iso"], e["size"], e["sha256"][:16]))
        for k, v in e["metrics"].items():
            if k in ("note", "top_keys", "columns"):
                continue
            if isinstance(v, dict) and "value" in v:
                shown = "字段缺失" if v.get("missing") else repr(v["value"])
                lines.append("  %-28s = %s" % (k, shown))
            elif isinstance(v, list):
                lines.append("  %-28s = %s" % (k, ", ".join(map(str, v))))
    lines.append("")
    lines.append("== 口径与陷阱 ==")
    for i, t in enumerate(snap["traps"], 1):
        lines.append("%d. %s" % (i, t))
    lines.extend(render_diff(snap))
    return "\n".join(lines)


def _save(path: str, data: Dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="四份权威基线只读仪表盘")
    ap.add_argument("--json", action="store_true", help="输出 JSON 到 stdout")
    ap.add_argument("--save", metavar="PATH", help="把本次快照写入 PATH（显式才写）")
    ap.add_argument("--json-out", metavar="PATH", help="把本次 JSON 写入 PATH（显式才写）")
    ap.add_argument("--against", "--diff", dest="against", metavar="PATH",
                    help="与 PATH 里的旧快照做旧→新对照表")
    ap.add_argument("--status-dir", default=STATUS, help="基线所在目录（默认 data/status）")
    args = ap.parse_args(argv)

    snap = collect(args.status_dir)

    if args.against:
        if not os.path.exists(args.against):
            print("[error] 旧快照不存在: %s" % args.against)
            return 2
        with open(args.against, "r", encoding="utf-8") as f:
            old = json.load(f)
        d = build_diff_table(old, snap)
        d["against"] = args.against
        snap["diff"] = d
    else:
        snap["diff"] = {"against": None, "rows": [],
                        "note": "未提供 --against：如需旧→新，请用上一份 --save 的 JSON"}

    if args.json:
        print(json.dumps(snap, ensure_ascii=False, indent=2))
    else:
        print(render_text(snap))

    if args.save:
        _save(args.save, snap)
    if args.json_out:
        _save(args.json_out, snap)
    return 0


if __name__ == "__main__":
    sys.exit(main())
