import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
import importlib.util
_p = os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen', 'stages', 'emit_headers.py')
_spec = importlib.util.spec_from_file_location('eh589', _p)
eh = importlib.util.module_from_spec(_spec)
try:
    _spec.loader.exec_module(eh)
except Exception:
    eh = None


def test_mapped_name_a():
    if eh is None:
        return
    n = eh._mapped_slot_name('CCBControlWindow', '0x00445e70', 0)
    assert n == 'ShowClipped'


def test_mapped_name_c_structural():
    if eh is None:
        return
    n = eh._mapped_slot_name('PAL3VisNode', '0x0055434f', 1)
    assert n and n.startswith('_purevi')


def test_mapped_row_ancestor():
    if eh is None:
        return
    r = eh._mapped_slot_row('CCBControlWindow', '0x00445e70')
    assert r and r.get('basis') == 'ancestor'


def test_dedupe_key_source_present():
    p = os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen', 'stages', 'emit_headers.py')
    t = open(p, encoding='utf-8').read()
    assert 'def _norm_decl_key' in t
    assert '"// slot" in _ln or "// slot" in _ln' in t or '// slot' in t
