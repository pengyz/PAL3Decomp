---
name: readability-audit-baseline-and-workflow
description: 生成源码可读性审计（token 代理指标 + scope 完整性 + 人工验收 + S2/L1 联用）的基线、advisory 工作流与防绕过边界。
type: pattern
created: 2026-12-20
sources: [session 2026-12-20 readability pilot]
---

生成源码（`pal3/src` 的 .cpp/.h/.inl/.hpp/.inc）的可读性用 `tools/readability_audit.py`（`python3 pipeline/cli.py readability`）做**advisory 趋势审计**，基线在 `data/status/readability_baseline.json`。它不是 S2/L1 的替代品，也不证明代码语义正确；它是「无语义占位/自动名/强转噪音」的量化代理，必须与人读 diff、S2 编译、L1 字节匹配联合验收。

**当前固化形态（2026-12-20 对抗复核后）：** 工具/测试/schema v2 基线/文档/CLI 已入库；`readability --check` 作为提交前 advisory 自查，**尚未接入 `loop`/`status` 自动阻断**，不得称作硬门禁或可读性验收。独立复核提出的 blocker（pilot 未验证、Scene 参数写反、空树可写进 baseline、scope/root/阈值测试缺失、文档状态未同步）已修复并重跑；工具自身对空树/范围收缩/基线静默增加 fail-closed，真正提升只能来自有证据的命名/结构修复。

**为什么：** 生成源码即使编译/链接/字节匹配全绿，仍可能充斥 Hex-Rays 自动名（`param_1`/`v3`/`nVal`）、占位字段（`m_unk_*`）和指针强转，导致人类无法维护。只看 S2/L1 会把「能编译」误当「可读」。

**何时使用：** 修改 annotation 名字、codegen 发射、生成源码可读性清理或提交前；新增/调整可读性指标后；做可读性 pilot 的前后对照。

## 指标（schema v2）

扫描前先按 C++ 词法跳过 `//`、`/* */`、字符串/字符字面量、`#` 预处理行（含续行）及 `__asm`/`_asm` 块；`__asm` 里的 `+ 0x...` 不算 C++ 偏移算术。每个指标计 **active code 中的 token 出现次数**，同时报告全局 `unique`（不同 token 字符串数）和 `per_kloc`：

| metric | 捕获模式 / 含义 | 已知边界 |
|---|---|---|
| `placeholder_fields` | `_gap_*`/`_tail_*`/`m_ptr_*`/`field_*`、`_todo_*`、`m_nTodo_*`、`m_unk_*`/`unk_*`、`m_<name>_<3+ hex>` | occurrence 计声明+使用点；地址后缀启发式可能误计真实业务名 |
| `auto_parameters` | `param_\d+`、`nVal*`、`pnVal*`、`dwVal*`、`fVal*`、`p_DWORD*/p_WORD*/p_BYTE*`、`pData*` | **token 形状计数，非作用域参数计数**；全局 `nVal` 也会被计 |
| `auto_locals` | `v\d+(_\d+)?`、`a\d+`、`loc_*` | 同上；真实业务变量若恰为 `a1` 会被计 |
| `placeholder_functions` | `sub_<hex>`、`nullsub_*`、`j_<hex>` | 少 |
| `hex_additions` | 非 asm C++ 代码中形如 `+ 0x...` 的加法 | 仍是常量加法代理，不是偏移错误判据 |
| `pointer_casts` | C-style `(Type *)`（含 `_DWORD *`）与函数指针 cast `T (*)(...)` | 命名 cast 由 `cpp_casts` 单独计 |
| `scalar_casts` | 内置标量 / Win32 常用 typedef（`HWND`/`LPARAM`/`WPARAM`/`LPCSTR`/`LPCWSTR`/`HKEY`...）/ `(enum X)` | 未覆盖所有 typedef；宏展开后不可见 |
| `qmemcpy_calls` | `qmemcpy` 调用 | 仅计数，不判断语义是否需 memcpy |
| `ida_auto_globals` | `dword_`/`byte_`/`word_`/`stru_`/`flt_`/`off_`/`unknown_libname_<hex>` | IDA 自动全局名 |
| `cpp_casts` | `static_cast`/`reinterpret_cast`/`const_cast`/`dynamic_cast` | 防止用命名 cast 绕过 C-style 计数；不是语义结论 |

