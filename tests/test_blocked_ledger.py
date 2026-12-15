"""pipeline/ida/blocked_ledger.py 单测：严格匹配的已知阻塞账本（fail-closed）。"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                'pipeline', 'ida'))

import blocked_ledger as bl  # noqa: E402


def _ledger(*pairs):
    return {'schema': 1,
            'entries': [{'struct': s, 'reason': r, 'first_seen': '2026-12-15'}
                        for s, r in pairs]}


def test_reason_class_maps_free_text():
    assert bl.reason_class('INCOMPLETE UDT shell could not be read') == 'incomplete_udt'
    assert bl.reason_class('binary mismatch: field out of bounds') == 'binary_mismatch'
    assert bl.reason_class('out of bounds at +0x40') == 'binary_mismatch'
    assert bl.reason_class('boom') == 'other'
    assert bl.reason_class(None) == 'other'


def test_all_known_blockers_match():
    lg = _ledger(('CEffCamera', 'incomplete_udt'), ('CEffTime', 'incomplete_udt'))
    r = bl.classify([('CEffCamera', 'INCOMPLETE'), ('CEffTime', 'incomplete udt')], lg)
    assert len(r['matched']) == 2
    assert r['unexpected'] == []


def test_new_struct_is_unexpected():
    lg = _ledger(('CEffCamera', 'incomplete_udt'))
    r = bl.classify([('CEffCamera', 'INCOMPLETE'), ('NewStruct', 'INCOMPLETE')], lg)
    assert [m['struct'] for m in r['matched']] == ['CEffCamera']
    assert [u['struct'] for u in r['unexpected']] == ['NewStruct']


def test_same_struct_with_new_reason_is_unexpected():
    lg = _ledger(('CEffCamera', 'incomplete_udt'))
    r = bl.classify([('CEffCamera', 'out of bounds +0x40')], lg)
    assert r['matched'] == []
    assert len(r['unexpected']) == 1
    assert r['unexpected'][0]['reason'] == 'binary_mismatch'


def test_unknown_reason_kind_is_unexpected_even_if_named():
    lg = _ledger(('X', 'other'))
    r = bl.classify([('X', 'some novel failure')], lg)
    assert r['matched'] == []
    assert r['unexpected'][0]['reason'] == 'other'


def test_missing_ledger_means_no_known_blockers():
    r = bl.classify([('CEffCamera', 'INCOMPLETE')], None)
    assert r['matched'] == []
    assert len(r['unexpected']) == 1


def test_malformed_failure_entry_is_unexpected():
    r = bl.classify(['not-a-pair'], _ledger())
    assert r['matched'] == []
    assert r['unexpected'][0]['reason'] == 'malformed'


def test_record_run_updates_last_seen_and_never_promotes_unexpected():
    lg = _ledger(('CEffCamera', 'incomplete_udt'))
    r = bl.classify([('CEffCamera', 'INCOMPLETE'), ('NewStruct', 'INCOMPLETE')], lg)
    out = bl.record_run(lg, r, now='2026-12-15')
    keys = {(e['struct'], e['reason']) for e in out['entries']}
    assert keys == {('CEffCamera', 'incomplete_udt')}
    assert 'NewStruct' not in json.dumps(out['entries'])
    assert out['last_run']['unexpected'][0]['struct'] == 'NewStruct'
    assert out['entries'][0]['last_seen'] == '2026-12-15'


def test_write_ledger_roundtrip(tmp_path):
    p = os.path.join(str(tmp_path), 'data', 'status', 'x.json')
    lg = _ledger(('A', 'incomplete_udt'))
    bl.write_ledger(p, lg)
    assert bl.load_ledger(p) == lg
    assert not os.path.exists(p + '.tmp')
