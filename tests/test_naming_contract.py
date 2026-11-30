"""#163 契约统一单测：两个工具直接吃 #152 取证包，旧形状不静默改义。"""
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools", "naming"))

import apply_batch as ab  # noqa: E402
import check_conflicts as cc  # noqa: E402

PACKET = os.path.join(REPO, "data", "status", "naming_batch3_packet_20261201.json")


def write(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)


def make_structs(tmp):
    d = os.path.join(tmp, "structs")
    os.makedirs(d)
    write(os.path.join(d, "CUnit.json"), {
        "class": "CUnit", "binary_size": 16,
        "known_members": {"0x4": {"name": "m_nTodo_04", "type": "int", "source": "?", "name_note": "?"}},
    })
    return d


class ContractTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_raw_packet_dry_run_ok_no_write(self):
        before = hashlib.sha256(open(os.path.join(REPO, "data/annotations/structs/RenderTarget.json"), "rb").read()).hexdigest()
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ab.dry_run(ab.load_entries(PACKET), os.path.join(REPO, "data/annotations/structs"))
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("无可落地条目", out)
        self.assertIn("[dry-run] 未写入任何文件", out)
        after = hashlib.sha256(open(os.path.join(REPO, "data/annotations/structs/RenderTarget.json"), "rb").read()).hexdigest()
        self.assertEqual(before, after, "零落地：dry-run 不得改注解")

    def test_raw_packet_check_conflicts_ok(self):
        with redirect_stdout(io.StringIO()):
            entries = cc.load_packet(PACKET)
        self.assertEqual(len(entries), 13, "应只含 需补探针 13 条，剔除 7 条跳过")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cc.run("all", PACKET, os.path.join(REPO, "data/annotations/structs"), "b3")
        self.assertEqual(rc, 0)
        self.assertIn("entries=13", buf.getvalue())
        self.assertIn("block=0", buf.getvalue())

    def test_missing_fields_readable(self):
        p = os.path.join(self.dir, "p.json")
        d = make_structs(self.dir)
        write(p, {"packets": [{"cls": "CUnit", "offset": "0x4", "candidate_name": "m_x",
                               "type": "int", "source": "s"}]})
        with self.assertRaises(ab.BatchError) as cm:
            ab.validate_entries(ab.load_entries(p), d)
        self.assertIn("name_note", str(cm.exception))

    def test_extra_fields_not_silent(self):
        p = os.path.join(self.dir, "p.json")
        write(p, {"packets": [{"cls": "CUnit", "offset": "0x4", "candidate_name": "m_x",
                               "type": "int", "source": "s", "name_note": "n", "zzz_meta": 1}]})
        buf = io.StringIO()
        with redirect_stdout(buf):
            ab.load_entries(p)
        self.assertIn("zzz_meta", buf.getvalue(), "多余字段必须显式提示，不得静默忽略")

    def test_bad_offset_type_error(self):
        p = os.path.join(self.dir, "p.json")
        d = make_structs(self.dir)
        write(p, {"packets": [{"cls": "CUnit", "offset": "zz", "candidate_name": "m_x",
                               "type": "int", "source": "s", "name_note": "n"}]})
        with self.assertRaises(ab.BatchError) as cm:
            ab.validate_entries(ab.load_entries(p), d)
        self.assertIn("offset", str(cm.exception))

    def test_old_entries_shape_unchanged(self):
        d = make_structs(self.dir)
        p = os.path.join(self.dir, "old.json")
        write(p, {"entries": [{"cls": "CUnit", "offset": "0x4", "name": "m_x",
                               "type": "int", "source": "s", "name_note": "n"}]})
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ab.dry_run(ab.load_entries(p), d)
        self.assertEqual(rc, 0)
        self.assertIn("will-write", buf.getvalue(), "旧 entries 形状必须仍可落地")


if __name__ == "__main__":
    unittest.main()
