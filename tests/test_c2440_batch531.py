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


def test_generic_return_ctor_branch_removed():
    # 旧通用 return p->Cls::Cls() 丢弃构造分支已删，不再改写
    code = "return v1->CEffModel::CEffModel();\n"
    assert _fix_c2440_batch531(code) == code


def test_ceffmodel_return_ctor_uses_placement_new():
    # 唯一 active CEffModel 形态由 P-A16 处理（0x4cfd00 尾跳构造 0x4cfc70）
    import types
    from stages.stage5_fixup import _run_inner
    ctx = types.SimpleNamespace(
        is_free_function=False, cls_name='CEffModel', member_index=None,
        classless_names=None, sig='void *__thiscall CEffModel::AllocEffect()',
        is_dtor=False)
    src = (
        "void *__thiscall CEffModel::AllocEffect(CEffModel *this)\n{\n"
        "  CEffModel *v1;\n  v1 = (CEffModel *)operator new(0x68u);\n"
        "  if ( v1 )\n    return v1->CEffModel::CEffModel();\n"
        "  else\n    return 0;\n}\n"
    )
    out = _run_inner(src, ctx)
    assert 'return new ((void *)v1) CEffModel();' in out
    assert 'return v1;' not in out


def test_binkclose_dead_branch_not_rewritten():
    code = "v = (T)(unsigned long)(BinkClose(v4));\n"
    out = _fix_c2440_batch531(code)
    assert out == code


def test_int_ptr_ptr_dead_branch_not_rewritten():
    code = "p = (int * *)q;\n"
    out = _fix_c2440_batch531(code)
    assert out == code


def test_class_value_from_declared_local_pointers():
    code = (
        "void f()\n{\n"
        "  PAL_GDB *v6;\n"
        "  gbSound3DNode *v16;\n"
        "  this[431] = (SoundContext)v6;\n"
        "  v44 = (OpenSceneFile)v16;\n"
        "  int x = (int)v6;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(
        code, class_sizes={'SoundContext': 4, 'OpenSceneFile': 4})
    assert "*(SoundContext *)(&v6)" in out
    assert "*(OpenSceneFile *)(&v16)" in out
    assert "(int)v6" in out


def test_class_value_from_declared_scalar_parameter():
    code = (
        "void SoundContext::CreateSubPanels(int nMode)\n{\n"
        "  this[434] = (SoundContext)nMode;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(code, class_sizes={'SoundContext': 4})
    assert "*(SoundContext *)(&nMode)" in out


def test_lparam_array_and_global_casts_preserved():
    code = (
        "void CCBRoleState::UpdateDebugTreeView()\n{\n"
        "  char Buffer[256];\n"
        "  LPARAM lParam[10];\n"
        "  lParam[5] = (LPARAM)Buffer;\n"
        "  lParama[3] = (LPARAM)aRole_0;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(code, class_sizes={})
    assert "(LPARAM)Buffer" in out
    assert "(LPARAM)aRole_0" in out
    assert "*(LPARAM *)" not in out


def test_class_value_rejects_local_array_and_global():
    code = (
        "void f()\n{\n"
        "  char Buffer[32];\n"
        "  x = (SoundContext)Buffer;\n"
        "  y = (SoundContext)aRole_0;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(code, class_sizes={'SoundContext': 4})
    assert "(SoundContext)Buffer" in out
    assert "(SoundContext)aRole_0" in out
    assert "*(SoundContext *)" not in out


def test_class_value_rejects_unknown_global_and_non_4byte_target():
    code = (
        "void f()\n{\n"
        "  int v;\n"
        "  x = (SoundContext)unknownGlobal;\n"
        "  x = (Big)v;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(
        code, class_sizes={'SoundContext': 4, 'Big': 8})
    assert "(SoundContext)unknownGlobal" in out
    assert "(Big)v" in out
    assert "*(SoundContext *)" not in out
    assert "*(Big *)" not in out


def test_class_value_rejects_unknown_class_size():
    code = (
        "void f()\n{\n"
        "  PAL_GDB *v6;\n"
        "  x = (SoundContext)v6;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(code, class_sizes={})
    assert "(SoundContext)v6" in out
    assert "*(SoundContext *)" not in out


def test_non_class_uppercase_casts_preserved():
    code = (
        "void f()\n{\n"
        "  char *v5;\n"
        "  x = (LONG)v5;\n"
        "  y = (HWND)g_hCombatDlg2;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(code, class_sizes={})
    assert "(LONG)v5" in out
    assert "(HWND)g_hCombatDlg2" in out
    assert "*(LONG *)" not in out
    assert "*(HWND *)" not in out


def test_function_pointer_cast_preserved():
    code = (
        "void f()\n{\n"
        "  WndClass.lpfnWndProc = (WNDPROC)WinProc;\n"
        "}\n"
    )
    out = _fix_c2440_batch531(code, class_sizes={})
    assert "(WNDPROC)WinProc" in out
    assert "*(WNDPROC *)" not in out


def test_local_4byte_vars_helper():
    from stages.stage5_fixup import _batch531_local_4byte_vars
    code = (
        "void f(int n, char *p, double d)\n{\n"
        "  int x;\n"
        "  char Buffer[4];\n"
        "  double y;\n"
        "  const char *s;\n"
        "}\n"
    )
    v = _batch531_local_4byte_vars(code)
    assert {'n', 'p', 'x', 's'} <= v
    assert 'Buffer' not in v
    assert 'd' not in v and 'y' not in v


def test_explicit_this_nosig_address_arg_untouched():
    from stages.stage5_fixup import _fix_531_explicit_this_calls
    code = "      gbVec3D::Normalize(&v42);\n"
    # Disable the header fallback: without an explicit __thiscall sig the call
    # must stay fail-closed even though gbVec3D::Normalize exists in the SDK.
    assert _fix_531_explicit_this_calls(code, {}, set(), sdk_header='') == code


def test_explicit_this_nosig_deref_arg_untouched():
    from stages.stage5_fixup import _fix_531_explicit_this_calls
    code = "UISystem::Destroy(*(_DWORD *)(x + 36));\n"
    assert _fix_531_explicit_this_calls(code, {}, set(), sdk_header='') == code


def test_dword_ptr_cast_only_for_dword_ptr():
    out = _fix_c2440_batch531("float *i;\nfor ( i = &this->m_aEmotesBytes[52]; *i; i += 568 )\n")
    assert "unsigned long *" not in out
