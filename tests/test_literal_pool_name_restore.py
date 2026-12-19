import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline.ida.literal_pool_filter import literal_name


def test_literal_name_returns_original_ida_name():
    assert literal_name({'ida_name': 'aUiGamemainuiPr_9'}) == 'aUiGamemainuiPr_9'
    assert literal_name({'ida_name': 'aUiGamemainuiSw_44'}) == 'aUiGamemainuiSw_44'


def test_literal_name_missing_or_invalid():
    assert literal_name({'type': 'char[5]'}) is None
    assert literal_name({'ida_name': ''}) is None
    assert literal_name(None) is None


def test_apply_restores_literal_name_after_create_strlit():
    src = (Path(__file__).resolve().parent.parent / 'pipeline' / 'ida' / 'apply_annotations.py').read_text()
    mark = src.index('log("[lit-pool] literal pool types: ok=%d skip=%d (total=%d)"')
    scope = src[:mark]
    assert 'literal_name(_info)' in scope
    assert '_pending_names.append((_va, _idn))' in scope
    assert '__pal3_lit_tmp_%x' in src
    assert 'literal_pool name postcondition failed' in src
