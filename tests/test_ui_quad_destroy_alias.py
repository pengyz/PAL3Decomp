"""Regression lock for 0x00541490 jmp thunk -> UIQuadManager::Destroy."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_541490_is_decompiled_thiscall_thunk():
    funcs = _load("data/annotations/functions.json")
    entry = funcs["0x00541490"]
    assert entry["name"] == "j_UIQuadManager_Destroy"
    sig = entry["sig_model"]
    assert sig["return"] == "void"
    assert sig["cc"] == "thiscall"
    assert sig["params"] == [{"type": "UIQuadManager *", "name": "this"}]
    assert sig["varargs"] is False

    excl = _load("data/annotations/decompile_plan/external_exclusions.json")
    row = next(r for r in excl if r.get("va") == "0x00541490")
    assert row["decision"] == "decompile"
    assert row["evidence_level"] == "A"
