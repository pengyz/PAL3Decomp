"""Recovered 0x456200 free helper must be annotated and decompiled (ev_0478)."""
import json
from pathlib import Path


def test_load_task_book_save_game_annotation():
    root = Path(__file__).resolve().parents[1]
    funcs = json.loads((root / 'data/annotations/functions.json').read_text())
    e = funcs['0x00456200']
    assert e['name'] == 'LoadTaskBookSaveGame'
    sig = e['sig_model']
    assert sig['cc'] == 'cdecl'
    assert sig['return'] == 'int'
    assert sig['params'] == [{'name': 'nSaveIndex', 'type': 'int'}]
    assert not sig['varargs']
    dec = json.loads((root / 'data/annotations/decompile_plan/entity_decisions.json').read_text())
    hit = [x for x in dec if x.get('va') == '0x00456200']
    assert len(hit) == 1
    assert hit[0]['decision'] == 'decompile'
    assert hit[0]['name'] == 'LoadTaskBookSaveGame'
