# 命名工具链端到端 smoke 与输入契约盘点

2026-11-30，只读盘点。结论先行：**可安全支撑 10 条/批（#140 协议上限）；G1 未补前，每批开跑前人工做一次 `landed_batches` 对账兜底，不折半**；两条 checklist 命令本身跑不通（`check_conflicts` 缺位置参数、`suggest --limit` 不存在），`suggest` 默认输出还会崩，`check_conflicts` 不查跨批重复改名——这三处是当前最该补的。

## 0. 五条命令实跑（原样尾部 + RC）

### 0.1 单测
```
$ python3 -m pytest tests/test_naming_contract.py tests/test_apply_batch.py tests/test_check_conflicts.py tests/test_suggest_context.py -q
41 passed in 0.78s
RC=0
```

### 0.2 apply_batch dry-run（#152 原始包）
```
[skip] PalScriptMgr 0x64: verdict=剔除（#152 已剔除）
[plan] 无可落地条目（20 条全部为占位名/未裁决）
[dry-run] 未写入任何文件
RC=0
```

### 0.3 check_conflicts（checklist 原命令）
```
$ python3 tools/naming/check_conflicts.py --packet data/status/naming_batch3_packet_20261201.json --batch-name smoke
check_conflicts.py: error: the following arguments are required: kind
RC=2
```
加位置参数 `all` 后：
```
packet=data/status/naming_batch3_packet_20261201.json entries=13 structs=.../data/annotations/structs
summary: block=0 warn=0
RC=0
```

### 0.4 suggest（checklist 原命令）
```
$ python3 tools/naming/suggest.py --limit 20
suggest.py: error: unrecognized arguments: --limit 20
RC=2
```
改 `--top 20` / `--class CCBUI --top 5`（非 --json）：
```
KeyError: 'not_in_pdb_classes'
File ".../tools/naming/suggest.py", line 539, in print_batch
RC=1
```
`--json --top 20` 可跑：`RC=0`，输出 JSON（batch() 的 meta 有 `not_in_pdb_classes_tool`，print_batch 却读 `not_in_pdb_classes`，键名对不上）。

### 0.5 baseline_dashboard
```
3. struct_holes 有两套口径：struct_holes_20261125 给总洞，arena_registry 给 arena/真洞拆分；两列并列，不互相替代。
4. check 的 frozen advisory 与 compile_baseline 的 fail 是两条门禁，不合并成一个数字。
== 旧→新差异 ==
无旧快照（--against 未提供）：未提供 --against：如需旧→新，请用上一份 --save 的 JSON
RC=0
```

## 1. 输入契约表（仓库里实际存在的 4 个包）

| 文件 | 顶层形状 | apply_batch --dry-run | check_conflicts ... all | 判定 |
|---|---|---|---|---|
| `naming_batch3_packet_20261201.json` | meta/landed_batches/packets/stats/summary，20 包 | RC=0；13 条 skip（candidate_name 空）、7 条 skip（verdict=剔除），plan=0 | RC=0，entries=13，block=0 warn=0 | **吃得下**（#163 适配已生效） |
| `naming_top20_packets_20261201.json` | meta/packets，20 包 | RC=0；20 条 skip，plan=0 | RC=0，entries=20，block=0 warn=0 | **吃得下** |
| `naming_batch2_packets_20261201.json` | meta/summary/packets，20 包 | RC=0；20 条 skip，plan=0 | RC=0，entries=20，block=0 warn=0 | **吃得下** |
| `name_evidence_plan_20261201.json` | meta/current/gaps/means/toolchain_gap/estimate/priority/risks，无 packets | RC=2 `[error] … 不是补丁规格：需要 entries / batch_members / packets 数组` | —（未跑，同一 load 入口同样拒收） | **会拒收**（证据计划不是补丁规格，属预期） |

#160/#163 断裂点核对：①#163 已让 packets 形状（缺 type/source/name_note、candidate_name 空）不再 RC=2/3，改显式 skip + `[info]`；②旧 `entries`/`batch_members` 形状仍支持（单测覆盖）；③多余字段只打 `[info]` 不静默吞；④`inferred_type` 是语义串，不冒充 `type`（无类型时冲突检测降为名称比对）。以上均**已修**。

