#!/usr/bin/env python3
"""struct_holes.py — check_annotations [Holes] 段的薄适配层。

实现已抽到 `tools/census_struct_holes.py`：`scan_annotation_holes()` /
`scan_annotation_holes_class()`（注解-only，复用 census 的成员/尺寸/对齐函数）。
本文件只做 importlib 加载与转发，保留 `scan()/scan_class()/top_n()` 供 check 与单测使用。
口径：输入只有 structs 的 known_members+binary_size（缺则 ida_structs.size 兜底），
不读 asm/pal3/decomp。
"""
import importlib.util
import os

_REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_CENSUS_PATH = os.path.join(_REPO, 'tools', 'census_struct_holes.py')
_CENSUS = None


def _census():
    global _CENSUS
    if _CENSUS is None:
        spec = importlib.util.spec_from_file_location('_census_struct_holes', _CENSUS_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _CENSUS = mod
    return _CENSUS


def scan(structs_dir=None, ida_path=None, only=None):
    return _census().scan_annotation_holes(structs_dir=structs_dir, ida_path=ida_path, only=only)


def scan_class(d, table, csh=None, ida_sizes=None):
    csh = csh or _census()
    return csh.scan_annotation_holes_class(d, table, ida_sizes)


def top_n(rows, n=20, key='uncovered_bytes'):
    return [r for r in rows if r.get(key)][:n]
