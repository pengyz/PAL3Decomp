# globals.h 过程紧凑记录与总体复核

> doc-only。只读 `pal3/src/globals.h`、`data/annotations/globals.json`、任务账/提交记录与本机 codegen 日志；未改注解、未跑 apply/export/codegen/probe。

## 0. 结论

- 当前 `globals.h` 的 `extern` 声明 **2,376** 条（`grep -c '^extern '`），`globals.json` 条目 **2,507** 条（其中 `skip=true` 35 条）。
- `globals.h` 的旧总数 **2,908**（#689 开工前，来自该卡 checklist）到当前 **2,376**，净减 **532**（**符号级**；生成器计数另见 §3）。
- 可复算的批次账（**符号级**）：**#674/#680/#691/#692/#705 不改符号数**；#689 **−477**、#700 **−35**、#701 **−20**；另有 **81** 是 `globals.json` 注解名/生成器计数与 `^extern` 符号的固定差（分解见 §2），不是删除动作。
- 5 条过程记录存在“标题/卡面数字与落盘结果不一致”，见 §4；其中 4 条是旧快照/旧卡面，1 条是标题与正文冲突。

## 1. 批次时间线（按卡）

| # | 日期 | 卡 | 入口方式 | 本批动作 | `extern` 收益 | 门禁/读数（当时） |
|---|---|---|---|---|---|---|
| 1 | 12-11 | #674 | 注解类型 | `byte_*` 前 100 条 `char/int→unsigned char` | 0 | check `0 new`；S2 231/231 |
| 2 | 12-11 | #666 | 注解新增 | `.data` forced 全局 94 条逐条落注解（64 落/30 带因） | 0 | 该卡只做注解落位 |
| 3 | 12-12 | #689 | 生成器退役 | 删除 `_forced_global_entries()`，header 只从注解来 | **−477** | S2 231/231；check 1 new（IID 假阳性）；生成器自报 2512 |
| 4 | 12-12 | #680 | 注解删除/池迁移 | 62 条 `.rdata` 处置（50 池接管/12 表保留）+21 条 never_emitted 去向 | 0 | `forced_reduced=0`；globals.cpp 2854→2854；S2 231/231 |
| 5 | 12-13 | #691 | 分类（只读） | `byte_*` 448 标量写者取证 | 0 | 未改 globals |
| 6 | 12-13 | #692 | 分类（只读） | `word_/flt_/unk_` 257 条分四档 | 0 | 未改 globals |
| 7 | 12-13 | #700 | 注解删除/const | `unk_` 35 条删；`flt_` 49 条改 `const float` | **−35** | 231/231；check 0 new；2477（生成器计数） |
| 8 | 12-13 | #701 | 注解删除 | `asc_` 20 条删；`stru_` 11 条留证/改类型 | **−20** | 231/231；check 0 new；2396→2376 |
| 9 | 12-13 | #705 | 注解 const | `dword_/off_` 44 条只读改 `const` | 0 | 231/231；L1 536→536 |
| 10 | 12-13 | #702 | 取证 | `byte_` 写者证据 | 0 | 未改 globals |
| 11 | 12-13 | #703 | 取证（doc-only） | `byte_` 写者证据 doc 版 | 0 | 未改 globals |
| 12 | 12-13 | #706 | 工单（doc-only） | `byte_` 落地计划 | 0 | 未改 globals |
| 13 | 12-13 | #707 | 未开工 | 第二批 `dword_/off_`+`byte_` 元数据 | 0 | pending |

## 2. 2,908 → 2,376 对账

| 步骤 | 动作 | 计数 | 说明 |
|---|---|---:|---|
| 起点 | #689 开工前 `^extern` | 2,908 | #689 checklist 记录；仓库无该时点快照文件 |
| −477 | #689 退役 forced 合成 | 2,431 | `2,908 − 477 = 2,431`；#689 doc 的 2,512 是生成器自报，不是符号数 |
| −35 | #700 删 `unk_` 条目 | 2,396 | `2,431 − 35 = 2,396`；#701 开工读 `grep -c '^extern '`=2,396 |
| −20 | #701 删 `asc_` 条目 | 2,376 | `2,396 − 20 = 2,376`；`docs/audit/2026-12-13-asc-stru-batch.md:26` |
| 终点 | 当前 `^extern` | **2,376** | 本记录复跑 `grep -c '^extern ' pal3/src/globals.h` |

