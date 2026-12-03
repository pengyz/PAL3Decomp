"""#330 stage5 两条 cast 规则收窄：三类 RHS、函数指针跳过、后缀链不动。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from stages import stage5_fixup as S  # noqa: E402


def test_deref_slot_pointer_rhs_gets_cast():
    assert '(unsigned long)(ptr)' in S._fix_line_deref_slot_ptr_assign(
        '  *(_DWORD *)v5 = ptr;', {}, None)
    assert '(unsigned long)(&obj)' in S._fix_line_deref_slot_ptr_assign(
        '  *(_DWORD *)v5 = &obj;', {}, None)
    assert '(unsigned long)(operator new(8))' in S._fix_line_deref_slot_ptr_assign(
        '  *(_DWORD *)v5 = operator new(8);', {}, None)
    assert '(unsigned long)(((T *)p)->x())' in S._fix_line_deref_slot_ptr_assign(
        '  *(_DWORD *)v5 = ((T *)p)->x();', {}, None)


def test_deref_slot_function_pointer_cast_skipped():
    line = '  *(_DWORD *)v5 = (int (__stdcall *)(int))p;'
    assert S._fix_line_deref_slot_ptr_assign(line, {}, None) == line


def test_deref_slot_value_rhs_skipped():
    line = '  *(_DWORD *)v5 = 3 + 4;'
    assert S._fix_line_deref_slot_ptr_assign(line, {}, None) == line


def test_obj_to_int_bare_forms():
    assert S._fix_line_obj_to_int_cast('  r = (int)this[332];', {}, None) == '  r = (int)(&this[332]);'
    assert S._fix_line_obj_to_int_cast('  r = (int)this->ViewMatrix;', {}, None) == '  r = (int)(&this->ViewMatrix);'


def test_obj_to_int_member_chain_untouched():
    """#328 回归：前缀命中曾产出 (int)(&this[3]).m_pfather。"""
    for line in ('  if ( sel >= (int)this[3].m_pfather )',
                 '  v = (int)this->Member.sub;',
                 '  v = (int)this[3].arr[0];'):
        assert S._fix_line_obj_to_int_cast(line, {}, None) == line


def test_obj_to_int_pmf_slot_untouched():
    """pmf 槽/调用点形：`v104 = (int)this->m_X.UIWnd;` 取的是回调槽内容，不是对象地址。"""
    line = '  v104 = (int)this->m_unk_0x1743c.UIWnd;'
    assert S._fix_line_obj_to_int_cast(line, {}, None) == line


def test_rule_switches_default_on():
    assert S._STAGE5_DEREF_SLOT_PTR is True
    assert S._STAGE5_OBJ_TO_INT is True
