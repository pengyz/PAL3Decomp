"""P-A18-intarray: whole-array initializers from PE .data (#217).

The generator used to read only the first element for int/float/short arrays
(`g_nStatePanelL[4] = {0}` etc.).  `_read_init_array` reads N elements at their
element width, trims trailing zeros, and leaves all-zero arrays to `{0}`.
"""
import struct
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / 'pipeline' / 'gen'))
sys.path.insert(0, str(_ROOT / 'pipeline' / 'gen' / 'stages'))

from pipeline.gen.stages.emit_headers import _read_init_array


def _data(addr, payload):
    """Build a fake exe_data image with `payload` at file offset addr-0x400000."""
    off = addr - 0x400000
    buf = bytearray(off + len(payload) + 16)
    buf[off:off + len(payload)] = payload
    return bytes(buf)


def test_int_array_three_elements():
    addr = 0x500000
    data = _data(addr, struct.pack('<3I', 194, 195, 196))
    assert _read_init_array(addr, 'int', 3, data) == '194,195,196'


def test_all_zero_returns_none():
    addr = 0x500100
    data = _data(addr, struct.pack('<4I', 0, 0, 0, 0))
    assert _read_init_array(addr, 'int', 4, data) is None


def test_trailing_zero_trimmed():
    addr = 0x500200
    data = _data(addr, struct.pack('<4I', 7, 0, 0, 1))
    assert _read_init_array(addr, 'int', 4, data) == '7,0,0,1'


def test_short_array_uses_2byte_width():
    addr = 0x500300
    data = _data(addr, struct.pack('<4h', 1, 2, 0, 0))
    assert _read_init_array(addr, 'short', 4, data) == '1,2'


def test_float_uses_float_width():
    addr = 0x500400
    data = _data(addr, struct.pack('<8f', 1.0, 1.0, 1.5, 1.25, 0, 0, 0, 0))
    assert _read_init_array(addr, 'float', 8, data) == '1.0f,1.0f,1.5f,1.25f'


def test_char_array_not_handled_here():
    addr = 0x500500
    data = _data(addr, b'abcd\x00\x00')
    assert _read_init_array(addr, 'char', 8, data) is None


def test_unsigned_char_array_reads_all_bytes():
    """0x59050C g_nRoleSlotChestOpenChance: unsigned char[28] table."""
    addr = 0x500520
    payload = bytes([50, 50, 50, 80, 30, 50, 50, 30, 50, 80, 80, 30, 50,
                     50, 50, 30, 50, 80, 50, 50, 50, 80, 50, 30, 50, 0, 0, 0])
    data = _data(addr, payload)
    got = _read_init_array(addr, 'unsigned char', 28, data)
    assert got == ','.join(str(v) for v in payload[:25])
    assert _read_init_array(addr, 'unsigned __int8', 28, data) == got


def test_pointer_array_not_handled_here():
    addr = 0x500600
    data = _data(addr, struct.pack('<3I', 0x401000, 0, 0))
    assert _read_init_array(addr, 'void *', 3, data) is None


def test_bss_returns_none():
    addr = 0xC00000
    assert _read_init_array(addr, 'int', 3, b'\x00' * 0x100) is None


def test_first_zero_tail_nonzero_kept():
    """0x56fcc8 g_nStatePanelL: init {0}, tail 207/403/600 must survive."""
    addr = 0x500700
    data = _data(addr, struct.pack('<4I', 0, 207, 403, 600))
    assert _read_init_array(addr, 'int', 4, data) == '0,207,403,600'
