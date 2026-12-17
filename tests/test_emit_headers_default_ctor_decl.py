"""#639 默认 ctor 声明判据：基类可默认构造性递归判定（2026-12-17）。

修复 ??0MUIDialog@@QAE@XZ：UIDialog 无 ctor 注解但有隐式默认 ctor，
旧判据把「无 ctor 注解」当成「无默认 ctor」，误补 MUIDialog(); 声明。
"""
import sys

sys.path.insert(0, 'pipeline/gen/stages')
sys.path.insert(0, 'pipeline/gen')

import emit_headers as eh


class _FakeAnn:
    def __init__(self, entries):
        self.entries = entries

    def struct_by_class(self, name):
        return self.entries.get(name)


def _setup(monkeypatch, entries, skipped=()):
    fake = _FakeAnn(entries)
    monkeypatch.setattr(eh, '_annview', fake)
    monkeypatch.setattr(eh, 'should_skip_class', lambda n: n in set(skipped))


def _struct(bases=(), methods=None):
    return {
        'bases': [{'name': b, 'offset': 0} for b in bases],
        'methods': methods or {},
    }


def _ctor(name, params):
    return {'name': name, 'sig_model': {'return': 'void', 'cc': 'thiscall',
                                        'params': params, 'varargs': False}}


def test_implicit_default_ctor_base_does_not_declare(monkeypatch):
    # UIWnd 有默认 ctor 注解；UIDialog 无 ctor 注解 ⇒ 隐式默认 ctor 可用
    # ⇒ MUIDialog 不应补声明（MUIDialog 自身也无 ctor 注解）
    _setup(monkeypatch, {
        'UIWnd': _struct(methods={'0x1': _ctor('UIWnd', [])}),
        'UIDialog': _struct(['UIWnd'], methods={'0x2': {'name': 'Init'}}),
        'MUIDialog': _struct(['UIDialog'], methods={'0x3': {'name': 'InvokeCallback'}}),
    })
    assert eh._needs_default_ctor_decl('MUIDialog', ['UIDialog']) is False
    assert eh._needs_default_ctor_decl('UINote', ['UIDialog']) is False


def test_sdk_base_without_default_ctor_still_declares(monkeypatch):
    # gbCamera 是手写 SDK 头（should_skip_class 命中）⇒ 保守判不可默认构造
    _setup(monkeypatch, {
        'gbCamera': _struct(methods={'0x1': _ctor('gbCamera', [{'type': 'gbGfxManager *'}])}),
        'RoleCamera': _struct(['gbCamera'], methods={}),
    }, skipped=('gbCamera',))
    assert eh._needs_default_ctor_decl('RoleCamera', ['gbCamera']) is True


def test_base_with_param_ctor_only_is_not_default_constructible(monkeypatch):
    _setup(monkeypatch, {
        'Base': _struct(methods={'0x1': _ctor('Base', [{'type': 'int'}])}),
        'Derived': _struct(['Base'], methods={}),
    })
    assert eh._needs_default_ctor_decl('Derived', ['Base']) is True


def test_root_base_without_ctor_annotation_is_default_constructible(monkeypatch):
    _setup(monkeypatch, {
        'Root': _struct(methods={'0x1': {'name': 'Update'}}),
        'Child': _struct(['Root'], methods={}),
    })
    assert eh._needs_default_ctor_decl('Child', ['Root']) is False


def test_class_with_own_ctor_annotation_never_declared(monkeypatch):
    _setup(monkeypatch, {
        'Root': _struct(methods={'0x1': _ctor('Root', [])}),
        'Cls': _struct(['Root'], methods={'0x2': _ctor('Cls', [])}),
    })
    assert eh._needs_default_ctor_decl('Cls', ['Root']) is False
