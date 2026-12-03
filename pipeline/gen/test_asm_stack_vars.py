"""C2094 回归：__asm 块内 IDA 栈变量名 var_NN → 数值 -0xNN。"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stages.stage5_fixup import _bake_asm_stack_vars


def test_var_baked_to_negative_offset():
    src = "__asm { fld [esp+0x1C+var_18]; fstp [esp+0x1C+var_18+4]; }"
    out = _bake_asm_stack_vars(src)
    assert "var_18" not in out
    assert "[esp+0x1C-0x18]" in out
    assert "[esp+0x1C-0x18+4]" in out


def test_outside_asm_untouched():
    src = "int var_18 = 1;\nvoid f(){ var_18 = 2; }"
    assert _bake_asm_stack_vars(src) == src


def test_multiple_blocks():
    src = "__asm { fld [ebp+var_4] }\nint x;\n__asm { fstp [ebp+var_C] }"
    out = _bake_asm_stack_vars(src)
    assert "[ebp-0x4]" in out and "[ebp-0xC]" in out


def test_float_constant_gets_definition():
    from stages import stage5_fixup as F
    F._ASM_FLOAT_DEFS.clear()
    code = F._fix_asm_float_constants("__asm { fadd ds:1.0f }")
    code = F._emit_asm_float_defs(code)
    assert "static const float _flt_1_0 = 1.0" in code
    assert "dword ptr [_flt_1_0]" in code
    assert "ds:" not in code
