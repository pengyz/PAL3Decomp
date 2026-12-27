import os
#!/usr/bin/env python3
"""S1/S2 probe-compile census for PAL3 decompilation.

Layer model (see docs/knowledge + G0 framework discussion):
  S1  header standalone compile  — each .h must compile as an independent TU
  S2  translation unit compile   — each .cpp compiles /c with the canonical
                                   include set, independent of all other cpp

S2 failures carry per-error attribution so a file whose errors all point into
included headers is counted as "imported failure" (blocked-by root headers),
not as an independent regression. This kills the globals.h cascade distortion:
the census reports root-cause headers, not 205 uniformly red files.

Usage:
  python3 pipeline/probe_compile.py            # S1 + S2
  python3 pipeline/probe_compile.py s1         # headers only
  python3 pipeline/probe_compile.py s2         # cpp only
  python3 pipeline/probe_compile.py --out PATH # write JSON here

Output: data/status/probe_census.json (+ human summary on stdout).
"""

import argparse
import concurrent.futures as futures
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, 'pal3', 'src')
# MSVC6 CL.EXE is a native Win32 binary: run it directly on Windows, via
# wine elsewhere. Keep the scratch dir off the repo on both platforms.
NATIVE_WIN = (os.name == 'nt')
def _default_obj_dir():
    """Per-checkout scratch dir: PAL3_OBJ_DIR override, else hash of REPO.

    Worktree isolation (2026-12-17): a fixed /tmp/pal3_probe is deleted by
    every probe run (shutil.rmtree at end of main), so two checkouts running
    concurrently wipe each other's .obj files. Deriving from REPO keeps
    parallel worktrees disjoint while single-checkout behaviour is equivalent.
    """
    override = os.environ.get('PAL3_OBJ_DIR')
    if override:
        return override
    import hashlib
    tag = hashlib.sha1(os.path.abspath(REPO).encode('utf-8')).hexdigest()[:8]
    base = os.environ.get('TEMP', '/tmp') if NATIVE_WIN else '/tmp'
    return os.path.join(base, 'pal3_probe_' + tag)


OBJ_DIR = _default_obj_dir()
CL = os.path.join(REPO, 'tools', 'compilers', 'msvc6.0', 'Bin', 'CL.EXE')

INCLUDE_DIRS = [
    os.path.join(REPO, 'include'),
    SRC,
    os.path.join(REPO, 'tools', 'compilers', 'msvc6.0', 'Include'),
    os.path.join(REPO, 'tools', 'vc6', 'Include'),
]

# wine's default Z: drive maps to the filesystem root; build Windows paths
# directly instead of spawning winepath ~950 times.
def wpath(p):
    p = os.path.abspath(p)
    if NATIVE_WIN:
        return p.replace('/', '\\')
    return 'Z:' + p.replace('/', '\\')

ERR_RE = re.compile(r'^(?P<file>.+?)\((?P<line>\d+)\) : (?:(?P<fatal>fatal) )?error (?P<code>[A-Z]\d+): (?P<msg>.*)$')
WARN_RE = re.compile(r' warning (?P<code>[A-Z]\d+)')


def normalize_err_path(p):
    """CL prints Z:\\...\\<checkout>\\pal3\\src\\Misc/X.h (mixed separators).
    Normalize to repo-relative posix path.

    Derive the checkout prefix from REPO, not the literal 'PAL3Decomp/' — a
    git-worktree checkout has a different directory name and the old marker
    silently matched nothing, breaking own/foreign attribution in summarize_s2.
    """
    p = p.replace('\\', '/')
    repo = os.path.abspath(REPO).replace('\\', '/').rstrip('/')
    low, repo_low = p.lower(), repo.lower()
    for prefix in ('z:' + repo_low + '/', repo_low + '/'):
        if low.startswith(prefix):
            return p[len(prefix):]
    marker = 'PAL3Decomp/'
    i = p.find(marker)
    if i >= 0:
        return p[i + len(marker):]
    return p