## 2. 缺口清单（≥4 条，含最小补法）

| # | 缺什么 | 影响哪一步 | 最小补法 | 状态 |
|---|---|---|---|---|
| G1 | `check_conflicts` 不读 `packet.landed_batches`，只对当前 repo 状态查重 | 跨批「同一成员二次改名」检测不出来，第二批发出去才在 apply 阶段撞 | 在 `load_packet` 后把 `landed_batches` 的 (cls,offset) 并入「已落地」集合，命中即 block | 已核（`grep landed_batches tools/naming/check_conflicts.py`=0 命中） |
| G2 | `suggest.py` 非 `--json` 输出崩：`print_batch` 读 `meta['not_in_pdb_classes']`，实际键是 `not_in_pdb_classes_tool` | 人工选条入口不可用，只剩 `--json` 一条路 | 改 print_batch 读 `not_in_pdb_classes_tool`（1 行）并补一条冒烟单测 | 已复现（RC=1，KeyError） |
| G3 | ~~`apply_batch --rollback` 无单测覆盖~~ **此前误报：实际已有 5 条单测** | —— | 无需补；`pytest -k rollback` 5 passed（148/159/194/208/213 行） | 已核（此前 `grep -rln … \| head` 截断漏看，事实错误已更正） |
| G4 | 可复制命令与真实 CLI 不一致（`--limit`、缺 `kind`） | 下一张卡的 checklist 直接复制会 RC=2，浪费一轮 | 文档统一写 `--top` 与 `all`；或工具加 `--limit` 别名/把 kind 设默认值 | 已实测（两条 RC=2） |
| G5 | `apply` 的原子写失败分支（`_atomic_write_many` 中途异常回滚）无测试覆盖 | 写盘中途失败可能留半批 | 用只读目录/注入异常跑一次，断言已替换文件被还原 | **未验证**（`grep _atomic_write_many tests/`=0，无失败注入） |

## 3. 结论

- **可安全支撑的最大批**：**10 条/批**（#140 命名批次协议上限）。依据：①工具侧 dry-run 与 apply 共用 `build_plan`→`validate_entries`，差异只在写盘；②单批原子写（先临时文件再逐个 `os.replace`，异常回滚已替换文件）；③回滚已被 5 条单测覆盖（`test_rollback_restores_original_bytes` / `unknown_batch_rejected` / `by_file_sha` / `sha_too_short_rejected` / `accepts_sha_via_rollback_flag`，`pytest -k rollback` 5 passed）。**不因 G1 折半**：G1 是「开批前没有自动跨批闸」，补法是读已有的 `landed_batches`，在补丁落地前用「每批开跑前人工跑一次 landed_batches 对账」即可覆盖；批大小本身不放大该风险（同一成员被两批改名的概率与批大小无关，只与是否对账有关）。G5 只影响「写盘中途异常」这一罕见路径，且原子写已在正常+异常路径做了进程内回滚，不构成折半理由。
- **仍需人工的步骤**：①候选定名（suggest 只给排序与证据，`candidate_name` 必须人裁决）；②冲突判定里的语义冲突（同名不同类型只有 name-level 比对）；③落地后 L1/替换率复核（工具不自动跑 match）；④回滚决策（工具能做，但「要不要回滚」是人判）。
- **下一步优先补**：**G1 跨批重复改名检测**——影响面最大（直接防止两批打同一成员）、成本最小（读一个已有的 `landed_batches` 键 + 一条单测）；其次是 G2（1 行 + 单测）。G3 已确认有测试，不是缺口；G5 若要收口，加一条失败注入单测即可。

## 4. 边界与现场漂移

- 本卡只新增本文件与 `data/status/naming_toolchain_smoke_20261202.json`；**未跑** apply（非 dry-run）/export/codegen/probe/match，未改注解与基线。
- 盘上 `git status --porcelain data/annotations/` 非空：`M globals.json`、`M structs/UISceneFrm.json`、`M structs/UISceneMap.json`、`?? archive/gbBinkVideo_retired_20261125.json`。前三行是 #166/#167 落地卡的并发改动，archive 是既存未跟踪件，均非本卡产物，未触碰。
