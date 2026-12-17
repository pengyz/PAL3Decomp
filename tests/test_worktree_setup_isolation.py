"""Pure-helper tests for pipeline/worktree_setup.py (2026-12-17)."""
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from pipeline import worktree_setup as ws  # noqa: E402


def test_is_inside():
    assert ws._is_inside('/repo/.worktrees/wt1', '/repo')
    assert ws._is_inside('/repo', '/repo')
    assert not ws._is_inside('/repo-wt1', '/repo')
    assert not ws._is_inside('/tmp/wt', '/repo')


def test_render_toml_has_no_checkout_absolute_paths():
    txt = ws.render_toml('/opt/ida/idat')
    assert '/home/peng/workspace/PAL3Decomp' not in txt
    assert 'exe = "original/PAL3.exe"' in txt
    assert 'decomp = "asm/pal3/decomp"' in txt
    assert 'output_src = "pal3/src"' in txt
    # Must parse as valid TOML (tomli available in this repo).
    import tomli
    d = tomli.loads(txt)
    assert d['binary']['idb_work'] == 'original/PAL3.exe.i64'
    assert d['ida']['path'] == '/opt/ida/idat'
