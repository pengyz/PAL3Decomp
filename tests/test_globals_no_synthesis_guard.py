"""globals 只来自注解守卫（tools/globals_no_synthesis.py）单测（#696）。"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("globals_no_synthesis", ROOT / "tools/globals_no_synthesis.py")
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def _write(tmp_path: Path, header_lines, ann: dict):
    h = tmp_path / "globals.h"
    h.write_text("\n".join(header_lines) + "\n", encoding="utf-8")
    j = tmp_path / "globals.json"
    j.write_text(__import__("json").dumps(ann, ensure_ascii=False), encoding="utf-8")
    return h, j


def test_empty_diff_when_header_subset_of_annotations(tmp_path):
    h, j = _write(
        tmp_path,
        ["extern int g_a;", "extern char g_b[4];"],
        {"0x1000": {"name": "g_a", "type": "int"}, "0x1001": {"name": "g_b", "type": "char[4]"}},
    )
    r = mod.run(h, j)
    assert r["diff_total"] == 0
    assert r["globals_h_count"] == 2
    assert r["annotation_active_count"] == 2


def test_header_only_synthetic_is_diff_and_check_fails(tmp_path):
    h, j = _write(
        tmp_path,
        ["extern int g_a;", "extern int dword_SYNTH;"],
        {"0x1000": {"name": "g_a", "type": "int"}},
    )
    r = mod.run(h, j)
    assert r["header_only"] == ["dword_SYNTH"]
    assert r["diff_total"] == 1
    assert mod.main(["--globals-h", str(h), "--globals-json", str(j), "--check"]) == 1


def test_annotation_unemitted_is_advisory_not_diff(tmp_path):
    h, j = _write(
        tmp_path,
        ["extern int g_a;"],
        {
            "0x1000": {"name": "g_a", "type": "int"},
            "0x2000": {"name": "g_not_in_header", "type": "int"},
        },
    )
    r = mod.run(h, j)
    assert r["diff_total"] == 0
    assert r["annotation_unemitted"] == ["g_not_in_header"]


def test_skip_entry_in_header_is_advisory_not_diff(tmp_path):
    h, j = _write(
        tmp_path,
        ["extern int g_a;", "extern PtrArray g_skipme;"],
        {
            "0x1000": {"name": "g_a", "type": "int"},
            "0x1001": {"name": "g_skipme", "type": "PtrArray", "skip": True, "deleted": True},
        },
    )
    r = mod.run(h, j)
    assert r["diff_total"] == 0
    assert r["skip_but_emitted"] == ["g_skipme"]
    assert mod.main(["--globals-h", str(h), "--globals-json", str(j), "--check"]) == 0


def test_skip_entry_not_counted_as_unemitted(tmp_path):
    h, j = _write(
        tmp_path,
        ["extern int g_a;"],
        {
            "0x1000": {"name": "g_a", "type": "int"},
            "0x2000": {"name": "g_skip_only", "type": "skip"},
        },
    )
    r = mod.run(h, j)
    assert r["diff_total"] == 0
    assert r["annotation_unemitted"] == []
    assert r["annotation_skip_count"] == 1


def test_repo_tree_is_clean():
    """真实仓库：差集必须为 0（globals.h ⊆ globals.json）。"""
    h = ROOT / "pal3/src/globals.h"
    j = ROOT / "data/annotations/globals.json"
    if not h.exists() or not j.exists():
        return
    r = mod.run(h, j)
    assert r["diff_total"] == 0, r["header_only"][:10]
