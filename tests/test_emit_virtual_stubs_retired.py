"""[ev_0472] #587/#599 virtual empty-stub synthesis is retired/fail-closed."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import emit_cpp  # noqa: E402


def test_emit_virtual_stubs_never_synthesizes_bodies(tmp_path, monkeypatch):
    status = tmp_path / 'data' / 'status'
    status.mkdir(parents=True)
    (status / 'link_census.json').write_text(
        json.dumps({'unresolved': ['?Foo@Bar@@UAEXXZ', '?Bar@Baz@@UAEHXZ']}),
        encoding='utf-8')
    (status / 'n33_reclassify_20261209.json').write_text(
        json.dumps({'rows': [{
            'symbol': '?Foo@Bar@@UAEXXZ', 'category': 'empty_stub',
            'still_unresolved': True, 'va': '0x401000', 'reason': 'test',
        }]}), encoding='utf-8')
    out = tmp_path / 'pal3'
    out.mkdir()
    (out / 'Bar.h').write_text(
        'class Bar { public: virtual void Foo(); };\n'
        'class Baz { public: virtual int Bar(); };\n', encoding='utf-8')
    monkeypatch.setattr(emit_cpp.store, 'project_root', tmp_path, raising=False)
    assert emit_cpp._emit_virtual_stubs(out) == 0
    text = (out / '_virtual_stubs.cpp').read_text(encoding='utf-8')
    assert '::Foo' not in text
    assert '::Bar' not in text
    assert '#include' not in text
    assert 'retired' in text
