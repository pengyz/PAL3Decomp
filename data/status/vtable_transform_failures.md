# 虚调用转换失败台账（Task 7）

生成物 —— 由 `pipeline/gen/stages/stage3_cleanup.py` 在**识别为虚调用但无法转换**时追加。
规格：`docs/superpowers/specs/2026-09-25-vtable-mapping-design.md` §4.3。

契约：失败时**原文逐字保留**（不降级为裸偏移形态），并在此记账。每行一个
`(方法, 形态, cls_hint, 字节偏移, 原因)` 唯一站点（幂等：重复运行不重复追加）。

| 位置 | 形态 | cls_hint(cast 首参) | 字节偏移 | 原因 | 原始调用文本 |
|---|---|---|---|---|---|
| `CCBPanelSlot::ShowWindow` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(int ( **)(int, int, _DWORD))(v3 + 24))(1000, nFlags, 0)` |
| `CCBProtectWindow::RenderText` | inline | `UIWnd` | 12 | name_declared_at_other_address | `(*(void ( **)(UIWnd *))(*(_DWORD *)this + 12))(this)` |
| `CCBRoleState::~CCBRoleState` | inline | `char` | 32 | non_class_hint | `(*(void (**)(char *, _DWORD, int *, CCBRoleState *, int *, int))(*(_DWORD *)v6 + 32))( v6, *(int *)((char *)&dword_56B294 + i * 4), &v14, this, &this->m_bLockPropUI, v8)` |
| `CCBRoleState::~CCBRoleState` | vftable_local | `UIStatic` | 16 | self_arg_mismatch | `(*(void (**)(UIStatic *, _DWORD, _DWORD *, CCBRoleState *))(v10 + 16))(&this->m_Static_20408, 0, v18, this)` |
| `CCBRoleState::~CCBRoleState` | vftable_local | `UIScene` | 28 | self_arg_mismatch | `(*(void (**)(UIScene *, int, int *, CCBRoleState *, int, _DWORD, int))(v12 + 28))( &this->m_pScene, 177, &v14, this, off_5B1604, 0, v11)` |
| `CCBUIPanel::InitPanel` | inline | `char` | 32 | non_class_hint | `(*(void ( **)(char *, int, CCBPanelSlot *, CCBUIPanel *, char *, _DWORD))(*(_DWORD *)this->m_Slots[27].m_Widget + 32))( this->m_Slots[27].m_Widget, 294, &this->m_Slots[27], this, (` |
| `CCBUIPanel::sub_449C20` | inline | `char` | 4 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)v2 + 4))(v2)` |
| `CGameData::InitRoles` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, unsigned __int8 *, tagRECT *, CGameData *))(*(_DWORD *)&p_m_subObjA->UIWnd + 16))( p_m_subObjA, g_PalScriptTemplate, &this->m_rcWidgetRect, this)` |
| `CGameData::Cleanup` | inline | `char` | 20 | non_class_hint | `(*(void ( **)(char *, int))(*(_DWORD *)m_pGameObj + 20))(m_pGameObj, 1)` |
| `CGameData::Cleanup` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_nMode + 20))(m_nMode, 1)` |
| `CGameData::ProcessDialog` | inline | `char` | 4 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)this->m_pGameObj + 4))(this->m_pGameObj)` |
| `CGameData::_init_44f8d0` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, int, _DWORD))(*(_DWORD *)v31 + 24))(v31, 1000, 1, 0)` |
| `CJ_FindFile::Create` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, int *, CJ_FindFile *))(v6 + 16))(&this->m_fileName[100], 2, &a2, this)` |
| `CJ_FindFile::Create` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, int *, CJ_FindFile *))(*(_DWORD *)&this->m_strRoot[272] + 16))( &this->m_strRoot[272], 2, &a2, this)` |
| `CScreenMode::InitGameUI` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIButton *, int, int *, CScreenMode *, char *, _DWORD, int))(*(_DWORD *)&this->m_BtnTooltipC.UIWnd + 28))( &this->m_BtnTooltipC, 7, p_m_nUIState, this, aSubgameHocksh` |
| `ChoseCompose::Init` | inline | `ChoseCompose` | 24 | self_arg_mismatch | `(*(void ( **)(ChoseCompose *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1000, 1, 0)` |
| `ChoseCompose::Init` | inline | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, _DWORD, _DWORD))(*(_DWORD *)v3 + 24))(1000, 0, 0)` |
| `ChoseCompose::Init` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v6 + 24))(v6, 1000, 0, 0)` |
| `GRPinput::Create` | inline | `IDirectInput8` | 12 | no_vtables_declaration | `(*(int ( **)(IDirectInput8 *, int *, IDirectInputDevice8 **, _DWORD))(*(_DWORD *)this->m_lpDI + 12))( this->m_lpDI, &dword_573810, &this->m_lpDIDMouse, 0)` |
| `GRPinput::Create` | inline | `IDirectInputDevice8` | 44 | no_vtables_declaration | `(*(void ( **)(IDirectInputDevice8 *, int *))(*(_DWORD *)*p_m_lpDIDMouse + 44))( *p_m_lpDIDMouse, &dword_573C64)` |
| `GRPinput::Create` | inline | `IDirectInputDevice8` | 52 | no_vtables_declaration | `(*(void ( **)(IDirectInputDevice8 *, int, int))(*(_DWORD *)v7 + 52))(v7, hwnd, 5)` |
| `GRPinput::AcquireDevices` | inline | `int` | 28 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)result + 28))(result)` |
| `GRPinput::AcquireDevices` | inline | `IDirectInputDevice8` | 28 | no_vtables_declaration | `(*(int ( **)(IDirectInputDevice8 *))(*(_DWORD *)this->m_lpDIDMouse + 28))(this->m_lpDIDMouse)` |
| `GRPinput::_thunk_vtbl8` | inline | `IDirectInputDevice8` | 32 | no_vtables_declaration | `(*(int ( **)(IDirectInputDevice8 *))(*(_DWORD *)m_lpDIDMouse + 32))(m_lpDIDMouse)` |
| `GRPinput::ReleaseDevices` | inline | `int` | 28 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)result + 28))(result)` |
| `GRPinput::ReleaseDevices` | inline | `IDirectInputDevice8` | 28 | no_vtables_declaration | `(*(int ( **)(IDirectInputDevice8 *))(*(_DWORD *)this->m_lpDIDKeyboard + 28))(this->m_lpDIDKeyboard)` |
| `GRPinput::GRPinput` | inline | `IDirectInputDevice8` | 36 | no_vtables_declaration | `(*(int (__stdcall **)(IDirectInputDevice8 *, int, _BYTE *))(*(_DWORD *)this->m_lpDIDKeyboard + 36))( this->m_lpDIDKeyboard, 256, &this->m_keyStates[270])` |
| `PAL3::Update` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int))(*(_DWORD *)g_nRenderMode + 20))(g_nRenderMode)` |
| `PAL3::Render` | inline | `gbGfxManager` | 48 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 48))(gfxMgr)` |
| `PAL3::Render` | inline | `gbGfxManager` | 52 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 52))(gfxMgr)` |
| `PAL3::Render` | inline | `gbGfxManager` | 112 | slot_out_of_range | `(*(void ( **)(gbGfxManager *, int *))(*(_DWORD *)gfxMgr->_tail_000 + 112))(gfxMgr, &g_nPAL3_D8E488)` |
| `PAL3::Render` | inline | `_DWORD` | 4 | non_class_hint | `(*(void ( **)(_DWORD))(*(_DWORD *)LODWORD(g_fGameSpeed) + 4))(LODWORD(g_fGameSpeed))` |
| `PAL3::PrintScreen` | inline | `gbGfxManager` | 84 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, int *, int))(*(_DWORD *)gfxMgr->_tail_000 + 84))(gfxMgr, &v24, 1)` |
| `PAL3::PrintScreen` | inline | `gbGfxManager` | 88 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `PAL3::LoadingTimerCallback` | inline | `int` | 8 | non_class_hint | `(*(void ( **)(int, _DWORD, int))(*(_DWORD *)g_nsub_41FA90_DC10FC + 8))( g_nsub_41FA90_DC10FC, LODWORD(DeltaTime), 1)` |
| `PAL3::SceneUpdate` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)v4 + 4))(v4)` |
| `PAL3::SceneUpdate` | inline | `_BYTE` | 8 | non_class_hint | `(*(void ( **)(_BYTE *, int, int))(*(_DWORD *)v5 + 8))(v5, nVal, nVal2)` |
| `PalScript::Op_Team` | inline | `UISceneMap` | 8 | self_arg_mismatch | `(*(void ( **)(UISceneMap *, _DWORD, _DWORD))(*(_DWORD *)&g_UISceneMapDlg.UIWnd + 8))( &g_UISceneMapDlg, 0, 0)` |
| `PalScript::Op_AddItem` | inline | `CCBItemWindow` | 8 | self_arg_mismatch | `(*(void ( **)(CCBItemWindow *, _DWORD, _DWORD))(*(_DWORD *)&v4->UIWnd + 8))(v4, 0, 0)` |
| `PalScriptMgr::BuildCmdTransform` | inline | `int` | 56 | non_class_hint | `(*(void ( **)(int, gbMatrix4 *))(*(_DWORD *)this->m_nTodo_058 + 56))( this->m_nTodo_058, pMatrix)` |
| `PalScriptMgr::UpdateScriptRoles` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)this->m_nTodo_058 + 24))( this->m_nTodo_058, -1082130432)` |
| `PalScriptMgr::OnAnimFinish` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this->m_nTodo_058 + 24))(this->m_nTodo_058, 0)` |
| `PalScriptMgr::ExecuteOpcode` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this->m_nTodo_058 + 24))(this->m_nTodo_058, 0)` |
| `PalScriptMgr::ExecuteFrame` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)this->m_nTodo_058 + 24))( this->m_nTodo_058, -1082130432)` |
| `PropUI::InitPlayerList` | vftable_local | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, _DWORD *, PropUI *))(v7 + 16))(&this->m_Frame, 513, v79, this)` |
| `PropUI::InitPlayerList` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int, _PlugInfo **, PropUI *, char *, _DWORD, int))(*(_DWORD *)&this->ml_ListProp.m_column[3].head[32] + 28))( 547, &this->ml_ListProp.m_scrollbar.m_texarrayInfo[5], t` |
| `PropUI::InitPlayerList` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, LONG *, PropUI *))(*(_DWORD *)&this->m_btnGroup.m_btnUp.m_caption[20] + 16))( &this->m_btnGroup.m_btnUp.m_caption[20], 272, &this->m_btnGroup.m_btnDw.m_r` |
| `PropUI::InitPlayerList` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, tagRECT *, PropUI *, char *, _DWORD, int))(v43 + 28))( &this->m_btnGroup.m_btnDw.m_caption[12], 518, &this->m_PropRemark.m_rect, this, aUiGamemainuiMu_0,` |
| `PropUI::InitPlayerList` | inline | `UIStatic` | 28 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, PropUI *, char *, _DWORD, int))(*(_DWORD *)&this->m_OutFrameT.UIWnd + 28))( &this->m_OutFrameT, 514, &this->m_Flag.m_FVF, this, aUiGamemainuiC` |
| `RoleAtt::Render` | inline | `char` | 4 | non_class_hint | `(*(int ( **)(char *))(*(_DWORD *)((char *)&this->Remark.skillCount + 74) + 4))((char *)&this->Remark.skillCount + 74)` |
| `RoleAtt::Destroy` | inline | `char` | 12 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)((char *)&this->Remark.skillCount + 74) + 12))((char *)&this->Remark.skillCount + 74)` |
| `RoleAtt::HandleInput` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, int, int))(*(_DWORD *)((char *)&this->Remark.skillCount + 74) + 8))( (char *)&this->Remark.skillCount + 74, nVal, nVal2)` |
| `RoleShadow::InitFromTemplate` | inline | `float` | 32 | non_class_hint | `(*(void ( **)(float *, _DWORD, int *, RoleShadow *, _DWORD, int))(*(_DWORD *)p_z + 32))( p_z, *(int *)((char *)&dword_56B220 + v9), &v32, this, *(int *)((char *)&off_5AC088 + v9), ` |
| `RoleSystem::BindRoleToScene` | vftable_local | `RoleSystem` | 4 | self_arg_mismatch | `(*(int ( **)(RoleSystem *, int, int))(v11 + 4))(this, v24, nVal2)` |
| `RoleSystem::BindRoleToScene` | inline | `RoleSystem` | 4 | self_arg_mismatch | `(*(int ( **)(RoleSystem *, int *, int *))(*(_DWORD *)&this->UIWnd + 4))(this, v9, v10)` |
| `RoleSystem::RenderRole` | inline | `gbGeomNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&this->m_pRenderObj->gbChain1DNode + 16))( this->m_pRenderObj, 0)` |
| `RoleSystem::UpdateActionState` | inline | `gbActor` | 24 | self_arg_mismatch | `(*(void ( **)(gbActor *, int))(*(_DWORD *)&this->m_partyActor.m_pActor->gbChain1DNode + 24))( this->m_partyActor.m_pActor, -1082130432)` |
| `RoleSystem::SetupMoveState` | inline | `gbActor` | 24 | self_arg_mismatch | `(*(void ( **)(gbActor *, int))(*(_DWORD *)&this->m_partyActor.m_pActor->gbChain1DNode + 24))( this->m_partyActor.m_pActor, -1082130432)` |
| `RoleSystem::UpdateFollowerMovement` | inline | `UISceneMap` | 8 | self_arg_mismatch | `(*(void ( **)(UISceneMap *, _DWORD, _DWORD))(*(_DWORD *)&g_UISceneMapDlg.UIWnd + 8))( &g_UISceneMapDlg, 0, 0)` |
| `RoleSystem::UpdateFollowerMovement` | inline | `gbActor` | 24 | self_arg_mismatch | `(*(void ( **)(gbActor *, int))(*(_DWORD *)&this->m_partyActor.m_pActor->gbChain1DNode + 24))( this->m_partyActor.m_pActor, 1075137304)` |
| `RoleSystem::LoadRoleImage` | inline | `unsigned __int8` | 4 | non_class_hint | `(*(void ( **)(unsigned __int8 *, _DWORD, int, int, _DWORD, int, unsigned __int8 *))(*(_DWORD *)v5 + 4))( v5, LODWORD(this->m_fScale), this->m_nImageIdx, 2, 0, 2, v6)` |
| `RoleSystem::CheckScriptTrigger` | inline | `float` | 32 | self_arg_mismatch | `(*(void ( **)(float, float *))(*(_DWORD *)LODWORD(m_fDirY) + 32))(_pal3_coerce_f32(LODWORD(m_fDirY)), v14)` |
| `RoleSystem::InitUICtrlArray` | inline | `char` | 16 | non_class_hint | `(*(int ( **)(char *, _DWORD, int *, RoleSystem *))(*(_DWORD *)v3 + 16))(v3, 0, &v17, this)` |
| `SaleUI::InitCombatUI` | inline | `SaleUI_SortData` | 16 | self_arg_mismatch | `(*(void ( **)(SaleUI_SortData *, int, _DWORD *, SaleUI *))(*(_DWORD *)&v6 + 16))( &this->m_sort[353][4], 257, v165, this)` |
| `SaleUI::InitCombatUI` | inline | `SaleUI_SortData` | 28 | self_arg_mismatch | `(*(void ( **)(SaleUI_SortData *, int, _DWORD *, char *, _DWORD, SaleUI *))(*(_DWORD *)&v8 + 28))( &this->m_sort[349][3], 257, v162, aUiFlexFramebar, 0, this)` |
| `SaleUI::InitCombatUI` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, int *, SaleUI *))(v28 + 16))( &this->ml_ResumeList.m_column[0].head[16], 161, &v150, this)` |
| `SaleUI::InitCombatUI` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, UILBColumn *, SaleUI *))(*(_DWORD *)&this->ml_ResumeList.m_column[4].head[16] + 16))( &this->ml_ResumeList.m_column[4].head[16], 272, &this->ml_ResumeLis` |
| `SaleUI::InitCombatUI` | inline | `SaleUI_SortData` | 16 | no_vtables_declaration | `(*(void ( **)(SaleUI_SortData *, _DWORD, _DWORD *, SaleUI *))(*(_DWORD *)&this->m_sort[369][38 * v36 + 3] + 16))( &this->m_sort[369][38 * v36 + 3], *(&dword_56B3C8 + v36), v147, th` |
| `SaleUI::InitCombatUI` | inline | `_BYTE` | 16 | non_class_hint | `(*(void ( **)(_BYTE *, _DWORD, _DWORD *, SaleUI *))(*(_DWORD *)&this->m_IsEquip[216 * *(_DWORD *)&this->remarkbuf[20] + 23][1] + 16))( &this->m_IsEquip[216 * *(_DWORD *)&this->rema` |
| `SaleUI::InitCombatUI` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, char *, SaleUI *, char *, _DWORD, int))(*(_DWORD *)&this->ml_TreasureList.m_column[1].head[36] + 28))( &this->ml_TreasureList.m_column[1].head[36], 264, ` |
| `SaleUI::InitCombatUI` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int, char *, SaleUI *, char *, _DWORD, int))(*(_DWORD *)&this->m_Icon[2][4].m_mouseoff + 28))( 304, this->m_Icon[3][2].m_text, this, aUiAssistantEqu_18, 0, v142)` |
| `SaleUI::OnMessage` | inline | `SaleUI` | 24 | self_arg_mismatch | `(*(void ( **)(SaleUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `SceneObj::HideAll` | inline | `int` | 12 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v3 + 12))(v3)` |
| `SceneObj::Update` | inline | `int` | 8 | non_class_hint | `(*(int ( **)(int, int, int))(*(_DWORD *)v7 + 8))(v7, a2, v6)` |
| `ScriptSystem::Render` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)dword_C10CBC + 16))(dword_C10CBC, 0)` |
| `ScriptSystem::UpdateTimers` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)(_ESI + 56) + 4))(_ESI + 56)` |
| `SystemUI::Render` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, _DWORD))(*(_DWORD *)this->m_NoteItem[98].m_NoteTime.m_childs.m_pData + 16))( this->m_NoteItem[98].m_NoteTime.m_childs.m_pData, 0)` |
| `SystemUI::UIUpdate` | inline | `char` | 20 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)m_pData + 20))(m_pData)` |
| `UIAnimateCtrlEX::UIAnimateCtrlEX_Render` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)(v1 + 748) + 4))(v1 + 748)` |
| `UIAnimateCtrlEX::ComputeStatBonus` | inline | `UITextArea` | 8 | self_arg_mismatch | `(*(void ( **)(UITextArea *, int, _DWORD))(*(_DWORD *)&this->m_TextArea.UIWnd + 8))( &this->m_TextArea, nVal, 0)` |
| `UIBigMap::LoadScene` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this->bkWndY + 24))(this->bkWndY, 0)` |
| `UIBigMap::RenderRole` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this->m_bcreateok + 16))(this->m_bcreateok, 0)` |
| `UIBigMap::RenderRole` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD))(*(_DWORD *)LODWORD(v18.x) + 16))(LODWORD(v18.x), 0)` |
| `UIBigMap::RenderRole` | inline | `_DWORD` | 16 | self_arg_mismatch | `(*(void ( **)(_DWORD))(*(_DWORD *)LODWORD(x) + 16))(0)` |
| `UIGameOver::Create` | vftable_local | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, _DWORD, int *, UIGameOver *))(v2 + 16))(&this->m_Blood, 0, &v3, this)` |
| `UIListBox::CalScrollBarRange` | vftable_local | `UIScrollBar` | 28 | self_arg_mismatch | `(*(void ( **)(UIScrollBar *, int, tagRECT *, UIListBox *, char *, int, _DWORD))(v14 + 28))( &this->m_scrollbar, 1, &this->m_scrollRc, this, aUiCommonScroll, 1, 0)` |
| `UIListBox::Update` | inline | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, unsigned int, int))(*(_DWORD *)v32 + 24))( 1008, this->m_id, this->m_locksel)` |
| `UIListBox::Update` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, unsigned int, int))(v22 + 24))(1007, this->m_id, m_locksel)` |
| `UIListBox::ProcessSelection` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(int ( **)(int, unsigned int, int))(v22 + 24))(1007, this->m_id, result)` |
| `UILoadingFrm::InitFullScreen` | vftable_local | `UIProgressBar` | 16 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, _DWORD, _DWORD *, UILoadingFrm *))(v2 + 16))( &this->m_LoadProgress, 0, v3, this)` |
| `UIProgressBar::Render` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)*v19 + 16))(*v19, 0)` |
| `UIProgressBar::CheckRayHitRole` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)*p_m_progress + 20))(*p_m_progress)` |
| `UIProgressBar::CheckRayHitRole` | inline | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, unsigned int, int))(*(_DWORD *)m_pfather + 24))(1013, this->m_id, v17)` |
| `UIPushButton::Update` | inline | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))(1001, this->m_id, 0)` |
| `UIScene::RenderVertexPool` | inline | `_DWORD` | 20 | non_class_hint | `(*(int (**)(_DWORD, int))(*(_DWORD *)LODWORD(v33.y) + 20))(LODWORD(v33.y), 1)` |
| `UIScene::CombatCheck` | inline | `gbVisNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&v2->m_lights->gbChain1DNode + 16))(v2->m_lights, 0)` |
| `UIScene::CheckMouseHit` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)m_nViewW + 24))( m_nViewW, 1019, LODWORD(this->m_fScaleY), (__int64)*((float *)&this->m_hTexture + 6))` |
| `UIScene::Destroy_C910` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `UIScene::PostRender` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, UIScenePanel *))(*(_DWORD *)m_hSettingsUI + 4))(m_hSettingsUI, this)` |
| `UIScene::StopAllSounds` | inline | `int` | 8 | non_class_hint | `(*(void ( **)(int, _DWORD, int))(*(_DWORD *)v29 + 8))(v29, LODWORD(fFade), nFlags)` |
| `UISceneFrm::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `UIScenePanel::CreateSettingsUI` | vftable_local | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, _DWORD, _DWORD *, UIScenePanel *))(v3 + 16))(&this->m_Static_360, 0, v58, this)` |
| `UIScenePanel::CreateSettingsUI` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(int ( **)(UIStatic *, _DWORD, float *, UIScenePanel *))(*(_DWORD *)&this->m_Static_10800.UIWnd + 16))( &this->m_Static_10800, 0, p_m_fScaleY, this)` |
| `UIScenePanel::CreateSettingsUI` | vftable_local | `UIScene` | 32 | self_arg_mismatch | `(*(int ( **)(UIScene *, int, int *, UIScenePanel *, int, int))(v18 + 32))( &this->m_SceneA, 161, &v46, this, off_59DDB4, v17)` |
| `UITitle::RunFrame` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_hEffect + 4))(m_hEffect)` |
| `UITitle::OnCommand` | inline | `UISceneMap` | 8 | self_arg_mismatch | `(*(void ( **)(UISceneMap *, _DWORD, _DWORD))(*(_DWORD *)&g_UISceneMapDlg.UIWnd + 8))( &g_UISceneMapDlg, 0, 0)` |
| `::EnumJoystick` | inline | `IDirectInputDevice8` | 32 | no_vtables_declaration | `(*(int ( **)(IDirectInputDevice8 *))(*(_DWORD *)m_lpDIDKeyboard + 32))(m_lpDIDKeyboard)` |
| `::WinProc(HWND__ *,uint,uint,long)` | inline | `_DWORD` | 44 | non_class_hint | `(*(void ( **)(_DWORD, LONG, LONG, int))(*(_DWORD *)LODWORD(v7[1].InvViewMatrix.xy) + 44))( LODWORD(v7[1].InvViewMatrix.xy), Point.x, Point.y, 1)` |
| `::ScriptUpdate` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)dword_C10CBC + 20))(dword_C10CBC)` |
| `::PalScriptIdleObj_LoadScriptTexture` | inline | `` | 12 | self_arg_mismatch | `(*(void (**)(void))(*(_DWORD *)v1 + 12))()` |
| `::UIListBox_IsVisible` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)(v1 + 1296) + 4))(v1 + 1296)` |
| `::UITitle_BBTY_CreateFromScript` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, _DWORD, tagRECT *, UIWnd *))(*(_DWORD *)&p_m_rect->UIWnd + 16))( p_m_rect, 0, &pRect, v2)` |
| `::TaskBookUI_CreateEntry` | vftable_local | `int` | 16 | non_class_hint | `(*(int ( **)(int, _DWORD, int, int))(v4 + 16))(v2 + 360, 0, v3, v2)` |
| `::TaskBookUI_CreateEntry` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int, _DWORD *, int, char *, _DWORD, int))(v11 + 28))( v2 + 512, 209, v52, v2, off_5B0950[0], 0, v10)` |
| `::UIFrameWnd_OnPaintUpdate` | inline | `int` | 24 | self_arg_mismatch | `(*(int ( **)(int, _DWORD, _DWORD))(*(_DWORD *)v4 + 24))(1000, 0, 0)` |
| `::UIFrameWnd_OnPaintUpdate` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v7 + 24))(v7, 1000, 0, 0)` |
| `Actor::_todo_00496190` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, int *, Actor *))(v11 + 16))(&this[5].m_curact[27], 161, &v73, this)` |
| `Actor::_todo_00496190` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, char *, int *, Actor *, const char *, int, _DWORD))(*(_DWORD *)v64 + 28))( v64, (char *)*v59, nVal2, this, v14, 1, 0)` |
| `Actor::_todo_004B7560` | inline | `float` | 16 | self_arg_mismatch | `(*(void ( **)(float, _DWORD))(*(_DWORD *)LODWORD(m_fMatrixParamB) + 16))( _pal3_coerce_f32(LODWORD(m_fMatrixParamB)), 0)` |
| `Actor::_todo_004B7560` | inline | `Actor` | 12 | self_arg_mismatch | `(*(void ( **)(Actor *, _DWORD))(*(_DWORD *)&this->m_actarray_type + 12))(this, 0)` |
| `Actor::_todo_0051DFD0` | vftable_local | `char` | 16 | non_class_hint | `(*(int ( **)(char *, char *, int *, Actor *))(v29 + 16))( &this[1].m_curact[19], &byte_A01B00, &v117, this)` |
| `Actor::SetParam` | inline | `Actor` | 20 | self_arg_mismatch | `(*(int ( **)(Actor *))(*(_DWORD *)&m_actarray_begin->m_actarray_type + 20))(m_actarray_begin)` |
| `Actor::SetMaterialName` | inline | `gbActorDef` | 60 | self_arg_mismatch | `(*(void ( **)(gbActorDef *, char *))(*(_DWORD *)&v16->pBody->gbRefObject + 60))(v16->pBody, m_szTexture)` |
| `Actor::QueryState` | inline | `gbActor` | 20 | self_arg_mismatch | `(*(int ( **)(gbActor *))(*(_DWORD *)&this->m_pact->gbChain1DNode + 20))(this->m_pact)` |
| `Actor::DispatchAction` | inline | `gbActor` | 16 | self_arg_mismatch | `(*(int ( **)(gbActor *, int))(*(_DWORD *)&this->m_pact->gbChain1DNode + 16))(this->m_pact, actionId)` |
| `Actor::PlayAction` | inline | `gbActorDef` | 28 | self_arg_mismatch | `(*(int ( **)(gbActorDef *, int, gbActor *))(*(_DWORD *)&this->m_pact->pBody->gbRefObject + 28))( this->m_pact->pBody, actionId, this->m_pact)` |
| `Actor::SetTextureName` | inline | `gbActorDef` | 60 | self_arg_mismatch | `(*(void ( **)(gbActorDef *, char *))(*(_DWORD *)&this->m_pact->pBody->gbRefObject + 60))( this->m_pact->pBody, this->m_szTexture)` |
| `Actor::SetVisible` | inline | `gbActorDef` | 60 | self_arg_mismatch | `(*(void ( **)(gbActorDef *, char *))(*(_DWORD *)&v7->pBody->gbRefObject + 60))(v7->pBody, m_szTexture)` |
| `ArcLocaleRole::HandleKeyInput` | inline | `ArcLocaleRole` | 24 | self_arg_mismatch | `(*(int ( **)(ArcLocaleRole *, int, int *, _DWORD))(*(_DWORD *)&this->active + 24))( this, 1001, &byte_A00604, 0)` |
| `ArcLocaleRole::Destroy` | inline | `float` | 20 | self_arg_mismatch | `(*(void ( **)(float, int))(*(_DWORD *)LODWORD(rotate) + 20))(_pal3_coerce_f32(LODWORD(rotate)), 1)` |
| `CCBCamControl::SwitchEditorCamPos` | inline | `gbGeomNode` | 20 | self_arg_mismatch | `(*(int ( **)(gbGeomNode *))(*(_DWORD *)&this->m_pPointer->gbChain1DNode + 20))(this->m_pPointer)` |
| `CCBControlWindow::Create` | inline | `UIWnd` | 28 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, tagRECT *, CCBControlWindow *, int, _DWORD))(*(_DWORD *)v7 + 28))( v7, nCtrlID, rc, this, nDataIdx, 0)` |
| `CCBControlWindow::OnMessage` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, CCBControlWindow *))(*(_DWORD *)&this->m_pBack->UIWnd + 16))( this->m_pBack, 161, pRect, this)` |
| `CCBControlWindow::OnMessage` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIButton *, int, int *, CCBControlWindow *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)&(*p_m_pButtonSkill)->UIWnd + 28))( *p_m_pButtonSkill, *v10, pRect, this, 0, 0, 0)` |
| `CCBControlWindow::Update` | inline | `UIButton` | 20 | self_arg_mismatch | `(*(int ( **)(UIButton *, int))(*(_DWORD *)&m_pButtonSkill->UIWnd + 20))(m_pButtonSkill, 1)` |
| `CCBControlWindow::Update` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBFiveNimbusWindow::Destroy` | inline | `UIButtonEX` | 20 | self_arg_mismatch | `(*(void ( **)(UIButtonEX *, int))(*(_DWORD *)&(*v2)->UIWnd + 20))(*v2, 1)` |
| `CCBFiveNimbusWindow::Destroy` | inline | `float` | 20 | self_arg_mismatch | `(*(void ( **)(float, int))(*(_DWORD *)LODWORD(fWaitTime) + 20))(_pal3_coerce_f32(LODWORD(fWaitTime)), 1)` |
| `CCBFiveNimbusWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBItemWindow::CCBItemWindow_Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&(*p_m_pDescription)->UIWnd + 20))(*p_m_pDescription, 1)` |
| `CCBItemWindow::CCBItemWindow_Destroy` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonTreasure->UIWnd + 20))(m_pButtonTreasure, 1)` |
| `CCBItemWindow::CCBItemWindow_Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBItemWindow::Create` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, CCBItemWindow *))(*(_DWORD *)&(*p_m_pBack)->UIWnd + 16))( *p_m_pBack, 232, pRect, this)` |
| `CCBItemWindow::Create` | inline | `UIPushButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBItemWindow *, int, _DWORD))(*(_DWORD *)&(*p_m_pButtonAttack)->UIWnd + 28))( *p_m_pButtonAttack, 214, pRect, this, g_nUnkDataTable[22], ` |
| `CCBItemWindow::Create` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, int, int *, CCBItemWindow *, int, _DWORD))(*(_DWORD *)*p_m_nActivePage + 28))( *p_m_nActivePage, 216, pRect, this, g_nUnkDataTable[24], 0)` |
| `CCBItemWindow::Create` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBItemWindow *))(*(_DWORD *)&(*p_m_pDescription)->UIWnd + 16))( *p_m_pDescription, g_nPropIDs_208[i], pRect, this)` |
| `CCBItemWindow::Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBItemWindow::Destroy` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonAttack->UIWnd + 20))(m_pButtonAttack, 1)` |
| `CCBItemWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBMagicWindow::CreateButton` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBMagicWindow *))(*(_DWORD *)&(*p_m_pBack)->UIWnd + 16))( *p_m_pBack, 272, ppButton, this)` |
| `CCBMagicWindow::CreateButton` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, int, int *, CCBMagicWindow *))(*(_DWORD *)&(*v8)->UIWnd + 16))( *v8, g_nPropIDs_241[8], ppButton, this)` |
| `CCBMagicWindow::CreateButton` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int, int *, CCBMagicWindow *, void *, _DWORD))(*(_DWORD *)&(*m_pMagicList)->UIWnd + 28))( *m_pMagicList, g_nPropIDs_241[5], ppButton, this, &unk_5DF6F4, ` |
| `CCBMagicWindow::CreateButton` | inline | `UIPushButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBMagicWindow *, void *, _DWORD))(*(_DWORD *)&(*v22)->UIWnd + 28))( *v22, g_nPropIDs_241[6], ppButton, this, &unk_5DF6D0, 0)` |
| `CCBMagicWindow::Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBMagicWindow::Destroy` | inline | `UIListBox` | 20 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int))(*(_DWORD *)&v4->UIWnd + 20))(v4, 1)` |
| `CCBMagicWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v5 + 20))(v5, 1)` |
| `CCBMagicWindow::Destroy` | inline | `unsigned int` | 20 | non_class_hint | `(*(void ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBMagicWindow::Destroy` | inline | `LONG` | 20 | non_class_hint | `(*(void ( **)(LONG, int))(*(_DWORD *)left + 20))(left, 1)` |
| `CCBParabolaWindow::CCBParabolaWindow` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, CCBParabolaWindow **, CCBParabolaWindow *))(*(_DWORD *)&(*p_m_wndcolor)->UIWnd + 16))( *p_m_wndcolor, 240, thisa, this)` |
| `CCBParabolaWindow::~CCBParabolaWindow` | inline | `unsigned int` | 20 | non_class_hint | `(*(void (**)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBParabolaWindow::Destroy` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v2 + 4))(v2)` |
| `CCBParabolaWindow::Destroy_c880` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)*p_right + 20))(*p_right, 1)` |
| `CCBParabolaWindow::Destroy_c880` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBParabolaWindow::Destroy_c880` | inline | `UIListBox` | 20 | self_arg_mismatch | `(*(int ( **)(UIListBox *, int))(*(_DWORD *)&m_pItemList->UIWnd + 20))(m_pItemList, 1)` |
| `CCBParabolaWindow::Destroy_c880` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBParabolaWindow::Destroy_c880` | inline | `unsigned int` | 20 | non_class_hint | `(*(int ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBParabolaWindow::Destroy_c880` | inline | `gbTexture` | 20 | self_arg_mismatch | `(*(int ( **)(gbTexture *, int))(*(_DWORD *)&m_pbktex->gbRefObject + 20))(m_pbktex, 1)` |
| `CCBProtectWindow::Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBProtectWindow::Destroy` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&(*p_m_pWHFace)->UIWnd + 20))(*p_m_pWHFace, 1)` |
| `CCBProtectWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v5 + 20))(v5, 1)` |
| `CCBProtectWindow::Destroy` | inline | `UIButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIButton *, int))(*(_DWORD *)&(*v6)->UIWnd + 20))(*v6, 1)` |
| `CCBResultWindow::Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBRoleState::UpdatePanel` | inline | `_DWORD` | 112 | self_arg_mismatch | `(***(void ( ****)(_DWORD))(*(_DWORD *)(this->m_nStepSize + 1116) + 112))(0)` |
| `CCBRoleState::UpdatePanel` | inline | `int` | 112 | self_arg_mismatch | `(***(void ( ****)(int))(*(_DWORD *)(this->m_nStepSize + 1116) + 112))(1)` |
| `CCBRoleState::SetupCombatLayout` | vptr_read | `_DWORD` | 0 | self_arg_mismatch | `(***(void ( ****)(_DWORD, int))(*(_DWORD *)&this->m_pObjMsgBuffer[104] + v3))( *(_DWORD *)(*(_DWORD *)&this->m_pObjMsgBuffer[104] + v3), 1)` |
| `CCBRoleState::Init` | vftable_local | `_DWORD` | 1068 | self_arg_mismatch | `(***(void ( ****)(_DWORD, int))(v3 + 1068))(*(_DWORD *)(v3 + 1068), 1)` |
| `CCBSkillWindow::Create` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*p_m_pBack)->UIWnd + 16))( *p_m_pBack, 513, pRect, this)` |
| `CCBSkillWindow::Create` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*p_right)->UIWnd + 16))( *p_right, 528, pRect, this)` |
| `CCBSkillWindow::Create` | inline | `UIListBox` | 16 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*m_pSkillList)->UIWnd + 16))( *m_pSkillList, 547, pRect, this)` |
| `CCBSkillWindow::Create` | inline | `gbTexture` | 16 | self_arg_mismatch | `(*(void ( **)(gbTexture *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*p_m_pbktex)->gbRefObject + 16))( *p_m_pbktex, 544, pRect, this)` |
| `CCBSkillWindow::Create` | inline | `unsigned int` | 16 | non_class_hint | `(*(void ( **)(unsigned int, int, int *, CCBSkillWindow *))(*(_DWORD *)p_m_fontcolor->Color + 16))( p_m_fontcolor->Color, 517, pRect, this)` |
| `CCBSkillWindow::Create` | inline | `LONG` | 16 | non_class_hint | `(*(void ( **)(LONG, int, int *, CCBSkillWindow *))(*(_DWORD *)p_m_rect->left + 16))( p_m_rect->left, 529, pRect, this)` |
| `CCBStage::GetReadyCount` | inline | `_DWORD` | 24 | non_class_hint | `(*(void ( **)(_DWORD))(*(_DWORD *)*p_m_nActiveRoleIndex + 24))(*p_m_nActiveRoleIndex)` |
| `CCBStage::EditorUpdate` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)(LODWORD(v3->m_DefaultUVSet[3].eu) + 16) + 16))( LODWORD(v3->m_DefaultUVSet[3].eu) + 16, 0)` |
| `CCBStage::ProcShowFiveLineup` | inline | `_DWORD` | 1080 | self_arg_mismatch | `(***(void ( ****)(_DWORD, int))(*(_DWORD *)(HIDWORD(v10) + 4) + 1080))( *(_DWORD *)(*(_DWORD *)(HIDWORD(v10) + 4) + 1080), 1)` |
| `CCBStage::IsDoTask` | inline | `unsigned int` | 16 | non_class_hint | `(*(void ( **)(unsigned int, _DWORD))(*(_DWORD *)inited[1].dwMagicID[1][3] + 16))( inited[1].dwMagicID[1][3], 0)` |
| `CCBStage::SetParam` | inline | `gbChain1DNode` | 24 | no_vtables_declaration | `(*(void ( **)(gbChain1DNode *, _DWORD))(*(_DWORD *)this->m_nTodo_124->children.m_Tail + 24))( this->m_nTodo_124->children.m_Tail, 0)` |
| `CCBStage::ProcessSlotAction` | inline | `gbChain1DNode` | 24 | no_vtables_declaration | `(*(void ( **)(gbChain1DNode *, _DWORD))(*(_DWORD *)this->m_nTodo_124->children.m_Tail + 24))( this->m_nTodo_124->children.m_Tail, 0)` |
| `CCBStage::OnPhysicalHit` | inline | `gbChain1DNode` | 24 | no_vtables_declaration | `(*(void ( **)(gbChain1DNode *, _DWORD))(*(_DWORD *)this->m_nTodo_124->children.m_Tail + 24))( this->m_nTodo_124->children.m_Tail, 0)` |
| `CCBStageCam::UpdateTransition` | inline | `int` | 56 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v8 + 56))(v8, v5)` |
| `CCBStageScene::SetBattleFieldAttr` | inline | `gbGeomNode` | 20 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *))(*(_DWORD *)&m_pPointer->gbChain1DNode + 20))(m_pPointer)` |
| `CCBStageScene::GetBattleFieldSubdueAttr` | inline | `gbGeomNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 16))(m_pGeomNode, 0)` |
| `CCBStageScene::GetBattleFieldSubdueAttr` | inline | `gbVisNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&m_pLights->gbChain1DNode + 16))(m_pLights, 0)` |
| `CCBSystem::ProcFling` | inline | `CCBUI` | 12 | self_arg_mismatch | `(*(void ( **)(CCBUI *))(*(_DWORD *)&m_pUI->UIWnd + 12))(m_pUI)` |
| `CCBSystem::ProcFling` | inline | `CCBUI` | 20 | self_arg_mismatch | `(*(void ( **)(CCBUI *, int))(*(_DWORD *)&v11->UIWnd + 20))(v11, 1)` |
| `CCBUI::_nearby_4ea4a0` | inline | `int` | 40 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v6 + 40))(v6, v4)` |
| `CCBUI::~CCBUI` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void (**)(UIStatic *, int, int *, CCBUI *))(*(_DWORD *)&v3->UIWnd + 16))(v3, 1, &v8, this)` |
| `CCBUI::~CCBUI` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBUI *))(*(_DWORD *)&v7->UIWnd + 16))(v7, *v4, &v8, this)` |
| `CCBUI::Reset` | inline | `UIProgressBar` | 16 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int, int *, CCBUI *))(*(_DWORD *)&v8->UIWnd + 16))(v8, 784, &v10, this)` |
| `CCBUI::CreateItemWindow` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBUI *))(*(_DWORD *)&v4->UIWnd + 16))(v4, 531, &v19, this)` |
| `CCBUI::CreateImbibeNimbus` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int, CCBUI *))(*(_DWORD *)&this->m_pAttackSequenBack->UIWnd + 16))( this->m_pAttackSequenBack, 256, nCount, this)` |
| `CCBUI::WriteNimbusToPlayerMgr` | inline | `NameSys` | 28 | self_arg_mismatch | `(*(void ( **)(NameSys *, int, int, CCBUI *, int, int, _DWORD))(*(_DWORD *)Sys->m_Flag + 28))( Sys, v7, v8, this, v9, 1, 0)` |
| `CCBUI::CreateButton` | inline | `unsigned int` | 16 | non_class_hint | `(*(void ( **)(unsigned int, int, int, UIWnd *))(*(_DWORD *)v9[1].m_fontcolor.Color + 16))( v9[1].m_fontcolor.Color, 131, parent, v9)` |
| `CCBUI::CreateButton` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int, int, UIWnd *, _DWORD, int, _DWORD))(*(_DWORD *)&(*p_m_id)->UIWnd + 28))( *p_m_id, *v12, parent, v9, 0, 1, 0)` |
| `CCBUI::LineMove` | inline | `LONG` | 28 | non_class_hint | `(*(int ( **)(LONG, POINT *, int, CCBUI *, int, _DWORD))(*(_DWORD *)v5 + 28))( v5, pEnd, v10, this, v11, 0)` |
| `CCBUI::AddTask` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, tagUITask *, CCBUI *))(*(_DWORD *)&this->m_pAttackSequenBack->UIWnd + 16))( this->m_pAttackSequenBack, 150, pTask, this)` |
| `CCBUI::AddTask` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int, tagUITask *, CCBUI *, _DWORD, int, _DWORD))(*(_DWORD *)&(*p_pPanel)->UIWnd + 28))( *p_pPanel, *v6, pTask, this, 0, 1, 0)` |
| `CCBUI::InitSkillUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(int ( **)(_BYTE *, char *, int *, CCBUI *))(v3 + 16))( &this[1].m_Task[15].bValid, &g_PlayerAttBuffer._todo_074[140], &v52, this)` |
| `CCBUI::InitSkillUI` | inline | `UIPushButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, const char *, _DWORD *, CCBUI *, char *, int))(*(_DWORD *)&v17->UIWnd + 28))( v17, *v16, v71, this, aSubgameApprais_3, v15)` |
| `CEffAction::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffAction` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffAction *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*(_DWORD *)v4 + v6), *(_DWORD *)(*(_DWORD *)v4 + v6 + ` |
| `CEffAudio::UpdateInternal` | inline | `CTaskTpl_tagEffTaskParam_CEffQuake` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffQuake *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CEffCustomShape::_nearby_4cfe20` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, _DWORD))(*(_DWORD *)v7 + 24))(v7, 0)` |
| `CEffCustomShape::_nearby_4cffb0` | inline | `CTaskTpl_tagEffTaskParam_CEffCustomShape` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffCustomShape *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v3->_tail_000 + 4))( v3, *(_DWORD *)(*v5 + v7), *(_DWORD *)(*v5 + v7 + 4), 0)` |
| `CEffCustomShape::_nearby_4cffb0` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v17 + 20))(v17)` |
| `CEffCylinder::CreateTask` | inline | `CTaskTpl_tagEffTaskParam_CEffCylinder` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffCylinder *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7 ` |
| `CEffGrid::slot_5` | inline | `CTaskTpl_tagEffTaskParam_CEffGrid` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffGrid *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v11 + v13), *(_DWORD *)(*(_DWORD *)v11 + v13 ` |
| `CEffMeteor::CreateTask` | inline | `CTaskTpl_tagEffTaskParam_CEffMeteor` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffMeteor *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7 + ` |
| `CEffMgr::ReleaseAllRefs` | inline | `_DWORD` | 12 | non_class_hint | `(*(int ( **)(_DWORD))(*(_DWORD *)*v4 + 12))(*v4)` |
| `CEffMgr::SetEffectsTimeScale` | inline | `_DWORD` | 44 | non_class_hint | `(*(int ( **)(_DWORD, int))(*(_DWORD *)*v2 + 44))(*v2, nVal)` |
| `CEffMgr::ReleaseCompletedEffects` | inline | `_DWORD` | 12 | non_class_hint | `(*(void ( **)(_DWORD))(*(_DWORD *)*v3 + 12))(*v3)` |
| `CEffMgr::ReleaseCompletedEffects` | inline | `_DWORD` | 32 | non_class_hint | `(*(unsigned __int8 ( **)(_DWORD))(*(_DWORD *)*v3 + 32))(*v3)` |
| `CEffModel::RenderScenePass` | inline | `gbGeomNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 16))(m_pGeomNode, 0)` |
| `CEffQuad::sub_4D17D0` | inline | `CTaskTpl_tagEffTaskParam_CEffQuad` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffQuad *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v19 + v20), *(_DWORD *)(*(_DWORD *)v19 + v20 ` |
| `CEffSParticle::Create` | inline | `CTaskTpl_tagEffTaskParam_CEffSParticle` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffSParticle *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CEffShock::sub_4D3DC0` | inline | `CTaskTpl_tagEffTaskParam_CEffShock` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffShock *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v5), *(_DWORD *)(*v4 + v5 + 4), 0)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 84 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, _DWORD *, int))(*(_DWORD *)gfxMgr->_tail_000 + 84))(gfxMgr, v6, 1)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 88 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `CEffectSystem::IsVisible` | inline | `_DWORD` | 152 | non_class_hint | `(*(int ( **)(_DWORD, _DWORD, float *))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 152))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, &this[2].m_DefaultUVSet[5].ev)` |
| `CEffectSystem::IsVisible` | inline | `float` | 12 | non_class_hint | `(*(int ( **)(float *, int, int, int))(*(_DWORD *)p_eu + 12))(p_eu, 256, 256, v7)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 92 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, float *))(*(_DWORD *)gfxMgr->_tail_000 + 92))(gfxMgr, p_eu)` |
| `CEffectSystem::IsVisible` | inline | `_DWORD` | 172 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 3, -16777216, 10653` |
| `CEffectSystem::IsVisible` | inline | `_DWORD` | 148 | non_class_hint | `(*(int ( **)(_DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 148))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, LODWORD(this[2].m_DefaultUVSet[5].ev))` |
| `CEffectSystem::HandleViewMove` | inline | `gbGfxManager` | 92 | slot_out_of_range | `(*(void ( **)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 92))(gfxMgr, 96 * v4 + v2 + 60)` |
| `CEffectSystem::HandleViewMove` | inline | `_DWORD` | 172 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 3, -16777216, 10653` |
| `CEffectSystem::Update` | inline | `_DWORD` | 148 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 148))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, LODWORD(this[2].m_DefaultUVSet[5].ev))` |
| `CEffectSystem::Update` | inline | `_DWORD` | 172 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 3, -16777216, 10653` |
| `CEffgbParticle::ProcCommonTask` | inline | `CTaskTpl_tagEffTaskParam_CEffgbParticle` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffgbParticle *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*v7 + v9), *(_DWORD *)(*v7 + v9 + 4), 0)` |
| `CScreenMode::InitEquipScreen` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, CScreenMode *))(*(_DWORD *)&this->m_FrameB.UIWnd + 16))( &this->m_FrameB, 1025, &v23, this)` |
| `CScreenMode::InitEquipScreen` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CScreenMode *))(*(_DWORD *)&p_m_StaticArray->UIWnd + 16))( p_m_StaticArray, 1025, &v23, this)` |
| `CScreenMode::InitSceneAudio` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v3 + 24))(v3, 1000, 0, 0)` |
| `CScreenMode::IsSceneReady` | inline | `int` | 84 | self_arg_mismatch | `(*(int ( **)(int *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 84))(v6, 0)` |
| `CScreenMode::IsSceneReady` | inline | `gbGfxManager` | 88 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `CScreenMode::IsSceneReady` | inline | `_DWORD` | 68 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 68))( LODWORD(v3[1].InvViewMatrix.xy), 0, 0, 0, 0)` |
| `CScreenMode::PlayVideo` | inline | `_DWORD` | 172 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 1, -16777216, 10653` |
| `CScreenMode::PlayVideo` | inline | `_DWORD` | 68 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 68))( LODWORD(v3[1].InvViewMatrix.xy), 0, 0, 0, 0)` |
| `CUtil::_CUtil_31f0` | inline | `char` | 20 | non_class_hint | `(*(void ( **)(char *, int))(*(_DWORD *)m_pBattleSystem + 20))(m_pBattleSystem, 1)` |
| `CUtil::_CUtil_31f0` | inline | `PropUI` | 20 | self_arg_mismatch | `(*(void ( **)(PropUI *, int))(*(_DWORD *)&m_pPropUI->UIWnd + 20))(m_pPropUI, 1)` |
| `CUtil::RenderFrame` | inline | `char` | 4 | non_class_hint | `(*(int ( **)(char *))(*(_DWORD *)this->m_pBattleSystem + 4))(this->m_pBattleSystem)` |
| `CUtil::RenderFrame` | inline | `PropUI` | 4 | self_arg_mismatch | `(*(int ( **)(PropUI *))(*(_DWORD *)&this->m_pPropUI->UIWnd + 4))(this->m_pPropUI)` |
| `CUtil::RenderFrameY` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, PalScript *, int))(*(_DWORD *)this->m_pBattleSystem + 8))( this->m_pBattleSystem, fTime, nVal)` |
| `CUtil::RenderFrameY` | inline | `PropUI` | 8 | self_arg_mismatch | `(*(void ( **)(PropUI *, PalScript *, int))(*(_DWORD *)&this->m_pPropUI->UIWnd + 8))( this->m_pPropUI, fTime, nVal)` |
| `CUtil::DispatchCommand` | inline | `char` | 24 | non_class_hint | `(*(int ( **)(char *, int, int, _DWORD))(*(_DWORD *)m_pBattleSystem + 24))( m_pBattleSystem, 1000, 1, 0)` |
| `EquipUI::HandleInput` | vftable_local | `EquipUI` | 24 | self_arg_mismatch | `(*(int ( **)(EquipUI *, int, _DWORD, _DWORD))(v5 + 24))( this, 1001, *(&dword_56E148 + PrevSlot), 0)` |
| `EquipUI::HandleInput` | inline | `EquipUI` | 24 | self_arg_mismatch | `(*(int ( **)(EquipUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1010, 0, 0)` |
| `EquipUI::Init` | inline | `st_Manager` | 16 | self_arg_mismatch | `(*(void ( **)(st_Manager *, int, int *, EquipUI *))(*(_DWORD *)&this->m_EquipData.m_Type + 16))( &this->m_EquipData, 161, &v39, this)` |
| `EquipUI::Init` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void ( **)(_BYTE *, int, int *, EquipUI *))(v6 + 16))( &this->m_EquipData.m_Dicker + 151, 161, &v39, this)` |
| `EquipUI::Init` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, _DWORD *, EquipUI *))(*(_DWORD *)&p_m_childs->UIWnd + 16))( p_m_childs, 161, v43, this)` |
| `LineupComp::ShowById` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, _DWORD, _BYTE *, LineupComp *, char *, int))(*(_DWORD *)v11 + 28))( v11, *ida, v15, this, v9, v10)` |
| `LineupUI::OnMessage` | inline | `LineupUI` | 24 | self_arg_mismatch | `(*(void ( **)(LineupUI *, int, int, int))(*(_DWORD *)&this->UIWnd + 24))( this, 1007, 773, this->m_TimeMoney.m_bfocus)` |
| `LineupUI::OnMessage` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this->m_CtrlPlank[11].m_Dw.m_bvisible + 24))( this->m_CtrlPlank[11].m_Dw.m_bvisible, 0)` |
| `LineupUI::CreatePreviewScene` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int *, int *, LineupUI *))(*(_DWORD *)&this->m_Frame.UIWnd + 16))( &this->m_Frame, &byte_1234567, &v59, this)` |
| `LineupUI::CreatePreviewScene` | vftable_local | `char` | 16 | non_class_hint | `(*(int ( **)(char *, int *, char *, LineupUI *))(v12 + 16))( &this->m_CtrlPlank[11].m_Btn[172], &byte_A00001, &this->m_CtrlPlank[11].m_Btn[156], this)` |
| `LineupUI::CreatePreviewScene` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int *, StateUI **, LineupUI *))(*(_DWORD *)&v21->UIWnd + 16))( v21, &byte_A00001, v20, this)` |
| `LineupUI::RebuildNavPage` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Magic.m_caption[44] + 28))( &byte_A00105, &this->stp_Effect.m_childs.m_nSize, this, aUiGamemainuiCo` |
| `LineupUI::RebuildNavPage` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, LineupUI *))(v19 + 16))(&this->stp_Exit.m_caption[44], 161, v46, this)` |
| `LineupUI::RebuildNavPage` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_BattleArray.m_caption[44] + 28))( &this->stp_BattleArray.m_caption[44], &byte_A00108, &this` |
| `LineupUI::RebuildNavPage` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, int *, LineupUI *, char *, int, int))(v33 + 28))( &this->stp_System.m_caption[44], &byte_A00110, &this->stp_Effect.m_childs.m_nSize, this, aUiGamemainu` |
| `LineupUI::RebuildExitPage` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, int *, LineupUI *, char *, int, gbTexture *))(*(_DWORD *)&this->stp_Magic.m_caption[60] + 28))( &byte_A00105, &this->stp_Effect.m_benable, this, aUiGamemainuiC` |
| `LineupUI::RebuildExitPage` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, LineupUI *))(v13 + 16))(&this->stp_Exit.m_caption[60], 161, v47, this)` |
| `LineupUI::RebuildExitPage` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_State.m_caption[60] + 28))( &this->stp_State.m_caption[60], &byte_A00104, &this->stp_Effect` |
| `LineupUI::RebuildExitPage` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, int *, LineupUI *, char *, int, int))(v34 + 28))( &this->stp_System.m_caption[60], &byte_A00110, &this->stp_Effect.m_benable, this, aUiGamemainuiCo_13,` |
| `LineupUI::RebuildCaptionPage` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, LineupUI *))(v2 + 16))(&this->m_OutFrameL.m_text[12], 161, v43, this)` |
| `LineupUI::RebuildCaptionPage` | inline | `UIStatic` | 28 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int *, UIStatic *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_BarR.UIWnd + 28))( &this->stp_BarR, &byte_A00102, &this->m_GameMoney, this, aUiGam` |
| `LineupUI::RebuildCaptionPage` | inline | `_BYTE` | 28 | non_class_hint | `(*(void ( **)(_BYTE *, int *, UIStatic *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Equip.m_mouseoff + 28))( &this->stp_Equip.m_mouseoff, &byte_A00105, &this->m_GameMone` |
| `LineupUI::RebuildCaptionPage` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, UIStatic *, LineupUI *, char *, int, unsigned int))(*(_DWORD *)&this->stp_Magic.m_mouseoff + 28))( &byte_A00104, &this->m_GameMoney, this, aUiGamemainuiCo_27, ` |
| `LineupUI::RebuildCaptionPage` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void ( **)(_BYTE *, int *, UIStatic *, LineupUI *, char *, int, unsigned int))(v33 + 28))( &this->stp_Exit.m_mouseoff, &byte_A00110, &this->m_GameMoney, this, aUiGamemainuiCo_13` |
| `LineupUI::RebuildFontPage` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, LineupUI *))(v8 + 16))(&this->stp_Exit.m_caption[52], 161, v42, this)` |
| `LineupUI::RebuildFontPage` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Magic.m_caption[52] + 28))( &byte_A00105, &this->stp_Effect.m_bcreateok, this, aUiGamemainuiCo_28, ` |
| `LineupUI::RebuildFontPage` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_BattleArray.m_caption[52] + 28))( &this->stp_BattleArray.m_caption[52], &byte_A00108, &this` |
| `LineupUI::RebuildFontPage` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, int *, LineupUI *, char *, int, Parent_Data *))(v29 + 28))( &this->stp_System.m_caption[52], &byte_A00110, &this->stp_Effect.m_bcreateok, this, aUiGame` |
| `LineupUI::RebuildMainPage` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Magic.m_caption[44] + 28))( &byte_A00105, &this->stp_Effect.m_childs.m_nSize, this, aUiGamemainuiCo` |
| `LineupUI::RebuildMainPage` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, int *, LineupUI *, char *, int, unsigned int))(*(_DWORD *)&this->stp_BattleArray.m_caption[44] + 28))( &this->stp_BattleArray.m_caption[44], &byte_A001` |
| `LineupUI::RebuildMainPage` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, LineupUI *))(v30 + 16))(&this->stp_Exit.m_caption[44], 161, v43, this)` |
| `LineupUI::RebuildMainPage` | vftable_local | `char` | 28 | non_class_hint | `(*(int ( **)(char *, int *, int *, LineupUI *, char *, int, int))(v38 + 28))( &this->stp_System.m_caption[44], &byte_A00110, &this->stp_Effect.m_childs.m_nSize, this, aUiGamemainui` |
| `MainEquipUI::InitMainEquipUI` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, int, _DWORD *, MainEquipUI *))(*(_DWORD *)&v29->UIWnd + 16))(v29, 4371, a2, this)` |
| `MainEquipUI::InitMainEquipUI` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, int *, MainEquipUI *, _DWORD, int, int))(v32 + 28))( &this->me_Role[2].m_EquipAdorn1.m_caption[20], 4359, &p_DWORD, this, 0, 1, v30)` |
| `MainEquipUI::ShowWithCursor` | inline | `MainEquipUI` | 24 | self_arg_mismatch | `(*(void ( **)(MainEquipUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `MainEquipUI::CreateFromData` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int *, int *, MainEquipUI *))(v11 + 16))( &this->me_Role[4].m_EquipHat.m_caption[16], &byte_ABAB09, &v54, this)` |
| `MainEquipUI::CreateFromData` | inline | `char` | 28 | non_class_hint | `(*(int ( **)(char *, int *, int *, MainEquipUI *, _DWORD, int, int))(*(_DWORD *)&this->m_ClothName.m_text[12] + 28))( &this->m_ClothName.m_text[12], &byte_A00417, &p_DWORD, this, 0` |
| `MainEquipUI::CreateFromData` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, MainEquipUI *))(*(_DWORD *)&v25->UIWnd + 16))( v25, 161, &v50, this)` |
| `MainEquipUI::CreateFromData` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(int ( **)(_BYTE *, int *, _DWORD *, MainEquipUI *, char *, int, int))(v33 + 28))( &this->m_Ctrlbtn[0].m_bBigFont, &byte_A00429, v43, this, aUiGamemainuiCo_46, 1, v34)` |
| `MainEquipUI::CreateListPanel` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, int *, MainEquipUI *))(v7 + 16))(&this->m_TopFrame.m_text[12], 161, &v37, this)` |
| `MainEquipUI::CreateListPanel` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, _DWORD, int *, MainEquipUI *))(*(_DWORD *)&this->me_Role[2].m_AttFramePose.m_text[4892 * this->i] + 16))( &this->me_Role[2].m_AttFramePose.m_text[4892 * this-` |
| `MainEquipUI::HandleMessage` | inline | `MainEquipUI` | 24 | self_arg_mismatch | `(*(int ( **)(MainEquipUI *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1000, 1, 0)` |
| `MainEquipUI::HandleMessage` | inline | `unsigned int` | 24 | non_class_hint | `(*(int ( **)(unsigned int, int, _DWORD, _DWORD))(*(_DWORD *)m_id + 24))(m_id, 1000, 0, 0)` |
| `MainEquipUI::HandleMessage` | inline | `LONG` | 24 | non_class_hint | `(*(int ( **)(LONG, int, _DWORD, _DWORD))(*(_DWORD *)left + 24))(left, 1000, 0, 0)` |
| `MainEquipUI::HandleMessage` | inline | `int` | 24 | self_arg_mismatch | `(*(int ( **)(int, _DWORD, _DWORD))(*(_DWORD *)bottom + 24))(1000, 0, 0)` |
| `MainPropUI::HandleKeyInput` | vftable_local | `MainPropUI` | 24 | self_arg_mismatch | `(*(int ( **)(MainPropUI *, int, _DWORD, _DWORD))(v4 + 24))( this, 1001, *(&dword_56D5F0 + NextValid), 0)` |
| `MainPropUI::HandleKeyInput` | inline | `MainPropUI` | 24 | self_arg_mismatch | `(*(void ( **)(MainPropUI *, int, int *, _DWORD))(*(_DWORD *)&this->UIWnd + 24))( this, 1001, &byte_A00323, 0)` |
| `MatrixStack::BeginScene` | inline | `MatrixStack` | 16 | no_vtables_declaration | `(*(void ( **)(MatrixStack *, _DWORD))(*(_DWORD *)v4 + 16))(v4, 0)` |
| `MatrixStack::BeginScene` | inline | `MatrixStack` | 16 | self_arg_mismatch | `(*(void ( **)(MatrixStack *, _DWORD))(*(_DWORD *)&this[834] + 16))(this + 834, 0)` |
| `MiniGame3::Render` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)v6 + 16))(v6, 0)` |
| `Object3D::CaculateRelative` | inline | `gbGeomNode` | 20 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *))(*(_DWORD *)&this->m_pol->gbChain1DNode + 20))(this->m_pol)` |
| `Object3D::CaculateRelative` | inline | `gbGeomNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&this->m_subObj->gbChain1DNode + 24))( this->m_subObj, 0)` |
| `PAL3::ClearAdditiveEffects` | inline | `gbRenderEffect` | 8 | self_arg_mismatch | `(*(void ( **)(gbRenderEffect *))(*(_DWORD *)&m_pAdditiveEffect->gbRefObject + 8))(m_pAdditiveEffect)` |
| `PAL3::ClearAdditiveEffects` | inline | `gbTexture` | 8 | self_arg_mismatch | `(*(void ( **)(gbTexture *))(*(_DWORD *)&m_pScnFrameTex->gbRefObject + 8))(this->m_pScnFrameTex)` |
| `PAL_GDB::InitSkillDisplay` | vftable_local | `char` | 16 | non_class_hint | `(*(int ( **)(char *, ARC_PlayerAtt *, int *, PAL_GDB *))(v3 + 16))( (char *)&this->m_RoleData[1].Remark.skillCount + 286, &g_PlayerAttBuffer, &v35, this)` |
| `PAL_GDB::InitSkillDisplay` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, char *, int *, PAL_GDB *, char *, _DWORD, int))(v26 + 28))( (char *)&this->m_RoleData[0].Remark.skillCount + 186, (char *)&g_PlayerAttBuffer.id + 1, &v43, thi` |
| `PropUI::InitListUI` | inline | `PropUI` | 24 | self_arg_mismatch | `(*(void ( **)(PropUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `RenderTarget::RenderToTexture` | inline | `gbGfxManager` | 60 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 60))(gfxMgr)` |
| `RenderTarget::RenderToTexture` | inline | `float` | 368 | self_arg_mismatch | `(*(void ( **)(float, _DWORD))(*(_DWORD *)LODWORD(xy) + 368))(_pal3_coerce_f32(LODWORD(xy)), 0)` |
| `RenderTarget::RenderToTexture` | inline | `float` | 356 | self_arg_mismatch | `(*(void ( **)(float, int))(*(_DWORD *)LODWORD(xy) + 356))(_pal3_coerce_f32(LODWORD(xy)), 322)` |
| `RenderTarget::RenderToTexture` | inline | `float` | 228 | self_arg_mismatch | `(*(void ( **)(float, int, int))(*(_DWORD *)LODWORD(xy) + 228))(_pal3_coerce_f32(LODWORD(xy)), 7, 1)` |
| `RenderTarget::RenderToTexture` | inline | `float` | 268 | self_arg_mismatch | `(*(void ( **)(float, _DWORD, int, int))(*(_DWORD *)LODWORD(xy) + 268))(_pal3_coerce_f32(LODWORD(xy)), 0, 1, 4)` |
| `RenderTarget::RenderToTexture` | inline | `float` | 276 | self_arg_mismatch | `(*(void ( **)(float, _DWORD, int, int))(*(_DWORD *)LODWORD(xy) + 276))(_pal3_coerce_f32(LODWORD(xy)), 0, 6, 2)` |
| `RenderTarget::RenderToTexture` | vftable_local | `float` | 260 | self_arg_mismatch | `(*(void ( **)(float, _DWORD, int))(v8 + 260))(_pal3_coerce_f32(LODWORD(xy)), 0, v33)` |
| `RenderTarget::RenderToTexture` | inline | `float` | 332 | self_arg_mismatch | `(*(void ( **)(float, int, int, float *, int))(*(_DWORD *)LODWORD(xy) + 332))( _pal3_coerce_f32(LODWORD(xy)), 6, 2, v90, 24)` |
| `RenderTarget::UpdateParticleEffect` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)this->m_nDefaultH + 20))(this->m_nDefaultH)` |
| `RenderTarget::Stop` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this->m_nDefaultH + 16))(this->m_nDefaultH, 0)` |
| `RenderTarget::Create` | inline | `gbGfxManager` | 84 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, int *, int))(*(_DWORD *)gfxMgr->_tail_000 + 84))(gfxMgr, &v2, 1)` |
| `RenderTarget::Create` | inline | `gbGfxManager` | 88 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 92 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, gbTexture_D3D **))(*(_DWORD *)gfxMgr->_tail_000 + 92))( gfxMgr, &this->m_ScreenPlane)` |
| `RenderTarget::OnResetDevice` | inline | `_DWORD` | 172 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 3, -16777216, 10653` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 48 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 48))(gfxMgr)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 52 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 52))(gfxMgr)` |
| `RenderTarget::RenderToScreen` | inline | `gbGfxManager` | 92 | slot_out_of_range | `(*(void ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 92))(gfxMgr, 0)` |
| `RenderTarget::RenderToScreen` | inline | `int` | 72 | non_class_hint | `(*(int ( **)(int, _DWORD, int *))(*(_DWORD *)result + 72))(result, 0, &v5)` |
| `RenderTarget::RenderToScreen` | inline | `int` | 48 | non_class_hint | `(*(void ( **)(int, _BYTE *))(*(_DWORD *)v5 + 48))(v5, v8)` |
| `RenderTarget::RenderToScreen` | inline | `_DWORD` | 136 | non_class_hint | `(*(int ( **)(_DWORD, int, _DWORD *, int, _DWORD *, _DWORD))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 136))( LODWORD(v3[1].InvViewMatrix.xy), v5, v7, v4, v6, 0)` |
| `RenderTarget2::Init` | inline | `float` | 28 | self_arg_mismatch | `(*(void ( **)(float, _DWORD *))(*(_DWORD *)LODWORD(xy) + 28))(_pal3_coerce_f32(LODWORD(xy)), v52)` |
| `RenderTarget2::Init` | inline | `_DWORD` | 92 | non_class_hint | `(*(int ( **)(_DWORD, int, int, int, _DWORD, int, int, int *, _DWORD))(*(_DWORD *)LODWORD(v2[1].InvViewMatrix.xy) + 92))( LODWORD(v2[1].InvViewMatrix.xy), 256, 256, 1, 0, 60, 1, &v1` |
| `RenderTarget2::Init` | inline | `int` | 76 | non_class_hint | `(*(void ( **)(int, _DWORD, _DWORD *, _DWORD, _DWORD))(*(_DWORD *)v1->m_SubObj + 76))( v1->m_SubObj, 0, v50, 0, 0)` |
| `RenderTarget2::Init` | inline | `int` | 80 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)v48->m_SubObj + 80))(v48->m_SubObj, 0)` |
| `RenderTarget2::Init` | inline | `float` | 268 | self_arg_mismatch | `(*(void ( **)(float, _DWORD, int, int))(*(_DWORD *)LODWORD(v13) + 268))( _pal3_coerce_f32(LODWORD(v13)), 0, 7, 1008981770)` |
| `RenderTarget2::Init` | inline | `_DWORD` | 104 | non_class_hint | `(*(int ( **)(_DWORD, int, int, int, int, _BYTE *, _DWORD))(*(_DWORD *)LODWORD(v2[1].InvViewMatrix.xy) + 104))( LODWORD(v2[1].InvViewMatrix.xy), 2800, 8, 514, 1, &v1->m_bActive, 0)` |
| `RenderTarget2::Init` | vftable_local | `float` | 108 | self_arg_mismatch | `(*(int ( **)(float, int, int, int, _DWORD, char **, _DWORD))(v29 + 108))( _pal3_coerce_f32(LODWORD(v27)), 1200, 512, 101, 0, p_m_pSurface, 0)` |
| `RenderTarget2::Init` | inline | `int` | 44 | non_class_hint | `(*(int ( **)(int, _DWORD, _DWORD, _BYTE **, _DWORD))(*(_DWORD *)v30 + 44))(v30, 0, 0, &v45, 0)` |
| `RenderTarget2::Init` | inline | `_DWORD` | 48 | non_class_hint | `(*(void ( **)(_DWORD))(*(_DWORD *)*p_m_bActive + 48))(*p_m_bActive)` |
| `RenderTarget2::Init` | inline | `char` | 44 | non_class_hint | `(*(int ( **)(char *, _DWORD, _DWORD, unsigned int *, int))(*(_DWORD *)v36 + 44))( v36, 0, 0, &i, 0x2000)` |
| `RenderTarget2::Begin` | inline | `_DWORD` | 172 | non_class_hint | `(*(int ( **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 3, -16777216, 106535` |
| `RenderTarget2::Resolve` | vftable_local | `gbGfxManager` | 60 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(v4 + 60))(v3)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 228 | non_class_hint | `(*(void ( **)(_DWORD, int, int))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 228))( LODWORD(v3[1].InvViewMatrix.xy), 22, 1)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 260 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 260))( LODWORD(v3[1].InvViewMatrix.xy), 0, *(_DWORD *)&v8[1].gbRefObject)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 268 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, int, _DWORD))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 268))( LODWORD(v3[1].InvViewMatrix.xy), 0, 11, 0)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 276 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, int, int))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 276))( LODWORD(v3[1].InvViewMatrix.xy), 0, 1, 3)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 356 | non_class_hint | `(*(void ( **)(_DWORD, int))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 356))( LODWORD(v3[1].InvViewMatrix.xy), 514)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 400 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, _DWORD, int))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 400))( LODWORD(v3[1].InvViewMatrix.xy), 0, *(_DWORD *)&this->m_bActive, 0, 28)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 416 | non_class_hint | `(*(void ( **)(_DWORD, char *))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 416))( LODWORD(v3[1].InvViewMatrix.xy), this->m_pSurface)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 328 | non_class_hint | `(*(void ( **)(_DWORD, int, _DWORD, _DWORD, int, _DWORD, int))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 328))( LODWORD(v3[1].InvViewMatrix.xy), 4, 0, 0, 100, 0, 200)` |
| `RenderTarget2::Resolve` | inline | `_DWORD` | 324 | non_class_hint | `(*(void ( **)(_DWORD, int, _DWORD, int))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 324))( LODWORD(v3[1].InvViewMatrix.xy), 5, 0, 2)` |
| `RenderTarget2::Update` | inline | `int` | 44 | non_class_hint | `(*(int ( **)(int, _DWORD, _DWORD, float *, _DWORD))(*(_DWORD *)v3 + 44))(v3, 0, 0, &fVal, 0)` |
| `RenderTarget2::CameraInterpCallback` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)m_szPrefix + 24))(m_szPrefix, 0)` |
| `RenderTarget3::Begin` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, gbRenderEffect *))(*(_DWORD *)v5 + 4))(v5, this->m_ptr_4)` |
| `RenderTarget3::ResetAndRender` | inline | `_DWORD` | 172 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD, int, int))(*(_DWORD *)LODWORD(v10[1].InvViewMatrix.xy) + 172))( LODWORD(v10[1].InvViewMatrix.xy), 0, 0, v11, -16777216,` |
| `RenderTarget3::End` | inline | `_DWORD` | 228 | non_class_hint | `(*(int ( **)(_DWORD, int, int))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 228))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 168, 3)` |
| `RenderTarget3::Resolve` | inline | `_DWORD` | 228 | non_class_hint | `(*(void ( **)(_DWORD, int, int))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 228))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 168, 7)` |
| `RoleStatePanel::RenderThrottled` | inline | `void` | 4 | non_class_hint | `(*(int ( **)(void *))(*(_DWORD *)this->m_pSubTab2 + 4))(this->m_pSubTab2)` |
| `RoleStatePanel::RenderThrottled` | inline | `LONG` | 4 | non_class_hint | `(*(int ( **)(LONG))(*(_DWORD *)this->m_roles[5].m_QiVal.m_rect.bottom + 4))(this->m_roles[5].m_QiVal.m_rect.bottom)` |
| `RoleStatePanel::UpdateCaptions` | inline | `void` | 8 | non_class_hint | `(*(void ( **)(void *, int, int))(*(_DWORD *)this->m_pSubTab2 + 8))(this->m_pSubTab2, nVal, a3)` |
| `RoleStatePanel::UpdateCaptions` | inline | `LONG` | 8 | non_class_hint | `(*(void ( **)(LONG, int, int))(*(_DWORD *)this->m_roles[5].m_QiVal.m_rect.bottom + 8))( this->m_roles[5].m_QiVal.m_rect.bottom, nVal, a3)` |
| `SceneMgr::RenderAll` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)*v1 + 24))(*v1)` |
| `SceneMgr::RenderUpdate` | inline | `int` | 16 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)*v1 + 16))(*v1)` |
| `ScreenEffectMgr::ProcessEffect` | inline | `void` | 12 | non_class_hint | `(*(void ( **)(void *))(*(_DWORD *)p_m_fadeOut + 12))(p_m_fadeOut)` |
| `ScreenEffectMgr::UpdateFrontEffect` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v2 + 16))(v2)` |
| `ScreenEffectMgr::IsFadeActive` | inline | `float` | 4 | self_arg_mismatch | `(*(int ( **)(float))(*(_DWORD *)LODWORD(m_age) + 4))(_pal3_coerce_f32(LODWORD(m_age)))` |
| `StateUI::sub_485230` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&(*v47)->gbChain1DNode + 24))(*v47, 0)` |
| `UI3DCtrl::LoadModel` | inline | `int` | 40 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v3 + 40))(v3, 3)` |
| `UICoverFrm::ProcessInput` | inline | `int` | 8 | non_class_hint | `(*(void ( **)(int, int, int))(*(_DWORD *)this[1].m_column[0].width + 8))( this[1].m_column[0].width, nVal, nVal2)` |
| `UIEmote::Render` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, gbImage2D **, UIEmote *))(*(_DWORD *)&v3->UIWnd + 16))( v3, *v17, &this->m_needscriptdel, this)` |
| `UIListBox::ctor_79F0` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)width + 20))(width, 1)` |
| `UIListBox::RenderWithSceneMap` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)this[1].m_column[0].width + 4))(this[1].m_column[0].width)` |
| `UINote::RenderWithStack` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD))(*(_DWORD *)LODWORD(this->time) + 16))(LODWORD(this->time), 0)` |
| `UINote::CallVtableMethod` | inline | `_DWORD` | 48 | self_arg_mismatch | `(*(int ( **)(_DWORD))(*(_DWORD *)LODWORD(this->time) + 48))(LODWORD(v3))` |
| `UIRenderObj::~UIRenderObj` | inline | `gbGfxManager` | 104 | slot_out_of_range | `(*(void (**)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 104))( gfxMgr, (unsigned __int8)nVal1)` |
| `UIRoleDialog::RemoveChild` | inline | `UITextArea` | 4 | self_arg_mismatch | `(*(void ( **)(UITextArea *))(*(_DWORD *)&this->m_static.UIWnd + 4))(&this->m_static)` |
| `UIRoleDialog::ProcessFrame` | inline | `UIRoleDialog` | 24 | self_arg_mismatch | `(*(void ( **)(UIRoleDialog *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1001, 655362, 0)` |
| `UIRoleDialog::Create` | inline | `UIRoleDialog` | 12 | self_arg_mismatch | `(*(void ( **)(UIRoleDialog *, _DWORD))(*(_DWORD *)&this->UIWnd + 12))(this, 0)` |
| `UIRoleSelectDialog::Render` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *))(*(_DWORD *)p_m_ratioh + 4))(p_m_ratioh)` |
| `UITitle_ArcSave::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_needscriptdel + 20))(m_needscriptdel, 3)` |
| `UITitle_ArcSave::Render` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)this->m_YesNo.m_childs.m_needscriptdel + 4))(this->m_YesNo.m_childs.m_needscriptdel)` |
| `UITitle_ArcSave::ProcessPageAction` | inline | `int` | 8 | non_class_hint | `(*(void ( **)(int, struct PalScript *, int))(*(_DWORD *)this->m_YesNo.m_childs.m_needscriptdel + 8))( this->m_YesNo.m_childs.m_needscriptdel, p, nVal)` |
| `::LineupUI_InitListView` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, _DWORD *, int))(v5 + 16))(v2 + 100908, 769, v119, v2)` |
| `::LineupUI_InitListView` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int, _DWORD *, char *, _DWORD, int))(v7 + 28))( v2 + 100824, 769, v114, aUiFlexFramebar, 0, v2)` |
| `::LineupUI_InitListView` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, _DWORD *, int))(*(_DWORD *)&v11->UIWnd + 16))(v11, v15, v101, v2)` |
| `::LineupUI_InitListView` | inline | `int` | 16 | non_class_hint | `(*(int ( **)(int, _DWORD, _DWORD *, int))(*(_DWORD *)v10 + 16))( v10, *(int *)((char *)&dword_56B6F0 + v3), v101, v2)` |
| `::LineupUI_InitListView` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, int, int, int, _DWORD, int, int))(*(_DWORD *)(v2 + 115056) + 28))( v2 + 115056, 774, v2 + 113828, v2, 0, 1, v29)` |
| `::LineupUI_InitListView` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int, int, int, char *, _DWORD, int))(*(_DWORD *)(v2 + 121500) + 28))( 822, v2 + 121140, v2, v43, 0, v81)` |
| `::LineupUI_Render3DModels` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v2 + 24))(v2, 1007, 0, 0)` |
| `::LineupUI_ProcessMouseInput` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, int, int, _DWORD))(*(_DWORD *)v2 + 24))(v2, 1001, 822, 0)` |
| `::PAL3_DispatchModeCommand` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, int, int, _DWORD))(*(_DWORD *)v1 + 24))(v1, 1000, 1, 0)` |
| `::MainEquipUI_CreateUI` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, int, char *, _DWORD, int))(*(_DWORD *)(v2 + 157908) + 28))( v2 + 157908, &byte_A00604, v80, v2, aUiGamemainuiJu_0, 0, v4)` |
| `::MainEquipUI_CreateUI` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, int, char *, _DWORD, int))(v5 + 28))( v2 + 158252, &byte_A00605, v80, v2, aUiGamemainuiJu_2, 0, v6)` |
| `::MainEquipUI_CreateUI` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int *, int *, int))(v51 + 16))(v2 + 154956, &byte_A00602, &v76, v2)` |
| `::MainEquipUI_CreateUI` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int *, int *, int))(*(_DWORD *)(v2 + 155108) + 16))(v2 + 155108, &byte_A00602, &v76, v2)` |
| `::MainEquipUI_CreateUI` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, int *, int *, int))(*(_DWORD *)&v55->UIWnd + 16))(v55, &byte_A00602, &v76, v2)` |
| `::MainPropUI_CreateCoverTemplate` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, _DWORD *))(v3 + 16))(v1 + 51492, 161, v45)` |
| `::MainPropUI_CreateCoverTemplate` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, _DWORD *, int))(*(_DWORD *)(v2 + 51796) + 16))(v2 + 51796, 161, v45, v2)` |
| `::MainPropUI_CreateCoverTemplate` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, int, int, char *, int, int))(*(_DWORD *)(v2 + 51948) + 28))( v2 + 51948, &byte_A00102, v2 + 55196, v2, aUiGamemainuiCo_25, 1, v9)` |
| `::MainPropUI_CreateCoverTemplate` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, int, int, char *, int, int))(*(_DWORD *)(v2 + 52980) + 28))( &byte_A00105, v2 + 55196, v2, aUiGamemainuiCo_28, 1, v10)` |
| `::MainPropUI_CreateCoverTemplate` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, int, int, char *, int, int))(v35 + 28))( v2 + 54700, &byte_A00110, v2 + 55196, v2, aUiGamemainuiCo_13, 1, v34)` |
| `::CameraCtrl_CreateCameraUI` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, int))(*(_DWORD *)(v2 + 51036) + 16))(v2 + 51036, 161, &v85, v2)` |
| `::CameraCtrl_CreateCameraUI` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, int))(v6 + 16))(v2 + 51188, 161, &v85, v2)` |
| `::CameraCtrl_CreateCameraUI` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, char *, _DWORD, int))(v14 + 28))( v2 + 210236, &byte_A00001, v98, aUiFlexBarTga, 0, v2)` |
| `::CameraCtrl_CreateCameraUI` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, int *, int, int))(*(_DWORD *)&v17->UIWnd + 16))( v17, &byte_A00001, v2 + 55212, v2)` |
| `::CameraCtrl_CreateCameraUI` | inline | `int` | 28 | non_class_hint | `(*(int ( **)(int, int *, int *, int, _DWORD, _DWORD, int))(*(_DWORD *)(v2 + 241020) + 28))( v2 + 241020, &byte_A00218, &v81, v2, 0, 0, v21)` |
| `::CameraCtrl_CreateCameraUI` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int *, int *, int))(*(_DWORD *)&v35->UIWnd + 16))( v35, &byte_A00001, &v94, v2)` |
| `::CameraCtrl_ProcessSaveSlotNav` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, int, const char *, _DWORD))(*(_DWORD *)v1 + 24))( v1, 1001, (&off_56C548)[*(_DWORD *)(v1 + 900)], 0)` |
| `::Create__ovl_1` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *))(*(_DWORD *)_this->_todo_130 + 16))( _this->_todo_130, 655360, _this->_todo_050, _this)` |
| `::Create__ovl_1` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *, char *, _DWORD, int))(v25 + 28))( &_this->_todo_224[84], 655362, &_this->_todo_224[68], _this, v31, 0, v41)` |
| `::Create__ovl_1` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *))(v10 + 16))( _this->_todo_130, 655360, _this->_todo_050, _this)` |
| `::UIGameFrm_Destroy` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v4 + 20))(v4, 1)` |
| `::SystemUI_LayoutWidgets` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, _DWORD *))(v3 + 16))(v1 + 23760, 161, v44)` |
| `::SystemUI_LayoutWidgets` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, _DWORD *, int))(*(_DWORD *)(v2 + 24064) + 16))(v2 + 24064, 161, v44, v2)` |
| `::SystemUI_LayoutWidgets` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, int, int, char *, int, int))(*(_DWORD *)(v2 + 24216) + 28))( v2 + 24216, &byte_A00102, v2 + 27464, v2, aUiGamemainuiCo_25, 1, v9)` |
| `::SystemUI_LayoutWidgets` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, int, int, char *, int, int))(*(_DWORD *)(v2 + 25248) + 28))( &byte_A00105, v2 + 27464, v2, aUiGamemainuiCo_28, 1, v10)` |
| `::SystemUI_LayoutWidgets` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, int, int, char *, int, int))(v34 + 28))( v2 + 26968, &byte_A00110, v2 + 27464, v2, aUiGamemainuiCo_13, 1, v33)` |
| `::Create__ovl_1_0` | inline | `_BYTE` | 28 | non_class_hint | `(*(int ( **)(_BYTE *, int *, int *, CCCTData *, _DWORD, int, int))(*(_DWORD *)&_this->m_Pool[1929].bLineMove + 28))( &_this->m_Pool[1929].bLineMove, &byte_A00532, &p_DWORD, _this, ` |
| `::Create__ovl_1_0` | inline | `float` | 16 | non_class_hint | `(*(void ( **)(float *, __int16 *, int *, CCCTData *))(*(_DWORD *)p_fSwingFre + 16))( p_fSwingFre, &word_A00552, &v78, _this)` |
| `::Create__ovl_1_0` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void ( **)(_BYTE *, int *, _DWORD *, CCCTData *, char *, _DWORD, int))(v25 + 28))( &_this->m_Pool[1881].bStartCamValid, &byte_A00560, v68, _this, aUiGamemainuiEq_1, 0, v26)` |
| `::EquipUI_InitEquipUI` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, _DWORD *, int))(*(_DWORD *)(v2 + 23456) + 16))(v2 + 23456, 161, v110, v2)` |
| `::EquipUI_InitEquipUI` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, int))(v6 + 16))(v2 + 23608, 161, &v97, v2)` |
| `::EquipUI_InitEquipUI` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, int, char *, int, int))(v23 + 28))( v2 + 179108, &byte_A00571, v119, v2, aUiGamemainuiSw_1, 1, v22)` |
| `::EquipUI_InitEquipUI` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, unsigned __int8 *, int, char *, _DWORD, int))(*(_DWORD *)(v2 + 182332) + 28))( v2 + 182332, &byte_A00543, a8, v2, aUiGamemainuiSw_27, 0, v32)` |
| `::UITitle_JDHY_PopulateContent` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, int))(v6 + 16))(v2 + 368, 161, &v117, v2)` |
| `::UITitle_JDHY_PopulateContent` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, int *, int, char *, int))(v17 + 28))( v2 + 154796, &byte_A00704, &v113, v2, aUiGamemainuiSy_6, v16)` |
| `::UITitle_JDHY_PopulateContent` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, int *, int, char *, int, int))(*(_DWORD *)(v2 + 284520) + 28))( &byte_A00702, &v121, v2, aUiGamemainuiSy_1, 1, v23)` |
| `::UITitle_JDHY_HandleNavigation` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, int, int *, _DWORD))(*(_DWORD *)v2 + 24))(v2, 1001, &byte_A00704, 0)` |
| `::Object3D_RenderTransformed` | inline | `int` | 12 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)v2 + 12))(v2, 0)` |
| `::CombatEffectUpdate` | inline | `_DWORD` | 20 | non_class_hint | `(*(void ( **)(_DWORD, int, int))(*(_DWORD *)*v7 + 20))(*v7, v2[78], v2[79])` |
| `::SceneMgrUpdate` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, _DWORD))(*(_DWORD *)*v4 + 20))(*v4, LODWORD(fVal))` |
| `::CCBUI_InitResultPanels` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, int))(*(_DWORD *)&v5->UIWnd + 16))(v5, 800, &v8, v2)` |
| `::CCBUI_SetupAIWindow` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, int, int))(*(_DWORD *)v6 + 16))(v6, g_nItemTypeBase[v3], &v47, v2, v46)` |
| `::CCBUI_SetupAIWindow` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, int))(*(_DWORD *)&v11->UIWnd + 16))(v11, v12, &v47, v2)` |
| `::CCBUI_SetupAIWindow` | inline | `UIProgressBar` | 16 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int, int *, int))(*(_DWORD *)&v21->UIWnd + 16))( v21, g_nMagicTabIDs[v16], &v47, v2)` |
| `::CCBUI_SetupAIWindow` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, int, int *, int))(*(_DWORD *)*(v23 - 11) + 16))( *(v23 - 11), 79, &v47, v2)` |
| `::CUtil_Update` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v3 + 24))(v3, 1000, 0, 0)` |
| `::CUtil_Update` | inline | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, _DWORD, _DWORD))(*(_DWORD *)v9 + 24))(1000, 0, 0)` |
| `::UIScene_InitScriptScene` | vftable_local | `int` | 16 | non_class_hint | `(*(int ( **)(int, int *, int *, int))(v5 + 16))(v2 + 360, &byte_A00B00, &v40, v2)` |
| `::UIScene_InitScriptScene` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, int))(*(_DWORD *)(v2 + 1120) + 16))(v2 + 1120, &byte_A00B05, v53, v2)` |
| `::UIScene_InitScriptScene` | vftable_local | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, int, char *, int))(v12 + 28))( v2 + 1272, &byte_A00B01, v54, v2, aUiGamemainuiCo, v11)` |
| `::UIScene_InitScriptScene` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, int, char *, _DWORD, int))(*(_DWORD *)(v2 + 1888) + 28))( v2 + 1888, &dword_A00B08, v44, v2, aUiGamemainuiMu_1, 0, v36)` |
| `::MiniGame2Update` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)v4 + 4))(v4)` |
| `::MiniGame2Scene_UpdateMiniGame2` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)v3 + 20))(v3)` |
| `::MatrixStack_BeginSceneWithRotation` | inline | `Actor` | 16 | self_arg_mismatch | `(*(void ( **)(Actor *, _DWORD))(*(_DWORD *)&v3[1]->m_actarray_type + 16))(v3[1], 0)` |
| `::RoleSystem_InitAllSystems` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, _DWORD *, int))(v4 + 16))(v3 + 364, 10, v28, v3)` |
| `::RoleSystem_InitAllSystems` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int *, int *, int))(*(_DWORD *)&v10->UIWnd + 16))( v10, &byte_ABC00C, &v19, v3)` |
| `::RoleSystem_InitAllSystems` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int *, _DWORD *, int))(*(_DWORD *)(v3 + 7432) + 16))(v3 + 7432, &dword_AABC04, v27, v3)` |
| `::crt_sub_00541210` | inline | `float` | 8 | non_class_hint | `(*(int ( **)(float *))(*(_DWORD *)v26 + 8))(v26)` |
| `::crt_sub_00541210` | inline | `int` | 16 | self_arg_mismatch | `(*(void ( **)(int *, _DWORD, _DWORD, int, int))(*(_DWORD *)v26 + 16))( &v28, LODWORD(v16), LODWORD(v17), 1176256512, 1176256512)` |
| `::crt_sub_00541590` | inline | `gbGfxManager` | 100 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 100))( gfxMgr, *(_DWORD *)(result + 4 * v3))` |
| `CCBMagicWindow::Destroy` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonWater->UIWnd + 20))(m_pButtonWater, 1)` |
| `CCBProtectWindow::RenderText` | inline | `CCBProtectWindow` | 12 | self_arg_mismatch | `(*(void ( **)(CCBProtectWindow *))(*(_DWORD *)&this->UIWnd + 12))(this)` |
| `CEffAudio::UpdateInternal` | inline | `CTaskTpl_tagEffTaskParam_CEffAudio` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffAudio *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `UIScene::Destroy_C910` | inline | `UIWnd` | 20 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int))(*(_DWORD *)m_pChildWnd + 20))(m_pChildWnd, 1)` |
| `CCBRoleState::FormatItemResultText` | inline | `_DWORD` | 1096 | self_arg_mismatch | `(***(void ( ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&this->UIWnd + 4) + 1096))(0)` |
| `CCBRoleState::FormatItemResultText` | inline | `_DWORD` | 1100 | self_arg_mismatch | `(***(void ( ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&this->UIWnd + 4) + 1100))(0)` |
| `CCBRoleState::FormatItemResultText` | inline | `_DWORD` | 1092 | self_arg_mismatch | `(***(void ( ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&this->UIWnd + 4) + 1092))(0)` |
| `CCBRoleState::FormatItemResultText` | inline | `_DWORD` | 1088 | self_arg_mismatch | `(***(void ( ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&this->UIWnd + 4) + 1088))(0)` |
| `CCBRoleState::FormatItemResultText` | inline | `_DWORD` | 1104 | self_arg_mismatch | `(***(void ( ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&this->UIWnd + 4) + 1104))(0)` |
| `CCBRoleState::FormatItemResultText` | inline | `_DWORD` | 1084 | self_arg_mismatch | `(***(void ( ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&this->UIWnd + 4) + 1084))(0)` |
| `CCBRoleState::FormatItemResultText` | inline | `int` | 1084 | self_arg_mismatch | `(***(void ( ****)(int))(*(_DWORD *)(*(_DWORD *)&this->UIWnd + 4) + 1084))(1)` |
| `CGameData::Cleanup` | inline | `SceneObj` | 20 | self_arg_mismatch | `(*(void ( **)(SceneObj *, int))(*(_DWORD *)&m_pSceneObjRef->UIWnd + 20))(m_pSceneObjRef, 1)` |
| `CGameData::ProcessDialog` | inline | `SceneObj` | 4 | self_arg_mismatch | `(*(void ( **)(SceneObj *))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 4))(this->m_pSceneObjRef)` |
| `CGameData::Load` | inline | `SceneObj` | 24 | self_arg_mismatch | `(*(void ( **)(SceneObj *, int, _DWORD, _DWORD))(*(_DWORD *)&m_pSceneObjRef->UIWnd + 24))( m_pSceneObjRef, 1000, 0, 0)` |
| `CGameData::Load` | inline | `SceneObj` | 20 | self_arg_mismatch | `(*(void ( **)(SceneObj *, int))(*(_DWORD *)&v13->UIWnd + 20))(v13, 1)` |
| `CGameData::SceneUpdate` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)v4 + 4))(v4)` |
| `CGameData::SceneUpdate` | inline | `_BYTE` | 8 | non_class_hint | `(*(void ( **)(_BYTE *, int, int))(*(_DWORD *)v5 + 8))(v5, nVal, nVal2)` |
| `CGameData::SceneUpdate` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, int, int))(*(_DWORD *)this->m_pGameObj + 8))(this->m_pGameObj, nVal, nVal2)` |
| `CGameData::SceneUpdate` | inline | `SceneObj` | 8 | self_arg_mismatch | `(*(int ( **)(SceneObj *, int, bool))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 8))( this->m_pSceneObjRef, nVal, v6 == 0)` |
| `CCBUI::CreateButton` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int, CCBUI *))(*(_DWORD *)&this->m_pAttackSequenBack->UIWnd + 16))( this->m_pAttackSequenBack, 131, parent, this)` |
| `CCBControlWindow::CreateControls` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, CCBControlWindow *))(*(_DWORD *)&this->m_pBack->UIWnd + 16))( this->m_pBack, 161, pRect, this)` |
| `CCBControlWindow::CreateControls` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIButton *, int, int *, CCBControlWindow *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)&(*p_m_pButtonSkill)->UIWnd + 28))( *p_m_pButtonSkill, *v10, pRect, this, 0, 0, 0)` |
| `CCBPanelSlot::ShowClipped` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(int ( **)(int, int, _DWORD))(v3 + 24))(1000, nFlags, 0)` |
| `EquipUI::NavigateSlots` | vftable_local | `EquipUI` | 24 | self_arg_mismatch | `(*(int ( **)(EquipUI *, int, _DWORD, _DWORD))(v5 + 24))( this, 1001, *(&dword_56E148 + PrevSlot), 0)` |
| `EquipUI::NavigateSlots` | inline | `EquipUI` | 24 | self_arg_mismatch | `(*(int ( **)(EquipUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1010, 0, 0)` |
| `RoleStatePanel::RenderThrottled` | inline | `UITitle_XJTM` | 4 | self_arg_mismatch | `(*(int ( **)(UITitle_XJTM *))(*(_DWORD *)&this->m_pSubTab1->UIWnd + 4))(this->m_pSubTab1)` |
| `RoleStatePanel::UpdateCaptions` | inline | `UITitle_XJTM` | 8 | self_arg_mismatch | `(*(void ( **)(UITitle_XJTM *, int, int))(*(_DWORD *)&this->m_pSubTab1->UIWnd + 8))( this->m_pSubTab1, nVal, a3)` |
| `Actor::_todo_004B7980` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, Buffer)` |
| `Actor::_todo_004B7D30` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aEffectSaveTga)` |
| `C2DSpark::C2DSpark` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aEffectFlare3Bm)` |
| `C3DSpark::C3DSpark` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aEffectFlare3Bm)` |
| `CCBParabolaWindow::LoadResourceEx` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v6 + 8))(gfxMgr, v7)` |
| `CCBParabolaWindow::LoadResourceEx` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `CCBStageScene::CCBStageScene` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, asc_5DBFD0)` |
| `CCBStageShadow::CCBStageShadow` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, asc_5DC254)` |
| `CEffCylinder::LoadTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)this->m_pEM->m_pDisplay + 8))( this->m_pEM->m_pDisplay, pFileName)` |
| `CEffExplosive::LoadTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)this->m_pEM->m_pDisplay + 8))( this->m_pEM->m_pDisplay, pFileName)` |
| `CEffQuad::ToNextFrame` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)this->m_pEM->m_pDisplay + 8))( this->m_pEM->m_pDisplay, nQuad)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 84 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, _DWORD *, int))(*(_DWORD *)gfxMgr->_tail_000 + 84))(gfxMgr, v6, 1)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 88 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 92 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, float *))(*(_DWORD *)gfxMgr->_tail_000 + 92))(gfxMgr, p_eu)` |
| `CEffectSystem::HandleViewMove` | inline | `gbGfxManager` | 92 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 92))(gfxMgr, 96 * v4 + v2 + 60)` |
| `CScreenMode::IsSceneReady` | inline | `gbGfxManager` | 88 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `PAL3::Render` | inline | `gbGfxManager` | 48 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 48))(gfxMgr)` |
| `PAL3::Render` | inline | `gbGfxManager` | 52 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 52))(gfxMgr)` |
| `PAL3::Render` | inline | `gbGfxManager` | 112 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *, int *))(*(_DWORD *)gfxMgr->_tail_000 + 112))(gfxMgr, &g_nPAL3_D8E488)` |
| `PAL3::PrintScreen` | inline | `gbGfxManager` | 84 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, int *, int))(*(_DWORD *)gfxMgr->_tail_000 + 84))(gfxMgr, &v24, 1)` |
| `PAL3::PrintScreen` | inline | `gbGfxManager` | 88 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `PalScript::OpenScript` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v5 + 8))(gfxMgr, v6)` |
| `PalScript::OpenScript` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `PalScriptWaitObj::ReleaseObject` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, pszBuf)` |
| `RenderTarget::LoadTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, m_szTexPath)` |
| `RenderTarget::RenderToTexture` | inline | `gbGfxManager` | 60 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 60))(gfxMgr)` |
| `RenderTarget::Create` | inline | `gbGfxManager` | 84 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, int *, int))(*(_DWORD *)gfxMgr->_tail_000 + 84))(gfxMgr, &v2, 1)` |
| `RenderTarget::Create` | inline | `gbGfxManager` | 88 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 92 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, gbTexture_D3D **))(*(_DWORD *)gfxMgr->_tail_000 + 92))( gfxMgr, &this->m_ScreenPlane)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 48 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 48))(gfxMgr)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 52 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 52))(gfxMgr)` |
| `RenderTarget::RenderToScreen` | inline | `gbGfxManager` | 92 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 92))(gfxMgr, 0)` |
| `RenderTarget2::Resolve` | vftable_local | `gbGfxManager` | 60 | no_vtables_declaration | `(*(void ( **)(gbGfxManager *))(v4 + 60))(v3)` |
| `RoleSystem::LoadRoleImage` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, 0)` |
| `ScreenEffectMgr::LoadResources` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aEffectRayTga)` |
| `UI3DCtrl::CreateWithTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, nVal)` |
| `UIDialog::Create` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, tex)` |
| `UIFrameWnd::SetTextureByID` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, nTexID)` |
| `UIFrameWnd::SetTextureByName` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v3)` |
| `UIFrameWnd::SetTextureByName` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v7 + 8))(gfxMgr, v8)` |
| `UIFrameWnd::LoadFrameResources` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `UIListBox::SetSelTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, gbVFileSystem *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, m_plastsys)` |
| `UIListBox::CalScrollBarRange` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v9 + 8))(gfxMgr, v10)` |
| `UIListBox::CalScrollBarRange` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v7)` |
| `UIListBox::GetSel` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, v3)` |
| `UIListBox::LoadListItems` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, Source)` |
| `UIListBox::SetMouseMoveSel` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, Source)` |
| `UIManager::LoadShadowTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aShadowTga)` |
| `UIPushButton::CreateWithTextures` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v10 + 8))(gfxMgr, v11)` |
| `UIPushButton::CreateWithTextures` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `UIPushButton::FormatText` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v5 + 8))(gfxMgr, v6)` |
| `UIPushButton::FormatText` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, pszName)` |
| `UIPushButton::LoadResource` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v5 + 8))(gfxMgr, v6)` |
| `UIPushButton::LoadResource` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, LPCSTR))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, lpString)` |
| `UIPushButton::LoadTexture` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v5 + 8))(gfxMgr, v6)` |
| `UIPushButton::LoadTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, pszName)` |
| `UIPushButton::SetText` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v3 + 8))(gfxMgr, v4)` |
| `UIPushButton::SetText` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `UIPushButton::LoadTextureByName` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v6 + 8))(gfxMgr, v7)` |
| `UIPushButton::LoadTextureByName` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v3)` |
| `UIPushButton::CreateFromTemplate` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v7 + 8))(gfxMgr, v8)` |
| `UIPushButton::CreateFromTemplate` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v3)` |
| `UIRenderObj::~UIRenderObj` | inline | `gbGfxManager` | 104 | no_vtables_declaration | `(*(void (**)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 104))( gfxMgr, (unsigned __int8)nVal1)` |
| `UIScene::SetTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v3)` |
| `UIScene::SetTexture` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v7 + 8))(gfxMgr, v8)` |
| `UIScene::CreateScrollWidget` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v18 + 8))(gfxMgr, v19)` |
| `UIScene::CreateScrollWidget` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `UIScene::GetChildCount` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v1)` |
| `UIScene::GetChildCount` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v5 + 8))(gfxMgr, v6)` |
| `UIScene::GetChildAt` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v1)` |
| `UIScene::GetChildAt` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v5 + 8))(gfxMgr, v6)` |
| `UIScene::SetTextParam` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v1)` |
| `UIScene::SetTextParam` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, CHAR *))(v5 + 8))(gfxMgr, v6)` |
| `::PalScriptIdleObj_LoadScriptTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, nVal)` |
| `::ParticleEffect_LoadTextures` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `::crt_sub_00541590` | inline | `gbGfxManager` | 100 | no_vtables_declaration | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 100))( gfxMgr, *(_DWORD *)(result + 4 * v3))` |
| `MXTransport::UpdateFrontEffect` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v2 + 16))(v2)` |
| `MXTransport::Create` | inline | `MXTransport` | 12 | self_arg_mismatch | `(*(void ( **)(MXTransport *, _DWORD))(*(_DWORD *)&this->gbChain1DNode + 12))(this, 0)` |
| `MXTransport::IsFadeActive` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_numNode + 4))(m_numNode)` |
| `UICoverFrm::RenderWithSceneMap` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)this[1].m_column[0].width + 4))(this[1].m_column[0].width)` |
| `CCBStage::SetParam` | inline | `gbChain1DNode` | 24 | slot_out_of_range | `(*(void ( **)(gbChain1DNode *, _DWORD))(*(_DWORD *)this->m_nTodo_124->children.m_Tail + 24))( this->m_nTodo_124->children.m_Tail, 0)` |
| `CCBStage::ProcessSlotAction` | inline | `gbChain1DNode` | 24 | slot_out_of_range | `(*(void ( **)(gbChain1DNode *, _DWORD))(*(_DWORD *)this->m_nTodo_124->children.m_Tail + 24))( this->m_nTodo_124->children.m_Tail, 0)` |
| `CCBStage::OnPhysicalHit` | inline | `gbChain1DNode` | 24 | slot_out_of_range | `(*(void ( **)(gbChain1DNode *, _DWORD))(*(_DWORD *)this->m_nTodo_124->children.m_Tail + 24))( this->m_nTodo_124->children.m_Tail, 0)` |
| `ScreenEffectNode::Object3D_RenderTransformed` | inline | `int` | 12 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)v2 + 12))(v2, 0)` |
| `CCBControlWindow::CreateControls` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int, int *, CCBControlWindow *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)&(*v11)->UIWnd + 28))( *v11, *v10, pRect, this, 0, 0, 0)` |
| `CCBControlWindow::Update` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v5 + 20))(v5, 1)` |
| `CCBFiveNimbusWindow::Destroy` | inline | `_DWORD` | 20 | non_class_hint | `(*(void ( **)(_DWORD, int))(*(_DWORD *)*v2 + 20))(*v2, 1)` |
| `CCBItemWindow::CCBItemWindow_Destroy` | inline | `_DWORD` | 20 | non_class_hint | `(*(void ( **)(_DWORD, int))(*(_DWORD *)*v2 + 20))(*v2, 1)` |
| `CCBItemWindow::Create` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, int, int *, CCBItemWindow *))(*(_DWORD *)*v4 + 16))(*v4, 232, pRect, this)` |
| `CCBItemWindow::Create` | inline | `_DWORD` | 28 | non_class_hint | `(*(void ( **)(_DWORD, int, int *, CCBItemWindow *, int, _DWORD))(*(_DWORD *)*v6 + 28))( *v6, 214, pRect, this, g_nUnkDataTable[22], 0)` |
| `CCBItemWindow::Destroy` | inline | `_DWORD` | 20 | non_class_hint | `(*(void ( **)(_DWORD, int))(*(_DWORD *)*v10 + 20))(*v10, 1)` |
| `CCBMagicWindow::CreateButton` | inline | `_DWORD` | 28 | non_class_hint | `(*(void ( **)(_DWORD, int, int *, CCBMagicWindow *, void *, int, _DWORD))(*(_DWORD *)*v26 + 28))( *v26, 282, ppButton, this, &unk_5DF59C, 1, 0)` |
| `CCBParabolaWindow::~CCBParabolaWindow` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `CCBParabolaWindow::~CCBParabolaWindow` | inline | `_DWORD` | 20 | non_class_hint | `(*(void (**)(_DWORD, int))(*(_DWORD *)*v3 + 20))(*v3, 1)` |
| `CCBParabolaWindow::Destroy_c880` | inline | `_DWORD` | 20 | non_class_hint | `(*(int ( **)(_DWORD, int))(*(_DWORD *)*v3 + 20))(*v3, 1)` |
| `CCBProtectWindow::Destroy` | inline | `_DWORD` | 20 | non_class_hint | `(*(void ( **)(_DWORD, int))(*(_DWORD *)*v3 + 20))(*v3, 1)` |
| `CCBResultWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `CCBSkillWindow::Create` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, int, int *, CCBSkillWindow *))(*(_DWORD *)*v4 + 16))(*v4, 513, pRect, this)` |
| `CCBSystem::ProcFling` | inline | `CCBUI` | 12 | no_vtables_declaration | `(*(void ( **)(CCBUI *))(*(_DWORD *)m_pUI + 12))(m_pUI)` |
| `CCBSystem::ProcFling` | inline | `CCBUI` | 20 | no_vtables_declaration | `(*(void ( **)(CCBUI *, int))(*(_DWORD *)v11 + 20))(v11, 1)` |
| `CCBUI::~CCBUI` | inline | `int` | 16 | non_class_hint | `(*(void (**)(int, int, int *, CCBUI *))(*(_DWORD *)v3 + 16))(v3, 1, &v8, this)` |
| `CCBUI::Reset` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, CCBUI *))(*(_DWORD *)v8 + 16))(v8, 784, &v10, this)` |
| `CCBUI::LineMove` | inline | `int` | 28 | non_class_hint | `(*(int ( **)(int, POINT *, int, CCBUI *, int, _DWORD))(*(_DWORD *)v5 + 28))( v5, pEnd, v10, this, v11, 0)` |
| `LineupUI::CreatePreviewScene` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, const char *, char *, LineupUI *, char *, int, int))(*(_DWORD *)v27 + 28))( v27, (&off_56B97C)[v25], pszName, this, &aUiGamemainuiLi[v46], 1, v24)` |
| `MainEquipUI::InitMainEquipUI` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(int ( **)(UIPushButton *, int, int *, MainEquipUI *))(*(_DWORD *)&v33->UIWnd + 16))( v33, 4371, &v79, this)` |
| `MainEquipUI::HandleMessage` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v4 + 24))(v4, 1000, 0, 0)` |
| `MainPropUI::HandleKeyInput` | vftable_local | `MainPropUI` | 24 | name_not_declared_for_class | `(*(int ( **)(MainPropUI *, int, _DWORD, _DWORD))(v4 + 24))( this, 1001, *(&dword_56D5F0 + NextValid), 0)` |
| `MainPropUI::HandleKeyInput` | inline | `MainPropUI` | 24 | name_not_declared_for_class | `(*(void ( **)(MainPropUI *, int, int *, _DWORD))(*(_DWORD *)this + 24))(this, 1001, &byte_A00323, 0)` |
| `PalScript::Op_AddItem` | inline | `CCBItemWindow` | 8 | name_declared_at_other_address | `(*(void ( **)(CCBItemWindow *, _DWORD, _DWORD))(*(_DWORD *)v4 + 8))(v4, 0, 0)` |
| `PropUI::InitListUI` | inline | `PropUI` | 24 | slot_out_of_range | `(*(void ( **)(PropUI *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1007, 0, 0)` |
| `RoleStatePanel::RenderThrottled` | inline | `UITitle_XJTM` | 4 | no_vtables_declaration | `(*(int ( **)(UITitle_XJTM *))(*(_DWORD *)this->m_pSubTab1 + 4))(this->m_pSubTab1)` |
| `RoleStatePanel::UpdateCaptions` | inline | `UITitle_XJTM` | 8 | no_vtables_declaration | `(*(void ( **)(UITitle_XJTM *, int, int))(*(_DWORD *)this->m_pSubTab1 + 8))(this->m_pSubTab1, nVal, a3)` |
| `SaleUI::OnMessage` | inline | `SaleUI` | 24 | slot_out_of_range | `(*(void ( **)(SaleUI *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1007, 0, 0)` |
| `SystemUI::UIUpdate` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v4 + 20))(v4)` |
| `TaskBookUI::RefreshTaskList` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int *, _DWORD *, TaskBookUI *))(*(_DWORD *)v5 + 16))(v5, &byte_A00703, v10, this)` |
| `UITitle_JDHY::InitNoteItems` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int *, _DWORD *, UITitle_JDHY *))(*(_DWORD *)v5 + 16))(v5, &byte_A00703, v10, this)` |
| `UITitle_XJTM::CreateSubWidgets` | inline | `char` | 16 | non_class_hint | `(*(int ( **)(char *, _DWORD, int *, UITitle_XJTM *))(*(_DWORD *)v3 + 16))(v3, 0, &v16, this)` |
| `::WinProc` | inline | `_DWORD` | 44 | non_class_hint | `(*(void ( **)(_DWORD, int, int, int))(*(_DWORD *)LODWORD(v7[1].InvViewMatrix.xy) + 44))( LODWORD(v7[1].InvViewMatrix.xy), Point.x, Point.y, 1)` |
| `RenderTarget2::UpdatePost` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CCBStage::RunActiveTask` | inline | `unsigned int` | 16 | non_class_hint | `(*(void ( **)(unsigned int, _DWORD))(*(_DWORD *)inited[1].dwMagicID[1][3] + 16))( inited[1].dwMagicID[1][3], 0)` |
| `PalScriptMgr::BuildCmdTransform` | inline | `gbVisNode` | 56 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, gbMatrix4 *))(*(_DWORD *)&this->m_pScriptObjMain->gbChain1DNode + 56))( this->m_pScriptObjMain, pMatrix)` |
| `PalScriptMgr::UpdateScriptRoles` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, int))(*(_DWORD *)&this->m_pScriptObjMain->gbChain1DNode + 24))( this->m_pScriptObjMain, -1082130432)` |
| `PalScriptMgr::OnAnimFinish` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&this->m_pScriptObjMain->gbChain1DNode + 24))( this->m_pScriptObjMain, 0)` |
| `PalScriptMgr::ExecuteOpcode` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&this->m_pScriptObjMain->gbChain1DNode + 24))( this->m_pScriptObjMain, 0)` |
| `PalScriptMgr::ExecuteFrame` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, int))(*(_DWORD *)&this->m_pScriptObjMain->gbChain1DNode + 24))( this->m_pScriptObjMain, -1082130432)` |
| `UIListBox::UIListBox_IsVisible` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)(v1 + 1296) + 4))(v1 + 1296)` |
| `::GetCellStateByte` | inline | `_BYTE` | 24 | non_class_hint | `(*(int ( **)(_BYTE *, int, int, _DWORD))(*(_DWORD *)_this + 24))(_this, 1001, 262, 0)` |
| `::GetInputFlag` | inline | `_BYTE` | 24 | non_class_hint | `(*(int ( **)(_BYTE *, int, int, _DWORD))(*(_DWORD *)_this + 24))(_this, 1001, 518, 0)` |
| `::GetUpdateFlag` | inline | `_BYTE` | 24 | non_class_hint | `(*(int ( **)(_BYTE *, int, int, _DWORD))(*(_DWORD *)_this + 24))(_this, 1001, 788, 0)` |
| `::CreateSceneEntities` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, int *, Actor *))(v11 + 16))(&_this[5].m_curact[27], 161, &v73, _this)` |
| `::CreateSceneEntities` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, char *, int *, Actor *, const char *, int, _DWORD))(*(_DWORD *)v64 + 28))( v64, (char *)*v59, nVal2, _this, v14, 1, 0)` |
| `::_todo_0051DFD0` | vftable_local | `char` | 16 | non_class_hint | `(*(int ( **)(char *, char *, int *, Actor *))(v29 + 16))( &_this[1].m_curact[19], &byte_A01B00, &v117, _this)` |
| `CCBStage::GetReadyCount` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)*p_gap_16 + 24))(*p_gap_16)` |
| `::_todo_004B7560` | inline | `float` | 16 | self_arg_mismatch | `(*(void ( **)(float, _DWORD))(*(_DWORD *)LODWORD(m_fMatrixParamB) + 16))( _pal3_coerce_f32(LODWORD(m_fMatrixParamB)), 0)` |
| `::_todo_004B7560` | inline | `Actor` | 12 | self_arg_mismatch | `(*(void ( **)(Actor *, _DWORD))(*(_DWORD *)&_this->m_actarray_type + 12))(_this, 0)` |
| `::SetTextureName` | inline | `gbActorDef` | 60 | self_arg_mismatch | `(*(void ( **)(gbActorDef *, char *))(*(_DWORD *)&_this->m_pact->pBody->gbRefObject + 60))( _this->m_pact->pBody, _this->m_szTexture)` |
| `::SetActionByName` | inline | `gbActorDef` | 60 | self_arg_mismatch | `(*(void ( **)(gbActorDef *, char *))(*(_DWORD *)&v9->pBody->gbRefObject + 60))(v9->pBody, m_szTexture)` |
| `::SetParam` | inline | `Actor` | 20 | self_arg_mismatch | `(*(int ( **)(Actor *))(*(_DWORD *)&m_actarray_begin->m_actarray_type + 20))(m_actarray_begin)` |
| `::SetMaterialName` | inline | `gbActorDef` | 60 | self_arg_mismatch | `(*(void ( **)(gbActorDef *, char *))(*(_DWORD *)&v16->pBody->gbRefObject + 60))(v16->pBody, m_szTexture)` |
| `::ActVec_Fn_6160` | inline | `Actor` | 20 | self_arg_mismatch | `(*(int ( **)(Actor *))(*(_DWORD *)&m_actarray_begin->m_actarray_type + 20))(m_actarray_begin)` |
| `CCBStage::IsIdle` | vftable_local | `_DWORD` | 1072 | self_arg_mismatch | `(***(void ( ****)(_DWORD, _DWORD))(v9 + 1072))(*(_DWORD *)(v9 + 1072), 0)` |
| `CCBStage::IsIdle` | vftable_local | `_DWORD` | 1076 | self_arg_mismatch | `(***(void ( ****)(_DWORD, _DWORD))(v9 + 1076))(*(_DWORD *)(v9 + 1076), 0)` |
| `::_todo_00536160` | inline | `Actor` | 20 | self_arg_mismatch | `(*(int ( **)(Actor *))(*(_DWORD *)&m_actarray_begin->m_actarray_type + 20))(m_actarray_begin)` |
| `::_todo_00537120` | inline | `gbActorDef` | 60 | self_arg_mismatch | `(*(void ( **)(gbActorDef *, char *))(*(_DWORD *)&_this->m_pact->pBody->gbRefObject + 60))( _this->m_pact->pBody, _this->m_szTexture)` |
| `::InitCombatUI` | inline | `SaleUI_SortData` | 16 | self_arg_mismatch | `(*(void ( **)(SaleUI_SortData *, int, _DWORD *, SaleUI *))(*(_DWORD *)&v6 + 16))( &_this->m_sort[353][4], 257, v165, _this)` |
| `::InitCombatUI` | inline | `SaleUI_SortData` | 28 | self_arg_mismatch | `(*(void ( **)(SaleUI_SortData *, int, _DWORD *, char *, _DWORD, SaleUI *))(*(_DWORD *)&v8 + 28))( &_this->m_sort[349][3], 257, v162, aUiFlexFramebar, 0, _this)` |
| `::InitCombatUI` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, int *, SaleUI *))(v28 + 16))( &_this->ml_ResumeList.m_column[0].head[16], 161, &v150, _this)` |
| `::InitCombatUI` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, UILBColumn *, SaleUI *))(*(_DWORD *)&_this->ml_ResumeList.m_column[4].head[16] + 16))( &_this->ml_ResumeList.m_column[4].head[16], 272, &_this->ml_Resume` |
| `::InitCombatUI` | inline | `SaleUI_SortData` | 16 | no_vtables_declaration | `(*(void ( **)(SaleUI_SortData *, _DWORD, _DWORD *, SaleUI *))(*(_DWORD *)&_this->m_sort[369][38 * v36 + 3] + 16))( &_this->m_sort[369][38 * v36 + 3], *(&dword_56B3C8 + v36), v147, ` |
| `::InitCombatUI` | inline | `_BYTE` | 16 | non_class_hint | `(*(void ( **)(_BYTE *, _DWORD, _DWORD *, SaleUI *))(*(_DWORD *)&_this->m_IsEquip[216 * *(_DWORD *)&_this->remarkbuf[20] + 23][1] + 16))( &_this->m_IsEquip[216 * *(_DWORD *)&_this->` |
| `::InitCombatUI` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, char *, SaleUI *, char *, _DWORD, int))(*(_DWORD *)&_this->ml_TreasureList.m_column[1].head[36] + 28))( &_this->ml_TreasureList.m_column[1].head[36], 264` |
| `::InitCombatUI` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int, char *, SaleUI *, char *, _DWORD, int))(*(_DWORD *)&_this->m_Icon[2][4].m_mouseoff + 28))( 304, _this->m_Icon[3][2].m_text, _this, aUiAssistantEqu_18, 0, v142)` |
| `::SwitchEditorCamPos` | inline | `gbGeomNode` | 20 | self_arg_mismatch | `(*(int ( **)(gbGeomNode *))(*(_DWORD *)&_this->m_pPointer->gbChain1DNode + 20))(_this->m_pPointer)` |
| `::SetParam` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)v5 + 20))(v5)` |
| `::CCBUI_SetupAIWindow` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, int, int *, int))(*(_DWORD *)&v21->UIWnd + 16))( v21, g_nMagicTabIDs[v16], &v47, v2)` |
| `MiniGame1::Render` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)v4 + 16))(v4, 0)` |
| `MiniGame3::RenderWithTransform` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)v4 + 16))(v4, 0)` |
| `::SceneMgrUpdate` | inline | `_DWORD` | 20 | non_class_hint | `(*(int ( **)(_DWORD, _DWORD))(*(_DWORD *)*v4 + 20))(*v4, LODWORD(fVal))` |
| `LineupUI::GetUpdateFlag` | inline | `_BYTE` | 24 | non_class_hint | `(*(int ( **)(_BYTE *, int, int, _DWORD))(*(_DWORD *)this + 24))(this, 1001, 788, 0)` |
| `PropUI::GetInputFlag` | inline | `_BYTE` | 24 | non_class_hint | `(*(int ( **)(_BYTE *, int, int, _DWORD))(*(_DWORD *)this + 24))(this, 1001, 518, 0)` |
| `ARC_PlayerAtt::Create__ovl_1` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *))(*(_DWORD *)this->_todo_130 + 16))( this->_todo_130, 655360, this->_todo_050, this)` |
| `ARC_PlayerAtt::Create__ovl_1` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *, char *, _DWORD, int))(v25 + 28))( &this->_todo_224[84], 655362, &this->_todo_224[68], this, v31, 0, v41)` |
| `ARC_PlayerAtt::Create__ovl_1` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *))(v10 + 16))( this->_todo_130, 655360, this->_todo_050, this)` |
| `LineupUI::GetUpdateFlag` | inline | `LineupUI` | 24 | self_arg_mismatch | `(*(int ( **)(LineupUI *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1001, 788, 0)` |
| `PropUI::GetInputFlag` | inline | `PropUI` | 24 | self_arg_mismatch | `(*(int ( **)(PropUI *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1001, 518, 0)` |
| `Actor::CreateSceneEntities` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, char *, int *, Actor *, const char *, int, _DWORD))(*(_DWORD *)v64 + 28))( v64, (char *)*v59, nVal2, this, v14, 1, 0)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 96 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 96))( gfxMgr, *(_DWORD *)((char *)v7 + (char *)v10 - _this), 0, 0)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 104 | slot_out_of_range | `(*(void ( **)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 104))(gfxMgr, 1)` |
| `ARC_PlayerAtt::Create` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *))(*(_DWORD *)this->_todo_130 + 16))( this->_todo_130, 655360, this->_todo_050, this)` |
| `ARC_PlayerAtt::Create` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *, char *, _DWORD, int))(v25 + 28))( &this->_todo_224[84], 655362, &this->_todo_224[68], this, v31, 0, v41)` |
| `ARC_PlayerAtt::Create` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, char *, ARC_PlayerAtt *))(v10 + 16))( this->_todo_130, 655360, this->_todo_050, this)` |
| `CCCTData::CreateUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(int ( **)(_BYTE *, int *, int *, CCCTData *, _DWORD, int, int))(*(_DWORD *)&this->m_Pool[1929].bLineMove + 28))( &this->m_Pool[1929].bLineMove, &byte_A00532, &p_DWORD, this, 0, ` |
| `CCCTData::CreateUI` | inline | `float` | 16 | non_class_hint | `(*(void ( **)(float *, __int16 *, int *, CCCTData *))(*(_DWORD *)p_fSwingFre + 16))( p_fSwingFre, &word_A00552, &v77, this)` |
| `CCCTData::CreateUI` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void ( **)(_BYTE *, int *, _DWORD *, CCCTData *, char *, _DWORD, int))(v24 + 28))( &this->m_Pool[1881].bStartCamValid, &byte_A00560, v67, this, aUiGamemainuiEq_1, 0, v25)` |
| `CEffect::sub_4D17D0` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)p_m_bActive + 4))( p_m_bActive, *(_DWORD *)(*(_DWORD *)v18 + v19), *(_DWORD *)(*(_DWORD *)v18 + v19 + 4), 0)` |
| `PAL3::InitGame` | inline | `_DWORD` | 28 | non_class_hint | `(*(void ( **)(_DWORD, char *))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 28))( LODWORD(gfxMgr[1].InvViewMatrix.xy), v51)` |
| `MainEquipUI::HandleMessage` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(BOOL ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)m_pfather + 24))(m_pfather, 1000, 0, 0)` |
| `UIAnimateCtrlEX::StepAnimation` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(int ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, *((_DWORD *)&this->UIAnimateCtrl + 43))` |
| `UIAnimateCtrlEX::NextFrame` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(int ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, *((_DWORD *)&this->UIAnimateCtrl + 43))` |
| `UICaption::Update2` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1021, this->m_id, 1)` |
| `UIFrameWnd::Update` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIFrameWnd::ProcessInput` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1009, this->m_id, LOWORD(pt.x) \| (LOWORD(pt.y) << 16))` |
| `UIListBox::OnMessage` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::LoadListItems` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::Update` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::ProcessSelection` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(int ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, result)` |
| `UIMap::ProcessHitTest` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, *((_DWORD *)this + 43))` |
| `UIProgressBar::CheckRayHitRole` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)v24 + 24))( v24, 1016, this->m_id, v22)` |
| `UIPushButton::Update` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)v6 + 24))(v6, 1021, this->m_id, 1)` |
| `UIScene::Update` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIScene::ProcessMessage` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIScene::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `UIWnd::HitTest` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `UIWnd::sub_445FA0` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(int ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `CCCTData::Create` | inline | `_BYTE` | 28 | non_class_hint | `(*(int ( **)(_BYTE *, int *, int *, CCCTData *, _DWORD, int, int))(*(_DWORD *)&this->m_Pool[1929].bLineMove + 28))( &this->m_Pool[1929].bLineMove, &byte_A00532, &p_DWORD, this, 0, ` |
| `CCCTData::Create` | inline | `float` | 16 | non_class_hint | `(*(void ( **)(float *, __int16 *, int *, CCCTData *))(*(_DWORD *)p_fSwingFre + 16))( p_fSwingFre, &word_A00552, &v77, this)` |
| `CCCTData::Create` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void ( **)(_BYTE *, int *, _DWORD *, CCCTData *, char *, _DWORD, int))(v24 + 28))( &this->m_Pool[1881].bStartCamValid, &byte_A00560, v67, this, aUiGamemainuiEq_1, 0, v25)` |
| `CCBParabolaWindow::Cleanup` | inline | `_DWORD` | 20 | non_class_hint | `(*(int ( **)(_DWORD, int))(*(_DWORD *)*v3 + 20))(*v3, 1)` |
| `CCBParabolaWindow::Cleanup` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBParabolaWindow::Cleanup` | inline | `UIListBox` | 20 | self_arg_mismatch | `(*(int ( **)(UIListBox *, int))(*(_DWORD *)&m_pItemList->UIWnd + 20))(m_pItemList, 1)` |
| `CCBParabolaWindow::Cleanup` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBRoleState::Init_E7C0` | vftable_local | `_DWORD` | 1068 | self_arg_mismatch | `(***(void ( ****)(_DWORD, int))(v3 + 1068))(*(_DWORD *)(v3 + 1068), 1)` |
| `CCBStage::IsDoTask_9b90` | inline | `unsigned int` | 16 | non_class_hint | `(*(void ( **)(unsigned int, _DWORD))(*(_DWORD *)inited[1].dwMagicID[1][3] + 16))( inited[1].dwMagicID[1][3], 0)` |
| `CCBUI::DlgProcEditor` | inline | `int` | 40 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v6 + 40))(v6, v4)` |
| `CCBUIPanel::InitMagicWindows` | inline | `char` | 4 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)v2 + 4))(v2)` |
| `CEffCustomShape::CreateEffect` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, _DWORD))(*(_DWORD *)v7 + 24))(v7, 0)` |
| `CEffCustomShape::UpdateEffect` | inline | `CTaskTpl_tagEffTaskParam_CEffCustomShape` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffCustomShape *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v3->_tail_000 + 4))( v3, *(_DWORD *)(*v5 + v7), *(_DWORD *)(*v5 + v7 + 4), 0)` |
| `CEffCustomShape::UpdateEffect` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v17 + 20))(v17)` |
| `CUtil::Method_31F0` | inline | `char` | 20 | non_class_hint | `(*(void ( **)(char *, int))(*(_DWORD *)m_pBattleSystem + 20))(m_pBattleSystem, 1)` |
| `CUtil::Method_31F0` | inline | `PropUI` | 20 | self_arg_mismatch | `(*(void ( **)(PropUI *, int))(*(_DWORD *)&m_pPropUI->UIWnd + 20))(m_pPropUI, 1)` |
| `LineupUI::OnMessage_7BB0` | inline | `LineupUI` | 24 | self_arg_mismatch | `(*(void ( **)(LineupUI *, int, int, int))(*(_DWORD *)&this->UIWnd + 24))( this, 1007, 773, this->m_TimeMoney.m_bfocus)` |
| `LineupUI::OnMessage_0600` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this->m_CtrlPlank[11].m_Dw.m_bvisible + 24))( this->m_CtrlPlank[11].m_Dw.m_bvisible, 0)` |
| `PAL3::Render_5C00` | inline | `gbGfxManager` | 48 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 48))(gfxMgr)` |
| `PAL3::Render_5C00` | inline | `gbGfxManager` | 52 | slot_out_of_range | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 52))(gfxMgr)` |
| `PAL3::Render_5C00` | inline | `gbGfxManager` | 112 | slot_out_of_range | `(*(void ( **)(gbGfxManager *, int *))(*(_DWORD *)gfxMgr->_tail_000 + 112))(gfxMgr, &g_nPAL3_D8E488)` |
| `PAL3::Render_5C00` | inline | `_DWORD` | 4 | non_class_hint | `(*(void ( **)(_DWORD))(*(_DWORD *)LODWORD(g_fGameSpeed) + 4))(LODWORD(g_fGameSpeed))` |
| `SaleUI::OnMessage_B4B0` | inline | `SaleUI` | 24 | self_arg_mismatch | `(*(void ( **)(SaleUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `UIFrameWnd::Update_2AD0` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIWnd::SetRect_5FA0` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(int ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `::InitUIComponents` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD, tagRECT *, int))(v17 + 16))(nVal + 260, 0, &pRect, nVal)` |
| `::ProcessTree` | vftable_local | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, int))(v6 + 16))(parent + 368, 161, &v18, parent)` |
| `CCBParabolaWindow::Cleanup` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)*p_right + 20))(*p_right, 1)` |
| `CCBParabolaWindow::Cleanup` | inline | `unsigned int` | 20 | non_class_hint | `(*(int ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBParabolaWindow::Cleanup` | inline | `gbTexture` | 20 | self_arg_mismatch | `(*(int ( **)(gbTexture *, int))(*(_DWORD *)&m_pbktex->gbRefObject + 20))(m_pbktex, 1)` |
| `::Update` | vftable_local | `char` | 16 | non_class_hint | `(*(int ( **)(char *, char *, int *, Actor *))(v29 + 16))( &_this[1].m_curact[19], &byte_A01B00, &v117, _this)` |
| `CUtil::Method` | inline | `char` | 20 | non_class_hint | `(*(void ( **)(char *, int))(*(_DWORD *)m_pBattleSystem + 20))(m_pBattleSystem, 1)` |
| `CUtil::Method` | inline | `PropUI` | 20 | self_arg_mismatch | `(*(void ( **)(PropUI *, int))(*(_DWORD *)&m_pPropUI->UIWnd + 20))(m_pPropUI, 1)` |
| `StateUI::sub` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&(*v49)->gbChain1DNode + 24))(*v49, 0)` |
| `UIWnd::SetRect` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(int ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `UIScenePanel::PostRender` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, UIScenePanel *))(*(_DWORD *)m_hSettingsUI + 4))(m_hSettingsUI, this)` |
| `UIScenePanel::StopAllSounds` | inline | `int` | 8 | non_class_hint | `(*(void ( **)(int, _DWORD, int))(*(_DWORD *)v29 + 8))(v29, LODWORD(fFade), nFlags)` |
| `UIWnd::RenderText` | inline | `UIWnd` | 12 | name_declared_at_other_address | `(*(void ( **)(UIWnd *))(*(_DWORD *)this + 12))(this)` |
| `CScreenMode::sub_485230` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&(*v49)->gbChain1DNode + 24))(*v49, 0)` |
| `CCBUI::Destroy_64D0` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pAttackSequenBack->UIWnd + 20))(m_pAttackSequenBack, 1)` |
| `CCBUI::Destroy_64D0` | inline | `UIProgressBar` | 20 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int))(*(_DWORD *)&v5->UIWnd + 20))(v5, 1)` |
| `CCBUI::Destroy_64D0` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBUI::Destroy_64D0` | inline | `UIStaticCB` | 20 | self_arg_mismatch | `(*(void ( **)(UIStaticCB *, int))(*(_DWORD *)&m_pTrickName->UIWnd + 20))(m_pTrickName, 1)` |
| `CCBUI::Destroy_64D0` | inline | `CCBControlWindow` | 20 | self_arg_mismatch | `(*(void ( **)(CCBControlWindow *, int))(*(_DWORD *)&(*p_m_pMain)->UIWnd + 20))(*p_m_pMain, 1)` |
| `CCBUI::Destroy_9F50` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&(*m_pBattleFieldAttr)->UIWnd + 20))(*m_pBattleFieldAttr, 1)` |
| `UIListBox::OnMessage_E480` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `CCBItemWindow::CCBItemWindow_Destroy` | inline | `signed __int32` | 20 | no_vtables_declaration | `(*(void ( **)(signed __int32, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBItemWindow::Create` | inline | `signed __int32` | 28 | no_vtables_declaration | `(*(void ( **)(signed __int32, int, int *, CCBItemWindow *, int, _DWORD))(*(_DWORD *)*p_m_nActivePage + 28))( *p_m_nActivePage, 216, pRect, this, g_nUnkDataTable[24], 0)` |
| `CCBItemWindow::Destroy` | inline | `signed __int32` | 20 | no_vtables_declaration | `(*(void ( **)(signed __int32, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBParabolaWindow::~CCBParabolaWindow` | inline | `unsigned __int32` | 20 | no_vtables_declaration | `(*(void (**)(unsigned __int32, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBParabolaWindow::Cleanup` | inline | `unsigned __int32` | 20 | no_vtables_declaration | `(*(int ( **)(unsigned __int32, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBSkillWindow::Create` | inline | `unsigned __int32` | 16 | no_vtables_declaration | `(*(void ( **)(unsigned __int32, int, int *, CCBSkillWindow *))(*(_DWORD *)p_m_fontcolor->Color + 16))( p_m_fontcolor->Color, 517, pRect, this)` |
| `CCBStage::RunActiveTask` | inline | `unsigned __int32` | 16 | no_vtables_declaration | `(*(void ( **)(unsigned __int32, _DWORD))(*(_DWORD *)inited[1].dwMagicID[1][3] + 16))( inited[1].dwMagicID[1][3], 0)` |
| `CCBUI::LineMove` | inline | `signed __int32` | 28 | no_vtables_declaration | `(*(int ( **)(signed __int32, POINT *, int, CCBUI *, int, _DWORD))(*(_DWORD *)v5 + 28))( v5, pEnd, v10, this, v11, 0)` |
| `CGameData::Cleanup` | inline | `signed __int32` | 20 | no_vtables_declaration | `(*(void ( **)(signed __int32, int))(*(_DWORD *)m_nMode + 20))(m_nMode, 1)` |
| `CGameData::SceneUpdate` | inline | `signed __int32` | 4 | no_vtables_declaration | `(*(int ( **)(signed __int32))(*(_DWORD *)m_nSceneLoadParam + 4))(m_nSceneLoadParam)` |
| `LineupUI::OnMessage` | inline | `signed __int32` | 24 | no_vtables_declaration | `(*(void ( **)(signed __int32, _DWORD))(*(_DWORD *)this->m_CtrlPlank[11].m_Dw.m_bvisible + 24))( this->m_CtrlPlank[11].m_Dw.m_bvisible, 0)` |
| `MainEquipUI::HandleMessage` | inline | `unsigned __int32` | 24 | no_vtables_declaration | `(*(int ( **)(unsigned __int32, int, _DWORD, _DWORD))(*(_DWORD *)m_id + 24))(m_id, 1000, 0, 0)` |
| `RenderTarget::UpdateParticleEffect` | inline | `signed __int32` | 20 | no_vtables_declaration | `(*(int ( **)(signed __int32))(*(_DWORD *)this->m_nDefaultH + 20))(this->m_nDefaultH)` |
| `RenderTarget::Stop` | inline | `signed __int32` | 16 | no_vtables_declaration | `(*(void ( **)(signed __int32, _DWORD))(*(_DWORD *)this->m_nDefaultH + 16))(this->m_nDefaultH, 0)` |
| `SceneMgr::RenderAll` | inline | `signed __int32` | 24 | no_vtables_declaration | `(*(int ( **)(signed __int32))(*(_DWORD *)*v1 + 24))(*v1)` |
| `SceneMgr::RenderUpdate` | inline | `signed __int32` | 16 | no_vtables_declaration | `(*(int ( **)(signed __int32))(*(_DWORD *)*v1 + 16))(*v1)` |
| `UIBigMap::LoadScene` | inline | `signed __int32` | 24 | no_vtables_declaration | `(*(void ( **)(signed __int32, _DWORD))(*(_DWORD *)this->bkWndY + 24))(this->bkWndY, 0)` |
| `UIBigMap::RenderRole` | inline | `signed __int32` | 16 | no_vtables_declaration | `(*(void ( **)(signed __int32, _DWORD))(*(_DWORD *)this->m_bcreateok + 16))(this->m_bcreateok, 0)` |
| `UIProgressBar::Render` | inline | `signed __int32` | 16 | no_vtables_declaration | `(*(void ( **)(signed __int32, _DWORD))(*(_DWORD *)*v19 + 16))(*v19, 0)` |
| `UIProgressBar::CheckRayHitRole` | inline | `signed __int32` | 20 | no_vtables_declaration | `(*(void ( **)(signed __int32))(*(_DWORD *)*p_m_progress + 20))(*p_m_progress)` |
| `UIScene::CheckMouseHit` | inline | `signed __int32` | 24 | no_vtables_declaration | `(*(void ( **)(signed __int32, int, _DWORD, _DWORD))(*(_DWORD *)m_nViewW + 24))( m_nViewW, 1019, LODWORD(this->m_fScaleY), (__int64)*((float *)&this->m_hTexture + 6))` |
| `UIScene::Destroy` | inline | `signed __int32` | 20 | no_vtables_declaration | `(*(void ( **)(signed __int32, int))(*(_DWORD *)m_nClipX + 20))(m_nClipX, 1)` |
| `UIScenePanel::PostRender` | inline | `signed __int32` | 4 | no_vtables_declaration | `(*(void ( **)(signed __int32, UIScenePanel *))(*(_DWORD *)m_hSettingsUI + 4))(m_hSettingsUI, this)` |
| `UIScenePanel::StopAllSounds` | inline | `signed __int32` | 8 | no_vtables_declaration | `(*(void ( **)(signed __int32, _DWORD, int))(*(_DWORD *)this->m_hSettingsUI + 8))( this->m_hSettingsUI, LODWORD(fFade), nFlags)` |
| `UITitle::RunFrame` | inline | `signed __int32` | 4 | no_vtables_declaration | `(*(int ( **)(signed __int32))(*(_DWORD *)m_hEffect + 4))(m_hEffect)` |
| `UITitle_ArcSave::Destroy` | inline | `signed __int32` | 20 | no_vtables_declaration | `(*(void ( **)(signed __int32, int))(*(_DWORD *)m_needscriptdel + 20))(m_needscriptdel, 3)` |
| `UITitle_ArcSave::Render` | inline | `signed __int32` | 4 | no_vtables_declaration | `(*(void ( **)(signed __int32))(*(_DWORD *)this->m_YesNo.m_childs.m_needscriptdel + 4))(this->m_YesNo.m_childs.m_needscriptdel)` |
| `UITitle_ArcSave::ProcessPageAction` | inline | `signed __int32` | 8 | no_vtables_declaration | `(*(void ( **)(signed __int32, struct PalScript *, int))(*(_DWORD *)this->m_YesNo.m_childs.m_needscriptdel + 8))( this->m_YesNo.m_childs.m_needscriptdel, p, nVal)` |
| `::SingletonThunk_00404590` | inline | `IDirectInputDevice8` | 8 | no_vtables_declaration | `(*(void ( **)(IDirectInputDevice8 *))(*(_DWORD *)g_Input.m_lpDIDKeyboard + 8))(g_Input.m_lpDIDKeyboard)` |
| `::SingletonThunk_00404590` | inline | `IDirectInput8` | 8 | no_vtables_declaration | `(*(void ( **)(IDirectInput8 *))(*(_DWORD *)g_Input.m_lpDI + 8))(g_Input.m_lpDI)` |
| `::UIAnimateCtrlEX_Render` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)(v1 + 748) + 4))(v1 + 748)` |
| `::$E68` | inline | `_DWORD` | 12 | non_class_hint | `(*(void ( **)(_DWORD))(*(_DWORD *)*v3 + 12))(*v3)` |
| `RenderTarget::RenderToTexture` | inline | `float` | 260 | self_arg_mismatch | `(*(void ( **)(float, _DWORD, _DWORD))(*(_DWORD *)LODWORD(xy) + 260))( _pal3_coerce_f32(LODWORD(xy)), 0, *(_DWORD *)(*((_DWORD *)&v1[1814].m_nTodo_028 + *((_DWORD *)v48 + 87)) + 84)` |
| `CCBRoleState::~CCBRoleState` | inline | `CCBUIPanel` | 32 | self_arg_mismatch | `(*(void (**)(CCBUIPanel *, _DWORD, int *, CCBRoleState *, int *, int))(*(_DWORD *)&v6->UIWnd + 32))( v6, *(int *)((char *)&dword_56B294 + i * 4), &v14, this, &this->m_bLockPropUI, ` |
| `CCBUI::InitResultPanels` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBUI *))(*(_DWORD *)&v4->UIWnd + 16))(v4, 800, &v8, this)` |
| `CCBUI::SetupAIWindow` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, CCBUI *, int))(*(_DWORD *)v5 + 16))( v5, g_nItemTypeBase[v2], &v68, this, v67)` |
| `CCBUI::SetupAIWindow` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBUI *))(*(_DWORD *)&v12->UIWnd + 16))( v12, v13, &v68, this)` |
| `CCBUI::SetupAIWindow` | inline | `UIProgressBar` | 16 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int, int *, CCBUI *))(*(_DWORD *)&v20->UIWnd + 16))( v20, 20, &v68, this)` |
| `CCBUI::SetupAIWindow` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, CCBUI *))(*(_DWORD *)&v21->UIWnd + 16))( v21, g_nSkillTabIDs[v17], &v68, this)` |
| `CCBUI::SetupAIWindow` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, int, int *, CCBUI *))(*(_DWORD *)*(v24 - 11) + 16))( *(v24 - 11), 79, &v68, this)` |
| `CGameData::InitItems` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, _DWORD, tagRECT *, CGameData *))(*(_DWORD *)&p_m_pStartScene->UIWnd + 16))( p_m_pStartScene, 0, &pRect, this)` |
| `CUtil::Update` | inline | `CUtil` | 24 | self_arg_mismatch | `(*(void ( **)(CUtil *, int, int, _DWORD))(*(_DWORD *)&this->m_bCanWarp + 24))(this, 1000, 1, 0)` |
| `CUtil::Update` | inline | `char` | 24 | non_class_hint | `(*(void ( **)(char *, int, _DWORD, _DWORD))(*(_DWORD *)m_pBattleSystem + 24))( m_pBattleSystem, 1000, 0, 0)` |
| `CUtil::Update` | inline | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, _DWORD, _DWORD))(*(_DWORD *)v9 + 24))(1000, 0, 0)` |
| `CUtil::Update` | inline | `PropUI` | 24 | self_arg_mismatch | `(*(void ( **)(PropUI *, int, _DWORD, _DWORD))(*(_DWORD *)&m_pPropUI->UIWnd + 24))( m_pPropUI, 1000, 0, 0)` |
| `Combat::CombatEffectUpdate` | inline | `_DWORD` | 20 | non_class_hint | `(*(void ( **)(_DWORD, int, int))(*(_DWORD *)*v7 + 20))(*v7, v2[78], v2[79])` |
| `EquipUI::InitEquipUI` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, _DWORD *, EquipUI *, char *, int, int))(v66 + 28))( &this[3].m_TempData[2].ModelID[18], &byte_A00564, v109, this, aUiGamemainuiSw_9, 1, v65)` |
| `LineupUI::InitListView` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, LineupUI *))(v7 + 16))( &this->m_btnPar2[6][5]._texName[236], 769, v110, this)` |
| `LineupUI::InitListView` | inline | `float` | 16 | non_class_hint | `(*(void ( **)(float *, int, _DWORD *, LineupUI *))(*(_DWORD *)p_y + 16))(p_y, v14, v99, this)` |
| `LineupUI::InitListView` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, int *, char *, _DWORD, LineupUI *))(v23 + 28))( &this->m_btnPar2[9][3]._texName[236], 769, &v93, aUiFlexBarTga, 0, this)` |
| `LineupUI::InitListView` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int, unsigned int *, LineupUI *, _DWORD, int, int))(*(_DWORD *)&this->m_btnPar2[10][2]._texName[20] + 28))( &this->m_btnPar2[10][2]._texName[20], 774, &this->` |
| `LineupUI::InitListView` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int, gbColorQuad *, LineupUI *, char *, _DWORD, int))(*(_DWORD *)&this->m_btnPar2[11][6]._texName[40] + 28))( 822, &this->m_btnPar2[11][5]._element.m_fontcolor, this,` |
| `LineupUI::InitListView` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void ( **)(_BYTE *, _DWORD, _DWORD *, LineupUI *, char *, _DWORD, int))(v53 + 28))( &this->m_btnPar2[8][2].m_bGetBottom, 0, v81, this, aUiGamemainuiEq_1, 0, v54)` |
| `LineupUI::InitListView` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void ( **)(_BYTE *, int, int *, LineupUI *))(v58 + 16))( &this->m_btnPar2[12][3].m_iscolorfade, 790, &v84, this)` |
| `LineupUI::InitListView` | inline | `_BYTE` | 16 | non_class_hint | `(*(void ( **)(_BYTE *, int, _DWORD *, LineupUI *))(*(_DWORD *)&this->m_btnPar2[7][5].m_isSubA + 16))( &this->m_btnPar2[7][5].m_isSubA, 801, v88, this)` |
| `LineupUI::Render3DModels` | inline | `LineupUI` | 24 | self_arg_mismatch | `(*(void ( **)(LineupUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `LineupUI::ProcessMouseInput` | inline | `LineupUI` | 24 | self_arg_mismatch | `(*(void ( **)(LineupUI *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1001, 822, 0)` |
| `MainEquipUI::CreateUI` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, _DWORD *, MainEquipUI *, char *, _DWORD, int))(*(_DWORD *)&this->me_Role[1].m_EquipAdorn1.m_caption[68] + 28))( &this->me_Role[1].m_EquipAdorn1.m_capti` |
| `MainEquipUI::CreateUI` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, _DWORD *, MainEquipUI *, char *, _DWORD, int))(v4 + 28))( &this->me_Role[1].m_EquipAdorn2.m_caption[68], &byte_A00605, v79, this, aUiGamemainuiJu_2, 0,` |
| `MainEquipUI::CreateUI` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, int *, int *, MainEquipUI *))(*(_DWORD *)&v61->UIWnd + 16))( v61, &byte_A00602, &v75, this)` |
| `MainEquipUI::CreateUI` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int *, int *, MainEquipUI *))(v67 + 16))( &this->me_Role[1].m_EquipShoes.m_caption[108], &byte_A00602, &v75, this)` |
| `MainPropUI::CreateCoverTemplate` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void ( **)(_BYTE *, int, _DWORD *, MainPropUI *))(v2 + 16))( &this->m_btnPar[10][6]._isActive, 161, v44, this)` |
| `MainPropUI::CreateCoverTemplate` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, MainPropUI *))(v5 + 16))( &this->m_btnPar[10][6]._texName[120], 161, v44, this)` |
| `MainPropUI::CreateCoverTemplate` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, char *, MainPropUI *, char *, int, int))(*(_DWORD *)&this->m_btnPar[11][1].m_iscolorfade + 28))( &byte_A00104, &this->m_btnPar[11][5]._texName[168], this, aUiG` |
| `MainPropUI::CreateCoverTemplate` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, char *, MainPropUI *, char *, int, int))(*(_DWORD *)&this->m_btnPar[11][0]._texName[184] + 28))( &this->m_btnPar[11][0]._texName[184], &byte_A00103, &t` |
| `MatrixStack::BeginSceneWithRotation` | inline | `MatrixStack` | 16 | self_arg_mismatch | `(*(void ( **)(MatrixStack *, _DWORD))(*(_DWORD *)&this[2] + 16))(this + 2, 0)` |
| `MiniGame2Scene::UpdateMiniGame2` | inline | `MiniGame2Scene` | 20 | no_vtables_declaration | `(*(void ( **)(MiniGame2Scene *))(*(_DWORD *)v3 + 20))(v3)` |
| `MiniGame2Scene::UpdateMiniGame2` | inline | `MiniGame2Scene` | 20 | self_arg_mismatch | `(*(void ( **)(MiniGame2Scene *))(*(_DWORD *)&this[834] + 20))(this + 834)` |
| `Object3D::RenderTransformed` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)this[6].m_rotDstMode + 16))(this[6].m_rotDstMode, 0)` |
| `Object3D::RenderTransformed` | inline | `Object3D` | 12 | self_arg_mismatch | `(*(void ( **)(Object3D *, _DWORD))(*(_DWORD *)&this->m_isLoadObj + 12))(this, 0)` |
| `PAL3::DispatchModeCommand` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, int, _DWORD))(*(_DWORD *)v3 + 24))(v3, 1000, 1, 0)` |
| `RoleSystem::InitAllSystems` | inline | `float` | 16 | non_class_hint | `(*(void ( **)(float *, int *, int *, RoleSystem *))(*(_DWORD *)p_m_fCachePosX + 16))( p_m_fCachePosX, &byte_ABC00C, &v18, this)` |
| `RoleSystem::InitAllSystems` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int *, int *, RoleSystem *))(*(_DWORD *)&p_m_StaticSlotArray->UIWnd + 16))( p_m_StaticSlotArray, &byte_ABC00D, &v18, this)` |
| `SystemUI::LayoutWidgets` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, SystemUI *))(v5 + 16))(&this->m_par[4][4]._texName[84], 161, v43, this)` |
| `SystemUI::LayoutWidgets` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, int, _DWORD *, SystemUI *))(*(_DWORD *)&this->m_par[4][4]._texName[236] + 16))( &this->m_par[4][4]._texName[236], 161, v43, this)` |
| `SystemUI::LayoutWidgets` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int *, char *, SystemUI *, char *, int, int))(*(_DWORD *)&this->m_par[4][6]._texName[252] + 28))( &byte_A00105, &this->m_par[5][3]._texName[132], this, aUiGamemainuiC` |
| `SystemUI::LayoutWidgets` | inline | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, char *, SystemUI *, char *, int, unsigned int))(*(_DWORD *)&this->m_par[4][5]._texName[148] + 28))( &this->m_par[4][5]._texName[148], &byte_A00103, &th` |
| `SystemUI::LayoutWidgets` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, char *, SystemUI *, char *, int, int))(v33 + 28))( &this->m_par[5][2]._texName[220], &byte_A00110, &this->m_par[5][3]._texName[132], this, aUiGamemainu` |
| `TaskBookUI::CreateEntry` | vftable_local | `char` | 16 | non_class_hint | `(*(int ( **)(char *, _DWORD, tagRECT *, TaskBookUI *))(v7 + 16))( this->m_OutFrameR.m_text, 0, p_rc, this)` |
| `TaskBookUI::CreateEntry` | vftable_local | `char` | 28 | non_class_hint | `(*(int ( **)(char *, int *, int *, TaskBookUI *, char *, _DWORD, int))(v16 + 28))( &this->m_btnPar2[14][0]._texName[200], &byte_A00702, &v47, this, aUiGamemainuiSy_1, 0, refreshed)` |
| `UIFrameWnd::OnPaintUpdate` | inline | `UIFrameWnd` | 24 | self_arg_mismatch | `(*(int ( **)(UIFrameWnd *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1000, 1, 0)` |
| `UIFrameWnd::OnPaintUpdate` | inline | `int` | 24 | self_arg_mismatch | `(*(int ( **)(int, _DWORD, _DWORD))(*(_DWORD *)top + 24))(1000, 0, 0)` |
| `UIFrameWnd::OnPaintUpdate` | inline | `LONG` | 24 | non_class_hint | `(*(int ( **)(LONG, int, _DWORD, _DWORD))(*(_DWORD *)v6 + 24))(v6, 1000, 0, 0)` |
| `UIGameFrm::Destroy` | inline | `int` | 12 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)this[6].m_ChatRest.mbWidth + 12))(this[6].m_ChatRest.mbWidth)` |
| `UIGameFrm::Destroy` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)mbWidth + 20))(mbWidth, 1)` |
| `UIGameFrm::Destroy` | inline | `unsigned int` | 20 | non_class_hint | `(*(int ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `UIGameFrm::Destroy` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)left + 20))(left, 1)` |
| `::_todo_541210` | inline | `float` | 8 | non_class_hint | `(*(int ( **)(float *))(*(_DWORD *)v26 + 8))(v26)` |
| `::_todo_541210` | inline | `int` | 16 | self_arg_mismatch | `(*(void ( **)(int *, _DWORD, _DWORD, int, int))(*(_DWORD *)v26 + 16))( &v28, LODWORD(v16), LODWORD(v17), 1176256512, 1176256512)` |
| `::_todo_541590` | inline | `gbGfxManager` | 100 | slot_out_of_range | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 100))( gfxMgr, *(_DWORD *)(result + 4 * param_1))` |
| `UITitle::RunFrame` | inline | `PalScriptMgr` | 4 | no_idb_vtbl_struct | `(*(int ( **)(PalScriptMgr *))(*(_DWORD *)m_hEffect + 4))(m_hEffect)` |
| `CCBUI::InitSkillUI` | inline | `PalScript` | 28 | slot_out_of_range | `(*(void ( **)(PalScript *, const char *, int *, CCBUI *, char *, _DWORD, int))(*(_DWORD *)v21 + 28))( v21, *v20, &v55, this, aSubgameApprais_5, 0, v19)` |
| `CCBControlWindow::Create` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIButton *, int, tagRECT *, CCBControlWindow *, int, _DWORD))(*(_DWORD *)&v7->UIWnd + 28))( v7, nCtrlID, rc, this, nDataIdx, 0)` |
| `CCBStage::EditorUpdate` | inline | `gbGeomNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&this->m_pScene->m_pPointer->gbChain1DNode + 16))( this->m_pScene->m_pPointer, 0)` |
| `CCBStage::EditorUpdate` | inline | `gbVisNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbVisNode *))(*(_DWORD *)&this->m_pScene->m_pLights->gbChain1DNode + 16))(this->m_pScene->m_pLights)` |
| `CEffBink::slot_5` | inline | `CTaskTpl_tagEffTaskParam_CEffBink` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffBink *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v1->_tail_000 + 4))( v1, *(_DWORD *)(*v3 + v5), *(_DWORD *)(*v3 + v5 + 4), 0)` |
| `CEffCylinder::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffCylinder` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffCylinder *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7 ` |
| `CEffExplosive::CreateOnePartical` | inline | `CTaskTpl_tagEffTaskParam_CEffExplosive` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffExplosive *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7` |
| `CEffGrid::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffGrid` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffGrid *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v11 + v13), *(_DWORD *)(*(_DWORD *)v11 + v13 ` |
| `CEffMeteor::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffMeteor` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffMeteor *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7 + ` |
| `CEffModel::CreateEffect` | inline | `gbGeomNode` | 24 | self_arg_mismatch | `(*(int ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 24))(m_pGeomNode, 0)` |
| `CEffModel::UpdateEffect` | inline | `CTaskTpl_tagEffTaskParam_CEffModel` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffModel *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4 + 4))( v4, *(_DWORD *)(*v6 + v8), *(_DWORD *)(*v6 + v8 + 4), 0)` |
| `CEffModel::UpdateEffect` | inline | `gbGeomNode` | 20 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 20))(m_pGeomNode)` |
| `CEffQuad::UpdateFrame_5` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)p_m_bActive + 4))( p_m_bActive, *(_DWORD *)(*(_DWORD *)v18 + v19), *(_DWORD *)(*(_DWORD *)v18 + v19 + 4), 0)` |
| `CEffgbParticle::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffgbParticle` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffgbParticle *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*v7 + v9), *(_DWORD *)(*v7 + v9 + 4), 0)` |
| `EffCallBackNode::UpdatePost` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `::SceneUpdate` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_nSceneLoadParam + 4))(m_nSceneLoadParam)` |
| `::SceneUpdate` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, int, int))(*(_DWORD *)_this->m_pGameObj + 8))(_this->m_pGameObj, nVal, nVal2)` |
| `::SceneUpdate` | inline | `SceneObj` | 8 | self_arg_mismatch | `(*(int ( **)(SceneObj *, int, bool))(*(_DWORD *)&_this->m_pSceneObjRef->UIWnd + 8))( _this->m_pSceneObjRef, nVal, v6 == 0)` |
| `Actor::ResetMatrix` | inline | `float` | 16 | self_arg_mismatch | `(*(void ( **)(float, _DWORD))(*(_DWORD *)LODWORD(m_fMatrixParamB) + 16))( _pal3_coerce_f32(LODWORD(m_fMatrixParamB)), 0)` |
| `Actor::ResetMatrix` | inline | `Actor` | 12 | self_arg_mismatch | `(*(void ( **)(Actor *, _DWORD))(*(_DWORD *)&this->m_actarray_type + 12))(this, 0)` |
| `CEffQuad::Cleanup_0` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)p_m_bActive + 4))( p_m_bActive, *(_DWORD *)(*(_DWORD *)v18 + v19), *(_DWORD *)(*(_DWORD *)v18 + v19 + 4), 0)` |
| `ArraySlots::ShowClipped` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(int ( **)(int, int, _DWORD))(v3 + 24))(1000, nFlags, 0)` |
| `CCBFiveNimbusWindow::Destroy_9F50` | inline | `UIButtonEX` | 20 | self_arg_mismatch | `(*(void ( **)(UIButtonEX *, int))(*(_DWORD *)&(*v2)->UIWnd + 20))(*v2, 1)` |
| `CCBFiveNimbusWindow::Destroy_9F50` | inline | `float` | 20 | self_arg_mismatch | `(*(void ( **)(float, int))(*(_DWORD *)LODWORD(fWaitTime) + 20))(_pal3_coerce_f32(LODWORD(fWaitTime)), 1)` |
| `CCBFiveNimbusWindow::Destroy_9F50` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBLineupWindow::Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBLineupWindow::Destroy` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonAttack->UIWnd + 20))(m_pButtonAttack, 1)` |
| `CCBLineupWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBProtectWindow::Destroy_64D0` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBProtectWindow::Destroy_64D0` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&(*p_m_pWHFace)->UIWnd + 20))(*p_m_pWHFace, 1)` |
| `CCBProtectWindow::Destroy_64D0` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v5 + 20))(v5, 1)` |
| `CCBProtectWindow::Destroy_64D0` | inline | `UIButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIButton *, int))(*(_DWORD *)&(*v6)->UIWnd + 20))(*v6, 1)` |
| `CCBResultWindow::ProcessInput` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1009, this->m_id, LOWORD(pt.x) \| (LOWORD(pt.y) << 16))` |
| `CCBSkillWindow::Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBSkillWindow::Destroy` | inline | `UIListBox` | 20 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int))(*(_DWORD *)&v4->UIWnd + 20))(v4, 1)` |
| `CCBSkillWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v5 + 20))(v5, 1)` |
| `CCBSkillWindow::Destroy` | inline | `unsigned int` | 20 | non_class_hint | `(*(void ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBSkillWindow::Destroy` | inline | `LONG` | 20 | non_class_hint | `(*(void ( **)(LONG, int))(*(_DWORD *)left + 20))(left, 1)` |
| `CCBUI::_CCBParabolaWindow` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&v2->UIWnd + 20))(v2, 1)` |
| `CCBUI::Destroy` | inline | `UIStatic` | 4 | self_arg_mismatch | `(*(void ( **)(UIStatic *))(*(_DWORD *)&v2->UIWnd + 4))(v2)` |
| `CEffExplosive::sub_4C7150` | inline | `CTaskTpl_tagEffTaskParam_CEffExplosive` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffExplosive *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7` |
| `CEffModel::sub_4CFE20` | inline | `gbGeomNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 24))(m_pGeomNode, 0)` |
| `CEffModel::sub_4CFFB0` | inline | `CTaskTpl_tagEffTaskParam_CEffModel` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffModel *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CEffModel::sub_4CFFB0` | inline | `gbGeomNode` | 20 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 20))(m_pGeomNode)` |
| `CEffQuad::Cleanup` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)p_m_bActive + 4))( p_m_bActive, *(_DWORD *)(*(_DWORD *)v18 + v19), *(_DWORD *)(*(_DWORD *)v18 + v19 + 4), 0)` |
| `EffCallBackNode::sub_4C3570` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `EffMultiPassNode::sub_4C29A0` | inline | `CTaskTpl_tagEffTaskParam_CEffBink` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffBink *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `RoleCameraCtrl::HideAll` | inline | `int` | 12 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v3 + 12))(v3)` |
| `ScreenEffectNode::RenderTransformed` | inline | `ScreenEffectNode` | 12 | self_arg_mismatch | `(*(void ( **)(ScreenEffectNode *, _DWORD))(*(_DWORD *)&this->gbChain1DNode + 12))(this, 0)` |
| `UI3DModelNode::ResetMatrix` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)m_nTodo_0F0 + 16))(m_nTodo_0F0, 0)` |
| `UI3DModelNode::ResetMatrix` | inline | `UI3DModelNode` | 12 | self_arg_mismatch | `(*(void ( **)(UI3DModelNode *, _DWORD))(*(_DWORD *)&this->gbChain1DNode + 12))(this, 0)` |
| `UIFrameContainer::Update_2AD0` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v9 + 24))(v9, 1003, *((_DWORD *)this + 3), 0)` |
| `UIScenePanel::Update` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIScenePanel::ProcessMessage` | inline | `UIWnd` | 24 | slot_out_of_range | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIScenePanel::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v3 + 20))(v3, 1)` |
| `UIWnd::RenderText` | inline | `UIWnd` | 12 | name_not_declared_for_class | `(*(void ( **)(UIWnd *))(*(_DWORD *)this + 12))(this)` |
| `::RenderText` | inline | `UIWnd` | 12 | name_not_declared_for_class | `(*(void ( **)(UIWnd *))(*(_DWORD *)_this + 12))(_this)` |
| `ArraySlots::RenderText` | inline | `UIWnd` | 12 | name_not_declared_for_class | `(*(void ( **)(UIWnd *))(*(_DWORD *)this + 12))(this)` |
| `CCBLineupWindow::Destroy` | inline | `CCBUI` | 20 | self_arg_mismatch | `(*(int ( **)(CCBUI *, int))(*(_DWORD *)&m_pUI->UIWnd + 20))(m_pUI, 1)` |
| `CEffQuad::Cleanup` | inline | `CTaskTpl_tagEffTaskParam_CEffQuad` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffQuad *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v13 + v14), *(_DWORD *)(*(_DWORD *)v13 + v14 ` |
| `CEffShock::Initialize` | inline | `CTaskTpl_tagEffTaskParam_CEffShock` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffShock *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v5), *(_DWORD *)(*v4 + v5 + 4), 0)` |
| `ArraySlots::RenderText` | inline | `ArraySlots` | 12 | name_not_declared_for_class | `(*(void ( **)(ArraySlots *))(*(_DWORD *)this + 12))(this)` |
| `CCBItemWindow::Destroy_A880` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&(*p_m_pDescription)->UIWnd + 20))( *p_m_pDescription, 1)` |
| `CCBItemWindow::Destroy_A880` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(int ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonTreasure->UIWnd + 20))( m_pButtonTreasure, 1)` |
| `CCBItemWindow::Destroy_A880` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBResultWindow::ProcessInput` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1009, this->m_id, LOWORD(pt.x) \| (LOWORD(pt.y) << 16))` |
| `CEffExplosive::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffExplosive` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffExplosive *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7` |
| `CEffModel::ResetState` | inline | `gbGeomNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 24))(m_pGeomNode, 0)` |
| `CEffModel::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffModel` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffModel *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CEffModel::UpdateFrame` | inline | `gbGeomNode` | 20 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *))(*(_DWORD *)&m_pGeomNode->gbChain1DNode + 20))(m_pGeomNode)` |
| `EffCallBackNode::?UpdatePost` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v1 + 4))( v1, *(_DWORD *)(*v3 + v5), *(_DWORD *)(*v3 + v5 + 4), 0)` |
| `EffMultiPassNode::?UpdateInternal` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v1 + 4))( v1, *(_DWORD *)(*v3 + v5), *(_DWORD *)(*v3 + v5 + 4), 0)` |
| `MainEquipUI::HandleMessage` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(int ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)m_pfather + 24))(m_pfather, 1000, 0, 0)` |
| `SaleUI::_todo_0046B4B0` | inline | `SaleUI` | 24 | self_arg_mismatch | `(*(void ( **)(SaleUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `UIAnimateCtrlEX::StepAnimation` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(int ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, *((_DWORD *)&this->UIAnimateCtrl + 43))` |
| `UIAnimateCtrlEX::NextFrame` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(int ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, *((_DWORD *)&this->UIAnimateCtrl + 43))` |
| `UICaption::Update2` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1021, this->m_id, 1)` |
| `UIListBox::OnMessage_E480` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::LoadListItems` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::Update` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::ProcessSelection` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(int ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, result)` |
| `UIMap::ProcessHitTest` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, LONG))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, this[1].m_rect.top)` |
| `UIProgressBar::CheckRayHitRole` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)v24 + 24))( v24, 1016, this->m_id, v22)` |
| `UIPushButton::Update` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)v6 + 24))(v6, 1021, this->m_id, 1)` |
| `UIScenePanel::Update` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIScenePanel::ProcessMessage` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIWnd::HitTest` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `UIWnd::SetRect` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(int ( **)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `ArraySlots::RenderText` | inline | `ArraySlots` | 12 | no_vtables_declaration | `(*(void ( **)(ArraySlots *))(*(_DWORD *)this + 12))(this)` |
| `EffAudioNode::?UpdateInternal` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v1 + 4))( v1, *(_DWORD *)(*v3 + v5), *(_DWORD *)(*v3 + v5 + 4), 0)` |
| `EffCallBackNode::UpdatePost(float)` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v1 + 4))( v1, *(_DWORD *)(*v3 + v5), *(_DWORD *)(*v3 + v5 + 4), 0)` |
| `EffMultiPassNode::UpdateInternal` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `::RenderText` | inline | `int` | 12 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)_this + 12))(_this)` |
| `CEffSParticle::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffSParticle` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffSParticle *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `EffAudioNode::UpdateInternal` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `AStarPathFinder::TryExpand` | inline | `AStarPathFinder` | 4 | name_not_declared_for_class | `(*(int ( **)(AStarPathFinder *, int, int))(*(_DWORD *)this + 4))(this, nTileX, nTileY)` |
| `AStarPathFinder::TryExpand` | inline | `AStarPathFinder` | 8 | name_not_declared_for_class | `(*(void ( **)(AStarPathFinder *, int, int))(*(_DWORD *)this + 8))(this, nTileX, nTileY)` |
| `AStarPathFinder::UpdateNeighbors` | inline | `AStarPathFinder` | 8 | name_not_declared_for_class | `(*(unsigned __int8 ( **)(AStarPathFinder *, _DWORD, _DWORD))(*(_DWORD *)this + 8))( this, *(_DWORD *)(v4 + 12), *(_DWORD *)(v4 + 16))` |
| `CameraCtrl::CreateCameraUI` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, int *, void **, CameraCtrl *))(*(_DWORD *)&v17->UIWnd + 16))( v17, &byte_A00001, &this[13].m_nViewBase + 6, this)` |
| `CameraCtrl::CreateCameraUI` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int *, int *, CameraCtrl *))(*(_DWORD *)&v35->UIWnd + 16))( v35, &byte_A00001, &v93, this)` |
| `CameraCtrl::CreateCameraUI` | vftable_local | `char` | 28 | non_class_hint | `(*(void ( **)(char *, int *, _DWORD *, CameraCtrl *, char *, int, int))(v40 + 28))( &this[58].m_szCamPath[196], &byte_A00226, v65, this, aUiGamemainuiMa_9, 1, v41)` |
| `UI3DCtrl::LoadModel` | inline | `float` | 40 | self_arg_mismatch | `(*(void ( **)(float, int))(*(_DWORD *)LODWORD(v4) + 40))(_pal3_coerce_f32(LODWORD(v4)), 3)` |
| `UIAnimateCtrlEX::Render` | inline | `UITextArea` | 4 | self_arg_mismatch | `(*(void ( **)(UITextArea *))(*(_DWORD *)&this->m_TextArea.UIWnd + 4))(&this->m_TextArea)` |
| `UITitle_BBTY::CreateFromScript` | vftable_local | `char` | 16 | non_class_hint | `(*(void ( **)(char *, _DWORD, tagRECT *, UITitle_BBTY *))(v4 + 16))(&this->buf[208], 0, &pRect, this)` |
| `UITitle_BBTY::CreateFromScript` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, _DWORD, tagRECT *, UITitle_BBTY *))(*(_DWORD *)&v9->UIWnd + 16))( v9, 0, &pRect, this)` |
| `UITitle_JDHY::HandleNavigation` | inline | `UITitle_JDHY` | 24 | self_arg_mismatch | `(*(int ( **)(UITitle_JDHY *, int, int *, _DWORD))(*(_DWORD *)&this->UIWnd + 24))( this, 1001, &byte_A00704, 0)` |
| `CCBUI::DestroyUIResources` | inline | `UIStatic` | 4 | self_arg_mismatch | `(*(void ( **)(UIStatic *))(*(_DWORD *)&v2->UIWnd + 4))(v2)` |
| `CCCTData::Create_8770` | inline | `_BYTE` | 28 | non_class_hint | `(*(int ( **)(_BYTE *, int *, int *, CCCTData *, _DWORD, int, int))(*(_DWORD *)&this->m_Pool[1929].bLineMove + 28))( &this->m_Pool[1929].bLineMove, &byte_A00532, &p_DWORD, this, 0, ` |
| `CCCTData::Create_8770` | inline | `float` | 16 | non_class_hint | `(*(void ( **)(float *, __int16 *, int *, CCCTData *))(*(_DWORD *)p_fSwingFre + 16))( p_fSwingFre, &word_A00552, &v77, this)` |
| `CCCTData::Create_8770` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void ( **)(_BYTE *, int *, _DWORD *, CCCTData *, char *, _DWORD, int))(v24 + 28))( &this->m_Pool[1881].bStartCamValid, &byte_A00560, v67, this, aUiGamemainuiEq_1, 0, v25)` |
| `LineupUI::OnMessage_7bb0` | inline | `LineupUI` | 24 | self_arg_mismatch | `(*(void ( **)(LineupUI *, int, int, int))(*(_DWORD *)&this->UIWnd + 24))( this, 1007, 773, this->m_TimeMoney.m_bfocus)` |
| `Actor::InitBattleSystem` | vftable_local | `char` | 16 | non_class_hint | `(*(int ( **)(char *, char *, int *, Actor *))(v29 + 16))( &this[1].m_curact[19], &byte_A01B00, &v117, this)` |
| `CCBParabolaWindow::Destroy` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)*p_right + 20))(*p_right, 1)` |
| `CCBParabolaWindow::Destroy` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBParabolaWindow::Destroy` | inline | `UIListBox` | 20 | self_arg_mismatch | `(*(int ( **)(UIListBox *, int))(*(_DWORD *)&m_pItemList->UIWnd + 20))(m_pItemList, 1)` |
| `CCBParabolaWindow::Destroy` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBParabolaWindow::Destroy` | inline | `unsigned int` | 20 | non_class_hint | `(*(int ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBParabolaWindow::Destroy` | inline | `gbTexture` | 20 | self_arg_mismatch | `(*(int ( **)(gbTexture *, int))(*(_DWORD *)&m_pbktex->gbRefObject + 20))(m_pbktex, 1)` |
| `UIFrameContainer::Update` | inline | `int` | 24 | non_class_hint | `(*(void ( **)(int, int, _DWORD, _DWORD))(*(_DWORD *)v9 + 24))(v9, 1003, *((_DWORD *)this + 3), 0)` |
| `UIListBox::OnMessage` | inline | `UIWnd` | 24 | name_not_declared_for_class | `(*(void ( **)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIWnd::HideAll` | inline | `int` | 12 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v3 + 12))(v3)` |
| `CCBItemWindow::Destroy_9` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&(*p_m_pDescription)->UIWnd + 20))( *p_m_pDescription, 1)` |
| `CCBItemWindow::Destroy_9` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(int ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonTreasure->UIWnd + 20))( m_pButtonTreasure, 1)` |
| `CCBItemWindow::Destroy_9` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBControlWindow::HideAll` | inline | `UIButton` | 20 | self_arg_mismatch | `(*(int ( **)(UIButton *, int))(*(_DWORD *)&m_pButtonSkill->UIWnd + 20))(m_pButtonSkill, 1)` |
| `CCBControlWindow::HideAll` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBFiveNimbusWindow::HideAll` | inline | `UIButtonEX` | 20 | self_arg_mismatch | `(*(int ( **)(UIButtonEX *, int))(*(_DWORD *)&(*v3)->UIWnd + 20))(*v3, 1)` |
| `CCBFiveNimbusWindow::HideAll` | inline | `float` | 20 | self_arg_mismatch | `(*(int ( **)(float, int))(*(_DWORD *)LODWORD(fWaitTime) + 20))( _pal3_coerce_f32(LODWORD(fWaitTime)), 1)` |
| `CCBFiveNimbusWindow::HideAll` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v9 + 20))(v9, 1)` |
| `CCBItemWindow::HideAll_1` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&(*p_m_pDescription)->UIWnd + 20))( *p_m_pDescription, 1)` |
| `CCBItemWindow::HideAll_1` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(int ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonTreasure->UIWnd + 20))( m_pButtonTreasure, 1)` |
| `CCBItemWindow::HideAll_1` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBLineupWindow::HideAll` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v3 + 20))(v3, 1)` |
| `CCBLineupWindow::HideAll` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&v4->UIWnd + 20))(v4, 1)` |
| `CCBLineupWindow::HideAll` | inline | `CCBUI` | 20 | self_arg_mismatch | `(*(int ( **)(CCBUI *, int))(*(_DWORD *)&m_pUI->UIWnd + 20))(m_pUI, 1)` |
| `CCBParabolaWindow::HideAll` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)*p_right + 20))(*p_right, 1)` |
| `CCBParabolaWindow::HideAll` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBParabolaWindow::HideAll` | inline | `UIListBox` | 20 | self_arg_mismatch | `(*(int ( **)(UIListBox *, int))(*(_DWORD *)&m_pItemList->UIWnd + 20))(m_pItemList, 1)` |
| `CCBParabolaWindow::HideAll` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBParabolaWindow::HideAll` | inline | `unsigned int` | 20 | non_class_hint | `(*(int ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBParabolaWindow::HideAll` | inline | `gbTexture` | 20 | self_arg_mismatch | `(*(int ( **)(gbTexture *, int))(*(_DWORD *)&m_pbktex->gbRefObject + 20))(m_pbktex, 1)` |
| `CCBRoleState::~CCBRoleState` | inline | `float` | 32 | non_class_hint | `(*(void (**)(float *, _DWORD, int *, CCBRoleState *, int *, int))(*(_DWORD *)p_m_fLastDialogTime + 32))( p_m_fLastDialogTime, *(int *)((char *)&dword_56B294 + i * 4), &v14, this, &` |
| `CCBSkillWindow::HideAll` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBSkillWindow::HideAll` | inline | `UIListBox` | 20 | self_arg_mismatch | `(*(int ( **)(UIListBox *, int))(*(_DWORD *)&v5->UIWnd + 20))(v5, 1)` |
| `CCBSkillWindow::HideAll` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v6 + 20))(v6, 1)` |
| `CCBSkillWindow::HideAll` | inline | `unsigned int` | 20 | non_class_hint | `(*(int ( **)(unsigned int, int))(*(_DWORD *)Color + 20))(Color, 1)` |
| `CCBSkillWindow::HideAll` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)left + 20))(left, 1)` |
| `CCBUI::HideAll` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(int ( **)(UIStatic *, int))(*(_DWORD *)&m_pAttackSequenBack->UIWnd + 20))( m_pAttackSequenBack, 1)` |
| `CCBUIPanel::InitPanel` | inline | `_BYTE` | 32 | non_class_hint | `(*(void ( **)(_BYTE *, int, CCBPanelSlot *, CCBUIPanel *, char *, _DWORD))(*(_DWORD *)&this->m_Slots[27]._tail_000[92] + 32))( &this->m_Slots[27]._tail_000[92], 294, &this->m_Slots` |
| `CCBUIPanel::Render` | inline | `char` | 4 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)v2 + 4))(v2)` |
| `CEffBink::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffBink` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffBink *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CGameData::HideAll` | inline | `char` | 20 | non_class_hint | `(*(void ( **)(char *, int))(*(_DWORD *)m_pGameObj + 20))(m_pGameObj, 1)` |
| `CGameData::HideAll` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_nMode + 20))(m_nMode, 1)` |
| `CGameData::HideAll` | inline | `SceneObj` | 20 | self_arg_mismatch | `(*(void ( **)(SceneObj *, int))(*(_DWORD *)&m_pSceneObjRef->UIWnd + 20))(m_pSceneObjRef, 1)` |
| `CGameData::Update_23` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_nSceneLoadParam + 4))(m_nSceneLoadParam)` |
| `CGameData::Update_23` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, int, int))(*(_DWORD *)this->m_pGameObj + 8))( this->m_pGameObj, nVal, nVal2)` |
| `CGameData::Update_23` | inline | `SceneObj` | 8 | self_arg_mismatch | `(*(int ( **)(SceneObj *, int, bool))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 8))( this->m_pSceneObjRef, nVal, !v6)` |
| `CGameData::Render` | inline | `SceneObj` | 4 | self_arg_mismatch | `(*(void ( **)(SceneObj *))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 4))(this->m_pSceneObjRef)` |
| `CGameData::Render` | inline | `char` | 4 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)this->m_pGameObj + 4))(this->m_pGameObj)` |
| `CGameData::_init_44f8d0` | inline | `CScreenMode` | 24 | self_arg_mismatch | `(*(void ( **)(CScreenMode *, int, int, _DWORD))(*(_DWORD *)&m_pUtil->UIWnd + 24))(m_pUtil, 1000, 1, 0)` |
| `CScreenMode::InitSceneAudio` | inline | `CScreenMode` | 24 | self_arg_mismatch | `(*(void ( **)(CScreenMode *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1000, 1, 0)` |
| `CScreenMode::LoadScreenScene` | vftable_local | `int` | 3340 | self_arg_mismatch | `(**(void ( ***)(int, bool))(v6 + 3340))(v6 + 3340, *(_DWORD *)(v6 + 348) > 0)` |
| `CUtil::Method` | inline | `CScreenMode` | 20 | self_arg_mismatch | `(*(void ( **)(CScreenMode *, int))(*(_DWORD *)&m_pScreenMode->UIWnd + 20))(m_pScreenMode, 1)` |
| `CUtil::RenderFrame` | inline | `CScreenMode` | 4 | self_arg_mismatch | `(*(int ( **)(CScreenMode *))(*(_DWORD *)&this->m_pScreenMode->UIWnd + 4))(this->m_pScreenMode)` |
| `CUtil::RenderFrameY` | inline | `CScreenMode` | 8 | self_arg_mismatch | `(*(void ( **)(CScreenMode *, PalScript *, int))(*(_DWORD *)&this->m_pScreenMode->UIWnd + 8))( this->m_pScreenMode, fTime, nVal)` |
| `PalScript::CleanupInstances` | vftable_local | `int` | 0 | self_arg_mismatch | `(**(void ( ***)(int, int))v3)(v3, 1)` |
| `RoleShadow::InitFromTemplate` | inline | `PalScript` | 32 | slot_out_of_range | `(*(void ( **)(PalScript *, _DWORD, int *, RoleShadow *, _DWORD, int))(*(_DWORD *)p_z + 32))( p_z, *(int *)((char *)&dword_56B220 + v9), &v32, this, *(int *)((char *)&off_5AC088 + v` |
| `SystemUI::ProcessNoteMap` | inline | `char` | 16 | non_class_hint | `(*(void ( **)(char *, _DWORD))(*(_DWORD *)this->m_NoteItem[98].m_NoteTime.m_childs.m_pData + 16))( this->m_NoteItem[98].m_NoteTime.m_childs.m_pData, 0)` |
| `UIAnimateCtrlEX::Update` | inline | `UITextArea` | 8 | self_arg_mismatch | `(*(void ( **)(UITextArea *, int, _DWORD))(*(_DWORD *)&this->m_TextArea.UIWnd + 8))( &this->m_TextArea, nVal, 0)` |
| `UIListBox::IsVisible` | inline | `UIListBox` | 4 | self_arg_mismatch | `(*(int ( **)(UIListBox *))(*(_DWORD *)&this[18].UIWnd + 4))(this + 18)` |
| `UIRoleDialog::Render` | inline | `UITextArea` | 4 | self_arg_mismatch | `(*(void ( **)(UITextArea *))(*(_DWORD *)&this->m_static.UIWnd + 4))(&this->m_static)` |
| `UIRoleDialog::Update` | inline | `UIRoleDialog` | 24 | self_arg_mismatch | `(*(void ( **)(UIRoleDialog *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1001, 655362, 0)` |
| `UISceneFrm::HideAll` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `UITitle::Update` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_hEffect + 4))(m_hEffect)` |
| `UITitle::OnMessage` | inline | `UISceneMap` | 8 | self_arg_mismatch | `(*(void ( **)(UISceneMap *, _DWORD, _DWORD))(*(_DWORD *)&g_UISceneMapDlg.UIWnd + 8))( &g_UISceneMapDlg, 0, 0)` |
| `UITitle_ArcSave::HideAll` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_needscriptdel + 20))(m_needscriptdel, 3)` |
| `UIWnd::Update` | inline | `int` | 8 | non_class_hint | `(*(int ( **)(int, int, int))(*(_DWORD *)v7 + 8))(v7, a2, v6)` |
| `RenderTarget2::Update` | inline | `BOOL` | 44 | non_class_hint | `(*(int ( **)(BOOL, _DWORD, _DWORD, float *, _DWORD))(*(_DWORD *)result + 44))( result, 0, 0, &fVal, 0)` |
| `CCBProtectWindow::HideAll` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&m_pBack->UIWnd + 20))(m_pBack, 1)` |
| `CCBProtectWindow::HideAll` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&(*p_m_pWHFace)->UIWnd + 20))(*p_m_pWHFace, 1)` |
| `CCBProtectWindow::HideAll` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v5 + 20))(v5, 1)` |
| `CCBProtectWindow::HideAll` | inline | `UIButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIButton *, int))(*(_DWORD *)&(*v6)->UIWnd + 20))(*v6, 1)` |
| `CGameData::Update_24` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_nSceneLoadParam + 4))(m_nSceneLoadParam)` |
| `CGameData::Update_24` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, int, int))(*(_DWORD *)this->m_pGameObj + 8))( this->m_pGameObj, nVal, nVal2)` |
| `CGameData::Update_24` | inline | `SceneObj` | 8 | self_arg_mismatch | `(*(int ( **)(SceneObj *, int, bool))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 8))( this->m_pSceneObjRef, nVal, !v6)` |
| `PropUI::OnMessage` | inline | `PropUI` | 24 | self_arg_mismatch | `(*(void ( **)(PropUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `SaleUI::OnMessage_19` | inline | `SaleUI` | 24 | self_arg_mismatch | `(*(void ( **)(SaleUI *, int, _DWORD, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1007, 0, 0)` |
| `StateUI::Update` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&(*v49)->gbChain1DNode + 24))(*v49, 0)` |
| `UIProgressBar::Update` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)*p_m_progress + 20))(*p_m_progress)` |
| `UIProgressBar::Update` | inline | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, unsigned int, int, int, struct gbVec3D *, int *))(*(_DWORD *)m_pfather + 24))( 1013, this->m_id, v17, v42, v45, v50)` |
| `UITitle_ArcSave::Update` | inline | `int` | 8 | non_class_hint | `(*(void ( **)(int, int, int))(*(_DWORD *)this->m_YesNo.m_childs.m_needscriptdel + 8))( this->m_YesNo.m_childs.m_needscriptdel, p, nVal)` |
| `EffCallBackNode::UpdatePost` | inline | `char` | 4 | non_class_hint | `(*(void ( **)(char *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `C2DSpark::C2DSpark` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, &stru_5D550C.m_callbacks[5].szDesc[72])` |
| `C3DSpark::C3DSpark` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, &stru_5D550C.m_callbacks[5].szDesc[72])` |
| `CCBControlWindow::Create` | inline | `int` | 28 | non_class_hint | `(*(void ( **)(int, unsigned int, unsigned int, CCBControlWindow *, unsigned int, _DWORD))(*(_DWORD *)v7 + 28))( v7, ppChild.m_fontcolor.Color, ppChild.m_wndcolor.Color, this, ppChi` |
| `CCBParabolaWindow::LoadResourceEx` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v6 + 8))(gfxMgr, v7)` |
| `CCBStageScene::CCBStageScene` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, &stru_5DBC2C.m_callbacks[6].szDesc[80])` |
| `CCBStageShadow::CCBStageShadow` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, &stru_5DBC2C.m_callbacks[11].szDesc[44])` |
| `CCBUI::SetupAIWindow` | inline | `_DWORD` | 16 | self_arg_mismatch | `(*(void ( **)(_DWORD, int, int *, CCBUI *))(*(_DWORD *)&(*(v24 - 11))->UIWnd + 16))( *(v24 - 11), 79, &v68, this)` |
| `CCBUI::CreateButton` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int, int, CCBUI *, _DWORD, int, _DWORD))(*(_DWORD *)&(*m_pBattleFieldAttr)->UIWnd + 28))( *v15, parent, this, 0, 1, 0)` |
| `CCBUI::AddTask` | inline | `int` | 28 | self_arg_mismatch | `(*(void ( **)(int, char *, CCBUI *, _DWORD, int, _DWORD))(*(_DWORD *)&(*p_pPanel)->UIWnd + 28))( *v7, pTask.fp[0], this, 0, 1, 0)` |
| `CEffQuad::UpdateFrame_7` | inline | `CTaskTpl_tagEffTaskParam_CEffQuad` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffQuad *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v13 + v14), *(_DWORD *)(*(_DWORD *)v13 + v14 ` |
| `CEffShock::UpdateFrame_9` | inline | `CTaskTpl_tagEffTaskParam_CEffShock` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffShock *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v5), *(_DWORD *)(*v4 + v5 + 4), 0)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 84 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _DWORD *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 84))( gfxMgr, v6, 1)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 88 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 88))(gfxMgr)` |
| `CEffectSystem::IsVisible` | inline | `gbGfxManager` | 92 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, float *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 92))( gfxMgr, p_eu)` |
| `CEffectSystem::HandleViewMove` | inline | `gbGfxManager` | 92 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *, float *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 92))( gfxMgr, &this->m_DefaultUVSet[6 * v3 + 2].eu)` |
| `CScreenMode::IsSceneReady` | inline | `gbGfxManager` | 88 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 88))(gfxMgr)` |
| `CUtil::Update` | inline | `CScreenMode` | 24 | self_arg_mismatch | `(*(void ( **)(CScreenMode *, int, _DWORD, _DWORD))(*(_DWORD *)&m_pScreenMode->UIWnd + 24))( m_pScreenMode, 1000, 0, 0)` |
| `Object3D::RenderObjectScene` | inline | `gbGeomNode` | 16 | self_arg_mismatch | `(*(void ( **)(gbGeomNode *, _DWORD))(*(_DWORD *)&this->m_pol->gbChain1DNode + 16))(this->m_pol, 0)` |
| `PAL3::Render` | inline | `gbGfxManager` | 48 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 48))(gfxMgr)` |
| `PAL3::Render` | inline | `gbGfxManager` | 52 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 52))(gfxMgr)` |
| `PAL3::Render` | inline | `gbGfxManager` | 112 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *, int *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 112))( gfxMgr, &g_nPAL3_D8E488)` |
| `PAL3::PrintScreen` | inline | `gbGfxManager` | 84 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, int *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 84))( gfxMgr, &v24, 1)` |
| `PAL3::PrintScreen` | inline | `gbGfxManager` | 88 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 88))(gfxMgr)` |
| `PalScript::OpenScript` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v5 + 8))(gfxMgr, v6)` |
| `PalScriptIdleObj::LoadScriptTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, nVal)` |
| `PalScriptWaitObj::ReleaseObject` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, pszBuf)` |
| `ParticleEffect::LoadTextures` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, Buffer)` |
| `RenderTarget::LoadTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, m_szTexPath)` |
| `RenderTarget::RenderToTexture` | inline | `gbGfxManager` | 60 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 60))(gfxMgr)` |
| `RenderTarget::Create` | inline | `gbGfxManager` | 84 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, int *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 84))( gfxMgr, &v2, 1)` |
| `RenderTarget::Create` | inline | `gbGfxManager` | 88 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 88))(gfxMgr)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 92 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, gbTexture_D3D **))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 92))( gfxMgr, &this->m_ScreenPlane)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 48 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 48))(gfxMgr)` |
| `RenderTarget::OnResetDevice` | inline | `gbGfxManager` | 52 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 52))(gfxMgr)` |
| `RenderTarget::RenderToScreen` | inline | `gbGfxManager` | 92 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 92))(gfxMgr, 0)` |
| `RenderTarget2::Resolve` | inline | `gbGfxManager` | 60 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *))(*(_DWORD *)&v4 + 60))(v3)` |
| `RoleSystem::LoadRoleImage` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, 0)` |
| `RoleSystem::LoadRoleImage` | inline | `_BYTE` | 4 | non_class_hint | `(*(void ( **)(_BYTE *, _DWORD, int, int, _DWORD, int, _BYTE *))(*(_DWORD *)v5 + 4))( v5, LODWORD(this->m_fScale), this->m_nImageIdx, 2, 0, 2, v6)` |
| `ScreenEffectMgr::LoadResources` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, aEffectRayTga)` |
| `ScreenEffectNode::LoadTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, aEffectSaveTga)` |
| `UI3DModelNode::LoadActorVisual` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, Buffer)` |
| `UIFrameWnd::SetTextureByID` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, nTexID)` |
| `UIFrameWnd::SetTextureByName` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, v3)` |
| `UIFrameWnd::LoadFrameResources` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _BYTE *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, &v17[16])` |
| `UIListBox::GetSel` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, v3)` |
| `UIListBox::LoadListItems` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, Source)` |
| `UIListBox::SetMouseMoveSel` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int (**)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, Source)` |
| `UIManager::LoadShadowTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, aShadowTga)` |
| `UIPushButton::CreateWithTextures` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v10 + 8))(gfxMgr, v11)` |
| `UIPushButton::FormatText` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v5 + 8))(gfxMgr, v6)` |
| `UIPushButton::LoadResource` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v5 + 8))(gfxMgr, v6)` |
| `UIPushButton::LoadTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v5 + 8))(gfxMgr, v6)` |
| `UIPushButton::SetText` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v3 + 8))(gfxMgr, v4)` |
| `UIPushButton::LoadTextureByName` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v6 + 8))(gfxMgr, v7)` |
| `UIPushButton::CreateFromTemplate` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v7 + 8))(gfxMgr, v8)` |
| `UIRenderObj::~UIRenderObj` | inline | `gbGfxManager` | 104 | self_arg_mismatch | `(*(void (**)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 104))( gfxMgr, (unsigned __int8)nVal1)` |
| `UIScene::SetTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, v3)` |
| `UIScene::CreateScrollWidget` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v18 + 8))(gfxMgr, v19)` |
| `UIScene::GetChildCount` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, v1)` |
| `UIScene::GetChildAt` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, v1)` |
| `UIScene::SetTextParam` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, const CHAR *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, v1)` |
| `UIWnd::ShowClipped` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(void ( **)(int, int, _DWORD))(v2 + 24))(1000, nFlags, 0)` |
| `::LoadUISceneTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))(gfxMgr, a2)` |
| `::Load` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, aEffectscnFrame)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, *v4)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 96 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 96))( gfxMgr, *(_DWORD *)((char *)v7 + (_DWORD)v10 - self), 0, 0)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 104 | self_arg_mismatch | `(*(void ( **)(gbGfxManager *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 104))(gfxMgr, 1)` |
| `::_todo_541590` | inline | `gbGfxManager` | 100 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, _DWORD))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 100))( gfxMgr, *(_DWORD *)(result + 4 * param_1))` |
| `CCBItemWindow::HideAll` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&(*p_m_pDescription)->UIWnd + 20))(*p_m_pDescription, 1)` |
| `CCBItemWindow::HideAll` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&m_pButtonTreasure->UIWnd + 20))(m_pButtonTreasure, 1)` |
| `CCBItemWindow::HideAll` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_nActivePage + 20))(m_nActivePage, 1)` |
| `CCBUI::~CCBParabolaWindow` | inline | `UIStatic` | 20 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int))(*(_DWORD *)&v2->UIWnd + 20))(v2, 1)` |
| `CEffQuad::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffQuad` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffQuad *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v4->_tail_000 + 4))( v4, *(_DWORD *)(*(_DWORD *)v13 + v14), *(_DWORD *)(*(_DWORD *)v13 + v14 ` |
| `CEffShock::UpdateFrame` | inline | `CTaskTpl_tagEffTaskParam_CEffShock` | 4 | no_vtables_declaration | `(*(void ( **)(CTaskTpl_tagEffTaskParam_CEffShock *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2->_tail_000 + 4))( v2, *(_DWORD *)(*v4 + v5), *(_DWORD *)(*v4 + v5 + 4), 0)` |
| `UI3DCtrl::CreateWithTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, int))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, nVal)` |
| `UIDialog::Create` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, char *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, tex)` |
| `UIListBox::SetSelTexture` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, gbVFileSystem *))(*(_DWORD *)&gfxMgr->gbSingleton_gbGfxManager + 8))( gfxMgr, m_plastsys)` |
| `UIListBox::CalScrollBarRange` | inline | `gbGfxManager` | 8 | self_arg_mismatch | `(*(int ( **)(gbGfxManager *, CHAR *))(*(_DWORD *)&v9 + 8))(gfxMgr, v10)` |
| `CCBStageScene::GetBattleFieldSubdueAttr` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, _DWORD))(*(_DWORD *)v4 + 16))(v4, 0)` |
| `CCBStageScene::GetBattleFieldSubdueAttr` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD))(*(_DWORD *)*v7 + 16))(*v7, 0)` |
| `CEffAction::UpdateFrame` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v3 + 4))( v3, *(_DWORD *)(*(_DWORD *)v5 + v7), *(_DWORD *)(*(_DWORD *)v5 + v7 + 4), 0)` |
| `CEffBink::UpdateFrame` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CEffCylinder::UpdateFrame` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v5 + 4))( v5, *(_DWORD *)(*(_DWORD *)v6 + v8), *(_DWORD *)(*(_DWORD *)v6 + v8 + 4), 0)` |
| `CEffExplosive::UpdateFrame` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v5 + 4))( v5, *(_DWORD *)(*(_DWORD *)v6 + v8), *(_DWORD *)(*(_DWORD *)v6 + v8 + 4), 0)` |
| `CEffGrid::UpdateFrame` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v5 + 4))( v5, *(_DWORD *)(*(_DWORD *)v6 + v8), *(_DWORD *)(*(_DWORD *)v6 + v8 + 4), 0)` |
| `CEffMeteor::UpdateFrame` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v5 + 4))( v5, *(_DWORD *)(*(_DWORD *)v6 + v8), *(_DWORD *)(*(_DWORD *)v6 + v8 + 4), 0)` |
| `CEffModel::ResetState` | inline | `int` | 24 | non_class_hint | `(*(int ( **)(int, _DWORD))(*(_DWORD *)v6 + 24))(v6, 0)` |
| `CEffModel::UpdateFrame` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CEffModel::UpdateFrame` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v16 + 20))(v16)` |
| `CEffSParticle::UpdateFrame` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v2 + 4))( v2, *(_DWORD *)(*v4 + v6), *(_DWORD *)(*v4 + v6 + 4), 0)` |
| `CEffgbParticle::UpdateFrame` | inline | `float` | 4 | non_class_hint | `(*(void ( **)(float *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)v6 + 4))( v6, *(_DWORD *)(*v9 + v11), *(_DWORD *)(*v9 + v11 + 4), 0)` |
| `CGameData::Update` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_nSceneLoadParam + 4))(m_nSceneLoadParam)` |
| `CGameData::Update` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, _DWORD, unsigned int))(*(_DWORD *)this->m_pGameObj + 8))( this->m_pGameObj, *(_DWORD *)&nVal.UIWnd, nVal.m_fontcolor.Color)` |
| `CGameData::Update` | inline | `SceneObj` | 8 | self_arg_mismatch | `(*(int ( **)(SceneObj *, _DWORD, bool))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 8))( this->m_pSceneObjRef, *(_DWORD *)&nVal.UIWnd, v6 == 0)` |
| `GRPinput::ProcessButtonHold` | inline | `char` | 24 | non_class_hint | `(*(void ( **)(char *, int, int, _DWORD))(*(_DWORD *)this + 24))(this, 1001, 406, 0)` |
| `GRPinput::ProcessMouseInput` | inline | `char` | 24 | non_class_hint | `(*(void ( **)(char *, int, int, _DWORD))(*(_DWORD *)this + 24))(this, 1001, 547, 0)` |
| `GeomNode::InitFromFile` | inline | `int` | 40 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v7 + 40))(v7, nVal)` |
| `LineupUI::ProcessMouseInput` | inline | `char` | 24 | non_class_hint | `(*(void ( **)(char *, int, int, _DWORD))(*(_DWORD *)this + 24))(this, 1001, 822, 0)` |
| `MiniGame2Scene::UpdateMiniGame2` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int))(*(_DWORD *)v3 + 20))(v3)` |
| `MiniGame3::RenderWithTransform` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, _DWORD))(*(_DWORD *)LODWORD(this->x) + 16))(LODWORD(this->x), 0)` |
| `MiniGame3::RenderWithTransform` | inline | `float` | 16 | self_arg_mismatch | `(*(void ( **)(float, _DWORD))(*(_DWORD *)LODWORD(y) + 16))(_pal3_coerce_f32(LODWORD(y)), 0)` |
| `PalScript::SetIndex` | inline | `int` | 16 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)this[1] + 16))(this[1], nVal)` |
| `RoleSystem::LoadRoleImage` | inline | `int` | 4 | non_class_hint | `(*(void ( **)(int, _DWORD, int, int, _DWORD, int, void *))(*(_DWORD *)v6 + 4))( v6, LODWORD(this->m_fScale), this->m_nImageIdx, 2, 0, 2, v7)` |
| `ScreenEffectMgr::Create` | inline | `void` | 12 | non_class_hint | `(*(void ( **)(void *, _DWORD))(*(_DWORD *)this + 12))(this, 0)` |
| `UIBigMap::LoadScene` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void ( **)(gbVisNode *, _DWORD))(*(_DWORD *)&this->m_pScriptObjMain->gbChain1DNode + 24))( this->m_pScriptObjMain, 0)` |
| `CCBUI::SetupAIWindow` | inline | `NPC` | 16 | no_vtables_declaration | `(*(void ( **)(NPC *, int, int *, CCBUI *, int))(*(_DWORD *)v4 + 16))( v4, g_nItemTypeBase[v2], &v101, this, v46)` |
| `UITitle::InitRoles` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, unsigned __int8 *, tagRECT *, UITitle *))(*(_DWORD *)&p_m_subObjA->UIWnd + 16))( p_m_subObjA, g_PalScriptTemplate, &this->m_rcWidgetRect, this)` |
| `RoleStatePanel::Destroy` | inline | `LONG` | 12 | non_class_hint | `(*(int ( **)(LONG))(*(_DWORD *)this->m_roles[5].m_QiVal.m_rect.bottom + 12))(this->m_roles[5].m_QiVal.m_rect.bottom)` |
| `RoleStatePanel::Destroy` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)bottom + 20))(bottom, 1)` |
| `RoleStatePanel::Destroy` | inline | `UITitle_XJTM` | 20 | self_arg_mismatch | `(*(int ( **)(UITitle_XJTM *, int))(*(_DWORD *)&m_pSubTab1->UIWnd + 20))(m_pSubTab1, 1)` |
| `RoleStatePanel::Destroy` | inline | `void` | 20 | non_class_hint | `(*(int ( **)(void *, int))(*(_DWORD *)m_pSubTab2 + 20))(m_pSubTab2, 1)` |
| `RoleStatePanel::Destroy` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v6 + 20))(v6, 1)` |
| `UIGameFrm::InitItems` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, _DWORD, tagRECT *, UIGameFrm *))(*(_DWORD *)&p_m_pStartScene->UIWnd + 16))( p_m_pStartScene, 0, &pRect, this)` |
| `UIGameFrm::HideAll` | inline | `char` | 20 | non_class_hint | `(*(void ( **)(char *, int))(*(_DWORD *)m_pGameObj + 20))(m_pGameObj, 1)` |
| `UIGameFrm::HideAll` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)m_nMode + 20))(m_nMode, 1)` |
| `UIGameFrm::HideAll` | inline | `SceneObj` | 20 | self_arg_mismatch | `(*(void ( **)(SceneObj *, int))(*(_DWORD *)&m_pSceneObjRef->UIWnd + 20))(m_pSceneObjRef, 1)` |
| `UIGameFrm::Update` | inline | `int` | 4 | non_class_hint | `(*(int ( **)(int))(*(_DWORD *)m_nSceneLoadParam + 4))(m_nSceneLoadParam)` |
| `UIGameFrm::Update` | inline | `char` | 8 | non_class_hint | `(*(void ( **)(char *, CCBUI *, int))(*(_DWORD *)this->m_pGameObj + 8))( this->m_pGameObj, nVal, nVal2)` |
| `UIGameFrm::Update` | inline | `SceneObj` | 8 | self_arg_mismatch | `(*(int ( **)(SceneObj *, CCBUI *, bool))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 8))( this->m_pSceneObjRef, nVal, v6 == 0)` |
| `UIGameFrm::Render` | inline | `SceneObj` | 4 | self_arg_mismatch | `(*(void ( **)(SceneObj *))(*(_DWORD *)&this->m_pSceneObjRef->UIWnd + 4))(this->m_pSceneObjRef)` |
| `UIGameFrm::Render` | inline | `char` | 4 | non_class_hint | `(*(void ( **)(char *))(*(_DWORD *)this->m_pGameObj + 4))(this->m_pGameObj)` |
| `UIGameFrm::Load` | inline | `SceneObj` | 24 | self_arg_mismatch | `(*(void ( **)(SceneObj *, int, _DWORD, _DWORD))(*(_DWORD *)&m_pSceneObjRef->UIWnd + 24))( m_pSceneObjRef, 1000, 0, 0)` |
| `UIGameFrm::Load` | inline | `SceneObj` | 20 | self_arg_mismatch | `(*(void ( **)(SceneObj *, int))(*(_DWORD *)&v12->UIWnd + 20))(v12, 1)` |
| `UIGameFrm::_init_44f8d0` | inline | `CScreenMode` | 24 | self_arg_mismatch | `(*(void ( **)(CScreenMode *, int, int, _DWORD))(*(_DWORD *)&m_pUtil->UIWnd + 24))(m_pUtil, 1000, 1, 0)` |
| `UIEmote::InitItems` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void ( **)(UIScene *, _DWORD, tagRECT *, UIEmote *))(*(_DWORD *)&v5->UIWnd + 16))(v5, 0, &pRect, this)` |
| `RoleStatePanel::Render` | inline | `void` | 4 | non_class_hint | `(*(int ( **)(void *))(*(_DWORD *)this->m_pSubTab2 + 4))(this->m_pSubTab2)` |
| `RoleStatePanel::Render` | inline | `UITitle_XJTM` | 4 | self_arg_mismatch | `(*(int ( **)(UITitle_XJTM *))(*(_DWORD *)&this->m_pSubTab1->UIWnd + 4))(this->m_pSubTab1)` |
| `RoleStatePanel::Render` | inline | `LONG` | 4 | non_class_hint | `(*(int ( **)(LONG))(*(_DWORD *)this->m_roles[5].m_QiVal.m_rect.bottom + 4))(this->m_roles[5].m_QiVal.m_rect.bottom)` |
| `RoleStatePanel::Update` | inline | `void` | 8 | non_class_hint | `(*(void ( **)(void *, CCBUI *, int))(*(_DWORD *)this->m_pSubTab2 + 8))( this->m_pSubTab2, nVal, a3)` |
| `RoleStatePanel::Update` | inline | `UITitle_XJTM` | 8 | self_arg_mismatch | `(*(void ( **)(UITitle_XJTM *, CCBUI *, int))(*(_DWORD *)&this->m_pSubTab1->UIWnd + 8))( this->m_pSubTab1, nVal, a3)` |
| `RoleStatePanel::Update` | inline | `LONG` | 8 | non_class_hint | `(*(void ( **)(LONG, CCBUI *, int))(*(_DWORD *)this->m_roles[5].m_QiVal.m_rect.bottom + 8))( this->m_roles[5].m_QiVal.m_rect.bottom, nVal, a3)` |
| `RoleStatePanel::HideAll` | inline | `LONG` | 12 | non_class_hint | `(*(int ( **)(LONG))(*(_DWORD *)this->m_roles[5].m_QiVal.m_rect.bottom + 12))(this->m_roles[5].m_QiVal.m_rect.bottom)` |
| `RoleStatePanel::HideAll` | inline | `LONG` | 20 | non_class_hint | `(*(int ( **)(LONG, int))(*(_DWORD *)bottom + 20))(bottom, 1)` |
| `RoleStatePanel::HideAll` | inline | `UITitle_XJTM` | 20 | self_arg_mismatch | `(*(int ( **)(UITitle_XJTM *, int))(*(_DWORD *)&m_pSubTab1->UIWnd + 20))(m_pSubTab1, 1)` |
| `RoleStatePanel::HideAll` | inline | `void` | 20 | non_class_hint | `(*(int ( **)(void *, int))(*(_DWORD *)m_pSubTab2 + 20))(m_pSubTab2, 1)` |
| `RoleStatePanel::HideAll` | inline | `int` | 20 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v6 + 20))(v6, 1)` |
| `CCBProtectWindow::HideAll` | inline | `UIProgressBar` | 20 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int))(*(_DWORD *)&v5->UIWnd + 20))(v5, 1)` |
| `CCBProtectWindow::HideAll` | inline | `UIStaticCB` | 20 | self_arg_mismatch | `(*(void ( **)(UIStaticCB *, int))(*(_DWORD *)&m_pTrickName->UIWnd + 20))(m_pTrickName, 1)` |
| `CCBProtectWindow::HideAll` | inline | `CCBControlWindow` | 20 | self_arg_mismatch | `(*(void ( **)(CCBControlWindow *, int))(*(_DWORD *)&(*p_m_pMain)->UIWnd + 20))(*p_m_pMain, 1)` |
| `CCBProtectWindow::InitResultPanels` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBProtectWindow *))(*(_DWORD *)&v4->UIWnd + 16))( v4, 800, &v8, this)` |
| `CCBProtectWindow::SetupAIWindow` | inline | `int` | 16 | non_class_hint | `(*(void ( **)(int, int, int *, CCBProtectWindow *, int))(*(_DWORD *)v5 + 16))( v5, g_nItemTypeBase[v2], &v68, this, v67)` |
| `CCBProtectWindow::SetupAIWindow` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBProtectWindow *))(*(_DWORD *)&v12->UIWnd + 16))( v12, v13, &v68, this)` |
| `CCBProtectWindow::SetupAIWindow` | inline | `UIProgressBar` | 16 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int, int *, CCBProtectWindow *))(*(_DWORD *)&v20->UIWnd + 16))( v20, 20, &v68, this)` |
| `CCBProtectWindow::SetupAIWindow` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void ( **)(UIStatic *, int, int *, CCBProtectWindow *))(*(_DWORD *)&v21->UIWnd + 16))( v21, g_nSkillTabIDs[v17], &v68, this)` |
| `CCBProtectWindow::SetupAIWindow` | inline | `_DWORD` | 16 | non_class_hint | `(*(void ( **)(_DWORD, int, int *, CCBProtectWindow *))(*(_DWORD *)*(v24 - 11) + 16))( *(v24 - 11), 79, &v68, this)` |
| `CCBProtectWindow::Reset` | inline | `UIProgressBar` | 16 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int, int *, CCBProtectWindow *))(*(_DWORD *)&v8->UIWnd + 16))( v8, 784, &v10, this)` |
| `CCBProtectWindow::CreateItemWindow` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int, int *, CCBProtectWindow *))(*(_DWORD *)&v4->UIWnd + 16))( v4, 531, &v19, this)` |
| `SkillUI::InitSkillUI` | inline | `UIPushButton` | 28 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, const char *, _DWORD *, SkillUI *, char *, int))(*(_DWORD *)&v17->UIWnd + 28))( v17, *v16, v69, this, aSubgameApprais_3, v15)` |
| `SkillUI::InitSkillUI` | inline | `PalScript` | 28 | slot_out_of_range | `(*(void ( **)(PalScript *, const char *, int *, SkillUI *, char *, _DWORD, int))(*(_DWORD *)v21 + 28))( v21, *v20, &v54, this, aSubgameApprais_5, 0, v19)` |
| `CCBUI::HideAll` | inline | `UIPushButton` | 20 | self_arg_mismatch | `(*(void ( **)(UIPushButton *, int))(*(_DWORD *)&(*p_m_pWHFace)->UIWnd + 20))(*p_m_pWHFace, 1)` |
| `CCBUI::HideAll` | inline | `UIProgressBar` | 20 | self_arg_mismatch | `(*(void ( **)(UIProgressBar *, int))(*(_DWORD *)&v5->UIWnd + 20))(v5, 1)` |
| `CCBUI::HideAll` | inline | `int` | 20 | non_class_hint | `(*(void ( **)(int, int))(*(_DWORD *)v8 + 20))(v8, 1)` |
| `CCBUI::HideAll` | inline | `UIStaticCB` | 20 | self_arg_mismatch | `(*(void ( **)(UIStaticCB *, int))(*(_DWORD *)&m_pTrickName->UIWnd + 20))(m_pTrickName, 1)` |
| `CCBUI::HideAll` | inline | `CCBControlWindow` | 20 | self_arg_mismatch | `(*(void ( **)(CCBControlWindow *, int))(*(_DWORD *)&(*p_m_pMain)->UIWnd + 20))(*p_m_pMain, 1)` |
| `CCBUICtrl::DlgProcEditor` | inline | `int` | 40 | non_class_hint | `(*(int ( **)(int, int))(*(_DWORD *)v6 + 40))(v6, v4)` |
| `CCBUICtrl::WriteNimbusToPlayerMgr` | inline | `NameSys` | 28 | self_arg_mismatch | `(*(void ( **)(NameSys *, int, int, CCBUICtrl *, int, int, _DWORD))(*(_DWORD *)Sys->m_Flag + 28))( Sys, v7, v8, this, v9, 1, 0)` |
| `CCBUICtrl::CreateButton` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int, int, CCBUICtrl *, _DWORD, int, _DWORD))(*(_DWORD *)&(*v12)->UIWnd + 28))( *v12, *v11, parent, this, 0, 1, 0)` |
| `CCBUICtrl::LineMove` | inline | `int` | 28 | non_class_hint | `(*(int ( **)(int, POINT *, int, CCBUICtrl *, int, _DWORD))(*(_DWORD *)v5 + 28))( v5, pEnd, v10, this, v11, 0)` |
| `CCBUICtrl::AddTask` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void ( **)(UIListBox *, int, tagUITask *, CCBUICtrl *, _DWORD, int, _DWORD))(*(_DWORD *)&(*todo_4C)->UIWnd + 28))( *todo_4C, *v6, pTask, this, 0, 1, 0)` |
| `filebuf::~filebuf` | inline | `_DWORD` | 20 | non_class_hint | `(*(void (**)(_DWORD, int))(*(_DWORD *)LODWORD(g_fGameSpeed) + 20))(LODWORD(g_fGameSpeed), 1)` |
| `PalScriptAnimTimer::~PalScriptAnimTimer` | inline | `_DWORD` | 20 | non_class_hint | `(*(void (**)(_DWORD, int))(*(_DWORD *)LODWORD(g_fGameSpeed) + 20))(LODWORD(g_fGameSpeed), 1)` |
| `::CreateSceneEntities` | inline | `int` | 16 | non_class_hint | `(*(void (**)(int, int, int *, int))(*(_DWORD *)(nSceneId + 384) + 16))(nSceneId + 384, 161, &v76, nSceneId)` |
| `::CreateSceneEntities` | vftable_local | `int` | 16 | non_class_hint | `(*(void (**)(int, int, int *, int))(v6 + 16))(nSceneId + 536, 161, &v76, nSceneId)` |
| `::CreateSceneEntities` | vftable_local | `int` | 28 | non_class_hint | `(*(void (**)(int, char *, _DWORD *, int, char *, int, void *))(v17 + 28))( v14 - 452, byte_A00319, v85, nSceneId, aUiGamemainuiEq_20, 1, v16)` |
| `::Update` | inline | `int` | 16 | non_class_hint | `(*(void (**)(int, char *, int *, int))(*(_DWORD *)(nPanelId + 360) + 16))( nPanelId + 360, &byte_A01B00, v2, nPanelId)` |
| `::Update` | vftable_local | `int` | 16 | non_class_hint | `(*(void (**)(int, char *, int *, int))(v5 + 16))(nPanelId + 512, &byte_A01B00, &v120, nPanelId)` |
| `::Update` | inline | `int` | 28 | non_class_hint | `(*(void (**)(int, char *, int, int, char *, _DWORD, int))(*(_DWORD *)(nPanelId + 1744) + 28))( nPanelId + 1744, &byte_A01B01, nPanelId + 1728, nPanelId, aSubgameHocksho_0, 0, v10)` |
| `::Update` | vftable_local | `int` | 28 | non_class_hint | `(*(void (**)(int, char *, int, int, char *, int))(v53 + 28))( nPanelId + 3976, &byte_A01B10, nPanelId + 3712, nPanelId, aSubgameHocksho_0, v50)` |
| `::Update` | vftable_local | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, int, int, char *, int))(v89 + 28))( &byte_A01B21, nPanelId + 6240, nPanelId, aSubgameHocksho_0, v91)` |
| `::Update` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, int, int, char *, int))(*(_DWORD *)(nPanelId + 7512) + 28))( &byte_A01B24, nPanelId + 7000, nPanelId, aSubgameHocksho_0, v98)` |
| `::SetParam` | inline | `float` | 20 | self_arg_mismatch | `(*(int (**)(float))(*(_DWORD *)LODWORD(x) + 20))(_pal3_coerce_f32(LODWORD(x)))` |
| `SaleUI::GetCellStateByte` | inline | `SaleUI` | 24 | self_arg_mismatch | `(*(int (**)(SaleUI *, int, int, _DWORD))(*(_DWORD *)&this->UIWnd + 24))(this, 1001, 262, 0)` |
| `CEffMgr::SceneMgrUpdate` | inline | `int` | 20 | non_class_hint | `(*(int (**)(int, _DWORD))(*(_DWORD *)*v4 + 20))(*v4, LODWORD(fVal))` |
| `CEffMgr::SetEffectsTimeScale` | inline | `CEffObj` | 44 | name_not_declared_for_class | `(*(int (**)(CEffObj *, int))(*(_DWORD *)*p_m_pEffect + 44))(*p_m_pEffect, nVal)` |
| `CEffMgr::Init` | inline | `CEffObj` | 48 | name_not_declared_for_class | `(*(void (**)(CEffObj *, int *))(*(_DWORD *)this->m_spSlots[Effect].m_pEffect + 48))( this->m_spSlots[Effect].m_pEffect, v8)` |
| `UIGameFrm::HideAll` | inline | `_BYTE` | 12 | non_class_hint | `(*(void (**)(_BYTE *))(*(_DWORD *)(&this->m_bDialogActive + 75) + 12))(&this->m_bDialogActive + 75)` |
| `UIGameFrm::Update` | inline | `_BYTE` | 8 | non_class_hint | `(*(int (**)(_BYTE *, int, int))(*(_DWORD *)(&this->m_bDialogActive + 75) + 8))( &this->m_bDialogActive + 75, nVal, nVal2)` |
| `UIGameFrm::Render` | inline | `_BYTE` | 4 | non_class_hint | `(*(void (**)(_BYTE *))(*(_DWORD *)(&this->m_bDialogActive + 75) + 4))(&this->m_bDialogActive + 75)` |
| `Scene::ProcessNoteMap` | inline | `int` | 16 | non_class_hint | `(*(void (**)(int, _DWORD))(*(_DWORD *)this->m_nTodo_78650 + 16))(this->m_nTodo_78650, 0)` |
| `Scene::UIUpdate` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int))(*(_DWORD *)m_nTodo_78650 + 20))(m_nTodo_78650)` |
| `Scene::~Scene` | inline | `char` | 12 | non_class_hint | `(*(void (**)(char *))(*(_DWORD *)&this->m_roles[13].m_path_region[5696] + 12))(&this->m_roles[13].m_path_region[5696])` |
| `PalScriptIdleObj::LoadScriptTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, nTexID)` |
| `ParticleEffect::LoadTextures` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, Buffer)` |
| `ScreenEffectNode::LoadTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aEffectSaveTga)` |
| `UI3DModelNode::LoadActorVisual` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, Buffer)` |
| `::LoadUISceneTexture` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, a2)` |
| `::Load` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aEffectscnFrame)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, *v4)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 96 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, _DWORD, _DWORD, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 96))( gfxMgr, *(_DWORD *)((char *)v7 + (_DWORD)v10 - self), 0, 0)` |
| `::PAL3_LoadUICursor` | inline | `gbGfxManager` | 104 | no_vtables_declaration | `(*(void (**)(gbGfxManager *, int))(*(_DWORD *)gfxMgr->_tail_000 + 104))(gfxMgr, 1)` |
| `::_todo_541590` | inline | `gbGfxManager` | 100 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 100))( gfxMgr, *(_DWORD *)(result + 4 * param_1))` |
| `AStarPathFinder::TryExpand` | inline | `AStarPathFinder` | 4 | no_idb_vtbl_struct | `(*(int (**)(AStarPathFinder *, int, int))(*(_DWORD *)this + 4))(this, nTileX, nTileY)` |
| `AStarPathFinder::TryExpand` | inline | `AStarPathFinder` | 8 | no_idb_vtbl_struct | `(*(void (**)(AStarPathFinder *, int, int))(*(_DWORD *)this + 8))(this, nTileX, nTileY)` |
| `AStarPathFinder::UpdateNeighbors` | inline | `AStarPathFinder` | 8 | no_idb_vtbl_struct | `(*(unsigned __int8 (**)(AStarPathFinder *, _DWORD, _DWORD))(*(_DWORD *)this + 8))( this, *(_DWORD *)(v4 + 12), *(_DWORD *)(v4 + 16))` |
| `CCBResultWindow::Update` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1009, this->m_id, LOWORD(pt.x) \| (LOWORD(pt.y) << 16))` |
| `CCBUICtrl::CreateImbibeNimbus` | inline | `UIWnd` | 16 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, int, CCBUICtrl *))(*(_DWORD *)this->_todo_48 + 16))( this->_todo_48, 256, nCount, this)` |
| `CCBUICtrl::HideAll` | inline | `UIWnd` | 20 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int))(*(_DWORD *)todo_48 + 20))(todo_48, 1)` |
| `CCBUICtrl::CreateButton` | inline | `UIWnd` | 16 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, int, CCBUICtrl *))(*(_DWORD *)this->_todo_48 + 16))( this->_todo_48, 131, parent, this)` |
| `CCBUICtrl::AddTask` | inline | `UIWnd` | 16 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, tagUITask *, CCBUICtrl *))(*(_DWORD *)this->_todo_48 + 16))( this->_todo_48, 150, pTask, this)` |
| `CCBUICtrl::DestroyUIResources` | inline | `UIWnd` | 4 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *))(*(_DWORD *)v2 + 4))(v2)` |
| `CEffMgr::ReleaseAllRefs` | inline | `CEffObj` | 12 | no_idb_vtbl_struct | `(*(int (**)(CEffObj *))(*(_DWORD *)*p_m_pEffect + 12))(*p_m_pEffect)` |
| `CEffMgr::RenderAll` | inline | `CEffObj` | 24 | no_idb_vtbl_struct | `(*(int (**)(CEffObj *))(*(_DWORD *)*p_m_pEffect + 24))(*p_m_pEffect)` |
| `CEffMgr::RenderUpdate` | inline | `CEffObj` | 16 | no_idb_vtbl_struct | `(*(int (**)(CEffObj *))(*(_DWORD *)*p_m_pEffect + 16))(*p_m_pEffect)` |
| `CEffMgr::SetEffectsTimeScale` | inline | `CEffObj` | 44 | no_idb_vtbl_struct | `(*(int (**)(CEffObj *, int))(*(_DWORD *)*p_m_pEffect + 44))(*p_m_pEffect, nVal)` |
| `CEffMgr::Init` | inline | `CEffObj` | 48 | no_idb_vtbl_struct | `(*(void (**)(CEffObj *, int *))(*(_DWORD *)this->m_spSlots[Effect].m_pEffect + 48))( this->m_spSlots[Effect].m_pEffect, v8)` |
| `CEffMgr::ReleaseCompletedEffects` | inline | `CEffObj` | 12 | no_idb_vtbl_struct | `(*(void (**)(CEffObj *))(*(_DWORD *)*p_m_pEffect + 12))(*p_m_pEffect)` |
| `CEffMgr::ReleaseCompletedEffects` | inline | `CEffObj` | 32 | no_idb_vtbl_struct | `(*(unsigned __int8 (**)(CEffObj *))(*(_DWORD *)*p_m_pEffect + 32))(*p_m_pEffect)` |
| `MainEquipUI::HandleMessage` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(int (**)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)m_pfather + 24))(m_pfather, 1000, 0, 0)` |
| `RoleShadow::InitFromTemplate` | inline | `PalScript` | 32 | no_idb_vtbl_struct | `(*(void (**)(PalScript *, int, int *, RoleShadow *, _DWORD, int))(*(_DWORD *)p_z + 32))( p_z, dword_56B220[v9], &v32, this, *(int *)((char *)&off_5AC088 + v9 * 4), v7)` |
| `SkillUI::InitSkillUI` | inline | `PalScript` | 28 | no_idb_vtbl_struct | `(*(void (**)(PalScript *, const char *, int *, SkillUI *, char *, _DWORD, int))(*(_DWORD *)v21 + 28))( v21, *v20, &v54, this, aSubgameApprais_5, 0, v19)` |
| `UIAnimateCtrlEX::StepAnimation` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(int (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, this->m_Scene.m_nClipY)` |
| `UIAnimateCtrlEX::NextFrame` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(int (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, this->m_Scene.m_nClipY)` |
| `UICaption::Update2` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1021, this->m_id, 1)` |
| `UIListBox::OnMessage` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::LoadListItems` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::Update` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, Child)` |
| `UIListBox::ProcessSelection` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(int (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, this->m_id, result)` |
| `UIMap::Update` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, LONG))(*(_DWORD *)m_pfather + 24))( m_pfather, 1005, this->m_id, this[1].m_rect.top)` |
| `UIProgressBar::Update` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)v24 + 24))( v24, 1016, this->m_id, v22)` |
| `UIPushButton::Update` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)v6 + 24))(v6, 1021, this->m_id, 1)` |
| `UIScenePanel::Update` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIScenePanel::ProcessMessage` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `UIWnd::HitTest` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `UIWnd::SetRect` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(int (**)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)this + 24))(this, 1022, 0, 0)` |
| `LineupUI::RebuildNavPage` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Magic.m_caption[44] + 28))( &byte_A00105, &this->stp_Effect.m_childs.m_nSize, this, aUiGa` |
| `LineupUI::RebuildExitPage` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, int *, LineupUI *, char *, int, gbTexture *))(*(_DWORD *)&this->stp_Magic.m_caption[60] + 28))( &byte_A00105, &this->stp_Effect.m_benable, this, aUiG` |
| `LineupUI::RebuildCaptionPage` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, UIStatic *, LineupUI *, char *, int, unsigned int))(*(_DWORD *)&this->stp_Magic.m_mouseoff + 28))( &byte_A00104, &this->m_GameMoney, this, aUiGamemai` |
| `LineupUI::RebuildFontPage` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Magic.m_caption[52] + 28))( &byte_A00105, &this->stp_Effect.m_bcreateok, this, aUiGamemai` |
| `LineupUI::RebuildMainPage` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, int *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Magic.m_caption[44] + 28))( &byte_A00105, &this->stp_Effect.m_childs.m_nSize, this, aUiGa` |
| `MainPropUI::CreateCoverTemplate` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, char *, MainPropUI *, char *, int, int))(*(_DWORD *)&this->m_btnPar[11][1].m_iscolorfade + 28))( &byte_A00104, &this->m_btnPar[11][5]._texName[168], ` |
| `ScriptSystem::Render` | inline | `unsigned int` | 16 | non_class_hint | `(*(void (**)(unsigned int, _DWORD))(*(_DWORD *)dword_C10CBC + 16))(dword_C10CBC, 0)` |
| `::ScriptUpdate` | inline | `unsigned int` | 20 | non_class_hint | `(*(int (**)(unsigned int))(*(_DWORD *)dword_C10CBC + 20))(dword_C10CBC)` |
| `CScreenMode::InitGameUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, CScreenMode *, char *, _DWORD, int))(*(_DWORD *)&this->m_Cpk[380] + 28))( &this->m_Cpk[380], 4, p_m_nUIState, this, aSubgameHocksho_0, 0, v10)` |
| `CScreenMode::InitEquipScreen` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, CScreenMode *, char *, _DWORD, int))(*(_DWORD *)&this->m_Cpk[384] + 28))( &this->m_Cpk[384], 1028, &a2, this, aSubgameHocksho_0, 0, v8)` |
| `CScreenMode::InitEquipScreen` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, CScreenMode *, char *, _DWORD, int))(v13 + 28))( &this->m_Cpk[40], 1027, &a2, this, aSubgameHocksho_0, 0, v12)` |
| `gbBinkVideo::InitSceneAudio` | inline | `gbBinkVideo` | 24 | no_vtables_declaration | `(*(void (**)(gbBinkVideo *, int, int, _DWORD))(*(_DWORD *)this + 24))(this, 1000, 1, 0)` |
| `gbBinkVideo::InitSceneAudio` | inline | `unsigned int` | 24 | non_class_hint | `(*(void (**)(unsigned int, int, _DWORD, _DWORD))(*(_DWORD *)dwFlag + 24))(dwFlag, 1000, 0, 0)` |
| `gbBinkVideo::PlayVideo` | inline | `_DWORD` | 172 | non_class_hint | `(*(void (__stdcall **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 1, -167772` |
| `gbBinkVideo::PlayVideo` | inline | `_DWORD` | 68 | non_class_hint | `(*(void (__stdcall **)(_DWORD, _DWORD, _DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 68))( LODWORD(v3[1].InvViewMatrix.xy), 0, 0, 0, 0)` |
| `gbBinkVideo::InitSceneAudio` | inline | `gbBinkVideo` | 24 | no_idb_vtbl_struct | `(*(void (**)(gbBinkVideo *, int, int, _DWORD))(*(_DWORD *)this + 24))(this, 1000, 1, 0)` |
| `gbBinkVideo::LoadScreenScene` | vftable_local | `int` | 3340 | self_arg_mismatch | `(**(void (***)(int, bool))(v6 + 3340))(v6 + 3340, *(_DWORD *)(v6 + 348) > 0)` |
| `gbBinkVideo::IsSceneReady` | inline | `int` | 84 | self_arg_mismatch | `(*(int (__stdcall **)(int *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 84))(v6, 0)` |
| `gbBinkVideo::IsSceneReady` | inline | `gbGfxManager` | 88 | no_vtables_declaration | `(*(void (**)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `gbBinkVideo::IsSceneReady` | inline | `_DWORD` | 68 | non_class_hint | `(*(void (__stdcall **)(_DWORD, _DWORD, _DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(v3[1].InvViewMatrix.xy) + 68))( LODWORD(v3[1].InvViewMatrix.xy), 0, 0, 0, 0)` |
| `UIGameFrm::_init_44f8d0` | inline | `UISceneFrm` | 24 | self_arg_mismatch | `(*(void (**)(UISceneFrm *, int, int, _DWORD))(*(_DWORD *)&m_pUtil->UIWnd + 24))(m_pUtil, 1000, 1, 0)` |
| `UISceneFrm::InitGameUI` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(int (**)(UIPushButton *, int, LONG *, UISceneFrm *))(*(_DWORD *)&v8->UIWnd + 16))( v8, 2, &this->m_map.m_rect.right, this)` |
| `::RenderText` | inline | `ArraySlots` | 12 | no_vtables_declaration | `(*(void (**)(ArraySlots *))(*(_DWORD *)_this + 12))(_this)` |
| `::PostRender` | inline | `int` | 4 | non_class_hint | `(*(void (**)(int, UIScenePanel *))(*(_DWORD *)m_hSettingsUI + 4))(m_hSettingsUI, _this)` |
| `::StopAllSounds` | inline | `int` | 8 | non_class_hint | `(*(void (**)(int, _DWORD, int))(*(_DWORD *)v29 + 8))(v29, LODWORD(fFade), nFlags)` |
| `CCCTData::Create_8770` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, __int16 *, int *, CCCTData *))(v2 + 16))( &this->_tail_000[386032], &word_A00552, &v70, this)` |
| `CCCTData::Create_8770` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, __int16 *, int *, CCCTData *))(*(_DWORD *)&v19->UIWnd + 16))( v19, &word_A00552, &v77, this)` |
| `CCCTData::Create_8770` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, __int16 *, int *, CCCTData *))(*(_DWORD *)&this->_tail_000[386184] + 16))( &this->_tail_000[386184], &word_A00552, &v89, this)` |
| `EquipUI::InitEquipUI` | inline | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, _DWORD *, EquipUI *))(*(_DWORD *)&this->m_par[31]._texName[52] + 16))( &this->m_par[31]._texName[52], 161, v105, this)` |
| `EquipUI::InitEquipUI` | vftable_local | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, int *, EquipUI *))(v6 + 16))(&this->m_par[31]._texName[204], 161, &v92, this)` |
| `EquipUI::InitEquipUI` | inline | `_BYTE` | 16 | non_class_hint | `(*(int (**)(_BYTE *, int *, _BYTE *, EquipUI *))(*(_DWORD *)&this->_arr5x4892[22652] + 16))( &this->_arr5x4892[22652], &dword_A00500, &this->_arr5x4892[23316], this)` |
| `EquipUI::InitEquipUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int *, _DWORD *, EquipUI *))(v16 + 16))( &this->_arr5x4892[21428], &dword_A00510, v115, this)` |
| `EquipUI::InitEquipUI` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _DWORD *, EquipUI *, char *, int, int))(v23 + 28))( &this->_arr5x4892[22956], &byte_A00571, v114, this, aUiGamemainuiSw_1, 1, v22)` |
| `EquipUI::InitEquipUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, unsigned __int8 *, EquipUI *, char *, _DWORD, int))(*(_DWORD *)&this->_arr6x344[944] + 28))( &this->_arr6x344[944], &byte_A00543, a8, this, aUiGamemai` |
| `EquipUI::InitEquipUI` | vftable_local | `UIPUSHBUTTON_STATE` | 16 | no_vtables_declaration | `(*(void (**)(UIPUSHBUTTON_STATE *, char *, int *, EquipUI *))(v59 + 16))( &this->m_Pushbtn[5].m_state, &byte_A00568, &v88, this)` |
| `EquipUI::InitEquipUI` | inline | `char` | 28 | non_class_hint | `(*(void (**)(char *, char *, _DWORD *, EquipUI *, char *, int, int))(*(_DWORD *)&this[1].m_par2[61]._texName[224] + 28))( &this[1].m_par2[61]._texName[224], &byte_A00565, v108, thi` |
| `RoleStatePanel::Render` | inline | `EquipUI` | 4 | self_arg_mismatch | `(*(void (**)(EquipUI *))(*(_DWORD *)&this->m_pEquipUI->UIWnd + 4))(this->m_pEquipUI)` |
| `RoleStatePanel::Render` | inline | `MainPropUI` | 4 | self_arg_mismatch | `(*(void (**)(MainPropUI *))(*(_DWORD *)&this->m_pMainPropUI->UIWnd + 4))(this->m_pMainPropUI)` |
| `RoleStatePanel::Render` | inline | `LineupUI` | 4 | self_arg_mismatch | `(*(void (**)(LineupUI *))(*(_DWORD *)&this->m_pLineupUI->UIWnd + 4))(this->m_pLineupUI)` |
| `RoleStatePanel::Update` | inline | `EquipUI` | 8 | self_arg_mismatch | `(*(void (**)(EquipUI *, int, int))(*(_DWORD *)&this->m_pEquipUI->UIWnd + 8))(this->m_pEquipUI, a2, a3)` |
| `RoleStatePanel::Update` | inline | `MainPropUI` | 8 | self_arg_mismatch | `(*(void (**)(MainPropUI *, int, int))(*(_DWORD *)&this->m_pMainPropUI->UIWnd + 8))( this->m_pMainPropUI, a2, a3)` |
| `RoleStatePanel::Update` | inline | `LineupUI` | 8 | self_arg_mismatch | `(*(void (**)(LineupUI *, int, int))(*(_DWORD *)&this->m_pLineupUI->UIWnd + 8))( this->m_pLineupUI, a2, a3)` |
| `RoleStatePanel::HideAll` | inline | `void` | 12 | non_class_hint | `(*(void (**)(void *))(*(_DWORD *)this->m_pTabPanel + 12))(this->m_pTabPanel)` |
| `RoleStatePanel::HideAll` | inline | `MainPropUI` | 20 | self_arg_mismatch | `(*(void (**)(MainPropUI *, int))(*(_DWORD *)&m_pMainPropUI->UIWnd + 20))(m_pMainPropUI, 1)` |
| `RoleStatePanel::HideAll` | inline | `EquipUI` | 20 | self_arg_mismatch | `(*(void (**)(EquipUI *, int))(*(_DWORD *)&m_pEquipUI->UIWnd + 20))(m_pEquipUI, 1)` |
| `RoleStatePanel::HideAll` | inline | `LineupUI` | 20 | self_arg_mismatch | `(*(void (**)(LineupUI *, int))(*(_DWORD *)&m_pLineupUI->UIWnd + 20))(m_pLineupUI, 1)` |
| `UIFrameContainer::Update` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, _DWORD))(*(_DWORD *)m_pfather + 24))( m_pfather, 1003, this->m_id, 0)` |
| `SaleUI::InitCombatUI` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, char *, _DWORD, SaleUI *))(v8 + 28))( this->m_unk_0x6204, 257, v161, aUiFlexFramebar, 0, this)` |
| `SaleUI::InitCombatUI` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, _DWORD *, SaleUI *))(*(_DWORD *)&this->m_unk_0x616c.UIWnd + 16))( &this->m_unk_0x616c, 257, v173, this)` |
| `SaleUI::InitCombatUI` | inline | `char` | 16 | self_arg_mismatch | `(*(void (**)(char *, int, _DWORD *, SaleUI *))(*(_DWORD *)&this->m_unk_0x66f4_view.real_layout_0x66f4.m_unk_0x66f4[48 * *(_DWORD *)&this->m_unk_0x150_view.grid_view_0x150.remarkbuf` |
| `SaleUI::InitCombatUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, SaleUI *))(v28 + 16))(this->m_unk_0x18bd0, 161, &v149, this)` |
| `SaleUI::InitCombatUI` | inline | `CCBResultWindow` | 16 | self_arg_mismatch | `(*(void (**)(CCBResultWindow *, int, _DWORD *, SaleUI *))(*(_DWORD *)&this->m_unk_0x14618[6 * *(_DWORD *)&this->m_unk_0x150_view[20]].UIWnd + 16))( &this->m_unk_0x14618[6 * *(_DWOR` |
| `SaleUI::InitCombatUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, _BYTE *, SaleUI *, char *, _DWORD, int))(*(_DWORD *)this->m_unk_0x18fdc + 28))( this->m_unk_0x18fdc, 263, &this->m_unk_0x18fdc[344], this, aUiAssistantCo` |
| `ScreenEffectRingNode::LoadResources` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, aEffectRayTga)` |
| `ScreenEffectRingNode::Create` | inline | `ScreenEffectRingNode` | 12 | self_arg_mismatch | `(*(void (**)(ScreenEffectRingNode *, _DWORD))(*(_DWORD *)&this->gbChain1DNode + 12))(this, 0)` |
| `ScreenEffectRingNode::IsFadeActive` | inline | `int` | 4 | non_class_hint | `(*(int (**)(int))(*(_DWORD *)m_numNode + 4))(m_numNode)` |
| `UITitle_JDHY::PopulateContent` | vftable_local | `_BYTE` | 28 | self_arg_mismatch | `(*(void (**)(_BYTE *, int *, int *, UITitle_JDHY *, char *, int, int))(v20 + 28))( this->m_unk_0x25E9C[2], &byte_A00708, &v112, this, aUiGamemainuiSy_10, 1, v19)` |
| `UITitle_JDHY::PopulateContent` | inline | `int` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(int *, int *, UITitle_JDHY *, char *, int, int))(*(_DWORD *)&this->m_unk_0x45768[0][0] + 28))( &byte_A00702, &v120, this, aUiGamemainuiSy_1, 1, v22)` |
| `UITitle_JDHY::PopulateContent` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, ARC_PlayerAtt *, int *, UITitle_JDHY *, char *, int))(v25 + 28))( this->m_unk_0x45A28, &g_PlayerAttBuffer2, this->m_unk_0x45A18, this, aUiGamemainuiCo, v26)` |
| `UITitle_JDHY::InitNoteItems` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void (**)(UIStatic *, int *, _DWORD *, UITitle_JDHY *))(*(_DWORD *)&p_m_NoteID->UIWnd + 16))( p_m_NoteID, &byte_A00703, v10, this)` |
| `UIGameFrm::HideAll` | inline | `UISceneMap` | 12 | self_arg_mismatch | `(*(void (**)(UISceneMap *))(*(_DWORD *)&this->m_SceneMap.UIWnd + 12))(&this->m_SceneMap)` |
| `UIGameFrm::HideAll` | inline | `RoleStatePanel` | 20 | self_arg_mismatch | `(*(void (**)(RoleStatePanel *, int))(*(_DWORD *)&m_nMode->UIWnd + 20))(m_nMode, 1)` |
| `UIGameFrm::Update` | inline | `UITitle_YXXX` | 8 | self_arg_mismatch | `(*(void (**)(UITitle_YXXX *, int, int))(*(_DWORD *)&m_pGameObjB->UIWnd + 8))( m_pGameObjB, a2, a3)` |
| `UIGameFrm::Update` | inline | `UISceneMap` | 8 | self_arg_mismatch | `(*(int (**)(UISceneMap *, int, int))(*(_DWORD *)&this->m_SceneMap.UIWnd + 8))( &this->m_SceneMap, a2, a3)` |
| `UIGameFrm::Render` | inline | `UITitle_YXXX` | 4 | self_arg_mismatch | `(*(void (**)(UITitle_YXXX *))(*(_DWORD *)&m_pGameObjB->UIWnd + 4))(m_pGameObjB)` |
| `UIGameFrm::Render` | inline | `UISceneMap` | 4 | self_arg_mismatch | `(*(void (**)(UISceneMap *))(*(_DWORD *)&this->m_SceneMap.UIWnd + 4))(&this->m_SceneMap)` |
| `UIGameFrm::HideAll` | inline | `_BYTE` | 20 | non_class_hint | `(*(void (**)(_BYTE *, int))(*(_DWORD *)m_pGameObj + 20))(m_pGameObj, 1)` |
| `PropUI::InitPlayerList` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, char *, _DWORD, PropUI *))(v6 + 28))( this->m_frameBar, 513, v72, aUiFlexFramebar, 0, this)` |
| `PropUI::InitPlayerList` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, int *, PropUI *))(*(_DWORD *)&this->m_itemGrid[this->i].UIWnd + 16))( &this->m_itemGrid[this->i], 513, &v63, this)` |
| `PropUI::InitPlayerList` | vftable_local | `int` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(int, _inline_PropUI_m_quantityBtnGroup *, PropUI *, char *, _DWORD, int))(v20 + 28))( 546, &this->m_quantityBtnGroup, this, aUiAssistantCom_6, 0, v52)` |
| `PropUI::InitPlayerList` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, PropUI *))(v41 + 16))(this->m_categoryWord, 2, v80, this)` |
| `PropUI::InitPlayerList` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, _BYTE *, PropUI *, char *, _DWORD, int))(*(_DWORD *)this->m_noBtn + 28))( this->m_noBtn, 519, &this->m_noBtn[344], this, aUiGamemainuiMu_1, 0, v47)` |
| `MainPropUI::CreateCoverTemplate` | inline | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, _DWORD *, MainPropUI *))(*(_DWORD *)&this->m_particlePoolUpdateByMode[80]._texName[52] + 16))( &this->m_particlePoolUpdateByMode[80]._texName[52], 161, v4` |
| `MainPropUI::CreateCoverTemplate` | vftable_local | `char` | 28 | non_class_hint | `(*(void (**)(char *, char *, UIPar_TimeCtrl *, MainPropUI *, char *, int, unsigned int))(v34 + 28))( &this->m_particlePoolUpdateByMode[85]._texName[36], byte_A00110, &this->m_parti` |
| `RoleStatePanel::Render` | inline | `SwordUI` | 4 | self_arg_mismatch | `(*(void (**)(SwordUI *))(*(_DWORD *)&this->m_unk_0x2afc8->UIWnd + 4))(this->m_unk_0x2afc8)` |
| `RoleStatePanel::Update` | inline | `SwordUI` | 8 | self_arg_mismatch | `(*(void (**)(SwordUI *, int, int))(*(_DWORD *)&this->m_unk_0x2afc8->UIWnd + 8))( this->m_unk_0x2afc8, a2, a3)` |
| `RoleStatePanel::HideAll` | inline | `SwordUI` | 20 | self_arg_mismatch | `(*(void (**)(SwordUI *, int))(*(_DWORD *)&m_unk_0x2afc8->UIWnd + 20))(m_unk_0x2afc8, 1)` |
| `SwordUI::~SwordUI` | inline | `UI3DCtrl` | 12 | self_arg_mismatch | `(*(void (**)(UI3DCtrl *))(*(_DWORD *)&this->m_Sword.UIWnd + 12))(&this->m_Sword)` |
| `CCCTData::Create_8770` | vftable_local | `char` | 16 | non_class_hint | `(*(void (**)(char *, __int16 *, int *, CCCTData *))(v2 + 16))( &this->_tail_000[386032], &word_A00552, &v70, this)` |
| `CCCTData::Create_8770` | inline | `char` | 28 | non_class_hint | `(*(void (**)(char *, __int16 *, _DWORD *, char *, _DWORD, CCCTData *))(*(_DWORD *)&this->_tail_000[385492] + 28))( &this->_tail_000[385492], &word_A00552, v104, aUiFlexBarTga, 0, t` |
| `CCCTData::Create_8770` | vftable_local | `char` | 28 | non_class_hint | `(*(int (**)(char *, char *, int *, CCCTData *, _DWORD, int, int))(v7 + 28))( &this->_tail_000[389984], byte_A00529, &p_DWORD, this, 0, 1, v6)` |
| `CCCTData::Create_8770` | inline | `char` | 16 | non_class_hint | `(*(void (**)(char *, __int16 *, int *, CCCTData *))(*(_DWORD *)&this->_tail_000[386184] + 16))( &this->_tail_000[386184], &word_A00552, &v89, this)` |
| `PalScriptIdleObj::LoadScriptTexture` | inline | `PalScriptIdleObj` | 12 | self_arg_mismatch | `(*(void (**)(PalScriptIdleObj *))(*(_DWORD *)&this->PalScriptWaitObj + 12))(this)` |
| `LineupUI::InitListView` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, _DWORD *, LineupUI *))(*(_DWORD *)&v10->UIWnd + 16))( v10, v14, v103, this)` |
| `LineupUI::InitListView` | inline | `char` | 16 | non_class_hint | `(*(int (**)(char *, int, _DWORD *, LineupUI *))(*(_DWORD *)v9 + 16))( v9, dword_56B6F0[v2], v103, this)` |
| `LineupUI::InitListView` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, void **, LineupUI *, _DWORD, int, int))(*(_DWORD *)&this->m_btnPar2[67].m_time.bNote + 28))( &this->m_btnPar2[67].m_time.bNote, 777, &this->m_btnPar2[58]` |
| `LineupUI::RebuildSystemPage` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, _DWORD *, LineupUI *))(*(_DWORD *)&this->stp_BarR.UIWnd + 16))( &this->stp_BarR, 161, v42, this)` |
| `LineupUI::RebuildSystemPage` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, UIFrameContainer *, LineupUI *, char *, int, int))(*(_DWORD *)this->stp_State + 28))( this->stp_State, &byte_A00102, &this->stp_Effect + 1, this, aUiG` |
| `LineupUI::RebuildSystemPage` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, UIFrameContainer *, LineupUI *, char *, int, int))(*(_DWORD *)this->stp_Prop + 28))( &byte_A00105, &this->stp_Effect + 1, this, aUiGamemainuiCo_28, 1` |
| `LineupUI::RebuildSystemPage` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, UIFrameContainer *, LineupUI *, char *, int, unsigned int))(v32 + 28))( this->stp_Exit, byte_A00110, &this->stp_Effect + 1, this, aUiGamemainuiCo_13, ` |
| `LineupUI::CreatePreviewScene` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, char *, int *, LineupUI *))(*(_DWORD *)this->m_unk_0x170 + 16))( this->m_unk_0x170, byte_1234567, &v59, this)` |
| `LineupUI::CreatePreviewScene` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, LineupUI *))(v11 + 16))(this->m_unk_0x11c0, 161, &v55, this)` |
| `LineupUI::CreatePreviewScene` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, const char *, char *, LineupUI *, char *, int, int))(*(_DWORD *)v27 + 28))( v27, (&off_56B97C)[v25], pszName, this, &aUiGamemainuiLi[v46], 1, v24)` |
| `LineupUI::RebuildNavPage` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, LineupUI *))(*(_DWORD *)this->stp_State + 16))( this->stp_State, 161, v43, this)` |
| `LineupUI::RebuildNavPage` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_State[152] + 28))( &this->stp_State[152], &byte_A00102, &this->m_unk_0x1128[136], this, ` |
| `LineupUI::RebuildNavPage` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(v33 + 28))( &this->stp_Exit[152], byte_A00110, &this->m_unk_0x1128[136], this, aUiGamemainuiCo_13, 1, v32)` |
| `LineupUI::RebuildExitPage` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, LineupUI *))(*(_DWORD *)&this->stp_State[16] + 16))( &this->stp_State[16], 161, v44, this)` |
| `LineupUI::RebuildExitPage` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_State[168] + 28))( &this->stp_State[168], &byte_A00102, this->m_unk_0x11c0, this, aUiGam` |
| `LineupUI::RebuildExitPage` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, LineupUI *))(v13 + 16))(this->m_unk_0x1128, 161, v47, this)` |
| `LineupUI::RebuildExitPage` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(v34 + 28))( &this->stp_Exit[168], byte_A00110, this->m_unk_0x11c0, this, aUiGamemainuiCo_13, 1, v33)` |
| `LineupUI::RebuildCaptionPage` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, LineupUI *))(v5 + 16))(&this->stp_State[140], 161, v43, this)` |
| `LineupUI::RebuildCaptionPage` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, LineupUI *))(*(_DWORD *)&this->stp_State[292] + 16))( &this->stp_State[292], 161, v43, this)` |
| `LineupUI::RebuildFontPage` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, LineupUI *))(*(_DWORD *)&this->stp_State[8] + 16))( &this->stp_State[8], 161, v39, this)` |
| `LineupUI::RebuildFontPage` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_Magic[160] + 28))( &this->stp_Magic[160], &byte_A00103, &this->m_unk_0x1128[144], this, ` |
| `LineupUI::RebuildFontPage` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(v29 + 28))( &this->stp_Exit[160], byte_A00110, &this->m_unk_0x1128[144], this, aUiGamemainuiCo_13, 1, v27)` |
| `LineupUI::RebuildMainPage` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, LineupUI *))(*(_DWORD *)this->stp_State + 16))( this->stp_State, 161, v40, this)` |
| `LineupUI::RebuildMainPage` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(*(_DWORD *)&this->stp_State[152] + 28))( &this->stp_State[152], &byte_A00102, &this->m_unk_0x1128[136], this, ` |
| `LineupUI::RebuildMainPage` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _BYTE *, LineupUI *, char *, int, int))(v11 + 28))( &this->stp_Magic[152], &byte_A00103, &this->m_unk_0x1128[136], this, aUiGamemainuiCo_26, 1, v13)` |
| `SkillUI::InitSkillUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, char *, _DWORD *, SkillUI *))(v10 + 16))( this->m_timeBar, &g_PlayerAttBuffer._todo_074[140], v79, this)` |
| `SkillUI::InitSkillUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _DWORD *, SkillUI *, char *, _DWORD, int))(*(_DWORD *)this->m_btnConfirm + 28))( this->m_btnConfirm, &g_PlayerAttBuffer._todo_074[164], v78, this, aUi` |
| `SkillUI::InitSkillUI` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, char *, tagRECT *, SkillUI *))(*(_DWORD *)&this->m_aRemarkFrame[0].UIWnd + 16))( this->m_aRemarkFrame, &g_PlayerAttBuffer._todo_074[174], &this->m_` |
| `::Update2` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1021, _this->m_id, 1)` |
| `CCBUIPanel::InitPanel` | inline | `UIStatic` | 28 | self_arg_mismatch | `(*(void (**)(UIStatic *, int, int, int, int, int, int, int, int, CCBUIPanel *))(*(_DWORD *)&this->m_unk_0x168.UIWnd + 28))( &this->m_unk_0x168, 240, 1536, 1024, *m_rcPanel, m_rcPan` |
| `CCBUIPanel::InitPanel` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, CCBPanelSlot *, CCBUIPanel *))(*(_DWORD *)this->m_unk_0x48b8 + 16))( this->m_unk_0x48b8, 240, &this->m_aSlots[38], this)` |
| `StateUI::CreatePreviewScene` | inline | `float` | 16 | non_class_hint | `(*(void (**)(float *, int *, LONG *, StateUI *))(*(_DWORD *)p_m_ratioh + 16))( p_m_ratioh, &unk_A00001, p_right, this)` |
| `StateUI::CreatePreviewScene` | inline | `char` | 28 | non_class_hint | `(*(void (**)(char *, const char *, char *, StateUI *, char *, int, int))(*(_DWORD *)v27 + 28))( v27, (&off_56B97C)[v25], pszName, this, &aUiGamemainuiLi[v46], 1, v24)` |
| `UITitle::InitRoles` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, unsigned __int8 *, tagRECT *, UITitle *))(*(_DWORD *)&m_subObjA->UIWnd + 16))( m_subObjA, g_PalScriptTemplate, &this->m_rcWidgetRect, this)` |
| `UITitle::InitRoles` | inline | `_inline_UITitle_m_RoleDataA` | 28 | self_arg_mismatch | `(*(void (**)(_inline_UITitle_m_RoleDataA *, unsigned int *, tagRECT *, UITitle *, int, _DWORD, int))(*(_DWORD *)this->m_RoleDataA.m_btnBytesA + 28))( &this->m_RoleDataA, &dword_AAB` |
| `UITitle::InitRoles` | inline | `_inline_UITitle_m_RoleDataB` | 28 | self_arg_mismatch | `(*(void (**)(_inline_UITitle_m_RoleDataB *, char *, tagRECT *, UITitle *, int, _DWORD, int))(*(_DWORD *)this->m_RoleDataB.m_btnBytesB + 28))( &this->m_RoleDataB, (char *)&dword_AAB` |
| `UITitle::InitRoles` | inline | `_inline_UITitle_m_RoleDataC` | 28 | self_arg_mismatch | `(*(void (**)(_inline_UITitle_m_RoleDataC *, char *, tagRECT *, UITitle *, int, _DWORD, int))(*(_DWORD *)this->m_RoleDataC.m_btnBytesC + 28))( &this->m_RoleDataC, (char *)&dword_AAB` |
| `StateUI::ShowById` | inline | `int` | 28 | non_class_hint | `(*(void (**)(int, _DWORD, _BYTE *, StateUI *, char *, int))(*(_DWORD *)v11 + 28))( v11, *ida, v15, this, v9, v10)` |
| `StateUI::CreatePreviewScene` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, char *, int *, StateUI *))(*(_DWORD *)&this->m_unk_0x170[0].UIWnd + 16))( this->m_unk_0x170, byte_1234567, &v58, this)` |
| `StateUI::CreatePreviewScene` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, const char *, char *, StateUI *, char *, int, int))(*(_DWORD *)m_unk_0x25ce0 + 28))( m_unk_0x25ce0, (&off_56B97C)[v25], pszName, this, &aUiGamemainuiLi[v45], ` |
| `StateUI::RebuildNavPage` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, _DWORD *, StateUI *))(*(_DWORD *)&this->m_unk_0x170[5].UIWnd + 16))( &this->m_unk_0x170[5], 161, v43, this)` |
| `StateUI::RebuildNavPage` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, UIFrameContainer *, StateUI *, char *, int, int))(*(_DWORD *)this->m_unk_0x500 + 28))( this->m_unk_0x500, &byte_A00102, &this->m_unk_0x1118 + 1, this,` |
| `StateUI::RebuildNavPage` | inline | `char` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(char *, UIFrameContainer *, StateUI *, char *, int, int))(*(_DWORD *)&this->m_unk_0x500[1032] + 28))( &byte_A00105, &this->m_unk_0x1118 + 1, this, aUiGamemai` |
| `StateUI::RebuildNavPage` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, UIFrameContainer *, StateUI *, char *, int, unsigned int))(v33 + 28))( &this->m_unk_0x500[2752], byte_A00110, &this->m_unk_0x1118 + 1, this, aUiGamema` |
| `LineupUI::InitListView` | inline | `UIStatic` | 28 | self_arg_mismatch | `(*(void (**)(UIStatic *, int, float *, LineupUI *, char *, _DWORD, int))(*(_DWORD *)&this->m_btnPar2[71]._element.UIWnd + 28))( &this->m_btnPar2[71]._element, 789, &this->m_btnPar2` |
| `LineupUI::OnMessage` | inline | `gbTexture` | 24 | self_arg_mismatch | `(*(void (**)(gbTexture *, _DWORD))(*(_DWORD *)&this->m_btnPar2[124]._element.m_disablepic->gbRefObject + 24))( this->m_btnPar2[124]._element.m_disablepic, 0)` |
| `MainEquipUI::InitMainEquipUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD *, MainEquipUI *))(v4 + 16))( &this->me_Role[2].m_RoleAttCng[6].m_mouseoff, 4353, v75, this)` |
| `MainEquipUI::InitMainEquipUI` | inline | `char` | 28 | non_class_hint | `(*(void (**)(char *, int, int *, MainEquipUI *, char *, _DWORD, int))(*(_DWORD *)&this->me_Role[2].m_EquipAdorn2.m_caption[116] + 28))( &this->me_Role[2].m_EquipAdorn2.m_caption[11` |
| `MainEquipUI::CreateUI` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, UIWnd **, MainEquipUI *, char *, int *))(v14 + 28))( &this->me_Role[1].m_EquipAdorn2.m_hasDBclk, &byte_A00607, &v71, this, aUiGamemainuiJu_5, p_capaci` |
| `MainEquipUI::CreateUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, char *, int *, MainEquipUI *))(v50 + 16))( &this->me_Role[1].m_RoleAttCng[7].m_mouseoff, byte_A00602, &v75, this)` |
| `MainEquipUI::CreateUI` | inline | `float` | 16 | non_class_hint | `(*(void (**)(float *, char *, int *, MainEquipUI *))(*(_DWORD *)p_m_ratiow + 16))( p_m_ratiow, byte_A00602, &v75, this)` |
| `MainEquipUI::CreateFromData` | inline | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, char *, int *, MainEquipUI *, _DWORD, int, int))(*(_DWORD *)&this->me_Role[5].m_Headbk.m_mouseoff + 28))( &this->me_Role[5].m_Headbk.m_mouseoff, &byte_A00417, ` |
| `MainEquipUI::CreateFromData` | vftable_local | `char` | 28 | non_class_hint | `(*(void (**)(char *, char *, _DWORD *, MainEquipUI *, char *, int, int))(v31 + 28))( (char *)&this->m_role[4].Remark.skillCount + 130, &byte_A00428, v43, this, aUiGamemainuiCo_45, ` |
| `MainEquipUI::CreateListPanel` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, char *, int *, MainEquipUI *))(v16 + 16))( &this->me_Role[4].m_QiBar.m_IsGetit, byte_A00401, &v33, this)` |
| `MainEquipUI::HandleMessage` | inline | `void` | 24 | non_class_hint | `(*(int (**)(void *, int, _DWORD, _DWORD))(*(_DWORD *)m_textx + 24))(m_textx, 1000, 0, 0)` |
| `MainEquipUI::HandleMessage` | inline | `Parent_Data` | 24 | no_vtables_declaration | `(*(int (**)(Parent_Data *, int, _DWORD, _DWORD))(*(_DWORD *)m_fonttype + 24))( m_fonttype, 1000, 0, 0)` |
| `MainEquipUI::HandleMessage` | inline | `float` | 24 | self_arg_mismatch | `(*(int (**)(float, int, _DWORD, _DWORD))(*(_DWORD *)LODWORD(m_ratioh) + 24))( _pal3_coerce_f32(LODWORD(m_ratioh)), 1000, 0, 0)` |
| `RoleStatePanel::Render` | inline | `gbTexture` | 4 | self_arg_mismatch | `(*(void (**)(gbTexture *))(*(_DWORD *)&this->m_roles[4].m_WuLing[0].m_pbk->gbRefObject + 4))(this->m_roles[4].m_WuLing[0].m_pbk)` |
| `RoleStatePanel::Update` | inline | `gbTexture` | 8 | self_arg_mismatch | `(*(void (**)(gbTexture *, int, int))(*(_DWORD *)&this->m_roles[4].m_WuLing[0].m_pbk->gbRefObject + 8))( this->m_roles[4].m_WuLing[0].m_pbk, a2, a3)` |
| `RoleStatePanel::HideAll` | inline | `gbTexture` | 20 | self_arg_mismatch | `(*(void (**)(gbTexture *, int))(*(_DWORD *)&m_pbk->gbRefObject + 20))(m_pbk, 1)` |
| `StateUI::CreatePreviewScene` | inline | `float` | 28 | non_class_hint | `(*(void (**)(float *, const char *, char *, StateUI *, char *, int, int))(*(_DWORD *)p_m_posy + 28))( p_m_posy, (&off_56B97C)[v25], pszName, this, &aUiGamemainuiLi[v45], 1, v24)` |
| `StateUI::CreatePreviewScene` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, const char *, _BYTE *, StateUI *))(*(_DWORD *)&v26->UIWnd + 16))( v26, (&off_56BA08)[v25], &this->m_unk_0x25ce0[1212], this)` |
| `UIAnimateCtrlEX::Render` | inline | `_BYTE` | 4 | non_class_hint | `(*(void (**)(_BYTE *))(*(_DWORD *)&this->m_ResultWnd.m_bClosed + 4))(&this->m_ResultWnd.m_bClosed)` |
| `UIAnimateCtrlEX::Update` | inline | `_BYTE` | 8 | non_class_hint | `(*(void (**)(_BYTE *, int, _DWORD))(*(_DWORD *)&this->m_ResultWnd.m_bClosed + 8))( &this->m_ResultWnd.m_bClosed, a2, 0)` |
| `UISceneFrm::InitGameUI` | inline | `char` | 28 | non_class_hint | `(*(void (**)(char *, int, gbColorQuad *, UISceneFrm *, char *, _DWORD, int))(*(_DWORD *)&this->m_face.m_face[1].m_text[4] + 28))( &this->m_face.m_face[1].m_text[4], 6, p_m_wndcolor` |
| `UIScenePanel::CreateSettingsUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, _DWORD, int *, UIScenePanel *))(v5 + 16))(&this->m_unk_0x20e4[2068], 0, &v53, this)` |
| `UIScenePanel::CreateSettingsUI` | vftable_local | `_BYTE` | 32 | non_class_hint | `(*(int (**)(_BYTE *, int, int *, UIScenePanel *, int, int))(v18 + 32))( &this->m_unk_0x2c70[84], 161, &v49, this, off_59DDB4, v17)` |
| `UITitle_JDHY::PopulateContent` | vftable_local | `char` | 28 | non_class_hint | `(*(void (**)(char *, int *, int *, UITitle_JDHY *, char *, int))(v16 + 28))( &this->m_ParticlesFront[125]._texName[12], &byte_A00704, &v112, this, aUiGamemainuiSy_6, v15)` |
| `UITitle_XJTM::CreateSubWidgets` | inline | `_BYTE` | 16 | non_class_hint | `(*(int (**)(_BYTE *, _DWORD, int *, UITitle_XJTM *))(*(_DWORD *)p_m_mouseoff + 16))( p_m_mouseoff, 0, &v16, this)` |
| `MainEquipUI::InitMainEquipUI` | vftable_local | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, _DWORD *, MainEquipUI *))(v4 + 16))( &this->me_Role[2].m_RoleAtt[5].m_text[12], 4353, v75, this)` |
| `MainEquipUI::CreateUI` | inline | `char` | 16 | non_class_hint | `(*(void (**)(char *, char *, int *, MainEquipUI *))(*(_DWORD *)&this->me_Role[1].m_RoleAtt[7].m_text[4] + 16))( &this->me_Role[1].m_RoleAtt[7].m_text[4], byte_A00602, &v75, this)` |
| `MainEquipUI::HandleMessage` | inline | `gbTexture` | 24 | self_arg_mismatch | `(*(int (**)(gbTexture *, int, _DWORD, _DWORD))(*(_DWORD *)&v41->gbRefObject + 24))( v41, 1000, 0, 0)` |
| `TaskBookUI::CreateEntry` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, _DWORD, int *, TaskBookUI *))(v9 + 16))( &this->m_btnPar2[13][4].m_isSubA, 0, &v43, this)` |
| `UITitle_ArcSave::InitEquipScreen` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, int *, UITitle_ArcSave *))(*(_DWORD *)&this->m_unk_0x118.UIWnd + 16))( &this->m_unk_0x118, 1025, &v23, this)` |
| `UITitle_ArcSave::InitEquipScreen` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, UITitle_ArcSave *, char *, _DWORD, int))(*(_DWORD *)&this->m_unk_0x378[344] + 28))( &this->m_unk_0x378[344], 1028, &a2, this, aSubgameHocksho_0, 0` |
| `UITitle_ArcSave::InitEquipScreen` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, UITitle_ArcSave *, char *, _DWORD, int))(v13 + 28))( this->m_unk_0x378, 1027, &a2, this, aSubgameHocksho_0, 0, v12)` |
| `UITitle_YXXX::Init` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, _DWORD *, UITitle_YXXX *))(*(_DWORD *)&this->m_frame.UIWnd + 16))( &this->m_frame, -1430519792, v8, this)` |
| `UITitle_YXXX::Init` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void (**)(UIButton *, int, _DWORD *, UITitle_YXXX *, char *, _DWORD, int))(*(_DWORD *)&m_buttons->UIWnd + 28))( m_buttons, *v6, v8, this, aSubgameHocksho_0, 0, 1)` |
| `UITitle_YXXX::Init` | inline | `PalScript` | 28 | no_idb_vtbl_struct | `(*(void (**)(PalScript *, int, _DWORD *, UITitle_YXXX *, char *, _DWORD, int))(*(_DWORD *)m_unk_0x2e0 + 28))( m_unk_0x2e0, *v6, v8, this, aSubgameHocksho_0, 0, 1)` |
| `ChoseCompose::Init` | inline | `UIButton::UIBUTTON_STATE` | 24 | no_vtables_declaration | `(*(void (**)(UIButton::UIBUTTON_STATE, int, _DWORD, _DWORD))(*(_DWORD *)v6 + 24))(v6, 1000, 0, 0)` |
| `MainEquipUI::InitMainEquipUI` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, MainEquipUI *, char *, _DWORD, int))(v38 + 28))( &this->me_Role[2].m_EquipAdorn2.m_bBigFont, 4372, &v63, this, aUiGamemainuiMu_0, 0, v36)` |
| `MainEquipUI::CreateFromData` | inline | `UIStatic` | 28 | self_arg_mismatch | `(*(void (**)(UIStatic *, char *, _DWORD *, MainEquipUI *, char *, int, int))(*(_DWORD *)&this->me_Role[4].m_RoleAtt[2].UIWnd + 28))( &this->me_Role[4].m_RoleAtt[2], &byte_A00403, v` |
| `RoleStatePanel::Render` | inline | `_DWORD` | 4 | non_class_hint | `(*(void (**)(_DWORD))(*(_DWORD *)LODWORD(this->m_roles[4].m_WuLing[1].m_ratioh) + 4))(LODWORD(this->m_roles[4].m_WuLing[1].m_ratioh))` |
| `RoleStatePanel::Render` | inline | `int` | 4 | non_class_hint | `(*(void (**)(int))(*(_DWORD *)this->m_roles[4].m_WuLing[1].m_align + 4))(this->m_roles[4].m_WuLing[1].m_align)` |
| `RoleStatePanel::Render` | inline | `Parent_Data` | 4 | no_vtables_declaration | `(*(void (**)(Parent_Data *))(*(_DWORD *)this->m_roles[4].m_WuLing[1].m_fonttype + 4))(this->m_roles[4].m_WuLing[1].m_fonttype)` |
| `RoleStatePanel::Update` | inline | `_DWORD` | 8 | non_class_hint | `(*(void (**)(_DWORD, int, int))(*(_DWORD *)LODWORD(this->m_roles[4].m_WuLing[1].m_ratioh) + 8))( LODWORD(this->m_roles[4].m_WuLing[1].m_ratioh), a2, a3)` |
| `RoleStatePanel::Update` | inline | `int` | 8 | non_class_hint | `(*(void (**)(int, int, int))(*(_DWORD *)this->m_roles[4].m_WuLing[1].m_align + 8))( this->m_roles[4].m_WuLing[1].m_align, a2, a3)` |
| `RoleStatePanel::Update` | inline | `Parent_Data` | 8 | no_vtables_declaration | `(*(void (**)(Parent_Data *, int, int))(*(_DWORD *)this->m_roles[4].m_WuLing[1].m_fonttype + 8))( this->m_roles[4].m_WuLing[1].m_fonttype, a2, a3)` |
| `RoleStatePanel::HideAll` | inline | `int` | 12 | non_class_hint | `(*(void (**)(int))(*(_DWORD *)this->m_roles[4].m_WuLing[1].m_align + 12))(this->m_roles[4].m_WuLing[1].m_align)` |
| `RoleStatePanel::HideAll` | inline | `float` | 20 | self_arg_mismatch | `(*(void (**)(float, int))(*(_DWORD *)LODWORD(m_ratiow) + 20))(_pal3_coerce_f32(LODWORD(m_ratiow)), 1)` |
| `RoleStatePanel::HideAll` | inline | `Parent_Data` | 20 | no_vtables_declaration | `(*(void (**)(Parent_Data *, int))(*(_DWORD *)m_fonttype + 20))(m_fonttype, 1)` |
| `CCBUI::HideAll` | inline | `UIStaticCB` | 20 | no_vtables_declaration | `(*(void (**)(UIStaticCB *, int))(*(_DWORD *)m_pTrickName + 20))(m_pTrickName, 1)` |
| `PropUI::InitPlayerList` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, _BYTE *, PropUI *))(*(_DWORD *)&this->m_MoneyRemark.m_unk_0x98[4] + 16))( &this->m_MoneyRemark.m_unk_0x98[4], 513, &this->m_MoneyRemark.m_mouseoff, this)` |
| `UIRoleSelectDialog::Render` | inline | `UIWnd` | 4 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *))(*(_DWORD *)v2 + 4))(v2)` |
| `UIRoleSelectDialog::Update` | inline | `int` | 8 | self_arg_mismatch | `(*(void (__stdcall **)(int, int))(*(_DWORD *)&this->m_face[184 * v8 + 80] + 8))(arg0, a3)` |
| `UISceneFrm::InitGameUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, int, gbColorQuad *, UISceneFrm *, char *, _DWORD, int))(*(_DWORD *)this->m_face.m_state[1].m_unk_0x98 + 28))( this->m_face.m_state[1].m_unk_0x98, 8, p_m_wndco` |
| `UISceneFrm::InitGameUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(int (**)(_BYTE *, int, _BYTE *, UISceneFrm *))(v5 + 16))( &this->m_map[92], 2, &this->m_map[24], this)` |
| `UISceneFrm::InitGameUI` | inline | `_BYTE` | 16 | non_class_hint | `(*(int (**)(_BYTE *, int, _BYTE *, UISceneFrm *))(*(_DWORD *)&this->m_map[244] + 16))( &this->m_map[244], 2, &this->m_map[24], this)` |
| `CCBControlWindow::CreateControls` | inline | `unsigned int` | 16 | non_class_hint | `(*(void (**)(unsigned int, int, int *, UIWnd *))(*(_DWORD *)v5[1].m_fontcolor.Color + 16))( v5[1].m_fontcolor.Color, 161, pRect, v5)` |
| `CCBPanelSlot::ShowClipped_2` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(void (__stdcall **)(int, int, _DWORD))(v2 + 24))(1000, a2, 0)` |
| `RoleSystem::CheckScriptTrigger` | inline | `_DWORD` | 32 | non_class_hint | `(*(void (**)(_DWORD, _DWORD *))(*(_DWORD *)LODWORD(this->m_fDirY) + 32))(LODWORD(this->m_fDirY), v8)` |
| `::Create_28` | inline | `IDirectInput8` | 12 | no_vtables_declaration | `(*(int (__stdcall **)(IDirectInput8 *, int *, IDirectInputDevice8 **, _DWORD))(*(_DWORD *)_this->m_lpDI + 12))( _this->m_lpDI, dword_573810, &_this->m_lpDIDMouse, 0)` |
| `::Create_28` | inline | `IDirectInputDevice8` | 44 | no_vtables_declaration | `(*(void (__stdcall **)(IDirectInputDevice8 *, int *))(*(_DWORD *)*p_m_lpDIDMouse + 44))( *p_m_lpDIDMouse, dword_573C64)` |
| `::Create_28` | inline | `IDirectInputDevice8` | 52 | no_vtables_declaration | `(*(void (__stdcall **)(IDirectInputDevice8 *, int, int))(*(_DWORD *)v7 + 52))(v7, hwnd, 5)` |
| `::_thunk_vtbl8` | inline | `IDirectInputDevice8` | 32 | no_vtables_declaration | `(*(int (__stdcall **)(IDirectInputDevice8 *))(*(_DWORD *)m_lpDIDMouse + 32))(m_lpDIDMouse)` |
| `::GRPinput` | inline | `IDirectInputDevice8` | 36 | no_vtables_declaration | `(*(int (__stdcall **)(IDirectInputDevice8 *, int, _BYTE *))(*(_DWORD *)_this->m_lpDIDKeyboard + 36))( _this->m_lpDIDKeyboard, 256, &_this->m_keyStates[270])` |
| `::Update_34` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int))(*(_DWORD *)g_nRenderMode + 20))(g_nRenderMode)` |
| `::Render_21` | inline | `gbGfxManager` | 48 | no_vtables_declaration | `(*(void (**)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 48))(gfxMgr)` |
| `::Render_21` | inline | `gbGfxManager` | 52 | no_vtables_declaration | `(*(void (**)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 52))(gfxMgr)` |
| `::Render_21` | inline | `gbGfxManager` | 112 | no_vtables_declaration | `(*(void (**)(gbGfxManager *, int *))(*(_DWORD *)gfxMgr->_tail_000 + 112))(gfxMgr, &g_nPAL3_D8E488)` |
| `::Render_21` | inline | `_DWORD` | 4 | non_class_hint | `(*(void (**)(_DWORD))(*(_DWORD *)LODWORD(g_fGameSpeed) + 4))(LODWORD(g_fGameSpeed))` |
| `::Render_29` | inline | `unsigned int` | 16 | non_class_hint | `(*(void (**)(unsigned int, _DWORD))(*(_DWORD *)dword_C10CBC + 16))(dword_C10CBC, 0)` |
| `::UpdateTimers` | inline | `int` | 4 | non_class_hint | `(*(int (**)(int))(*(_DWORD *)(_ESI + 56) + 4))(_ESI + 56)` |
| `::LoadScene_1` | inline | `int` | 24 | non_class_hint | `(*(void (**)(int, _DWORD))(*(_DWORD *)_this->bkWndY + 24))(_this->bkWndY, 0)` |
| `::RenderRole_0` | inline | `int` | 16 | non_class_hint | `(*(void (**)(int, _DWORD))(*(_DWORD *)_this->m_bcreateok + 16))(_this->m_bcreateok, 0)` |
| `::RenderRole_0` | inline | `_DWORD` | 16 | non_class_hint | `(*(void (**)(_DWORD, _DWORD))(*(_DWORD *)LODWORD(v18.x) + 16))(LODWORD(v18.x), 0)` |
| `::RenderRole_0` | inline | `_DWORD` | 16 | self_arg_mismatch | `(*(void (__cdecl **)(_DWORD))(*(_DWORD *)LODWORD(x) + 16))(0)` |
| `::Op_Team` | inline | `UISceneMap` | 8 | self_arg_mismatch | `(*(void (**)(UISceneMap *, _DWORD, _DWORD))(*(_DWORD *)&g_UISceneMapDlg.UIWnd + 8))( &g_UISceneMapDlg, 0, 0)` |
| `::Op_AddItem` | inline | `CCBItemWindow` | 8 | self_arg_mismatch | `(*(void (**)(CCBItemWindow *, _DWORD, _DWORD))(*(_DWORD *)&v4->UIWnd + 8))(v4, 0, 0)` |
| `::_PalScriptAnimTimer_0` | inline | `_DWORD` | 20 | non_class_hint | `(*(void (**)(_DWORD, int))(*(_DWORD *)LODWORD(g_fGameSpeed) + 20))(LODWORD(g_fGameSpeed), 1)` |
| `::OnMessage_26` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, _this->m_id, Child)` |
| `::Update_54` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1006, _this->m_id, Child)` |
| `::Update_54` | inline | `int` | 24 | self_arg_mismatch | `(*(void (__stdcall **)(int, unsigned int, int))(*(_DWORD *)v31 + 24))( 1008, _this->m_id, _this[15].m_childs.m_nSize)` |
| `::Update_54` | vftable_local | `int` | 24 | self_arg_mismatch | `(*(void (__stdcall **)(int, unsigned int, int))(v21 + 24))(1007, _this->m_id, m_nSize)` |
| `::GetChildCount_0` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v1)` |
| `::GetChildCount_0` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, int))(v5 + 8))(gfxMgr, v6)` |
| `::LoadResource_1` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, int))(v5 + 8))(gfxMgr, v6)` |
| `::LoadResource_1` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, lpString)` |
| `::LoadTexture_5` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, int))(v5 + 8))(gfxMgr, v6)` |
| `::LoadTexture_5` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, const char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, pszName)` |
| `::CreateFromTemplate_1` | vftable_local | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, int))(v7 + 8))(gfxMgr, v8)` |
| `::CreateFromTemplate_1` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, CHAR *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, v3)` |
| `::HitTest_0` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)_this + 24))(_this, 1022, 0, 0)` |
| `::SetRect_1` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(int (**)(UIWnd *, int, _DWORD, _DWORD))(*(_DWORD *)_this + 24))(_this, 1022, 0, 0)` |
| `::Destroy_30` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `::Init_12` | inline | `ChoseCompose` | 24 | self_arg_mismatch | `(*(void (**)(ChoseCompose *, int, int, _DWORD))(*(_DWORD *)&_this->UIWnd + 24))(_this, 1000, 1, 0)` |
| `::Init_12` | inline | `int` | 24 | self_arg_mismatch | `(*(void (__stdcall **)(int, _DWORD, _DWORD))(*(_DWORD *)v3 + 24))(1000, 0, 0)` |
| `::Init_12` | inline | `int` | 24 | non_class_hint | `(*(void (**)(int, int, _DWORD, _DWORD))(*(_DWORD *)v6 + 24))(v6, 1000, 0, 0)` |
| `::Load_1` | inline | `SceneObj` | 24 | self_arg_mismatch | `(*(void (**)(SceneObj *, int, _DWORD, _DWORD))(*(_DWORD *)&m_pSceneObjRef->UIWnd + 24))( m_pSceneObjRef, 1000, 0, 0)` |
| `::Load_1` | inline | `SceneObj` | 20 | self_arg_mismatch | `(*(void (**)(SceneObj *, int))(*(_DWORD *)&v12->UIWnd + 20))(v12, 1)` |
| `::_init_44f8d0` | inline | `UISceneFrm` | 24 | self_arg_mismatch | `(*(void (**)(UISceneFrm *, int, int, _DWORD))(*(_DWORD *)&m_pUtil->UIWnd + 24))(m_pUtil, 1000, 1, 0)` |
| `::Create_35` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, tex)` |
| `::Create_26` | vftable_local | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, char *, CJ_FindFile *))(v6 + 16))(&_this->m_fileName[100], 2, pData, _this)` |
| `::Create_26` | inline | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, char *, CJ_FindFile *))(*(_DWORD *)&_this->m_strRoot[272] + 16))( &_this->m_strRoot[272], 2, pData, _this)` |
| `::IsVisible_2` | inline | `UIListBox` | 4 | self_arg_mismatch | `(*(int (**)(UIListBox *))(*(_DWORD *)&_this[18].UIWnd + 4))(_this + 18)` |
| `::GetCellStateByte_0` | inline | `SaleUI` | 24 | self_arg_mismatch | `(*(int (**)(SaleUI *, int, int, _DWORD))(*(_DWORD *)&_this->UIWnd + 24))(_this, 1001, 262, 0)` |
| `::ProcessMouseInput_0` | inline | `LineupUI` | 24 | self_arg_mismatch | `(*(void (**)(LineupUI *, int, int, _DWORD))(*(_DWORD *)&_this->UIWnd + 24))(_this, 1001, 822, 0)` |
| `::Init_27` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, _DWORD *, UITitle_YXXX *))(*(_DWORD *)&_this->m_frame.UIWnd + 16))( &_this->m_frame, -1430519792, v8, _this)` |
| `::Init_27` | inline | `PalScript` | 28 | no_idb_vtbl_struct | `(*(void (**)(PalScript *, int, _DWORD *, UITitle_YXXX *, char *, _DWORD, int))(*(_DWORD *)m_unk_0x2e0 + 28))( m_unk_0x2e0, *v6, v8, _this, aSubgameHocksho_0, 0, 1)` |
| `::HandleKeyInput_0` | inline | `MainPropUI` | 24 | self_arg_mismatch | `(*(void (**)(MainPropUI *, int, char *, _DWORD))(*(_DWORD *)&_this->UIWnd + 24))( _this, 1001, &byte_A00323, 0)` |
| `::Init_13` | inline | `st_Manager` | 16 | self_arg_mismatch | `(*(void (**)(st_Manager *, int, int *, EquipUI *))(*(_DWORD *)&_this->m_EquipData.m_Type + 16))( &_this->m_EquipData, 161, &v38, _this)` |
| `::Init_13` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, EquipUI *))(v6 + 16))(&_this->m_EquipData.m_Dicker + 151, 161, &v38, _this)` |
| `::Init_13` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, _DWORD *, EquipUI *))(*(_DWORD *)&v9->UIWnd + 16))(v9, 161, v42, _this)` |
| `::_SwordUI_0` | inline | `UI3DCtrl` | 12 | self_arg_mismatch | `(*(void (**)(UI3DCtrl *))(*(_DWORD *)&_this->m_Sword.UIWnd + 12))(&_this->m_Sword)` |
| `::HandleNavigation_0` | inline | `UITitle_JDHY` | 24 | self_arg_mismatch | `(*(int (**)(UITitle_JDHY *, int, int *, _DWORD))(*(_DWORD *)&_this->UIWnd + 24))( _this, 1001, &byte_A00704, 0)` |
| `::LoadTexture_2` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, m_szTexPath)` |
| `::Begin_0` | inline | `int` | 4 | non_class_hint | `(*(void (**)(int, gbRenderEffect *))(*(_DWORD *)v5 + 4))(v5, _this->m_ptr_4)` |
| `::Resolve_0` | inline | `_DWORD` | 228 | non_class_hint | `(*(void (__stdcall **)(_DWORD, int, int))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 228))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 168, 7)` |
| `::Create_31` | inline | `gbGfxManager` | 84 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, int *, int))(*(_DWORD *)gfxMgr->_tail_000 + 84))(gfxMgr, &v2, 1)` |
| `::Create_31` | inline | `gbGfxManager` | 88 | no_vtables_declaration | `(*(void (**)(gbGfxManager *))(*(_DWORD *)gfxMgr->_tail_000 + 88))(gfxMgr)` |
| `::Init_18` | inline | `float` | 28 | self_arg_mismatch | `(*(void (__stdcall **)(float, _DWORD *))(*(_DWORD *)LODWORD(xy) + 28))(_pal3_coerce_f32(LODWORD(xy)), v48)` |
| `::Init_18` | inline | `_DWORD` | 92 | non_class_hint | `(*(int (__stdcall **)(_DWORD, int, int, int, _DWORD, int, int, char *, _DWORD))(*(_DWORD *)LODWORD(v2[1].InvViewMatrix.xy) + 92))( LODWORD(v2[1].InvViewMatrix.xy), 256, 256, 1, 0, ` |
| `::Init_18` | inline | `float` | 268 | self_arg_mismatch | `(*(void (__stdcall **)(float, _DWORD, int, int))(*(_DWORD *)LODWORD(v9) + 268))( _pal3_coerce_f32(LODWORD(v9)), 0, 7, 1008981770)` |
| `::Init_18` | inline | `_DWORD` | 104 | non_class_hint | `(*(int (__stdcall **)(_DWORD, int, int, int, int, char *, _DWORD))(*(_DWORD *)LODWORD(v2[1].InvViewMatrix.xy) + 104))( LODWORD(v2[1].InvViewMatrix.xy), 2800, 8, 514, 1, &v1->_tail_` |
| `::Init_18` | vftable_local | `float` | 108 | self_arg_mismatch | `(*(int (__stdcall **)(float, int, int, int, _DWORD, char *, _DWORD))(v25 + 108))( _pal3_coerce_f32(LODWORD(v23)), 1200, 512, 101, 0, v24, 0)` |
| `::Init_18` | inline | `int` | 44 | non_class_hint | `(*(int (__stdcall **)(int, _DWORD, _DWORD, _BYTE **, _DWORD))(*(_DWORD *)v26 + 44))(v26, 0, 0, &v41, 0)` |
| `::Update_38` | inline | `BOOL` | 44 | non_class_hint | `(*(int (__stdcall **)(BOOL, _DWORD, _DWORD, float *, _DWORD))(*(_DWORD *)result + 44))( result, 0, 0, &fVal, 0)` |
| `::Update_23` | inline | `_DWORD` | 148 | non_class_hint | `(*(void (__stdcall **)(_DWORD, _DWORD, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 148))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, LODWORD(_this[2].m_DefaultUVSet[5].e` |
| `::Update_23` | inline | `_DWORD` | 172 | non_class_hint | `(*(void (__stdcall **)(_DWORD, _DWORD, _DWORD, int, int, int, _DWORD))(*(_DWORD *)LODWORD(gfxMgr[1].InvViewMatrix.xy) + 172))( LODWORD(gfxMgr[1].InvViewMatrix.xy), 0, 0, 3, -167772` |
| `::Init_7` | inline | `CEffObj` | 48 | no_idb_vtbl_struct | `(*(void (**)(CEffObj *, int *))(*(_DWORD *)_this->m_spSlots[Effect].m_pEffect + 48))( _this->m_spSlots[Effect].m_pEffect, v8)` |
| `::C2DSpark` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, &stru_5D550C.m_callbacks[5].szDesc[72])` |
| `::C3DSpark` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, &stru_5D550C.m_callbacks[5].szDesc[72])` |
| `::ProcShowFiveLineup` | inline | `_DWORD` | 1080 | self_arg_mismatch | `(***(void (****)(_DWORD, int))(*(_DWORD *)(v11 + 4) + 1080))(*(_DWORD *)(*(_DWORD *)(v11 + 4) + 1080), 1)` |
| `::FormatItemResultText` | inline | `_DWORD` | 1096 | self_arg_mismatch | `(***(void (__stdcall ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&_this->UIWnd + 4) + 1096))(0)` |
| `::FormatItemResultText` | inline | `_DWORD` | 1100 | self_arg_mismatch | `(***(void (__stdcall ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&_this->UIWnd + 4) + 1100))(0)` |
| `::FormatItemResultText` | inline | `_DWORD` | 1092 | self_arg_mismatch | `(***(void (__stdcall ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&_this->UIWnd + 4) + 1092))(0)` |
| `::FormatItemResultText` | inline | `_DWORD` | 1088 | self_arg_mismatch | `(***(void (__stdcall ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&_this->UIWnd + 4) + 1088))(0)` |
| `::FormatItemResultText` | inline | `_DWORD` | 1104 | self_arg_mismatch | `(***(void (__stdcall ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&_this->UIWnd + 4) + 1104))(0)` |
| `::FormatItemResultText` | inline | `_DWORD` | 1084 | self_arg_mismatch | `(***(void (__stdcall ****)(_DWORD))(*(_DWORD *)(*(_DWORD *)&_this->UIWnd + 4) + 1084))(0)` |
| `::FormatItemResultText` | inline | `int` | 1084 | self_arg_mismatch | `(***(void (__stdcall ****)(int))(*(_DWORD *)(*(_DWORD *)&_this->UIWnd + 4) + 1084))(1)` |
| `::CCBStageScene` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, asc_5DBFD0)` |
| `::CCBStageShadow` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))( gfxMgr, asc_5DC254)` |
| `::Reset_13` | inline | `UIProgressBar` | 16 | self_arg_mismatch | `(*(void (**)(UIProgressBar *, int, int *, CCBUI *))(*(_DWORD *)&v8->UIWnd + 16))(v8, 784, &v10, _this)` |
| `::CreateButton_1` | inline | `unsigned int` | 16 | non_class_hint | `(*(void (**)(unsigned int, int, int, UIWnd *))(*(_DWORD *)v8[1].m_fontcolor.Color + 16))( v8[1].m_fontcolor.Color, 131, parent, v8)` |
| `::CreateButton_1` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void (**)(UIListBox *, int, int, UIWnd *, _DWORD, int, _DWORD))(*(_DWORD *)&(*p_m_id)->UIWnd + 28))( *p_m_id, *v11, parent, v8, 0, 1, 0)` |
| `::AddTask_1` | inline | `UIWnd` | 16 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, tagUITask *, CCBUICtrl *))(*(_DWORD *)_this->_todo_48 + 16))( _this->_todo_48, 150, pTask, _this)` |
| `::AddTask_1` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void (**)(UIListBox *, int, tagUITask *, CCBUICtrl *, _DWORD, int, _DWORD))(*(_DWORD *)&(*todo_4C)->UIWnd + 28))( *todo_4C, *v6, pTask, _this, 0, 1, 0)` |
| `::Create_2` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void (**)(UIButton *, int, tagRECT *, CCBControlWindow *, int, _DWORD))(*(_DWORD *)&v7->UIWnd + 28))( v7, nCtrlID, rc, _this, nDataIdx, 0)` |
| `::Create_3` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void (**)(UIStatic *, int, int *, CCBItemWindow *))(*(_DWORD *)&(*p_m_pBack)->UIWnd + 16))( *p_m_pBack, 232, pRect, _this)` |
| `::Create_3` | inline | `UIPushButton` | 28 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBItemWindow *, int, _DWORD))(*(_DWORD *)&(*p_m_pButtonAttack)->UIWnd + 28))( *p_m_pButtonAttack, 214, pRect, _this, g_nUnkDataTable[22], ` |
| `::Create_3` | inline | `int` | 28 | non_class_hint | `(*(void (**)(int, int, int *, CCBItemWindow *, int, _DWORD))(*(_DWORD *)*p_m_nActivePage + 28))( *p_m_nActivePage, 216, pRect, _this, g_nUnkDataTable[24], 0)` |
| `::Create_3` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBItemWindow *))(*(_DWORD *)&(*p_m_pDescription)->UIWnd + 16))( *p_m_pDescription, g_nPropIDs_208[i], pRect, _this)` |
| `::CCBParabolaWindow` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBParabolaWindow *))(*(_DWORD *)&(*p_m_wndcolor)->UIWnd + 16))( *p_m_wndcolor, 240, pnVal, _this)` |
| `::CreateButton_0` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBMagicWindow *))(*(_DWORD *)&(*p_m_pBack)->UIWnd + 16))( *p_m_pBack, 272, ppButton, _this)` |
| `::CreateButton_0` | inline | `UIScene` | 16 | self_arg_mismatch | `(*(void (**)(UIScene *, int, int *, CCBMagicWindow *))(*(_DWORD *)&(*v7)->UIWnd + 16))( *v7, g_nPropIDs_241[8], ppButton, _this)` |
| `::CreateButton_0` | inline | `UIListBox` | 28 | self_arg_mismatch | `(*(void (**)(UIListBox *, int, int *, CCBMagicWindow *, char *, _DWORD))(*(_DWORD *)&(*m_pMagicList)->UIWnd + 28))( *m_pMagicList, g_nPropIDs_241[5], ppButton, _this, asc_5DF6F4, 0` |
| `::CreateButton_0` | inline | `UIPushButton` | 28 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBMagicWindow *, char *, _DWORD))(*(_DWORD *)&(*v19)->UIWnd + 28))( *v19, g_nPropIDs_241[6], ppButton, _this, asc_5DF6D0, 0)` |
| `::Create_8` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void (**)(UIStatic *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*p_m_pBack)->UIWnd + 16))( *p_m_pBack, 513, pRect, _this)` |
| `::Create_8` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*p_right)->UIWnd + 16))( *p_right, 528, pRect, _this)` |
| `::Create_8` | inline | `UIListBox` | 16 | self_arg_mismatch | `(*(void (**)(UIListBox *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*m_pSkillList)->UIWnd + 16))( *m_pSkillList, 547, pRect, _this)` |
| `::Create_8` | inline | `gbTexture` | 16 | self_arg_mismatch | `(*(void (**)(gbTexture *, int, int *, CCBSkillWindow *))(*(_DWORD *)&(*p_m_pbktex)->gbRefObject + 16))( *p_m_pbktex, 544, pRect, _this)` |
| `::Create_8` | inline | `unsigned int` | 16 | non_class_hint | `(*(void (**)(unsigned int, int, int *, CCBSkillWindow *))(*(_DWORD *)p_m_fontcolor->Color + 16))( p_m_fontcolor->Color, 517, pRect, _this)` |
| `::Create_8` | inline | `LONG` | 16 | non_class_hint | `(*(void (**)(LONG, int, int *, CCBSkillWindow *))(*(_DWORD *)p_m_rect->left + 16))( p_m_rect->left, 529, pRect, _this)` |
| `::Method_2` | inline | `CScreenMode` | 20 | self_arg_mismatch | `(*(void (**)(CScreenMode *, int))(*(_DWORD *)&m_pScreenMode->UIWnd + 20))(m_pScreenMode, 1)` |
| `::Method_2` | inline | `char` | 20 | non_class_hint | `(*(void (**)(char *, int))(*(_DWORD *)m_pBattleSystem + 20))(m_pBattleSystem, 1)` |
| `::Method_2` | inline | `PropUI` | 20 | self_arg_mismatch | `(*(void (**)(PropUI *, int))(*(_DWORD *)&m_pPropUI->UIWnd + 20))(m_pPropUI, 1)` |
| `::Update_25` | inline | `CUtil` | 24 | self_arg_mismatch | `(*(void (**)(CUtil *, int, int, _DWORD))(*(_DWORD *)&_this->m_bCanWarp + 24))(_this, 1000, 1, 0)` |
| `::Update_25` | inline | `CScreenMode` | 24 | self_arg_mismatch | `(*(void (**)(CScreenMode *, int, _DWORD, _DWORD))(*(_DWORD *)&m_pScreenMode->UIWnd + 24))( m_pScreenMode, 1000, 0, 0)` |
| `::Update_25` | inline | `char` | 24 | non_class_hint | `(*(void (**)(char *, int, _DWORD, _DWORD))(*(_DWORD *)m_pBattleSystem + 24))( m_pBattleSystem, 1000, 0, 0)` |
| `::Update_25` | inline | `int` | 24 | self_arg_mismatch | `(*(void (__stdcall **)(int, _DWORD, _DWORD))(*(_DWORD *)v9 + 24))(1000, 0, 0)` |
| `::Update_25` | inline | `PropUI` | 24 | self_arg_mismatch | `(*(void (**)(PropUI *, int, _DWORD, _DWORD))(*(_DWORD *)&m_pPropUI->UIWnd + 24))( m_pPropUI, 1000, 0, 0)` |
| `::Render_38` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, UIEmote *))(*(_DWORD *)&v3->UIWnd + 16))( v3, *v20, &_this->m_sub48, _this)` |
| `::LoadModel_1` | inline | `float` | 40 | self_arg_mismatch | `(*(void (**)(float, int))(*(_DWORD *)LODWORD(v4) + 40))(_pal3_coerce_f32(LODWORD(v4)), 3)` |
| `::RenderWithStack_0` | inline | `_DWORD` | 16 | non_class_hint | `(*(void (**)(_DWORD, _DWORD))(*(_DWORD *)LODWORD(_this->time) + 16))(LODWORD(_this->time), 0)` |
| `::Destroy_0` | inline | `float` | 20 | self_arg_mismatch | `(*(void (**)(float, int))(*(_DWORD *)LODWORD(rotate) + 20))(_pal3_coerce_f32(LODWORD(rotate)), 1)` |
| `::Render_20` | inline | `int` | 16 | non_class_hint | `(*(void (**)(int, _DWORD))(*(_DWORD *)v6 + 16))(v6, 0)` |
| `::_UIRenderObj` | inline | `gbGfxManager` | 104 | no_vtables_declaration | `(*(void (**)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 104))(gfxMgr, v2)` |
| `::gbFont_RenderString` | inline | `float` | 8 | non_class_hint | `(*(int (**)(float *))(*(_DWORD *)v26 + 8))(v26)` |
| `::gbFont_RenderString` | inline | `int` | 16 | self_arg_mismatch | `(*(void (__stdcall **)(int *, _DWORD, _DWORD, int, int))(*(_DWORD *)v26 + 16))( &v28, LODWORD(v16), LODWORD(v17), 1176256512, 1176256512)` |
| `::gbUIObject_SetCurrentIndex` | inline | `gbGfxManager` | 100 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, _DWORD))(*(_DWORD *)gfxMgr->_tail_000 + 100))( gfxMgr, *(_DWORD *)(result + 4 * param_1))` |
| `UICoverFrm::~UICoverFrm_005279f0` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `UICoverFrm::Destroy` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `CUtil::~CUtil` | inline | `CScreenMode` | 20 | self_arg_mismatch | `(*(void (**)(CScreenMode *, int))(*(_DWORD *)&m_pScreenMode->UIWnd + 20))(m_pScreenMode, 1)` |
| `CUtil::~CUtil` | inline | `char` | 20 | non_class_hint | `(*(void (**)(char *, int))(*(_DWORD *)m_pBattleSystem + 20))(m_pBattleSystem, 1)` |
| `CUtil::~CUtil` | inline | `PropUI` | 20 | self_arg_mismatch | `(*(void (**)(PropUI *, int))(*(_DWORD *)&m_pPropUI->UIWnd + 20))(m_pPropUI, 1)` |
| `ScriptVM::ExecuteBlock` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void (**)(gbVisNode *, _DWORD))(*(_DWORD *)&_ESI->m_pCmdVisNode->gbChain1DNode + 24))( _ESI->m_pCmdVisNode, 0)` |
| `ScriptVM::OpenSceneScript` | inline | `gbVisNode` | 24 | self_arg_mismatch | `(*(void (**)(gbVisNode *, _DWORD))(*(_DWORD *)&this->m_pCmdVisNode->gbChain1DNode + 24))( this->m_pCmdVisNode, 0)` |
| `PalScript::GetCount` | inline | `scScriptInstance` | 20 | no_idb_vtbl_struct | `(*(int (**)(scScriptInstance *))(*(_DWORD *)this->m_pinst + 20))(this->m_pinst)` |
| `PalScript::GetCount` | inline | `scScriptInstance` | 48 | no_idb_vtbl_struct | `(*(int (**)(scScriptInstance *, int))(*(_DWORD *)this->m_pinst + 48))(this->m_pinst, nVal)` |
| `PalScript::SetIndex` | inline | `scScriptInstance` | 16 | no_idb_vtbl_struct | `(*(void (**)(scScriptInstance *, int))(*(_DWORD *)this->m_pinst + 16))(this->m_pinst, nVal)` |
| `CCBItemWindow::HideAll` | inline | `UIButton` | 20 | self_arg_mismatch | `(*(void (**)(UIButton *, int))(*(_DWORD *)&m_unk_0x6c->UIWnd + 20))(m_unk_0x6c, 1)` |
| `CCBItemWindow::Create` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void (**)(UIButton *, int, int *, CCBItemWindow *, int, _DWORD))(*(_DWORD *)&(*p_m_unk_0x6c)->UIWnd + 28))( *p_m_unk_0x6c, 217, pRect, this, g_nUnkDataTable[25], 0)` |
| `UIWnd::HideAll` | inline | `unsigned int` | 12 | non_class_hint | `(*(void (**)(unsigned int))(*(_DWORD *)v3 + 12))(v3)` |
| `UIWnd::Update` | inline | `unsigned int` | 8 | non_class_hint | `(*(int (**)(unsigned int, int, int))(*(_DWORD *)v7 + 8))(v7, a2, v6)` |
| `UICoverFrm::~UICoverFrm_2` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `MiniGame3::RenderWithTransform` | inline | `ArcSceneObject` | 16 | self_arg_mismatch | `(*(void (**)(ArcSceneObject *, _DWORD))(*(_DWORD *)&this->m_pArcScene->info.ObjectInfoBase + 16))( this->m_pArcScene, 0)` |
| `MiniGame3::RenderWithTransform` | inline | `void` | 16 | non_class_hint | `(*(void (**)(void *, _DWORD))(*(_DWORD *)v4 + 16))(v4, 0)` |
| `MiniGame3::RenderWithTransform` | inline | `ExternalStatistics` | 16 | no_vtables_declaration | `(*(void (**)(ExternalStatistics *, _DWORD))(*(_DWORD *)m_pStatistics + 16))(m_pStatistics, 0)` |
| `UIGameFrm::_init_44f8d0` | inline | `void` | 24 | non_class_hint | `(*(void (**)(void *, int, int, _DWORD))(*(_DWORD *)m_pUnknownScene + 24))( m_pUnknownScene, 1000, 1, 0)` |
| `CEffMgr::ReleaseAllRefs` | inline | `gbRenderEffect` | 12 | self_arg_mismatch | `(*(void (**)(gbRenderEffect *))(*(_DWORD *)&(*v2)->gbRefObject + 12))(*v2)` |
| `CCBStageScene::GetBattleFieldSubdueAttr` | inline | `void` | 16 | non_class_hint | `(*(void (**)(void *, _DWORD))(*(_DWORD *)m_pLights + 16))(m_pLights, 0)` |
| `CameraCtrl::CreateCameraUI` | inline | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, int *, CameraCtrl *))(*(_DWORD *)&this[12].m_aCameraPathRecords[712] + 16))( &this[12].m_aCameraPathRecords[712], 161, &v83, this)` |
| `CameraCtrl::CreateCameraUI` | vftable_local | `char` | 16 | non_class_hint | `(*(void (**)(char *, int *, int *, CameraCtrl *))(v12 + 16))( &this[51].m_aCameraPathRecords[564], &unk_A00001, &v88, this)` |
| `CameraCtrl::CreateCameraUI` | inline | `char` | 28 | non_class_hint | `(*(int (**)(char *, int *, int *, CameraCtrl *, _DWORD, _DWORD, int))(*(_DWORD *)&this[59].m_cameraTransitionState[104] + 28))( &this[59].m_cameraTransitionState[104], &byte_A00219` |
| `PropUI::InitPlayerList` | vftable_local | `char` | 16 | non_class_hint | `(*(void (**)(char *, int, int *, PropUI *))(v24 + 16))(&this->m_aPropListRecords[1020], 161, &v54, this)` |
| `ScreenEffectNode::RenderTransformed` | inline | `_DWORD` | 16 | non_class_hint | `(*(void (**)(_DWORD, _DWORD))(*(_DWORD *)LODWORD(this[4].m_afEffectParams[0]) + 16))( LODWORD(this[4].m_afEffectParams[0]), 0)` |
| `Camera::InitUIElements` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, char *, int *, Camera *))(v4 + 16))( &this[3].m_aCameraFrameState[64], (char *)&(&g_BaseVFileSystem.m_cpk.m_tableU.m_audioOvl.m_pAudioMgr)[262] + 127, &v43, t` |
| `CameraCtrl::CreateCameraUI` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, int, int *, CameraCtrl *))(v6 + 16))( &this[12].m_aCameraRuntimeState[84], 161, &v83, this)` |
| `CameraCtrl::CreateCameraUI` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, int *, int *, CameraCtrl *, _DWORD, _DWORD, int))(v19 + 28))( &this[58].m_aCameraRuntimeState[660], &byte_A00217, &v79, this, 0, 0, v18)` |
| `CameraCtrl::CreateCameraUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, int *, int *, CameraCtrl *, _DWORD, _DWORD, int))(*(_DWORD *)&this[59].m_aCameraRuntimeState[196] + 28))( &this[59].m_aCameraRuntimeState[196], &byte_A00220, &` |
| `PAL_GDB::InitSkillDisplay` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, ARC_PlayerAtt *, int *, PAL_GDB *))(v4 + 16))( &this->m_RoleData[1].m_aRoleAttRuntimeState[140], &g_PlayerAttBuffer, &v33, this)` |
| `RoleAtt::Destroy` | inline | `_BYTE` | 12 | non_class_hint | `(*(void (**)(_BYTE *))(*(_DWORD *)&this->m_aRoleAttRuntimeState[132] + 12))(&this->m_aRoleAttRuntimeState[132])` |
| `RenderTargetNode::UpdateParticleEffect` | inline | `gbParticleEffect` | 20 | self_arg_mismatch | `(*(int (**)(gbParticleEffect *))(*(_DWORD *)&this->m_pParticleEffect->gbChain1DNode + 20))(this->m_pParticleEffect)` |
| `RenderTargetNode::Stop` | inline | `gbParticleEffect` | 16 | self_arg_mismatch | `(*(void (**)(gbParticleEffect *, _DWORD))(*(_DWORD *)&this->m_pParticleEffect->gbChain1DNode + 16))( this->m_pParticleEffect, 0)` |
| `::sub_456C20` | inline | `CCBUIPanel` | 32 | self_arg_mismatch | `(*(void (__cdecl **)(CCBUIPanel *, int, int *, UIListBox *, UIWnd **, int))(*(_DWORD *)&p_m_wndcolor->UIWnd + 32))( p_m_wndcolor, dword_56B294[i], &v16, _this, &_this[1].m_pfather,` |
| `::sub_4AB6B0` | inline | `char` | 16 | non_class_hint | `(*(void (__cdecl **)(char *, int, _DWORD *, EquipUI *))(*(_DWORD *)&_this->m_par[31]._texName[52] + 16))( &_this->m_par[31]._texName[52], 161, v105, _this)` |
| `::sub_4AB6B0` | vftable_local | `char` | 16 | non_class_hint | `(*(void (__cdecl **)(char *, int, int *, EquipUI *))(v6 + 16))(&_this->m_par[31]._texName[204], 161, &v92, _this)` |
| `::sub_4AB6B0` | inline | `_BYTE` | 16 | non_class_hint | `(*(int (__cdecl **)(_BYTE *, int *, _BYTE *, EquipUI *))(*(_DWORD *)&_this->m_equipRecords[4][3084] + 16))( &_this->m_equipRecords[4][3084], &dword_A00500, &_this->m_equipRecords[4` |
| `::sub_4AB6B0` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (__cdecl **)(_BYTE *, int *, _DWORD *, EquipUI *))(v16 + 16))( &_this->m_equipRecords[4][1860], &dword_A00510, v115, _this)` |
| `::sub_4AB6B0` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (__cdecl **)(_BYTE *, char *, _DWORD *, EquipUI *, char *, int, int))(v23 + 28))( &_this->m_equipRecords[4][3388], &byte_A00571, v114, _this, aUiGamemainuiSw_1, 1, v22)` |
| `::sub_4AB6B0` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (__cdecl **)(_BYTE *, char *, unsigned __int8 *, EquipUI *, char *, _DWORD, int))(*(_DWORD *)&_this->m_equipPageButtons[2][256] + 28))( &_this->m_equipPageButtons[2][256], ` |
| `::sub_4AB6B0` | vftable_local | `UIPUSHBUTTON_STATE` | 16 | no_vtables_declaration | `(*(void (__cdecl **)(UIPUSHBUTTON_STATE *, char *, int *, EquipUI *))(v59 + 16))( &_this->m_Pushbtn[5].m_state, &byte_A00568, &v88, _this)` |
| `::sub_4AB6B0` | inline | `char` | 28 | non_class_hint | `(*(void (__cdecl **)(char *, char *, _DWORD *, EquipUI *, char *, int, int))(*(_DWORD *)&_this[1].m_par2[61]._texName[224] + 28))( &_this[1].m_par2[61]._texName[224], &byte_A00565,` |
| `RoleSystem::InitUICtrlArray` | inline | `float` | 16 | non_class_hint | `(*(int (**)(float *, _DWORD, int *, RoleSystem *))(*(_DWORD *)v3 + 16))(v3, 0, &v16, this)` |
| `RoleSystem::InitUICtrlArray` | inline | `_BYTE` | 16 | non_class_hint | `(*(int (**)(_BYTE *, _DWORD, int *, RoleSystem *))(*(_DWORD *)v3 + 16))(v3, 0, &v16, this)` |
| `RoleSystem::InitAllSystems` | vftable_local | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, const unsigned int *, _DWORD *, RoleSystem *))(v14 + 16))( &this->m_unk_0x196c[772], &dword_AABC03, v26, this)` |
| `RoleSystem::InitAllSystems` | inline | `_BYTE` | 16 | non_class_hint | `(*(void (**)(_BYTE *, char *, _DWORD *, RoleSystem *))(*(_DWORD *)&this->m_unk_0x196c[924] + 16))( &this->m_unk_0x196c[924], (char *)&dword_AABC03 + 1, v26, this)` |
| `PalScript::GetCount` | inline | `unsigned int` | 20 | non_class_hint | `(*(int (**)(unsigned int))(*(_DWORD *)this->m_fontcolor.Color + 20))(this->m_fontcolor.Color)` |
| `PalScript::GetCount` | inline | `unsigned int` | 48 | non_class_hint | `(*(int (**)(unsigned int, int))(*(_DWORD *)this->m_fontcolor.Color + 48))( this->m_fontcolor.Color, nVal)` |
| `PalScript::SetIndex` | inline | `unsigned int` | 16 | non_class_hint | `(*(void (**)(unsigned int, int))(*(_DWORD *)this->m_fontcolor.Color + 16))( this->m_fontcolor.Color, nVal)` |
| `SkillUI::InitSkillUI` | inline | `PalScript` | 28 | self_arg_mismatch | `(*(void (**)(PalScript *, const char *, int *, SkillUI *, char *, _DWORD, int))(*(_DWORD *)&m_aZoomButton->UIWnd + 28))( m_aZoomButton, *v20, &v54, this, aSubgameApprais_5, 0, v19)` |
| `UITitle_YXXX::Init` | inline | `PalScript` | 28 | self_arg_mismatch | `(*(void (**)(PalScript *, const int, _DWORD *, UITitle_YXXX *, char *, _DWORD, int))(*(_DWORD *)&m_unk_0x2e0->UIWnd + 28))( m_unk_0x2e0, *v6, v8, this, aSubgameHocksho_0, 0, 1)` |
| `::sub_43AB20` | inline | `UIWnd` | 24 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, unsigned int, int))(*(_DWORD *)m_pfather + 24))( m_pfather, 1021, _this->m_id, 1)` |
| `::sub_44A870` | inline | `ArraySlots` | 12 | no_vtables_declaration | `(*(void (**)(ArraySlots *))(*(_DWORD *)_this + 12))(_this)` |
| `::sub_44DAC0` | inline | `int` | 4 | non_class_hint | `(*(void (**)(int, UIScenePanel *))(*(_DWORD *)m_hSettingsUI + 4))(m_hSettingsUI, _this)` |
| `::sub_44DB70` | inline | `int` | 8 | non_class_hint | `(*(void (**)(int, _DWORD, int))(*(_DWORD *)v29 + 8))(v29, LODWORD(fFade), nFlags)` |
| `::sub_4A8770` | inline | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, char *, int *, CCCTData *, _DWORD, int, int))(*(_DWORD *)&_this->m_Pool[1929].bLineMove + 28))( &_this->m_Pool[1929].bLineMove, &byte_A00532, &p_DWORD, _this, ` |
| `::sub_4A8770` | inline | `float` | 16 | non_class_hint | `(*(void (**)(float *, __int16 *, int *, CCCTData *))(*(_DWORD *)p_fSwingFre + 16))( p_fSwingFre, &word_A00552, &v77, _this)` |
| `::sub_4A8770` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _DWORD *, CCCTData *, char *, _DWORD, int))(v24 + 28))( &_this->m_Pool[1881].bStartCamValid, &byte_A00560, v67, _this, aUiGamemainuiEq_1, 0, v25)` |
| `::sub_517650` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, UIPushButton **))(*(_DWORD *)&v3->UIWnd + 16))(v3, 1, &v9, _this)` |
| `::sub_51B810` | inline | `int` | 20 | non_class_hint | `(*(void (**)(int, int))(*(_DWORD *)v2 + 20))(v2, 1)` |
| `::sub_51B810` | inline | `_DWORD` | 20 | non_class_hint | `(*(void (**)(_DWORD, int))(*(_DWORD *)*v3 + 20))(*v3, 1)` |
| `CCBMagicWindow::CreateButton` | inline | `UIWnd` | 16 | no_idb_vtbl_struct | `(*(void (**)(UIWnd *, int, int *, CCBMagicWindow *))(*(_DWORD *)*v7 + 16))( *v7, g_nWindowPropIDs[8], ppButton, this)` |
| `CEffMgr::UpdateAllSParticleEffects` | inline | `CEffObj` | 52 | no_idb_vtbl_struct | `(*(void (**)(CEffObj *))(*(_DWORD *)*p_m_pEffect + 52))(*p_m_pEffect)` |
| `CCBRoleState::InitSlotButtons` | inline | `float` | 32 | non_class_hint | `(*(void (**)(float *, _DWORD, int *, CCBRoleState *, _BYTE *, int))(*(_DWORD *)p_m_fLastDialogTime + 32))( p_m_fLastDialogTime, *(const int *)((char *)&dword_56B294 + i * 4), &v16,` |
| `CCBRoleState::InitSlotButtons` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, int, int *, CCBRoleState *, char *, _DWORD, int))(v13 + 28))( this->m_unk_0x4E60, 177, &v16, this, aUiMenuSubExit, 0, v12)` |
| `CCBUI::CreateAttackButtons` | inline | `UIStatic` | 16 | self_arg_mismatch | `(*(void (**)(UIStatic *, int, int *, CCBUI *))(*(_DWORD *)&v3->UIWnd + 16))(v3, 1, &v9, this)` |
| `CCBUI::CreateAttackButtons` | inline | `UIPushButton` | 16 | self_arg_mismatch | `(*(void (**)(UIPushButton *, int, int *, CCBUI *))(*(_DWORD *)&v8->UIWnd + 16))(v8, *v5, &v9, this)` |
| `CEffectSystem::CreateEffectInstance` | inline | `int` | 8 | non_class_hint | `(*(unsigned __int8 (**)(int))(*(_DWORD *)v5 + 8))(v5)` |
| `CEffectSystem::AddEffectInstance` | inline | `CEffectSystem` | 28 | no_idb_vtbl_struct | `(*(void (**)(CEffectSystem *, int))(*(_DWORD *)this + 28))(this, v3)` |
| `CScreenModeNode::InitSkyBox` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, Buffer)` |
| `MainPropUI::CreateUI` | inline | `UIButton` | 28 | self_arg_mismatch | `(*(void (**)(UIButton *, const char *, _DWORD *, MainPropUI *, char *, int, int))(*(_DWORD *)&this->m_unk_0x3378C[0].UIWnd + 28))( this->m_unk_0x3378C, g_pPropUINameStrs[0], v24, t` |
| `MainPropUI::CreateUI` | inline | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, char *, int *, MainPropUI *, _DWORD, int, int))(*(_DWORD *)this->m_itemList + 28))( this->m_itemList, &byte_A00324[1], &p_DWORD, this, 0, 1, v12)` |
| `MainPropUI::CreateUI` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, int *, MainPropUI *))(*(_DWORD *)&m_unk_0x3498C->UIWnd + 16))( m_unk_0x3498C, 161, &v34, this)` |
| `SwordUI::Init` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, int, _DWORD *, SwordUI *))(*(_DWORD *)&this->m_FrameLine.UIWnd + 16))( &this->m_FrameLine, 161, v105, this)` |
| `SwordUI::Init` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _DWORD *, SwordUI *, char *, int, int))(v23 + 28))( this->m_Yjfx, &byte_A00571, v114, this, aUiGamemainuiSw_1, 1, v22)` |
| `SwordUI::Init` | vftable_local | `_BYTE` | 28 | self_arg_mismatch | `(*(void (**)(_BYTE *, char *, unsigned __int8 *, SwordUI *, char *, _DWORD, int))(v27 + 28))( this->mb_Lunar[0], &byte_A00542, a8, this, aUiGamemainuiSw_22, 0, v26)` |
| `SwordUI::Init` | inline | `_BYTE` | 28 | self_arg_mismatch | `(*(void (**)(_BYTE *, char *, unsigned __int8 *, SwordUI *, char *, _DWORD, int))(*(_DWORD *)&this->mb_Lunar[1][0] + 28))( this->mb_Lunar[1], &byte_A00543, a8, this, aUiGamemainuiS` |
| `SwordUI::Init` | inline | `_BYTE` | 28 | non_class_hint | `(*(void (**)(_BYTE *, char *, _DWORD *, SwordUI *, char *, int, int))(*(_DWORD *)this->m_LunarBtn + 28))( this->m_LunarBtn, &byte_A00565, v108, this, aUiGamemainuiSw_10, 1, v67)` |
| `BillBoardFace::Load` | inline | `gbGfxManager` | 8 | no_vtables_declaration | `(*(int (**)(gbGfxManager *, char *))(*(_DWORD *)gfxMgr->_tail_000 + 8))(gfxMgr, Buffer)` |
| `CEffectSystem::DestroyEffectByID` | inline | `int` | 12 | non_class_hint | `(*(void (**)(int))(*(_DWORD *)*p_m_nEffect + 12))(*p_m_nEffect)` |
| `SwordUI::InitControls` | inline | `UIFlexBar` | 28 | self_arg_mismatch | `(*(void (**)(UIFlexBar *, __int16 *, _DWORD *, char *, _DWORD, SwordUI *))(*(_DWORD *)&this->m_ListTitle.UIWnd + 28))( &this->m_ListTitle, &word_A00552, v104, aUiFlexBarTga, 0, thi` |
| `SwordUI::InitControls` | vftable_local | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, char *, int *, SwordUI *, _DWORD, int, int))(v7 + 28))( this->m_WeaponList, byte_A00529, &p_DWORD, this, 0, 1, v6)` |
| `SwordUI::InitControls` | inline | `_BYTE` | 28 | non_class_hint | `(*(int (**)(_BYTE *, char *, int *, SwordUI *, _DWORD, int, int))(*(_DWORD *)this->m_ClothList + 28))( this->m_ClothList, &byte_A00530, &p_DWORD, this, 0, 1, v9)` |
| `SwordUI::InitControls` | inline | `UIFrameContainer` | 16 | self_arg_mismatch | `(*(void (**)(UIFrameContainer *, __int16 *, int *, SwordUI *))(*(_DWORD *)&m_ListGrid->UIWnd + 16))( m_ListGrid, &word_A00552, &v77, this)` |
| `SwordUI::InitControls` | vftable_local | `_BYTE` | 28 | self_arg_mismatch | `(*(void (**)(_BYTE *, const char *, _DWORD *, SwordUI *, char *, _DWORD, int))(v23 + 28))( this->m_Pushbtn[0], g_apsSwordMenuNames, v67, this, aUiGamemainuiEq_9, 0, v22)` |
| `SwordUI::InitControls` | inline | `_BYTE` | 28 | self_arg_mismatch | `(*(void (**)(_BYTE *, char *, tagRECT *, SwordUI *, char *, int, int))(*(_DWORD *)&this->m_aDlgButtons[1][0] + 28))( this->m_aDlgButtons[1], byte_A00537, &this->m_BtnRc, this, aUiG` |
| `AStarPathFinder::FindPath` | inline | `AStarPathFinder` | 8 | no_idb_vtbl_struct | `(*(unsigned __int8 (**)(AStarPathFinder *, int, int))(*(_DWORD *)this + 8))( this, nEndX, nEndY)` |
| `SceneMapPlayer::BuildMapImage` | inline | `gbTexture` | 8 | self_arg_mismatch | `(*(void (**)(gbTexture *, _DWORD, _DWORD, int, int, int, _BYTE *))(*(_DWORD *)&m_tex->gbRefObject + 8))( m_tex, 0, 0, 256, 256, 2, pBits)` |
| `tagRoleSlot::Update` | inline | `int` | 24 | non_class_hint | `(*(void (**)(int, _DWORD))(*(_DWORD *)v166 + 24))(v166, 0)` |
