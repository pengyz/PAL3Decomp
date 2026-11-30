#!/usr/bin/env python3
"""命名批次落地前的冲突检测：批内 + 对现行注解库。

三类冲突：
1. 同一类同一偏移出现两个不同名字（批内、或与库内已有成员）——阻断；
2. 同一类内两个不同偏移用了同名——阻断；
3. 名字与库内别类的名字重复但类型/宽度不一致——告警（需人工确认）。

用法：
  python3 tools/naming/check_conflicts.py batch --packet plan.json
  python3 tools/naming/check_conflicts.py against-repo --packet plan.json
  python3 tools/naming/check_conflicts.py all --packet plan.json

退出码：0 无阻断（告警不阻断）；1 有阻断；3 输入/库读取失败（坏 JSON、缺 known_members）。
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STRUCTS_DIR = os.path.join(REPO, "data", "annotations", "structs")

BLOCK = "阻断"
WARN = "告警"


class ConflictError(Exception):
    """输入或现行库不可读：显式失败，不静默跳过。"""


def norm_offset(value: Any) -> int:
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        s = value.strip().lower()
        try:
            return int(s, 16) if s.startswith("0x") or re.fullmatch(r"[0-9a-f]+", s) else int(s, 10)
        except ValueError as exc:
            raise ConflictError("非法偏移 %r: %s" % (value, exc))
    raise ConflictError("非法偏移类型 %r" % (value,))


BASE_WIDTH = {
    "char": 1, "signed char": 1, "unsigned char": 1, "byte": 1, "bool": 1,
    "short": 2, "unsigned short": 2, "wchar_t": 2,
    "int": 4, "unsigned int": 4, "long": 4, "unsigned long": 4,
    "float": 4, "dword": 4, "uint": 4,
    "double": 8, "__int64": 8, "unsigned __int64": 8, "long long": 8,
}


def type_width(type_text: Optional[str]) -> Optional[int]:
    """尽量给出类型宽度（字节）；指针=4，数组=元素宽×长度，未知=None。"""
    if not type_text:
        return None
    t = " ".join(str(type_text).replace("\t", " ").split())
    if "*" in t or "&" in t:
        return 4
    m = re.search(r"\[\s*(\d+)\s*\]", t)
    if m:
        base = t[: m.start()].strip()
        w = BASE_WIDTH.get(base)
        return None if w is None else w * int(m.group(1))
    return BASE_WIDTH.get(t)


def _entry_fields(raw: Dict[str, Any], where: str, type_optional: bool = False) -> Dict[str, Any]:
    cls = raw.get("cls") or raw.get("class") or raw.get("class_name")
    off = raw.get("offset")
    name = raw.get("name") or raw.get("candidate_name") or raw.get("final_name")
    typ = raw.get("type") or raw.get("inferred_type") or raw.get("type_after")
    if not cls:
        raise ConflictError("%s: 缺 cls" % where)
    if off is None:
        raise ConflictError("%s: 缺 offset" % where)
    if not name and type_optional:
        name = raw.get("placeholder_name")
    if not name:
        raise ConflictError("%s: 缺 name（且无 candidate_name/final_name 可派生）" % where)
    if (typ is None or not str(typ).strip()) and not type_optional:
        raise ConflictError("%s: 缺 type（且无 inferred_type/type_after 可派生）" % where)
    return {
        "cls": str(cls).strip(),
        "offset": norm_offset(off),
        "name": str(name).strip(),
        "type": None if typ is None else str(typ).strip(),
        "type_known": not (typ is None or not str(typ).strip()),
        "file": where,
    }


def _packet_row(raw: Dict[str, Any], where: str) -> Dict[str, Any]:
    """#152 取证包单条：候选名优先，未裁决用占位名做冲突检测（类型未知则跳过类型比较）。"""
    if raw.get("candidate_name"):
        return _entry_fields(raw, where)
    return _entry_fields(raw, where, type_optional=True)


