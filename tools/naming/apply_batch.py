#!/usr/bin/env python3
"""取证包 -> 注解补丁（dry-run / apply / rollback，越界断言）。

输入是「取证包」JSON（#138/#143 同结构的 packets 或 #141 的 batch_members）。
#163 起也直接吃 #152 的 packets：candidate_name 为空/verdict=剔除 的条目显式 [skip]，
不冒充可落地；元数据字段只提示不写盘。entries/batch_members 每条需 cls / offset / name / type / source / name_note：

  {"entries": [
     {"cls": "UI3DModelNode", "offset": "0x64",
      "name": "m_pAdditiveBlend", "type": "gbRenderEffect *",
      "source": "A: ...", "name_note": "..."}
  ]}

允许的额外元数据字段（width/layout_impact/check_c10 等）只用于打印，不写盘。

契约：
- 只改 known_members[offset] 的 name / type / source / name_note 四个字段；
- binary_size、成员集合、其他成员、同一成员的其余字段一律不许变，越界即整批拒绝；
- dry-run 不写盘；apply 原子写入并回打前后 sha256；rollback 按批次 id 恢复原字节。
- 校验/构建全部在内存完成，任何一条失败都不落盘（整批不落）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from typing import Any, Dict, List, Tuple

ALLOWED_FIELDS = ("name", "type", "source", "name_note")
REQUIRED_FIELDS = ("cls", "offset", *ALLOWED_FIELDS)


class BatchError(Exception):
    pass


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return _sha256_bytes(f.read())


def _load_json(path: str) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise BatchError(f"无法读取 JSON {path}: {exc}")


def load_entries(spec_path: str) -> List[Dict[str, Any]]:
    """读取补丁规格；支持 {"entries": [...]} / {"batch_members": [...]} / 顶层数组。"""
    data = _load_json(spec_path)
    if isinstance(data, list):
        entries = data
    elif isinstance(data, dict):
        entries = None
        for key in ("entries", "batch_members", "packets"):
            if isinstance(data.get(key), list):
                entries = data[key]
                break
        if entries is None:
            raise BatchError(
                f"{spec_path} 不是补丁规格：需要 entries / batch_members / packets 数组"
            )
    else:
        raise BatchError(f"{spec_path} 顶层必须是对象或数组")
    if not entries:
        raise BatchError("补丁规格为空，没有可应用的条目")
    if isinstance(data, dict) and isinstance(data.get("packets"), list):
        return _adapt_packets(entries)
    return entries


PACKET_MAPPED = {
    "rank": "未参与映射", "placeholder_name": "未参与映射", "inferred_type": "未参与映射",
    "inferred_width": "未参与映射", "width_match": "未参与映射", "tier": "未参与映射",
    "expected_value": "未参与映射", "access_functions": "未参与映射", "verdict": "未参与映射",
    "next_probe": "未参与映射", "a_level_check": "未参与映射", "candidate_name_status": "未参与映射",
}


def _adapt_packets(packets: List[Any]) -> List[Dict[str, Any]]:
    """#152 取证包 -> 内部条目。占位名/无 candidate_name 的条目显式跳过（不冒充可落地）。"""
    out: List[Dict[str, Any]] = []
    extras: set = set()
    for idx, raw in enumerate(packets, 1):
        if not isinstance(raw, dict):
            raise BatchError(f"packets 第 {idx} 条不是对象")
        row = dict(raw)
        extras.update(k for k in row if k not in (
            "cls", "offset", "candidate_name", "placeholder_name",
            "source", "name_note", "type", "verdict"))
        if row.get("verdict") == "剔除":
            row["_skip_reason"] = "verdict=剔除（#152 已剔除）"
        elif not row.get("candidate_name"):
            row["_skip_reason"] = "candidate_name 为空（占位名未裁决）"
        out.append(row)
    if extras:
        print("[info] packets 元数据字段（不参与映射、不写盘）: %s" % ", ".join(sorted(extras)))
    return out


