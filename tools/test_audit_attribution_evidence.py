"""#315：`audit_attribution_evidence.py` 的 `vtables` 形状兼容回归测试。

三种历史形态：list（当前）、dict（旧形）、缺失。断言都不崩且证据计数正确。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import audit_attribution_evidence as A  # noqa: E402


def _cls(vtables=None, methods=None):
    d = {'bases': [], 'methods': methods or {}}
    if vtables is not None:
        d['vtables'] = vtables
    return d


def test_vtables_list_shape():
    ida = {
        'UIWnd': _cls(vtables=[{'addr': '0x1000', 'slots': [{'addr': '0x1A'}, {'addr': '0x2A', 'from': 'UIWnd'}]}]),
        'CChild': _cls(vtables=[{'addr': '0x2000', 'slots': [{'addr': '0x3A'}]}]),
    }
    ev = A.vtable_evidence(ida)
    assert len(ev) == 3
    assert ev[0x1A] == [('UIWnd', 'UIWnd')]
    assert A.vtable_addr_to_class(ida)['0x1000'] == 'UIWnd'


def test_vtables_dict_old_shape():
    ida = {
        'UIWnd': _cls(vtables={'vt0': {'addr': '0x1000', 'slots': [{'addr': '0x1A'}]}}),
    }
    ev = A.vtable_evidence(ida)
    assert ev[0x1A] == [('UIWnd', 'UIWnd')]
    assert A.vtable_addr_to_class(ida)['0x1000'] == 'UIWnd'


def test_vtables_missing_and_list_entry():
    ida = {
        'NoVt': _cls(),
        'AsList': [{'addr': '0x3000', 'slots': [{'addr': '0x4A'}]}],
    }
    ev = A.vtable_evidence(ida)
    assert ev[0x4A] == [('AsList', 'AsList')]
    # 无证据时 reconcile 返回 no-evidence，不崩
    assert A.reconcile(0x999, 'NoVt', ida, ev)[0] == 'no-evidence'
