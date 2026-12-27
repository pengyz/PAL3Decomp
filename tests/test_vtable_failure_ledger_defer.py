"""Parallel codegen must not append the vtable failure ledger from workers.

Workers collect rows locally; the parent writes them in sorted class order.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import emit_cpp  # noqa: E402
from stages import stage3_cleanup as S3  # noqa: E402


def _reset_ledger_state():
    S3._VTBL_FAILURE_WRITTEN.clear()
    S3._VTBL_FAILURE_LOADED.clear()
    S3._VTBL_FAILURE_PENDING.clear()
    S3._VTBL_FAILURE_PENDING_KEYS.clear()
    S3._VTBL_FAILURE_DEFERRED = False


def test_deferred_rows_are_written_by_parent(tmp_path):
    _reset_ledger_state()
    log = tmp_path / 'vtable_failures.md'
    ctx = SimpleNamespace(vtable_failure_log=str(log), cls_name='ClsA', method_name='Func')
    d = {'form': 'cast', 'cls_hint': 'ClsA', 'offset': 12}
    try:
        S3._set_vtable_failure_defer(True)
        S3._record_vtable_failure(ctx, d, 'unresolved', '((void (**)(void))p)(1)')
        assert not log.exists(), 'worker must not write the shared ledger'
        rows = S3._take_pending_vtable_failures()
        assert len(rows) == 1
        S3._set_vtable_failure_defer(False)
        S3._write_vtable_failure_rows(rows)
        text = log.read_text(encoding='utf-8')
        assert 'ClsA::Func' in text
        assert text.startswith('# 虚调用转换失败台账')
    finally:
        _reset_ledger_state()


def test_deferred_rows_are_deduplicated_on_flush(tmp_path):
    _reset_ledger_state()
    log = tmp_path / 'vtable_failures.md'
    ctx = SimpleNamespace(vtable_failure_log=str(log), cls_name='ClsB', method_name='Func')
    d = {'form': 'cast', 'cls_hint': 'ClsB', 'offset': 8}
    try:
        S3._set_vtable_failure_defer(True)
        S3._record_vtable_failure(ctx, d, 'unresolved', 'call')
        S3._record_vtable_failure(ctx, d, 'unresolved', 'call')
        rows = S3._take_pending_vtable_failures()
        assert len(rows) == 1
        S3._set_vtable_failure_defer(False)
        S3._write_vtable_failure_rows(rows)
        S3._write_vtable_failure_rows(rows)
        text = log.read_text(encoding='utf-8')
        assert text.count('ClsB::Func') == 1
    finally:
        _reset_ledger_state()


def test_worker_entry_defers_and_returns_rows(tmp_path, monkeypatch):
    _reset_ledger_state()
    log = tmp_path / 'vtable_failures.md'
    ctx = SimpleNamespace(vtable_failure_log=str(log), cls_name='ClsW', method_name='Func')
    d = {'form': 'cast', 'cls_hint': 'ClsW', 'offset': 0}

    def fake_write_class(cls_name, methods, output_dir):
        S3._record_vtable_failure(ctx, d, 'unresolved', 'call')
        return len(methods), ['g_off']

    monkeypatch.setattr(emit_cpp, '_write_class_cpp', fake_write_class)
    try:
        nfuncs, off_globals, rows = emit_cpp._write_class_cpp_worker(('ClsW', ['m'], tmp_path))
        assert (nfuncs, off_globals) == (1, ['g_off'])
        assert not log.exists(), 'worker entry must not write the shared ledger'
        assert len(rows) == 1
        assert S3._VTBL_FAILURE_DEFERRED is False
        S3._write_vtable_failure_rows(rows)
        assert 'ClsW::Func' in log.read_text(encoding='utf-8')
    finally:
        _reset_ledger_state()
