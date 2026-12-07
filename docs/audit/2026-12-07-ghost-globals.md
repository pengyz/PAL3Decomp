# 幽灵全局普查：宿主/别名/字面量分级与 A 档清单

日期：2026-12-07｜任务：#547（`tsk_01M98ARTJ2399XF6S8NZC4`，只读）

## 0. 口径（按 lead #547 Thread seq2 收窄）

lead 在 Thread seq2 把本卡首版收窄为：**不用交 2440 条全覆盖分级，只交 A 档清单 ≤100 条**，每条一行：
`全局名|地址|宿主类|宿主偏移|宿主成员类型|匹配依据（decomp 原文一条）`。判据：宿主类 `structs/<T>.json` 里存在成员，其 offset 等于「全局地址 − 宿主基址」，且类型与全局声明**兼容**（同宽指针/同标量/数组元素型）。清单落 `data/status/ghost_globals.json`。

本 doc 仍给出 2440 条的四类预算表，便于后续全量卡；A 档只列 72 条（≤100）。

- 人口：`data/annotations/globals.json` 键数 **2440**。
- 宿主：全局 type 为**非指针**结构体/类名（或该类数组），且其 size 可在 `asm/pal3/ida_structs.json` 或 `data/annotations/structs/<T>.json:binary_size` 取到、≥16B。
- 别名：地址严格落在宿主区间 `(base, base+size)` 内，且不等于宿主基址。
- 字面量：`category=string_literal`，或名字 `asc_*`，或 `type` 为 `const char[]`。
- off 指针：名字 `off_*`（其值指向表/代码，不是普通标量）。
- function_static：既有 `category=function_static`；standalone：其余。

## 1. 2440 条预算表

| 类 | 条数 | 判据 | 3 个代表 |
|---|---:|---|---|
| host | 45 |  | g_CCBStageData(0x58caa8)、g_palScript(0xc10968)、g_gamefrm(0xdb9fd0) |
| host_interior | 380 | 见 §0 | g_nRoleSystem_58B38C(0x58b38c)、g_EffEditorState(0x5d4df4)、dword_17AA450(0x17aa450) |
| literal | 258 | 见 §0 | ArgList(0x56a660)、asc_5B74B8(0x5b74b8)、off_56ABA4(0x56aba4) |
| off_ptr | 119 | 见 §0 | off_56B22C(0x56b22c)、off_56B24C(0x56b24c)、off_5DC9C0(0x5dc9c0) |
| function_static | 41 | 见 §0 | dword_DC25E8(0xdc25e8)、dword_DC25EC(0xdc25ec)、dword_DC25F0(0xdc25f0) |
| standalone | 1597 | 见 §0 | g_pVFileSys(0x56a598)、g_fHeuristicScale(0x56a5e0)、g_bActorFlag(0x56a634) |
| **合计** | **2440** | | |

## 2. 宿主区间表

生成：`/tmp/build_ghost.py` 的 `hosts` 段；size 来源 `asm/pal3/ida_structs.json`（优先）或 `data/annotations/structs/<T>.json:binary_size`。共 **45** 个宿主区间，区间内其他全局 **380** 条。

