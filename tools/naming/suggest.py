#!/usr/bin/env python3
"""语义定名候选生成器（只读）。

用途：给定注解类名，结合 data/annotations/structs/<Cls>.json 与
data/pdb/pdb_v2_export.json，输出每个字段的 PDB 候选名、三条线索命中、
类型/宽度一致性、建议等级（A/B/缺证）以及该类与 PDB 的终局对账行。

只读：不写 data/annotations/，不写 data/pdb/，不跑管线。

批量入口（#108）：
    python3 tools/naming/suggest.py --top 10 --json
    python3 tools/naming/suggest.py --top 10 --json --out data/status/naming_batch_20261130.json
对 data/annotations/structs/*.json 全量逐类跑同一套判定，输出「占位成员数 /
B 级候选数 / 缺证数 / in_pdb / pdb 三态」与按 `B 候选数 ÷ 占位字节` 的排名。
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ANNO_DIR = os.path.join(ROOT, 'data', 'annotations', 'structs')
PDB_PATH = os.path.join(ROOT, 'data', 'pdb', 'pdb_v2_export.json')
CONSISTENCY_PATH = os.path.join(ROOT, 'data', 'status', 'pdb_annotation_consistency_20261129.json')

# 占位成员命名形态：#104 定稿 core + m_todo_/_todo_（历史已出现的占位形态）。
PLACEHOLDER_RE = re.compile(r'^(m_unk_|m_nTodo_|m_todo_|m_nPlaceholder|_unk_|unk_)|_todo_', re.I)
PRIM_WIDTH = {
    'char': 1, 'unsigned char': 1, 'signed char': 1, 'bool': 1, '__int8': 1,
    'short': 2, 'unsigned short': 2, '__int16': 2, 'wchar_t': 2,
    'int': 4, 'unsigned int': 4, 'long': 4, 'unsigned long': 4, 'float': 4, '__int32': 4,
    'double': 8, '__int64': 8, 'long long': 8, 'unsigned long long': 8,
}

_PDB_INDEX = None


def width_of_type(text):
    """从注解/PDB 的类型文本估算宽度（字节）；无法估算返回 None。"""
    if not text:
        return None
    t = text.strip()
    m = re.search(r'\[\s*(\d+)\s*\]\s*$', t)
    if m:
        base = t[:m.start()].strip()
        elem = width_of_type(base)
        return int(m.group(1)) * elem if elem else None
    if t.endswith('*') or t.endswith('&'):
        return 4
    if t in PRIM_WIDTH:
        return PRIM_WIDTH[t]
    return None


TYPE_ALIASES = {
    'uint': 'unsigned int', 'unsigned': 'unsigned int', 'dword': 'unsigned int',
    'ulong': 'unsigned int', 'ulong32': 'unsigned int', 'uint32': 'unsigned int',
    'int32': 'int', 'long': 'int', 'long32': 'int', 'boolean': 'bool', 'byte': 'unsigned char',
    'word': 'unsigned short', 'ushort': 'unsigned short', 'lpvoid': 'void *',
}


def canon_type(text):
    """把类型文本归一到 (is_ptr, base) 便于比较；无法解析返回 None。"""
    if not isinstance(text, str) or not text.strip():
        return None
    t = text.strip()
    while t.startswith('const ') or t.startswith('struct ') or t.startswith('class '):
        t = t.split(None, 1)[1].strip()
    is_ptr = t.endswith('*') or t.endswith('&')
    if is_ptr:
        t = t[:-1].strip()
    t = ' '.join(t.lower().split())
    t = TYPE_ALIASES.get(t, t)
    return (is_ptr, t)


def type_match(anno_type, pdb_type):
    """三值：True=一致 / False=不同 / None=不可比。"""
    a = canon_type(anno_type)
    b = canon_type(pdb_type)
    if a is None or b is None:
        return None
    return a == b


def norm_type_106(text):
    """与 #106 终局对账脚本同口径的类型归一（用于逐类三态对账）。"""
    if not isinstance(text, str):
        return '?'
    t = text.lower()
    t = re.sub(r'\b(const|struct|class|enum|volatile)\b', ' ', t)
    t = re.sub(r'[_\s]+', ' ', t).strip()
    t = re.sub(r'\bunsigned long\b', 'unsigned int', t)
    t = re.sub(r'\b(dword|uint|unsigned)\b', 'unsigned int', t)
    return t.replace('unsigned int int', 'unsigned int')


