"""Regression guard for the five NOP-padding phantom function exclusions.

The fake entries were removed from structs/functions, but export only skips
addresses present in decompile_plan/entity_decisions.json.  Keep these five
addresses explicitly excluded so they cannot reappear in decomp/header output.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "data" / "annotations" / "decompile_plan" / "entity_decisions.json"

EXPECTED = {
    "0x004a1a7c": "0x004a1a80",
    "0x004518fe": "0x00451900",
    "0x004c6831": "0x004c6840",
    "0x004d589c": "0x004d58a0",
    "0x005137ef": "0x005137f0",
}


def test_nop_padding_phantoms_are_excluded_with_evidence():
    decisions = json.loads(PLAN.read_text(encoding="utf-8"))
    by_va = {entry.get("va"): entry for entry in decisions}
    for va, real in EXPECTED.items():
        entry = by_va.get(va)
        assert entry is not None, f"missing exclusion for {va}"
        assert entry["decision"] == "exclude"
        assert entry["reason"] == "phantom_nop_padding"
        assert entry["evidence_level"] == "A"
        assert real in entry.get("evidence", ""), (va, entry)
        assert "ev_0468" in entry.get("basis", "")