| 宿主全局 | 基址 | size | 宿主类 | 区间内全局数 |
|---|---:|---:|---|---:|
| g_RoleSystemData | 0x58b260 | 404 | tagRoleSystemData | 1 |
| g_EffMgrData | 0x5d4dac | 1500 | tagEffMgrData | 1 |
| g_effectLogger | 0x5d550c | 6360 | Logger | 2 |
| g_BaseVFileSystem | 0x7cc178 | 917972 | gbVFileSystem | 12 |
| g_ScreenMode | 0xa3a7d8 | 1835912 | gbBinkVideo | 19 |
| g_PlayerAttBuffer2 | 0xabcd00 | 1412 | ARC_PlayerAtt | 1 |
| g_ScriptCounters | 0xc02050 | 16 | ScriptCounter | 1 |
| g_RoleSystemMain | 0xc020f8 | 8704 | RoleSystem | 2 |
| g_C10Data | 0xc042f8 | 60 | tagC10Data | 1 |
| g_RoleTeamArray | 0xc04360 | 16 | Array | 3 |
| g_nSceneFlags | 0xc04370 | 16 | Array | 3 |
| g_SceneArray | 0xc04380 | 16 | Array | 3 |
| g_SceneArray2 | 0xc04390 | 16 | Array | 3 |
| g_RoleSlotBuf | 0xc043a0 | 8704 | RoleSystem | 4 |
| g_palScript | 0xc10968 | 2176 | PalScript | 177 |
| g_ScriptSystemData | 0xd8b318 | 4128 | ScriptSystemData | 32 |
| g_apSceneScriptPtrs | 0xd8c328 | 16 | PtrArray | 1 |
| g_gamefrm | 0xdb9fd0 | 28268 | UIGameFrm | 18 |
| g_17A7BData | 0x17a7b54 | 48 | tag17A7BData | 1 |
| g_RoleSystemCombat | 0x17a8ae8 | 8704 | RoleSystem | 102 |
| g_CombatTaskData | 0x17aad4c | 384 | tagCombatTaskData | 1 |
| g_StageRoleData | 0x17abc60 | 160 | tagStageRoleData | 1 |

其余宿主区间内无其他 globals 条目（未列出，均已在 JSON `host_intervals`）。

## 3. A 档清单（72 条，host 成员已存在 + 类型兼容 + ≥1 decomp 原文）

