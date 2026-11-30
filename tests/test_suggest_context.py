"""#158：suggest.py 接入 context_census 的分档规则与接线（真实 decomp fixture）。"""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'naming'))

import context_census as CC  # noqa: E402


class ContextGradeTest(unittest.TestCase):
    """真实语料：data/decomp/asm/pal3/decomp/<Cls>_*.json。"""

    def setUp(self):
        self.ui = CC.context_for_class('UI3DModelNode')
        self.rs = CC.context_for_class('RoleStatePanel')
        self.sv = CC.context_for_class('ScriptVM')
        self.sale = CC.context_for_class('SaleUI')

    def test_multi_access_is_context_candidate(self):
        e = self.ui['m_nTodo_064']
        self.assertGreaterEqual(len(e['functions']), 2)
        self.assertEqual(CC.context_tier(e['ops']), 'T2')
        self.assertEqual(CC.grade_candidate(len(e['functions']), CC.context_tier(e['ops'])),
                         'context_candidate')

    def test_single_access_is_low_confidence(self):
        e = self.rs['m_unk_0x58']
        self.assertEqual(len(e['functions']), 1)
        self.assertEqual(CC.grade_candidate(1, CC.context_tier(e['ops'])),
                         'single_access_low_confidence')

    def test_zero_access_is_no_access(self):
        e = self.sv['m_nTodo_0A0']
        self.assertEqual(len(e['functions']), 0)
        self.assertEqual(CC.grade_candidate(0, CC.context_tier(e['ops'])), 'no_access')

    def test_t2_t3_t5_tiers(self):
        self.assertEqual(CC.context_tier(self.ui['m_nTodo_064']['ops']), 'T2')
        self.assertEqual(CC.context_tier(self.ui['m_nTodo_060']['ops']), 'T3')
        self.assertEqual(CC.context_tier(self.sale['m_unk_0x6204']['ops']), 'T5')


    def test_no_access_with_pdb_candidate_is_downgraded(self):
        import suggest
        os.environ.pop('SUGGEST_NO_CONTEXT', None)
        out, err = suggest.build_suggestion('SaleUI')
        self.assertIsNone(err)
        row = [r for r in out['members'] if r['current_name'] == 'bkWidth']
        self.assertTrue(row)
        r = row[0]
        self.assertEqual(r['candidate_grade'], 'no_access')
        self.assertNotEqual(r['suggest_level'], 'B')
        self.assertIsNone(r['name_note_template'])
        self.assertTrue(r['pdb_name_reference_only'])
        self.assertEqual(r['binary_own_class_hits'], 5)

    def test_single_access_is_capped_or_annotated(self):
        import suggest
        os.environ.pop('SUGGEST_NO_CONTEXT', None)
        out, err = suggest.build_suggestion('RoleStatePanel')
        self.assertIsNone(err)
        row = [r for r in out['members'] if r['current_name'] == 'm_unk_0x58']
        self.assertTrue(row)
        r = row[0]
        self.assertEqual(r['candidate_grade'], 'single_access_low_confidence')
        self.assertNotEqual(r['suggest_level'], 'B')
        self.assertIn('仅 1 个访问点', r['reason'] or '')

    def test_summarize_grades(self):
        rows = [{'candidate_grade': 'context_candidate'},
                {'candidate_grade': 'no_access'},
                {'candidate_grade': 'context_candidate'}]
        out = CC.summarize_grades(rows)
        self.assertEqual(out['context_candidate'], 2)
        self.assertEqual(out['no_access'], 1)


class SuggestWiringTest(unittest.TestCase):
    def test_build_suggestion_has_grade_and_summary(self):
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'naming'))
        os.environ.pop('SUGGEST_NO_CONTEXT', None)
        import suggest
        out, err = suggest.build_suggestion('UI3DModelNode')
        self.assertIsNone(err)
        self.assertIsNotNone(out['context_summary'])
        self.assertTrue(any(r.get('candidate_grade') for r in out['members']))

    def test_legacy_switch_disables_context(self):
        os.environ['SUGGEST_NO_CONTEXT'] = '1'
        try:
            import suggest
            out, err = suggest.build_suggestion('UI3DModelNode')
            self.assertIsNone(err)
            self.assertIsNone(out['context_summary'])
            self.assertFalse(any('candidate_grade' in r for r in out['members']))
        finally:
            os.environ.pop('SUGGEST_NO_CONTEXT', None)


if __name__ == '__main__':
    unittest.main()
