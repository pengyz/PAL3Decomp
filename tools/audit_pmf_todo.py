#!/usr/bin/env python3
"""Read-only audit of generated `0 /* TODO: _PmfToInt(&Class::Method) */` sites.

Scans generated C++ for the stage3/stage5 PMF TODO marker, joins each site with
annotation metadata and with references in PAL3.exe's .text, and writes a
reproducible JSON inventory.  It never edits generated source or annotations.

Example (from a worktree whose `pal3/src` is gitignored; `<main-repo>` is the
main checkout that has generated source and decomp JSON):

  python3 tools/audit_pmf_todo.py \
      --src <main-repo>/pal3/src \
      --decomp <main-repo>/asm/pal3/decomp \
      --out-json data/status/pmf_todo_audit.json
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

TODO_RE = re.compile(r"0 /\* TODO: _PmfToInt\((.*?)\) \*/")
TARGET_RE = re.compile(r"&([A-Za-z_]\w*)::(~?[A-Za-z_]\w*)")

# Findings from the 2026-12-20 binary audit.  Kept explicit (not inferred from
# names) so every non-default bucket has a written owner/evidence rationale.
#   key = (class, method)
TARGET_OVERRIDES = {
    ("CCBStage", "ClearRoleState"): {
        "category": "misattributed_or_misnamed",
        "verdict": "attribution_unsupported",
        "note": (
            "0x5220e0 only zeroes 48 bytes at ECX and returns ECX; two callers "
            "pass it as an ArraySort callback on 48-byte arrays (CCBStageRole ctor "
            "5x4 records; Actor.cpp stack records).  No CCBStage-specific access, "
            "no vtable slot, no direct call.  True owner (if any) is the 48-byte "
            "record type or a free thiscall helper; unresolved."
        ),
    },
    ("RenderTarget", "Init"): {
        "category": "misattributed_or_misnamed",
        "verdict": "attribution_unsupported",
        "note": (
            "0x486ce0 initialises 12 bytes (first dword 0xffff, next 8 zero) and "
            "is passed to ArraySort with stride 12/count 99 inside "
            "RenderTarget::InitChildPanels, i.e. on 12-byte slot records, not on "
            "200-byte RenderTarget objects.  Same pattern as the pseudo-ctor "
            "0x408930; second critic: attribution_unsupported."
        ),
    },
    ("exception", "exception"): {
        "category": "ctor_dtor_or_excluded",
        "verdict": "attribution_unsupported",
        "note": (
            "0x408930 initialises 12 bytes (first dword 0xffff, next 8 zero), "
            "not a C++ constructor; exception is in domain_exclude.  Second "
            "critic: attribution_unsupported."
        ),
    },
    ("CEffSParticle", "Attach"): {
        "category": "true_member_multiple_inheritance",
        "verdict": "address_low4_verified_attribution_unverified",
        "note": (
            "Call site passes only the 4-byte code address (no second adjustor); "
            "low-4-byte=code VA holds, but PDB same-name addresses differ and "
            "annotation is unverified/sig_model-sig_note mismatch.  Name, "
            "signature and ownership are not established."
        ),
    },
    ("CEffShock", "UpdateSegment"): {
        "category": "true_member_multiple_inheritance",
        "verdict": "address_low4_verified_attribution_unverified",
        "note": (
            "Call site passes only the 4-byte code address (no second adjustor); "
            "low-4-byte=code VA holds, but PDB same-name addresses differ and "
            "annotation is unverified/sig_model-sig_note mismatch.  Name, "
            "signature and ownership are not established."
        ),
    },
}

# Class-owner appears right but the method name describes an initializer/reset,
# not the narrow operation implied by the name.  Kept in the true-member bucket
# with a semantic flag.
SEMANTIC_FLAGS = {
    ("FightItem", "ClearModelFlag"): {
        "flag": "initializer_name_suspect",
        "note": (
            "Annotation evidence A for FightItem ownership (offsets match; 200x808 "
            "ArraySort); body resets the whole 800-byte record (id/name/ModelID/"
            "ImageID/desc/type/rolevalue), and returns this, so 'ClearModelFlag' "
            "is not a supported name for the whole operation."
        ),
    },
    ("ArcSceneObject", "InitFromConfig"): {
        "flag": "initializer_name_suspect",
        "note": (
            "Body resets name/ctype/rect/param/task/subobj and returns this without "
            "reading a config; called as 2x800-byte ArraySort initializer.  "
            "Class matching is plausible, name semantics need review."
        ),
    },
    ("CCBRoleState", "CCBRoleState_Func"): {
        "flag": "name_suffix_suspect",
        "note": (
            "Annotation name ends in _Func; body is a genuine member (this->member "
            "accesses) but the suffix and ownership need a naming review."
        ),
    },
}


# Explicit 11-site map for CCBSystem::PassCmdToThread (all calls, not only TODO
# markers).  Derived on 2026-12-20 from the containing function's .text bytes:
# every immediate 0x514fe0 / 0x515200 was located, and source sites were matched
# by containing function order.  0x515200's 4th reference at CCBSystem.cpp:2968
# is a `cmp ecx, 0x515200` (PMF identity comparison), not a call.
PASS_CMD_SITES = [
    # file, line, caller_va, site_instruction_va, target_va, current_form, correct_form, status
    ("pal3/src/Combat/CCBAI.cpp", 1298, "0x004d9130", "0x004d915e", "0x00515200", "existing _PmfToInt 2-arg cast", "2-arg", "correct"),
    ("pal3/src/Combat/CCBAI.cpp", 1307, "0x004d9130", "0x004d92fb", "0x00514fe0", "existing _PmfToInt 2-arg cast", "1-arg", "WRONG_OVERLOAD_SELECTED"),
    ("pal3/src/Combat/CCBAI.cpp", 2069, "0x004da4f0", "0x004da5d1", "0x00514fe0", "TODO 2-arg explicit cast", "1-arg", "TODO_WRONG_SIGNATURE"),
    ("pal3/src/Combat/CCBAI.cpp", 2114, "0x004da640", "0x004da731", "0x00514fe0", "TODO 2-arg explicit cast", "1-arg", "TODO_WRONG_SIGNATURE"),
    ("pal3/src/Combat/CCBAI.cpp", 2170, "0x004da770", "0x004da89b", "0x00514fe0", "TODO 2-arg explicit cast", "1-arg", "TODO_WRONG_SIGNATURE"),
    ("pal3/src/Combat/CCBAI.cpp", 2217, "0x004da900", "0x004da9fa", "0x00514fe0", "TODO 2-arg explicit cast", "1-arg", "TODO_WRONG_SIGNATURE"),
    ("pal3/src/Combat/CCBAI.cpp", 2362, "0x004daca0", "0x004dad74", "0x00514fe0", "TODO 2-arg explicit cast", "1-arg", "TODO_WRONG_SIGNATURE"),
    ("pal3/src/Combat/CCBAI.cpp", 2494, "0x004db030", "0x004db101", "0x00514fe0", "TODO 2-arg explicit cast", "1-arg", "TODO_WRONG_SIGNATURE"),
    ("pal3/src/Combat/CCBSystem.cpp", 2144, "0x00513840", "0x00513d02", "0x00514fe0", "TODO 2-arg explicit cast", "1-arg", "TODO_WRONG_SIGNATURE"),
    ("pal3/src/Combat/CCBSystem.cpp", 2159, "0x00513840", "0x00513d9f", "0x00515200", "TODO 2-arg explicit cast", "2-arg", "TODO_SIGNATURE_OK"),
    ("pal3/src/Combat/CCBRoleState.cpp", 6482, "0x004f1fa0", "0x004f20e8", "0x00515200", "TODO 2-arg explicit cast", "2-arg", "TODO_SIGNATURE_OK"),
]


def passcmd_sites(src: Path):
    out = []
    for file, line, caller, site_va, target, current, correct, status in PASS_CMD_SITES:
        f = src / file.split("pal3/src/", 1)[-1]
        actual = None
        if f.exists():
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
            if 0 < line <= len(lines):
                actual = lines[line - 1].strip()
        out.append({
            "file": file,
            "line": line,
            "caller_function": caller,
            "site_instruction_va": site_va,
            "target_address": target,
            "current_source_form": current,
            "correct_overload_signature": correct,
            "status": status,
            "source_line_contains_passcmd": bool(actual and "PassCmdToThread" in actual),
            "executable_expression_is_zero": status.startswith("TODO"),
            "source_line": actual,
        })
    return out


def load_annotations(root: Path):
    ann = root / "data" / "annotations"
    structs = {}
    for p in sorted((ann / "structs").glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("name"):
            structs[d["name"]] = d
    functions = {}
    fp = ann / "functions.json"
    if fp.exists():
        functions = json.loads(fp.read_text(encoding="utf-8"))
    ex = {}
    ep = ann / "domain_exclude.json"
    if ep.exists():
        ex = json.loads(ep.read_text(encoding="utf-8")).get("classes", {})
    return structs, functions, ex


def exe_text(root: Path):
    """Return (image_base, text_bytes, rva_of_text) using the repo's PE reader."""
    sys.path.insert(0, str(root / "pipeline"))
    import compare_pal3 as cp  # type: ignore

    base, text, rva, _raw = cp.exe_text_image()
    return base, text, rva


