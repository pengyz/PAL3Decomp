#!/usr/bin/env python3
"""completeness_audit.py — 结构完整度/语义完整度审计（advisory）。

单一真相口径：
  * structure: 复用 tools/census_struct_holes.py 的 VC6 type_size/type_align/
    _type_table/_member_list/_overlay_twins。覆盖 = 顶层成员 + 可解析 bases
    （vptr 槽在 vtables 在册时豁免；_gap_/_tail_/_pad_ 计入覆盖但另记显式填充）。
    自然对齐 pad 不算洞；小洞、空类、unknown size 都保留在计数/明细中。
  * semantic: 以声明单元 (class, path, offset, name) 计，顶层与 inline 都算；
    不按名字去重、不展开 bases。规则命中唯一 ⇒ 非语义；命中多条 ⇒ ambiguous
    （仍是非语义，且不可用例外豁免）。例外必须单条精确匹配并含审计字段。

退出码约定（advisory）：指标上升/缺基线/scope 变化只 WARN 且 exit 0；
工具/配置/JSON 错误或 --update-baseline 未带 --accept-regression 时拒绝写 ⇒ exit 2。
本工具不接入 loop 的硬门禁，也不替代 S2/L1/readability。
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
from collections import defaultdict
from datetime import date, datetime

SCHEMA_VERSION = 1
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BASELINE = os.path.join(ROOT, 'data', 'status', 'completeness_baseline.json')
FILLER_PREFIXES = ('_gap_', '_tail_', '_pad_')

RULES_REQUIRED = ('id', 'category', 'pattern', 'description')
EXC_REQUIRED = ('rule', 'class', 'path', 'offset', 'member', 'reason',
                'evidence', 'reviewed_by', 'reviewed_at', 'decl_sha256')


def _die(msg):
    print('[completeness] ERROR: %s' % msg, file=sys.stderr)
    raise SystemExit(2)


def _load_census():
    path = os.path.join(ROOT, 'tools', 'census_struct_holes.py')
    spec = importlib.util.spec_from_file_location('_census_struct_holes', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha_text(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def _load_json(path, what):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        _die('%s not found: %s' % (what, path))
    except Exception as e:
        _die('%s unreadable (%s): %s' % (what, e, path))


def _load_rules(project_root):
    path = os.path.join(project_root, 'data', 'naming', 'non_semantic_rules.json')
    d = _load_json(path, 'rules')
    if not isinstance(d, dict) or d.get('schema_version') != SCHEMA_VERSION:
        _die('rules schema_version must be %d' % SCHEMA_VERSION)
    rules = d.get('rules')
    if not isinstance(rules, list):
        _die('rules must be a list')
    seen = set()
    out = []
    for i, r in enumerate(rules):
        if not isinstance(r, dict) or any(k not in r or not isinstance(r[k], str) or not r[k].strip()
                                           for k in RULES_REQUIRED):
            _die('rules[%d] missing required non-empty fields %s' % (i, RULES_REQUIRED))
        if r['id'] in seen:
            _die('duplicate rule id: %s' % r['id'])
        seen.add(r['id'])
        if '*' in r['id']:
            _die('rule id must be exact, wildcard forbidden: %s' % r['id'])
        try:
            rx = re.compile(r['pattern'])
        except re.error as e:
            _die('rules[%d] invalid regex (%s)' % (i, e))
        out.append({'id': r['id'], 'category': r['category'], 'pattern': r['pattern'],
                    're': rx, 'description': r['description']})
    return out, _sha_text(json.dumps(d, sort_keys=True, ensure_ascii=False))


def _norm_offset(v):
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return None
        try:
            return int(s, 0)
        except ValueError:
            return None
    return None


def _load_exceptions(project_root, rules_by_id):
    path = os.path.join(project_root, 'data', 'naming', 'semantic_name_exceptions.json')
    d = _load_json(path, 'exceptions')
    if not isinstance(d, dict) or d.get('schema_version') != SCHEMA_VERSION:
        _die('exceptions schema_version must be %d' % SCHEMA_VERSION)
    items = d.get('exceptions')
    if not isinstance(items, list):
        _die('exceptions must be a list')
    out = {}
    seen = set()
    for i, e in enumerate(items):
        if not isinstance(e, dict):
            _die('exceptions[%d] must be object' % i)
        missing = [k for k in EXC_REQUIRED if k not in e]
        if missing:
            _die('exceptions[%d] missing fields: %s' % (i, missing))
        for k in ('rule', 'class', 'path', 'member', 'reason', 'evidence',
                  'reviewed_by', 'reviewed_at', 'decl_sha256'):
            if not isinstance(e[k], str) or not e[k].strip():
                _die('exceptions[%d].%s must be non-empty string' % (i, k))
            if '*' in e[k] and k in ('rule', 'class', 'path', 'member'):
                _die('exceptions[%d].%s wildcard forbidden' % (i, k))
        if e['rule'] not in rules_by_id:
            _die('exceptions[%d].rule unknown: %s' % (i, e['rule']))
        off = _norm_offset(e['offset'])
        if off is None:
            _die('exceptions[%d].offset must be int or 0x...' % i)
        try:
            dt = datetime.strptime(e['reviewed_at'], '%Y-%m-%d').date()
        except ValueError:
            _die('exceptions[%d].reviewed_at must be YYYY-MM-DD' % i)
        if dt > date.today():
            _die('exceptions[%d].reviewed_at is in the future' % i)
        if not re.fullmatch(r'[0-9a-f]{64}', e['decl_sha256']):
            _die('exceptions[%d].decl_sha256 must be 64 lowercase hex' % i)
        key = (e['class'], e['path'])
        if key in seen:
            _die('duplicate exception key: %s::%s' % key)
        seen.add(key)
        out[key] = dict(e, offset=off)
    return out, _sha_text(json.dumps(d, sort_keys=True, ensure_ascii=False))


def _record_decl(records, cls, path, offset, name, typ):
    offset_n = _norm_offset(offset)
    decl = {'class': cls, 'path': path, 'offset': offset_n,
            'name': name if isinstance(name, str) else '',
            'type': typ}
    canon = json.dumps({'class': cls, 'path': path, 'offset': offset_n,
                        'name': decl['name'], 'type': typ}, sort_keys=True,
                       ensure_ascii=False, default=str)
    decl['decl_sha256'] = _sha_text(canon)
    records.append(decl)


def _walk_type(records, cls, basepath, typ):
    if not isinstance(typ, dict):
        return
    for k in ('union', 'variants', 'oneof'):
        vals = typ.get(k)
        if isinstance(vals, list):
            for i, v in enumerate(vals):
                if not isinstance(v, dict):
                    continue
                p = '%s/type.%s[%d]' % (basepath, k, i)
                vt = v.get('type')
                if vt is None:
                    vt = {kk: v[kk] for kk in ('struct', 'layout', 'union', 'variants', 'oneof')
                          if kk in v}
                    if not vt:
                        vt = v
                _record_decl(records, cls, p, v.get('offset', 0), v.get('name'), vt)
                _walk_type(records, cls, p, vt)
    for k in ('struct', 'layout'):
        vals = typ.get(k)
        if isinstance(vals, list):
            for i, e in enumerate(vals):
                if not isinstance(e, dict):
                    continue
                p = '%s/type.%s[%d]' % (basepath, k, i)
                _record_decl(records, cls, p, e.get('offset', 0), e.get('name'), e.get('type'))
                _walk_type(records, cls, p, e.get('type'))
    if 'type' in typ and isinstance(typ.get('type'), (dict, str)):
        # wrapper {"type": ...} — declaration was recorded by parent, descend nested only
        if isinstance(typ.get('type'), dict):
            _walk_type(records, cls, basepath, typ['type'])


def _collect_declarations(cls, d):
    out = []
    km = d.get('known_members')
    if not isinstance(km, dict):
        return out
    for key, mem in km.items():
        if not isinstance(mem, dict):
            continue
        p = 'known_members/%s' % key
        off = _norm_offset(key.split('_')[0]) if isinstance(key, str) else None
        _record_decl(out, cls, p, off, mem.get('name'), mem.get('type'))
        _walk_type(out, cls, p, mem.get('type'))
    return out


def _structure_class(census, d, table, twin_names):
    cls = d.get('name') or d.get('class_name') or '?'
    bs = d.get('binary_size')
    members = census._member_list(d, table)
    rec = {
        'class': cls, 'size': bs if isinstance(bs, int) else None,
        'members': len(members), 'hole_bytes': 0, 'hole_segments': 0,
        'explicit_filler_bytes': 0, 'explicit_filler_entries': 0,
        'unresolved_type_members': 0, 'base_unresolved': 0,
        'overlay_twin': cls in twin_names, 'no_members': not members,
        'size_unknown': not isinstance(bs, int) or bs <= 0,
    }
    if rec['size_unknown']:
        return rec
    if not isinstance(bs, int):
        return rec
    intervals = []
    if d.get('vtables') and bs >= 4:
        intervals.append((0, 4, 4))
    base_aligns = []
    for i, (off, mem) in enumerate(members):
        typ = mem.get('type')
        sz = census.type_size(typ, table)
        if not isinstance(sz, int) or sz <= 0:
            rec['unresolved_type_members'] += 1
            nxt = members[i + 1][0] if i + 1 < len(members) else bs
            end = min(nxt, bs)
        else:
            end = min(off + sz, bs)
        if end > off:
            intervals.append((off, end, census.type_align(typ, table) or 4))
        nm = str(mem.get('name') or '')
        if nm.startswith(FILLER_PREFIXES):
            rec['explicit_filler_entries'] += 1
            rec['explicit_filler_bytes'] += max(0, end - off)
    for b in (d.get('bases') or []):
        if not isinstance(b, dict):
            continue
        bn = b.get('name')
        boff = _norm_offset(b.get('offset', 0)) or 0
        bsz = table.get(bn)
        if not isinstance(bsz, int):
            rec['base_unresolved'] += 1
            continue
        al = census.type_align(bn, table) or 4
        intervals.append((boff, min(boff + bsz, bs), al))
        base_aligns.append(al)
    intervals.sort(key=lambda x: x[0])
    holes = []
    prev_end = 0
    aligns = []
    for off, end, al in intervals:
        aligns.append(al)
        if off > prev_end:
            pad = (al - (prev_end % al)) % al
            hs = prev_end + pad
            if off > hs:
                holes.append((hs, off, off - hs))
        prev_end = max(prev_end, end)
    sa = max(aligns) if aligns else 4
    tail_pad = (sa - (prev_end % sa)) % sa if prev_end else 0
    if bs > prev_end + tail_pad:
        holes.append((prev_end + tail_pad, bs, bs - prev_end - tail_pad))
    rec['hole_bytes'] = sum(h[2] for h in holes)
    rec['hole_segments'] = len(holes)
    return rec


def _structure_report(census, structs_dir, project_root):
    census.STRUCT_DIR = structs_dir
    table = census._type_table()
    twin_names = census._overlay_twins()
    files = sorted(f for f in os.listdir(structs_dir) if f.endswith('.json'))
    rows = []
    files_meta = []
    for fn in files:
        fp = os.path.join(structs_dir, fn)
        try:
            with open(fp, encoding='utf-8') as f:
                d = json.load(f)
            if not isinstance(d, dict):
                continue
        except Exception as e:
            _die('struct file unreadable %s: %s' % (fn, e))
        cls = d.get('name') or d.get('class_name') or fn[:-5]
        r = _structure_class(census, d, table, twin_names)
        r['class'] = cls
        rows.append(r)
        files_meta.append((os.path.relpath(fp, project_root), _sha_text(
            json.dumps(d, sort_keys=True, ensure_ascii=False))))
    target = [r for r in rows if not r['overlay_twin']]
    overlay = [r for r in rows if r['overlay_twin']]
    summary = {
        'classes_scanned': len(rows),
        'classes_target': len(target),
        'size_unknown': sum(1 for r in rows if r['size_unknown']),
        'no_members': sum(1 for r in rows if r['no_members']),
        'hole_bytes': sum(r['hole_bytes'] for r in target),
        'hole_segments': sum(r['hole_segments'] for r in target),
        'explicit_filler_bytes': sum(r['explicit_filler_bytes'] for r in target),
        'explicit_filler_entries': sum(r['explicit_filler_entries'] for r in target),
        'unresolved_type_members': sum(r['unresolved_type_members'] for r in target),
        'base_unresolved': sum(r['base_unresolved'] for r in target),
        'overlay_twin_bytes': sum(r['hole_bytes'] for r in overlay),
        'overlay_classes': [r['class'] for r in overlay],
    }
    return summary, rows, files_meta


def _semantic_report(census, structs_dir, project_root, rules, exceptions):
    rules_by_id = {r['id']: r for r in rules}
    decls = []
    struct_files = sorted(f for f in os.listdir(structs_dir) if f.endswith('.json'))
    digest_items = []
    for fn in struct_files:
        fp = os.path.join(structs_dir, fn)
        try:
            with open(fp, encoding='utf-8') as f:
                d = json.load(f)
        except Exception as e:
            _die('struct file unreadable %s: %s' % (fn, e))
        if not isinstance(d, dict):
            continue
        cls = d.get('name') or d.get('class_name') or fn[:-5]
        info = _collect_declarations(cls, d)
        decls.extend(info)
        digest_items.append((os.path.relpath(fp, project_root), _sha_text(
            json.dumps(d, sort_keys=True, ensure_ascii=False))))
    decl_by_key = {(d['class'], d['path']): d for d in decls}
    rule_counts = {r['id']: {'hit': 0, 'excepted': 0, 'effective': 0}
                   for r in rules}
    total = len(decls)
    content = 0
    semantic = 0
    non_semantic = 0
    excepted = 0
    ambiguous = 0
    missing_name = 0
    filler = 0
    warnings = []
    matched_rules_names = defaultdict(int)
    for d in decls:
        nm = d['name']
        if nm.startswith(FILLER_PREFIXES):
            filler += 1
            continue
        content += 1
        if not nm:
            missing_name += 1
            continue
        matches = [r for r in rules if r['re'].search(nm)]
        if not matches:
            semantic += 1
            continue
        ids = [m['id'] for m in matches]
        for m in matches:
            rule_counts[m['id']]['hit'] += 1
        if len(matches) > 1:
            ambiguous += 1
            non_semantic += 1
            for rid in ids:
                rule_counts[rid]['effective'] += 1
            matched_rules_names['ambiguous'] += 1
            continue
        rid = ids[0]
        ex = exceptions.get((d['class'], d['path']))
        ok = False
        if ex:
            if (ex['rule'] == rid and ex['member'] == nm and
                    ex['offset'] == d['offset'] and
                    ex['decl_sha256'] == d['decl_sha256']):
                ok = True
                excepted += 1
                rule_counts[rid]['excepted'] += 1
                semantic += 1
            else:
                warnings.append('exception stale/mismatch: %s::%s rule=%s (expected member=%s offset=%s hash=%s)' % (
                    d['class'], d['path'], rid, ex['member'], ex['offset'], ex['decl_sha256'][:12]))
        if not ok:
            non_semantic += 1
            rule_counts[rid]['effective'] += 1
    # unused exceptions
    for (cls, path), ex in exceptions.items():
        if (cls, path) not in decl_by_key:
            warnings.append('exception target missing/stale: %s::%s' % (cls, path))
    files_digest = _sha_text(json.dumps(sorted(files_meta if False else digest_items),
                                        ensure_ascii=False))
    summary = {
        'declarations_total': total,
        'content_total': content,
        'semantic': semantic,
        'non_semantic': non_semantic,
        'excepted': excepted,
        'ambiguous': ambiguous,
        'missing_name': missing_name,
        'filler_declarations': filler,
        'by_rule': rule_counts,
        'source_files': len(struct_files),
    }
    return summary, warnings, files_digest, decls


def _rules_digest(project_root):
    p = os.path.join(project_root, 'data', 'naming', 'non_semantic_rules.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
        return _sha_text(json.dumps(d, sort_keys=True, ensure_ascii=False))
    except Exception:
        return ''


def _exceptions_digest(project_root):
    p = os.path.join(project_root, 'data', 'naming', 'semantic_name_exceptions.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
        return _sha_text(json.dumps(d, sort_keys=True, ensure_ascii=False))
    except Exception:
        return ''


def _build_report(project_root):
    structs_dir = os.path.join(project_root, 'data', 'annotations', 'structs')
    if not os.path.isdir(structs_dir):
        _die('structs directory not found: %s' % structs_dir)
    rules, _ = _load_rules(project_root)
    exceptions, _ = _load_exceptions(project_root, {r['id']: r for r in rules})
    census = _load_census()
    structure, srows, files_meta = _structure_report(census, structs_dir, project_root)
    semantic, warnings, files_digest, decls = _semantic_report(
        census, structs_dir, project_root, rules, exceptions)
    report = {
        'schema_version': SCHEMA_VERSION,
        'tool': 'completeness_audit',
        'rules_sha256': _rules_digest(project_root),
        'exceptions_sha256': _exceptions_digest(project_root),
        'structure': structure,
        'semantic': semantic,
        'files_digest': files_digest,
        'files_count': len(files_meta),
        'warnings': warnings,
    }
    return report, srows, decls


def _write_baseline(report, path):
    payload = {
        'schema_version': SCHEMA_VERSION,
        'tool': 'completeness_audit',
        'rules_sha256': report['rules_sha256'],
        'exceptions_sha256': report['exceptions_sha256'],
        'files_digest': report['files_digest'],
        'structure': report['structure'],
        'semantic': report['semantic'],
    }
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix='.completeness.', suffix='.json')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write('\n')
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _compare_metrics(old, new, prefix=''):
    out = []
    if isinstance(old, dict) and isinstance(new, dict):
        for k in sorted(set(old) | set(new)):
            if k in ('overlay_classes', 'by_rule'):
                continue
            if k not in old:
                out.append(('%s%s' % (prefix, k), old.get(k), new[k]))
            elif isinstance(old[k], dict) and isinstance(new[k], dict):
                out.extend(_compare_metrics(old[k], new[k], '%s%s.' % (prefix, k)))
            elif isinstance(old[k], int) and isinstance(new[k], int) and new[k] > old[k]:
                out.append(('%s%s' % (prefix, k), old[k], new[k]))
    return out


def _migrate_legacy_ledger(project_root):
    """一次性迁移旧伪语义台账：只为**精确匹配当前声明**且命中唯一规则的名字建例外。"""
    legacy_path = os.path.join(project_root, 'data', 'annotations', 'archive',
                               'pseudo_semantic_names_20261118.json')
    legacy = _load_json(legacy_path, 'legacy ledger')
    rules, _ = _load_rules(project_root)
    rules_by_id = {r['id']: r for r in rules}
    epath = os.path.join(project_root, 'data', 'naming', 'semantic_name_exceptions.json')
    cur = _load_json(epath, 'exceptions')
    if not isinstance(cur, dict) or not isinstance(cur.get('exceptions'), list):
        _die('exceptions file malformed')
    existing = {(e.get('class'), e.get('path')) for e in cur['exceptions'] if isinstance(e, dict)}
    structs_dir = os.path.join(project_root, 'data', 'annotations', 'structs')
    decls_by_cls = {}
    for fn in sorted(os.listdir(structs_dir)):
        if not fn.endswith('.json'):
            continue
        d = json.load(open(os.path.join(structs_dir, fn), encoding='utf-8'))
        cls = d.get('name') or d.get('class_name') or fn[:-5]
        decls_by_cls[cls] = _collect_declarations(cls, d)
    added = exact = ambiguous = rule_none = missing = 0
    for cls, entries in sorted((legacy.get('names') or {}).items()):
        for le in entries or []:
            nm = str(le.get('name') or '')
            off = _norm_offset(le.get('offset'))
            cand = [d for d in decls_by_cls.get(cls, [])
                    if d['name'] == nm and d['offset'] == off]
            if len(cand) != 1:
                missing += 1
                continue
            exact += 1
            d = cand[0]
            matches = [r for r in rules if r['re'].search(nm)]
            if len(matches) != 1:
                if len(matches) > 1:
                    ambiguous += 1
                else:
                    rule_none += 1
                continue
            key = (cls, d['path'])
            if key in existing:
                continue
            r = matches[0]
            cur['exceptions'].append({
                'rule': r['id'], 'class': cls, 'path': d['path'],
                'offset': '0x%x' % d['offset'] if isinstance(d['offset'], int) else str(d['offset']),
                'member': nm, 'reason': 'legacy-ladder-20261118 登记存量伪语义名（精确匹配迁移）',
                'evidence': 'data/annotations/archive/pseudo_semantic_names_20261118.json',
                'reviewed_by': 'legacy-ladder-20261118', 'reviewed_at': '2026-11-18',
                'decl_sha256': d['decl_sha256']})
            existing.add(key)
            added += 1
    tmp = epath + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(cur, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write('\n')
    os.replace(tmp, epath)
    print('[completeness] legacy migration: ledger exact=%d ambiguous=%d no_rule=%d missing=%d added=%d' % (
        exact, ambiguous, rule_none, missing, added))
    return 0


def _review_commit(project_root):
    """pre-commit hook 入口：只提醒，永不阻断（始终 exit 0）。"""
    import subprocess
    rel = 'data/naming/semantic_name_exceptions.json'
    try:
        r = subprocess.run(['git', 'diff', '--cached', '--name-only', '--', rel],
                           cwd=project_root, capture_output=True, text=True)
        if r.returncode != 0 or rel not in r.stdout:
            return 0
        cur_p = os.path.join(project_root, rel)
        cur = json.load(open(cur_p, encoding='utf-8')).get('exceptions', [])
        old = []
        rr = subprocess.run(['git', 'show', 'HEAD:%s' % rel], cwd=project_root,
                            capture_output=True, text=True)
        if rr.returncode == 0:
            try:
                old = json.loads(rr.stdout).get('exceptions', [])
            except Exception:
                old = []
        old_by = {(e.get('class'), e.get('path')): e for e in old if isinstance(e, dict)}
        for e in cur:
            if not isinstance(e, dict):
                continue
            key = (e.get('class'), e.get('path'))
            if key not in old_by or old_by[key] != e:
                print('[review] 例外变更 %s::%s rule=%s' % (key[0], key[1], e.get('rule')))
                print('         reason: %s' % e.get('reason'))
                print('         evidence: %s' % e.get('evidence'))
                print('         reviewed_by=%s reviewed_at=%s' % (e.get('reviewed_by'), e.get('reviewed_at')))
    except Exception as ex:
        print('[completeness] review warning: %s' % ex)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description='Completeness audit (advisory)')
    ap.add_argument('--root', default=ROOT, help='project root (default: repo root)')
    ap.add_argument('--baseline', default=None)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--update-baseline', action='store_true')
    ap.add_argument('--accept-regression', action='store_true')
    ap.add_argument('--review-commit', action='store_true')
    ap.add_argument('--migrate-legacy-ledger', action='store_true')
    ap.add_argument('--json-out', default=None)
    args = ap.parse_args(argv)
    root = os.path.abspath(args.root)
    if args.review_commit:
        return _review_commit(root)
    if args.migrate_legacy_ledger:
        return _migrate_legacy_ledger(root)
    if args.check and args.update_baseline:
        _die('--check and --update-baseline are mutually exclusive')
    baseline_path = args.baseline or os.path.join(root, 'data', 'status', 'completeness_baseline.json')
    report, srows, decls = _build_report(root)
    if args.json_out:
        with open(args.json_out, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    if report['warnings']:
        for w in report['warnings'][:50]:
            print('WARN: %s' % w)
        if len(report['warnings']) > 50:
            print('WARN: ... %d more' % (len(report['warnings']) - 50))
    print('[completeness] structure: classes=%d target=%d hole=%dB/%d seg filler=%dB/%d unresolved=%d no_members=%d size_unknown=%d overlay=%dB/%d' % (
        report['structure']['classes_scanned'], report['structure']['classes_target'],
        report['structure']['hole_bytes'], report['structure']['hole_segments'],
        report['structure']['explicit_filler_bytes'], report['structure']['explicit_filler_entries'],
        report['structure']['unresolved_type_members'] + report['structure']['base_unresolved'],
        report['structure']['no_members'], report['structure']['size_unknown'],
        report['structure']['overlay_twin_bytes'], len(report['structure']['overlay_classes'])))
    print('[completeness] semantic: decl=%d content=%d semantic=%d non_semantic=%d excepted=%d ambiguous=%d missing_name=%d filler=%d' % (
        report['semantic']['declarations_total'], report['semantic']['content_total'],
        report['semantic']['semantic'], report['semantic']['non_semantic'],
        report['semantic']['excepted'], report['semantic']['ambiguous'],
        report['semantic']['missing_name'], report['semantic']['filler_declarations']))
    if args.update_baseline:
        old = None
        if os.path.exists(baseline_path):
            try:
                old = json.load(open(baseline_path, encoding='utf-8'))
            except Exception as e:
                _die('existing baseline unreadable: %s' % e)
        if old is not None:
            bad = _compare_metrics(old.get('structure', {}), report['structure'])
            # semantic nested comparison: compare top-level numeric fields only
            osem = old.get('semantic', {})
            nsem = report['semantic']
            for k in sorted(set(osem) | set(nsem)):
                if isinstance(osem.get(k, 0), int) and isinstance(nsem.get(k, 0), int) and nsem[k] > osem[k]:
                    bad.append(('semantic.%s' % k, osem[k], nsem[k]))
            if bad and not args.accept_regression:
                _die('baseline regression without --accept-regression: %s' % ', '.join(
                    '%s %s→%s' % b for b in bad[:8]))
        _write_baseline(report, baseline_path)
        print('[completeness] baseline updated: %s' % baseline_path)
        return 0
    if args.check:
        if not os.path.exists(baseline_path):
            print('[completeness] WARN: baseline missing (%s); metric gate skipped' % baseline_path)
            return 0
        try:
            old = json.load(open(baseline_path, encoding='utf-8'))
        except Exception as e:
            print('[completeness] WARN: baseline unreadable: %s' % e)
            return 0
        if old.get('schema_version') != SCHEMA_VERSION:
            print('[completeness] WARN: baseline schema_version mismatch')
            return 0
        if old.get('files_digest') != report['files_digest']:
            print('[completeness] WARN: struct source files changed since baseline')
        if old.get('rules_sha256') != report['rules_sha256']:
            print('[completeness] WARN: rules changed since baseline')
        if old.get('exceptions_sha256') != report['exceptions_sha256']:
            print('[completeness] WARN: exceptions changed since baseline')
        bad = _compare_metrics(old.get('structure', {}), report['structure'])
        osem = old.get('semantic', {})
        for k in sorted(set(osem) | set(report['semantic'])):
            if isinstance(osem.get(k, 0), int) and isinstance(report['semantic'].get(k, 0), int) and report['semantic'][k] > osem[k]:
                bad.append(('semantic.%s' % k, osem[k], report['semantic'][k]))
        if bad:
            print('[completeness] WARN: metric regression (advisory, exit 0): %s' % ', '.join(
                '%s %s→%s' % b for b in bad[:20]))
        else:
            print('[completeness] CHECK PASS (advisory)')
        return 0
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
