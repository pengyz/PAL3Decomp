#!/usr/bin/env python3
"""R8 第七类 StateUI oracle 生成器（只读）。

用途：
  1. 校验 StateUI 真尺寸 0x29CEC=171,244 的分配唯一性与 ctor 段和；
  2. 输出 §4 洞面表（真布局下 6 段 pad，合计 297B）；
  3. 输出 §5 六列清单（段偏移/长度/类型/拟用名/证据等级/证据指针）；
  4. 连跑两遍表体 md5 一致。

数据来源（全部只读）：
  - original/PAL3.exe.asm: grep push 29CECh；ctor sub_482ED0（asm:193505-193718）
  - data/annotations/structs/StateUI.json（当前 size 162,000，待替换）
  - data/status/struct_holes_20261125.json（当前 census 2,895B/5段，基于错尺寸）
"""
import hashlib
import json
import subprocess
import sys

ROOT = "/home/peng/workspace/PAL3Decomp"
ASM = f"{ROOT}/original/PAL3.exe.asm"
ANN = f"{ROOT}/data/annotations/structs/StateUI.json"
CENSUS = f"{ROOT}/data/status/struct_holes_20261125.json"

TRUE_SIZE = 0x29CEC  # 171,244
ANN_SIZE = 162000

# (start, end, 类型, 拟用名, 证据等级, 证据指针, 成因)
SEGMENTS = [
    (0x0, 0x48, "UIListBox", "基类", "A", "ctor asm:193527 call sub_43DCD0; UIListBox 表 0x56AD20", "已构造"),
    (0x48, 0x170, "不透明头部", "待补证", "C", "ctor 写 [58]=320/[5C]=258；[168]~[16D] 五次 byte 写；无整块构造", "已构造未建模"),
    (0x170, 0x500, "UIFrameContainer[6]", "待补证", "A-", "asm:193529/535/538/541/544/547 六次 sub_4422E0", "已构造"),
    (0x500, 0x1118, "UIImageButton[9]", "待补证", "A-", "asm:193550..193574 九次 sub_43A770（表 0x56AC70 族，344B）", "已构造"),
    (0x1118, 0x11B0, "UIFrameContainer", "待补证", "A-", "asm:193577 sub_4422E0", "已构造"),
    (0x11B0, 0x11C0, "对齐 pad", "—", "—", "0x11B0 无构造，下一 ctor 0x11C0", "对齐留白"),
    (0x11C0, 0x1388, "UIFrameContainer[3]", "待补证", "A-", "asm:193580/584/586 三次 sub_4422E0", "已构造"),
    (0x1388, 0x13788, "UIParticle[128]", "待补证", "A-", "asm:193591 push 80h; push 248h; ??_L sub_4B4690/sub_4B47E0", "已构造"),
    (0x13788, 0x25B88, "UIParticle[128]", "待补证", "A-", "asm:193599 push 80h; push 248h; ??_L 同一对 ctor/dtor", "已构造"),
    (0x25B88, 0x25C08, "对齐 pad", "—", "—", "池尾 0x25B88，下一构造 0x25C08", "对齐留白"),
    (0x25C08, 0x25C37, "不透明状态块", "待补证", "C", "asm:193699 起 [25C08]/[25C10]/[25C14] 清零；asm:193608 写 [25C32..25C36]=07；共 47B", "已构造未建模"),
    (0x25C37, 0x25C48, "对齐 pad", "—", "—", "0x25C37 无构造，下一 ctor 0x25C48", "对齐留白"),
    (0x25C48, 0x25CE0, "UIFrameContainer", "待补证", "A-", "asm:193613 sub_4422E0", "已构造"),
    (0x25CE0, 0x26398, "UIImageButton[5]", "待补证", "A-", "asm:193621 push 5; push 158h; ??_L sub_43A770/sub_43A810", "已构造"),
    (0x26398, 0x263AC, "对齐 pad", "—", "—", "0x25CE0+5*344=0x26398，下一 ctor 0x263AC", "对齐留白"),
    (0x263AC, 0x266A4, "UIFrameContainer[5]", "待补证", "A-", "asm:193629 push 5; push 98h; ??_L sub_4422E0/sub_442390", "已构造"),
    (0x266A4, 0x2699C, "UIFrameContainer[5]", "待补证", "A-", "asm:193637 push 5; push 98h; ??_L 同一对", "已构造"),
    (0x2699C, 0x269F0, "对齐 pad", "—", "—", "0x2699C 无构造，下一 ctor 0x269F0", "对齐留白"),
    (0x269F0, 0x26F48, "UIRoleDialog", "待补证", "A-", "asm:193642 lea ecx,[esi+269F0h]; call sub_4A12F0", "已构造"),
    (0x26F48, 0x26F68, "标量块+pad", "待补证", "C", "ctor 写 [26F48]=C2180000h/[26F4C]=3FE66666h/[26F50]=0/[26F54]=41400000h；余 16B 无写", "已构造未建模"),
    (0x26F68, 0x26FB0, "gbVec3D[6]", "待补证", "B", "asm:193647 lea edi,[esi+26F68h]; 6 次 gbVec3D ctor，步长 0Ch", "已构造"),
    (0x26FB0, 0x27048, "不透明对象", "待补证", "C", "asm:193658 lea ecx,[esi+26FB0h]; call sub_47CAD0（无 vtable，写字段至 +0x90）", "已构造未建模"),
    (0x27048, 0x27340, "UIFrameContainer[5]", "待补证", "A-", "asm:193663 push 5; push 98h; ??_L sub_4422E0/sub_442390", "已构造"),
    (0x27340, 0x27360, "对齐 pad", "—", "—", "0x27048+5*152=0x27340，下一 ctor 0x27360", "对齐留白"),
    (0x27360, 0x276F0, "UIFrameContainer[6]", "待补证", "A-", "asm:193671 push 6; push 98h; ??_L 同一对", "已构造"),
    (0x276F0, 0x29CE8, "复合块 1944B", "待补证", "C", "asm:193679 push 5; push 798h; ??_L sub_483280/sub_483300（元素=3×152+6×248）", "已构造未建模"),
    (0x29CE8, 0x29CEC, "int", "待补证", "B", "asm ctor 尾 mov [esi+29CE8h],ebx", "已构造"),
]

