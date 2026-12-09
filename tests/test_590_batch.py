import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_590_batch


def test_ftol_zero_arg():
    assert '_ftol(0.0)' in _fix_590_batch('x = (unsigned long)(_ftol());')


def test_operator_minus_split():
    assert 'gbVec3D::operator-=' in _fix_590_batch('gbVec3D::operator)-=')


def test_reg_deref_offset():
    assert '*((_DWORD *)reg_EDI - 2)' in _fix_590_batch('x = *(reg_EDI - 2);')


def test_charptr_double_add():
    out = _fix_590_batch('p = (char *)a + (char *)(b);')
    assert '+ (b)' in out and '(char *)(b)' not in out
