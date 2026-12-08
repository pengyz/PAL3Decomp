"""#572: 重载成员函数名进 _PmfToInt 先显式 cast，避免 C2914；非重载不动。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
import types
from stages import stage5_fixup

class _AV(types.SimpleNamespace):
    pass


def _ctx(structs):
    import annotation_view as av
    orig = av.iter_structs
    av.iter_structs = lambda d=None, s=None: [(None, x) for x in structs]
    return av, orig


def test_overloaded_gets_cast():
    os.environ['PAL3_ENABLE_572_PMF'] = '1'
    av, orig = _ctx([{'class': 'CCBSystem', 'methods': {'1': {'name': 'PassCmdToThread'}, '2': {'name': 'PassCmdToThread'}}}])
    try:
        out = stage5_fixup._fix_572_overloaded_pmf('v = _PmfToInt(&CCBSystem::PassCmdToThread);', None)
    finally:
        av.iter_structs = orig
        os.environ.pop('PAL3_ENABLE_572_PMF', None)
    assert out == 'v = _PmfToInt((void (__thiscall *)(void *))&CCBSystem::PassCmdToThread);'


def test_non_overloaded_untouched():
    av, orig = _ctx([{'class': 'CCBSystem', 'methods': {'1': {'name': 'PassCmdToThread'}}}])
    try:
        line = 'v = _PmfToInt(&CCBSystem::PassCmdToThread);'
        assert stage5_fixup._fix_572_overloaded_pmf(line, None) == line
    finally:
        av.iter_structs = orig


def test_env_disable():
    os.environ['PAL3_DISABLE_572_PMF'] = '1'
    try:
        line = 'v = _PmfToInt(&CCBSystem::PassCmdToThread);'
        assert stage5_fixup._fix_572_overloaded_pmf(line, None) == line
    finally:
        os.environ.pop('PAL3_DISABLE_572_PMF', None)
