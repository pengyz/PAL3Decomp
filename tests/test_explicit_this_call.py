"""Retained unit tests for the legacy explicit-this arity helpers.

`_fix_explicit_this_calls` was retired (#682); the live 531 fixer is covered by
`tests/test_531_explicit_this_calls.py`.  These helpers are pure and remain
imported by older consumers, so keep their contracts locked here.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in ("pipeline/gen", "pipeline", "."):
    sys.path.insert(0, str(PROJECT_ROOT / p))

from stages.stage5_fixup import _sig_arity, rewrite_explicit_this_call  # noqa: E402


def test_sig_arity_forms():
    assert _sig_arity('int __thiscall(int nVal, int nVal2)') == (2, True)
    assert _sig_arity('void __thiscall()') == (0, True)
    assert _sig_arity('int __thiscall(...)') == (None, True)
    assert _sig_arity('void __cdecl(int, int)') == (None, False)      # 非 thiscall ⇒ 不参与
    assert _sig_arity(None) == (None, False)
    assert _sig_arity('') == (None, False)
    # 形参里有函数指针/逗号 ⇒ 按配平计数
    assert _sig_arity('int __thiscall(int (*)(int, int), char)') == (2, True)


def test_pure_function_returns_none_when_arity_mismatch():
    # 形参 1、实参 3 ⇒ 既不是"对齐"也不是"多一个 this" ⇒ 不动
    assert rewrite_explicit_this_call('C', 'M', 'a, b, c', 'void __thiscall(int)') is None
    # 形参 1、实参 1 ⇒ 对齐 ⇒ 不动
    assert rewrite_explicit_this_call('C', 'M', 'a', 'void __thiscall(int)') is None
    # 形参 1、实参 2 ⇒ 恰多一个 this ⇒ 改写
    assert rewrite_explicit_this_call('C', 'M', 'a, b', 'void __thiscall(int)') == \
        '((C *)a)->M(b)'
    # 形参 0、实参 1 ⇒ 改写为空参调用
    assert rewrite_explicit_this_call('C', 'M', 'a', 'void __thiscall()') == '((C *)a)->M()'
