"""链接层真缺口门禁：五桶摘要 + 基线差值 + 真缺口增长判定（唯一读点）。

设计边界：
- 只读 tools/link_unresolved_classify.py 的产物 data/status/link_unresolved_buckets.json；
- 基线 data/status/link_buckets_baseline.json 只记真缺口数与计数，增长时不刷新；
- `--skip-link` 表示「不判红」：不调用 classify、不读上次 census、返回 ok=True；
- 本模块不打印，由调用方决定输出格式（cli.py 的 _link_section）。

## A2（2026-12-15）：签名不匹配改「已知阻塞账本」精确豁免

原先 `sig` 非空即整条判红，且失败消息统一写成「真缺口 N → M（增长）」——
真实原因是签名不匹配时，这行文案是错的（V4 对抗复核发现）。

现在：`signature_mismatch` 桶的条目若能在
`data/status/link_known_blockers.json` 里按 **(mangled symbol, 定义文件路径)**
精确匹配到一条**带非空 evidence** 的条目，则记为「已知阻塞」，不判红；
其余（新增、或定义文件变了、或 evidence 缺失/文件不存在）一律判红。

分类器/产物读取失败改为 **fail-closed**：有 census 却跑不出 buckets ⇒ 判红
（门禁跑不起来不能算通过）；只有「没有 census 可判」才是 advisory（ok=True）。
"""
import json
import os
import subprocess
import sys
import time

BASELINE_REL = os.path.join('data', 'status', 'link_buckets_baseline.json')
BUCKETS_REL = os.path.join('data', 'status', 'link_unresolved_buckets.json')
CENSUS_REL = os.path.join('data', 'status', 'link_census.json')
CLASSIFIER_REL = os.path.join('tools', 'link_unresolved_classify.py')
KNOWN_REL = os.path.join('data', 'status', 'link_known_blockers.json')

SCHEMA = 1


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


def _def_path(value):
    """取 'pal3/src/a.cpp:9003' 的文件路径部分（行号不参与匹配）。"""
    s = str(value or '')
    return s.split(':', 1)[0] if ':' in s else s


def _sig_key(entry):
    """签名不匹配条目的匹配键：(mangled symbol, 定义文件路径)。"""
    return (str(entry.get('symbol') or ''),
            _def_path(entry.get('definition') or entry.get('evidence_file_line')))


def _load_known_blockers(path, project_dir=None):
    """读已知阻塞账本，返回 (valid_keys, invalid_entries)。

    条目必须有 symbol / definition / evidence；evidence 若形如相对路径，
    必须能在 project_dir 下找到该文件（fail-closed：找不到就不豁免）。
    """
    d = _load_json(path)
    keys, invalid = set(), []
    if not isinstance(d, dict):
        return keys, invalid
    if project_dir is None:
        # 账本在 <project>/data/status/ 下，向上两级即项目根
        project_dir = os.path.dirname(os.path.dirname(os.path.dirname(path)))
    for e in d.get('entries') or []:
        if not isinstance(e, dict):
            invalid.append({'entry': repr(e), 'why': 'not_a_mapping'})
            continue
        sym = str(e.get('symbol') or '')
        defn = str(e.get('definition') or '')
        ev = str(e.get('evidence') or '')
        why = ''
        if not sym or not defn:
            why = 'missing_symbol_or_definition'
        elif not ev.strip():
            why = 'missing_evidence'
        elif '/' in ev and not os.path.exists(os.path.join(project_dir, ev)):
            why = 'evidence_file_missing'
        if why:
            invalid.append({'entry': sym or repr(e), 'why': why})
            continue
        keys.add((sym, _def_path(defn)))
    return keys, invalid


