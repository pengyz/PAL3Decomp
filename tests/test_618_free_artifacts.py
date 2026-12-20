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
