#!/usr/bin/env python3
"""一张卡的门禁三段一键跑：check -> scoped probe -> match，并输出可粘贴证据行。

设计约束（#149）：
- 不改任何基线，不透传 --rebaseline / --save-baseline；
- scoped probe 写 /tmp，不覆盖共享 data/status/probe_census.json；
- probe 前后校验共享 census 的 generated_at，防止读到并发重写的空/半成品；
- 证据落 data/status/card_gate_last.json，供复核者对照。

用法：
  python3 tools/gates/card_gate.py check
  python3 tools/gates/card_gate.py probe --only pal3/src/Misc/RoleStatePanel.cpp
  python3 tools/gates/card_gate.py probe --only a.cpp,b.cpp --expect-units 2
  python3 tools/gates/card_gate.py match
  python3 tools/gates/card_gate.py all --only pal3/src/Misc/RoleStatePanel.cpp
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Tuple

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = sys.executable
CENSUS = os.path.join(REPO, "data", "status", "probe_census.json")
S4_BASELINE = os.path.join(REPO, "data", "status", "s4_baseline.json")
LAST_JSON = os.path.join(REPO, "data", "status", "card_gate_last.json")

Runner = Callable[[List[str], Optional[Dict[str, str]], int], Tuple[int, str]]


def _default_runner(cmd: List[str], env: Optional[Dict[str, str]], timeout: int) -> Tuple[int, str]:
    e = dict(os.environ)
    if env:
        e.update(env)
    try:
        p = subprocess.run(
            cmd, cwd=REPO, env=e, capture_output=True, text=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return 124, "TIMEOUT after %ss: %s" % (timeout, " ".join(cmd))
    return p.returncode, (p.stdout or "") + (("\n" + p.stderr) if p.stderr else "")


# ---------------------------------------------------------------------------
# 纯解析函数（可单测）
# ---------------------------------------------------------------------------

def check_tail(output: str, n: int = 3) -> List[str]:
    """取 check 输出的末 n 行非空行（含 PASS/frozen 原文）。"""
    lines = [ln.rstrip() for ln in output.splitlines() if ln.strip()]
    return lines[-n:]


def check_verdict(rc: int, tail: List[str]) -> Dict[str, Any]:
    text = "\n".join(tail)
    passed = rc == 0 and "PASS" in text
    frozen = None
    m = re.search(r"(\d+)\s+new errors\s*\+\s*(\d+)\s+frozen", text)
    if m:
        frozen = {"new_errors": int(m.group(1)), "frozen": int(m.group(2))}
    return {"rc": rc, "passed": passed, "frozen": frozen}


def census_meta(path: str) -> Dict[str, Any]:
    """读 census 的 generated_at 与 s2 单元数；文件不存在返回 empty。"""
    if not os.path.isfile(path):
        return {"exists": False, "generated_at": None, "units": 0}
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {"exists": True, "generated_at": None, "units": 0, "corrupt": True}
    s2 = doc.get("s2") or {}
    results = s2.get("results") or []
    return {
        "exists": True,
        "generated_at": doc.get("generated_at"),
        "units": s2.get("total", len(results)),
        "ok": s2.get("ok"),
        "fail_own": s2.get("fail_own"),
        "fail_imported_only": s2.get("fail_imported_only"),
        "_doc": doc,
    }


def validate_census(
    shared_before: Dict[str, Any],
    shared_after: Dict[str, Any],
    probe: Dict[str, Any],
    expect_units: Optional[int] = None,
) -> Dict[str, Any]:
    """防并发空 census。

    - 共享 census 的 generated_at 在跑 probe 前后必须一致（有人并发重写就失败）；
    - scoped probe 自己写出的 census 必须存在、可解析、单元数 >0（可校验期望值）。
    """
    problems = []
    if not probe.get("exists"):
        problems.append("probe 输出 census 不存在")
    if probe.get("corrupt"):
        problems.append("probe 输出 census 不可解析")
    if probe.get("units", 0) <= 0:
        problems.append("probe 后 census 单元数为 0")
    if not shared_before.get("exists") or shared_before.get("units", 0) <= 0:
        problems.append("共享 census 缺失或单元数为 0（无法证明本次 probe 未读到空/半成品）")
    if shared_before.get("generated_at") != shared_after.get("generated_at"):
        # scoped probe 写 /tmp 时共享 census 不应变化；变化说明有人并发重写
        problems.append(
            "共享 census generated_at 变化（并发重写）：%r -> %r"
            % (shared_before.get("generated_at"), shared_after.get("generated_at"))
        )
    if expect_units is not None and probe.get("units") != expect_units:
        problems.append(
            "单元数 %r != 期望 %r" % (probe.get("units"), expect_units)
        )
    return {"ok": not problems, "problems": problems}


def probe_units(report: Dict[str, Any]) -> List[Dict[str, Any]]:
    """逐单元 status/错误数/前两条错误原文。"""
    s2 = report.get("s2") or {}
    out = []
    for r in s2.get("results") or []:
        errs = r.get("errors") or []
        out.append(
            {
                "unit": r.get("unit"),
                "status": r.get("status"),
                "errors": len(errs),
                "first": [
                    "%s(%s) : error %s: %s"
                    % (e.get("file"), e.get("line"), e.get("code"), e.get("msg"))
                    for e in errs[:2]
                ],
            }
        )
    return out


RATCHET_RE = re.compile(r"^\[L1 ratchet\]\s*(.+)$")
LOST_RE = re.compile(r"^\s*(?:\[L1 ratchet\]\s*)?LOST\s+(.+?)\s*$")
VA_RE = re.compile(r"@(0x[0-9a-fA-F]+|\d+)")


def _normalize_va(text: str):
    """真实 match 输出里 LOST 的地址可能是十进制（@4469168），统一转成 0x…。"""
    m = VA_RE.search(text)
    if not m:
        return None
    raw = m.group(1)
    n = int(raw, 16) if raw.lower().startswith("0x") else int(raw)
    return "0x%x" % n


def match_evidence(output: str, baseline: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """从 match 输出提取 ratchet 行、LOST 清单、rebaseline 状态。"""
    ratchet = []
    lost = []
    for ln in output.splitlines():
        m = RATCHET_RE.match(ln.strip())
        if m and not m.group(1).strip().startswith("LOST "):
            ratchet.append(m.group(1).strip())
        m = LOST_RE.match(ln)
        if m:
            lost.append(m.group(1).strip())

    prev_l1 = cur_l1 = None
    if ratchet:
        m = re.search(r"previous\s+(\d+)\s+->\s+current\s+(\d+)", ratchet[0])
        if m:
            prev_l1, cur_l1 = int(m.group(1)), int(m.group(2))
    rebaseline = (baseline or {}).get("rebaseline")
    red = bool(rebaseline) or (prev_l1 is not None and cur_l1 is not None and cur_l1 < prev_l1)
    lost_items = [
        {"text": x, "abc": "?", "va": _normalize_va(x)}
        for x in lost
    ]
    return {
        "ratchet": ratchet,
        "lost": lost,
        "lost_va": [it["va"] for it in lost_items if it["va"]],
        "lost_items": lost_items,
        "rebaseline": rebaseline,
        "l1": {"previous": prev_l1, "current": cur_l1},
        "red": red,
    }


def read_baseline(path: str = S4_BASELINE) -> Optional[Dict[str, Any]]:
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


# ---------------------------------------------------------------------------
# 三段执行
# ---------------------------------------------------------------------------

def run_check(runner: Runner = _default_runner) -> Dict[str, Any]:
    rc, out = runner([PY, "pipeline/check_annotations.py"], None, 900)
    tail = check_tail(out)
    verdict = check_verdict(rc, tail)
    print("=== check ===")
    print("RC=%d" % rc)
    for ln in tail:
        print(ln)
    return {"kind": "check", **verdict, "tail": tail, "output_tail": tail}


def run_probe(
    only: List[str],
    expect_units: Optional[int] = None,
    runner: Runner = _default_runner,
) -> Dict[str, Any]:
    before = census_meta(CENSUS)
    os.makedirs(os.path.join(REPO, "data", "status"), exist_ok=True)
    fd, out_path = tempfile.mkstemp(prefix="card_gate_probe_", suffix=".json", dir="/tmp")
    os.close(fd)
    os.unlink(out_path)
    env = {"PROBE_ONLY": ",".join(only)}
    cmd = [PY, "pipeline/probe_compile.py", "s2", "--out", out_path]
    rc, out = runner(cmd, env, 3600)
    shared_after = census_meta(CENSUS)
    after = census_meta(out_path)
    guard = validate_census(before, shared_after, after, expect_units)
    units = probe_units(after.get("_doc") or {})
    total_errors = sum(u["errors"] for u in units)
    print("=== probe (scoped) ===")
    print("RC=%d  cmd=PROBE_ONLY=%s %s" % (rc, env["PROBE_ONLY"], " ".join(cmd[1:])))
    print(
        "shared census: before_generated_at=%r after_generated_at=%r | probe units=%r"
        % (before.get("generated_at"), shared_after.get("generated_at"), after.get("units"))
    )
    print("probe units=%d total_errors=%d" % (len(units), total_errors))
    for u in units:
        print("%-55s %-4s errors=%d" % (u["unit"], u["status"], u["errors"]))
        for e in u["first"]:
            print("    " + e)
    if not guard["ok"]:
        print("[FAIL] " + "; ".join(guard["problems"]))
    return {
        "kind": "probe",
        "rc": rc,
        "only": only,
        "out": out_path,
        "guard": guard,
        "units": units,
        "unit_count": len(units),
        "total_errors": total_errors,
        "output_tail": out.splitlines()[-15:],
    }


_UNSET = object()


def run_match(runner: Runner = _default_runner, baseline=_UNSET) -> Dict[str, Any]:
    rc, out = runner([PY, "pipeline/cli.py", "match"], None, 3600)
    ev = match_evidence(out, read_baseline() if baseline is _UNSET else baseline)
    print("=== match ===")
    print("RC=%d" % rc)
    labels = ["L1", "semantic", "population", "coverage"]
    for i in range(4):
        if i < len(ev["ratchet"]):
            print("[L1 ratchet] " + ev["ratchet"][i])
        else:
            print("[L1 ratchet] %s: （本次输出缺失）" % labels[i])
    print("rebaseline: %s" % ("null" if ev["rebaseline"] is None else "NON-NULL (红)"))
    print("LOST (%d) [A/B/C=待人工判定]:" % len(ev["lost"]))
    for it in ev["lost_items"]:
        print("  [A/B/C=%s] %s" % (it["abc"], it["text"]))
    if ev["red"]:
        print("[FAIL] L1 回退或 rebaseline 非 null")
    return {"kind": "match", **ev, "rc": rc, "output_tail": out.splitlines()[-40:]}


def run_all(
    only: List[str],
    expect_units: Optional[int] = None,
    runner: Runner = _default_runner,
    baseline=_UNSET,
) -> Dict[str, Any]:
    parts = [
        run_check(runner),
        run_probe(only, expect_units, runner),
        run_match(runner, baseline),
    ]
    rcs = [p["rc"] for p in parts]
    red = (
        not parts[0]["passed"]
        or not parts[1]["guard"]["ok"]
        or parts[1]["rc"] != 0
        or parts[2]["red"]
        or parts[2]["rc"] != 0
    )
    print("=== summary ===")
    print("rc: check=%d probe=%d match=%d" % tuple(rcs))
    print("verdict: %s" % ("RED" if red else "GREEN"))
    return {"kind": "all", "parts": parts, "rcs": rcs, "red": red}


def save_last(payload: Dict[str, Any]) -> str:
    os.makedirs(os.path.dirname(LAST_JSON), exist_ok=True)
    doc = {
        "at": datetime.now().isoformat(timespec="seconds"),
        "argv": sys.argv[1:],
        "cwd": os.getcwd(),
        **payload,
    }
    with open(LAST_JSON, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("evidence -> %s" % os.path.relpath(LAST_JSON, REPO))
    return LAST_JSON


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="一张卡的门禁三段（check/probe/match）")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="跑 check_annotations 并打印末三行+RC")
    sp = sub.add_parser("probe", help="scoped probe 并逐单元打印 status/错误数")
    sp.add_argument("--only", required=True, help="逗号分隔的 pal3/src 单元路径")
    sp.add_argument("--expect-units", type=int, default=None)
    sub.add_parser("match", help="单跑 match 并打印 ratchet 四行+LOST VA")
    sa = sub.add_parser("all", help="串行跑 check->probe->match")
    sa.add_argument("--only", required=True)
    sa.add_argument("--expect-units", type=int, default=None)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "check":
        res = run_check()
        save_last({"mode": "check", "result": res})
        return 0 if res["passed"] else 1
    if args.cmd == "probe":
        only = [x.strip() for x in args.only.split(",") if x.strip()]
        res = run_probe(only, args.expect_units)
        save_last({"mode": "probe", "result": res})
        return 0 if res["rc"] == 0 and res["guard"]["ok"] else 1
    if args.cmd == "match":
        res = run_match()
        save_last({"mode": "match", "result": res})
        return 0 if res["rc"] == 0 and not res["red"] else 1
    only = [x.strip() for x in args.only.split(",") if x.strip()]
    res = run_all(only, args.expect_units)
    save_last({"mode": "all", "result": res})
    return 0 if not res["red"] else 1


if __name__ == "__main__":
    sys.exit(main())
