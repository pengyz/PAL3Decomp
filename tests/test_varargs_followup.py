import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen'))
sys.path.insert(0, ROOT)

from stages.recover_extern_decls import _with_varargs
from stages import emit_headers as eh
from stages import recover_extern_decls as red


def test_recover_varargs_append():
    d = 'extern void __cdecl foo(char *fmt);'
    assert _with_varargs(d, 'foo', {'foo'}) == 'extern void __cdecl foo(char *fmt, ...);'


def test_recover_varargs_void_and_empty():
    assert _with_varargs('extern void __cdecl foo(void);', 'foo', {'foo'}) == 'extern void __cdecl foo(...);'
    assert _with_varargs('extern void __cdecl foo();', 'foo', {'foo'}) == 'extern void __cdecl foo(...);'


def test_recover_varargs_not_in_set_untouched():
    d = 'extern void __cdecl foo(char *fmt);'
    assert _with_varargs(d, 'foo', {'bar'}) == d
    assert _with_varargs(d, 'foo', set()) == d


def test_recover_run_end_to_end(tmp_path, monkeypatch):
    # FUNCS: foo 的 sig_model；SRC: 一个裸调用 foo(x)；HDR: 空
    funcs = {'0x1000': {'name': 'foo', 'sig_model': {'return': 'void', 'cc': 'cdecl',
              'params': [{'type': 'char *'}]}}}
    funcs_path = tmp_path / 'functions.json'
    funcs_path.write_text(json.dumps(funcs), encoding='utf-8')
    src = tmp_path / 'src'
    src.mkdir()
    (src / 'a.cpp').write_text('void f() { foo(1); }\n', encoding='utf-8')
    hdr = tmp_path / 'free_functions.h'
    hdr.write_text('// header\n', encoding='utf-8')
    monkeypatch.setattr(red, 'FUNCS', str(funcs_path))
    monkeypatch.setattr(red, 'SRC', str(src))
    monkeypatch.setattr(red, 'HDR', str(hdr))
    red.run_recover_extern_decls(va_names={'foo'})
    txt = hdr.read_text(encoding='utf-8')
    assert 'foo(char *, ...);' in txt


def test_amend_comment_after_paren():
    lines = ['    char * FormatException(char *msg);  // 0x0053cef0']
    out = eh._amend_varargs_in_lines(lines, va_set={'53cef0'})
    assert '(char *msg, ...);' in out[0] and '// 0x0053cef0' in out[0]


def test_amend_void_form():
    out = eh._amend_varargs_in_lines(['    void Foo(void); // 0x1234'], va_set={'1234'})
    assert 'void Foo(...);' in out[0] and '// 0x1234' in out[0]


def test_amend_non_varargs_unchanged():
    line = '    void Foo(int a); // 0x5678'
    assert eh._amend_varargs_in_lines([line], va_set={'1234'})[0] == line


def test_fmt_params_renames_this_keyword():
    from stages.recover_extern_decls import _fmt_params
    assert _fmt_params([{'type': 'Actor *', 'name': 'this'}]) == 'Actor * _this'
    assert _fmt_params([{'type': 'CCBSystem *', 'name': 'this'}, {'type': 'int', 'name': 'flags'}]) == 'CCBSystem * _this, int flags'