def _probe_workers():
    """Compile workers per probe run (env PROBE_WORKERS, default 6).

    Parallel worktrees must be able to share cores/memory budget (e.g. 2
    checkouts x PROBE_WORKERS=3 instead of 2 x 6 wine cl processes).
    """
    try:
        return max(1, int(os.environ.get('PROBE_WORKERS', '6')))
    except (TypeError, ValueError):
        return 6


def _cl_timeout():
    """Timeout for one cl.exe run, seconds (env PROBE_TIMEOUT, default 90).

    Gate 0 (2026-12-17): two concurrent worktrees x 2 workers on a memory-tight
    box made cl.exe on one tree exceed 90 s at random (harness_error 'timeout
    after 90s'; same tree passed on quiet runs). Raise this for a loaded box
    instead of silently accepting the harness error.
    """
    try:
        return max(1, int(os.environ.get('PROBE_TIMEOUT', '90')))
    except (TypeError, ValueError):
        return 90


def _probe_retries():
    """Retries for a cl.exe run that timed out (env PROBE_RETRIES, default 1).

    Gate 0 (2026-12-17): under two concurrent worktree loops on a memory-tight
    box, cl.exe on one tree occasionally stalled 80-180 s on the first units
    (identical sources took 0.3 s in the sibling tree).  Everything else in the
    census stayed normal, so a timed-out unit is retried once instead of being
    reported as a harness error.
    """
    try:
        return max(0, int(os.environ.get('PROBE_RETRIES', '1')))
    except (TypeError, ValueError):
        return 1


def run_cl(args, timeout=None, flags=('/nologo', '/TP', '/c', '/W3')):
    if timeout is None:
        timeout = _cl_timeout()
    if NATIVE_WIN:
        prefix = [wpath(CL)]
    else:
        prefix = ['wine', wpath(CL)]
    cmd = prefix + list(flags) + args
    # Capture output to an anonymous temp file instead of a pipe.  Wine starts
    # wineserver/winedevice daemons that inherit the child's stdout/stderr;
    # with pipes communicate() then blocks until those daemons exit.  Observed
    # Gate 0: ~2.2 s per unit when two worktrees compiled concurrently (the
    # sibling's wine clients kept the shared wineserver alive), ~0.3 s alone.
    import tempfile
    try:
        tf = tempfile.TemporaryFile(mode='w+b')
    except OSError as e:
        return '', 'spawn failed: %s' % e
    try:
        try:
            proc = subprocess.Popen(cmd, stdout=tf, stderr=subprocess.STDOUT,
                                    cwd=REPO, start_new_session=(not NATIVE_WIN))
        except OSError as e:
            return '', 'spawn failed: %s' % e
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            # Kill the whole session: killing only the wine launcher leaves the
            # CL.EXE child running inside wineserver and writing to the .obj.
            if NATIVE_WIN:
                proc.kill()
            else:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except OSError:
                    proc.kill()
            proc.wait()
            return '', 'timeout after %ss' % timeout
        tf.seek(0)
        return tf.read().decode('utf-8', 'replace'), None
    finally:
        tf.close()


def parse_output(text):
    errors, warn_count = [], 0
    for line in text.splitlines():
        m = ERR_RE.match(line.strip())
        if m:
            errors.append({
                'file': normalize_err_path(m.group('file')),
                'line': int(m.group('line')),
                'code': m.group('code'),
                'msg': m.group('msg')[:200],
            })
        else:
            if WARN_RE.search(line):
                warn_count += 1
    return errors, warn_count


