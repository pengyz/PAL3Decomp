"""Unit tests for process-parallel class codegen job selection."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from stages.emit_cpp import _codegen_job_count  # noqa: E402


def test_codegen_job_count_defaults_to_serial():
    assert _codegen_job_count({}) == 1


def test_codegen_job_count_reads_env(monkeypatch):
    monkeypatch.setenv('CODEGEN_JOBS', '4')
    assert _codegen_job_count() >= 1
    assert _codegen_job_count({'CODEGEN_JOBS': '4'}) == min(4, os.cpu_count() or 1)


def test_codegen_job_count_invalid_falls_back_serial():
    assert _codegen_job_count({'CODEGEN_JOBS': ''}) == 1
    assert _codegen_job_count({'CODEGEN_JOBS': 'abc'}) == 1
    assert _codegen_job_count({'CODEGEN_JOBS': '0'}) == 1
    assert _codegen_job_count({'CODEGEN_JOBS': '-2'}) == 1
