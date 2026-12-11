# forced∩literal_pool 残余（#676 首批 40 条）
- 生成：2026-12-11（承宇）
- 口径：`literal_pool.json`(entries dict) ∩ `asm/pal3/ida_structs.json._globals`(dict)，名字在 `asm/pal3/decomp/*.json` 中仍出现（词边界整词）
- 实测计数：pool∩export_globals = 706；其中 decomp 仍引用 **353** 条（#673 doc 记 354，差 1 条为 `aLockBackBuffer`：池里有、export 里名字已被另一注解覆盖，计数口径差，见下）

## 1. 根因（阻断）
- `pipeline/ida/apply_annotations.py:4167 _apply_literal_pool_types()` 内使用未定义的 `til`；`parse_decl` 抛 `NameError` 被 `except Exception` 吞掉，逐条 `_skip+=1`。
- 实证：`pipeline/ida/_logs/apply_annotations_log.txt:316` → `[lit-pool] literal pool types: ok=0 skip=6491 (total=6491)`。
- 后果：池条目从不 `apply_tinfo`/`create_strlit`，decomp 继续用旧 IDA 名 ⇒ forced 合成继续 ⇒ #673 的门只能删非 forced 的 184 条。
- IDB 抽样：`0x5C9190` name=`byte_5C9190` type=`char[5]` is_strlit=False；手工 `create_strlit(0x5C9190,5,STRTYPE_C)` 后同函数 Hex-Rays `lstrcatA(..., byte_5C9190)`→`asc_5C9190`。

## 2. 修复与验收路径（需扩写域）
1. 修 `_apply_literal_pool_types()`：函数内 `_til = ida_typeinf.get_idati()`，`parse_decl(_tif,_til,...)`；
2. `apply→export` 重跑（预计 6491 池条目全部生效，decomp 字符串内联，forced 大幅缩水）；
3. `codegen all` 两态：`globals.cpp` 定义数、`S2 231/231`、`check 0 new`；
4. 若全池生效 diff 过大，可加 `PAL3_LITPOOL_APPLY=1` 白名单（仅 40 条 VA）分批跑。

## 3. 首批 40 条候选（单文件引用 ≤3 次，优先 char[]）
| # | VA | decomp 名 | pool 名 | refs | 文件 |
|---|---|---|---|---|---|
| 1 | `0x005e6d84` | `aSubgameHocksho` | `aSubgameHocksho` | 3 | `UIScene_InitScriptSceneint_00524230` |
| 2 | `0x005d8eb0` | `byte_5D8EB0` | `asc_5D8EB0` | 3 | `CCBRoleState_IsBossint_uint_004ef4a0` |
| 3 | `0x0056a898` | `dword_56A898` | `None` | 3 | `RoleSystem_LoadWeaponModelchar_0041b420` |
| 4 | `0x005d8eb8` | `byte_5D8EB8` | `asc_5D8EB8` | 3 | `CCBRoleState_IsBossint_uint_004ef4a0` |
| 5 | `0x005962a0` | `aM16` | `aM16` | 2 | `PalScript_Op_CameraYawvoid_00438f50` |
| 6 | `0x0056c624` | `aUiGamemainuiCo_3` | `aUiGamemainuiCo_3` | 2 | `UIBigMap_GetChildCountint_int_00491c30` |
| 7 | `0x005d89f8` | `byte_5D89F8` | `asc_5D89F8` | 2 | `PartySetupDialogProc_004e5800` |
| 8 | `0x005d5468` | `aGfxscriptAlpha` | `aGfxscriptAlpha` | 2 | `CEffMgr_Createint_int_int_004cda10` |
| 9 | `0x005b1e6c` | `aItemId` | `aItemId` | 2 | `DealData_LoadStoreConfigchar_00457490` |
| 10 | `0x005d8dc4` | `dword_5D8DC4` | `None` | 2 | `sub_4FA760_004fa760` |
| 11 | `0x005b0bd4` | `aSD` | `aSD` | 2 | `StateUI_UpdateAttributeDisplayint_char_float_00493420` |
| 12 | `0x005c749c` | `aUiGamemainuiLi_2` | `aUiGamemainuiLi_2` | 2 | `StateUI_CreatePreviewSceneRoleStatePanel_00483650` |
| 13 | `0x005d53e8` | `aCouldNotMalloc` | `aCouldNotMalloc` | 2 | `LogCreateFailureReport_004cd0d0` |
| 14 | `0x005889fc` | `aGetexp` | `aGetexp` | 2 | `RoleSystem_UpdateFollowerMovementfloat_0041a450` |
| 15 | `0x005f4b9c` | `flt_5F4B9C` | `None` | 2 | `MiniGame2Update_0052f350` |
| 16 | `0x005d8db8` | `dword_5D8DB8` | `None` | 2 | `sub_4FA760_004fa760` |
| 17 | `0x00608f3c` | `aGfxscriptUiNot` | `aGfxscriptUiNot` | 2 | `Parent_Data_NewEffectvoid_0053fec0` |
| 18 | `0x00608f08` | `aGfxscriptUiTex` | `aGfxscriptUiTex` | 2 | `Parent_Data_NewEffectvoid_0053fec0` |
| 19 | `0x005df370` | `byte_5DF370` | `asc_5DF370` | 1 | `CCBUI_CreateItemWindowvoid_00517df0` |
| 20 | `0x005c5be8` | `aUiGamemainuiJu_17` | `aUiGamemainuiJu_17` | 1 | `Object3D_LoadActorModelint_0047fd90` |
| 21 | `0x005df718` | `byte_5DF718` | `asc_5DF718` | 1 | `CCBMagicWindow_CreateButtonint_int_0051bc70` |
| 22 | `0x005c5adc` | `aUiGamemainuiJu_1` | `aUiGamemainuiJu_1` | 1 | `MainEquipUI_CreateUIvoid_0047ecb0` |
| 23 | `0x005f4d80` | `aObstruct` | `aObstruct` | 1 | `SceneObj_LoadObstructionvoid_0052fb70` |
| 24 | `0x0056bab0` | `aUiGamemainuiCo_1` | `aUiGamemainuiCo_1` | 1 | `UITitle_XJTM_UpdateMonsterEntryint_int_00487c40` |
| 25 | `0x00596228` | `aC_0` | `aC_0` | 1 | `PalScript_Op_HaveItemvoid_004378e0` |
| 26 | `0x00592da8` | `asc_592DA8` | `aBigmapScriptLo` | 1 | `PalScript_ReLoadScriptvoid_00431fb0` |
| 27 | `0x00608ecc` | `aGfxscriptUiPar` | `aGfxscriptUiPar` | 1 | `Parent_Data_NewEffectvoid_0053fec0` |
| 28 | `0x005debdc` | `byte_5DEBDC` | `asc_5DEBDC` | 1 | `CCBUI_SetupAIWindowvoid_00516a30` |
| 29 | `0x005bc940` | `off_5BC940` | `None` | 1 | `MainEquipUI_OnMessageint_uint_int_0047b6c0` |
| 30 | `0x005dea64` | `byte_5DEA64` | `asc_5DEA64` | 1 | `CCBUI_SetupAIWindowvoid_00516a30` |
| 31 | `0x005d3e9c` | `aGfxscriptGeomG` | `aGfxscriptGeomG` | 1 | `RenderTarget3_Initvoid_004b65f0` |
| 32 | `0x005d8f28` | `byte_5D8F28` | `asc_5D8F28` | 1 | `CCBRoleState_ProcessRounduint_int_int_int_004f3e20` |
| 33 | `0x005df3bc` | `byte_5DF3BC` | `asc_5DF3BC` | 1 | `CCBUI_CreateItemWindowvoid_00517df0` |
| 34 | `0x005e25f4` | `aSale` | `aSale` | 1 | `PalScript_LoadSceneConfigchar_00522130` |
| 35 | `0x00583988` | `aHeight` | `aHeight` | 1 | `PAL3_CheckSystemRequireint_00406310` |
| 36 | `0x005a374c` | `aUiDlgSelbkTga` | `aUiDlgSelbkTga` | 1 | `UIGameFrm_InitUIComponentsvoid_0044f130` |
| 37 | `0x005d8f68` | `byte_5D8F68` | `asc_5D8F68` | 1 | `CCBRoleState_ProcessRounduint_int_int_int_004f3e20` |
| 38 | `0x005d4d70` | `dword_5D4D70` | `dword_5D4D70` | 1 | `CEffAction_GetEditorTaskDescriptionint_004c1270` |
| 39 | `0x005c5c90` | `aUiGamemainuiJu_13` | `aUiGamemainuiJu_13` | 1 | `Object3D_LoadActorModelint_0047fd90` |
| 40 | `0x005d37bc` | `aUiGamemainuiSy_9` | `aUiGamemainuiSy_9` | 1 | `UITitle_JDHY_PopulateContentvoid_004b0820` |

