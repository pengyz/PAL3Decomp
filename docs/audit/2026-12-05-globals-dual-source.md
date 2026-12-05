# globals 双源合并视图（导出 ∪ 注解）

- 卡：#457 `tsk_01M920BR0N08FH87CXV6GQ`
- 日期：2026-12-05
- 结论：合并视图已落地；`g_apSceneScriptPtrs` 两处 C2065 归零，C2065 **17→15**、总错 **169→167**；ok **193** 不变、ok→fail 0；check PASS（0 new + 17 frozen）。

## 0 口径

- `probe_census.json` 的 `s2.results`：ok = 无错单元数，sum = 所有错误条数（含 C1003 截断前可见面）。
- A/B 均为同一台机、同一轮 `codegen all` + `probe all`；OFF=`PAL3_DISABLE_457_GLOBALS=1`（走旧 `_globals`），ON=默认合并视图。
- `match` 未跑（本卡门禁不含 L1；合并只加声明不改变表达式）。

## 1 合并判据（可执行，含 3 例）

`pipeline/gen/data.py::merge_globals(export_globs, ann_globs, referenced_names)`：

1. **导出优先**：同址两边都有 ⇒ `name` 用注解（语义名）、`type` 用导出（导出是消费侧已编译的形），标 `_src='export+ann'`、`_ann_evidence=<evidence_level>`。
   - 例：`0x00d8c328` 导出 `{name: g_apSceneScriptPtrs, type: PtrArray}`、注解同名+`evidence_level:B` ⇒ 取导出类型 `PtrArray`，tag 合并。
2. **注解独有分级**：仅当 ①`type∉{skip,exclude}` ②有 `evidence_level|evidence` ③名字在 `forced_global_names`（decomp 实际引用）三者同时成立才入视图，标 `_src='annotation'`。
   - 例：`0x0056b794` 若注解有 evidence 但名字无 decomp 引用 ⇒ 拒绝（不引入新的未引用符号）。
3. **注解跳过不复活**：注解 `type=skip/exclude` 的地址不参与合并，名称/类型都不被注解覆盖。
   - 例：`0x0056ad3c` 注解 skip ⇒ 保持导出视图条目（或原缺省），不因合并复活。

消费侧：`pipeline/gen/stages/emit_headers.py::generate_globals()` 改吃 `merge_globals(...)`；`PAL3_DISABLE_457_GLOBALS=1` 可回旧视图（A/B 用）。

### 1.1 同址别名（分解视图）豁免

`_decomposed_global_addrs()`（#357）会把「落在结构体内部的全局」视为分解别名而跳过 extern。`g_apSceneScriptPtrs` 正属此类：它是 `g_ScriptSystemData` 内部成员的同址别名，但**引用侧未完成成员改写**，仍需独立 extern。判据加一条：

- 若 `addr ∈ _decomposed_global_addrs()` **且** `g['_ann_evidence']` 存在 ⇒ 仍发射 extern（同址别名符号，不新增存储）；无注解证据的分解别名维持跳过。

## 2 `g_apSceneScriptPtrs` 前后对比

- 声明：`pal3/src/globals.h:503` `extern PtrArray g_apSceneScriptPtrs; // 0x00d8c328`（合并视图条目的落点；`include/pal3/gen/globals.h` 走 include `PtrArray.h` 而非 extern，二者同源）。
- 引用（生成行原文，改后）：
  - `pal3/src/Script/PalScriptMgr.cpp:3210` `(((PtrArray *)&g_apSceneScriptPtrs))->PtrArray::SetAt(...)`
  - `pal3/src/Script/PalScriptMgr.cpp:3412` `(((String *)&g_apSceneScriptPtrs))->String::Assign(0, -1);`
- 改前：这两处 `'g_apSceneScriptPtrs' : undeclared identifier`（C2065 ×2）。
- 改后：两处 C2065 消失，单元仍各有 1 条**与本卡无关**的错误（PalScriptMgr 的 C2102/C2109 在 OFF 轮同样存在；free_functions 的 C2065 是 VFileSystem 等别的符号）。

## 3 读数 A/B（同一轮、机器实测）

| 口径 | ok | fail | sum | C2065 | C2059 |
|---|---|---|---|---|---|
| OFF（旧 `_globals`） | 193 | 36 | 169 | 17 | 14 |
| ON（合并视图） | 193 | 36 | **167** | **15** | 14 |

单元级 diff：**fixed 2（free_functions 1、PalScriptMgr 1）、added 0、ok→fail 0**。

- `check_annotations`：`0 new errors + 17 frozen(advisory), 233 warnings — PASS`。
- 两处 C2065 的消失与 `_ann_evidence` 豁免一一对应；无新增单元失败。

## 4 单测

`tests/test_globals_merge.py` 5 passed：

1. 导出优先：同址 name 取注解、type 取导出；
2. 注解独有 + 被引用 ⇒ 入视图（`_src='annotation'`）；
3. 注解独有 + 未被引用 ⇒ 拒绝；
4. 注解 `skip` ⇒ 不覆盖导出条目；
5. 注解无 `evidence_level` ⇒ 拒绝。

## 5 为什么不在生成器硬塞（引 #455 证伪路线）

#455 已实测：在生成器给未声明标识符发 stub/force_emit，一轮 `codegen` 把树打到 **ok193→165、sum169→357**（28 单元波及），已全量回退。因此本卡只做「声明面合并」，不生成体、不复活 plan 排除实体。

## 6 边界与未覆盖

- 注解独有条目入视图后**只发声明**，不产生定义/初始化；若某条目在 `globals.cpp` 无定义，链接期才会暴露（本卡未跑 link）。
- `UIScene.cpp` 的 C2660/C2228、PalScriptMgr 的 C2102/C2109 在 OFF 轮同样存在，非本卡引入；未逐一归因。
- 合并视图的 `type` 完全取导出；注解想改类型仍需走各自注解卡（本卡不做类型裁决）。
- `_src/_ann_evidence` 是内部字段，不写入 globals.h 注释。
