"""tools/naming/apply_batch.py 单测：字段校验 / 越界断言 / dry-run / 幂等 / rollback / 整批不落。"""

import importlib.util
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "..", "tools", "naming", "apply_batch.py")
spec = importlib.util.spec_from_file_location("apply_batch", MODULE_PATH)
ab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ab)


def write_struct(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


@pytest.fixture()
def env(tmp_path):
    structs = tmp_path / "structs"
    doc = {
        "name": "Foo",
        "binary_size": 32,
        "known_members": {
            "0x04": {"name": "m_nTodo_04", "type": "int", "source": "binary: ctor", "evidence_level": "unverified"},
            "0x08": {"name": "m_nTodo_08", "type": "int", "source": "binary: ctor", "evidence_level": "unverified"},
            "0x0c": {"name": "m_nTodo_0C", "type": "int[5]", "source": "binary: array", "evidence_level": "unverified"},
        },
    }
    path = structs / "Foo.json"
    write_struct(path, doc)
    backup = tmp_path / "backup"
    return {"structs": str(structs), "path": str(path), "backup": str(backup), "doc": doc}


def entry(**kw):
    base = {
        "cls": "Foo",
        "offset": "0x08",
        "name": "m_bFlag",
        "type": "unsigned char",
        "source": "A: 0x401000 test byte ptr",
        "name_note": "证据链：0x401000 写字节",
    }
    base.update(kw)
    return base


def spec_file(tmp_path, entries):
    p = tmp_path / "spec.json"
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"entries": entries}, f, ensure_ascii=False)
    return str(p)


def test_missing_field_rejected(env, tmp_path):
    bad = entry()
    bad.pop("name")
    path = spec_file(tmp_path, [bad])
    before = read_bytes(env["path"])
    with pytest.raises(ab.BatchError, match="缺字段"):
        ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"])
    assert read_bytes(env["path"]) == before


def test_malformed_offset_rejected(env, tmp_path):
    path = spec_file(tmp_path, [entry(offset="64")])
    with pytest.raises(ab.BatchError, match="0x"):
        ab.validate_entries(ab.load_entries(path), env["structs"])


def test_dry_run_does_not_write(env, tmp_path):
    path = spec_file(tmp_path, [entry()])
    before = read_bytes(env["path"])
    assert ab.dry_run(ab.load_entries(path), env["structs"]) == 0
    assert read_bytes(env["path"]) == before


def test_apply_changes_only_allowed_fields(env, tmp_path):
    path = spec_file(tmp_path, [entry()])
    before_doc = json.loads(read_bytes(env["path"]))
    assert ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"]) == 0
    after_doc = json.loads(read_bytes(env["path"]))
    assert after_doc["binary_size"] == before_doc["binary_size"]
    assert list(after_doc["known_members"]) == list(before_doc["known_members"])
    member = after_doc["known_members"]["0x08"]
    assert member["name"] == "m_bFlag"
    assert member["type"] == "unsigned char"
    assert member["source"].startswith("A:")
    assert member["name_note"].startswith("证据链")
    # 其他成员与同成员其余字段不变
    assert member["evidence_level"] == "unverified"
    assert after_doc["known_members"]["0x04"] == before_doc["known_members"]["0x04"]
    assert after_doc["known_members"]["0x0c"] == before_doc["known_members"]["0x0c"]


def test_apply_is_idempotent(env, tmp_path, capsys):
    path = spec_file(tmp_path, [entry()])
    ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"])
    first = read_bytes(env["path"])
    assert ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"]) == 0
    second = read_bytes(env["path"])
    assert first == second
    out = capsys.readouterr().out
    assert "幂等" in out