def probe_unit(unit, probe_src, tag):
    """unit: repo-relative source path (or header rel for S1).
    probe_src: None → compile unit directly; else text of a synthetic TU."""
    src_abs = os.path.join(REPO, unit)
    # Top2-⑤ (2026-11-10): hash(unit) 受 PYTHONHASHSEED 影响(架构审计 D2 残余)
    # → md5 摘要编址(进程无关,碰撞率同量级但跨进程稳定)
    import hashlib as _hl
    _unit_key = _hl.md5(unit.encode('utf-8')).hexdigest()[:10]
    obj = os.path.join(OBJ_DIR, '%s_%s.obj' % (tag, _unit_key))
    args = ['/Fo' + wpath(obj)]
    if probe_src is not None:
        pfile = os.path.join(OBJ_DIR, '%s_%s.cpp' % (tag, _unit_key))
        with open(pfile, 'w') as f:
            f.write(probe_src)
        src_for_cl = wpath(pfile)
    else:
        src_for_cl = wpath(src_abs)
    args.append(src_for_cl)
    for d in INCLUDE_DIRS:
        args.append('/I' + wpath(d))

    t0 = time.time()
    text, hard_err = run_cl(args)
    retries = _probe_retries()
    while hard_err and hard_err.startswith('timeout after') and retries > 0:
        retries -= 1
        try:
            if os.path.exists(obj):
                os.remove(obj)  # no partial object from the timed-out attempt
        except OSError:
            pass
        text, hard_err = run_cl(args)
    dur = round(time.time() - t0, 2)
    errors, warns = parse_output(text)
    # False-OK guard: cl must either report errors or actually produce the
    # object file. A silent short-circuit (wine spawn glitch, arg mangling)
    # would otherwise be indistinguishable from success.
    if not hard_err and not errors and not os.path.exists(obj):
        return {'unit': unit, 'status': 'harness_error', 'errors': [],
                'warnings': 0, 'detail': 'cl reported nothing and produced no obj', 'secs': dur}
    if hard_err:
        return {'unit': unit, 'status': 'harness_error', 'errors': [],
                'warnings': 0, 'detail': hard_err, 'secs': dur}
    return {'unit': unit, 'status': ('ok' if not errors else 'fail'),
            'errors': errors, 'warnings': warns, 'secs': dur}


def collect(pattern, ext):
    out = []
    for dirpath, _, files in os.walk(SRC):
        for f in files:
            if f.endswith(ext):
                # posix-relative, so unit keys match normalize_err_path output
                # and summarize_s2's own-vs-foreign attribution on any OS
                rel = os.path.relpath(os.path.join(dirpath, f), REPO)
                out.append(rel.replace(os.sep, '/'))
    return sorted(out)


# ---------------------------------------------------------------------------
# S2：射程收窄（产出端，2026-10-10）
# ---------------------------------------------------------------------------
# 对抗复核裁决：候选集合收窄必须在**产出端**（本文件），而非 compare_pal3 消费端
# => probe_census.json 本身就是射程产物，S3 比对两份 census 更直观。
# S2 修复：同 codegen.py —— 从环境变量初始化（PROBE_ONLY=逗号分隔单元名）
_raw = os.environ.get('PROBE_ONLY')
PROBE_ONLY = set(x.strip() for x in _raw.split(',')) if _raw else None   # None=全量



def census(layer):
    units = collect('*.h', '.h') if layer == 's1' else collect('*.cpp', '.cpp')
    # S2 接线（接线审计定论）：**产出端收窄** —— census 只含射程单元，
    # probe_census.json 本身就是射程产物，S3 比对两份 census 更直观。
    # 收窄点 = collect() 之后、遍历之前（此处是唯一的单元消费点）。
    if PROBE_ONLY is not None:
        _want = {os.path.basename(u) for u in PROBE_ONLY}
        _before = len(units)
        units = [u for u in units if os.path.basename(u) in _want]
        print('[S2] probe scoped: %d -> %d units' % (_before, len(units)))
    results = []
    with futures.ThreadPoolExecutor(max_workers=_probe_workers()) as ex:
        futs = {}
        for u in units:
            if layer == 's1':
                # include path must be relative to the pal3/src include root
                rel = os.path.relpath(u, SRC)
                probe = '#include "%s"\nint _probe_pad;\n' % rel
                futs[ex.submit(probe_unit, u, probe, 's1')] = u
            else:
                futs[ex.submit(probe_unit, u, None, 's2')] = u
        for fu in futures.as_completed(futs):
            results.append(fu.result())
    return sorted(results, key=lambda r: r['unit'])