def recon_by_name(am, pm):
    """#106 口径的逐类对账：先按成员名对齐，再判增/删/挪位/类型变。"""
    amap = {m['offset']: m for m in am}
    pmap = {m['offset']: m for m in pm if not m['static']}
    an = {m['name']: k for k, m in amap.items() if m.get('name')}
    pn = {m['name']: k for k, m in pmap.items() if m.get('name')}
    add = [k for k in an if k not in pn]
    dele = [k for k in pn if k not in an]
    mov = [k for k in an if k in pn and an[k] != pn[k]]
    typ = []
    for k in an:
        if k in pn and an[k] == pn[k]:
            at = norm_type_106(amap[an[k]].get('type'))
            pt = norm_type_106(pmap[pn[k]].get('type'))
            if at != pt:
                typ.append(k)
    counts = {'type': len(typ), 'move': len(mov), 'delete': len(dele), 'add': len(add)}
    diffs = [k for k, v in (('类型变', counts['type']), ('挪位', counts['move']),
                            ('删字段', counts['delete']), ('增字段', counts['add'])) if v]
    return {'status': '不一致' if sum(counts.values()) else '一致', 'diff_types': diffs,
            'counts': counts}


def load_anno(cls):
    path = os.path.join(ANNO_DIR, cls + '.json')
    if not os.path.exists(path):
        return None, path
    with open(path, encoding='utf-8') as f:
        return json.load(f), path


def pdb_class_index():
    """一次性建 PDB 类名索引：name -> 成员最多的定义记录（跳过空成员的前向声明）；
    同时保留全部类名（含 0 成员记录），用于 PDB不覆盖 判定。"""
    global _PDB_INDEX, _PDB_NAMES_ALL, _PDB_FIRST
    if _PDB_INDEX is None:
        with open(PDB_PATH, encoding='utf-8') as f:
            pdb = json.load(f)
        idx = {}
        first = {}
        names_all = set()
        for rec in pdb.get('classes', []):
            if rec.get('fwdref'):
                continue
            name = rec.get('name')
            names_all.add(name)
            first.setdefault(name, rec)
            members = rec.get('data_members') or []
            if not members:
                continue
            prev = idx.get(name)
            if prev is None or len(members) > len(prev.get('data_members') or []):
                idx[name] = rec
        _PDB_INDEX = idx
        _PDB_NAMES_ALL = names_all
        _PDB_FIRST = first
    return _PDB_INDEX


def pdb_names_all():
    pdb_class_index()
    return _PDB_NAMES_ALL


def load_pdb_class_106(cls):
    """#106 口径的类记录：非 fwdref 记录里的第一条（同名重复时 #106 用 setdefault）。"""
    pdb_class_index()
    return _PDB_FIRST.get(cls)


def load_pdb_class(cls):
    return pdb_class_index().get(cls)


def type_text(t):
    if isinstance(t, str):
        return t
    if isinstance(t, dict):
        for k in ('type', 'name'):
            if isinstance(t.get(k), str):
                return t[k]
        try:
            return json.dumps(t, ensure_ascii=False)
        except Exception:
            return None
    return None


