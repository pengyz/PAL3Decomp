#!/usr/bin/env python3
"""Stage5 near-match comparison fixes (PalScript seta / UIParticle signed loop)."""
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


def test_none_and_free_untouched():
    src = '  if ( String && result )\n  x = v3 != 0;\n'
    assert s5._fix_near_match_conditions(src, None) == src
    assert s5._fix_near_match_conditions(
        src, SimpleNamespace(cls_name='', method_name='x', is_free_function=True)) == src
