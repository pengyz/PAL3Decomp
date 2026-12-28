#!/usr/bin/env python3
"""Stage5 const-global-fold restoration fixups (verified function table)."""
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

_spec = importlib.util.spec_from_file_location('stage5_const_fold_under_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)


def _ctx(cls_name, method_name, is_free=False):
    return SimpleNamespace(cls_name=cls_name, method_name=method_name,
                           is_free_function=is_free)


def test_all_table_functions_restore_runtime_loads():
    for key, pairs in s5._CONST_FOLDED_GLOBALS_BY_METHOD.items():
        code = ''.join(old + '\n' for old, _new in pairs)
        ctx = _ctx(key[0], key[1], is_free=key[0] == '')
        out = s5._fix_const_folded_globals(code, ctx)
        assert out != code, key
        for old, new in pairs:
            assert old not in out, (key, old)
            assert new in out, (key, new)


def test_init_cmd_table_return_uses_fourth_global():
    code = (
        '  dword_17A8EA4 = 545;\n'
        '  result = 545;\n'
        '  g_RoleSystemCombat.m_partyActor.m_fAnimDelta = 545;\n'
        '  g_RoleSystemCombat.m_partyActor.m_dwMatMsg[0] = 545;\n'
        '  dword_17A8EB0 = 545;\n'
    )
    out = s5._fix_const_folded_globals(code, _ctx('CCBSystem', 'InitCmdTable1'))
    assert 'dword_17A8EA4 = dword_56FBC8 + 0x36;' in out
    assert 'result = dword_56FBD4 + 0x36;' in out
    assert '*(int *)&g_RoleSystemCombat.m_partyActor.m_fAnimDelta = dword_56FBCC + 0x36;' in out
    assert 'm_dwMatMsg[0] = dword_56FBD0 + 0x36;' in out
    assert 'dword_17A8EB0 = dword_56FBD4 + 0x36;' in out


def test_destroy_value_automation_restores_globals_and_casts_short_field():
    # Known legacy: the bool return still emits 'mov al,1; ret' vs original
    # eax=0x207/ret; this test only locks the const-global restoration and the
    # int-lvalue cast for the signed-short m_nAnimFrame field.
    code = (
        '  g_RoleSystemCombat.m_partyActor.m_nAnimFrame = 519;\n'
        '  result = 7;\n'
        '  dword_17A8E88 = 519;\n'
        '  dword_17A8E8C = 519;\n'
        '  g_RoleSystemCombat.m_partyActor.m_pParticleData = ((void *)519);\n'
    )
    out = s5._fix_const_folded_globals(code, _ctx('CCBAI', 'DestroyValueAutomation'))
    assert '*(int *)&g_RoleSystemCombat.m_partyActor.m_nAnimFrame = dword_56FBC8 + 0x1C;' in out
    assert 'm_pParticleData = ((void *)(dword_56FBD4 + 0x1C));' in out
    assert '= 519;' not in out


def test_other_functions_and_none_ctx_untouched():
    code = '  dword_17A8EA4 = 545;\n'
    assert s5._fix_const_folded_globals(code, _ctx('CCBSystem', 'Other')) == code
    assert s5._fix_const_folded_globals(code, _ctx('OtherClass', 'InitCmdTable1')) == code
    assert s5._fix_const_folded_globals(code, _ctx('CCBAI', 'CCBAI')) == code
    assert s5._fix_const_folded_globals(code, None) == code


def test_second_pass_is_idempotent():
    old, _new = s5._CONST_FOLDED_GLOBALS_BY_METHOD[('CCBAI', 'Reset')][0]
    code = '  ' + old + '\n'
    once = s5._fix_const_folded_globals(code, _ctx('CCBAI', 'Reset'))
    assert s5._fix_const_folded_globals(once, _ctx('CCBAI', 'Reset')) == once


def test_globals_entries_are_non_const_for_restored_loads():
    import json
    g = json.load(open(REPO / 'data' / 'annotations' / 'globals.json'))
    for a in (0x56fb90, 0x56fb94, 0x56fb98, 0x56fb9c,
              0x56fba0, 0x56fba4, 0x56fba8, 0x56fbac,
              0x56fbb8, 0x56fbbc, 0x56fbc0, 0x56fbc4,
              0x56fbc8, 0x56fbcc, 0x56fbd0, 0x56fbd4,
              0x56ff98, 0x56ff9c, 0x56ffa0, 0x56ffa4):
        entry = g['0x%08x' % a]
        assert entry['type'] == 'int', hex(a)


def test_compiler_init_004db2c0_casts_float_field_to_int_lvalue():
    code = '  g_RoleSystemCombat.m_partyActor.m_fBlendWeight = 119;\n'
    out = s5._fix_const_folded_globals(
        code, _ctx('', 'compiler_init_004DB2C0', is_free=True))
    assert '*(int *)&g_RoleSystemCombat.m_partyActor.m_fBlendWeight = dword_56FBB8 + 0x77;' in out


def test_ccb_stage_proceed_load_linker_params():
    code = (
        '  g_StageRoleData.m_nLoadLinkerParams[0] = 519;\n'
        '  g_StageRoleData.m_nLoadLinkerParams[1] = 519;\n'
        '  g_StageRoleData.m_nLoadLinkerParams[2] = 519;\n'
        '  g_StageRoleData.m_nLoadLinkerParams[3] = 519;\n'
    )
    out = s5._fix_const_folded_globals(code, _ctx('CCBStage', 'Proceed'))
    for i, addr in enumerate(('98', '9C', 'A0', 'A4')):
        assert 'm_nLoadLinkerParams[%d] = dword_56FF%s + 0x1C;' % (i, addr) in out


def test_rand_lerp_f_uses_float_global():
    code = '  return (double)(rand() % 10000 + 1) * (fTo - fFrom) * 0.000099999997 + fFrom;\n'
    out = s5._fix_const_folded_globals(
        code, _ctx('', 'RandLerpF', is_free=True))
    assert '0.000099999997' not in out
    assert 'g_fRandLerpScale' in out


def test_fade_out_timer_reproduces_float_expression_types():
    code = (
        '  double v2; // st7\n'
        '  if ( v2 >= 5.0 )\n'
        '  fAlpha = 1.0f - (1.0f - cos(this->m_fElapsed * 0.2f * 3.1415927410125732f)) * 0.5f;\n'
    )
    out = s5._fix_const_folded_globals(
        code, _ctx('PalScriptFadeOutTimer', 'UpdateFadeOut'))
    assert 'float v2;' in out
    assert 'if ( v2 >= 5.0f )' in out
    assert 'g_fPi' in out
    assert '0.2f' in out
