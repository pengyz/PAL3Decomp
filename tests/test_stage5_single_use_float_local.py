"""Generic inline for Hex-Rays single-use float local temporaries."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_single_use_float_local  # noqa: E402


def _inlines_global_into_return():
    code = (
        "float RandLerpF(float fFrom, float fTo)\n"
        "{\n"
        "  float v3; // et1\n"
        "\n"
        "  if ( fFrom == fTo )\n"
        "    return fFrom;\n"
        "  v3 = g_fRandLerpScale;\n"
        "  return (double)(rand() % 10000 + 1) * (fTo - fFrom) * v3 + fFrom;\n"
        "}\n"
    )
    return _fix_single_use_float_local(
        code, {'g_fRandLerpScale': 'const volatile float'})


def test_inlines_const_volatile_global_into_return():
    out = _inlines_global_into_return()
    assert "float v3" not in out
    assert "v3 =" not in out
    assert "g_fRandLerpScale" in out


def test_inlines_const_volatile_global_into_call_argument():
    code = (
        "void f(CCBStage *this)\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = g_fPi;\n"
        "  this->CCBStage::ClearAniMsg(1, v2);\n"
        "}\n"
    )
    out = _fix_single_use_float_local(
        code, {'g_fPi': 'const volatile float'})
    assert "float v2" not in out
    assert "ClearAniMsg(1, g_fPi);" in out


def test_skips_multiple_uses_and_address_of():
    code = (
        "void f()\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = g_x;\n"
        "  g_a = v2 + v2;\n"
        "}\n"
        "void h()\n"
        "{\n"
        "  float v3; // et1\n"
        "  v3 = g_x;\n"
        "  g_p = &v3;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_x': 'const float'})
    assert "float v2" in out and "g_a = v2 + v2;" in out
    assert "float v3" in out and "g_p = &v3;" in out


def test_skips_second_use_later_in_same_function():
    code = (
        "void f()\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = g_x;\n"
        "  g_a = v2;\n"
        "  v2 = g_y;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_x': 'const float', 'g_y': 'const float'})
    assert "float v2" in out
    assert "v2 = g_x;" in out and "g_a = v2;" in out


def test_skips_cross_function_reuse():
    code = (
        "void f()\n"
        "{\n"
        "  float v2; // et1\n"
        "}\n"
        "void h()\n"
        "{\n"
        "  v2 = g_x;\n"
        "  g_a = v2;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_x': 'const float'})
    assert out == code


def test_skips_non_simple_rhs_and_non_float():
    code = (
        "void f()\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = foo(g_x);\n"
        "  g_a = v2;\n"
        "  int v4;\n"
        "  v4 = g_i;\n"
        "  g_b = v4;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_x': 'const float', 'g_i': 'int'})
    assert "float v2" in out
    assert "g_a = v2;" in out
    assert "int v4" in out
    assert "g_b = v4;" in out


def test_inlines_volatile_nonconst_single_use_float():
    code = (
        "void a()\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = g_vol;\n"
        "  g_a = v2;\n"
        "}\n"
        "void b()\n"
        "{\n"
        "  float v3; // et1\n"
        "  v3 = g_dbl;\n"
        "  g_a = (float)v3;\n"
        "}\n"
        "void c()\n"
        "{\n"
        "  float v4; // et1\n"
        "  v4 = this->m_f;\n"
        "  g_a = v4;\n"
        "}\n"
        "void d()\n"
        "{\n"
        "  float v5; // et1\n"
        "  v5 = arr[0];\n"
        "  g_a = v5;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {
        'g_vol': 'volatile float',
        'g_dbl': 'double',
    })
    assert "float v2" not in out
    assert "g_a = g_vol;" in out
    assert "float v3" in out and "g_a = (float)v3;" in out


def test_skips_self_referential_rhs():
    code = (
        "void f()\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = v2;\n"
        "  g_a = v2;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'v2': 'float'})
    assert out == code


def test_only_code_token_replaced_not_string_literal():
    code = (
        "void f()\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = g_x;\n"
        "  g_a = printf(\"v2\") + v2;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_x': 'const float'})
    assert "float v2" not in out
    assert 'printf("v2") + g_x;' in out


def test_skips_mutable_float_global():
    code = (
        "void f()\n"
        "{\n"
        "  float v2; // et1\n"
        "  v2 = g_mut;\n"
        "  g_a = foo() + v2;\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_mut': 'float'})
    assert out == code


def test_inlines_register_comment_declaration():
    code = (
        "void f(CCBStage *this)\n"
        "{\n"
        "  float v2; // ecx\n"
        "  v2 = g_fPi;\n"
        "  this->CCBStage::ClearAniMsg(1, v2);\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_fPi': 'const volatile float'})
    assert "float v2" not in out
    assert "ClearAniMsg(1, g_fPi);" in out


def test_inlines_indented_assignment_inside_if():
    code = (
        "void f(CCBStage *this)\n"
        "{\n"
        "  float v2; // ecx\n"
        "  if ( x )\n"
        "  {\n"
        "    v2 = g_fPi;\n"
        "    this->CCBStage::ClearAniMsg(1, v2);\n"
        "  }\n"
        "}\n"
    )
    out = _fix_single_use_float_local(code, {'g_fPi': 'const volatile float'})
    assert "float v2" not in out
    assert "ClearAniMsg(1, g_fPi);" in out
