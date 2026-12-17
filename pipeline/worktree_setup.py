#!/usr/bin/env python3
"""Bootstrap an isolated git-worktree checkout for parallel pipeline runs.

Why: one `cli.py loop` holds the single IDB and shared scratch dirs for ~30 min.
A worktree gets its own IDB, annotations tree, asm/, pal3/src and OBJ_DIR, so
two annotation batches can run concurrently.  This script only sets up the
checkout; report/commit ownership rules live in CLAUDE.md (锁/基线节).

Usage:
  python3 pipeline/worktree_setup.py <worktree-dir> [--base REF] [--branch NAME]
                                     [--main-root DIR] [--no-init] [--no-export]
                                     [--no-codegen] [--force]

Steps:
  1. refuse a target inside the main checkout (config._find_project_root walks
     upwards and would silently pick the main absolute pipeline.toml);
  2. `git worktree add` (detached, or -b NAME);
  3. write a worktree-local pipeline.toml: relative [binary]/[paths], same
     [ida].path as the main toml;
  4. seed original/PAL3.exe.raw.i64 from main (pristine raw IDB, safe to copy)
     and copy main's current work IDB original/PAL3.exe.i64 as the starting
     point (default).  A fresh IDB built from raw + annotations is NOT
     equivalent to main's cumulative work IDB (Gate 0, 2026-12-17: fresh-IDB
     codegen read S2 81/232 vs main 232/232, ~1012 errors) — pass --from-raw
     only for reproducibility testing, then `cli.py init` runs instead;
  5. verify via a subprocess that pipeline.config resolves PROJECT_ROOT to the
     worktree and every configured path stays inside the worktree;
  6. run `cli.py export`, `cli.py codegen all --skip-probe --no-snapshot`, then
     `cli.py probe s1` + `cli.py probe s2` inside the worktree (unless --no-*) —
     `--no-snapshot` is required on a fresh worktree: snapshot.py needs the
     gitignored data/status/probe_census.json and otherwise aborts codegen all
     with "snapshot capture failed (exit 1)" (bootstrap attempt 2026-12-18,
     all three worktrees); the probes below seed the census and `loop` later
     re-runs codegen with the full snapshot/regression gates.
     Generated headers are gitignored, and `cli.py apply`'s pre-gate check fails
     with vtable-unresolved regression (329 vs baseline 168) when they are
     absent (Gate 0, 2026-12-17).  The two probes are required:
     `probe_census.json` is gitignored, so a fresh checkout has no S1 census;
     codegen's built-in `probe s2` would otherwise trip regression_detector's
     "21 S1 units vanished" check (Gate 0, 2026-12-17).  Avoid `probe all`
     here — its link probe is heavy enough to be OOM-killed under concurrent
     bootstraps on a 31G machine;
  7. list tools/scripts that hardcode the main root (they open the main IDB
     directly and MUST NOT be run from a worktree).

Concurrent capacity (Gate 0, 2026-12-17): two worktrees x PROBE_WORKERS=2 on a
31G box passed for one tree and hit cl.exe 90 s timeouts ('harness_error:
timeout after 90s') on the other while the machine was memory-starved (external
apps held ~23-27G).  The timeouts were environmental (same tree passed on quiet
runs; same-source stress with both trees compiling saw 0 timeouts), not cross-
tree contamination.  On a loaded box use `PROBE_WORKERS=1` per worktree and/or
`PROBE_TIMEOUT=180` (single cl.exe timeout, default 90 s), or run batches
serially.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _load_toml(path):
    try:
        import tomllib
    except ImportError:  # Python < 3.11
        import tomli as tomllib
    with open(path, 'rb') as f:
        return tomllib.load(f)


def _is_inside(path, root):
    p = os.path.realpath(str(path))
    r = os.path.realpath(str(root))
    return p == r or p.startswith(r.rstrip(os.sep) + os.sep)


def render_toml(ida_path):
    """Worktree pipeline.toml: relative paths so config.PROJECT_ROOT anchors it."""
    return (
        '[ida]\n'
        'path = %s\n'
        '\n[binary]\n'
        'exe = "original/PAL3.exe"\n'
        'idb_raw = "original/PAL3.exe.raw.i64"\n'
        'idb_work = "original/PAL3.exe.i64"\n'
        '\n[paths]\n'
        'annotations = "data/annotations"\n'
        'pdb = "data/pdb"\n'
        'decomp = "asm/pal3/decomp"\n'
        'output_src = "pal3/src"\n'
        'output_headers = "pal3/src"\n'
    ) % json.dumps(str(ida_path))


def worktree_ok(wt, main_root):
    """Fresh worktree-local config resolves its paths inside the worktree."""
    code = (
        "import json, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "import pipeline.config as c\n"
        "print(json.dumps({\n"
        "  'root': str(c.PROJECT_ROOT),\n"
        "  'idb_work': str(c.cfg.idb_work),\n"
        "  'idb_raw': str(c.cfg.idb_raw),\n"
        "  'annotations': str(c.cfg.annotations_dir),\n"
        "  'decomp': str(c.cfg.decomp_dir),\n"
        "  'src': str(c.cfg.output_src),\n"
        "}))\n"
    )
    proc = subprocess.run([sys.executable, '-c', code, str(wt)], cwd=str(wt),
                          capture_output=True, text=True)
    if proc.returncode != 0:
        return False, {'stderr': proc.stderr[-2000:]}
    try:
        vals = json.loads(proc.stdout.strip().splitlines()[-1])
    except ValueError:
        return False, {'stdout': proc.stdout[-2000:]}
    bad = [k for k, v in vals.items() if k != 'root' and not _is_inside(v, wt)]
    ok = (_is_inside(vals['root'], wt) and not _is_inside(vals['root'], main_root)) and not bad
    vals['bad_paths'] = bad
    return ok, vals


def hardcoded_main_tools(wt, main_root):
    """tools/*.py and pipeline/**/*.py that embed the main checkout path."""
    hits = []
    needle = os.path.realpath(str(main_root))
    for base in (os.path.join(wt, 'tools'), os.path.join(wt, 'pipeline')):
        for dp, _dn, fns in os.walk(base):
            if os.sep + 'venv' + os.sep in dp or os.sep + '__pycache__' in dp:
                continue
            for fn in fns:
                if not fn.endswith('.py'):
                    continue
                fp = os.path.join(dp, fn)
                try:
                    txt = open(fp, encoding='utf-8', errors='ignore').read()
                except OSError:
                    continue
                if needle in txt:
                    hits.append(os.path.relpath(fp, wt))
    return sorted(hits)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('worktree')
    ap.add_argument('--base', default='HEAD')
    ap.add_argument('--branch', default=None)
    ap.add_argument('--main-root', default=str(REPO))
    ap.add_argument('--no-init', action='store_true')
    ap.add_argument('--no-export', action='store_true')
    ap.add_argument('--no-codegen', action='store_true')
    ap.add_argument('--from-raw', action='store_true',
                    help='build a fresh IDB via cli.py init from raw instead of '
                         'cloning main work IDB (Gate 0: readings differ)')
    ap.add_argument('--force', action='store_true',
                    help='overwrite an existing worktree pipeline.toml')
    a = ap.parse_args(argv)

    main_root = Path(a.main_root).resolve()
    wt = Path(a.worktree).resolve()
    toml_path = main_root / 'pipeline.toml'
    if not toml_path.exists():
        print('[worktree] ERROR: main pipeline.toml not found: %s' % toml_path,
              file=sys.stderr)
        return 2
    if _is_inside(wt, main_root):
        print('[worktree] ERROR: target %s is inside main checkout %s; '
              'place it outside so config._find_project_root cannot pick up the '
              'main pipeline.toml' % (wt, main_root), file=sys.stderr)
        return 2

    if not (wt / '.git').exists():
        cmd = ['git', '-C', str(main_root), 'worktree', 'add']
        if a.branch:
            cmd += ['-b', a.branch]
        else:
            cmd += ['--detach']
        cmd += [str(wt), a.base]
        print('[worktree] ' + ' '.join(cmd))
        r = subprocess.run(cmd, text=True)
        if r.returncode != 0:
            print('[worktree] ERROR: git worktree add failed', file=sys.stderr)
            return r.returncode or 1

    local_toml = wt / 'pipeline.toml'
    if local_toml.exists() and not a.force:
        print('[worktree] local pipeline.toml exists (use --force to overwrite)')
    else:
        ida_path = _load_toml(toml_path).get('ida', {}).get('path', '')
        local_toml.write_text(render_toml(ida_path), encoding='utf-8')
        print('[worktree] wrote %s' % local_toml)

    src_raw = main_root / 'original' / 'PAL3.exe.raw.i64'
    dst_raw = wt / 'original' / 'PAL3.exe.raw.i64'
    if src_raw.exists() and not dst_raw.exists():
        dst_raw.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src_raw), str(dst_raw))
        print('[worktree] seeded raw IDB: %s' % dst_raw)
    elif not dst_raw.exists():
        print('[worktree] raw IDB absent; cli.py init will create it from exe')

    src_work = main_root / 'original' / 'PAL3.exe.i64'
    dst_work = wt / 'original' / 'PAL3.exe.i64'
    need_init = a.from_raw
    if need_init:
        print('[worktree] --from-raw: fresh IDB via cli.py init (readings may diverge)')
    elif src_work.exists():
        try:
            gd = subprocess.run(['git', '-C', str(main_root), 'status', '--porcelain',
                                 '--', 'data/annotations'],
                                capture_output=True, text=True)
            if gd.stdout.strip():
                print('[worktree] WARNING: main data/annotations has uncommitted '
                      'changes; cloned IDB may not match the worktree base commit')
        except Exception:
            pass
        dst_work.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src_work), str(dst_work))
        print('[worktree] cloned main work IDB: %s' % dst_work)
    else:
        print('[worktree] main work IDB missing: %s' % src_work, file=sys.stderr)
        return 2

    # Seed the gbengine import lib: link_probe.py links against
    # build/gbengine/gbengine.lib (gitignored) or the pal3-redivivus submodule
    # copy; a fresh worktree has neither, so the link gate reports 407
    # unresolved engine imports instead of 180 (Gate 0, 2026-12-17).
    src_lib = main_root / 'build' / 'gbengine' / 'gbengine.lib'
    dst_lib = wt / 'build' / 'gbengine' / 'gbengine.lib'
    if dst_lib.exists():
        pass
    elif src_lib.exists():
        dst_lib.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src_lib), str(dst_lib))
        print('[worktree] seeded gbengine.lib: %s' % dst_lib)
    else:
        print('[worktree] WARNING: gbengine.lib not found in main (%s); '
              'link gate will report engine-symbol unresolved' % src_lib,
              file=sys.stderr)

    ok, vals = worktree_ok(wt, main_root)
    print('[worktree] isolation check: %s' % ('OK' if ok else 'FAILED'))
    print('  ' + json.dumps(vals, ensure_ascii=False))
    if not ok:
        return 1

    hits = hardcoded_main_tools(wt, main_root)
    if hits:
        print('[worktree] WARNING: %d scripts hardcode the main root path (do NOT run '
              'them from this worktree — they open the main IDB):' % len(hits))
        for h in hits:
            print('  - ' + h)

    if need_init and not a.no_init:
        print('[worktree] running cli.py init ...')
        r = subprocess.run([sys.executable, 'pipeline/cli.py', 'init'],
                           cwd=str(wt))
        if r.returncode != 0:
            print('[worktree] ERROR: init failed', file=sys.stderr)
            return r.returncode
    if not a.no_init and not a.no_export:
        print('[worktree] running cli.py export ...')
        r = subprocess.run([sys.executable, 'pipeline/cli.py', 'export'],
                           cwd=str(wt))
        if r.returncode != 0:
            print('[worktree] ERROR: export failed', file=sys.stderr)
            return r.returncode
    if not a.no_init and not a.no_codegen:
        print('[worktree] running cli.py codegen all --skip-probe --no-snapshot ...')
        r = subprocess.run([sys.executable, 'pipeline/cli.py', 'codegen', 'all',
                            '--skip-probe', '--no-snapshot'], cwd=str(wt))
        if r.returncode != 0:
            print('[worktree] ERROR: codegen all failed', file=sys.stderr)
            return r.returncode
        # probe all also runs the link probe (wine link.exe on all units) —
        # heavy (OOM-killed when two bootstraps ran it concurrently on a
        # 31G box, Gate 0 2026-12-17).  Two layer probes are enough to seed
        # probe_census.json (S1+S2); the link gate runs inside `loop` anyway.
        for _layer in ('s1', 's2'):
            print('[worktree] running cli.py probe %s (seeds census) ...' % _layer)
            r = subprocess.run([sys.executable, 'pipeline/cli.py', 'probe', _layer],
                               cwd=str(wt))
            if r.returncode != 0:
                print('[worktree] ERROR: probe %s failed' % _layer, file=sys.stderr)
                return r.returncode

    print('[worktree] ready: %s' % wt)
    print('[worktree] next: cd %s && python3 pipeline/cli.py loop '
          '--expect-s2 <base> --expect-errors <base> --expect-l1 <base>' % wt)
    print('[worktree] hint: on a loaded box run with PROBE_WORKERS=1 PROBE_TIMEOUT=180')
    return 0


if __name__ == '__main__':
    sys.exit(main())