## 4. 全量清单与分批
- 全量 353 条（按引用数降序）见附录 A；建议每批 40 条（按 decomp 文件聚簇，减少整树 churn），首批取上表 40 条。
- 预期收益：首批 40 条对应 `globals.cpp` 定义约 40 行（若被 forced 多定义则更多）；全量 353 条一次清掉可降约 300+ 行。

## 5. 口径差异说明
- #673 记录 354：其计数含 `aLockBackBuffer@0x005d4530`（pool 有、`_globals` 里也有，但 decomp 只出现 1 次且名字与 export 不同）；本次整词匹配为 353。两数差异已列，不强行凑 354。

## 附录 A：全量 353 条
| VA | decomp 名 | pool 名 | refs | 文件数 |
|---|---|---|---|---|
| `0x005861c0` | `name` | `aLossallmoney` | 44030 | 3582 |
| `0x00592df8` | `pszName` | `aInitSce` | 197 | 33 |
| `0x005955dc` | `String1` | `aPal3op` | 151 | 22 |
| `0x00570618` | `index` | `aHw` | 148 | 20 |
| `0x005b7468` | `aNone` | `aNone` | 49 | 18 |
| `0x0058b454` | `filename` | `aDatascriptScen_0` | 43 | 9 |
| `0x005d0f80` | `aUiGamemainuiSw` | `aUiGamemainuiSw` | 42 | 2 |
| `0x005837b4` | `msg` | `aCouldNotAlloca` | 41 | 11 |
| `0x005b7484` | `aName` | `aName` | 34 | 11 |
| `0x005bc720` | `asc_5BC720` | `aUiAssistantCom_11` | 21 | 4 |
| `0x005839a0` | `param_1` | `aConfigIni` | 21 | 7 |
| `0x00586160` | `tex` | `aUiFlexNote_0` | 21 | 6 |
| `0x005b0b2c` | `aUiGamemainuiSy` | `aUiGamemainuiSy` | 20 | 2 |
| `0x005b747c` | `aPrice` | `aPrice` | 14 | 4 |
| `0x005d87f8` | `dword_5D87F8` | `None` | 12 | 2 |
| `0x005c5414` | `aUiGamemainuiJu` | `aUiGamemainuiJu` | 10 | 2 |
| `0x005efbd0` | `pszModelName` | `aEncampScene` | 10 | 3 |
| `0x00590634` | `aM15` | `aM15` | 9 | 2 |
| `0x005d87fc` | `dword_5D87FC` | `None` | 9 | 2 |
| `0x005889bc` | `aOver` | `aOver` | 9 | 8 |
| `0x00583a28` | `aSoftwareSoftst` | `aSoftwareSoftst` | 9 | 5 |
| `0x00a01b00` | `byte_A01B00` | `None` | 9 | 1 |
| `0x00588994` | `pszOpt2` | `aHold` | 9 | 4 |
| `0x00592e74` | `aLongkui` | `aLongkui` | 8 | 8 |
| `0x0059628c` | `pTemplate` | `aEffectscn104sT` | 8 | 2 |
| `0x00592e60` | `aChangqing` | `aChangqing` | 8 | 8 |
| `0x005ecf20` | `aSubgameApprais` | `aSubgameApprais` | 8 | 1 |
| `0x005d8dc0` | `dword_5D8DC0` | `None` | 8 | 1 |
| `0x00592e6c` | `aZixuan` | `aZixuan` | 8 | 8 |
| `0x00588968` | `pszOpt1` | `aC08` | 8 | 2 |
| `0x00592e7c` | `aXuejian` | `aXuejian` | 8 | 8 |
| `0x00583a54` | `aWriteRegError` | `aWriteRegError` | 7 | 7 |
| `0x005d8b80` | `byte_5D8B80` | `asc_5D8B80` | 7 | 6 |
| `0x005d4144` | `aGfxscriptAddit` | `aGfxscriptAddit` | 7 | 5 |
| `0x00592e84` | `aJingtian` | `aJingtian` | 7 | 7 |
| `0x005c91c4` | `aLv` | `aLv` | 6 | 1 |
| `0x005c5614` | `aUiGamemainuiJu_22` | `aUiGamemainuiJu_22` | 6 | 2 |
| `0x005e9068` | `pszTexBase` | `aSubgameApprais_18` | 6 | 2 |
| `0x005c91b8` | `aUsetimes` | `aUsetimes` | 6 | 1 |
| `0x005c9190` | `byte_5C9190` | `asc_5C9190` | 6 | 2 |
| `0x0056b6f0` | `dword_56B6F0` | `None` | 6 | 1 |
| `0x0056e148` | `dword_56E148` | `None` | 6 | 3 |
| `0x00583990` | `aDisplay` | `aDisplay` | 6 | 2 |
| `0x00608ca8` | `aEndfile` | `aEndfile` | 6 | 2 |
| `0x005c3cf0` | `aSubgameHocksho_1` | `aSubgameHocksho_1` | 6 | 2 |
| `0x0059db00` | `aSec1` | `aSec1` | 6 | 6 |
| `0x005d0ee8` | `aGu` | `aGu` | 6 | 1 |
| `0x005889cc` | `aOutdist` | `aOutdist` | 5 | 4 |
| `0x00596254` | `aEnd` | `aEnd` | 5 | 3 |
| `0x005b0c04` | `aSoftwareSoftst_0` | `aSoftwareSoftst_0` | 5 | 5 |
| `0x005d3850` | `aM05` | `aM05` | 5 | 3 |
| `0x005b0c20` | `aSeek` | `aSeek` | 5 | 5 |
| `0x0059625c` | `aMovieB` | `aMovieB` | 5 | 5 |
| `0x005b1ce4` | `aAcptquantum` | `aAcptquantum` | 5 | 1 |
| `0x0058b44c` | `dir` | `aRole` | 5 | 2 |
| `0x005d3854` | `aM04` | `aM04` | 4 | 3 |
| `0x005e2a38` | `byte_5E2A38` | `asc_5E2A38` | 4 | 1 |
| `0x005c5514` | `aUiGamemainuiJu_23` | `aUiGamemainuiJu_23` | 4 | 2 |
| `0x005e28e4` | `aLoPeriodplus` | `aLoPeriodplus` | 4 | 1 |
| `0x005c3d18` | `aUiFlexNote` | `aUiFlexNote` | 4 | 4 |
| `0x0056cb24` | `aUiGamemainuiCo_4` | `aUiGamemainuiCo_4` | 4 | 1 |
| `0x005e286c` | `aResume` | `aResume` | 4 | 1 |
| `0x005e2a3c` | `byte_5E2A3C` | `asc_5E2A3C` | 4 | 1 |
| `0x0056d5f0` | `dword_56D5F0` | `None` | 4 | 3 |
| `0x005e6d84` | `aSubgameHocksho` | `aSubgameHocksho` | 3 | 1 |
| `0x005861a8` | `aGetmoney` | `aGetmoney` | 3 | 2 |
| `0x005889ec` | `aGetitem` | `aGetitem` | 3 | 3 |
| `0x005d8eb0` | `byte_5D8EB0` | `asc_5D8EB0` | 3 | 1 |
| `0x0059058c` | `aM09` | `aM09` | 3 | 3 |
| `0x00583a48` | `aSGameA` | `aSGameA` | 3 | 3 |
| `0x005889a8` | `aTagWeapon1` | `aTagWeapon1` | 3 | 3 |
| `0x0058b4a4` | `aGfxscriptShado` | `aGfxscriptShado` | 3 | 2 |
| `0x0056b77c` | `dword_56B77C` | `None` | 3 | 2 |
| `0x005c5a78` | `aUiGamemainuiJu_4` | `aUiGamemainuiJu_4` | 3 | 3 |
| `0x0056a898` | `dword_56A898` | `None` | 3 | 1 |
| `0x0059062c` | `aM22` | `aM22` | 3 | 3 |
| `0x005a0d74` | `aSGameB` | `aSGameB` | 3 | 3 |
| `0x0059b08c` | `aDatascriptScen` | `aDatascriptScen` | 3 | 3 |
| `0x005d41ec` | `byte_5D41EC` | `asc_5D41EC` | 3 | 3 |
| `0x005d8eb8` | `byte_5D8EB8` | `asc_5D8EB8` | 3 | 1 |
| `0x005e9040` | `aUiGamemainuiPa_2` | `aUiGamemainuiPa_2` | 3 | 2 |
| `0x005861f0` | `aWe015` | `aWe015` | 3 | 3 |
| `0x005a0d68` | `aSGameC` | `aSGameC` | 3 | 3 |
| `0x005b0b88` | `aUiGamemainuiSy_16` | `aUiGamemainuiSy_16` | 2 | 2 |
| `0x0060bdc8` | `stru_60BDC8` | `None` | 2 | 2 |
| `0x005d8e20` | `byte_5D8E20` | `asc_5D8E20` | 2 | 2 |
| `0x005706cc` | `stru_5706CC` | `apD` | 2 | 2 |
| `0x005c5d08` | `aUiGamemainuiJu_10` | `aUiGamemainuiJu_10` | 2 | 2 |
| `0x005962a0` | `aM16` | `aM16` | 2 | 1 |
| `0x005b0b4c` | `aUiGamemainuiSy_5` | `aUiGamemainuiSy_5` | 2 | 2 |
| `0x0056c624` | `aUiGamemainuiCo_3` | `aUiGamemainuiCo_3` | 2 | 1 |
| `0x005d89f8` | `byte_5D89F8` | `asc_5D89F8` | 2 | 1 |
| `0x005d5468` | `aGfxscriptAlpha` | `aGfxscriptAlpha` | 2 | 1 |
| `0x005b1e6c` | `aItemId` | `aItemId` | 2 | 1 |
| `0x0056b568` | `dword_56B568` | `None` | 2 | 2 |
| `0x0058899c` | `aTagWeapon2` | `aTagWeapon2` | 2 | 2 |
| `0x005c5ce4` | `aUiGamemainuiJu_11` | `aUiGamemainuiJu_11` | 2 | 2 |
| `0x005d8dc4` | `dword_5D8DC4` | `None` | 2 | 1 |
| `0x005b0bd4` | `aSD` | `aSD` | 2 | 1 |
| `0x0056b540` | `dword_56B540` | `None` | 2 | 2 |
| `0x005c59d4` | `aUiGamemainuiJu_9` | `aUiGamemainuiJu_9` | 2 | 2 |
| `0x0056b57c` | `dword_56B57C` | `None` | 2 | 2 |
| `0x005d8e3c` | `byte_5D8E3C` | `asc_5D8E3C` | 2 | 2 |
| `0x005d893c` | `byte_5D893C` | `asc_5D893C` | 2 | 2 |
| `0x005b0a88` | `aUiGamemainuiSy_3` | `aUiGamemainuiSy_3` | 2 | 2 |
| `0x005c749c` | `aUiGamemainuiLi_2` | `aUiGamemainuiLi_2` | 2 | 1 |
| `0x00596204` | `aAddskill` | `aAddskill` | 2 | 2 |
| `0x005d53e8` | `aCouldNotMalloc` | `aCouldNotMalloc` | 2 | 1 |
| `0x005d8938` | `byte_5D8938` | `asc_5D8938` | 2 | 2 |
| `0x0056b5b8` | `dword_56B5B8` | `None` | 2 | 2 |
| `0x0056b4dc` | `dword_56B4DC` | `None` | 2 | 2 |
| `0x005889fc` | `aGetexp` | `aGetexp` | 2 | 1 |
| `0x0056b4f0` | `dword_56B4F0` | `None` | 2 | 2 |
| `0x005f4b9c` | `flt_5F4B9C` | `None` | 2 | 1 |
| `0x005d8e30` | `byte_5D8E30` | `asc_5D8E30` | 2 | 2 |
| `0x005d8db8` | `dword_5D8DB8` | `None` | 2 | 1 |
| `0x005961f4` | `aLoseitem` | `aLoseitem` | 2 | 2 |
| `0x0056b554` | `dword_56B554` | `None` | 2 | 2 |
| `0x00608f3c` | `aGfxscriptUiNot` | `aGfxscriptUiNot` | 2 | 1 |
| `0x00608f08` | `aGfxscriptUiTex` | `aGfxscriptUiTex` | 2 | 1 |
| `0x0058de68` | `aM02` | `aM02` | 2 | 2 |
| `0x0060895c` | `aExceptionS` | `aExceptionS` | 2 | 2 |
| `0x0056b5a4` | `dword_56B5A4` | `None` | 2 | 2 |
| `0x0056b590` | `dword_56B590` | `None` | 2 | 2 |
| `0x00598c14` | `aQ07` | `aQ07` | 2 | 2 |
| `0x005b0b08` | `aUiGamemainuiSy_0` | `aUiGamemainuiSy_0` | 2 | 2 |
| `0x005d8e48` | `byte_5D8E48` | `asc_5D8E48` | 2 | 2 |
| `0x005d8940` | `byte_5D8940` | `asc_5D8940` | 2 | 2 |
| `0x005b7474` | `aNum1` | `aNum1` | 2 | 2 |
| `0x005df370` | `byte_5DF370` | `asc_5DF370` | 1 | 1 |
| `0x005c5be8` | `aUiGamemainuiJu_17` | `aUiGamemainuiJu_17` | 1 | 1 |
| `0x005df718` | `byte_5DF718` | `asc_5DF718` | 1 | 1 |
| `0x005c5adc` | `aUiGamemainuiJu_1` | `aUiGamemainuiJu_1` | 1 | 1 |
| `0x005f4d80` | `aObstruct` | `aObstruct` | 1 | 1 |
| `0x0056bab0` | `aUiGamemainuiCo_1` | `aUiGamemainuiCo_1` | 1 | 1 |
| `0x00596228` | `aC_0` | `aC_0` | 1 | 1 |
| `0x00592da8` | `asc_592DA8` | `aBigmapScriptLo` | 1 | 1 |
| `0x00608ecc` | `aGfxscriptUiPar` | `aGfxscriptUiPar` | 1 | 1 |
| `0x005debdc` | `byte_5DEBDC` | `asc_5DEBDC` | 1 | 1 |
| `0x005bc940` | `off_5BC940` | `None` | 1 | 1 |
| `0x005dea64` | `byte_5DEA64` | `asc_5DEA64` | 1 | 1 |
| `0x005d3e9c` | `aGfxscriptGeomG` | `aGfxscriptGeomG` | 1 | 1 |
| `0x005d8f28` | `byte_5D8F28` | `asc_5D8F28` | 1 | 1 |
| `0x005df3bc` | `byte_5DF3BC` | `asc_5DF3BC` | 1 | 1 |
| `0x005e25f4` | `aSale` | `aSale` | 1 | 1 |
| `0x00583988` | `aHeight` | `aHeight` | 1 | 1 |
| `0x005a374c` | `aUiDlgSelbkTga` | `aUiDlgSelbkTga` | 1 | 1 |
| `0x005d8f68` | `byte_5D8F68` | `asc_5D8F68` | 1 | 1 |
| `0x005d4d70` | `dword_5D4D70` | `dword_5D4D70` | 1 | 1 |
| `0x005c5c90` | `aUiGamemainuiJu_13` | `aUiGamemainuiJu_13` | 1 | 1 |
| `0x005d37bc` | `aUiGamemainuiSy_9` | `aUiGamemainuiSy_9` | 1 | 1 |
| `0x00583a04` | `aSoftcursor` | `aSoftcursor` | 1 | 1 |
| `0x00608b1c` | `aScene` | `aScene` | 1 | 1 |
| `0x00608e78` | `aGfxscriptGeomN` | `aGfxscriptGeomN` | 1 | 1 |
| `0x005f75e4` | `aSubgameSkeeWea` | `aSubgameSkeeWea` | 1 | 1 |
| `0x005d4214` | `aNotSupportedFi` | `aNotSupportedFi` | 1 | 1 |
| `0x00609010` | `aSoftwareSoftst_1` | `aSoftwareSoftst_1` | 1 | 1 |
| `0x005c7500` | `aUiGamemainuiLi_3` | `aUiGamemainuiLi_3` | 1 | 1 |
| `0x005d4230` | `aInfo` | `aInfo` | 1 | 1 |
| `0x005d0fa8` | `aUiGamemainuiPa_0` | `aUiGamemainuiPa_0` | 1 | 1 |
| `0x005a68b8` | `aSeldlg` | `aSeldlg` | 1 | 1 |
| `0x00583968` | `aRate` | `aRate` | 1 | 1 |
| `0x005b1a50` | `aSt_0` | `aSt_0` | 1 | 1 |
| `0x005d8948` | `byte_5D8948` | `asc_5D8948` | 1 | 1 |
| `0x005ef66c` | `aSD_7` | `aSD_7` | 1 | 1 |
| `0x005efb20` | `aSubgameEncampm_3` | `aSubgameEncampm_3` | 1 | 1 |
| `0x005c5b68` | `aUiGamemainuiJu_20` | `aUiGamemainuiJu_20` | 1 | 1 |
| `0x00590574` | `aLessweight` | `aLessweight` | 1 | 1 |
| `0x005861b4` | `aLossmoney` | `aLossmoney` | 1 | 1 |
| `0x005def70` | `byte_5DEF70` | `asc_5DEF70` | 1 | 1 |
| `0x005d8f40` | `byte_5D8F40` | `asc_5D8F40` | 1 | 1 |
| `0x005c5c10` | `aUiGamemainuiJu_16` | `aUiGamemainuiJu_16` | 1 | 1 |
| `0x00583970` | `aDepthbits` | `aDepthbits` | 1 | 1 |
| `0x005d89f0` | `byte_5D89F0` | `asc_5D89F0` | 1 | 1 |
| `0x005f9d04` | `byte_5F9D04` | `asc_5F9D04` | 1 | 1 |
| `0x005df6d0` | `byte_5DF6D0` | `asc_5DF6D0` | 1 | 1 |
| `0x0059061c` | `aPol` | `aPol` | 1 | 1 |
| `0x005db6c4` | `dword_5DB6C4` | `None` | 1 | 1 |
| `0x005d4d58` | `dword_5D4D58` | `dword_5D4D58` | 1 | 1 |
| `0x00590624` | `aCvd` | `aCvd` | 1 | 1 |
| `0x00608af4` | `aDatascriptMusi` | `aDatascriptMusi` | 1 | 1 |
| `0x0058378c` | `aCouldNotAlloca_0` | `aCouldNotAlloca_0` | 1 | 1 |
| `0x00596220` | `aA1` | `aA1` | 1 | 1 |
| `0x00590650` | `aM22_0` | `aM22_0` | 1 | 1 |
| `0x00609028` | `ValueName` | `aCdriver` | 1 | 1 |
| `0x00608b24` | `aCombat` | `aCombat` | 1 | 1 |
| `0x0058de90` | `aM19_0` | `aM19_0` | 1 | 1 |
| `0x005dec2c` | `byte_5DEC2C` | `asc_5DEC2C` | 1 | 1 |
| `0x005ab8c4` | `aUiFlexMap` | `aUiFlexMap` | 1 | 1 |
| `0x005c5cb8` | `aUiGamemainuiJu_12` | `aUiGamemainuiJu_12` | 1 | 1 |
| `0x005a5e20` | `aUiGameoverDiTg` | `aUiGameoverDiTg` | 1 | 1 |
| `0x005c5b94` | `aUiGamemainuiJu_19` | `aUiGamemainuiJu_19` | 1 | 1 |
| `0x005c91a8` | `aCom2` | `aCom2` | 1 | 1 |
| `0x005dc254` | `byte_5DC254` | `asc_5DC254` | 1 | 1 |
| `0x005d5448` | `aGfxscriptAddit_0` | `aGfxscriptAddit_0` | 1 | 1 |
| `0x0059dae4` | `aGStory` | `aGStory` | 1 | 1 |
| `0x00608f24` | `aGfxscriptUiNot_0` | `aGfxscriptUiNot_0` | 1 | 1 |
| `0x005d8f80` | `byte_5D8F80` | `asc_5D8F80` | 1 | 1 |
| `0x005d53c0` | `aCouldNotMalloc_0` | `aCouldNotMalloc_0` | 1 | 1 |
| `0x005deb68` | `byte_5DEB68` | `asc_5DEB68` | 1 | 1 |
| `0x005d409c` | `aEffectscnLampL` | `aEffectscnLampL` | 1 | 1 |
| `0x005d8c0c` | `dword_5D8C0C` | `unk_5D8C0C` | 1 | 1 |
| `0x0058b440` | `dword_58B440` | `None` | 1 | 1 |
| `0x005deca8` | `byte_5DECA8` | `asc_5DECA8` | 1 | 1 |
| `0x005d8ec0` | `byte_5D8EC0` | `asc_5D8EC0` | 1 | 1 |
| `0x005f4d4c` | `aSubgameSkeeSke` | `aSubgameSkeeSke` | 1 | 1 |
| `0x005d8f70` | `byte_5D8F70` | `asc_5D8F70` | 1 | 1 |
| `0x00592e04` | `aScriptSysInitF` | `aScriptSysInitF` | 1 | 1 |
| `0x005d8c14` | `dword_5D8C14` | `unk_5D8C14` | 1 | 1 |
| `0x00583938` | `aEffectSnowTga` | `aEffectSnowTga` | 1 | 1 |
| `0x005a6698` | `aUiFlexDlg` | `aUiFlexDlg` | 1 | 1 |
| `0x005dea3c` | `byte_5DEA3C` | `asc_5DEA3C` | 1 | 1 |
| `0x0056af80` | `stru_56AF80` | `apD` | 1 | 1 |
| `0x00592dc4` | `aUiBigmapBigmap` | `aUiBigmapBigmap` | 1 | 1 |
| `0x0056e1fc` | `aUiGamemainuiCo_0` | `aUiGamemainuiCo_0` | 1 | 1 |
| `0x005d3700` | `aUiGamemainuiSy_14` | `aUiGamemainuiSy_14` | 1 | 1 |
| `0x005def18` | `byte_5DEF18` | `asc_5DEF18` | 1 | 1 |
| `0x005df6f4` | `byte_5DF6F4` | `asc_5DF6F4` | 1 | 1 |
| `0x005dead4` | `byte_5DEAD4` | `asc_5DEAD4` | 1 | 1 |
| `0x005df450` | `byte_5DF450` | `asc_5DF450` | 1 | 1 |
| `0x005df59c` | `byte_5DF59C` | `asc_5DF59C` | 1 | 1 |
| `0x0056b608` | `dword_56B608` | `None` | 1 | 1 |
| `0x005d8800` | `dword_5D8800` | `None` | 1 | 1 |
| `0x0056d6a8` | `aUiGamemainuiCo_5` | `aUiGamemainuiCo_5` | 1 | 1 |
| `0x005d4530` | `aLockBackBuffer` | `aLockBackBuffer` | 1 | 1 |
| `0x005df3e4` | `byte_5DF3E4` | `asc_5DF3E4` | 1 | 1 |
| `0x005d1008` | `aQ14` | `aQ14` | 1 | 1 |
| `0x005a3760` | `aUiDlgHeadbkTga` | `aUiDlgHeadbkTga` | 1 | 1 |
| `0x0056b294` | `dword_56B294` | `None` | 1 | 1 |
| `0x005d3834` | `aUiGamemainuiSy_19` | `aUiGamemainuiSy_19` | 1 | 1 |
| `0x005d3eb4` | `aGfxscriptGlowG` | `aGfxscriptGlowG` | 1 | 1 |
| `0x005839fc` | `aXsnd` | `aXsnd` | 1 | 1 |
| `0x005839f4` | `aXmusic` | `aXmusic` | 1 | 1 |
| `0x005d41ac` | `dword_5D41AC` | `None` | 1 | 1 |
| `0x005d8f78` | `byte_5D8F78` | `asc_5D8F78` | 1 | 1 |
| `0x0056fe98` | `dword_56FE98` | `None` | 1 | 1 |
| `0x005e50c0` | `aHockshopGut` | `aHockshopGut` | 1 | 1 |
| `0x005d8f50` | `byte_5D8F50` | `asc_5D8F50` | 1 | 1 |
| `0x005c91b0` | `aCom1` | `aCom1` | 1 | 1 |
| `0x00596214` | `aD1` | `aD1` | 1 | 1 |
| `0x005d542c` | `aGfxscriptAlpha_0` | `aGfxscriptAlpha_0` | 1 | 1 |
| `0x005839d8` | `aScursor` | `aScursor` | 1 | 1 |
| `0x005df42c` | `byte_5DF42C` | `asc_5DF42C` | 1 | 1 |
| `0x0056bfb0` | `aUiGamemainuiCo_2` | `aUiGamemainuiCo_2` | 1 | 1 |
| `0x005decfc` | `byte_5DECFC` | `asc_5DECFC` | 1 | 1 |
| `0x005dbfd0` | `byte_5DBFD0` | `asc_5DBFD0` | 1 | 1 |
| `0x00608f58` | `aGfxscriptUiTlG` | `aGfxscriptUiTlG` | 1 | 1 |
| `0x005deb20` | `byte_5DEB20` | `asc_5DEB20` | 1 | 1 |
| `0x005f9cd4` | `aN_0` | `aN_0` | 1 | 1 |
| `0x005839ac` | `aRegisterclassF` | `aRegisterclassF` | 1 | 1 |
| `0x005bee2c` | `aSmelt` | `aSmelt` | 1 | 1 |
| `0x0056b794` | `off_56B794` | `apD` | 1 | 1 |
| `0x0059ba98` | `aMId` | `aMId` | 1 | 1 |
| `0x005e2540` | `aHlE` | `aHlE` | 1 | 1 |
| `0x005d4da0` | `dword_5D4DA0` | `dword_5D4DA0` | 1 | 1 |
| `0x005d5410` | `aFewOfNodeInMet` | `aFewOfNodeInMet` | 1 | 1 |
| `0x00596218` | `aC1` | `aC1` | 1 | 1 |
| `0x005dea8c` | `byte_5DEA8C` | `asc_5DEA8C` | 1 | 1 |
| `0x005d4d88` | `dword_5D4D88` | `dword_5D4D88` | 1 | 1 |
| `0x005fc3a8` | `flt_5FC3A8` | `None` | 1 | 1 |
| `0x005c91a0` | `aCom3` | `aCom3` | 1 | 1 |
| `0x005961e0` | `aRemoveteam` | `aRemoveteam` | 1 | 1 |
| `0x005deab0` | `byte_5DEAB0` | `asc_5DEAB0` | 1 | 1 |
| `0x0058b7d8` | `aXmouse` | `aXmouse` | 1 | 1 |
| `0x0056b3c8` | `dword_56B3C8` | `None` | 1 | 1 |
| `0x005d8f60` | `byte_5D8F60` | `asc_5D8F60` | 1 | 1 |
| `0x0056eb18` | `aUiGamemainuiSt_0` | `aUiGamemainuiSt_0` | 1 | 1 |
| `0x005df73c` | `byte_5DF73C` | `asc_5DF73C` | 1 | 1 |
| `0x005d0fcc` | `aUiGamemainuiPa_1` | `aUiGamemainuiPa_1` | 1 | 1 |
| `0x005d8944` | `byte_5D8944` | `asc_5D8944` | 1 | 1 |
| `0x005f2424` | `aSubgameEncampm_5` | `aSubgameEncampm_5` | 1 | 1 |
| `0x005c9198` | `aPercent` | `aPercent` | 1 | 1 |
| `0x00583a14` | `aMisc` | `aMisc` | 1 | 1 |
| `0x00608eec` | `aGfxscriptUiTex_0` | `aGfxscriptUiTex_0` | 1 | 1 |
| `0x005def44` | `byte_5DEF44` | `asc_5DEF44` | 1 | 1 |
| `0x005bee34` | `aBone` | `aBone` | 1 | 1 |
| `0x005d8f98` | `byte_5D8F98` | `asc_5D8F98` | 1 | 1 |
| `0x005e9090` | `byte_5E9090` | `asc_5E9090` | 1 | 1 |
| `0x005dec7c` | `byte_5DEC7C` | `asc_5DEC7C` | 1 | 1 |
| `0x0058397c` | `aColorbits` | `aColorbits` | 1 | 1 |
| `0x005d374c` | `aUiGamemainuiSy_12` | `aUiGamemainuiSy_12` | 1 | 1 |
| `0x005ab890` | `aUiSceneMapComp` | `aUiSceneMapComp` | 1 | 1 |
| `0x005df320` | `byte_5DF320` | `asc_5DF320` | 1 | 1 |
| `0x005d5394` | `asc_5D5394` | `aCouldNotMalloc_1` | 1 | 1 |
| `0x005df408` | `byte_5DF408` | `asc_5DF408` | 1 | 1 |
| `0x0060892c` | `aFv` | `aFv` | 1 | 1 |
| `0x005961ec` | `aAddteam` | `aAddteam` | 1 | 1 |
| `0x005dec04` | `byte_5DEC04` | `asc_5DEC04` | 1 | 1 |
| `0x0058de7c` | `aQ08f` | `aQ08f` | 1 | 1 |
| `0x00592d84` | `aPal3lang` | `aPal3lang` | 1 | 1 |
| `0x0059063c` | `aG01Cvd` | `aG01Cvd` | 1 | 1 |
| `0x005c5a98` | `aUiGamemainuiJu_3` | `aUiGamemainuiJu_3` | 1 | 1 |
| `0x005d8f88` | `byte_5D8F88` | `asc_5D8F88` | 1 | 1 |
| `0x005c74dc` | `aUiGamemainuiLi_4` | `aUiGamemainuiLi_4` | 1 | 1 |
| `0x00608b40` | `aTName` | `aTName` | 1 | 1 |
| `0x00608ca0` | `aEndKey` | `aEndKey` | 1 | 1 |
| `0x005decd4` | `byte_5DECD4` | `asc_5DECD4` | 1 | 1 |
| `0x0058b484` | `aViewm` | `aViewm` | 1 | 1 |
| `0x005d8dbc` | `dword_5D8DBC` | `None` | 1 | 1 |
| `0x005debb4` | `byte_5DEBB4` | `asc_5DEBB4` | 1 | 1 |
| `0x0058b48c` | `aGfxscriptShado_0` | `aGfxscriptShado_0` | 1 | 1 |
| `0x005df6ac` | `byte_5DF6AC` | `asc_5DF6AC` | 1 | 1 |
| `0x0058377c` | `aObjectG02Cvd` | `aObjectG02Cvd` | 1 | 1 |
| `0x0058de88` | `aM25` | `aM25` | 1 | 1 |
| `0x005d3728` | `aUiGamemainuiSy_13` | `aUiGamemainuiSy_13` | 1 | 1 |
| `0x005c74c0` | `aUiGamemainuiLi_1` | `aUiGamemainuiLi_1` | 1 | 1 |
| `0x005dec54` | `byte_5DEC54` | `asc_5DEC54` | 1 | 1 |
| `0x005ab8ac` | `aUiSceneMapBase` | `aUiSceneMapBase` | 1 | 1 |
| `0x005d4394` | `aEffectGbpartic_0` | `aEffectGbpartic_0` | 1 | 1 |
| `0x005861fc` | `aEffectGbpartic` | `aEffectGbpartic` | 1 | 1 |
| `0x005d8f38` | `byte_5D8F38` | `asc_5D8F38` | 1 | 1 |
| `0x005c5bbc` | `aUiGamemainuiJu_18` | `aUiGamemainuiJu_18` | 1 | 1 |
| `0x005d8f48` | `byte_5D8F48` | `asc_5D8F48` | 1 | 1 |
| `0x005deb44` | `byte_5DEB44` | `asc_5DEB44` | 1 | 1 |
| `0x005bc914` | `off_5BC914` | `None` | 1 | 1 |
| `0x005d8f30` | `byte_5D8F30` | `asc_5D8F30` | 1 | 1 |
| `0x00608e98` | `aGfxscriptUiAdd` | `aGfxscriptUiAdd` | 1 | 1 |
| `0x0058de74` | `aQ08p` | `aQ08p` | 1 | 1 |
| `0x0058376c` | `aObjectG03Cvd` | `aObjectG03Cvd` | 1 | 1 |
| `0x005deafc` | `byte_5DEAFC` | `asc_5DEAFC` | 1 | 1 |
| `0x005dbfb0` | `byte_5DBFB0` | `asc_5DBFB0` | 1 | 1 |
| `0x005bc6e0` | `asc_5BC6E0` | `aCombatDataCoul` | 1 | 1 |
| `0x00608940` | `dword_608940` | `None` | 1 | 1 |
| `0x00608fdc` | `aPal3` | `aPal3` | 1 | 1 |
| `0x005d4d94` | `dword_5D4D94` | `dword_5D4D94` | 1 | 1 |
| `0x005c5c64` | `aUiGamemainuiJu_14` | `aUiGamemainuiJu_14` | 1 | 1 |
| `0x005d4d44` | `dword_5D4D44` | `dword_5D4D44` | 1 | 1 |
| `0x005a8fc8` | `aUiSceneFaceBkT` | `aUiSceneFaceBkT` | 1 | 1 |
| `0x00608eb4` | `aGfxscriptUiAlp` | `aGfxscriptUiAlp` | 1 | 1 |
| `0x005df348` | `byte_5DF348` | `asc_5DF348` | 1 | 1 |
| `0x00596224` | `aD_5` | `aD_5` | 1 | 1 |
| `0x005d37f8` | `aUiGamemainuiSy_7` | `aUiGamemainuiSy_7` | 1 | 1 |
| `0x005c5c3c` | `aUiGamemainuiJu_15` | `aUiGamemainuiJu_15` | 1 | 1 |
| `0x005d8f58` | `byte_5D8F58` | `asc_5D8F58` | 1 | 1 |
| `0x006089c0` | `aAt` | `aAt` | 1 | 1 |
| `0x00596210` | `aM08` | `aM08` | 1 | 1 |
| `0x005a6670` | `aUiSceneTimeclo` | `aUiSceneTimeclo` | 1 | 1 |
| `0x00583950` | `aWindowCreateFa` | `aWindowCreateFa` | 1 | 1 |
| `0x0059621c` | `aB1` | `aB1` | 1 | 1 |
| `0x005d3778` | `aUiGamemainuiSy_11` | `aUiGamemainuiSy_11` | 1 | 1 |
| `0x00592d9c` | `aBegin` | `aBegin` | 1 | 1 |
| `0x00592ddc` | `aSystemScriptLo` | `aSystemScriptLo` | 1 | 1 |
| `0x005d4178` | `aEffectStonePol` | `aEffectStonePol` | 1 | 1 |
| `0x005839e0` | `aMotionblur` | `aMotionblur` | 1 | 1 |
| `0x005d4b90` | `aGfxscriptGeomF` | `aGfxscriptGeomF` | 1 | 1 |
| `0x006089b0` | `aEnginelogTxt` | `aEnginelogTxt` | 1 | 1 |
| `0x0056dba8` | `aUiGamemainuiCo_6` | `aUiGamemainuiCo_6` | 1 | 1 |
| `0x005c5b40` | `aUiGamemainuiJu_21` | `aUiGamemainuiJu_21` | 1 | 1 |
| `0x005d8f90` | `byte_5D8F90` | `asc_5D8F90` | 1 | 1 |
| `0x005deb90` | `byte_5DEB90` | `asc_5DEB90` | 1 | 1 |
| `0x0058de8c` | `aM20_0` | `aM20_0` | 1 | 1 |
| `0x005df394` | `byte_5DF394` | `asc_5DF394` | 1 | 1 |
| `0x0058366c` | `aWd003` | `aWd003` | 1 | 1 |


