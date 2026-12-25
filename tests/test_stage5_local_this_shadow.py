import re
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
for _p in (str(_REPO), str(_REPO / 'pipeline' / 'gen'), str(_REPO / 'pipeline' / 'gen' / 'stages')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from pipeline.gen.stages.stage5_fixup import _rename_local_this_shadow


def test_local_this_shadow_no_alias_collision():
    code = (
        "void C::f()\n{\n"
        "  char *this; // eax\n"
        "  this = GetString();\n"
        "  if (this) use(this);\n"
        "}\n"
    )
    out = _rename_local_this_shadow(code)
    assert "char *_this;" in out
    assert "_this = GetString();" in out
    assert "C *_this = this;" not in out
    assert re.search(r'(?m)^\s*this\s*=', out) is None


def test_return_this_is_not_a_local_declaration():
    code = (
        "void *C::f()\n{\n"
        "  memset(this, 0, 4);\n"
        "  return this;\n"
        "}\n"
    )
    assert _rename_local_this_shadow(code) == code


def test_keep_object_this_when_used():
    code = (
        "void C::f()\n{\n"
        "  char *this; // eax\n"
        "  this = GetString();\n"
        "  this->m_x = 1;\n"
        "}\n"
    )
    assert _rename_local_this_shadow(code) == code


def test_delete_this_not_renamed():
    code = "void C::f()\n{\n  delete this;\n}\n"
    assert _rename_local_this_shadow(code) == code


def test_string_and_comment_this_preserved():
    code = (
        "void C::f()\n{\n"
        "  char *this; // this comment\n"
        "  this = GetString();\n"
        '  printf("this");\n'
        "  /* this is not code */\n"
        "}\n"
    )
    out = _rename_local_this_shadow(code)
    assert "char *_this;" in out
    assert 'printf("this");' in out
    assert "/* this is not code */" in out
    assert 'printf("_this");' not in out


def test_local_this_name_collision_and_idempotent():
    code = (
        "void C::f()\n{\n"
        "  char *this;\n"
        "  char *_this;\n"
        "  this = GetString();\n"
        "}\n"
    )
    out = _rename_local_this_shadow(code)
    assert "char *_this_;" in out
    assert "_this_ = GetString();" in out
    assert _rename_local_this_shadow(out) == out
