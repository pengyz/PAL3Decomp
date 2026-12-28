"""Emitted float constants must round-trip to the exact float32 bit pattern."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from stages.emit_headers import _fmt_float32


def _bits(v):
    return struct.pack('<f', v)


def test_float_literals_roundtrip_known_constants():
    for raw in (0x40490fdb, 0x42652ee1, 0x437f0000, 0x3e4ccccd,
                0x43200000, 0x3f490fdb, 0x38d1b717, 0x3c8efa34):
        val = struct.unpack('<f', struct.pack('<I', raw))[0]
        lit = _fmt_float32(val)
        parsed = float(lit[:-1] if lit.endswith('f') else lit)
        assert _bits(parsed) == _bits(val), (raw, lit, parsed)
