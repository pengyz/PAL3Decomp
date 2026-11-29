"""R15 单测：`_fix_c2440_casts` 的 `*(ptr - N)` 右值形态（C2DSpark L421/L422）。

背景（2026-11-29 #100）：Hex-Rays 输出 `LODWORD(this->m_Quad.sx) = *(p_pTexture5 - 8);`，
其中 `p_pTexture5` 声明为 `gbTexture **`，`*(p - 8)` 结果是指针。旧判别器只认
`*ident` 与 `*(T **)expr` 两形，括号+位移落到 False ⇒ 不补 (unsigned long) ⇒ C2440。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))

from pipeline.gen.stages.stage5_fixup import _fix_c2440_casts  # noqa: E402


def _run(src):
    return _fix_c2440_casts(src, None)


def test_double_ptr_minus_const_rhs_gets_cast():
    src = (
        "  gbTexture **p_pTexture5;\n"
        "  gbTexture *result;\n"
        "  LODWORD(this->m_Quad.sx) = *(p_pTexture5 - 8);\n"
    )
    out = _run(src)
    assert "(unsigned long)*(p_pTexture5 - 8)" in out, out


def test_double_ptr_plus_const_rhs_gets_cast():
    src = (
        "  gbTexture **p;\n"
        "  LODWORD(this->m_Quad.sy) = *(p + 7);\n"
    )
    out = _run(src)
    assert "(unsigned long)*(p + 7)" in out, out


def test_single_ptr_arith_rhs_exempt():
    """单星解引用结果是值，不是指针 —— 不得补铸。"""
    src = (
        "  gbTexture *p;\n"
        "  LODWORD(this->m_Quad.sx) = *(p - 8);\n"
    )
    out = _run(src)
    assert out.count("(unsigned long)") == 0, out