def summarize_s2(s2):
    """own/imported attribution: a cpp is an imported failure iff every error
    points into some *other* file (i.e. headers it includes)."""
    root_blame = {}
    imported, owned, ok = [], [], 0
    for r in s2:
        if r['status'] == 'ok':
            ok += 1
            continue
        if r['status'] != 'fail':
            owned.append(r['unit'])  # harness errors surfaced separately
            continue
        foreign = {e['file'] for e in r['errors'] if e['file'] != r['unit']}
        own = [e for e in r['errors'] if e['file'] == r['unit']]
        if own or not foreign:
            owned.append(r['unit'])
        else:
            imported.append(r['unit'])
        for h in foreign:
            root_blame.setdefault(h, []).append(r['unit'])
    return {
        'ok': ok,
        'fail_own': len(owned),
        'fail_imported_only': len(imported),
        'imported_units': imported,
        'root_blame': {h: sorted(v) for h, v in
                       sorted(root_blame.items(), key=lambda kv: -len(kv[1]))},
    }



# ---------------------------------------------------------------------------
# [#772] obj 留存 + build manifest（默认开；PAL3_KEEP_OBJS=0 回退旧行为）
# ---------------------------------------------------------------------------
KEEP_ROOT = os.path.join(REPO, 'data', 'status', 'match_objs')
KEEP_INDEX = os.path.join(KEEP_ROOT, 'index.json')
KEEP_LIMIT_BYTES = int(float(os.environ.get('PAL3_KEEP_OBJS_MAX_GB', '1.5')) * (1 << 30))


