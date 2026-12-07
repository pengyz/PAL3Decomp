# 全局/函数地址后缀名第 3 批：40 条取证与 20 条落地

## 0. 口径与读数

- 40 条 = 本批已落地 20 条 + 按 `decompiled_c` token 引用次数排出的**接下来 20 条**（第 21–40 名）。
- 落地 20 条只改 `name`+`name_note`；未落 20 条逐条写「待证+缺什么」。
- N28 **167 → 167（持平）**；check 两次（10/20 条后）均 `0 new errors + 17 frozen(advisory)`。
- 未碰 structs（工作树 127 个改动是 #530 已验收工作树），未跑 codegen。

## 1. 40 条逐条表

> `地址`/`现名（改前）`按 `globals.json` 键值填写；落地 20 条证据取 `name_note`，待证 20 条取 decomp 原文。

| # | 地址 | 类型 | 现名（改前） | 引用 | 证据原文（≥2） | 新名/待证 |
|---|---|---|---|---|---|---|
| 1 | `0x00c10d38` | int | `dword_C10D38` | 293 | StateUI::SaveData: `UICaption::SetEnable((UICaption *)(v12 + 1072), (int)&dword_C10D38, 1)`；同函数另两处 `SetEnable(..., (int)&dword_C10D38, 0)`（213 处引用集中在存档 UI 显隐） | `g_nUICaptionSaveFlag` |
| 2 | `0x00bfda4c` | int | `g_todo_BFDA4C` | 35 | CCBUICtrl::LoadSceneByIndex: `MessageBoxA((HWND)g_todo_BFDA4C, &byte_5D88FC, 0, 0)`；CCBUICtrl::DlgProcCameraConfig: `MessageBoxA((HWND)g_todo_BFDA4C, byte_5D8B14, byte_5D8B3C, 1u)`；CCBStageCam::LerpToTarget 同用 | `g_hMainWindow` |
| 3 | `0x00dc3f3c` | int | `dword_DC3F3C` | 15 | RoleAtt::FormatAttributeText: `sprintf(&String2[60], "%s ", (const char *)&dword_DC3F3C)`；MainPropUI::DisplayCaption: `sprintf(&this->m_unk_0x64[4], "%s %d", (const char *)&dword_DC3F3C, ...)`；SwordUI::OnMessage: `lstrcpyA(String1, (LPCSTR)&dword_DC3F3C)`（属性名前缀缓冲） | `g_szAttributeLabel` |
| 4 | `0x0189504c` | gbRenderEffect * | `g_pRenderEffect_189504C` | 12 | UIPushButton::RenderTile: `gbDynVertBuf::RenderUIQuad(DynVertBuf, &v11, 1, g_pRenderEffect_189504C, &v12)`；UITextArea::UpdateChildLayout 同；TextureLibDataBase::_CheckItem: `v7 = g_pRenderEffect_189504C` | `g_pUITileRenderEffect` |
| 5 | `0x00bfda50` | HWND | `g_todo_BFDA50` | 11 | CCBStage::DestroyDialog: `if ( g_todo_BFDA50 )` / `DestroyWindow(g_todo_BFDA50)` / `g_todo_BFDA50 = 0`；CCBStage::ResetAndSetSystem: `g_todo_BFDA50 = 0` | `g_hCCBStageDialog` |
| 6 | `0x00de9384` | unsigned int | `dword_DE9384` | 11 | CEffectSystem::CEffectSystem: `...(**(_DWORD **)dword_DE9384 + 8))(...)`；`*(_DWORD *)dword_DE9384`；CEffectSystem::UpdateEffectStatistics: `*(_DWORD *)(dword_DE9384 + 4) = gbVertPoolMgr::GetDynVertBuf(...)`；ResetEffectPool 置0 | `g_effectInstancePool` |
| 7 | `0x01895048` | gbRenderEffect * | `g_pRenderEffect_1895048` | 9 | UIAnimateCtrlEX::Render: `gbDynVertBuf::RenderUIQuad(DynVertBuf, &v18, 1, g_pRenderEffect_1895048, &v21)`；TextureLibDataBase::_CheckItem/_GetItemNum/SetLibFolder 均 `v = g_pRenderEffect_1895048` | `g_pUIAnimateRenderEffect` |
| 8 | `0x00d8e46c` | int | `g_nPtrArray_D8E46C` | 8 | PtrArray::SetSize: `g_nPtrArray_D8E46C = 0`；PtrArray::FindByName: `if ( g_nPtrArray_D8E46C > 0 )` / `while ( v2 < g_nPtrArray_D8E46C )`；LoadAudioFromFile: `Buffer = g_nPtrArray_D8E46C` | `g_nPtrArrayCount` |
| 9 | `0x0057014c` | int[11] | `g_nPropIDs_241` | 8 | CCBParabolaWindow::CCBParabolaWindow: `g_nPropIDs_241[i]`；CCBMagicWindow::CreateButton: `g_nPropIDs_241[8]` / `[9]` / `[10]`；annot comment `{241-245,273-278}` 11 个控件属性 ID | `g_nWindowPropIDs` |
| 10 | `0x00d8bc2c` | char | `byte_D8BC2C` | 8 | UIBigMap::RenderRole: `if ( (byte_D8BC2C[0] & 1) == 0 )` / `byte_D8BC2C[0] |= 1u` / `if ( (byte_D8BC2C[0] & 2) == 0 )` / `byte_D8BC2C[0] |= 2u` | `g_uiBigMapRenderFlags` |
| 11 | `0x00dba134` | int | `dword_DBA134` | 8 | ScriptVM::ExecuteBlock: `PalScriptMgr::ShowTextBox((PalScriptMgr *)&dword_DBA134, v84)`；RoleSystem::TryMoveToTarget / StartPathMove 同形调用 | `g_textBoxManager` |
| 12 | `0x005d8a58` | unsigned int | `dword_5D8A58` | 8 | CCBUICtrl::DlgProcCameraConfig: `lParam[3] = (LPARAM)&dword_5D8A58`；CCBStageCam::UpdateEditorState: `v58[3] = (LPARAM)&dword_5D8A58`（相机配置对话框参数缓冲） | `g_cameraConfigBuffer` |
| 13 | `0x00c12b28` | float | `g_fPalScript_C12B28` | 8 | PalScriptWaitTimer::UpdateIdleTimer: `g_fPalScript_C12B28 = *(float *)&this[1] * v2`；PAL3::Render: `gbMatrixStack::Rotate(v9, g_fPalScript_C12B28, &v43)`；ResetGlobalPos/Op_Trigger 置0 | `g_fIdleRotateX` |
| 14 | `0x00c12b2c` | float | `g_fPalScript_C12B2C` | 8 | PalScriptWaitTimer::UpdateIdleTimer: `g_fPalScript_C12B2C = *((float *)&this[1] + 1) * v2`；PAL3::Render: `gbMatrixStack::Rotate(v9, g_fPalScript_C12B2C, &v44)`；ResetGlobalPos/Op_Trigger 置0 | `g_fIdleRotateY` |
| 15 | `0x00c12b30` | float | `g_fPalScript_C12B30` | 8 | PalScriptWaitTimer::UpdateIdleTimer: `g_fPalScript_C12B30 = this[1].m_fElapsed * v2`；PAL3::Render: `gbMatrixStack::Rotate(v9, g_fPalScript_C12B30, &v45)`；ResetGlobalPos/Op_Trigger 置0 | `g_fIdleRotateZ` |
| 16 | `0x00bfdba8` | int | `g_nActor_BFDBA8` | 7 | Actor::DoSceneTransition: `g_nActor_BFDBA8 = v55`；ScriptUpdate: `*(float *)&g_nActor_BFDBA8 = *(float *)&g_nActor_BFDBA8 * 1.5` / `PalScriptMgr::RunScript((__int64)*(float *)&g_nActor_BFDBA8, 0, 1)`（按 float 位型读写） | `g_fActorAnimSpeed` |
| 17 | `0x00dc10fc` | int | `g_nsub_41FA90_DC10FC` | 7 | PAL3::LoadingTimerCallback: `if ( g_nsub_41FA90_DC10FC )` / `UIScrollBar::SetRange((UIScrollBar *)(g_nsub_41FA90_DC10FC + 72), 1.0)` / `UIProgressBar::FindChildByName((UIProgressBar *)(g_nsub_41FA90_DC10FC + 72), ...)` | `g_loadingProgressUI` |
| 18 | `0x00c12b40` | int | `g_nunknown_libname_331_C12B40` | 7 | EffectUpdate: `v2 = g_nunknown_libname_331_C12B40` / `if ( *(_DWORD *)(g_nunknown_libname_331_C12B40 + 88) == 3 )` / `gbVisNode::SetTimeScale(*(gbVisNode **)(g_nunknown_libname_331_C12B40 + 92), 0.0)` | `g_effectUpdateNode` |
| 19 | `0x00a00001` | int | `unk_A00001` | 7 | CameraCtrl::CreateCameraUI 连续 `&unk_A00001` 作为控件创建参数；PE 数据段 +1 偏移，非 4 字节对齐全局 | `g_cameraUICreateParam` |
| 20 | `0x00c10cd0` | unsigned int | `dword_C10CD0` | 7 | ScriptUpdate: `v6 = *(float *)&dword_C10CD0 + *(float *)&dt`；Actor::DoSceneTransition: `dword_C10CD0 = v58`；PAL3::FullInit/NPC::SetSceneFlag 置0（按 float 位型使用） | `g_fScriptTimeScale` |
| 21 | `0x017aa450` | int | `dword_17AA450` | 622 | Actor::UpdateFrame(float): `if ( !CCBStage::GetByIndex((CCBStage *)(&g_RoleSlotBuf.dword_17AA450 + 138), (int *)&v52.z) )`<br>CCBRoleState::SavePartyData(void): `*(&g_RoleSlotBuf.dword_17AA450 + 147) = CCBRoleState::GetTotalRounds(v1);` | 待证 |
| 22 | `0x01010101` | char[2245734] | `byte_1010101` | 21 | PalScript::Op_RoleActive(void): `v12 = byte_1010101;`<br>PalScript::Op_RoleActive(void): `v13 = (unsigned __int16)byte_1010101;` | 待证 |
| 23 | `0x00dc403c` | int | `dword_DC403C` | 15 | RoleAtt::FormatAttributeText(void): `sprintf(&String2[80], "%s ", (const char *)&dword_DC403C);`<br>MainPropUI::DisplayCaption(int): `(const char *)&dword_DC403C,` | 待证 |
| 24 | `0x00a00552` | skip | `word_A00552` | 12 | sub_4A8770: `&word_A00552,`<br>sub_4A8770: `&word_A00552,` | 待证 |
| 25 | `0x00a00602` | char[2] | `byte_A00602` | 9 | MainEquipUI::CreateUI(void): `byte_A00602,`<br>MainEquipUI::CreateUI(void): `byte_A00602,` | 待证 |
| 26 | `0x005b1e74` | char | `asc_5B1E74` | 9 | PalScript::LoadSceneConfig(char *): `if ( v4((LPCSTR)this + 4, asc_5B1E74) )`<br>PalScript::LoadSceneConfig(char *): `while ( lstrcmpA((LPCSTR)this + 4, asc_5B1E74) );` | 待证 |
| 27 | `0x00c0a360` | RoleSystem | `stru_C0A360` | 9 | Actor::DoSceneTransition(double,int): `if ( _strcmpi(stru_C0A360.m_animStateU.m_nAnimState, (const char *)&String2[1]) )`<br>Actor::DoSceneTransition(double,int): `Actor::LoadActionSequences((Actor *)&stru_C0A360.m_partyActor.m_Actor, (const char *)&String2[1], 0);` | 待证 |
| 28 | `0x005b74b8` | char | `asc_5B74B8` | 9 | PropUI::UpdateItemDetail(int): `v4 = ProcessString((LPCSTR)(*(&this->m_pBuyListBase + nItemIdx) + 96), (int)asc_5B74B8, this->remarkbuf);`<br>SaleUI::SetupPlayerDisplay(int): `v4 = ProcessString((LPCSTR)(*(_DWORD *)&this->m_aRoleAttSlots[4 * nVal + 15504] + 96), (int)asc_5B74B8, String1);` | 待证 |
| 29 | `0x00a00102` | char | `byte_A00102` | 8 | LineupUI::RebuildExitPage(void): `&byte_A00102,`<br>LineupUI::RebuildFontPage(void): `&byte_A00102,` | 待证 |
| 30 | `0x00a00103` | char | `byte_A00103` | 8 | LineupUI::RebuildExitPage(void): `&byte_A00103,`<br>LineupUI::RebuildFontPage(void): `&byte_A00103,` | 待证 |
| 31 | `0x00a00104` | char | `byte_A00104` | 8 | LineupUI::RebuildExitPage(void): `&byte_A00104,`<br>LineupUI::RebuildFontPage(void): `&byte_A00104,` | 待证 |
| 32 | `0x00a00105` | char | `byte_A00105` | 8 | LineupUI::RebuildExitPage(void): `&byte_A00105,`<br>LineupUI::RebuildFontPage(void): `&byte_A00105,` | 待证 |
| 33 | `0x00a00106` | char | `byte_A00106` | 8 | LineupUI::RebuildExitPage(void): `&byte_A00106,`<br>LineupUI::RebuildFontPage(void): `&byte_A00106,` | 待证 |
| 34 | `0x00a00107` | char | `byte_A00107` | 8 | LineupUI::RebuildExitPage(void): `&byte_A00107,`<br>LineupUI::RebuildFontPage(void): `&byte_A00107,` | 待证 |
| 35 | `0x00a00108` | char | `byte_A00108` | 8 | LineupUI::RebuildExitPage(void): `&byte_A00108,`<br>LineupUI::RebuildFontPage(void): `&byte_A00108,` | 待证 |
| 36 | `0x00a00109` | char[7] | `byte_A00109` | 8 | LineupUI::RebuildExitPage(void): `byte_A00109,`<br>LineupUI::RebuildFontPage(void): `byte_A00109,` | 待证 |
| 37 | `0x00a00324` | char[220] | `byte_A00324` | 8 | CreateSceneEntities: `(*(void (__thiscall **)(int, char *, int *, int))(v15 + 16))(v14 - 604, &byte_A00324[12], &v87, nSceneId);`<br>CreateSceneEntities: `byte_A00324,` | 待证 |
| 38 | `0x00dc6a3c` | int | `dword_DC6A3C` | 8 | UIBigMap::UpdateElement(int,int): `(const char *)&dword_DC6A3C);`<br>CCBRoleState::Init(char *,int,int *): `lstrcatA(this->m_szCaptionBuffer, (LPCSTR)&dword_DC6A3C);` | 待证 |
| 39 | `0x005c91c8` | int | `off_5C91C8` | 7 | CameraCtrl::CreateCameraUI(int): `UIListBox::SetColumnHead((UIListBox *)&this[58].m_aCameraRuntimeState[660], (int)&off_5C91C8, 92);`<br>CameraCtrl::CreateCameraUI(int): `UIListBox::SetColumnHead((UIListBox *)(&this[58].m_CamBlocks + 141), (int)&off_5C91C8, 72);` | 待证 |
| 40 | `0x005cf1f0` | int | `off_5CF1F0` | 7 | SwordUI::OnMessage(int,uint,int): `v65 = (const void *)off_5CF1F0;`<br>SwordUI::OnMessage(int,uint,int): `v64 = (const void *)off_5CF1F0;` | 待证 |