| # | 全局名 | 地址 | 宿主类 | 偏移 | 宿主成员 | 成员类型 | 匹配 | decomp 原文 |
|---:|---|---|---:|---:|---|---|---|---|
| 1 | dword_C10A1C | 0xc10a1c | PalScript | 0xb4 | m_unk_0xB4 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1183` dword_C10A1C = 0; |
| 2 | dword_C10A20 | 0xc10a20 | PalScript | 0xb8 | m_unk_0xB8 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1185` dword_C10A20 = 302; |
| 3 | dword_C10A28 | 0xc10a28 | PalScript | 0xc0 | m_unk_0xC0 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1187` dword_C10A28 = 45; |
| 4 | dword_C10A38 | 0xc10a38 | PalScript | 0xd0 | m_unk_0xD0 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1190` dword_C10A38 = 15; |
| 5 | dword_C10A48 | 0xc10a48 | PalScript | 0xe0 | m_unk_0xE0 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1193` dword_C10A48 = 50; |
| 6 | dword_C10A4C | 0xc10a4c | PalScript | 0xe4 | m_unk_0xE4 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1192` dword_C10A4C = 20; |
| 7 | dword_C10A50 | 0xc10a50 | PalScript | 0xe8 | m_unk_0xE8 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1194` dword_C10A50 = 305; |
| 8 | dword_C10A88 | 0xc10a88 | PalScript | 0x120 | m_unk_0x120 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1205` dword_C10A88 = 15; |
| 9 | dword_C10A98 | 0xc10a98 | PalScript | 0x130 | m_unk_0x130 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1208` dword_C10A98 = 45; |
| 10 | dword_C10A9C | 0xc10a9c | PalScript | 0x134 | m_unk_0x134 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1207` dword_C10A9C = 23; |
| 11 | dword_C10AA8 | 0xc10aa8 | PalScript | 0x140 | m_unk_0x140 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1212` dword_C10AA8 = 50; |
| 12 | dword_C10AAC | 0xc10aac | PalScript | 0x144 | m_unk_0x144 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1211` dword_C10AAC = 32; |
| 13 | dword_C10AB0 | 0xc10ab0 | PalScript | 0x148 | m_unk_0x148 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1213` dword_C10AB0 = 311; |
| 14 | dword_C10AB8 | 0xc10ab8 | PalScript | 0x150 | m_unk_0x150 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1215` dword_C10AB8 = 45; |
| 15 | dword_C10ABC | 0xc10abc | PalScript | 0x154 | m_unk_0x154 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1214` dword_C10ABC = 0; |
| 16 | dword_C10AC0 | 0xc10ac0 | PalScript | 0x158 | m_unk_0x158 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1216` dword_C10AC0 = 312; |
| 17 | dword_C10ACC | 0xc10acc | PalScript | 0x164 | m_unk_0x164 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1217` dword_C10ACC = 5; |
| 18 | dword_C10AD0 | 0xc10ad0 | PalScript | 0x168 | m_unk_0x168 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1219` dword_C10AD0 = 313; |
| 19 | dword_C10AE8 | 0xc10ae8 | PalScript | 0x180 | m_unk_0x180 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1224` dword_C10AE8 = 45; |
| 20 | dword_C10AEC | 0xc10aec | PalScript | 0x184 | m_unk_0x184 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1223` dword_C10AEC = 25; |
| 21 | dword_C10AF0 | 0xc10af0 | PalScript | 0x188 | m_unk_0x188 | unsigned int | exact | `PAL3_FullInitvoid_00408fd0.json:1225` dword_C10AF0 = 315; |
| 22 | dword_17AA450 | 0x17aa450 | RoleSystem | 0x1968 | dword_17AA450 | int | exact | `Actor_UpdateFramefloat_00531260.json:356` if ( !CCBStage::GetByIndex((CCBStage *)(&g_RoleSlotBuf.dword_17AA450 + 138), (int *)&v52.z) ) |
| 23 | KEEP_dword_0205C | 0xc0205c | ScriptCounter | 0xc | nResourceID | int | exact | `RoleSystem_UpdateFollowerMovementfloat_0041a450.json:196` LODWORD(pConfig.x) = *(&KEEP_dword_0205C + 4 * v22); |
| 24 | g_fRoleAnimFrameTime | 0xd8bbc0 | ScriptSystemData | 0x8a8 | m_fTimerA | float | exact | `RoleSystem_SetAnimFramevoid_00422540.json:3` g_fRoleAnimFrameTime = 12.0 + 12.0; |
| 25 | g_fScriptTimerB | 0xd8bef0 | ScriptSystemData | 0xbd8 | m_fTimerB | float | exact | `PalScriptMgr_ExecuteOpcodevoid_0042ebe0.json:270` if ( v62.x - v36 * 0.5 <= g_fScriptTimerB ) |
| 26 | g_apSceneScriptPtrs | 0xd8c328 | ScriptSystemData | 0x1010 | m_CmdObjArray0 | PtrArray | exact | `StopSceneScripts_004323c0.json:11` m_nSize = g_apSceneScriptPtrs.m_nSize; |
| 27 | g_textBoxManager | 0xdba134 | UIGameFrm | 0x164 | m_nSaveSlot | int | exact | `ScriptVM_ExecuteBlockvoid_00424c20.json:1580` PalScriptMgr::ShowTextBox((PalScriptMgr *)&g_textBoxManager, v84); |
| 28 | byte_DBA25C | 0xdba25c | UIGameFrm | 0x28c | m_bSceneLoaded | char | exact | `PalScriptMgr_IsWaitCompletevoid_00434cc0.json:3` return byte_DBA25C[0] \|\| (char *)g_CCBEditorInst.m_dwTrickID[361] == this->m_scriptMain.m_pData; |
| 29 | g_pSceneTransitionEnd | 0xdba0ac | UIGameFrm | 0xdc | g_pSceneTransitionEnd | unchar * | ptr | `Actor_DoSceneTransitiondouble_int_00537a90.json:178` while ( (int)v14 < (int)&g_pSceneTransitionEnd ); |
| 30 | dword_C10A08 | 0xc10a08 | PalScript | 0xa0 | m_nAnimState | int | scalar | `UICamera_FindNearestTargetvoid_004230d0.json:94` while ( (int)v9 < (int)&dword_C10A08 ); |
| 31 | dword_C10A10 | 0xc10a10 | PalScript | 0xa8 | m_nItemCheck | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1146` memset(&dword_C10A10, 0, 0x190u); |
| 32 | dword_C10A18 | 0xc10a18 | PalScript | 0xb0 | m_RoleEmoteData | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1184` dword_C10A18 = 45; |
| 33 | dword_C10A3C | 0xc10a3c | PalScript | 0xd4 | m_RoleEmoteSub | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1189` dword_C10A3C = 5; |
| 34 | dword_C10A40 | 0xc10a40 | PalScript | 0xd8 | m_nTodo_0D8 | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1191` dword_C10A40 = 304; |
| 35 | dword_C10A60 | 0xc10a60 | PalScript | 0xf8 | m_fCamScale | float | scalar | `PAL3_FullInitvoid_00408fd0.json:1197` dword_C10A60 = 321; |
| 36 | dword_C10A68 | 0xc10a68 | PalScript | 0x100 | m_nUpdateState | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1199` dword_C10A68 = 45; |
| 37 | dword_C10A7C | 0xc10a7c | PalScript | 0x114 | m_fRenderScaleX | float | scalar | `PAL3_FullInitvoid_00408fd0.json:1201` dword_C10A7C = 5; |
| 38 | dword_C10A80 | 0xc10a80 | PalScript | 0x118 | m_fScaleY | float | scalar | `PAL3_FullInitvoid_00408fd0.json:1203` dword_C10A80 = 323; |
| 39 | dword_C10A8C | 0xc10a8c | PalScript | 0x124 | m_fInterval | float | scalar | `PAL3_FullInitvoid_00408fd0.json:1204` dword_C10A8C = 14; |
| 40 | dword_C10A90 | 0xc10a90 | PalScript | 0x128 | m_fElapsed | float | scalar | `PAL3_FullInitvoid_00408fd0.json:1206` dword_C10A90 = 324; |
| 41 | dword_C10AA0 | 0xc10aa0 | PalScript | 0x138 | m_nTodo_138 | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1209` dword_C10AA0 = 325; |
| 42 | dword_C10AC8 | 0xc10ac8 | PalScript | 0x160 | m_EncampConfig | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1218` dword_C10AC8 = 45; |
| 43 | dword_C10AD8 | 0xc10ad8 | PalScript | 0x170 | m_nRepeatCount | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1221` dword_C10AD8 = 15; |
| 44 | dword_C10ADC | 0xc10adc | PalScript | 0x174 | m_nMaxRepeats | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1220` dword_C10ADC = 15; |
| 45 | dword_C10AE0 | 0xc10ae0 | PalScript | 0x178 | m_nCycleCount | int | scalar | `PAL3_FullInitvoid_00408fd0.json:1222` dword_C10AE0 = 314; |
| 46 | g_fTileWidth | 0xc1109c | PalScript | 0x734 | m_fSceneTileSize | float | scalar | `RoleSystem_TryMoveToTargetshort_int_00418dc0.json:71` v23 = (__int64)((v28 - *(float *)(RolePtr + 136)) / *(float *)&g_fTileWidth); |
| 47 | dword_C110CC | 0xc110cc | PalScript | 0x764 | _todo_764 | int | scalar | `Role_Rolevoid_00411900.json:77` dword_C110CC = gbCrc32Compute(pszOpt2); |
| 48 | dword_C110D0 | 0xc110d0 | PalScript | 0x768 | m_roleEmoteState | int | scalar | `RoleSystem_PlayActionchar_int_00414f90.json:38` dword_C110D0 = m_pRoleObj; |
| 49 | g_nSceneLoadMode | 0xd8bbec | ScriptSystemData | 0x8d4 | m_nGameMode | int | scalar | `CameraCtrl_UpdateInternalfloat_0041d9a0.json:57` if ( g_nRoleSystem_58B234 && g_nSceneLoadMode != 1 ) |
| 50 | g_vBigMapRoleAxisX | 0xd8bbf0 | ScriptSystemData | 0x8d8 | m_nTodo_8D8 | float | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:111` g_vBigMapRoleAxisX = 0; |
| 51 | g_vBigMapRoleAxisY | 0xd8bbf4 | ScriptSystemData | 0x8dc | m_nTodo_8DC | float | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:112` g_vBigMapRoleAxisY = 0; |
| 52 | g_vBigMapRoleAxisZ | 0xd8bbf8 | ScriptSystemData | 0x8e0 | m_nTodo_8E0 | float | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:113` g_vBigMapRoleAxisZ = 1065353216; |
| 53 | dword_D8BC00 | 0xd8bc00 | ScriptSystemData | 0x8e8 | m_nTodo_8E8 | float | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:51` dword_D8BC00 = 0; |
| 54 | dword_D8BC04 | 0xd8bc04 | ScriptSystemData | 0x8ec | m_nTodo_8EC | float | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:53` dword_D8BC04 = 0; |
| 55 | dword_D8BC08 | 0xd8bc08 | ScriptSystemData | 0x8f0 | m_nTodo_8F0 | int | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:54` dword_D8BC08 = 1065353216; |
| 56 | g_vecBigMapRoleRotation | 0xd8bc10 | ScriptSystemData | 0x8f8 | m_nTodo_8F8 | int | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:43` g_vecBigMapRoleRotation = 1065353216; |
| 57 | dword_D8BC14 | 0xd8bc14 | ScriptSystemData | 0x8fc | m_nTodo_8FC | int | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:45` dword_D8BC14 = 0; |
| 58 | dword_D8BC18 | 0xd8bc18 | ScriptSystemData | 0x900 | m_nTodo_900 | int | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:46` dword_D8BC18 = 0; |
| 59 | g_uiBigMapRenderFlags | 0xd8bc2c | ScriptSystemData | 0x914 | m_bMapRenderFlags | unsigned char[1] | scalar | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:33` if ( (g_uiBigMapRenderFlags[0] & 1) == 0 ) |
| 60 | g_nSceneTransitionParamA | 0xd8bc30 | ScriptSystemData | 0x918 | m_nScriptCounter0 | int | scalar | `ResetSceneFlags_004236b0.json:6` g_nSceneTransitionParamA = 0; |
| 61 | g_nSceneTransitionParamB | 0xd8bc34 | ScriptSystemData | 0x91c | m_nScriptCounter1 | int | scalar | `ResetSceneFlags_004236b0.json:7` g_nSceneTransitionParamB = 0; |
| 62 | g_bScriptPauseState | 0xd8bc38 | ScriptSystemData | 0x920 | m_nScriptFlag | int | scalar | `PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:271` LOBYTE(g_bScriptPauseState) = this->m_szScriptFile[3] == 0; |
| 63 | g_fTileHeight | 0xd8bec4 | ScriptSystemData | 0xbac | m_g_fTimeDelta | float | scalar | `ScriptVM_ExecuteBlockvoid_00424c20.json:263` fdiv    g_fTileHeight |
| 64 | g_fRoleRotationStepDivisor | 0xd8c17c | ScriptSystemData | 0xe64 | m_fScriptTileSize2 | float | scalar | `PalScriptMgr_ExecuteFramefloat_0042f460.json:112` / *(float *)&g_fRoleRotationStepDivisor)) ) |
| 65 | g_nScriptEventCount | 0xd8c31c | ScriptSystemData | 0x1004 | m_nTodo_1004 | int | scalar | `PtrArray_IsArrayReadyvoid_004325a0.json:8` if ( !(_WORD)g_nScriptEventCount ) |
| 66 | g_pScriptEventArray | 0xd8c320 | ScriptSystemData | 0x1008 | m_nTodo_1008 | int | scalar | `PtrArray_IsArrayReadyvoid_004325a0.json:10` for ( i = 0; _strcmpi(String1, (const char *)(i + g_pScriptEventArray + 8)); i += 72 ) |
| 67 | g_anScriptHSPeriodTable | 0xdba014 | UIGameFrm | 0x44 | m_nField_044 | int | scalar | `Actor_DoSceneTransitiondouble_int_00537a90.json:171` v14 = &g_anScriptHSPeriodTable; |
| 68 | g_nArcSaveMoney | 0xdba240 | UIGameFrm | 0x270 | m_nPlayerMoney | int | scalar | `UITitle_ArcSave_OnMessageint_uint_int_0047c430.json:23` if ( g_nArcSaveMoney ) |
| 69 | g_nArcSaveMoneyAdd | 0xdba244 | UIGameFrm | 0x274 | m_nMoneyAdd | int | scalar | `PalScript_Op_FadeNormalvoid_00436c60.json:10` g_nArcSaveMoneyAdd = *((_DWORD *)String + 1); |
| 70 | g_nArcSaveMoneySub | 0xdba248 | UIGameFrm | 0x278 | m_nMoneySub | int | scalar | `PalScript_Op_SwitchRSvoid_00437120.json:9` g_nArcSaveMoneySub = *((_DWORD *)String + 1); |
| 71 | g_nArcSaveStorePriceMod | 0xdba24c | UIGameFrm | 0x27c | m_nStorePriceMod | int | scalar | `gbBinkVideo_LoadScreenScenedouble_float_00533250.json:310` PalScriptMgr::Destroy((PalScriptMgr *)g_nArcSaveStorePriceMod); |
| 72 | g_nArcSaveReputation | 0xdba254 | UIGameFrm | 0x284 | m_nReputation | int | scalar | `PalScript_Op_SetBigMapElementvoid_00436f40.json:9` g_nArcSaveReputation = *((_DWORD *)String + 1); |

匹配分布：exact 28、ptr 1、scalar 43。exact/ptr 可直接给 #548 首批；scalar 仅同宽标量，需 #548 编译验证。

13 条 host 成员命中但无 decomp 原文（如 `KEEP_`/静态初始化）未入 A 档，留在 JSON 之外的排除说明：缺少访问原文，不足以证明是幽灵声明。

## 4. `off_*` 分类

`off_*` 共 **160** 条。逐个读其 4 字节值并按 PE 节表判目标节：

- 指向 `.data`：**156**（表/字符串池/结构体内部，需按表类型再分，不是 vtable 基址）；
- 指向 `.text`：**4**（回调/函数指针形式）；
- 等于已注解 vtable 基址或落在槽内：**0**（133 张已注解 vtable 与 160 个 `off_*` 地址/目标均不重合）。

因此本卡不把 `off_*` 并入 A 档；它们属于指针表/字面量别名，归 B/C 的后续卡。

## 5. 归并方案（A/B/C）

| 档 | 条数 | 内容 | 预期改法 | 2 个样例 |
|---|---:|---|---|---|
| A | 72 | 宿主成员已存在、类型兼容、有访问原文 | #548 逐条删全局声明，`codegen`+`probe` 验证；C2065/C2039 即回滚 | `dword_C10AF0`(PalScript+0x188)、`g_textBoxManager`(UIGameFrm+0x164) |
| B | 308 | 地址落在宿主区间，但成员缺失/类型不兼容/无原文 | 逐条补宿主成员或改访问点，不能先删 | `g_nRoleSystem_58B38C`(tagRoleSystemData+0x12C)、`dword_17AA450`(RoleSystem+0x1968) |
| C | 2015 | 字面量258 + off119 + function_static41 + standalone1597 | 不归并：字面量留 `literal_pool`；off 按表定名；standalone 另卡正名/拆对象 | `asc_5B74B8`、`off_56B24C`、`g_pVFileSys` |

预算闭合：A72 + B308 + C2015 + 宿主基址45 = 2440。A/B 同属 host_interior 380，host 基址是宿主本身、不是幽灵声明。

## 6. 复跑与只读检查

```bash
python3 /tmp/build_ghost.py              # 生成 data/status/ghost_globals.json
python3 - <<'PY'                         # 抽样复核：宿主+成员+类型
import json; d=json.load(open("data/status/ghost_globals.json"))
print(len(d["rows"]), d["classification_sum"], d["host_interval_count"])
PY
git status --porcelain data/annotations | wc -l
```

只读实测：`git status --porcelain data/annotations | wc -l` 输出 **14**，全部是前序已验收卡（#533/#536/#538/#544 等）的未提交改动，不是本卡写入；本卡只写本 doc 与 `data/status/ghost_globals.json`，未跑 codegen/probe/match。
