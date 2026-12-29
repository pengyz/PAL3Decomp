# -*- coding: utf-8 -*-
"""[PMF Stage A] 归属分类 fail-closed 与 PassCmd 逐站点 resolver 单测。"""
import os
import sys

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (os.path.join(_ROOT, 'pipeline', 'gen', 'stages'),
           os.path.join(_ROOT, 'pipeline', 'gen'),
           os.path.join(_ROOT, 'pipeline')):
    sys.path.insert(0, _p)
os.environ.setdefault('PROJECT_ROOT', _ROOT)

from stages import stage3_cleanup  # noqa: E402
from stages import stage5_fixup as S  # noqa: E402


class _Ctx:
    def __init__(self, cls, method):
        self.cls_name = cls
        self.method_name = method


def _line(line):
    return S._fix_line_pmf_int_cast(line, {}, None)


def _passcmd_2arg():
    return ('_PmfToInt((bool (__thiscall CCBSystem::*)(int, tagCmdData *))'
            '&CCBSystem::PassCmdToThread)')


def _passcmd_1arg():
    return ('_PmfToInt((bool (__thiscall CCBSystem::*)(int))'
            '&CCBSystem::PassCmdToThread)')


def test_stage3_preserves_non_hex_pmf_and_keeps_hex_legacy():
    line = 'x = (int)CCBStage::ProcUseRecoverItem;'
    assert stage3_cleanup._MFP_CAST_RE.sub(stage3_cleanup._fix_mfp_cast, line) == line
    assert '0 /* TODO' not in stage3_cleanup._MFP_CAST_RE.sub(
        stage3_cleanup._fix_mfp_cast, line)
    hexline = 'x = (int)CCBStage::Func_12345;'
    assert stage3_cleanup._MFP_CAST_RE.sub(stage3_cleanup._fix_mfp_cast, hexline) == \
        'x = 0x12345;'


def test_safe_unique_method_gets_helper():
    out = _line('x = (int)CCBStage::ProcUseRecoverItem;')
    assert out == 'x = _PmfToInt(&CCBStage::ProcUseRecoverItem);'


@pytest.mark.parametrize('target', [
    'CCBStage::ClearRoleState',
    'RenderTarget::Init',
    'exception::exception',
])
def test_misattributed_old_targets_fail_closed(target):
    line = 'x = (int)%s;' % target
    out = _line(line)
    assert '_PmfToInt' not in out
    assert out == 'x = (int)(%s);' % target


@pytest.mark.parametrize('target', [
    'CEffSParticle::Attach',
    'CEffShock::UpdateSegment',
    'CEffGrid::ProcCommonTask',
    'CEffQuad::ProcessDestroyPass',
    'CEffQuake::ProcCommonTask',
    'CEffgbParticle::ProcCommonTask',
])
def test_mi_low4_targets_use_pmf_to_int(target):
    line = 'x = (int)%s;' % target
    assert _line(line) == 'x = _PmfToInt(&%s);' % target


@pytest.mark.parametrize('target', [
    'CEffGrid::ProcCommonTask',
    'CEffQuad::ProcessDestroyPass',
    'CEffQuake::ProcCommonTask',
    'CEffgbParticle::ProcCommonTask',
])
def test_parenthesized_pmf_target_is_converted(target):
    line = 'y(v4, (unsigned int)(%s), 0, 0, 1.0, 2.0);' % target
    assert _line(line) == (
        'y(v4, _PmfToInt(&%s), 0, 0, 1.0, 2.0);' % target)


@pytest.mark.parametrize('target', [
    'Unknown::Method',
    'CCBStage::NoSuchMethod',
])
def test_unknown_targets_fail_closed(target):
    line = 'x = (int)%s;' % target
    out = _line(line)
    assert '_PmfToInt' not in out
    assert out == 'x = (int)(%s);' % target


