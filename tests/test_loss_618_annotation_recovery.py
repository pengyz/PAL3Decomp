"""0x005359B0 and 0x00539530 annotation recovery for loss-618 fail-closed retirement."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _load(rel):
    return json.loads((ROOT / rel).read_text())


def test_005359b0_is_this_call_free_helper_not_excluded():
    funcs = _load("data/annotations/functions.json")
    entry = funcs["0x005359b0"]
    assert entry["name"] == "UpdateSceneEffectInput"
    assert entry.get("free_helper_confirmed") is True
    sig = entry["sig_model"]
    assert sig["cc"] == "thiscall"
    assert sig["return"] == "void"
    assert sig["params"] == [
        {"type": "void *", "name": "a1"},
        {"type": "double", "name": "fVal"},
    ]
    assert sig["varargs"] is False
    decisions = _load("data/annotations/decompile_plan/entity_decisions.json")
    assert not [x for x in decisions if x.get("va") == "0x005359b0"]


def test_00539530_is_cdecl_void_cleanup_thunk_decompiled():
    funcs = _load("data/annotations/functions.json")
    entry = funcs["0x00539530"]
    assert entry["name"] == "CleanupActorSaveData"
    sig = entry["sig_model"]
    assert sig["cc"] == "cdecl"
    assert sig["return"] == "void"
    assert sig["params"] == []
    assert sig["varargs"] is False
    exclusions = _load("data/annotations/decompile_plan/external_exclusions.json")
    hit = [x for x in exclusions if x.get("va") == "0x00539530"]
    assert len(hit) == 1
    assert hit[0]["decision"] == "decompile"
    assert hit[0]["evidence_level"] == "A"
