"""#324 C2440 第三批：整数槽/整数指针互转 + 对象取整型位。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from stages import stage5_fixup as S  # noqa: E402


def test_deref_int_slot_ptr_assign():
    line = '  *(_DWORD *)_this = (((gbEffectMgr *)p))->gbEffectMgr::NewRenderEffect("x", 0);'
    out = S._fix_line_deref_slot_ptr_assign(line, {}, None)
    assert '(unsigned long)(' in out






def test_obj_to_int_this_index():
    assert S._fix_line_obj_to_int_cast('  result = (int)this[332];', {}, None) == '  result = (int)(&this[332]);'


def test_obj_to_int_sdk_member():
    assert S._fix_line_obj_to_int_cast('  result = (int)this->ViewMatrix;', {}, None) == '  result = (int)(&this->ViewMatrix);'


def test_plain_int_assign_untouched():
    assert S._fix_line_int_to_ptr_assign('  v = 3;', {'v': {'kind': 'value', 'base': 'int'}}, None) == '  v = 3;'
