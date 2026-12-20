"""[ev_0457] float lvalue x87 precision codegen helper tests."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import emit_cpp  # noqa: E402


def test_float_lvalue_single_line():
    code = '*(float *)&a1[284] = ((double)a2 + (double)a2) / (double)g_DrvInfo.width - 1.0;'
    out = emit_cpp._adapt_float_lvalue_assignments(code)
    assert '(double)' not in out
    assert '((float)a2 + (float)a2) / (float)g_DrvInfo.width - 1.0f' in out
    assert out.startswith('*(float *)&a1[284] = ')


def test_float_lvalue_multiline():
    code = (
        '*((float *)&this->m_aTask + 70 * idx) = ((double)nVal + (double)nVal)\n'
        '                                                     / (double)g_DrvInfo.width\n'
        '                                                     - 1.0;\n'
        '*((float *)&this->m_aTask + 71) = 1.0 - ((double)nVal2 + (double)nVal2) / (double)g_DrvInfo.height;'
    )
    out = emit_cpp._adapt_float_lvalue_assignments(code)
    assert out.count('(double)') == 0
    assert '- 1.0f;' in out
    assert '= 1.0f - ((float)nVal2 + (float)nVal2) / (float)g_DrvInfo.height;' in out


def test_float_lvalue_does_not_touch_comparisons():
    code = (
        'if ( *((float *)p) >= (double)x ) result = 0;\n'
        '*((float *)p) == (double)x;\n'
        '*((float *)q) = (double)y;\n'
        'if ( *(float *)p <= (double)*(float *)q ) result = 1;'
    )
    out = emit_cpp._adapt_float_lvalue_assignments(code)
    assert '>= (double)x' in out
    assert '<= (double)' in out
    # only the standalone assignment statement is rewritten
    assert '*((float *)q) = (float)y;' in out
    assert '*((float *)p) == (double)x;' in out


def test_float_lvalue_keeps_existing_suffix():
    code = '*(float *)&x = 250.0f;'
    assert emit_cpp._adapt_float_lvalue_assignments(code) == code
