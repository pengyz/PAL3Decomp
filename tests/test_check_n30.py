"""[#557] N30 计数行与默认开关。"""
import importlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_annotations as ca


def test_summary_counts():
    line = ca.n30_summary_line(['e1', 'e2'], ['（一侧无定义）：65 对，如 x', '（容器视图）：302 对，如 y'])
    assert line == 'N30: double-defined=2 / advisory=2 类,367 对'


def test_summary_zero():
    assert ca.n30_summary_line([], []) == 'N30: double-defined=0 / advisory=0 类,0 对'


def test_default_enabled(monkeypatch):
    monkeypatch.delenv('PAL3_CHECK_N30', raising=False)
    errs, warns = [], []
    ca._run_n30_global_overlap_gate(errs, warns)
    assert warns and warns[-1].startswith('N30: double-defined=0')


def test_disabled(monkeypatch):
    monkeypatch.setenv('PAL3_CHECK_N30', '0')
    errs, warns = [], []
    ca._run_n30_global_overlap_gate(errs, warns)
    assert errs == [] and warns == []
