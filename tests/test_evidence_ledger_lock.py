"""Concurrent add to one shared ledger must not collide on ev ids (2026-12-17).

Parallel worktrees share a ledger via PAL3_EVIDENCE_LEDGER; _locked() (flock)
serialises load->next_id->save.  Spawn N processes and require N unique ids.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(REPO_ROOT, 'tools', 'evidence_ledger.py')


def _one(path, i):
    env = dict(os.environ, PAL3_EVIDENCE_LEDGER=path)
    return subprocess.run(
        [sys.executable, SCRIPT, 'add', '--subject', 'S%d' % i,
         '--claim', 'lock test %d' % i, '--ref', 'x:%d' % i, '--authority', 'B'],
        env=env, capture_output=True, text=True)


def test_concurrent_add_unique_ids(tmp_path):
    ledger = str(tmp_path / 'ledger.json')
    with ThreadPoolExecutor(max_workers=8) as ex:
        procs = list(ex.map(lambda i: _one(ledger, i), range(8)))
    rc = [p.returncode for p in procs]
    assert rc == [0] * 8, [(p.returncode, p.stdout, p.stderr) for p in procs]
    entries = json.loads(open(ledger, encoding='utf-8').read())
    ids = [e['id'] for e in entries]
    assert len(ids) == 8 and len(set(ids)) == 8
