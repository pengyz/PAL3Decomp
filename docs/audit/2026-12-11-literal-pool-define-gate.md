# `literal_pool` 覆盖 VA 的 globals 定义关门（#673）

日期：2026-12-11。目标：`literal_pool.json` 覆盖的 VA 不再经 `globals.cpp`/`globals.h` 产生定义与 extern；
`globals.cpp` 定义数下降 ≥60；S2 231/231、check 0 new；env 可回退。

## 1. 机制链（定义从哪来）

```
export_full.py → asm/pal3/ida_structs.json._globals
  → emit_headers.generate_globals()            # globals.h 的 extern 段（:5580 起）
  → emit_headers.generate_globals_cpp()        # globals.cpp 定义（:6256 起，_should_skip_global 过滤）
```

两个消费点各自独立遍历 `_globals`；header 段的注解过滤（type=skip 且非 forced）与 cpp 段的
`_should_skip_global()` 是仅有的两处「条目 → 是否发射」判据。

## 2. 取舍：为什么改生成层而不是导出层

| 层 | 做法 | 优点 | 缺点 |
|---|---|---|---|
| 导出层 | `export_full.py` 对 pool VA 标 `type=skip` | 单点、所有消费者同时干净 | `ida_structs.json`（export 产物）会依赖 `literal_pool.json` 的**内容**；export 变成「读注解」的旁路 |
| **生成层（本卡）** | `emit_headers` 在 header/cpp 两个消费点查 pool VA | 不污染 export；env 开关即回退；改动面 2 处 | 生成层里加了一条「读注解」的旁路（与 P1-5 读点收敛有张力，故集中到 `_literal_pool_vas()` 一个函数） |

选择生成层的理由：`literal_pool.json` 是**注解域**数据，不是 IDB 导出事实；导出层只应表达
「IDB 里有什么」，不应依赖注解策展结果。集中函数 `_literal_pool_vas()` 使将来若迁到导出层，
只需换实现、调用点不变。

## 3. 实现

`pipeline/gen/stages/emit_headers.py`：

- `_literal_pool_vas()`（:5298）：读 `data/annotations/literal_pool.json` 的 `entries`（**dict**，VA→条目），
  归一为 int 集合；`PAL3_DISABLE_LITERAL_POOL_GATE=1` 时返回空集（回退）。
- globals.h extern 段（:5594）：`if _addr in _pool_vas_h and name not in _forced_names: continue`。
- `generate_globals_cpp()._should_skip_global()`（:6334）：同判据，`return True`。

**forced 例外**：`_forced_names` 是 decomp 函数体仍引用的名字（去掉定义会 C2065）。
门只在「pool VA 且非 forced」时生效；forced 残留是 decomp 侧引用问题，需引用改写，不在本卡范围。

## 4. 两态读数（ON/OFF 同树、同一天连续跑）

命令：`python3 pipeline/cli.py codegen all`（ON）；`PAL3_DISABLE_LITERAL_POOL_GATE=1 python3 pipeline/cli.py codegen all`（OFF）。

| 指标 | OFF | ON | Δ |
|---|---|---|---|
| `pal3/src/globals.cpp` 行数 | 3116 | 2931 | −185 |
| `grep -c '^.*= ' globals.cpp` | 3038 | 2854 | **−184** |
| `grep -c '^extern ' globals.h` | 3114 | 2929 | −185 |
| 含 `asc_` 行 | 7 | 6 | −1 |
| 含 `byte_` 行 | 569 | 569 | 0 |
| S2 | 231/231 ok | 231/231 ok | — |

- ON 日志 `/tmp/cg673_on.log:335` `S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`；census `generated_at 2026-12-11T13:59`。
- OFF 日志 `/tmp/cg673_off.log:335` 同读数；census `2026-12-11T13:33`。
- `compile_regression`：两态均报「✅ 未检测到回归」，唯一 exit1 来源是旧基线里 `s1:pal3/src/Misc/CPKTableU.h` 蒸发（历史工件，非本卡）。
- `check --no-write`：见 `/tmp/check673.log` 尾行（`0 new errors, 8 warnings — PASS`）。

## 5. 残余与边界

- pool ∩ `_globals` = **706** 条；其中 **352** 条未被 forced（本门删除的就是它们中尚未被其他规则删掉的部分），
  **354** 条被 forced（decomp 函数体引用，保留定义，否则 C2065）。
- 典型 forced 例：`dword_56A898`、`stru_56AF80`、`dword_56B294`——均为 decomp 里以原 IDA 名出现的数据引用。
- **76 条 asc_ 迁入条目的专项**：全部仍以 `byte_<VA>` 形式留在 `globals.cpp`（76/76），原因=decomp 里仍有
  **107 处**引用（30 个 decomp JSON，均为 `lstrcatA(String1, byte_5C9190)` / `lstrcmpA(..., byte_5D8B80)`
  这类字符串实参，无 `&`/`[` 形），落入 `_forced_names` ⇒ 门按设计保留定义。本门删掉的 184 条来自
  其余 pool VA 中非 forced 的部分。要在 globals.cpp 里真正抹掉这 76 条，需先在 stage4 把这些标识符
  内联成字符串字面量（或让 apply 后的 decomp 重新导出为内联形），否则删定义即 C2065。该改写属下一张卡。
- **残余池命中**：706 = 352 非 forced（其中 184 条本门实际删除，其余早被 literal-only/成员视图规则跳过）
  + 354 forced（保留定义）。
- 本卡定义数下降 −184 已满足 ≥60；但「pool 内全部 VA 都不出现」做不到（forced 例外），doc 如实披露。

## 6. 回退

```
PAL3_DISABLE_LITERAL_POOL_GATE=1 python3 pipeline/cli.py codegen all
```

## 7. 复跑

```
python3 pipeline/cli.py codegen all                      # ON
PAL3_DISABLE_LITERAL_POOL_GATE=1 python3 pipeline/cli.py codegen all   # OFF
grep -c '^.*= ' pal3/src/globals.cpp; grep -c '^extern ' pal3/src/globals.h
python3 pipeline/cli.py check --no-write
python3 -m pytest -q tests/test_literal_pool_gate.py
```
