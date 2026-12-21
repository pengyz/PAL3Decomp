import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_618_free_artifacts


def test_hook_callback_restores_real_keyboard_hookproc():
    src = '  hhk = SetWindowsHookExA(13, fn, hInstance, 0);\n'
    out = _fix_618_free_artifacts(src)
    assert 'SetWindowsHookExA(13, 0' not in out
    assert 'SetWindowsHookExA(13, KbdHookProc, hInstance, 0);' in out


def test_hook_callback_is_not_null_for_other_windows_form():
    src = '  SetWindowsHookExA(13, fn, hInst, 0);\n'
    out = _fix_618_free_artifacts(src)
    assert 'SetWindowsHookExA(13, 0' not in out
    assert 'SetWindowsHookExA(13, KbdHookProc,' in out


def test_nearby_address_name_is_kept_verbatim():
    src = '  nearby_4EC480(pData);\n'
    out = _fix_618_free_artifacts(src)
    assert out == src
    assert '(*(void (__cdecl *)(...))0x' not in out


def test_crt_sub_address_name_is_kept_verbatim():
    src = '  crt_sub_00540070(nCount);\n'
    out = _fix_618_free_artifacts(src)
    assert out == src
    assert '(*(void (__cdecl *)(...))0x' not in out


def test_atexit_singleton_thunk_is_kept_verbatim():
    src = '  atexit(SingletonThunk_0054ABCD);\n'
    out = _fix_618_free_artifacts(src)
    assert out == src
    assert '(void (__cdecl *)(void))0x' not in out


def test_vfilesystem_auto_pseudo_method_is_kept_verbatim():
    src = '  (((VFileSystem *)&g_RoleSystemInstance))->VFileSystem::_auto_4221d0(pszSceneName, pszDesc);\n'
    out = _fix_618_free_artifacts(src)
    assert out == src
    assert '0x004221D0' not in out
    assert '(*(void (__cdecl *)(...))0x' not in out


def test_evidence_based_concrete_fixes_are_preserved():
    src = (
        '  p = (void *)(g_pScriptObjArray);\n'
        '  q = (PAL3 *)g_CurrentTime;\n'
        '  hhk = SetWindowsHookExA(13, fn, hInstance, 0);\n'
    )
    out = _fix_618_free_artifacts(src)
    assert '(void **)(g_pScriptObjArray)' in out
    assert '(PAL3 *)(unsigned long)(g_CurrentTime)' in out
    assert 'SetWindowsHookExA(13, KbdHookProc, hInstance, 0);' in out
