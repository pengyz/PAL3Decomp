# gotcha：删注解实体前，必须先把 IDB 名稳定下来

**事实**：`data/annotations/globals.json` 里删掉一条「0 引用」的全局，可能让 3 个编译单元变红、`unresolved +135`、`L1 −5`，而那条全局**并不是** 0 引用。

**为什么**：注解名（`stru_60BDC8`）、导出名、IDA 兜底名（`dword_60BDC8` / `byte_60BDC8` …）是**同一个 VA 的多张皮**，decomp 用哪张皮取决于**上一次 apply/export 时 IDB 里存的什么名**。

- 删之前用「当前 decomp」数引用，数的是「当前 IDB 名」；
- 删掉注解后 `apply` 会重写 IDB，decomp 换名（`stru_60BDC8` → `dword_60BDC8`），原本藏起来的引用立刻出现；
- 于是「删 → apply → codegen」看到的是**新名下的新引用**，表现为 C2065/C2660 这类莫名红。

实测（2026-12-14 `#739` v1）：按注解名判 240 条 0 引用全删 ⇒ `S2 228/231`、`unresolved 294→429`、`L1 537→532`；把判据改成「注解名 + 导出名 + 9 种前缀 × 两种 hex 形一起整词计数」后只剩 238 条，四门绿。

**正确顺序（删实体类任务的通用协议）**：

1. 先用**完整注解**跑 `apply → export`，让 IDB 名稳定；
2. 在**新鲜 decomp** 上按 VA 级别名（注解名 + 导出名 + 全部兜底名形）整词计数；
3. 全部为 0 才删；
4. 删完**不再 apply**（避免再次改名制造新引用），直接 `codegen → probe → link → check → match`；
5. 若必须 apply，则重复 1–3 直到稳定。

**何时使用**：任何「按 0 引用删除 annotation 实体」的卡（globals / functions / structs methods），以及任何「改名后引用数变化」的异常排查。

## 第三个盲区：`__asm` 操作数不算 C 层引用

删 218 条「0 引用」globals 后，`ScriptVM.cpp:2053` 报 `C2094: label 'g_fScriptTileSize' was undefined`。

- 该全局只被 `__asm { fdiv g_fScriptTileSize }` 引用（`ScriptVM.cpp:297/307`），C 层标识符计数天然看不到；
- 注解删掉后 `globals.h` 不再发 `extern`，VC6 就把 asm 操作数当 label；
- 判据必须加第四种名字取样面：`pal3/src/**/*.cpp` 中 `__asm` 块内 `\b(g_|m_)[A-Za-z0-9_]+\b` 整词匹配，命中即不删。

**何时使用**：任何按「0 引用」删全局的批量任务——四种名字面（注解名 / 导出名 / IDB 兜底名 / asm 操作数）缺一不可。
