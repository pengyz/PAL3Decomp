import sys
sys.path.insert(0, 'pipeline/gen')
from stages.emit_headers import _merge_forced_refs


def test_551_union_adds_current_decomp_name():
    assert 'g_textBoxManager' in _merge_forced_refs({'old'}, {'g_textBoxManager'}, {'g_textBoxManager', 'local'})


def test_551_only_globs_names_enter():
    out = _merge_forced_refs({'old'}, {'g_A'}, {'g_B', 'local_var'})
    assert 'g_B' not in out and 'local_var' not in out


def test_551_disabled_returns_cache_only():
    assert _merge_forced_refs({'old'}, {'g_A'}, {'g_A'}, disabled=True) == {'old'}


def test_551_never_shrinks():
    assert {'old', 'g_A'} <= _merge_forced_refs({'old'}, {'g_A'}, {'g_A'})