def test_annotations_migrated_to_free_helpers():
    import json
    root = _ROOT
    with open(os.path.join(root, 'data', 'annotations', 'functions.json'),
              encoding='utf-8') as f:
        funcs = json.load(f)
    for addr, name in [
        ('0x005220e0', 'ZeroRecord48'),
        ('0x00408930', 'InitSentinelRecord12'),
        ('0x00486ce0', 'ClearThenInitSentinelRecord12'),
    ]:
        info = funcs[addr]
        assert info['name'] == name
        assert info['free_helper_confirmed'] is True
        assert info['sig_model']['return'] == 'void *'
        assert info['sig_model']['cc'] == 'thiscall'
    for rel, addr in [
        ('CCBStage.json', '0x005220e0'),
        ('RenderTarget.json', '0x00486ce0'),
        ('exception.json', '0x00408930'),
    ]:
        with open(os.path.join(root, 'data', 'annotations', 'structs', rel),
                  encoding='utf-8') as f:
            struct = json.load(f)
        assert addr not in struct.get('methods', {})


def test_comment_is_not_rewritten():
    line = 'x = (int)CCBStage::ProcUseRecoverItem; /* (int)CCBStage::ProcUseRecoverItem */'
    out = _line(line)
    assert 'x = _PmfToInt(&CCBStage::ProcUseRecoverItem);' in out
    assert '/* (int)CCBStage::ProcUseRecoverItem */' in out
    todo = '0 /* TODO: (int)CCBStage::ProcUseRecoverItem */'
    assert _line(todo) == todo


def test_line_cast_idempotent():
    line = 'x = _PmfToInt(&CCBStage::ProcUseRecoverItem);'
    assert _line(line) == line
    line2 = 'x = (int)(CCBStage::ClearRoleState);'
    assert _line(line2) == 'x = (int)(CCBStage::ClearRoleState);'
    assert _line('x = (int)(Unknown::Method);') == 'x = (int)(Unknown::Method);'
    assert _line('x = (int)&ZeroRecord48;') == 'x = (int)&ZeroRecord48;'
    assert _line('x = _PmfToInt(&CEffSParticle::Attach);') == \
        'x = _PmfToInt(&CEffSParticle::Attach);'


def test_passcmd_handle_player_normal_attack_two_sites():
    code = ('v = %s;\n' % _passcmd_2arg()) + ('v2 = %s;\n' % _passcmd_2arg())
    out = S._fix_581_overload_and_fnptr(
        code, _Ctx('CCBAI', 'HandlePlayerNormalAttack'))
    assert out.count(_passcmd_1arg()) == 1
    assert out.count(_passcmd_2arg()) == 1
    # 源码出现顺序：:1298 是 2 参，:1307 是 1 参
    assert out.index(_passcmd_2arg()) < out.index(_passcmd_1arg())


def test_passcmd_cast_recover_skill_gets_one_arg():
    code = 'v = _PmfToInt(&CCBSystem::PassCmdToThread);'
    out = S._fix_581_overload_and_fnptr(code, _Ctx('CCBAI', 'CastRecoverSkill'))
    assert out == 'v = %s;' % _passcmd_1arg()


def test_passcmd_check_battle_end_two_sites_order():
    code = ('v = _PmfToInt(&CCBSystem::PassCmdToThread);\n'
            'v2 = _PmfToInt(&CCBSystem::PassCmdToThread);')
    out = S._fix_581_overload_and_fnptr(code, _Ctx('CCBSystem', 'CheckBattleEnd'))
    assert out.index(_passcmd_1arg()) < out.index(_passcmd_2arg())


def test_passcmd_compare_site_keeps_two_arg():
    code = 'if ( fp != %s )' % _passcmd_2arg()
    out = S._fix_581_overload_and_fnptr(
        code, _Ctx('CCBSystem', 'CreateRoleStateObj'))
    assert out == code