def anno_members(doc):
    km = doc.get('known_members') or {}
    out = []
    if isinstance(km, dict):
        for off, m in km.items():
            try:
                offn = int(str(off), 0)
            except ValueError:
                continue
            out.append({'offset': offn, 'name': m.get('name'), 'type': type_text(m.get('type')),
                        'evidence_level': m.get('evidence_level'), 'source': m.get('source')})
    elif isinstance(km, list):
        for m in km:
            if 'offset' in m:
                out.append({'offset': int(str(m['offset']), 0), 'name': m.get('name'),
                            'type': type_text(m.get('type')), 'evidence_level': m.get('evidence_level'),
                            'source': m.get('source')})
    out.sort(key=lambda x: x['offset'])
    return out


def pdb_members(rec):
    out = []
    for m in (rec.get('data_members') or []):
        try:
            off = int(str(m.get('offset')), 0)
        except (TypeError, ValueError):
            continue
        out.append({'offset': off, 'name': m.get('name'), 'type': m.get('type'),
                    'size': m.get('size'), 'static': m.get('static', False)})
    out.sort(key=lambda x: x['offset'])
    return out


def build_suggestion(cls):
    """单类候选与对账结果（纯函数，不打印）。返回 (out, error)。"""
    doc, anno_path = load_anno(cls)
    if doc is None:
        return None, 'annotation class not found: %s' % anno_path
    pdb_rec = load_pdb_class(cls)
    am = anno_members(doc)
    pm = pdb_members(pdb_rec) if pdb_rec else []
    in_pdb = pdb_rec is not None

    by_off = {}
    for m in pm:
        by_off.setdefault(m['offset'], []).append(m)
    rows = []
    for i, a in enumerate(am):
        same = by_off.get(a['offset'], [])
        cand = same[0] if same else None
        seq = pm[i] if i < len(pm) else None
        clues = []
        if cand:
            clues.append('同偏移')
        if seq and (not cand or seq['offset'] != a['offset']):
            clues.append('序号')
        aw = width_of_type(a['type'])
        pw = None
        if cand is not None:
            sz = cand['size']
            pw = sz if isinstance(sz, int) and sz > 0 else width_of_type(cand['type'])
        if same:
            width_match = (aw is not None and pw is not None and aw == pw)
        elif seq:
            width_match = (aw is not None and seq['size'] == aw)
        else:
            width_match = None
        ptxt = cand['type'] if cand else (seq['type'] if seq else None)
        teq = type_match(a['type'], ptxt) if cand else None

        if not in_pdb:
            level = '缺证'
            reason = 'PDB 不含该类，候选名不可得'
        elif cand and teq is False:
            level = '缺证'
            reason = '同偏移但类型不同（注解 %s / PDB %s），不得定 B' % (a['type'], ptxt)
        elif cand and width_match is False:
            level = '缺证'
            if aw is None and pw is None:
                reason = '同偏移但两侧宽度都不可比，需二进制取证'
            else:
                reason = '同偏移但宽度不一致（注解 %s / PDB %s）' % (aw, pw)
        elif cand and width_match:
            level = 'B' if PLACEHOLDER_RE.match(a['name'] or '') else 'B(待核)'
            reason = '同偏移、类型一致、宽度一致；B 级需写 name_note'
            if teq is None:
                reason = '同偏移且宽度一致，但类型不可比（注解 %s / PDB %s），需二进制取证' % (a['type'], ptxt)
                level = '缺证'
        elif cand:
            level = '缺证'
            reason = '同偏移但宽度不可比，需二进制取证'
        elif seq and width_match:
            level = '缺证'
            reason = '仅序号对齐（无同偏移），需二进制取证'
        else:
            level = '缺证'
            reason = '无 PDB 对应成员'
        rows.append({
            'offset': '0x%x' % a['offset'],
            'current_name': a['name'],
            'pdb_name': cand['name'] if cand else None,
            'mangled': '-',
            'clues': '+'.join(clues) if clues else '-',
            'anno_type': a['type'],
            'pdb_type': ptxt,
            'type_match': teq,
            'evidence_va_insn': '-',
            'width_annotation': aw,
            'width_pdb': pw,
            'width_match': width_match,
            'suggest_level': level,
            'reason': reason,
            'name_note_template': ('B 级证据链：偏移 0x%x 同偏移命中 PDB 成员 %s；类型 注解=%s / PDB=%s；'
                                   '宽度 注解=%s / PDB=%s；形态与语义推断：<写形态与用途>；仍需补：<VA+指令原文>' % (
                                       a['offset'], cand['name'], a['type'], ptxt, aw, pw)) if level.startswith('B') and cand else None,
        })

    # 终局对账行（#106 口径：按成员名对齐，PDB不覆盖=PDB 无该类名记录）
    rec106 = load_pdb_class_106(cls)
    if rec106 is None:
        recon = {'status': 'PDB不覆盖', 'diff_types': [], 'counts': {}}
    else:
        recon = recon_by_name(am, pdb_members(rec106))
    # #135/#158：接入 decomp 上下文聚合（只读；失败不阻断 PDB 主判定）。
    # SUGGEST_NO_CONTEXT=1 时跳过该块，用于「改前/改后」同二进制对比。
    context_summary = None
    if os.environ.get('SUGGEST_NO_CONTEXT') != '1':
        try:
            import context_census as CC
            ctx = CC.context_for_class(cls)
            for a, r in zip(am, rows):
                ent = ctx.get(a['name']) or {}
                fns = ent.get('functions') or []
                r['context_tier'] = CC.context_tier(ent.get('ops') or ())
                r['context_functions'] = len(fns)
                r['context_ops'] = list(ent.get('ops') or ())
                r['context_hint'] = CC.candidate_hint(r['context_tier'], ent.get('ops') or (),
                                                      ent.get('lines') or ())
                r['context_evidence_ptr'] = ('%s:%d' % (fns[0], 1)) if fns else None
                # #158：把分档结果真正用于候选优先级（只改候选等级，不定名）
                r['candidate_grade'] = CC.grade_candidate(len(fns), r['context_tier'])
                if not fns:
                    attr = CC.attribution_for(cls, a['offset'])
                    r['offset_attribution'] = attr
                    own = int(attr.get('own_class_hits') or 0)
                    hits = int(attr.get('hits') or 0)
                    r['binary_own_class_hits'] = own
                    r['binary_other_class_hits'] = hits - own
                    r['binary_note'] = ('二进制同偏移有本类访问 %d 处，与 decomp 无入口不矛盾' % own
                                        if own else '二进制同偏移亦无本类访问')
                # no_access：decomp 0 入口，不得再给 B 级候选名（pdb_name 只留参考）
                if r['candidate_grade'] == 'no_access' and r['suggest_level'] in ('B', 'B(待核)'):
                    r['suggest_level'] = '缺证'
                    r['pdb_name_reference_only'] = True
                    r['name_note_template'] = None
                    r['reason'] = (r['reason'] or '') + '；decomp 无访问入口（0 函数），不作为 B 级候选'
                # 单访问：最高只到 B(待核)，并把访问点数写进 reason
                elif r['candidate_grade'] == 'single_access_low_confidence':
                    if r['suggest_level'] == 'B':
                        r['suggest_level'] = 'B(待核)'
                    r['reason'] = (r['reason'] or '') + '；仅 1 个访问点，需补第二证据'
            context_summary = CC.summarize_grades(rows)
        except Exception as e:  # 只读旁路，不得让上下文失败拖垮 PDB 主判定
            for r in rows:
                r['context_error'] = '%s: %s' % (type(e).__name__, e)

    out = {'class': cls, 'in_pdb': in_pdb, 'annotation_path': os.path.relpath(anno_path, ROOT),
           'binary_size_annotation': doc.get('binary_size'),
           'binary_size_pdb': pdb_rec.get('size') if pdb_rec else None,
           'members': rows, 'reconciliation': recon,
           'context_summary': context_summary}
    return out, None


