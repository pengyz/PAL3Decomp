import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
from pipeline.gen.stages.stage5_fixup import _inline_single_use_call_receiver  # noqa: E402


def test_inline_getinstance_receiver_restores_order():
    src = (
        'void PalScript::Op_AddSkill()\n'
        '{\n'
        '  ScreenEffect *Instance; // eax\n'
        '\n'
        '  Instance = (ScreenEffect *)ScreenEffectMgr::GetInstance();\n'
        '  if ( (((ScreenEffectMgr *)Instance))->ScreenEffectMgr::ProcessEffect(1) )\n'
        '    PalScriptMgr::NotifyEvent();\n'
        '}\n'
    )
    out = _inline_single_use_call_receiver(src, None)
    assert 'ScreenEffect *Instance' not in out
    assert '(ScreenEffect *)ScreenEffectMgr::GetInstance()' in out
    assert '->ScreenEffectMgr::ProcessEffect(1)' in out


def test_two_uses_not_inlined():
    src = (
        'void f()\n{\n'
        '  ScreenEffect *Instance;\n'
        '  Instance = (ScreenEffect *)ScreenEffectMgr::GetInstance();\n'
        '  if (Instance->A()) Instance->B();\n'
        '}\n'
    )
    assert _inline_single_use_call_receiver(src, None) == src


def test_branch_between_def_and_use_not_inlined():
    src = (
        'void f()\n{\n'
        '  ScreenEffect *Instance;\n'
        '  Instance = (ScreenEffect *)ScreenEffectMgr::GetInstance();\n'
        '  if (g) return;\n'
        '  Instance->A();\n'
        '}\n'
    )
    assert _inline_single_use_call_receiver(src, None) == src


def test_address_of_temp_not_inlined():
    src = (
        'void f()\n{\n'
        '  ScreenEffectMgr *v49;\n'
        '  v49 = (ScreenEffectMgr *)ScreenEffectMgr::GetInstance();\n'
        '  ((*(ScreenEffectMgr **)&v49))->ScreenEffectMgr::UpdateFrontEffect();\n'
        '}\n'
    )
    assert _inline_single_use_call_receiver(src, None) == src


def test_inline_zero_arg_non_getinstance_receiver():
    src = (
        'void MiniGame3::PushPopStack(gbMatrixStack *arg)\n'
        '{\n'
        '  gbMatrixStack *v1; // eax\n'
        '\n'
        '  v1 = (gbMatrixStack *)MiniGame3::GetMatrixStack();\n'
        '  v1->Push(arg);\n'
        '}\n'
    )
    out = _inline_single_use_call_receiver(src, None)
    assert 'gbMatrixStack *v1' not in out
    assert '(gbMatrixStack *)MiniGame3::GetMatrixStack()' in out
    assert '->Push(arg)' in out


def test_nonzero_arg_call_receiver_not_inlined():
    src = (
        'void f()\n{\n'
        '  StackMgr *v1;\n'
        '  v1 = (StackMgr *)StackMgr::GetTop(1);\n'
        '  v1->Push(0);\n'
        '}\n'
    )
    assert _inline_single_use_call_receiver(src, None) == src
