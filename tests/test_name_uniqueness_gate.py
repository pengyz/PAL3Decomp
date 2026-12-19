import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipeline import check_annotations as ca


def _write(tmp_path, entries, globals_, functions):
    ann = tmp_path / "data" / "annotations"
    ann.mkdir(parents=True)
    (ann / "literal_pool.json").write_text(
        json.dumps({"entries": entries}), encoding="utf-8")
    (ann / "globals.json").write_text(
        json.dumps(globals_), encoding="utf-8")
    (ann / "functions.json").write_text(
        json.dumps(functions), encoding="utf-8")
    return ann


def test_literal_name_duplicate_is_error(tmp_path, monkeypatch):
    ann = _write(
        tmp_path,
        {
            "0x1000": {"ida_name": "dup", "type": "char[4]"},
            "0x2000": {"ida_name": "dup", "type": "char[4]"},
        },
        {"0x3000": {"name": "other", "type": "int"}},
        {},
    )
    monkeypatch.setattr(ca, "_PROJECT_ROOT", str(tmp_path))
    errors, _ = [], []
    ca._run_name_uniqueness_gate(errors, _)
    assert any(e.startswith("LITERAL-NAME-DUP") for e in errors)


def test_literal_cross_table_name_is_error(tmp_path, monkeypatch):
    ann = _write(
        tmp_path,
        {"0x1000": {"ida_name": "shared", "type": "char[4]"}},
        {"0x2000": {"name": "shared", "type": "char[4]"}},
        {"0x3000": {"name": "shared"}},
    )
    monkeypatch.setattr(ca, "_PROJECT_ROOT", str(tmp_path))
    errors, _ = [], []
    ca._run_name_uniqueness_gate(errors, _)
    assert any(e.startswith("LITERAL-GLOBAL-NAME") for e in errors)
    assert any(e.startswith("LITERAL-FUNCTION-NAME") for e in errors)


def test_global_name_duplicate_is_error(tmp_path, monkeypatch):
    ann = _write(
        tmp_path,
        {},
        {
            "0x1000": {"name": "gdup", "type": "int"},
            "0x2000": {"name": "gdup", "type": "int"},
        },
        {},
    )
    monkeypatch.setattr(ca, "_PROJECT_ROOT", str(tmp_path))
    errors, _ = [], []
    ca._run_name_uniqueness_gate(errors, _)
    assert any(e.startswith("GLOBAL-NAME-DUP") for e in errors)
