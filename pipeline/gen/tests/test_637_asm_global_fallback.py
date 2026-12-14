"""#764：__asm 操作数兜底——注册全局发 extern <type>，未注册发 static int（C2094/C2373）。"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen' / 'stages'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
import stage5_fixup as f  # noqa: E402

CODE = 'void f()\n{\n  __asm { mov eax, dword_00ABCD }\n}\n'


def test_registered_const_uses_registry_type(monkeypatch):
    monkeypatch.setattr(f, '_registered_global_types', lambda: {'dword_00ABCD': 'const unsigned int'})
    out = f._fix_637_asm_operand_decls(CODE)
    assert 'extern const unsigned int dword_00ABCD;' in out
    assert 'static int dword_00ABCD;' not in out


def test_registered_non_const_uses_registry_type(monkeypatch):
    monkeypatch.setattr(f, '_registered_global_types', lambda: {'dword_00ABCD': 'int'})
    out = f._fix_637_asm_operand_decls(CODE)
    assert 'extern int dword_00ABCD;' in out


def test_unregistered_global_still_static(monkeypatch):
    monkeypatch.setattr(f, '_registered_global_types', lambda: {})
    out = f._fix_637_asm_operand_decls(CODE)
    assert 'static int dword_00ABCD;' in out


def test_env_reverts(monkeypatch):
    monkeypatch.setattr(f, '_registered_global_types', lambda: {'dword_00ABCD': 'int'})
    monkeypatch.setenv('PAL3_DISABLE_637_ASM_GLOBAL_EXTERN', '1')
    try:
        out = f._fix_637_asm_operand_decls(CODE)
        assert 'static int dword_00ABCD;' in out
    finally:
        monkeypatch.delenv('PAL3_DISABLE_637_ASM_GLOBAL_EXTERN', raising=False)
