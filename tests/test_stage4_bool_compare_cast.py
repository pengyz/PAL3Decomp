"""[R15 2026-12-18] stage4 指针/整型 cast 判据回归：

病灶：_expr_type 对 binary_expression 忽略运算符，只取首个标识符子节点类型 ⇒
`v11 + 24 == v12`（v11 char*）被判 pointer，_collect_ptr_cast_edits 在 RHS 起始
插 `(bool)` ⇒ `(bool)v11 + 24 == v12`（C2446，ReleaseCCCTPool 0x4A67B0 实证）。

契约：
① 比较/逻辑表达式恒判 integral，不因操作数含指针而变 pointer；
② 真正 pointer→integral 赋值仍补 cast，且复合 RHS 必须整体加括号。
"""
import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(_ROOT, 'pipeline', 'gen', 'stages'))

from data import store            # noqa: E402
store.load()

import stage4_substitution as s4  # noqa: E402


class _Ctx(object):
    cls_name = ''
    is_free_function = True


class TestBoolCompareCast(unittest.TestCase):
    def test_compare_of_pointer_arith_not_cast(self):
        code = (
            "void f(char *v11, char *v12)\n{\n"
            "  bool v9 = 0;\n"
            "  v9 = v11 + 24 == v12;\n}\n"
        )
        out = s4.run(code, _Ctx())
        self.assertIn('v9 = v11 + 24 == v12;', out)
        self.assertNotIn('(bool)v11', out)

    def test_pointer_assigned_to_int_still_cast_with_parens(self):
        code = (
            "void f(char *v11)\n{\n"
            "  int v9 = 0;\n"
            "  v9 = v11 + 24;\n}\n"
        )
        out = s4.run(code, _Ctx())
        self.assertIn('v9 = (int)(v11 + 24);', out)

    def test_float_literal_arith_with_float_operand_gets_f_suffix(self):
        code = (
            "void f(float g)\n{\n"
            "  float r = 0;\n"
            "  r = 100.0 * g;\n"
            "  r = 100.0 + g;\n"
            "  r = 100.0 / g;\n"
            "  r = 100.0 - g;\n}\n"
        )
        out = s4.run(code, _Ctx())
        self.assertIn('100.0f * g', out)
        self.assertIn('100.0f + g', out)
        self.assertIn('100.0f / g', out)
        self.assertIn('100.0f - g', out)

    def test_float_literal_not_promoted_with_double_or_int_operand(self):
        code = (
            "void f(double d, int n)\n{\n"
            "  float r = 0;\n"
            "  r = 100.0 * d;\n"
            "  r = 100.0 * n;\n}\n"
        )
        out = s4.run(code, _Ctx())
        self.assertIn('100.0 * d', out)
        self.assertIn('100.0 * n', out)
        self.assertNotIn('100.0f', out)


if __name__ == '__main__':
    unittest.main()
