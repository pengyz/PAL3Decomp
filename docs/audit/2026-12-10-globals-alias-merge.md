# globals 别名并组（35 条，#657 第一批）

> 日期 2026-12-10；执行者：洞渊（PMO）；清单来源 `/tmp/globals_alias_ready.json`（# 357 host 别名扫描，`match=exact`）。

## 1 处置口径

`globals.json` 该地址条目改为 `skip` 墓碑：`skip:true` + `deleted:true` + `merged_into:<host_global>.<member>`，`source` 追加证据原文；host 侧（struct 成员名）一个字没改。生成端因此不再为该地址出全局定义，引用改走 owner 实例成员。

## 2 逐条（35）

| # | VA | 全局名 | 类型 | 并入 | 成员 | 证据 |
|---|---|---|---|---|---|---|
| 1 | `0xc10aa8` | `dword_C10AA8` | `unsigned int` | `g_palScript` | `m_unk_0x140` | `PAL3_FullInitvoid_00408fd0.json:1212` `dword_C10AA8 = 50;` |
| 2 | `0xc10aac` | `dword_C10AAC` | `unsigned int` | `g_palScript` | `m_unk_0x144` | `PAL3_FullInitvoid_00408fd0.json:1211` `dword_C10AAC = 32;` |
| 3 | `0xc10ab0` | `dword_C10AB0` | `unsigned int` | `g_palScript` | `m_unk_0x148` | `PAL3_FullInitvoid_00408fd0.json:1213` `dword_C10AB0 = 311;` |
| 4 | `0xc10ab8` | `dword_C10AB8` | `unsigned int` | `g_palScript` | `m_unk_0x150` | `PAL3_FullInitvoid_00408fd0.json:1215` `dword_C10AB8 = 45;` |
| 5 | `0xc10abc` | `dword_C10ABC` | `unsigned int` | `g_palScript` | `m_unk_0x154` | `PAL3_FullInitvoid_00408fd0.json:1214` `dword_C10ABC = 0;` |
| 6 | `0xc10ac0` | `dword_C10AC0` | `unsigned int` | `g_palScript` | `m_unk_0x158` | `PAL3_FullInitvoid_00408fd0.json:1216` `dword_C10AC0 = 312;` |
| 7 | `0xc10acc` | `dword_C10ACC` | `unsigned int` | `g_palScript` | `m_unk_0x164` | `PAL3_FullInitvoid_00408fd0.json:1217` `dword_C10ACC = 5;` |
| 8 | `0xc10ad0` | `dword_C10AD0` | `unsigned int` | `g_palScript` | `m_unk_0x168` | `PAL3_FullInitvoid_00408fd0.json:1219` `dword_C10AD0 = 313;` |
| 9 | `0xc10ae8` | `dword_C10AE8` | `unsigned int` | `g_palScript` | `m_unk_0x180` | `PAL3_FullInitvoid_00408fd0.json:1224` `dword_C10AE8 = 45;` |
| 10 | `0xc10aec` | `dword_C10AEC` | `unsigned int` | `g_palScript` | `m_unk_0x184` | `PAL3_FullInitvoid_00408fd0.json:1223` `dword_C10AEC = 25;` |
| 11 | `0xc10af0` | `dword_C10AF0` | `unsigned int` | `g_palScript` | `m_unk_0x188` | `PAL3_FullInitvoid_00408fd0.json:1225` `dword_C10AF0 = 315;` |
| 12 | `0xc0205c` | `KEEP_dword_0205C` | `int` | `g_ScriptCounters` | `nResourceID` | `RoleSystem_UpdateFollowerMovementfloat_0041a450.json:196` `LODWORD(pConfig.x) = *(&KEEP_dword_0205C` |
| 13 | `0xd8bbc0` | `g_fRoleAnimFrameTime` | `float` | `g_ScriptSystemData` | `m_fTimerA` | `RoleSystem_SetAnimFramevoid_00422540.json:3` `g_fRoleAnimFrameTime = 12.0 + 12.0;` |
| 14 | `0xd8bef0` | `g_fScriptTimerB` | `float` | `g_ScriptSystemData` | `m_fTimerB` | `PalScriptMgr_ExecuteOpcodevoid_0042ebe0.json:270` `if ( v62.x - v36 * 0.5 <= g_fScriptTimer` |
| 15 | `0xd8c328` | `g_apSceneScriptPtrs` | `PtrArray` | `g_ScriptSystemData` | `m_CmdObjArray0` | `StopSceneScripts_004323c0.json:11` `m_nSize = g_apSceneScriptPtrs.m_nSize;` |
| 16 | `0xdba134` | `g_textBoxManager` | `int` | `g_gamefrm` | `m_nSaveSlot` | `ScriptVM_ExecuteBlockvoid_00424c20.json:1580` `PalScriptMgr::ShowTextBox((PalScriptMgr ` |
| 17 | `0xc10a18` | `dword_C10A18` | `unsigned int` | `g_palScript` | `m_RoleEmoteData` | `PAL3_FullInitvoid_00408fd0.json:1184` `dword_C10A18 = 45;` |
| 18 | `0xc10a3c` | `dword_C10A3C` | `unsigned int` | `g_palScript` | `m_RoleEmoteSub` | `PAL3_FullInitvoid_00408fd0.json:1189` `dword_C10A3C = 5;` |
| 19 | `0xc10a40` | `dword_C10A40` | `unsigned int` | `g_palScript` | `m_nTodo_0D8` | `PAL3_FullInitvoid_00408fd0.json:1191` `dword_C10A40 = 304;` |
| 20 | `0xc10a60` | `dword_C10A60` | `unsigned int` | `g_palScript` | `m_fCamScale` | `PAL3_FullInitvoid_00408fd0.json:1197` `dword_C10A60 = 321;` |
| 21 | `0xc10a68` | `dword_C10A68` | `unsigned int` | `g_palScript` | `m_nUpdateState` | `PAL3_FullInitvoid_00408fd0.json:1199` `dword_C10A68 = 45;` |
| 22 | `0xc10a7c` | `dword_C10A7C` | `unsigned int` | `g_palScript` | `m_fRenderScaleX` | `PAL3_FullInitvoid_00408fd0.json:1201` `dword_C10A7C = 5;` |
| 23 | `0xc10a80` | `dword_C10A80` | `unsigned int` | `g_palScript` | `m_fScaleY` | `PAL3_FullInitvoid_00408fd0.json:1203` `dword_C10A80 = 323;` |
| 24 | `0xc10a8c` | `dword_C10A8C` | `unsigned int` | `g_palScript` | `m_fInterval` | `PAL3_FullInitvoid_00408fd0.json:1204` `dword_C10A8C = 14;` |
| 25 | `0xc10a90` | `dword_C10A90` | `unsigned int` | `g_palScript` | `m_fElapsed` | `PAL3_FullInitvoid_00408fd0.json:1206` `dword_C10A90 = 324;` |
| 26 | `0xc10aa0` | `dword_C10AA0` | `unsigned int` | `g_palScript` | `m_nTodo_138` | `PAL3_FullInitvoid_00408fd0.json:1209` `dword_C10AA0 = 325;` |
| 27 | `0xc10ac8` | `dword_C10AC8` | `unsigned int` | `g_palScript` | `m_EncampConfig` | `PAL3_FullInitvoid_00408fd0.json:1218` `dword_C10AC8 = 45;` |
| 28 | `0xc10ad8` | `dword_C10AD8` | `unsigned int` | `g_palScript` | `m_nRepeatCount` | `PAL3_FullInitvoid_00408fd0.json:1221` `dword_C10AD8 = 15;` |
| 29 | `0xc10adc` | `dword_C10ADC` | `unsigned int` | `g_palScript` | `m_nMaxRepeats` | `PAL3_FullInitvoid_00408fd0.json:1220` `dword_C10ADC = 15;` |
| 30 | `0xc10ae0` | `dword_C10AE0` | `unsigned int` | `g_palScript` | `m_nCycleCount` | `PAL3_FullInitvoid_00408fd0.json:1222` `dword_C10AE0 = 314;` |
| 31 | `0xd8bc00` | `dword_D8BC00` | `unsigned int` | `g_ScriptSystemData` | `m_nTodo_8E8` | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:51` `dword_D8BC00 = 0;` |
| 32 | `0xd8bc04` | `dword_D8BC04` | `unsigned int` | `g_ScriptSystemData` | `m_nTodo_8EC` | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:53` `dword_D8BC04 = 0;` |
| 33 | `0xd8bc08` | `dword_D8BC08` | `unsigned int` | `g_ScriptSystemData` | `m_nTodo_8F0` | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:54` `dword_D8BC08 = 1065353216;` |
| 34 | `0xd8bc14` | `dword_D8BC14` | `unsigned int` | `g_ScriptSystemData` | `m_nTodo_8FC` | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:45` `dword_D8BC14 = 0;` |
| 35 | `0xd8bc18` | `dword_D8BC18` | `unsigned int` | `g_ScriptSystemData` | `m_nTodo_900` | `UIBigMap_RenderRolegbMatrixStack_int_00424570.json:46` `dword_D8BC18 = 0;` |

## 3 门禁读数（同一窗口，回退对照）

- `check_annotations.py --no-write`：`0 new errors + 8 warnings — PASS`（并组前/后同）；
- `codegen all` + `probe s2`：`231 单元 / ok 231 / sum_errors 0`（census `2026-12-10T15:12:26`）；
- `match`：**L1 535**（population 3485/3877、partial 2716），与并组前同窗口读数 **535** 完全相同 ⇒ 并组不损失字节匹配（重定位三限定：截断到原长 / 重定位 4 字节 don't care / population 3877）；
- `globals.cpp` 定义总数：并组前 2,840（本批 35 条定义退出生成端）。

## 4 口径备注（防复踩）

- 台账 `ghost_globals.json` 的 `host 45 + host_interior 380 = 425` 是**分类计数**，逐条可执行的只有 72 条（`rows`），其中 35 条地址/名字/成员三者仍对得上 ⇒ 本批只落 35 条。
- `literal_only_globals.json` 的 142 条**当前在 `globals.json` 中 0 条存活**，那批已清完，不要再按 142 删。
- `ghost` 的 `literal 258` 无逐条表，落地前必须先导清单，禁止按计数硬删。
- 函数内 static 以现行 `category='function_static'` 的 **52 条**为准（不是 41）。
