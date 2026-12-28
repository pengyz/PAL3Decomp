"""imported_dll globals: globals.h declares dllimport extern, globals.cpp emits no local definition.

[ev_0438] g_pVFileSys (0x0056a598) is a gbengine.dll data import (IAT slot 0x56a598).
Without __declspec(dllimport), MSVC6 emits direct-addressed access instead of the
original IAT-indirect load/store (OpenBaseFile::OpenBaseFile 0x401f50 /
OpenNULLFile::OpenNULLFile 0x401f90 field_missing).
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for _p in (str(REPO), str(REPO / 'pipeline' / 'gen'),
           str(REPO / 'pipeline' / 'gen' / 'stages')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import emit_headers as eh  # noqa: E402


def test_imported_dll_global_declared_but_not_defined(tmp_path, monkeypatch):
    monkeypatch.setattr(eh, 'OUTPUT_DIR', tmp_path)
    eh.generate_globals()
    eh.generate_globals_cpp()
    header = (tmp_path / 'globals.h').read_text(encoding='utf-8')
    cpp = (tmp_path / 'globals.cpp').read_text(encoding='utf-8')
    assert ('extern __declspec(dllimport) gbVFileSystem * g_pVFileSys; // 0x0056a598'
            in header)
    assert 'g_pVFileSys' not in cpp


def test_use_site_float_global_declared_when_literal_pool(tmp_path, monkeypatch):
    monkeypatch.setattr(eh, 'OUTPUT_DIR', tmp_path)
    eh.generate_globals()
    header = (tmp_path / 'globals.h').read_text(encoding='utf-8')
    for name in ('flt_56FFA8', 'flt_57007C'):
        assert 'extern const float %s;' % name in header