指标互不替代；不要只盯一个字段的 occurrence 或把宏/typedef/文件搬迁当成改善。

## 基线契约与 scope 完整性（schema v2）

- 默认根：`pal3/src`；默认基线：`data/status/readability_baseline.json`。
- baseline JSON 无时间戳/绝对机器路径（`root` 相对项目根，外部 root 用 basename）；保存 `files/lines/code_lines/metrics/unique/source_files`。**`source_files` 是相对扫描 root 的完整文件清单**，用于发现删除/移动/错 root。
- `readability`（无参数）只报告；`--check`：
  - baseline 缺失/IO/schema 错误 ⇒ exit 2；
  - **scope 校验 fail-closed**：root 不一致、当前 `.cpp/.h` 数为 0、baseline `source_files` 中有文件在当前缺失、`code_lines` 萎缩 >10% ⇒ exit 1；只有显式 `--allow-scope-change` 才放行（仍需人审并记录理由）；
  - metric 缺失或任一 delta > 0 ⇒ exit 1；全部持平/下降 ⇒ 0；`--check` **永不写基线**。
- `--update-baseline` 是显式动作：
  - 已有基线且 scope 异常 ⇒ 没有 `--allow-scope-change` 拒绝写；
  - 已有基线且任一 metric 上升 ⇒ 没有 `--accept-regression` 拒绝写；
  - 写入用同目录临时文件 + replace（原子），不静默接受回归；旧 schema/损坏基线会明确提示“re-baseline”。
- **基线更新只能在权威主库 loop（S2/L1 通过、变更已回流）之后**；分支里的候选基线不要带回主库。读数必须与 `apply→export→codegen→probe→match` 同轮使用；只改 annotation 不改生成的 `pal3/src` 不算改善。
- 不要为了消除红灯改基线；scope/指标上升先定位原因（新增代码、真实债务、工具漏报），再决定修复/豁免。

## 工作流（advisory 固化）

1. **基线**：在当前权威源码上先生成/确认基线，人工检查 scope 与 `unique`；`readability --update-baseline` 后纳入同一提交。
2. **语义化**：每个名字有函数体/二进制/API 证据（写 `name_note`、必要登记 ev/CHANGE_LOG），逐项改，禁止批量猜名、禁止只改注释或 typedef 躲指标。关于证据等级/归属见 AGENTS 与 annotation-audit。
3. **重新生成**：`apply → export → codegen → probe → match`。S2 错误数/L1 不得回退；`check_annotations` 必须过；确认名字已传播到生成头/源码（如 IDB 的 `SetType` + codegen），而不能只看注释 JSON。
4. **检查**：`python3 pipeline/cli.py readability --check`（必要时 `--top`/`--json-out`）应当持平/下降且 scope 未收缩；**同时人工看生成 diff**，确认改的是真实标识符/结构，不是注释、字符串、宏/typedef 包装、删除或搬迁文件。
5. **人读验收**：至少抽查改动函数体 + 头文件声明，确认名字在上下文中可理解、证据不足的名字不能为了指标下降而保留；纯计数不验收。
6. **基线棘轮**：主库 loop 验证通过后显式 `readability --update-baseline` 写新低值并提交；若指标上升必须有 `--accept-regression` 与明确理由/人工复核。**该检查目前不阻断 loop**；提交前作为 advisory 自查，禁止把它当字节匹配的替代。
7. **防绕过**：不得用注释、字符串、宏定义/展开、typedef 包装、删除代码、移出 `pal3/src`、改名成无语义随机名或扩展名规避来降低指标；出现这种 diff 直接拒绝。指标与 files/lines/code_lines、source_files、unique 并读。

## 已知局限与对抗复核结论

