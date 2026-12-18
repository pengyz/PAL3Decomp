"""#374 [Link] 五桶摘要 + 真缺口门禁的判定边界（纯函数）。"""
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_cli_link_gate", os.path.join(ROOT, "pipeline", "cli.py"))
_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cli)

sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import link_check as _link_check  # noqa: E402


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
    assert _link_check._should_fail(11, 10) is True


def test_gate_passes_on_equal_or_smaller():
    assert _link_check._should_fail(10, 10) is False
    assert _link_check._should_fail(9, 10) is False


def test_gate_passes_when_no_baseline():
    assert _link_check._should_fail(999, None) is False


def _mk_bucket_fixture(tmp_path, bucket_mtime, census_mtime):
    d = tmp_path / "data" / "status"
    d.mkdir(parents=True)
    (d / "link_unresolved_buckets.json").write_text(
        json.dumps({"buckets": {"declared_undefined": [{"symbol": "x"}],
                                "crt_boundary": []}}), encoding="utf-8")
    (d / "link_census.json").write_text("{}", encoding="utf-8")
    os.utime(d / "link_unresolved_buckets.json", (bucket_mtime, bucket_mtime))
    os.utime(d / "link_census.json", (census_mtime, census_mtime))
    (d / "link_buckets_baseline.json").write_text(
        json.dumps({"buckets": {"declared_undefined": [1], "crt_boundary": []}}),
        encoding="utf-8")


def test_evaluate_reuse_fresh_buckets_skips_classifier(tmp_path):
    # classifier 文件不存在：若走了 subprocess 会 classifier_exit 失败
    _mk_bucket_fixture(tmp_path, bucket_mtime=200, census_mtime=100)
    r = _link_check.evaluate(str(tmp_path), reuse_buckets=True)
    assert r["ok"] is True
    assert r["reason"] == ""
    assert r["counts"] == {"declared_undefined": 1, "crt_boundary": 0}
    assert r["baseline_written"] is True


def test_evaluate_reuse_stale_buckets_falls_back_fail_closed(tmp_path):
    _mk_bucket_fixture(tmp_path, bucket_mtime=100, census_mtime=200)
    r = _link_check.evaluate(str(tmp_path), reuse_buckets=True)
    assert r["ok"] is False
    assert r["reason"].startswith("classifier_")


def test_evaluate_reuse_equal_mtime_falls_back_fail_closed(tmp_path):
    # 时间粒度相同（等值）不算 fresh：回退重跑 classifier（此处缺失 ⇒ fail-closed）
    _mk_bucket_fixture(tmp_path, bucket_mtime=200, census_mtime=200)
    r = _link_check.evaluate(str(tmp_path), reuse_buckets=True)
    assert r["ok"] is False
    assert r["reason"].startswith("classifier_")


def test_evaluate_reuse_missing_buckets_falls_back_fail_closed(tmp_path):
    _mk_bucket_fixture(tmp_path, bucket_mtime=200, census_mtime=100)
    os.remove(tmp_path / "data" / "status" / "link_unresolved_buckets.json")
    r = _link_check.evaluate(str(tmp_path), reuse_buckets=True)
    assert r["ok"] is False
    assert r["reason"].startswith("classifier_")
