#!/usr/bin/env python3
"""SoT 数据生成器 + 与现 13 处控制点的等价性证明（零改读取点）。

三层收束模型（#180 设计 + #183 范围）：
  第1层 domain   —— 分类，不是决策：crt / win32_dx / miles_bink / thirdparty / game_logic
  第2层 override —— 人写的登记：plan 的 exclude 行 / reason=declaration_only / skip_payload
  第3层 relation —— 推导：dtor 伴生、thunk 目标、vtable 槽（本生成器用 reason 与 name 关系近似）
  校验器 validator —— free_func_sigs / 双注 / scope_tree / suppressed 读数，不参与 decision

decision 只用 decompile|exclude；reason/role 词表见
docs/audit/2026-12-02-sot-control-layer.md §3.1（本文件不另立字面量词表，只引用）。

本工具只读：
  data/annotations/decompile_plan/（skip 登记=行内 skip_payload）
  data/annotations/functions.json
  data/annotations/structs/*.json
  data/annotations/domain_exclude.json
  data/annotations/imported_dll.json
  asm/pal3/decomp/*.json（作为“是否进入发射输入”的证据）
不改 pipeline/**，不跑 apply/export/codegen/probe/match。

用法：
  python3 tools/sot/generate.py                 # 生成 JSON + 摘要
  python3 tools/sot/generate.py --out X.json    # 指定输出
  python3 tools/sot/generate.py --explain 0x00411ba0  # 打印单实体规则命中
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANN = os.path.join(ROOT, "data", "annotations")
DECOMP = os.path.join(ROOT, "asm", "pal3", "decomp")

# 判定顺序（#180 单一排序；vocabulary 见 doc §3.1）
ORDER = ["imported", "non_game_domain", "crt", "compiler_product", "compiler_thunk",
         "empty_body", "within_std", "trivial", "signature_only", "game_logic"]

CRT_REASONS = {"crt_runtime", "crt_init", "crt", "vc6_intrinsic", "scalar_dtor"}
THUNK_REASONS = {"thunk", "adjthunk"}
# 原始 skip `reason` 字段 → SoT 口径（#201 第 0 步）。数据表 reason 保留原值，
# 判定时按此表映射；不在此表的 reason 仍走原有分类器。
RAW_REASON_MAP = {
    "compiler_thunk": ("exclude", "COMPILER_THUNK"),
    "compiler_generated_init": ("exclude", "COMPILER_PRODUCT"),
    "non_real_function_auto_gen_name": ("exclude", "COMPILER_PRODUCT"),
    "between_std_methods": ("exclude", "WITHIN_STD_METHODS"),
    "stl_internal": ("exclude", "CRT_RUNTIME"),
    "std_library": ("exclude", "CRT_RUNTIME"),
    "crt_builtin": ("exclude", "CRT_RUNTIME"),
}
PRODUCT_REASONS = {"compiler_regenerated", "linker_generated", "dtor_product",
                   "vc6_intrinsic", "scalar_dtor"}



def _plan_decl_addrs():
    try:
        from pipeline.gen.data import store as _st
        _st.load()
        return _st.plan.declaration_only_addrs()
    except Exception:
        return set()

def norm_va(k):
    try:
        return "0x%08x" % int(str(k), 16)
    except (TypeError, ValueError):
        return None


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {} if default is None else default


def _plan_skip():
    """[单一真值 20261203] skip 登记来自 decompile_plan 行的 skip_payload。"""
    out = {}
    for _fn in ("entity_decisions.json", "external_exclusions.json"):
        _p = os.path.join(ANN, "decompile_plan", _fn)
        try:
            _v = json.load(open(_p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        _rows = _v if isinstance(_v, list) else (_v.get("decisions") or _v.get("rows") or [])
        for _r in _rows:
            if not isinstance(_r, dict):
                continue
            _pl = _r.get("skip_payload") or {}
            if not _pl:
                continue
            _e = dict(_pl)
            _e.setdefault("reason", _r.get("reason"))
            out[str(_r.get("va"))] = _e
    return out


def load_inputs():
    skip = _plan_skip()
    funcs = load_json(os.path.join(ANN, "functions.json"))
    dom = load_json(os.path.join(ANN, "domain_exclude.json"))
    imp = load_json(os.path.join(ANN, "imported_dll.json"))
    imported = set()
    methods = []  # (cls, va, entry)
    for fp in glob.glob(os.path.join(ANN, "structs", "*.json")):
        try:
            d = json.load(open(fp, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if d.get("imported_dll"):
            imported.add(os.path.basename(fp)[:-5])
        for va, e in (d.get("methods") or {}).items():
            if isinstance(e, dict):
                methods.append((os.path.basename(fp)[:-5], norm_va(va), e))
    return skip, funcs, methods, dom, imported


def domain_sets(dom):
    cls = set((dom.get("classes") or {}).keys())
    types = set()
    for k, v in (dom.get("types") or {}).items():
        types.add(k)
        if isinstance(v, dict):
            for n in v.get("names") or []:
                types.add(n)
    return cls, types


def decomp_index():
    idx = {}
    for fp in glob.glob(os.path.join(DECOMP, "*.json")):
        m = re.search(r"_([0-9a-fA-F]{8})\.json$", fp)
        if not m:
            continue
        va = "0x" + m.group(1).lower()
        try:
            body = json.load(open(fp, encoding="utf-8")).get("decompiled_c") or ""
        except (OSError, ValueError):
            body = ""
        idx[va] = (os.path.basename(fp), len(body.strip()))
    return idx


def has_varargs(entry):
    sm = entry.get("sig_model") or {}
    return bool(sm.get("varargs"))


class Generator:
    def __init__(self, skip, funcs, methods, dom, imported_cls, decomp):
        self.skip = skip
        self.funcs = funcs
        self.methods = methods
        self.dom_cls, self.dom_types = domain_sets(dom)
        self.imported = set(imported_cls or [])
        self.decomp = decomp
        self.method_by_va = defaultdict(list)
        for cls, va, e in methods:
            if va:
                self.method_by_va[va].append((cls, e))

    # ---------- layer 1: domain（分类，不决策） ----------
    def category(self, name, cls, reason):
        nm = name or ""
        if cls and (cls in self.imported or nm in self.imported):
            return "win32_dx", "imported_dll"
        if reason in CRT_REASONS or nm.startswith("??") and "std" not in nm.lower():
            return "crt", "crt_reason"
        low = nm.lower()
        if "mss" in low or "bink" in low or "miles" in low:
            return "miles_bink", "lib_name"
        if cls and (cls in self.dom_cls or cls in self.dom_types):
            return "thirdparty", "domain_exclude.class"
        if cls and cls.startswith("_inline_"):
            return "thirdparty", "inline_artifact"
        return "game_logic", None

    # ---------- layer 2/3: decision ----------
    def decide(self, name, cls, entries):
        """entries: 该 VA 的全部登记（skip / functions / methods）。返回 (decision, reason, layer, decided_by, hits)。"""
        hits = []
        cat, cat_by = self.category(name, cls, None)
        # 第1层：域分类
        if cat != "game_logic":
            if cat == "win32_dx":
                return "exclude", "IMPORTED_SYMBOL", "domain", "imported_dll", [(0, "imported")] 
            if cat == "crt":
                return "exclude", "CRT_RUNTIME", "domain", "crt_boundary", [(0, "crt")]
            if cat == "miles_bink":
                return "exclude", "IMPORTED_SYMBOL", "domain", "lib_name", [(0, "imported")]
            if cat == "thirdparty":
                return "exclude", "NON_GAME_DOMAIN", "domain", "domain_exclude.class", [(0, "non_game_domain")]
        # 第0步数据修正：skip 原始 reason 的显式映射（#201）
        for e in entries:
            r = (e.get("reason") or "").lower()
            if r in RAW_REASON_MAP and os.environ.get("SOT_RAW_MAP", "1") != "0":
                dec, reason = RAW_REASON_MAP[r]
                return dec, reason, "override", "raw_reason_map", [(1, r)]
        # 第3层 relation 先于 override 的 compiler 类（伴生侧不独立决策）
        for e in entries:
            r = (e.get("reason") or "").lower()
            if r in THUNK_REASONS:
                return "exclude", "COMPILER_THUNK", "relation", "adjthunk_of", [(2, "compiler_thunk")]
            if r in PRODUCT_REASONS and (name or "").startswith("~") or (e.get("name") or "").startswith("~"):
                return "exclude", "COMPILER_PRODUCT", "relation", "product_of", [(2, "compiler_product")]
        # 第2层 override：同层重复登记合并为一条（declaration_only 为强证据）
        reasons = {(e.get("reason") or "").lower() for e in entries}
        if reasons & CRT_REASONS:
            return "exclude", "CRT_RUNTIME", "domain", "crt_boundary", [(0, "crt")]
        decl = [e for e in entries if (isinstance(e,dict) and e.get("reason") == "declaration_only")]
        tskip = [e for e in entries if (lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e)]
        skip_e = [e for e in entries if (lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e) and False]
        if decl:
            kind = "dtor" if (name or "").startswith("~") else "signature_only"
            if kind == "dtor":
                return "exclude", "COMPILER_PRODUCT", "override", "methods.declaration_only(dtor)", [(1, "compiler_product"), (1, "declaration_only")]
            return "exclude", "SIGNATURE_ONLY", "override", "methods.declaration_only", [(1, "signature_only"), (1, "declaration_only")]
        if tskip:
            return "exclude", "COMPILER_PRODUCT", "override", "skip.type=skip", [(1, "compiler_product"), (1, "type_skip")]
        # 第2层：skip_functions 的 type=skip 已在上面；reason thunk 已进 relation
        # 自由函数/成员都无压制 → 游戏逻辑待发射
        return "decompile", "GAME_LOGIC", "decision", "game_logic", [(3, "game_logic")]

    # ---------- 现状：当前管线是否真的发射 ----------
    def current(self, va, name, cls, entries):
        has = va in self.decomp
        info = self.decomp.get(va)
        body_len = info[1] if info else 0
        if cls and (cls in self.dom_cls or cls in self.dom_types):
            return False, "not_in_emit_space:class_domain_excluded"
        # 成员路径：emit_cpp 读 ida 方法 code + methods.declaration_only；type=skip 不被读
        method_e = [e for c, e in self.method_by_va.get(va, [])]
        decl_m = any((isinstance(e,dict) and e.get("reason") == "declaration_only") for e in method_e)
        if method_e:
            if decl_m or body_len <= 40:
                return False, "not_in_emit_space:method_decl_or_empty_body"
            return True, "method_body_emitted"
        # 自由函数路径：emit_cpp:1108-1139 只认 type=skip 与 functions.declaration_only
        fn = [e for e in entries if (lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e)]
        decl_f = any((isinstance(e,dict) and e.get("reason") == "declaration_only") for e in entries)
        if fn or decl_f:
            return False, "free_skip_or_decl"
        if not has:
            return False, "no_corpus"
        return True, "free_body_emitted"


def collect_entities(gen):
    """并集：skip_functions / functions.json / structs methods（decl 或 type=skip）。"""
    ents = {}

    def add(va, name, cls, e, src):
        va = norm_va(va)
        if not va:
            return
        rec = ents.setdefault(va, {"va": va, "names": set(), "classes": set(),
                                   "sources": set(), "entries": []})
        if name:
            rec["names"].add(name)
        if cls:
            rec["classes"].add(cls)
        rec["sources"].add(src)
        rec["entries"].append(e)

    for va, e in gen.skip.items():
        if isinstance(e, dict):
            add(va, e.get("name"), None, e, "skip_functions")
    for va, e in gen.funcs.items():
        if isinstance(e, dict) and ((isinstance(e,dict) and e.get("reason") == "declaration_only") or (lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e)):
            add(va, e.get("name"), None, e, "functions")
    for cls, va, e in gen.methods:
        if (isinstance(e,dict) and e.get("reason") == "declaration_only") or (lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e):
            add(va, e.get("name"), cls, e, "structs.methods")
    return ents


def build_rows(ents):
    rows = []
    for va, r in sorted(ents.items()):
        cls = sorted(r["classes"])[0] if r["classes"] else ""
        name = sorted(r["names"])[0] if r["names"] else ""
        decision, reason, layer, decided_by, hits = gen.decide(name, cls, r["entries"])
        # 第2层/判定：自由函数且 skip 标注 awaiting_signature → 待探针
        if decision == "decompile" and va not in gen.method_by_va and any(
                (e.get("skip_reason") or "") == "awaiting_signature" for e in r["entries"]):
            decision, reason, layer, decided_by = "exclude", "NEEDS_PROBE", "override", "skip.skip_reason=awaiting_signature"
            hits = hits + [(1, "needs_probe")]
        # 第2层/判定：空体（decomp 输入存在但体为空/仅 stub）→ 无可发射定义
        if decision == "decompile" and va in gen.method_by_va and (
                va not in gen.decomp or gen.decomp[va][1] <= 40):
            decision, reason, layer, decided_by = "exclude", "EMPTY_BODY", "override", "method_body_empty"
            hits = hits + [(1, "empty_body")]
        cur, cur_why = gen.current(va, name, cls, r["entries"])
        decision_agree = (decision == "decompile") == bool(cur)
        na_reason = None
        if decision_agree:
            agree = "yes"
            state = "一致"
        elif decision == "exclude" and cur:
            agree = "no"
            state = "① SOT 说 exclude、现状却发射（漏排除）"
        elif cur_why == "no_corpus":
            agree = "n/a"
            na_reason = "no_corpus"
            state = "③ 真·口径不同：无 decomp 语料（不在发射决策空间）"
        elif cur_why.startswith("not_in_emit_space"):
            agree = "n/a"
            na_reason = "not_in_emit_space"
            state = "③ 真·口径不同：不在发射空间（%s）" % cur_why.split(":", 1)[-1]
        else:
            agree = "no"
            state = "② SOT 说 decompile、现状没发射（漏反编译）"
        rows.append({
            "va": va, "name": name, "class": cls,
            "sources": sorted(r["sources"]),
            "sot_decision": decision, "sot_reason": reason, "layer": layer,
            "decided_by": decided_by, "rule_hits": hits,
            "rule_fired": [h[1] for h in hits],
            "current_emitted": cur, "current_basis": cur_why,
            "decision_agree": decision_agree, "na_reason": na_reason,
            "agree": agree, "state": state,
            "evidence": "decomp:" + (gen.decomp[va][0] if va in gen.decomp else "none"),
        })
    return rows


def risk_zones(skip, funcs, methods):
    mset = defaultdict(list)
    for cls, va, e in methods:
        if va:
            mset[va].append((cls, e))
    skip_v = {norm_va(k) for k in skip if norm_va(k)}
    fn_v = {norm_va(k) for k in funcs if norm_va(k)}
    decl_m = {va for va, lst in mset.items() if any((isinstance(e,dict) and e.get("reason") == "declaration_only") for _, e in lst)}
    tskip_m = {va for va, lst in mset.items() if any((lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e) for _, e in lst)}
    z1 = skip_v & set(mset)
    z2 = skip_v & fn_v
    z3 = decl_m & tskip_m
    return {
        "skip_x_structs": sorted(z1), "skip_x_functions": sorted(z2),
        "decl_x_type_skip": sorted(z3),
        "counts": {"skip_x_structs": len(z1), "skip_x_functions": len(z2),
                   "decl_x_type_skip": len(z3)},
        "skip_x_structs_no_decl": sorted(
            va for va in z1 if not (va in _plan_decl_addrs())),
        "skip_x_functions_no_decl": sorted(
            va for va in z2 if not (va in _plan_decl_addrs())),
    }



def zone_rows(rows, zones):
    by = {r["va"]: r for r in rows}
    out = {}
    for k in ("skip_x_structs", "skip_x_functions", "decl_x_type_skip"):
        out[k] = [by[v] for v in zones[k] if v in by]
        out[k + "_missing_from_universe"] = [v for v in zones[k] if v not in by]
    return out


def reconciliation(skip, funcs, methods, rows):
    m_decl = sum(1 for _, _, e in methods if (isinstance(e,dict) and e.get("reason") == "declaration_only"))
    m_tskip = sum(1 for _, _, e in methods if (lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e))
    f_decl = sum(1 for _, e in funcs.items() if isinstance(e, dict) and (isinstance(e,dict) and e.get("reason") == "declaration_only"))
    f_tskip = sum(1 for _, e in funcs.items() if isinstance(e, dict) and (lambda e: isinstance(e,dict) and e.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not e.get('skip_payload'))(e))
    raw = len(skip) + m_decl + m_tskip + f_decl + f_tskip
    return {
        "skip_functions": len(skip),
        "methods_declaration_only": m_decl,
        "methods_type_skip": m_tskip,
        "functions_declaration_only": f_decl,
        "functions_type_skip": f_tskip,
        "raw_entry_sum": raw,
        "universe_entities": len(rows),
        "entry_to_entity_loss": raw - len(rows),
        "loss_note": "同一 VA 在 skip/methods/functions 多处登记，去重后按实体计；1909/128/2037 是条目口径（2037=1909+128 直接相加，未去重）",
    }

def explain(rows, va):
    va = norm_va(va)
    for r in rows:
        if r["va"] == va:
            return r
    return None


gen = None  # 供 build_rows 使用（脚本式装配）


def main(argv=None):
    global gen
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "status",
                                                  "sot_equivalence_20261202.json"))
    ap.add_argument("--explain", default=None)
    ap.add_argument("--check", action="store_true", help="跑完做硬断言并打印风险区逐条表")
    ap.add_argument("--verify", action="store_true", help="对数据表复算：表 decision 与生成器逐 VA 比对，只报警")
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "annotations", "decompile_plan.json"))
    args = ap.parse_args(argv)
    skip, funcs, methods, dom, imported = load_inputs()
    gen = Generator(skip, funcs, methods, dom, imported, decomp_index())
    ents = collect_entities(gen)
    rows = build_rows(ents)
    zones = risk_zones(skip, funcs, methods)
    c = Counter(r["state"] for r in rows)
    agree_n = sum(1 for r in rows if r["agree"] == "yes")
    m1 = sum(1 for r in rows if r["agree"] == "no" and r["state"].startswith("①"))
    m2 = sum(1 for r in rows if r["agree"] == "no" and r["state"].startswith("②"))
    na = Counter(r["na_reason"] for r in rows if r["agree"] == "n/a")
    out = {
        "generated_by": "tools/sot/generate.py",
        "inputs": {"skip_functions": len(skip), "functions": len(funcs),
                   "structs_methods_total": len(methods), "domain_exclude_classes": len(gen.dom_cls),
                   "decomp_units": len(gen.decomp)},
        "universe": {"entities": len(rows),
                     "raw_entries": len(skip) + len(funcs) + len(methods),
                     "note": "VA 去重；1909/128/2037 是条目口径，本表是实体口径"},
        "summary": {"agree": agree_n,
                    "mismatch_1_sot_exclude_current_emits": m1,
                    "mismatch_2_sot_decompile_current_missing": m2,
                    "na_total": sum(na.values()),
                    "na_by_reason": dict(na),
                    "states": dict(c),
                    "definition": "decision_agree=(sot_decision=='decompile')==(current_emitted==True)"},
        "risk_zones": dict(zones, per_entry=zone_rows(rows, zones)),
        "reconciliation": reconciliation(skip, funcs, methods, rows),
        "rows": rows,
    }
    if args.verify:
        import hashlib
        plan = json.load(open(args.data, encoding="utf-8"))
        trows = {r["va"]: r for r in plan.get("decisions") or []}
        gen_map = {r["va"]: r["sot_decision"] for r in rows}
        missing = sorted(set(trows) ^ set(gen_map))
        mismatch = [v for v in sorted(set(trows) & set(gen_map))
                    if trows[v]["decision"] != gen_map[v]]
        na_tab = [v for v in sorted(trows) if trows[v].get("decision") not in ("decompile", "exclude")]
        agree = sum(1 for v in set(trows) & set(gen_map)
                    if trows[v]["decision"] == gen_map[v])
        print("table=%s sha256=%s rows=%d" % (args.data, hashlib.sha256(
            open(args.data, "rb").read()).hexdigest(), len(trows)))
        na_gen = sum(1 for r in rows if r["agree"] == "n/a")
        print("agree=%d / mismatch=%d / na=%d / va_set_diff=%d" % (
            agree, len(mismatch), len(na_tab), len(missing)))
        print("generator_vs_current: agree=%d na=%d" % (agree_n, na_gen))
        for v in mismatch[:20]:
            print(" mismatch %s table=%s gen=%s" % (v, trows[v]["decision"], gen_map[v]))
        for v in missing[:20]:
            print(" va_set_diff %s" % v)
        return 0 if not mismatch and not missing else 1
    if args.check:
        fails = []
        if len(rows) != out["universe"]["entities"]:
            fails.append("rows != entity count")
        if zones["counts"] != {"skip_x_structs": 64, "skip_x_functions": 23, "decl_x_type_skip": 10}:
            fails.append("risk counts drifted: %s" % zones["counts"])
        import subprocess
        gs = subprocess.run(["git", "status", "--porcelain", "pipeline/"],
                            cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if gs:
            fails.append("pipeline/ not clean: %s" % gs.replace("\n", "; "))
        print(json.dumps({"check": "PASS" if not fails else "FAIL", "fails": fails,
                          "entities": len(rows), "summary": out["summary"],
                          "reconciliation": out["reconciliation"]},
                         ensure_ascii=False, indent=1))
        for k in ("skip_x_structs", "skip_x_functions", "decl_x_type_skip"):
            zr = zone_rows(rows, zones)[k]
            print("\n[%s] %d 条" % (k, len(zr)))
            for r in zr:
                print(" %s %-40s sot=%-9s cur=%-5s %s rule=%s" % (
                    r["va"], (r["class"] + "::" + r["name"])[:40], r["sot_decision"],
                    r["current_emitted"], r["agree"], r["decided_by"]))
        return 0 if not fails else 1
    if args.explain:
        r = explain(rows, args.explain)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({"out": args.out, "entities": len(rows),
                      "summary": out["summary"], "risk_counts": zones["counts"]},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
