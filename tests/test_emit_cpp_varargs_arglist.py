"""[varargs-method-defn / varargs-ArgList 2026-12-20] codegen helpers (ev_0445)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import emit_cpp  # noqa: E402


def test_varargs_method_def_adds_ellipsis():
    code = 'char Combat::LogMessage(char *a1, int nY, char *szFormat)\n{\n  return 0;\n}'
    out = emit_cpp._append_varargs_to_method_def(code, 'Combat', 'LogMessage')
    assert 'char Combat::LogMessage(char *a1, int nY, char *szFormat, ...)' in out
    # idempotent
    assert emit_cpp._append_varargs_to_method_def(out, 'Combat', 'LogMessage') == out


def test_varargs_method_def_void_becomes_ellipsis():
    code = 'void Foo::Bar(void)\n{\n}'
    out = emit_cpp._append_varargs_to_method_def(code, 'Foo', 'Bar')
    assert 'void Foo::Bar(...)' in out


def test_varargs_arglist_uses_last_named_param():
    code = (
        'char Combat::LogMessage(char *a1, int a2, int nY, char *szFormat, ...)\n'
        '{\n'
        '  char ArgList; // [esp+0x14] [ebp+0x14] BYREF\n'
        '  vsprintf(buf, szFormat, &ArgList);\n'
        '  return 0;\n'
        '}'
    )
    out = emit_cpp._fix_varargs_arglist(code)
    assert 'char ArgList' not in out
    assert '&ArgList' not in out
    assert '((char *)&szFormat + sizeof(szFormat))' in out
    assert 'vsprintf(buf, szFormat, ((char *)&szFormat + sizeof(szFormat)));' in out


def test_varargs_arglist_requires_positive_ebp_and_varargs():
    neg = (
        'void Foo::Bar(char *fmt, ...)\n{\n'
        '  char ArgList; // [esp+0x404] [ebp-0x40C] BYREF\n'
        '  use(&ArgList);\n'
        '}'
    )
    assert emit_cpp._fix_varargs_arglist(neg) == neg
    nonva = (
        'void Foo::Bar(char *fmt)\n{\n'
        '  char ArgList; // [esp+0x14] [ebp+0x14] BYREF\n'
        '  use(&ArgList);\n'
        '}'
    )
    assert emit_cpp._fix_varargs_arglist(nonva) == nonva


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding='utf-8')


def test_varargs_helpers_touch_only_expected_vars():
    code = (
        'FILE *LogMessage(char *Format, ...)\n'
        '{\n'
        '  char ArgList; // [esp+0xC] [ebp+0x8] BYREF\n'
        '  vsprintf(buf, Format, &ArgList);\n'
        '  return 0;\n'
        '}'
    )
    out = emit_cpp._fix_varargs_arglist(code)
    assert 'FILE *LogMessage(char *Format, ...)' in out
    assert '((char *)&Format + sizeof(Format))' in out
