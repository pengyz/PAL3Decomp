import os, sys
sys.path.insert(0, 'pipeline/gen/stages')
sys.path.insert(0, 'pipeline/gen')
import stage5_fixup as s


def _run(code, fn):
    os.environ.pop('PAL3_DISABLE_441_BITCAST', None)
    return fn(code)


def test_fnptr_member_grpinput_uses_byte_offset():
    code = '  ((void (*)(GRPinput *, int))this->m_lpDI[24])(this, 1);\n'
    out = _run(code, s._fix_c2440_fnptr_member)
    assert '(unsigned long)(*(unsigned long *)((char *)(this->m_lpDI) + 24))' in out


def test_fnptr_member_struct_reads_first_dword():
    code = 'void f(CCBRoleState *this) { m_SlotWidgets = (void (**)(UIWnd *, _DWORD))this->m_SlotWidgets; }\n'
    out = _run(code, s._fix_c2440_fnptr_member)
    assert '(unsigned long)(*(unsigned long *)&(this->m_SlotWidgets))' in out


def test_fnptr_member_int_value():
    code = 'void f(CCBStage *this) { nEffLinker = (int (**)(char *, int))this->m_aTask[0].SubTask[2].nEffLinker; }\n'
    out = _run(code, s._fix_c2440_fnptr_member)
    assert '(unsigned long)(*(unsigned long *)&(this->m_aTask[0].SubTask[2].nEffLinker))' in out


def test_fnptr_member_keeps_qualified_method():
    code = '  String = (char *)this->PalScript::GetString();\n'
    out = _run(code, s._fix_c2440_fnptr_member)
    assert out == code


def test_scalar_from_pointer_var():
    code = 'int v23;\nchar *pszRoleDir;\nvoid f(){\n  v23[0] = pszRoleDir;\n}\n'
    out = _run(code, s._fix_c2440_scalar_from_ptr)
    assert '(int)(unsigned long)(pszRoleDir)' in out


def test_scalar_from_void_binkclose_uses_int_fnptr():
    code = 'int result;\nstruct S { void *m; };\nvoid f(S *s){\n  result = BinkClose(s->m);\n}\n'
    out = _run(code, s._fix_c2440_scalar_from_ptr)
    assert 'result = ((int (__stdcall *)(void *))BinkClose)(s->m);' in out
    assert ', 0)' not in out


def test_ptr_recast_cross_type():
    code = 'CCBUI *v10;\nvoid f(){\n  v10 = (UIScenePanel *)operator new(0x379C);\n}\n'
    out = _run(code, s._fix_c2440_ptr_recast)
    assert 'v10 = (CCBUI *)((UIScenePanel *)operator new(0x379C))' in out


def test_charptr_array_elem():
    code = 'char *Format[6];\nvoid f(){\n  Format[5] = (char)v8;\n}\n'
    out = _run(code, s._fix_c2440_charptr_elem)
    assert 'Format[5] = (char *)(char)v8;' in out


def test_env_switch_disables():
    os.environ['PAL3_DISABLE_441_BITCAST'] = '1'
    code = '  ((void (*)(GRPinput *, int))this->m_lpDI[24])(this, 1);\n'
    assert s._fix_c2440_fnptr_member(code) == code
    os.environ.pop('PAL3_DISABLE_441_BITCAST')


def test_pmf_local_g2a_value_keeps_value():
    code = ('  int (__thiscall *nEffLinker)(char *, int);\n'
            '  nEffLinker = (int (*)(char *, int))this->m_aTask[0].SubTask[2].nEffLinker;\n')
    out = _run(code, s._fix_c2440_fnptr_member)
    out = _run(out, s._fix_641_cleanup)
    assert '*(void **)&nEffLinker = (void *)(unsigned long)(*(unsigned long *)&(this->m_aTask[0].SubTask[2].nEffLinker));' in out
    assert '&(this->m_aTask[0].SubTask[2].nEffLinker)' in out
    assert '(void *)&(' not in out


