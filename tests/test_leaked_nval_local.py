"""#528: Hex-Rays 泄漏未声明合成局部 nValN 的补声明规则（stage5 P-A5）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen' / 'stages'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline'))

from stage5_fixup import _declare_leaked_nval_locals  # noqa: E402


def test_leaked_local_gets_int_declaration():
    src = 'int CCBSystem::CheckBattleEnd(void)\n{\n  v = nVal3 + 1;\n}\n'
    out = _declare_leaked_nval_locals(src)
    assert 'int nVal3;' in out
    assert 'P-A5' in out


def test_parameter_name_is_not_declared():
    src = 'int F(int nVal1)\n{\n  return nVal1;\n}\n'
    out = _declare_leaked_nval_locals(src)
    assert 'int nVal1;' not in out


def test_already_declared_voidp_is_not_touched():
    src = 'int F(void)\n{\n  int v;\n  v = (int)nVal3;\n}\n'
    out = _declare_leaked_nval_locals(src)
    assert 'int nVal3;' in out  # 本函数内无声明 → 仍补（globals 的声明不算本函数）
    src2 = 'int F(void)\n{\n  void *nVal3;\n  return nVal3 != 0;\n}\n'
    assert 'int nVal3;' not in _declare_leaked_nval_locals(src2)


def test_member_access_is_not_declared():
    src = 'int F(void)\n{\n  return this->nVal3;\n}\n'
    out = _declare_leaked_nval_locals(src)
    assert 'int nVal3;' not in out


def test_env_switch_disables(monkeypatch):
    monkeypatch.setenv('PAL3_DISABLE_528_NVAL_LOCAL', '1')
    src = 'int F(void)\n{\n  return nVal3;\n}\n'
    assert _declare_leaked_nval_locals(src) == src


def test_str_typedef_local_declaration_is_detected():
    src = ('int F(void)\n{\n  gbVec3D nVal1; // BYREF\n'
           '  nVal1.x = 1.0;\n  return 0;\n}\n')
    out = _declare_leaked_nval_locals(src)
    assert 'int nVal1;' not in out


def test_assignment_only_is_not_declaration():
    src = 'int F(void)\n{\n  nVal1 = 1;\n  return 0;\n}\n'
    out = _declare_leaked_nval_locals(src)
    assert 'int nVal1;' in out
