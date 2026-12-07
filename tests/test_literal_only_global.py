import sys; sys.path.insert(0, 'pipeline/gen')
from literal_globals import is_literal_only_global

def test_string_literal_skipped():
    assert is_literal_only_global('aUiMain', {'aUiMain': '"ui\\main"'}, referenced=set())

def test_float_literal_skipped():
    assert is_literal_only_global('flt_56A018', {'flt_56A018': '1.0f'}, referenced=set())

def test_referenced_not_skipped():
    assert not is_literal_only_global('aM02', {'aM02': '"m02"'}, referenced={'aM02'})

def test_unknown_not_skipped():
    assert not is_literal_only_global('g_SceneMgr', {'aUiMain': '"x"'}, referenced=set())

def test_empty_name():
    assert not is_literal_only_global('', {'': '""'}, referenced=set())
