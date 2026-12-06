"""#494 free_functions 生成器侧：地址取 cast 临时量 + void** 赋值 cast。"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages import stage5_fixup as S  # noqa: E402


def test_addr_of_ptr_cast_dropped():
    src = '  (char *)&(int *)dword_A01B20 + 1,'
    assert S._fix_c494_addr_of_ptr_cast(src) == '  (char *)&dword_A01B20 + 1,'


def test_addr_of_ptr_cast_multiple_and_types():
    src = '  x = (char *)&(CCBUICtrl *)g_Thing + 2;\n  y = (char *)&(int *)g_Other;'
    out = S._fix_c494_addr_of_ptr_cast(src)
    assert '(int *)' not in out and '(CCBUICtrl *)' not in out
    assert '&g_Thing + 2' in out and '&g_Other' in out


def test_addr_of_non_cast_untouched():
    src = '  p = &a[i];\n  q = &(*v);\n  r = &s->m_x;'
    assert S._fix_c494_addr_of_ptr_cast(src) == src


def test_voidpp_assign_cast_fixed():
    src = '  void **v15; // ecx\n  v15 = (void *)(g_pScriptObjArray);'
    out = S._fix_c494_voidpp_assign(src)
    assert 'v15 = (void **)(g_pScriptObjArray);' in out


def test_voidpp_assign_other_var_untouched():
    src = '  void *v1;\n  v2 = (void *)(g_X);'
    assert S._fix_c494_voidpp_assign(src) == src
