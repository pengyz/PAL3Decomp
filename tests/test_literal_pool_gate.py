"""#673 literal_pool 生成层关门：`_literal_pool_vas()` 的读取与环境开关单测。"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))

from stages import emit_headers as E  # noqa: E402


def test_pool_vas_reads_known_entries():
    E._LITERAL_POOL_VAS_CACHE = None
    s = E._literal_pool_vas()
    # 76 条 asc_ 迁入的其中一个（0x005C9190，"    " 串首）
    assert 0x5C9190 in s
    assert len(s) > 6000


def test_env_switch_disables_gate(monkeypatch):
    E._LITERAL_POOL_VAS_CACHE = None
    monkeypatch.setenv('PAL3_DISABLE_LITERAL_POOL_GATE', '1')
    assert E._literal_pool_vas() == set()
