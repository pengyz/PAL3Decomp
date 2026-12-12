"""#689 globals 合成退役：globals.h/cpp 只允许来自注解。"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "pipeline/gen/stages/emit_headers.py"


def test_forced_synthesis_definition_removed():
    src = SRC.read_text(encoding="utf-8")
    assert "def _forced_global_entries(" not in src
    assert "= _forced_global_entries(" not in src


def test_sources_use_annotation_map():
    src = SRC.read_text(encoding="utf-8")
    # 头与 cpp 两个来源都改走注解映射
    assert src.count("_annotation_global_map()") >= 2
    assert "_export_globs = _annotation_global_map()" in src
    assert "_glbs = _annotation_global_map()" in src


def test_annotation_map_filter_contract():
    src = SRC.read_text(encoding="utf-8")
    m = re.search(r"def _annotation_global_map\(\):(.*?)\ndef ", src, re.S)
    assert m, "helper missing"
    body = m.group(1)
    assert "'skip', 'exclude'" in body
    assert "orig_type" in body
    # 注解显式非 skip 时不得再被池/字面量过滤静默
    assert "ann_info.get('type') not in (None, 'skip', 'exclude')" in src
