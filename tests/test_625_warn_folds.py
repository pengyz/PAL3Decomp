"""#625 N30 / OVERLAP-VIEW 折叠单测：一行不丢计数。"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'pipeline'))
import check_annotations as ca  # noqa: E402


def _write_globals(tmp, entries):
    d = tmp / 'data' / 'annotations'
    d.mkdir(parents=True)
    (d / 'globals.json').write_text(json.dumps(entries), encoding='utf-8')
    return str(tmp)


def test_n30_four_classes_fold_to_one_line(tmp_path):
    g = {
        '0x1000': {'name': 'g_big', 'type': 'char[64]'},
        '0x1004': {'name': 'g_decl', 'type': 'int', 'declaration_only': True},
        '0x1010': {'name': 's_holder', 'type': 'tagHolder'},
        '0x1014': {'name': 'g_inner', 'type': 'int'},
        '0x1020': {'name': 'byte_A020', 'type': 'int'},
        '0x1021': {'name': 'byte_A021', 'type': 'int'},
        '0x1030': {'name': 'g_arr', 'type': 'int[4]'},
        '0x1034': {'name': 'g_elem', 'type': 'int'},
    }
    root = _write_globals(tmp_path, g)
    (tmp_path / 'data' / 'annotations' / 'structs').mkdir(parents=True)
    (tmp_path / 'data' / 'annotations' / 'structs' / 'tagHolder.json').write_text(
        json.dumps({'binary_size': 8}), encoding='utf-8')
    errors, warnings = ca.n30_global_overlap_checks(root)
    assert errors == []
    assert len(warnings) == 1
    assert '4 类' in warnings[0]
    for k in ('无定义', '容器视图', '占位伪对象', '元素视图'):
        assert k in warnings[0]


def test_overlap_view_fold_keeps_count():
    out = ca.fold_overlap_view_warnings(['OVERLAP-VIEW: a', 'OVERLAP-VIEW: b'])
    assert len(out) == 1 and '2 条' in out[0]


def test_overlap_view_fold_empty():
    assert ca.fold_overlap_view_warnings([]) == []


def test_double_defined_still_hard_error(tmp_path):
    """折叠只动 warnings；双定义仍是 errors（0 new 不增的硬门禁不放松）。"""
    g = {
        '0x2000': {'name': 'g_a', 'type': 'int'},
        '0x2002': {'name': 'g_b', 'type': 'int'},
    }
    root = _write_globals(tmp_path, g)
    errors, warnings = ca.n30_global_overlap_checks(root)
    assert errors and 'N30全局双定义重叠' in errors[0]
