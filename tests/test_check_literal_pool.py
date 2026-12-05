import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from check_annotations import (  # noqa: E402
    _literal_pool_coverage_ranges,
    _literal_pool_covers,
    _literal_pool_entry_addrs,
)


def test_exact_pool_entry_is_known():
    addrs = _literal_pool_entry_addrs()
    assert 0x56AEE8 in addrs


def test_interior_not_exact_entry():
    # 0x56B7B8 是 char[25] 池条目；区间覆盖 0x56B7B8..0x56B7D0，但只有键地址本身算"有条目"
    addrs = _literal_pool_entry_addrs()
    ranges = _literal_pool_coverage_ranges()
    assert 0x56B7B8 in addrs
    assert 0x56B7C0 not in addrs
    assert _literal_pool_covers(0x56B7C0, ranges)
