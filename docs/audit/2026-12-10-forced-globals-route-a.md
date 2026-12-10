# #663 A 路线第一步：forced 合成冻结 + 关闭开关 dry-run

## 1. 背景与四段计划

Human 已选 A（彻底路线）：废掉 `_forced_global_entries()` 的合成，以及 `skip` 的「只管改名不管静默」例外——未注册引用应当直接报错，再逐条补注。直接关会让整树瞬间红，故分四段：

| 段 | 内容 | 默认行为 | 门禁 |
|---|---|---|---|
| A-1 | 冻结「本次会合成哪些名字」清单（旁路产物） | 不变 | `tree_sha` 前后一致 |
| A-2 | env `PAL3_NO_FORCED_GLOBALS=1` 下隔离树 dry-run，量化报错面 | 不变 | 只写 `/tmp` 与 `data/status/` |
| A-3 | 按桶补注（`.data` 94 / `.rdata` 62 分治） | — | 每批 `ok` 不回退 |
| A-4 | 关合成、删 `_forced_global_entries` 合成分支 | — | 整树绿 |

## 2. A-1 实现（`pipeline/gen/stages/emit_headers.py`）

- 新增 `_dump_synth_freeze(forced_names, extra_entries)`：在 `_forced_global_entries()` 调用点写 `data/status/synth_globals_freeze.json`；字段 `generated_at / git_head / count / ref_count / rows[{name,va,type,synthesized,referenced_by[]}]`；env `PAL3_DISABLE_FREEZE_DUMP=1` 可关。
- 只写旁路产物，不进任何发射路径 ⇒ 默认树字节不变。

### 2.1 实测（默认路径）

- `generated_at 2026-12-10T22:01:24+08:00`，`git_head 53498f5ca…`；
- `rows 3,079`（forced 名全集：decomp 引用名 ∩（IDA `_globals` ∪ IDA 形名）），其中 `synthesized = 503`（不在 export、按 IDA 形合成的定义）；
- `ref_count 12,518`（name×decomp 文件条目数）；
- `tree_sha(pal3/src, 排除 _manifest.json)` 开工前 `4a3ebd6ec594…`（996 文件），跑后**同值**；
- `S2 cpp: 231/231 ok | own-fail 0`。

### 2.2 与 lead seq1 清单的口径差

- lead 的 `data/status/forced_globals_frozen.json`：**156 条**「globals.cpp 有定义 + IDA 形 + globals.json 无条目」，`.data 94 / .rdata 62`，被引用 246 处。
- 本文件 `synthesized=503` 是「所有合成定义」（含 156 之外、名字在 export 但无注解、以及最终未发射的名），`forced=3079` 还包含已注解的引用名与 API 名（如 `AdjustWindowRect`）。
- 两者不矛盾：**156 = 503 ∩ 无注解条目 ∩ 实际发射**。A-3 补注以 lead 清单为人口，本文件用于「合成全集」追溯。

## 3. A-2 开关语义

`PAL3_NO_FORCED_GLOBALS=1` 时 `_forced_global_entries()` 返回 `(set(), [])`：

- 不再合成定义；`skip` 条目对引用名重新生效（原语义是 skip 只管改名、forced 保证定义）；
- 预期现象：`globals.cpp` 不再定义这些名 ⇒ 引用处 C2065/C2069，或头声明仍在外链缺失 LNK2001/2019（按名字逐条记）。

## 4. A-2 dry-run（隔离树 `/tmp/t663`）

- 隔离树：`pipeline/include/pal3/asm/data/tools` 实拷 260M，`pipeline.toml` 指 `/tmp/t663` 自己的 `annotations/decomp/output_src`；`EXPORT=0`（不跑 apply/export，用现有 decomp）。
- 运行：`cd /tmp/t663 && PYTHONPATH=/tmp/t663 PAL3_NO_FORCED_GLOBALS=1 python3 -m pipeline.cli codegen all`（后台，日志 `/tmp/cg663b.log`）。

### 4.1 结果（实测）

- 隔离树 `/tmp/t663`，`EXPORT=0`，`PAL3_NO_FORCED_GLOBALS=1`；`probe_census generated_at 2026-12-10T22:49:27`：
  **S2 189/231 ok**（own-fail 0 / imported-only 42），失败单元 42 个；
  C2065 共 **105** 条；派生级联 C2660 94 / C2109 40 / C2094 30 / C2440 15 / C2102 1 / C1003 1 / C1903 1。

