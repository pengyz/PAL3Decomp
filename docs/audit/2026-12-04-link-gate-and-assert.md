# 链接层门禁与断言裁决（#397）

日期：2026-12-04
范围：`pipeline/cli.py`、`pipeline/link_check.py`（新增）、`tests/test_link_check.py`（新增）
说明：首版只报不判红；五桶分类、真缺口增长、签名不匹配、`--skip-link` 全部从 `link_check.evaluate()` 读。

## 1. 本次改动

| 文件 | 改动 | 目的 |
|---|---|---|
| `pipeline/link_check.py` | 新增 `evaluate(project_dir, skip_link=False)` | 唯一判定读点：跑 `tools/link_unresolved_classify.py`、读 `data/status/link_unresolved_buckets.json`、与 `data/status/link_buckets_baseline.json` 比真缺口，返回 `{ok, skipped, reason, counts, gaps, sig, prev_gaps, baseline_written}` |
| `pipeline/cli.py::_link_section` | 改为调用 `link_check.evaluate()`，只负责打印 | 去掉 cli 内联的二次基线读写；`skip_link=True` 直接 SKIPPED，不读上次 census |
| `tests/test_link_check.py` | 6 条单测 | 基线干净 ok、真缺口增长 fail、skip 不跑分类、签名不匹配 fail、分类器缺失 advisory、首跑无基线 ok |

## 2. 判定语义

- **五桶分类**：来自 classify 产物，只做摘要与打印。
- **真缺口增长**：`declared_undefined` 列表长度 > 基线长度 ⇒ `ok=False`，`reason=gap_growth:<old>-><new>`，**不刷新基线**。
- **签名不匹配**：`signature_mismatch` 非空 ⇒ `ok=False`（首版即判红，归类为真问题）。
- **`--skip-link`**：`evaluate` 直接返回 `ok=True, skipped=True`，不调用分类器、不读 census；`cmd_probe`/`cmd_loop` 在调用前已剥参/短路，本模块再兜一层，避免「skip 仍判红」。
- **首跑无基线**：`prev_gaps=None` ⇒ 放行并写基线（`baseline_written=True`）。

## 3. 断言审查结论

1. **已修**：skip 判红矛盾——原 `_link_section` 在 skip 时仍读上一份 census 判红；现在 skip 路径在 `evaluate` 内短路，`_link_section` 只打印 `SKIPPED`。
2. **已修**：无基线首跑放行——`prev_gaps=None` 才写基线，失败路径（增长/签名）不写盘。
3. **登记不改**：`pipeline/link_probe.py` 的 `expected` 仍用旧 duplicates/unresolved 两分类参与恶化比较；#383 已把 unresolved 分五类，口径部分陈旧，需另开卡统一，本期不混改。

## 4. 实跑证据

```
$ python3 - <<'PY'
import sys; sys.path.insert(0,'pipeline'); import link_check
print(link_check.evaluate('.', skip_link=True))
print(link_check.evaluate('.'))
PY
skip: {'ok': True, 'skipped': True, 'reason': 'skipped'}
run: {'ok': False, 'reason': 'gap_growth:444->601', 'n': 999, 'prev_gaps': 444, 'written': False}
```

- 正常路径：分类器产出 999 条、其中 `declared_undefined` 601 条；盘上基线记 444 条 ⇒ 门禁判红、且**未刷新基线**（`written False`）。
- 该红是数据真增长（并发树变化），不是本卡引入；基线保持 444 未被覆盖。

```
$ python3 -m pytest tests/test_link_check.py -q
......                                                                   [100%]
6 passed
```

## 5. 边界

- 首版不判红：五桶摘要只打印，不参与退出码；只有真缺口增长与签名不匹配判红。
- 不改 `tools/link_unresolved_classify.py` 与基线文件内容（除通过时刷新）。
- 未跑 `codegen`/`probe`/`match`；未改注解。
