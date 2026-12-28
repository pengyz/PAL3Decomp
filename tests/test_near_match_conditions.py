#!/usr/bin/env python3
"""Stage5 near-match comparison fixes (signed comparisons / NaN bit pattern)."""
import importlib.util
import os
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location('stage5_near_match_under_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)


def _ctx(cls_name, method_name):
    return SimpleNamespace(cls_name=cls_name, method_name=method_name,
                           is_free_function=False)


def test_palscript_seta_replacement():
    src = '  *((_BYTE *)&g_gamefrm.g_pSceneTransitionEnd + v4) = v3 != 0;\n'
    out = s5._fix_near_match_conditions(src, _ctx('PalScript', 'Op_GetHS_Period_type'))
    assert out == '  *((_BYTE *)&g_gamefrm.g_pSceneTransitionEnd + v4) = (unsigned int)v3 > 0;\n'
    assert s5._fix_near_match_conditions(src, _ctx('PalScript', 'Op_Other')) == src


def test_uiparticle_signed_loop_replacement():
    src = '    while ( v2 < *(_DWORD *)&this[3]._texName[68] );\n'
    out = s5._fix_near_match_conditions(src, _ctx('UIParticle', 'CountActiveParticles'))
    assert out == '    while ( v2 < *(int *)&this[3]._texName[68] );\n'
    assert s5._fix_near_match_conditions(src, _ctx('Other', 'CountActiveParticles')) == src
    assert s5._fix_near_match_conditions(src, _ctx('UIParticle', 'Other')) == src


def test_role_alias_conditions_are_not_rewritten():
    src = '  if ( String && result )\n'
    for method in ('Op_RoleScript', 'Op_RoleCtrl', 'Op_RoleOverlap',
                   'Op_RoleScaleEx', 'Op_RoleSetLayerByObj'):
        assert s5._fix_near_match_conditions(src, _ctx('PalScript', method)) == src


def test_palscript_role_pathout_signed_compare():
    old = ('          else if ( SceneObject->m_partyActor.m_nState >= '
           '*(_DWORD *)UISceneUpdate()->m_aSceneRuntimeState )\n')
    new = ('          else if ( SceneObject->m_partyActor.m_nState >= '
           '(int)*(_DWORD *)UISceneUpdate()->m_aSceneRuntimeState )\n')
    assert s5._fix_near_match_conditions(old, _ctx('PalScript', 'Op_RolePathOut')) == new
    assert s5._fix_near_match_conditions(old, _ctx('PalScript', 'Op_Other')) == old
    assert s5._fix_near_match_conditions(old, _ctx('Other', 'Op_RolePathOut')) == old
    # The String+4 unsigned comparison must remain untouched.
    five = '          if ( *((_DWORD *)String + 1) < 5u && x )\n'
    assert s5._fix_near_match_conditions(five, _ctx('PalScript', 'Op_RolePathOut')) == five


def test_pal3_invalidate_snaph_bit_pattern():
    src = '  this->m_snaph = NAN;\n'
    expected = '  *(unsigned int *)&this->m_snaph = 0xffffffffu;\n'
    assert s5._fix_near_match_conditions(src, _ctx('PAL3', 'InvalidateSnapH')) == expected
    assert s5._fix_near_match_conditions(src, _ctx('PAL3', 'Other')) == src


def test_ceffect_init_indexed_loop():
    old = 'for ( i = 0; i < 2048; ++i )\n    *m_nQ2PIndex++ = i;'
    new = 'for ( i = 0; i < 2048; ++i )\n    m_nQ2PIndex[i] = i;'
    assert s5._fix_near_match_conditions(old, _ctx('CEffect', 'Init')) == new
    assert s5._fix_near_match_conditions(old, _ctx('CEffect', 'Other')) == old
    assert s5._fix_near_match_conditions(old, _ctx('Other', 'Init')) == old


def test_ccbuictrl_show_effect_store_order():
    old = '  a2[1] = nY;\n  a2[2] = nHeight;\n  a2[0] = nWidth;'
    new = '  a2[1] = nY;\n  a2[0] = nWidth;\n  a2[2] = nHeight;'
    assert s5._fix_near_match_conditions(old, _ctx('CCBUICtrl', 'ShowEffect')) == new
    assert s5._fix_near_match_conditions(old, _ctx('CCBUICtrl', 'Other')) == old
    assert s5._fix_near_match_conditions(old, _ctx('Other', 'ShowEffect')) == old


def test_none_and_free_untouched():
    src = '  if ( String && result )\n  x = v3 != 0;\n'
    assert s5._fix_near_match_conditions(src, None) == src
    assert s5._fix_near_match_conditions(
        src, SimpleNamespace(cls_name='', method_name='x', is_free_function=True)) == src
