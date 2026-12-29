#!/usr/bin/env python3
"""Stage5 bool/FP return-form fixups (function-scoped, micro-verified)."""
import importlib.util
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location('stage5_bool_return_under_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)


def _ctx(cls_name, method_name):
    return SimpleNamespace(cls_name=cls_name, method_name=method_name, is_free_function=False)


def test_all_table_entries_apply():
    for key, pairs in s5._BOOL_RETURN_FORMS_BY_METHOD.items():
        code = ''.join(old + '\n' for old, _new in pairs)
        out = s5._fix_bool_return_forms(code, _ctx(*key))
        assert out != code, key
        for old, new in pairs:
            assert old not in out, (key, old)
            assert new in out, (key, new)


def test_scope_is_function_local():
    old = s5._BOOL_RETURN_FORMS_BY_METHOD[('PAL_GDB', 'IsItemEquipment')][0][0]
    code = old + '\n'
    out = s5._fix_bool_return_forms(code, _ctx('PAL_GDB', 'IsRoleAlive'))
    assert out == code


def test_get_item_id_negative_check():
    old = '  if ( index > 0x1F4 )\n    return 0;'
    out = s5._fix_bool_return_forms(old, _ctx('PAL_GDB', 'GetItemID'))
    assert '(int)index < 0 || (int)index > 0x1F4' in out


def test_c0_forms_remove_uninitialized_flag():
    code = s5._BOOL_RETURN_FORMS_BY_METHOD[('CEffectSystem', 'SetVisible')][0][0]
    out = s5._fix_bool_return_forms(code, _ctx('CEffectSystem', 'SetVisible'))
    assert 'char v4; // c0' not in out and 'if ( v2 >= 0.02f )' in out


def test_int_return_annotations_match_verified_bytes():
    paths = {
        'data/annotations/structs/CCBStage.json': ['0x004fc9a0', '0x004fcda0'],
        'data/annotations/structs/CCBSystem.json': ['0x00515e90'],
        'data/annotations/structs/CCBAI.json': ['0x004db300', '0x004db310'],
    }
    for rel, keys in paths.items():
        data = json.loads((REPO / rel).read_text())
        methods = data.get('methods', data.get('known_methods', {}))
        for va in keys:
            entry = methods[va]
            assert entry['sig_model']['return'] == 'int', (rel, va)


if __name__ == '__main__':
    test_all_table_entries_apply()
    test_scope_is_function_local()
    test_get_item_id_negative_check()
    test_c0_forms_remove_uninitialized_flag()
    test_int_return_annotations_match_verified_bytes()