def test_out_of_bounds_rejected_by_assertion(env):
    before = json.loads(read_bytes(env["path"]))
    after = json.loads(read_bytes(env["path"]))
    after["binary_size"] = 40
    with pytest.raises(ab.BatchError, match="binary_size"):
        ab.assert_only_allowed_changes(before, after, "Foo")

    before2 = json.loads(read_bytes(env["path"]))
    after2 = json.loads(read_bytes(env["path"]))
    after2["known_members"]["0x04"]["evidence_level"] = "A"
    with pytest.raises(ab.BatchError, match="越界字段"):
        ab.assert_only_allowed_changes(before2, after2, "Foo")


def test_batch_partial_failure_does_not_write(env, tmp_path):
    good = entry()
    bad = entry(offset="0x999")
    path = spec_file(tmp_path, [good, bad])
    before = read_bytes(env["path"])
    with pytest.raises(ab.BatchError, match="无成员"):
        ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"])
    assert read_bytes(env["path"]) == before


def test_duplicate_entry_rejected(env, tmp_path):
    path = spec_file(tmp_path, [entry(), entry()])
    with pytest.raises(ab.BatchError, match="重复条目"):
        ab.validate_entries(ab.load_entries(path), env["structs"])


def test_rollback_restores_original_bytes(env, tmp_path):
    path = spec_file(tmp_path, [entry()])
    original = read_bytes(env["path"])
    ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"])
    assert read_bytes(env["path"]) != original
    batches = os.listdir(env["backup"])
    assert len(batches) == 1
    assert ab.rollback(batches[0], env["backup"]) == 0
    assert read_bytes(env["path"]) == original


def test_rollback_unknown_batch_rejected(env):
    with pytest.raises(ab.BatchError, match="找不到回滚批次"):
        ab.rollback("deadbeef", env["backup"])


def test_packet_adapter_derives_name_and_type(env, tmp_path):
    packet = {
        "cls": "Foo",
        "offset": "0x08",
        "candidate_name": "m_bFlag",
        "inferred_type": "unsigned char",
        "source": "A: 0x401000 test byte ptr",
        "name_note": "证据链：0x401000 写字节",
    }
    path = spec_file(tmp_path, [packet])
    assert ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"]) == 0
    doc = json.loads(read_bytes(env["path"]))
    assert doc["known_members"]["0x08"]["name"] == "m_bFlag"
    assert doc["known_members"]["0x08"]["type"] == "unsigned char"


def test_packet_without_source_still_rejected(env, tmp_path):
    packet = {
        "cls": "Foo",
        "offset": "0x08",
        "candidate_name": "m_bFlag",
        "inferred_type": "unsigned char",
    }
    path = spec_file(tmp_path, [packet])
    before = read_bytes(env["path"])
    with pytest.raises(ab.BatchError, match="缺字段: source, name_note"):
        ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"])
    assert read_bytes(env["path"]) == before


def test_rollback_by_file_sha(env, tmp_path):
    path = spec_file(tmp_path, [entry()])
    original = read_bytes(env["path"])
    ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"])
    after = read_bytes(env["path"])
    batch = os.listdir(env["backup"])[0]
    with open(os.path.join(env["backup"], batch, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    after_sha = manifest["files"][0]["after_sha256"]
    assert after_sha == __import__("hashlib").sha256(after).hexdigest()
    assert ab.rollback_sha(after_sha[:12], env["backup"]) == 0
    assert read_bytes(env["path"]) == original


def test_rollback_sha_too_short_rejected(env):
    with pytest.raises(ab.BatchError, match="至少给 8 位"):
        ab.rollback_sha("abc", env["backup"])


def test_rollback_accepts_sha_via_rollback_flag(env, tmp_path):
    path = spec_file(tmp_path, [entry()])
    original = read_bytes(env["path"])
    ab.apply_patch(ab.load_entries(path), env["structs"], env["backup"])
    after = read_bytes(env["path"])
    sha = __import__("hashlib").sha256(after).hexdigest()
    assert ab.rollback_any(sha, env["backup"]) == 0
    assert read_bytes(env["path"]) == original
