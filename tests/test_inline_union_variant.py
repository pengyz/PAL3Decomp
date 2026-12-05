"""#477 inline union 具名变体：折算函数（只读，不改改写路径）。"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
sys.path.insert(0, str(ROOT))

from data import DataStore  # noqa: E402
from global_overlap import union_member_path  # noqa: E402

_STORE = None


def _store():
    global _STORE
    if _STORE is None:
        _STORE = DataStore(); _STORE.load()
    return _STORE


def test_cpk_table_variant_array_member():
    path, typ = union_member_path(_store(), 'CPK', '_inline_CPK_m_tableU', 0xb72a8)
    assert path == '.m_CPKTable[26794].dwPackedSize'
    assert typ == 'unsigned int'


def test_audio_overlay_variant():
    path, typ = union_member_path(_store(), 'CPK', '_inline_CPK_m_tableU', 0x290, variant='m_audioOvl')
    assert path == '.m_audioOvl.m_pAudioMgr'
    assert typ == 'gbAudioManager *'


def test_unknown_member_returns_none():
    assert union_member_path(_store(), 'CPK', 'no_such_union', 0) is None
