"""#501 类成员方法签名唯一推导点（registry.method_signature）的单测。

覆盖三类：类成员（decomp 优先）、注解补位（decomp 空/无本类记录）、静态形（无 this）。
另锁 varargs（`...` 由 sm_text 承载）与「来源非法即抛」。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen'))

from registry import method_signature  # noqa: E402


def test_decomp_wins_for_class_member():
    dec = {'signature': 'int __thiscall UIPushButton::Update(int, int)'}
    ann = {'sig_model': {'return': 'BOOL', 'cc': 'thiscall',
                         'params': [{'type': 'int'}, {'type': 'int'}]}}
    assert method_signature('UIPushButton', 'Update', '0x00440dd0',
                            source='decomp', decomp_entry=dec, ann_entry=ann) == \
        'int __thiscall UIPushButton::Update(int, int)'


def test_empty_decomp_falls_back_to_annotation():
    dec = {'signature': ''}
    ann = {'sig_model': {'return': 'void', 'cc': 'thiscall', 'params': []}}
    assert method_signature('UIWnd', 'BringWindowToTop', '0x004d5950',
                            source='decomp', decomp_entry=dec, ann_entry=ann) == \
        'void __thiscall ()'


def test_annotation_source_never_borrows_foreign_decomp():
    # known_methods 可能指向别类 decomp（UIWnd::OnMessage@0x445D10 = CGameData 实现）
    dec = {'signature': 'int __thiscall CGameData::OnMessage(unsigned int)'}
    ann = {'sig_model': {'return': 'int', 'cc': 'thiscall', 'params': [{'type': 'unsigned int'}]}}
    assert method_signature('UIWnd', 'OnMessage', '0x00445d10',
                            source='annotation', decomp_entry=dec, ann_entry=ann) == \
        'int __thiscall (unsigned int)'


def test_static_form_keeps_cdecl_and_no_this():
    ann = {'sig_model': {'return': 'void', 'cc': 'cdecl', 'params': [{'type': 'tagRECT *'}]}}
    assert method_signature('UIWnd', 'SetRect_589c', '0x004d589c',
                            source='annotation', ann_entry=ann) == 'void __cdecl (tagRECT *)'


def test_varargs_rendered_by_sm_text():
    ann = {'sig_model': {'return': 'void', 'cc': 'cdecl',
                         'params': [{'type': 'char *'}], 'varargs': True}}
    assert method_signature('CEffMgr', 'Log', '0x004cded0',
                            source='annotation', ann_entry=ann) == 'void __cdecl (char *, ...)'


def test_unknown_source_raises():
    import pytest
    with pytest.raises(ValueError):
        method_signature('Cls', 'M', '0x401000', source='nope')
