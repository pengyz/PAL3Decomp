"""globals.cpp `define_after_init`: target init emitted before source const defs.

Why: VC6 folds same-TU const scalar definitions to immediates.  Emitting the
target's `init` expression first, with the source const's definition later,
leaves only the header's `extern const` visible to the optimizer — producing
runtime loads matching the original compiler_init body.  See batch10 arr4.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for _p in (str(REPO), str(REPO / 'pipeline' / 'gen'),
           str(REPO / 'pipeline' / 'gen' / 'stages')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import emit_headers as eh  # noqa: E402


def test_target_init_precedes_define_after_init_source(tmp_path, monkeypatch):
    ann = {
        "0x0056a6ec": {"name": "C0", "type": "const int",
                       "define_after_init": True},
        "0x00c10cd8": {"name": "A", "type": "int[4]",
                       "init": "{ C0 + 0x77, C0 + 0x6b, C0 + 0x6b, C0 + 0x6b }"},
    }
    ann_path = tmp_path / 'globals.json'
    ann_path.write_text(json.dumps(ann), encoding='utf-8')
    monkeypatch.setattr(eh, 'OUTPUT_DIR', tmp_path)
    monkeypatch.setattr(eh, '_annotation_global_map', lambda: dict(ann))
    monkeypatch.setattr(eh, '_read_crt_init_data', lambda: {})
    monkeypatch.setattr(eh._annview, 'annotation_json_path',
                        lambda name: str(ann_path) if name == 'globals.json' else str(REPO / 'data' / 'annotations' / name))
    eh.generate_globals_cpp()
    cpp = (tmp_path / 'globals.cpp').read_text(encoding='utf-8')
    assert 'extern int A[4] = { C0 + 0x77, C0 + 0x6b, C0 + 0x6b, C0 + 0x6b };' in cpp
    assert 'extern const int C0 = ' in cpp
    assert cpp.index('extern int A[4]') < cpp.index('extern const int C0 = ')
