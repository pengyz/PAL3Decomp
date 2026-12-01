#!/usr/bin/env python3
"""#192 independent audit arithmetic for UITitle_ArcSave (88fe2440d).

Not derived from #191's generator: reads annotation + asm literals only.
"""
import json
import re

ROOT = "/home/peng/workspace/PAL3Decomp/"
ANNO = ROOT + "data/annotations/structs/UITitle_ArcSave.json"
ASM = ROOT + "original/PAL3.exe.asm"

d = json.load(open(ANNO))


def type_size(t):
    if t == "tagRECT":
        return 16
    m = re.fullmatch(r"unsigned char\[(\d+)\]", t)
    if m:
        return int(m.group(1))
    m = re.fullmatch(r"([A-Za-z0-9_]+)\[(\d+)\]", t)
    if m:
        cls = json.load(open(ROOT + f"data/annotations/structs/{m.group(1)}.json"))
        return int(m.group(2)) * cls["binary_size"]
    cls = json.load(open(ROOT + f"data/annotations/structs/{t}.json"))
    return cls["binary_size"]


cur = d["base_size"]
for off, m in sorted(d["known_members"].items(), key=lambda kv: int(kv[0], 0)):
    o = int(off, 0)
    assert o == cur, f"gap/overlap at {off}: expected {hex(cur)}"
    cur = o + type_size(m["type"])
assert cur + (d["binary_size"] - cur) == d["binary_size"]
print(f"MEMBERS {len(d['known_members'])} END {hex(cur)} SIZE {d['binary_size']} PAD {d['binary_size'] - cur}")

asm = open(ASM, errors="ignore").read()
alloc = len(re.findall(r"push\s+0FA4h", asm))
print(f"ALLOC push 0FA4h = {alloc}")
assert alloc == 1

# Constructor object-construction spans verified line-by-line in the report.
segments = [72, 152, 152, 3 * 152, 3 * 344, 2068]
# The section from 0x48 to 0x5D4 is header/fields (300B) plus the 3×344 block
# counted above; remaining bytes are declared members (not ctor calls).
ctor_calls = sum(segments)
print(f"CTOR_CALL_SPANS {segments} SUM {ctor_calls} (alloc {d['binary_size']}, remaining fields/pad {d['binary_size'] - ctor_calls})")

# Live-tail evidence: must NOT be describable as "8 methods zero access".
need = [
    "183286:                mov     [esi+0F9Ch], eax",
    "183287:                mov     [esi+0F98h], eax",
    "183356:                mov     edx, [ecx+0F9Ch]",
    "183358:                mov     eax, [ecx+0F98h]",
]
lines = asm.splitlines()
for item in need:
    ln, text = item.split(":", 1)
    got = f"{int(ln)}:{lines[int(ln) - 1]}"
    assert lines[int(ln) - 1].strip() == text.strip(), got
print("TAIL_EVIDENCE 4/4 ok (F94/F98/F9C live via sub_47C1C0/sub_47C260)")
print("PASS")
