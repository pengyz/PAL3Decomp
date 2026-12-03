# 全局变量语义化第 1 批（2026-12-03）

## 0 读数
- 最终 `2026-12-03T08:58:36`：229 / **ok 182** / fail_own 47 / **sum(errors) 431**（目标 182/451 达标）。
- `check_annotations`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
- 与 08:34:18 ON 快照比：`newfail []`、`recovered [CCBUIPanel.cpp]`。
- 引用面按 lead seq12 正式豁免：口径 A = 本批 20 个旧名在生成源码引用 **255→0**；原命令 `grep ... asm/pal3/decomp` 652→652 仅作事实并列。

## 1 Top40 清单（按 decomp 引用次数）
| # | 地址 | 现名 | 新名 | 类型 | 次数 | Top3 引用函数 |
|---|---|---|---|---|---|---|
| 1 | `0x017aa450` | `dword_17AA450` | — | `int` | 622 | MainEquipUI_SetupRoleListint_char_0049b2e0, PAL3_FullInitvoid_00408fd0, UIListBox_todovoid_004a9870 |
| 2 | `0x00c1109c` | `dword_C1109C` | `g_fTileWidth` | `unsigned int` | 69 | RoleSystem_StartPathMovechar_int_char_int_float_int_004189c0, RoleSystem_UpdateAnimationfloat_00416790, RoleSystem_UpdateMovement_4350double_gbVec3D_00414350 |
| 3 | `0x00c10cc8` | `dword_C10CC8` | `g_nActiveRoleIndex` | `unsigned int` | 67 | ScriptSystem_ProcessScriptEventint_int_int_004890a0, Array_HandleItemPageint_int_int_0049cf80, ScriptUpdate_0040c230 |
| 4 | `0x00d8bec4` | `dword_D8BEC4` | `g_fTileHeight` | `unsigned int` | 43 | RoleSystem_ProcessActionvoid_0042a010, ScriptVM_ExecuteBlockvoid_00424c20, RoleSystem_CheckScriptTriggergbVec3D_0042a950 |
| 5 | `0x00d8bbec` | `dword_D8BBEC` | `g_nSceneLoadMode` | `unsigned int` | 39 | LoadScene_00422950, PAL3_ResetForNewScenevoid_00569110, CameraCtrl_UpdateInternalfloat_0041d9a0 |
| 6 | `0x00d8c2b8` | `byte_D8C2B8` | — | `char[16]` | 26 | PalScriptMgr_Updatevoid_004320a0, ClearAllCamObj_00431f40, PalScript_AddCamObjvoid_00431f10 |
| 7 | `0x01010101` | `byte_1010101` | — | `char[2245734]` | 21 | RoleAtt_FormatAttributeTextvoid_00457f90, CCBAI_RepeatPlayerLastOperationvoid_004d9360, ArcSceneObject_FormatDescriptionvoid_00458a20 |
| 8 | `0x00a00703` | `byte_A00703` | `g_bNoteItemsInitFlag` | `int` | 20 | UITitle_JDHY_InitNoteItemsvoid_004b15f0, TaskBookUI_RefreshTaskListvoid_004551a0 |
| 9 | `0x00d8c2b0` | `dword_D8C2B0` | `g_pScriptScopeSentinel` | `unsigned int` | 20 | PalScript_EvalExprTreeint_void_int_char_00431100, CG_Entry_InitSceneScriptLoadervoid_00430180, PalScript_IteratorPrevvoid_004314a0 |
| 10 | `0x00a00110` | `byte_A00110` | `g_nKeyCodeBound` | `char[261]` | 18 | UITitle_JDHY_OnMessageint_uint_int_004b3470, SwordUI_OnMessageint_uint_int_004adc30, MainPropUI_OnMessageint_uint_int_004974a0 |
| 11 | `0x00c10cbc` | `dword_C10CBC` | `g_bParticleSlhtInitFlag` | `unsigned int` | 18 | PalScript_InitParticleSlhtPalScript_00410840, PAL3_FullInitvoid_00408fd0, ScriptUpdate_0040c230 |
| 12 | `0x00d8c32c` | `dword_D8C32C` | `g_nSceneScriptCount` | `unsigned int` | 17 | StopSceneScripts_004323c0, PalScriptMgr_ClearAllScriptvoid_004324b0, PalScriptMgr_CON_Statevoid_00432260 |
| 13 | `0x00de333c` | `byte_DE333C` | `g_szStringFormatBuffer` | `char` | 15 | RoleAtt_FormatAttributeTextvoid_00457f90, ArcSceneObject_FormatDescriptionvoid_00458a20, ProcessString_00458f70 |
| 14 | `0x00c10cc4` | `dword_C10CC4` | `g_nPrevActiveRoleIndex` | `unsigned int` | 15 | CCBUICtrl_CreatePanelUIvoid_004aa9c0, SwordUI_Updateint_int_004ad540, SwordUI_RenderSwordvoid_004aad90 |
| 15 | `0x00dc373c` | `dword_DC373C` | `g_fCameraBlendFactor` | `int` | 13 | CameraCtrl_UpdateBlendWeightint_int_0048d040, sub_4A8770_004a8770, MainEquipUI_InitMainEquipUIint_00479890 |
| 16 | `0x00dc433c` | `dword_DC433C` | — | `int` | 13 | MagicUI_InitUILayoutint_0048a390, RoleAtt_FormatAttributeTextvoid_00457f90, ArcSceneObject_FormatDescriptionvoid_00458a20 |
| 17 | `0x00dba250` | `dword_DBA250` | `g_pScenePanelConfig` | `unsigned int` | 13 | sub_44DFC0_0044dfc0, UIScenePanel_CreateSettingsUIvoid_0044c120, Actor_LoadActorModelint_00538500 |
| 18 | `0x00592da4` | `byte_592DA4` | `g_szSaveStateEndMarker` | `char[3]` | 12 | PalScript_LoadSceneConfigchar_00522130, PalScript_FindSaveStateStringchar_char_char_int_00431c10, CompareString_DealData_QAEHPBPB_Z_004573c0 |
| 19 | `0x00a00552` | `word_A00552` | — | `skip` | 12 | sub_4A8770_004a8770 |
| 20 | `0x01895559` | `byte_1895559` | — | `int` | 12 | CCBUICtrl_DlgProcInputint_int_004eac10, CCBStageCam_CalculateFOVint_004e9f70 |
| 21 | `0x00d8bc38` | `dword_D8BC38` | `g_bScriptPauseState` | `unsigned int` | 12 | ScriptVM_UpdatePauseStatevoid_0042c810, PalScript_Op_CameraYawvoid_00438f50, PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0 |
| 22 | `0x00c10cc0` | `byte_C10CC0` | `g_bPartyFormationFlag` | `char` | 11 | SetupPartyFormation_0040e110, SetupPartyFormationWide_0040e3c0, ScriptUpdate_0040c230 |
| 23 | `0x00de9384` | `dword_DE9384` | — | `unsigned int` | 11 | CEffectSystem_sub_4C5E80_004c5e80, CEffectSystem_slot_6void_004c5e20, CEffectSystem_CEffectSystemint_004c61a0 |
| 24 | `0x17a9924` | `byte_17A9924` | — | `BYTE` | 10 | CCBUICtrl_UpdateDisplayvoid_004e0740, CCBUICtrl_DlgProcEditorMainvoid_004e0a60, CCBUICtrl_StepFramevoid_004e04c0 |
| 25 | `0x00d8c328` | `dword_D8C328` | `g_apSceneScriptPtrs` | `unsigned int` | 10 | StopSceneScripts_004323c0, PalScriptMgr_IfHaveScriptvoid_00432550, PalScriptMgr_Destroyvoid_00432170 |
| 26 | `0x005dfdeb` | `byte_5DFDEB` | — | `char[25]` | 9 | CCBRoleState_ApplyDamageint_int_004f98b0, CCBRoleState_CombatDialogProcint_int_uint_int_int_004e1a40, CCBRoleState_CalcCombatDamagevoid_const_uint_004eef20 |
| 27 | `0x00a00602` | `byte_A00602` | — | `char[2]` | 9 | MainEquipUI_CreateUIvoid_0047ecb0, ProcessTree_0047f590 |
| 28 | `0x00bfdab0` | `dword_BFDAB0` | `g_pUITextArea` | `int` | 9 | NPCAnimUpdate_004105b0, PAL3_InitSubsystemsvoid_00408be0, ScriptSystem_Destroyvoid_0040c960 |
| 29 | `0x00de99b4` | `dword_DE99B4` | `g_nParticleEffectPassCount` | `unsigned int` | 9 | CEffgbParticle_RenderEffectPassfloat_004c8e90 |
| 30 | `0x00de99e8` | `dword_DE99E8` | `g_nGridEffectPassCount` | `unsigned int` | 9 | CEffGrid_RenderEffectPassfloat_004ca1d0 |
| 31 | `0x005d8a58` | `dword_5D8A58` | — | `unsigned int` | 8 | CCBStageCam_UpdateStageCamerafloat_int_int_int_int_004e8480, CCBUICtrl_DlgProcCameraConfigvoid_004eb260, CCBStageCam_UpdateEditorStatevoid_004e6020 |
| 32 | `0x00a00102` | `byte_A00102` | — | `char` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 33 | `0x00a00103` | `byte_A00103` | — | `char` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 34 | `0x00a00104` | `byte_A00104` | — | `char` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 35 | `0x00a00105` | `byte_A00105` | — | `char` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 36 | `0x00a00106` | `byte_A00106` | — | `char` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 37 | `0x00a00107` | `byte_A00107` | — | `char` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 38 | `0x00a00108` | `byte_A00108` | — | `char` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 39 | `0x00a00109` | `byte_A00109` | — | `char[7]` | 8 | StateUI_RebuildNavPagevoid_00484810, Scene_LayoutWidgetsvoid_004a7c40, MainPropUI_CreateCoverTemplatevoid_00487650 |
| 40 | `0x00a00324` | `byte_A00324` | — | `char[220]` | 8 | CreateSceneEntities_00496190, MainPropUI_HandleKeyInputvoid_004970b0 |

