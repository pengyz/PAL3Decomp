"""_fix_line_uint_minus_ptr must not treat a member-access arrow as subtraction."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_line_uint_minus_ptr  # noqa: E402


def test_pointer_difference_form1_still_converts():
    line = '  p = (unsigned int)((char *)a) - (char *)b;'
    out = _fix_line_uint_minus_ptr(line, None)
    assert out == '  p = (unsigned int)((char *)((char *)a) - (char *)b);'


def test_pointer_difference_form2_still_converts():
    line = '  v = (int)(char *)a - b;'
    out = _fix_line_uint_minus_ptr(line, None)
    assert out == '  v = (unsigned int)((char *)a - (char *)b);'


def test_member_arrow_is_not_matched_as_minus():
    line = ('  pNewBuffer = (unsigned int)(char *)(((Array *)&g_SceneMgrPrefix))'
            '->Array::Insert((void *)g_SceneMgrPrefix.m_nSize, m_pData, v15);')
    assert _fix_line_uint_minus_ptr(line, None) == line
