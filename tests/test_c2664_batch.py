import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
os.environ.pop('PAL3_DISABLE_444_C2664', None)
from stages.stage5_fixup import _fix_c2664_named_calls as f

def test_setat_int():
    assert '(int)(unsigned long)(nIndex)' in f('((PtrArray *)&g)->PtrArray::SetAt(nIndex, (int)v4);')

def test_hwnd():
    assert '(HWND)(hDlga)' in f('((CCBUICtrl *)hDlga)->CCBUICtrl::SendWindowMessage(hDlga, v9 + 28);')

def test_addr_lvalue():
    assert 'GetPosition(&(pOut[0].x), 0)' in f('((RoleSystem *)&g)->RoleSystem::GetPosition(pOut[0].x, 0);')

def test_nested_args():
    assert '(void *)(a2)' in f('a1->m_hBink = (BINK *)BinkOpen(a2, a5);')

def test_already_cast_untouched():
    line = '((PtrArray *)&g)->PtrArray::SetAt((int)(nIndex), (int)v4);'
    assert f(line) == line

def test_env_off():
    os.environ['PAL3_DISABLE_444_C2664'] = '1'
    try:
        line = 'BinkOpen(a2, a5);'
        assert f(line) == line
    finally:
        os.environ.pop('PAL3_DISABLE_444_C2664', None)

def test_other_class_getposition_untouched():
    line = '((UIProgressBar *)this->m_pRoleStateGP[1])->UIProgressBar::GetPosition(5);'
    assert f(line) == line
