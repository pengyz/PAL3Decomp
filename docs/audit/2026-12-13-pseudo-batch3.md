# 伪名第三批：`dword_` 60 条 const 化 + `asc_`/`unk_` 收尾（#709）

- 时间：2026-12-13 08:0x–09:1x；写域：`data/annotations/globals.json`、本 doc。
- 证据源：**当前** `asm/pal3/decomp/*.json` 的 `decompiled_c`（3582 份），不再用 `_disasm_cache.txt`。

## 1. `dword_` 60 条的选择口径

- 计数规则：`\bdword_X\b` 出现=引用，`dword_X =` 出现=写；取「读≥1、写=0、当前类型非 const」→ **249** 条。
- 按 `读次数降序/字典序` 取前 **60** 条（每条 source 写 `[#709] current-decomp reads=N writes=0`）。
- 排除 `dword_D8BEC4`（`pal3/src/Misc/ScriptVM.cpp` 有 `static int dword_D8BEC4;` 旧声明，改 const 会 C2371，归 #637 规则冲突）。

## 2. 落地结果（`globals.json`）

| 项 | 条数 | 说明 |
|---|---:|---|
| `const` 生效 | **58** | `const int` 57 / `const unsigned int` 1 |
| 回退 | **2** | `dword_17AD5C8`、`dword_17AD5CC`：首轮 `CCBStage.cpp:11370/11485 C2166`，写形是 `*(const int *)((char *)&NAME + v129) = ...`（地址算术写），扫描只认裸赋值漏掉；已回退 `int` 并写 source |
| `unk_` 删除 | **2** | `unk_A01B02`、`unk_A01B03`：当前 decomp 整词引用 0、类型 `int`，删条目 |
| `asc_` | 0 | 当前树 `globals.h`/`globals.json` 均 0；卡面「1 条」为旧快照，未动 |

`globals.json` 条目 2507→**2505**（仅 −2 删除；const 化不改条目数）。

## 3. 人口三行

| 时点 | 命令 | 结果 |
|---|---|---|
| claim 时（树=#707 产物，08:0x） | `grep -c '^extern ' pal3/src/globals.h` **未单独跑**（窗口被 apply 占用）；等价人口用上一轮 codegen 输出 | `Globals: 2457 in globals.h`（`/tmp/cg707b.log:285`） |
| 验收时（09:1x） | `grep -c '^extern ' pal3/src/globals.h` | **2374** |
| 验收时（同轮 codegen） | 生成器输出 | `Globals: 2455 in globals.h`（`/tmp/cg709b.log:285`） |

- 差值原因：两次生成器计数 2457→2455 = **−2**，正是删掉的 2 条 `unk_`；`grep` 与生成器计数口径不同（生成器含 vtable/thunk 等非 `extern` 行），两者不可直接相减。

## 4. 门禁（按顺序）

1. `python3 pipeline/cli.py codegen all`：`S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`（`/tmp/cg709b.log:334`）。
2. `probe_census.json`：`generated_at = 2026-12-13T08:54:34`，`231/231 ok`、`fail_own 0`。
3. `check --no-write`：`/tmp/check709b.log:92` = `0 new errors, 8 warnings — PASS`。
4. `match`：`/tmp/match709b.log:268-271` = `L1 536→536`、`semantic 47→47`（L1+sem 583→583）、`population 3485/3877` 不变、`carrier.paired 172` 不变。

## 5. 回退

- 回退点：git（`data/annotations/globals.json` 单文件，commit 前为 `505df4d7b`）。
- 单条回退方式：把该条 `type` 改回原类型，source 里 `[#709]` 后追加 `reverted: <错误行>`。
