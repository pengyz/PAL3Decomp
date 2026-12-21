"""#402 四条 LOST 的生成器规则单测（UIScenePanel / UIEmote 形态）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import (  # noqa: E402
    _fix_line_double_ptr_cast,
    _fix_line_self_ctor_extra_args,
    _fix_line_todo_member_call,
    _fix_singleton_byvalue_decls,
    _fix_static_method_calls,
)


def test_double_slot_pointer_cast_uses_lodword():
    line = '  v7 = ((TaskBookUI *)v35)->m_x;'
    vt = {'v35': {'kind': 'value', 'base': 'double', 'stars': 0}}
    out = _fix_line_double_ptr_cast(line, vt)
    assert '((TaskBookUI *)LODWORD(v35))' in out


def test_non_double_slot_untouched():
    line = '  v7 = ((TaskBookUI *)v35)->m_x;'
    vt = {'v35': {'kind': 'ptr', 'base': 'void', 'stars': 1}}
    assert _fix_line_double_ptr_cast(line, vt) == line


def test_self_ctor_extra_args_is_retired_fail_closed():
    code = 'void UIEmote::Reset(int a2)\n{\n  UIEmote::UIEmote((UIEmote *)((char *)this - 68), a2);\n}\n'
    line = '  UIEmote::UIEmote((UIEmote *)((char *)this - 68), a2);'
    assert _fix_line_self_ctor_extra_args(line, code) == line


def test_todo_member_call_is_retired_fail_closed():
    line = '        (((TaskBookUI *)LODWORD(v35)))->_todo_456200();'
    assert _fix_line_todo_member_call(line) == line


def test_static_method_call_rewrite_is_retired_fail_closed():
    code = '  ((SomeClass *)0)->StaticOrMember(x);\n'
    assert _fix_static_method_calls(code) == code


def test_singleton_byvalue_rewrite_is_retired_fail_closed():
    code = '  gbSingleton_Math math;\n'
    assert _fix_singleton_byvalue_decls(code) == code
