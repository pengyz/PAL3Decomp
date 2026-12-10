#!/usr/bin/env python3
"""字面量伪全局判据（#659）：判定某个全局 VA 的 4 字节是否只是另一段
字符串/数据 blob 的中间切片。

判据（任一命中即 fake_literal）：
  1. 该 VA 落在一条「可 GBK/ASCII 解码、长度>=4、以 NUL 收尾」的连续串内部，
     且不位于串首；
  2. 该 VA 落在已知 .rdata 数据表内部（前后是连续的非零 dword 序列，且不是串）。

输出 data/status/fake_literal_globals.json：
  {generated_at, entries:[{addr,name,type,init,section,kind,parent,offset,text,disposition}]}

只读：不改 globals.json、不改生成树。
"""
import json
import os
import struct
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, 'original', 'PAL3.exe')
GLOBALS = os.path.join(ROOT, 'data', 'annotations', 'globals.json')
OUT = os.path.join(ROOT, 'data', 'status', 'fake_literal_globals.json')

RDATA_VA, RDATA_END = 0x56A000, 0x580000
DATA_VA, BSS = 0x580000, 0xBF0000

CARD_11 = [
    0x56AB90, 0x5CEFA9, 0x5D87FC, 0x5D8848, 0x5D8864, 0x5D8884,
    0x5D89A4, 0x5D8B6C, 0x5DE9E4, 0x5BC6E0, 0x5D8800,
]
RDATA_3 = [0x56D5F0, 0x56E148, 0x56B884]
EXTRA_14 = [
    0x56B884, 0x592DA8, 0x5D4D44, 0x5D87FC, 0x5D8800, 0x5D8848,
    0x5D8864, 0x5D8884, 0x5D89A4, 0x5D8B6C, 0x5D8E10, 0x5DB9EC,
    0x5DBA0C, 0x5DE9E4,
]


def _exe():
    with open(EXE, 'rb') as f:
        return f.read()


def _off(va):
    return va - 0x400000


def _section(va):
    if RDATA_VA <= va < RDATA_END:
        return '.rdata'
    if DATA_VA <= va < BSS:
        return '.data'
    if va >= BSS:
        return '.bss'
    return '.text'


def _gbk_char_len(b):
    return 2 if 0x81 <= b <= 0xFE else 1


def _decodable_run(data, va, max_back=512, max_fwd=512):
    """返回 (start_va, end_va, text) 或 None：以 va 所在位置为界的可解码串（含 NUL 收尾者优先）。"""
    o = _off(va)
    if o < 0 or o >= len(data):
        return None
    # 向前找串首：回退到 NUL 或不可解码
    s = o
    steps = 0
    while s > 0 and steps < max_back:
        b = data[s - 1]
        if b == 0:
            break
        if 0x20 <= b < 0x7F or 0x81 <= b <= 0xFE:
            s -= 1
            steps += 1
        else:
            break
    # 从 s 向后解析，直到 NUL 或连续不可打印（允许 2 字节 GBK）
    e = s
    bad = 0
    while e < len(data) and e - s < max_fwd:
        b = data[e]
        if b == 0:
            break
        if 0x20 <= b < 0x7F:
            e += 1
            bad = 0
        elif 0x81 <= b <= 0xFE and e + 1 < len(data) and 0x40 <= data[e + 1] <= 0xFE:
            e += 2
            bad = 0
        else:
            bad += 1
            if bad >= 2:
                break
            e += 1
    if e - s < 2:
        return None
    raw = data[s:e]
    try:
        text = raw.decode('gbk', 'replace')
    except Exception:
        return None
    if text.count('\ufffd') > len(text) // 4:
        return None
    return (0x400000 + s, 0x400000 + e, text)


def _in_table(data, va):
    """判断 va 是否落在数据表内部：连续 dword 呈现重复/递增/浮点常量/字面池样。"""
    o = _off(va)
    if o < 0 or o + 16 > len(data):
        return False
    vals = struct.unpack_from('<IIII', data, o)
    if vals[0] in (0xFFFFFFFF, 0):
        return True
    if vals[0] == vals[1] or vals[1] == vals[2]:
        return True
    # 递增序列（表项 +1 形）
    if vals[1] == (vals[0] + 1) & 0xFFFFFFFF and vals[2] == (vals[1] + 1) & 0xFFFFFFFF:
        return True
    # 浮点常量序列
    fl = [struct.unpack('<f', struct.pack('<I', v))[0] for v in vals[:3]]
    good = sum(1 for f in fl if 0.001 < abs(f) < 1e6 and abs(f - round(f, 3)) < 1e-3)
    if good == 3:
        return True
    return False


def classify(data, va):
    if _section(va) == '.rdata' and _in_table(data, va):
        return {'kind': 'table_slice', 'parent': hex(va - 4), 'offset': 4, 'text': ''}
    run = _decodable_run(data, va)
    if run:
        start, end, text = run
        return {
            'kind': 'string_slice' if start != va else 'string_head',
            'parent': hex(start), 'offset': va - start, 'text': text[:32],
        }
    if _in_table(data, va):
        return {'kind': 'table_slice', 'parent': hex(va - 4), 'offset': 4, 'text': ''}
    return {'kind': 'standalone', 'parent': '', 'offset': 0, 'text': ''}


def main():
    data = _exe()
    g = {}
    if os.path.exists(GLOBALS):
        with open(GLOBALS, encoding='utf-8') as f:
            g = json.load(f)
    by_va = {int(k, 16): v for k, v in g.items()}
    targets = []
    seen = set()
    for va in CARD_11 + RDATA_3 + EXTRA_14:
        if va in seen:
            continue
        seen.add(va)
        targets.append(va)
    # globals.json 全量扫描：扩展命中面
    for va in by_va:
        if va in seen:
            continue
        seen.add(va)
        targets.append(va)

    entries = []
    for va in sorted(targets):
        e = by_va.get(va, {})
        init = struct.unpack_from('<I', data, _off(va))[0] if 0 <= _off(va) + 4 <= len(data) else None
        c = classify(data, va)
        kind = c['kind']
        if kind == 'string_head':
            disp = 'keep_but_retype: 串首，按 char[] 声明'
        elif kind == 'string_slice':
            disp = 'delete_entry_and_rewrite_refs: 串中段，应改为父串+偏移'
        elif kind == 'table_slice':
            disp = 'keep_but_const: 表内 dword，按 const int[]/表声明'
        else:
            disp = 'keep'
        entries.append({
            'addr': '0x%08x' % va, 'name': e.get('name', ''),
            'type': e.get('type', ''), 'category': e.get('category', ''),
            'init': None if init is None else '0x%08X' % init,
            'section': _section(va), 'kind': kind,
            'parent': c['parent'], 'offset': c['offset'], 'text': c['text'],
            'annotated': bool(e), 'disposition': disp,
        })

    counts = {'total': len(entries)}
    for e in entries:
        counts[e['kind']] = counts.get(e['kind'], 0) + 1
    out = {
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'criteria': 'VA 落在可解码串内部/表内部 ⇒ 伪全局；串首按 char[]，串中段删条目改父串+偏移',
        'counts': counts,
        'card_11': [e for e in entries if int(e['addr'], 16) in set(CARD_11)],
        'rdata_const_3': [e for e in entries if int(e['addr'], 16) in set(RDATA_3)],
        'entries': entries,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('wrote', OUT, counts)
    for e in out['card_11']:
        print(e['addr'], e['name'], e['kind'], e['parent'], e['offset'], repr(e['text'])[:40])


if __name__ == '__main__':
    sys.exit(main())
