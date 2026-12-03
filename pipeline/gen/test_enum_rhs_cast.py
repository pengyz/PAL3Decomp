"""#370：枚举成员的非常量 RHS 归一测试（规则级，不含具体类名）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import stages.stage5_fixup as s5


def _setup(monkeypatch):
    monkeypatch.setattr(s5, '_enum_member_types', lambda: {'eStats': 'ECBStageTaskState'})


def test_enum_member_rhs_var(monkeypatch):
    _setup(monkeypatch)
    assert s5._fix_line_enum_rhs_cast('  x.eStats = nVal5;', {'nVal5': {'kind': 'int'}}) == '  x.eStats = (ECBStageTaskState)(nVal5);'


def test_enum_member_rhs_call_untouched(monkeypatch):
    _setup(monkeypatch)
    line = '  x.eStats = gbCrc32Compute(aFlyup);'
    assert s5._fix_line_enum_rhs_cast(line, {}) == line


def test_lodword_and_dword_forms(monkeypatch):
    _setup(monkeypatch)
    assert s5._fix_line_enum_rhs_cast('  x.eStats = LODWORD(f);', {}) == '  x.eStats = (ECBStageTaskState)(LODWORD(f));'
    out = s5._fix_line_enum_rhs_cast('  x.eStats = *(_DWORD *)&y;', {})
    assert out == '  x.eStats = (ECBStageTaskState)(*(_DWORD *)&y);'


def test_already_cast_untouched(monkeypatch):
    _setup(monkeypatch)
    line = '  x.eStats = (ECBStageTaskState)(nVal5);'
    assert s5._fix_line_enum_rhs_cast(line, {'nVal5': {'kind': 'int'}}) == line


def test_non_enum_member_untouched(monkeypatch):
    _setup(monkeypatch)
    line = '  x.nCount = nVal5;'
    assert s5._fix_line_enum_rhs_cast(line, {'nVal5': {'kind': 'int'}}) == line