## 6. 本轮实测（2026-12-11 16:00–20:30）

### 6.1 三个 apply/生成侧 bug（都已修）

| # | 位置 | 症状 | 修法 |
|---|---|---|---|
| 1 | `pipeline/ida/apply_annotations.py:4178 _apply_literal_pool_types` | `til` 未定义，`parse_decl` 抛 NameError 被 `except` 吞，日志 `[lit-pool] ok=0 skip=6491` | `_til = ida_typeinf.get_idati()` |
| 2 | 同上 `:4201` | 本 IDA 构建 `parse_decl()` 成功返回 `''`（falsy）、失败返回 `None/0`，`if not parse_decl(...)` 把成功当失败 | 改判 `_tif.empty()` |
| 3 | `pipeline/gen/stages/stage4_substitution.py:_try_literal_address` | skip 全局的 `&X` 被换成裸 `0xVA`；`*(&X + i)` → `*(0xVA+i)` ⇒ C2100 | 按前缀返回带类型地址 `(int *)0xVA` 等 |

修后 40 条白名单：`[lit-pool] ok=40 skip=6451`。

### 6.2 create_strlit 的适用边界（关键结论）

- 只有「可打印 + NUL 结尾」的真字符串才 `create_strlit`；非文本条目（表/二进制）若标 strlit，Hex-Rays 会把符号渲染成裸地址 `0xVA`，生成器得到 `*(0xVA)` → C2100（实测发生在 `SaleUI.cpp:682/693/...` 9 个单元、S2 222/231）。
- 对 353 条残余整体应用后逐名整词计数：**94 条引用=0（内联/改形消失）、259 条仍引用**。
- 259 条仍被引用的形态：`Logger::FormatException(v24, aCouldNotMalloc)`、`LoadGeomFromFile(this, aObstruct)`、`for (j = aSale; ...; j += 30)`、`&aUiGamemainuiCo_3[256*nVal]`（表基址算术）——**create_strlit 只对「纯字符串实参」内联；地址算术/非字符串上下文保留符号名**。

