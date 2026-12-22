"""[ev_0508] 退役按名字推断无参桩/剥 this 的 fail-open 规则（emit_cpp）。

病灶层：emit_cpp 旧判据只看名字形（compiler_init_<hex> /
compiler_global_init_* / _?todo_<hex>），对未注解名字合成 `void name(void)`
声明并从调用剥除首个 `this`；这只是按符号名猜 ABI，会掩盖真实签名错误。
现改为 fail-closed：未注解调用不改写声明/实参，交给编译/链接门禁报告。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import emit_cpp  # noqa: E402


def test_is_noarg_stub_is_retired_for_unannotated_names():
    for name in (
        'compiler_init_00ABCDEF',
        'compiler_global_init_some_entry',
        'todo_00ABCDEF',
        '_todo_00ABCDEF',
    ):
        assert emit_cpp._is_noarg_stub(name) is False


def test_unannotated_calls_keep_this_argument():
    for code in (
        'void F()\n{\n  compiler_init_00ABCDEF(this, 1);\n}\n',
        'void F()\n{\n  compiler_global_init_some_entry(this);\n}\n',
        'void F()\n{\n  todo_00ABCDEF(this);\n}\n',
        'void F()\n{\n  _todo_00ABCDEF(this, value);\n}\n',
    ):
        assert emit_cpp.strip_noarg_stub_this_args(code) == code


def test_annotated_compiler_init_calls_keep_arguments():
    # 已注解的四个 compiler_init 由 store.free_func_sigs 提供声明（:415-416），
    # 不再走名字判据；这里确认调用实参原样保留（含 this 的情形）。
    for name in (
        'compiler_init_005090A0',
        'compiler_init_00509230',
        'compiler_init_00511CA0',
        'compiler_init_00512420',
    ):
        code = 'void F()\n{\n  %s(this);\n}\n' % name
        assert emit_cpp.strip_noarg_stub_this_args(code) == code
        assert emit_cpp._is_noarg_stub(name) is False


def test_unannotated_todo_call_does_not_synthesize_noarg_decl():
    code = 'void F()\n{\n  todo_00532A30(this);\n}\n'
    out = emit_cpp.generate_forward_decls(code)
    assert 'todo_00532A30' not in out
    assert 'no-arg compiler stub' not in out
