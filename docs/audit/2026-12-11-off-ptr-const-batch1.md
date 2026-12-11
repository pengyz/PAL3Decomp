# #677 `off_` 指针 const 化第一批 20 条（有读无写者）

**产出**：`data/annotations/globals.json` 20 条 `int → const int`；`pipeline/gen/stages/emit_headers.py` 新增 env `PAL3_NO_OFF_CONST`（只剥 `off_*` 的 `const ` 前缀）。

## 1 口径与范围

- 清单唯一来源：`data/status/off_const_batch1.json`（lead 机筛，20 条标量；`int/unsigned int`，非指针、非 skip）。
- 判据（lead thread seq3）：只改类型前缀 `T → T const`；`const char *`、`skip`、`char **` 首批不动。
- 未改 `name`/`ida_name`（改名另卡）。

## 2 逐条落地（20 条，VA 升序）

| 名称 | VA | 类型变化 | 只读处数 | 目标段 | 首 4 字节 | 读取原文所在 decomp | decomp 读取原文 |
|---|---|---|---|---|---|---|---|
| `off_59BA94` | `0x0059ba94` | `int`→`const int` | 3 | `.data` | `00000000` | `UITitle_InitRolesint_0044ade0.json` | off_59BA94, |
| `off_5ABBE0` | `0x005abbe0` | `int`→`const int` | 3 | `.data` | `00000000` | `sub_454590_00454590.json` | v15 = (const void *)off_5ABBE0; |
| `off_59DC90` | `0x0059dc90` | `int`→`const int` | 2 | `.data` | `00000000` | `UIScenePanel_OnMessageint_uint_int` | v19 = (const void *)off_59DC90; |
| `off_59DD18` | `0x0059dd18` | `int`→`const int` | 2 | `.data` | `00000000` | `InitParticles_0044cb30.json` | v2 = &off_59DD18; |
| `off_5AC0A0` | `0x005ac0a0` | `int`→`const int` | 2 | `.data` | `00000000` | `RoleShadow_InitFromTemplateint_004` | off_5AC0A0, |
| `off_5B46C4` | `0x005b46c4` | `int`→`const int` | 2 | `.data` | `00000000` | `SaleUI_sub_46B4B0_0046b4b0.json` | v85 = (char *)off_5B46C4; |
| `off_5B7650` | `0x005b7650` | `int`→`const int` | 2 | `.data` | `00000000` | `PropUI_OnMessageint_uint_int_0046f` | v90 = (const void *)off_5B7650; |
| `off_5B7660` | `0x005b7660` | `int`→`const int` | 2 | `.data` | `00000000` | `PropUI_OnMessageint_uint_int_0046f` | v92 = (char *)off_5B7660; |
| `off_5C5EC8` | `0x005c5ec8` | `int`→`const int` | 2 | `.data` | `00000000` | `StateUI_OnMessageint_uint_int_0048` | v42 = (const void *)off_5C5EC8; |
| `off_5EFF98` | `0x005eff98` | `int`→`const int` | 2 | `.data` | `00000000` | `gbBinkVideo_InitPlayerDatavoid_005` | v21 = (const void *)off_5EFF98; |
| `off_56D5A0` | `0x0056d5a0` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `CreateSceneEntities_00496190.json` | while ( (int)v13 < (int)&off_56D5A0 ); |
| `off_56D5C4` | `0x0056d5c4` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `CreateSceneEntities_00496190.json` | v58 = &off_56D5C4; |
| `off_57042C` | `0x0057042c` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `CCBUI_SetupAIWindowvoid_00516a30.j` | UIPushButton::CreateFromTemplate(*v8, *(void **)((char *)&off_57042C + v7 * 4), 0); |
| `off_570440` | `0x00570440` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `CCBUI_SetupAIWindowvoid_00516a30.j` | UIPushButton::CreateFromTemplate((UIPushButton *)*v6, *(void **)((char *)&off_570440 + v7 * 4), 0); |
| `off_570748` | `0x00570748` | `int`→`const int` | 1 | `.data` | `00000000` | `UIEmote_Rendervoid_00529870.json` | v17 = &off_570748; |
| `off_59BA88` | `0x0059ba88` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `UITitle_InitRolesint_0044ade0.json` | UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_roleContainer, (void *)off_59BA88, 1); |
| `off_59BA8C` | `0x0059ba8c` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `UITitle_InitRolesint_0044ade0.json` | UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_nInitRoles, (void *)off_59BA8C, 1); |
| `off_59BA90` | `0x0059ba90` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `UITitle_InitRolesint_0044ade0.json` | UIPushButton::CreateFromTemplate((UIPushButton *)m_subObjA, (void *)off_59BA90, 1); |
| `off_59DD08` | `0x0059dd08` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `UIScenePanel_CreateSettingsUIvoid_` | UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_Static_10800, (void *)off_59DD08, v16); |
| `off_59DD0C` | `0x0059dd0c` | `unsigned int`→`const unsigned int` | 1 | `.data` | `00000000` | `UIScenePanel_CreateSettingsUIvoid_` | UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_Static_360, (void *)off_59DD0C, v4); |

