import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen'))

from pipeline.gen.stages import stage5_fixup as F


def test_simple_gt_inverted():
    src = "  if ( a > 0 )\n    return X;\n  else\n    return 0;\n"
    out = F._fix_early_return_inversion(src)
    assert "if ( a <= 0 )" in out and "return 0;" in out and "else" not in out
    assert out.index("return 0;") < out.index("return X;")


def test_non_zero_else_untouched():
    src = "  if ( p == q )\n    return A;\n  else\n    return B;\n"
    assert F._fix_early_return_inversion(src) == src


def test_untouched_non_return_else():
    src = "  if ( a )\n    x = 1;\n  else\n    y = 2;\n"
    assert F._fix_early_return_inversion(src) == src


def test_non_gt_condition_untouched():
    src = "  if ( a < b )\n    return X;\n  else\n    return 0;\n"
    assert F._fix_early_return_inversion(src) == src
