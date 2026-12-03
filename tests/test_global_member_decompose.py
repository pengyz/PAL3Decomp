import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))

from global_overlap import (build_annotation_overlap_table,
                            rewrite_global_member_access)


class FakeStore:
    def __init__(self, tmpdir):
        self.project_root = tmpdir
        self.struct_instances = [(0x1000, 0x1100, 'g_Owner', 'Owner')]
        self.struct_members = {'Owner': {0x10: ('m_Arr', 'PtrArray')}}
        self.struct_sizes = {'Owner': 0x100, 'PtrArray': 16}

    def write_globals(self, entries):
        p = os.path.join(self.project_root, 'data', 'annotations')
        os.makedirs(p, exist_ok=True)
        with open(os.path.join(p, 'globals.json'), 'w') as f:
            json.dump(entries, f)


def test_build_table_finds_member_view(tmp_path):
    st = FakeStore(str(tmp_path))
    st.write_globals({'0x1010': {'name': 'g_View', 'type': 'PtrArray'}})
    rows = build_annotation_overlap_table(st)
    assert len(rows) == 1
    assert rows[0]['alias'] == 'g_View'
    assert rows[0]['owner'] == 'g_Owner'
    assert rows[0]['path'] == '.m_Arr'


def test_build_table_skips_type_mismatch(tmp_path):
    st = FakeStore(str(tmp_path))
    st.write_globals({'0x1010': {'name': 'g_View', 'type': 'int'}})
    assert build_annotation_overlap_table(st) == []


def test_build_table_skips_owner_self(tmp_path):
    st = FakeStore(str(tmp_path))
    st.write_globals({'0x1000': {'name': 'g_Owner', 'type': 'Owner'}})
    assert build_annotation_overlap_table(st) == []


def test_rewrite_member_access():
    table = [dict(alias='g_View', owner='g_Owner', path='.m_Arr')]
    src = 'if (g_View.m_nSize > 0) { p = g_View.m_pData[i]; }'
    out = rewrite_global_member_access(src, table)
    assert out == 'if (g_Owner.m_Arr.m_nSize > 0) { p = g_Owner.m_Arr.m_pData[i]; }'


def test_rewrite_leaves_strings_and_other_names():
    table = [dict(alias='g_View', owner='g_Owner', path='.m_Arr')]
    src = 'LogMessage("g_View.m_nSize"); g_ViewX.m_nSize = 0; g_View.m_nSize = 1;'
    out = rewrite_global_member_access(src, table)
    assert '"g_View.m_nSize"' in out
    assert 'g_ViewX.m_nSize' in out
    assert 'g_Owner.m_Arr.m_nSize = 1' in out


def test_rewrite_empty_table_is_noop():
    assert rewrite_global_member_access('g_View.m_nSize;', []) == 'g_View.m_nSize;'
