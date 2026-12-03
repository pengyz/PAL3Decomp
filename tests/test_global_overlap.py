"""#357 全局地址重叠检测/分解单测。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from global_overlap import build_overlap_table, resolve_named_global, member_at_offset


class FakeStore:
    def __init__(self):
        self.global_addrs = {}
        self.struct_instances = []
        self.struct_members = {}
        self.struct_sizes = {}
        self.global_types = {}


def _s():
    s = FakeStore()
    # owner X: 0x1000..0x1010, 成员 m@0x8 (PtrArray 16B)
    s.global_addrs = {'X': 0x1000, 'Y': 0x1008, 'Z': 0x1010, 'W': 0x2000}
    s.struct_instances = [(0x1000, 0x1010, 'X', 'S')]
    s.struct_members = {'S': {0x8: ('m', 'PtrArray')}, 'PtrArray': {0: ('m_nSize', 'int')}}
    s.struct_sizes = {'S': 16, 'PtrArray': 16}
    s.global_types = {'Y': 'PtrArray', 'X': 'S', 'Z': 'int', 'W': 'int'}
    return s


def test_alias_inside_member_resolves():
    assert resolve_named_global('Y', 0x1008, _s()) == 'X.m'


def test_self_instance_is_independent():
    assert resolve_named_global('X', 0x1000, _s()) is None


def test_outside_owner_is_none():
    assert resolve_named_global('W', 0x2000, _s()) is None


def test_unknown_offset_is_none():
    # 0x1004 落在 X 内但没有成员
    assert resolve_named_global('Y', 0x1004, _s()) is None


def test_table_lists_only_member_hits():
    t = build_overlap_table(_s())
    assert len(t) == 1
    assert (t[0]['alias'], t[0]['owner'], t[0]['offset'], t[0]['path']) == ('Y', 'X', 8, '.m')


def test_nested_member_path():
    s = _s()
    s.struct_members['S'][0x8] = ('arr', 'PtrArray[3]')
    s.struct_sizes['PtrArray'] = 16
    assert member_at_offset(s, 'S', 0x8 + 16) == ('.arr[1]', 'PtrArray')


def test_exact_instance_not_decomposed():
    """#357 回归：地址本身是某实例起点时不得分解为成员路径（否则生成 ptr.member 触发 C2228）。"""
    from pipeline.gen import global_overlap  # noqa: F401
    class S:
        global_addrs = {'g_ptr': 0x1000}
        global_types = {'g_ptr': 'void *'}
        struct_instances = [(0x1000, 0x1004, 'g_ptr', 'PtrBox')]
        struct_members = {'PtrBox': {0: ('m_pNext', 'void *')}}
        struct_sizes = {'PtrBox': 4}
    # stage4 的守卫在调用前拦截；这里断言 resolve 本身也拒绝自身实例
    assert global_overlap.resolve_named_global('g_ptr', 0x1000, S) is None
