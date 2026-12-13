# #722 less_symbols 族：空体/nullsub 不再发射调用符号

## 1. 判据与实现

`pipeline/gen/stages/emit_cpp.py:_strip_nullsub_calls()`：

- 判据=IDA 空折叠体命名（`nullsub` / `nullsub_N`），不读名单；
- 调用整体替换为「求值实参」的逗号表达式：`nullsub_2(a,(int)b);` → `((void)(a), (void)((int)b), (void)0);`（保留实参副作用，不产生调用符号）；
- 零参调用删净；成员形 `recv->Cls::nullsub()` 保留 recv 求值、删调用；
- 函数**声明/定义**不剥（行首为类型+名、或右括号后跟 `{`）；
- env `PAL3_DISABLE_NULLSUB_STRIP=1` 回退。

## 2. 族数据（#720）

| 族 | 条数 |
|----|------|
| nullsub | 88（92 符号 / 96 站点） |
| 其中 unresolved 命中 | 92 |

## 3. 单测

`tests/test_nullsub_strip.py` 4 passed：实参保留、零参、成员形保留接收者、env 回退。

> 基线口径（#724 复查更正）：`665` 是 `#717` 之前的树；`#717` 落地后基线是 **504**。
> 本卡（#722）在 504 上再降到 **503（−1）**；#724 再从 503 降到 **416（−87）**；本卡之前的「665→503」表述把 #717 的 −161 记到了 #722 头上，此处更正。
## 4. 两态实测

（待填：本轮 codegen/link_probe/check/match 读数）

## 4. 两态实测（默认开 vs `PAL3_DISABLE_NULLSUB_STRIP=1`）

| 指标 | 关（原树） | 开（默认） | 变化 |
|---|---|---|---|
| link unresolved | 504（#717 后，665 是 #717 前） | **503** | **−1** |
| link duplicates | 0 | 0 | 0 |
| S2 | 231/231 | **231/231** | 0（census `2026-12-13T19:40:32`） |
| check | PASS | **0 new errors, 8 warnings — PASS** | 0 |
| L1 | 536 | **536** | 0 |
| semantic | 47 | 47 | 0 |
| population | matched=3485/3866 | 3485/3866 | 0 |
| carrier.paired | 172 | 172 | 0 |

命令：

```
rm -f data/status/.PIPELINE.lock
python3 pipeline/cli.py codegen all          # 编译普查（S2 231/231）
python3 pipeline/link_probe.py --check       # unresolved 503 / duplicates 0 / 无链接层回归
python3 pipeline/cli.py check --no-write     # 0 new errors, 8 warnings — PASS
python3 pipeline/cli.py match                # L1 536 → 536（三限定见 match 输出）
```

注：

- `codegen all` 进程 rc=1 来自 `regression_detector` 对 2026-12-03 旧基线的既有漂移（`CPKTableU.h` 蒸发、`_ns_udts.h`），不是 S2 失败；S2 行为 `231/231 ok`。
- 首轮曾把函数定义名 `int nullsub_5()` 剥成 `int ((void)0)`（`CEffectSystem.cpp:155 C2199`），已加「声明/定义不剥」守卫；首轮读数保留：unresolved 507、S2 230/231、L1 534。

## 5. 未覆盖

- 同族其余 less_symbols 面（`sub_` 空体、废弃 thunk）未在本卡处理；本卡只做 nullsub 命名族。
- 实参求值顺序由「函数调用未指定」变「逗号左→右」；空体无副作用，可接受。
