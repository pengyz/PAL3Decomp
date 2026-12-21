"""C2440 'type cast' 成员函数指针族（#312）：pmf→整数只走 union 取位。

合法形 `_PmfToInt<T>`（union 取位，MSVC6 允许）；判定只看「目标是整数、
表达式是成员函数指针」这个类型事实，不看函数名/单元名。
"""
import os
import sys

_GEN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _GEN)
sys.path.insert(0, os.path.join(_GEN, 'stages'))
os.environ.setdefault('PROJECT_ROOT', os.path.dirname(os.path.dirname(_GEN)))
from stage5_fixup import (
    _fix_line_pmf_int_cast, _fix_line_addr_of_member_call, _fix_c2440_casts,
    _fix_sret_this_pmf_calls,
)  # noqa: E402


def _one(line, vt=None):
    return _fix_line_pmf_int_cast(line, vt or {}, None)


def test_pmf_address_to_ulong():
    line = 'if ( v9 == (unsigned long)&CCBStage::ProcFiveLienupFadeOut'
    out = _one(line)
    assert '_PmfToInt(&CCBStage::ProcFiveLienupFadeOut)' in out
    assert '(unsigned long)&' not in out


def test_fnptr_cast_then_ulong():
    line = 'v21 = (unsigned long)(unsigned int (*)(CCBStage *, int))CCBStage::ProcUseRecoverItem;'
    out = _one(line)
    assert '_PmfToInt(&CCBStage::ProcUseRecoverItem)' in out
    assert '(*)(CCBStage' not in out


def test_pmf_var_to_char():
    vt = {'v5': 'int (__thiscall CCBStage::* )(int)'}
    line = 'return (char)v5;'
    out = _one(line, vt)
    assert out == 'return *((char *)&v5);'


def test_pmf_lobyte_lhs():
    vt = {'v5': 'int (__thiscall CCBStage::* )(int)'}
    line = 'LOBYTE(v5) = (((CCBStage *)((char *)this))->*v5)(a2);'
    out = _one(line, vt)
    assert out.startswith('*((unsigned char *)&v5) =')


def test_plain_address_untouched():
    line = 'aSceneData[0] = (unsigned long)&pszRoleDir;'
    assert _one(line) == line


def test_helper_not_injected_per_tu():
    # helper 由 emit_headers 统一发到 globals.h（全局一份），TU 内不重复定义
    code = ('#include "globals.h"\n'
            'void f(){ if ( v9 == (unsigned long)&CCBStage::ProcFiveLienupFadeIn ) {} }\n'
            'void g(){ if ( v9 == (unsigned long)&CCBStage::ProcUseRecoverItem ) {} }\n')
    out = _fix_c2440_casts(code, None)
    assert 'static unsigned long _PmfToInt' not in out
    assert out.count('_PmfToInt(&CCBStage::ProcFiveLienupFadeIn)') == 1
    assert out.count('_PmfToInt(&CCBStage::ProcUseRecoverItem)') == 1


if __name__ == '__main__':
    import pytest
    raise SystemExit(pytest.main([__file__, '-q']))


def test_member_call_not_split_into_identifier():
    # 回归：`\w+` 曾回退到标识符中间，把 `X::GetInstance()` 退成 `X::GetInstanc`，
    # 产出 `_PmfToInt(&X::GetInstanc)e()`（PAL3.cpp C2039 'GetInstanc'）。
    line = 'LOBYTE(v9) = (unsigned long)&gbBinkVideo::GetInstance()->m_fontcolor.Color;'
    out = _one(line)
    # 本规则不再改写「成员函数调用」形态（它返回对象/指针，不是 pmf 地址），
    # 但**绝不能**把标识符截成 `X::GetInstanc` 再拼接。
    assert 'GetInstanc)' not in out
    assert 'e()' in out

def test_addr_of_member_call_retired_keeps_input():
    """Retired rule must preserve speculative ambiguous member-address
    expressions verbatim instead of rewriting them heuristically."""
    lines = [
        'LOBYTE(v9) = (unsigned long)&gbBinkVideo::GetInstance()->m_fontcolor.Color;',
        'v9 = &PAL3::GetInstance().m_fontcolor.Color;',
        'aSceneData[0] = (unsigned long)&pszRoleDir;',
        'LOBYTE(v9) = (unsigned long)gbBinkVideo::GetInstance()->m_fontcolor.Color;',
    ]
    for line in lines:
        assert _fix_line_addr_of_member_call(line) == line


def test_sret_getcenter_to_member_call():
    code = (
        '  *(gbVec3D *)a2 = *((gbVec3D *(*)(gbVec3D *,  gbOBBox *))'
        '_PmfToInt(gbOBBox::GetCenter))(\n'
        '                      WorldPos,\n'
        '                      (gbOBBox *)&v5);\n'
    )
    out = _fix_sret_this_pmf_calls(code)
    assert '_PmfToInt' not in out
    assert out.strip() == '*(gbVec3D *)a2 = ((gbOBBox *)WorldPos)->gbOBBox::GetCenter();'


def test_sret_operator_minus_to_member_call():
    code = (
        '    v46 = ((gbVec3D *(*)(gbVec3D *,  gbVec3D *))'
        '_PmfToInt(&gbVec3D::operator-))(\n'
        '            (gbVec3D *)&this->m_pfather,\n'
        '            ((gbVec3D *)&nVal));\n'
    )
    out = _fix_sret_this_pmf_calls(code)
    assert '_PmfToInt' not in out
    assert 'v46 = (gbVec3D *)&nVal;' in out
    assert '*((gbVec3D *)&nVal)' not in out
    assert '*(gbVec3D *)&nVal = ((gbVec3D *)(&this->m_pfather))->gbVec3D::operator-();' in out


def test_other_pmf_calls_untouched():
    line = 'v1 = ((gbVec3D *(*)(gbVec3D *, gbVec3D *))_PmfToInt(&gbVec3D::operator+))(a, b);'
    assert _fix_sret_this_pmf_calls(line) == line
