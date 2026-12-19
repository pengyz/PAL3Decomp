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