def print_suggestion(out):
    print('class: %s | in_pdb=%s | annotation_binary_size=%s | pdb_size=%s'
          % (out['class'], out['in_pdb'], out['binary_size_annotation'], out['binary_size_pdb']))
    print('%-8s %-24s %-22s %-7s %-12s %-20s %-20s %-5s %-7s %-8s %-6s %s'
          % ('offset', 'current', 'pdb_candidate', 'mangled', 'clues', 'anno_type', 'pdb_type',
             'type_eq', 'width', 'level', 'evid', 'reason'))
    for r in out['members']:
        w = '%s/%s' % ('-' if r['width_annotation'] is None else r['width_annotation'],
                       '-' if r['width_pdb'] is None else r['width_pdb'])
        teq = {True: '是', False: '否', None: '?'}[r['type_match']]
        print('%-8s %-24s %-22s %-7s %-12s %-20s %-20s %-5s %-7s %-8s %-6s %s' % (
            r['offset'], (r['current_name'] or '')[:24], (r['pdb_name'] or '-')[:22], r['mangled'],
            r['clues'], (r['anno_type'] or '-')[:20], (r['pdb_type'] or '-')[:20],
            teq, w, r['suggest_level'], r['evidence_va_insn'], r['reason']))
    print('reconciliation: %s %s' % (out['reconciliation']['status'],
                                     ','.join(out['reconciliation']['diff_types']) or '-'))


