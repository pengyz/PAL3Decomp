"""#408 stale pointer lvar：右值为显式 DWORD 视图/移位表达式时也应降级为 unsigned int。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_stale_pointer_lvar  # noqa: E402


def test_shifted_dword_load_pointer_lvar_becomes_unsigned_int():
    code = (
        'void f(int *p)\n{\n'
        '  _DWORD *v73; // edx\n'
        '  v73 = *(_DWORD *)&this->m_combatInputConfig[278] << 8;\n'
        '  x = arr[v73 + 12616];\n'
        '}\n'
    )
    out = _fix_stale_pointer_lvar(code)
    assert 'unsigned int v73;' in out
    assert '_DWORD *v73;' not in out


def test_pointer_used_with_deref_not_rewritten():
    code = (
        'void f()\n{\n'
        '  _DWORD *v73; // edx\n'
        '  v73 = *(_DWORD *)&arr[1] << 8;\n'
        '  *v73 = 1;\n'
        '}\n'
    )
    out = _fix_stale_pointer_lvar(code)
    assert '_DWORD *v73;' in out
    assert 'unsigned int v73;' not in out


def test_operator_new_with_nested_dword_load_stays_pointer():
    # `(_DWORD *)operator new(4 * *(_DWORD *)&x)` 的 RHS 里含 `*(_DWORD *)`
    # 但它是真指针（不是顶层整数视图）：不能因为子串命中就降级。
    code = (
        'void f()\n{\n'
        '  _DWORD *v4; // edx\n'
        '  v4 = (_DWORD *)operator new(4 * *(_DWORD *)&this->m_flags);\n'
        '  memset(v4, 0, 4);\n'
        '}\n'
    )
    out = _fix_stale_pointer_lvar(code)
    assert '_DWORD *v4;' in out
    assert 'unsigned int v4;' not in out


def test_cast_pointer_rhs_stays_pointer():
    code = (
        'void f()\n{\n'
        '  _DWORD *v19; // edx\n'
        '  v19 = (_DWORD *)*(_DWORD **)(*(_DWORD *)nVal);\n'
        '  v19[1] = 2;\n'
        '}\n'
    )
    out = _fix_stale_pointer_lvar(code)
    assert '_DWORD *v19;' in out
    assert 'unsigned int v19;' not in out


def test_nested_dword_expression_in_operator_new_stays_pointer():
    code = (
        'void f()\n{\n'
        '  _DWORD *v41; // edi\n'
        '  v41 = (_DWORD *)operator new(4 * this->m_state.dword[0]);\n'
        '  memset(v41, 0, 4);\n'
        '}\n'
    )
    out = _fix_stale_pointer_lvar(code)
    assert '_DWORD *v41;' in out
    assert 'unsigned int v41;' not in out


def test_double_pointer_cast_chain_stays_pointer():
    code = (
        'void f()\n{\n'
        '  _DWORD *v19; // edx\n'
        '  v19 = *(_DWORD *)*(_DWORD **)(*(_DWORD *)nVal);\n'
        '  v19[1] = 2;\n'
        '}\n'
    )
    out = _fix_stale_pointer_lvar(code)
    assert '_DWORD *v19;' in out
    assert 'unsigned int v19;' not in out