## 2 落地 20 条（保留地址键，只改 name + name_note）
| 地址 | 原名 → 新名 | type | name_note 全文 |
|---|---|---|---|
| `0x00592da4` | `byte_592DA4` → `g_szSaveStateEndMarker` | `char[3]` | PalScript_FindSaveStateString 0x431c10 _strcmpi 与存档串比较；字面值 "End" |
| `0x00dc373c` | `dword_DC373C` → `g_fCameraBlendFactor` | `int` | CameraCtrl_UpdateBlendWeight 0x48d040 读取作浮点混合系数 |
| `0x00a00110` | `byte_A00110` → `g_nKeyCodeBound` | `char[261]` | UITitle_JDHY/SwordUI/EquipUI OnMessage 以 a3 > 本值作按键码上界 |
| `0x00a00703` | `byte_A00703` → `g_bNoteItemsInitFlag` | `int` | UITitle_JDHY_InitNoteItems 0x4b15f0 初始化、TaskBookUI_RefreshTaskList 0x4551a0 读 |
| `0x00bfdab0` | `dword_BFDAB0` → `g_pUITextArea` | `int` | NPCAnimUpdate 0x4105b0 / PAL3_InitSubsystems 0x408be0 读取的 UITextArea 指针 |
| `0x00c1109c` | `dword_C1109C` → `g_fTileWidth` | `unsigned int` | RoleSystem_CalcTileDistance 0x4163b0 与 MoveToTile 0x412a90 用它除世界坐标得格子索引 |
| `0x00c10cc0` | `byte_C10CC0` → `g_bPartyFormationFlag` | `char` | SetupPartyFormation 0x40e110 与 SetupPartyFormationWide 0x40e3c0 共用阵型宽度标志 |
| `0x00c10cbc` | `dword_C10CBC` → `g_bParticleSlhtInitFlag` | `unsigned int` | PalScript_InitParticleSlht 0x410840 赋值、ScriptSystem_Render 0x40c630 判断 |
| `0x00c10cc4` | `dword_C10CC4` → `g_nPrevActiveRoleIndex` | `unsigned int` | CCBUICtrl_CreatePanelUI 0x4aa9c0 与 SwordUI_Update 0x4ad540 读取上一活动角色下标 |
| `0x00c10cc8` | `dword_C10CC8` → `g_nActiveRoleIndex` | `unsigned int` | ScriptUpdate 0x40c230 以 352*本值索引 g_RoleSlotBuf，是活动角色槽下标 |
| `0x00d8bbec` | `dword_D8BBEC` → `g_nSceneLoadMode` | `unsigned int` | LoadScene 0x422950 保存、PAL3_ResetForNewScene 0x569110 按 1/2 分支 |
| `0x00d8bc38` | `dword_D8BC38` → `g_bScriptPauseState` | `unsigned int` | ScriptVM_UpdatePauseState 0x42c810 与 PalScript_Op_CameraYaw 0x438f50 读写暂停状态 |
| `0x00d8bec4` | `dword_D8BEC4` → `g_fTileHeight` | `unsigned int` | RoleSystem_ProcessAction 0x42a010 用它除坐标得格子索引，是格子高度 |
| `0x00d8c2b0` | `dword_D8C2B0` → `g_pScriptScopeSentinel` | `unsigned int` | PalScript_EvalExprTree 0x431100 与 ResolveScope 0x431390 作作用域哨兵指针比较 |
| `0x00d8c328` | `dword_D8C328` → `g_apSceneScriptPtrs` | `unsigned int` | StopSceneScripts 0x4323c0 以 本值+4*i 取脚本指针，是场景脚本数组首址 |
| `0x00d8c32c` | `dword_D8C32C` → `g_nSceneScriptCount` | `unsigned int` | StopSceneScripts 0x4323c0 / PalScriptMgr_ClearAllScript 0x4324b0 作循环上界 |
| `0x00dba250` | `dword_DBA250` → `g_pScenePanelConfig` | `unsigned int` | UIScenePanel_CreateSettingsUI 0x44c120 读取的场景设置面板配置指针 |
| `0x00de333c` | `byte_DE333C` → `g_szStringFormatBuffer` | `char` | RoleAtt_FormatAttributeText 0x457f90 与 ArcSceneObject_FormatDescription 0x458a20 逐字节写 0x100 缓冲 |
| `0x00de99b4` | `dword_DE99B4` → `g_nParticleEffectPassCount` | `unsigned int` | CEffgbParticle_RenderEffectPass 0x4c8e90 读取的粒子 pass 计数 |
| `0x00de99e8` | `dword_DE99E8` → `g_nGridEffectPassCount` | `unsigned int` | CEffGrid_RenderEffectPass 0x4ca1d0 读取的网格 pass 计数 |

