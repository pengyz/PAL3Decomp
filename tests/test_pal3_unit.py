"""#488 PAL3.cpp 生成端四类窄形态单测。"""
import sys
sys.path.insert(0, 'pipeline/gen')
from stages.stage5_fixup import fix_pal3_unit_families as f

def test_coerce_float_arg_via_ulong():
    src = "  COERCE_VOID_THISCALL_DWORD_DWORD_(g_pCameraCtrl->m_pCamera->fov)(g_pCameraCtrl, 1);\n"
    out = f(src)
    assert "((void (__thiscall *)(void *, int))(unsigned long)(g_pCameraCtrl->m_pCamera->fov))(g_pCameraCtrl, 1)" in out

def test_wndproc_assignment_cast():
    assert "lpfnWndProc = (WNDPROC)WinProc;" in f("  WndClass.lpfnWndProc = WinProc;\n")

def test_hgfxwnd_hwnd_cast():
    assert "hgfxwnd = (HWND)Window;" in f("  g_DrvInfo.hgfxwnd = (unsigned int)Window;\n")

def test_int_times_charptr_uses_int_cast():
    src = "  char * pNewBuffer;\n  cap = (int)pSceneName + 12 * pNewBuffer;\n"
    assert "12 * (int)pNewBuffer" in f(src)

def test_already_cast_arg_untouched():
    src = "  ((void (__thiscall *)(void *, int))(unsigned long)(x))(a, 1);\n"
    assert f(src) == src
