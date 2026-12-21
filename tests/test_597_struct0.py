"""#597 stage5 规则回归：STRUCT0/PTRTRIPLE 第二形退役（fail-closed），FLOATPTR/PTRADD/PTRTRIPLE 第一形保留。"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location(
    'gen.stages.stage5_fixup', str(ROOT / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
_s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_s5)


def test_open_scene_file_int_ctor_not_become_float_bit_write():
    """UIBigMap v44 是 int 构造/字节偏移，不能被 STRUCT0 改成 float 位型写。"""
    src = (
        'void f()\n'
        '{\n'
        '  OpenSceneFile v44;\n'
        '  v44 = (OpenSceneFile)(element - (_DWORD)v4);\n'
        '  v46 = *((gbVec3D *)((char *)v46 + *(_DWORD *)&v44));\n'
        '}\n'
    )
    out = _s5._fix_597_rules(src)
    assert out == src
    assert '*(float *)&v44' not in out
    assert 'v44 = (OpenSceneFile)(element - (_DWORD)v4);' in out
    assert '*(_DWORD *)&v44' in out


def test_struct0_retired_keeps_scalar_assignments_fail_closed():
    """RoleSystem pTargetPos 的 0.0 / v7 是标量写，不能被猜成 memset / float 位型写。"""
    src = (
        'void f()\n'
        '{\n'
        '  struct gbVec3D pTargetPos;\n'
        '  int v11;\n'
        '  float v12;\n'
        '  pTargetPos = 0.0;\n'
        '  pTargetPos = v7;\n'
        '}\n'
    )
    out = _s5._fix_597_rules(src)
    assert out == src
    assert 'memset(&pTargetPos' not in out
    assert '*(float *)&pTargetPos' not in out


def test_struct0_retired_even_for_safe_zero_init_shape():
    """零初始化形状也不再由文本规则猜测；真正 struct 零初始化由 Hex-Rays 直接给 memset。"""
    src = (
        'void f()\n'
        '{\n'
        '  struct gbVec3D v24;\n'
        '  v24 = 0.0;\n'
        '}\n'
    )
    out = _s5._fix_597_rules(src)
    assert out == src
    assert 'memset(' not in out


def test_floatptr_rule_preserved():
    src = 'void f()\n{\n  float *v1;\n  v1 = 3.0f;\n}\n'
    out = _s5._fix_597_rules(src)
    assert 'float v1; // [#597] Hex-Rays x87 stale float* lvar' in out
    assert 'float *v1;' not in out


def test_ptradd_rule_preserved():
    src = (
        'void f()\n'
        '{\n'
        '  char *v1;\n'
        '  char *v2;\n'
        '  v2 = (char *)&g + (v1 + 4);\n'
        '}\n'
    )
    out = _s5._fix_597_rules(src)
    assert '(char *)(v1 + 4)' in out


def test_ptrtriple_second_form_retired_untouched():
    src = (
        'void f()\n'
        '{\n'
        '  char *a;\n'
        '  char *b;\n'
        '  char *c;\n'
        '  a = (char *)a + (char *)b - (char *)c;\n'
        '}\n'
    )
    out = _s5._fix_597_rules(src)
    assert out == src
    assert '((char *)b - (char *)c)' not in out


def test_ptrtriple_first_form_preserved():
    src = (
        'void f()\n'
        '{\n'
        '  char *v1;\n'
        '  char *b;\n'
        '  char *c;\n'
        '  b = (char *)&g +(char *)(v1 + 4) - (char *)c;\n'
        '}\n'
    )
    out = _s5._fix_597_rules(src)
    assert '+((char *)(v1 + 4) - (char *)c)' in out


def test_597_rules_env_kill_switch(monkeypatch):
    src = 'void f()\n{\n  float *v1;\n  v1 = 3.0f;\n}\n'
    monkeypatch.setenv('PAL3_DISABLE_597_RULES', '1')
    assert _s5._fix_597_rules(src) == src
