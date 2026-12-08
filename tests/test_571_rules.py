"""#571 两条生成端规则的单测（dedupe 保留末条 / 头占位签回落 decomp）。"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))

import pytest
from stages import stage3_cleanup


def _dedupe(code):
    os.environ['PAL3_ENABLE_571_LVARDEDUPE'] = '1'
    try:
        return stage3_cleanup.dedupe_lvar_decls(code)
    finally:
        os.environ.pop('PAL3_ENABLE_571_LVARDEDUPE', None)


def test_dedupe_keeps_last_type():
    code = 'void f()\n{\n  char *p; // [esp+10h] [ebp-28h]\n  int p; // [esp+10h] [ebp-28h]\n  p = 0;\n}'
    out = _dedupe(code)
    assert 'char *p;' not in out
    assert 'int p;' in out


def test_dedupe_off_is_identity():
    os.environ['PAL3_DISABLE_571_LVARDEDUPE'] = '1'
    try:
        code = 'void f()\n{\n  char *p; // [esp+10h] [ebp-28h]\n  int p; // [esp+10h] [ebp-28h]\n}'
        assert stage3_cleanup.dedupe_lvar_decls(code) == code
    finally:
        os.environ.pop('PAL3_DISABLE_571_LVARDEDUPE', None)


def test_dedupe_drops_non_last_only():
    code = 'void f()\n{\n  int a; // [esp+0h] [ebp-8h]\n  int b; // [esp+4h] [ebp-4h]\n  int a; // [esp+0h] [ebp-8h]\n}'
    out = _dedupe(code)
    assert out.count('int a;') == 1
    assert 'int b;' in out