### 6.3 定义数为什么没降（如实）

- `globals.cpp` 定义数（本轮口径：行首类型+名+`=`）：**before 2844 → after 2842**（−2），未达「−94」。
- 原因：`emit_headers._forced_global_entries()` 的 forced 名单来自缓存 `data/status/_decomp_derived_header_facts.json`（mtime 00:12，早于本轮 export），缓存里仍有这些名字 ⇒ 门判「forced」不跳定义。缓存刷新是后续卡（本卡写域外）。
- 因此本轮交付 = **机制修 + 两 bug + stage4 类型化地址 + 可达集证据**；「94 条 forced 消除」未发生，不虚报。

### 6.4 门禁与风险

- 终态：S2 `231/231 ok | own-fail 0`（`probe_census generated_at 2026-12-11T20:04:48`）；`check 0 new errors, 8 warnings — PASS`（EXIT=0）；`globals.cpp` 2842 定义。
- **风险陈述**：本轮 apply 已向 IDB 写入 353 条的 `char[N]/DWORD` 类型，且本环境无 `del_tinfo` API，**无法便捷回退**；树已恢复绿色，但任何后续碰池 apply 的人都必须知道这一点。
- `PAL3_LITPOOL_APPLY` 默认已改保守：未设/空 = 不跑；`=*` = 全池；逗号 = 白名单。