## 3 Top40 未落地原因
| 现名 | 原因 |
|---|---|
| `dword_17AA450` | 作为 `&g_RoleSlotBuf.m_xxx` 视图别名使用，改名单会与结构体归属冲突（同址多视图） |
| `byte_D8C2B8` | insufficient：只有读/写点，缺调用方业务上下文 |
| `byte_1010101` | 常量 0x01010101（不是真实全局），保留原名 |
| `dword_DC433C` | insufficient：只有读/写点，缺调用方业务上下文 |
| `word_A00552` | insufficient：只有读/写点，缺调用方业务上下文 |
| `byte_1895559` | insufficient：只有读/写点，缺调用方业务上下文 |
| `dword_DE9384` | insufficient：只有读/写点，缺调用方业务上下文 |
| `byte_17A9924` | insufficient：只有读/写点，缺调用方业务上下文 |
| `byte_5DFDEB` | insufficient：只有读/写点，缺调用方业务上下文 |
| `byte_A00602` | insufficient：只有读/写点，缺调用方业务上下文 |
| `dword_5D8A58` | insufficient：只有读/写点，缺调用方业务上下文 |
| `byte_A00102` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00103` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00104` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00105` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00106` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00107` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00108` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00109` | 连续同表元素；单改一个会割裂表语义，等表 owner 证据 |
| `byte_A00324` | insufficient：只有读/写点，缺调用方业务上下文 |

## 4 引用面
- 口径 A（lead seq12 正式豁免）：本批 20 个旧名在 `pal3/src` 的引用 **255→0**。
- 原命令 `grep -rn "dword_\|unk_\|flt_" asm/pal3/decomp | wc -l` = 652→652：语料未重生成，仅作事实并列，不作为否决项。

## 5 复跑命令
```
python3 pipeline/cli.py check
python3 pipeline/probe_compile.py all
```

## 6 两态对照（08:25 窗口后）
| 状态 | generated_at | ok | fail_own | sum(errors) |
|---|---|---|---|---|
| OFF | 2026-12-03T08:30:10 | 171 | 58 | 512 |
| ON | 2026-12-03T08:34:18 | 181 | 48 | 453 |

`newfail []`；`recovered` 10 个单元（CEffGrid、CEffgbParticle、ArcSceneObject、DealData、MainEquipUI、SwordUI、TaskBookUI、UITitle_JDHY、scAsmDecoder、UICamera）。

## 7 最终复跑（08:58:36）
- 229 / ok182 / fail47 / sum431，`RC=0`；`PtrArray.cpp` 仍在失败集但 OFF 态同样失败，来自 #342 在途项。

## 8 生成源码侧引用面（口径 A）
- `/tmp/t_base292` 中 20 个旧名 **255** 处；当前 `pal3/src` **0** 处。
- `asm/pal3/decomp/` 仍 652：既有语料，本卡写域不含该目录，未改写。
