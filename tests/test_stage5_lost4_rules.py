"""#402 四条 LOST 的生成器规则单测（UIScenePanel / UIEmote 形态）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import (  # noqa: E402
    _fix_line_double_ptr_cast,
    _fix_line_self_ctor_extra_args,
    _fix_line_todo_member_call,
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


def test_self_ctor_extra_args_becomes_member_ctor():
    code = 'void UIEmote::Reset(int a2)\n{\n  UIEmote::UIEmote((UIEmote *)((char *)this - 68), a2);\n}\n'
    out = _fix_line_self_ctor_extra_args('  UIEmote::UIEmote((UIEmote *)((char *)this - 68), a2);', code)
    assert '(( char *)this - 68)))->UIEmote::UIEmote();' in out or '->UIEmote::UIEmote();' in out
    assert ', a2' not in out


def test_todo_member_call_becomes_inline_fnptr():
    line = '        (((TaskBookUI *)LODWORD(v35)))->_todo_456200();'
    out = _fix_line_todo_member_call(line)
    assert '((void (__thiscall *)(TaskBookUI *))0x456200)' in out
    assert '->_todo_' not in out
