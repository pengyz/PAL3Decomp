# -*- coding: utf-8 -*-
"""[#359] overlaps_with 退役收口：数据面清零 + schema 禁令 + 结构判据三分支。"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen'))

import global_overlap as go  # noqa: E402


def _load(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return json.load(f)


def _fake_store():
    class S:
        struct_members = {'Owner': {0x10: ('a', 'int'), 0x20: ('b', 'int')}}
        struct_sizes = {'Owner': 0x30}
    return S()


def test_globals_json_has_no_overlaps_with_key():
    g = _load('data/annotations/globals.json')
    bad = [k for k, v in g.items() if isinstance(v, dict) and 'overlaps_with' in v]
    assert bad == []


def test_schema_bans_overlaps_with():
    sch = _load('data/annotations/annotation_schema.json')
    assert 'overlaps_with' in (sch.get('globals_json') or {}).get('banned', [])


def test_member_at_offset_hit_is_legal_view():
    s = go.member_at_offset(_fake_store(), 'Owner', 0x20)
    assert s == ('.b', 'int')


def test_member_at_offset_miss_returns_none():
    assert go.member_at_offset(_fake_store(), 'Owner', 0x14) is None


def test_overlap_view_warn_text():
    sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
    import check_annotations as ca
    msg = ca._overlap_view_warn('g_x', 'g_big', 0x40)
    assert msg.startswith('OVERLAP-VIEW: g_x')
    assert '+0x40' in msg and '视图待分解' in msg
