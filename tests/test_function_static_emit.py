"""#661 函数内 static 发射：注解语法的单测（不跑整树）。"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))

from stages import emit_cpp as E  # noqa: E402


def _seed(cls, addr, items):
    E._FN_STATICS_CACHE[(cls or '', str(addr).lower())] = items


def test_member_injection():
    _seed('CCBStage', '0x00503020', [
        {'name': 'g_CCBStageState', 'type': 'unsigned char', 'init': '0'},
        {'name': 'g_nCBStageFlags', 'type': 'int[8]', 'init': '{0}'},
    ])
    src = 'void CCBStage::ResetAll()\n{\n  v1 = 1;\n}\n'
    out = E._inject_function_statics(src, '0x00503020', 'CCBStage')
    assert 'static unsigned char g_CCBStageState = 0;' in out
    assert 'static int g_nCBStageFlags[8] = {0};' in out
    # 声明在体首（函数名行之后）
    assert out.index('g_CCBStageState') < out.index('v1 = 1;')


def test_free_injection():
    _seed(None, '0x004c0c10', [
        {'name': 'g_fSceneRoleTransitionProgress', 'type': 'float', 'init': '0.0f'},
    ])
    src = 'void __cdecl RenderTarget2_SceneRoleCallback(int)\n{\n  g_fSceneRoleTransitionProgress = 1.0f;\n}\n'
    out = E._inject_function_statics(src, '0x004c0c10')
    assert 'static float g_fSceneRoleTransitionProgress = 0.0f;' in out


def test_no_init_emits_plain_static():
    _seed(None, '0x00401810', [{'name': 'g_n', 'type': 'int'}])
    src = 'int F(void)\n{\n  return g_n;\n}\n'
    out = E._inject_function_statics(src, '0x00401810')
    assert 'static int g_n;' in out
    assert '= ' not in out.split('static int g_n;')[0][-20:]


def test_absent_annotation_leaves_code_unchanged():
    src = 'int F(void)\n{\n  return 0;\n}\n'
    assert E._inject_function_statics(src, '0x00ffffff') == src


def test_disable_env(monkeypatch):
    _seed(None, '0x00401810', [{'name': 'g_n', 'type': 'int'}])
    src = 'int F(void)\n{\n  return 0;\n}\n'
    monkeypatch.setenv('PAL3_DISABLE_FN_STATICS', '1')
    assert E._inject_function_statics(src, '0x00401810') == src


def test_malformed_entry_skipped():
    _seed(None, '0x00401810', [{'name': 'g_bad'}, {'type': 'int'}])
    src = 'int F(void)\n{\n  return 0;\n}\n'
    assert E._inject_function_statics(src, '0x00401810') == src
