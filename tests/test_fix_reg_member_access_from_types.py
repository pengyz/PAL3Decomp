"""R15 单测：stage5 `fix_reg_member_access_from_types`（reg_X-> 补指针铸）。

病灶：F83 把寄存器伪名提升为 `unsigned long reg_EDI`，但 decomp 保留了
`reg_EDI->member` 成员访问 ⇒ C2227。赋值 RHS 有显式指针铸或指向 globals.h
已知指针全局时，可按该类型补 `((T *)reg_X)->`（同宽指针回转，位恒等）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from pipeline.gen.stages import stage5_fixup as s5  # noqa: E402


def test_explicit_ptr_cast_assignment(monkeypatch):
    monkeypatch.setattr(s5, '_GLOBALS_H_TYPES', {})
    src = (
        'void f()\n{\n'
        '  unsigned long reg_ECX = 0;\n'
        '  reg_ECX = (unsigned long)((PathObj *)*((_DWORD *)&this->x + 198));\n'
        '  totallength = (float)(unsigned long)(reg_ECX->totallength);\n'
        '}\n'
    )
    out = s5.fix_reg_member_access_from_types(src)
    assert '((PathObj *)reg_ECX)->totallength' in out


def test_global_pointer_assignment(monkeypatch):
    monkeypatch.setattr(s5, '_GLOBALS_H_TYPES', {'g_pRoleSystem': 'RoleSystem *'})
    src = (
        'void f()\n{\n'
        '  unsigned long reg_EDI = 0;\n'
        '  reg_EDI = (unsigned long)(g_pRoleSystem);\n'
        '  reg_EDI->m_fPosX = 1.0;\n'
        '}\n'
    )
    out = s5.fix_reg_member_access_from_types(src)
    assert '((RoleSystem *)reg_EDI)->m_fPosX' in out


def test_non_pointer_assignment_not_rewritten(monkeypatch):
    monkeypatch.setattr(s5, '_GLOBALS_H_TYPES', {})
    src = (
        'void f()\n{\n'
        '  unsigned long reg_EDI = 0;\n'
        '  reg_EDI = (unsigned long)((int)(&this->x + 1));\n'
        '  reg_EDI->m_fPosX = 1.0;\n'
        '}\n'
    )
    out = s5.fix_reg_member_access_from_types(src)
    assert 'reg_EDI->m_fPosX' in out
    assert '((int *)reg_EDI)' not in out


def test_unary_deref_read_and_write(monkeypatch):
    monkeypatch.setattr(s5, '_GLOBALS_H_TYPES', {})
    src = (
        'void f()\n{\n'
        '  unsigned long reg_EBP = 0;\n'
        '  reg_EBP = (unsigned long)((float *)(&this->nRoleID + 20));\n'
        '  *reg_EBP = p.x;\n'
        '  v148 = *reg_EBP;\n'
        '  v2 = a * reg_EBP;\n'
        '}\n'
    )
    out = s5.fix_reg_member_access_from_types(src)
    assert '*(float *)reg_EBP = p.x;' in out
    assert 'v148 = *(float *)reg_EBP;' in out
    assert 'v2 = a * reg_EBP;' in out


def test_unary_deref_et_placeholder_left_alone(monkeypatch):
    monkeypatch.setattr(s5, '_GLOBALS_H_TYPES', {})
    src = (
        'void f()\n{\n'
        '  unsigned long reg_EBP = 0;\n'
        '  reg_EBP = (unsigned long)((float *)(&this->x));\n'
        '  *reg_EBP = _ET1;\n'
        '}\n'
    )
    out = s5.fix_reg_member_access_from_types(src)
    assert '  *reg_EBP = _ET1;' in out


def test_unary_deref_local_pointer_assignment(monkeypatch):
    """reg_X 的 RHS 是局部指针变量时，必须沿用其指针型补铸解引用。

    实测 loss-scene：MiniGame3Update 的 `_ESI = v1`（v1: ArcSceneObject**/int*）
    在 F83 后成 `reg_ESI = (unsigned long)v1`，后续 `*reg_ESI` 无 type 状态
    ⇒ C2100 illegal indirection。追加 local_types 后应得 `*(int *)reg_ESI`。
    """
    monkeypatch.setattr(s5, '_GLOBALS_H_TYPES', {})
    src = (
        'void f()\n{\n'
        '  unsigned long reg_ESI = 0;\n'
        '  int *v1; // ecx\n'
        '  reg_ESI = (unsigned long)v1;\n'
        '  x = *reg_ESI;\n'
        '  y = *((_BYTE *)reg_ESI + 36);\n'
        '  z = ((Actor *)*reg_ESI)->SetParam(1);\n'
        '}\n'
    )
    out = s5.fix_reg_member_access_from_types(src)
    assert 'x = *(int *)reg_ESI;' in out
    assert 'y = *((_BYTE *)reg_ESI + 36);' in out
    assert 'z = (((Actor *)*(int *)reg_ESI))->SetParam(1);' in out or 'z = ((Actor *)*(int *)reg_ESI)->SetParam(1);' in out


def test_state_reset_between_functions(monkeypatch):
    monkeypatch.setattr(s5, '_GLOBALS_H_TYPES', {'g_pRoleSystem': 'RoleSystem *'})
    src = (
        'void f()\n{\n'
        '  unsigned long reg_EDI = 0;\n'
        '  reg_EDI = (unsigned long)(g_pRoleSystem);\n'
        '  reg_EDI->m_fPosX = 1.0;\n'
        '}\n'
        'void g()\n{\n'
        '  reg_EDI->m_fPosX = 2.0;\n'
        '}\n'
    )
    out = s5.fix_reg_member_access_from_types(src)
    assert out.count('((RoleSystem *)reg_EDI)') == 1
    assert '  reg_EDI->m_fPosX = 2.0;' in out
