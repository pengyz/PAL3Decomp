#!/usr/bin/env python3
"""#586 census: virtual declarations in generated headers without a definition.

Population (documented in docs/audit/2026-12-08-virtual-decl-no-def.md):
  declaration = `virtual ... name(...);` inside a generated `pal3/src/**/*.h`
                class body, multi-line joined, comments stripped, deduped by
                (class, method). Pure virtual / import / adjustor names are kept
                and classified later.
  definition  = `Class::name(` found in `pal3/src/**/*.cpp` (text scan).
  gap         = declaration with no definition, deduped by (class,method).
No annotation/tree writes; output JSON only.
"""
import glob, json, os, re, collections, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(p):
    return open(p, errors='ignore').read()

def strip_comments(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//.*', '', s)

def header_decls():
    out = {}
    src_root = os.environ.get('PAL3_SRC_ROOT', os.path.join(ROOT, 'pal3/src'))
    for p in glob.glob(os.path.join(src_root, '**/*.h'), recursive=True):
        lines = strip_comments(read(p)).splitlines()
        depth = 0
        stack = []  # (class_name, body_depth)
        pending = None
        buf = ''
        start = 0
        for i, ln in enumerate(lines, 1):
            m = re.match(r'\s*(?:class|struct)\s+(\w+)', ln)
            if m and ';' not in ln:
                pending = m.group(1)
            # open braces (class body or member body)
            for _ in range(ln.count('{')):
                depth += 1
                if pending:
                    stack.append((pending, depth))
                    pending = None
            if buf:
                buf += ' ' + ln.strip()
            elif re.match(r'\s*virtual\b', ln):
                buf = ln.strip()
                start = i
            if buf and ';' in buf:
                seg = buf.split(';')[0]
                nm = re.search(r'([~A-Za-z_]\w*)\s*\(', seg)
                if nm and stack:
                    rel = os.path.relpath(p, src_root)
                    out.setdefault((stack[-1][0], nm.group(1)),
                                   {'file': 'pal3/src/' + rel, 'line': start})
                buf = ''
            for _ in range(ln.count('}')):
                if stack and stack[-1][1] == depth:
                    stack.pop()
                depth -= 1
    return out

def cpp_defs():
    out = set()
    src_root = os.environ.get('PAL3_SRC_ROOT', os.path.join(ROOT, 'pal3/src'))
    for p in glob.glob(os.path.join(src_root, '**/*.cpp'), recursive=True):
        s = strip_comments(read(p))
        for cls, nm in re.findall(r'\b(\w+)::(~?\w+)\s*\(', s):
            out.add((cls, nm))
    return out


def disasm_insns():
    out = {}
    p = os.path.join(ROOT, 'data/status/_disasm_cache.txt')
    if not os.path.exists(p):
        return out
    for ln in open(p, errors='ignore'):
        m = re.match(r'\s*([0-9A-Fa-f]+):\s*([0-9A-Fa-f ]+?)\s{2,}(.*)', ln.rstrip())
        if not m:
            continue
        a = '0x' + m.group(1).lower().zfill(8)
        if a not in out:
            out[a] = (re.sub(r'\s', '', m.group(2)).lower(), m.group(3).strip())
    return out

def norm_sym(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())

def main():
    decls = header_decls(); defs = cpp_defs()
    gaps = [(c, n, decls[(c, n)]) for (c, n) in decls if (c, n) not in defs]
    d = json.load(open(os.path.join(ROOT, 'asm/pal3/ida_structs.json')))
    amap = {}; vmap = {}
    for c, v in d.items():
        if not isinstance(v, dict):
            continue
        for a, m in (v.get('methods') or {}).items():
            if isinstance(m, dict) and m.get('name'):
                amap.setdefault((c, m['name']), a)
        for t in v.get('vtables') or []:
            if not isinstance(t, dict):
                continue
            for i, s in enumerate(t.get('slots') or []):
                if isinstance(s, dict) and s.get('name'):
                    vmap.setdefault((c, s['name']), (t.get('addr'), i, s.get('addr')))
    addr_owners = collections.defaultdict(set)
    for (cc, nn), aa in amap.items():
        addr_owners[aa].add(cc)
    fi = {r['va'].lower(): r for r in json.load(open(os.path.join(ROOT, 'asm/pal3/function_identity.json')))['rows']}
    dec = {}
    for p in glob.glob(os.path.join(ROOT, 'asm/pal3/decomp/*.json')):
        try:
            a = json.load(open(p)).get('address', '').lower()
        except Exception:
            continue
        if a:
            dec[a] = os.path.relpath(p, ROOT)
    probe = json.load(open(os.path.join(ROOT, 'data/status/probe_census.json')))
    units = {}
    for r in probe['s2']['results']:
        units[os.path.basename(r['unit'])] = (r['unit'], r['status'])
    ins = disasm_insns()
    lc = json.load(open(os.path.join(ROOT, 'data/status/link_census.json')))
    cur_unres = set(lc.get('unresolved') or {})
    bmap = {}
    bp = os.path.join(ROOT, 'data/status/link_unresolved_buckets_20261208.json')
    if os.path.exists(bp):
        for r in json.load(open(bp)).get('rows', []):
            sym = r.get('symbol', '')
            if sym in cur_unres and r.get('bucket') in ('B1_emit_missing', 'B2_annotation_missing'):
                bmap[norm_sym(sym)] = r
    rows = []; cnt = collections.Counter(); per = collections.defaultdict(collections.Counter)
    hits = 0
    hit_symbols = set()
    addr_shared = collections.Counter()
    for cc, nn, _src in gaps:
        aa = amap.get((cc, nn))
        if aa:
            addr_shared[aa] += 1

    for c, n, src in gaps:
        a = amap.get((c, n))
        vt = vmap.get((c, n))
        # Generated stub names carry their slot index: _import_2/_purevi_0/_adjustor_17.
        if not a and not vt:
            sm = re.search(r'_(?:import|purevi|adjustor)_(\d+)$', n)
            if sm:
                idx = int(sm.group(1))
                for t in (d.get(c) or {}).get('vtables') or []:
                    slots = (t or {}).get('slots') or []
                    if idx < len(slots) and isinstance(slots[idx], dict):
                        vt = (t.get('addr'), idx, slots[idx].get('addr'))
                        break
        sa = (vt[2] if vt else None)
        evidence = None
        if a:
            evidence = 'annotation methods[%s].name=%s' % (a, n)
        elif vt:
            evidence = 'vtable %s slot %d value=%s' % (vt[0], vt[1], vt[2])
        else:
            evidence = 'header %s:%d (no IDA method/slot hit)' % (src['file'], src['line'])
        unit = os.path.basename(src['file']).rsplit('.', 1)[0] + '.cpp'
        ustatus = units.get(unit)
        ea = (a or '').lower()          # only direct annotation address is independent evidence
        sa_l = (sa or '').lower()
        by, it = ins.get(ea, (None, None))
        symhit = None
        cn, mn = norm_sym(c), norm_sym(n)
        for k, r in bmap.items():
            if cn in k and mn in k and norm_sym(r.get('fn', '')).endswith(mn):
                symhit = r; break
        if symhit and symhit.get('symbol') not in hit_symbols:
            hit_symbols.add(symhit.get('symbol'))
            hits += 1
        size = 0
        if ea:
            size = ((fi.get(ea) or {}).get('size') or 0)
            try:
                size = int(size)
            except Exception:
                size = 0
        icount = 0
        shared_with = None
        if ea and size:
            lo = int(ea, 16); hi = lo + size
            icount = sum(1 for k in ins if lo <= int(k, 16) < hi)
        # Lead's strict rule: `a` needs a direct address, >=5 instructions,
        # and an address not shared by another declaration. Slot-only rows are c.
        if it and (it.startswith('jmp DWORD PTR ds:') or (by or '').startswith('ff25')):
            cat = 'c'; a_kind = None; c_subkind = 'iat_import_jump'
            reason = 'IAT jump thunk (no body)'
        elif sa_l in ('0x00408bd0', '0x004af760') or ea in ('0x00408bd0', '0x004af760'):
            cat = 'c'; a_kind = None; c_subkind = 'empty_stub'
            reason = 'shared empty stub/ret (no body)'
        elif it and re.match(r'sub\s+ecx\s*,', it):
            cat = 'c'; a_kind = None; c_subkind = 'this_adjust_entry'
            reason = 'this-adjustor entry (no body)'
        elif n.startswith('_purevi_') or ea == '0x0055434f' or sa_l == '0x0055434f':
            cat = 'c'; a_kind = None; c_subkind = 'purecall'
            reason = 'purecall slot'
        elif n.startswith('_import_'):
            cat = 'c'; a_kind = None; c_subkind = 'iat_import_jump'
            reason = 'import thunk (no body)'
        elif ea and len(addr_owners.get(ea, set())) > 1:
            cat = 'c'; a_kind = None; c_subkind = 'cross_class_shared'
            shared_with = ', '.join(sorted(addr_owners[ea] - {c}))
            reason = 'same address has multiple annotation owners (%s); not an independent body' % shared_with
        elif ea and icount >= 5:
            cat = 'a'; a_kind = 'independent_body'; c_subkind = None
            reason = 'direct address has independent body (%d instructions) but source definition absent' % icount
        elif ea:
            cat = 'c'; a_kind = None; c_subkind = 'no_body'
            reason = 'direct address body <5 instructions or shared with another declaration'
        elif sa_l:
            cat = 'c'; a_kind = None
            c_subkind = 'shared_impl' if addr_shared.get(sa_l, 0) > 1 else 'no_direct_address'
            reason = 'slot-only address (shared base impl or unowned); no independent direct body'
        else:
            cat = 'c'; a_kind = None; c_subkind = 'decl_only'
            reason = 'no IDA body hit; declaration-only'
        if cat == 'a' and ustatus and ustatus[1] == 'fail':
            cat = 'b'
            reason = 'independent body; owner unit %s status=fail' % ustatus[0]
        cnt[cat] += 1; per[c][cat] += 1
        rows.append({'class': c, 'method': n, 'address': a, 'vtable_addr': vt[0] if vt else None,
                     'slot': vt[1] if vt else None, 'slot_addr': sa, 'owner_unit': ustatus[0] if ustatus else None,
                     'unit_status': ustatus[1] if ustatus else None, 'category': cat, 'a_kind': a_kind,
                     'c_subkind': c_subkind, 'reason': reason, 'decl_file': src['file'], 'decl_line': src['line'],
                     'evidence': evidence, 'unresolved_bucket': symhit['bucket'] if symhit else None,
                     'shared_with': shared_with})
    out = {'schema': 'virtual-decl-no-def/v1', 'generated_at': datetime.datetime.now().isoformat(timespec='seconds'),
           'method': 'header virtual declarations (multiline, comments stripped, deduped) minus cpp Class::name definitions',
           'three_numbers': {'declarations': len(decls), 'declarations_with_definition': len(defs),
                             'declared_no_definition': len(rows)},
           'classes': len(per), 'counts': dict(cnt),
           'probe_snapshot': {'generated_at': probe.get('generated_at'), 'ok': probe['s2']['ok'], 'fail': probe['s2']['fail_own']},
           'link_snapshot': {'generated_at': lc.get('generated_at'), 'unresolved': len(cur_unres)},
           'unresolved_intersection': {'total': len(cur_unres), 'hits': hits,
               'buckets': dict(collections.Counter(r['unresolved_bucket'] for r in rows if r.get('unresolved_bucket')))},
           'rows': rows}
    json.dump(out, open(os.path.join(ROOT, 'data/status/virtual_decl_no_def.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({'three_numbers': out['three_numbers'], 'classes': len(per), 'counts': dict(cnt)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
