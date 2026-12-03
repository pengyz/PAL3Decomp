"""C2440 '=' 族：Hex-Rays 丢隐式转换的赋值补 cast（#308）。

两族：
1. (void *)X → 接收方 Win32 指针 typedef（HWND 等）；
2. (int)X / int 局部 → 接收方指针（T *）。
纯类型层、字节中性；只按接收方声明类型决定 cast。
"""
import os
import sys
_GEN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _GEN)
sys.path.insert(0, os.path.join(_GEN, 'stages'))
os.environ.setdefault('PROJECT_ROOT', os.path.dirname(os.path.dirname(_GEN)))
from stage5_fixup import _build_var_types, _fix_line_implicit_conv_assign  # noqa: E402


def _fix(code):
    vt = _build_var_types(code, None)
    return '\n'.join(_fix_line_implicit_conv_assign(l, vt, None) for l in code.split('\n'))


def test_void_star_into_hwnd_typedef():
    code = '  HWND hgfxwnd;\n  hgfxwnd = (void *)g_DrvInfo.hgfxwnd;'
    out = _fix(code)
    assert 'hgfxwnd = (HWND)g_DrvInfo.hgfxwnd;' in out


def test_int_cast_into_pointer_local():
    code = '  Camera *v3;\n  CameraCtrl *v4;\n  v4 = (int)v3;'
    out = _fix(code)
    assert 'v4 = (CameraCtrl *)v3;' in out


def test_int_local_into_pointer_local():
    code = '  CameraCtrl *p;\n  int v;\n  p = v;'
    out = _fix(code)
    assert 'p = (CameraCtrl *)v;' in out


def test_int_into_int_untouched():
    code = '  int a;\n  long b;\n  b = (int)a;'
    out = _fix(code)
    assert 'b = (int)a;' in out


def test_non_typedef_value_untouched():
    code = '  unsigned int x;\n  x = (void *)y;'
    out = _fix(code)
    assert 'x = (void *)y;' in out
