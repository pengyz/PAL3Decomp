"""#504: C2664 生成器桶四条规则的单测（ref 表达式 / 成员下标 / fileptr 替换 / 多行合并）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen' / 'stages'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline'))

from stage5_fixup import _fix_c2664_named_calls  # noqa: E402


def test_ref_expression_is_dereferenced():
    src = 'if ( gbRay::IsColTriangle(*v7, v7 + 1, v7 + 2, v23) )'
    out = _fix_c2664_named_calls(src)
    assert '*(v7 + 1)' in out and '*(v7 + 2)' in out
    assert '*v7' in out          # 已解引用不二次包裹
    assert ',v23' in out.replace(' ', '') or 'v23' in out


def test_member_rule_index_shifted():
    src = 'if ( !p->PalScriptMgr::CmdUpdateRolePath(reg_EBX, q) )'
    out = _fix_c2664_named_calls(src)
    assert '(float *)(reg_EBX)' in out
    assert '(float *)(q)' not in out   # 第二参已是 float*，不应再包


def test_scalar_cast_replaced_by_fileptr():
    src = 'LoadAudioFromFile(a, (int)v7, b);'
    out = _fix_c2664_named_calls(src)
    assert '(FILE *)(v7)' in out
    assert '(int)v7' not in out


def test_multiline_call_is_merged_and_fixed():
    src = 'h = BinkOpen(\n    m_dwCPKHandle,\n    x | y);'
    out = _fix_c2664_named_calls(src)
    assert '(void *)(m_dwCPKHandle)' in out
    assert '\n' not in out


def test_legacy_switch_restores_old_behavior(monkeypatch):
    monkeypatch.setenv('PAL3_DISABLE_504_C2664', '1')
    src = 'LoadAudioFromFile(a, (int)v7, b);'
    assert '(FILE *)' not in _fix_c2664_named_calls(src)


def test_definition_line_is_not_rewritten():
    src = 'int PalScriptMgr::CmdUpdateRolePath(float *pfVal, float *pfVal2)'
    assert _fix_c2664_named_calls(src) == src
