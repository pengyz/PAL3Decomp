"""#420 限定调用接收者强转单测。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_line_qualified_call_receiver  # noqa: E402


def test_unrelated_decl_type_gets_cast():
    out = _fix_line_qualified_call_receiver(
        '        v10->UIScenePanel::UIScenePanel();',
        {'v10': {'kind': 'ptr', 'base': 'CCBUI'}}, None)
    assert out == '        ((UIScenePanel *)(v10))->UIScenePanel::UIScenePanel();'


def test_same_decl_type_untouched():
    src = '  v->CCBUI::Foo();'
    assert _fix_line_qualified_call_receiver(src, {'v': {'kind': 'ptr', 'base': 'CCBUI'}}, None) == src


def test_already_casted_untouched():
    src = '  ((CCBUI *)v)->CCBUI::Foo();'
    assert _fix_line_qualified_call_receiver(src, {'v': {'kind': 'ptr', 'base': 'CCBUI'}}, None) == src


def test_unknown_receiver_untouched():
    src = '  x->Cls::M();'
    assert _fix_line_qualified_call_receiver(src, {}, None) == src