## 2. 落地 20 条 name_note 原文（与 globals.json 同源）

- **`g_nUICaptionSaveFlag`**（`0x00c10d38`，原 `dword_C10D38`）：StateUI::SaveData: `UICaption::SetEnable((UICaption *)(v12 + 1072), (int)&dword_C10D38, 1)`；同函数另两处 `SetEnable(..., (int)&dword_C10D38, 0)`（213 处引用集中在存档 UI 显隐）
- **`g_hMainWindow`**（`0x00bfda4c`，原 `g_todo_BFDA4C`）：CCBUICtrl::LoadSceneByIndex: `MessageBoxA((HWND)g_todo_BFDA4C, &byte_5D88FC, 0, 0)`；CCBUICtrl::DlgProcCameraConfig: `MessageBoxA((HWND)g_todo_BFDA4C, byte_5D8B14, byte_5D8B3C, 1u)`；CCBStageCam::LerpToTarget 同用
- **`g_szAttributeLabel`**（`0x00dc3f3c`，原 `dword_DC3F3C`）：RoleAtt::FormatAttributeText: `sprintf(&String2[60], "%s ", (const char *)&dword_DC3F3C)`；MainPropUI::DisplayCaption: `sprintf(&this->m_unk_0x64[4], "%s %d", (const char *)&dword_DC3F3C, ...)`；SwordUI::OnMessage: `lstrcpyA(String1, (LPCSTR)&dword_DC3F3C)`（属性名前缀缓冲）
- **`g_pUITileRenderEffect`**（`0x0189504c`，原 `g_pRenderEffect_189504C`）：UIPushButton::RenderTile: `gbDynVertBuf::RenderUIQuad(DynVertBuf, &v11, 1, g_pRenderEffect_189504C, &v12)`；UITextArea::UpdateChildLayout 同；TextureLibDataBase::_CheckItem: `v7 = g_pRenderEffect_189504C`
- **`g_hCCBStageDialog`**（`0x00bfda50`，原 `g_todo_BFDA50`）：CCBStage::DestroyDialog: `if ( g_todo_BFDA50 )` / `DestroyWindow(g_todo_BFDA50)` / `g_todo_BFDA50 = 0`；CCBStage::ResetAndSetSystem: `g_todo_BFDA50 = 0`
- **`g_effectInstancePool`**（`0x00de9384`，原 `dword_DE9384`）：CEffectSystem::CEffectSystem: `...(**(_DWORD **)dword_DE9384 + 8))(...)`；`*(_DWORD *)dword_DE9384`；CEffectSystem::UpdateEffectStatistics: `*(_DWORD *)(dword_DE9384 + 4) = gbVertPoolMgr::GetDynVertBuf(...)`；ResetEffectPool 置0
- **`g_pUIAnimateRenderEffect`**（`0x01895048`，原 `g_pRenderEffect_1895048`）：UIAnimateCtrlEX::Render: `gbDynVertBuf::RenderUIQuad(DynVertBuf, &v18, 1, g_pRenderEffect_1895048, &v21)`；TextureLibDataBase::_CheckItem/_GetItemNum/SetLibFolder 均 `v = g_pRenderEffect_1895048`
- **`g_nPtrArrayCount`**（`0x00d8e46c`，原 `g_nPtrArray_D8E46C`）：PtrArray::SetSize: `g_nPtrArray_D8E46C = 0`；PtrArray::FindByName: `if ( g_nPtrArray_D8E46C > 0 )` / `while ( v2 < g_nPtrArray_D8E46C )`；LoadAudioFromFile: `Buffer = g_nPtrArray_D8E46C`
- **`g_nWindowPropIDs`**（`0x0057014c`，原 `g_nPropIDs_241`）：CCBParabolaWindow::CCBParabolaWindow: `g_nPropIDs_241[i]`；CCBMagicWindow::CreateButton: `g_nPropIDs_241[8]` / `[9]` / `[10]`；annot comment `{241-245,273-278}` 11 个控件属性 ID
- **`g_uiBigMapRenderFlags`**（`0x00d8bc2c`，原 `byte_D8BC2C`）：UIBigMap::RenderRole: `if ( (byte_D8BC2C[0] & 1) == 0 )` / `byte_D8BC2C[0] |= 1u` / `if ( (byte_D8BC2C[0] & 2) == 0 )` / `byte_D8BC2C[0] |= 2u`
- **`g_textBoxManager`**（`0x00dba134`，原 `dword_DBA134`）：ScriptVM::ExecuteBlock: `PalScriptMgr::ShowTextBox((PalScriptMgr *)&dword_DBA134, v84)`；RoleSystem::TryMoveToTarget / StartPathMove 同形调用
- **`g_cameraConfigBuffer`**（`0x005d8a58`，原 `dword_5D8A58`）：CCBUICtrl::DlgProcCameraConfig: `lParam[3] = (LPARAM)&dword_5D8A58`；CCBStageCam::UpdateEditorState: `v58[3] = (LPARAM)&dword_5D8A58`（相机配置对话框参数缓冲）
- **`g_fIdleRotateX`**（`0x00c12b28`，原 `g_fPalScript_C12B28`）：PalScriptWaitTimer::UpdateIdleTimer: `g_fPalScript_C12B28 = *(float *)&this[1] * v2`；PAL3::Render: `gbMatrixStack::Rotate(v9, g_fPalScript_C12B28, &v43)`；ResetGlobalPos/Op_Trigger 置0
- **`g_fIdleRotateY`**（`0x00c12b2c`，原 `g_fPalScript_C12B2C`）：PalScriptWaitTimer::UpdateIdleTimer: `g_fPalScript_C12B2C = *((float *)&this[1] + 1) * v2`；PAL3::Render: `gbMatrixStack::Rotate(v9, g_fPalScript_C12B2C, &v44)`；ResetGlobalPos/Op_Trigger 置0
- **`g_fIdleRotateZ`**（`0x00c12b30`，原 `g_fPalScript_C12B30`）：PalScriptWaitTimer::UpdateIdleTimer: `g_fPalScript_C12B30 = this[1].m_fElapsed * v2`；PAL3::Render: `gbMatrixStack::Rotate(v9, g_fPalScript_C12B30, &v45)`；ResetGlobalPos/Op_Trigger 置0
- **`g_fActorAnimSpeed`**（`0x00bfdba8`，原 `g_nActor_BFDBA8`）：Actor::DoSceneTransition: `g_nActor_BFDBA8 = v55`；ScriptUpdate: `*(float *)&g_nActor_BFDBA8 = *(float *)&g_nActor_BFDBA8 * 1.5` / `PalScriptMgr::RunScript((__int64)*(float *)&g_nActor_BFDBA8, 0, 1)`（按 float 位型读写）
- **`g_loadingProgressUI`**（`0x00dc10fc`，原 `g_nsub_41FA90_DC10FC`）：PAL3::LoadingTimerCallback: `if ( g_nsub_41FA90_DC10FC )` / `UIScrollBar::SetRange((UIScrollBar *)(g_nsub_41FA90_DC10FC + 72), 1.0)` / `UIProgressBar::FindChildByName((UIProgressBar *)(g_nsub_41FA90_DC10FC + 72), ...)`
- **`g_effectUpdateNode`**（`0x00c12b40`，原 `g_nunknown_libname_331_C12B40`）：EffectUpdate: `v2 = g_nunknown_libname_331_C12B40` / `if ( *(_DWORD *)(g_nunknown_libname_331_C12B40 + 88) == 3 )` / `gbVisNode::SetTimeScale(*(gbVisNode **)(g_nunknown_libname_331_C12B40 + 92), 0.0)`
- **`g_cameraUICreateParam`**（`0x00a00001`，原 `unk_A00001`）：CameraCtrl::CreateCameraUI 连续 `&unk_A00001` 作为控件创建参数；PE 数据段 +1 偏移，非 4 字节对齐全局
- **`g_fScriptTimeScale`**（`0x00c10cd0`，原 `dword_C10CD0`）：ScriptUpdate: `v6 = *(float *)&dword_C10CD0 + *(float *)&dt`；Actor::DoSceneTransition: `dword_C10CD0 = v58`；PAL3::FullInit/NPC::SetSceneFlag 置0（按 float 位型使用）

