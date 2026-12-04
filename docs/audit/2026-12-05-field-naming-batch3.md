# 字段语义化批 3（N28 438 条，正名 25 条）

复跑 N28（与 `check` 同口径）：
```bash
python3 - <<'EOF'
from pipeline.check_annotations import naming_rule_checks
e,w27,w28 = naming_rule_checks('.')
print('N26',len(e),'N27',len(w27),'N28',len(w28))
EOF
python3 pipeline/cli.py check 2>&1 | grep -E "new errors"
```

## §1 分母与 owner 桶

- 开工：`check` 尾 `0 new errors + 17 frozen(advisory), 500 warnings — PASS`；N28 **438**，N27 111。
- 收工：`0 new errors + 17 frozen(advisory), 425 warnings — PASS`；N28 **413**（−25），N27 **109**（−2）。
- warning 总数 500→425（−75）：本卡 N28/N27 净降 27，另外并发树清理贡献其余；不把外部下降记成本卡收益。
- owner 前 3 桶（开工）：PalScriptMgr 45、UIScenePanel 34、PAL3 28。本批没有足够二进制证据动这三个桶的成员（均为 `m_nTodo_*`/`m_Static_*` 零访问或仅有构造清零），故只取跨类方法 25 条；三桶分母不变，记 §4 缺口。

## §2 正名 25 条

证据等级统一 B（`asm/pal3/decomp` 函数体 + identity；两个 adjustor 用反汇编 `sub ecx,0xc; jmp` + 目标函数）。所有改名只动 `name`/`name_note`，`source`/`evidence_level` 原值未删改。

