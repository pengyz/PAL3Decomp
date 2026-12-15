# #779 试点「有 IDB 名但未导出」函数打通导出的结果

日期：2026-12-15（Asia/Shanghai）
卡：`tsk_01M9VARCHM7BSX7RA731FZ`（#775 #779）

## 0. 结论（先读）

**达成 3/4：`ResetContainerState` / `PauseAllStreams` / `CheckUIVisible` 导出后符号消失，`unresolved 293→290`；第 4 条 `PopMatrixStacks` 属「已导出但符号形态冲突」（体 `void(void)` vs 符号 `void(void*)`），不计入成功。** 全程 `S2 231/231`、`L1 554→554`、`check 0 new errors — PASS`；`PushMatrixStacks` 按 owner 裁定单列 `unexplained_mismatch`（体 `void*` vs 符号 `void(void*)`）。

先说一段被推翻的中间读数：把 5 条全翻、未清 export 残留时，树是 `230/231`、`unresolved 293→422`、`L1 483`。该组**作废**，只作为「回滚必须清 export 残留」的教训留在 §5，不作为本卡结果。

## 1. 人口与挡点（claim 后核对）

| 名字 | VA | plan 决策（改前） | decomp（改前） | 最终处置 |
|---|---|---|---|---|
| ResetContainerState | 0x004422e0 | exclude / declaration_only | 无 | decompile，符号已消 |
| PauseAllStreams | 0x00456e20 | exclude / declaration_only | 无 | decompile，符号已消 |
| CheckUIVisible | 0x0042c1c0 | exclude / declaration_only | 无 | decompile，符号已消 |
| PushMatrixStacks | 0x00540f60 | exclude / crt_runtime | 无 | **exclude 保持**（`unexplained_mismatch`） |
| PopMatrixStacks | 0x00540fa0 | exclude / crt_runtime | 无 | decompile，**`exported_but_symbol_mismatch`** |

`unresolved_provenance.json` 对后两条记 `idb=false/no_exact_va`，但 `external_exclusions.json` 有 VA 与名字；按「plan 有 VA + sitename 有名字」判为「有 IDB 名」，未造名。

## 2. 改动（最小 diff）

- `decompile_plan/entity_decisions.json`：3 行 `decision: exclude→decompile`、`reason→not_exported_pilot_reviewed`（`git diff --numstat` **6/6**）。
- `decompile_plan/external_exclusions.json`：1 行同改（**3/3**）；`PushMatrixStacks` 保持 `exclude / crt_runtime`。

## 3. 预演（先 `--skip-probe`，后 `probe s2`）

- `apply→export` 生成 5 个 decomp JSON（`ResetContainerState_004422e0` / `CheckUIVisible_0042c1c0` / `PauseAllStreams_00456e20` / `PushMatrixStacks_00540f60` / `PopMatrixStacks_00540fa0`）。
- `codegen all --skip-probe` 后定义确实出现：`free_functions.cpp:2259 CheckUIVisible(int)`、`:3542 ResetContainerState(UIWnd*)`、`:3858 PauseAllStreams(void*, unsigned char)`、`:9016 PushMatrixStacks(void*)`、`:9031 PopMatrixStacks()`。
- `probe s2`：全 5 条时 **230/231**，唯一红 `free_functions.cpp` `C2556`+`C2373`（`PushMatrixStacks` 体返回 `void*`，符号是 `void(void*)`）。

## 4. 全链读数（4 条 decompile，清残后）

| 指标 | 改前 | 改后 |
|---|---|---|
| S2 | 231/231 | **231/231** |
| unresolved | 293 | **290（−3）** |
| L1 | 554 | **554** |
| check | PASS | **PASS（0 new errors, 8 warnings）** |
| units_linked | 231 | 231 |

`link_probe` 摘要：`unresolved externs: 293 -> 290`；`ls asm/pal3/decomp | grep -c 540f60 = 0`。

## 5. 清 export 残留（本卡最重要的教训）

1. **删 plan 行/回滚 ≠ 清 export 残留**：`apply→export` 是增量覆写，旧 `decomp/*.json` 不会自动消失，codegen 仍会吃旧文件。回滚后必须删旧 JSON 并复核 `ls asm/pal3/decomp | grep -c <VA> = 0`，再跑 codegen。
2. 本卡曾在「plan 已回滚」的假象下跑全链，得到 `230/231`、`422`、`483` 的污染读数；清残后同一条链回到 `231/290/554`。
3. 三条可复用判据：
   - `grep -c <VA> = 0` 才算清残；
   - 导出后先看定义行 `free_functions.cpp:<行>` 是否真出现；
   - 签名冲突的单条回滚并记 `unexplained_mismatch`（本卡 `PushMatrixStacks`）。

## 6. 为什么只消 3 条

- `ResetContainerState` / `PauseAllStreams` / `CheckUIVisible` 的 Hex-Rays 体与符号签名一致（名字+参数），导出后即定义，调用点解析。
- `PopMatrixStacks`：符号 `?PopMatrixStacks@@YIXPAX@Z` 是 `void __cdecl(void*)`，Hex-Rays 体是 `void(void)`（参数被优化掉），故定义虽出现但符号仍不匹配 ⇒ `exported_but_symbol_mismatch`。
- `PushMatrixStacks`：符号 `void __cdecl(void*)` vs 体 `void*` 返回类型不同 ⇒ `unexplained_mismatch`。

## 7. 逐条结果

| # | 名字 | 定义出现 | 编译 | 符号是否消 | 处置 |
|---|---|---|---|---|---|
| 1 | ResetContainerState | 是（:3542） | 通过 | **是** | decompile 保留 |
| 2 | PauseAllStreams | 是（:3858） | 通过 | **是** | decompile 保留 |
| 3 | CheckUIVisible | 是（:2259） | 通过 | **是** | decompile 保留 |
| 4 | PushMatrixStacks | 是 | **C2556/C2373** | 否 | `exclude`（`unexplained_mismatch`） |
| 5 | PopMatrixStacks | 是（:9031） | 通过 | 否 | decompile；`exported_but_symbol_mismatch` |

## 8. 复现

```bash
# 1) 预演
python3 tools/run_apply_export_idalib.py
ls asm/pal3/decomp | grep -c 540f60   # 必须 0
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/cli.py probe s2
# 2) 全链
python3 pipeline/cli.py codegen all
python3 pipeline/link_probe.py --check
python3 pipeline/cli.py check --no-write
python3 pipeline/cli.py match
```