- 这是词法/正则代理，不是 AST/语义分析：宏展开、typedef 别名、复杂 C++ 往往误报/漏报；`static_cast` 等由 `cpp_casts` 单独计，不等于自动质量结论。
- **`__asm` 已遮掉**：旧版 `hex_additions` 811 中 810 来自 `__asm`，schema v2 只计非 asm C++（当前 1），因此旧基线数字不可与 v2 直接比较。
- occurrence 加权：一个字段被多次使用会放大；同时看 `unique`、declaration、人读 diff。指标非 per-KLOC 归一后的唯一答案；报告给出 per-KLOC，评审时看 scope 是否变化。
- `placeholder_fields` 的地址后缀启发式（`m_*_<hex>`）可能把真实字段误计；要人读确认，不能仅凭指标改名。
- 本工具不验证命名语义/归属/内存布局；更名是否真实由 annotation 证据链与二进制取证负责。
- **当前不自动进入 loop/status**：`readability --check` 是手动/advisory 命令；若未来接入 loop，必须保持不阻断 S2/L1 语义门禁，并把工具自身 scope/回归 fail-closed 与项目门禁分开报告。

## Pilot（2026-12-20，已验证）

只改明确语义的参数名/局部名/一个全局常量（不改布局/类型）：

- `Config::FormatSectionPath.param_1 → pszIniFileName`（`sprintf(this,"%s\\%s", Filename, param_1)`）
- `Config::ReadSectionAsInt` `param_1..4 → lpszSection,lpszKey,pnValue,nDefault`；局部 `PrivateProfileStringA → nCharsCopied`
- `PAL_GDB::FindItemByID` `nVal,p_DWORD → nItemID,pnOutIndex`；`v3 → nIndex`；`GetItemPrice/GetItemWeight/GetItemData.nVal → nItemID`，局部 `p_DWORD → nIndex`
- `Actor::GetAnimDurationByIndex.nVal → nAnimIndex`（`sprintf("z%02d", nVal)`）
- `RoleSystem::IsInBounds nVal,nVal2 → nX,nY`（与 `m_nDispWndColor`/`m_nTodo_9C` 比较；字段名本身是伪语义；调用点 `pal3/src/Role/RoleSystem.cpp:4902` 以 `tileSize*(x+0.5)/(y+0.5)` 计算目标位置并索引区域 tile；字段语义仍需独立证据）
- `Scene::IsTileInBounds nVal,nVal2 → nTileX,nTileY`（第二参对照 +156 区域宽，第三参对照 +160 区域高；调用点 Camera.cpp:294-298 亦证 X/Y；`GetTile(nTileX,nTileY)`）
- 全局 `0x00583998 param_2 → g_szDisplayWidthKey`（.data 字节 `width\0`；单 xref 为 `Config::ReadSectionAsInt("display", <global>, &g_DrvInfo.width, 0x320)`；A 级 ev_0459；同时消除生成 IDB 自动名 szKey 与 globals.h 声明不一致）

### 实测结果（schema v2，权威 loop 后）

- readability worktree loop：apply rc0 · export rc0 · codegen rc0 · probe rc0 · match rc0；**S2 249/249、errors 0、L1 642、link buckets 0**；`readability --check` exit 0；测试 18 passed。
- 扫描范围不变：1011 files（.cpp 249/.h 762）、lines 245170、code_lines 219839；`source_files` 与基线一致，无文件删除/搬迁。
- **auto_parameters 8167 → 8095（-72）**，**auto_locals 114595 → 114591（-4）**，其余 8 项指标持平（placeholder_fields 8881、placeholder_functions 34、hex_additions 1、pointer_casts 63543、scalar_casts 34933、qmemcpy_calls 292、ida_auto_globals 5001、cpp_casts 0）。
- 生成源码确认传播：`Config.h/.cpp`（`pszIniFileName/lpszSection/lpszKey/pnValue/nDefault`）、`PAL_GDB.h/.cpp`（`nItemID/pnOutIndex/nIndex`）、`Actor.h/.cpp`（`nAnimIndex`）、`Scene.cpp`（`nRegionIndex/nTileX/nTileY`）、`RoleSystem.cpp`（`nX/nY`）、`globals.h` + `PAL3.cpp`（`g_szDisplayWidthKey`，字符串 `width`，A 级 ev_0459）；IDB 自动名 `szKey`/`param_2` 冲突已消除。
- 语义证据：ev_0456（参数/局部 D 级命名链）与 ev_0459（全局 A 级）；CHANGE_LOG 2026-12-20 pilot 条目。
- 旧 schema v1 的 8268/8284/... 数字含 810 个 `__asm` 误报且口径不同，不得与 v2 比较（参见“已知局限”）。
