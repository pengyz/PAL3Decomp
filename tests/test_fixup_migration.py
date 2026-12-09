"""#628: 插件加载器严格性 + 3 条迁移 + dry-run 只统计。"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen' / 'stages'))

from fixups import (FixupConfigError, REGISTRY, load_config,  # noqa: E402
                    reset_registry, run_one)
import fixups.plugins  # noqa: F401,E402
import stage5_fixup  # noqa: E402


def test_config_rejects_unknown_id():
    cfg = {'plugins': {'not_a_plugin': {'enabled': True}}}
    fd, path = tempfile.mkstemp(suffix='.json')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(cfg, f)
    try:
        try:
            load_config(path)
        except FixupConfigError as e:
            assert 'unknown fixup id' in str(e)
        else:
            raise AssertionError('unknown id must raise')
    finally:
        os.unlink(path)


def test_three_migrated_plugins_registered_and_enabled():
    for pid in ('c2664_named_calls', 'dword_member_addr_561', 'ptr_return_funcs'):
        assert pid in REGISTRY, pid
    enabled = load_config()
    assert all(enabled.get(p) for p in ('c2664_named_calls', 'dword_member_addr_561', 'ptr_return_funcs'))


def test_wrapper_matches_impl_c2664():
    src = 'x = BinkSetVolume(v, 0);'
    got = stage5_fixup._fix_c2664_named_calls(src)
    want = stage5_fixup._fix_c2664_named_calls_impl(src, {'BinkSetVolume': (0, 'int')})
    assert got == want == 'x = BinkSetVolume((int)(unsigned long)(v), 0);'


def test_wrapper_matches_impl_561():
    src = 'x = *(&((_DWORD *)reg_EDI)[2].m_nX + 8);'
    assert stage5_fixup._fix_561_dword_member_addr(src) == \
        stage5_fixup._fix_561_dword_member_addr_impl(src)


def test_dry_run_does_not_rewrite(monkeypatch):
    src = 'x = BinkSetVolume(v, 0);'
    monkeypatch.setenv('PAL3_FIXUP_DRY_RUN', '1')
    assert stage5_fixup._fix_c2664_named_calls(src) == src
    monkeypatch.delenv('PAL3_FIXUP_DRY_RUN')
    assert stage5_fixup._fix_c2664_named_calls(src) != src
