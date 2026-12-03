"""#333 第四批：C2440 整数→指针赋值、C2109 地址字面量下标 两条通用修的单测。"""
import os
import sys
import unittest

_GEN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _GEN)
sys.path.insert(0, os.path.join(_GEN, 'stages'))
os.environ.setdefault('PROJECT_ROOT', os.path.dirname(os.path.dirname(_GEN)))
from stages import stage5_fixup as st  # noqa: E402


class _Ctx:
    sig = ''


def _fix(code):
    return st._fix_c2440_casts(code, _Ctx())


class TestIntToPtrAssign(unittest.TestCase):
    def test_numeric_rhs(self):
        out = _fix('  int *p;\n  p = 0;\n')
        self.assertIn('p = (int *)0;', out)

    def test_numeric_global_rhs(self):
        out = _fix('  int *p;\n  p = dword_56B884;\n')
        self.assertIn('p = (int *)dword_56B884;', out)

    def test_value_local_rhs(self):
        out = _fix('  int *p;\n  int g_szRoleNameTable;\n  p = g_szRoleNameTable;\n')
        self.assertIn('p = (int *)g_szRoleNameTable;', out)

    def test_pointer_cast_untouched(self):
        code = '  int *p;\n  p = (int *)q;\n'
        self.assertEqual(_fix(code), code)
