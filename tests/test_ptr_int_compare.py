"""#380 C2446/C2040 指针↔整数比较归一（唯一读点 ptr_int_compare）回归测试。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline', 'gen'))

import ptr_int_compare as pic  # noqa: E402


def _n(line):
    return pic.normalize_compare_line(line)


def test_int_vs_pointer_member_wrapped():
    out = _n('        if ( v21 != g_ScriptSystemData.m_pCurrentBlock )')
    assert '(void *)(v21)' in out and 'g_ScriptSystemData.m_pCurrentBlock' in out


def test_int_var_vs_void_global_wrapped():
    # nIndex 在 ida _globals 中 type=skip ⇒ 发成 void*，整数侧必须包 void*
    out = _n('      if ( v2 >= 0 && v2 < nIndex )')
    assert '(void *)(v2)' in out


def test_float_literal_not_split():
    # 0.0f 不得被拆成 (void *)(0).0f（首次接线爆库的回归）
    out = _n('      while ( *(float *)&v34 != 0.0f );')
    assert out.strip() == 'while ( *(float *)&v34 != 0.0f );'


def test_pointer_member_arrow_line_untouched():
    line = '        if ( this->m_pA != g_ScriptSystemData.m_pCurrentBlock )'
    assert _n(line) == line


def test_string_line_untouched():
    line = '        LogMessage("a %s\\n", g_ScriptSystemData.m_pCurrentBlock);'
    assert pic.normalize_ptr_int_compares(line) == line


def test_pointer_member_side_not_cast_into_integer():
    # 指针侧永不被转成整数：只允许整数侧包 void*
    out = _n('        if ( v2 != g_ScriptSystemData.m_pCurrentBlock )')
    assert '(unsigned long)' not in out and '(int)' not in out