def load_packet(path: str) -> List[Dict[str, Any]]:
    """读取证包：entries/batch_members 走旧契约；packets(#152) 用 candidate_name 或
    placeholder_name 检冲突，verdict=剔除 的条目 [skip]，inferred_type 是语义串不参与类型比较。"""
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ConflictError("读取取证包失败 %s: %s" % (path, exc))
    packets = False
    if isinstance(doc, dict):
        raw = doc.get("entries")
        if raw is None:
            raw = doc.get("batch_members")
        if raw is None:
            raw = doc.get("packets")
            packets = raw is not None
        if raw is None:
            raise ConflictError("取证包缺 entries/batch_members/packets 字段：%s" % path)
    elif isinstance(doc, list):
        raw = doc
    else:
        raise ConflictError("取证包格式不支持：%s" % path)
    if not isinstance(raw, list):
        raise ConflictError("取证包 entries 不是数组：%s" % path)
    if packets:
        rows = []
        for i, x in enumerate(raw):
            if not isinstance(x, dict):
                raise ConflictError("%s.packets[%d]: 不是对象" % (path, i))
            if x.get("verdict") == "剔除":
                print("[skip] %s.packets[%d] %s %s: verdict=剔除" % (
                    path, i, x.get("cls"), x.get("offset")))
                continue
            row = {k: v for k, v in x.items() if k != "inferred_type"}
            rows.append(_packet_row(row, "%s.packets[%d]" % (path, i)))
        return rows
    return [_entry_fields(x, "%s[%d]" % (path, i)) for i, x in enumerate(raw)]


