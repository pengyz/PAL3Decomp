import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_typed_fnptr_args


def test_typed_fnptr_args_casted():
    line = '  (*(void (**)(_BYTE *, int, int *, EquipUI *))(v6 + 16))(&this->m_EquipData.m_Dicker + 151, 161, &v38, this);'
    out = _fix_typed_fnptr_args(line)
    assert '((_BYTE *)(&this->m_EquipData.m_Dicker + 151)' in out
    assert ', (int)(161), (int *)(&v38), (EquipUI *)(this))' in out


def test_plain_pointer_call_untouched():
    code = '  ((void (*)(int))fn)(1);'
    assert _fix_typed_fnptr_args(code) == code
