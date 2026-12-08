#!/usr/bin/env python3
"""Audit plan-layer declaration_only decisions (entity_decisions + external_exclusions).

Read-only. Reconstructs the 147-row population, reads the first instructions at
each VA from data/status/_disasm_cache.txt, and classifies A/B/C:
  A = legitimate exclusion (compiler product / thunk / IAT jump / CRT / no body)
  B = likely over-excluded real function whose symbol is still unresolved
  C = ambiguous / real body but no matching unresolved symbol
"""
import json, re, collections, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLAN = ROOT / "data/annotations/decompile_plan"
OUT = ROOT / "data/status/declaration_only_audit.json"

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

def norm_va(v):
    return "0x%08x" % int(str(v), 16)

# 1. population: 109 entity_decisions + 38 external_exclusions with reason declaration_only
ent = load(PLAN / "entity_decisions.json")
ext = load(PLAN / "external_exclusions.json")
rows = []
for src, recs in (("entity_decisions", ent), ("external_exclusions", ext)):
    for r in recs:
        if r.get("reason") == "declaration_only":
            x = dict(r); x["_source"] = src; rows.append(x)

# 2. annotation lookup: class/method entry named by provenance
methods_by_key = {}
for p in (ROOT / "data/annotations/structs").glob("*.json"):
    d = load(p); cls = d.get("name") or p.stem
    ms = d.get("methods")
    if isinstance(ms, dict):
        for va, m in ms.items():
            try: k = norm_va(va)
            except Exception: continue
            if isinstance(m, dict):
                methods_by_key[(cls, k)] = m

funcs = load(ROOT / "data/annotations/functions.json")
# 3. disasm cache
cache = {}
for line in (ROOT / "data/status/_disasm_cache.txt").read_text(errors="replace").splitlines():
    m = re.match(r"\s*([0-9A-Fa-f]{6,8}):\s*([0-9A-Fa-f ]+?)\s{2,}(.*)$", line)
    if m:
        cache[int(m.group(1), 16)] = (m.group(2).strip(), m.group(3).strip())
addrs = sorted(cache)

def insns_at(va, n=8):
    try: a = int(va, 16)
    except Exception: return []
    if a not in cache: return []
    i = addrs.index(a); out = []
    for x in addrs[i:i+n]:
        if x - a > 64: break
        out.append((x, cache[x][0], cache[x][1]))
    return out

def body_kind(ins):
    if not ins: return "no_instructions"
    text = " ".join(t for _, _, t in ins).lower()
    first = ins[0][2].lower(); raw = ins[0][1].lower().replace(" ", "")
    if raw.startswith("ff25") or "jmp dword ptr ds:" in first or "jmp ds:" in first:
        return "iat_jump"
    if first.startswith("jmp"): return "thunk_jmp"
    if re.search(r"\bsub\s+ecx", first) and any("jmp" in t.lower() for _,_,t in ins[1:4]):
        return "this_adjust"
    if re.search(r"\bret\b", first) and len(ins) <= 2:
        return "tiny_accessor"
    if first.startswith("ret"): return "empty_stub"
    # follow simple flow for near jump / short body
    if len(ins) <= 2 and any(t.lower().startswith("jmp") for _,_,t in ins):
        return "thunk_jmp"
    for i, (_, _, t) in enumerate(ins[:3]):
        if re.search(r"\bret\b", t.lower()) and i <= 2:
            return "tiny_accessor"
    return "real_body"

def ann_for(r):
    prov = r.get("provenance","")
    m = re.match(r"structs\.methods:([^#]+)#(0x[0-9A-Fa-f]+)", prov)
    if m:
        cls, va = m.group(1), norm_va(m.group(2))
        return cls, (methods_by_key.get((cls, va)) or {}).get("name"), va
    m = re.match(r"functions\.json#(0x[0-9A-Fa-f]+)", prov)
    if m:
        va = norm_va(m.group(1)); f = funcs.get(va) or {}
        return None, f.get("name"), va
    va = norm_va(r.get("va"))
    return None, (r.get("name") or None), va

unres = load(ROOT / "data/status/link_census.json").get("unresolved", {})
unres_l = {k: v for k, v in unres.items()}

def match_unresolved(cls, name):
    if not name: return []
    pats = []
    if cls: pats.append("?" + name + "@" + cls + "@@")
    pats.append("?" + name + "@@")
    return sorted(k for k in unres_l if any(p in k for p in pats))

def main():
    out = []
    for r in rows:
        cls, name, va = ann_for(r)
        ins = insns_at(va)
        kind = body_kind(ins)
        rule = (r.get("rule_fired") or [None])[0]
        hits = match_unresolved(cls, name)
        instr = "; ".join("%s: %s %s" % (("%08X" % a), b, t) for a, b, t in ins[:5])
        ann = methods_by_key.get((cls, va)) or {}
        synthetic = bool(name) and (name.startswith("accessor_") or name.startswith("compiler_init_") or name.startswith("_nearby_") or name.startswith("slot_") or "thunk" in name.lower() or "Adjustor" in name)
        ann_text = json.dumps(ann, ensure_ascii=False)
        product_ev = bool(ann.get("role") or ann.get("product_of") or "deleting" in ann.get("flags", []) or "declaration_only" in ann_text or "声明收编" in ann_text)
        if kind in ("thunk_jmp", "iat_jump", "this_adjust", "empty_stub", "no_instructions", "tiny_accessor") or rule in ("crt", "imported", "compiler_thunk") or (rule == "compiler_product" and product_ev) or synthetic:
            bucket = "A"; why = "exclusion lawful: %s / rule=%s / product-or-thunk-name" % (kind, rule)
        elif hits and kind == "real_body" and len(ins) >= 5:
            bucket = "B"; why = "real body and expected symbol unresolved"
        elif kind == "real_body":
            bucket = "C"; why = "real body but no matching unresolved symbol / ownership ambiguous"
        else:
            bucket = "C"; why = "insufficient evidence"
        out.append({
            "va": va, "class": cls, "method": name, "reason": r.get("reason"),
            "rule_fired": rule, "source": r.get("_source"), "provenance": r.get("provenance"),
            "body_kind": kind, "instruction": instr, "unresolved_symbols": hits,
            "unresolved_refs": sum(len(unres_l[h]) for h in hits), "bucket": bucket, "why": why,
        })
    counts = collections.Counter(x["bucket"] for x in out)
    payload = {
        "generated_at": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        "generated_by": "tools/audit_declaration_only.py",
        "command": "python3 tools/audit_declaration_only.py",
        "population": len(out), "counts": dict(counts),
        "source_counts": dict(collections.Counter(x["source"] for x in out)),
        "by_kind": dict(collections.Counter(x["body_kind"] for x in out)),
        "unresolved_total": len(unres_l),
        "rows": out,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("population", "counts", "source_counts", "by_kind", "unresolved_total")}, ensure_ascii=False))
    print("B rows:", sum(1 for x in out if x["bucket"] == "B"), "with refs", sum(x["unresolved_refs"] for x in out if x["bucket"] == "B"))

if __name__ == "__main__":
    main()