def batch_conflicts(entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """批内两类阻断：同偏移不同名、同类不同偏移同名。"""
    out: List[Dict[str, Any]] = []
    by_off: Dict[Tuple[str, int], List[Dict[str, Any]]] = {}
    by_name: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for e in entries:
        by_off.setdefault((e["cls"], e["offset"]), []).append(e)
        by_name.setdefault((e["cls"], e["name"]), []).append(e)

    for (cls, off), items in sorted(by_off.items()):
        names = sorted({it["name"] for it in items})
        if len(names) > 1:
            out.append({
                "level": BLOCK, "kind": "同偏移不同名（批内）",
                "batch": "", "cls": cls, "offset": off, "name": " / ".join(names),
                "other": names[0], "other_file": items[0]["file"],
                "detail": "%s@0x%x 出现 %d 个不同名字" % (cls, off, len(names)),
            })
    for (cls, name), items in sorted(by_name.items()):
        offs = sorted({it["offset"] for it in items})
        if len(offs) > 1:
            out.append({
                "level": BLOCK, "kind": "同类不同偏移同名（批内）",
                "batch": "", "cls": cls, "offset": offs[0], "name": name,
                "other": " / ".join("0x%x" % o for o in offs), "other_file": items[0]["file"],
                "detail": "%s::%s 出现在 %d 个偏移" % (cls, name, len(offs)),
            })
    return out


class RepoIndex:
    def __init__(self) -> None:
        self.by_cls_off: Dict[Tuple[str, int], Dict[str, Any]] = {}
        self.by_cls_name: Dict[Tuple[str, str], List[int]] = {}
        self.by_name: Dict[str, List[Dict[str, Any]]] = {}

    def add(self, cls: str, off: int, name: str, typ: Optional[str], path: str) -> None:
        self.by_cls_off[(cls, off)] = {"name": name, "type": typ, "file": path}
        self.by_cls_name.setdefault((cls, name), []).append(off)
        self.by_name.setdefault(name, []).append(
            {"cls": cls, "name": name, "type": typ, "file": path, "offset": off}
        )


def load_repo(structs_dir: str = STRUCTS_DIR) -> RepoIndex:
    """直接读盘上现行 structs（不读缓存）；坏 JSON/缺 known_members 显式报错。"""
    paths = sorted(glob.glob(os.path.join(structs_dir, "*.json")))
    if not paths:
        raise ConflictError("现行注解库为空或不存在：%s" % structs_dir)
    idx = RepoIndex()
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            raise ConflictError("现行注解坏 JSON %s: %s" % (os.path.basename(path), exc))
        members = doc.get("known_members")
        if not isinstance(members, dict):
            raise ConflictError("现行注解缺 known_members: %s" % os.path.basename(path))
        cls = doc.get("name") or os.path.basename(path)[:-5]
        rel = os.path.relpath(path, REPO) if os.path.isabs(path) else path
        for key, member in members.items():
            if not isinstance(member, dict) or "name" not in member:
                raise ConflictError(
                    "现行注解成员缺 name: %s known_members[%r]" % (os.path.basename(path), key)
                )
            idx.add(str(cls), norm_offset(key), str(member["name"]),
                    member.get("type"), rel)
    return idx


def repo_conflicts(entries: List[Dict[str, Any]], idx: RepoIndex) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for e in entries:
        cls, off, name, typ = e["cls"], e["offset"], e["name"], e["type"]
        # ① 与库内同偏移：不同名，或同名但类型/宽度不同
        cur = idx.by_cls_off.get((cls, off))
        if cur:
            if cur["name"] != name:
                out.append({
                    "level": BLOCK, "kind": "同偏移不同名（对库）",
                    "batch": "", "cls": cls, "offset": off, "name": name,
                    "other": cur["name"], "other_file": cur["file"],
                    "detail": "%s@0x%x 库内已是 %r" % (cls, off, cur["name"]),
                })
            elif e.get("type_known") and (cur.get("type") or "").strip() != (typ or "").strip():
                out.append({
                    "level": BLOCK, "kind": "同偏移同名但类型不同（对库）",
                    "batch": "", "cls": cls, "offset": off, "name": name,
                    "other": cur["name"], "other_file": cur["file"],
                    "detail": "类型 %r -> %r" % (cur.get("type"), typ),
                })
        # ② 同类内已有同名、但偏移不同
        for other_off in idx.by_cls_name.get((cls, name), []):
            if other_off != off:
                out.append({
                    "level": BLOCK, "kind": "同类不同偏移同名（对库）",
                    "batch": "", "cls": cls, "offset": off, "name": name,
                    "other": "%s@0x%x" % (name, other_off),
                    "other_file": idx.by_cls_off[(cls, other_off)]["file"],
                    "detail": "%s::%s 库内另在 0x%x" % (cls, name, other_off),
                })
                break
        # ③ 跨类同名，类型/宽度不一致 -> 告警
        w = type_width(typ)
        if not e.get("type_known"):
            continue
        for hit in idx.by_name.get(name, []):
            if hit["cls"] == cls:
                continue
            hw = type_width(hit["type"])
            same_text = (typ or "").strip() == (hit.get("type") or "").strip()
            if not same_text:
                out.append({
                    "level": WARN, "kind": "跨类同名类型不一致（需人工确认）",
                    "batch": "", "cls": cls, "offset": off, "name": name,
                    "other": "%s (%s)" % (hit["name"], hit["cls"]),
                    "other_file": hit["file"],
                    "detail": "本批 %r(%sB) vs 库内 %r(%sB)"
                              % (typ, w, hit["type"], hw),
                })
    return out


def format_conflict(c: Dict[str, Any]) -> str:
    return ("[%s] %s | batch=%s cls=%s offset=0x%x name=%s 对象=%s (%s)"
            % (c["level"], c["kind"], c.get("batch") or "-", c["cls"],
               c["offset"], c["name"], c.get("other"), c.get("other_file")))


def run(kind: str, packet: str, structs_dir: str, batch_name: str = "batch") -> int:
    entries = load_packet(packet)
    for e in entries:
        e["batch"] = batch_name
    conflicts: List[Dict[str, Any]] = []
    if kind in ("batch", "all"):
        conflicts += batch_conflicts(entries)
    if kind in ("against-repo", "all"):
        conflicts += repo_conflicts(entries, load_repo(structs_dir))
    for c in conflicts:
        c["batch"] = batch_name

    print("=== conflicts (%s) ===" % kind)
    print("packet=%s entries=%d structs=%s" % (packet, len(entries), structs_dir))
    for c in conflicts:
        print(format_conflict(c))
    blocks = [c for c in conflicts if c["level"] == BLOCK]
    warns = [c for c in conflicts if c["level"] == WARN]
    print("summary: block=%d warn=%d" % (len(blocks), len(warns)))
    return 1 if blocks else 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="命名批次落地前的冲突检测")
    ap.add_argument("kind", choices=["batch", "against-repo", "all"])
    ap.add_argument("--packet", required=True)
    ap.add_argument("--structs-dir", default=STRUCTS_DIR)
    ap.add_argument("--batch-name", default="batch")
    args = ap.parse_args(argv)
    try:
        return run(args.kind, args.packet, args.structs_dir, args.batch_name)
    except ConflictError as exc:
        print("[ERROR] %s" % exc, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
