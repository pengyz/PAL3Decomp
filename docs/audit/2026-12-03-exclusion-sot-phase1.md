# 排除列表单一真值 · 一期：三份真源 + data.py PlanStore（只加不删）

- 任务：`#211`（`tsk_01M8NPZE6ASR0WJWH3XH90`）
- 状态：一期交付，**只加不删**；未在 `annotations/` 留下第二份真值
- 日期：2026-12-03
- 前置：#208 作废（卡面与 thread 定义冲突），内容原样转入本卡

## §0 结论

1. 排除列表的真源收敛为三份文件（`data/annotations/decompile_plan/`），合计 **121 / 963 / 1051**，`963+1051=2014`，`--check` rc=0。
2. `pipeline/gen/data.py` 新增运行期查询面 `PlanStore`（`from_va / from_class / from_symbol / is_excluded / all_va`），按 `entity > class > external` 优先级合并；不落盘、不生成第二份真值。
3. `PAL3_PLAN` 未设 与 `=1` 两态 `codegen all --skip-probe` 的 `pal3/src` 树 sha **相同**：`d44d2c454c1c474e2e735636102595f9ac465c7ff451739e484bccbd014fa5bb`。
4. 一期**未删** `skip_functions.json`、`declaration_only`、`type=skip`、`functions[].skip`，**未改** stages / check_annotations / structs；这些属二期（另卡）。

## §1 三份真源

| 文件 | 行数 | sha256[:16] | 内容 |
|---|---:|---|---|
| `decompile_plan/class_exclusions.json` | 121 | `1723db688cd729cf` | 117 个类 + 4 个 type（domain_exclude） |
| `decompile_plan/external_exclusions.json` | 963 | `0b7b735ebe7ca930` | 外部运行时/SDK 符号（reason 间接判，见 §5） |
| `decompile_plan/entity_decisions.json` | 1051 | `af80d0d1684e0d00` | 逐实体：thunk、产物对、只有签名、空体、待探针 |

守恒：`963 + 1051 = 2014`；`class_exclusions` 的 121 不在这 2014 内（单列）。

每行带 `reason` / `provenance` / `evidence_level`；`provenance` 指回旧条目
（`skip_functions.json#0x…`、`functions.json#0x…`、`structs` 的 `declaration_only`、审计文档）。

校验：

```text
$ python3 tools/migrate_decompile_plan.py --check
[check] class_exclusions.json      121（期望 121）OK
[check] external_exclusions.json   963（期望 963）OK
[check] entity_decisions.json      1051（期望 1051）OK
CHK_RC=0
```

## §2 PlanStore（`pipeline/gen/data.py`）

- `from_va(va)`：查 `entity_decisions` + `external_exclusions`（按 VA）。
- `from_class(cls)`：查 `class_exclusions`。
- `from_symbol(sym)`：**当前无 module!symbol 来源，不实现，返回 None 且不冒充**。
- `is_excluded(va)`：按 `entity > class > external` 命中即停。
- `all_va()`：`entity ∪ external` = 2014。

单测：

```text
$ python3 -m pytest tests/test_plan_store.py -q
......                                                                   [100%]
6 passed in 0.08s
```

`annotation_view.skip_functions()` 在 `PAL3_PLAN=1` 时从 `store.plan.all_va` 并入 exclude，
并断言「新增 105 条」；旧 `PAL3_SOT` 分支保留，二期删除。

> 写域记账：本卡实际改了 `pipeline/gen/annotation_view.py` 的 `skip_functions()` 合并（105 条差集），
> 该文件原属 #208 写域，lead 已追认（#211 thread seq4）。

## §3 两态等价（本次现跑，非历史引用）

运行前 `ps -eo pid,etime,cmd | grep -E "cli.py|codegen|probe|match"` 为空（无并发管线）。