| 桶 | C2065 条数 | 样例名（前 10） | 涉及单元（前 5） |
|---|---|---|---|
| `asc` | 36 | aD16(6), asc_5D8B80(4), aLevel(3), aMoney(2), aWarning(2), aFailToCreateWe(1), aWitch(1), aZ09(1), aZ06(1), aZ03(1) | CCBStage.cpp(8), CCBRoleState.cpp(3), CCBStageCam.cpp(3), CCBUICtrl.cpp(3), RoleSystem.cpp(3) |
| `dword` | 26 | dword_56D5F0(2), dword_56E148(2), dword_570324(1), dword_56FE98(1), dword_573810(1), dword_573C64(1), dword_573800(1), dword_573A5C(1), dword_56AEE8(1), dword_56B6F0(1) | SaleUI.cpp(10), GRPinput.cpp(4), LineupUI.cpp(2), CCBSkillWindow.cpp(1), CCBStage.cpp(1) |
| `off` | 21 | off_5EFAB4(1), off_5E7F20(1), off_5B9DF4(1), off_5B9DF0(1), off_5C9378(1), off_5706AC(1), off_5706C0(1), off_5E7ECC(1), off_5E7ED8(1), off_5E7F24(1) | SkillUI.cpp(5), TaskBookUI.cpp(4), LineupUI.cpp(2), CCBStageScene.cpp(1), CCBUICtrl.cpp(1) |
| `byte` | 16 | byte_5D89B0(2), byte_5D8B6C(1), byte_5D8974(1), byte_5D89A4(1), byte_5D8AC4(1), byte_5D8ABC(1), byte_5D8AB4(1), byte_5D8B44(1), byte_5D8B88(1), byte_5DE9E4(1) | CCBStageCam.cpp(5), CCBUICtrl.cpp(5), CCBCamControl.cpp(1), CCBRoleState.cpp(1), CCBStage.cpp(1) |
| `other` | 5 | index_0(2), animId(1), ppUI(1), g_strColHeadQuantity(1) | CCBUICtrl.cpp(3), CCBStage.cpp(1), PAL_GDB.cpp(1) |
| `word` | 1 | word_A00232(1) | CameraCtrl.cpp(1) |

- 失败单元 top：CCBCamControl.cpp(1), CCBRoleState.cpp(1), CCBSkillWindow.cpp(1), CCBStage.cpp(1), CCBStageCam.cpp(1), CCBStageScene.cpp(1), CCBSystem.cpp(1), CCBUI.cpp(1), PAL_GDB.cpp(1), GRPinput.cpp(1)
- 样例原文：
  - `pal3/src/Combat/CCBCamControl.cpp:226` `'byte_5D8B6C' : undeclared identifier`
  - `pal3/src/Combat/CCBRoleState.cpp:2383` `'byte_5D8974' : undeclared identifier`
  - `pal3/src/Combat/CCBRoleState.cpp:4004` `'aFailToCreateWe' : undeclared identifier`
  - `pal3/src/Combat/CCBRoleState.cpp:11734` `'aLevel' : undeclared identifier`
  - `pal3/src/Combat/CCBRoleState.cpp:11822` `'aMoney' : undeclared identifier`

**LNK 说明**：`probe` 只编译不链接；关合成后编译期即 C2065，LNK2001/2019 不会到达。若编译修完后再关定义，才需要在链接层量（`pipeline/link_probe.py`）。


## 5. 切换代价与分批建议

- **代价**：一次关合成 ⇒ **42/231 单元编译失败、105 条 C2065**（另有 180 条级联）。
- **分桶顺序建议**（按「改引用 vs 补注解」成本）：
  1. `asc` 36 条（字符串起点）：不补变量，引用处改 `父串 + 偏移` 或 `const char*` 常量——与 #659 的 86 条同一类；
  2. `dword` 26 条 + `off`/`flt`/`unk` 若干：`.rdata` 表按「父表 + 下标/偏移」或 `const` 数组建模；
  3. `byte` 类（含 `byte_5D8B6C` 等已 skip 串首）：同上走父串；
  4. 最后才是 `.data` 94 条里确属变量的（按 #664 五分类逐条补注）。
- **通过条件**：任一阶段都保持默认路径 `S2 231/231`；dry-run 只作为 A-3 的施工清单，不作为日常门禁。

## 6. 门禁

- 默认路径：`tree_sha` 不变（4a3ebd6e…）、`S2 231/231`、`check` 待复跑；
- dry-run：只写 `/tmp/t663` 与 `data/status/`。
