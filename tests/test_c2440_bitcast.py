import os, sys
sys.path.insert(0, 'pipeline/gen/stages')
sys.path.insert(0, 'pipeline/gen')
import stage5_fixup as s


def _run(code, fn):
    os.environ.pop('PAL3_DISABLE_441_BITCAST', None)
    return fn(code)


def test_fnptr_member_wraps_address():
    code = '  ((void (*)(GRPinput *, int))this->m_lpDI[24])(this, 1);\n'
    out = _run(code, s._fix_c2440_fnptr_member)
    assert '(unsigned long)&(this->m_lpDI[24])' in out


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
