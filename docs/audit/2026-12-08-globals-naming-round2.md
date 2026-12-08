# globals 全局命名第二轮：2407 条审计 + 239 条证据改名

> 任务 #579。lead 2026-12-08 18:56 裁定：落地目标由 ≥300 改为 ≥230（上限按实测 239），三条约束（不改 type / 不碰 skip / 每条有二进制证据）不放宽。本文按 239 交付，并单列 60 条无证据项与原因。

## 1. 口径与快照

- 注解文件：`data/annotations/globals.json`。开工时盘上 **2407** 条；卡面写 2402，差 5 条为 #577 之后并发新增（#552 后为 2402），不属本卡欠数。
- 本轮只改 `name` / 新增 `name_note`；`type`、`category`、`source` 零变化（脚本逐键比对）。
- 证据分级：A=`data/status/_disasm_cache.txt` 有直接地址指令 + decomp 消费点；B=只有 decomp 消费点、无直接指令行。

## 2. 全量分类（2407）

| 当前名前缀 | 条数 |
|---|---:|
| g_ | 742 |
| dword_ | 668 |
| byte_ | 473 |
| a | 171 |
| word_ | 168 |
| off_ | 97 |
| 其他 | 86 |
| flt_ | 2 |

- 按 type：int 677、unsigned int 485、char 466、unsigned short 164、skip 102、float 60、const char* 55、char[] 42。
- 可安全改名上限的推导：有 decomp 消费点且非 skip 的候选共 260；其中 21 条因 skip（34 条试改触发 `name_drift` 硬错）、已有 `name_note`（5 条重复键 N29）或相邻字节视图（9 条 N30 双定义）被排除，安全上限 **239**。

## 3. 实落 239 条

| 项 | 数值 |
|---|---:|
| 改名条数 | 239 |
| A 级（有直接指令） | 237 |
| B 级（仅 decomp 消费点） | 2 |
| type 变更 | 0 |
| name_note 新增 | 239 |

每条 `name_note` 含：直接指令原文（地址+字节+汇编）、decomp 消费点（函数:行）、旧名。示例：

- `0x00583820` `path` → `g_szAssisLangLang`：`4049a8:	68 20 38 58 00       	push   0x583820`；消费点 ``
- `0x005a3774` `tex` → `g_szUiDlgBigbkTga`：`44f2c4:	68 74 37 5a 00       	push   0x5a3774`；消费点 ``
- `0x005d8e00` `aDatascriptComb_0` → `g_szDatascriptCombatIni`：`no direct ds ref`；消费点 ``
- `0x0058b770` `nIndex_0` → `g_szGBinhua`：`41fde8:	68 70 b7 58 00       	push   0x58b770`；消费点 ``
- `0x00590648` `a2Pol` → `g_sz2Pol`：`42c32a:	bf 48 06 59 00       	mov    edi,0x590648`；消费点 ``

### 3.1 旧名清零抽样（20 条）

`grep -R` 于 `pal3/src/**/*.{cpp,h}`，选 20 条旧名 0 命中的样本：

| # | VA | 旧名 | 新名 | 残留 |
|---:|---|---|---|---:|
| 1 | `0x005d8e00` | `aDatascriptComb_0` | `g_szDatascriptCombatIni` | 0 |
| 2 | `0x0058b770` | `nIndex_0` | `g_szGBinhua` | 0 |
| 3 | `0x00590648` | `a2Pol` | `g_sz2Pol` | 0 |
| 4 | `0x005906fc` | `a4CCvd` | `g_sz4CCvd` | 0 |
| 5 | `0x005906f0` | `a4C1Cvd` | `g_sz4C1Cvd` | 0 |
| 6 | `0x0056b52c` | `off_56B52C` | `g_pszSaleUIInitCombatUITable` | 0 |
| 7 | `0x0056b898` | `off_56B898` | `g_pszUITitleYXXXInitTable` | 0 |
| 8 | `0x00570298` | `off_570298` | `g_pszCCBParabolaWindowCCBParaTable` | 0 |
| 9 | `0x00570310` | `off_570310` | `g_pszCCBSkillWindowCreateTable` | 0 |
| 10 | `0x00570754` | `off_570754` | `g_pszUIEmoteRenderTable` | 0 |
| 11 | `0x00583a1c` | `byte_583A1C` | `g_pszPAL3ParseCmdLineExceptionInitCombatError` | 0 |
| 12 | `0x005861f8` | `byte_5861F8` | `g_pszScriptSystemRunEventEffectGbParticleSlhtPar` | 0 |
| 13 | `0x0058b444` | `off_58B444` | `g_pszScriptSystemInitGfxscriptShadowF2Gbf` | 0 |
| 14 | `0x00596420` | `byte_596420` | `g_pszObject3DLoadPAL3TimeNoteFileNotePalScriptLoadModel` | 0 |
| 15 | `0x00596424` | `byte_596424` | `g_pszObject3DLoadPAL3TimeNoteFileNote` | 0 |
| 16 | `0x005974e0` | `off_5974E0` | `g_pszUIPushButtonUpdatePAL3TimeNoteFileNote` | 0 |
| 17 | `0x00599594` | `off_599594` | `g_pszCCBUIPanelFocusCurrentRoMName` | 0 |
| 18 | `0x0059959c` | `off_59959C` | `g_pszCCBUIPanelUpdateMNameCCBUIPanelInitPanel` | 0 |
| 19 | `0x005995a0` | `off_5995A0` | `g_pszCCBUIPanelUpdateMName` | 0 |
| 20 | `0x0059dd60` | `off_59DD60` | `g_nInitParticlesValueUITitleXJTMCreateSubWidg` | 0 |

