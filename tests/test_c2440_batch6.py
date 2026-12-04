"""#436 C2440 第二批：四族生成侧规则的单测（不依赖生成器）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen', 'stages'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))

import stage5_fixup as S


def test_ptr_to_ulong_slot():
    code = "int f(){\n  *((_DWORD *)_this + 2) = this->m_pfather;\n}\n"
    out = S._fix_c2440_ptr_to_ulong(code)
    assert "(unsigned long)(this->m_pfather)" in out


def test_numeric_to_ptr_int_cast():
    code = "int f(){\n  char *p;\n  p = (int)&g_x;\n}\n"
    out = S._fix_c2440_numeric_to_ptr(code)
    assert "(char *)((int)&g_x)" in out


def test_fnptr_name_cast_gets_ampersand():
    code = "void f(){\n  api(DLGPROC_t, (DLGPROC)CCBStageCam::StoreCurrentView);\n}\n"
    out = S._fix_c2440_fnptr_name_cast(code)
    assert "(DLGPROC)&CCBStageCam::StoreCurrentView" in out


def test_deref_ulong_to_ptr():
    code = "int f(){\n  NPC *v;\n  v = *((_DWORD *)p + 1);\n}\n"
    out = S._fix_c2440_deref_to_ptr(code)
    assert "(NPC *)(*((_DWORD *)p + 1))" in out


def test_plain_int_assign_untouched():
    code = "int f(){\n  char *p;\n  p = 0;\n  p = 1;\n}\n"
    out = S._fix_c2440_numeric_to_ptr(code)
    assert out == code

def test_float_lvalue_cast_through_ulong():
    src = 'x = ((UIWnd *)((UIWnd *)pTargetPos[1]));\n'
    out = S._fix_c2440_cast_float_lvalue_ptr(src)
    assert out.strip() == 'x = ((UIWnd *)(unsigned long)(pTargetPos[1]));'

def test_int_prefix_before_ptr_cast():
    src = '*(int **)((char *)v7 + 4) = (int)(int *)99;\n'
    out = S._fix_c2440_int_cast_before_ptr(src)
    assert '= (int *)99;' in out

def test_pmf_address_cast_through_pmftoint():
    src = '(DLGPROC)&Cls::Proc,\n'
    out = S._fix_c2440_fnptr_pmf_address(src)
    assert out.strip() == '(DLGPROC)_PmfToInt(&Cls::Proc),'
