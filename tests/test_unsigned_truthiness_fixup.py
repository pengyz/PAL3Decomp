#!/usr/bin/env python3
"""Stage5 unsigned-truthiness fixups for candidate A (binary jbe evidence)."""
import importlib.util
import os
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location('stage5_unsigned_under_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)


def _ctx(cls_name, method_name):
    return SimpleNamespace(cls_name=cls_name, method_name=method_name,
                           is_free_function=False)


def test_storeparam_only_outer_truthiness():
    code = '''  result = (unsigned long)(nVal2);
  if ( nVal2 )
  {
    if ( result )
      break;
  }
'''
    out = s5._fix_unsigned_truthiness(code, _ctx('Actor', 'StoreParam'))
    assert 'if ( (unsigned int)nVal2 > 0 )' in out
    assert 'if ( result )' in out
    assert 'if ( nVal2 )' not in out


def test_setvideoregions_unsigned_loop():
    code = '  for ( i = (unsigned long)(nVal); i; --i )\n  {\n'
    out = s5._fix_unsigned_truthiness(code, _ctx('Actor', 'SetVideoRegions'))
    assert 'i > 0; --i' in out


def test_copyifvalid_and_audiofadeout():
    assert ('if ( (unsigned int)pszBuf2 > 0 )' in
            s5._fix_unsigned_truthiness('  if ( pszBuf2 )\n', _ctx('Actor', 'CopyIfValid')))
    src = '  if ( this->m_Cpk.m_dwAllocGranularity )\n'
    out = s5._fix_unsigned_truthiness(src, _ctx('gbBinkVideo', 'AudioFadeOut'))
    assert 'if ( (unsigned int)this->m_Cpk.m_dwAllocGranularity > 0 )' in out


def test_handle_magic_command_all_seven_conditions():
    code = '''      if ( !HIBYTE(g_nMagicSlotCountA) )
        goto LABEL_16;
      if ( !(_BYTE)g_nMagicSlotCountB )
        goto LABEL_16;
      if ( !BYTE1(g_nMagicSlotCountA) )
        goto LABEL_16;
      if ( !BYTE2(g_nMagicSlotCountA) )
        goto LABEL_16;
      if ( !BYTE1(g_nMagicSlotCountB) )
        goto LABEL_16;
      if ( !HIBYTE(g_nMagicSlotCountB) )
        goto LABEL_16;
      if ( !BYTE2(g_nMagicSlotCountB) )
        goto LABEL_16;
'''
    out = s5._fix_unsigned_truthiness(code, _ctx('CCBSystem', 'HandleMagicCommand'))
    assert out.count('(unsigned char)') == 7
    assert '(unsigned char)((_BYTE)g_nMagicSlotCountB) <= 0' in out
    assert '!HIBYTE' not in out and '!BYTE1' not in out and '!BYTE2' not in out


def test_other_functions_untouched():
    code = '  if ( nVal2 )\n  if ( pszBuf2 )\n  for ( i = (unsigned long)(nVal); i; --i )\n'
    for ctx in (_ctx('Actor', 'SomeOtherFunction'), _ctx('gbBinkVideo', 'LogMessage'),
                SimpleNamespace(cls_name='', method_name='x', is_free_function=True)):
        assert s5._fix_unsigned_truthiness(code, ctx) == code

def test_handle_magic_regex_not_applied_to_other_ccbsystem_methods():
    code = '  if ( !HIBYTE(g_nMagicSlotCountA) )\n    return 0;\n'
    assert s5._fix_unsigned_truthiness(code, _ctx('CCBSystem', 'OtherMethod')) == code


def test_none_ctx_and_free_function_untouched():
    code = '  if ( nVal2 )\n'
    assert s5._fix_unsigned_truthiness(code, None) == code
    free = SimpleNamespace(cls_name='Actor', method_name='StoreParam',
                           is_free_function=True)
    assert s5._fix_unsigned_truthiness(code, free) == code

