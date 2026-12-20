#!/usr/bin/env python3
"""stage5 `_fix_float_literal_form` 多行/float 成员左值单测（ev_0457）。"""
import importlib.util
import os
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location('stage5_float_under_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)


def _ctx():
    return SimpleNamespace(cls_name='C', method_name='F', is_free_function=False)


def test_multiline_explicit_float_lvalue_rewrites_all_lines():
    code = (
        'void F(int n) {\n'
        '  *(float *)&x = ((double)n + (double)n)\n'
        '      / (double)w - 1.0;\n'
        '}\n'
    )
    out = s5._fix_float_literal_form(code, _ctx())
    assert '(double)' not in out
    assert '((float)n + (float)n)' in out
    assert '1.0f' in out


def test_float_member_deref_statement_is_rewritten(monkeypatch):
    monkeypatch.setattr(
        s5, '_member_type_path',
        lambda path, vt, ctx: 'float' if path.endswith('.fStartTime') else None)
    code = (
        'void F(int n) {\n'
        '  *(&this->m_aTask[0].SubTask[1].fStartTime + 70 * this->m_rect.left) = 1.0\n'
        '      - ((double)n + (double)n)\n'
        '      / (double)g_DrvInfo.height;\n'
        '}\n'
    )
    out = s5._fix_float_literal_form(code, _ctx())
    assert '(double)' not in out
    assert '1.0f' in out
    assert '((float)n + (float)n)' in out