def binary_refs(addr: int, base: int, text: bytes, rva: int):
    """Count references to an absolute VA in .text.

    Records both direct E8 calls and absolute immediate uses (push/mov/etc.).
    The byte before an immediate is reported, since no full disassembler is
    required to distinguish `push imm32` (0x68) / `mov reg,imm32` (B8-BF).
    """
    pat = struct.pack("<I", addr)
    refs = []
    start = 0
    while True:
        j = text.find(pat, start)
        if j < 0:
            break
        va = base + rva + j
        prev = text[j - 1] if j > 0 else None
        kind = "imm"
        if prev == 0x68:
            kind = "push_imm"
        elif prev == 0xE8:
            kind = "call_rel32"
        elif prev is not None and 0xB8 <= prev <= 0xBF:
            kind = "mov_imm"
        elif prev in (0xC7,):
            kind = "mov_mem_imm"
        refs.append({"va": va, "prev_opcode": None if prev is None else f"0x{prev:02x}", "kind": kind})
        start = j + 1
    direct_calls = sum(1 for r in refs if r["kind"] == "call_rel32")
    return {"ref_count": len(refs), "direct_call_count": direct_calls, "refs": refs}


def vtable_slots(structs):
    slots = set()
    for d in structs.values():
        for vt in d.get("vtables") or []:
            for sl in vt.get("slots") or []:
                a = sl.get("addr")
                if isinstance(a, str):
                    try:
                        slots.add(int(a, 16))
                    except ValueError:
                        pass
    return slots


