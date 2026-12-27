"""Freshness stamp for skipping apply/export when their inputs are unchanged.

The loop's apply+export pair costs ~10 minutes on the full tree.  When every
input consumed by apply/export is unchanged since the last *certified* full
export, re-running them only reproduces the same IDB/decompilation.  Callers
must opt in explicitly (``loop --skip-ida-if-fresh``); a stamp is written only
after a successful, unscoped, non-fast export whose pre-apply input snapshot
matches both the applying phase and the post-export state.

Certification chain (all three stamps must agree):
  apply  -> writes ida_apply_stamp.json (input hash + IDB stat) after success
  export -> checks that pending stamp before export, then writes
            ida_input_stamp.json with the same input hash after success
  loop   -> compares the final stamp against current inputs + IDB + ida_structs

Deliberately conservative: any unknown / unreadable / corrupt / changed state
returns "not fresh", so the pipeline falls back to the normal apply+export path.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

STAMP_VERSION = 2


def _file_signature(path):
    path = Path(path)
    try:
        st = path.stat()
    except OSError:
        return None
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns}


def _update_digest(h, label, path):
    path = Path(path)
    h.update(b"\x00")
    h.update(label.encode("utf-8"))
    h.update(b"\x00")
    try:
        if path.is_file():
            h.update(b"F")
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(chunk)
        elif path.is_dir():
            h.update(b"D")
            for sub in sorted(p for p in path.rglob("*") if p.is_file()):
                rel = sub.relative_to(path).as_posix().encode("utf-8")
                h.update(b"\x00")
                h.update(rel)
                h.update(b"\x00")
                with open(sub, "rb") as f:
                    for chunk in iter(lambda: f.read(1024 * 1024), b""):
                        h.update(chunk)
        else:
            # Missing optional inputs are part of the state too: creating or
            # deleting them must invalidate the stamp.
            h.update(b"M")
    except OSError:
        h.update(b"E")


def _input_list(annotations_dir, extra_inputs):
    items = [("annotations", annotations_dir)]
    if extra_inputs:
        if isinstance(extra_inputs, dict):
            items.extend(extra_inputs.items())
        else:
            items.extend(extra_inputs)
    return items


def inputs_digest(annotations_dir, extra_inputs=None):
    """SHA-256 over annotations tree + extra apply inputs, or None if annotations missing."""
    root = Path(annotations_dir)
    if not root.is_dir():
        return None
    h = hashlib.sha256()
    try:
        for label, path in _input_list(root, extra_inputs):
            _update_digest(h, label, path)
    except OSError:
        return None
    return h.hexdigest()


def annotations_digest(annotations_dir):
    """Backward-compatible helper: digest of the annotations tree alone."""
    return inputs_digest(annotations_dir)


def make_stamp(annotations_dir, idb_work, ida_structs, extra_inputs=None):
    digest = inputs_digest(annotations_dir, extra_inputs)
    idb_sig = _file_signature(idb_work)
    structs_sig = _file_signature(ida_structs)
    if digest is None or idb_sig is None or structs_sig is None:
        return None
    return {
        "version": STAMP_VERSION,
        "inputs_sha256": digest,
        "idb": idb_sig,
        "ida_structs": structs_sig,
    }


def write_stamp(stamp_path, annotations_dir, idb_work, ida_structs,
                extra_inputs=None, expected_digest=None):
    """Write a final stamp atomically; return True on success."""
    stamp = make_stamp(annotations_dir, idb_work, ida_structs, extra_inputs)
    if stamp is None:
        return False
    if expected_digest is not None and stamp["inputs_sha256"] != expected_digest:
        return False
    path = Path(stamp_path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(stamp, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        return False
    return True


def write_pending(pending_path, annotations_dir, idb_work,
                  extra_inputs=None, expected_digest=None):
    """Record the state right after a successful apply; return True on success."""
    digest = inputs_digest(annotations_dir, extra_inputs)
    idb_sig = _file_signature(idb_work)
    if digest is None or idb_sig is None:
        return False
    if expected_digest is not None and digest != expected_digest:
        return False
    record = {
        "version": STAMP_VERSION,
        "inputs_sha256": digest,
        "idb": idb_sig,
    }
    path = Path(pending_path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        return False
    return True


def export_precheck(pending_path, annotations_dir, idb_work, extra_inputs=None):
    """Validate the apply->export handoff; return (ok, expected_digest, reason)."""
    path = Path(pending_path)
    if not path.is_file():
        return False, None, "apply stamp missing (run apply before export)"
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, None, "apply stamp unreadable/invalid"
    if not isinstance(record, dict) or record.get("version") != STAMP_VERSION:
        return False, None, "apply stamp version mismatch"
    digest = inputs_digest(annotations_dir, extra_inputs)
    if digest is None:
        return False, None, "annotations tree missing/unreadable"
    if record.get("inputs_sha256") != digest:
        return False, None, "apply inputs changed before export"
    idb_sig = _file_signature(idb_work)
    if idb_sig is None:
        return False, None, "work IDB missing"
    if record.get("idb") != idb_sig:
        return False, None, "work IDB changed between apply and export"
    return True, digest, "apply stamp matches current inputs/IDB"


def freshness(stamp_path, annotations_dir, idb_work, ida_structs, extra_inputs=None):
    """Return (is_fresh, reason).  Never raises on bad/stale stamp data."""
    path = Path(stamp_path)
    if not path.is_file():
        return False, "stamp missing"
    try:
        recorded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, "stamp unreadable/invalid"
    if not isinstance(recorded, dict) or recorded.get("version") != STAMP_VERSION:
        return False, "stamp version mismatch"
    current_hash = inputs_digest(annotations_dir, extra_inputs)
    if current_hash is None:
        return False, "annotations tree missing/unreadable"
    if recorded.get("inputs_sha256") != current_hash:
        return False, "apply inputs changed"
    idb_sig = _file_signature(idb_work)
    structs_sig = _file_signature(ida_structs)
    if idb_sig is None:
        return False, "work IDB missing"
    if structs_sig is None:
        return False, "ida_structs.json missing"
    if recorded.get("idb") != idb_sig:
        return False, "work IDB changed since export"
    if recorded.get("ida_structs") != structs_sig:
        return False, "ida_structs.json changed since export"
    return True, "apply inputs unchanged and IDA artifacts match stamp"
