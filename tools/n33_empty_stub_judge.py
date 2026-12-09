#!/usr/bin/env python3
"""N33 空桩判据：地址存在 + 空体窗口 + 无其它实现。

输入是 #587 生成的 `_virtual_stubs.cpp` 对应的 280 行种子表
（`data/status/n33_empty_stub_judge.json` 的 rows，保留 class/symbol/va）。
本工具从原始 `PAL3.exe` 按 VA 重读 16 字节窗口，并结合 `pal3/src` 中的
非桩定义，给每条空桩输出 pass / violation / unknown 三态。

判据定义：
1. address_exists：VA 非空，且 PE 能按 VA 读出至少 16 字节。
2. empty_window：16 字节窗口只含 ret / ret imm16 / xor eax,eax;ret /
   nop / int3；出现 call、jmp、IAT 跳板、load/store 等即违反。
3. no_other_impl：除 `_virtual_stubs.cpp` 外，没有同一 `Class::Method`
   的源码定义；且窗口本身不是 thunk/jmp 跳板。

退出码：正常生成 0；加 `--fail-on-violation` 时若存在 violation 则 1。
`--generated-at` 固定时间戳后，相同输入输出逐字节一致。
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EMPTY_BYTES = {0x90, 0xCC}


class PEImage:
    def __init__(self, path: Path):
        self.data = path.read_bytes()
        pe = struct.unpack_from("<I", self.data, 0x3C)[0]
        opt = pe + 24
        self.image_base = struct.unpack_from("<I", self.data, opt + 28)[0]
        nsec = struct.unpack_from("<H", self.data, pe + 6)[0]
        sizeopt = struct.unpack_from("<H", self.data, pe + 20)[0]
        sec_off = opt + sizeopt
        self.sections: list[tuple[int, int, int, int]] = []
        for i in range(nsec):
            b = sec_off + 40 * i
            vsize = struct.unpack_from("<I", self.data, b + 8)[0]
            va = struct.unpack_from("<I", self.data, b + 12)[0]
            raw_size = struct.unpack_from("<I", self.data, b + 16)[0]
            raw = struct.unpack_from("<I", self.data, b + 20)[0]
            self.sections.append((self.image_base + va, vsize, raw, raw_size))

    def read_va(self, va: int, n: int = 16) -> bytes:
        for base, vsize, raw, raw_size in self.sections:
            if base <= va < base + vsize:
                off = raw + (va - base)
                return self.data[off:off + n]
        return b""


def classify_window(buf: bytes) -> tuple[str, str]:
    """返回 (kind, reason)，kind ∈ empty_stub/has_body/thunk/unknown。"""
    if len(buf) < 6:
        return "unknown", "读取不足6B"
    if buf[:2] == b"\xff\x25":
        return "thunk", "IAT jmp（FF25）"
    if buf[0] in (0xE9, 0xEB):
        return "thunk", "jmp 跳板"
    if buf[:3] == b"\x33\xc0\xc3":
        return "empty_stub", "xor eax,eax; ret"
    if buf[:3] == b"\x33\xc0\xc2":
        return "empty_stub", "xor eax,eax; ret imm16"
    if buf[0] == 0xC3:
        return "empty_stub", "ret"
    if buf[0] == 0xC2:
        return "empty_stub", "ret imm16"
    if all(x in EMPTY_BYTES for x in buf[:16]):
        return "empty_stub", "16B nop/int3"
    # 16B 内出现 ret 且此前没有任何有意义指令，才算空体。
    for i, x in enumerate(buf[:16]):
        if x in (0xE8, 0xFF, 0x89, 0x88, 0x8B, 0xC7, 0x8D):
            return "has_body", "窗口内出现 call/jmp/内存访问"
        if x == 0xC3:
            return "empty_stub", "短窗口 ret"
    return "has_body", "未命中空体模式"


def _demangled_class_method(symbol: str | None) -> tuple[str, str] | None:
    if not symbol:
        return None
    if "::" in symbol:
        cls, meth = symbol.split("::", 1)
        return cls, meth
    m = re.match(r"\?([^@]+)@([^@]+)@@", symbol)
    if m:
        return m.group(2), m.group(1)
    return None


def collect_source_defs(src_root: Path) -> set[tuple[str, str]]:
    """收集非 `_virtual_stubs.cpp` 的 `Class::Method(` 定义。"""
    pat = re.compile(r"\b([A-Za-z_]\w*)::(~?[A-Za-z_]\w*)\s*\(")
    defs: set[tuple[str, str]] = set()
    for p in src_root.rglob("*.cpp"):
        if p.name == "_virtual_stubs.cpp":
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        defs.update(pat.findall(text))
    return defs


def judge_row(row: dict, pe: PEImage, source_defs: set[tuple[str, str]]) -> dict:
    out = dict(row)
    va_text = row.get("va")
    va = int(va_text, 16) if isinstance(va_text, str) and va_text else 0
    buf = pe.read_va(va, 16) if va else b""
    kind, reason = classify_window(buf) if va else ("unknown", "无槽地址")

    address_exists = bool(va) and len(buf) >= 16
    empty_window = kind == "empty_stub"
    parsed = _demangled_class_method(row.get("symbol"))
    if not parsed:
        no_other_impl = None
        other_reason = "符号无法解析为 Class::Method"
    else:
        no_other_impl = parsed not in source_defs and kind != "thunk"
        other_reason = (
            "存在非桩源码定义" if parsed in source_defs
            else "窗口为 thunk/跳板" if kind == "thunk"
            else "无非桩定义"
        )

    checks = {
        "address_exists": address_exists,
        "empty_window": empty_window,
        "no_other_impl": no_other_impl,
    }
    missing = []
    if not address_exists:
        missing.append("address")
    if not empty_window:
        missing.append("empty_window")
    if no_other_impl is False:
        missing.append("other_implementation")

    if not address_exists or no_other_impl is None:
        verdict = "unknown"
    elif empty_window and no_other_impl:
        verdict = "pass"
    else:
        verdict = "violation"

    out.update({
        "va": hex(va) if va else None,
        "body_window_hex": buf.hex(),
        "window_kind": kind,
        "reason": reason if kind != "empty_stub" else f"{reason}；{other_reason}",
        "checks": checks,
        "missing": missing,
        "verdict": verdict,
        "judge": kind,
    })
    return out


def build(seed_path: Path, exe_path: Path, src_root: Path, generated_at: str | None) -> dict:
    seed = json.loads(seed_path.read_text(encoding="utf-8"))
    rows = seed.get("rows", [])
    lineage = seed.get("source_lineage") or {
        "seed_link_census": seed.get("source", {}).get("link_census"),
        "seed_unresolved_total": seed.get("unresolved_total"),
    }
    pe = PEImage(exe_path)
    source_defs = collect_source_defs(src_root)
    judged = [judge_row(r, pe, source_defs) for r in rows]

    counts = {"pass": 0, "violation": 0, "unknown": 0}
    by_class: dict[str, int] = {}
    for r in judged:
        counts[r["verdict"]] += 1
        cls = r.get("class") or "<none>"
        by_class[cls] = by_class.get(cls, 0) + 1

    if generated_at is None:
        generated_at = _dt.datetime.now().astimezone().isoformat(timespec="seconds")

    return {
        "schema": "n33-empty-stub-judge-v2",
        "generated_at": generated_at,
        "generated_by": "tools/n33_empty_stub_judge.py",
        "source": {
            "seed": str(seed_path.relative_to(ROOT)) if seed_path.is_relative_to(ROOT) else str(seed_path),
            "exe": str(exe_path.relative_to(ROOT)) if exe_path.is_relative_to(ROOT) else str(exe_path),
            "src_root": str(src_root.relative_to(ROOT)) if src_root.is_relative_to(ROOT) else str(src_root),
            "seed_link_census": lineage.get("seed_link_census"),
            "seed_unresolved_total": lineage.get("seed_unresolved_total"),
        },
        "source_lineage": lineage,
        "summary": {
            "virtual_stubs_total": len(judged),
            "by_class": dict(sorted(by_class.items())),
            "bodies_missing": counts["pass"],
        },
        "counts": counts,
        "rows": judged,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="N33 空桩三判据")
    ap.add_argument("--seed", default=str(ROOT / "data/status/n33_empty_stub_judge.json"))
    ap.add_argument("--exe", default=str(ROOT / "original/PAL3.exe"))
    ap.add_argument("--src-root", default=str(ROOT / "pal3/src"))
    ap.add_argument("--json", default=str(ROOT / "data/status/n33_empty_stub_judge.json"))
    ap.add_argument("--generated-at", default=None,
                    help="固定时间戳，便于幂等比较（ISO8601）")
    ap.add_argument("--fail-on-violation", action="store_true")
    args = ap.parse_args(argv)

    out = build(Path(args.seed), Path(args.exe), Path(args.src_root), args.generated_at)
    out_path = Path(args.json)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out["summary"], ensure_ascii=False))
    print("counts", out["counts"])
    if args.fail_on_violation and out["counts"]["violation"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
