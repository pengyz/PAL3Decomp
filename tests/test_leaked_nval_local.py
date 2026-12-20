"""#528 retired: leaked nValN identifiers must not get synthesized declarations."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen' / 'stages'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline'))

from stage5_fixup import _declare_leaked_nval_locals  # noqa: E402


def test_leaked_local_is_not_synthesized():
    src = 'int CCBSystem::CheckBattleEnd(void)\n{\n  v = nVal3 + 1;\n}\n'
    out = _declare_leaked_nval_locals(src)
    assert out == src
    assert 'P-A5' not in out
    assert 'int nVal3;' not in out


def test_declared_and_parameter_cases_unchanged():
    for src in (
        'int F(int nVal1)\n{\n  return nVal1;\n}\n',
        'int F(void)\n{\n  void *nVal3;\n  return nVal3 != 0;\n}\n',
        'int F(void)\n{\n  return this->nVal3;\n}\n',
    ):
        assert _declare_leaked_nval_locals(src) == src