def _sha256_file(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _tree_sha256(root):
    import hashlib
    h = hashlib.sha256()
    for dirpath, _, files in os.walk(root):
        for fn in sorted(files):
            fp = os.path.join(dirpath, fn)
            rel = os.path.relpath(fp, root).replace(os.sep, '/')
            h.update(rel.encode('utf-8') + b'\0' + _sha256_file(fp).encode('ascii') + b'\n')
    return h.hexdigest()


def keep_build(report, generated_at):
    if os.environ.get('PAL3_KEEP_OBJS', '1') == '0':
        return None
    if not os.path.isdir(OBJ_DIR):
        return None
    import hashlib, json as _json
    idb = os.path.join(REPO, 'original', 'PAL3.exe.i64')
    try:
        idb_sha = _sha256_file(idb) if os.path.exists(idb) else ''
    except OSError:
        idb_sha = ''
    tree_sha = _sha256_tree_or_empty()
    try:
        head = subprocess.check_output(['git', '-C', REPO, 'rev-parse', '--short', 'HEAD'],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        head = ''
    build_id = hashlib.sha256(('%s|%s|%s' % (generated_at, tree_sha, idb_sha)).encode()).hexdigest()[:16]
    dest = os.path.join(KEEP_ROOT, build_id)
    os.makedirs(dest, exist_ok=True)
    units = []
    objs = sorted(fn for fn in os.listdir(OBJ_DIR) if fn.endswith('.obj'))
    sizes = {fn: os.path.getsize(os.path.join(OBJ_DIR, fn)) for fn in objs}
    if sum(sizes.values()) > KEEP_LIMIT_BYTES:
        # checklist3：超阈值只留「被 diff 引用」的单元 + env 显式名单
        import re as _re
        only = {x.strip() for x in os.environ.get('PAL3_KEEP_OBJS_ONLY', '').split(',') if x.strip()}
        keys = set()
        try:
            _det = (Path(REPO) / 'data' / 'status' / 's4_diff_detail.json')
            _du = json.loads(_det.read_text(encoding='utf-8')).get('units') or {}
            for _u in _du:
                keys.add(hashlib.md5(_u.encode('utf-8')).hexdigest()[:10])
        except (OSError, ValueError, json.JSONDecodeError):
            pass
        objs = [fn for fn in objs
                if fn in only or any(k in fn for k in keys)]
    for fn in objs:
        shutil.copy2(os.path.join(OBJ_DIR, fn), os.path.join(dest, fn))
    report_units = []
    for key in ('s2', 's1'):
        for r in (report.get(key) or {}).get('results') or []:
            if r.get('status') == 'ok':
                report_units.append(r['unit'])
    for unit in report_units:
        key = hashlib.md5(unit.encode('utf-8')).hexdigest()[:10]
        fn = None
        for cand in ('s2_%s.obj' % key, 's1_%s.obj' % key):
            if os.path.exists(os.path.join(dest, cand)):
                fn = cand
                break
        if not fn:
            continue
        units.append({'unit': unit, 'obj': fn,
                      'obj_sha256': _sha256_file(os.path.join(dest, fn)),
                      'obj_mtime': int(os.path.getmtime(os.path.join(dest, fn))),
                      'comp_hex_sha256': None})
    manifest = {'build_id': build_id, 'generated_at': generated_at, 'git_head': head,
                'tree_sha256': tree_sha, 'idb_sha256': idb_sha,
                'flags': [wpath(d) for d in INCLUDE_DIRS], 'obj_dir': dest,
                'units': units}
    mpath = os.path.join(dest, 'manifest.json')
    with open(mpath, 'w', encoding='utf-8') as f:
        _json.dump(manifest, f, indent=1, ensure_ascii=False)
    _update_index(build_id, mpath, generated_at, dest)
    print('[#772] obj kept -> %s (%d units)' % (mpath, len(units)))
    return mpath


def _sha256_tree_or_empty():
    try:
        return _tree_sha256(SRC)
    except OSError:
        return ''


def _update_index(build_id, manifest, generated_at, obj_dir):
    import json as _json
    os.makedirs(KEEP_ROOT, exist_ok=True)
    try:
        idx = _json.loads(open(KEEP_INDEX, encoding='utf-8').read())
    except Exception:
        idx = {'builds': []}
    builds = [b for b in idx.get('builds', []) if b.get('build_id') != build_id]
    builds.append({'build_id': build_id, 'manifest': manifest,
                   'generated_at': generated_at, 'obj_dir': obj_dir})
    builds = builds[-5:]
    keep = {b['obj_dir'] for b in builds}
    if os.path.isdir(KEEP_ROOT):
        for d in os.listdir(KEEP_ROOT):
            p = os.path.join(KEEP_ROOT, d)
            if os.path.isdir(p) and p not in keep:
                shutil.rmtree(p, ignore_errors=True)
                print('[#772] match_objs LRU 删除 %s' % d)
    with open(KEEP_INDEX, 'w', encoding='utf-8') as f:
        _json.dump({'builds': builds, 'latest': builds[-1] if builds else None}, f,
                   indent=1, ensure_ascii=False)


def verify_manifest(path):
    import json as _json
    errs = []
    try:
        m = _json.loads(open(path, encoding='utf-8').read())
    except Exception as e:
        return False, ['manifest 读取失败: %s' % e]
    base = os.path.dirname(os.path.abspath(path))
    for u in m.get('units') or []:
        p = os.path.join(base, u.get('obj') or '')
        if not os.path.exists(p):
            errs.append('obj 缺失: %s' % u.get('unit'))
            continue
        if _sha256_file(p) != u.get('obj_sha256'):
            errs.append('obj sha 不符: %s' % u.get('unit'))
    return not errs, errs




def keep_build_for_units(units, flags, generated_at=None, tag='s4'):
    """[#772] match 编译产物（hypothesis flags）留存 + manifest。

    `units`: repo-relative 单元列表；obj 名 `s4_<md5(unit)[:8]>.obj` 在 OBJ_DIR。
    """
    if os.environ.get('PAL3_KEEP_OBJS', '1') == '0':
        return None
    if not os.path.isdir(OBJ_DIR):
        return None
    import hashlib, json as _json
    from datetime import datetime as _dt
    generated_at = generated_at or _dt.now().isoformat(timespec='seconds')
    idb = os.path.join(REPO, 'original', 'PAL3.exe.i64')
    try:
        idb_sha = _sha256_file(idb) if os.path.exists(idb) else ''
    except OSError:
        idb_sha = ''
    tree_sha = _sha256_tree_or_empty()
    try:
        head = subprocess.check_output(['git', '-C', REPO, 'rev-parse', '--short', 'HEAD'],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        head = ''
    build_id = hashlib.sha256(('%s|%s|%s|%s' % (generated_at, tree_sha, idb_sha,
                                                ' '.join(flags))).encode()).hexdigest()[:16]
    dest = os.path.join(KEEP_ROOT, build_id)
    os.makedirs(dest, exist_ok=True)
    rows = []
    for unit in units:
        key = hashlib.md5(unit.encode('utf-8')).hexdigest()[:8]
        fn = '%s_%s.obj' % (tag, key)
        src = os.path.join(OBJ_DIR, fn)
        if not os.path.exists(src):
            continue
        shutil.copy2(src, os.path.join(dest, fn))
        rows.append({'unit': unit, 'obj': fn,
                     'obj_sha256': _sha256_file(os.path.join(dest, fn)),
                     'obj_mtime': int(os.path.getmtime(os.path.join(dest, fn))),
                     'comp_hex_sha256': None})
    manifest = {'build_id': build_id, 'generated_at': generated_at, 'git_head': head,
                'tree_sha256': tree_sha, 'idb_sha256': idb_sha,
                'flags': list(flags), 'obj_dir': dest, 'units': rows}
    mpath = os.path.join(dest, 'manifest.json')
    with open(mpath, 'w', encoding='utf-8') as f:
        _json.dump(manifest, f, indent=1, ensure_ascii=False)
    _update_index(build_id, mpath, generated_at, dest)
    print('[#772] match objs kept -> %s (%d units)' % (mpath, len(rows)))
    return mpath


def verify_detail_comp_hex(n=5):
    """[#772] 用留存 obj 复算 s4_diff_detail 的 comp_hex（抽 n 条）。"""
    import json as _json, random
    det = _json.loads(open(os.path.join(REPO, 'data', 'status', 's4_diff_detail.json'), encoding='utf-8').read())
    mpath = det.get('manifest_path')
    if not mpath or not os.path.exists(mpath):
        print('[#772] detail 无 manifest_path'); return 1
    man = _json.loads(open(mpath, encoding='utf-8').read())
    u2u = {u['unit']: u for u in (man.get('units') or [])}
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    import tools.gbengine_compare as gc
    picks = []
    for unit, rows in (det.get('units') or {}).items():
        if unit not in u2u:
            continue
        for r in rows:
            if r.get('comp_hex'):
                picks.append((unit, r))
    if not picks:
        print('[#772] 无 partial 可抽'); return 1
    random.Random(772).shuffle(picks)
    ok = 0
    for unit, r in picks[:n]:
        obj = os.path.join(os.path.dirname(mpath), u2u[unit]['obj'])
        funcs = gc.parse_coff_obj(obj)
        info = funcs.get(r['symbol']) or funcs.get(r['name'])
        if not info:
            print('  MISS %s %s (obj 无该符号)' % (unit, r['symbol'][:30])); continue
        info_bytes = info.get('bytes') or b''
        size = min(r.get('size') or len(info_bytes), len(info_bytes))
        if size <= 0:
            print('  MISS %s %s (bytes 空)' % (unit, r['symbol'][:30])); continue
        hex_ = info_bytes[:size].hex()
        hit = hex_[:len(r['comp_hex'])] == r['comp_hex']
        if hit:
            ok += 1
        print('  %s %s %s' % ('HIT ' if hit else 'MISS', unit, r['symbol'][:36]))
    print('[#772] 抽 %d 条复算命中 %d/%d' % (min(n, len(picks)), ok, min(n, len(picks))))
    return 0 if ok == min(n, len(picks)) else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layer', nargs='?', default='all', choices=['s1', 's2', 'all'])
    ap.add_argument('--out', default=None,
                    help='output census path (required when PROBE_ONLY is set)')
    ap.add_argument('--check-manifest', default=None, help='校验 build manifest')
    ap.add_argument('--verify-detail', type=int, default=0, help='抽 N 条 partial 复算 comp_hex')
    args = ap.parse_args()
    if args.verify_detail:
        raise SystemExit(verify_detail_comp_hex(args.verify_detail))
    if args.check_manifest:
        ok, errs = verify_manifest(args.check_manifest)
        print('manifest %s: %s' % (args.check_manifest, 'OK' if ok else 'FAIL'))
        for e in errs[:30]:
            print('  ' + e)
        raise SystemExit(0 if ok else 1)
    if not args.out:
        if PROBE_ONLY is not None:
            print('[ERROR] PROBE_ONLY is set but --out was not given; refusing to '
                  'overwrite the official data/status/probe_census.json with a '
                  'scoped census. Pass --out <tmp path>.', file=sys.stderr)
            raise SystemExit(2)
        args.out = os.path.join(REPO, 'data', 'status', 'probe_census.json')

    os.makedirs(OBJ_DIR, exist_ok=True)
    # Merge into any existing report so single-layer runs don't clobber
    # the other layer's results.
    report = {}
    if os.path.exists(args.out):
        try:
            prev = json.load(open(args.out, encoding='utf-8'))
            if isinstance(prev, dict):
                report = {k: prev[k] for k in prev if k in ('s1', 's2')}
        except (json.JSONDecodeError, OSError, UnicodeDecodeError):
            pass
    report['generated_at'] = datetime.now().isoformat(timespec='seconds')
    # [2026-11-23·用户裁定] phase2 overlay 体系退役——census overlay 标签块拆除
    #   (34/34 全漂移从未在现役树生效, 纯态即现役态)
    report['compiler'] = ('MSVC6 SP0 native' if NATIVE_WIN
                          else 'MSVC6 SP0 via wine') + ' (/TP /c /W3)'

    if args.layer in ('s1', 'all'):
        t0 = time.time()
        s1 = census('s1')
        ok = sum(1 for r in s1 if r['status'] == 'ok')
        report['s1'] = {
            'total': len(s1), 'ok': ok, 'fail': len(s1) - ok,
            'results': s1,
        }
        print('S1 headers: %d/%d ok  (%.0fs)' % (ok, len(s1), time.time() - t0))
        for r in s1:
            if r['status'] == 'fail':
                first = r['errors'][0] if r['errors'] else {'code': '?', 'msg': r.get('detail', '')}
                print('  FAIL %-40s %s: %s' % (r['unit'], first.get('code'), first.get('msg', '')[:90]))

    if args.layer in ('s2', 'all'):
        t0 = time.time()
        s2 = census('s2')
        summ = summarize_s2(s2)
        report['s2'] = {'total': len(s2), 'ok': summ['ok'],
                        'fail_own': summ['fail_own'],
                        'fail_imported_only': summ['fail_imported_only'],
                        'imported_units': summ['imported_units'],
                        'root_blame': summ['root_blame'],
                        'results': s2}
        print('S2 cpp: %d/%d ok | own-fail %d | imported-only %d  (%.0fs)' % (
            summ['ok'], len(s2), summ['fail_own'], summ['fail_imported_only'],
            time.time() - t0))
        print('Top root-cause headers (files blocked):')
        for h, blocked in list(summ['root_blame'].items())[:15]:
            print('  %-45s blocks %3d cpp' % (h, len(blocked)))

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    report['generated_at'] = datetime.now().isoformat()
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    print('report -> %s' % args.out)
    try:
        keep_build(report, report['generated_at'])
    except Exception as _e772:
        print('[#772] keep_build 失败（不改变 probe 结果）: %s' % _e772)
    shutil.rmtree(OBJ_DIR, ignore_errors=True)


if __name__ == '__main__':
    main()


def scoped_units(all_units):
    """按 PROBE_ONLY 收窄单元列表（产出端收窄）。None = 全量。"""
    if PROBE_ONLY is None:
        return all_units
    want = {os.path.basename(u) if isinstance(u, str) else u for u in PROBE_ONLY}
    return [u for u in all_units
            if (os.path.basename(u) if isinstance(u, str) else u) in want]