def suggest(cls, as_json=False):
    out, err = build_suggestion(cls)
    if err:
        print('error: %s' % err, file=sys.stderr)
        return 2
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print_suggestion(out)
    return 0


def load_consistency_states(path=CONSISTENCY_PATH):
    """#106 终局对账的类状态（权威三态）；缺失时返回 {}。"""
    if not os.path.exists(path):
        return {}, None
    with open(path, encoding='utf-8') as f:
        doc = json.load(f)
    states = {}
    for c in doc.get('classes') or []:
        states[c.get('cls')] = c.get('state')
    return states, doc.get('generated_at')


def class_stats(out):
    """单类统计：占位成员数/字节、B 级候选、缺证、in_pdb。"""
    rows = out['members']
    ph = [r for r in rows if PLACEHOLDER_RE.match(r['current_name'] or '')]
    ph_bytes = 0
    ph_width_unknown = 0
    for r in ph:
        w = r['width_annotation']
        if isinstance(w, int):
            ph_bytes += w
        else:
            ph_width_unknown += 1
    b = sum(1 for r in rows if r['suggest_level'] == 'B')
    b_pending = sum(1 for r in rows if r['suggest_level'] == 'B(待核)')
    missing = sum(1 for r in rows if r['suggest_level'] == '缺证')
    leads = sum(1 for r in ph if r['pdb_name'])
    return {
        'members_total': len(rows),
        'placeholder_members': len(ph),
        'placeholder_bytes': ph_bytes,
        'placeholder_width_unknown': ph_width_unknown,
        'placeholder_leads': leads,
        'b_candidates': b,
        'b_pending_non_placeholder': b_pending,
        'missing_evidence': missing,
        'in_pdb': out['in_pdb'],
        'pdb_size': out['binary_size_pdb'],
        'annotation_size': out['binary_size_annotation'],
        'tool_recon_status': out['reconciliation']['status'],
        'tool_recon_diff_types': out['reconciliation']['diff_types'],
    }


