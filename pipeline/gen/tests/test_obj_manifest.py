"""#772：build manifest 读写/校验/索引 LRU 单测（不依赖编译器）。"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import probe_compile as pc  # noqa: E402


def _mk(tmp, name=b'x'):
    d = Path(tmp) / 'buildA'
    d.mkdir(parents=True)
    obj = d / 's2_abc.obj'
    obj.write_bytes(name)
    import hashlib
    man = {'build_id': 'A', 'units': [{'unit': 'u.cpp', 'obj': 's2_abc.obj',
                                      'obj_sha256': hashlib.sha256(name).hexdigest()}]}
    mp = d / 'manifest.json'
    mp.write_text(json.dumps(man), encoding='utf-8')
    return d, mp


def test_verify_manifest_ok(tmp_path):
    _d, mp = _mk(tmp_path)
    ok, errs = pc.verify_manifest(str(mp))
    assert ok and not errs


def test_verify_manifest_missing_obj(tmp_path):
    d, mp = _mk(tmp_path)
    (d / 's2_abc.obj').unlink()
    ok, errs = pc.verify_manifest(str(mp))
    assert not ok and any('obj 缺失' in e for e in errs)


def test_verify_manifest_sha_mismatch(tmp_path):
    d, mp = _mk(tmp_path)
    (d / 's2_abc.obj').write_bytes(b'y')
    ok, errs = pc.verify_manifest(str(mp))
    assert not ok and any('sha 不符' in e for e in errs)


def test_index_keeps_last_five(tmp_path, monkeypatch):
    monkeypatch.setattr(pc, 'KEEP_ROOT', str(tmp_path))
    monkeypatch.setattr(pc, 'KEEP_INDEX', str(tmp_path / 'index.json'))
    for i in range(7):
        d = tmp_path / ('b%d' % i)
        d.mkdir()
        (d / 'manifest.json').write_text('{}', encoding='utf-8')
        pc._update_index('b%d' % i, str(d / 'manifest.json'), str(i), str(d))
    idx = json.loads((tmp_path / 'index.json').read_text(encoding='utf-8'))
    ids = [b['build_id'] for b in idx['builds']]
    assert ids == ['b2', 'b3', 'b4', 'b5', 'b6']
    assert idx['latest']['build_id'] == 'b6'
