import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline/gen'))
from pipeline.gen import sig_resolve
from pipeline.gen.data import DataStore


class _FakeStore:
    def __init__(self, raw_view):
        self.raw_view_globals = set(raw_view)
        self.globals_map = {}
        self.struct_instances = [(0x17A8AE8, 0x17A9000, 'g_RoleSystemCombat', 'RoleSystemCombat')]
        self.global_addrs = {}


def test_raw_view_global_keeps_raw_name(monkeypatch):
    monkeypatch.setattr(sig_resolve, 'store', _FakeStore({'dword_17A8EA8'}))
    assert sig_resolve.try_struct_member_resolution('dword_17A8EA8') == 'dword_17A8EA8'


def test_unmarked_global_still_resolves_to_struct_member(monkeypatch):
    fake = _FakeStore(set())
    monkeypatch.setattr(sig_resolve, 'store', fake)
    monkeypatch.setattr(sig_resolve, '_resolve_offset', lambda *a: '.m_partyActor.m_nField')
    assert sig_resolve.try_struct_member_resolution('dword_17A8EA8') == 'g_RoleSystemCombat.m_partyActor.m_nField'


def test_loader_reads_raw_view_entries():
    store = DataStore()
    store._load_annotated_globals()
    assert store.raw_view_globals == {
        'dword_17A8E74', 'dword_17A8E78', 'dword_17A8E80',
        'dword_17A8E84', 'dword_17A8E90', 'dword_17A8EA8', 'dword_17A8EAC',
    }
    assert 'dword_17A8E7C' not in store.raw_view_globals
