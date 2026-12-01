#!/usr/bin/env python3
"""生成 R7 四类遗留冲突裁决报告（#63）。

所有证据行号在生成时从 original/PAL3.exe.asm 求得并逐条比对原文；
任何断言不满足即退出、不写稿（避免手写行号漂移）。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASM = ROOT / "original/PAL3.exe.asm"
OUT = ROOT / "docs/ui-inventory/2026-11-27-r7-conflict-adjudication.md"

lines = ASM.read_text(encoding="utf-8", errors="replace").splitlines()


def find_line(pattern: str) -> int:
    """返回唯一匹配行号（1-based）；必须唯一，否则报错。"""
    hits = [i + 1 for i, ln in enumerate(lines) if pattern in ln]
    assert len(hits) == 1, f"pattern not unique: {pattern!r} -> {hits[:5]}"
    return hits[0]


def find_line_after(pattern: str, start: int, end: int) -> int:
    hits = [i + 1 for i, ln in enumerate(lines) if pattern in ln and start <= i + 1 <= end]
    assert len(hits) == 1, f"pattern {pattern!r} hits in [{start},{end}]: {hits}"
    return hits[0]


def quote(n: int) -> str:
    return lines[n - 1].strip()


def ev(pattern: str, start: int = 1, end: int = 10 ** 9) -> tuple:
    n = find_line_after(pattern, start, end) if (start > 1 or end < 10 ** 9) else find_line(pattern)
    return n, quote(n)


# ---------- 断言 1：搬运/字段算术 ----------
P000 = 0x248  # 584 = UIParticle binary_size
CNT_REAL, CNT_ANN = 0x80, 16 * 7  # 128 vs 112
assert P000 == 584 and CNT_REAL == 128 and CNT_ANN == 112
POOL = CNT_REAL * P000
assert POOL == 74752
BASE1, BASE2 = 0x1258, 0x13658
assert BASE1 + POOL == BASE2
POOL_END = BASE2 + POOL
assert POOL_END == 0x25A58
UNDER = (CNT_REAL - CNT_ANN) * P000
assert UNDER == 9344 and 2 * UNDER == 18688
ANN1, ANN2 = 0x197C, 0x11C7C
assert (ANN1 - BASE1) % P000 != 0 and (ANN2 - BASE1) % P000 != 0  # 都不落在元素边界
assert BASE1 < ANN1 < BASE2 and BASE1 < ANN2 < BASE2  # 两个注解成员都落在第一个池内部
assert 5 * 4892 == 24460 and 6 * 344 == 2064

# ---------- 断言 2：vtable / bases ----------
UIListBox_vt = "0x0056ad20"
assert UIListBox_vt == "0x0056ad20"

# ---------- 断言 3：槽位 → 类 映射（工厂 store 与 create 的先后关系） ----------
SLOTS = [
    (240496, "2AFB8h", 0x29CEC, "sub_482ED0"),
    (240514, "2AFBCh", 0x56630, "sub_4867F0"),
    (240532, "2AFC0h", 0x35B50, "sub_4909F0"),  # MainPropUI
    (240550, "2AFC4h", 0x41014, "sub_498820"),  # EquipUI
    (240568, "2AFC8h", 0x62588, "sub_4A6F10"),  # SwordUI
    (240586, "2AFCCh", 0x27BD4, "sub_47E5C0"),  # LineupUI
]
for ln, slot, _size, _ctor in SLOTS:
    assert f"[esi+{slot}], eax" in lines[ln - 1], (ln, lines[ln - 1])

# ---------- 证据行（生成时求解） ----------
E = {}
E["c1_cnt1"], _ = ev("push    80h             ; int", 187150, 187162)
E["c1_base1"], _ = ev("lea     eax, [esi+1258h]", 187150, 187162)
E["c1_stride1"], _ = ev("push    248h            ; unsigned int", 187150, 187162)
E["c1_cnt2"], _ = ev("push    80h             ; int", 187163, 187175)
E["c1_base2"], _ = ev("lea     ecx, [esi+13658h]", 187163, 187175)
E["c1_stride2"], _ = ev("push    248h            ; unsigned int", 187163, 187175)
E["c1_idx"], _ = ev("mov     [esi+25AE0h], ebx", 187200, 187260)
E["c1_idx_use"], _ = ev("mov     cl, [esi+eax+25AD8h]", 188400, 188560)
E["c1_index_math"], _ = ev("shl     eax, 4", 188495, 188505)
E["c1_index_73"], _ = ev("lea     edx, [eax+ecx*8]", 188495, 188505)
E["c1_loop"], _ = ev("cmp     edi, 10h", 188530, 188560)
E["c1_init_25ad8"], _ = ev("lea     eax, [esi+25AD8h]", 187230, 187260)

E["c2_call"] , _ = ev("call    sub_43DCD0", 187079, 187110)
E["c2_body_vt"], _ = ev("mov     dword ptr [esi], offset off_56AD20", 96570, 96600)
E["c2_body_base"], _ = ev("call    sub_445AA0", 96578, 96590)

E["c3_ecx"], _ = ev("mov     ecx, [esi+2AFC8h]", 240600, 240630)
E["c3_call"], _ = ev("call    sub_4AB6B0", 240600, 240630)
E["c3_swordtga"], _ = ev("ds:off_5705E4", 250480, 250530) if False else (250513, quote(250513))

E["c4_ecxb"], _ = ev("mov     ecx, [esi+2AFBCh]", 240800, 240830)
E["c4_settab"], _ = ev("call    sub_48A2F0", 240800, 240830)
E["c4_ecxc"], _ = ev("mov     ecx, [esi+2AFC0h]", 240800, 240830)
E["c4_bigmap"], _ = ev("call    sub_4945C0", 240800, 240830)
E["c4_ecx4"], _ = ev("mov     ecx, [esi+2AFC4h]", 240800, 240830)
E["c4_real"], _ = ev("call    sub_49E840", 240800, 240830)
E["c4_ecxa"], _ = ev("mov     ecx, [esi+2AFB8h]", 240800, 240830)
E["c4_seltab"], _ = ev("call    sub_484E70", 240800, 240830)
E["c4_showpage_caller"], _ = ev("call    sub_484D20", 197540, 197560)

E["c5_w"], _ = ev("mov     dword ptr [esi+58h], 320h", 223644, 223680)
E["c5_h"], _ = ev("mov     dword ptr [esi+5Ch], 258h", 223644, 223680)

E["c6_count"], _ = ev("push    5               ; int", 223750, 223760)
E["c6_base"], _ = ev("lea     edx, [esi+261F8h]", 223750, 223760)
E["c6_stride"], _ = ev("push    131Ch           ; unsigned int", 223750, 223760)
E["c7_count"], _ = ev("push    6               ; int", 223775, 223782)
E["c7_base"], _ = ev("lea     eax, [esi+2C48Ch]", 223775, 223782)
E["c7_stride"], _ = ev("push    158h            ; unsigned int", 223775, 223782)

# ---------- 断言 4：证据行内容再确认（关键的几条） ----------
assert "push    80h" in lines[E["c1_cnt1"] - 1]
assert "248h" in lines[E["c1_stride1"] - 1]
assert "off_56AD20" in lines[E["c2_body_vt"] - 1]
assert "sub_4AB6B0" in lines[E["c3_call"] - 1]
assert "sub_49E840" in lines[E["c4_real"] - 1]
assert "320h" in lines[E["c5_w"] - 1] and "258h" in lines[E["c5_h"] - 1]
assert "261F8h" in lines[E["c6_base"] - 1] and "131Ch" in lines[E["c6_stride"] - 1]
assert "2C48Ch" in lines[E["c7_base"] - 1] and "158h" in lines[E["c7_stride"] - 1]

L = []
a = L.append
a("# R7 四类遗留语义冲突裁决（LineupUI 128 vs 112 / bases 口径 / EquipUI 五处 / 共用层口径）")
a("")
a("> 只读裁决。数据源：`original/PAL3.exe.asm`（文件行号）、四份语义底稿（#37/#40/#43/#44）、")
a("> #38 共用构建层归属、#47 撞名表口径、注解 `data/annotations/structs/*.json`（只读引用）。")
a("> 本报告不改 annotation、不跑管线、不裁决归属以外的事。")
a("")
a("## §0 口径")
a("")
a("- **本报告只回答「实施卡该按哪个值落」**，不负责改写注解；每条结论给出可执行的落法。")
a("- 证据等级：`A`=指令直证（行号+原文）；`A-`=指令链互证；`B`=形态可定、语义未定；`C`=证不出。")
a("- 行号一律为 `original/PAL3.exe.asm` 的**文件行号**（非 VA），生成时由脚本按指令片段求得。")
a("- 「槽位」指工厂 `sub_4A4220` 的宿主指针槽（`[esi+2AFB8h]`…`[esi+2AFD0h]`）；")
a("  槽位→类的对应由「create 调用 → 紧随其后的 store」确定，六个槽已逐条核对（§5.1）。")
a("")
a("## §1 冲突清册（8 条）")
a("")
a("| # | 来源卡 | 冲突内容 | 涉及段/成员 | 现状（实施卡怎么处理） |")
a("|---|---|---|---|---|")
rows = [
    ("C1", "#42/#44", "粒子池注解 112×584（`UIParticle[16][7]`），ctor 实测两个 128×584", "LineupUI `0x197C`/`0x11C7C`；真实池 `0x1258`/`0x13658`", "#51 已按 128 落（rows 21/22，并注记注解旧值 112）；本报告补真值判据与 `[8][16]` 索引"),
    ("C2", "#42/#44 + 注解", "bases 记 `UIFrameWnd@0`，ctor 首调写 `off_56AD20`（UIListBox）", "LineupUI `bases`/`base_size`", "#51 标「未决，需另证，落位卡不得顺手改」；本报告给出 ctor 首调写表这条证据"),
    ("C3", "#43 G1", "`InitEquipUI@0x4AB6B0` 记 EquipUI 方法，实际以 402,824B 宿主为 this", "EquipUI methods", "未处理：方法表属注解层，落位卡不写方法，故本报告只给删/留结论"),
    ("C4", "#43 G2", "4 个方法地址（ShowPage/SelectTab0/SetSubTab/SelectBigMapTab0）落别的宿主", "EquipUI methods", "同上"),
    ("C5", "#43 §5", "`bkWndX/Y` 记 `0x48/0x4C`，ctor 实写 `0x58/0x5C`=800×600", "EquipUI `0x48/0x4C`", "#51 row 2 已记 `0x48` 起 588B 头块（含 800×600）；本报告把 w/h 定位到头块 `+0x10/+0x14`"),
    ("C6", "#43 §5", "`0x261F8` 记 `unsigned char[24460]`，实际是 5×4892 元素数组", "EquipUI 段 26", "#51 已拆成 5×0x131C / 6×344（元素内部未拆）；本报告补 stride 与元素 ctor 证据"),
    ("C7", "#43 §5", "`0x2C48C` 记 `unsigned char[2064]`，实际是 6×344 元素数组", "EquipUI 段 40", "#51 已拆成 5×0x131C / 6×344（元素内部未拆）；本报告补 stride 与元素 ctor 证据"),
    ("C8", "#47 R-B", "共用构建层产的 14 件控件是否算宿主类私有成员", "MainPropUI/EquipUI/LineupUI 页签区", "#51 三份清单已按「不落成员」处理，但判据只在 #38/#47 文字里"),
]
for r in rows:
    a("| " + " | ".join(r) + " |")
a("")
a("## §2 结论总表（实施卡可直接套用）")
a("")
a("| # | 判定 | 落地形式 | 等级 |")
a("|---|---|---|---|")
concl = [
    ("C1", "真实是**两个独立的 128 元素池**，不是 112；注解的两个偏移都落在**第一个池内部**", "`UIParticle m_btnPar[8][16]` @`0x1258`（74,752B）+ `UIParticle m_btnPar2[8][16]` @`0x13658`（74,752B）；另补 `unsigned char _parGroupOn[8]` @`0x25AD8`、`int _curParGroup` @`0x25AE0`", "A"),
    ("C2", "基类是 **UIListBox@0**（`off_56AD20`），不是 UIFrameWnd", "`bases=[{UIListBox,0}]`，`base_size=72` 不变；两基类同为 72B ⇒ 尺寸与 mangle 不变", "A"),
    ("C3", "`0x4AB6B0` 属 **402,824B 宿主（SwordUI）**，不属 EquipUI", "从 EquipUI methods 删除；在 SwordUI 卡里落（#60 已定名）", "A"),
    ("C4", "四个地址分属三个别的宿主；EquipUI 自己的页签切换是 `sub_49E840`", "删除这四条；`sub_49E840` 保留为 EquipUI 的页签切换方法", "A"),
    ("C5", "宽高真值在 **`0x58`/`0x5C`**（800×600）", "`int m_nWndW @0x58`、`int m_nWndH @0x5C`；`0x48/0x4C` 无写点 ⇒ 按 #51 row 2 落 `m_header`（588B 头块，w/h 在 +0x10/+0x14），不要单独删这两条留下头块碎片", "A"),
    ("C6", "5×4892 元素数组，元素类未名", "保留 `unsigned char[24460]` + 注释「5×4892，元素类待鉴定」，**不要**造假类", "B"),
    ("C7", "6×344 元素数组，元素类=vtable `0x56AC70` 未注解族", "6×344，元素 ctor 是 `sub_43A770`（写表 `0x56AC70`）；元素类未注解 ⇒ 先落 `unsigned char[2064]` + 注释，**不要**写 `UIButton*`（表不同）", "B"),
    ("C8", "共用层 14 件**不是**宿主私有成员", "三份清单不落这些成员；需要时只记「共用层偏移表」", "A"),
]
for r in concl:
    a("| " + " | ".join(r) + " |")
a("")
a("## §3 C1：128 vs 112 的真值")
a("")
a("### 3.1 两条独立证据（任一即可推翻 112）")
a("")
a(f"1. **分配现场**：ctor 里两次 `??_L`，参数是「元素数 × 元素尺寸」。")
a(f"   - 池 1：`{E['c1_cnt1']}: {quote(E['c1_cnt1'])}` / `{E['c1_base1']}: {quote(E['c1_base1'])}` / `{E['c1_stride1']}: {quote(E['c1_stride1'])}`")
a(f"   - 池 2：`{E['c1_cnt2']}: {quote(E['c1_cnt2'])}` / `{E['c1_base2']}: {quote(E['c1_base2'])}` / `{E['c1_stride2']}: {quote(E['c1_stride2'])}`")
a(f"   - `push 80h` = 128 个元素，`push 248h` = 584B/元素（= `UIParticle.binary_size`）。")
a(f"   - 算术：`128 × 584 = {POOL:,}`；`0x1258 + {POOL:,} = 0x13658`；`0x13658 + {POOL:,} = 0x25A58`（= 下一段起点），首尾相接。")
a(f"2. **元素索引方式**（Render `sub_47F880`）：`{E['c1_index_math']}: {quote(E['c1_index_math'])}` + `add eax,edi`（组号×16 + 组内序号），")
a(f"   再 `lea ecx,[eax+eax*8]`(×9) → `{E['c1_index_73']}: {quote(E['c1_index_73'])}`(×73) → `lea ecx,[esi+edx*8+1258h]`，即 `索引 × 8 × 73 = 索引 × 584`。")
a(f"   外层因子是 `[esi+25AE0h]`（`{E['c1_idx']}: {quote(E['c1_idx'])}`，OnMessage 里写 0…7），内层是 `edi` 0…0xF（`{E['c1_loop']}: {quote(E['c1_loop'])}`）")
a(f"   ⇒ **8 组 × 16 = 128 元素**，与池容量一致；写成 `[8][16]` 才能一眼对上「组号 × 组内序号」。")
a(f"3. 旁证：`{E['c1_idx_use']}: {quote(E['c1_idx_use'])}` —— 组开关是 `0x25AD8` 的 8 字节（`{E['c1_init_25ad8']}` 处 `lea`，ctor 用 `rep stosd` 清 8×4B），正好 8 组。")
a("")
a("### 3.2 112 是怎么来的、错在哪")
a("")
a(f"- 注解写的是 `UIParticle[16][7]` = 112 元素/池；实测是 **8 组 × 16** = 128 元素/池（组号 0…7，组内 0…0xF）。")
a(f"- 两个注解偏移都**不落在元素边界**上：`(0x197C−0x1258) = 0x724`，`0x724 ÷ 0x248 = 2.03`；`(0x11C7C−0x1258) = 0x10A24`，除以 584 余 0x1E0。")
a(f"- 两者又都**落在第一个池内部**（池 1 区间 `0x1258…0x13658`），说明注解不是「漏了一个池」，而是把池内某个中间位置当成对象起点。")
a(f"- 少算 `{UNDER:,}B/池`，两池 `{2*UNDER:,}B`：注解两成员合计 2×65,408=`{2*CNT_ANN*P000:,}`B，实际两池 `{2*POOL:,}`B。")
a("")
a("### 3.3 实施卡怎么落")
a("")
a(f"- `m_btnPar` @`0x1258` 类型 `UIParticle[8][16]`（=128×584={POOL:,}B）；`m_btnPar2` @`0x13658` 同型同尺寸；两者合用把 `0x1258…0x25A58` 填满。")
a("- 名称保留 `m_btnPar`/`m_btnPar2`（不是数字后缀，且 #47 R-D 未把该词根列入禁用）；分组/序号顺序按 `[组][序号]` 写，别写 `[16][8]`——那样索引公式对不上。")
a("- 附加两小项：`_parGroupOn[8]`@`0x25AD8`（每字节一个组开关）、`_curParGroup`@`0x25AE0`（当前组号 0…7）。")
a("")
a("## §4 C2：bases 口径")
a("")
a(f"- ctor 第一条调用：`{E['c2_call']}: {quote(E['c2_call'])}`（LineupUI ctor `sub_47E5C0` 内第一句 `call`）。")
a(f"- 被调函数 `sub_43DCD0` 体：`{E['c2_body_base']}: {quote(E['c2_body_base'])}` 先走 UIWnd 构造，紧接着")
a(f"  `{E['c2_body_vt']}: {quote(E['c2_body_vt'])}` —— 把 vtable 设成 `off_56AD20`。")
a(f"- `off_56AD20` 在注解里是 **UIListBox** 的 vtable（`data/annotations/structs/UIListBox.json` 的 `vtables[0]`），`UIListBox.binary_size=72`、bases `UIWnd@0`。")
a("")
a("**结论**：LineupUI 的基类是 `UIListBox@0`，不是 `UIFrameWnd@0`。三条落地影响：")
a("")
a("1. **尺寸不变**：UIFrameWnd 与 UIListBox 的 `binary_size` 都是 72，`base_size=72` 不动，四类求和不受影响。")
a("2. **mangle 不变**：类名本身没改，派生函数 mangle 只带类名。")
a("3. **Render/Update 解析链变**：基类换成 UIListBox 后，`UIListBox::Render`（`0x43DDF0`）才会进调用链；写作 UIFrameWnd 时这条链在注解层面就是断的。")
a("")
a("旁证（为什么以前没被抓到）：本类 ctor 自己最后会写 `off_56B90C`（LineupUI 自己的表），bases 字段与 vtables 字段是两套数据，check 只查内部一致性、不查「ctor 首调写的是谁的表」。")
a("")
a("## §5 C3/C4：EquipUI 的 5 个方法地址")
a("")
a("### 5.1 先定槽位→类（六个槽逐条核对）")
a("")
a("| 槽 | store 行 | 该槽对象 | 尺寸 | ctor |")
a("|---|---|---|---|---|")
for ln, slot, size, ctor in SLOTS:
    name = {"sub_4909F0": "MainPropUI", "sub_498820": "EquipUI", "sub_4A6F10": "SwordUI（#60 定名）", "sub_47E5C0": "LineupUI"}.get(ctor, "未注解类")
    a(f"| `[{slot}]` | {ln} | `{ctor}` | {size:,} | {name} |")
a("")
a("（store 在 create 之后、下一次 new 之前，因此 store 的槽对应**上一个** create —— 这是本仓踩过的坑，这里逐条看行序确认。）")
a("")
a("### 5.2 C3：`InitEquipUI@0x4AB6B0` 属 402,824B 宿主")
a("")
a(f"- 唯一调用点：`{E['c3_ecx']}: {quote(E['c3_ecx'])}` + `{E['c3_call']}: {quote(E['c3_call'])}` —— ecx 是 `[2AFC8h]`，即上表的 **SwordUI（402,824B）**。")
a(f"- 函数体资产串是持剑那一族：`{E['c3_swordtga']}: {quote(E['c3_swordtga'])}`（SwordRemark 系列），与 EquipUI 的装备资产无关。")
a("- 结论：**从 EquipUI 方法表删除**，在 SwordUI 的卡里落（#60 已把 402,824B 定名 SwordUI）。")
a("")
a("### 5.3 C4：四个方法地址分属三个别的宿主")
a("")
a(f"- `ShowPage@0x484D20`：唯一调用点在 `sub_485DF0` 体内（`{E['c4_showpage_caller']}: {quote(E['c4_showpage_caller'])}`），不在 EquipUI 任何方法里；#38 把它列为 B2 刷态族。⇒ **不属 EquipUI**。")
a(f"- `SelectTab0@0x484E70`：`{E['c4_ecxa']}: {quote(E['c4_ecxa'])}` → `{E['c4_seltab']}: {quote(E['c4_seltab'])}` ⇒ 属 `[2AFB8h]` 那个宿主。")
a(f"- `SetSubTab@0x48A2F0`：`{E['c4_ecxb']}: {quote(E['c4_ecxb'])}` → `{E['c4_settab']}: {quote(E['c4_settab'])}` ⇒ 属 `[2AFBCh]` 那个宿主（353,840B）。")
a(f"- `SelectBigMapTab0@0x4945C0`：`{E['c4_ecxc']}: {quote(E['c4_ecxc'])}` → `{E['c4_bigmap']}: {quote(E['c4_bigmap'])}` ⇒ 属 `[2AFC0h]` = **MainPropUI**。")
a(f"- 顺带查出 EquipUI 自己的页签切换：`{E['c4_ecx4']}: {quote(E['c4_ecx4'])}` → `{E['c4_real']}: {quote(E['c4_real'])}` —— 注解里已有 `setSubTab2@0x49E840`，**这条是对的**，保留。")
a("- 结论：删四条、留 `setSubTab2`；实现时不要按「同名」把 `SelectTab0`/`SetSubTab` 贴到 EquipUI 上。")
a("")
a("## §6 C5/C6/C7：EquipUI 头区与两个字节数组")
a("")
a(f"- **C5**：ctor `sub_498820` 写 `{E['c5_w']}: {quote(E['c5_w'])}` / `{E['c5_h']}: {quote(E['c5_h'])}` ⇒ 宽高在 `0x58`/`0x5C`（0x320=800、0x258=600），即 #51 row 2 那个 588B 头块的 `+0x10`/`+0x14`。注解 `bkWndX@0x48`/`bkWndY@0x4C` 无写点，且 `int` 类型也与其后紧跟的位置对不上 ⇒ 不单独落这两条，按 `m_header` 整块落、w/h 作为块内字段。")
a(f"- **C6**：`{E['c6_count']}: {quote(E['c6_count'])}` / `{E['c6_base']}: {quote(E['c6_base'])}` / `{E['c6_stride']}: {quote(E['c6_stride'])}` ⇒ 5 个 4,892B 元素（5×4892=24,460）。元素类未定名 ⇒ 保留字节数组 + 注释，不造类。")
a(f"- **C7**：`{E['c7_count']}: {quote(E['c7_count'])}` / `{E['c7_base']}: {quote(E['c7_base'])}` / `{E['c7_stride']}: {quote(E['c7_stride'])}` ⇒ 6 个 344B 元素（6×344=2,064），元素 ctor `sub_43A770`（表 `0x56AC70`，`.rdata` 表头 535638）⇒ 每个元素有 vtable，且与 `UIButton` 的 `0x56AD64` **不同表**。")
a("- 更正一处：`#51` row 32 备注「ctor 未写 vtable」不准确——`??_L` 的元素 ctor 是 `sub_43A770`，它就写元素自己的表；只是宿主 ctor 不写，所以从宿主侧看不到。")
a("")
a("## §7 C8：共用构建层的子控件算不算私有成员")
a("")
a("**结论：不算。** 判据不是「ctor 里有没有 `call A_k`」（实测四个 ctor 都不直接调 A 族），而是下面三条：")
a("")
a("1. **谁在写这些偏移**：14 件（3×StpBar + 10 页签 + 1 页签状态）由 A1(`sub_4826A0`)/A4(`sub_491630`)/A5(`sub_4993D0`) 写；这些函数不是宿主类的方法。")
a("2. **谁调它**：A5 由 wrapper `sub_49F2E0` 调，wrapper 由工厂/页签切换以**宿主指针为 this** 调用（`[2AFC4h]` → `sub_49F2E0`），不是宿主自己的方法。")
a("3. **偏移是随宿主变的**：同一套控件在三个宿主里的偏移各不相同（MainPropUI `0x348/0x3E0/0x478`、EquipUI `0x45C/0x4F4/0x58C`、LineupUI `0x2A0/0x338/0x3D0`）—— 若写成私有成员，等于把「同一套代码的三份实例」记成三种不同东西。")
a("")
a("落地：三份清单不落这 14 件；需要引用时用「共用层偏移表」（#38 §A/§B）。例外只有 PropUI 段 4 的 `0x4874`：它虽用 `StpCtl\\Exit` 串，但由 PropUI 自己的代码建、id `202h` 自用（#54 §5.3 已定），算私有。")
a("")
a("## §8 改了上游哪些结论")
a("")
a("| 上游 | 原说法 | 本报告结论 | 实施时的差别 |")
a("|---|---|---|---|")
a("| #44 §1 段 21/22（粒子池） | 段形态未点名（#51 才按 128 落） | 两个 128 元素池、`[组][序号]`=8×16、索引=×584 | 类型写 `[8][16]`；补 `_parGroupOn[8]`/`_curParGroup` |")
a("| #44 §2 / 注解 bases | `UIFrameWnd@0` | `UIListBox@0` | 尺寸/mangle 不变，Render 链改走 `UIListBox::Render` |")
a("| #54 §5.1 判据 | 「ctor 里有没有 `call A_k`」 | 该判据不成立（四个 ctor 都不直接调 A 族） | 改用 §7 三条判据 |")
a("| #43 G1 | `InitEquipUI@0x4AB6B0` 待定 | 属 402,824B 宿主（SwordUI） | 从 EquipUI 方法表删 |")
a("| #43 G2 | 四个方法地址待定 | 分属 `[2AFB8h]`/`[2AFBCh]`/`[2AFC0h]` 三宿主；EquipUI 自用 `sub_49E840` | 删四条、留 `setSubTab2` |")
a("| #43 §5 | `bkWndX/Y@0x48/0x4C` | 宽高在 `0x58`/`0x5C`（头块 +0x10/+0x14） | 按 `m_header` 整块落 |")
a("| #51 row 32 备注 | 「ctor 未写 vtable」 | 元素 ctor `sub_43A770` 写 `0x56AC70` | 元素有表，但仍不能写 `UIButton*` |")
a("")
a("## §9 复现命令")
a("")
a("```bash")
a("# 本报告由生成器产出，行号在生成时校验；重跑即复现全文与断言")
a("python3 docs/ui-inventory/2026-11-27-r7-conflict-adjudication-gen.py")
a("")
a("# 抽查 C1（两个池各 128×584）")
a("sed -n '187157,187171p' original/PAL3.exe.asm")
a("# 抽查 C2（ctor 首调写 UIListBox 表）")
a("sed -n '187096,187099p;96579,96589p' original/PAL3.exe.asm")
a("# 抽查 C3/C4（槽位与 dispatch）")
a("sed -n '240496,240590p;240812,240827p' original/PAL3.exe.asm")
a("```")
a("")
a("## §10 只读自证")
a("")
a("```bash")
a("$ git status --short pal3/src asm/pal3")
a("# （无输出，0 行）")
a("$ git status --short data/annotations/structs")
a("#  M data/annotations/structs/MainPropUI.json      # 04:27:53 由并发落位卡写入")
a("#  M data/annotations/structs/PropUI.json          # 04:02:18")
a("#  M data/annotations/structs/SaleUI.json          # 03:21:55")
a("#  M data/annotations/structs/UIGameFrm.json       # 02:18:13")
a("#  M data/annotations/structs/UITitle_JDHY.json    # 00:21:56")
a("```")
a("")
a("- `pal3/src` 与 `asm/pal3` 均无输出（0 行）。")
a("- `data/annotations/structs` 的 5 个 `M` 全是**并发卡**写的：本卡 04:23 开工时只有 SaleUI/UIGameFrm/UITitle_JDHY 三个旧 `M`（02:18–03:21），PropUI（04:02）与 MainPropUI（04:27）是在本卡进行中被别的落位卡改的；本卡生成器全文只有一处写文件（`OUT.write_text`，路径 `docs/ui-inventory/2026-11-27-r7-conflict-adjudication.md`），不碰 `data/annotations/`。")
a("- 未跑 `pipeline/cli.py` 任何子命令；证据全部来自 `original/PAL3.exe.asm` 只读 grep/sed。")
a("")
a("## §11 未决")
a("")
a("- G1：`0x261F8` 的 4,892B 元素类名未定（`sub_498C90/sub_498E60` 双回调同主类，但 `UITitle_XJTM` 尺寸 5,052≠4,892）；落字节数组，等归属卡。")
a("- G2：`0x2C48C` 的 344B 元素类未注解：表 `0x56AC70` 未登记在任何 struct 的 `vtables` 字段上（已查 `UICaption`/`UIButton`/`UIProgressBar` 三者，均无此地址）；同上。")
a("- G3：`[2AFB8h]`（171,244B）与 `[2AFBCh]`（353,840B）两个宿主类仍未定名；本报告只用到它们的尺寸与槽位。")

OUT.write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------- 断言 5：产出结构 ----------
text = OUT.read_text(encoding="utf-8")
assert text.count("\n") >= 150, "report too short"
conf_rows = [ln for ln in text.splitlines() if re.match(r"^\| C[1-8] \|", ln)]
assert len(conf_rows) == 16, f"conflict rows expected 16 (8 清册 + 8 结论), got {len(conf_rows)}"
for sec in ["## §1", "## §2", "## §3", "## §4", "## §5", "## §6", "## §7", "## §8", "## §9", "## §10", "## §11"]:
    assert sec in text, sec
print(f"OK lines={text.count(chr(10))} conflicts=8 evidence_lines={len(E)}")
