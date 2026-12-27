"""Freshness stamp for `loop --skip-ida-if-fresh` (2026-12-28)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from pipeline import ida_stamp  # noqa: E402


def _tree(tmp_path):
    ann = tmp_path / "annotations"
    (ann / "structs").mkdir(parents=True)
    (ann / "structs" / "A.json").write_text('{"a": 1}', encoding="utf-8")
    (ann / "globals.json").write_text('{"g": 2}', encoding="utf-8")
    idb = tmp_path / "PAL3.exe.i64"
    idb.write_bytes(b"idb")
    structs = tmp_path / "ida_structs.json"
    structs.write_text('{"structs": []}', encoding="utf-8")
    stamp = tmp_path / "ida_input_stamp.json"
    return ann, idb, structs, stamp


def test_annotation_digest_changes_with_content_and_paths(tmp_path):
    ann, _idb, _structs, _stamp = _tree(tmp_path)
    first = ida_stamp.annotations_digest(ann)
    assert first and ida_stamp.annotations_digest(ann) == first
    (ann / "structs" / "A.json").write_text('{"a": 3}', encoding="utf-8")
    second = ida_stamp.annotations_digest(ann)
    assert second != first
    (ann / "structs" / "B.json").write_text('{}', encoding="utf-8")
    assert ida_stamp.annotations_digest(ann) != second
    assert ida_stamp.annotations_digest(tmp_path / "missing") is None


def test_extra_apply_inputs_invalidate_freshness(tmp_path):
    ann, idb, structs, stamp = _tree(tmp_path)
    headers = tmp_path / "include" / "gbengine"
    headers.mkdir(parents=True)
    (headers / "gb.h").write_text("struct gbX {};", encoding="utf-8")
    blocked = tmp_path / "apply_blocked_structs.json"
    blocked.write_text("[]", encoding="utf-8")
    extra = {"gbengine_headers": headers, "apply_blocked_structs": blocked}
    assert ida_stamp.write_stamp(stamp, ann, idb, structs, extra) is True
    assert ida_stamp.freshness(stamp, ann, idb, structs, extra)[0] is True
    (headers / "gb.h").write_text("struct gbX { int x; };", encoding="utf-8")
    fresh, reason = ida_stamp.freshness(stamp, ann, idb, structs, extra)
    assert fresh is False and "inputs" in reason
    assert ida_stamp.write_stamp(stamp, ann, idb, structs, extra) is True
    blocked.unlink()
    assert ida_stamp.freshness(stamp, ann, idb, structs, extra)[0] is False


def test_pending_apply_stamp_is_required_for_export_certification(tmp_path):
    ann, idb, _structs, stamp = _tree(tmp_path)
    pending = tmp_path / "ida_apply_stamp.json"
    ok, digest, _ = ida_stamp.export_precheck(pending, ann, idb)
    assert ok is False and digest is None
    assert ida_stamp.write_pending(pending, ann, idb) is True
    ok, digest, _ = ida_stamp.export_precheck(pending, ann, idb)
    assert ok is True and digest
    # apply inputs changed between apply and export
    (ann / "globals.json").write_text('{"g": 3}', encoding="utf-8")
    assert ida_stamp.export_precheck(pending, ann, idb)[0] is False
    (ann / "globals.json").write_text('{"g": 2}', encoding="utf-8")
    # work IDB changed between apply and export
    st = idb.stat()
    os.utime(idb, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
    assert ida_stamp.export_precheck(pending, ann, idb)[0] is False


def test_export_stamp_refuses_changed_hash_after_export(tmp_path):
    ann, idb, structs, stamp = _tree(tmp_path)
    digest = ida_stamp.inputs_digest(ann)
    (ann / "globals.json").write_text('{"g": 3}', encoding="utf-8")
    assert ida_stamp.write_stamp(stamp, ann, idb, structs,
                                 expected_digest=digest) is False
    assert not stamp.exists()


def test_fresh_stamp_requires_every_input_to_match(tmp_path):
    ann, idb, structs, stamp = _tree(tmp_path)
    assert ida_stamp.freshness(stamp, ann, idb, structs)[0] is False
    assert ida_stamp.write_stamp(stamp, ann, idb, structs) is True
    assert ida_stamp.freshness(stamp, ann, idb, structs)[0] is True

    # annotation content changes -> stale
    (ann / "globals.json").write_text('{"g": 3}', encoding="utf-8")
    fresh, reason = ida_stamp.freshness(stamp, ann, idb, structs)
    assert fresh is False and "inputs" in reason
    # restore and make sure mtime-based IDB/struct changes invalidate
    (ann / "globals.json").write_text('{"g": 2}', encoding="utf-8")
    assert ida_stamp.write_stamp(stamp, ann, idb, structs) is True
    st = idb.stat()
    os.utime(idb, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
    fresh, reason = ida_stamp.freshness(stamp, ann, idb, structs)
    assert fresh is False and "work IDB" in reason
    assert ida_stamp.write_stamp(stamp, ann, idb, structs) is True
    st = structs.stat()
    os.utime(structs, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
    fresh, reason = ida_stamp.freshness(stamp, ann, idb, structs)
    assert fresh is False and "ida_structs" in reason


def test_corrupt_or_missing_stamp_is_not_fresh(tmp_path):
    ann, idb, structs, stamp = _tree(tmp_path)
    assert ida_stamp.freshness(stamp, ann, idb, structs)[0] is False
    stamp.write_text("not json", encoding="utf-8")
    fresh, reason = ida_stamp.freshness(stamp, ann, idb, structs)
    assert fresh is False and "invalid" in reason
    stamp.write_text('{"version": 999}', encoding="utf-8")
    assert ida_stamp.freshness(stamp, ann, idb, structs)[0] is False
    idb.unlink()
    assert ida_stamp.write_stamp(stamp, ann, idb, structs) is False
