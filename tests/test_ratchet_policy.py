"""L1 ratchet policy tests (spec §3.3 PR2).

The fixture shape/numbers mirror the current baseline
``data/status/s4_baseline.json`` plus ``data/status/s4_diff_detail.json``
reading at 2026-12-19: ``match_L1=609``, ``match_L1_semantic=30``,
``matched=3656``, ``symbols=4168``, ``carrier.paired=173``.  The policy takes
pure data (no IDB, no file I/O); the table locks the old ``cli.py`` semantics.
"""

import copy
import json

import pytest

from pipeline import ratchet
import pipeline.compare_pal3 as compare_pal3


_BASE = {
    'stats': {
        'match_L1': 609,
        'match_L1_semantic': 30,
        'matched': 3656,
        'symbols': 4168,
        'partial': 2802,
        'carrier': {
            'expected': 204,
            'paired': 173,
            'unpaired': 31,
        },
    },
    'l1_identity': [
        ['AStarPathFinder::FindInClosed(int)', 4199728, 34],
        ['AStarPathFinder::AStarPathFinder(void)', 4198400, 39],
    ],
}


def _doc(*, carrier_paired=None, **stats_updates):
    """Build a baseline-shaped document from the current fixture."""
    doc = copy.deepcopy(_BASE)
    stats = doc['stats']
    stats.update(stats_updates)
    if carrier_paired is not None:
        stats['carrier']['paired'] = carrier_paired
    return doc


# Table-driven policy cases: accept / L1 regression / semantic exemption /
# pairing-infra alignment / population-change blocks C1a / rebaseline.
_CASES = [
    pytest.param(
        _doc(), _doc(match_L1=610), {},
        {
            'action': ratchet.ACTION_ACCEPT,
            'exit_code': 0,
            'write_baseline': False,
            'restore_pair': False,
            'population_changed': False,
            'pairing_infra_blocked_by_population': False,
            'semantic_exempted': False,
        },
        id='accept_l1_up',
    ),
    pytest.param(
        _doc(), _doc(match_L1=608), {},
        {
            'action': ratchet.ACTION_REGRESSION,
            'exit_code': 1,
            'write_baseline': False,
            'restore_pair': True,
            'population_changed': False,
            'pairing_infra_blocked_by_population': False,
            'semantic_exempted': False,
        },
        id='l1_regression',
    ),
    pytest.param(
        _doc(), _doc(match_L1=600, match_L1_semantic=39), {},
        {
            'action': ratchet.ACTION_SEMANTIC_EXEMPT,
            'exit_code': 0,
            'write_baseline': False,
            'restore_pair': False,
            'population_changed': False,
            'pairing_infra_blocked_by_population': False,
            'semantic_exempted': True,
        },
        id='semantic_exemption',
    ),
    pytest.param(
        _doc(),
        _doc(match_L1=608, carrier_paired=172),
        {'at': '2026-12-19T00:00:00'},
        {
            'action': ratchet.ACTION_ALIGN_PAIRING_INFRA,
            'exit_code': 0,
            'write_baseline': True,
            'restore_pair': False,
            'population_changed': False,
            'pairing_infra_blocked_by_population': False,
            'semantic_exempted': False,
        },
        id='pairing_infra_aligned',
    ),
    pytest.param(
        _doc(),
        _doc(match_L1=608, matched=3655, symbols=4167, carrier_paired=172),
        {},
        {
            'action': ratchet.ACTION_REGRESSION,
            'exit_code': 1,
            'write_baseline': False,
            'restore_pair': True,
            'population_changed': True,
            'pairing_infra_blocked_by_population': True,
            'semantic_exempted': False,
        },
        id='population_change_blocks_alignment',
    ),
    pytest.param(
        _doc(), _doc(match_L1=609, symbols=4167, matched=3655), {},
        {
            'action': ratchet.ACTION_ACCEPT,
            'exit_code': 0,
            'write_baseline': False,
            'restore_pair': False,
            'population_changed': True,
            'pairing_infra_blocked_by_population': False,
            'semantic_exempted': False,
        },
        id='population_change_warns_but_accepts',
    ),
    pytest.param(
        _doc(),
        _doc(match_L1=600, matched=3600, symbols=4100, carrier_paired=160),
        {'rebase_reason': 'test explicit rebaseline', 'at': '2026-12-19T00:00:00'},
        {
            'action': ratchet.ACTION_REBASELINE,
            'exit_code': 0,
            'write_baseline': True,
            'restore_pair': False,
            'population_changed': True,
            'pairing_infra_blocked_by_population': False,
            'semantic_exempted': False,
        },
        id='explicit_rebaseline',
    ),
]


