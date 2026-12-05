import sys
sys.path.insert(0, 'pipeline/gen')
from stages import stage5_fixup as S

def test_noarg_call_fixed():
    code = 'a = (*(void (**)(void))(v19 + 12))((void)());\n'
    out = S._fix_c2059_noarg_call(code)
    assert '((void)())' not in out
    assert out.rstrip().endswith('))();')

def test_noarg_with_real_arg_untouched():
    code = 'b = (*(void (**)(int))(p))((void)(1));\n'
    assert S._fix_c2059_noarg_call(code) == code

def test_two_calls():
    code = 'x((void)()); y((void)());\n'
    out = S._fix_c2059_noarg_call(code)
    assert out == 'x(); y();\n'

