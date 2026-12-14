# #774 前 20 条 `between_std_methods` 改 decompile：实验与回滚

- 生成时点：2026-12-15 05:5x–06:2x（Asia/Shanghai）
- 人口：`data/status/between_std_methods_classification.json` 的 `summary.top20`（20 条，全部 `game_logic`/risk L）
- 改动：`data/annotations/decompile_plan/entity_decisions.json` 20 条 `decision: exclude→decompile`、`reason: between_std_methods→between_std_methods_reviewed`（`basis` 原样保留）；`git diff --numstat` = 40/40（仅该文件）
- 复跑：`python3 tools/run_apply_export_idalib.py && python3 pipeline/cli.py codegen all && python3 pipeline/cli.py probe s2 && python3 pipeline/link_probe.py --check && python3 pipeline/cli.py check --no-write && python3 pipeline/cli.py match`

## 1. 开闸实测（20 条 decompile）

| 指标 | 基线 | 20 条 decompile | 变化 |
|---|---|---|---|
| S2 | 231/231 | **216/231（own-fail 15）** | −15 单元 |
| unresolved | 293 | **525** | +232 |
| L1 | 554 | **483** | −71 |
| matched | 3489/3861 | 3031/3218 | −458 |
| check | 0 new PASS | 0 new PASS | 不变 |

日志：`/tmp/ae774.log`、`/tmp/cg774.log:326`、`/tmp/lp774.log:7`、`/tmp/match774.log:253-255`、`/tmp/check774.log:93`。

## 2. 为什么反而更差

这 20 条是 `between_std_methods` 的 glue 小函数（`ret_only`/trampoline 邻域），plan 从 exclude 改 decompile 后导出器给了它们 `decompiled_c`，codegen 把它们按「成员/自由函数」硬塞进多个单元：编译面 15 个单元炸、链接面新增 232 个未解析。它不是「只开一个闸的平稳无变化」，而是**比 collect 跳过更差的第二形态**。

## 3. 回滚

`git checkout -- data/annotations/decompile_plan/entity_decisions.json`（diff 0），重跑同一条链恢复：见 §4。未动 `pipeline/gen/`、未开 `PAL3_EMIT_SUB_FUNCS`（#767 已判 C）。

## 4. 恢复读数（回滚后）

| 指标 | 回滚后实测 |
|---|---|
| S2 | **231/231**（own-fail 0） |
| unresolved | **293** |
| L1 | **554** |
| matched | 3489/3861 |
| check | `0 new errors, 8 warnings — PASS` |

日志：`/tmp/cg774b.log:326`、`/tmp/lp774b.log:7`、`/tmp/check774b.log:93`、`/tmp/match774b.log:271-273`。

## 5. 结论

- **plan 闸不能单独开**：这 20 条的 `sub_` 身份是第二道闸；plan 开闸只会把「未解析」换成「编译错 + 更多未解析」。
- 真正同时开两道闸的是**改名**：把 `sub_XXXX` 换成有证据的语义名，`collect.py:291` 不再跳过，符号自然对上（且合命名铁律）。命名证据/归批另有卡，本卡不再动 plan 以外的任何东西。
- 本卡按「实验 + 回滚 + 恢复读数」交负结果；`unresolved` 未降不是漏跑，是机制串联。

## 6. 方法论

机制串联类改动（如 plan 闸 + collect 闸）先做「单条 + `--skip-probe` 只到 codegen」的 2 分钟预演，能先看到单元失败，不必用 25 分钟全链逐个试；本卡用整批一次性拿到「有害」结论，不再做单条对照（owner 已裁）。
