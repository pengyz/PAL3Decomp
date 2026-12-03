"""#374 [Link] 五桶摘要 + 真缺口门禁的判定边界（纯函数）。"""
import importlib.util
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_cli_link_gate", os.path.join(ROOT, "pipeline", "cli.py"))
_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cli)


def test_delta_with_prev():
    cur = {"declared_undefined": 12, "crt_boundary": 3}
    prev = {"declared_undefined": 10, "crt_boundary": 3}
    rows = dict((k, (n, d)) for k, n, d in _cli._link_delta(cur, prev))
    assert rows["declared_undefined"] == (12, 2)
    assert rows["crt_boundary"] == (3, 0)


def test_delta_without_prev_is_none():
    rows = _cli._link_delta({"x": 1}, None)
    assert rows == [("x", 1, None)]


def test_gate_fails_on_gap_growth():
    assert _cli._link_gate_should_fail(11, 10) is True


def test_gate_passes_on_equal_or_smaller():
    assert _cli._link_gate_should_fail(10, 10) is False
    assert _cli._link_gate_should_fail(9, 10) is False


def test_gate_passes_when_no_baseline():
    assert _cli._link_gate_should_fail(999, None) is False
