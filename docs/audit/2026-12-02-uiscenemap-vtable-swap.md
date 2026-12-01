# UISceneMap 换表核查（#177）：0x56B0B4 → 0x56B14C 未通过表归属核查，按卡面停手

> 结论先行：**0x56B14C 不是一个独立 vtable 的起点**（它是 0x56B140 那张 10 槽表的 slot3，表尾哨兵在 0x56B168）；`UISceneMap.json` 现挂的 `0x56B0B4` 是独立 7 槽表、槽地址全部对得上 UISceneMap 已声明的方法。因此本卡**不换表、不删表**，按 checklist 第 5 条「槽数不符即停手、不许硬凑」提交核查证据。

## 1 开工现场

| 项 | 读数 |
|---|---|
| `ps aux \| grep -E 'cli.py\|idat\|compare_pal3'` | 空（无并发行） |
| `git status --porcelain data/annotations` | ` M data/annotations/globals.json`（#173 未提交落地）、`?? archive/gbBinkVideo_retired_20261125.json`（既存） |
| `UISceneMap.json` 落地前 sha256 | `a8703e73d831c673383a8df4ea332383a6da1d8208a785f3b385dc3c4bb413a3` |
| 该文件 `vtables` 当前全文 | 1 张：`addr=0x0056b0b4`、`base=UIWnd`、slots=7（0x00445e70 / 0x00450230 Render / 0x004501a0 Update / 0x00408bd0 / 0x00445b90 / 0x00450070 _scalar_dtor_0070 / 0x00445d10） |
| 类 `binary_size` | 1108 |

## 2 表归属只读核查（命令与命中行原文）

### 2.1 谁挂 0x56B0B4

```
grep -rn "56B0B4\|0x56b0b4" data/annotations/structs/
data/annotations/structs/UISceneMap.json:357:   "addr": "0x0056b0b4",
data/annotations/structs/UIGameFrm.json:153:   ...与 UISceneMap dtor(0x450090/0x56B0B4) 不同类...
```

- 只有 `UISceneMap.json` 把 `0x56B0B4` 作为 `vtables[0].addr`；`UIGameFrm.json` 那一条是注释文本，不是挂表。
- `UIGameOver.json` **没有** `vtables` 字段（脚本枚举：`size 232, methods 7, bases [UIFrameWnd@0]`，无表条目）⇒ #174 所说「0x56B0B4 归 UIGameOver」在注解层没有落地，只存在于文字结论里。

### 2.2 谁挂 0x56B14C / 0x56B140

```
grep -rn "56b14c\|56b140" data/annotations/structs/
UIGameFrm.json:153   注释：0x450EB0 写 vtable 0x56B14C/+0x48 0x56B140
RoleAtt.json:732     "addr": "0x0056b140"（RoleAtt.vtables[0]，slots=10）
RoleAtt.json:775     注释：真表起点0x56B140(前表float边界0x56B13C)；注解0x56B14C=真表slot3错切
UISceneMap.json:341  0x00451800 source：vtable ['0x0056B140'] 槽指向本函数 ⇒ 归属 UISceneMap
```

`0x56B14C` 从未被任何 JSON 作为 `vtables[].addr`；它只出现在两条注释里，且 RoleAtt 已明确写它「=真表 slot3 错切」。

### 2.3 原始 .rdata 直读（PE 节表映射，命令见 §6）

| VA | 16 个 dword（每 4B 一个，`41400000` 为表尾哨兵） |
|---|---|
| `0x56b0b4` | `00445e70 00450230 004501a0 00408bd0 00445b90 00450070 00445d10 41400000` |
| `0x56b13c` | `41400000`（前一张表尾） |
| `0x56b140` | `00451800 00450f80 004af760 00451740 004512f0 004515e0 00451320 00445b90` |
| `0x56b160` | `00450e90 004515a0 41400000 00451c70 …` |

⇒ `0x56B140` 起连续 **10 槽**，哨兵在 `0x56B168`。`0x56B14C = 0x56B140 + 0xC`，正落在第 4 个 dword（slot3）上，**不是表起点**；这与 RoleAtt.json:732/775 完全一致。

### 2.4 槽地址归属

- `0x56B0B4` 的 7 槽中 `0x00450230`、`0x004501a0`、`0x00450070` 在 `UISceneMap.json` 的 `methods` 里分别声明为 `Render`、`Update`、`~UISceneMap`；`0x00445e70/0x00408bd0/0x00445b90/0x00445d10` 也都在该文件 methods 内。
- `0x56B14C` 起的槽（`0x451740 0x4512f0 0x4515e0 0x451320 0x445b90 0x450e90 0x4515a0`）在 `RoleAtt.json` 的 methods 内声明（如 `0x451740 ShowWindow`）。

### 2.5 写该表的 ctor/dtor

