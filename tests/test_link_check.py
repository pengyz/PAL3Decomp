import json
import os
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
import link_check  # noqa: E402


class LinkCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='linkcheck_')
        os.makedirs(os.path.join(self.tmp, 'tools'))
        os.makedirs(os.path.join(self.tmp, 'data', 'status'))

    def _classifier(self, buckets):
        path = os.path.join(self.tmp, 'tools', 'link_unresolved_classify.py')
        with open(path, 'w', encoding='utf-8') as f:
            f.write('import json\n')
            f.write('d=json.loads(%r)\n' % json.dumps({'buckets': buckets}))
            f.write('open(%r,"w").write(json.dumps(d))\n' %
                    os.path.join(self.tmp, 'data', 'status', 'link_unresolved_buckets.json'))
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)

    def _baseline(self, gaps):
        with open(os.path.join(self.tmp, 'data', 'status', 'link_buckets_baseline.json'), 'w') as f:
            json.dump({'buckets': {'declared_undefined': gaps}}, f)

    def test_clean_baseline_writes_and_ok(self):
        self._classifier({'declared_undefined': [1, 2], 'crt_boundary': []})
        self._baseline([1, 2])
        r = link_check.evaluate(self.tmp)
        self.assertTrue(r['ok'])
        self.assertTrue(r['baseline_written'])
        self.assertEqual(r['counts']['declared_undefined'], 2)

    def test_gap_growth_fails(self):
        self._classifier({'declared_undefined': [1, 2, 3]})
        self._baseline([1, 2])
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertIn('gap_growth', r['reason'])
        self.assertFalse(r['baseline_written'], '失败时不得刷新基线')

    def test_skip_link_never_runs_classifier(self):
        r = link_check.evaluate('/nonexistent-project', skip_link=True)
        self.assertTrue(r['ok'])
        self.assertTrue(r['skipped'])
        self.assertEqual(r['reason'], 'skipped')

    def test_signature_mismatch_fails(self):
        self._classifier({'declared_undefined': [], 'signature_mismatch': [{'symbol': 'x'}]})
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertIn('signature_mismatch', r['reason'])

    def test_missing_classifier_is_advisory(self):
        r = link_check.evaluate(self.tmp)
        self.assertTrue(r['ok'])
        self.assertTrue(r['reason'].startswith('classifier_exit') or r['reason'])

    def test_first_run_without_baseline_ok(self):
        self._classifier({'declared_undefined': [1]})
        r = link_check.evaluate(self.tmp)
        self.assertTrue(r['ok'])
        self.assertIsNone(r['prev_gaps'])
        self.assertTrue(r['baseline_written'])


if __name__ == '__main__':
    unittest.main()
