"""Regression lock for static cdecl helper annotations (ev_0496)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_process_frame_is_static_cdecl():
    entry = _load("data/annotations/structs/InputSystem.json")["methods"]["0x00410360"]
    sig = entry["sig_model"]
    assert entry["name"] == "ProcessFrame"
    assert sig["cc"] == "cdecl"
    assert sig["return"] == "void"
    assert sig["params"] == [{"type": "char *", "name": "pInputState"}]
    assert "static" in entry["flags"]


def test_get_instance_is_static_cdecl():
    entry = _load("data/annotations/structs/ScreenEffectMgr.json")["methods"]["0x004be590"]
    sig = entry["sig_model"]
    assert entry["name"] == "GetInstance"
    assert sig["cc"] == "cdecl"
    assert sig["return"] == "ScreenEffect *"
    assert sig["params"] == []
    assert "static" in entry["flags"]
