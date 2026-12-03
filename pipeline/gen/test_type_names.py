"""#364 type_names 单测：IDA 内建整数名 → 标准 C 拼写的唯一映射点。"""
from pipeline.gen.type_names import normalize_ida_int_types, has_ida_int_type, HEADER_REMAP


def test_unsigned_pairs():
    assert normalize_ida_int_types('unsigned __int8 *p;') == 'unsigned char *p;'
    assert normalize_ida_int_types('unsigned __int16 *p;') == 'unsigned short *p;'
    assert normalize_ida_int_types('unsigned __int32 n;') == 'unsigned int n;'


def test_signed_and_plain():
    assert normalize_ida_int_types('__int16 n;') == 'short n;'
    assert normalize_ida_int_types('signed __int32 n;') == 'signed int n;'


def test_int64_untouched():
    src = '__int64 big; unsigned __int64 u;'
    assert normalize_ida_int_types(src) == src


def test_word_boundary():
    assert normalize_ida_int_types('my__int16x') == 'my__int16x'


def test_idempotent_and_detect():
    once = normalize_ida_int_types('__int8 a;')
    assert once == 'char a;'
    assert normalize_ida_int_types(once) == once
    assert not has_ida_int_type(once)
    assert has_ida_int_type('unsigned __int16 *p')


def test_header_remap_single_source():
    assert HEADER_REMAP['__int16'] == 'WORD'
    assert HEADER_REMAP['unsigned __int32'] == 'unsigned int'
