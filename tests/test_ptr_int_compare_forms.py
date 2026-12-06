import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from pipeline.gen.stages.stage5_fixup import fix_bool_eq_ptr_cast as f


def test_bool_eq_ptr_cast_fixed():
    src = 'v45 = (bool)nVal2c == (ScriptSystem *)g_nActiveRoleIndex;'
    assert f(src) == 'v45 = (bool)nVal2c == g_nActiveRoleIndex;'


def test_bool_eq_ptr_cast_no_touch_real_pointer():
    src = 'ok = (bool)flag == (Obj *)pReal;'
    assert f(src) == src


def test_ptr_global_untouched():
    src = 'ok = (bool)flag == (Obj *)g_pObject;'
    assert f(src) == src


def test_no_bool_untouched():
    src = 'v45 = nVal2c == (ScriptSystem *)g_nActiveRoleIndex;'
    assert f(src) == src


def test_ptr_eq_ptr_untouched():
    src = 'v45 = (bool)p == (Obj *)q;'
    assert f(src) == src
