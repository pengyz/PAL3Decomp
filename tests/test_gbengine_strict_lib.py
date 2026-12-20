#!/usr/bin/env python3
"""Pure-Python tests for the strict gbengine import-library patcher.

Builds a tiny synthetic MS import archive (two linker indexes + two short
import members), so no wine/LIB.EXE is needed to lock the byte-level fix.
"""
import struct
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'pipeline'))

import gbengine_strict_lib as gsl  # noqa: E402


def _ar_hdr(name, body_len):
    return (name.ljust(16) + '0'.ljust(12) + ' '.ljust(6) + ' '.ljust(6)
            + '%-8d' % 0 + '%-10d' % body_len + '`\n').encode('ascii')


def _ar_member(name, body):
    out = _ar_hdr(name, len(body)) + body
    if len(body) & 1:
        out += b'\0'
    return out


def _short_import(sym, ordinal=1):
    sym_b = sym.encode() + b'\0'
    dll = b'gbengine.dll\0'
    hdr = struct.pack('<HHHHIIHH', 0, 0xffff, 0, 0x14c, 0,
                      len(sym_b) + len(dll), ordinal, 0)
    return hdr + sym_b + dll


def _enc0(offs, names):
    return gsl._encode_linker_be(offs, names)


def _enc1(offs, idx, names):
    return gsl._encode_linker_le(offs, idx, names)


def _make_archive():
    names0 = [b'A@@QAE@XZ', b'__imp_A@@QAE@XZ',
              b'B@@QAE@XZ', b'__imp_B@@QAE@XZ']
    names1 = names0
    idx = [3, 3, 4, 4]
    m2 = _short_import('A@@QAE@XZ', 10)
    m3 = _short_import('B@@QAE@XZ', 11)
    # sizes of linker members do not depend on offset values
    len0 = len(_enc0([0] * 4, names0))
    len1 = len(_enc1([0] * 4, idx, names1))
    p0 = 8
    p1 = p0 + 60 + len0
    p2 = p1 + 60 + len1
    p3 = p2 + 60 + len(m2) + (len(m2) & 1)
    body0 = _enc0([p2, p2, p3, p3], names0)
    body1 = _enc1([p0, p1, p2, p3], idx, names1)
    assert len(body0) == len0 and len(body1) == len1
    data = (b'!<arch>\n' + _ar_member('/', body0) + _ar_member('/', body1)
            + _ar_member('gbengine.dll', m2)
            + _ar_member('gbengine.dll', m3))
    return data, p2, p3


def test_patch_removes_only_plain_symbol_and_marks_import_data():
    data, _p2, _p3 = _make_archive()
    out = gsl.patch_import_lib_bytes(data, ['A@@QAE@XZ'])
    members = gsl._parse_members(out)
    offs0, names0 = gsl._decode_linker_be(members[0]['body'])
    moffs, idx, names1 = gsl._decode_linker_le(members[1]['body'])
    assert b'A@@QAE@XZ' not in names0 and b'A@@QAE@XZ' not in names1
    assert b'__imp_A@@QAE@XZ' in names0 and b'__imp_A@@QAE@XZ' in names1
    assert b'B@@QAE@XZ' in names0 and b'__imp_B@@QAE@XZ' in names0
    assert len(names0) == len(offs0) == 3
    assert len(names1) == len(idx) == 3
    # Remaining member indexes still point at the right (shifted) members.
    pos0 = dict(zip(names0, offs0))
    pos1 = dict((names1[i], moffs[idx[i] - 1]) for i in range(len(idx)))
    by_sym = {}
    for m in members[2:]:
        b = m['body']
        if b[:4] == b'\x00\x00\xff\xff':
            by_sym[b[20:].split(b'\0', 1)[0]] = m['off']
    import_member_a = by_sym[b'A@@QAE@XZ']
    import_member_b = by_sym[b'B@@QAE@XZ']
    assert pos0[b'__imp_A@@QAE@XZ'] == import_member_a
    assert pos0[b'B@@QAE@XZ'] == import_member_b
    assert pos1[b'__imp_A@@QAE@XZ'] == import_member_a
    assert pos1[b'B@@QAE@XZ'] == import_member_b
    # A's short-import header has TypeInfo type=IMPORT_DATA; B stays code.
    for m in members:
        b = m['body']
        if b[:4] == b'\x00\x00\xff\xff':
            sym = b[20:].split(b'\0', 1)[0]
            ti = struct.unpack('<H', b[18:20])[0] & 3
            if sym == b'A@@QAE@XZ':
                assert ti == 1
            elif sym == b'B@@QAE@XZ':
                assert ti == 0


def test_patch_rejects_missing_symbol():
    data, _p2, _p3 = _make_archive()
    with pytest.raises(ValueError):
        gsl.patch_import_lib_bytes(data, ['NOPE@@QAE@XZ'])
