"""#722：空体 nullsub 调用不再发射调用符号（机制判据）。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import emit_cpp  # noqa: E402


def setup_function(_fn):
    os.environ.pop('PAL3_DISABLE_NULLSUB_STRIP', None)


def test_void_stub_call_becomes_arg_evaluation():
    out = emit_cpp._strip_nullsub_calls('nullsub_2(a, (int)b);')
    assert 'nullsub_2' not in out
    assert '(void)(a)' in out and '(void)((int)b)' in out


def test_zero_arg_stub_removed():
    assert emit_cpp._strip_nullsub_calls('nullsub_10();').strip() == '((void)0);'


def test_member_and_qualified_calls_kept():
    for code in (
        '(((CEffGroupNode *)&g))->CEffGroupNode::nullsub();',
        'p->CEffectSystem::nullsub(1, 2);',
        'p->nullsub_2(a);',
        'p-> nullsub_2(a);',
        'Cls::nullsub_2(a);',
    ):
        assert emit_cpp._strip_nullsub_calls(code) == code


def test_env_reverts():
    os.environ['PAL3_DISABLE_NULLSUB_STRIP'] = '1'
    try:
        assert 'nullsub_2(' in emit_cpp._strip_nullsub_calls('nullsub_2(a);')
    finally:
        os.environ.pop('PAL3_DISABLE_NULLSUB_STRIP', None)


def test_atexit_nullsub_becomes_noop():
    assert emit_cpp._strip_nullsub_calls('atexit(nullsub_15);').strip() == '((void)0);'


def test_atexit_other_handler_kept():
    assert 'atexit(MyHandler)' in emit_cpp._strip_nullsub_calls('atexit(MyHandler);')


def test_unverified_numeric_nullsub_kept():
    # [ev_0561] fail-closed: only the 95 idb-verified ret stubs are stripped.
    for code in (
        'nullsub_124(a, b);',
        'atexit(nullsub_124);',
        'nullsub_1(a);',
    ):
        assert emit_cpp._strip_nullsub_calls(code) == code


def test_atexit_non_numeric_nullsub_kept():
    for code in ('atexit(nullsub);', 'atexit(Cls::nullsub);'):
        assert emit_cpp._strip_nullsub_calls(code) == code


def test_atexit_env_reverts():
    os.environ['PAL3_DISABLE_NULLSUB_STRIP'] = '1'
    try:
        assert 'atexit(nullsub_15)' in emit_cpp._strip_nullsub_calls('atexit(nullsub_15);')
    finally:
        os.environ.pop('PAL3_DISABLE_NULLSUB_STRIP', None)
