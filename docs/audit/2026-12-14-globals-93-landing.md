# #735 落地 #734 的 93 条 data.string globals（链接收尾）

日期：2026-12-14。任务：`tsk_01M9RB67EYG2YFD54V980H`。工单：`data/status/unresolved_386_orders.json`（P1 `data.string` 93 条）。

## 1. 口径

- 只取工单 `group=data.string && priority=P1` 的 93 行，不增不减；`type=char[N]`，N 取工单 `length`（长度缺省的行不取，卡面禁猜）。
- 键为小写 8 位 VA（`0x%08x`），`category=data`，`source` 写 order 符号与 `refs` 数。
- 同 VA 已在 `literal_pool.json` 的 64 条从池中移除（否则 `POOL-GLOBAL-MUTEX`；lead seq3 已扩写域）；64 条 VA→globals 键/类型映射见 `data/status/globals_93_progress.json` 的 `pool_removed`，每条 globals `source` 带 order 符号可回溯；10 条原为 `skip` 的条目改为实型。
- 分三批 apply→export（30/30/33），每批后 `asm/pal3/ida_structs.json` 重新导出。

## 2. 落盘计数

| 项 | 前 | 后 |
|---|---:|---:|
| `globals.json` 条目 | 2535 | 2618 |
| `literal_pool.entries` | 6372 | 6308 |
| 三批 `apply_export` | — | `AE_RC=0, FATAL 0` ×3 |

## 3. 读数（同窗口链）

- `codegen all`：`/tmp/cg735.log:324` `S2 cpp: 231/231 ok | own-fail 0`。
- `link_probe`：`data/status/link_census.json` `generated_at 2026-12-14T02:59:17`，**unresolved 386→294**（−92），`[link-gate] ✓ 无链接层回归`。
- `check --no-write`：`/tmp/check735.log` `0 new errors, 8 warnings — PASS`（`[D] FAIL` 属 Invariants advisory，恒 exit 0）。
- `match`：`/tmp/match735.log:268` `L1 previous 537 -> current 536`；`:269` semantic 47→47；`:270` population matched 3490/3866→3489/3866；`:271` carrier.paired 172；`:275` 原文 `LOST UIFrameWnd::~UIFrameWnd @4438960 size=11`（十进制，= `0x43BBB0`）。

## 4. L1 537→536 归因（非本卡引入，未修复）

- LOST 原文（`/tmp/match735.log:275`）：`[L1 ratchet]   LOST UIFrameWnd::~UIFrameWnd @4438960 size=11`。`4438960` 是十进制，等于 `0x43BBB0`（`python3 -c "print(hex(4438960))"`）。
- 基线里有该 identity：`data/status/s4_baseline.json` 的 `l1_identity` 含 `['UIFrameWnd::~UIFrameWnd', 4438960, 11]`。
- 该 VA 当前注解：`data/annotations/structs/UIFrameWnd.json:58` `"0x0043bbb0"`，`name="BBB0"`、`role="complete_dtor"`、**无** `flags:["dtor"]`；文件最后一次改动是 `26d4ef5c6`（2026-12-06），早于 #727 窗口。IDB 侧在上一次 apply 后名字随注解变成 `BBB0`，identity 名字对不上 ⇒ 不再计 L1。
- 因果排除：本卡 93 条全是 `globals.json`/`literal_pool.json` 的数据条目（VA 范围 `0x56a598..0x1896d0c`，均为数据段），`0x43BBB0` 是 `.text`，不在其中；`grep -rl "4438960\|0x43BBB0\|0x0043bbb0" asm/pal3/decomp/` 无命中，即无任何 decomp 函数引用它；#735 未改 `structs/UIFrameWnd.json`。
- 时间线：该 L1 丢失在 #735 之前已出现——`/tmp/match729d.log:268`（12-13 23:17）与 `/tmp/match731k.log:268`（12-14 01:xx）均为 `previous 537 -> current 536`。#735 的 match 只是继承了同一差异。
- 结论：**不是本卡数据改动引入**；未回滚任何条目。修复需另卡改 `structs/UIFrameWnd.json:58`（名字/`flags:["dtor"]`）并重跑 apply→export，属身份卡范围（lead seq3 明确不归本卡）。

## 5. 未落地

- 0 条（93/93 全部落盘并通过 apply）；`unresolved` 余 294 均为非 data.string 组（按 #734 工单：global.sub 134、ctor_dtor 24 等）。
