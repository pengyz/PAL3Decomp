"""[R15 2026-12-19] 字节结构缺口候选分类器回归测试。

覆盖用户 m14570 的正式工具契约：
- ret imm 差 ⇒ param_count（对照 sig_model 预期栈字节）
- 同基址内存位移差 ⇒ field_offset，成员表命中时给出成员名
- 成员基址丢失（[ecx+disp] vs 绝对地址）⇒ field_missing，不被 global_symbol 吞掉
- JCC signed/unsigned 对 ⇒ branch_signedness；je/jbe 等 ⇒ branch_condition（非候选）
- 相对跳转目标变化忽略（代码长度变化造成，不是独立根因）
- 编译窗口尾部不完整且长度=size ⇒ length_longer；完整尾控制流不一致 ⇒ tail_flow
- 候选分层：干净候选（仅结构类别）与 noisy（混入噪声）
"""
import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(_ROOT, 'tools'))

import byte_structural_gap_candidates as bgc  # noqa: E402


def _ins(hexs):
    ins = bgc.disasm(bytes.fromhex(hexs))
    assert ins, hexs
    return ins


class TestByteStructuralGapCandidates(unittest.TestCase):
    def test_expected_ret_bytes(self):
        self.assertEqual(bgc.expected_ret_bytes(
            {'cc': 'thiscall', 'params': [{'type': 'int'}, {'type': 'int'}]}, {}), 8)
        self.assertEqual(bgc.expected_ret_bytes(
            {'cc': 'cdecl', 'params': [{'type': 'int'}]}, {}), 0)
        self.assertEqual(bgc.expected_ret_bytes(
            {'cc': 'stdcall', 'params': [{'type': 'void *'}]}, {}), 4)
        self.assertEqual(bgc.expected_ret_bytes(
            {'cc': 'thiscall', 'params': [{'type': 'UnknownType'}]}, {}), None)

    def test_param_count(self):
        a = _ins('c20400')[0]
        b = _ins('c22000')[0]
        out = bgc.classify_pair(a, b, [], {}, {})
        self.assertEqual([x['category'] for x in out], ['param_count'])
        self.assertEqual(out[0]['detail']['orig_ret'], 4)
        self.assertEqual(out[0]['detail']['ours_ret'], 32)

    def test_field_offset_and_members(self):
        a = _ins('8b948118010000')[0]
        b = _ins('8b94811c010000')[0]
        members = {0x118: {'name': 'm_nEffect', 'type': 'int'},
                   0x11c: {'name': 'm_pEffect', 'type': 'CEffect *[8]'}}
        meta = {'members': members, 'owner_class': 'CEffectSystem', 'sig_model': None}
        out = bgc.classify_pair(a, b, [], meta, {})
        self.assertEqual([x['category'] for x in out], ['field_offset'])
        d = out[0]['detail']
        self.assertEqual(d['delta'], 4)
        self.assertEqual(d['member_at_orig']['name'], 'm_nEffect')
        self.assertEqual(d['member_at_ours']['name'], 'm_pEffect')

    def test_field_missing_even_nonzero_absolute_disp(self):
        a = _ins('884126')[0]          # mov byte ptr [ecx+0x26], al
        b = _ins('a202000000')[0]      # mov byte ptr [2], al
        out = bgc.classify_pair(a, b, [], {'members': {}, 'owner_class': 'PalScript'}, {})
        self.assertEqual([x['category'] for x in out], ['field_missing'])
        self.assertEqual(out[0]['detail']['orig_disp'], 0x26)
        self.assertEqual(out[0]['detail']['ours_disp'], 2)

    def test_jcc_signedness_vs_condition(self):
        a = _ins('7c01')[0]            # jl
        b = _ins('7201')[0]            # jb
        out = bgc.classify_pair(a, b, [], {}, {})
        self.assertEqual([x['category'] for x in out], ['branch_signedness'])

        a = _ins('7401')[0]            # je
        b = _ins('7601')[0]            # jbe
        out = bgc.classify_pair(a, b, [], {}, {})
        self.assertEqual([x['category'] for x in out], ['branch_condition'])

    def test_jcc_relative_target_ignored(self):
        a = _ins('7405')[0]            # je +5
        b = _ins('7408')[0]            # je +8
        self.assertEqual(bgc.classify_pair(a, b, [], {}, {}), [])

    def test_length_longer_and_tail_flow(self):
        # 窗口在指令中间结束（comp_len==orig_len==size）⇒ 编译体长于原函数窗口
        orig = _ins('8bc3')            # mov eax,ebx (完整 2B)
        comp = bgc.disasm(bytes.fromhex('83c8'))  # 只有 83 c8，不完整
        flow = bgc._flow_categories(orig, comp, 2, 2, comp_true_len=5, orig_true_len=2)
        self.assertIn('length_longer', flow)
        self.assertNotIn('tail_flow', flow)

        orig2 = _ins('5fc3')           # pop edi; ret
        comp2 = _ins('8bc0')           # mov eax,eax
        flow2 = bgc._flow_categories(orig2, comp2, 2, 2)
        self.assertIn('tail_flow', flow2)
        self.assertEqual(flow2['tail_flow']['orig_terminal'], 'ret')
        self.assertIsNone(flow2['tail_flow']['ours_terminal'])

    def test_pair_replace_aligns_by_mnemonic(self):
        orig = _ins('8bc1' '8bd0' 'c3')   # mov eax,ecx; mov edx,eax; ret
        comp = _ins('8bc1' 'c3')          # mov eax,ecx; ret
        pairs = bgc._pair_replace(orig, comp)
        self.assertEqual(len(pairs), 3)
        mnem = [(a['mnemonic'] if a else None, b['mnemonic'] if b else None)
                for a, b in pairs]
        self.assertEqual(mnem.count(('mov', 'mov')), 1)
        self.assertEqual(mnem.count(('mov', None)), 1)
        self.assertEqual(mnem.count(('ret', 'ret')), 1)

    def test_analyze_item_clean_candidate(self):
        orig = '898108010000c3'       # mov [ecx+0x108],eax; ret
        comp = '89810c010000c3'       # mov [ecx+0x10c],eax; ret
        item = {
            'name': 'CEffectSystem::DestroyEffectByIndex(int)',
            'va': '0x004c5b30', 'size': 7, 'compiled_len': 7,
            'orig_hex': orig, 'comp_hex': comp, 'diffs': [3], 'n_diff': 1,
        }
        r = bgc.analyze_item(item, 'unit.cc', {}, {}, {}, {})
        self.assertEqual(r['candidate_tier'], 'clean')
        self.assertEqual(r['primary_category'], 'field_offset')
        self.assertTrue(r['structural_candidate'])

    def test_analyze_item_noisy_candidate(self):
        orig = '8b01c3'                # mov eax,[ecx]; ret
        comp = '8b02c3'                # mov eax,[edx]; ret
        item = {
            'name': 'Foo::Bar()', 'va': '0x00400000', 'size': 3, 'compiled_len': 3,
            'orig_hex': orig, 'comp_hex': comp, 'diffs': [1], 'n_diff': 1,
        }
        r = bgc.analyze_item(item, 'unit.cc', {}, {}, {}, {})
        self.assertEqual(r['candidate_tier'], None)
        self.assertIn('register_choice', r['categories'])
        self.assertFalse(r['structural_candidate'])

    def test_flow_ignores_trailing_nop_padding(self):
        orig = _ins('c20400')            # ret 4
        comp = _ins('c39090')            # ret; nop; nop
        flow = bgc._flow_categories(orig, comp, 3, 3)
        self.assertNotIn('tail_flow', flow)

    def test_true_length_gate_and_updateframe_clean(self):
        # 0x4af760 PalScriptWaitObj::UpdateFrame：obj 真实 16B=c3+15*nop，去尾部填充后 1B
        # 生成体 ret 0 vs 原 ret 4 ⇒ param_count；不得因尾部 nop/tail_flow 变成 noisy。
        item = {
            'name': 'PalScriptWaitObj::UpdateFrame(void)', 'va': '0x004af760',
            'symbol': '?UpdateFrame@PalScriptWaitObj@@UAEXXZ',
            'size': 3, 'compiled_len': 3,
            'orig_hex': 'c20400', 'comp_hex': 'c39090',
            'compiled_full_hex': 'c3', 'true_compiled_len': 1,
            'reloc_offsets': [], 'diffs': [0, 1, 2], 'n_diff': 3,
        }
        r = bgc.analyze_item(item, 'unit.cc', {}, {}, {}, {})
        self.assertEqual(r['candidate_tier'], 'clean')
        self.assertEqual(r['primary_category'], 'param_count')
        self.assertNotIn('tail_flow', r['categories'])
        self.assertNotIn('extra_instr', r['categories'])
        self.assertNotIn('length_longer', r['categories'])

    def test_ondevicelost_real_longer_is_noisy_not_clean(self):
        # obj 真实长度 43 > size 40（窗口外还带 ret 4）；不得 clean；primary 应为 field_missing
        orig = ('83b9c400000001741c8b44240483f801740583f802750c8b91b800000085d2750233c0'
                '8901c20400')
        comp_full = ('83b9c400000001741f8b44240483f801740583f802750c8b91b800000085d27502'
                     '33c0a300000000c20400')
        item = {
            'name': 'RenderTarget::OnDeviceLost(int)', 'va': '0x004bdc10',
            'size': 40, 'compiled_len': 40,
            'orig_hex': orig, 'comp_hex': comp_full[:80],
            'compiled_full_hex': comp_full, 'true_compiled_len': 43,
            'reloc_offsets': [36, 37, 38, 39],
            'diffs': [8, 35], 'n_diff': 2,
        }
        r = bgc.analyze_item(item, 'unit.cc', {}, {}, {}, {})
        self.assertEqual(r['candidate_tier'], 'noisy')
        self.assertEqual(r['primary_category'], 'field_missing')
        self.assertIn('length_longer', r['categories'])
        self.assertNotIn('tail_flow', r['categories'])

    def test_reloc_masks_zero_disp(self):
        a = _ins('dc0df8957a01')[0]       # fmul qword [0x17a95f8]
        b = _ins('dc0d00000000')[0]       # fmul qword [0] (reloc 零字节)
        out = bgc.classify_pair(a, b, [], {}, {}, reloc_offsets={2, 3, 4, 5})
        self.assertEqual(out, [])

    def test_reloc_does_not_hide_field_width(self):
        # 0x4e05b0 CreatePreview：唯一真实差异是 fmul dword vs qword，不能叠加 global_symbol
        orig = ('d905f8957a01d85c2404dfe0f6c440757f8b0d50dabf008b442404568b3588a15600'
                '5768e903000051a3f8957a01ffd68b1550dabf0068eb030000528bf8ffd6d90594fc'
                '5600d80df8957a018bf0e8112f0700506a016805040000578b3d80a15600ffd7d905'
                'f8957a0183ec08dd1c24683c885d0068e4957a01e8532a070083c41068e4957a016a'
                '006a0c56ffd75f5ec3')
        comp = ('d90500000000d85c2404dfe0f6c440757f8b0d000000008b442404568b3500000000'
                '5768e903000051a300000000ffd68b150000000068eb030000528bf8ffd6d9050000'
                '0000dc0d000000008bf0e800000000506a016805040000578b3d00000000ffd7d905'
                '0000000083ec08dd1c2468000000006800000000e80000000083c41068000000006a'
                '006a0c56ffd75f5ec3')
        relocs = [2, 3, 4, 5, 19, 20, 21, 22, 30, 31, 32, 33, 42, 43, 44, 45, 50, 51, 52,
                  53, 66, 67, 68, 69, 72, 73, 74, 75, 79, 80, 81, 82, 94, 95, 96, 97,
                  102, 103, 104, 105, 113, 114, 115, 116, 118, 119, 120, 121, 123, 124,
                  125, 126, 131, 132, 133, 134]
        item = {
            'name': 'CCBStage::CreatePreview(float)', 'va': '0x004e05b0',
            'size': 145, 'compiled_len': 145,
            'orig_hex': orig, 'comp_hex': comp,
            'compiled_full_hex': comp, 'true_compiled_len': 145,
            'reloc_offsets': relocs, 'diffs': [70], 'n_diff': 1,
        }
        r = bgc.analyze_item(item, 'unit.cc', {}, {}, {}, {})
        self.assertEqual(r['categories'], {'field_width': 1})
        self.assertEqual(r['primary_category'], 'field_width')
        self.assertEqual(r['candidate_tier'], 'clean')

    def test_primary_param_count_beats_stack_frame(self):
        # 0x441380 ShowEffect：ret 0x10 vs 0x0c (param_count) 优先于 5 处 stack_frame
        orig = ('83ec108b4424148b542418894424048b44241c89442408895424008b5424208d44240050'
                '83c14889542410e8f04b000083c410c21000')
        comp = ('83ec108b4424148b54241c894424048b44241889442400895424088b5424148d44240050'
                '83c14889542410e80000000083c410c20c00')
        item = {
            'name': 'CCBUICtrl::ShowEffect(int,int,int)', 'va': '0x00441380',
            'size': 54, 'compiled_len': 54,
            'orig_hex': orig, 'comp_hex': comp,
            'compiled_full_hex': comp, 'true_compiled_len': 54,
            'reloc_offsets': [44, 45, 46, 47], 'diffs': [10, 18, 22, 26, 30, 52], 'n_diff': 6,
        }
        r = bgc.analyze_item(item, 'unit.cc', {}, {}, {}, {})
        self.assertEqual(r['primary_category'], 'param_count')
        self.assertIn('stack_frame', r['categories'])

    def test_type_size_array_before_pointer(self):
        self.assertEqual(bgc._type_size('char *[8]', {}), 32)
        self.assertEqual(bgc._type_size('char *', {}), 4)
        self.assertEqual(bgc._type_size('char [8]', {}), 8)
        self.assertEqual(bgc._type_size('int[2][3]', {}), 24)

    def test_window_truncated_not_clean(self):
        nops = '90' * 256
        item = {
            'name': 'Big::Func()', 'va': '0x00900000', 'size': 300, 'compiled_len': 300,
            'orig_hex': nops, 'comp_hex': nops, 'diffs': [], 'n_diff': 0,
            'true_compiled_len': 300,
        }
        r = bgc.analyze_item(item, 'unit.cc', {}, {}, {}, {})
        self.assertIn('window_truncated', r['categories'])
        self.assertNotEqual(r['candidate_tier'], 'clean')
        self.assertTrue(r['window_truncated'])

    def test_enrich_detail_contract_fields(self):
        # compare_pal3 新契约：true_compiled_len/reloc_offsets/compiled_tail_hex
        item = {
            'name': 'PalScriptWaitObj::UpdateFrame(void)', 'va': '0x004af760',
            'size': 3, 'compiled_len': 3,
            'orig_hex': 'c20400', 'comp_hex': 'c39090',
            'true_compiled_len': 1, 'reloc_offsets': [], 'compiled_tail_hex': '',
            'diffs': [0, 1, 2], 'n_diff': 3,
        }
        e = bgc._enrich_from_obj(item, {})
        self.assertEqual(e['data_source'], 'detail')
        r = bgc.analyze_item(e, 'unit.cc', {}, {}, {}, {})
        self.assertEqual(r['candidate_tier'], 'clean')
        self.assertEqual(r['primary_category'], 'param_count')

    def test_detail_full_hex_long_function(self):
        # size>256：新契约 compiled_full_hex 完整覆盖，不得被 256B 窗口截断
        body = b'\x90' * 300
        item = {
            'name': 'Big::Func(void)', 'va': '0x004d71e0', 'symbol': '?Func@Big@@QAEXXZ',
            'size': 300, 'compiled_len': 300,
            'orig_hex': body.hex(), 'comp_hex': body[:256].hex(),
            'true_compiled_len': 300, 'reloc_offsets': [],
            'compiled_full_hex': body.hex(), 'compiled_tail_hex': '',
            'diffs': [0], 'n_diff': 1,
        }
        e = bgc._enrich_from_obj(item, {})
        self.assertEqual(e['data_source'], 'detail')
        self.assertEqual(len(bytes.fromhex(e['compiled_full_hex'])), 300)
        self.assertFalse(e.get('compiled_bytes_truncated'))

    def test_detail_incomplete_bytes_truncated_without_obj(self):
        # 旧契约 size>256 且无 obj：完整性校验必须标记截断，不可悄悄当 detail 完整
        item = {
            'name': 'Big::Func(void)', 'va': '0x004d71e0', 'symbol': '?Func@Big@@QAEXXZ',
            'size': 300, 'compiled_len': 300,
            'orig_hex': (b'\x90' * 300).hex(), 'comp_hex': (b'\x90' * 256).hex(),
            'true_compiled_len': 300, 'reloc_offsets': [],
            'compiled_tail_hex': '', 'diffs': [0], 'n_diff': 1,
        }
        e = bgc._enrich_from_obj(item, {})
        self.assertTrue(e.get('compiled_bytes_truncated'))
        self.assertEqual(e['data_source'], 'detail_partial')
        r = bgc.analyze_item(e, 'u.cc', {}, {}, {}, {})
        self.assertTrue(r['window_truncated'])
        self.assertNotEqual(r['candidate_tier'], 'clean')
    def test_first_diff_attribution_ignores_later_diffs(self):
        # 第一个差异在偏移 3（field_offset），后续差异是 ret（param_count）；
        # 首差异归因必须只取第一点。
        orig = '898108010000c20400'
        comp = '89810c010000c20000'
        item = {
            'name': 'X::F(int)', 'va': '0x00400000', 'size': 10, 'compiled_len': 10,
            'orig_hex': orig, 'comp_hex': comp, 'diffs': [3, 9], 'n_diff': 2,
            'first_diff': 3,
        }
        r = bgc.analyze_item(item, 'u.cc', {}, {}, {}, {})
        self.assertEqual(r['first_diff_offset'], 3)
        self.assertEqual(r['first_diff_category'], 'field_offset')
        self.assertEqual(r['first_diff_categories'], {'field_offset': 1})
        self.assertEqual(r['first_diff_evidence'][0]['category'], 'field_offset')
        # 全量归因仍能看到后续 ret 差异
        self.assertIn('param_count', r['categories'])

    def test_noisy_groups_keep_member_evidence_by_primary_and_first_diff(self):
        def item(cat, first, va, nd):
            return {
                'candidate_tier': 'noisy', 'va': va, 'file': 'unit.cc',
                'symbol': '?F@X@@QAEXXZ', 'name': 'X::F', 'n_diff': nd,
                'first_diff': 3, 'first_diff_offset': 3,
                'first_diff_category': first, 'first_diff_categories': {first: 1},
                'primary_category': cat, 'categories': {cat: 1},
                'abi': {'orig_ret': 0, 'ours_ret': 4},
                'first_diff_evidence': [{'category': first, 'offset': 3}],
                'evidence': [{'category': 'stack_frame', 'detail': {'orig_disp': 4}}],
            }
        items = [
            item('field_offset', 'field_offset', '0x00401000', 8),
            item('field_missing', 'field_missing', '0x00401004', 4),
            item('param_count', 'param_count', '0x00401008', 2),
            item('field_width', 'field_width', '0x0040100c', 6),
            {'candidate_tier': 'clean', 'va': '0x00401010', 'primary_category': 'field_offset',
             'first_diff_category': 'field_offset', 'n_diff': 1, 'categories': {}},
        ]
        out = bgc.group_noisy_items(items)
        primary = out['by_primary_category']
        self.assertEqual(primary['field_offset']['count'], 1)
        self.assertEqual(primary['field_missing']['count'], 1)
        self.assertEqual(primary['param_count']['count'], 1)
        self.assertEqual(primary['field_width']['count'], 1)
        self.assertNotIn('0x00401010', [m['va'] for g in primary.values() for m in g['members']])
        m = primary['field_offset']['members'][0]
        self.assertEqual(m['first_diff_evidence'], [{'category': 'field_offset', 'offset': 3}])
        self.assertEqual(m['evidence'], [{'category': 'stack_frame', 'detail': {'orig_disp': 4}}])
        self.assertEqual(m['abi'], {'orig_ret': 0, 'ours_ret': 4})
        self.assertEqual(m['file'], 'unit.cc')
        # first-diff 分组独立保留（可与 primary 不同）
        self.assertEqual(out['by_first_diff_category']['field_missing']['count'], 1)

    def test_analyze_emits_noisy_groups_with_member_evidence(self):
        import json
        import tempfile
        from unittest import mock
        synthetic = {
            'candidate_tier': 'noisy', 'va': '0x00401000', 'file': 'unit.cc',
            'symbol': '?F@X@@QAEXXZ', 'name': 'X::F', 'n_diff': 5, 'first_diff': 2,
            'first_diff_offset': 2, 'first_diff_category': 'field_offset',
            'first_diff_categories': {'field_offset': 1},
            'primary_category': 'field_offset', 'categories': {'field_offset': 1},
            'abi': {}, 'first_diff_evidence': [{'category': 'field_offset', 'offset': 2}],
            'evidence': [{'category': 'register_choice'}],
        }
        detail = {'units': {'unit.cc': [{
            'name': 'X::F', 'va': '0x00401000', 'size': 8,
            'orig_hex': '8b8108010000', 'comp_hex': '8b810c010000',
            'diffs': [3], 'n_diff': 1,
        }]}}
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
            json.dump(detail, f)
            path = f.name
        try:
            with mock.patch.object(bgc, 'load_annotations', return_value=({}, {}, {}, {})), \
                 mock.patch.object(bgc, '_enrich_from_obj', side_effect=lambda r, c: r), \
                 mock.patch.object(bgc, 'analyze_item', return_value=synthetic):
                out = bgc.analyze(path, 's', 'f', 'g', 'l', 'i')
        finally:
            os.unlink(path)
        group = out['noisy_groups']['by_primary_category']['field_offset']
        self.assertEqual(group['count'], 1)
        self.assertEqual(group['members'][0]['first_diff_evidence'],
                         [{'category': 'field_offset', 'offset': 2}])
        self.assertEqual(out['noisy_groups']['by_first_diff_category']['field_offset']['count'], 1)


if __name__ == '__main__':
    unittest.main()
