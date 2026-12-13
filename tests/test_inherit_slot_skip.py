"""#717：继承槽不发 virtual 声明的判定。"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT/'pipeline', ROOT/'pipeline/gen', ROOT/'pipeline/gen/stages'):
    if str(p) not in sys.path: sys.path.insert(0, str(p))
import emit_headers  # noqa: E402

def test_empty_methods_keeps_fallback():
    assert emit_headers._should_skip_inherited_slot(False, '0x00445e70', []) is False

def test_own_method_emits():
    assert emit_headers._should_skip_inherited_slot(True, '0x00442420', ['0x00442420','0x00442ff0']) is False

def test_inherited_slot_skips():
    assert emit_headers._should_skip_inherited_slot(True, '0x00445e70', ['0x00442420']) is True

def test_bad_addr_keeps():
    assert emit_headers._should_skip_inherited_slot(True, 'not-an-addr', ['0x1']) is False