| # | 类 | 偏移/地址 | 改前 | 改后 | 等级 | 证据（文件：函数体首几行） |
|---:|---|---|---|---|---|---|
| 1 | CCBLineupWindow | `0x0051d340` | `OnMessage_d340` | `OnMessage` | B | `asm/pal3/decomp/CCBLineupWindow_OnMessage_d340int_0051d340.json`：char __thiscall CCBLineupWindow::OnMessage_d340(CCBLineupWindow *this, int *msg) / { /   UIPushButton *v2; // eax |
| 2 | CCBLineupWindow | `0x0051d3f0` | `Update_d3f0` | `Update` | B | `asm/pal3/decomp/CCBLineupWindow_Update_d3f0int_0051d3f0.json`：char __thiscall CCBLineupWindow::Update_d3f0(CCBLineupWindow *this, int *deltatime) / { /   NameSys *Sys; // eax |
| 3 | CCBRoleState | `0x004a3360` | `Init_3360` | `Init` | B | `asm/pal3/decomp/CCBRoleState_Init_3360char_int_int_004a3360.json`：int __thiscall CCBRoleState::Init_3360(CCBRoleState *this, CHAR *thisa, int a2, int *a3) / { /   char *v4; // edi |
| 4 | CCBRoleState | `0x004f0a10` | `CalcCombatDamage_0a10` | `CalcCombatDamage` | B | `asm/pal3/decomp/CCBRoleState_CalcCombatDamage_0a10int_004f0a10.json`：char __thiscall CCBRoleState::CalcCombatDamage_0a10(CCBRoleState *this, int nVal) / { /   unsigned int v3; // ebx |
| 5 | CCBRoleState | `0x004fa930` | `UpdateRoleMP_a930` | `UpdateRoleMP` | B | `asm/pal3/decomp/CCBRoleState_UpdateRoleMP_a930char_int_004fa930.json`：char __thiscall CCBRoleState::UpdateRoleMP_a930(CCBRoleState *this, char arg0, int nVal) / { /   int v3; // ebx |
| 6 | CCBStage | `0x004fc0a0` | `Update_C0A0` | `UpdateTaskSequence` | B | `asm/pal3/decomp/CCBStage_Update_C0A0void_004fc0a0.json`：void __thiscall CCBStage::Update_C0A0(CCBStage *this) / { /   void *v1; // esi |
| 7 | CCBStage | `0x004fcc50` | `GetTaskState_cc50` | `GetTaskState` | B | `asm/pal3/decomp/CCBStage_GetTaskState_cc50int_int_004fcc50.json`：char __thiscall CCBStage::GetTaskState_cc50(CCBStage *this, int nIndex, ECBStageTaskState State) / { /   int v3; // ebx |
| 8 | CCBStage | `0x0050a8e0` | `DelTask_a8e0` | `DelTask` | B | `asm/pal3/decomp/CCBStage_DelTask_a8e0int_0050a8e0.json`：bool __thiscall CCBStage::DelTask_a8e0(CCBStage *this, int nIndex) / { /   LODWORD(this->m_aTask[2].SubTask[13].fTemp4) = nIndex; |
| 9 | CCBStageCam | `0x004e95a0` | `Update_95A0` | `Update` | B | `asm/pal3/decomp/CCBStageCam_Update_95A0int_004e95a0.json`：int __thiscall CCBStageCam::Update_95A0(CCBStageCam *this, HWND hDlg) / { /   int v4; // edi |
| 10 | CCBSystem | `0x00515200` | `PassCmdToThread_5200` | `PassCmdToThread` | B | `asm/pal3/decomp/CCBSystem_PassCmdToThread_5200int_tagCmdData_00515200.json`：int __thiscall CCBSystem::PassCmdToThread_5200(CCBSystem *this, int nThreadIndex, tagCmdData *pCmdData) / { /   int m_nThread; // eax |
| 11 | CCBSystem | `0x00515e70` | `Cleanup_5E70` | `Cleanup` | B | `asm/pal3/decomp/CCBSystem_Cleanup_5E70void_00515e70.json`：void __thiscall CCBSystem::Cleanup_5E70(CCBSystem *this) / { /   g_fCBCamParam = 12.0 + 12.0; |
| 12 | CCBUICtrl | `0x004ea6d0` | `DlgProcEffect_a6d0` | `DlgProcEffect` | B | `asm/pal3/decomp/CCBUICtrl_DlgProcEffect_a6d0int_int_004ea6d0.json`：char __thiscall CCBUICtrl::DlgProcEffect_a6d0(CCBUICtrl *this, HWND hDlg, int a3) / { /   _DWORD *v4; // ebx |
| 13 | CCBUICtrl | `0x0051b8c0` | `Update_B8C0` | `Update` | B | `asm/pal3/decomp/CCBUICtrl_Update_B8C0void_0051b8c0.json`：void __thiscall CCBUICtrl::Update_B8C0(CCBUICtrl *this) / { /   int v2; // [esp+8h] [ebp+4h] |
| 14 | CCBUIPanel | `0x00454590` | `OnMessage_4590` | `OnMessage` | B | `asm/pal3/decomp/sub_454590_00454590.json`：int __thiscall sub_454590(CCBUIPanel *this, int nVal, int nVal2, int nVal3) / { /   int v6; // ecx |
| 15 | CEffMeteor | `0x004cd9f0` | `UpdateFrame_4cbfc0` | `UpdateFrameAdjustor` | B | `data/status/_disasm_cache.txt:261908`：83 e9 0c sub ecx,0xc / e9 c8 e5 ff ff jmp 0x4cbfc0 / target=CEffModel? CEffMeteor::UpdateFrame(float) |
| 16 | CEffModel | `0x004d0c90` | `_todo_004D0C90` | `UpdateFrameAdjustor` | B | `data/status/_disasm_cache.txt:266576`：83 e9 0c sub ecx,0xc / e9 18 f3 ff ff jmp 0x4cffb0 / target=CEffModel::UpdateFrame(float) |
| 17 | CEffectSystem | `0x004c6340` | `CreateEffect_6340` | `CreateEffect` | B | `asm/pal3/decomp/CEffectSystem_CreateEffect_6340void_004c6340.json`：int __thiscall CEffectSystem::CreateEffect_6340(CEffectSystem *this) / { /   int result; // eax |
| 18 | Camera | `0x00439930` | `UpdateCameraLookAt_9930` | `UpdateCameraLookAt` | B | `asm/pal3/decomp/Camera_UpdateCameraLookAt_9930int_int_int_00439930.json`：void __thiscall Camera::UpdateCameraLookAt_9930(Camera *this, int nScreenX, int nScreenY, int nOffsetY) / { /   gbCamera *m_pCamera; // ecx |
| 19 | LineupUI | `0x00477bb0` | `OnMessage_7bb0` | `OnMessage` | B | `asm/pal3/decomp/LineupUI_OnMessage_7bb0int_int_int_00477bb0.json`：int __thiscall LineupUI::OnMessage_7bb0(LineupUI *this, int msg, int wparam, int lparam) / { /   int v5; // eax |
| 20 | PAL_GDB | `0x004790f0` | `GDB_GetRoleNum_90F0` | `GDB_GetRoleNum` | B | `asm/pal3/decomp/PAL_GDB_GDB_GetRoleNum_90F0void_004790f0.json`：int __thiscall PAL_GDB::GDB_GetRoleNum_90F0(PAL_GDB *this) / { /   return this->m_head.SkillNum; |
| 21 | PAL_GDB | `0x00479250` | `GDB_GetItemNum_9250` | `GDB_GetItemNum` | B | `asm/pal3/decomp/PAL_GDB_GDB_GetItemNum_9250void_00479250.json`：int __thiscall PAL_GDB::GDB_GetItemNum_9250(PAL_GDB *this) / { /   return this->m_head.ComboNum; |
| 22 | RoleSystem | `0x00412710` | `UpdateTransform_2710` | `UpdateTransform` | B | `asm/pal3/decomp/RoleSystem_UpdateTransform_2710void_00412710.json`：int __thiscall RoleSystem::UpdateTransform_2710(RoleSystem *this) / { /   __int64 m_nCoreState; // rax |
| 23 | RoleSystem | `0x00414350` | `UpdateMovement_4350` | `UpdateMovement` | B | `asm/pal3/decomp/RoleSystem_UpdateMovement_4350double_gbVec3D_00414350.json`：double __thiscall RoleSystem::UpdateMovement_4350(RoleSystem *this, double result, gbVec3D *pB) / { /   RoleSystem *v4; // ebp |
| 24 | UICursor | `0x00541cc0` | `Update_1CC0` | `Update` | B | `asm/pal3/decomp/UICursor_Update_1CC0void_00541cc0.json`：void __thiscall UICursor::Update_1CC0(UICursor *this) / { /   gbUpdateCurTime(); |
| 25 | UIListBox | `0x00451aa0` | `OnMessage_1AA0` | `OnMessage` | B | `asm/pal3/decomp/UIListBox_OnMessage_1AA0int_int_int_00451aa0.json`：int __thiscall UIListBox::OnMessage_1AA0(UIListBox *this, int a2, int a3, int a4) / { /   if ( a2 == 1007 ) |

## §3 返工修正（QA rev4）

- `CEffMeteor 0x004cd9f0`：`_disasm_cache.txt:261908` `83 e9 0c sub ecx,0xc` → `jmp 0x4cbfc0`，是 adjustor thunk；改名 **UpdateFrameAdjustor**。
- `CEffModel 0x004d0c90`：`_disasm_cache.txt:266576` 同为 `sub ecx,0xc` → `jmp 0x4cffb0`（目标 `CEffModel::UpdateFrame(float)`）；改名 **UpdateFrameAdjustor**，不再引用无关 `Method_0C90` decomp。
- `UIWnd 0x004d589c` / `UICaption 0x00450670`：前者是 `nop`、后者是 `__cdecl UICaption_Destroy()` 自由函数形，归属证据不足，**撤名**回原名，列入 §4“不可正名”。
- 因此最终落地 25 条（不是 27）；N28 由 411 回到 413，仍比开工 438 降 25。

## §4 不可正名

| 模式 | 理由 |
|---|---|
| `_tail_000` 等尾部占位 | 生成器合成的类尾占位，不对应二进制字段 |
| `m_nTodo_*` 零访问 | 类内 0 次精确访问、无步长/取指证据 |
| `_gap_*` | 布局空洞占位，无访问 |
| `UIWnd 0x004d589c` | 该地址 `90 nop`，decomp 为自由函数 `SetRect0(tagRECT*)/JUMPOUT(0x4D58A0)`，非成员入口 |
| `UICaption 0x00450670` | decomp 为 `__cdecl UICaption_Destroy()`，归属证据不足 |
| 同名同签候选 | `Actor::CopyConstruct`、`UIListBox::Destroy/Render`、`UISceneMap::Render`、`WeatherEffectNode::GetBoundSphere/Update`、`CEffSParticle/CEffShock::GetEditorTaskDescription`、`PAL3::Render`、`RenderTarget2::Render`、`CCBSystem::Initialize` 去后缀会与同类既有同名同签方法冲突 C8 |

## §5 边界

写域内只新增本 doc 与 `data/status/field_naming_batch3.json`；structs 修改仅 `name`/`name_note`。未跑 codegen/probe/match，未改偏移/类型/binary_size。
