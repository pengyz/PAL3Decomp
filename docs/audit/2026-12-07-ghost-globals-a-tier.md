# 幽灵全局 A 档首批删除（10 条）验证记录（rev4，按 lead 口径 b）

日期：2026-12-07｜任务：#548 `tsk_01M98C29V7JS4BK6F4WG1P`

## 1. 筛选判据与输入

- 输入：`data/status/ghost_globals.json`（#547 产物，`population=2440`、`rows=72`）的 `rows` 前 10 条。
- 判据（与 #547 一致）：全局 type 为非指针宿主对象，宿主 `structs/<T>.json` 的成员 offset 精确等于 `addr−host_addr`，成员类型与全局声明兼容，且至少 1 条 decomp 原文。
- 逐条见 §2；本批 10 条全为 exact 匹配。

## 2. 首批 10 条

| # | 伪全局 | 地址 | 宿主全局 | 宿主类 | 偏移 | 宿主成员 | 成员类型 | 匹配 |
|---:|---|---|---|---|---:|---|---|---|
| 1 | dword_C10A1C | 0xc10a1c | g_palScript | PalScript | 0xb4 | m_unk_0xB4 | unsigned int | exact |
| 2 | dword_C10A20 | 0xc10a20 | g_palScript | PalScript | 0xb8 | m_unk_0xB8 | unsigned int | exact |
| 3 | dword_C10A28 | 0xc10a28 | g_palScript | PalScript | 0xc0 | m_unk_0xC0 | unsigned int | exact |
| 4 | dword_C10A38 | 0xc10a38 | g_palScript | PalScript | 0xd0 | m_unk_0xD0 | unsigned int | exact |
| 5 | dword_C10A48 | 0xc10a48 | g_palScript | PalScript | 0xe0 | m_unk_0xE0 | unsigned int | exact |
| 6 | dword_C10A4C | 0xc10a4c | g_palScript | PalScript | 0xe4 | m_unk_0xE4 | unsigned int | exact |
| 7 | dword_C10A50 | 0xc10a50 | g_palScript | PalScript | 0xe8 | m_unk_0xE8 | unsigned int | exact |
| 8 | dword_C10A88 | 0xc10a88 | g_palScript | PalScript | 0x120 | m_unk_0x120 | unsigned int | exact |
| 9 | dword_C10A98 | 0xc10a98 | g_palScript | PalScript | 0x130 | m_unk_0x130 | unsigned int | exact |
| 10 | dword_C10A9C | 0xc10a9c | g_palScript | PalScript | 0x134 | m_unk_0x134 | unsigned int | exact |

## 3. 改动与基线

- 只删 `data/annotations/globals.json` 的 10 个键：**2437→2427**；`git diff --numstat` = `0 60`（60 删 0 增，定点删块、保留原格式）。
- 基线备份 `/tmp/globals_548_before.json` 为 2437 条，sha256 `fd8b46cf69a196140ca7fa6b12139956749fc673ef09b9201ae9ae1555961358`。2440 是 #549 清理前的旧值，不是本卡起点。
- 未改 `data/annotations/structs/**`：`git diff --stat data/annotations/structs | wc -l` = **0**；`asm/pal3/ida_structs.json` 的 `git status` 为空；未手工改 `pipeline/**`、`pal3/src/**`。

## 4. 两态读数（按 lead seq8 口径 b）

### 4.1 id 与 check/probe

| 指标 | 删除前 | 删除后 |
|---|---:|---:|
| `probe_census.s2` | 229/197/32 | 229/**204**/25/0 |
| `generated_at` | 2026-12-07T23:12:57 | **2026-12-08T00:18:15** |
| `check` | 0 new + 17 frozen, 51 warnings | 0 new + 17 frozen, 59 warnings — PASS |

`ok` 不降（197→204），`check` 仍 `0 new + 17 frozen`。warnings 51→59 来自同窗口他人注解，不是本批。

### 4.2 本批判据（替代旧 checklist3 的 globals 行数口径）

本批 10 个名字在生成树中本来就没有 extern（这 10 条属于 A 档 72 条里“不在 h”的 50 条），所以**不以 `globals.h/.cpp` 行数下降作为本批判据**。改用：

1. 10 名在 `globals.h`、`globals.cpp`、`pal3/src` 全树均 **0 命中**（实跑 `grep -rnw <name> pal3/src | wc -l`，10/10 为 0）；
2. 两态 `check` 与 `probe` 的 `generated_at/ok/fail/sum` 对照（§4.1）。

### 4.3 生成行数观测值（不归因本批）

- 观测：`globals.h` 2971→2930，`globals.cpp` 2860→2862（最终树，00:18）。
- 这**不是本批收益**：备份 `globals.h`（2971 行）与 `globals.cpp`（2860 行）对这 10 个名字均 0 命中，删它们不可能改变行数。同期 #549/#550/#551 等卡在共享树重生成，行数变化归同窗口他人改动；本卡不主张任何行数下降。
- rev3 曾把第一次 codegen 观测到的 `2971→2913（−58）` 记为本卡收益，经 QA 复核确认归因错误，rev4 已撤回。

## 5. 引用检查与回滚

10 个名字在 `pal3/src` 全树 0 命中，probe 无相关 C2065/C2039；本批 **0 条回滚**。

## 6. 边界

- 生成器读 IDB `_globals`，删注解必须 `apply→export` 才进生成树；本卡执行 `tools/run_apply_export_idalib.py` RC=0，最终 `asm/**` 无 git 改动。
- rev4 过程中曾按 QA 建议 (a) 试删 8 条“h 中有 extern”的条目，lead seq8 裁定走 (b) 后已全部回退；最终 `globals.json` 只含首批 10 条删除（2427）。
- checklist3/5 在 rev3 如实标 false 是正确动作（cpp 行数未降、`diff -rq` 无法隔离共享树并发），rev4 按 lead 口径改判据，不掩盖。
- 命令日志：`/tmp/apply548.log`、`/tmp/cg548b.log`、`/tmp/probe548c.log`、`/tmp/check548b.log`。
