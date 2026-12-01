# 命名线扩批判据复核（#165，零落地）

> 卡：`tsk_01M8MYTZGFTKMR99GS2D0R`；写域：本文件 + `data/status/naming_expansion_20261202.json`；未改注解、未跑管线。

## §0 裁决

**不能开批次3。** 三条前置条件已经满足（probe `ok=165`、#154 枚举 include 修复已生效、population `matched=1249/1364` 且未 rebaseline），但 **13 条 M 档 `candidate_name` 全为空、dry-run `plan=0`，可落地候选为 0**。扩批判据里的「生成行替换率 ≥80%」「相关 L1 变化=0」在没有任何落地样本时 **无法判定**，不能拿「前置满足」直接推出「可以扩批」。

推荐：先用探针把可落地条数做到 3–5 条，再按小批开；不要按 20 条上限开。

## §1 地板重算（时点与原文）

`python3 tools/gates/baseline_dashboard.py`（2026-11-30T08:49:43）原样关键段：

```
[probe_census] mtime=2026-11-30T03:12:14+08:00
  s2.total=229  s2.ok=165  s2.fail_own=64
  generated_at='2026-11-30T03:11:48'
[s4_baseline] mtime=2026-11-30T03:27:42+08:00
  stats.match_L1=206  match_L1_semantic=12  matched=1249  symbols=1364
  stats.partial=893  has_rebaseline=False
[compile_baseline] mtime=2026-11-27T21:43:18+08:00
  timestamp='2026-11-27T21:43:18.569916'
  s2.total=229  s2.ok=160  s2.fail_own=69
```

总错误：`probe_census.s2.results` 逐单元 `errors` 求和 = **544**（165 ok + 64 fail，229 单元）。

三份文件 mtime 分别为 03:12:14 / 03:27:42 / 11-27 21:43:18；`compile_baseline` 是旧快照，只作历史对照，不当当前地板。

`git log --oneline -5`：`a9e177b7f` 工具链整包入库 → `40da70739` UIButton → `0a8c73c59` ScriptSystemData → `1858fca14` UIStatic 152 → `1118dff48` 审计链。

## §2 #151 四组阈值逐条对照

引用：`docs/audit/2026-12-01-naming-byte-impact.md`（146 行，sha256 `28f7ed04…`）:126-130 前置、:136-139 扩批判据；`docs/audit/2026-12-01-l1-relost-verification.md`（118 行，sha256 `e7b38c36…`）。

| 阈值 | 实况 | 判定 |
|---|---|---|
| 前置① `ok≥165` | `ok=165`（probe 03:11:48） | **满足** |
| 前置② include 缺陷已修 | #159 证 19/19 回位、5 单元转 ok；census 159ok→165ok | **满足** |
| 前置③ `matched≥1232/1348` 无 rebaseline | `matched=1249/1364`，`has_rebaseline=False` | **满足（population 不缩）** |
| E1 生成行替换率 ≥80%（:136） | 无落地样本（13 条 `candidate_name` 全空） | **无法判定** |
| E2 相关 L1 变化=0（:137） | 需落地后跑 `match` 四行 ratchet；本卡零落地 | **无法判定** |
| E3 population 前后不缩（:138） | 无批次前后对照 | **无法判定** |
| E4 单批规模（:139） | 前置满足但无候选可落 | **不适用** |

**population 超出的来源（须说明）**：`git show HEAD:data/status/s4_baseline.json` 为 `symbols=1348 matched=1232 L1=204 rows=1086 l1_identity=204`；当前工作树同一文件为 `1364/1249/206 rows=1099 l1_identity=205`。差值为 symbols +16、matched +17、rows +13、L1 +2，方向一致，对应 #154「整树重生成」后 #159 核实的 19/19 L1 回位与 5 单元转 ok；不是 population 收缩。**边界**：16 个新符号未逐符号归因（无逐次 population 快照），本卡只证明「不缩且未 rebaseline」，不声称逐条等价。

## §3 用 #163 工具链真跑 13 条（原包未改）

包：`data/status/naming_batch3_packet_20261201.json`，sha256 `9d4510528a4ad851730b78569b21819859b4dd5ba7b2aa915031409e9245ee14`。

