import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline/gen'))
from stages.stage5_fixup import _fix_614_nval_ptr, _fix_614_pmf


def test_nval_ptr_decl_and_assign():
    s = ('    int nVal3; /* P-A5: Hex-Rays leaked synthetic local */\n'
         '    nVal3 = (unsigned long)((void *)-1);\n'
         '    if ( (void *)p != nVal3 )\n')
    out = _fix_614_nval_ptr(s)
    assert 'void * nVal3;' in out
    assert 'nVal3 = (void *)-1;' in out
    assert '(unsigned long)((void *)' not in out


def test_pmf_compare_uses_bitcast_and_typed_pmf():
    s = ('|| (bool (*)(CCBSystem *, int, tagCmdData *))i->fp[0] != CCBSystem::PassCmdToThread\n'
         'if ( (int (*)(CCBSystem *))a2 == CCBSystem::CheckBattleEnd\n'
         '  && (!CCBSystem::CheckBattleEnd || !nVal) )\n')
    out = _fix_614_pmf(s)
    assert '_PmfToInt((bool (__thiscall CCBSystem::*)(int, tagCmdData *))&CCBSystem::PassCmdToThread)' in out
    assert '((unsigned long)(int (*)(CCBSystem *))a2' in out
    assert '!_PmfToInt((' in out and '&CCBSystem::CheckBattleEnd)' in out


def test_env_switch(monkeypatch):
    monkeypatch.setenv('PAL3_DISABLE_614_PMF', '1')
    s = '(int (*)(CCBSystem *))a2 == CCBSystem::CheckBattleEnd'
    assert _fix_614_pmf(s) == s
