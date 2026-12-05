# 伪语义名 445 条分桶 + 20 条 A 档正名

## 1. 口径与计数

```
匹配 _[0-9A-Fa-f]{3,}$ 的 499 条
排除 address-suffix 54 → 445
其中 _tail_ 93 记 C；剩余352为伪语义桶
```
A=20、B=332、C=93；合计445。

## 2. A 档 20 条

| # | class | off | old→new | 证据（类内 decomp 文件:行） |
|---|---|---|---|---|
| 1 | CCBUICtrl | 0x4c | `_todo_4C→m_aGravityParams` | CCBUICtrl_GravityDownuint_0051a2b0.json:12 `v4 = &this->m_aGravityParams[1];`; CCBUICtrl_GravityDownuint_0051a2b0.json:16 `v5 = this->m_aGravityParams[4];`; CCBUICtrl_GravityDownuint_0051a2b0.json:21 `v6 = this->m_aGravityParams[5];` |
| 2 | CCBUICtrl | 0x48 | `_todo_48→m_pGravityCaption` | CCBUICtrl_GravityDownuint_0051a2b0.json:44 `UICaption::SetEnable((UICaption *)this->m_pGravityCaption, (int)&dword_C10D38, 0`; CCBUICtrl_UpdateCaptionsvoid_00527610.json:5 `UIWnd **p_m_pGravityCaption; // ebx`; CCBUICtrl_UpdateCaptionsvoid_00527610.json:33 `LOBYTE(this[129].m_pGravityCaption) = 1;` |
| 3 | ScriptVM | 0xa8 | `m_nTodo_0A8→m_aScriptCommandArgs` | ScriptVM_ExecuteBlockvoid_00424c20.json:133 `v2 = *((_BYTE *)&this->m_aScriptCommandArgs + 6);`; ScriptVM_ExecuteBlockvoid_00424c20.json:193 `*((_DWORD *)&this->m_vCmdMovePos + 4) = *(&this->m_aScriptCommandArgs + 11);`; ScriptVM_ExecuteBlockvoid_00424c20.json:194 `*((_DWORD *)&this->m_vCmdMovePos + 5) = *(&this->m_aScriptCommandArgs + 12);` |
| 4 | ScriptVM | 0xf4 | `m_nTodo_0F4→m_scriptCommandParams` | ScriptVM_ExecuteBlockvoid_00424c20.json:136 `switch ( this->m_scriptCommandParams )`; ScriptVM_ExecuteBlockvoid_00424c20.json:257 `*(&this->m_scriptCommandParams + 2));`; ScriptVM_ExecuteBlockvoid_00424c20.json:337 `if ( *((_DWORD *)&this->m_scriptCommandParams + 1) == 1 )` |
| 5 | PalScriptMgr | 0x28（后缀024≠偏移；0x24=m_pPopScript） | `m_nTodo_024→m_pCurrentScriptRole` | PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:75 `p_DWORD = this->m_pCurrentScriptRole;`; PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:83 `this->m_pCurrentScriptRole = p_DWORD;`; PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:200 `this->m_pCurrentScriptRole = v29;` |
| 6 | UI3DModelNode | 0xf0 | `m_nTodo_0F0→m_pModelInterface` | UI3DModelNode_ResetMatrixint_004b7560.json:3 `int m_pModelInterface; // ecx`; UI3DModelNode_ResetMatrixint_004b7560.json:5 `m_pModelInterface = this->m_pModelInterface;`; UI3DModelNode_ResetMatrixint_004b7560.json:6 `if ( m_pModelInterface )` |
| 7 | Scene | 0x78650 | `m_nTodo_78650→m_pNoteMapVisNode` | Scene_Resetvoid_0041f6f0.json:15 `this->m_pNoteMapVisNode = 0;`; Scene_ProcessNoteMapint_004200a0.json:4 `gbVisNode *m_pNoteMapVisNode; // ecx`; Scene_ProcessNoteMapint_004200a0.json:11 `m_pNoteMapVisNode = (gbVisNode *)this->m_pNoteMapVisNode;` |
| 8 | ScriptVM | 0x20 | `m_nTodo_20→m_pScriptReadCursor` | ScriptVM_GetStringvoid_0042fb60.json:10 `int *m_pScriptReadCursor; // eax`; ScriptVM_GetStringvoid_0042fb60.json:33 `m_pScriptReadCursor = this->m_pScriptReadCursor;`; ScriptVM_GetStringvoid_0042fb60.json:34 `if ( (unsigned int)m_pScriptReadCursor >= *((_DWORD *)&this->m_pScriptReadCursor` |
| 9 | RenderTarget | 0x28 | `m_nTodo_028→m_aNpcParticles` | RenderTarget_RenderWithEffectsvoid_0048eb40.json:4 `UIParticle *p_m_aNpcParticles; // esi`; RenderTarget_RenderWithEffectsvoid_0048eb40.json:29 `p_m_aNpcParticles = (UIParticle *)&this[1535].m_aNpcParticles;`; RenderTarget_RenderWithEffectsvoid_0048eb40.json:31 `v22 = (UIParticle *)&this[1535].m_aNpcParticles;` |
| 10 | RenderTarget | 0x3c | `m_nTodo_03C→m_npcListBox` | RenderTarget_InitNPCPanelvoid_004870c0.json:5 `sub_43E120((UIListBox *)&this[1235].m_npcListBox);`; RenderTarget_OnRenderint_0048f3a0.json:20 `int *p_m_npcListBox; // edi`; RenderTarget_OnRenderint_0048f3a0.json:337 `if ( v53 >= UIListBox::GetItemData((UIListBox *)&this[1235].m_npcListBox) )` |
| 11 | RenderTarget | 0x2c | `m_nTodo_02C→m_npcDialogListBox` | RenderTarget_InitNPCPanelvoid_004870c0.json:7 `sub_43E120((UIListBox *)&this[1223].m_npcDialogListBox);`; RenderTarget_InitNPCPanelvoid_004870c0.json:24 `UIFrameContainer::~UIFrameContainer((UIFrameContainer *)&this[275].m_npcDialogLi`; RenderTarget_InitNPCPanelvoid_004870c0.json:35 `UIFrameContainer::~UIFrameContainer((UIFrameContainer *)&this[258].m_npcDialogLi` |
| 12 | UIScenePanel | 0x2c2c | `m_nTodo_11308→m_pLowerBigMapPanel` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:15 `unsigned int m_pLowerBigMapPanel; // eax`; UIScenePanel_CreateSettingsUIvoid_0044c120.json:144 `m_pLowerBigMapPanel = this->m_pLowerBigMapPanel;`; UIScenePanel_CreateSettingsUIvoid_0044c120.json:149 `(*(void (__thiscall **)(unsigned int *, _DWORD, int *, UIScenePanel *))(m_pLower` |
| 13 | UIScenePanel | 0x2b6c | `m_nTodo_11116→m_pUpperBigMapPanel` | UIScenePanel_CreateSettingsUIvoid_0044c120.json:13 `unsigned int m_pUpperBigMapPanel; // edx`; UIScenePanel_CreateSettingsUIvoid_0044c120.json:125 `m_pUpperBigMapPanel = this->m_pUpperBigMapPanel;`; UIScenePanel_CreateSettingsUIvoid_0044c120.json:130 `(*(void (__thiscall **)(unsigned int *, _DWORD, int *, UIScenePanel *))(m_pUpper` |
| 14 | PalScriptMgr | 0xd4 | `m_pTodo_84→m_pScriptRoleSource` | PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:101 `*(_DWORD *)&this->m_pScriptRoleSource = *(_DWORD *)(LODWORD(thisa) + 40);`; PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:217 `this->m_pCurrentScriptRole = *(_DWORD *)&this->m_pScriptRoleSource;`; PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:339 `this->m_pCurrentScriptRole = *(_DWORD *)&this->m_pScriptRoleSource;` |
| 15 | UI3DModelNode | 0xf4 | `m_nTodo_0F4→m_nModelRenderMode` | UI3DModelNode_Rendervoid_004b7650.json:7 `int m_nModelRenderMode; // ecx`; UI3DModelNode_Rendervoid_004b7650.json:38 `m_nModelRenderMode = this->m_nModelRenderMode;`; UI3DModelNode_Rendervoid_004b7650.json:43 `switch ( m_nModelRenderMode )` |
| 16 | UIRoleDialog | 0x1c8 | `_todo_1c8→m_pRoleInfoContainer` | UIRoleDialog_UIRoleDialogvoid_004a12f0.json:6 `ResetContainerState((UIWnd *)this->m_pRoleInfoContainer);`; UIRoleDialog_UIRoleDialogvoid_004a12f0.json:7 `*(_DWORD *)&this->m_pRoleInfoContainer[152] = 90;`; UIRoleDialog_UIRoleDialogvoid_004a12f0.json:8 `*(_DWORD *)&this->m_pRoleInfoContainer[156] = 26;` |
| 17 | UIRoleDialog | 0x130 | `_todo_130→m_pRoleInfoFrame` | UIRoleDialog_UIRoleDialogvoid_004a12f0.json:5 `ResetContainerState((UIWnd *)this->m_pRoleInfoFrame);`; UIRoleDialog_Updateint_int_004a1aa0.json:37 `(**(void (__thiscall ***)(char *, int))this->m_pRoleInfoFrame)(this->m_pRoleInfo`; UIRoleDialog_Updateint_int_004a1aa0.json:51 `(**(void (__thiscall ***)(char *, int))this->m_pRoleInfoFrame)(this->m_pRoleInfo` |
| 18 | UIRoleDialog | 0x3d0 | `_todo_3d0→m_pRoleNameCaption` | UIRoleDialog_OnMessageint_uint_int_004a1d10.json:42 `this->m_pRoleNameCaption[100] = 0;`; UIRoleDialog_Updateint_int_004a1aa0.json:53 `(**(void (__thiscall ***)(char *, int))this->m_pRoleNameCaption)(this->m_pRoleNa`; UIRoleDialog_Updateint_int_004a1aa0.json:55 `this->m_pRoleNameCaption[100] = 1;` |
| 19 | Scene | 0x78658 | `m_nTodo_78658→m_bNoteMapVisNodeAdded` | Scene_Resetvoid_0041f6f0.json:16 `this->m_bNoteMapVisNodeAdded = 0;`; Scene_AddVisNodevoid_00421830.json:6 `if ( m_geomnode && !this->m_bNoteMapVisNodeAdded )`; Scene_AddVisNodevoid_00421830.json:8 `this->m_bNoteMapVisNodeAdded = 1;` |
| 20 | UIScene | 0xb4 | `m_nFieldD0→m_cameraOffsetTable` | UIScene_Rendervoid_0043cdf0.json:133 `v25 = *(&this->m_cameraOffsetTable + this->m_nRectX);`; UIScene_ResetCameraOffsetvoid_00535ba0.json:9 `this->m_cameraOffsetTable = LODWORD(this->m_fAngle);`; UIScene_SetFirstShowint_00442060.json:15 `this->m_cameraOffsetTable = (int)v5;` |

## 3. B/C 档

- B=332：类内访问<3或去后缀撞 C8，不造名。
- C=93：`_tail_` 地址依据名；只入台账，不改名。

## 4. 校验

```
$ python3 pipeline/cli.py check | tail -1
0 new errors + 17 frozen(advisory), 56 warnings — PASS
```

56 = #478 基线；codegen 刷新后 REF:gen 消失，structs WARN 0；20条只改name，offset/type/binary_size未动。
