import sys
sys.path.insert(0, 'pipeline/gen/stages')
sys.path.insert(0, 'pipeline/gen')
import stage5_fixup as sf


def test_bool_final_comparison_rewritten():
    code = 'bool C::f(int x)\n{\n  int v;\n  return v == 2;\n}\n'
    out = sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)')
    assert 'if (v == 2) return 1; return 0;' in out


def test_bool_noncomparison_untouched():
    code = 'bool C::f(int x)\n{\n  return x;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code


def test_bool_logical_untouched():
    code = 'bool C::f(int x)\n{\n  return x != 0 && x < 3;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code


def test_int_return_untouched():
    code = 'int C::f(int x)\n{\n  return x == 2;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'int __thiscall C::f(int)') == code


def test_bool_nested_block_untouched():
    code = 'bool C::f(int x)\n{\n  if (x) {\n    return x == 2;\n  }\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code


def test_bool_comments_strings_untouched():
    code = ('bool C::f(const char *s)\n{\n'
            '  // return x == 2;\n'
            '  const char *t = "return x == 2;";\n'
            '  return t == s;\n}\n')
    out = sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(const char *)')
    assert '// return x == 2;' in out
    assert '"return x == 2;"' in out
    assert 'if (t == s) return 1; return 0;' in out


def test_bool_unbraced_if_controlled_return_untouched():
    code = 'bool C::f(int x)\n{\n  if (x)\n    return x == 2;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code


def test_randbool_modulo_untouched():
    code = 'bool RandBool()\n{\n  return rand() % 2 != 0;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __cdecl RandBool(void)') == code


def test_bool_pointer_return_untouched():
    code = 'bool *C::f(int x)\n{\n  return x == 2;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool * __thiscall C::f(int)') == code


def test_multiline_unbraced_if_untouched():
    code = 'bool C::f(int x, int y)\n{\n  if (x &&\n      y)\n    return x == 2;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int,int)') == code


def test_template_and_shift_not_comparisons():
    code = 'bool C::f(int x)\n{\n  return Foo<int>::bar(x >> 2);\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code


def test_bitwise_and_ampersand_is_not_address_of():
    code = 'bool f(int x)\n{\n  return (x & 1) == 1;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code


def test_bitwise_not_is_skipped():
    code = 'bool f(int x)\n{\n  return (~x) == 0;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code


def test_address_of_in_comparison_is_rewritten():
    code = 'bool f(int *p)\n{\n  return p == &x;\n}\n'
    assert 'if (p == &x) return 1; return 0;' in sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)')


def test_comment_between_return_and_expr_is_not_dropped():
    code = 'bool f(int x)\n{\n  return /* keep */ x == 2;\n}\n'
    assert sf._fix_bool_cmp_return(code, 'bool __thiscall C::f(int)') == code

def test_cast_address_of_comparison_is_rewritten():
    code = "bool f(int n)\n{\n  return *((int *)((char *)&g_pGDB + n)) == 2;\n}\n"
    out = sf._fix_bool_cmp_return(code, "bool (__thiscall PAL_GDB::*)(int)")
    assert "if (" in out and "return 1; return 0;" in out


def test_binary_amp_comparison_skipped():
    code = "bool f(int x) { return (x & 1) == 1; }"
    out = sf._fix_bool_cmp_return(code, "bool (__thiscall C::*)(int)")
    assert out == code