def validate_entries(
    entries: List[Dict[str, Any]], structs_dir: str
) -> List[Tuple[str, str, Dict[str, Any], str]]:
    """逐条校验必填字段与目标文件/成员存在性；返回 (cls, offset, entry, path)。"""
    seen = set()
    out: List[Tuple[str, str, Dict[str, Any], str]] = []
    for idx, raw in enumerate(entries, 1):
        if not isinstance(raw, dict):
            raise BatchError(f"第 {idx} 条不是对象")
        if raw.get("_skip_reason"):
            continue
        entry = dict(raw)
        derived = []
        if not entry.get("name"):
            for key in ("candidate_name", "final_name"):
                if entry.get(key):
                    entry["name"] = entry[key]
                    derived.append(f"name<-{key}")
                    break
        if not entry.get("type"):
            for key in ("inferred_type", "type_after"):
                if entry.get(key):
                    entry["type"] = entry[key]
                    derived.append(f"type<-{key}")
                    break
        missing = [f for f in REQUIRED_FIELDS if f not in entry or entry[f] in ("", None)]
        if missing:
            hint = f"；已派生 {', '.join(derived)}" if derived else ""
            if "name" in missing and raw.get("candidate_name") is None and "candidate_name" in raw:
                hint += "；candidate_name 为空，无法派生 name"
            raise BatchError(f"第 {idx} 条缺字段: {', '.join(missing)}{hint}")
        cls = entry["cls"]
        offset = entry["offset"]
        if not isinstance(cls, str) or not cls.strip():
            raise BatchError(f"第 {idx} 条 cls 非法: {cls!r}")
        if not isinstance(offset, str) or not offset.lower().startswith("0x"):
            raise BatchError(f"第 {idx} 条 offset 必须是 0x 前缀字符串: {offset!r}")
        try:
            int(offset, 16)
        except ValueError:
            raise BatchError(f"第 {idx} 条 offset 不是合法十六进制: {offset!r}")
        key = (cls, offset.lower())
        if key in seen:
            raise BatchError(f"第 {idx} 条重复条目: {cls} {offset}")
        seen.add(key)
        path = os.path.join(structs_dir, f"{cls}.json")
        if not os.path.isfile(path):
            raise BatchError(f"第 {idx} 条目标注解不存在: {path}")
        doc = _load_json(path)
        members = doc.get("known_members")
        if not isinstance(members, dict) or offset not in members:
            raise BatchError(f"第 {idx} 条 {cls} 无成员 {offset}")
        out.append((cls, offset, entry, path))
    return out


def assert_only_allowed_changes(
    before: Dict[str, Any],
    after: Dict[str, Any],
    cls: str,
    targets: set | None = None,
) -> None:
    """越界断言：binary_size / 成员集合 / 其他成员 / 同成员其余字段都不许变。

    targets 给定时（值为 offset 集合），只有 target 成员允许改 ALLOWED_FIELDS；
    非 target 成员任何字段变化都算越界。
    """
    if before.get("binary_size") != after.get("binary_size"):
        raise BatchError(f"{cls}: binary_size 被改动（越界）")
    bm = before.get("known_members") or {}
    am = after.get("known_members") or {}
    if list(bm.keys()) != list(am.keys()):
        raise BatchError(f"{cls}: 成员集合或顺序被改动（越界）")
    for off in bm:
        if off not in am:
            raise BatchError(f"{cls}: 成员 {off} 被删除（越界）")
        old, new = bm[off], am[off]
        changed = {k for k in set(old) | set(new) if old.get(k) != new.get(k)}
        if not changed:
            continue
        if targets is not None and off not in targets:
            raise BatchError(f"{cls}: 非目标成员 {off} 被改动（越界）")
        illegal = changed - set(ALLOWED_FIELDS)
        if illegal:
            raise BatchError(
                f"{cls}: 成员 {off} 的越界字段被改动: {', '.join(sorted(illegal))}"
            )
    # 顶层除 known_members 外的字段也不许变
    for key in set(before) | set(after):
        if key == "known_members":
            continue
        if before.get(key) != after.get(key):
            raise BatchError(f"{cls}: 顶层字段 {key} 被改动（越界）")


def _render(doc: Dict[str, Any]) -> str:
    return json.dumps(doc, ensure_ascii=False, indent=1) + "\n"


