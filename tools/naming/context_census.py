#!/usr/bin/env python3
"""占位成员命名语料聚合（#135）。

把 #134 方案里的两步做成可跑工具（只读）：
1. `collect_context()`：按类收集 decomp 语料里每个占位成员的出现函数与行，并按
   #134 §6 的口径分档（T1 字符串 / T2 调用实参·比较 / T3 常量·算术 / T5 裸读）；
2. `attribute_offset()`：把 `_disasm_cache.txt` 的 `[reg+0xOFF]` 行按 VA 用
   `asm/pal3/function_identity.json` 归到函数类，判定「自身类命中 / 只撞别类 / 无归属」。

纯函数 `context_tier(ops)`、`attribute_offset(cls, offset, records)` 可被单测直接调用；
`emit_candidates(rows)` 只做行变换，不读盘。

只读：不写注解、不跑管线。批量入口：
    python3 tools/naming/context_census.py
    python3 tools/naming/context_census.py --out data/status/naming_context_census_20261201.json
"""
import argparse
import bisect
import collections
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'naming'))
import suggest as S  # noqa: E402

DECOMP_DIR = os.path.join(ROOT, 'asm', 'pal3', 'decomp')
DISASM = os.path.join(ROOT, 'data', 'status', '_disasm_cache.txt')
IDENTITY = os.path.join(ROOT, 'asm', 'pal3', 'function_identity.json')
CENSUS = os.path.join(ROOT, 'data', 'status', 'placeholder_evidence_census_20261130.json')
DEFAULT_OUT = os.path.join(ROOT, 'data', 'status', 'naming_context_census_20261201.json')

TIER_ORDER = ('T1', 'T2', 'T3', 'T5')


def context_tier(ops):
    """#134 §6 口径：str=T1；arg/cmp=T2；const=T3；其余 T5。纯函数。"""
    ops = set(ops or ())
    if 'str' in ops:
        return 'T1'
    if 'arg' in ops or 'cmp' in ops:
        return 'T2'
    if 'const' in ops:
        return 'T3'
    return 'T5'


def _line_ops(line, name):
    """单行分类，逐字对齐 #134 §6 的四条正则。"""
    ops = set()
    if re.search(name + r'\s*=\s*"', line):
        ops.add('str')
    elif re.search(name + r'\s*=\s*(0x[0-9A-Fa-f]+|\d+)', line):
        ops.add('const')
    elif re.search(r'\b(if|while|switch)\s*\([^)]*\b' + name, line):
        ops.add('cmp')
    elif re.search(r'\([^)]*\b' + name + r'\b', line):
        ops.add('arg')
    return ops


def collect_context(cls, names=None, decomp_dir=None):
    """收集类 decomp 语料中成员名出现的函数/行；返回 {name: {functions, ops, lines}}。"""
    decomp_dir = decomp_dir or DECOMP_DIR
    files = sorted(glob.glob(os.path.join(decomp_dir, cls + '_*.json')))
    out = {n: {'functions': [], 'ops': set(), 'lines': []} for n in (names or [])}
    names = list(out)
    for path in files:
        try:
            with open(path, encoding='utf-8') as fh:
                code = json.load(fh).get('decompiled_c') or ''
        except Exception:
            continue
        if not code:
            continue
        rel = os.path.relpath(path, ROOT)
        for lineno, line in enumerate(code.splitlines(), 1):
            for n in names:
                if n not in line:
                    continue
                ent = out[n]
                if rel not in ent['functions']:
                    ent['functions'].append(rel)
                ops = _line_ops(line, n)
                ent['ops'].update(ops)
                ent['lines'].append({'file': rel, 'line': lineno, 'text': line.strip()[:240],
                                     'ops': sorted(ops)})
    for ent in out.values():
        ent['ops'] = sorted(ent['ops'])
    return out


def _callee_of_arg(line):
    """从实参行里取被调函数名（`Class::Method(` 或 `Func(`）。"""
    for m in re.finditer(r'([A-Za-z_]\w*(?:::\w+)*)\s*\(', line):
        name = m.group(1)
        if name not in ('if', 'while', 'switch', 'for', 'return', 'sizeof'):
            return name
    return None


