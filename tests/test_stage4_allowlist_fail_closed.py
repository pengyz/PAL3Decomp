"""stage4 active allowlists must fail closed on missing/corrupt data."""
import json
import os
import sys

import pytest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(_ROOT, 'pipeline', 'gen', 'stages'))

from data import store            # noqa: E402
store.load()

import stage4_substitution as s4  # noqa: E402


class _Ctx(object):
    cls_name = 'Unit'


def _write(path, text):
    path.write_text(text, encoding='utf-8')
    return path


def test_load_missing_allowlist_raises(monkeypatch, tmp_path):
    monkeypatch.setattr(
        s4, '_annotation_json_path', lambda name: str(tmp_path / name))
    with pytest.raises(RuntimeError, match='missing_allowlist.json'):
        s4._load_stage4_allowlist_sites('missing_allowlist.json')


def test_load_corrupt_json_raises(monkeypatch, tmp_path):
    _write(tmp_path / 'bad.json', '{broken')
    monkeypatch.setattr(
        s4, '_annotation_json_path', lambda name: str(tmp_path / name))
    with pytest.raises(RuntimeError, match='bad.json'):
        s4._load_stage4_allowlist_sites('bad.json')


def test_load_missing_sites_list_raises(monkeypatch, tmp_path):
    _write(tmp_path / 'nosites.json', json.dumps({'_meta': {}}))
    monkeypatch.setattr(
        s4, '_annotation_json_path', lambda name: str(tmp_path / name))
    with pytest.raises(RuntimeError, match='sites'):
        s4._load_stage4_allowlist_sites('nosites.json')


def test_apply_valid_empty_allowlists_leaves_code_unchanged(monkeypatch, tmp_path):
    for name in s4._STAGE4_ACTIVE_ALLOWLISTS:
        _write(tmp_path / name, json.dumps({'sites': []}))
    monkeypatch.setattr(
        s4, '_annotation_json_path', lambda name: str(tmp_path / name))
    code = 'void f(void)\n{\n}\n'
    assert s4._apply_stage4_allowlists(code, _Ctx()) == code


def test_apply_malformed_entry_raises_with_allowlist_name(monkeypatch, tmp_path):
    for name in s4._STAGE4_ACTIVE_ALLOWLISTS:
        sites = []
        if name == 'mrect_allowlist.json':
            # current/target 缺失 = 损坏条目；不得静默跳过整个清单
            sites = [{'file': 'Unit.cpp', 'line': 1}]
        _write(tmp_path / name, json.dumps({'sites': sites}))
    monkeypatch.setattr(
        s4, '_annotation_json_path', lambda name: str(tmp_path / name))
    with pytest.raises(RuntimeError, match='mrect_allowlist.json'):
        s4._apply_stage4_allowlists('void f(void) {}\n', _Ctx())
