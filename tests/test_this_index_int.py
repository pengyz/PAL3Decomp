"""Generic this[N] int-store rewrite uses the function's class size."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import _fix_this_index_int  # noqa: E402


def test_uses_context_class_size_for_int_store():
    code = 'void MiniGame1::Render()\n{\n  int v4;\n  v4 = this[2];\n  if ( v4 ) {}\n}\n'
    out = _fix_this_index_int(code, 'MiniGame1')
    assert 'v4 = *(int *)((char *)this + 2 * sizeof(MiniGame1));' in out
    assert 'this[2]' not in out


def test_requires_int_declaration_and_class_context():
    code = 'void f()\n{\n  int v;\n  v = this[3];\n}\n'
    assert _fix_this_index_int(code, None) == code
    code2 = 'void f()\n{\n  long v;\n  v = this[3];\n}\n'
    assert _fix_this_index_int(code2, 'Other') == code2

def test_comments_and_strings_are_not_rewritten():
    code = """void MiniGame1::Render()
{
  int v4;
  // v4 = this[2];
  printf("v4 = this[2];");
  v4 = this[2];
}
"""
    out = _fix_this_index_int(code, 'MiniGame1')
    assert '// v4 = this[2];' in out
    assert 'printf("v4 = this[2];");' in out
    assert 'v4 = *(int *)((char *)this + 2 * sizeof(MiniGame1));' in out


def test_shadowed_declaration_is_not_rewritten():
    code = """void MiniGame1::Render()
{
  int v4;
  {
    float v4;
    v4 = this[2];
  }
  v4 = this[2];
}
"""
    out = _fix_this_index_int(code, 'MiniGame1')
    # two declarations of v4 => fail closed, no rewrite
    assert out == code

def test_pointer_shadow_declaration_is_not_rewritten():
    code = """void MiniGame1::Render()
{
  int v4;
  {
    float *v4;
    v4 = this[2];
  }
  v4 = this[2];
}
"""
    assert _fix_this_index_int(code, 'MiniGame1') == code


def test_array_shadow_declaration_is_not_rewritten():
    code = """void MiniGame1::Render()
{
  int v4;
  {
    float v4[4];
    v4 = this[2];
  }
  v4 = this[2];
}
"""
    assert _fix_this_index_int(code, 'MiniGame1') == code

def test_multidimensional_array_shadow_is_not_rewritten():
    code = """void MiniGame1::Render()
{
  int v4;
  {
    float v4[2][2];
    v4 = this[2];
  }
  v4 = this[2];
}
"""
    assert _fix_this_index_int(code, 'MiniGame1') == code

