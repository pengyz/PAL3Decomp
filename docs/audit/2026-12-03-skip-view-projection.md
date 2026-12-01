# #208 一期：三份真源 + 运行期查询面（skip 存储退役第一步）

日期：2026-12-03（会话时点 2026-11-30）
状态：一期进行中；两态树 sha 待 #207 全链窗口空出后补（lead seq7 要求）。

## 0. 范围与分期

#208 最终定义（lead seq4/seq6 裁定，前几版作废）：
- 真源 = `data/annotations/decompile_plan/` 下三份文件；`data/annotations/decompile_plan.json`、
  `skip_functions.json`、`methods[].declaration_only`、`methods[].type="skip"`、`functions[].skip`
  在二期删除；`pipeline/gen/sot_view.py` 二期删。
- 查询面放 `pipeline/gen/data.py`（运行期算，不落盘、不生成），优先级 entity > class > external。
- 本卡分两期：一期只「加」；二期（#207 签完后）删旧文件、改 7 处消费点。

## 1. 三份真源的行数与守恒

| 文件 | 行数 | sha256 | 来源/口径 |
|---|---|---|---|
| `class_exclusions.json` | 121 | `1723db68…` | `domain_exclude.json`：117 classes + 4 types |
| `external_exclusions.json` | 963 | `0b7b735e…` | plan 里 `reason ∈ {CRT_RUNTIME 960, IMPORTED_SYMBOL 3}` |
| `entity_decisions.json` | 1051 | `af80d0d1…` | 其余 VA（NEEDS_PROBE 690、thunk、产物对、只有签名、空体） |

守恒：`963 + 1051 = 2014`（VA 决策总数）；`class 117 + 4 = 121`（类级，不参与 2014）。
每行都带 `reason` / `provenance` / `evidence_level`（A=逐字段来自旧条目，B=间接判据）。

## 2. 为什么 class 是 117+4，不是 177

`domain_exclude.json` 实测 **117 classes + 4 types**；177 是 codegen 侧 `should_skip_class`
的命中类数（含 CRT/编译器产物等非 domain 来源），两者不是同一集合，不许互相替代。
本卡只按 117+4 落。

## 3. external 现在是间接判据（必须写清）

盘上 `imported_dll.json` 是空 dict，没有 `module!symbol` 来源。因此 external 只能按
`reason ∈ {CRT_RUNTIME, IMPORTED_SYMBOL}` 反推，`evidence_level=B`。
**将来补了导入表，才能把 external 升级为 `module!symbol` 直接判据；现在不许编数据伪装成直接判据。**
`store.plan.from_symbol()` 当前显式返回 `None`，不拿 reason 冒充符号判据。

## 4. 查询面（`pipeline/gen/data.py` 的 `PlanStore`）

- `store.plan.from_va(va)`：entity 行（1051）
- `store.plan.from_class(cls)`：class 行（121）
- `store.plan.from_symbol(module, symbol)`：**当前无 module!symbol 来源，故不实现，返回 None 且不冒充**（见 §3）
- `store.plan.is_excluded(va=None, cls=None)`：entity/external/class 任一命中
- `store.plan.all_va`：2014 个 VA 的并集（entity ∪ external）

单测：`tests/test_plan_store.py`（6 passed）：计数守恒、大小写归一、provenance 非空、
class 行 reason=NON_GAME_DOMAIN、from_symbol 显式 None、is_excluded 三类命中、entity payload 携带。

## 5. 迁移脚本的纪律

`tools/migrate_decompile_plan.py` 只跑一次产出三份文件；`--verify` 只打印 `pal3/src` 树 sha，不写盘；
**不得挂进 `cli.py` / `codegen all`**（`grep -rn "migrate_decompile_plan" pipeline/` 应为 0）。
派生产物（审计导出）只能放 `data/status/`（带时间戳），**不许再往 `data/annotations/` 放派生文件**。

## 6. 两态树 sha（已测，2026-11-30 15:39–15:41）

运行前 `ps` 无其它 `cli.py codegen/probe/match` 进程；两次串行跑：

| 状态 | `codegen all --skip-probe` | `pal3/src` 树 sha（排除 `_manifest.json`） |
|---|---|---|
| `PAL3_PLAN` 未设 | rc=0 | `055190dc368ac23b2d8086251afdd3ba659e991501645b54ccd98cf946e76062` |
| `PAL3_PLAN=1` | rc=0 | `055190dc368ac23b2d8086251afdd3ba659e991501645b54ccd98cf946e76062` |

ON 态日志出现 4 次 `[PLAN] skip 字典并入 105 条 exclude（2014 − 既有 skip 1909）`，与 #201 的 105 断言一致。

`check_annotations` 当前 **FAIL**：`2 new errors + 22 frozen (advisory), 113 warnings`，两条均为
`POOL-GLOBAL-MUTEX: 0x0056b220 / 0x0056b22c 同时存在于 literal_pool.json 和 globals.json`。
归因（非本卡）：`data/annotations/globals.json` 15:10 被改（`git diff --numstat` = 10 insertions / 0 deletions，
两条键就在这 10 行里），#207 正在写 globals；本卡未动 annotations。待 #207 签后重跑 check 补末三行。

## 7. 二期清单（未做，等 #207 签）

删 `skip_functions.json` / `decompile_plan.json` / `sot_view.py`；删 methods 128 条
`declaration_only` + 44 条 `type="skip"`、functions 26 条 `skip`；改 7 处消费点
（emit_cpp/emit_headers/collect/check_annotations/apply/export/thunk_scan 等）；
`grep -rn "skip_functions\|declaration_only\|sot_view\|PAL3_SOT\|decompile_plan.json" pipeline/ tools/ tests/` 归零。
