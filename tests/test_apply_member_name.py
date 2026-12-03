"""#366：apply_annotations 缺 name 的成员注解必须给可读错误，不能裸 KeyError。

apply_annotations.py 顶层 import ida_*（只能在 IDA 内跑），测试用 AST 抽取
纯函数 `_ann_member_name` 的源码在本进程 exec，保证测的就是盘上实现。
"""
import ast
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = (REPO / 'pipeline' / 'ida' / 'apply_annotations.py').read_text(encoding='utf-8')


def _load():
    tree = ast.parse(SRC)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == '_ann_member_name':
            ns = {}
            exec(compile(ast.Module(body=[node], type_ignores=[]), 'apply_annotations.py', 'exec'), ns)
            return ns['_ann_member_name']
    raise AssertionError('_ann_member_name not found in apply_annotations.py')


def test_missing_name_raises_readable():
    fn = _load()
    try:
        fn({'type': 'int'}, 0x1C, 'CCBStage')
    except ValueError as e:
        msg = str(e)
        assert "class 'CCBStage'" in msg and "offset=0x1C" in msg and "missing 'name'" in msg
    else:
        raise AssertionError('expected ValueError')


def test_empty_name_raises_readable():
    fn = _load()
    try:
        fn({'name': ''}, 0x8, 'Foo')
    except ValueError as e:
        assert "missing 'name'" in str(e)
    else:
        raise AssertionError('expected ValueError')


def test_non_dict_raises_readable():
    fn = _load()
    try:
        fn(['x'], 0x4, 'Foo')
    except ValueError as e:
        assert "expected object" in str(e)
    else:
        raise AssertionError('expected ValueError')


def test_valid_name_returns():
    assert _load()({'name': 'm_nFoo'}, 0x0, 'Foo') == 'm_nFoo'
