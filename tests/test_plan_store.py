"""#208 一期：`data/annotations/decompile_plan/` 三份真源的查询面单测。

不依赖 pal3/src、不跑管线；只用仓库内三份 JSON 与小 fixture。
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen'))  # data.py 以顶层名 import annotation_view

from pipeline.gen.data import PlanStore

ANN = os.path.join(ROOT, 'data', 'annotations')


@pytest.fixture(scope='module')
def plan():
    p = PlanStore(ANN)
    p.load()
    return p


def test_counts(plan):
    assert len(plan.all_va) == 2014
    assert len(plan.by_va) == 1051
    assert len(plan.external) == 963
    assert len(plan.class_rows) == 121


def test_from_va_has_provenance(plan):
    va, row = next(iter(plan.by_va.items()))
    assert va.startswith('0x') and va == va.lower()
    assert row['reason']
    assert row['provenance']
    assert plan.from_va(va.upper()) is row  # 大小写归一
    assert plan.from_va('0xdeadbeef') is None


def test_from_class(plan):
    name, row = next(iter(plan.by_class.items()))
    assert row['reason'] == 'NON_GAME_DOMAIN'
    assert row['provenance'].startswith('domain_exclude.json#')
    assert plan.from_class(name + '__nope') is None


def test_from_symbol_explicit_none(plan):
    # imported_dll.json 为空：不允许用 reason 间接判据冒充 module!symbol
    assert plan.from_symbol('KERNEL32.dll', 'CreateFileA') is None


def test_is_excluded_precedence(plan):
    va = next(iter(plan.by_va))
    cls = next(iter(plan.by_class))
    ext_va = plan.external[0]['va']
    assert plan.is_excluded(va)
    assert plan.is_excluded(cls=cls)
    assert plan.is_excluded(ext_va)
    assert not plan.is_excluded('0xdeadbeef')


def test_entity_payload_carried(plan):
    # entity 行必须带 payload（name/skip_reason 等），否则二期删 skip_functions 后无法复现发射
    row = next(r for r in plan.by_va.values() if r.get('name'))
    assert row['name']
    assert row.get('evidence_level') in ('A', 'B')
