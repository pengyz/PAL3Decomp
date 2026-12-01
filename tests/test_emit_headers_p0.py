import sys, tempfile, pathlib
sys.path.insert(0, 'pipeline/gen/stages')
sys.path.insert(0, 'pipeline/gen')
import emit_headers as eh


def test_enum_header_true():
    d = pathlib.Path(tempfile.mkdtemp())
    p = d / 'UIButton_UIBUTTON_STATE.h'
    p.write_text('enum UIBUTTON_STATE { NORMAL = 0 };', encoding='utf-8')
    assert eh._is_enum_header(p, 'UIBUTTON_STATE') is True


def test_enum_header_class_stub_false():
    d = pathlib.Path(tempfile.mkdtemp())
    p = d / 'UIButton_UIBUTTON_STATE.h'
    p.write_text('class UIButton_UIBUTTON_STATE{char _tail_000[4];};', encoding='utf-8')
    assert eh._is_enum_header(p, 'UIBUTTON_STATE') is False


def test_enum_header_substring_not_enum():
    d = pathlib.Path(tempfile.mkdtemp())
    p = d / 'X_State.h'
    p.write_text('// enum State mentioned in comment\nclass Y{};', encoding='utf-8')
    assert eh._is_enum_header(p, 'State') is False


def test_dedupe_paths():
    assert eh._dedupe_header_paths(['a.h', 'b.h', 'a.h', 'b.h', 'c.h']) == ['a.h', 'b.h', 'c.h']


def test_dedupe_empty():
    assert eh._dedupe_header_paths([]) == []
