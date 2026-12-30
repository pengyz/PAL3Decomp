"""C2664 cleanup regression: removed per-function rules stay no-ops; BinkOpen rule remains."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline' / 'gen', ROOT / 'pipeline' / 'gen' / 'stages', ROOT / 'pipeline'):
    sys.path.insert(0, str(p))

from stage5_fixup import _fix_c2664_named_calls  # noqa: E402


def test_removed_refexpr_rule_is_noop():
    src = 'if ( gbRay::IsColTriangle(*v7, v7 + 1, v7 + 2, v23) )'
    assert _fix_c2664_named_calls(src) == src


def test_removed_member_rule_is_noop():
    src = 'if ( !p->PalScriptMgr::CmdUpdateRolePath(reg_EBX, q) )'
    assert _fix_c2664_named_calls(src) == src


def test_removed_fileptr_rule_is_noop():
    src = 'LoadAudioFromFile(a, (int)v7, b);'
    assert _fix_c2664_named_calls(src) == src


def test_multiline_binkopen_is_merged_and_fixed():
    src = 'h = BinkOpen(\n    m_dwCPKHandle,\n    x | y);'
    out = _fix_c2664_named_calls(src)
    assert '(void *)(m_dwCPKHandle)' in out
    assert '\n' not in out


def test_legacy_switch_keeps_multiline_unmerged(monkeypatch):
    monkeypatch.setenv('PAL3_DISABLE_504_C2664', '1')
    src = 'h = BinkOpen(\n    m_dwCPKHandle,\n    x | y);'
    out = _fix_c2664_named_calls(src)
    assert '\n' in out and '(void *)' not in out


def test_definition_line_is_not_rewritten():
    src = 'int PalScriptMgr::CmdUpdateRolePath(float *pfVal, float *pfVal2)'
    assert _fix_c2664_named_calls(src) == src
