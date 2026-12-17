"""Pure-function tests for the per-checkout isolation helpers (2026-12-17).

Covers: error-path normalization derived from REPO (not the literal
"PAL3Decomp/" marker), per-checkout OBJ_DIR derivation, and PROBE_WORKERS.
"""
import hashlib
import os
import sys

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from pipeline import probe_compile as pc  # noqa: E402


W = '/work/tree/PAL3Decomp-wt1'


def test_normalize_err_path_win_abs(monkeypatch):
    monkeypatch.setattr(pc, 'REPO', W)
    assert pc.normalize_err_path(
        'Z:\\work\\tree\\PAL3Decomp-wt1\\pal3\\src\\Misc\\X.h') == 'pal3/src/Misc/X.h'


def test_normalize_err_path_posix_and_casing(monkeypatch):
    monkeypatch.setattr(pc, 'REPO', W)
    assert pc.normalize_err_path(W + '/pal3/src/A.cpp') == 'pal3/src/A.cpp'
    assert pc.normalize_err_path('z:' + W + '/pal3/src/B.cpp') == 'pal3/src/B.cpp'


def test_normalize_err_path_legacy_marker_fallback(monkeypatch):
    monkeypatch.setattr(pc, 'REPO', W)
    # Paths emitted from another checkout still normalize via the old marker.
    assert pc.normalize_err_path(
        'Z:\\other\\PAL3Decomp\\pal3\\src\\C.cpp') == 'pal3/src/C.cpp'


def test_normalize_err_path_unrelated_unchanged(monkeypatch):
    monkeypatch.setattr(pc, 'REPO', W)
    assert pc.normalize_err_path('C:\\MSVC\\Include\\stdio.h') == 'C:/MSVC/Include/stdio.h'


def test_obj_dir_env_override(monkeypatch):
    monkeypatch.setenv('PAL3_OBJ_DIR', '/tmp/custom_obj')
    assert pc._default_obj_dir() == '/tmp/custom_obj'


def test_obj_dir_derived_from_repo(monkeypatch):
    monkeypatch.delenv('PAL3_OBJ_DIR', raising=False)
    monkeypatch.setattr(pc, 'REPO', '/work/tree/A')
    a = pc._default_obj_dir()
    monkeypatch.setattr(pc, 'REPO', '/work/tree/B')
    b = pc._default_obj_dir()
    assert a != b
    tag = hashlib.sha1(b'/work/tree/A').hexdigest()[:8]
    assert a.endswith('pal3_probe_' + tag)


def test_probe_workers(monkeypatch):
    monkeypatch.delenv('PROBE_WORKERS', raising=False)
    assert pc._probe_workers() == 6
    monkeypatch.setenv('PROBE_WORKERS', '3')
    assert pc._probe_workers() == 3
    monkeypatch.setenv('PROBE_WORKERS', '0')
    assert pc._probe_workers() == 1
    monkeypatch.setenv('PROBE_WORKERS', 'nope')
    assert pc._probe_workers() == 6


def test_probe_timeout(monkeypatch):
    monkeypatch.delenv('PROBE_TIMEOUT', raising=False)
    assert pc._cl_timeout() == 90
    monkeypatch.setenv('PROBE_TIMEOUT', '180')
    assert pc._cl_timeout() == 180
    monkeypatch.setenv('PROBE_TIMEOUT', '0')
    assert pc._cl_timeout() == 1
    monkeypatch.setenv('PROBE_TIMEOUT', 'nope')
    assert pc._cl_timeout() == 90


def test_asm_diff_uses_probe_obj_dir():
    tools_dir = os.path.join(REPO_ROOT, 'tools')
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    import asm_diff
    assert asm_diff.OBJ_DIR == pc.OBJ_DIR

def test_probe_retries(monkeypatch):
    monkeypatch.delenv('PROBE_RETRIES', raising=False)
    assert pc._probe_retries() == 1
    monkeypatch.setenv('PROBE_RETRIES', '0')
    assert pc._probe_retries() == 0
    monkeypatch.setenv('PROBE_RETRIES', '3')
    assert pc._probe_retries() == 3
    monkeypatch.setenv('PROBE_RETRIES', 'nope')
    assert pc._probe_retries() == 1