def rel_source_path(p: Path):
    s = str(p).replace("\\", "/")
    marker = "/pal3/src/"
    if marker in s:
        return "pal3/src/" + s.split(marker, 1)[1]
    return s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="worktree root (annotations/pipeline)")
    ap.add_argument("--src", help="generated C++ tree (default: <root>/pal3/src)")
    ap.add_argument("--decomp", help="decomp JSON tree (only checked for existence; not needed to classify)")
    ap.add_argument("--out-json", default="data/status/pmf_todo_audit.json")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    src = Path(args.src).resolve() if args.src else (root / "pal3" / "src").resolve()
    if not src.is_dir():
        print(f"error: generated source tree not found: {src} (pass --src)", file=sys.stderr)
        return 2

    structs, functions, excluded = load_annotations(root)

    # class::name -> list of (addr, method dict)
    by_name = defaultdict(list)
    for cls, d in structs.items():
        for a, m in (d.get("methods") or {}).items():
            try:
                ia = int(a, 16)
            except Exception:
                continue
            by_name[(cls, m.get("name"))].append((ia, m))
            # methods carried by functions.json-only classes still come from structs;
            # functions.json is retained in inputs for provenance below.

    base, text, rva = exe_text(root)
    vt_slots = vtable_slots(structs)

    occurrences = []
    src_files = sorted(src.rglob("*.cpp"))
    for f in src_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(txt.splitlines(), 1):
            for m in TODO_RE.finditer(line):
                inner = m.group(1).strip()
                tm = TARGET_RE.search(inner)
                if not tm:
                    occurrences.append({
                        "file": rel_source_path(f), "line": lineno,
                        "raw": inner, "class": None, "method": None,
                        "category": "unresolved_unknown",
                        "verdict": "unparsed_target",
                    })
                    continue
                cls, name = tm.group(1), tm.group(2)
                explicit_cast = inner[:tm.start()].strip()
                explicit_cast = explicit_cast[:-1].strip() if explicit_cast.endswith("&") else explicit_cast
                occurrences.append({
                    "file": rel_source_path(f), "line": lineno,
                    "raw": inner, "class": cls, "method": name,
                    "explicit_signature_cast": explicit_cast or None,
                    "target_key": f"{cls}::{name}",
                })

    # Build per-target records.
    targets = []
    by_key = defaultdict(list)
    for occ in occurrences:
        if occ.get("class"):
            by_key[(occ["class"], occ["method"])].append(occ)

    cat_counter = Counter()
    occ_cat_counter = Counter()
    for (cls, name), occs in sorted(by_key.items()):
        key = (cls, name)
        anns = by_name.get(key, [])
        addrs = sorted({a for a, _m in anns})
        d = structs.get(cls, {})
        bases = d.get("bases") or []
        methods = []
        for a, m in sorted(anns):
            methods.append({
                "address": f"0x{a:08x}",
                "evidence_level": m.get("evidence_level"),
                "flags": m.get("flags") or [],
                "sig_model": m.get("sig_model"),
                "name_source": m.get("name_source"),
                "source": m.get("source"),
                "name_note": m.get("name_note"),
                "sig_note": m.get("sig_note"),
            })

        flags = [fl for _a, m in anns for fl in (m.get("flags") or [])]
        excluded_cls = cls in excluded
        if excluded_cls or any(fl in ("ctor", "dtor") for fl in flags):
            category = "ctor_dtor_or_excluded"
        elif len(addrs) > 1:
            category = "overloaded_or_ambiguous"
        elif key in TARGET_OVERRIDES:
            category = TARGET_OVERRIDES[key]["category"]
        elif len(bases) > 1:
            category = "true_member_multiple_inheritance"
        elif not anns:
            category = "unresolved_unknown"
        else:
            category = "true_member_single_or_no_base"

        occ_cat_counter[category] += len(occs)
        cat_counter[category] += 1

        owner_verdict = "supported_by_annotation_only"
        note = None
        if key in TARGET_OVERRIDES:
            owner_verdict = TARGET_OVERRIDES[key]["verdict"]
            note = TARGET_OVERRIDES[key]["note"]
        semantic_flag = SEMANTIC_FLAGS.get(key)

        brefs = []
        vt_hits = []
        for a in addrs:
            r = binary_refs(a, base, text, rva)
            brefs.append({"address": f"0x{a:08x}", **r, "vtable_slot_hit": a in vt_slots})
            if a in vt_slots:
                vt_hits.append(f"0x{a:08x}")

        targets.append({
            "class": cls,
            "method": name,
            "target_key": f"{cls}::{name}",
            "addresses": [f"0x{a:08x}" for a in addrs],
            "occurrence_count": len(occs),
            "files": sorted({o["file"] for o in occs}),
            "category": category,
            "owner_verdict": owner_verdict,
            "note": note,
            "semantic_flag": semantic_flag,
            "annotation": {
                "binary_size": d.get("binary_size"),
                "bases": [{"name": b.get("name"), "offset": b.get("offset")} for b in bases],
                "methods": methods,
            },
            "binary": brefs,
            "vtable_slot_hits": vt_hits,
        })

    # verify occurrence category counts (target lookup for unparsed occurrences)
    tmap = {t["target_key"]: t for t in targets}
    for occ in occurrences:
        if occ.get("target_key") in tmap:
            occ["category"] = tmap[occ["target_key"]]["category"]
            occ["addresses"] = tmap[occ["target_key"]]["addresses"]
        elif occ.get("category") is None:
            occ["category"] = "unresolved_unknown"

    pcsites = passcmd_sites(src)

    summary = {
        "occurrences": len(occurrences),
        "unique_targets": len(targets),
        "files_with_occurrences": len({o["file"] for o in occurrences}),
        "cpp_files_scanned": len(src_files),
        "explicit_signature_cast_occurrences": sum(1 for o in occurrences if o.get("explicit_signature_cast")),
        "target_count_by_category": dict(sorted(cat_counter.items())),
        "occurrence_count_by_category": dict(sorted(occ_cat_counter.items())),
        "unresolved_or_unparsed_occurrences": sum(1 for o in occurrences if o["category"] == "unresolved_unknown"),
        "vtable_hit_targets": [t["target_key"] for t in targets if t["vtable_slot_hits"]],
        "functions_json_entries": len(functions) if isinstance(functions, dict) else None,
        "domain_excluded_classes": len(excluded),
        "passcmd_call_sites_total": len(pcsites),
        "passcmd_call_sites_1arg": sum(1 for x in pcsites if x["correct_overload_signature"] == "1-arg"),
        "passcmd_call_sites_2arg": sum(1 for x in pcsites if x["correct_overload_signature"] == "2-arg"),
        "todo_executable_expression": "0 (literal zero)",
        "todo_pmf_text_location": "inside /* TODO: ... */ comment only",
    }

    out = {
        "schema": "pmf_todo_audit/1",
        "audit_date": "2026-12-20",
        "inputs": {
            "generated_src": "pal3/src",
            "annotations": "data/annotations",
            "binary": "original/PAL3.exe",
            "note": "File paths are relative to the PAL3 repository layout; --src may point at another worktree.",
        },
        "evidence_rules": {
            "category_ctor": "annotation flags ctor/dtor OR class in domain_exclude.json",
            "category_overloaded": "same class::name has >1 annotated address",
            "category_mi": "class annotation has >1 bases entries",
            "category_misattributed": "explicit 2026-12-20 binary-audit override (see target note)",
            "binary_refs": "absolute VA references in .text; direct calls are E8 rel32 only",
        },
        "summary": summary,
        "targets": targets,
        "occurrences": occurrences,
        "special_cases": {
            "CCBSystem::PassCmdToThread": {
                "note": (
                    "11 call sites total: 8 use 1-arg 0x514fe0, 3 use 2-arg 0x515200. "
                    "0x515200 also has a non-call cmp reference at CCBSystem.cpp:2968. "
                    "The 9 TODO sites have executable expression literal 0; their "
                    "_PmfToInt/signature cast text exists only inside the TODO comment. "
                    "The 2 existing sites (CCBAI.cpp:1298,1307) are real executable "
                    "_PmfToInt expressions."
                ),
                "sites": pcsites,
            }
        },
    }

    outp = Path(args.out_json)
    if not outp.is_absolute():
        outp = root / outp
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print(f"wrote {outp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