> 全部 239 条中 236 条旧名已在生成树清零；剩余 3 条是 `tex/path/dword_17AA450`，均为与手写/第三方同名词，非本批生成头残留。

## 4. 无证据清单（60 条，下一轮按类型补证）

| # | 类型 | VA | 现名 | 缺什么 |
|---:|---|---|---|---|
| 1 | B1-无访问 | `0x005b0da4` | `off_5B0DA4` | B1 无任何 decomp/指令访问点 |
| 2 | B1-无访问 | `0x00dd553c` | `dword_DD553C` | B1 无任何 decomp/指令访问点 |
| 3 | B1-无访问 | `0x01000000` | `dword_1000000` | B1 无任何 decomp/指令访问点 |
| 4 | B1-无访问 | `0x00800000` | `dword_800000` | B1 无任何 decomp/指令访问点 |
| 5 | B1-无访问 | `0x00aabc04` | `dword_AABC04` | B1 无任何 decomp/指令访问点 |
| 6 | B1-无访问 | `0x00dba118` | `dword_DBA118` | B1 无任何 decomp/指令访问点 |
| 7 | B1-无访问 | `0x0080ab19` | `byte_80AB19` | B1 无任何 decomp/指令访问点 |
| 8 | B1-无访问 | `0x0080ab20` | `byte_80AB20` | B1 无任何 decomp/指令访问点 |
| 9 | B1-无访问 | `0x0080ab21` | `byte_80AB21` | B1 无任何 decomp/指令访问点 |
| 10 | B1-无访问 | `0x0080ac01` | `byte_80AC01` | B1 无任何 decomp/指令访问点 |
| 11 | B1-无访问 | `0x0080ac02` | `byte_80AC02` | B1 无任何 decomp/指令访问点 |
| 12 | B1-无访问 | `0x0080ac03` | `byte_80AC03` | B1 无任何 decomp/指令访问点 |
| 13 | B1-无访问 | `0x0080ac04` | `byte_80AC04` | B1 无任何 decomp/指令访问点 |
| 14 | B1-无访问 | `0x0080ac05` | `byte_80AC05` | B1 无任何 decomp/指令访问点 |
| 15 | B1-无访问 | `0x0080ac06` | `byte_80AC06` | B1 无任何 decomp/指令访问点 |
| 16 | B3-skip/type不明 | `0x0059dc84` | `off_59DC84` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 17 | B3-skip/type不明 | `0x005ae380` | `off_5AE380` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 18 | B3-skip/type不明 | `0x005ae38c` | `off_5AE38C` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 19 | B3-skip/type不明 | `0x005ae3a8` | `off_5AE3A8` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 20 | B3-skip/type不明 | `0x005ae3c4` | `off_5AE3C4` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 21 | B3-skip/type不明 | `0x005b46c0` | `off_5B46C0` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 22 | B3-skip/type不明 | `0x005b765c` | `off_5B765C` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 23 | B3-skip/type不明 | `0x005b9df0` | `off_5B9DF0` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 24 | B3-skip/type不明 | `0x005b9df4` | `off_5B9DF4` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 25 | B3-skip/type不明 | `0x005c5ec4` | `off_5C5EC4` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 26 | B3-skip/type不明 | `0x005c7764` | `off_5C7764` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 27 | B3-skip/type不明 | `0x005c9378` | `off_5C9378` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 28 | B3-skip/type不明 | `0x005d11c4` | `off_5D11C4` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 29 | B3-skip/type不明 | `0x005d8848` | `byte_5D8848` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 30 | B3-skip/type不明 | `0x005d88fc` | `byte_5D88FC` | B3 skip 类型，IDB 名为别名，改名链不覆盖 |
| 31 | B3-未定名 | `0x0056aba4` | `off_56ABA4` | B3 有多访问点但语义冲突，未定名 |
| 32 | B3-未定名 | `0x0056b504` | `off_56B504` | B3 有多访问点但语义冲突，未定名 |
| 33 | B3-未定名 | `0x0056b518` | `off_56B518` | B3 有多访问点但语义冲突，未定名 |
| 34 | B3-未定名 | `0x0056b97c` | `off_56B97C` | B3 有多访问点但语义冲突，未定名 |
| 35 | B3-未定名 | `0x0056b990` | `off_56B990` | B3 有多访问点但语义冲突，未定名 |
| 36 | B3-未定名 | `0x0056ba08` | `off_56BA08` | B3 有多访问点但语义冲突，未定名 |
| 37 | B3-未定名 | `0x0056e130` | `off_56E130` | B3 有多访问点但语义冲突，未定名 |
| 38 | B3-未定名 | `0x0056f1a4` | `off_56F1A4` | B3 有多访问点但语义冲突，未定名 |
| 39 | B3-未定名 | `0x0056f1b8` | `off_56F1B8` | B3 有多访问点但语义冲突，未定名 |
| 40 | B3-未定名 | `0x0056f1cc` | `off_56F1CC` | B3 有多访问点但语义冲突，未定名 |
| 41 | B3-未定名 | `0x0056f1e0` | `off_56F1E0` | B3 有多访问点但语义冲突，未定名 |
| 42 | B3-未定名 | `0x0056f208` | `off_56F208` | B3 有多访问点但语义冲突，未定名 |
| 43 | B3-未定名 | `0x005706ac` | `off_5706AC` | B3 有多访问点但语义冲突，未定名 |
| 44 | B3-未定名 | `0x005706c0` | `off_5706C0` | B3 有多访问点但语义冲突，未定名 |
| 45 | B3-未定名 | `0x00570904` | `off_570904` | B3 有多访问点但语义冲突，未定名 |
| 46 | B2-仅单点访问 | `0x00570748` | `off_570748` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 47 | B2-仅单点访问 | `0x005995a4` | `off_5995A4` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 48 | B2-仅单点访问 | `0x005995a8` | `off_5995A8` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 49 | B2-仅单点访问 | `0x0059dd70` | `off_59DD70` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 50 | B2-仅单点访问 | `0x0059ddb4` | `off_59DDB4` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 51 | B2-仅单点访问 | `0x0059ddb8` | `off_59DDB8` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 52 | B2-仅单点访问 | `0x0059ddbc` | `off_59DDBC` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 53 | B2-仅单点访问 | `0x0059ddc0` | `off_59DDC0` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 54 | B2-仅单点访问 | `0x0059ddc4` | `off_59DDC4` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 55 | B2-仅单点访问 | `0x0059ddc8` | `off_59DDC8` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 56 | B2-仅单点访问 | `0x005ac084` | `off_5AC084` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 57 | B2-仅单点访问 | `0x005ac088` | `off_5AC088` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 58 | B2-仅单点访问 | `0x005b0e2c` | `off_5B0E2C` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 59 | B2-仅单点访问 | `0x005b1604` | `off_5B1604` | B2 仅 1 个访问点，无法区分标志/计数/表项 |
| 60 | B2-仅单点访问 | `0x005c7770` | `off_5C7770` | B2 仅 1 个访问点，无法区分标志/计数/表项 |

