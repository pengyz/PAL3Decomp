"""P-A4 retired (ev_0475): stage5 must not synthesize local `char Buffer[260]`."""
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen' / 'stages'))
sys.path.insert(0, str(ROOT / 'pipeline'))

from stage5_fixup import _run_inner  # noqa: E402


def test_stage5_does_not_synthesize_local_buffer():
    src = (
        'void __thiscall CCBAttackSequen::InitCombatSlot(CCBAttackSequen *this, int roleIdx)\n'
        '{\n'
        '  sprintf(g_szCombatSlotButtonTexturePath, fmt, a, b);\n'
        '  UIPushButton::CreateFromTemplate(p, g_szCombatSlotButtonTexturePath, 0);\n'
        '}\n'
    )
    ctx = types.SimpleNamespace(
        is_free_function=False,
        cls_name='CCBAttackSequen',
        member_index=None,
        classless_names=None,
        sig='void __thiscall CCBAttackSequen::InitCombatSlot(int roleIdx)',
        is_dtor=False,
    )
    out = _run_inner(src, ctx)
    assert 'char Buffer[260]' not in out
    assert 'P-A4' not in out
    # Identifier stays unresolved (global annotation owns the binding).
    assert 'sprintf(g_szCombatSlotButtonTexturePath' in out


def test_global_annotation_matches_binary_evidence():
    globals_path = ROOT / 'data' / 'annotations' / 'globals.json'
    entry = json.loads(globals_path.read_text(encoding='utf-8'))['0x017a89e8']
    assert entry['name'] == 'g_szCombatSlotButtonTexturePath'
    assert entry['type'] == 'char[256]'
    assert entry['category'] == 'const_data'
    assert '0x4dbee1' in entry['name_note']
    assert '0x4dbef7' in entry['name_note']
    assert '0x017a8ae8' in entry['name_note']
