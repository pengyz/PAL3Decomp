import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline/gen'))
from stages.stage5_fixup import _fix_614_pmf


class _Ctx:
    cls_name = 'CCBSystem'
    method_name = 'CreateRoleStateObj'


def test_pmf_compare_uses_bitcast_and_typed_pmf():
    s = ('|| (bool (*)(CCBSystem *, int, tagCmdData *))i->fp[0] != CCBSystem::PassCmdToThread\n'
         'if ( (int (*)(CCBSystem *))a2 == CCBSystem::CheckBattleEnd\n'
         '  && (!CCBSystem::CheckBattleEnd || !nVal) )\n')
    out = _fix_614_pmf(s, _Ctx())
    assert '_PmfToInt((bool (__thiscall CCBSystem::*)(int, tagCmdData *))&CCBSystem::PassCmdToThread)' in out
    assert '((unsigned long)(int (*)(CCBSystem *))a2' in out
    assert '!_PmfToInt((' in out and '&CCBSystem::CheckBattleEnd)' in out


def test_env_switch(monkeypatch):
    monkeypatch.setenv('PAL3_DISABLE_614_PMF', '1')
    s = '(int (*)(CCBSystem *))a2 == CCBSystem::CheckBattleEnd'
    assert _fix_614_pmf(s) == s
