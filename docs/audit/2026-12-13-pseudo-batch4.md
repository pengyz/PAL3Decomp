# 伪名第四批：`dword_` 60 条 const 化（#711）

- 时间：2026-12-13 09:5x–13:3x；写域：`data/annotations/globals.json`、本 doc。
- 证据源：当前 `asm/pal3/decomp/*.json`（3582 份、6.77MB `decompiled_c`）。

## 1. 选择口径（四种写形全扫）

- 候选：`dword_` 且类型 `int/unsigned int/DWORD/UINT`，共 **659** 条。
- 写形检测（任一命中即排除）：
  1. 裸赋值 `NAME =`；
  2. 加减乘除赋值 / `++` / `--`；
  3. 地址算术写 `*(T*)((char*)&NAME + off) =`、`&NAME) =`；
  4. **绝对地址 + 索引**（#709 后补）：`*(_DWORD*)(expr + 0xVA) =`、`*(_DWORD*)(0xVA + idx) =`（VA 落在候选符号地址上，地址被折叠成常量）。
- 结果：`读≥1、写=0` **191** 条；取读次数最多的前 60。
- 排除：`dword_D8BEC4`（`ScriptVM.cpp` 有 `static int` 旧声明）；替补 `dword_C0E760`；另查 60 条在 `pal3/src` 无 `static <type> <name>` 冲突。

## 2. 落地结果

| 项 | 条数 | 说明 |
|---|---:|---|
| `const` 生效 | **56** | `const int` / `const unsigned int` |
| 回退 | **4** | `dword_C08150/C08154/C08158/C0815C`：第 4 种写形 `*(const int *)((char *)&NAME + v4*4) = ...` 落在 `scAsmDecoder.cpp:42-45`；source 记 `reverted: array-arith write` |
| 预期外 | 0 | 无其它删除/改名 |

`globals.json` 条目数不变（const 化不改条目）；`grep -c '^extern ' pal3/src/globals.h` = **2374**。

## 3. 人口三行

| 时点 | 命令 | 结果 |
|---|---|---|
| claim（2026-12-13T09:51:56） | `grep -c '^extern ' pal3/src/globals.h` | **2374**；`sha256(globals.h)` 前缀 `e83db72e…` |
| 验收（2026-12-13T13:35:58） | 同命令 | **2374** |
| 差值 | — | **0**：本批只做类型 const 化，不增删条目；4 条回退也不改条目数 |

## 4. 门禁（按顺序）

1. `apply→export`：`[runner] export done`（`/tmp/ae711b.log`）；`asm/pal3/ida_structs.json` 中 `0xc08150/54/58/5c` = `int`（13:09 实读）。
2. `codegen all --skip-probe`：树 `231` 个 cpp；生成日志 `/tmp/cg711g.log`（回归门 rc=1 仍为旧基线 `CPKTableU.h` 蒸发与既有漂移，非本批）。
3. `probe_census.json`：`generated_at = 2026-12-13T14:4x`，`231/231 ok`、`fail_own 0`。
4. `check --no-write`：`/tmp/check711g.log:92` = `0 new errors, 8 warnings — PASS`。
5. `match`：`/tmp/match711g.log:268-271` = `L1 536→536`、`semantic 47→47`、`population matched 3484/3875 → 3485/3877`、`carrier.paired 172→172`；population 变化来自并发树漂移（他人 #712 进度），已带 `[metric]` 三限定，不作本批字节回退判据。

## 5. 窗口污染与陈旧导出（本批踩过的坑）

1. **并发 codegen**：10:2x 起另一成员同时跑 `codegen all`，`pal3/src` 边写边编译，`find *.cpp` 一度 30/48；`scAsmDecoder.cpp` 的 C2166 一度被判「半生成假红」，后确认是第 4 种写形真红。
2. **陈旧导出**：只跑 `codegen` 不跑 `apply→export` 时，生成器读旧 `ida_structs.json`（const）⇒ 回退注解后仍 C2166。**判据：改 `globals.json`/`structs/*.json` 后，必须 `apply→export`，并核对 `ida_structs.json` 的 mtime 与类型晚于注解改动，再 codegen。**
3. **pgrep 自杀**：用 `pkill -f 'cli.py codegen'` 清理进程会匹配到自己的包装命令行，误杀本链；后改用脚本文件执行，避免命令行自匹配。

## 6. 回退

- 回退点：git（`data/annotations/globals.json` 单文件，本批 commit 前为 `1c054d4a5`）。
- 单条回退：`type` 改回原类型，source `[#711]` 后追加 `reverted: <错误行>`。


## 6. 返工补录（补到 60）

- 上一版 56 条被退；补选 `dword_DD893C`、`dword_DD8B3C`、`dword_DD3F3C`、`dword_DD413C`（当前 decomp 全文扫，上下文判读≥1、写形 0）。
- 第二轮链：`S2 cpp: 231/231 ok`（`/tmp/cg711b.log:334`）、`check` `/tmp/check711b.log:92` = `0 new errors, 8 warnings — PASS`、`match` `/tmp/match711b.log:268-271` = `L1 536→536`、`semantic 47→47`、`population 3485/3877→3485/3877`、`carrier.paired 172→172`。