@pytest.mark.parametrize('prev,cur,policy,expected', _CASES)
def test_ratchet_policy_table(prev, cur, policy, expected):
    decision = ratchet.decide(prev, cur, policy=policy)
    for field in ('action', 'exit_code', 'write_baseline', 'restore_pair',
                  'population_changed',
                  'pairing_infra_blocked_by_population',
                  'semantic_exempted'):
        assert decision[field] == expected[field], field
    assert decision['accepted'] == (expected['action'] != ratchet.ACTION_REGRESSION)


def test_pairing_infra_record_matches_legacy_shape():
    decision = ratchet.decide(
        _doc(), _doc(match_L1=608, carrier_paired=172),
        policy={'at': '2026-12-19T00:00:00'})
    record = decision['rebaseline_record']
    assert record['category'] == 'pairing-infra'
    assert record['prev_match_L1'] == 609
    assert record['cur_match_L1'] == 608
    assert record['prev_population'] == {'matched': 3656, 'symbols': 4168}
    assert record['cur_population'] == {'matched': 3656, 'symbols': 4168}
    assert record['prev_carrier_paired'] == 173
    assert record['cur_carrier_paired'] == 172
    assert record['at'] == '2026-12-19T00:00:00'
    assert 'coverage' in record['reason'] and '配对' in record['reason']


def test_explicit_rebaseline_record_matches_legacy_shape():
    decision = ratchet.decide(
        _doc(),
        _doc(match_L1=600, matched=3600, symbols=4100, carrier_paired=160),
        policy={'rebase_reason': 'refreshed', 'at': '2026-12-19T01:02:03'})
    record = decision['rebaseline_record']
    assert record == {
        'reason': 'refreshed',
        'at': '2026-12-19T01:02:03',
        'prev_match_L1': 609,
        'cur_match_L1': 600,
        'prev_population': {'matched': 3656, 'symbols': 4168},
        'cur_population': {'matched': 3600, 'symbols': 4100},
    }


def test_identity_diff_names_lost_and_gain():
    prev_ids = [['AStarPathFinder::FindInClosed(int)', 4199728, 34],
                ['AStarPathFinder::AStarPathFinder(void)', 4198400, 39]]
    cur_ids = [['AStarPathFinder::AStarPathFinder(void)', 4198400, 39],
               ['NewFunction()', 5000000, 12]]
    diff = ratchet.identity_diff(prev_ids, cur_ids)
    assert diff['lost'] == [('AStarPathFinder::FindInClosed(int)', 4199728, 34)]
    assert diff['gain'] == [('NewFunction()', 5000000, 12)]


def test_compare_parser_default_and_no_write_baseline():
    args = compare_pal3.build_parser().parse_args([])
    assert args.no_write_baseline is False
    args = compare_pal3.build_parser().parse_args(['--no-write-baseline'])
    assert args.no_write_baseline is True


def test_write_baseline_output_default_writes(tmp_path):
    path = tmp_path / 's4_baseline.json'
    payload = {'generated_by': 'test', 'stats': {'match_L1': 609}}
    args = compare_pal3.build_parser().parse_args([])
    assert compare_pal3.write_baseline_output(path, payload, args) is True
    assert json.loads(path.read_text(encoding='utf-8')) == payload


def test_write_baseline_output_no_write_baseline_skips(tmp_path, capsys):
    path = tmp_path / 's4_baseline.json'
    payload = {'stats': {'match_L1': 609}}
    args = compare_pal3.build_parser().parse_args(['--no-write-baseline'])
    assert compare_pal3.write_baseline_output(path, payload, args) is False
    assert not path.exists()
    assert 'baseline NOT written (--no-write-baseline)' in capsys.readouterr().out