PADS = [s for s in SEGMENTS if s[6] == "对齐留白"]


def get_asm_push_count():
    out = subprocess.run(
        ["grep", "-c", "push    29CECh", ASM], capture_output=True, text=True, check=True
    )
    return int(out.stdout.strip())


def get_census():
    data = json.load(open(CENSUS))
    for c in data["classes"]:
        if c["cls"] == "StateUI":
            return c
    raise SystemExit("StateUI not in census")


def build_table():
    rows = []
    for start, end, typ, name, level, ev, cause in SEGMENTS:
        rows.append(
            "| `0x%05X–0x%05X` | %d | %s | %s | %s | %s | %s |"
            % (start, end, end - start, typ, name, level, ev, cause)
        )
    return "\n".join(rows)


def main():
    alloc = get_asm_push_count()
    total = sum(s[1] - s[0] for s in SEGMENTS)
    pad_total = sum(s[1] - s[0] for s in PADS)
    census = get_census()
    census_hole = sum(h[2] for h in census["holes"])
    ann = json.load(open(ANN))
    table = build_table()
    digest = hashlib.md5(table.encode("utf-8")).hexdigest()

    assert alloc == 1, f"alloc push 29CECh 命中 {alloc}，应唯一"
    assert total == TRUE_SIZE, f"段和 {total} != {TRUE_SIZE}"
    assert pad_total == 297, f"pad 合计 {pad_total} != 297"
    assert census["size"] == ANN_SIZE, "census 尺寸与注解不一致（预期 162000）"
    assert census_hole == 2895 and census["total_holes"] == 5, "census 洞面与预期 5段/2895B 不一致"
    assert ann["binary_size"] == ANN_SIZE, "注解尺寸已变，本报告需重算"

    print(f"ALLOC push 29CECh count = {alloc}")
    print(f"SEGMENTS = {len(SEGMENTS)}  SUM = {total} (0x{total:X})")
    print(f"PADS = {len(PADS)}  PAD_SUM = {pad_total}")
    print(f"CENSUS size={census['size']} holes={census['total_holes']} SUM={census_hole}")
    print(f"TABLE_MD5 {digest}")
    print("\n" + table)
    return 0


if __name__ == "__main__":
    sys.exit(main())
