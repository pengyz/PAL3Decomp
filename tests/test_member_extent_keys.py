import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import check_member_extent as c


def test_plain_hex():
    assert c.norm_offset('0x0') == 0


def test_hex_suffix_is_same_offset():
    assert c.norm_offset('0x0_1') == 0


def test_hex_suffix_3():
    assert c.norm_offset('0x58_3') == 0x58


def test_decimal_suffix():
    assert c.norm_offset('50814_0') == 50814