def _prepare_compare_run(tmp_path, monkeypatch, *, scoped=None):
    """Environment for compare_pal3.main(): fake census/model/compare, real writers."""
    import sys

    import pipeline.probe_compile as probe_compile

    census = tmp_path / 'census.json'
    census.write_text(json.dumps({
        's2': {'results': [{'unit': 'UnitA.cpp', 'status': 'ok'}]},
    }), encoding='utf-8')
    baseline = tmp_path / 's4_baseline.json'
    baseline.write_text(json.dumps({'stats': {'match_L1': 777}}), encoding='utf-8')
    old_mtime_ns = baseline.stat().st_mtime_ns

    monkeypatch.setattr(compare_pal3, 'CENSUS', census)
    monkeypatch.setattr(compare_pal3, 'OUT_JSON', baseline)
    monkeypatch.setattr(compare_pal3, 'OUT_REG', tmp_path / 'pal3_registry.jsonl')
    monkeypatch.setattr(compare_pal3, 'SCOPED_OUTPUT', scoped)
    monkeypatch.setattr(compare_pal3, 'load_decomp_index', lambda: {})
    monkeypatch.setattr(compare_pal3, 'build_mangled_map', lambda idx: ({}, 0))
    monkeypatch.setattr(compare_pal3, 'build_basename_index', lambda idx: {})
    monkeypatch.setattr(compare_pal3, 'exe_text_image', lambda: (0, b'', 0, 0))
    monkeypatch.setattr(
        compare_pal3, 'compare_units',
        lambda *a, **k: (
            {'match_L1': 3, 'partial': 1, 'matched': 4, 'symbols': 5},
            [{'va': 1, 'name': 'n', 'file': 'UnitA.cpp', 'status': 'partial',
              'match_pct': 50, 'size': 4}],
            {'UnitA.cpp': [{'name': 'n'}]},
        ),
    )
    monkeypatch.setattr(compare_pal3, '_L1_IDS', {('n', 1, 4)})
    monkeypatch.setattr(probe_compile, 'keep_build_for_units', lambda *a, **k: None)
    return baseline, old_mtime_ns, sys


def _run_compare_main(monkeypatch, sysmod, argv):
    monkeypatch.setattr(sysmod, 'argv', argv)
    compare_pal3.main()


def test_flags_matrix_no_write_baseline_keeps_baseline_and_report_missing(
        tmp_path, monkeypatch, capsys):
    baseline, old_mtime_ns, sysmod = _prepare_compare_run(tmp_path, monkeypatch)
    flags_report = tmp_path / 'flags_matrix.json'
    before = baseline.read_text(encoding='utf-8')

    _run_compare_main(monkeypatch, sysmod,
                      ['compare_pal3.py', '--flags-matrix', '--no-write-baseline'])

    assert baseline.read_text(encoding='utf-8') == before
    assert baseline.stat().st_mtime_ns == old_mtime_ns
    assert not flags_report.exists(), 'flag must suppress the flags-matrix report too'
    assert 'flags matrix NOT written (--no-write-baseline)' in capsys.readouterr().out


def test_flags_matrix_writes_only_flags_report_not_baseline(tmp_path, monkeypatch):
    baseline, old_mtime_ns, sysmod = _prepare_compare_run(tmp_path, monkeypatch)
    before = baseline.read_text(encoding='utf-8')

    _run_compare_main(monkeypatch, sysmod, ['compare_pal3.py', '--flags-matrix'])

    assert baseline.read_text(encoding='utf-8') == before
    assert baseline.stat().st_mtime_ns == old_mtime_ns
    report = json.loads((tmp_path / 'flags_matrix.json').read_text(encoding='utf-8'))
    assert report['generated_by'] == 'pipeline/compare_pal3.py'
    assert {r['label'] for r in report['results']} >= {'probe-defaults', 'hypothesis'}


def test_flags_matrix_scoped_writes_scoped_flags_file_only(tmp_path, monkeypatch):
    baseline, old_mtime_ns, sysmod = _prepare_compare_run(
        tmp_path, monkeypatch, scoped='UnitA')
    before = baseline.read_text(encoding='utf-8')

    _run_compare_main(monkeypatch, sysmod, ['compare_pal3.py', '--flags-matrix'])

    assert baseline.read_text(encoding='utf-8') == before
    assert baseline.stat().st_mtime_ns == old_mtime_ns
    assert (tmp_path / 's4_scoped_UnitA_flags_matrix.json').exists()
    assert not (tmp_path / 's4_scoped_UnitA.json').exists()
    assert not (tmp_path / 'flags_matrix.json').exists()


def test_normal_no_write_baseline_keeps_detail_registry_identity(
        tmp_path, monkeypatch, capsys):
    baseline, old_mtime_ns, sysmod = _prepare_compare_run(tmp_path, monkeypatch)
    before = baseline.read_text(encoding='utf-8')

    _run_compare_main(monkeypatch, sysmod,
                      ['compare_pal3.py', '--no-write-baseline', '--no-layout'])

    assert baseline.read_text(encoding='utf-8') == before
    assert baseline.stat().st_mtime_ns == old_mtime_ns
    assert json.loads((tmp_path / 's4_diff_detail.json').read_text(
        encoding='utf-8'))['l1'] == 3
    assert 'UnitA.cpp' in (tmp_path / 'pal3_registry.jsonl').read_text(encoding='utf-8')
    assert json.loads((tmp_path / 's4_l1_identity_cur.json').read_text(
        encoding='utf-8')) == [['n', 1, 4]]
    out = capsys.readouterr().out
    assert 'baseline NOT written (--no-write-baseline)' in out
    assert 'report ->' not in out, 'must not claim a baseline report was generated'
