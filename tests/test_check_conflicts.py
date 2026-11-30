"""tools/naming/check_conflicts.py 单测：/tmp 假包与假 structs，不碰真实注解。"""

import importlib.util
import json
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "..", "tools", "naming", "check_conflicts.py")
spec = importlib.util.spec_from_file_location("check_conflicts", MODULE_PATH)
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)


def write_packet(tmp_path, entries):
    p = tmp_path / "packet.json"
    p.write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return str(p)


def write_structs(tmp_path, classes):
    d = tmp_path / "structs"
    d.mkdir()
    for cls, members in classes.items():
        doc = {"name": cls, "known_members": members}
        (d / (cls + ".json")).write_text(json.dumps(doc), encoding="utf-8")
    return str(d)


def load(tmp_path, entries):
    return cc.load_packet(write_packet(tmp_path, entries))


def test_batch_same_offset_different_names_blocks(tmp_path):
    entries = load(tmp_path, [
        {"cls": "A", "offset": "0x10", "name": "m_a", "type": "int"},
        {"cls": "A", "offset": "0x10", "name": "m_b", "type": "int"},
    ])
    cs = cc.batch_conflicts(entries)
    assert len(cs) == 1 and cs[0]["level"] == cc.BLOCK
    assert cs[0]["kind"].startswith("同偏移不同名")


def test_batch_same_class_same_name_two_offsets_blocks(tmp_path):
    entries = load(tmp_path, [
        {"cls": "A", "offset": "0x10", "name": "m_a", "type": "int"},
        {"cls": "A", "offset": "0x20", "name": "m_a", "type": "int"},
    ])
    cs = cc.batch_conflicts(entries)
    assert len(cs) == 1 and cs[0]["level"] == cc.BLOCK
    assert cs[0]["kind"].startswith("同类不同偏移同名")


def test_repo_same_offset_different_name_blocks(tmp_path):
    structs = write_structs(tmp_path, {"A": {"0x10": {"name": "m_old", "type": "int"}}})
    entries = load(tmp_path, [{"cls": "A", "offset": "0x10", "name": "m_new", "type": "int"}])
    cs = cc.repo_conflicts(entries, cc.load_repo(structs))
    assert len(cs) == 1 and cs[0]["level"] == cc.BLOCK
    assert cs[0]["other"] == "m_old"


def test_repo_same_class_other_offset_same_name_blocks(tmp_path):
    structs = write_structs(tmp_path, {"A": {"0x10": {"name": "m_x", "type": "int"}}})
    entries = load(tmp_path, [{"cls": "A", "offset": "0x20", "name": "m_x", "type": "float"}])
    cs = cc.repo_conflicts(entries, cc.load_repo(structs))
    kinds = [c["kind"] for c in cs]
    assert any(k.startswith("同类不同偏移同名") for k in kinds)
    assert all(c["level"] == cc.BLOCK for c in cs if c["kind"].startswith("同类不同偏移"))


def test_cross_class_same_name_type_mismatch_warns(tmp_path):
    structs = write_structs(tmp_path, {"B": {"0x8": {"name": "m_x", "type": "int"}}})
    entries = load(tmp_path, [{"cls": "A", "offset": "0x4", "name": "m_x", "type": "float"}])
    cs = cc.repo_conflicts(entries, cc.load_repo(structs))
    assert len(cs) == 1
    assert cs[0]["level"] == cc.WARN
    assert "跨类同名" in cs[0]["kind"]


def test_no_conflicts_rc_zero(tmp_path, capsys):
    structs = write_structs(tmp_path, {"A": {"0x10": {"name": "m_a", "type": "int"}}})
    packet = write_packet(tmp_path, [{"cls": "A", "offset": "0x10", "name": "m_a", "type": "int"}])
    rc = cc.run("all", packet, structs)
    out = capsys.readouterr().out
    assert rc == 0
    assert "summary: block=0 warn=0" in out


def test_entry_missing_type_raises(tmp_path):
    p = tmp_path / "packet.json"
    p.write_text(json.dumps({"entries": [
        {"cls": "A", "offset": "0x10", "final_name": "m_a"}
    ]}), encoding="utf-8")
    with pytest.raises(cc.ConflictError) as exc:
        cc.load_packet(str(p))
    assert "缺 type" in str(exc.value)


def test_cli_entry_missing_type_exit3(tmp_path, capsys):
    p = tmp_path / "packet.json"
    p.write_text(json.dumps({"entries": [
        {"cls": "A", "offset": "0x10", "name": "m_a"}
    ]}), encoding="utf-8")
    rc = cc.main(["batch", "--packet", str(p)])
    assert rc == 3
    assert "缺 type" in capsys.readouterr().err


def test_bad_json_raises(tmp_path):
    d = tmp_path / "structs"
    d.mkdir()
    (d / "A.json").write_text("{bad json", encoding="utf-8")
    with pytest.raises(cc.ConflictError) as exc:
        cc.load_repo(str(d))
    assert "坏 JSON" in str(exc.value)


def test_missing_known_members_raises(tmp_path):
    d = tmp_path / "structs"
    d.mkdir()
    (d / "A.json").write_text(json.dumps({"name": "A"}), encoding="utf-8")
    with pytest.raises(cc.ConflictError) as exc:
        cc.load_repo(str(d))
    assert "known_members" in str(exc.value)


def test_cli_bad_repo_json_exit3(tmp_path):
    structs = tmp_path / "structs"
    structs.mkdir()
    (structs / "A.json").write_text("{bad", encoding="utf-8")
    packet = write_packet(tmp_path, [{"cls": "A", "offset": "0x10", "name": "m_a"}])
    rc = cc.main(["against-repo", "--packet", packet, "--structs-dir", str(structs)])
    assert rc == 3