| 函数 | 指令 | 证据行 |
|---|---|---|
| `0x44FFE0`（#174 判 UIGameOver ctor，232B） | `450012 mov DWORD PTR [esi],0x56b0b4` | `_disasm_cache.txt` |
| `0x450090`（UISceneMap 链 dtor） | `4500ad mov DWORD PTR [esi],0x56b0b4` | 同上 |
| `0x450DC0`（构造 `UIGameFrm+0xF40` 子对象；调用点 `44EFB1 call 0x450dc0`） | `450E59 mov DWORD PTR [esi],0x56b14c`、`450E5F mov DWORD PTR [esi+0x48],0x56b140` | 同上 |
| `0x450EB0`（对应 dtor） | `450ED1 mov DWORD PTR [esi],0x56b14c`、`450ED7 mov DWORD PTR [edi],0x56b140` | 同上 |

## 3 四种情形对照（卡面规定的处理口径）

| 卡面情形 | 实际核查 | 处理 |
|---|---|---|
| `UIGameOver` 已挂 `0x56B0B4`、`UISceneMap` 也挂 | `UIGameOver.json` 根本没有 vtables 条目；只有 `UISceneMap` 挂 | 不适用「同表双挂」删表 |
| 全库只有 `UISceneMap` 挂 `0x56B0B4` | 是（唯一 `vtables[].addr`） | 应「换成 0x56B14C」——但目标不是表起点，**不能换** |
| `0x56B14C` 已被别类挂 | 没有 JSON 挂它；但它是 `0x56B140`（RoleAtt 10 槽表）的 slot3 | **停手** |
| `0x56B14C` 槽数与 `UISceneMap` 已知方法数不符 | 7 槽全部是 RoleAtt 声明的方法；UISceneMap 的 7 槽在 `0x56B0B4` 上已经自洽 | **停手**（checklist 第 5 条） |

## 4 未解矛盾（留给表级裁决，不在本卡硬凑）

`0x450DC0` 构造的是 `UIGameFrm+0xF40` 上的子对象（#164 认定该槽就是 UISceneMap、宽 0x454=1108），它写的却是 `[esi]=0x56B14C`、`[esi+0x48]=0x56B140`。两种解释都不能在本卡内排除：

1. `0x450DC0` 构造的类不是 UISceneMap（而是另一个 1108B 类），`0x56B14C` 是它的主表 —— 但原始 .rdata 显示该地址不是表起点；
2. `0x56B14C` 是某种「主/次 vptr 指向同一张 10 槽表不同切片」的布局 —— 但 MSVC6 的 vtable 以 `41400000` 结尾，切片读法会把 RoleAtt 的槽错算给 UISceneMap。

⇒ 建议单开「UISceneMap / RoleAtt / 0x450DC0 三方表归属裁决」卡（写域只读 + doc），用 vtable 槽的函数体访问偏移做类尺寸判据，再决定谁该换表。本卡不做此裁决。

## 5 card_gate 三段读数（零改动基线）

见 §7 实跑记录（`check` 与 `card_gate all --only pal3/src/Misc/UISceneMap.cpp` 的原文）。

## 6 复跑命令

```bash
# 原始 .rdata 直读（无需 IDA）
python3 - <<'EOF'
import struct
data=open('original/PAL3.exe','rb').read()
e=struct.unpack_from('<I',data,0x3c)[0]; n=struct.unpack_from('<H',data,e+6)[0]; opt=e+24
base=struct.unpack_from('<I',data,opt+28)[0]; so=opt+struct.unpack_from('<H',data,e+20)[0]
secs=[]
for i in range(n):
    o=so+i*40; vs,va,rs,rp=struct.unpack_from('<IIII',data,o+8); secs.append((va,vs,rp,rs))
def read(va,n):
    rva=va-base
    for sva,vs,rp,rs in secs:
        if sva<=rva<sva+max(vs,rs): return data[rp+rva-sva:rp+rva-sva+n]
for v in range(0x56b0b4,0x56b0d4,4):
    print(hex(v), '%08x'%struct.unpack_from('<I',read(v,4))[0])
for v in range(0x56b140,0x56b16c,4):
    print(hex(v), '%08x'%struct.unpack_from('<I',read(v,4))[0])
EOF
# 表归属
grep -rn "56B0B4\|0x56b0b4\|56b14c\|56B14C\|56b140\|56B140" data/annotations/structs/
```

## 7 门禁实跑（原文）

零改动基线，`python3 tools/gates/card_gate.py all --only pal3/src/Misc/UISceneMap.cpp` 原文：

```
=== check ===
RC=0
0 new errors + 31 frozen(advisory), 112 warnings — PASS
=== probe (scoped) ===
RC=0  cmd=PROBE_ONLY=pal3/src/Misc/UISceneMap.cpp pipeline/probe_compile.py s2 --out /tmp/card_gate_probe_mm8v8r6t.json
probe units=1 total_errors=0
pal3/src/Misc/UISceneMap.cpp   ok   errors=0
=== match ===
RC=0
[L1 ratchet] previous 207 -> current 207
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 219 -> 219)
[L1 ratchet] population: previous matched=1273/1389 -> current matched=1273/1389
[L1 ratchet] coverage: previous carrier.paired=105 -> current 105
rebaseline: null
LOST (0)
=== summary ===
rc: check=0 probe=0 match=0
verdict: GREEN
```


## 8 回滚方式

本卡零改动：`git status --porcelain data/annotations/structs/UISceneMap.json` 输出为空、sha256 与 §1 相同即可确认；无需回滚。
