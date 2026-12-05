import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
import stages.emit_headers as eh  # noqa: E402


def test_nested_enum_index_names_and_shells():
    structs = {
        'UIPushButton': {'nested_types': {
            'UIPUSHBUTTON_STATE': {'kind': 'enum', 'values': {'PUSH_UP': 0}},
        }},
        'UIButton': {'nested_types': {
            'UIBUTTON_STATE': {'kind': 'enum', 'values': {'NORMAL': 0}},
        }},
    }
    names, shells, conflicts = eh._build_nested_enum_index(structs)
    assert 'UIPUSHBUTTON_STATE' in names and 'UIPushButton::UIPUSHBUTTON_STATE' in names
    assert shells['UIPushButton_UIPUSHBUTTON_STATE'] == 'UIPushButton'
    assert not conflicts


def test_nested_enum_shell_conflict_detected():
    structs = {
        'A': {'nested_types': {'State': {'kind': 'enum', 'values': {'X': 0}}}},
        'B': {'nested_types': {'State': {'kind': 'enum', 'values': {'Y': 0}}}},
    }
    _names, _shells, conflicts = eh._build_nested_enum_index(structs)
    assert conflicts['State'] == ['A', 'B']


def test_nested_enum_is_known_and_4_bytes():
    assert eh._is_known_enum('UIPUSHBUTTON_STATE')
    assert eh._estimate_member_size('UIPUSHBUTTON_STATE') == 4
    assert eh._estimate_member_size('UIStaticFlex::State') == 4


def test_shell_class_detected():
    assert eh._is_nested_enum_shell('UIButton_UIBUTTON_STATE')
    assert eh._is_nested_enum_shell('UIPushButton_UIPUSHBUTTON_STATE')
    assert not eh._is_nested_enum_shell('UIWnd')
