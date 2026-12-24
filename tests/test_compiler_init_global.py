"""源级全局初始化（compiler_init_global）回归测试。

证据链（VC6 /O2 /Ob2 实验，见 docs/audit 与证据台账）：
  - /Ob2 会把全局初始化体的 thunk 内联掉（只剩 `_$E2` 直接 body）；
  - `#pragma inline_depth(0)` / `#pragma auto_inline(off)` 局部关内联后，编译器
    自然生成 `_$E1`（body）+ `_$E2`（5B jmp thunk）对，与 PAL3 原二进制同形；
  - globals.json `init`/`init_functions` 绑定原函数 VA/大小，供 compare 侧按
    字节形态把 static `_$E*` 符号对齐回原地址。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'tools'))

from pipeline.gen import annotation_view as av  # noqa: E402
import pipeline.compare_pal3 as cp  # noqa: E402


def test_compiler_init_entries_pilot_binding():
    av.reset_caches()
    entries = {e['global_va']: e for e in av.compiler_init_entries()}
    e = entries[0x017ab9dc]
    assert e['global_name'] == 'g_nCCBStageIsCollideRayState'
    assert e['expr']
    assert e['body']['va'] == 0x00509280
    assert e['body']['name'] == 'compiler_init_00509280'
    assert e['body']['size'] == 14
    assert e['thunk']['va'] == 0x00509270
    assert e['thunk']['name'] == 'compiler_init_00509270'
    assert e['thunk']['size'] == 5


def test_aliases_static_init_symbols_by_bytes():
    body = bytes([0xa1, 0, 0, 0, 0, 0x83, 0xc0, 0x0c, 0xa3, 0, 0, 0, 0, 0xc3, 0x90, 0x90])
    thunk = bytes([0xe9, 0, 0, 0, 0] + [0x90] * 11)
    image_base, text_rva = 0x400000, 0x1000
    text = bytearray(0x509290 - image_base - text_rva)
    o_body = 0x509280 - image_base - text_rva
    o_thunk = 0x509270 - image_base - text_rva
    # 原二进制：body 14B（首条 a1 读 rdata 表）+ 2 NOP 对齐；thunk 5B jmp+11 NOP
    text[o_body:o_body + 14] = b'\xa1\x88\xff\x56\x00\x83\xc0\x0c\xa3\xdc\xb9\x7a\x01\xc3'
    text[o_thunk:o_thunk + 16] = b'\xe9\x0b\x00\x00\x00' + b'\x90' * 11
    funcs = {
        '_$E1': {'bytes': body, 'relocs': {1, 2, 3, 4, 9, 10, 11, 12},
                 'reloc_sites': [(1, 6, 'g_nStatePanelL', b''),
                                 (9, 6, 'g_nCCBStageIsCollideRayState', b'')]},
        '_$E2': {'bytes': thunk, 'relocs': {1, 2, 3, 4},
                 'reloc_sites': [(1, 20, '_$E1', b'')]},
    }
    alias = cp._compiler_init_alias(funcs, bytes(text), image_base, text_rva)
    assert alias['_$E1'] == {'name': 'compiler_init_00509280',
                             'va': 0x00509280, 'size': 14}
    assert alias['_$E2'] == {'name': 'compiler_init_00509270',
                             'va': 0x00509270, 'size': 5}
    # 非匹配的 static 代码符号不得被别名（例如不同字节/大小的 `_$E` 函数）
    funcs2 = {'_$E7': {'bytes': b'\x31\xc0\xc3', 'relocs': set(), 'reloc_sites': []}}
    assert cp._compiler_init_alias(funcs2, bytes(text), image_base, text_rva) == {}


def test_alias_pairs_thunks_by_reloc_target_not_greedy(monkeypatch):
    """两个同形 body/thunk 的编译顺序与原始 entry 顺序不一致时，thunk 必须
    跟随它 reloc 指向的 body 成对别名——旧实现独立贪心会把 thunk 配到另一个
    body 的 VA，tail-jump 目标随后判 None 而丢 L1。"""
    image_base, text_rva = 0x400000, 0x1000
    body = bytes([0xa1, 0x48, 0x37, 0x5a, 0x00, 0xa3, 0x80, 0x27, 0xd9, 0x00, 0xc3])
    thunk = bytes([0xe9, 0x0b, 0x00, 0x00, 0x00])
    text = bytearray(0x44ef40 - image_base - text_rva)
    for va in (0x44ef20, 0x44ef40):
        o = va - image_base - text_rva
        text[o:o + len(body)] = body
    for va in (0x44ef10, 0x44ef30):
        o = va - image_base - text_rva
        text[o:o + len(thunk)] = thunk
    entries = [
        {'body': {'va': 0x44ef20, 'size': 11}, 'thunk': {'va': 0x44ef10, 'size': 5}},
        {'body': {'va': 0x44ef40, 'size': 11}, 'thunk': {'va': 0x44ef30, 'size': 5}},
    ]
    monkeypatch.setattr(cp._av, 'compiler_init_entries', lambda: entries)
    # funcs 的 key 顺序触发旧贪心错配：先给 entry A 选 body _$E10，随后 thunk
    # _$E11 实际指向 _$E20（entry B 的 body）。
    funcs = {
        '_$E10': {'bytes': body, 'relocs': {1, 2, 3, 4, 6, 7, 8, 9}, 'reloc_sites': []},
        '_$E20': {'bytes': body, 'relocs': {1, 2, 3, 4, 6, 7, 8, 9}, 'reloc_sites': []},
        '_$E11': {'bytes': thunk, 'relocs': {1, 2, 3, 4},
                  'reloc_sites': [(1, 20, '_$E20', b'')]},
        '_$E12': {'bytes': thunk, 'relocs': {1, 2, 3, 4},
                  'reloc_sites': [(1, 20, '_$E10', b'')]},
    }
    alias = cp._compiler_init_alias(funcs, bytes(text), image_base, text_rva)
    assert alias['_$E10']['va'] == 0x44ef20
    assert alias['_$E12']['va'] == 0x44ef10
    assert alias['_$E20']['va'] == 0x44ef40
    assert alias['_$E11']['va'] == 0x44ef30
    # thunk 的 reloc 目标 body 的别名 VA = 原 thunk 目标 VA
    assert alias['_$E12']['va'] == 0x44ef10
    assert alias['_$E11']['va'] == 0x44ef30

def test_tail_jump_target_alias_va_resolves():
    # [compiler_init_global] 原侧无 decomp 名时：我方 reloc target 别名 VA
    # 与原 rel32 目标 VA 相同 ⇒ 同一目标（直接 VA 证据，不经名字）。
    um = {'_$E9': {'name': 'compiler_init_00516070',
                   'va': 0x00516070, 'size': 14}}
    our, orig = cp._resolve_tail_jump_target({}, um, '_$E9', 0x00516070)
    assert our == orig == 'compiler_init_00516070'
    # 别名 VA 不等时不放行
    our, orig = cp._resolve_tail_jump_target({}, um, '_$E9', 0x00516080)
    assert our == 'compiler_init_00516070' and orig is None
    # 原侧有 auto 名（apply 移除旧方法后可能生成 sub_XXXX）但别名 VA 相同：
    # 仍按直接 VA 证据判同一目标，不被 auto 名误降级
    our, orig = cp._resolve_tail_jump_target(
        {0x00516070: 'sub_516070'}, um, '_$E9', 0x00516070)
    assert our == orig == 'compiler_init_00516070'
