import os, sys
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_590_batch

ROOT = Path(__file__).resolve().parent.parent


def test_ftol_zero_arg_keeps_st0_abi():
    out = _fix_590_batch('x = (unsigned long)(_ftol());')
    assert '_ftol()' in out
    assert '_ftol(0.0)' not in out


def test_ftol_declaration_matches_zero_arg_cdecl_abi():
    header = (ROOT / 'include' / 'pal3' / 'ida_defs.h').read_text(encoding='utf-8')
    assert 'extern "C" long __cdecl _ftol(void);' in header
    assert 'extern "C" long __cdecl _ftol(double);' not in header


def test_operator_minus_split():
    assert 'gbVec3D::operator-=' in _fix_590_batch('gbVec3D::operator)-=')


def test_reg_deref_offset():
    assert '*((_DWORD *)reg_EDI - 2)' in _fix_590_batch('x = *(reg_EDI - 2);')


def test_charptr_double_add():
    out = _fix_590_batch('p = (char *)a + (char *)(b);')
    assert '+ (b)' in out and '(char *)(b)' not in out
