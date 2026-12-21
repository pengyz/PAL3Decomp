"""#637: fail_own 单元收敛的四条通用修（C2094/C4716/C2065/C2109）。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen' / 'stages'))

import stage5_fixup as s5  # noqa: E402


def test_asm_operand_decls():
    code = ('int f(int a)\n{\n  __asm { fld [esp+0x104+arg_C] fdiv dword_D8BEC4 }\n'
            '  return a;\n}\n')
    out = s5._fix_637_asm_operand_decls(code)
    # IDA stack symbol arg_C is folded into the numeric displacement, not a global.
    assert 'static int arg_C;' not in out
    assert '[esp+0x114]' in out
    assert 'arg_C' not in out
    # dword_D8BEC4 is registered in the global registry; emit extern rather than static.
    assert 'extern int dword_D8BEC4;' in out
    assert s5._fix_637_asm_operand_decls('int g(){ return 1; }\n') == 'int g(){ return 1; }\n'


def test_jumpout_return_nonvoid():
    # RETIRED (ev_0468): fail-closed — never synthesize a return for a JUMPOUT
    # body; the unresolved target must surface at compile/link instead.
    code = ('scGlobalUserVar *GetGlobalUserVar(char *a1)\n{\n'
            '  JUMPOUT(0x4A1A80);\n}\n')
    out = s5._fix_637_jumpout_return(code)
    assert out == code
    assert 'return 0;' not in out
    assert 'JUMPOUT(0x4A1A80);' in out
    void_code = 'void f()\n{\n  JUMPOUT(0x1);\n}\n'
    assert s5._fix_637_jumpout_return(void_code) == void_code


def test_unknown_libname_not_declared():
    code = 'void g(){ unknown_libname_525((int)this); }\n'
    out = s5._fix_637_unknown_libname(code)
    assert out == code
    assert 'extern "C" void unknown_libname_' not in out
    assert s5._fix_637_unknown_libname('int x;\n') == 'int x;\n'


def test_member_zero_subscript_scalar_only():
    assert s5._637_cls_member_decl('UIGameFrm', 'm_bSceneLoaded') == ('char', False)
    out = s5._fix_637_member_zero_subscript(
        'return g_gamefrm.m_bSceneLoaded[0] || (char *)g_CCBEditorInst.m_dwTrickID[361];\n')
    assert 'm_bSceneLoaded ||' in out
    assert 'm_dwTrickID[361]' in out
    # 数组成员 [0] 不剥
    arr = s5._fix_637_member_zero_subscript('x = g_CCBEditorInst.m_dwTrickID[0];\n')
    assert 'm_dwTrickID[0]' in arr
