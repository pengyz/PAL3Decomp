"""#752：有 bases 无 base_size 的类，守卫不得静默丢弃基类。

apply_annotations.py 顶层 import ida_*（只能在 IDA 内跑），测试用 AST 抽取
纯函数 `_derive_base_size` / `_guard_base_class` 在本进程 exec。
"""
import ast
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = (REPO / 'pipeline' / 'ida' / 'apply_annotations.py').read_text(encoding='utf-8')


def _load(*names):
    tree = ast.parse(SRC)
    ns = {'os': os}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module(body=[node], type_ignores=[]), 'apply_annotations.py', 'exec'), ns)
    missing = [n for n in names if n not in ns]
    assert not missing, 'missing %s' % missing
    return [ns[n] for n in names]


def setup_function(_fn):
    os.environ.pop('PAL3_NO_BASE_SIZE_DERIVE', None)


def test_derive_from_annotation_binary_size():
    derive, _ = _load('_derive_base_size', '_guard_base_class')
    assert derive('UIWnd', {'UIWnd': {'binary_size': 68}}) == 68
    assert derive('UIWnd', {'UIWnd': {'pdb_size': 68}}) == 68


def test_derive_missing_returns_zero():
    derive, _ = _load('_derive_base_size', '_guard_base_class')
    assert derive('Nope', {}) == 0
    assert derive('X', {'X': {'binary_size': 0}}) == 0


def test_bases_kept_when_derivable():
    _, guard = _load('_derive_base_size', '_guard_base_class')
    cls, size, derived = guard('UIWnd', 0, {'UIWnd': {'binary_size': 68}})
    assert (cls, size, derived) == ('UIWnd', 68, True)


def test_bases_dropped_loudly_when_no_evidence():
    _, guard = _load('_derive_base_size', '_guard_base_class')
    cls, size, derived = guard('MysteryBase', 0, {})
    assert (cls, size, derived) == (None, 0, False)


def test_env_reverts_derivation():
    _, guard = _load('_derive_base_size', '_guard_base_class')
    os.environ['PAL3_NO_BASE_SIZE_DERIVE'] = '1'
    try:
        assert guard('UIWnd', 0, {'UIWnd': {'binary_size': 68}}) == (None, 0, False)
    finally:
        os.environ.pop('PAL3_NO_BASE_SIZE_DERIVE', None)


def test_explicit_base_size_untouched():
    _, guard = _load('_derive_base_size', '_guard_base_class')
    assert guard('UIWnd', 68, {}) == ('UIWnd', 68, False)
