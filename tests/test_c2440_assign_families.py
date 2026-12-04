"""[#396] 赋值两侧类型族归一的通用规则。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline/gen"))
from stages.stage5_fixup import _fix_line_assign_type_families  # noqa: E402

VT = {
    "v15": {"kind": "value", "base": "unsigned long", "stars": 0},
    "i": {"kind": "value", "base": "int", "stars": 0},
    "p": {"kind": "ptr", "base": "RoleSystem", "stars": 1},
    "u": {"kind": "ptr", "base": "unsigned char", "stars": 1},
    "c": {"kind": "ptr", "base": "char", "stars": 1},
    "vp": {"kind": "ptr", "base": "void", "stars": 1},
}


def test_pointer_into_ulong_gets_cast():
    assert _fix_line_assign_type_families("  v15 = p;", VT) == "  v15 = (unsigned long)(p);"
    assert _fix_line_assign_type_families("  v15 = &p;", VT) == "  v15 = (unsigned long)(&p);"
    assert _fix_line_assign_type_families("  v15 = (int *)p;", VT) == "  v15 = (unsigned long)((int *)p);"


def test_uchar_ptr_into_char_ptr_gets_cast():
    assert _fix_line_assign_type_families("  c = u;", VT) == "  c = (char *)(u);"


def test_void_ptr_into_int_gets_cast():
    assert _fix_line_assign_type_families("  i = vp;", VT) == "  i = (int)(vp);"


def test_non_family_assign_untouched():
    assert _fix_line_assign_type_families("  v15 = 1;", VT) == "  v15 = 1;"
    assert _fix_line_assign_type_families("  i = 2;", VT) == "  i = 2;"
    # 指针→指针只加同宽 cast，语义不变
    assert _fix_line_assign_type_families("  c = p;", VT) == "  c = (char *)(p);"


def test_for_init_uchar_to_char_gets_cast():
    line = "  for ( i = &this->m_Role[0].bValid; v16 < 5 || *i; i += 892 )"
    out = _fix_line_assign_type_families(line, {"i": {"kind": "ptr", "base": "char", "stars": 1}})
    assert out.startswith("  for ( i = (char *)(&this->m_Role[0].bValid);")


def test_global_member_into_ulong_gets_cast():
    assert _fix_line_assign_type_families(
        "  reg_EBP = g_pRoleSystem;", {"reg_EBP": {"kind": "value", "base": "unsigned long", "stars": 0}}
    ) == "  reg_EBP = (unsigned long)(g_pRoleSystem);"


def test_float_expr_untouched():
    vt = {"f": {"kind": "value", "base": "unsigned long", "stars": 0}}
    assert _fix_line_assign_type_families("  f = a + b;", vt) == "  f = a + b;"