def batch(top_n=10, keep_members=True):
    """全库批跑：928 个注解类逐类统计 + top-N 排名 + 与 #106 三态对账。"""
    states, consistency_generated = load_consistency_states()
    classes = []
    errors = []
    for path in sorted(glob.glob(os.path.join(ANNO_DIR, '*.json'))):
        cls = os.path.basename(path)[:-5]
        out, err = build_suggestion(cls)
        if err:
            errors.append({'class': cls, 'error': err})
            continue
        st = class_stats(out)
        st['class'] = cls
        st['pdb_state_106'] = states.get(cls)
        st['members'] = out['members'] if (keep_members and st['placeholder_members'] > 0) else None
        classes.append(st)

    for c in classes:
        c['not_in_pdb_106'] = (c.get('pdb_state_106') == 'PDB不覆盖')

    mismatches = [{'class': c['class'], 'tool_recon_status': c['tool_recon_status'],
                   'pdb_state_106': c['pdb_state_106'],
                   'tool_in_pdb': c['in_pdb']}
                  for c in classes if c.get('pdb_state_106') and c['tool_recon_status'] != c['pdb_state_106']]
    mismatch_pairs = {}
    for m in mismatches:
        k = '%s->%s' % (m['tool_recon_status'], m['pdb_state_106'])
        mismatch_pairs[k] = mismatch_pairs.get(k, 0) + 1

    ph_classes = [c for c in classes if c['placeholder_members'] > 0]
    strict_total = sum(c['b_candidates'] for c in classes)
    ranking_effective = 'b_per_byte' if strict_total > 0 else 'lead_per_byte'
    ranked_b = sorted(ph_classes, key=lambda c: (-(c['b_candidates'] / c['placeholder_bytes']
                                                  if c['placeholder_bytes'] else -1), -c['b_candidates'], -c['placeholder_members']))
    for i, c in enumerate(ranked_b, 1):
        c['rank_by_b_per_byte'] = i
        c['b_per_100b'] = round(100.0 * c['b_candidates'] / c['placeholder_bytes'], 3) if c['placeholder_bytes'] else None
    ranked_lead = sorted(ph_classes, key=lambda c: (-(c['placeholder_leads'] / c['placeholder_bytes']
                                                     if c['placeholder_bytes'] else -1), -c['placeholder_leads'], -c['placeholder_members']))
    for i, c in enumerate(ranked_lead, 1):
        c['rank_by_lead_per_byte'] = i
        c['lead_per_100b'] = round(100.0 * c['placeholder_leads'] / c['placeholder_bytes'], 3) if c['placeholder_bytes'] else None
    ranked = ranked_b if ranking_effective == 'b_per_byte' else ranked_lead
    for i, c in enumerate(ranked, 1):
        c['rank_effective'] = i

    top = ranked[:top_n]
    top_by_placeholder = sorted(ph_classes, key=lambda c: (-c['placeholder_members'], -c['placeholder_bytes']))[:top_n]
    return {
        'schema': 'naming-batch/v1',
        'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        'tool': 'tools/naming/suggest.py',
        'placeholder_definition': PLACEHOLDER_RE.pattern,
        'consistency_source': os.path.relpath(CONSISTENCY_PATH, ROOT) if os.path.exists(CONSISTENCY_PATH) else None,
        'consistency_generated_at': consistency_generated,
        'meta': {
            'annotation_classes_total': len(classes),
            'errors': len(errors),
            'classes_with_placeholders': len(ph_classes),
            'placeholder_members_total': sum(c['placeholder_members'] for c in classes),
            'placeholder_bytes_total': sum(c['placeholder_bytes'] for c in classes),
            'b_candidates_total': sum(c['b_candidates'] for c in classes),
            'placeholder_leads_total': sum(c['placeholder_leads'] for c in classes),
            'missing_evidence_total': sum(c['missing_evidence'] for c in classes),
            'b_pending_non_placeholder_total': sum(c['b_pending_non_placeholder'] for c in classes),
            'not_in_pdb_classes_tool': sum(1 for c in classes if not c['in_pdb']),
            'not_in_pdb_classes_106': sum(1 for c in classes if c.get('pdb_state_106') == 'PDB不覆盖'),
            'recon_mismatch_count': len(mismatches),
            'recon_mismatch_pairs': mismatch_pairs,
            'recon_authority': 'pdb_state_106（#106 终局对账）优先；tool_recon_status 为工具现算口径',
            'ranking_metric': 'b_candidates / placeholder_bytes（占位字节=占位成员注解宽度之和）',
            'ranking_effective': ranking_effective,
            'ranking_degenerate_note': ('全库严格 B 候选为 0 ⇒ 主公式退化为全 0，改用 placeholder_leads/placeholder_bytes 做同族次级排序；不改变 B 判定' if strict_total == 0 else '主公式有效'),
        },
        'top_n': top_n,
        'top': top,
        'top_by_placeholder': top_by_placeholder,
        'recon_mismatches': mismatches,
        'errors_detail': errors,
        'classes': classes,
    }


