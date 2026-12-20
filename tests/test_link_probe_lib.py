import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from pipeline.link_probe import parse_link_output


def test_import_lib_collision_is_not_tree_odr():
    text = ('gbengine.lib(gbengine.dll) : error LNK2005: '
            '"public: virtual __thiscall gbLightObj::~gbLightObj(void)" '
            '(??1gbLightObj@@UAE@XZ) already defined in 123.obj')
    by_code, unresolved, duplicates, lib_over = parse_link_output(text)
    assert not duplicates
    assert '??1gbLightObj@@UAE@XZ' in lib_over


def test_tree_odr_still_counted():
    text = 'a.obj : error LNK2005: "int g_x" (?g_x@@3HA) already defined in b.obj'
    by_code, unresolved, duplicates, lib_over = parse_link_output(text)
    assert '?g_x@@3HA' in duplicates and not lib_over


def test_unresolved_after_lib_still_parsed():
    text = ('1.obj : error LNK2001: unresolved external symbol "void __cdecl f(void)" (?f@@YAXXZ)')
    by_code, unresolved, duplicates, lib_over = parse_link_output(text)
    assert '?f@@YAXXZ' in unresolved


def test_force_multiple_lnk4006_import_override_is_recorded():
    text = ('gbengine.lib(gbengine.dll) : warning LNK4006: '
            '"public: virtual __thiscall gbLightObj::~gbLightObj(void)" '
            '(??1gbLightObj@@UAE@XZ) already defined in 16980341.obj; second definition ignored')
    by_code, unresolved, duplicates, lib_over = parse_link_output(text)
    assert not duplicates and not unresolved
    assert '??1gbLightObj@@UAE@XZ' in lib_over
