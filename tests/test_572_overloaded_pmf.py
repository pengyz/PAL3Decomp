"""#572 已退役：无论 PAL3_ENABLE_572_PMF 如何设置，重载 PMF 名都不再改写。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages import stage5_fixup


def test_retired_with_env_enabled():
    os.environ['PAL3_ENABLE_572_PMF'] = '1'
    try:
        line = 'v = _PmfToInt(&CCBSystem::PassCmdToThread);'
        assert stage5_fixup._fix_572_overloaded_pmf(line, None) == line
    finally:
        os.environ.pop('PAL3_ENABLE_572_PMF', None)


def test_retired_with_env_disabled():
    os.environ.pop('PAL3_ENABLE_572_PMF', None)
    line = 'v = _PmfToInt(&CCBSystem::PassCmdToThread);'
    assert stage5_fixup._fix_572_overloaded_pmf(line, None) == line


def test_retired_non_overloaded_untouched():
    line = 'v = _PmfToInt(&CCBSystem::PassCmdToThread);'
    assert stage5_fixup._fix_572_overloaded_pmf(line, None) == line
