#!/usr/bin/env python3
"""test_struct_hole_check.py — [Holes] 段纯函数单测（只吃注解，不读 decomp）。"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import struct_holes as sh


def _mkstructs(tmp_path, structs, ida=None):
    d = tmp_path / 'structs'
    d.mkdir(exist_ok=True)
    for name, body in structs.items():
        (d / (name + '.json')).write_text(json.dumps(body), encoding='utf-8')
    ida_p = tmp_path / 'ida_structs.json'
    ida_p.write_text(json.dumps(ida or {}), encoding='utf-8')
    return str(d), str(ida_p)


def _scan(structs, ida=None, tmp_path=None):
    sp, ip = _mkstructs(tmp_path, structs, ida)
    return sh.scan(structs_dir=sp, ida_path=ip)


def test_full_padded_class_no_hole(tmp_path):
    r = _scan({'A': {'class_name': 'A', 'binary_size': 8,
                     'known_members': {'0x0': {'name': 'x', 'type': 'int'},
                                       '0x4': {'name': 'y', 'type': 'int'}}}}, tmp_path=tmp_path)
    c = r['classes'][0]
    assert c['uncovered_bytes'] == 0 and c['uncovered_interior'] == 0 and c['tail_padding'] == 0


def test_interior_hole_counted(tmp_path):
    r = _scan({'B': {'class_name': 'B', 'binary_size': 16,
                     'known_members': {'0x0': {'name': 'x', 'type': 'int'},
                                       '0x8': {'name': 'y', 'type': 'int'}}}}, tmp_path=tmp_path)
    c = r['classes'][0]
    assert c['uncovered_interior'] == 1 and c['interior_bytes'] == 4
    assert c['uncovered_bytes'] == 8  # 4B 内部 + 4B 尾部


def test_tail_padding_explained(tmp_path):
    # char*8 = 8B，类对齐4 ⇒ 尾部 0；再加 char 到9，尾填充3
    r = _scan({'C': {'class_name': 'C', 'binary_size': 9,
                     'known_members': {'0x0': {'name': 'x', 'type': 'char[2]'},
                                       '0x2': {'name': 'y', 'type': 'char'}}}}, tmp_path=tmp_path)
    c = r['classes'][0]
    assert c['uncovered_bytes'] == 6 and c['tail_padding'] == 1


def test_size_missing_falls_back_to_ida(tmp_path):
    r = _scan({'D': {'class_name': 'D',
                     'known_members': {'0x0': {'name': 'x', 'type': 'int'}}}},
              ida={'D': {'size': 8}}, tmp_path=tmp_path)
    c = r['classes'][0]
    assert c['size'] == 8 and c['size_source'] == 'ida_structs' and c['uncovered_bytes'] == 4


def test_decomp_files_do_not_change_output(tmp_path):
    """反例：目录里伪造 decomp 访问站点，扫描结果必须不变（证明不读语料）。"""
    structs = {'E': {'class_name': 'E', 'binary_size': 8,
                     'known_members': {'0x0': {'name': 'x', 'type': 'int'}}}}
    base = _scan(structs, tmp_path=tmp_path)
    fake = tmp_path / 'decomp'
    fake.mkdir()
    (fake / 'E_Useint_00400000.json').write_text(json.dumps(
        {'decompiled_c': 'v10 = *((_DWORD *)this + 2);'}), encoding='utf-8')
    again = _scan(structs, tmp_path=tmp_path)
    assert base['summary'] == again['summary']
    assert base['classes'] == again['classes']
    # 模块不暴露任何 decomp 读取入口（census 的 _decomp_files 未被引用）
    assert not hasattr(sh, '_decomp_files')
