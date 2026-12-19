import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline.ida.literal_pool_filter import is_pointer_like_short_string, is_safe_text_entry


def test_pointer_bytes_in_table_are_rejected():
    # bytes of pointer 0x005c5844 render as "DX\\"
    assert is_pointer_like_short_string(b"DX\\\x00", lambda a: a == 0x5c5844)
    assert not is_safe_text_entry(b"DX\\\x00", 4, lambda a: a == 0x5c5844)


def test_code_pointer_surrogate_is_rejected():
    # bytes of pointer 0x00445e70 render as "p^\x04"
    assert is_pointer_like_short_string(b"p^\x04\x00", lambda a: a == 0x45e70)
    assert not is_safe_text_entry(b"p^\x04\x00", 4, lambda a: a == 0x45e70)


def test_real_string_and_non_pointer_short_string_survive():
    assert is_safe_text_entry(b"UI\\GameMainUI\x00", 14, lambda a: False)
    # "abc\0" encodes 0x636261, below/outside the loaded image
    assert is_safe_text_entry(b"abc\x00", 4, lambda a: a == 0x5c5844)
    assert is_safe_text_entry(b"ab\n\x00", 4, lambda a: False)


def test_binary_or_unterminated_is_rejected():
    assert not is_safe_text_entry(b"\x01\x02\x03\x04", 4, lambda a: False)
    assert not is_safe_text_entry(b"ABC", 3, lambda a: False)
