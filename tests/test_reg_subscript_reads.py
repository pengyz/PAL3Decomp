"""#419 reg_X[i] 读位置 → ((_DWORD *)reg_X)[i]。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import fix_reg_subscript_reads  # noqa: E402


def test_read_positions_rewritten():
    src = 'v19 = reg_EDI[38];\nif (v17 < reg_EDI[39]) {}\nreg_EDX = reg_EDI[40];\n'
    out = fix_reg_subscript_reads(src)
    assert out == ('v19 = ((_DWORD *)reg_EDI)[38];\n'
                   'if (v17 < ((_DWORD *)reg_EDI)[39]) {}\n'
                   'reg_EDX = ((_DWORD *)reg_EDI)[40];\n')


def test_lhs_assignment_untouched():
    src = 'reg_EAX[1] = _ET1;\nreg_EAX[2]=_ET1;\n'
    assert fix_reg_subscript_reads(src) == src


def test_arrow_field_untouched():
    src = 'reg_EDI->field = 1;\n'
    assert fix_reg_subscript_reads(src) == src


def test_no_reg_no_change():
    src = 'p[1] = x[2];\n'
    assert fix_reg_subscript_reads(src) == src
