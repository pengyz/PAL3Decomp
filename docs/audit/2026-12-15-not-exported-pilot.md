# #779 试点 5 条「有 IDB 名但未导出」函数打通导出的结果

日期：2026-12-15（Asia/Shanghai）
卡：`tsk_01M9VARCHM7BSX7RA731FZ`（#775 #779）

## 0. 结论（先读）

**翻 plan 的 `decision` 让这 5 条导出，不能让 unresolved 下降，反而 +129（293→422）并让 1 个单元失败；已整批回滚，恢复读数 231/293/554。** 结论与 #774 同类：**plan 闸不是唯一挡点**；这 5 条导出后，Hex-Rays 体又引出更多外部引用，且 `PushMatrixStacks/PopMatrixStacks` 的符号签名与体不符（`void __cdecl(void*)` vs 体 `void*` / `void`），按条回滚仍剩 `PopMatrixStacks` 触发 `C2556/C2373`。

## 1. 人口与挡点（claim 后核对）

5 条按卡面：`ResetContainerState` / `PauseAllStreams` / `CheckUIVisible` / `PushMatrixStacks` / `PopMatrixStacks`。

| 名字 | VA | plan 决策（改前） | decomp（改前） |
|---|---|---|---|
| ResetContainerState | 0x004422e0 | exclude / declaration_only | 无 |
| PauseAllStreams | 0x00456e20 | exclude / declaration_only | 无 |
| CheckUIVisible | 0x0042c1c0 | exclude / declaration_only | 无 |
| PushMatrixStacks | 0x00540f60 | exclude / crt_runtime | 无 |
| PopMatrixStacks | 0x00540fa0 | exclude / crt_runtime | 无 |

`unresolved_provenance.json` 对后两条记 `idb=false/no_exact_va`，但 `external_exclusions.json` 有 VA 与名字；按「plan 有 VA + sitename 有名字」为「有 IDB 名」的判据，未造名。

## 2. 改动（每条约一处，最小 diff）

- `data/annotations/decompile_plan/entity_decisions.json`：3 行 `decision: exclude→decompile`、`reason→not_exported_pilot_reviewed`（`git diff --numstat` **6/6**）。
- `data/annotations/decompile_plan/external_exclusions.json`：2 行同改（**4/4**）。

## 3. 预演（先 `--skip-probe`，后 `probe s2`）

- `apply→export` 生成 5 个 decomp JSON：`ResetContainerState_004422e0` / `CheckUIVisible_0042c1c0` / `PauseAllStreams_00456e20` / `PushMatrixStacks_00540f60` / `PopMatrixStacks_00540fa0`。
- `codegen all --skip-probe` 后定义确实出现：`free_functions.cpp:2259 CheckUIVisible(int)`、`:3542 ResetContainerState(UIWnd*)`、`:3858 PauseAllStreams(void*, unsigned char)`、`:9002 PushMatrixStacks(void*)`、`:9017 PopMatrixStacks()`。
- `probe s2` = **230/231**，唯一红 `free_functions.cpp`：`C2556`+`C2373` @9003。根因：符号 `?PushMatrixStacks@@YIXPAX@Z` 是 `void __cdecl(void*)`，Hex-Rays 体返回 `void *`；把 0x540f60 单条回滚后，`PopMatrixStacks` 的体 `void(void)` 仍与符号 `void(void*)` 不符（`C2556/C2373` 复现）。

## 4. 全链读数（ON）

| 指标 | 改前 | 改后 |
|---|---|---|
| S2 | 231/231 | **230/231**（`free_functions.cpp` C2556/C2373） |
| unresolved | 293 | **422（+129）** |
| L1 | 554 | 554 |
| check | PASS | PASS（0 new） |
| units_linked | 231 | 230 |

`link_probe` 摘要：`unresolved externs: 293 -> 422 (units_linked 231 -> 230 未增)`；新增未解析主要来自导出体新引用的外部符号。

## 5. 回滚与恢复

- `git checkout -- data/annotations/decompile_plan/`（diff 0）。
- 重跑 `codegen all → link_probe → check → match`：**S2 231/231、unresolved 293、L1 554、check PASS**。

## 6. 为什么「打通导出」没降 unresolved

1. **导出≠符号有定义**：这 5 条被导出后，`collect/emit` 还需名字/归属正常；`PopMatrixStacks` 的签名就与符号不一致。
2. **导出体本身引入新外部引用**：`ResetContainerState`/`PauseAllStreams` 等体里调用未发射的成员/全局，三角（有导出、无定义、有调用）复制了 #774 的形态。
3. **部分名字确实是声明-only**：`declaration_only` 是历史审计结论，不是随手标记；不先证明「原程序有体」就翻 plan 会把问题从链接面搬到编译面。

## 7. 逐条结果

| # | 名字 | 定义出现 | 编译 | 符号匹配 | 处置 |
|---|---|---|---|---|---|
| 1 | CheckUIVisible | 是 | ok | 形参名 `thisa` 但类型一致 | 保持回滚（整体负结果） |
| 2 | ResetContainerState | 是 | ok | 类型一致（cdecl vs thiscall 注解） | 保持回滚 |
| 3 | PauseAllStreams | 是 | ok | 类型一致 | 保持回滚 |
| 4 | PushMatrixStacks | 是 | C2556/C2373 | 体返回 `void*`≠符号 `void` | 单条回滚（0x540f60） |
| 5 | PopMatrixStacks | 是 | C2556/C2373（改前） | 体 `void(void)`≠符号 `void(void*)` | 保持回滚 |

## 8. 复现

```bash
# 预演
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/cli.py probe s2
# 全链
python3 pipeline/link_probe.py --check
python3 pipeline/cli.py check --no-write
python3 pipeline/cli.py match
# 回滚
git checkout -- data/annotations/decompile_plan/
```
