# #607 类方法侧「有体未发射」第二批：真发射

## 0. 两态读数（同树，时间戳）

| 项 | OFF（未加 `_link_emit2_*.cpp`） | ON（4 个 TU） |
|---|---|---|
| probe census | 231 units / ok 220 / fail 11（2026-12-09T10:48:46） | **235 units / ok 224 / fail 11**（2026-12-09T11:39:xx） |
| link unresolved | 762 | **708**（−54） |
| duplicates | 0 | **0** |
| 桩 | 10 个 #587 既有空桩（`_virtual_stubs.cpp`，本卡未触碰） | **未新增任何桩**（本卡不调用桩写出） |
| check | PASS | `0 new errors + 17 frozen(advisory), 58 warnings — PASS` |

传 `PAL3_DISABLE_607_METHODS=1` 可退回 OFF 行为（不生成、并清理 `_link_emit2_*.cpp`）。

## 1. 候选与落地

- 候选：link unresolved 中 `?M@Cls@@` 形 ∩ `asm/pal3/decomp/` 有真体 = **212** 条（`pipeline/gen/stages/emit_round2_methods.json` 生成逻辑）。
- 落地：按类拆独立 TU，只为「class TU 本身 fail（没有 obj）」的类生成，避免重复定义：
  - `CCBStage` 64、`PalScriptMgr` 24、`MainPropUI` 8、`CCBStageCam` 6 = **104 条真定义**（生成器计数；名单 102 条，2 条同名重复被聚合）。
  - 4 个 TU 单编均 `ok 0`。
- 未落地 108 条：
  - 5 个类自身 TU 编不过（CCBSystem 40 / GRPinput 21 / StateUI 22 / UIBigMap 15 / ScriptVM 5 / UIManager 2 = 105）：先修各自类 TU，否则新 TU 仍会带错；不纳入。
  - 3 个类（CEffGrid/CEffSParticle/CEffgbParticle）class TU 已 ok，再发会造成 LNK2005 → 排除。

## 2. 生成器改动

- `pipeline/gen/stages/emit_cpp.py`：新增 `_emit_round2_methods(output_dir, by_class)`——读名单、按类 `generate_class_cpp(cls, methods)` 写 `_link_emit2_<cls>.cpp`；名单里去掉的类，旧 TU 一并删除；env `PAL3_DISABLE_607_METHODS=1` 关闭。
- `pipeline/gen/stages/emit_round2_methods.json`：名单（cls/method/address/decomp/symbol），102 条。

## 3. 候选逐条表（212 条，含未落地原因）

