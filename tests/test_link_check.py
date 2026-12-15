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
        # 默认放一个 census：有 census 才走分类器（没有 census 是 advisory 分支）
        with open(os.path.join(self.tmp, 'data', 'status', 'link_census.json'), 'w') as f:
            json.dump({'unresolved': {}}, f)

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

    def _known(self, entries):
        p = os.path.join(self.tmp, 'data', 'status', 'link_known_blockers.json')
        with open(p, 'w', encoding='utf-8') as f:
            json.dump({'schema': 1, 'entries': entries}, f)
        return p

    def _evidence_file(self, rel='docs/audit/x.md'):
        p = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write('# evidence\n')
        return rel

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

    def test_new_signature_mismatch_fails(self):
        self._classifier({'declared_undefined': [],
                          'signature_mismatch': [{'symbol': 'x', 'definition': 'a.cpp:1'}]})
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertIn('signature_mismatch', r['reason'])
        self.assertEqual(len(r['sig_new']), 1)

    def test_known_blocker_signature_mismatch_passes(self):
        ev = self._evidence_file()
        self._known([{'symbol': 'x', 'definition': 'a.cpp:1',
                      'evidence': ev}])
        self._classifier({'declared_undefined': [],
                          'signature_mismatch': [{'symbol': 'x', 'definition': 'a.cpp:9'}]})
        r = link_check.evaluate(self.tmp)
        self.assertTrue(r['ok'], r['reason'])
        self.assertEqual(r['sig_new'], [])
        self.assertEqual(len(r['sig_known']), 1)

    def test_known_blocker_with_moved_definition_fails(self):
        ev = self._evidence_file()
        self._known([{'symbol': 'x', 'definition': 'a.cpp:1', 'evidence': ev}])
        self._classifier({'declared_undefined': [],
                          'signature_mismatch': [{'symbol': 'x', 'definition': 'b.cpp:1'}]})
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertEqual(len(r['sig_new']), 1)

    def test_known_blocker_without_evidence_fails(self):
        self._known([{'symbol': 'x', 'definition': 'a.cpp:1', 'evidence': ''}])
        self._classifier({'declared_undefined': [],
                          'signature_mismatch': [{'symbol': 'x', 'definition': 'a.cpp:1'}]})
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertEqual(r['known_invalid'][0]['why'], 'missing_evidence')

    def test_known_blocker_with_missing_evidence_file_fails(self):
        self._known([{'symbol': 'x', 'definition': 'a.cpp:1',
                      'evidence': 'docs/audit/nope.md'}])
        self._classifier({'declared_undefined': [],
                          'signature_mismatch': [{'symbol': 'x', 'definition': 'a.cpp:1'}]})
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertEqual(r['known_invalid'][0]['why'], 'evidence_file_missing')

    def test_missing_census_is_advisory(self):
        os.remove(os.path.join(self.tmp, 'data', 'status', 'link_census.json'))
        r = link_check.evaluate(self.tmp)
        self.assertTrue(r['ok'])
        self.assertEqual(r['reason'], 'no_link_census')

    def test_missing_classifier_is_fail_closed(self):
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertTrue(r['reason'].startswith('classifier_'))

    def test_buckets_unreadable_is_fail_closed(self):
        path = os.path.join(self.tmp, 'tools', 'link_unresolved_classify.py')
        with open(path, 'w', encoding='utf-8') as f:
            f.write('print("no buckets written")\n')
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
        r = link_check.evaluate(self.tmp)
        self.assertFalse(r['ok'])
        self.assertEqual(r['reason'], 'buckets_unreadable')

    def test_first_run_without_baseline_ok(self):
        self._classifier({'declared_undefined': [1]})
        r = link_check.evaluate(self.tmp)
        self.assertTrue(r['ok'])
        self.assertIsNone(r['prev_gaps'])
        self.assertTrue(r['baseline_written'])


if __name__ == '__main__':
    unittest.main()
