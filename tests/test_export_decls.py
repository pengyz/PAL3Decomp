import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'ida'))
from export_data_decls import infer_decl_type, is_c_ident


def test_export_decls_string_literal_by_bytes():
    assert infer_decl_type('aWd', b'abc\x00\x00', 1) == 'char[4]'


def test_export_decls_scalar_width():
    assert infer_decl_type('off_56B794', None, 4) == 'unsigned long'
    assert infer_decl_type('byte_X', b'\x01', 1) == 'unsigned char'
    assert infer_decl_type('word_X', b'\x01\x00', 2) == 'unsigned short'


def test_export_decls_rejects_non_ident_and_empty():
    assert infer_decl_type('?mangled@@', None, 4) is None
    assert infer_decl_type('dword_1', None, 0) is None
    assert not is_c_ident('0bad')


def test_export_decls_strings_only_skips_scalar():
    assert infer_decl_type('off_1', None, 4, strings_only=True) is None
    assert infer_decl_type('aX', b'hi\x00', 3, strings_only=True) == 'char[3]'


def test_width_export_for_scalar_data():
    # 无 NUL 的 4B 数据：按引用宽度导出（#559 checklist：有宽度导出）
    from pipeline.ida.export_data_decls import infer_decl_type
    assert infer_decl_type('dword_90AB20', b'\x01\x02\x03\x04', 4) == 'unsigned long'


def test_no_width_no_export():
    # 宽度未知/为 0：不导出（返回 None）
    from pipeline.ida.export_data_decls import infer_decl_type
    assert infer_decl_type('unknown_90AB20', b'', 0) is None
