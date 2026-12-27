"""pipeline/preflight.py 的基线口径与恒红门禁单测（2026-12-15）。

背景（实测）：`data/status/baselines/latest.json` 同时含两类键——
`s1:` 前缀（S1 头单元）与无前缀（S2 cpp 单元）。原 `_s2_of_latest`
统计**全部**键，导致它与 compile_baseline 的 `s2.ok/total` 不是同一总体，
「两份 S2 基线一致性」检查成了类别错误（766+229=995 vs 229）。

另一个实测假红：`live_l1 is None`（尚无 match 读数）被报成「已知恒红门禁」，
使 `status --strict` 在只跑过 codegen/probe 的树上恒 exit 1。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline'))

import preflight  # noqa: E402


def _latest_sample():
    """2 个 s1: 头单元（1 ok）+ 3 个裸 s2 单元（2 ok）→ S2 应为 2/3。"""
    return {
        'results': {
            's1:a.h': {'status': 'ok'},
            's1:b.h': {'status': 'fail'},
            'a.cpp': {'status': 'ok'},
            'b.cpp': {'status': 'ok'},
            'c.cpp': {'status': 'fail'},
        }
    }


def test_s2_of_latest_counts_only_bare_keys():
    assert preflight._s2_of_latest(_latest_sample()) == (2, 3)


def test_s2_of_latest_all_prefix_returns_zero_s2():
    d = {'results': {'s1:a.h': {'status': 'ok'}, 's1:b.h': {'status': 'fail'}}}
    assert preflight._s2_of_latest(d) == (0, 0)


def test_s2_of_latest_handles_missing_shape():
    assert preflight._s2_of_latest(None) == (None, None)
    assert preflight._s2_of_latest({}) == (None, None)
    assert preflight._s2_of_latest({'results': []}) == (None, None)


def _state(cok, ctot, lok, ltot, live_l1=None, ratchet=554):
    return {
        'compile_baseline': {'s2': {'ok': cok, 'total': ctot}},
        'latest_baseline': _latest_sample() if lok is None else {
            'results': {('u%d.cpp' % i): {'status': 'ok'} for i in range(ltot)}
        },
        's4_baseline': {'stats': {'match_L1': ratchet}},
        'loop_last': {'stages': ({'match': {'L1': live_l1}} if live_l1 is not None else {})},
    }


def test_known_red_gates_no_red_when_baselines_consistent():
    st = _state(3, 3, 3, 3)
    assert preflight.known_red_gates(st) == []


def test_known_red_gates_reports_stale_compile_baseline():
    st = _state(160, 229, 3, 3)
    red = preflight.known_red_gates(st)
    assert len(red) == 1
    assert red[0]['gate'] == 'codegen-post → compile_regression'
    assert red[0]['recorded'] == '160/229'


def test_known_red_gates_reports_l1_ratchet_regression():
    st = _state(3, 3, 3, 3, live_l1=550, ratchet=554)
    red = preflight.known_red_gates(st)
    assert [r['gate'] for r in red] == ['match → L1 棘轮']


def test_known_red_gates_does_not_report_missing_l1_reading():
    """尚无 match 读数 ≠ 已知恒红（原「待测」分支制造假红）。"""
    st = _state(3, 3, 3, 3, live_l1=None, ratchet=554)
    assert preflight.known_red_gates(st) == []


def test_baseline_rows_uses_s2_population_only():
    rows = preflight.baseline_rows({'latest_baseline': _latest_sample()})
    assert rows[1]['ok'] == 2 and rows[1]['total'] == 3


def test_known_red_compile_gate_targets_codegen_post_stage():
    st = _state(160, 229, 3, 3)
    red = preflight.known_red_gates(st)
    stage = red[0]['gate'].split(' → ')[0].replace(' all', '')
    assert stage == 'codegen-post'
