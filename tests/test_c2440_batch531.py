import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
from stages.stage5_fixup import _fix_c2440_batch531

def test_dword_array_from_ptr():
    code = "char *pszRoleDir;\n_DWORD v23[2];\nv23[0] = pszRoleDir;\nv23[1] = 0;\n"
    out = _fix_c2440_batch531(code)
    assert "v23[0] = (unsigned long)(pszRoleDir);" in out
    assert "v23[1] = 0;" in out

def test_dword_slot_from_member_chain():
    code = "*(_DWORD *)(v24 + 68) = this->m_ListGrid[12].m_childs.m_pData;\n"
    out = _fix_c2440_batch531(code)
    assert "= (unsigned long)(this->m_ListGrid[12].m_childs.m_pData);" in out

def test_dword_ptr_from_addr_of_char():
    code = "_DWORD *i; // edx\nfor ( i = &this->m_aEmotesBytes[52]; *i; i += 568 )\n"
    out = _fix_c2440_batch531(code)
    assert "(unsigned long *)(&this->m_aEmotesBytes[52])" in out

def test_return_ctor_to_pointer():
    code = "return v1->CEffModel::CEffModel();\n"
    out = _fix_c2440_batch531(code)
    assert out.strip() == "return v1;"

def test_class_value_from_pointer():
    code = "this[431] = (SoundContext)v6;\nv44 = (OpenSceneFile)v16;\nint x = (int)v6;\n"
    out = _fix_c2440_batch531(code)
    assert "*(SoundContext *)(&v6)" in out
    assert "*(OpenSceneFile *)(&v16)" in out
    assert "(int)v6" in out

def test_explicit_this_address_arg():
    from stages.stage5_fixup import _fix_531_explicit_this_calls
    out = _fix_531_explicit_this_calls("      gbVec3D::Normalize(&v42);\n")
    assert "((gbVec3D *)(&v42))->gbVec3D::Normalize();" in out

def test_explicit_this_deref_arg():
    from stages.stage5_fixup import _fix_531_explicit_this_calls
    out = _fix_531_explicit_this_calls("UISystem::Destroy(*(_DWORD *)(x + 36));\n")
    assert "->UISystem::Destroy();" in out

def test_dword_ptr_cast_only_for_dword_ptr():
    out = _fix_c2440_batch531("float *i;\nfor ( i = &this->m_aEmotesBytes[52]; *i; i += 568 )\n")
    assert "unsigned long *" not in out
