import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from pipeline.gen.stages.stage5_fixup import fix_directinput_int_ptr_args as f


def test_create_device_intptr_arg():
    src = ('(*(int (__stdcall **)(IDirectInput8 *, int *, IDirectInputDevice8 **, _DWORD))'
           '(*(_DWORD *)this->m_lpDI + 12))(\n'
           '          this->m_lpDI,\n'
           '          dword_573810,\n'
           '          &this->m_lpDIDMouse,\n'
           '          0)')
    out = f(src)
    assert '(int *)dword_573810' in out


def test_device_method_intptr_arg():
    src = ('(*(void (__stdcall **)(IDirectInputDevice8 *, int *))(*(_DWORD *)*p_m_lpDIDMouse + 44))(\n'
           '      *p_m_lpDIDMouse,\n'
           '      dword_573C64);')
    assert '(int *)dword_573C64' in f(src)


def test_non_intptr_signature_untouched():
    src = '(*(void (__stdcall **)(IDirectInputDevice8 *, int, int))(*(_DWORD *)v7 + 52))(v7, hwnd, 6);'
    assert f(src) == src


def test_plain_dword_read_untouched():
    src = 'x = dword_573C64; y = (int)dword_573810;'
    assert f(src) == src
