"""free-function match coverage regression tests.

The class-method path in compare_pal3.build_mangled_map must remain unchanged;
free decomp names are an additive lookup-only path.  No byte/L1 comparison
logic is exercised or changed here.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline' / 'ida'))

import pytest
import vc6_mangler  # noqa: E402  imported with the same name as build_mangled_map

import pipeline.compare_pal3 as cp  # noqa: E402


@pytest.fixture(autouse=True)
def _isolate_annotation_supply(monkeypatch):
    """Keep these unit tests independent of annotation-derived dtor keys."""
    monkeypatch.setattr(cp, '_load_annotation_dtors', lambda: [])
    monkeypatch.setattr(cp, '_load_dtor_candidates', lambda: set())


def _entry(name, signature, va=0x401000, size=10):
    return {'name': name, 'va': va, 'size': size, 'signature': signature}


def test_free_cdecl_keys_and_original_entry():
    entry = _entry('compiler_init_00511CA0', 'int __cdecl()', 0x511CA0, 57)
    m2e, failed = cp.build_mangled_map({'compiler_init_00511CA0': entry})
    assert failed == 0

    key = '?compiler_init_00511CA0@@YAHXZ'
    assert vc6_mangler.mangle_global(
        'compiler_init_00511CA0', 'int __cdecl()') == key
    assert m2e[key] == [entry]
    # match_symbols hands the same decomp entry (va/size/signature intact) to
    # the existing byte-compare path; no name-only placeholder is created.
    matched = cp.match_symbols({key: {}}, m2e, {})
    assert matched[key] == [entry]
    assert matched[key][0]['va'] == 0x511CA0
    assert matched[key][0]['size'] == 57
    assert matched[key][0]['signature'] == 'int __cdecl()'


def test_free_zero_and_argument_cdecl_keys():
    zero = _entry('NullCallback', 'void __cdecl()', 0x411000, 1)
    with_arg = _entry('FreeHelper', 'int __cdecl(int)', 0x411010, 8)
    m2e, failed = cp.build_mangled_map({
        'NullCallback': zero,
        'FreeHelper': with_arg,
    })
    assert failed == 0
    assert m2e['?NullCallback@@YAXXZ'] == [zero]
    assert m2e['?FreeHelper@@YAHH@Z'] == [with_arg]


def test_class_method_path_still_works_alongside_free_functions():
    method = _entry('Actor::Remove', 'void __thiscall(int)', 0x412000, 12)
    free = _entry('FreeHelper', 'void __cdecl()', 0x412100, 3)
    m2e, failed = cp.build_mangled_map({
        'Actor::Remove': method,
        'FreeHelper': free,
    })
    assert failed == 0
    assert m2e['?Remove@Actor@@QAEXH@Z'] == [method]
    assert m2e['?FreeHelper@@YAXXZ'] == [free]


def test_special_and_c_decorated_names_not_in_free_map():
    # These names are deliberately present in the fake index to prove the new
    # free pass excludes them rather than mangling them as global functions.
    m2e, failed = cp.build_mangled_map({
        '??3@YAXPAX0@Z': _entry('??3@YAXPAX0@Z', 'void __cdecl(void *)'),
        '_WinMain@16': _entry('_WinMain@16', 'int __cdecl()'),
    })
    assert failed == 0
    assert '??3@YAXPAX0@Z' not in m2e
    assert not any('_WinMain' in key for key in m2e)
    assert '?_WinMain@16@@YAHXZ' not in m2e


def test_duplicate_free_name_preserves_all_and_logs(capsys):
    first = _entry('DupFree', 'void __cdecl()', 0x413000, 4)
    second = _entry('DupFree', 'void __cdecl()', 0x413010, 4)

    class _DuplicateIndex:
        def items(self):
            return [('DupFree', first), ('DupFree', second)]

    m2e, failed = cp.build_mangled_map(_DuplicateIndex())
    assert failed == 0
    assert m2e['?DupFree@@YAXXZ'] == [first, second]
    err = capsys.readouterr().err
    assert 'free-function duplicate names=1 keys=1' in err
    assert 'candidates preserved as list' in err


def test_duplicate_free_key_with_distinct_names_is_safe(monkeypatch):
    a = _entry('A', 'void __cdecl()', 0x414000, 4)
    b = _entry('B', 'void __cdecl()', 0x414010, 4)
    monkeypatch.setattr(vc6_mangler, 'mangle_global',
                        lambda name, signature: '?Shared@@YAXXZ')
    m2e, failed = cp.build_mangled_map({'A': a, 'B': b})
    assert failed == 0
    assert m2e['?Shared@@YAXXZ'] == [a, b]


def test_mangle_global_exception_is_counted(monkeypatch):
    def _raise(name, signature):
        raise RuntimeError('bad signature')

    monkeypatch.setattr(vc6_mangler, 'mangle_global', _raise)
    m2e, failed = cp.build_mangled_map({
        'BrokenFree': _entry('BrokenFree', 'void __cdecl()'),
    })
    assert failed == 1
    assert not any('BrokenFree' in key for key in m2e)


def test_unmapped_mangled_symbol_still_skipped():
    assert cp.match_symbols({'?Unknown@@YAXXZ': {}}, {}, {}) == {}

def test_struct_class_pointer_symbol_variant_matches():
    """PAU/PAV (struct/class) spelling variants are a lookup-only fallback."""
    entry = _entry('gbUIQuad_RenderOffsetQuad',
                   'int __cdecl(int, float, gbTextureArray *)', 0x540D20, 158)
    pav = '?gbUIQuad_RenderOffsetQuad@@YAHHHHHMMPAIPAVgbTextureArray@@@Z'
    pau = '?gbUIQuad_RenderOffsetQuad@@YAHHHHHMMPAIPAUgbTextureArray@@@Z'
    matched = cp.match_symbols({pau: {}}, {pav: [entry]}, {})
    assert matched[pau] == [entry]
    matched_rev = cp.match_symbols({pav: {}}, {pau: [entry]}, {})
    assert matched_rev[pav] == [entry]
