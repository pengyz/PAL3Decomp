"""#411 free_functions 第二批：三条生成规则的单测。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import (_fix_ptr_int_compare, _fix_uchar_arg_to_char,
                                 _fix_coerce_macro, _fix_ptr_misc_families)


def test_ptr_int_compare_void_param():
    code = 'int f(void *nIndex){\n  int v2;\n  if ( v2 >= 0 && v2 < nIndex ) return 1;\n}\n'
    out = _fix_ptr_int_compare(code, None)
    assert '(int)nIndex' in out


def test_uchar_arg_char_star_signature():
    code = ('  (*(void (**)(int, char *, int *, int))(v5 + 16))'
            '(nPanelId + 1, &byte_A01B00, &v120, nPanelId);\n')
    out = _fix_uchar_arg_to_char(code)
    assert '(char *)&byte_A01B00' in out


def test_coerce_macro_expand():
    out = _fix_coerce_macro('x = COERCE_UNSIGNED_INT64(fVal);')
    assert 'unsigned __int64' in out and 'COERCE_UNSIGNED_INT64' not in out


def test_lpcstr_index_write():
    code = '  LPCSTR v8;\n  v8[i] = *v8;\n'
    out = _fix_ptr_misc_families(code, None)
    assert '((char *)v8)[i] = *v8;' in out
