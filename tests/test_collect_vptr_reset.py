"""#471 Reset* vptr 首写注入（无 `x = this;` 别名体的 ctor 形态）。"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline', 'gen'))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stages.collect import _apply_export_surface_facts  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run(name):
    d = json.load(open(os.path.join(ROOT, 'asm', 'pal3', 'decomp', name), encoding='utf-8'))
    return _apply_export_surface_facts(d['decompiled_c'], d)


class ResetVptrTest(unittest.TestCase):
    def test_reset_horizontal_gets_vptr(self):
        out = _run('RenderTarget_ResetHorizontalvoid_004be8d0.json')
        self.assertIn('((RenderTarget *)this) = 0x56F510UL', out)

    def test_reset_base_gets_vptr(self):
        out = _run('RenderTarget_ResetBasevoid_004bed00.json')
        self.assertIn('((RenderTarget *)this) = 0x56F564UL', out)

    def test_no_duplicate_when_alias_form(self):
        # 同一函数重复应用应幂等（已有 vptr 行不再插）
        once = _run('RenderTarget_ResetVerticalvoid_004bea60.json')
        self.assertEqual(once.count('// [#450] vptr'), 1)


if __name__ == '__main__':
    unittest.main()