def build_plan(
    entries: List[Dict[str, Any]], structs_dir: str
) -> Tuple[List[Dict[str, Any]], Dict[str, Tuple[str, str, str]]]:
    """在内存构建全部新文件；返回 (plan, {path: (old_text, new_text, before_sha)})。"""
    skips = [r for r in entries if isinstance(r, dict) and r.get("_skip_reason")]
    for idx, r in enumerate(skips, 1):
        print("[skip] %s %s: %s" % (r.get("cls"), r.get("offset"), r["_skip_reason"]))
    if skips and len(skips) == len(entries):
        print("[plan] 无可落地条目（%d 条全部为占位名/未裁决）" % len(skips))
    validated = validate_entries(entries, structs_dir)
    by_path: Dict[str, Dict[str, Any]] = {}
    originals: Dict[str, Dict[str, Any]] = {}
    plan: List[Dict[str, Any]] = []
    targets: Dict[str, set] = {}
    for cls, offset, entry, path in validated:
        targets.setdefault(path, set()).add(offset)
        if path not in by_path:
            originals[path] = _load_json(path)
            by_path[path] = json.loads(_render(originals[path]))
        doc = by_path[path]
        member = doc["known_members"][offset]
        changes = {}
        for field in ALLOWED_FIELDS:
            old_val = member.get(field)
            new_val = entry[field]
            if old_val != new_val:
                changes[field] = {"old": old_val, "new": new_val}
            member[field] = new_val
        plan.append(
            {"cls": cls, "offset": offset, "changes": changes, "path": path}
        )
    writes: Dict[str, Tuple[str, str, str]] = {}
    for path, doc in by_path.items():
        assert_only_allowed_changes(
            originals[path], doc, os.path.basename(path)[:-5], targets=targets[path]
        )
        old_text = _render(originals[path])
        new_text = _render(doc)
        writes[path] = (old_text, new_text, _sha256_bytes(old_text.encode("utf-8")))
    return plan, writes


def _print_plan(plan: List[Dict[str, Any]], writes: Dict[str, Tuple[str, str, str]]) -> None:
    for item in plan:
        print(f"[plan] {item['cls']} {item['offset']}  ->  {item['path']}")
        if not item["changes"]:
            print("  (无变化，幂等)")
        for field, ch in item["changes"].items():
            print(f"  {field}: {ch['old']!r} -> {ch['new']!r}")
    for path, (old_text, new_text, sha) in writes.items():
        new_sha = _sha256_bytes(new_text.encode("utf-8"))
        tag = "unchanged" if old_text == new_text else "will-write"
        print(f"[file] {path}  before={sha[:12]} after={new_sha[:12]} ({tag})")


def dry_run(entries: List[Dict[str, Any]], structs_dir: str) -> int:
    plan, writes = build_plan(entries, structs_dir)
    _print_plan(plan, writes)
    print("[dry-run] 未写入任何文件")
    return 0


def _atomic_write_many(writes: Dict[str, str]) -> None:
    """先全部写临时文件，再逐个 os.replace；失败则回滚已替换的文件。"""
    temps: List[Tuple[str, str]] = []
    done: List[Tuple[str, str]] = []  # (path, original_text)
    snapshots = {p: open(p, "rb").read() for p in writes}
    try:
        for path, text in writes.items():
            fd, tmp = tempfile.mkstemp(prefix=".apply_batch_", dir=os.path.dirname(path))
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
            temps.append((tmp, path))
        for tmp, path in temps:
            done.append((path, snapshots[path]))
            os.replace(tmp, path)
        temps.clear()
    except Exception:
        for path, raw in done:
            with open(path, "wb") as f:
                f.write(raw)
        raise
    finally:
        for tmp, _ in temps:
            if os.path.exists(tmp):
                os.unlink(tmp)


def apply_patch(
    entries: List[Dict[str, Any]], structs_dir: str, backup_root: str
) -> int:
    plan, writes = build_plan(entries, structs_dir)
    _print_plan(plan, writes)
    changed = {p: (o, n) for p, (o, n, _sha) in writes.items() if o != n}
    if not changed:
        print("[apply] 所有条目已是目标状态（幂等），未写盘")
        return 0
    manifest = {
        "files": [
            {
                "path": os.path.abspath(p),
                "before_sha256": _sha256_bytes(o.encode("utf-8")),
                "after_sha256": _sha256_bytes(n.encode("utf-8")),
                "before_text": o,
            }
            for p, (o, n) in sorted(changed.items())
        ]
    }
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=1) + "\n"
    batch_id = _sha256_bytes(manifest_text.encode("utf-8"))[:16]
    os.makedirs(backup_root, exist_ok=True)
    rollback_dir = os.path.join(backup_root, batch_id)
    os.makedirs(rollback_dir, exist_ok=True)
    manifest_path = os.path.join(rollback_dir, "manifest.json")
    # 先落 manifest 再改目标文件：manifest 失败时不会动任何目标文件；
    # 目标文件替换失败时，manifest 已记录 before_text，可直接按记录恢复。
    fd, tmp_manifest = tempfile.mkstemp(prefix=".manifest_", dir=rollback_dir)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(manifest_text)
    os.replace(tmp_manifest, manifest_path)
    try:
        _atomic_write_many({p: n for p, (_o, n) in changed.items()})
    except Exception:
        for item in manifest["files"]:
            if os.path.isfile(item["path"]):
                _atomic_write_many({item["path"]: item["before_text"]})
        raise
    for item, (old_text, new_text) in sorted(changed.items()):
        before_sha = _sha256_bytes(old_text.encode("utf-8"))
        after_sha = _sha256_bytes(new_text.encode("utf-8"))
        print(f"[apply] {item} before={before_sha} after={after_sha}")
    print(f"[apply] 已写入 {len(changed)} 个文件；rollback 批次 {batch_id}")
    print(f"[apply] rollback: python3 tools/naming/apply_batch.py --rollback {batch_id} --backup-root {backup_root}")
    return 0