def test_rhs_top_level_arith_helper():
    h = s._c2440_rhs_has_top_level_arith
    assert h('v5 + *(float *)&this->m_fRotationAccum')
    assert h('fDelta - *(float *)&this->m_pEM')
    assert h('p->x * 2')
    assert h('p - 4')
    assert h('p->f(1) + 2')
    assert h('(p->x + 1)')
    assert not h('p->x')
    assert not h('p->arr[1 + 2]')
    assert not h('*p->x')
    # Comments are not arithmetic, even when they contain `/`, `*` or `+`.
    assert not h('obj->GetPtr() /* [ROWTABLE] */')
    assert not h('p->x /* + */')
    assert not h('p->x // comment')
    assert h('p->x /* c */ + 1')
    assert h('p->x + /* [ROWTABLE] */ 1')
    # Deliberately recorded boundary: true pointer arithmetic is treated as
    # scalar expression because the heuristic has no member type information.
    assert h('p->next + 1')
    assert h('(*pp) + 1')


def test_scalar_pointer_call_with_rowtable_comment_still_wraps():
    code = ('struct Obj { char *GetPtr(); };\n'
            'int v;\n'
            'void f(Obj *obj){\n'
            '  v = obj->GetPtr() /* [ROWTABLE] */;\n'
            '}\n')
    out = _run(code, s._fix_c2440_scalar_from_ptr)
    assert 'v = (int)(unsigned long)(obj->GetPtr() /* [ROWTABLE] */);' in out


def test_scalar_pointer_member_with_rowtable_comment_still_wraps():
    code = ('int v;\nchar *p;\nvoid f(){\n'
            '  v = this->m_ptr /* [ROWTABLE] */;\n'
            '}\n')
    out = _run(code, s._fix_c2440_scalar_from_ptr)
    assert 'v = (int)(unsigned long)(this->m_ptr /* [ROWTABLE] */);' in out


def test_true_pointer_arithmetic_forms_are_left_unwrapped_as_known_boundary():
    code = ('struct S { char *next; };\n'
            'int v;\n'
            'void f(S *p, char **pp){\n'
            '  v = p->next + 1;\n'
            '  v = (*pp) + 1;\n'
            '}\n')
    out = _run(code, s._fix_c2440_scalar_from_ptr)
    assert 'v = p->next + 1;' in out
    assert 'v = (*pp) + 1;' in out
    assert '(int)(unsigned long)' not in out


def test_scalar_from_pointer_member_arithmetic_unwrapped():
    code = ('double v1;\nfloat v5;\nvoid f(){\n'
            '  v1 = v5 + *(float *)&this->m_fRotationAccum;\n}\n')
    assert _run(code, s._fix_c2440_scalar_from_ptr) == code
    code2 = ('float v2;\nfloat fDelta;\nvoid f(){\n'
             '  v2 = fDelta - *(float *)&this->m_pEM;\n}\n')
    assert _run(code2, s._fix_c2440_scalar_from_ptr) == code2


def test_scalar_from_pointer_keeps_true_pointer_forms():
    code = ('int v;\nchar *p;\nvoid f(){\n'
            '  v = p;\n'
            '  v = &this->m_x;\n'
            '  v = this->m_ptr;\n'
            '  v = p - 4;\n'
            '  v = (unsigned long)p;\n'
            '  v = (int)&this->m_x;\n'
            '  v = (void (*)(int))p;\n}\n')
    out = _run(code, s._fix_c2440_scalar_from_ptr)
    assert 'v = (int)(unsigned long)(p);' in out
    assert 'v = (int)(unsigned long)(&this->m_x);' in out
    assert 'v = (int)(unsigned long)(this->m_ptr);' in out
    assert 'v = (int)(unsigned long)(p - 4);' in out
    assert 'v = (unsigned long)p;' in out
    assert 'v = (int)&this->m_x;' in out
    assert 'v = (int)(unsigned long)((void (*)(int))p);' in out


def test_scalar_from_pointer_env_switch():
    code = 'int v;\nchar *p;\nvoid f(){\n  v = p;\n}\n'
    os.environ['PAL3_DISABLE_441_BITCAST'] = '1'
    try:
        assert s._fix_c2440_scalar_from_ptr(code) == code
    finally:
        os.environ.pop('PAL3_DISABLE_441_BITCAST', None)