```
$ python3 tools/naming/apply_batch.py --dry-run data/status/naming_batch3_packet_20261201.json
[skip] RenderTarget 0x2c: candidate_name 为空（占位名未裁决）
...（13 条同因）...
[skip] CUtil 0x540: verdict=剔除（#152 已剔除）
...（7 条同因）...
[plan] 无可落地条目（20 条全部为占位名/未裁决）
[dry-run] 未写入任何文件
RC=0

$ python3 tools/naming/check_conflicts.py --packet data/status/naming_batch3_packet_20261201.json --batch-name batch3 all
packet=... entries=13 structs=/home/peng/workspace/PAL3Decomp/data/annotations/structs
summary: block=0 warn=0
RC=0
```

结论：契约层已通（不再需要手写适配器），但 13 条 **仍全是缺探针**，没有一条转「可落地」。#164 的 P-USM 结论（UISceneMap=1108）与这 13 条无交集（13 条类名：RenderTarget/RoleStatePanel/RoleSystem/UI3DModelNode/SkillUI/UITitle/ScriptVM/UIScenePanel，无 CG_UI/UISceneMap），不能解锁任何一条。

## §4 推荐批大小与选条规则

- 规则：`expected_value ÷ 探针成本`；13 条 EV 全为 0.306，按探针成本升序（byte/raw 扫描=1，ctor+vtable 指针=2），成本同按 `access_sites` 升序。
- Top5（全为成本 1）：

| # | 成员 | EV | 成本 | 探针 |
|---|---|---|---|---|
| 1 | UIScenePanel 0x2b60 | 0.306 | 1 | `cmp byte ptr [reg+0x2b60],0`（2 访问点） |
| 2 | RoleStatePanel 0x174 | 0.306 | 1 | `[reg+0x174]` 任意访问（4） |
| 3 | UI3DModelNode 0xf4 | 0.306 | 1 | byte cmp/mov（7） |
| 4 | UI3DModelNode 0x5c | 0.306 | 1 | byte cmp/mov（9） |
| 5 | ScriptVM 0xa8 | 0.306 | 1 | `[reg+0xa8]` 任意访问（41） |

## §5 三条硬判据（可直接贴进下一张卡 checklist）

1. **L1 变化=0**：落地后单跑 `match`，`[L1 ratchet] previous→current` 四行里 L1 不回退且 `previous==current`；再比 `s4_baseline.json` rows：本批成员访问函数 VA 集合的 status 变化数==0（≠0 即停批，不回滚基线）。
2. **成员覆盖率≥80%（#151 标题写「生成行替换率」，本卡按实际可测口径显式改名为成员覆盖率）**：落地成员中，在 `pal3/src` 任意 `.cpp/.h` 里出现 `this-><新名>` 的成员数 ÷ 落地成员数 ≥0.8；未出现者逐条写原因（内联/未发射/别名）。命令见下方「可执行测量」，不再给出「行替换率」这种需要分母清单却未定义的口径。
3. **冲突数**：`python3 tools/naming/check_conflicts.py --packet <包> --batch-name <名> all` 必须 `block=0`；warn 逐条记录；`block>0` 立即停批。

**可执行测量（预登记，落地后照跑）**：

```
# 成员覆盖率：每个落地成员只要能 grep -rl 命中即计 1，按成员比
for name in <落地成员新名1> <落地成员新名2>; do
  hit=$(grep -rl --include='*.cpp' --include='*.h' "this->$name" pal3/src | wc -l)
  echo "$name $hit"
done
# 通过条件：hit>=1 的成员数 >= 0.8 * 落地成员总数（不按总出现次数冒充）
# 相关 L1：落地前存 VA 集，落地后逐条比 status
python3 - <<'PY'
import json; d=json.load(open('data/status/s4_baseline.json'))
# 用落地前保存的 va 列表逐条打印 row.status/match_pct
PY
```

## §6 边界与零落地说账

- 本卡未改 `data/annotations/` 下任何文件、未跑 apply/export/codegen/probe/match、未改基线。
- `git status --porcelain data/annotations/` 有且仅有 1 行 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`（2,450B，mtime **2026-11-25 18:35**，`git log -- <该文件>` 无记录）；它是他卡退役归档的未跟踪遗留，不是本卡产物，也未删除/移动。
- 产物：本文件与 `data/status/naming_expansion_20261202.json` 两份新增。