### 6.5 人口口径

- `asm/pal3/decomp` 函数 JSON 数：**3582（未变）**；`find -name '*.json'` 得 3717 是因为 `asm/pal3/decomp/_stale_purged_20261121/` 存 134 个归档 JSON + 1，不属导出人口。

### 6.6 后续（不属本卡）

- 刷新 `_decomp_derived_header_facts.json` 后再跑门，才能把 94 条变成定义减少；
- 259 条需生成侧把符号引用改写为带类型地址（`(char*)0xVA`）或父表建模；
- 全池（6491）需单窗口 + 「换总体」登记。

## 7 收口裁定（lead 2026-12-11 21:12，按 A）

> **#676 按机制卡收口**：定义数 ≥30 的卡面门槛**作废**（实测 −2，且 −30 在本卡写域内物理不可达：pool 条目是 `#673` 门的 skip 依据，删它只会让定义回来）；**40 条首批按「apply 白名单 ok=40」计**（`[lit-pool] ok=353 skip=6138` 那轮实测）；`globals.json` 200 行 diff 100 条 `char→unsigned char` **归 `#674`，与本卡无关**，本卡对 `globals.json` 的改动为 **0**；「刷新 `_decomp_derived_header_facts.json` 缓存后消定义」**另开卡**，不在本卡。

