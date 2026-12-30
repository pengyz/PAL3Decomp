"""Generic annotation-driven PMF assignment/compare rewrites."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages.stage5_fixup import (  # noqa: E402
    _fix_pmf_annotated_assignments,
    _fix_pmf_annotated_compares,
    _fix_pmf_var_calls,
)


def test_annotated_assignment_cast_rewritten():
    code = "v2 = (unsigned int ( *)(void *))CCBStage::HandleKeyCtrl;\n"
    out = _fix_pmf_annotated_assignments(code, {'CCBStage::HandleKeyCtrl'}, is_overloaded=lambda q: False)
    assert out == "v2 = _PmfToInt(&CCBStage::HandleKeyCtrl);\n"


def test_unknown_assignment_cast_left_alone():
    code = "v2 = (unsigned int (__thiscall *)(void *))Other::Unknown;\n"
    assert _fix_pmf_annotated_assignments(code, {'CCBStage::HandleKeyCtrl'}, is_overloaded=lambda q: False) == code


def test_overloaded_assignment_left_for_614():
    code = "v2 = (unsigned int ( *)(void *))CCBSystem::PassCmdToThread;\n"
    assert _fix_pmf_annotated_assignments(
        code, {'CCBSystem::PassCmdToThread'}, is_overloaded=lambda q: True) == code


def test_annotated_compare_rewritten_before_pmf_to_int():
    code = "if ( (void (*)(CCBStage *))v7 == CCBStage::HandleKeyCtrl )\n"
    out = _fix_pmf_annotated_compares(
        code, {'CCBStage::HandleKeyCtrl'}, is_overloaded=lambda q: False)
    assert out == "if ( (void (*)(CCBStage *))v7 == (unsigned long)&CCBStage::HandleKeyCtrl )\n"


def test_overloaded_compare_left_for_614():
    code = "if ( f != CCBSystem::PassCmdToThread )\n"
    out = _fix_pmf_annotated_compares(
        code, {'CCBSystem::PassCmdToThread'}, is_overloaded=lambda q: True)
    assert out == code


def test_unknown_compare_left_alone():
    code = "if ( f != Other::Unknown )\n"
    assert _fix_pmf_annotated_compares(
        code, {'CCBStage::HandleKeyCtrl'}, is_overloaded=lambda q: False) == code


def test_repeated_pmf_var_assignments_expand_calls():
    code = (
        "void f()\n{\n"
        "  v0 = gbVFileSystem::Read;\n"
        "  v0(g_pData, &v4, 4u, (gbVFile *)this->m_pData);\n"
        "  v0(g_pData, v15, v16, (gbVFile *)this->m_pData);\n"
        "  v0 = gbVFileSystem::Read;\n"
        "}\n"
    )
    out = _fix_pmf_var_calls(code)
    assert "v0 = gbVFileSystem::Read" not in out
    assert "((gbVFileSystem *)(g_pData))->gbVFileSystem::Read(&v4, 4u, (gbVFile *)this->m_pData)" in out
    assert "((gbVFileSystem *)(g_pData))->gbVFileSystem::Read(v15, v16, (gbVFile *)this->m_pData)" in out


def test_conflicting_pmf_var_assignments_left_alone():
    code = (
        "void f()\n{\n"
        "  v0 = gbVFileSystem::Read;\n"
        "  v0 = gbVFileSystem::Init;\n"
        "  v0(g_pData, 0);\n"
        "}\n"
    )
    assert _fix_pmf_var_calls(code) == code


def test_annotated_method_names_skip_virtual_ctor_overload(monkeypatch):
    import stages.stage5_fixup as s5

    catalog = {
        'C': {
            'vt_addrs': {1},
            'methods': {
                'Virt': [{'addr': 1, 'flags': set()}],
                'Ctor': [{'addr': 2, 'flags': {'ctor'}}],
                'Dtor': [{'addr': 3, 'flags': {'dtor'}}],
                'Over': [{'addr': 4, 'flags': set()}, {'addr': 5, 'flags': set()}],
                'Ok': [{'addr': 6, 'flags': set()}],
            },
        }
    }
    monkeypatch.setattr(s5, '_pmf_target_catalog', lambda: (set(), catalog))
    assert s5._pmf_annotated_method_names() == {'C::Ok'}


def test_mixed_assignment_or_indirect_use_skips_expansion():
    code = (
        "void f()\n{\n"
        "  v21 = (unsigned long)(_PmfToInt(&CCBStage::ProcUseRecoverItem));\n"
        "  if ( a )\n"
        "    v21 = CCBStage::ProcTurnToRole;\n"
        "  v30 = v21;\n"
        "}\n"
    )
    assert _fix_pmf_var_calls(code) == code


def test_member_pointer_call_is_expanded():
    code = (
        "void f()\n{\n"
        "  void (PtrArray::*v5)(void *, unsigned int, gbVFile *);\n"
        "  v5 = gbVFileSystem::Read;\n"
        "  (((PtrArray *)(g_pVFileSys))->*v5)(&v4[68], 4u, gbVFile);\n"
        "}\n"
    )
    out = _fix_pmf_var_calls(code)
    assert "v5 = gbVFileSystem::Read" not in out
    assert "((gbVFileSystem *)(g_pVFileSys))->gbVFileSystem::Read(&v4[68], 4u, gbVFile)" in out


def test_single_argument_direct_call_expands():
    code = (
        "void f()\n{\n"
        "  v0 = gbVFileSystem::Read;\n"
        "  v0(g_pData);\n"
        "}\n"
    )
    out = _fix_pmf_var_calls(code)
    assert "v0 = gbVFileSystem::Read" not in out
    assert "((gbVFileSystem *)(g_pData))->gbVFileSystem::Read()" in out


def test_zero_argument_direct_call_skips_expansion():
    code = (
        "void f()\n{\n"
        "  v0 = gbVFileSystem::Read;\n"
        "  v0();\n"
        "}\n"
    )
    assert _fix_pmf_var_calls(code) == code


def test_string_and_comment_occurrences_not_treated_as_calls():
    code = (
        "void f()\n{\n"
        "  v0 = gbVFileSystem::Read;\n"
        '  printf("v0(x,y)");\n'
        "  // v0(x,y)\n"
        "}\n"
    )
    assert _fix_pmf_var_calls(code) == code


def test_multiple_vars_offsets_recomputed_after_expansion():
    code = (
        "void f()\n{\n"
        "  v0 = gbVFileSystem::Read;\n"
        "  v0(g_pData);\n"
        "  v1 = gbVFileSystem::Read;\n"
        "  v1(g_pData);\n"
        "}\n"
    )
    out = _fix_pmf_var_calls(code)
    assert "v0 = gbVFileSystem::Read" not in out
    assert "v1 = gbVFileSystem::Read" not in out
    assert out.count("->gbVFileSystem::Read()") == 2


def test_nested_same_var_call_skips_before_assignment_delete():
    code = (
        "void f()\n{\n"
        "  v0 = Cls::M;\n"
        "  v0(v0(x), y);\n"
        "}\n"
    )
    assert _fix_pmf_var_calls(code) == code
