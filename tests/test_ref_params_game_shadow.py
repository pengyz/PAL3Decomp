"""Generic bare-key shadow guard + pointer-arithmetic reference args."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in ("pipeline/gen", "pipeline", "."):
    sys.path.insert(0, str(PROJECT_ROOT / p))

from pipeline.gen.ref_params import (  # noqa: E402
    _bare_ref_name_shadowed_by_game, _fix_ref_params,
)


class _Ctx:
    sig = "void __cdecl f()"


def test_bare_getposition_is_shadowed_by_game_annotation():
    assert _bare_ref_name_shadowed_by_game("GetPosition", {0}) is True


def test_game_getposition_reference_arg_is_not_stripped():
    code = "void f()\n{\n  v1->RoleSystem::GetPosition(&(pOut[0].x), 0);\n}\n"
    assert _fix_ref_params(code) == code


def test_gbengine_getposition_qualified_form_still_strips_amp():
    code = "void f()\n{\n  v1->gbSound3DNode::GetPosition(&v);\n}\n"
    out = _fix_ref_params(code)
    assert "GetPosition(v);" in out


def test_pointer_arithmetic_reference_args_are_dereferenced():
    code = ("void f()\n{\n  gbVec3D *v7;\n  gbVec3D *v23;\n"
            "  gbRay::IsColTriangle(*v7, v7+1, v7+2, *v23);\n}\n")
    out = _fix_ref_params(code, _Ctx())
    assert "*(v7+1)" in out and "*(v7+2)" in out
