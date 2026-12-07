"""[N30·Human 要求 2026-12-07] 全局重叠检查：双定义/数组越界=硬错，无定义/容器视图/占位=警告。

只测 `pipeline/check_annotations.py::n30_global_overlap_checks` 的纯函数面
（造临时 data/annotations 树，不依赖真仓读数）。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))

import check_annotations as ca  # noqa: E402


def _make_root(tmp_path, globals_entries, structs=None):
    ann = tmp_path / 'data' / 'annotations'
    ann.mkdir(parents=True)
    (ann / 'structs').mkdir()
    (ann / 'globals.json').write_text(json.dumps(globals_entries, ensure_ascii=False), encoding='utf-8')
    for cls, size in (structs or {}).items():
        (ann / 'structs' / (cls + '.json')).write_text(json.dumps({'binary_size': size}), encoding='utf-8')
    return str(tmp_path)


def _run(tmp_path, entries, structs=None):
    root = _make_root(tmp_path, entries, structs)
    return ca.n30_global_overlap_checks(root)


def test_dual_definition_is_hard_error(tmp_path):
    """两个都有确定尺寸的标量在区间上相交 ⇒ 双定义硬错（含 VA、两个名、重叠字节数）。"""
    errs, _warns = _run(tmp_path, {
        '0x00100000': {'name': 'g_a', 'type': 'int'},
        '0x00100002': {'name': 'g_b', 'type': 'int'},
    })
    assert len(errs) == 1, errs
    text = errs[0]
    assert 'N30全局双定义重叠' in text
    assert '0x00100000' in text and '0x00100002' in text
    assert 'g_a' in text and 'g_b' in text
    assert '2 字节' in text


def test_defined_vs_undefined_is_warning(tmp_path):
    """一侧尺寸不可证（`char[]` 无界）⇒ 只警告不硬错。"""
    errs, warns = _run(tmp_path, {
        '0x00100000': {'name': 'g_known', 'type': 'int'},
        '0x00100001': {'name': 'g_unknown', 'type': 'char[]'},
    })
    assert errs == [], errs
    assert any('一侧无定义' in w and 'g_unknown' in w for w in warns), warns


def test_same_address_union_is_not_reported(tmp_path):
    """同址不同名（union 视图 / 同址 extern）不报。"""
    errs, warns = _run(tmp_path, {
        '0x00100000': {'name': 'g_view_int', 'type': 'int'},
        '0x00100000': {'name': 'g_view_float', 'type': 'float'},
    })
    assert errs == [] and warns == [], (errs, warns)


def test_array_overflow_is_hard_error(tmp_path):
    """`T[N]` 数组区间把相邻对象圈进来，且落点相对内层元素尺寸**错位** ⇒ 数组越界硬错。"""
    errs, _warns = _run(tmp_path, {
        '0x00100000': {'name': 'g_arr', 'type': 'char[8]'},
        '0x00100002': {'name': 'g_int', 'type': 'int'},
    })
    assert len(errs) == 1, errs
    assert 'N30全局数组越界' in errs[0]
    assert 'g_arr' in errs[0] and 'g_int' in errs[0]


def test_array_element_view_is_warning(tmp_path):
    """内层对象起址落在外层数组元素边界内（对齐）⇒ 元素视图，只警告。"""
    errs, warns = _run(tmp_path, {
        '0x00100000': {'name': 'g_arr', 'type': 'char[8]'},
        '0x00100004': {'name': 'g_int', 'type': 'int'},
    })
    assert errs == [], errs
    assert any('元素内的独立全局视图' in w for w in warns), warns


def test_placeholder_overlap_is_warning_only(tmp_path):
    """地址式占位伪对象（`byte_xxxx` + int）互叠 ⇒ 只警告，不硬错。"""
    errs, warns = _run(tmp_path, {
        '0x0080ab20': {'name': 'byte_80AB20', 'type': 'int'},
        '0x0080ab21': {'name': 'byte_80AB21', 'type': 'int'},
    })
    assert errs == [], errs
    assert any('占位伪对象' in w for w in warns), warns


def test_struct_container_view_is_warning_only(tmp_path):
    """全局落在 struct 实例块内 ⇒ 成员欠建模视图，只警告。"""
    errs, warns = _run(
        tmp_path,
        {
            '0x00100000': {'name': 'g_Sys', 'type': 'tagSysData'},
            '0x00100010': {'name': 'g_nInner', 'type': 'int'},
        },
        structs={'tagSysData': 0x40},
    )
    assert errs == [], errs
    assert any('容器内视图' in w for w in warns), warns


def test_declaration_only_is_warning(tmp_path):
    """`declaration_only` 条目视作无定义 ⇒ 警告不硬错。"""
    errs, warns = _run(tmp_path, {
        '0x00100000': {'name': 'g_decl', 'type': 'int', 'declaration_only': True},
        '0x00100002': {'name': 'g_real', 'type': 'int'},
    })
    assert errs == [], errs
    assert any('一侧无定义' in w and 'g_decl' in w for w in warns), warns