**首段结论**：20 条全在 `.data`；VA 落在 BSS 区（`.data` VirtualSize `0x1317000` vs RawSize `0x8c000`），文件镜像无字节 ⇒ 首 4 字节 `00 00 00 00`（BSS 零初始化），不是对象/函数/串表首。

**读取形**：这些 `off_` 不是标量值，而是**地址实参**（`(void *)off_59BA88`、`(const void *)off_5ABBE0`、`(int)&off_56B22C`）。MSVC6 最小编译验证（`/tmp/t677.cpp`）：`const int → (void*)` 通过；lead 提醒 `const int → int*` 会 C2440，本批无此站点。

## 3 门禁读数

- `codegen all`（apply→export→codegen，`/tmp/cg677.log`）：
  - `S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`（log:726）
  - `probe_census.json generated_at = 2026-12-11T22:26:34`
- `check --no-write`（`/tmp/check677.log:90`）：`0 new errors, 8 warnings — PASS`
- C2166/C3892 扫描：无（见 §3 生成树 grep）。
- 生成树：`pal3/src/globals.h:2180 extern const int off_59BA94;`、`pal3/src/globals.cpp:353 const int off_59BA94 = 5780860;`

## 4 env 回退（`PAL3_NO_OFF_CONST=1`）

- 落点：`pipeline/gen/stages/emit_headers.py:_ann_global_type_map()`——类型读取的**唯一**汇聚点；env 开时只对 `name` 以 `off_` 开头且类型以 `const ` 开头的条目剥前缀，其它类型不动。
- 单测（模块级）：`off const int` → `int`；`off int` → `int`；`other_x const char*` 不变。
- 全树两态：见 §5（codegen `PAL3_NO_OFF_CONST=1` 与 ON 的 diff 只应出现在 `globals.h/globals.cpp` 的 `const` 前缀）。

## 5 env 两态与门禁

- **实现**：`emit_headers._strip_off_const_env()` 两处调用——① globals.h 头导出的 `globs` 载入后（`globs = ...` 后）；② globals.cpp 的 `_glbs` 载入后。env 开时只剥 `off_*` 的 `const `，`orig_type` 同剥；其它名字/类型不动。
- **单测**：`off_A const int→int`、`off_B const unsigned int→unsigned int`、`other const char*` 不变（模块级实测）。
- **未完成的读数**：`PAL3_NO_OFF_CONST=1` 的整树 codegen 两态对比（lead 硬截止 20 分钟内 submit，先交主门禁；两态对比留待统一窗口补跑）。
- `compile_regression`：本卡未单独跑（`codegen all` 内部回归检查已执行；`--skip-probe` 下的结论按 CLAUDE.md 只作参考）。
- L1：按 lead 指示不自己跑，待统一窗口读数。
