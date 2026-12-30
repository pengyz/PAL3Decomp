"""C2664 named-call rules: 2 external Bink A-class casts + 1 accepted game pointer-sign exception."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen', 'stages'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
os.environ.pop('PAL3_DISABLE_444_C2664', None)
from stage5_fixup import _fix_c2664_named_calls as f


def test_binkopen_voidptr():
    assert '(void *)(a2)' in f('a1->m_hBink = (BINK *)BinkOpen(a2, a5);')


def test_binkcopy_to_buffer_voidptr():
    assert '(void *)(nVal)' in f('BinkCopyToBuffer(h, nVal, 0, 0, 0, 0, 0);')


def test_comparepointers_intptr():
    assert '(int *)(&x)' in f('ComparePointers(a, b, &x);')


def test_removed_rules_are_noops():
    for line in (
        '((PtrArray *)&g)->PtrArray::SetAt(nIndex, (int)v4);',
        '((RoleSystem *)&g)->RoleSystem::GetPosition(pOut[0].x, 0);',
        'x = BinkSetVolume(v, 0);',
        'LoadAudioFromFile(a, (int)v7, b);',
    ):
        assert f(line) == line


def test_already_cast_untouched():
    line = 'a1->m_hBink = (BINK *)BinkOpen((void *)(a2), a5);'
    assert f(line) == line


def test_env_off():
    os.environ['PAL3_DISABLE_444_C2664'] = '1'
    try:
        line = 'BinkOpen(a2, a5);'
        assert f(line) == line
    finally:
        os.environ.pop('PAL3_DISABLE_444_C2664', None)


def test_other_class_getposition_untouched():
    line = '((UIProgressBar *)this->m_pRoleStateGP[1])->UIProgressBar::GetPosition(5);'
    assert f(line) == line
