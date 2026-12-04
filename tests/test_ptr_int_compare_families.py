import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_ptr_int_compare_families


def test_void_ptr_ordered_compare():
    code = 'void *v2;\nif ( v2 >= 0 && v2 < nIndex )'
    out = _fix_ptr_int_compare_families(code)
    assert '(int)v2 >= 0' in out and '(int)v2 < (int)nIndex' in out


def test_ptr_vs_int_const_eq():
    code = 'gbChain1DNode *pGeomNode;\nif ( ((gbChain1DNode *)pGeomNode) == 43 )'
    out = _fix_ptr_int_compare_families(code)
    assert '(int)((gbChain1DNode *)pGeomNode) == 43' in out or '(int)__' in out


def test_ptr_vs_member_int():
    code = 'PalScript *v21;\nif ( v21 != g_ScriptSystemData.m_pCurrentBlock )'
    out = _fix_ptr_int_compare_families(code)
    assert 'v21 != (int)g_ScriptSystemData.m_pCurrentBlock' in out


def test_non_compare_untouched():
    code = 'void *v2;\nv2 = nIndex;'
    assert _fix_ptr_int_compare_families(code) == code
