"""#747 布局差异分类器单测（纯离线，输入=diff item 的字节字段）。"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import layout_diff_classify as ldc  # noqa: E402


def _item(orig: bytes, comp: bytes, diffs, size=None):
    return {'orig_hex': orig.hex(), 'comp_hex': comp.hex(), 'diffs': diffs,
            'size': size if size is not None else max(len(orig), len(comp)),
            'compiled_len': len(comp)}


def test_layout_shift():
    body = bytes(range(16, 56))
    orig = b'\x55\x8b\xec' + body
    comp = b'\x00\x00' + orig  # 整体 +2 字节
    r = ldc.classify_item(_item(orig, comp, [2, 3, 4, 5]), pool_vas=set())
    assert r['class'] == 'layout_shift', r
    assert 'byte_shift' in r['evidence']


def test_array_stride():
    orig = bytearray(b'\x00' * 48)
    comp = bytearray(orig)
    for d in (8, 16, 24, 32, 40):
        comp[d] = 0xAA
    r = ldc.classify_item(_item(bytes(orig), bytes(comp), [8, 16, 24, 32, 40]), pool_vas=set())
    assert r['class'] == 'array_stride', r
    assert 'period=8' in r['evidence']


def test_stack_frame():
    orig = bytearray(b'\x00' * 32)
    comp = bytearray(orig)
    for d in (0, 1, 30, 31):
        comp[d] = 0x55
    r = ldc.classify_item(_item(bytes(orig), bytes(comp), [0, 1, 30, 31]), pool_vas=set())
    assert r['class'] == 'stack_frame', r


def test_const_pool():
    orig = b'\x90\x90' + struct.pack('<I', 0x0056ABCD) + b'\x90' * 8
    comp = b'\x90\x90' + struct.pack('<I', 0x0056ABCE) + b'\x90' * 8
    r = ldc.classify_item(_item(orig, comp, [2, 3]), pool_vas={0x0056ABCD})
    assert r['class'] == 'const_pool', r
    assert 'const_operand' in r['evidence']


def test_non_layout_semantic():
    orig = bytes(range(48))
    comp = bytearray(orig)
    for d in (3, 9, 14):
        comp[d] = 0xEE
    r = ldc.classify_item(_item(orig, bytes(comp), [3, 9, 14]), pool_vas=set())
    assert r['class'] == 'non_layout', r


def test_branch_polarity_is_not_layout():
    # 分支极性：JZ(0x74) vs JNZ(0x75) 单字节差异，既非位移/周期也非首尾/常量
    orig = b'\x11' * 7 + b'\x74' + b'\x22' * 8
    comp = b'\x11' * 7 + b'\x75' + b'\x22' * 8
    r = ldc.classify_item(_item(orig, comp, [7]), pool_vas=set())
    assert r['class'] == 'non_layout', r


def test_mixed_primary_and_secondary():
    orig = bytearray(b'\x00' * 48)
    comp = bytearray(orig)
    for d in (8, 16, 24, 32, 40):
        comp[d] = 0xAA
    struct.pack_into('<I', comp, 8, 0x0056ABCD)  # 周期差之一同时是常量池地址
    struct.pack_into('<I', orig, 8, 0x0056ABCE)
    r = ldc.classify_item(_item(bytes(orig), bytes(comp), [8, 16, 24, 32, 40]), pool_vas={0x0056ABCD})
    assert r['class'] == 'array_stride', r
    assert 'secondary=const_pool' in r['evidence'], r


def test_three_groups_not_array_stride():
    # 只有 3 组等差差异（<4 组）不算数组步长——避免普通 4B 对齐散点误判
    orig = bytearray(b'\x00' * 40)
    comp = bytearray(orig)
    for d in (8, 16, 24):
        comp[d] = 0xAA
    r = ldc.classify_item(_item(bytes(orig), bytes(comp), [8, 16, 24]), pool_vas=set())
    assert r['class'] != 'array_stride', r
