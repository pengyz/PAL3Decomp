"""[#390] 命名规则 N26/N27/N28 单测（fixture 正反例）。"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import check_annotations as ca  # noqa: E402


def _mk(root, cls, methods=None, members=None):
    d = root / 'data' / 'annotations' / 'structs'
    d.mkdir(parents=True, exist_ok=True)
    (d / (cls + '.json')).write_text(json.dumps({
        'name': cls,
        'methods': methods or {},
        'known_members': members or {},
    }, ensure_ascii=False), encoding='utf-8')


def _run(root, monkeypatch, on=True):
    for k in ('PAL3_CHECK_N26', 'PAL3_CHECK_N27', 'PAL3_CHECK_N28'):
        if on:
            monkeypatch.delenv(k, raising=False)
        else:
            monkeypatch.setenv(k, '0')
    return ca.naming_rule_checks(str(root))


def test_n26_pass_legal_dtor(tmp_path, monkeypatch):
    _mk(tmp_path, 'Foo', methods={
        '0x00401000': {'name': '~Foo', 'flags': ['dtor'], 'product_of': '0x00400f00'},
        '0x00401100': {'name': 'Update_4510', 'name_note': '地址 0x4510'},
    })
    e, w27, w28 = _run(tmp_path, monkeypatch)
    assert e == []


def test_n26_fail_dtor_size_suffix(tmp_path, monkeypatch):
    _mk(tmp_path, 'Bar', methods={
        '0x00401000': {'name': '~Bar_1234', 'flags': ['dtor'], 'product_of': '0x00400f00'},
    })
    e, _, _ = _run(tmp_path, monkeypatch)
    assert len(e) == 1 and 'N26' in e[0] and '~Bar_1234' in e[0]


def test_n27_placeholder_advisory(tmp_path, monkeypatch):
    _mk(tmp_path, 'Baz', methods={
        '0x00401000': {'name': 'slot_3'},
        '0x00402000': {'name': 'sub_523B90'},
        '0x00403000': {'name': '_todo_1DD9'},
        '0x00404000': {'name': 'Update_4510', 'name_note': 'VA 4510'},
    }, members={
        '0x10': {'name': '_todo_2'},
        '0x20': {'name': 'm_pData'},
    })
    _, w27, _ = _run(tmp_path, monkeypatch)
    names = ' '.join(w27)
    assert 'slot_3' in names and 'sub_523B90' in names and '_todo_1DD9' in names
    assert 'm_pData' not in names and 'Update_4510' not in names
    # 成员占位名已迁移到 completeness_audit，不再由 N27 重复报告
    assert '_todo_2' not in names


def test_n28_addr_suffix_needs_basis(tmp_path, monkeypatch):
    _mk(tmp_path, 'Qux', methods={
        '0x00401000': {'name': 'OnMessage_b950'},                    # 缺依据 → warn
        '0x00402000': {'name': 'Update_4510', 'name_note': 'VA 0x4510'},  # 有依据 → 放行
    }, members={
        '0x32': {'name': 'm_nTodo_160', 'source': 'ida:0x160 访问'},   # 有依据 → 放行
    })
    _, _, w28 = _run(tmp_path, monkeypatch)
    assert any('OnMessage_b950' in s for s in w28)
    assert not any('Update_4510' in s for s in w28)
    assert not any('m_nTodo_160' in s for s in w28)


def test_switches_disable_all(tmp_path, monkeypatch):
    _mk(tmp_path, 'Zed', methods={
        '0x00401000': {'name': '~Zed_1', 'flags': ['dtor'], 'product_of': '0x0'},
        '0x00402000': {'name': '_todo_2'},
        '0x00403000': {'name': 'OnMessage_b950'},
    })
    e, w27, w28 = _run(tmp_path, monkeypatch, on=False)
    assert e == [] and w27 == [] and w28 == []


def test_only_n26_switch_off_keeps_others(tmp_path, monkeypatch):
    _mk(tmp_path, 'Yy', methods={
        '0x00401000': {'name': '~Yy_1', 'flags': ['dtor'], 'product_of': '0x0'},
        '0x00402000': {'name': 'OnMessage_b950'},
    })
    monkeypatch.setenv('PAL3_CHECK_N26', '0')
    monkeypatch.delenv('PAL3_CHECK_N27', raising=False)
    monkeypatch.delenv('PAL3_CHECK_N28', raising=False)
    e, _, w28 = ca.naming_rule_checks(str(tmp_path))
    assert e == []
    assert any('OnMessage_b950' in s for s in w28)
