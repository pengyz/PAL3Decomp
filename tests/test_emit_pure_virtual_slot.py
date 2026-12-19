"""Pure-virtual vtable slot emission (abstract base class contract).

0x55434f in the original binary is MSVC's _purecall slot: the binary table has a
virtual declaration there but no callable implementation.  The annotation model
marks such a slot with ``pure_virtual: true`` plus its ``sig_model``; the header
emitter must render ``= 0`` so the class stays abstract (and so a derived class's
vtable slot order/override is legal C++).
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in (ROOT, os.path.join(ROOT, "pipeline", "gen"), os.path.join(ROOT, "pipeline", "gen", "stages")):
    if sub not in sys.path:
        sys.path.insert(0, sub)

from pipeline.gen.stages import emit_headers as eh


BASE = "_TestPureVirtualBase"


def test_pure_virtual_slot_emits_pure_declaration(monkeypatch):
    ann_base = {
        "name": BASE,
        "binary_size": 4,
        "known_members": {},
        "methods": {
            "0x00400020": {
                "name": "~" + BASE,
                "flags": ["dtor", "deleting"],
                "sig_model": {
                    "return": "void",
                    "cc": "thiscall",
                    "params": [],
                    "varargs": False,
                },
            },
        },
        "vtables": [
            {
                "addr": "0x00400000",
                "slots": [
                    {
                        "addr": "0x0055434f",
                        "name": "AddEntryFromConfig",
                        "pure_virtual": True,
                        "sig_model": {
                            "return": "char",
                            "cc": "thiscall",
                            "params": [{"type": "char *"}, {"type": "char"}],
                            "varargs": False,
                        },
                    },
                    {"addr": "0x00400020", "name": "_scalar_dtor_400020"},
                ],
            }
        ],
    }
    ida = {
        BASE: {
            "size": 4,
            "kind": "struct",
            "data_members": [],
            "bases": [],
            "vtables": ann_base["vtables"],
            "methods": ann_base["methods"],
        },
    }
    monkeypatch.setattr(
        eh._annview,
        "struct_by_class",
        lambda name, store=None, project_root=None: ann_base if name == BASE else None,
    )
    monkeypatch.setattr(eh, "_get_ida_structs", lambda: ida)
    monkeypatch.setattr(eh, "_decomp_sig_by_addr", lambda: {})
    monkeypatch.setattr(eh, "_global_sig_by_addr", lambda: {})
    monkeypatch.setattr(eh, "_family_slot_sig", lambda *a, **k: "")
    monkeypatch.setattr(eh, "_family_slot_sig_full", lambda *a, **k: "")
    monkeypatch.setattr(eh, "class_vtable_slots", lambda *a, **k: [])
    monkeypatch.setattr(eh, "_mapped_slot_row", lambda *a, **k: None)

    out = eh.generate_header(BASE, ida[BASE], methods=[])

    assert "virtual char AddEntryFromConfig(char *, char) = 0;" in out, out
    assert "virtual ~" + BASE + "();" in out, out


def test_slot_without_pure_marker_stays_ordinary(monkeypatch):
    """Backward compatibility: a normal slot is not turned into a pure virtual."""
    ann_base = {
        "name": BASE,
        "binary_size": 4,
        "known_members": {},
        "methods": {},
        "vtables": [
            {
                "addr": "0x00400000",
                "slots": [{"addr": "0x0055434f", "name": "SlotName"}],
            }
        ],
    }
    ida = {
        BASE: {
            "size": 4,
            "kind": "struct",
            "data_members": [],
            "bases": [],
            "vtables": [],
            "methods": {},
        },
    }
    monkeypatch.setattr(
        eh._annview,
        "struct_by_class",
        lambda name, store=None, project_root=None: ann_base if name == BASE else None,
    )
    monkeypatch.setattr(eh, "_get_ida_structs", lambda: ida)
    monkeypatch.setattr(eh, "_decomp_sig_by_addr", lambda: {})
    monkeypatch.setattr(eh, "_global_sig_by_addr", lambda: {})
    monkeypatch.setattr(eh, "_family_slot_sig", lambda *a, **k: "")
    monkeypatch.setattr(eh, "_family_slot_sig_full", lambda *a, **k: "")
    monkeypatch.setattr(eh, "class_vtable_slots", lambda *a, **k: [])
    monkeypatch.setattr(eh, "_mapped_slot_row", lambda *a, **k: None)

    out = eh.generate_header(BASE, ida[BASE], methods=[])
    assert "virtual char AddEntryFromConfig" not in out
    assert "= 0" not in out


def test_vptr_only_class_skips_export_tail_placeholder(monkeypatch):
    """Size-4 vtable class: export's synthetic _tail_000[4] at +0 must not be emitted
    (the compiler's implicit vptr already occupies [0,4)).  Measured failure:
    TextureLibBase sizeof 8 vs binary_size 4 (+4) from _tail_000[4] + implicit vptr."""
    ann_base = {
        "name": BASE,
        "binary_size": 4,
        "known_members": {},
        "methods": {
            "0x00400020": {
                "name": "~" + BASE,
                "flags": ["dtor", "deleting"],
                "sig_model": {
                    "return": "void", "cc": "thiscall",
                    "params": [], "varargs": False,
                },
            },
        },
        "vtables": [
            {
                "addr": "0x00400000",
                "slots": [
                    {
                        "addr": "0x0055434f",
                        "name": "AddEntryFromConfig",
                        "pure_virtual": True,
                        "sig_model": {
                            "return": "char", "cc": "thiscall",
                            "params": [{"type": "char *"}, {"type": "char"}],
                            "varargs": False,
                        },
                    },
                    {"addr": "0x00400020", "name": "_scalar_dtor_400020"},
                ],
            }
        ],
    }
    ida = {
        BASE: {
            "size": 4,
            "kind": "struct",
            "data_members": [{"name": "_tail_000", "type": "_BYTE[4]", "offset": 0}],
            "bases": [],
            "vtables": ann_base["vtables"],
            "methods": ann_base["methods"],
        },
    }
    monkeypatch.setattr(
        eh._annview, "struct_by_class",
        lambda name, store=None, project_root=None: ann_base if name == BASE else None,
    )
    monkeypatch.setattr(eh, "_get_ida_structs", lambda: ida)
    monkeypatch.setattr(eh, "_decomp_sig_by_addr", lambda: {})
    monkeypatch.setattr(eh, "_global_sig_by_addr", lambda: {})
    monkeypatch.setattr(eh, "_family_slot_sig", lambda *a, **k: "")
    monkeypatch.setattr(eh, "_family_slot_sig_full", lambda *a, **k: "")
    monkeypatch.setattr(eh, "class_vtable_slots", lambda *a, **k: [])
    monkeypatch.setattr(eh, "_mapped_slot_row", lambda *a, **k: None)

    out = eh.generate_header(BASE, ida[BASE], methods=[])
    assert "_tail_000" not in out, out
    assert "virtual char AddEntryFromConfig(char *, char) = 0;" in out, out
