"""#756：apply 层 INCOMPLETE UDT 重试 + [drifts] 可见信号（AST/文本契约测试）。"""
from __future__ import annotations

import ast
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'pipeline' / 'ida' / 'apply_annotations.py'
TEXT = SRC.read_text(encoding='utf-8')


def test_counters_declared():
    for key in ('base_size_missing', 'bases_dropped', 'binary_mismatch', 'incomplete_udt_retried'):
        assert "%r: 0" % key in TEXT, key


def test_retry_deletes_then_recreates():
    assert "del_named_type(til, sname, ida_typeinf.NTF_TYPE)" in TEXT
    assert "'incomplete' in str(err).lower()" in TEXT
    assert "retrying full create" in TEXT


def test_drift_line_has_all_counters():
    m = re.search(r'\[drifts\] base_size_missing=%d bases_dropped=%d binary_mismatch=%d "\s*\n\s*"incomplete_udt_retried=%d strict=%s', TEXT)
    assert m, 'drifts format line missing'


def test_strict_drift_env_and_flag():
    assert "PAL3_STRICT_DRIFT" in TEXT and "--strict-drift" in TEXT
    assert 'idc.qexit(3)' in TEXT


def test_guard_drop_increments_counter():
    fn = TEXT[TEXT.index('def _guard_base_class('):TEXT.index('\ndef ', TEXT.index('def _guard_base_class(') + 10)]
    assert "_DRIFT_COUNTS['bases_dropped'] += 1" in fn


def test_module_parses():
    ast.parse(TEXT)
