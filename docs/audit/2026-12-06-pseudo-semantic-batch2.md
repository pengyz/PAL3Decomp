# 伪语义名批2：B 档落地 20 条 + A 档剩余清零

## 1. 计数对账

- #479 台账 445 行不变；本卡把 20 条 B→A（bucket 更新），现 A=40、B=312、C=93。
- #479 的 A20 已全部落地，剩余0。

## 2. B→A 20 条

| # | class | off | old→new | 证据（类内 decomp 文件:行） | name_note（未改，原成员保留） |
|---|---|---|---|---|---|
| 1 | Camera | 0x2c | `m_nTodo_02C→m_uiElementPosY` | Camera_InitUIElementsvoid_0052beb0.json:28; Camera_InitUIElementsvoid_0052beb0.json:93; Camera_InitUIElementsvoid_0052beb0.json:171 | Discovered by member_scan after disp8 fix. |
| 2 | UI3DModelNode | 0x60 | `m_nTodo_060→m_fRotationAccum` | UI3DModelNode_UI3DModelNodevoid_004b74a0.json:8; UI3DModelNode_todo_7B60void_004b7b60.json:8; UI3DModelNode_todo_7B60void_004b7b60.json:9 | 原成员备注保留 |
| 3 | ScriptVM | 0xe0 | `m_nTodo_0E0→m_aScriptOpParams` | ScriptVM_ExecuteBlockvoid_00424c20.json:1794; ScriptVM_ExecuteBlockvoid_00424c20.json:1797; ScriptVM_ExecuteBlockvoid_00424c20.json:1799 | 原成员备注保留 |
| 4 | ScriptVM | 0xdc | `m_nTodo_0DC→m_scriptOpParamB` | ScriptVM_ExecuteBlockvoid_00424c20.json:195; ScriptVM_ExecuteBlockvoid_00424c20.json:254; ScriptVM_ExecuteBlockvoid_00424c20.json:319 | 原成员备注保留 |
| 5 | PalScriptIdleObj | 0x8 | `m_nTodo_008→m_dwWaitValue` | PalScriptIdleObj_LoadScriptTextureint_int_0044a970.json:22; PalScriptIdleObj_UpdateWaitvoid_const_uint_00453c00.json:24; PalScriptIdleObj_UpdateWaitvoid_const_uint_00453c00.json:47 | 原成员备注保留 |
| 6 | PalScript | 0x4c | `m_nTodo_04C→m_pRoleEmoteWnd` | PalScript_HideAllvoid_0043a250.json:3; PalScript_Op_RoleEmotevoid_004377f0.json:35; PalScript_Op_RoleEmotevoid_004377f0.json:39 | Discovered by member_scan after disp8 fix. |
| 7 | PalScript | 0x768 | `_todo_768→m_roleEmoteState` | PalScript_InitMainUIScriptsvoid_00487b60.json:20; PalScript_InitMainUIScriptsvoid_00487b60.json:23 | 原成员备注保留 |
| 8 | NPC | 0x24 | `m_nTodo_024→m_nNpcFlags` | NPC_SaveToStreamint_0040f950.json:20; NPC_LoadFromStreamint_0040f9e0.json:81 | 原成员备注保留 |
| 9 | CUtil | 0x160 | `m_nTodo_160→m_bUtilFlags` | CUtil_CUtilvoid_00523130.json:14; CUtil_CUtilvoid_00523130.json:15 | 原成员备注保留 |
| 10 | CUtil | 0x544 | `m_nTodo_544→m_aGameSystemFlags` | CUtil_InitGameSystemsvoid_005232b0.json:45; CUtil_InitGameSystemsvoid_005232b0.json:46 | 原成员备注保留 |
| 11 | UIRoleDialog | 0x555 | `_todo_555→m_roleDialogState` | UIRoleDialog_OnMessageint_uint_int_004a1d10.json:5; UIRoleDialog_OnMessageint_uint_int_004a1d10.json:14; UIRoleDialog_OnMessageint_uint_int_004a1d10.json:16 | 原成员备注保留 |
| 12 | PalScriptMgr | 0xe74 | `m_nField_0E70→m_scriptRecordBase` | PalScriptMgr_ExecuteFramefloat_0042f460.json:177; PalScriptMgr_ExecuteOpcodevoid_0042ebe0.json:376 | 原成员备注保留 |
| 13 | PalScriptMgr | 0x1d98 | `m_nField_1D94→m_aTileScriptRecords` | PalScriptMgr_CheckTileScriptvoid_float_char_00420b40.json:11; PalScriptMgr_CheckTileScriptvoid_float_char_00420b40.json:12; PalScriptMgr_CheckTileScriptvoid_float_char_00420b40.json:14 | 原成员备注保留 |
| 14 | UIScenePanel | 0x2cd8 | `m_nTodo_2CD8→m_bUpperMapInitialized` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:164; UIScenePanel_CreateSettingsUIvoid_0044c120.json:166 | 原成员备注保留 |
| 15 | UIScenePanel | 0x2c18 | `m_nTodo_2C18→m_bLowerMapInitialized` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:145; UIScenePanel_CreateSettingsUIvoid_0044c120.json:147 | 原成员备注保留 |
| 16 | UIScenePanel | 0x2b60 | `m_nTodo_2B60→m_bAnimationStateDirty` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:309; UIScenePanel_UpdateAnimationfloat_0044c8a0.json:18 | 原成员备注保留 |
| 17 | UIScenePanel | 0x2cd4 | `m_nTodo_2CD4→m_nUpperMapState` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:161 | 原成员备注保留 |
| 18 | UIScenePanel | 0x2cd0 | `m_nTodo_2CD0→m_nLowerMapState` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:165 | 原成员备注保留 |
| 19 | UIScenePanel | 0x2ac8 | `m_Static_10952→m_settingsBackButton` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:116; UIScenePanel_CreateSettingsUIvoid_0044c120.json:123; UIScenePanel_CreateSettingsUIvoid_0044c120.json:128 | 原成员备注保留 |
| 20 | UIScenePanel | 0x3650 | `m_Static_13904→m_settingsExtraButton` | UIScenePanel_ValidateIndexint_0046df10.json:3; UIScenePanel_UIScenePanelvoid_0044ba60.json:24 | 原成员备注保留 |

## 3. C 档

- C=93 全为 `_tail_` 地址依据名，只统计不改名；与 #479 行数/桶计数一致。

## 4. 校验

```
$ python3 pipeline/cli.py check | tail -1
0 new errors + 17 frozen(advisory), 56 warnings — PASS
$ find pal3/src -name "*.cpp" | wc -l
229
```

probe_census `2026-12-06T01:02:30`：229 / ok193 / fail_own36 / imported0。

只改 `name`，offset/type/binary_size 未动；新增名均为语义名，无 A/B 序号。RoleSystem 0x74 改名被 apply 跳过，已还原留 B。
### 4.1 N27 / N28 / name_drift 原文

```
WARN: N27 占位名 advisory 103 条: N27:ARC_RoleAtt:0x6 占位名仍存: _todo_006 (naming_rules §1.3); ...
WARN: N28 地址后缀名缺依据 advisory 384 条: N28:ARC_RoleAtt:0x6 地址后缀名缺依据: _todo_006 (naming_rules §1.1); ...
```

`grep -n drift /tmp/check480.log` 无输出 ⇒ `name_drift=0`（check 输出无 name_drift 违规行）。与 #479 基线 N27=105、N28=403 相比，本轮为 103/384，只降不升；未触发禁止新增门禁。