def evaluate(project_dir, skip_link=False, reuse_buckets=False):
    """返回 {ok, skipped, reason, counts, gaps, sig, sig_new, sig_known,
    prev_gaps, baseline_written}。

    reuse_buckets=True（loop 在同一轮 probe 已运行 classifier）：不重复 spawn
    classifier，直接读 buckets 产物；产物不可读仍 fail-closed。"""
    empty = {'ok': True, 'skipped': bool(skip_link), 'reason': '',
             'counts': {}, 'gaps': [], 'sig': [], 'sig_new': [], 'sig_known': [],
             'prev_gaps': None, 'baseline_written': False}
    if skip_link:
        empty['reason'] = 'skipped'
        return empty

    census_path = os.path.join(project_dir, CENSUS_REL)
    if not os.path.exists(census_path):
        # 没有 census 就没有可判对象 —— advisory，不判红（明确区别于分类器崩溃）
        empty['reason'] = 'no_link_census'
        return empty

    if reuse_buckets:
        # 复用前核验产物严格晚于本轮 census（mtime >；等值视为不新鲜）：probe 中
        # classifier 若失败，buckets 仍是上次旧件（或已被删除），此时回退到重新
        # 运行 classifier，保持 fail-closed（分类器跑不起来不能算通过）。
        try:
            reuse_buckets = (os.stat(os.path.join(project_dir, BUCKETS_REL)).st_mtime_ns
                             > os.stat(census_path).st_mtime_ns)
        except OSError:
            reuse_buckets = False

    if not reuse_buckets:
        cls = os.path.join(project_dir, CLASSIFIER_REL)
        try:
            r = subprocess.run([sys.executable, cls], capture_output=True, text=True,
                               encoding='utf-8', errors='replace')
        except OSError as e:
            empty['ok'] = False
            empty['reason'] = 'classifier_oserror:%s' % e
            return empty
        if r.returncode != 0:
            empty['ok'] = False
            empty['reason'] = 'classifier_exit_%d' % r.returncode
            return empty

    d = _load_json(os.path.join(project_dir, BUCKETS_REL))
    if not isinstance(d, dict):
        empty['ok'] = False
        empty['reason'] = 'buckets_unreadable'
        return empty
    b = d.get('buckets') or {}
    counts = {k: len(v) for k, v in b.items()}
    gaps = b.get('declared_undefined') or []
    sig = b.get('signature_mismatch') or []

    known_keys, known_invalid = _load_known_blockers(
        os.path.join(project_dir, KNOWN_REL))
    sig_new = [e for e in sig if _sig_key(e) not in known_keys]
    sig_known = [e for e in sig if _sig_key(e) in known_keys]

    base_path = os.path.join(project_dir, BASELINE_REL)
    prev = _load_json(base_path)
    prev_buckets = prev.get('buckets') if isinstance(prev, dict) else None
    prev_gaps = None
    if isinstance(prev_buckets, dict) and 'declared_undefined' in prev_buckets:
        _pg = prev_buckets.get('declared_undefined')
        prev_gaps = len(_pg) if isinstance(_pg, list) else _pg

    out = {'ok': True, 'skipped': False, 'reason': '',
           'counts': counts, 'gaps': gaps, 'sig': sig,
           'sig_new': sig_new, 'sig_known': sig_known,
           'known_invalid': known_invalid,
           'prev_buckets': prev_buckets, 'prev_gaps': prev_gaps,
           'baseline_written': False}
    if _should_fail(len(gaps), prev_gaps):
        out['ok'] = False
        out['reason'] = 'gap_growth:%s->%d' % (prev_gaps, len(gaps))
        return out
    if sig_new:
        out['ok'] = False
        out['reason'] = 'signature_mismatch:%d(new:%d)' % (len(sig), len(sig_new))
        return out

    try:
        # 基线只记真缺口计数（declared_undefined 棘轮）。**不记 sig_count**：
        # 签名不匹配的权威口径是 link_known_blockers.json 的「逐条具名 + evidence」，
        # 往基线里塞一个数字会被误读成「允许 N 条」的棘轮（对抗复核 R3）。
        with open(base_path, 'w', encoding='utf-8') as f:
            json.dump({'buckets': counts,
                       'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S')},
                      f, ensure_ascii=False, indent=1)
        out['baseline_written'] = True
    except OSError as e:
        out['reason'] = 'baseline_write_failed:%s' % e
    return out


def write_known_blockers(path, entries):
    """原子写已知阻塞账本（供一次性播种脚本使用）。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    payload = {'schema': SCHEMA,
               'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
               'entries': entries,
               'last_run': {'known': [], 'new': []}}
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
        f.write('\n')
    os.replace(tmp, path)