def test_passcmd_comment_not_rewritten_and_code_is():
    comment = '0 /* TODO: %s */;' % _passcmd_2arg()
    code = comment + '\nv = _PmfToInt(&CCBSystem::PassCmdToThread);'
    out = S._fix_581_overload_and_fnptr(code, _Ctx('CCBAI', 'CastRecoverSkill'))
    assert comment in out
    assert 'v = %s;' % _passcmd_1arg() in out


def test_passcmd_count_mismatch_fails_closed():
    code = ('v = _PmfToInt(&CCBSystem::PassCmdToThread);\n'
            'v2 = _PmfToInt(&CCBSystem::PassCmdToThread);')
    with pytest.raises(ValueError):
        S._fix_581_overload_and_fnptr(code, _Ctx('CCBAI', 'CastRecoverSkill'))


def test_passcmd_unknown_site_and_missing_ctx_fail_closed():
    code = 'v = _PmfToInt(&CCBSystem::PassCmdToThread);'
    with pytest.raises(ValueError):
        S._fix_581_overload_and_fnptr(code, _Ctx('Foo', 'Bar'))
    with pytest.raises(ValueError):
        S._fix_581_overload_and_fnptr(code, None)


def test_614_pmf_does_not_touch_unsafe_or_unknown():
    unsafe = '(int (*)(CCBSystem *))a2 == CCBStage::ClearRoleState'
    out = S._fix_614_pmf(unsafe)
    assert '_PmfToInt' not in out
    out2 = S._fix_614_pmf('(int (*)(CCBSystem *))a2 == Unknown::Method')
    assert '_PmfToInt' not in out2


def test_pmf_target_safe_overload_requires_caller_site():
    ctx = _Ctx('CCBAI', 'HandlePlayerNormalAttack')
    assert S._pmf_target_safe('CCBSystem::PassCmdToThread', allow_overload=True, ctx=ctx)
    assert not S._pmf_target_safe('CCBSystem::PassCmdToThread', allow_overload=True, ctx=None)
    assert not S._pmf_target_safe('CCBSystem::PassCmdToThread', allow_overload=True,
                                  ctx=_Ctx('Unknown', 'Nope'))
    assert not S._pmf_target_safe('CCBSystem::PassCmdToThread', allow_overload=False, ctx=ctx)
    # Caller without pmf_call_sites (even a real class/method) must fail closed.
    assert not S._pmf_target_safe('CCBSystem::PassCmdToThread', allow_overload=True,
                                  ctx=_Ctx('PAL_GDB', 'GetItemID'))


def test_pmf_signature_fails_closed_on_incomplete_sig_model():
    base = {'return': 'bool', 'cc': 'thiscall',
            'params': [{'type': 'int'}], 'varargs': False}
    assert S._pmf_signature_from_entry('C', 'm', {'sig_model': base}) == \
        'bool (__thiscall C::*)(int)'
    for bad in (
        {'cc': 'thiscall', 'params': [], 'varargs': False},
        {'return': '', 'cc': 'thiscall', 'params': [], 'varargs': False},
        {'return': 'bool', 'cc': '', 'params': [], 'varargs': False},
        {'return': 'bool', 'cc': 'thiscall', 'params': [{}], 'varargs': False},
        {'return': 'bool', 'cc': 'thiscall', 'params': [{'type': ''}], 'varargs': False},
        {'return': 'bool', 'cc': 'thiscall', 'params': None, 'varargs': False},
        {'return': 'bool', 'cc': 'thiscall', 'params': [], 'varargs': True},
        {'return': 'bool', 'cc': 'thiscall', 'params': [], 'varargs': False, 'pending': True},
        # required keys absent: must fail closed
        {'return': 'bool', 'cc': 'thiscall', 'params': []},
        {'return': 'bool', 'params': [], 'varargs': False},
        {'return': 'bool', 'cc': 'thiscall', 'varargs': False},
    ):
        assert S._pmf_signature_from_entry('C', 'm', {'sig_model': bad}) is None