def rollback(batch_id: str, backup_root: str) -> int:
    rollback_dir = os.path.join(backup_root, batch_id)
    manifest_path = os.path.join(rollback_dir, "manifest.json")
    if not os.path.isfile(manifest_path):
        raise BatchError(f"找不到回滚批次 {batch_id}: {manifest_path}")
    manifest = _load_json(manifest_path)
    files = manifest.get("files") or []
    if not files:
        raise BatchError(f"回滚批次 {batch_id} 为空")
    for item in files:
        path = item["path"]
        if not os.path.isfile(path):
            raise BatchError(f"回滚目标不存在: {path}")
        current = _sha256_file(path)
        if current != item["after_sha256"]:
            print(f"[rollback] 警告: {path} 当前 sha {current[:12]} != 记录 {item['after_sha256'][:12]}，仍按原字节恢复")
        _atomic_write_many({path: item["before_text"]})
        restored = _sha256_file(path)
        if restored != item["before_sha256"]:
            raise BatchError(f"回滚后 sha 不符: {path} {restored} != {item['before_sha256']}")
        print(f"[rollback] {path} restored={restored[:12]}")
    print(f"[rollback] 批次 {batch_id} 已恢复 {len(files)} 个文件")
    return 0


def rollback_sha(sha: str, backup_root: str) -> int:
    """按文件 sha（before/after 任一，支持 >=8 位前缀）找批次并恢复。"""
    target = sha.strip().lower()
    if len(target) < 8:
        raise BatchError(f"sha 至少给 8 位十六进制，收到 {sha!r}")
    if not os.path.isdir(backup_root):
        raise BatchError(f"找不到回滚目录 {backup_root}")
    hits = []
    for name in sorted(os.listdir(backup_root)):
        manifest_path = os.path.join(backup_root, name, "manifest.json")
        if not os.path.isfile(manifest_path):
            continue
        manifest = _load_json(manifest_path)
        for item in manifest.get("files") or []:
            for key in ("before_sha256", "after_sha256"):
                val = (item.get(key) or "").lower()
                if val.startswith(target):
                    hits.append(name)
                    break
            else:
                continue
            break
    uniq = sorted(set(hits))
    if not uniq:
        raise BatchError(f"没有批次的 before/after sha 匹配 {sha}")
    if len(uniq) > 1:
        raise BatchError(f"sha {sha} 命中多个批次 {uniq}，请改用批次 id")
    print(f"[rollback-sha] sha {sha} -> 批次 {uniq[0]}")
    return rollback(uniq[0], backup_root)


def rollback_any(id_or_sha: str, backup_root: str) -> int:
    """--rollback 兼容两种入参：批次 id（存在同名目录）或文件 sha（>=8 位）。"""
    if os.path.isdir(os.path.join(backup_root, id_or_sha)):
        return rollback(id_or_sha, backup_root)
    print(f"[rollback] {id_or_sha} 不是批次目录，按文件 sha 匹配")
    return rollback_sha(id_or_sha, backup_root)


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="取证包 -> 注解补丁（dry-run/apply/rollback）")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", metavar="SPEC", help="只打印 old->new 与目标文件，不写盘")
    g.add_argument("--apply", metavar="SPEC", help="写入补丁并打印前后 sha256")
    g.add_argument(
        "--rollback",
        metavar="BATCH_ID_OR_SHA",
        help="按批次 id 或文件 before/after sha（>=8 位）恢复原字节",
    )
    g.add_argument("--rollback-sha", metavar="SHA256", help="按文件 before/after sha 找批次并恢复")
    p.add_argument("--structs-dir", default="data/annotations/structs")
    p.add_argument("--backup-root", default="data/status/_apply_batch_rollback")
    return p


def main(argv: List[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    try:
        if args.dry_run:
            return dry_run(load_entries(args.dry_run), args.structs_dir)
        if args.apply:
            return apply_patch(load_entries(args.apply), args.structs_dir, args.backup_root)
        if args.rollback_sha:
            return rollback_sha(args.rollback_sha, args.backup_root)
        return rollback_any(args.rollback, args.backup_root)
    except BatchError as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
