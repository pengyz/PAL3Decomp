"""#469 literal_pool 覆盖关系单测。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipeline.check_annotations import (  # noqa: E402
    _literal_pool_coverage_ranges,
    _literal_pool_covers,
)


class LiteralPoolCoverageTest(unittest.TestCase):
    def test_covered_inside_range(self):
        ranges = [(0x56AEE8, 0x56AEF8)]
        self.assertTrue(_literal_pool_covers(0x56AEF0, ranges))

    def test_adjacent_not_covered(self):
        ranges = [(0x56AEE8, 0x56AEF8)]
        self.assertFalse(_literal_pool_covers(0x56AEF8, ranges))  # 右开区间
        self.assertFalse(_literal_pool_covers(0x56AEE7, ranges))

    def test_real_pool_ranges_cover_known_orphan(self):
        ranges = _literal_pool_coverage_ranges()
        self.assertTrue(ranges, 'literal_pool.json 应可读')
        # 59 条池余部病之一(实盘): dword_56AEE8 落在池条目区间内
        self.assertTrue(_literal_pool_covers(0x56AEE8, ranges))


if __name__ == '__main__':
    unittest.main()
