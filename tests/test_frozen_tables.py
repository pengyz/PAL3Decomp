"""冻结表机检（#292 D6/D7）。

D6：reattrib 的两张冻结批次表只减不增——用 data/status/frozen_tables.json
    快照校验（新增/改名必须显式更新快照并留证据）。
D7：collect 的「类→模块」映射是待迁注解的过渡表；机检保证它的键仍然
    真实存在于 ida_structs（防止表里挂着不存在的类名而无人发现）。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline", "gen"))

from reattrib import ROUTED_BATCH0_NAMES, EXCLUDED_PENDING_ADJUDICATION  # noqa: E402


def _snapshot_path():
    return os.path.join(ROOT, "data", "status", "frozen_tables.json")


def _load_snapshot():
    with open(_snapshot_path(), encoding="utf-8") as f:
        return json.load(f)


def test_frozen_tables_only_shrink():
    snap = _load_snapshot()
    assert set(snap["routed_batch0_names"]) == set(ROUTED_BATCH0_NAMES), (
        "ROUTED_BATCH0_NAMES 变化了；冻结表只减不增，新增/删除请同步快照并留证据")
    assert set(snap["excluded_pending_adjudication"]) == set(EXCLUDED_PENDING_ADJUDICATION), (
        "EXCLUDED_PENDING_ADJUDICATION 变化了；请同步快照并留证据")


def test_module_map_keys_exist_in_ida_structs():
    from stages.collect import CLASS_DIRS as _MODULE_MAP  # noqa: E402
    p = os.path.join(ROOT, "asm", "pal3", "ida_structs.json")
    if not os.path.exists(p):
        return
    with open(p, encoding="utf-8") as f:
        structs = set(json.load(f))
    sd = os.path.join(ROOT, "data", "annotations", "structs")
    for fn in os.listdir(sd) if os.path.isdir(sd) else ():
        if fn.endswith(".json"):
            try:
                with open(os.path.join(sd, fn), encoding="utf-8") as f:
                    structs.add(json.load(f).get("name", ""))
            except Exception:
                pass
    missing = sorted(k for k in _MODULE_MAP if k not in structs)
    assert not missing, "模块表里挂着 ida_structs 不存在的类：%s（D7 前置条件被破坏）" % missing