**符号级 81 分解**：2,507 条注解（`globals.json`）去掉 50 条 `type=='skip'` 后为 2,457；2,457 − 2,376 = **81**。这 81 = **79 个注解名在 `globals.h` 没有 `extern` 行**（例：`KEEP_dword_0205C`、`g_nRoleSystem_58B38C`、`g_nPCMode`）+ **2 个重名折叠**（`aFailToCreateWe` 同名 2 条、`aNewFailedAtCre` 同名 2 条，各只发 1 行）。81 是符号/生成器计数口径差，不是删除动作，也不是新缺口。

## 3. 当前快照（复跑时点）

| 指标 | 值 | 命令 |
|---|---:|---|
| `globals.h` 总行 | 2,463 | `wc -l pal3/src/globals.h` |
| `extern` 声明 | **2,376** | `grep -c '^extern ' pal3/src/globals.h` |
| `globals.json` 条目 | **2,507** | `python3 -c "import json;print(len(json.load(open('data/annotations/globals.json'))))"` |
| 其中 `skip=true` | 35 | 同上，统计 `v.get('skip') is True`；这是注解层“跳过”标记 |
| 生成器 `type=='skip'` | 50 | `globals.json` 中 `v.get('type') == 'skip'`；生成器 2,457 = 2,507 − 50，与上一行 35 不是同一语义 |
| `dword_*` | 697 | `grep -oE '\bdword_[A-Za-z0-9_]+' pal3/src/globals.h | sort -u | wc -l` |
| `byte_*` | 479 | 同上 |
| `word_*` | 169 | 同上 |
| `off_*` | 105 | 同上 |
| `flt_*` | 51 | 同上 |
| `stru_*` | 11 | 同上 |
| `unk_*` | 2 | 同上 |

## 4. 五条不可信/已废弃记录

| # | 记录 | 原文/卡面 | 与落盘冲突 | 判定 |
|---|---|---|---|---|
| 1 | `docs/audit/2026-12-12-retire-forced-globals.md:38` | `globals.h` 条目 **2,512** | 当前 `^extern` 2,376；2512 是 #689 当时快照，不是最终值 | **历史快照，不可当最终** |
| 2 | `docs/audit/2026-12-13-asc-stru-batch.md:8` | 卡面 `asc_`25+`stru_`38=63 | 当前树 `asc_`20+`stru_`11=31；该行自己已写“旧口径” | **卡面数字过期，不可复现** |
| 3 | `docs/audit/2026-12-12-word-flt-unk-batch.md:30-33` | `word_`171/`flt_`51/`unk_`37，三前缀 259→224 | 当前 `word_`169/`flt_`51/`unk_`2=222；原文已标“并发漂移” | **旧快照，不可当当前** |
| 4 | `docs/audit/2026-12-11-globals-batch3.md:1` | 标题“`.rdata` 62 条去 forced” | 同文 `:7` 与 `data/status/globals_batch3_landing.json` 均写 `forced_reduced=0`；forced 仍 156/62 | **标题不可信，正文已修正** |
| 5 | `#678` 卡面 | 池残余 **259** 条 | 当前树复算 **274** 条仍引用/79 无引用；lead seq3 已按 274 交 | **旧中间态，已废弃** |

## 5. 复核命令

```bash
grep -c '^extern ' pal3/src/globals.h
python3 - <<'PY'
import json
d=json.load(open('data/annotations/globals.json'))
print('globals.json',len(d),'skip',sum(1 for v in d.values() if v.get('skip') is True))
PY
grep -oE '\b(dword|byte|word|off|flt|stru|unk)_[A-Za-z0-9_]+' pal3/src/globals.h | cut -d_ -f1 | sort | uniq -c
git log --date=short --format='%h %ad %s' -- data/annotations/globals.json pal3/src/globals.cpp | head -15
grep -n 'Globals: .*globals.h' /tmp/cg700b.log /tmp/cg701.log
```

## 6. 边界

- 只新增本文件；未改 `globals.json`、`globals.h`、`globals.cpp`、pipeline、pal3/src 生成树。
- 未跑 apply/export/codegen/probe/match；所有数字来自只读文件/既有日志/已提交卡记录。
- “2,908”没有对应时点文件可 `git show`，只能引用 #689 卡记录；这是本记录的最大证据边界。
- 81 已按 QA 复算分解为 **79 个注解名无 `extern` 行 + 2 个重名折叠**（§2）；若后续要逐符号闭环，需另开只读账（不在本卡写域）。
