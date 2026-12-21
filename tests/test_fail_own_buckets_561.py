import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
s5 = __import__('pipeline.gen.stages.stage5_fixup', fromlist=['*'])

def run(code, dis=False):
    if dis: os.environ['PAL3_DISABLE_561_BUCKETS']='1'
    else: os.environ.pop('PAL3_DISABLE_561_BUCKETS', None)
    return s5._fix_561_buckets(code)

def test_bare_this_index_deref():
    code = 'int f(){\n int v6;\n if (*(_DWORD *)&this[196] == 3) {}\n v6 = this[196];\n}\n'
    out = run(code)
    assert 'v6 = *(_DWORD *)&this[196];' in out

def test_bare_this_no_proof_untouched():
    code = 'int f(){\n int v6;\n v6 = this[196];\n}\n'
    assert 'v6 = this[196];' in run(code)

def test_compound_assign_ptr_var():
    code = 'int f(){\n ScriptSystem *v114;\n *((_DWORD *)&g_X + 8 * n) += v114;\n}\n'
    assert '+= (unsigned long)v114;' in run(code)

def test_compound_assign_int_var_untouched():
    code = 'int f(){\n int v114;\n *((_DWORD *)&g_X + 8 * n) += v114;\n}\n'
    assert '(unsigned long)v114' not in run(code)

def test_enum_increment_cast():
    code = 'ECPKMode i;\nvoid g(){\n ++i;\n}\n'
    os.environ['PAL3_ENABLE_561_ENUM']='1'
    try:
        out = run(code)
    finally:
        os.environ.pop('PAL3_ENABLE_561_ENUM', None)
    assert 'i = (ECPKMode)(i + 1);' in out

def test_env_off():
    code = 'ECPKMode i;\nvoid g(){\n ++i;\n}\n'
    assert '++i;' in run(code, dis=True)


def test_macro_this_pseudo_assignment_emits_rhs_only():
    # Hex-Rays pseudo assignment to a byte/word of the `this` register must
    # not become a real store through `*this`; binary sites are read-only.
    for macro in ('LOBYTE', 'LOWORD', 'HIBYTE', 'HIWORD'):
        code = 'int f(){\n  %s(this) = g_x;\n}\n' % macro
        out = run(code)
        assert '(%s)(*this)' % macro not in out
        assert '(%s)(this)' % macro not in out
        assert 'g_x;' in out
        assert '= g_x' not in out


def test_loword_this_assignment_emits_rhs_expr():
    code = 'int f(){\n  LOWORD(this) = *(_WORD *)(v21[0] + 4);\n}\n'
    out = run(code)
    assert 'LOWORD(*this)' not in out
    assert '*(_WORD *)(v21[0] + 4);' in out
    assert not any(ln.rstrip().endswith('=') for ln in out.splitlines())


def test_standalone_macro_this_has_no_dangling_assignment():
    code = 'int f(){\n  LOBYTE(this);\n}\n'
    out = run(code)
    assert 'LOBYTE(*this)' not in out
    assert not any(ln.rstrip().endswith('=') for ln in out.splitlines())


def test_macro_non_this_assignment_untouched():
    code = ('int f(){\n  LOBYTE(v6) = g_x;\n  LOWORD(v6) = 3;\n'
            '  HIBYTE(v6) = 1;\n  HIWORD(v6) = 2;\n}\n')
    out = run(code)
    for ln in ('LOBYTE(v6) = g_x;', 'LOWORD(v6) = 3;',
               'HIBYTE(v6) = 1;', 'HIWORD(v6) = 2;'):
        assert ln in out
    assert '(*this)' not in out
