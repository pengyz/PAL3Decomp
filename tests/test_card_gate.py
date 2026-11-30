"""tools/gates/card_gate.py 单测：用假 runner 与 /tmp 假 census，不跑真管线。"""

import importlib.util
import json
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "..", "tools", "gates", "card_gate.py")
spec = importlib.util.spec_from_file_location("card_gate", MODULE_PATH)
cg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cg)

CHECK_OK = """check_annotations
0 new errors + 34 frozen(advisory), 110 warnings — PASS
"""
CHECK_BAD = """1 new error
C2109 下标要求数组或指针类型
0 new errors + 35 frozen(advisory), 111 warnings — FAIL
"""
MATCH_OK = """compile...
[L1 ratchet] previous 204 -> current 204
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 216 -> 216)
[L1 ratchet] population: previous matched=1232/1348 -> current matched=1232/1348
[L1 ratchet] coverage: previous carrier.paired=101 -> current 101
LOST Foo::Bar @0x00401234 size=30
"""


def fake_census(path, total=2, gen="2026-12-01T00:00:00", errors=0):
    units = []
    for i in range(total):
        units.append(
            {
                "unit": "pal3/src/X%d.cpp" % i,
                "status": "fail" if errors else "ok",
                "errors": [
                    {"file": "pal3/src/X%d.cpp" % i, "line": 10 + j, "code": "C2440", "msg": "bad"}
                    for j in range(errors)
                ],
            }
        )
    doc = {"generated_at": gen, "s2": {"total": total, "ok": total, "results": units}}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f)


def probe_runner(total=2, errors=0):
    def run(cmd, env, timeout):
        out = cmd[cmd.index("--out") + 1]
        fake_census(out, total=total, errors=errors)
        return 0, "S2 cpp: 2/2 ok | own-fail 0 | imported-only 0\nreport -> " + out

    return run


def test_check_tail_and_verdict():
    tail = cg.check_tail(CHECK_OK)
    assert tail[-1].endswith("PASS")
    v = cg.check_verdict(0, tail)
    assert v["passed"] is True
    assert v["frozen"] == {"new_errors": 0, "frozen": 34}
    assert cg.check_verdict(1, cg.check_tail(CHECK_BAD))["passed"] is False


def test_probe_normal(capsys):
    res = cg.run_probe(["pal3/src/X0.cpp"], expect_units=2, runner=probe_runner(total=2))
    assert res["guard"]["ok"] is True
    assert res["unit_count"] == 2
    assert res["units"][0]["status"] == "ok"
    assert res["rc"] == 0
    out = capsys.readouterr().out
    assert "shared census: before_generated_at=" in out


def test_probe_empty_census_fails():
    res = cg.run_probe(["pal3/src/X0.cpp"], runner=probe_runner(total=0))
    assert res["guard"]["ok"] is False
    assert any("单元数为 0" in p for p in res["guard"]["problems"])


def test_probe_expect_units_mismatch_fails():
    res = cg.run_probe(["pal3/src/X0.cpp"], expect_units=229, runner=probe_runner(total=2))
    assert res["guard"]["ok"] is False
    assert any("期望 229" in p for p in res["guard"]["problems"])


def test_probe_unit_error_counts():
    res = cg.run_probe(["pal3/src/X0.cpp"], runner=probe_runner(total=1, errors=3))
    assert res["units"][0]["errors"] == 3
    assert len(res["units"][0]["first"]) == 2


def test_match_evidence_green():
    ev = cg.match_evidence(MATCH_OK, baseline={"rebaseline": None})
    assert ev["l1"] == {"previous": 204, "current": 204}
    assert len(ev["ratchet"]) == 4
    assert ev["lost"] == ["Foo::Bar @0x00401234 size=30"]
    assert ev["lost_va"] == ["0x401234"]
    assert ev["lost_items"][0]["abc"] == "?"
    assert ev["lost_items"][0]["va"] == "0x401234"
    assert ev["red"] is False


REAL_LOST_LINE = """[L1 ratchet] previous 204 -> current 204
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 216 -> 216)
[L1 ratchet]   LOST CCBPanelSlot::`scalar deleting destructor'(uint) @4469168 size=30
"""


def test_real_ratchet_lost_line_decimal_va():
    ev = cg.match_evidence(REAL_LOST_LINE, baseline={"rebaseline": None})
    assert len(ev["lost"]) == 1
    assert ev["lost_va"] and int(ev["lost_va"][0], 16) == 4469168
    assert len(ev["ratchet"]) == 2  # LOST 行不混入 ratchet 四行


def test_match_rebaseline_is_red():
    ev = cg.match_evidence(MATCH_OK, baseline={"rebaseline": {"reason": "x"}})
    assert ev["red"] is True


def test_match_l1_drop_is_red():
    out = MATCH_OK.replace("current 204", "current 200", 1)
    ev = cg.match_evidence(out, baseline={"rebaseline": None})
    assert ev["red"] is True


def test_all_three_segments_green():
    def run(cmd, env, timeout):
        if cmd[-1].endswith("check_annotations.py"):
            return 0, CHECK_OK
        if "probe_compile.py" in " ".join(cmd):
            out = cmd[cmd.index("--out") + 1]
            fake_census(out, total=1)
            return 0, "ok"
        return 0, MATCH_OK

    res = cg.run_all(["pal3/src/X0.cpp"], expect_units=1, runner=run, baseline={"rebaseline": None})
    assert [p["kind"] for p in res["parts"]] == ["check", "probe", "match"]
    assert res["red"] is False


def test_all_check_fail_is_red():
    def run(cmd, env, timeout):
        if cmd[-1].endswith("check_annotations.py"):
            return 1, CHECK_BAD
        if "probe_compile.py" in " ".join(cmd):
            out = cmd[cmd.index("--out") + 1]
            fake_census(out, total=1)
            return 0, "ok"
        return 0, MATCH_OK

    res = cg.run_all(["pal3/src/X0.cpp"], expect_units=1, runner=run, baseline={"rebaseline": None})
    assert res["red"] is True