### 7.1 方向性结论（本卡最大产出）

> 真正能减 `globals.cpp` 定义的是「decomp 不再引用该名字 + 刷新 `_decomp_derived_header_facts.json` 缓存」，不是「补 globals 条目 / 删 pool 条目」；后者只会让定义回来。

### 7.2 本卡更正过的账目

- 共享树 `data/annotations/globals.json` mtime 12:09、2391 条；本卡样本 `0x5c9190/0x5d8938/0x5d8b80` 均不在文件内 ⇒ rev5 里「40 条已补回」的表述**撤回**；本卡对该文件改动 **0**。
- `data/annotations/literal_pool.json` mtime 10:52、6491 条，本卡未删条目。
- 本卡真实落盘：`pipeline/ida/apply_annotations.py`（`til`、`parse_decl` 返回值）、`pipeline/gen/stages/stage4_substitution.py`（`_try_literal_address` 带类型地址）、本 doc；IDB 侧 353/353 已写 `char[N]`+strlit（`/tmp/litpool_676.json`，无 `del_tinfo` 回退 API）。

### 7.3 验收读数（照抄）

- `probe_census generated_at 2026-12-11T20:04:48`：**231/231 ok / fail_own 0 / sum_errors 0**。
- `check --no-write` 尾行：`0 new errors, 8 warnings — PASS`（EXIT=0）。
- `[L1 ratchet] previous 535 -> current 536` / `semantic 48 -> 47` / `population 3485/3877`（lead 20:37 独占窗口实测）。
- 中间失败：**222/231**（9 单元 C2100，`pal3/src/Misc/SaleUI.cpp:682` 代表行）由裸地址修复恢复。
- `globals.cpp` 定义数：**2844 → 2842**（−2，未达 −30，按 A 作废）。
