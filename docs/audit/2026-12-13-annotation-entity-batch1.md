# #726 annotation_entity 落地第一批：globals 30 条 + plan 半 blocked

## 1. 差额账（目标 60）

| 项 | 数 | 说明 |
|---|---|---|
| 首批目标 | 60 | 工单 `data/status/annotation_entity_orders.json` |
| 实落 globals | **30** | data.string；每条有 order id + 证据 |
| blocked（plan 半） | 30 | `mechanism_absent`，见 §2；**不是写域问题** |
| 剩余工单 | 220 | 等 #723 工单按新结论修订（lead thread seq2 自改） |

## 2. plan 半为什么 blocked：机制不存在

三处原文行号（防下一轮再来补 134 行 plan）：

- `pipeline/gen/stages/collect.py:292`：`name.startswith('sub_')` 硬跳过——注释明写「命名铁律：sub_ 伪名不得写入源码（lead 2026-12-12 裁定）」。
- `pipeline/gen/data.py:81`：`entity_decisions.json` 只被读进 `by_va`，用于 `is_excluded()`。
- `pipeline/ida/export_full.py:516`：plan 只用于派生 `skip_addrs`（`decision == 'exclude'`），不提供发射名、不触发发射。

⇒ 对 `sub_43DFC0` 这类「补 plan 声明」**不会生成定义**，unresolved 不动；扩 `functions.json` 写域也无解——给它编非 `sub_` 名撞命名铁律。
来源判据：`#727` 回话——39 条真残差中 24 条 dtor、13 条 vtable 归属/边界错、8 条 vtables.json 把派生表并进 `CCBPanelSlot`；`?sub_...` 多为身份/表归属未定谳，定谳后 decomp 会用真名。

## 3. globals 30 条判据

- 判据：导出层 `ida_structs._globals` 有同名条目 + decomp 当前快照整词引用 ≥1；不新造符号名。
- 20 条用导出 `char[N]`；10 条导出只给 `char[]`，用 PE 字节直读 VA→NUL 定长（例 `aRoll=char[5]`、`aBasedataSkeePa=char[23]`）。
- 全部 `category=string_literal`，source 记 order id。

## 4. 门禁（同窗口）

| 指标 | 改前（#724 后） | 本卡后 | 变化 |
|---|---|---|---|
| link unresolved | 416 | **386** | **−30** |
| duplicates | 0 | 0 | 0 |
| S2 | 231/231 | **231/231** | 0 |
| check | PASS | **0 new errors, 8 warnings — PASS** | 0 |
| L1 | 536 | **536** | 0 |
| semantic / population / carrier | 47 / 3485/3866 / 172 | 同 | 0 |

命令：`tools/run_apply_export_idalib.py` → `pipeline/cli.py codegen all` → `pipeline/link_probe.py --check` → `pipeline/cli.py check --no-write` → `pipeline/cli.py match`。

## 5. 未覆盖

- plan 半 30 条按 lead 裁定记 `blocked: mechanism_absent`，未写任何假 plan 行。
- data.string 剩余 116 条（安全子集已取完 20+10；其余重叠/类型不明）、global.sub 134 条等工单修订。
