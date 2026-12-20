"""[ev_0435] float lvar 声明覆盖后，赋值行 `(double)` 提升适配为 `(float)`。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.emit_cpp import _adapt_float_lvar_assignments  # noqa: E402


def test_double_cast_in_float_assignments_rewritten():
    code = (
        'void f(int nIndex)\n{\n'
        '  double v7; // st7\n'
        '  v7 = (double)nIndex;\n'
        '  x = v7 - -0.5f;\n'
        '}\n'
    )
    out = _adapt_float_lvar_assignments(code, 'v7')
    assert 'v7 = (float)nIndex;' in out
    assert 'v7 = (double)nIndex;' not in out
    # 非赋值使用点不动
    assert 'x = v7 - -0.5f;' in out


def test_other_variable_assignments_and_member_writes_untouched():
    code = (
        'void f()\n{\n'
        '  v7 = (double)a;\n'
        '  v8 = (double)b;\n'
        '  p->v7 = (double)c;\n'
        '}\n'
    )
    out = _adapt_float_lvar_assignments(code, 'v7')
    assert 'v7 = (float)a;' in out
    assert 'v8 = (double)b;' in out
    assert 'p->v7 = (double)c;' in out
