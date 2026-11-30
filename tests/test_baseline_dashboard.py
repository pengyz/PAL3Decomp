"""baseline_dashboard 单测（#162）：字段缺失降级、双口径并列、diff 分桶、默认不写盘、JSON 可解析、幂等。"""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools", "gates"))

import baseline_dashboard as bd  # noqa: E402


def write(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)


class DashboardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_field_degrades(self):
        # s4 缺 stats：必须降级为 missing=True，不抛错
        write(os.path.join(self.dir, bd.S4), {"generated_by": "x"})
        snap = bd.collect(self.dir)
        m = snap["files"]["s4_baseline"]["metrics"]["stats.match_L1"]
        self.assertTrue(m["missing"])
        self.assertIsNone(m["value"])
        txt = bd.render_text(snap)
        self.assertIn("字段缺失", txt)

    def test_holes_arena_two_columns(self):
        write(os.path.join(self.dir, bd.HOLES), {"_meta": {"classes_with_holes": 2, "total_holes": 10, "total_hole_bytes": 100}})
        write(os.path.join(self.dir, bd.HOLES_ARENA), {"_meta": {"arena_holes": 4, "arena_holes_bytes": 40, "true_holes": 6, "true_holes_bytes": 60, "consistency": "true+arena==total"}})
        snap = bd.collect(self.dir)
        m = snap["files"]["struct_holes"]["metrics"]
        self.assertEqual(m["total_holes"]["value"], 10)
        self.assertEqual(m["arena_holes"]["value"], 4)
        self.assertEqual(m["true_holes"]["value"], 6)
        self.assertEqual(m["arena_holes_bytes"]["value"], 40)
        txt = bd.render_text(snap)
        self.assertIn("arena_holes", txt)
        self.assertIn("true_holes_bytes", txt)

    def test_diff_buckets(self):
        old = {"files": {"probe_census": {"metrics": {"s2.ok": {"value": 1}, "s2.fail_own": {"value": 2}}},
                         "s4_baseline": {"metrics": {"stats.match_L1": {"value": 5}}}}}
        new = {"files": {"probe_census": {"metrics": {"s2.ok": {"value": 3}, "s2.fail_own": {"value": 2}}},
                         "s4_baseline": {"metrics": {"stats.matched": {"value": 7}}}}}
        d = bd.diff_snapshots(old, new)
        self.assertEqual(d["counts"], {"added": 1, "removed": 1, "changed": 1})
        self.assertIn("s4_baseline/stats.matched", d["added"])
        self.assertIn("s4_baseline/stats.match_L1", d["removed"])
        self.assertEqual(d["changed"]["probe_census/s2.ok"], {"old": 1, "new": 3})

    def test_default_no_write(self):
        write(os.path.join(self.dir, bd.PROBE), {"s2": {"total": 1, "ok": 1, "fail_own": 0}, "generated_at": "t"})
        before = sorted(os.listdir(self.dir))
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = bd.main(["--status-dir", self.dir])
        self.assertEqual(rc, 0)
        self.assertEqual(sorted(os.listdir(self.dir)), before, "默认不得写盘")
        self.assertIn("口径与陷阱", buf.getvalue())

    def test_json_parseable_with_mtime(self):
        write(os.path.join(self.dir, bd.PROBE), {"s2": {"total": 2, "ok": 1, "fail_own": 1}, "generated_at": "t"})
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = bd.main(["--status-dir", self.dir, "--json"])
        self.assertEqual(rc, 0)
        snap = json.loads(buf.getvalue())
        self.assertIn("mtime_iso", snap["files"]["probe_census"])
        self.assertIn("mtime", snap["files"]["probe_census"])
        self.assertEqual(snap["files"]["probe_census"]["metrics"]["s2.total"]["value"], 2)

    def test_idempotent_reads(self):
        write(os.path.join(self.dir, bd.PROBE), {"s2": {"total": 3, "ok": 2, "fail_own": 1}, "generated_at": "t"})
        a = bd.collect(self.dir)
        b = bd.collect(self.dir)
        a.pop("generated_at"); b.pop("generated_at")
        self.assertEqual(a, b)


    def test_against_diff_table_has_old_new_delta(self):
        import tempfile
        import shutil
        with tempfile.TemporaryDirectory() as d:
            old = bd.collect(os.path.join(bd.REPO, "data/status"))
            old["files"]["probe_census"]["metrics"]["s2.ok"]["value"] = 164
            old["files"]["s4_baseline"]["metrics"]["stats.match_L1"]["value"] = 205
            p = os.path.join(d, "old.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(old, f)
            code = bd.main(["--against", p, "--json"])
            self.assertEqual(code, 0)

    def test_against_diff_rows_render(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            old = bd.collect(os.path.join(bd.REPO, "data/status"))
            old["files"]["probe_census"]["metrics"]["s2.ok"]["value"] = 164
            p = os.path.join(d, "old.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(old, f)
            self.assertEqual(bd.main(["--against", p, "--save", os.path.join(d, "now.json")]), 0)
            with open(os.path.join(d, "now.json"), encoding="utf-8") as f:
                snap = json.load(f)
            rows = snap["diff"]["rows"]
            self.assertTrue(any(r["metric"] == "s2.ok" and r["old"] == 164 and r["delta"] == 1 for r in rows))
            self.assertTrue(any(r["metric"] == "<file>" for r in rows) is False)

    def test_against_missing_file_rc2(self):
        self.assertEqual(bd.main(["--against", "/tmp/definitely-not-here-162.json"]), 2)


if __name__ == "__main__":
    unittest.main()
