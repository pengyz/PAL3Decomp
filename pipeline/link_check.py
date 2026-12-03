"""链接层真缺口门禁：五桶摘要 + 基线差值 + 真缺口增长判定（唯一读点）。

设计边界：
- 只读 tools/link_unresolved_classify.py 的产物 data/status/link_unresolved_buckets.json；
- 基线 data/status/link_buckets_baseline.json 只记真缺口数与计数，增长时不刷新；
- `--skip-link` 表示「不判红」：不调用 classify、不读上次 census、返回 ok=True；
- 本模块不打印，由调用方决定输出格式（cli.py 的 _link_section）。
"""
import json
import os
import subprocess
import sys
import time

BASELINE_REL = os.path.join('data', 'status', 'link_buckets_baseline.json')
BUCKETS_REL = os.path.join('data', 'status', 'link_unresolved_buckets.json')
CLASSIFIER_REL = os.path.join('tools', 'link_unresolved_classify.py')


def _load_json(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def _should_fail(gaps, prev_gaps):
    """真缺口增长门禁：有基线且当前 > 基线时判红。"""
    if prev_gaps is None:
        return False
    return gaps > prev_gaps


def evaluate(project_dir, skip_link=False):
    """返回 {ok, skipped, reason, counts, gaps, sig, prev_gaps, baseline_written}。"""
    empty = {'ok': True, 'skipped': bool(skip_link), 'reason': '',
             'counts': {}, 'gaps': [], 'sig': [], 'prev_gaps': None,
             'baseline_written': False}
    if skip_link:
        empty['reason'] = 'skipped'
        return empty

    cls = os.path.join(project_dir, CLASSIFIER_REL)
    try:
        r = subprocess.run([sys.executable, cls], capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
    except OSError as e:
        empty['reason'] = 'classifier_oserror:%s' % e
        return empty
    if r.returncode != 0:
        empty['reason'] = 'classifier_exit_%d' % r.returncode
        return empty

    d = _load_json(os.path.join(project_dir, BUCKETS_REL))
    if not isinstance(d, dict):
        empty['reason'] = 'buckets_unreadable'
        return empty
    b = d.get('buckets') or {}
    counts = {k: len(v) for k, v in b.items()}
    gaps = b.get('declared_undefined') or []
    sig = b.get('signature_mismatch') or []
    base_path = os.path.join(project_dir, BASELINE_REL)
    prev = _load_json(base_path)
    prev_buckets = prev.get('buckets') if isinstance(prev, dict) else None
    prev_gaps = None
    if isinstance(prev_buckets, dict) and 'declared_undefined' in prev_buckets:
        _pg = prev_buckets.get('declared_undefined')
        prev_gaps = len(_pg) if isinstance(_pg, list) else _pg

    out = {'ok': True, 'skipped': False, 'reason': '',
           'counts': counts, 'gaps': gaps, 'sig': sig,
           'prev_buckets': prev_buckets, 'prev_gaps': prev_gaps,
           'baseline_written': False}
    if _should_fail(len(gaps), prev_gaps):
        out['ok'] = False
        out['reason'] = 'gap_growth:%s->%d' % (prev_gaps, len(gaps))
        return out
    if sig:
        out['ok'] = False
        out['reason'] = 'signature_mismatch:%d' % len(sig)
        return out

    try:
        with open(base_path, 'w', encoding='utf-8') as f:
            json.dump({'buckets': counts,
                       'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S')},
                      f, ensure_ascii=False, indent=1)
        out['baseline_written'] = True
    except OSError as e:
        out['reason'] = 'baseline_write_failed:%s' % e
    return out
