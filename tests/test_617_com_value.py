import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'pipeline/gen'))
from stages.stage5_fixup import _fix_617_com_value_locals


def test_value_local_to_byte_and_deref():
    s = '''  IDirectInputDevice8 v9; // al
  v9 = m_lpDIDKeyboard[-1];
  if ( !*(_BYTE *)&v9 || v9 == 0xFF )
    *v8 = (IDirectInputDevice8)(*(_BYTE *)&v9 - 1);
'''
    out = _fix_617_com_value_locals(s)
    assert 'unsigned char v9;' in out
    assert 'v9 = *((unsigned char *)m_lpDIDKeyboard - 1);' in out
    assert '!v9' in out and '*(_BYTE *)&v9' not in out
    assert '*(unsigned char *)v8 = v9 - 1;' in out


def test_env_switch(monkeypatch):
    monkeypatch.setenv('PAL3_DISABLE_617_COMVAL', '1')
    s = '  IDirectInputDevice8 v9;\n'
    assert _fix_617_com_value_locals(s) == s


def test_byte_pointer_arithmetic_in_poll_input_state():
    s = """  _DWORD *v2; // esi
  IDirectInputDevice8 v9; // al
  v4 = (size_t)&v2[2];
  if ( (int)&v2[2] < 0 )
    v4 = 0;
  v8 = (IDirectInputDevice8 *)(m_lpDIDKeyboard - 1);
  v9 = m_lpDIDKeyboard[-1];
  this->m_lpDIDKeyboard = ((IDirectInputDevice8 *)((IDirectInputDevice8 *)keya + 1));
  ((int *)v2)[(_DWORD)v11] = 0;
"""
    out = _fix_617_com_value_locals(s)
    assert "v4 = (size_t)((char *)v2 + 2);" in out
    assert "if ( (int)((char *)v2 + 2) < 0 )" in out
    assert "v8 = (IDirectInputDevice8 *)((char *)m_lpDIDKeyboard - 1);" in out
    assert "v9 = *((unsigned char *)m_lpDIDKeyboard - 1);" in out
    assert "this->m_lpDIDKeyboard = ((IDirectInputDevice8 *)((char *)keya + 1));" in out
    assert "*((unsigned char *)v2 + (unsigned int)v11) = 0;" in out
