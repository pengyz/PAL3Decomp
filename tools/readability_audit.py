#!/usr/bin/env python3
"""Readability audit for generated pal3 source.

Measures explicit readability debt in generated C++/headers:
placeholder field names, Hex-Rays automatic parameter/local names, generic
function names, raw numeric hex additions, C-style casts and qmemcpy calls.

The audit is intentionally token-based and conservative: comments, string
literals and preprocessor lines are removed before counting.  It is a
trend/regression indicator, not a substitute for semantic evidence.  A metric
falling means the generated surface contains fewer low-information tokens;
it does not by itself prove semantic correctness.

Usage:
  python3 tools/readability_audit.py                 # print current counts
  python3 tools/readability_audit.py --check         # compare to baseline
  python3 tools/readability_audit.py --update-baseline
  python3 tools/readability_audit.py --top 20
  python3 tools/readability_audit.py --json-out /tmp/readability.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

SCHEMA_VERSION = 2
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = PROJECT_ROOT / "pal3" / "src"
DEFAULT_BASELINE = PROJECT_ROOT / "data" / "status" / "readability_baseline.json"


class Metric:
    def __init__(self, name, description, pattern):
        self.name = name
        self.description = description
        self.pattern = re.compile(pattern)


# Keep this list ordered; baseline files and text reports use this order.
METRICS = [
    Metric(
        "placeholder_fields",
        "padding/unknown/address-suffixed field names (_gap_N, _todo_, m_nTodo_N, m_<name>_<hex>, ...)",
        r"\b(?:_gap_[0-9A-Fa-f]+|_tail_[0-9A-Fa-f]+|m_ptr_[0-9A-Fa-f]+|"
        r"field_[0-9A-Fa-f]+|_todo_[A-Za-z0-9_]*|[Mm]_nTodo_[A-Za-z0-9_]+|"
        r"m_(?:unk|unknown)_[A-Za-z0-9_]*|unk_[A-Za-z0-9_]*|"
        r"m_[A-Za-z][A-Za-z0-9_]*_[0-9A-Fa-f]{3,})\b",
    ),
    Metric(
        "auto_parameters",
        "Hex-Rays automatic parameter-name token shapes (param_N, nVal*, p_DWORD*, ...; not scope-aware)",
        r"\b(?:param_\d+|nVal\d*|pnVal\d*|dwVal\d*|fVal\d*|"
        r"p_(?:DWORD|WORD|BYTE)\d*|pData\d*)\b",
    ),
    Metric(
        "auto_locals",
        "Hex-Rays automatic local-name token shapes (vN, aN, loc_*; not scope-aware)",
        r"\b(?:v\d+(?:_\d+)?|a\d+|loc_[0-9A-Fa-f]+)\b",
    ),
    Metric(
        "placeholder_functions",
        "address/placeholder function names (sub_*, nullsub_*, j_*)",
        r"\b(?:sub_[0-9A-Fa-f]+|nullsub_\w+|j_[0-9A-Fa-f]+)\b",
    ),
    Metric(
        "hex_additions",
        "raw hexadecimal additions ('+ 0x...') in non-asm C++ code (offset arithmetic proxy)",
        r"\+\s*0x[0-9A-Fa-f]+\b",
    ),
    Metric(
        "pointer_casts",
        "C-style pointer casts and function-pointer casts (Type *, T (*)(...))",
        r"(?:(?<![A-Za-z0-9_])\(\s*(?:const\s+)?(?:struct\s+|class\s+)?"
        r"[A-Za-z_]\w*(?:\s*::\s*[A-Za-z_]\w*)*"
        r"(?:\s*<[^<>()]*>)?(?:\s+[A-Za-z_]\w*)*\s*\*+\s*\)"
        r"(?![ \t]*[,;)])|(?:\(\s*[A-Za-z_]\w*\s*\(\s*\*\s*\)\s*\([^)]*\)\s*\)))",
    ),
    Metric(
        "scalar_casts",
        "C-style casts to primitive/Win32 scalar typedefs and enums ((int), (HWND), (enum X), ...)",
        r"(?<![A-Za-z0-9_])\(\s*(?:const\s+)?(?:(?:unsigned\s+|signed\s+)?"
        r"(?:char|short|int|long|float|double|__int64|_BYTE|_WORD|_DWORD|"
        r"BOOL|DWORD|WORD|BYTE|UINT|LONG|ULONG|USHORT|UCHAR|LONGLONG|"
        r"DWORD_PTR|UINT_PTR|INT_PTR|void|HWND|LPARAM|WPARAM|LPCSTR|LPSTR|"
        r"HKEY|PHKEY|LPVOID|HMODULE|HANDLE|HDC|HGLRC|HINSTANCE|HRESULT|"
        r"ATOM|COLORREF)|enum\s+[A-Za-z_]\w*)\s*\)"
        r"(?![ \t]*[,;)])",
    ),
    Metric(
        "qmemcpy_calls",
        "qmemcpy byte-copy calls",
        r"\bqmemcpy\s*\(",
    ),
    Metric(
        "ida_auto_globals",
        "IDA automatic global names (dword_, byte_, word_, stru_, flt_, off_, unknown_libname_)",
        r"\b(?:dword|byte|word|stru|flt|off|unknown_libname)_[0-9A-Fa-f]+\b",
    ),
    Metric(
        "cpp_casts",
        "C++ named casts (static_cast/reinterpret_cast/const_cast/dynamic_cast)",
        r"\b(?:static_cast|reinterpret_cast|const_cast|dynamic_cast)\s*<",
    ),
]


def _strip_comments_and_literals(text: str) -> str:
    """Blank out comments and string/char literals while preserving newlines.

    This is a small C++ lexical scanner, enough for generated source.  It
    avoids the common false positives of regex-only comment stripping (e.g.
    a '//' inside a string).  Preprocessor handling is done afterwards.
    """
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            i += 2
            while i < n and text[i] not in "\r\n":
                i += 1
            continue
        if c == "/" and nxt == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                if text[i] in "\r\n":
                    out.append(text[i])
                i += 1
            i += 2
            continue
        if c in ('"', "'"):
            quote = c
            i += 1
            while i < n:
                ch = text[i]
                if ch == "\\":
                    # Keep newlines for line counting, blank the escaped chars.
                    i += 2
                    if i <= n and text[i - 1] in "\r\n":
                        out.append("\n")
                    continue
                if ch == quote:
                    i += 1
                    break
                if ch in "\r\n":
                    out.append(ch)
                i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _drop_preprocessor_lines(code: str) -> str:
    """Replace preprocessor directives (including continuation lines) by newlines."""
    kept = []
    in_pp = False
    for line in code.splitlines(keepends=True):
        stripped = line.lstrip()
        if in_pp or stripped.startswith("#"):
            in_pp = line.rstrip("\r\n").endswith("\\")
            kept.append("\n" if line.endswith("\n") else "")
            continue
        kept.append(line)
    return "".join(kept)


def _strip_asm_blocks(code: str) -> str:
    """Blank out __asm/_asm blocks and single-line asm statements.

    Inline assembly uses '+ 0x...' as addressing syntax; without this mask the
    hex_additions metric mostly measures assembly, not C++ readability.
    """
    out = []
    i = 0
    n = len(code)
    while i < n:
        token = None
        for cand in ("__asm", "_asm"):
            if code.startswith(cand, i):
                before = code[i - 1] if i else ""
                after = code[i + len(cand)] if i + len(cand) < n else ""
                if not (before.isalnum() or before == "_") and not (after.isalnum() or after == "_"):
                    token = cand
                    break
        if token is None:
            out.append(code[i])
            i += 1
            continue
        j = i + len(token)
        while j < n and code[j].isspace():
            j += 1
        if j < n and code[j] == "{":
            depth = 1
            j += 1
            while j < n and depth:
                ch = code[j]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                elif ch in "\r\n":
                    out.append(ch)
                j += 1
            i = j
            continue
        # single statement (e.g. _asm mov eax, [esi+0x8];) — skip to terminator
        while j < n and code[j] not in ";\r\n":
            j += 1
        if j < n and code[j] == ";":
            j += 1
        if j < n and code[j] in "\r\n":
            out.append(code[j])
            j += 1
        i = j
    return "".join(out)


def active_code(text: str) -> str:
    """Text used for metrics: no comments, literals, preprocessor or asm blocks."""
    return _strip_asm_blocks(_drop_preprocessor_lines(_strip_comments_and_literals(text)))


def _source_files(root: Path):
    exts = {".cpp", ".h", ".inl", ".hpp", ".inc"}
    return sorted(
        (p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts),
        key=lambda p: p.as_posix(),
    )


def scan(root: Path):
    """Return a deterministic audit report for *root*."""
    root = Path(root)
    if not root.is_dir():
        raise FileNotFoundError("root directory not found: %s" % root)
    files = _source_files(root)
    totals = OrderedDict((m.name, 0) for m in METRICS)
    unique_sets = {m.name: set() for m in METRICS}
    by_ext = {".cpp": 0, ".h": 0}
    per_file = {}
    source_files = []
    total_lines = 0
    code_lines = 0
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        total_lines += len(text.splitlines())
        code = active_code(text)
        code_lines += sum(1 for line in code.splitlines() if line.strip())
        by_ext[path.suffix.lower()] = by_ext.get(path.suffix.lower(), 0) + 1
        source_files.append(path.relative_to(root).as_posix())
        row = {}
        total = 0
        for metric in METRICS:
            matches = metric.pattern.findall(code)
            count = len(matches)
            row[metric.name] = count
            totals[metric.name] += count
            unique_sets[metric.name].update(matches)
            total += count
        if total:
            try:
                rel = path.relative_to(PROJECT_ROOT)
            except ValueError:
                rel = path
            per_file[rel.as_posix()] = {"total": total, "metrics": row}
    return {
        "schema_version": SCHEMA_VERSION,
        "root": root.as_posix(),
        "files": {"cpp": by_ext.get(".cpp", 0), "h": by_ext.get(".h", 0)},
        "lines": total_lines,
        "code_lines": code_lines,
        "metrics": totals,
        "unique": {name: len(unique_sets[name]) for name in totals},
        "per_kloc": {
            name: (round(totals[name] * 1000.0 / code_lines, 2) if code_lines else 0.0)
            for name in totals
        },
        "source_files": source_files,
        "per_file": per_file,
    }


def _portable_root(root):
    """Make the recorded root independent of the checkout/worktree location."""
    root = Path(root)
    try:
        return root.resolve().relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return root.name


def baseline_payload(report):
    """Strip non-baseline fields; keep the gate deterministic and small."""
    return {
        "schema_version": report["schema_version"],
        "metric_definitions_version": SCHEMA_VERSION,
        "root": _portable_root(report["root"]),
        "files": report["files"],
        "lines": report["lines"],
        "code_lines": report["code_lines"],
        "metrics": report["metrics"],
        "unique": report.get("unique", {}),
        "source_files": report.get("source_files", []),
    }


def load_baseline(path: Path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(
            "unsupported baseline schema_version: %r (expected %r)"
            % (data.get("schema_version"), SCHEMA_VERSION)
        )
    metrics = data.get("metrics")
    if not isinstance(metrics, dict):
        raise ValueError("baseline has no metrics object")
    if not isinstance(data.get("source_files"), list):
        raise ValueError("baseline has no source_files list (schema v2 requires file coverage)")
    return data


def fatal_scope_errors(report):
    """Empty or source-less scans can never be a legitimate baseline target."""
    errors = []
    total_files = report["files"]["cpp"] + report["files"]["h"]
    if total_files == 0 or not report.get("source_files"):
        errors.append("current tree has no .cpp/.h files")
    if report["files"]["cpp"] == 0:
        errors.append("current tree has no .cpp files")
    return errors


def scope_errors(report, baseline):
    """Return scope-integrity failures (empty/deleted/moved tree or wrong root)."""
    errors = fatal_scope_errors(report)
    cur_root = _portable_root(report["root"])
    base_root = baseline.get("root")
    if cur_root != base_root:
        errors.append("root mismatch: current %r != baseline %r" % (cur_root, base_root))
    base_files = set(baseline.get("source_files") or [])
    cur_files = set(report.get("source_files") or [])
    missing = sorted(base_files - cur_files)
    if missing:
        shown = ", ".join(missing[:20])
        if len(missing) > 20:
            shown += " ... (%d total)" % len(missing)
        errors.append("baseline source files missing: " + shown)
    base_lines = int(baseline.get("code_lines") or 0)
    cur_lines = int(report.get("code_lines") or 0)
    if base_lines and cur_lines < base_lines * 0.9:
        errors.append(
            "code_lines shrunk >10%%: %d -> %d" % (base_lines, cur_lines)
        )
    return errors


def compare(report, baseline):
    rows = []
    for metric in METRICS:
        cur = int(report["metrics"].get(metric.name, 0))
        if metric.name not in baseline["metrics"]:
            rows.append(
                {"name": metric.name, "current": cur, "baseline": None, "delta": None,
                 "status": "missing"}
            )
            continue
        base = int(baseline["metrics"][metric.name])
        delta = cur - base
        rows.append(
            {"name": metric.name, "current": cur, "baseline": base, "delta": delta,
             "status": "regressed" if delta > 0 else ("improved" if delta < 0 else "same")}
        )
    return rows


def _print_report(report, rows=None, top=0):
    print("Readability audit")
    print("  root: %s" % report["root"])
    print(
        "  files: %d (.cpp %d / .h %d), lines: %d, code lines: %d"
        % (
            report["files"]["cpp"] + report["files"]["h"],
            report["files"]["cpp"],
            report["files"]["h"],
            report["lines"],
            report["code_lines"],
        )
    )
    if rows is None:
        rows = [
            {"name": m.name, "current": report["metrics"][m.name], "baseline": None,
             "delta": None, "status": "n/a"}
            for m in METRICS
        ]
    print()
    print(
        "  %-22s %9s %9s %8s %8s %9s  %s"
        % ("metric", "current", "baseline", "delta", "unique", "per KLOC", "status")
    )
    for row in rows:
        base = "-" if row["baseline"] is None else str(row["baseline"])
        delta = "-" if row["delta"] is None else ("%+d" % row["delta"])
        uniq = report.get("unique", {}).get(row["name"], "-")
        kloc = report.get("per_kloc", {}).get(row["name"], 0.0)
        print(
            "  %-22s %9d %9s %8s %8s %9.2f  %s"
            % (row["name"], row["current"], base, delta, uniq, kloc, row["status"])
        )
    if top:
        ranked = sorted(
            report["per_file"].items(), key=lambda kv: (-kv[1]["total"], kv[0])
        )[: top]
        print()
        print("  top %d file(s) by flagged tokens:" % len(ranked))
        for path, info in ranked:
            print("    %6d  %s" % (info["total"], path))


def _write_baseline_atomic(path: Path, payload):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    tmp.replace(path)


def run_cli(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit readability debt markers in generated pal3 C++/headers."
    )
    parser.add_argument(
        "--root",
        default=None,
        help="source root to scan (default: <project>/pal3/src)",
    )
    parser.add_argument(
        "--baseline",
        default=None,
        help="baseline JSON path (default: <project>/data/status/readability_baseline.json)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare against baseline; exit 1 on metric/scope regression",
    )
    parser.add_argument(
        "--update-baseline",
        action="store_true",
        help="write current counts to the baseline file (explicit, review first)",
    )
    parser.add_argument(
        "--allow-scope-change",
        action="store_true",
        help="explicitly allow root/file-tree/code-line scope shrink or root change",
    )
    parser.add_argument(
        "--accept-regression",
        action="store_true",
        help="with --update-baseline, explicitly accept metric increases (requires human review)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=0,
        help="show top N files by flagged token count",
    )
    parser.add_argument(
        "--json-out",
        default=None,
        help="also write the full current report (with per-file counts) as JSON",
    )
    args = parser.parse_args(argv)

    if args.check and args.update_baseline:
        parser.error("--check and --update-baseline are mutually exclusive")
    if args.top < 0:
        parser.error("--top must be >= 0")

    root = Path(args.root) if args.root else DEFAULT_ROOT
    baseline_path = Path(args.baseline) if args.baseline else DEFAULT_BASELINE
    if not root.is_absolute():
        root = Path.cwd() / root
    if not baseline_path.is_absolute():
        baseline_path = Path.cwd() / baseline_path

    try:
        report = scan(root)
    except (OSError, ValueError) as e:
        print("readability audit error: %s" % e, file=sys.stderr)
        return 2

    if args.json_out:
        try:
            out = Path(args.json_out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        except OSError as e:
            print("readability audit: cannot write --json-out: %s" % e, file=sys.stderr)
            return 2

    rows = None
    rc = 0
    scope_failures = []
    if args.update_baseline:
        fatal = fatal_scope_errors(report)
        if fatal:
            for msg in fatal:
                print("readability audit error: %s" % msg, file=sys.stderr)
            print(
                "readability audit: refusing to write a baseline for an empty/source-less tree "
                "(scope waiver cannot override this)",
                file=sys.stderr,
            )
            return 1
        old = None
        if baseline_path.exists():
            try:
                old = load_baseline(baseline_path)
            except (OSError, ValueError, json.JSONDecodeError) as e:
                print(
                    "readability audit: existing baseline is obsolete/unreadable "
                    "(%s); rewriting as an explicit re-baseline" % e,
                    file=sys.stderr,
                )
        if old is not None:
            scope_failures = scope_errors(report, old)
            old_rows = compare(report, old)
            regressed = [r["name"] for r in old_rows if r["status"] == "regressed"]
            if scope_failures and not args.allow_scope_change:
                for msg in scope_failures:
                    print("readability audit error: scope change: %s" % msg, file=sys.stderr)
                print(
                    "readability audit: refusing to update baseline; "
                    "pass --allow-scope-change after reviewing the scope change",
                    file=sys.stderr,
                )
                return 1
            if regressed and not args.accept_regression:
                print(
                    "readability audit: refusing to update baseline with metric "
                    "increases: %s (pass --accept-regression only after human review)"
                    % ", ".join(regressed),
                    file=sys.stderr,
                )
                return 1
            rows = old_rows
        try:
            baseline_path.parent.mkdir(parents=True, exist_ok=True)
            _write_baseline_atomic(baseline_path, baseline_payload(report))
        except OSError as e:
            print("readability audit: cannot write baseline: %s" % e, file=sys.stderr)
            return 2
        if old is not None:
            for row in rows:
                if row["status"] == "regressed" and args.accept_regression:
                    row["status"] = "accepted-regression"
            print("Readability baseline updated: %s" % baseline_path)
    elif args.check:
        try:
            baseline = load_baseline(baseline_path)
        except (OSError, ValueError, json.JSONDecodeError) as e:
            print("readability audit error: %s" % e, file=sys.stderr)
            return 2
        fatal = fatal_scope_errors(report)
        if fatal:
            for msg in fatal:
                print("readability audit error: %s" % msg, file=sys.stderr)
            rc = 1
        scope_failures = scope_errors(report, baseline)
        if scope_failures and not args.allow_scope_change:
            for msg in scope_failures:
                if msg not in fatal:
                    print("readability audit error: scope change: %s" % msg, file=sys.stderr)
            rc = 1
        rows = compare(report, baseline)
        missing = [r["name"] for r in rows if r["status"] == "missing"]
        regressed = [r["name"] for r in rows if r["status"] == "regressed"]
        if missing:
            print(
                "readability audit error: baseline missing metrics: %s; "
                "review and refresh baseline" % ", ".join(missing),
                file=sys.stderr,
            )
            rc = 1
        if regressed:
            rc = 1
    _print_report(report, rows=rows, top=args.top)

    if args.check:
        if rc:
            if scope_failures:
                print()
                print("FAIL: scope change requires explicit review (--allow-scope-change)")
            regressed = [r["name"] for r in rows if r["status"] == "regressed"]
            if regressed:
                print()
                print("FAIL: readability regression in: %s" % ", ".join(regressed))
        else:
            improved = [r["name"] for r in rows if r["status"] == "improved"]
            total_delta = sum((r["delta"] or 0) for r in rows)
            print()
            if improved:
                print(
                    "PASS: no metric regressed; %d improved, net flagged token delta %+d"
                    % (len(improved), total_delta)
                )
            else:
                print("PASS: no metric regressed (counts unchanged)")
    return rc


def main():
    sys.exit(run_cli())


if __name__ == "__main__":
    main()
