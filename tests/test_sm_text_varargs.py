import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
from annotation_view import sm_text


def test_varargs_with_named_params():
    assert sm_text({'sig_model': {'return': 'FILE *', 'cc': 'cdecl',
                                  'params': [{'type': 'char *'}], 'varargs': True}}) == 'FILE * __cdecl (char *, ...)'


def test_varargs_zero_params():
    assert sm_text({'sig_model': {'return': 'void', 'cc': 'cdecl',
                                  'params': [], 'varargs': True}}) == 'void __cdecl (...)'


def test_plain_non_varargs_unchanged():
    assert sm_text({'sig_model': {'return': 'int', 'params': [{'type': 'int'}]}}) == 'int (int)'
