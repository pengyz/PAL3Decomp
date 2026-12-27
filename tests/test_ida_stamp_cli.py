"""CLI integration for apply/export stamp writing and loop skipping (2026-12-28)."""
import json
import os
import sys
from types import SimpleNamespace

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from pipeline import cli, ida_stamp, preflight  # noqa: E402


def _setup(tmp_path, monkeypatch):
    ann = tmp_path / "data" / "annotations"
    (ann / "structs").mkdir(parents=True)
    (ann / "structs" / "A.json").write_text('{"a": 1}', encoding="utf-8")
    (ann / "globals.json").write_text('{"g": 2}', encoding="utf-8")
    idb = tmp_path / "original" / "PAL3.exe.i64"
    idb.parent.mkdir(parents=True)
    idb.write_bytes(b"idb")
    decomp = tmp_path / "asm" / "pal3" / "decomp"
    decomp.mkdir(parents=True)
    structs = tmp_path / "asm" / "pal3" / "ida_structs.json"
    structs.write_text('{"structs": []}', encoding="utf-8")
    log_dir = tmp_path / "pipeline" / "ida" / "_logs"
    log_dir.mkdir(parents=True)
    (log_dir / "pal3_export_only_log.txt").write_text("export OK\n", encoding="utf-8")
    (tmp_path / "pipeline" / "_logs").mkdir(parents=True)
    c = SimpleNamespace(annotations_dir=ann, idb_work=idb, decomp_dir=decomp)
    monkeypatch.setattr(cli, "cfg", c)
    monkeypatch.setattr(cli, "_PROJECT_DIR", str(tmp_path))
    monkeypatch.setattr(cli, "_check_ida", lambda: None)
    monkeypatch.setattr(cli, "_run_invariants_advisory", lambda: 0)
    monkeypatch.setenv("APPLY_GATE_OFF", "1")
    for key in ("EXPORT_FUNC", "EXPORT_CLASS", "EXPORT_OUTDIR"):
        monkeypatch.delenv(key, raising=False)
    return ann, idb, structs, decomp


def test_apply_writes_pending_and_export_writes_stamp(tmp_path, monkeypatch):
    ann, idb, structs, _decomp = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(cli, "_run_ida", lambda *a, **k: True)
    cli.cmd_apply()
    pending = tmp_path / "asm" / "pal3" / "ida_apply_stamp.json"
    stamp = tmp_path / "asm" / "pal3" / "ida_input_stamp.json"
    assert pending.is_file()
    assert not stamp.exists()
    cli.cmd_export()
    assert stamp.is_file()
    fresh, _reason = ida_stamp.freshness(
        stamp, ann, idb, structs, cli._ida_extra_inputs())
    assert fresh is True


def test_export_failure_removes_old_stamp_and_writes_none(tmp_path, monkeypatch):
    ann, idb, structs, _decomp = _setup(tmp_path, monkeypatch)
    pending = tmp_path / "asm" / "pal3" / "ida_apply_stamp.json"
    stamp = tmp_path / "asm" / "pal3" / "ida_input_stamp.json"
    assert ida_stamp.write_pending(pending, ann, idb, cli._ida_extra_inputs())
    assert ida_stamp.write_stamp(stamp, ann, idb, structs, cli._ida_extra_inputs())
    monkeypatch.setattr(cli, "_run_ida", lambda *a, **k: False)
    with pytest.raises(SystemExit):
        cli.cmd_export()
    assert not stamp.exists()


def test_export_partial_failure_log_blocks_stamp(tmp_path, monkeypatch):
    ann, idb, structs, _decomp = _setup(tmp_path, monkeypatch)
    pending = tmp_path / "asm" / "pal3" / "ida_apply_stamp.json"
    stamp = tmp_path / "asm" / "pal3" / "ida_input_stamp.json"
    assert ida_stamp.write_pending(pending, ann, idb, cli._ida_extra_inputs())
    log = tmp_path / "pipeline" / "ida" / "_logs" / "pal3_export_only_log.txt"
    log.write_text("[!] FAIL 0x00401234 Foo: boom\n", encoding="utf-8")
    monkeypatch.setattr(cli, "_run_ida", lambda *a, **k: True)
    cli.cmd_export()
    assert not stamp.exists()


def test_export_log_allows_only_scalar_deleting_dtor_skips(tmp_path, monkeypatch):
    ann, idb, structs, _decomp = _setup(tmp_path, monkeypatch)
    (ann / "structs" / "A.json").write_text(
        json.dumps({"methods": {
            "0x0041f340": {"role": "scalar_deleting_dtor"},
            "0x004083d0": {"role": "complete_dtor"},
        }}),
        encoding="utf-8")
    pending = tmp_path / "asm" / "pal3" / "ida_apply_stamp.json"
    stamp = tmp_path / "asm" / "pal3" / "ida_input_stamp.json"
    assert ida_stamp.write_pending(pending, ann, idb, cli._ida_extra_inputs())
    log = tmp_path / "pipeline" / "ida" / "_logs" / "pal3_export_only_log.txt"
    log.write_text("[!] SKIP 0x0041F340 _Actor_0: decompile returned None\n",
                   encoding="utf-8")
    monkeypatch.setattr(cli, "_run_ida", lambda *a, **k: True)
    cli.cmd_export()
    assert stamp.is_file()

    stamp.unlink()
    log.write_text("[!] SKIP 0x0042AAAA Unexpected: decompile returned None\n",
                   encoding="utf-8")
    cli.cmd_export()
    assert not stamp.exists()