def candidate_hint(tier, ops, lines):
    """候选名的证据方向（不直接造名字；返回 None 表示无锚点）。"""
    if tier == 'T1':
        return 'str'
    if tier == 'T2':
        for ln in lines or ():
            if 'arg' in (ln.get('ops') or ()):
                callee = _callee_of_arg(ln.get('text') or '')
                if callee:
                    return 'arg:%s' % callee
        return 'cmp'
    if tier == 'T3':
        return 'const'
    return None


def attribute_offset(cls, offset, records):
    """把 `[reg+0xOFF]` 命中行按 owner 归属；records=[{va,line,line_no,owner}]。

    纯函数：不读盘、不看全局，返回
    {hits, own_class_hits, other_classes:{cls:n}, verdict}
    verdict ∈ own_class_function_hit / other_class_only / no_attrib。
    """
    off = int(offset)
    if off == 0:
        # 0 偏移与栈帧 [ebp+0x0]/[esp+0x0] 无法区分，不参与归属
        return {'hits': 0, 'own_class_hits': 0, 'other_classes': {},
                'verdict': 'offset_zero_not_attributable', 'sites': []}
    rx = re.compile(r'\+\s*0x%x\]' % off, re.I)
    own = 0
    others = collections.Counter()
    hits = []
    for rec in records or ():
        line = rec.get('line') or ''
        if not rx.search(line):
            continue
        owner = rec.get('owner')
        hits.append({'va': '0x%x' % rec['va'], 'line_no': rec.get('line_no'), 'owner': owner,
                     'line': line.strip()[:240]})
        if owner == cls:
            own += 1
        elif owner:
            others[owner] += 1
    if own:
        verdict = 'own_class_function_hit'
    elif others:
        verdict = 'other_class_only'
    else:
        verdict = 'no_attrib'
    return {'hits': len(hits), 'own_class_hits': own,
            'other_classes': dict(others.most_common()), 'verdict': verdict,
            'sites': hits[:20]}



# #158：候选分档（纯函数）。上下文只决定「证据优先级」，不产生可落地定名。
def grade_candidate(function_count, tier):
    """function_count=不同函数数；tier=T1/T2/T3/T5。

    多函数访问且非 T5 ⇒ context_candidate；单函数 ⇒ single_access_low_confidence；
    零函数 ⇒ no_access（不猜名）。"""
    if not function_count:
        return 'no_access'
    if tier == 'T5':
        return 't5_read_only'
    if function_count >= 2:
        return 'context_candidate'
    return 'single_access_low_confidence'


def summarize_grades(rows):
    """对 build_suggestion 的输出行做分档计数（纯函数，不改行）。"""
    out = {'context_candidate': 0, 'single_access_low_confidence': 0,
           't5_read_only': 0, 'no_access': 0, 'unknown': 0}
    for r in rows or ():
        g = r.get('candidate_grade')
        out[g if g in out else 'unknown'] += 1
    return out

def emit_candidates(rows):
    """行变换：补 tier/candidate_name/candidate_hint 三列。纯函数。"""
    out = []
    for r in rows or ():
        tier = r.get('tier') or context_tier(r.get('ops') or ())
        out.append({
            'cls': r.get('cls'), 'offset': r.get('offset'), 'name': r.get('name'),
            'tier': tier,
            'function_count': len(r.get('functions') or ()),
            'functions': len(r.get('functions') or ()),
            'ops': list(r.get('ops') or ()),
            'attribution': r.get('attribution'),
            'candidate_name': None,
            'candidate_hint': r.get('candidate_hint') if 'candidate_hint' in r
            else candidate_hint(tier, r.get('ops') or (), r.get('lines') or ()),
            'access_sites': r.get('access_sites'),
            'lines': (r.get('lines') or [])[:10],
            'evidence_ptr': r.get('evidence_ptr'),
        })
    return out