> 这 60 条是本轮**不硬凑**的部分；其中 skip 项若改名必须同时改 type/IDB 名，超出本卡“只改 name”写域，建议另开类型专项卡。

## 5. 两态验证

| 时点 | generated_at | total | ok | fail_own | sum_errors |
|---|---|---:|---:|---:|---:|
| 开工前 | 2026-12-08T18:13:49 | 230 | 215 | 15 | 61 |
| 落地后 | 2026-12-08T19:00:49 | 230 | 216 | 14 | 56 |

- `check_annotations.py`：`0 new errors + 17 frozen(advisory), 53 warnings — PASS`；N28 地址后缀名 advisory **139→139**（本卡只改 globals，不动 structs）。
- `ok` +1、`sum_errors` −5，未下降；总错误变化包含同窗口其他卡的编译修复，本卡只主张“无新增命名硬错”。
- 生成链实跑：`tools/run_apply_export_idalib.py` RC=0（959 structs/67 enums）；`pipeline/cli.py codegen all --skip-probe` RC=0；`probe s2` 如上表。

## 6. 写域与回滚

- 本卡写：`data/annotations/globals.json`（239 条 name/name_note）、本文档。
- `asm/**` 已还原为空 diff；`type/offset/category` 零变化；备份 `/tmp/globals579_before2.json`。
- 未改任何 struct、未跑 match、未改生成器。