def test_export_log_blocks_skip_without_complete_dtor_sibling(tmp_path, monkeypatch):
    ann, idb, structs, _decomp = _setup(tmp_path, monkeypatch)
    # PalScriptProgressTimer has a deleting dtor but no complete_dtor sibling.
    (ann / "structs" / "ProgressTimer.json").write_text(
        json.dumps({"methods": {"0x00438190": {"role": "scalar_deleting_dtor"}}}),
        encoding="utf-8")
    pending = tmp_path / "asm" / "pal3" / "ida_apply_stamp.json"
    stamp = tmp_path / "asm" / "pal3" / "ida_input_stamp.json"
    assert ida_stamp.write_pending(pending, ann, idb, cli._ida_extra_inputs())
    log = tmp_path / "pipeline" / "ida" / "_logs" / "pal3_export_only_log.txt"
    log.write_text("[!] SKIP 0x00438190 _ProgressTimer_0: decompile returned None\n",
                   encoding="utf-8")
    monkeypatch.setattr(cli, "_run_ida", lambda *a, **k: True)
    cli.cmd_export()
    assert not stamp.exists()


def test_export_log_blocks_shared_address_with_siblingless_class(tmp_path, monkeypatch):
    ann, idb, structs, _decomp = _setup(tmp_path, monkeypatch)
    # 0x434d50 is deleting in BlendTimer (which has complete 0x411ba0) and also
    # in FadeOutTimer (which has no complete sibling), so it must stay blocked.
    (ann / "structs" / "FadeOutTimer.json").write_text(
        json.dumps({"methods": {"0x00434d50": {"role": "scalar_deleting_dtor"}}}),
        encoding="utf-8")
    (ann / "structs" / "BlendTimer.json").write_text(
        json.dumps({"methods": {
            "0x00434d50": {"role": "scalar_deleting_dtor"},
            "0x00411ba0": {"role": "complete_dtor"},
        }}),
        encoding="utf-8")
    pending = tmp_path / "asm" / "pal3" / "ida_apply_stamp.json"
    stamp = tmp_path / "asm" / "pal3" / "ida_input_stamp.json"
    assert ida_stamp.write_pending(pending, ann, idb, cli._ida_extra_inputs())
    log = tmp_path / "pipeline" / "ida" / "_logs" / "pal3_export_only_log.txt"
    log.write_text("[!] SKIP 0x00434D50 _FadeOutTimer_0: decompile returned None\n",
                   encoding="utf-8")
    monkeypatch.setattr(cli, "_run_ida", lambda *a, **k: True)
    cli.cmd_export()
    assert not stamp.exists()


def test_loop_skips_only_when_stamp_fresh(tmp_path, monkeypatch):
    ann, idb, structs, _decomp = _setup(tmp_path, monkeypatch)
    pending = tmp_path / "asm" / "pal3" / "ida_apply_stamp.json"
    stamp = tmp_path / "asm" / "pal3" / "ida_input_stamp.json"
    assert ida_stamp.write_pending(pending, ann, idb, cli._ida_extra_inputs())
    assert ida_stamp.write_stamp(stamp, ann, idb, structs, cli._ida_extra_inputs())
    (tmp_path / "data" / "status").mkdir(parents=True)
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(list(cmd))
        class R:
            returncode = 0
            stdout = "S2 cpp: 248/248 ok\n"
            stderr = ""
        return R()

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    monkeypatch.setattr(preflight, "known_red_gates", lambda state: [])
    monkeypatch.setattr(preflight, "collect_state", lambda: {})
    monkeypatch.setattr(preflight, "check_expectations", lambda state, exp: [])
    with pytest.raises(SystemExit) as exc:
        cli.cmd_loop(["--skip-ida-if-fresh", "--skip-link"])
    assert exc.value.code == 0
    stage_names = [c[2] for c in calls]  # argv[2] is the cli subcommand
    assert "apply" not in stage_names and "export" not in stage_names
    assert stage_names == ["codegen", "probe", "codegen-post", "match"]

    calls.clear()
    stamp.unlink()
    with pytest.raises(SystemExit) as exc:
        cli.cmd_loop(["--skip-ida-if-fresh", "--skip-link"])
    assert exc.value.code == 0
    stage_names = [c[2] for c in calls]
    assert stage_names == ["apply", "export", "codegen", "probe", "codegen-post", "match"]
