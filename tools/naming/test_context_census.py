#!/usr/bin/env python3
"""context_census 纯函数单测（#135）。直接跑：python3 tools/naming/test_context_census.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_census as C  # noqa: E402


class TestContextTier(unittest.TestCase):
    def test_t1_string(self):
        self.assertEqual(C.context_tier({'str', 'read'}), 'T1')

    def test_t2_arg(self):
        self.assertEqual(C.context_tier({'arg'}), 'T2')

    def test_t2_cmp(self):
        self.assertEqual(C.context_tier({'cmp'}), 'T2')

    def test_t3_const(self):
        self.assertEqual(C.context_tier({'const'}), 'T3')

    def test_t5_bare_read(self):
        self.assertEqual(C.context_tier(set()), 'T5')


def _rec(va, line, owner):
    return {'va': va, 'line_no': 1, 'line': line, 'owner': owner}


class TestAttributeOffset(unittest.TestCase):
    RECORDS = [
        _rec(0x401000, 'mov eax,DWORD PTR [esi+0x554]', 'MUIDialog'),
        _rec(0x401010, 'mov ecx,DWORD PTR [esi+0x554]', 'MUIDialog'),
        _rec(0x402000, 'mov edx,DWORD PTR [edi+0x554]', 'OtherClass'),
        _rec(0x403000, 'mov eax,DWORD PTR [esi+0x100]', 'MUIDialog'),
    ]

    def test_own_class_hit(self):
        r = C.attribute_offset('MUIDialog', 0x554, self.RECORDS)
        self.assertEqual(r['own_class_hits'], 2)
        self.assertEqual(r['other_classes'], {'OtherClass': 1})
        self.assertEqual(r['verdict'], 'own_class_function_hit')

    def test_other_class_only(self):
        r = C.attribute_offset('MUIDialog', 0x554, [self.RECORDS[2]])
        self.assertEqual(r['own_class_hits'], 0)
        self.assertEqual(r['verdict'], 'other_class_only')

    def test_no_attrib(self):
        recs = [_rec(0x401000, 'mov eax,DWORD PTR [esi+0x999]', None)]
        r = C.attribute_offset('MUIDialog', 0x999, recs)
        self.assertEqual(r['hits'], 1)
        self.assertEqual(r['verdict'], 'no_attrib')

    def test_no_hit(self):
        r = C.attribute_offset('MUIDialog', 0xabc, self.RECORDS)
        self.assertEqual(r['hits'], 0)
        self.assertEqual(r['verdict'], 'no_attrib')


class TestEmitCandidates(unittest.TestCase):
    def test_emit_keeps_candidate_null_and_hint(self):
        rows = [{'cls': 'X', 'offset': '0x1', 'name': 'm_unk_0x1', 'tier': 'T2',
                 'functions': ['a.json'], 'ops': ['arg'],
                 'lines': [{'text': 'UIButton::SetText(this, m_unk_0x1);', 'ops': ['arg']}]}]
        out = C.emit_candidates(rows)
        self.assertIsNone(out[0]['candidate_name'])
        self.assertEqual(out[0]['candidate_hint'], 'arg:UIButton::SetText')
        self.assertEqual(out[0]['functions'], 1)
        self.assertEqual(out[0]['function_count'], 1)
        self.assertEqual(out[0]['tier'], 'T2')


if __name__ == '__main__':
    unittest.main()