def batch_json(top_n=10, out_path=None):
    data = batch(top_n=top_n)
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if out_path:
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(text + '\n')
    return data


def print_batch(data):
    m = data['meta']
    print('classes=%d errors=%d placeholder_classes=%d placeholders=%d placeholder_bytes=%d '
          'B=%d missing=%d not_in_pdb=%d recon_mismatch=%d' % (
              m['annotation_classes_total'], m['errors'], m['classes_with_placeholders'],
              m['placeholder_members_total'], m['placeholder_bytes_total'],
              m['b_candidates_total'], m['missing_evidence_total'],
              m['not_in_pdb_classes'], m['recon_mismatch_count']))
    print('%-3s %-26s %8s %6s %10s %4s %6s %9s %10s %5s' % (
        '#', 'class', 'ph_mem', 'ph_B', 'ph_bytes', 'B', 'miss', 'B/100B', 'pdb_state', 'inpdb'))
    for c in data['top']:
        print('%-3d %-26s %8d %6d %10d %4d %6d %9s %10s %5s' % (
            c.get('rank_by_b_per_byte', 0), c['class'], c['placeholder_members'],
            c['b_candidates'], c['placeholder_bytes'], c['b_candidates'], c['missing_evidence'],
            ('%.3f' % c['b_per_100b']) if c['b_per_100b'] is not None else '-',
            c.get('pdb_state_106') or '-', c['in_pdb']))


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='suggest.py',
        description='语义定名候选生成器（只读）：单类候选或全库批量排名（#108）。',
        epilog='示例：python3 tools/naming/suggest.py --class UIStatic；'
               'python3 tools/naming/suggest.py --top 10 --json --out data/status/naming_batch_20261130.json')
    ap.add_argument('--class', dest='cls', help='注解类名（data/annotations/structs/<Cls>.json）')
    ap.add_argument('--json', action='store_true', help='输出机器可读 JSON')
    ap.add_argument('--verify', action='store_true', help='打印 A 级取证所需二进制证据项（只读，不写文件）')
    ap.add_argument('--top', type=int, default=None,
                    help='全库批跑并输出前 N 个「B 候选数/占位字节」占位类（默认不开启批量）')
    ap.add_argument('--out', default=None, help='批量 JSON 落盘路径（配合 --top）')
    args = ap.parse_args(argv)
    if args.verify:
        print('A 级取证项（对 PAL3.exe，逐条给 VA 与指令原文）：')
        print('1. 访问形态：mov/lea 含 [reg+<offset>]，记录所在函数 VA 与完整指令；')
        print('2. 宽度闭合：4 字节指针 / 数组元素步进乘数 / 嵌套结构 sizeof；')
        print('3. 访问者方法：调用者 VA、被调用者 VA、成员访问点三者能讲通；')
        print('4. 反证排除：同偏移无第二种类型写入（位型/别名）。')
        print('缺任一项 → 定级 B 或缺证，不得写 A。')
        return 0
    if args.top is not None:
        data = batch_json(top_n=args.top, out_path=args.out)
        if args.json:
            print(json.dumps(data, ensure_ascii=False, indent=1))
        else:
            print_batch(data)
        return 0
    if not args.cls:
        ap.error('--class 必填（除非使用 --verify / --top）')
    return suggest(args.cls, as_json=args.json)


if __name__ == '__main__':
    sys.exit(main())
