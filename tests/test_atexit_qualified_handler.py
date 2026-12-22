"""Stage-5 atexit declaration detection accepts global `::`-qualified handlers.

The regex in emit_cpp only feeds forward-declaration sizing; it does not
rewrite the atexit call.  Qualified member forms must remain unmatched.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import emit_cpp  # noqa: E402


def test_collect_atexit_handlers_accepts_bare_and_global_qualified():
    code = (
        'void F() {\n'
        '  atexit(Foo);\n'
        '  atexit(::Foo);\n'
        '  atexit(DestroyEffect);\n'
        '  std::atexit( ::DestroyEffect );\n'
        '  atexit(::sub_1234);\n'
        '  atexit(Cls::DestroyEffect);\n'
        '}\n'
    )
    assert emit_cpp._collect_atexit_handlers(code) == {'Foo', 'DestroyEffect', 'sub_1234'}


def test_collect_atexit_handlers_rejects_member_and_namespace_member_forms():
    for code in (
        'atexit(::Cls::Method);',
        'std::atexit(Cls::Method);',
        'atexit(::ns::Foo);',
    ):
        assert emit_cpp._collect_atexit_handlers(code) == set()


def test_atexit_recognition_does_not_rewrite_call_text():
    code = (
        'void F() {\n'
        '  atexit(::Foo);\n'
        '  atexit(Foo);\n'
        '  atexit(::Cls::Method);\n'
        '  std::atexit(Cls::Method);\n'
        '  atexit(::ns::Foo);\n'
        '}\n'
    )
    assert emit_cpp._collect_atexit_handlers(code) == {'Foo'}
    assert emit_cpp._strip_nullsub_calls(code) == code
    assert emit_cpp._atexit_member_ref_rewrite(code) == code


def test_qualified_atexit_handler_uses_void_declaration():
    # `nullsub_15` is in collect_undefined_refs(); once `atexit(::nullsub_15)`
    # is recognized, the atexit branch must win over the variadic nullsub form.
    code = 'void F()\n{\n  atexit(::nullsub_15);\n}\n'
    out = emit_cpp.generate_forward_decls(code)
    assert 'void __cdecl nullsub_15(void);' in out
    assert 'void __cdecl nullsub_15(...);' not in out
