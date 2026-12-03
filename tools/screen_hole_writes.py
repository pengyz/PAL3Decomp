#!/usr/bin/env python3
"""按「偏移区间」筛 _gap_/_tail_ 声明是否真的一处都不被写。

方法有意不依赖「函数→类」归属（那一步在 ctor/dtor 未导出时必漏）：
对每个声明区间 [start, start+N)，在全量反汇编里找所有 `[reg + 0xOFF]` 形式
（含 `reg*scale`）且 OFF 落在区间内的指令，命中即「有人按这个偏移访问」。

命中不等于「就是本类的成员」（不同类可能同偏移），所以输出是**筛子**不是结论：
命中⇒该处不是无争议的填充，必须按类归属复核；零命中⇒可作填充的强候选。
"""
import argparse
import glob
import json
import re
import sys

DECL_RE = re.compile(r"char\s+(_gap_|_tail_)([0-9A-Fa-f]+)\s*\[\s*(\d+)\s*\]\s*;\s*//\s*\+0x([0-9a-fA-F]+)")
ASM_RE = re.compile(r"\[\s*[a-z]{2,3}\w*(?:[+\-][a-z]{2,3}\*\d)?\+0x([0-9a-fA-F]+)\s*\]")


def parse_headers():
    out = []
    for path in glob.glob("pal3/src/**/*.h", recursive=True):
        cls = None
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = re.match(r"\s*(?:class|struct)\s+([A-Za-z_]\w*)", line)
                if m:
                    cls = m.group(1)
                d = DECL_RE.search(line)
                if d and cls:
                    out.append({
                        "class": cls,
                        "kind": d.group(1),
                        "bytes": int(d.group(3)),
                        "start": int(d.group(4), 16),
                        "header": path,
                    })
    return out


def parse_asm(path):
    offs = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            for m in ASM_RE.finditer(line):
                offs.append(int(m.group(1), 16))
    return offs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asm", default="data/status/_disasm_cache.txt")
    ap.add_argument("--json", default="")
    ap.add_argument("--only-hot", type=int, default=0, help="只打印命中数 >= K 的声明")
    args = ap.parse_args()

    decls = parse_headers()
    asm_offs = parse_asm(args.asm)
    # 排序后二分，避免 O(n*m)
    import bisect
    asm_offs.sort()
    rows = []
    for d in decls:
        lo, hi = d["start"], d["start"] + d["bytes"] - 1
        i = bisect.bisect_left(asm_offs, lo)
        n = 0
        while i < len(asm_offs) and asm_offs[i] <= hi:
            n += 1
            i += 1
        d["hits"] = n
        j = bisect.bisect_left(asm_offs, d["start"])
        d["exact"] = (asm_offs[j] == d["start"]) if j < len(asm_offs) else False
        rows.append(d)

    hot = [r for r in rows if r["hits"] >= args.only_hot] if args.only_hot else rows
    total_b = sum(r["bytes"] for r in rows)
    hit_b = sum(r["bytes"] for r in rows if r["hits"] > 0)
    print(f"declarations: {len(rows)}  bytes: {total_b}")
    print(f"with >=1 offset hit: {sum(1 for r in rows if r['hits'] > 0)}  bytes: {hit_b}")
    print(f"zero hit: {sum(1 for r in rows if r['hits'] == 0)}  bytes: {total_b - hit_b}")
    ex = [r for r in rows if r["exact"]]
    print(f"boundary written (off == start): {len(ex)}  bytes: {sum(r['bytes'] for r in ex)}")
    top = sorted(rows, key=lambda r: (-r["hits"], -r["bytes"]))[:15]
    print("\ntop exact-start:")
    for r in sorted(ex, key=lambda r: -r["hits"])[:12]:
        print(f"  {r['class']:<24} {r['kind']}{r['bytes']:<5} @0x{r['start']:05x} hits={r['hits']}")
    print("\ntop hits:")
    for r in top:
        print(f"  {r['class']:<24} {r['kind']}{r['bytes']:<5} @0x{r['start']:05x} hits={r['hits']}")
    if args.json:
        json.dump(rows, open(args.json, "w"), indent=1)
        print(f"\nreport -> {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
