"""#338 第五批：C2109 任意整型字面量下标、C2113 指针相减 两条通用修的单测。"""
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


class TestLiteralSubscript(unittest.TestCase):
    def test_small_hex_base(self):
        out = _fix('  v14 = 0x118[v2];\n')
        self.assertIn('v14 = (*((_DWORD *)0x118 + (v2)));', out)

    def test_nested_subscript(self):
        out = _fix('  f(0x328[this->m_btnPar2[76]._element.m_wndcolor.Color]);\n')
        self.assertIn('(*((_DWORD *)0x328 + (this->m_btnPar2[76]._element.m_wndcolor.Color)))', out)

    def test_uppercase_hex(self):
        out = _fix('  x = 0x55D4[v3];\n')
        self.assertIn('(*((_DWORD *)0x55D4 + (v3)))', out)

    def test_value_subscript_unchanged(self):
        src = '  x = arr[0x118];\n'
        self.assertEqual(_fix(src), src)

    def test_field_name_containing_hex_unchanged(self):
        src = '  if ( a0x118[v2] ) {}\n'
        self.assertEqual(_fix(src), src)


class TestUintMinusPtr(unittest.TestCase):
    def test_char_ptr_rhs(self):
        out = _fix('  v6 = (unsigned int)v5 - (char *)this->me_Role[3].m_texty;\n')
        self.assertIn('v6 = (unsigned int)((char *)v5 - (char *)this->me_Role[3].m_texty);', out)

    def test_int_cast_char_ptr_lhs(self):
        # 形态 2：A 在 group(3)，group(2) 只是 cast 基类型 char（错用会渲染成 (char *)char）
        out = _fix('    v9 = (int)(char *)nFlag - pszBuf;\n')
        self.assertIn('v9 = (unsigned int)((char *)nFlag - (char *)pszBuf);', out)
        self.assertNotIn('(char *)char', out)

    def test_plain_int_subtraction_unchanged(self):
        src = '  v6 = v5 - 3;\n'
        self.assertEqual(_fix(src), src)


if __name__ == '__main__':
    unittest.main()
