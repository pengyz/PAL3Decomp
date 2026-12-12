"""#650 fixup 事实标准（proof_status）单测。

四值语义见 data/status/fixup_proof_status.json 与 docs/audit/2026-12-10-fixup-proof-status.md。
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FIXUPS = os.path.join(REPO, 'pipeline', 'gen', 'fixups')
if FIXUPS not in sys.path:
    sys.path.insert(0, FIXUPS)

import proof_status as ps  # noqa: E402


class FourValuesTest(unittest.TestCase):
    def test_valid_values(self):
        for v in ps.STATUS_VALUES:
            entry = {'proof_status': v}
            if v == 'keep_unproven':
                entry.update({'unproven_reason': 'x', 'demo_ref': 'doc#1'})
            self.assertEqual(ps.validate_entry('r', entry), v)

    def test_invalid_value_rejected(self):
        with self.assertRaises(ps.ProofStatusError):
            ps.validate_entry('r', {'proof_status': 'done'})


class KeepUnprovenTest(unittest.TestCase):
    def test_missing_reason_or_ref_rejected(self):
        with self.assertRaises(ps.ProofStatusError):
            ps.validate_entry('r', {'proof_status': 'keep_unproven'})
        with self.assertRaises(ps.ProofStatusError):
            ps.validate_entry('r', {'proof_status': 'keep_unproven', 'demo_ref': 'doc#1'})
        with self.assertRaises(ps.ProofStatusError):
            ps.validate_entry('r', {'proof_status': 'keep_unproven', 'unproven_reason': 'x'})

    def test_with_reason_and_ref_ok(self):
        self.assertEqual(
            ps.validate_entry('r', {'proof_status': 'keep_unproven',
                                     'unproven_reason': 'x', 'demo_ref': 'doc#1'}),
            'keep_unproven')


class InventoryTest(unittest.TestCase):
    def test_unknown_not_blocking_and_counters(self):
        rows = [{'name': 'a', 'proof_status': 'unknown'},
                {'name': 'b', 'proof_status': 'idb_gap_demo'},
                {'name': 'c', 'proof_status': 'keep_unproven',
                 'unproven_reason': 'r', 'demo_ref': 'd'}]
        s = ps.summary(rows)
        self.assertEqual(s['total'], 3)
        self.assertEqual(s['unknown'], 1)
        self.assertEqual(s['keep_unproven'], 1)
        self.assertEqual(s['demo_done'], 1)

    def test_advisory_truncates_unknown_names(self):
        rows = [{'name': 'n%02d' % i, 'file': 'f.py', 'line': i,
                 'proof_status': 'unknown'} for i in range(25)]
        out = ps.format_advisory(rows, limit=20)
        self.assertIn('余 5 条 unknown', out)
        self.assertEqual(out.count('unknown: n'), 20)

    def test_inventory_file_counts_match(self):
        rows = ps.build_rows()
        s = ps.summary(rows)
        path = ps.STATUS_PATH
        if os.path.exists(path):
            import json
            meta = json.load(open(path, encoding='utf-8'))['meta']
            self.assertEqual(meta['counts'], s['counts'])
            self.assertEqual(meta['total'], s['total'])


if __name__ == '__main__':
    unittest.main()
