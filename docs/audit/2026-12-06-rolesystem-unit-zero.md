# RoleSystem.cpp 12 条 C2109/C2106 逐条归因（#482）

日期：2026-12-06 02:1x
范围：`pal3/src/Role/RoleSystem.cpp` 当前树（census `2026-12-06T01:02:30`，229/193/36，sum167）。
写域：`data/annotations/structs/RoleSystem.json` + 本文档。

## 1. 结论（先给判定）

12 条全部是**生成端形态**，注解层 0 条可修：

- 5 对 C2109+C2106（2040/2089/2095/2110/2117）：`reg_EDI[2] = _ET1;` / `reg_EAX[1|2] = _ET1;`——
  `reg_EAX`/`reg_EDI` 在函数内声明为 `unsigned long` 标量（RoleSystem.cpp:703/1650/1652），却按数组写下标；
  RHS 是 `_ET1` 占位宏（生成端 I1 约定，只读语义）。
- 2 条 C2109（6267/6268）：`v6 = 0x3[v2] - 1;` / `if ( 0x3[v2] == 1 )`——地址字面量作数组基。

两条都不是成员类型/偏移问题，改 `RoleSystem.json` 不会改变这两类形态；需要生成端规则（stage5_fixup）。

## 2. 逐条表

| # | 行 | 码 | 生成源码 | 真实类型依据 | 责任层 |
|---|---|---|---|---|---|
| 1 | 2040 | C2109+C2106 | `reg_EDI[2] = _ET1;` | 同函数 `unsigned long reg_EDI`（:1652） | 生成端 |
| 2 | 2089 | C2109+C2106 | `reg_EAX[1] = _ET1;` | 同函数 `unsigned long reg_EAX`（:1650） | 生成端 |
| 3 | 2095 | C2109+C2106 | `reg_EAX[2] = _ET1;` | 同上 | 生成端 |
| 4 | 2110 | C2109+C2106 | `reg_EAX[1] = _ET1;` | 同上 | 生成端 |
| 5 | 2117 | C2109+C2106 | `reg_EAX[2] = _ET1;` | 同上 | 生成端 |
| 6 | 6267 | C2109 | `v6 = 0x3[v2] - 1;` | 字面量 0x3，非指针 | 生成端 |
| 7 | 6268 | C2109 | `if ( 0x3[v2] == 1 )` | 同上 | 生成端 |

## 3. 修法（生成端，需扩写域）

`pipeline/gen/stages/stage5_fixup.py`：

- 写形下标：`(?<![\w>.])reg_([A-Z]+)\[([^\[\]]+)\]\s*=` → `((_DWORD *)reg_\1)[\2] =`
- 字面基下标：`(?<![\w>])(0x[0-9A-Fa-f]+)\[([^\[\]]+)\]` → `((_DWORD *)\1)[\2]`

## 4. 机制验证（/tmp/t482x，VC6 合成 TU）

同形片段 direct compile：

```
a.cpp（改前）: C2109, C2106, C2109, C2106, C2109
b.cpp（改后）: （0 错）
```

## 5. 边界

- 本文档只做归因，不改注解；`RoleSystem.json` 0 改动。
- 同单元其余 5 条（1135/1150 C2679、2012 C2660、4073 C2110、7178 C2440）不在本卡 12 条内，未处理。

## 6. 落地（生成端，lead seq6 已批扩写域）

`pipeline/gen/stages/stage5_fixup.py` 追加（`fix_reg_subscript_reads` 调用之后一行）：

- `_RE_REG_PTR_INDEX_WRITE = r'(?<![\w>.])reg_([A-Z]\w*)\[([^\[\]]+)\]\s*(=(?!=))'` → `((_DWORD *)reg_\1)[\2] \3`
- `_RE_LITERAL_BASE_INDEX = r'(?<![\w>])(0x[0-9A-Fa-f]+)\[([^\[\]]+)\]'` → `((_DWORD *)\1)[\2]`
- 独立开关（默认开）：`PAL3_DISABLE_482_REG_WRITE_SUB=1`、`PAL3_DISABLE_482_LITERAL_BASE_SUB=1`
- 不该匹配：`x->reg_EAX[1]`（成员链，lookbehind 排除 `.`/`>`）、读形（#419 已处理）、非字面量基 `v6[v2]`（真数组/指针，必须走注解）

单测：`tests/test_reg_write_subscripts.py` 5 passed（每条规则修正例 + 不误伤例）。

## 7. 两态（同树、持锁、均跑完整 codegen+probe）

| 态 | generated_at | 单元 | ok | own-fail | 错误总数 | RoleSystem C2109/C2106 |
|---|---|---|---|---|---|---|
| OFF（两开关=1） | 2026-12-06T02:31:39 | 229 | 193 | 36 | 161 | 7 / 5（共17错） |
| ON（默认） | 2026-12-06T02:36:06 | 229 | 193 | 36 | **148** | **0 / 0**（共5错） |

- `ok→fail = 0`（OFF/ON ok 集完全一致，逐单元比对）；RoleSystem 17→5，12 条目标全消。
- 其余错误减少来自同一批规则命中其它单元的 reg 写形/字面基（free_functions 51→15 等），属预期收益，未新增错误。
- `check_annotations`：`0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- `codegen all` 退出码 1 归因：`regression_detector` 对 **2026-11-27 旧 baseline** 的既有漂移（`_ns_udts.h 18→27`、UIScene 1→3、CCBMagicWindow 等），本卡 OFF/ON 两态完全相同，非本卡引入。
- 注解 diff：`RoleSystem.json` **0 改动**（本卡结论：注解层 0 条可修）。
