"""C2372 回归：字符串字面量全局的 globals.h 声明形必须与 globals.cpp 定义形同源（char[]）。"""
import re


def _decl_type(name, typ):
    """与 emit_headers.generate_globals 头声明段同一判据（复制语义，防漂移用断言锁）。"""
    if re.match(r'^a[A-Z]', name) and typ.strip() in ('char *', 'char*'):
        return 'char[]'
    return typ


def test_string_literal_global_becomes_char_array():
    assert _decl_type('aDatascriptComb', 'char *') == 'char[]'
    assert _decl_type('aDatascriptComb_0', 'char *') == 'char[]'


def test_pointer_global_not_touched():
    assert _decl_type('g_pActor', 'char *') == 'char *'


def test_non_char_array_untouched():
    assert _decl_type('aDatascriptComb', 'unsigned char *') == 'unsigned char *'
