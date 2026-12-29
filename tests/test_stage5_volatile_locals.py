"""Generic cleanup for Hex-Rays-propagated volatile local temporaries."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_volatile_locals  # noqa: E402


def test_strips_only_observed_scalar_temporary_shape():
    code = """void CCBAI::Reset()
{
  volatile int v1; // eax
  volatile unsigned int v2; // ecx
  volatile int v3; // edx
  volatile int v4; // eax
  v1 = dword_56FBA0;
  dword_17A89D8 = v1 + 82;
}
"""
    out = _fix_volatile_locals(code)
    assert out == """void CCBAI::Reset()
{
  int v1; // eax
  volatile unsigned int v2; // ecx
  int v3; // edx
  int v4; // eax
  v1 = dword_56FBA0;
  dword_17A89D8 = v1 + 82;
}
"""


def test_preserves_pointer_array_function_pointer_and_struct_members():
    code = """void f()
{
  volatile int *p;
  volatile int a[4];
  volatile int (*fp)(void);
  struct S { volatile int x; };
  volatile int count;
}
"""
    assert _fix_volatile_locals(code) == code


def test_preserves_storage_class_variants_in_any_order():
    code = """void f()
{
  extern volatile int g;
  static volatile int s;
  volatile static int s2;
  volatile extern int e;
  volatile typedef int T;
}
"""
    assert _fix_volatile_locals(code) == code


def test_preserves_signatures_expressions_and_multiline_declarations():
    code = """volatile int *f(volatile int *p)
{
  volatile int
  v1;
  return (volatile int *)p;
}
"""
    assert _fix_volatile_locals(code) == code


def test_is_idempotent():
    code = """void f()
{
  volatile int v1; // eax
  int v2; // ecx
}
"""
    once = _fix_volatile_locals(code)
    assert once == _fix_volatile_locals(once)