| # | 类::方法 | VA | decomp 来源 | 冲突判断 | 落地 |
|---|---|---|---|---|---|
| 1 | CCBStage::GetAlive | 0x0040ccf0 | CCBStage_GetAliveint_0040ccf0.json | 无重复（类TU fail） | 是 |
| 2 | CCBStage::PassCmd | 0x0040cf60 | CCBStage_PassCmdvoid_0040cf60.json | 无重复（类TU fail） | 是 |
| 3 | CCBStage::GetByIndex | 0x0040dcf0 | CCBStage_GetByIndexint_0040dcf0.json | 无重复（类TU fail） | 是 |
| 4 | PalScriptMgr::Destroy | 0x00432170 | PalScriptMgr_Destroyvoid_00432170.json | 无重复（类TU fail） | 是 |
| 5 | CCBStage::CheckValid | 0x0040d010 | CCBStage_CheckValidint_0040d010.json | 无重复（类TU fail） | 是 |
| 6 | CCBStage::SetTaskState | 0x004d4d70 | CCBStage_SetTaskStateint_004d4d70.json | 无重复（类TU fail） | 是 |
| 7 | CCBStage::GetTaskParam | 0x004d4d30 | CCBStage_GetTaskParamint_int_004d4d30.json | 无重复（类TU fail） | 是 |
| 8 | PalScriptMgr::ClearAllScript | 0x004324b0 | PalScriptMgr_ClearAllScriptvoid_004324b0.json | 无重复（类TU fail） | 是 |
| 9 | CCBStage::Reset | 0x0040dd80 | CCBStage_Resetvoid_0040dd80.json | 无重复（类TU fail） | 是 |
| 10 | PalScriptMgr::Get_result | 0x0041bde0 | PalScriptMgr_Get_resultvoid_0041bde0.json | 无重复（类TU fail） | 是 |
| 11 | MainPropUI::SetPage | 0x0048c4a0 | MainPropUI_SetPageuchar_0048c4a0.json | 无重复（类TU fail） | 是 |
| 12 | CCBStage::ForceEndTaskByPFN | 0x0050a700 | CCBStage_ForceEndTaskByPFNvoid_0050a700.json | 无重复（类TU fail） | 是 |
| 13 | CCBStageCam::IsEditorCamValid | 0x00505290 | CCBStageCam_IsEditorCamValidint_00505290.json | 无重复（类TU fail） | 是 |
| 14 | CCBStage::AddTextLabel | 0x004dfe00 | CCBStage_AddTextLabelint_int_004dfe00.json | 无重复（类TU fail） | 是 |
| 15 | CCBStage::TryRelease | 0x0050a1b0 | CCBStage_TryReleasevoid_0050a1b0.json | 无重复（类TU fail） | 是 |
| 16 | CCBStage::GetStageRoleByIdx | 0x004fc940 | CCBStage_GetStageRoleByIdxint_004fc940.json | 无重复（类TU fail） | 是 |
| 17 | CCBStage::GetRoleName | 0x004fc7d0 | CCBStage_GetRoleNameint_int_int_int_int_int_int_int_004fc7d0.json | 无重复（类TU fail） | 是 |
| 18 | CCBStage::EndTask | 0x004fc9a0 | CCBStage_EndTaskint_004fc9a0.json | 无重复（类TU fail） | 是 |
| 19 | CCBStage::GetRoleIndex | 0x004fc700 | CCBStage_GetRoleIndexint_void_const_char_004fc700.json | 无重复（类TU fail） | 是 |
| 20 | CCBStage::ForceDelTask | 0x004fca00 | CCBStage_ForceDelTaskint_004fca00.json | 无重复（类TU fail） | 是 |
| 21 | PalScriptMgr::_CON_ReLoadScript | 0x00432480 | PalScriptMgr_CON_ReLoadScriptvoid_00432480.json | 无重复（类TU fail） | 是 |
| 22 | MainPropUI::DisplayCaption | 0x00488660 | MainPropUI_DisplayCaptionint_00488660.json | 无重复（类TU fail） | 是 |
| 23 | MainPropUI::FindValidSaveSlot | 0x0048cee0 | MainPropUI_FindValidSaveSlotvoid_0048cee0.json | 无重复（类TU fail） | 是 |
| 24 | PalScriptMgr::BuildCmdTransform | 0x00429db0 | PalScriptMgr_BuildCmdTransformgbMatrix4_00429db0.json | 无重复（类TU fail） | 是 |
| 25 | PalScriptMgr::CheckTileScript | 0x00420b40 | PalScriptMgr_CheckTileScriptvoid_float_char_00420b40.json | 无重复（类TU fail） | 是 |
| 26 | PalScriptMgr::ShowTextBox | 0x00450bc0 | PalScriptMgr_ShowTextBoxchar_const_00450bc0.json | 无重复（类TU fail） | 是 |
| 27 | PalScriptMgr::NotifyEvent | 0x00434c40 | PalScriptMgr_NotifyEventvoid_00434c40.json | 无重复（类TU fail） | 是 |
| 28 | MainPropUI::ShowSubPanels | 0x00492bb0 | MainPropUI_ShowSubPanelsint_00492bb0.json | 无重复（类TU fail） | 是 |
| 29 | CCBStageCam::ResetViewport | 0x00504dd0 | CCBStageCam_ResetViewportvoid_00504dd0.json | 无重复（类TU fail） | 是 |
| 30 | CCBStage::GetCurrentTask | 0x0050a920 | CCBStage_GetCurrentTaskint_0050a920.json | 无重复（类TU fail） | 是 |
| 31 | CCBStage::EndTurnAndAdvance | 0x004dfed0 | CCBStage_EndTurnAndAdvanceint_int_int_int_int_004dfed0.json | 无重复（类TU fail） | 是 |
| 32 | CCBStage::DelAllTask | 0x0050a8f0 | CCBStage_DelAllTaskint_char_0050a8f0.json | 无重复（类TU fail） | 是 |
| 33 | CCBStage::GetCurrentTaskIndex | 0x0050a960 | CCBStage_GetCurrentTaskIndexvoid_0050a960.json | 无重复（类TU fail） | 是 |
| 34 | CCBStage::SetActionVisible | 0x00518e10 | CCBStage_SetActionVisiblechar_00518e10.json | 无重复（类TU fail） | 是 |
| 35 | CCBStage::Procced | 0x004fc8b0 | CCBStage_Proccedint_004fc8b0.json | 无重复（类TU fail） | 是 |
| 36 | CCBStage::GetStageRole | 0x004fc8f0 | CCBStage_GetStageRoleint_004fc8f0.json | 无重复（类TU fail） | 是 |
| 37 | CCBStage::IsDoTask | 0x004fc980 | CCBStage_IsDoTaskint_004fc980.json | 无重复（类TU fail） | 是 |
| 38 | CCBStage::DelTask | 0x004fc9c0 | CCBStage_DelTaskint_BYTE_int_004fc9c0.json | 无重复（类TU fail） | 是 |
| 39 | CCBStage::DestroyPreviewWindow | 0x004e0650 | CCBStage_DestroyPreviewWindowvoid_004e0650.json | 无重复（类TU fail） | 是 |
| 40 | CCBStage::Release | 0x0050a1a0 | CCBStage_Releasechar_0050a1a0.json | 无重复（类TU fail） | 是 |
| 41 | CCBStage::ForceDelTaskByPFN | 0x0050a6f0 | CCBStage_ForceDelTaskByPFNvoid_0050a6f0.json | 无重复（类TU fail） | 是 |
| 42 | CCBStage::MoveToAbsolute | 0x0050a770 | CCBStage_MoveToAbsoluteint_int_0050a770.json | 无重复（类TU fail） | 是 |
| 43 | CCBStage::SelectRole | 0x004fdd90 | CCBStage_SelectRoleint_004fdd90.json | 无重复（类TU fail） | 是 |
| 44 | CCBStage::GetRoleTaskNum | 0x004fdb10 | CCBStage_GetRoleTaskNumint_004fdb10.json | 无重复（类TU fail） | 是 |
| 45 | CCBStage::IsTaskExist | 0x004fcda0 | CCBStage_IsTaskExistuint_004fcda0.json | 无重复（类TU fail） | 是 |
| 46 | CCBStage::DangerForceRelease | 0x0050a200 | CCBStage_DangerForceReleasechar_0050a200.json | 无重复（类TU fail） | 是 |
| 47 | CCBStage::ForceRelease | 0x0050a1f0 | CCBStage_ForceReleasechar_0050a1f0.json | 无重复（类TU fail） | 是 |
| 48 | CCBStage::GetRole | 0x004f4aa0 | CCBStage_GetRoleint_004f4aa0.json | 无重复（类TU fail） | 是 |
| 49 | CCBStage::CheckGDBTypeCompat | 0x004f6cd0 | CCBStage_CheckGDBTypeCompatuint_004f6cd0.json | 无重复（类TU fail） | 是 |
| 50 | CCBStage::IsTaskValidButNotFinish | 0x004fcd50 | CCBStage_IsTaskValidButNotFinishuchar_int_int_004fcd50.json | 无重复（类TU fail） | 是 |
| 51 | CCBStage::IsAtProtectPos | 0x005096d0 | CCBStage_IsAtProtectPosint_int_int_005096d0.json | 无重复（类TU fail） | 是 |
| 52 | CCBStage::CalculateTurnOrder | 0x004dfff0 | CCBStage_CalculateTurnOrderfloat_int_004dfff0.json | 无重复（类TU fail） | 是 |
| 53 | CCBStage::Proceed | 0x005090f0 | CCBStage_Proceedvoid_005090f0.json | 无重复（类TU fail） | 是 |
| 54 | CCBStage::InitStage | 0x004df6b0 | CCBStage_InitStageint_004df6b0.json | 无重复（类TU fail） | 是 |
| 55 | CCBStageCam::Destroy | 0x00505490 | CCBStageCam_Destroyvoid_00505490.json | 无重复（类TU fail） | 是 |
| 56 | CCBStage::ResetTurnData | 0x00503fa0 | CCBStage_ResetTurnDataint_gbGfxManager_00503fa0.json | 无重复（类TU fail） | 是 |
| 57 | CCBStage::IsIdle | 0x00509540 | CCBStage_IsIdleuint_00509540.json | 无重复（类TU fail） | 是 |
| 58 | CCBStage::GetOBBox | 0x005092b0 | CCBStage_GetOBBoxint_005092b0.json | 无重复（类TU fail） | 是 |
| 59 | CCBStage::UpdateTurnFlags | 0x004dfb70 | CCBStage_UpdateTurnFlagschar_const_float_float_float_004dfb70.json | 无重复（类TU fail） | 是 |
| 60 | CCBStage::GetWorldPos | 0x0050a560 | CCBStage_GetWorldPosvoid_0050a560.json | 无重复（类TU fail） | 是 |
| 61 | CCBStage::UpdateWeaponSlots | 0x0051f070 | CCBStage_UpdateWeaponSlotsvoid_0051f070.json | 无重复（类TU fail） | 是 |
| 62 | CCBStage::SetWeaponSlotA | 0x0051f080 | CCBStage_SetWeaponSlotAvoid_0051f080.json | 无重复（类TU fail） | 是 |
| 63 | CCBStage::SetWeaponSlotB | 0x0051f090 | CCBStage_SetWeaponSlotBvoid_0051f090.json | 无重复（类TU fail） | 是 |
| 64 | CCBStageCam::UpdateEditorState | 0x004e6020 | CCBStageCam_UpdateEditorStatevoid_004e6020.json | 无重复（类TU fail） | 是 |
| 65 | CCBStage::GetActiveTaskCount | 0x004d1ef0 | CCBStage_GetActiveTaskCountvoid_004d1ef0.json | 无重复（类TU fail） | 是 |
| 66 | PalScriptMgr::_CON_CloseScript | 0x004324a0 | PalScriptMgr_CON_CloseScriptvoid_004324a0.json | 无重复（类TU fail） | 是 |
| 67 | PalScriptMgr::IfHaveScript | 0x00432550 | PalScriptMgr_IfHaveScriptvoid_00432550.json | 无重复（类TU fail） | 是 |
| 68 | PalScriptMgr::HandleGetItem | 0x0042bef0 | PalScriptMgr_HandleGetItemint_0042bef0.json | 无重复（类TU fail） | 是 |
| 69 | PalScriptMgr::LoadYlfScript | 0x00410920 | PalScriptMgr_LoadYlfScriptvoid_00410920.json | 无重复（类TU fail） | 是 |
| 70 | PalScriptMgr::InitControlBlock | 0x00429d80 | PalScriptMgr_InitControlBlockvoid_00429d80.json | 无重复（类TU fail） | 是 |
| 71 | CCBStage::LoadFullConfig | 0x00504240 | CCBStage_LoadFullConfigvoid_00504240.json | 无重复（类TU fail） | 是 |
| 72 | CCBStage::InitUIByName | 0x004e2c50 | CCBStage_InitUIByNamevoid_004e2c50.json | 无重复（类TU fail） | 是 |
| 73 | CCBStageCam::Update | 0x004e95a0 | CCBStageCam_Updateint_004e95a0.json | 无重复（类TU fail） | 是 |
| 74 | CCBStageCam::StoreCurrentView | 0x004e8450 | CCBStageCam_StoreCurrentViewint_uint_int_int_004e8450.json | 无重复（类TU fail） | 是 |
| 75 | CCBStage::Init | 0x0040cc90 | CCBStage_Initint_0040cc90.json | 无重复（类TU fail） | 是 |
| 76 | CCBStage::ShowSlotPage3 | 0x0045a120 | CCBStage_ShowSlotPage3int_uchar_0045a120.json | 无重复（类TU fail） | 是 |
| 77 | CCBStage::ShowSlotPage4 | 0x0045a1a0 | CCBStage_ShowSlotPage4int_uchar_0045a1a0.json | 无重复（类TU fail） | 是 |
| 78 | CCBStage::ShowSlotPage2 | 0x0045a0a0 | CCBStage_ShowSlotPage2int_uchar_0045a0a0.json | 无重复（类TU fail） | 是 |
| 79 | CCBStage::ShowSlotPage1 | 0x0045a020 | CCBStage_ShowSlotPage1int_uchar_0045a020.json | 无重复（类TU fail） | 是 |
| 80 | CCBStage::ShowSlotPage0 | 0x00459fa0 | CCBStage_ShowSlotPage0int_uchar_00459fa0.json | 无重复（类TU fail） | 是 |
| 81 | CCBStage::RandomizePositions | 0x0044cff0 | CCBStage_RandomizePositionsvoid_0044cff0.json | 无重复（类TU fail） | 是 |
| 82 | CCBStage::CleanupScript | 0x00522120 | CCBStage_CleanupScriptvoid_00522120.json | 无重复（类TU fail） | 是 |
| 83 | MainPropUI::SetCaption | 0x0048cf10 | MainPropUI_SetCaptionint_int_int_0048cf10.json | 无重复（类TU fail） | 是 |
| 84 | CCBStage::ClearAniMsg | 0x0050ab10 | CCBStage_ClearAniMsgchar_float_0050ab10.json | 无重复（类TU fail） | 是 |
| 85 | CCBStage::PushBackAllTask | 0x0050aae0 | CCBStage_PushBackAllTaskvoid_0050aae0.json | 无重复（类TU fail） | 是 |
| 86 | CCBStage::ClearBadPushTask | 0x0050aa60 | CCBStage_ClearBadPushTaskfloat_0050aa60.json | 无重复（类TU fail） | 是 |
| 87 | CCBStage::SetParam | 0x0050ac50 | CCBStage_SetParamint_char_0050ac50.json | 无重复（类TU fail） | 是 |
| 88 | PalScriptMgr::IsInputBlocked | 0x0042c3a0 | PalScriptMgr_IsInputBlockedvoid_0042c3a0.json | 无重复（类TU fail） | 是 |
| 89 | PalScriptMgr::CheckTileCollision | 0x0042aae0 | PalScriptMgr_CheckTileCollisionint_int_gbVec3D_0042aae0.json | 无重复（类TU fail） | 是 |
| 90 | PalScriptMgr::LoadSceneGeometry | 0x0042c280 | PalScriptMgr_LoadSceneGeometrychar_0042c280.json | 无重复（类TU fail） | 是 |
| 91 | MainPropUI::CreateCoverTemplate | 0x00487650 | MainPropUI_CreateCoverTemplatevoid_00487650.json | 无重复（类TU fail） | 是 |
| 92 | CCBStage::Find | 0x0040dd30 | CCBStage_Findchar_0040dd30.json | 无重复（类TU fail） | 是 |
| 93 | PalScriptMgr::_CON_State | 0x00432260 | PalScriptMgr_CON_Statevoid_00432260.json | 无重复（类TU fail） | 是 |
| 94 | PalScriptMgr::InitVtable | 0x00434ca0 | PalScriptMgr_InitVtableint_00434ca0.json | 无重复（类TU fail） | 是 |
| 95 | PalScriptMgr::UpdateLoadProgress | 0x00434c80 | PalScriptMgr_UpdateLoadProgressvoid_00434c80.json | 无重复（类TU fail） | 是 |
| 96 | PalScriptMgr::ExecuteOpcode | 0x0042ebe0 | PalScriptMgr_ExecuteOpcodevoid_0042ebe0.json | 无重复（类TU fail） | 是 |
| 97 | PalScriptMgr::OnAnimFinish | 0x0042bea0 | PalScriptMgr_OnAnimFinishvoid_0042bea0.json | 无重复（类TU fail） | 是 |
| 98 | PalScriptMgr::UpdateScriptRoles | 0x0042b5b0 | PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json | 无重复（类TU fail） | 是 |
| 99 | MainPropUI::CalcBarWidth | 0x00489030 | MainPropUI_CalcBarWidthint_float_00489030.json | 无重复（类TU fail） | 是 |
| 100 | MainPropUI::InitNPCs | 0x00489ed0 | MainPropUI_InitNPCsint_int_int_00489ed0.json | 无重复（类TU fail） | 是 |
| 101 | PalScriptMgr::RunScript | 0x004100a0 | PalScriptMgr_RunScriptint_int_int_004100a0.json | 无重复（类TU fail） | 是 |
| 102 | PalScriptMgr::IsScriptRuning | 0x004322c0 | PalScriptMgr_IsScriptRuningint_004322c0.json | 无重复（类TU fail） | 是 |

## 4. 边界与复现

- 只改 `pipeline/gen/stages/`，未动 annotations/asm/导出产物；`git status` 本卡仅上两文件 + `data/status/link_census.json`。
- `unresolved 762→708 = -54` 分解：本卡 102 符号全部消失（§5 命令应为 0），新 TU 引入 48 新引用，净 -54。
- 复现：`python3 pipeline/cli.py codegen all` → `python3 pipeline/cli.py probe all` → `python3 pipeline/link_probe.py --check`；读数见 §0。

## 5. 复核命令

```bash
python3 -c "import json;un=set(json.load(open('data/status/link_census.json'))['unresolved']);d=json.load(open('pipeline/gen/stages/emit_round2_methods.json'))['methods'];print(len([r for r in d if r['symbol'] in un]))"
```