# ---------------------------------------------------------------- 盘上加载器（非纯函数）

_RECORDS = None
_STARTS = None


def load_identity():
    global _STARTS
    if _STARTS is not None:
        return _STARTS
    rows = json.load(open(IDENTITY, encoding='utf-8'))['rows']
    pairs = sorted(((int(r['va'], 16), r) for r in rows), key=lambda x: x[0])
    _STARTS = ([p[0] for p in pairs], [p[1] for p in pairs])
    return _STARTS


def _owner_of(va):
    starts, rows = load_identity()
    i = bisect.bisect_right(starts, va) - 1
    if i < 0:
        return None
    base, row = starts[i], rows[i]
    size = row.get('size')
    # 与 #134 归属口径一致：size 已知（含 0）即按 [va, va+size) 截断，超出不归属。
    if isinstance(size, int) and va >= base + size:
        return None
    return row.get('ann_class') or None


def load_disasm_records(path=None):
    """解析 objdump 行 → [{va, line_no, line, owner}]；模块级缓存。"""
    global _RECORDS
    if _RECORDS is not None:
        return _RECORDS
    pat = re.compile(r'^\s*([0-9a-fA-F]{6,8}):')
    recs = []
    with open(path or DISASM, encoding='utf-8', errors='ignore') as fh:
        for lineno, line in enumerate(fh, 1):
            m = pat.match(line)
            if not m:
                continue
            va = int(m.group(1), 16)
            recs.append({'va': va, 'line_no': lineno, 'line': line.rstrip(),
                         'owner': _owner_of(va)})
    _RECORDS = recs
    return recs


_ATTR_INDEX = None


def load_attr_index(path=None):
    """按 offset 建 `[reg+0xOFF]` 行索引：{off: [{va,line,line_no,owner}]}（模块级缓存）。"""
    global _ATTR_INDEX
    if _ATTR_INDEX is not None:
        return _ATTR_INDEX
    idx = collections.defaultdict(list)
    rx = re.compile(r'\+\s*0x([0-9a-fA-F]+)\]')
    for rec in load_disasm_records(path):
        for m in rx.finditer(rec['line']):
            idx[int(m.group(1), 16)].append(rec)
    _ATTR_INDEX = dict(idx)
    return _ATTR_INDEX


def attribution_for(cls, offset):
    return attribute_offset(cls, offset, load_attr_index().get(int(offset), []))