```text
$ PAL3_PLAN=  python3 pipeline/cli.py codegen all --skip-probe   # rc=0
$ find pal3/src -type f \( -name '*.cpp' -o -name '*.h' \) ! -name '_manifest.json' \
    | sort | xargs sha256sum | sha256sum
d44d2c454c1c474e2e735636102595f9ac465c7ff451739e484bccbd014fa5bb  -

$ PAL3_PLAN=1 python3 pipeline/cli.py codegen all --skip-probe   # rc=0
$ find pal3/src ... | sha256sum
d44d2c454c1c474e2e735636102595f9ac465c7ff451739e484bccbd014fa5bb  -
```

ON 日志出现 **4** 次：`[PLAN] skip 字典并入 105 条 exclude（2014 − 既有 skip 1909）`。

**为什么两态相同**：表里 2014 条 exclude 与 `pal3/src` 的定义注释 `//0x…` 交集为 0；
其中 105 条差额里 30 条仅以调用点/声明出现（**无定义体**，不是无出现）。

## §4 只加不删（本卡 `git status` 范围）

本卡改动仅：
- `?? data/annotations/decompile_plan/`（三份新文件）
- `M pipeline/gen/data.py`、`M pipeline/gen/annotation_view.py`
- `?? tests/test_plan_store.py`、`?? tools/sot/`（`emit_skip_view.py` 已删，目录只剩 `.gitkeep`）
- `?? docs/audit/2026-12-03-skip-view-projection.md`、本文档

`git status` 里出现但对本卡无贡献的：`data/annotations/globals.json`（#207 写域）、
`pipeline/gen/stages/{emit_cpp,emit_headers,stage5_fixup}.py`（#207/#185 等）。

`tools/sot/emit_skip_view.py` 不存在；`grep -rn migrate_decompile_plan pipeline/` = 0。

## §5 口径与声明

1. **external 是间接判据**：`external = reason ∈ {CRT_RUNTIME 960, IMPORTED_SYMBOL 3} = 963`；
   `imported_dll.json` 仍是空 dict，所以不是按「模块/导入表」直接判。将来补表后可升级为
   `module!symbol` 直接判据；**现在不许为了凑形态去编数据**。
2. **117+4 ≠ 177**：`domain_exclude.json` 是 117 classes + 4 types；177 是代码里
   `should_skip_class` 的命中类数（含 CRT/编译器产物等其它来源），二者不是同一个东西，
   不许互相替代。
3. **派生物只进 `data/status/`**：审计导出可以带时间戳进 `data/status/`；
   **不许**再往 `data/annotations/` 放派生文件。
4. 迁移脚本 `tools/migrate_decompile_plan.py` 只跑一次；不得挂进 `cli.py` / `codegen all`。

## §6 check 口径与树 sha 变化说明（当前 PASS）

```text
$ python3 pipeline/check_annotations.py | tail -3
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a ... — 布局冲突
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

本卡未改 `globals.json`；若他卡运行中出现 `POOL-GLOBAL-MUTEX 0x0056b220/0x0056b22c`，
归因 `globals.json`（#207 写域），不在本卡范围。

**树 sha 变化说明**：两态 sha 从 15:39 的 `055190dc…` 变为本次的 `d44d2c45…`，
原因是这期间 #207 的 `globals.json`/`emit_cpp.py` 改动已进树，**不是两态不等**。

## §7 复现命令

```bash
python3 tools/migrate_decompile_plan.py --check
python3 -m pytest tests/test_plan_store.py -q
PAL3_PLAN=  python3 pipeline/cli.py codegen all --skip-probe
PAL3_PLAN=1 python3 pipeline/cli.py codegen all --skip-probe
find pal3/src -type f \( -name '*.cpp' -o -name '*.h' \) ! -name '_manifest.json' | sort | xargs sha256sum | sha256sum
python3 pipeline/check_annotations.py | tail -3
```

## §8 边界 / 二期

- 一期只加不删；`skip_functions.json`、`declaration_only`(128)、`type=skip`(44)、
  `functions[].skip`(26)、7 处消费点、`grep` 归零 → 二期。
- 二期前置：本卡签字 + #207 全链窗口。
