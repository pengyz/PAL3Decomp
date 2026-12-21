"""#641 三单元收尾：Hex-Rays 未定型产物文本修的回归测试。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))

import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    'gen.stages.stage5_fixup', str(ROOT / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
_s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_s5)


def test_pmf_int_transit_copied_as_bits():
    src = ('void f()\n{\n'
           '  unsigned int (C::*v30)(C *, int);\n'
           '  unsigned long v21;\n'
           '  v30 = v21;\n'
           '  g((int)v30);\n'
           '}\n')
    out = _s5._fix_641_cleanup(src)
    assert '*(void **)&v30 = *(void **)&v21;' in out
    assert 'g(*(int *)&v30);' in out


def test_pmf_address_cast_to_bits():
    src = ('void f()\n{\n'
           '  int (C::*fp)(int);\n'
           '  fp = (int (*)(char *, int))(unsigned long)&(this->m_x);\n'
           '}\n')
    out = _s5._fix_641_cleanup(src)
    assert '*(void **)&fp = (void *)(unsigned long)(*(unsigned long *)&(this->m_x));' in out


def test_int_this_thunk_call_becomes_fnptr():
    src = '        (((int)this))->ProcessKeyboard(v6, v7, v8, v9, v10, v11);\n'
    out = _s5._fix_641_cleanup(src)
    assert '((void (__cdecl *)(int, int, int, int, int, int, int))ProcessKeyboard)' in out
    assert '->ProcessKeyboard' not in out


def test_triple_indirect_call_arg():
    src = '    return (**v44)((v44)(v44), (0)(0));\n'
    out = _s5._fix_641_cleanup(src)
    assert 'return (**v44)((_DWORD)(v44), 0);' in out


def test_pmf_call_ref_arg_deref_stripped():
    src = ('v46 = ((gbVec3D *(*)(gbVec3D *, gbVec3D *))_PmfToInt(&gbVec3D::operator-))(\n'
           '  (gbVec3D *)&this->m_pfather,\n'
           '  *((gbVec3D *)&nVal));\n')
    out = _s5._fix_641_cleanup(src)
    assert '*((gbVec3D *)&nVal)' not in out
    assert '((gbVec3D *)&nVal)' in out


def test_triple_fnptr_type_mismatch_cast():
    src = ('void f()\n{\n'
           '  void (__cdecl ***v6)(int, int);\n'
           '  void (__thiscall ***v7)(_DWORD, int);\n'
           '  v7 = v6 + 39808;\n'
           '}\n')
    out = _s5._fix_641_cleanup(src)
    assert 'v7 = (void(__thiscall ***)(_DWORD, int))(v6 + 39808);' in out


def test_env_off_keeps_original():
    src = '        (((int)this))->ProcessKeyboard(a, b, c, d, e, f);\n'
    os.environ['PAL3_DISABLE_641_ART'] = '1'
    try:
        out = _s5._fix_641_cleanup(src)
    finally:
        os.environ.pop('PAL3_DISABLE_641_ART', None)
    assert out == src