## 3. 未落地 20 条：逐条缺口与已见证据

- `dword_17AA450`（`0x017aa450`，int，引用622）：是 `g_RoleSlotBuf` 角色槽块内的偏移视图（decomp 用 `&g_RoleSlotBuf...` 访问），不是独立全局；应先做别名/嵌套结构建模卡；证据：Actor::UpdateFrame(float): `if ( !CCBStage::GetByIndex((CCBStage *)(&g_RoleSlotBuf.dword_17AA450 + 138), (int *)&v52.z) )`；CCBRoleState::SavePartyData(void): `*(&g_RoleSlotBuf.dword_17AA450 + 147) = CCBRoleState::GetTotalRounds(v1);`
- `byte_1010101`（`0x01010101`，char[2245734]，引用21）：地址 0x01010101 是常量位型（char[2245734]），不是真实对象；应另卡删除/改常量；证据：PalScript::Op_RoleActive(void): `v12 = byte_1010101;`；PalScript::Op_RoleActive(void): `v13 = (unsigned __int16)byte_1010101;`
- `dword_DC403C`（`0x00dc403c`，int，引用15）：运行时文案/格式缓冲，需初始化写入点与配置键；证据：RoleAtt::FormatAttributeText(void): `sprintf(&String2[80], "%s ", (const char *)&dword_DC403C);`；MainPropUI::DisplayCaption(int): `(const char *)&dword_DC403C,`
- `word_A00552`（`0x00a00552`，skip，引用12）：仅作参数区地址传入（sub_4A8770），需确认宿主结构与字段；证据：sub_4A8770: `&word_A00552,`；sub_4A8770: `&word_A00552,`
- `byte_A00602`（`0x00a00602`，char[2]，引用9）：相机/UI 参数区单字节，需相邻字段整体布局定名；证据：MainEquipUI::CreateUI(void): `byte_A00602,`；MainEquipUI::CreateUI(void): `byte_A00602,`
- `asc_5B1E74`（`0x005b1e74`，char，引用9）：字符串字面量首地址（PE 内容为 `$`/`%s:%d` 类格式串），需按内容与消费点定名；证据：PalScript::LoadSceneConfig(char *): `if ( v4((LPCSTR)this + 4, asc_5B1E74) )`；PalScript::LoadSceneConfig(char *): `while ( lstrcmpA((LPCSTR)this + 4, asc_5B1E74) );`
- `stru_C0A360`（`0x00c0a360`，RoleSystem，引用9）：`RoleSystem` 结构体实例，不是标量全局；应建模为对象/别名；证据：Actor::DoSceneTransition(double,int): `if ( _strcmpi(stru_C0A360.m_animStateU.m_nAnimState, (const char *)&String2[1]) )`；Actor::DoSceneTransition(double,int): `Actor::LoadActionSequences((Actor *)&stru_C0A360.m_partyActor.m_Actor, (const char *)&String2[1], 0);`
- `asc_5B74B8`（`0x005b74b8`，char，引用9）：字符串字面量首地址（物品路径/格式串），需解码内容；证据：PropUI::UpdateItemDetail(int): `v4 = ProcessString((LPCSTR)(*(&this->m_pBuyListBase + nItemIdx) + 96), (int)asc_5B74B8, this->remarkbuf);`；SaleUI::SetupPlayerDisplay(int): `v4 = ProcessString((LPCSTR)(*(_DWORD *)&this->m_aRoleAttSlots[4 * nVal + 15504] + 96), (int)asc_5B74B8, String1);`
- `byte_A00102`（`0x00a00102`，char，引用8）：相机参数区逐字节切片（A00102–A00109 同源），需先定整体 struct；证据：LineupUI::RebuildExitPage(void): `&byte_A00102,`；LineupUI::RebuildFontPage(void): `&byte_A00102,`
- `byte_A00103`（`0x00a00103`，char，引用8）：同上，A00102–A00109 是同一参数块的字节组件；证据：LineupUI::RebuildExitPage(void): `&byte_A00103,`；LineupUI::RebuildFontPage(void): `&byte_A00103,`
- `byte_A00104`（`0x00a00104`，char，引用8）：同上；证据：LineupUI::RebuildExitPage(void): `&byte_A00104,`；LineupUI::RebuildFontPage(void): `&byte_A00104,`
- `byte_A00105`（`0x00a00105`，char，引用8）：同上；证据：LineupUI::RebuildExitPage(void): `&byte_A00105,`；LineupUI::RebuildFontPage(void): `&byte_A00105,`
- `byte_A00106`（`0x00a00106`，char，引用8）：同上；证据：LineupUI::RebuildExitPage(void): `&byte_A00106,`；LineupUI::RebuildFontPage(void): `&byte_A00106,`
- `byte_A00107`（`0x00a00107`，char，引用8）：同上；证据：LineupUI::RebuildExitPage(void): `&byte_A00107,`；LineupUI::RebuildFontPage(void): `&byte_A00107,`
- `byte_A00108`（`0x00a00108`，char，引用8）：同上；证据：LineupUI::RebuildExitPage(void): `&byte_A00108,`；LineupUI::RebuildFontPage(void): `&byte_A00108,`
- `byte_A00109`（`0x00a00109`，char[7]，引用8）：同一参数块最后一段，需整体布局；证据：LineupUI::RebuildExitPage(void): `byte_A00109,`；LineupUI::RebuildFontPage(void): `byte_A00109,`
- `byte_A00324`（`0x00a00324`，char[220]，引用8）：char[220] 参数区，需读点与边界；证据：CreateSceneEntities: `(*(void (__thiscall **)(int, char *, int *, int))(v15 + 16))(v14 - 604, &byte_A00324[12], &v87, nSceneId);`；CreateSceneEntities: `byte_A00324,`
- `dword_DC6A3C`（`0x00dc6a3c`，int，引用8）：运行时文案/状态缓冲，需初始化与配置来源；证据：UIBigMap::UpdateElement(int,int): `(const char *)&dword_DC6A3C);`；CCBRoleState::Init(char *,int,int *): `lstrcatA(this->m_szCaptionBuffer, (LPCSTR)&dword_DC6A3C);`
- `off_5C91C8`（`0x005c91c8`，int，引用7）：`SetColumnHead` 的列头指针，需目标字符串/结构；证据：CameraCtrl::CreateCameraUI(int): `UIListBox::SetColumnHead((UIListBox *)&this[58].m_aCameraRuntimeState[660], (int)&off_5C91C8, 92);`；CameraCtrl::CreateCameraUI(int): `UIListBox::SetColumnHead((UIListBox *)(&this[58].m_CamBlocks + 141), (int)&off_5C91C8, 72);`
- `off_5CF1F0`（`0x005cf1f0`，int，引用7）：仅 `(const void*)off_5CF1F0` 传址，需解引用点；证据：SwordUI::OnMessage(int,uint,int): `v65 = (const void *)off_5CF1F0;`；SwordUI::OnMessage(int,uint,int): `v64 = (const void *)off_5CF1F0;`

## 4. 每 10 条一次 check 的尾部原文
```text
$ python3 pipeline/cli.py check   # 10 条后
0 new errors + 17 frozen(advisory), 56 warnings — PASS

$ python3 pipeline/cli.py check   # 20 条后
0 new errors + 17 frozen(advisory), 65 warnings — PASS
```

## 5. 旧名残留例外说明
- `globals.json` 自身：旧名只在 `source`/`name_note` 引文（改名链证据）。
- `pal3/src`、`include/pal3/gen`：生成树未重跑，仍旧名，重跑后消失。
- `structs/ScriptSystemData.json`：成员 `byte_D8BC2C` 与全局同源，属 structs 写域，本卡未改。
- `functions.json`：0 修改。

## 6. 复跑命令
```bash
python3 pipeline/cli.py check | grep -E "N28|new errors|PASS"
```