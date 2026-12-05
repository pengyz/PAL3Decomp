import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from data import merge_globals

def test_export_wins_type_and_name():
    out = merge_globals({'0x100': {'name': 'g_A', 'type': 'int'}},
                        {'0x00000100': {'name': 'g_A_ann', 'type': 'void *', 'evidence_level': 'B'}})
    e = out['0x00000100']
    assert e['name'] == 'g_A_ann' and e['type'] == 'int' and e['_src'] == 'export+ann'

def test_annotation_only_referenced_admitted():
    out = merge_globals({}, {'0x200': {'name': 'g_B', 'type': 'PtrArray', 'evidence_level': 'B'}},
                        {'g_B'})
    assert out['0x00000200']['_src'] == 'annotation' and out['0x00000200']['type'] == 'PtrArray'

def test_annotation_only_unreferenced_skipped():
    out = merge_globals({}, {'0x300': {'name': 'g_C', 'type': 'int', 'evidence_level': 'B'}}, {'g_D'})
    assert '0x00000300' not in out

def test_annotation_skip_not_admitted():
    out = merge_globals({'0x400': {'name': 'g_D', 'type': 'int'}},
                        {'0x400': {'name': 'g_D', 'type': 'skip'}})
    assert '_ann_evidence' not in out['0x00000400'] and out['0x00000400']['_src'] == 'export'

def test_no_evidence_not_admitted():
    out = merge_globals({}, {'0x500': {'name': 'g_E', 'type': 'int'}}, {'g_E'})
    assert '0x00000500' not in out
