# 退役字段重新退役：schema 禁止 + check 门禁（#254）

日期 2026-12-04 · 写域：`annotation_schema.json`、`check_annotations.py`、`tests/`、本文件
零落地：未改 `structs/**`、`functions.json`；未跑 codegen（#253 树故障期不需要）。

## 0. 结论

| 字段 | 现役处数（精确口径） | schema 处理 | check 处理 | 迁移归属 |
|---|---|---|---|---|
| `declaration_only` | **8**（structs `methods`） | 从 `allowed`/`banned` 表里移除，schema 文本 0 命中 | **存量 8 处 WARN；同址再现→硬错**（`_KNOWN_DECL` 8 元组白名单） | #251 引入、迁移卡清零后删白名单 |
| `signature` | **69**（structs `known_methods` 41 + `mrect_allowlist.json` 28；archive 另计 415 出现） | 同上，schema 文本 0 命中 | **全层 WARN + 计数**（`_RETIRED_WARN`） | 迁移卡（另卡），清零后转硬错 |
| `sig` | **0**（现役；archive 残留另计） | 同上 | WARN（当前计数 0） | 同上 |

**为什么 `signature` 不一次硬错**：卡面 418 是「含 schema 自身 3 处 + archive 415」的口径；现役 69。若直接硬错，`check` 立刻红 69 条，且 28 条在 `mrect_allowlist.json`（不是 methods 层）需要单独的迁移路径。采用「WARN + 计数」分阶段：迁移卡清零 → 把字段从 `_RETIRED_WARN` 移到 `_RETIRED_HARD` 即成硬错，无需改扫描器。

## 1. Schema 禁止实现

`data/annotations/annotation_schema.json`：
- `structs_class.methods_entry.allowed` 移除 `declaration_only`；`banned` 表移除三字段（schema 不再「声明」它们，也不留文本痕迹）。
- `structs_class.banned`、`functions_json.banned`、`vtable_slot.banned` 同步移除旧字段名。
- 负向保证：`grep -c 'declaration_only\|signature\|"sig"' data/annotations/annotation_schema.json` → **0**（见 §3）。

**代价**：schema 本身不再拒绝未知字段（原 allowed/banned 表删除后无字段级拒绝力）；拒绝力统一由 check 的 `scan_retired_fields` + methods 循环承担。若将来要恢复「schema 层禁止」，应使用 JSON Schema 的 `not/additionalProperties` 机制，而不是在原表里重列字段名（那会重新引入 grep 命中）。

## 2. Check 门禁实现

`pipeline/check_annotations.py`：
1. `scan_retired_fields(obj)`：递归遍历，`declaration_only` 进 hard（`/methods/` 路径跳过，避免与既有 methods `banned` 循环重复），`signature`/`sig` 计数。
2. `_run_n16_schema_gate` 的 methods 循环：`declaration_only` 在 `_KNOWN_DECL` 8 个 `(类,VA)` 内 → 计数 WARN；**其余任意 (类,VA) → `N16:structs[X].VA 退役字段 declaration_only 存在(禁止新增)` 硬错**。
3. 每个 structs 文件 + `data/annotations/*.json` 根文件都跑递归扫描；末尾汇总 `WARN: N16:退役字段遗留(迁移中, WARN) declaration_only=8 signature=69 sig=0`。
4. `_KNOWN_DECL` 是**过渡白名单**，迁移卡删条目后本表清空、WARN 分支自然消失。

## 3. 实测输出（原文）

```
$ grep -c 'declaration_only\|signature\|"sig"' data/annotations/annotation_schema.json
0
$ python3 tests/test_retired_field_ban.py   # 或 pytest
6 passed
$ python3 pipeline/check_annotations.py | tail -2
WARN: N16:退役字段遗留(迁移中, WARN) declaration_only=8 signature=69 sig=0 (structs 全域含 known_methods；清零后转硬错)
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

负向样例（测试内临时项目，真实跑 `_run_n16_schema_gate`）：
```
N16:structs[Evil].0x00401111 退役字段 declaration_only 存在(禁止新增)
```

## 4. 现役 8 处 declaration_only 清单（迁移卡输入）

`AStarPathFinder 0x00401030`、`PalScriptAnimTimer 0x00438e90`、`PalScriptBlendTimer 0x00434d50`、`UI3DModelNode 0x004b74f0`、`ScreenEffectNode 0x004b7cc0`、`CEffCylinder 0x004c3db0`、`ScreenEffectMgr 0x004be060`、`GRPinput 0x00402bd0`。

## 5. 失效条件

- 新增任一 `declaration_only`（非上述 8 个 (类,VA)）→ check 立即硬错。
- 现役 `signature` 清零后再新增，仍只报 WARN——届时把 `_RETIRED_WARN` 改成 `_RETIRED_HARD` 才恢复「禁新写入」；这是本卡留给迁移卡的唯一后续动作。
- schema 文本若再次出现三字段名，§3 的 grep 会失败，测试 `test_schema_has_no_retired_tokens` 同时兜底。
