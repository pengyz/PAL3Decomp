"""#418 MiniGame3 布局回归：binary_size=0x40、19 个成员、关键偏移。"""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "data/annotations/structs/MiniGame3.json"


def load():
    return json.loads(P.read_text(encoding="utf-8"))


def test_size_and_member_count():
    d = load()
    assert d["binary_size"] == 0x40
    mem = d["known_members"]
    assert len(mem) == 20
    assert set(int(k, 0) for k in mem) == {
        0x00, 0x04, 0x08, 0x0C, 0x10, 0x14, 0x18, 0x1C, 0x20,
        0x24, 0x25, 0x26, 0x28, 0x2C, 0x30, 0x34, 0x38, 0x3C, 0x3D, 0x3E,
    }


def test_key_types():
    mem = load()["known_members"]
    expect = {
        "0x0": "ArcSceneObject *",
        "0x8": "ExternalStatistics *",
        "0xc": "RoleAtt *",
        "0x10": "gbBinkVideo *",
        "0x28": "int",
        "0x2c": "float *",
        "0x30": "float",
        "0x34": "int",
    }
    for off, typ in expect.items():
        assert mem[off]["type"] == typ, off


def test_every_member_has_source_and_level():
    for off, m in load()["known_members"].items():
        assert m.get("evidence_level") in {"A", "B", "C", "待证"}, off
        assert m.get("source"), off
