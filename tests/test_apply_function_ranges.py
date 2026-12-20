"""Annotation `func_end` splits IDA-merged functions in apply_annotations.

apply_annotations.py imports ida_* (IDA-only); the pure helper is AST-extracted
here and exercised against a tiny in-memory IDA function table.
"""
import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = (REPO / 'pipeline' / 'ida' / 'apply_annotations.py').read_text(encoding='utf-8')


def _load():
    tree = ast.parse(SRC)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == '_apply_function_ranges':
            ns = {}
            exec(compile(ast.Module(body=[node], type_ignores=[]), 'apply_annotations.py', 'exec'), ns)
            return ns['_apply_function_ranges']
    raise AssertionError('_apply_function_ranges not found in apply_annotations.py')


class Func:
    def __init__(self, start, end):
        self.start_ea = start
        self.end_ea = end


class FakeFuncs:
    def __init__(self, funcs):
        self.funcs = [Func(a, b) for a, b in funcs]
        self.calls = []

    def get_func(self, ea):
        for f in self.funcs:
            if f.start_ea <= ea < f.end_ea:
                return f
        return None

    def set_func_end(self, start, end):
        self.calls.append(('set', start, end))
        for f in self.funcs:
            if f.start_ea == start:
                f.end_ea = end
                return True
        return False

    def add_func(self, start, end):
        self.calls.append(('add', start, end))
        if self.get_func(start) is not None:
            return False
        self.funcs.append(Func(start, end))
        return True

    def pairs(self):
        return sorted((f.start_ea, f.end_ea) for f in self.funcs)


def _run(annotations, funcs):
    log = []
    fn = _load()
    ida = FakeFuncs(funcs)
    applied = fn(annotations, ida, log.append)
    return applied, ida.pairs(), log


def test_nested_thunk_ranges_split_parent_in_descending_order():
    ann = {
        '0x0053f560': {'name': 'ClearGlobalVars', 'func_end': '0x0053f56a'},
        '0x0053f570': {'name': 'RegisterTextureLibDestructor', 'func_end': '0x0053f57c'},
        '0x0053f580': {'name': 'DestroyTextureLibData', 'func_end': '0x0053f58a'},
        '0x0053f590': {'name': 'TextureLib', 'func_end': '0x0053f5b9'},
    }
    applied, pairs, log = _run(ann, [(0x53f560, 0x53f5ba), (0x53f550, 0x53f55a)])
    assert applied == 4
    assert pairs == [
        (0x53f550, 0x53f55a),
        (0x53f560, 0x53f56a),
        (0x53f570, 0x53f57c),
        (0x53f580, 0x53f58a),
        (0x53f590, 0x53f5b9),
    ]
    assert any('Function ranges applied: 4' in line for line in log)


def test_existing_function_end_can_shrink_or_grow():
    applied, pairs, _ = _run(
        {'0x401000': {'name': 'A', 'func_end': '0x401080'}},
        [(0x401000, 0x401100)],
    )
    assert applied == 1 and pairs == [(0x401000, 0x401080)]


def test_missing_function_is_created_with_declared_range():
    applied, pairs, _ = _run(
        {'0x402000': {'name': 'B', 'func_end': '0x402014'}},
        [(0x401000, 0x401020)],
    )
    assert applied == 1 and pairs == [(0x401000, 0x401020), (0x402000, 0x402014)]


def test_invalid_or_out_of_container_range_raises():
    fn = _load()
    for ann, funcs in [
        ({'0x401000': {'name': 'A', 'func_end': 'bad'}}, [(0x401000, 0x401020)]),
        ({'0x401000': {'name': 'A', 'func_end': '0x401000'}}, [(0x401000, 0x401020)]),
        ({'0x401010': {'name': 'A', 'func_end': '0x401030'}}, [(0x401000, 0x401020)]),
    ]:
        try:
            fn(ann, FakeFuncs(funcs), lambda _m: None)
        except (ValueError, RuntimeError):
            pass
        else:
            raise AssertionError('expected range validation error')


def test_no_func_end_is_a_noop():
    applied, pairs, log = _run(
        {'0x401000': {'name': 'A'}},
        [(0x401000, 0x401020)],
    )
    assert applied == 0 and pairs == [(0x401000, 0x401020)] and not log
