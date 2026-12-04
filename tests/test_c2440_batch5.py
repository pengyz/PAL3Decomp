import os,sys
sys.path[:0]=['pipeline','pipeline/gen']
os.environ.pop('PAL3_DISABLE_435_ULONGSLOT',None)
from stages.stage5_fixup import _fix_c2440_ulong_slots as f

def test_lodword_pointer_rhs():
    out=f('void f(){\n  gbVec3D v;\n  m_p = this;\n  LODWORD(v.x) = this->m_p;\n}')
    assert 'LODWORD(v.x) = (unsigned long)(this->m_p);' in out

def test_dword_deref_call_rhs():
    out=f('void f(){\n  void *p;\n  *((_DWORD *)_this + 2) = Make("a");\n}')
    assert '*((_DWORD *)_this + 2) = (unsigned long)(Make("a"));' in out

def test_dword_array_ptr_rhs():
    out=f('void f(){\n  _DWORD *v23;\n  char *psz;\n  v23[0] = psz;\n}')
    assert 'v23[0] = (unsigned long)(psz);' in out

def test_non_ptr_rhs_untouched():
    out=f('void f(){\n  _DWORD *v23;\n  v23[0] = 3;\n}')
    assert 'v23[0] = 3;' in out