def build(out_path=DEFAULT_OUT):
    census = json.load(open(CENSUS, encoding='utf-8'))
    members = census['members']
    by_cls = collections.defaultdict(list)
    for m in members:
        by_cls[m['cls']].append(m)

    records = None
    rows = []
    for cls in sorted(by_cls):
        ms = by_cls[cls]
        ctx = collect_context(cls, [m['name'] for m in ms])
        for m in ms:
            ent = ctx.get(m['name']) or {'functions': [], 'ops': [], 'lines': []}
            tier = context_tier(ent['ops'])
            if records is None:
                records = load_attr_index()
            attribution = attribute_offset(cls, int(m['offset'], 16),
                                           records.get(int(m['offset'], 16), []))
            # 全量 sites 会撑大产物；归属结论/hits 保留，样例只留前 3 条
            attribution['sites'] = attribution.get('sites', [])[:3]
            rows.append({
                'cls': cls, 'offset': m['offset'], 'name': m['name'],
                'tier': tier, 'functions': ent['functions'], 'ops': ent['ops'],
                'lines': ent['lines'][:10], 'candidate_hint': candidate_hint(tier, ent['ops'], ent['lines']),
                'attribution': attribution, 'evidence_ptr': m.get('evidence_ptr'),
                'access_sites': m['access_sites'],
            })
    cand = emit_candidates(rows)

    tier_count = collections.Counter(r['tier'] for r in rows if r['access_sites'])
    tier_ge2 = collections.Counter(r['tier'] for r in rows
                                   if r['access_sites'] and len(r['functions']) >= 2
                                   and r['tier'] != 'T5')
    zero = [r for r in rows if r['access_sites'] == 0]
    attr_verdict = collections.Counter(r['attribution']['verdict'] for r in zero
                                       if r['attribution'])
    subset125 = [r for r in rows if r['attribution']
                 and next((m.get('reason_category') for m in members
                           if m['cls'] == r['cls'] and m['name'] == r['name']), None)
                 == 'decomp_zero_but_disasm_offset_present']
    attr125 = collections.Counter(r['attribution']['verdict'] for r in subset125)
    return {
        'meta': {
            'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
            'source': 'data/status/placeholder_evidence_census_20261130.json（617 成员快照）',
            'decomp_source': 'asm/pal3/decomp/<Cls>_*.json（按类名前缀归属）',
            'disasm_source': 'data/status/_disasm_cache.txt + asm/pal3/function_identity.json（VA→ann_class）',
            'tier_rule': '#134 §6：str=T1 / arg|cmp=T2 / const=T3 / else T5',
            'candidate_rule': 'candidate_name 一律 null；candidate_hint 只给证据方向（如 arg:Class::Method）',
            'expected_from_134': {'tier': {'T2': 184, 'T3': 63, 'T5': 99}, 'ge2': 188,
                                  'attribution': {'own_class_function_hit': 46,
                                                  'other_class_only': 77, 'no_attrib': 2}},
            'total': len(rows),
        },
        'summary': {
            'tier_with_access': dict(tier_count),
            'tier_ge2_non_T5': dict(tier_ge2),
            'ge2_non_T5_total': sum(tier_ge2.values()),
            'attribution_zero_access': dict(attr_verdict),
            'attribution_all': dict(sorted(collections.Counter(
                r['attribution']['verdict'] for r in rows if r['attribution']).items())),
            'attribution_125_subset': dict(attr125),
            'reconcile_note': ('#134 §6 脚本在 docs/audit/2026-12-01-name-evidence-plan.md:112-140，'
                               '原样执行两次均得 T3=62/T5=100/≥2=187，与本工具一致；'
                               '差 1 的来源是 #134 卡面 63/99/188 与其自身 §6 脚本/产物不一致'
                               '（1 员卡面计数偏差），不是规则边界。不调整规则凑数。'),
            'with_access': sum(1 for r in rows if r['access_sites']),
            'no_access': len(zero),
        },
        'members': cand,
    }


# ---------------------------------------------------------------- suggest.py 接入

_CONTEXT_CACHE = {}


def context_for_class(cls):
    """供 suggest.build_suggestion() 调用的单类上下文（带缓存）。"""
    if cls in _CONTEXT_CACHE:
        return _CONTEXT_CACHE[cls]
    doc, _ = S.load_anno(cls)
    names = [m['name'] for m in S.anno_members(doc)] if doc else []
    ph = [n for n in names if S.PLACEHOLDER_RE.search(n or '')]
    ctx = collect_context(cls, ph)
    _CONTEXT_CACHE[cls] = ctx
    return ctx




def main(argv=None):
    ap = argparse.ArgumentParser(description='占位成员命名语料聚合（只读）')
    ap.add_argument('--out', default=DEFAULT_OUT)
    ap.add_argument('--decomp-dir', default=DECOMP_DIR)
    args = ap.parse_args(argv)
    data = build(args.out)
    with open(args.out, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    s = data['summary']
    print('[context] total=%d with_access=%d no_access=%d' % (
        data['meta']['total'], s['with_access'], s['no_access']))
    print('[context] tier_with_access=%s' % json.dumps(s['tier_with_access'], ensure_ascii=False))
    print('[context] tier_ge2_non_T5=%s total=%d' % (
        json.dumps(s['tier_ge2_non_T5'], ensure_ascii=False), s['ge2_non_T5_total']))
    print('[context] attribution_zero_access=%s' % json.dumps(
        s['attribution_zero_access'], ensure_ascii=False))
    print('[context] attribution_all=%s' % json.dumps(s['attribution_all'], ensure_ascii=False))
    print('[context] out=%s' % os.path.relpath(args.out, ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
