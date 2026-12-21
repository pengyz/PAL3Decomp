import sys
sys.path.insert(0, 'pipeline/gen')
from stages.stage5_fixup import _fix_c2440_mfp_void_cast


def test_c2440_mfp_cast_through_pmf_to_int():
    s = '((gbVec3D *(*)(gbVec3D *, gbOBBox *))gbOBBox::GetCenter)(a, b);'
    out = _fix_c2440_mfp_void_cast(s)
    assert '_PmfToInt(gbOBBox::GetCenter)' in out


def test_c2440_void_call_comma_retired():
    s = 'result = (int)(unsigned long)(BinkClose(this->m_hBink));'
    out = _fix_c2440_mfp_void_cast(s)
    assert out == s
    assert ', 0)' not in out


def test_c2440_non_void_call_untouched():
    s = 'result = (int)(unsigned long)(Foo(x));'
    assert _fix_c2440_mfp_void_cast(s) == s


def test_c2440_array_psz_to_ulong():
    assert 'v23[0] = (unsigned long)pszRoleDir;' in _fix_c2440_mfp_void_cast('  v23[0] = pszRoleDir;')


def test_c2440_dword_pmember_to_ulong():
    s = 'for (; j < n; *(_DWORD *)(v24 + 68) = this->m_ListGrid[12].m_childs.m_pData )'
    assert '(unsigned long)(this->m_ListGrid[12].m_childs.m_pData)' in _fix_c2440_mfp_void_cast(s)


def test_c2440_plain_untouched():
    assert _fix_c2440_mfp_void_cast('v = 1;') == 'v = 1;'
