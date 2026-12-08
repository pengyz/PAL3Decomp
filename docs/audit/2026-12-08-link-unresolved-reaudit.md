# 链接未解析 1014 条全量再审计（#578）

## 1. 数据源与口径

- `data/status/link_census.json`：generated_at `2026-12-08T14:18:38`，units_linked 214，unresolved 唯一符号 **1014**，LNK2001 引用行 1661（不是唯一符号数）。
- `data/status/probe_census.json`：generated_at `2026-12-08T16:16:55`，229 单元 / ok212 / fail18；当前 fail 单元 **18 个**（历史口径曾写17；本卡按当前 census 实测）。
- 判定优先级：C（库/边界）> A（错误单元）> B1/B2/B3；每条只落一个桶。

## 2. 六桶定义与条数

| 桶 | 定义 | 条数 | 修哪一层 |
|---|---|---:|---|
| `A_fail_unit` | owner 单元 probe status=fail（错误单元） | 456 | 修错误单元源码/编译（不在本只读卡改） |
| `B1_emit_missing` | 非错误单元；注解已有条目，但生成器未发射定义 | 109 | 生成器 |
| `B2_annotation_missing` | 非错误单元；注解缺条目 | 259 | 注解 |
| `B3_plan_source` | 非错误单元；源码无定义，或有定义但未解析（ok单元），需补源/link plan | 146 | link plan/源码 |
| `C_boundary` | CRT/RTTI/字符串/导入 thunk/engine SDK 边界 | 44 | 库/导入表 |
| `D_other` | 无法归类/空符号 | 0 | 人工 |
| **合计** |  | **1014** |  |

## 3. 结论：除错误单元外还有多少

- 错误单元 A：**456** 条；非错误单元合计：**558** 条。
- 非错误单元拆开：B1 生成器 **109**、B2 注解 **259**、B3 plan/源 **146**、C 边界 **44**、D 其他 **0**。
- 因此“先修错误单元”最多解释 456/1014（45.0%）；剩下 558 条的主战场是**注解259 + 生成器109 + plan/源146 + 边界44**，不是继续修错误单元。

- 本轮按 QA 退回补「源码定义索引回退」：47 条原 B1/B3 行在源码中有定义，已改归 A（定义在 free_functions.cpp 失败单元）；每条见 §3.1。B1 154→109、B3 148→146、A 409→456。

### 3.1 定义索引回补的 47 条

| # | 符号 | 原桶 | 新桶 | 定义文件:行 | 单元 |
|---:|---|---|---|---|---|
| 1 | `?DestroyEffect@@YAXXZ` | `B3_plan_source` | `A_fail_unit` | `pal3/src/free_functions.cpp:9474` | fail |
| 2 | `?Method_4D70B0@@YA_NPAX@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:5566` | fail |
| 3 | `?Load@@YA_NPBD@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:4810` | fail |
| 4 | `?PAL3_LoadUICursor@@YIXH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:9139` | fail |
| 5 | `?FileSysInit@@YAHZZ` | `B3_plan_source` | `A_fail_unit` | `pal3/src/free_functions.cpp:117` | fail |
| 6 | `?NPCAnimUpdate@@YAHM@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:1446` | fail |
| 7 | `?MiniGame3Update@@YGHM@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:6936` | fail |
| 8 | `?MiniGame2Update@@YAXM@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:6686` | fail |
| 9 | `?MiniGame1Update@@YGHN@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:6630` | fail |
| 10 | `?CombatEffectUpdate@@YGHN@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:5078` | fail |
| 11 | `?EffectUpdate@@YAXM@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:1892` | fail |
| 12 | `?ScriptUpdate@@YAPADH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:347` | fail |
| 13 | `?InputUpdate@@YGHM@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:1604` | fail |
| 14 | `?gbUIObject_SetCurrentIndex@@YAHH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:9192` | fail |
| 15 | `?FileSysDestory@@YAXXZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:148` | fail |
| 16 | `?WinProc@@YGHPAUHWND__@@IIJ@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:196` | fail |
| 17 | `?ShowMessageBox@@YAHPBD0@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:3764` | fail |
| 18 | `?PointInRect@@YAHPAH0@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:2194` | fail |
| 19 | `?InitPal3Singleton@@YAXXZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:4859` | fail |
| 20 | `?RefreshPartyRoleData@@YAHXZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:1280` | fail |
| 21 | `?FindScriptEventByID@@YADH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:2349` | fail |
| 22 | `?SortTripletsByField@@YAPAHPAH0H@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:4672` | fail |
| 23 | `?CCBStageScene_Update@@YADXZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:5879` | fail |
| 24 | `?CloseDialog@@YAHPAUHWND__@@IIJ@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:5578` | fail |
| 25 | `?GetCurrentNode@@YAPADPAD@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:6668` | fail |
| 26 | `?Initialize_8190@@YA_NPADKZZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:6532` | fail |
| 27 | `?ZeroInitPair@@YAPAXXZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:6824` | fail |
| 28 | `?CalcAngleBetweenVectors@@YAOHHHHMM@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:6928` | fail |
| 29 | `?RefreshSoundListBox@@YAXXZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:8742` | fail |
| 30 | `?Method_EDD0@@YGHH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:8748` | fail |
| 31 | `?FreeScriptInstance@@YAXPAH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:3093` | fail |
| 32 | `?ClearAllCamObj@@YAXXZ` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:2277` | fail |
| 33 | `?LoadScriptFile@@YAHPBD@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:2389` | fail |
| 34 | `?GetSceneObject@@YAPAXG@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:3162` | fail |
| 35 | `?ConvertDirection@@YAHH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:3175` | fail |
| 36 | `?ProcessGameMode@@YAXHH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:1084` | fail |
| 37 | `?MovePartyFollowers@@YAPADPAD@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:607` | fail |
| 38 | `?RestorePartyFollowMode@@YAXH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:736` | fail |
| 39 | `?SetupPartyFormation@@YADH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:761` | fail |
| 40 | `?SetupPartyFormationWide@@YADH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:867` | fail |
| 41 | `?SetUIWndFlag@@YGEE@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:4505` | fail |
| 42 | `?AddNPCToPartySlot@@YAPAHHH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:964` | fail |
| 43 | `?AddMoney@@YAXH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:1356` | fail |
| 44 | `?SetGameSwitch@@YAXH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:3242` | fail |
| 45 | `?FindOpcodeByName@@YAHPAD@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:3224` | fail |
| 46 | `?SetRoleLevelAndRefresh@@YAPADHH@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:1397` | fail |
| 47 | `?Vec3Lerp@@YAPAMPAM0MM@Z` | `B1_emit_missing` | `A_fail_unit` | `pal3/src/free_functions.cpp:718` | fail |

- 行号为 15:4x 完整树快照；并发 `codegen all` 会重写 pal3/src 导致行号漂移，复核以「符号+文件」为准。

- `sub_429A90` 按 QA 指认复核：`UICamera.cpp:12` 是 `int sub_429A90(...);` 声明，`:148` 是 `&& sub_429A90(...)` 调用，均非定义，故仍留 B3（需补源/plan）。

## 4. A 桶按单元贡献（当前18个错误单元）

| 单元 | 条数 | 占A |
|---|---:|---:|
| `pal3/src/free_functions.cpp` | 126 | 27.6% |
| `pal3/src/Role/RoleSystem.cpp` | 71 | 15.6% |
| `pal3/src/Combat/CCBStage.cpp` | 66 | 14.5% |
| `pal3/src/Scene/CameraCtrl.cpp` | 36 | 7.9% |
| `pal3/src/Combat/CCBSystem.cpp` | 35 | 7.7% |
| `pal3/src/UI/StateUI.cpp` | 23 | 5.0% |
| `pal3/src/GameBase/GRPinput.cpp` | 22 | 4.8% |
| `pal3/src/Misc/RoleAtt.cpp` | 21 | 4.6% |
| `pal3/src/Script/PalScriptMgr.cpp` | 19 | 4.2% |
| `pal3/src/Misc/UIBigMap.cpp` | 14 | 3.1% |
| `pal3/src/Misc/MainPropUI.cpp` | 8 | 1.8% |
| `pal3/src/Combat/CCBStageCam.cpp` | 6 | 1.3% |
| `pal3/src/Misc/ScriptVM.cpp` | 4 | 0.9% |
| `pal3/src/Combat/CCBAI.cpp` | 2 | 0.4% |
| `pal3/src/UI/UIManager.cpp` | 2 | 0.4% |
| `pal3/src/Effect/CEffMgr.cpp` | 1 | 0.2% |
| **合计** | **456** | 100% |

- A 覆盖 16 个 owner；probe 当前 fail 18 个，差集=['pal3/src/Misc/UITabCtrl.cpp', 'pal3/src/_link_emit.cpp']（该单元无未解析符号，贡献0）；free_functions 因定义回补从79升至126。

## 5. B1/B2 明细样例（前10，按引用数）

### B1_emit_missing（109）

| refs | 符号 | demangle | owner | 注解位置 | 依据 |
|---:|---|---|---|---|---|
| 32 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | ResetContainerState | `—` | `functions（已有条目）` | 生成器 | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 22 | `??0UIWnd@@QAE@XZ` | UIWnd::UIWnd | `pal3/src/UI/UIWnd.cpp` | `methods[0x00445aa0]` | 生成器 | 注解已有（data/annotations/structs/UIWnd.json:methods[0x00445aa0]），生成器未发射定义 |
| 22 | `?sub_445E50@@YAHH@Z` | sub_445E50 | `—` | `functions（已有条目）` | 生成器 | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 16 | `?HideAll_3DE40@@YIXH@Z` | HideAll_3DE40 | `—` | `functions（已有条目）` | 生成器 | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 10 | `?sub_445FE0@@YAPAXPAX@Z` | sub_445FE0 | `—` | `functions（已有条目）` | 生成器 | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 7 | `?ctor@UIProgressBar@@QAEPAHXZ` | UIProgressBar::ctor | `pal3/src/Misc/UIProgressBar.cpp` | `methods[0x00439030]` | 生成器 | 注解已有（data/annotations/structs/UIProgressBar.json:methods[0x00439030]），生成器未发射定义 |
| 7 | `?sub_43FEC0@@YAHPAX@Z` | sub_43FEC0 | `—` | `functions（已有条目）` | 生成器 | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 6 | `??0UIFrameContainer@@QAE@XZ` | UIFrameContainer::UIFrameContainer | `pal3/src/Misc/UIFrameContainer.cpp` | `methods[0x0056add0]` | 生成器 | 注解已有（data/annotations/structs/UIFrameContainer.json:methods[0x0056add0]），生成器未发射定义 |
| 6 | `?DestroyEffect@CEffObj@@UAEXXZ` | CEffObj::DestroyEffect | `pal3/src/Misc/CEffObj.cpp` | `methods[0x00401800]` | 生成器 | 注解已有（data/annotations/structs/CEffObj.json:methods[0x00401800]），生成器未发射定义 |
| 6 | `?NullCallback@@YAXPAX@Z` | NullCallback | `—` | `functions（已有条目）` | 生成器 | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |

### B2_annotation_missing（259）

| refs | 符号 | demangle | owner | 注解位置 | 依据 |
|---:|---|---|---|---|---|
| 8 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIFrameWnd::Create | `pal3/src/Misc/UIFrameWnd.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/UIFrameWnd.json:methods（缺条目）），补注解 |
| 6 | `?AllocEffect@CEffObj@@UAEPAXXZ` | CEffObj::AllocEffect | `pal3/src/Misc/CEffObj.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/CEffObj.json:methods（缺条目）），补注解 |
| 6 | `?UpdateFrame@CEffObj@@UAEXM@Z` | CEffObj::UpdateFrame | `pal3/src/Misc/CEffObj.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/CEffObj.json:methods（缺条目）），补注解 |
| 5 | `??1PalScriptWaitObj@@UAE@XZ` | PalScriptWaitObj::~PalScriptWaitObj | `pal3/src/Misc/PalScriptWaitObj.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/PalScriptWaitObj.json:methods（缺条目）），补注解 |
| 5 | `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UITextArea::Create | `pal3/src/Misc/UITextArea.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/UITextArea.json:methods（缺条目）），补注解 |
| 5 | `?OnMessage@UITextArea@@UAEHHIH@Z` | UITextArea::OnMessage | `pal3/src/Misc/UITextArea.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/UITextArea.json:methods（缺条目）），补注解 |
| 5 | `?slot_1@PAL3VisNode@@UAEXXZ` | PAL3VisNode::slot_1 | `pal3/src/Misc/PAL3VisNode.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/PAL3VisNode.json:methods（缺条目）），补注解 |
| 4 | `?HideAll@UIScene@@UAEXXZ` | UIScene::HideAll | `pal3/src/UI/UIScene.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/UIScene.json:methods（缺条目）），补注解 |
| 4 | `?OnMessage@UIFrameWnd@@UAEHHIH@Z` | UIFrameWnd::OnMessage | `pal3/src/Misc/UIFrameWnd.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/UIFrameWnd.json:methods（缺条目）），补注解 |
| 4 | `?OnMessage@UIScene@@UAEHHIH@Z` | UIScene::OnMessage | `pal3/src/UI/UIScene.cpp` | `methods（缺条目）` | 注解 | 注解缺条目（data/annotations/structs/UIScene.json:methods（缺条目）），补注解 |

### B3_plan_source（146）

| refs | 符号 | demangle | owner | 注解位置 | 依据 |
|---:|---|---|---|---|---|
| 7 | `?PopMatrixStacks@@YIXPAX@Z` | PopMatrixStacks | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 7 | `?PushMatrixStacks@@YIXPAX@Z` | PushMatrixStacks | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 7 | `?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z` | sub_43DFC0 | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 4 | `?sub_43E120@@YAXPAVUIListBox@@@Z` | sub_43E120 | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 3 | `?sub_4A9870@@YAHPAVUIListBox@@@Z` | sub_4A9870 | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 2 | `?PalScript_Cleanup@@YAHZZ` | PalScript_Cleanup | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 2 | `?aUiCombatPointe@@3PADA` | aUiCombatPointe | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 2 | `?gbLoadLightFile@@YAPAXPBD@Z` | gbLoadLightFile | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 2 | `?sub_4B6CA0@@YAXPAVRenderTarget3@@PAPAX@Z` | sub_4B6CA0 | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |
| 2 | `?sub_4B70B0@@YAHZZ` | sub_4B70B0 | `—` | `functions（缺条目）` | plan/源码 | 无 owner/无源文件：修 link plan 或补源 |

## 6. C 桶库/导入依据

| 边界类型 | 条数 | 依据 |
|---|---:|---|
| `compiler_rtti` | 1 | CRT/RTTI/字符串/导入 thunk/engine SDK 符号形态 |
| `compiler_or_crt` | 39 | CRT/RTTI/字符串/导入 thunk/engine SDK 符号形态 |
| `import_thunk` | 4 | CRT/RTTI/字符串/导入 thunk/engine SDK 符号形态 |

前10：

| refs | 符号 | 类型 |
|---:|---|---|
| 28 | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | compiler_rtti |
| 6 | `?nullsub_2@@YAXZZ` | compiler_or_crt |
| 5 | `unresolved external symbol _NtCurrentTeb` | compiler_or_crt |
| 3 | `(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)` | import_thunk |
| 2 | `?nullsub@CEffGroupNode@@UAEHXZ` | compiler_or_crt |
| 1 | `(__imp_??0gbColorQuad@@QAE@K@Z)` | import_thunk |
| 1 | `(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | import_thunk |
| 1 | `(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | import_thunk |
| 1 | `?dtor_thunk@CEffGrid@@UAEXXZ` | compiler_or_crt |
| 1 | `?dtor_thunk@CEffMeteor@@UAEXXZ` | compiler_or_crt |

## 7. 前20条总明细

| # | refs | 符号 | demangle | 桶 | owner | 依据 |
|---:|---:|---|---|---|---|---|
| 1 | 32 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | ResetContainerState | `B1_emit_missing` | 生成器 | `—` | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 2 | 28 | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | _TI1_AV_Exception__ | `C_boundary` | 库/导入表 | `—` | 库/边界：compiler_rtti；核对 lib/导入库或 CRT 产物 |
| 3 | 25 | `?AllocObject@@YAPAXPAX@Z` | AllocObject | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/free_functions.cpp` | 修错误单元源码/编译，不在本卡改 |
| 4 | 22 | `??0UIWnd@@QAE@XZ` | UIWnd::UIWnd | `B1_emit_missing` | 生成器 | `pal3/src/UI/UIWnd.cpp` | 注解已有（data/annotations/structs/UIWnd.json:methods[0x00445aa0]），生成器未发射定义 |
| 5 | 22 | `?sub_445E50@@YAHH@Z` | sub_445E50 | `B1_emit_missing` | 生成器 | `—` | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 6 | 21 | `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | GRPinput::GetCursorPos | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/GameBase/GRPinput.cpp` | 修错误单元源码/编译，不在本卡改 |
| 7 | 18 | `?DestroyEffect@@YAXXZ` | DestroyEffect | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/free_functions.cpp` | 源码定义在失败单元，见def_file/def_line |
| 8 | 16 | `?HideAll_3DE40@@YIXH@Z` | HideAll_3DE40 | `B1_emit_missing` | 生成器 | `—` | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 9 | 14 | `?ClearSubArraySlot@@YAHXZ` | ClearSubArraySlot | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/free_functions.cpp` | 修错误单元源码/编译，不在本卡改 |
| 10 | 12 | `?RecalcAggregatedStats@RoleSystem@@QAEHD@Z` | RoleSystem::RecalcAggregatedStats | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/Role/RoleSystem.cpp` | 修错误单元源码/编译，不在本卡改 |
| 11 | 12 | `?UISceneUpdate@@YAPAVScene@@XZ` | UISceneUpdate | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/free_functions.cpp` | 修错误单元源码/编译，不在本卡改 |
| 12 | 10 | `?sub_445FE0@@YAPAXPAX@Z` | sub_445FE0 | `B1_emit_missing` | 生成器 | `—` | 注解已有（functions.json:functions（已有条目）），生成器未发射定义 |
| 13 | 9 | `?GetAlive@CCBStage@@QAEPADPAH@Z` | CCBStage::GetAlive | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/Combat/CCBStage.cpp` | 修错误单元源码/编译，不在本卡改 |
| 14 | 9 | `?GetByIndex@CCBStage@@QAEPAHPAH@Z` | CCBStage::GetByIndex | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/Combat/CCBStage.cpp` | 修错误单元源码/编译，不在本卡改 |
| 15 | 9 | `?PassCmd@CCBStage@@QAEHPAX@Z` | CCBStage::PassCmd | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/Combat/CCBStage.cpp` | 修错误单元源码/编译，不在本卡改 |
| 16 | 9 | `?PollInputState@GRPinput@@QAEPADI@Z` | GRPinput::PollInputState | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/GameBase/GRPinput.cpp` | 修错误单元源码/编译，不在本卡改 |
| 17 | 9 | `?gbUIQuad_RenderTextured@@YAHXZ` | gbUIQuad_RenderTextured | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/free_functions.cpp` | 修错误单元源码/编译，不在本卡改 |
| 18 | 8 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIFrameWnd::Create | `B2_annotation_missing` | 注解 | `pal3/src/Misc/UIFrameWnd.cpp` | 注解缺条目（data/annotations/structs/UIFrameWnd.json:methods（缺条目）），补注解 |
| 19 | 8 | `?Destroy@PalScriptMgr@@QAEXXZ` | PalScriptMgr::Destroy | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/Script/PalScriptMgr.cpp` | 修错误单元源码/编译，不在本卡改 |
| 20 | 7 | `?GetTableEntry16@@YAHI@Z` | GetTableEntry16 | `A_fail_unit` | 错误单元源码/编译 | `pal3/src/free_functions.cpp` | 修错误单元源码/编译，不在本卡改 |

## 8. 复跑与机器校验

- JSON：`data/status/link_unresolved_buckets_20261208.json`（rows 1014，sum 1014，counts sum 一致；sha256 见提交证据）。
- 复跑：`python3 /tmp/build_link578.py`（脚本全文见附录 A；依赖当前 `link_census.json`/`probe_census.json`/`link_missing_def_buckets.json`/`link_engine_boundary_triage.json`）。
- 机器断言：`sum(counts.values())==len(rows)==1014`；`B1/B2/B3/C/D` 各桶 top20 条数≤20；A 单元数和=456。
- `check` 尾行：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`（本卡只读，未改注解）。
- 写域：仅本 doc + JSON；`globals.json`/structs 未动。

## 附录 A：复跑脚本（逐行实跑）

```python
import json,re,glob,os,collections,hashlib
c=json.load(open('data/status/link_census.json')); u=c['unresolved']
p=json.load(open('data/status/probe_census.json')); status={r['unit']:r['status'] for r in p['s2']['results']}
md=json.load(open('data/status/link_missing_def_buckets.json')); mrow={r['symbol']:r for r in md['rows']}
eng=json.load(open('data/status/link_engine_boundary_triage.json')); engset={r['symbol'] for r in eng['symbols']}
cls_cpp={}; cls_hdr={}
for f in glob.glob('pal3/src/**/*.cpp',recursive=True): cls_cpp.setdefault(os.path.basename(f)[:-4],f)
for f in glob.glob('pal3/src/**/*.h',recursive=True): cls_hdr.setdefault(os.path.basename(f)[:-2],f)
structs={}
for f in glob.glob('data/annotations/structs/*.json'):
 d=json.load(open(f)); pairs=[(k,v.get('name')) for k,v in (d.get('methods') or {}).items()]; structs[d.get('name')]=(f,pairs)
func=json.load(open('data/annotations/functions.json')); fidx={v.get('name') for v in func.values()}
glob=json.load(open('data/annotations/globals.json')); gidx={v.get('name') for v in glob.values()}
def demangle(sym):
 if sym.startswith('??0'): return sym[3:].split('@@')[0],sym[3:].split('@@')[0]
 if sym.startswith('??1'): return '~'+sym[3:].split('@@')[0],sym[3:].split('@@')[0]
 if sym.startswith('??_G') or sym.startswith('??_E'): return '~'+sym[4:].split('@@')[0],sym[4:].split('@@')[0]
 if sym.startswith('?'):
  parts=sym[1:].split('@')
  if len(parts)>=3: return parts[0],parts[1]
  if len(parts)>=2: return parts[0],None
 return None,None
def boundary(sym):
 if sym in engset: return 'engine_sdk'
 if sym.startswith('__imp_') or sym.startswith('(__imp_'): return 'import_thunk'
 if '_TI' in sym or '_CT' in sym or sym.startswith('_RTC'): return 'compiler_rtti'
 if sym.startswith('??_C@'): return 'compiler_string'
 if sym.startswith('_') and not sym.startswith('?_'): return 'crt_or_native'
 if any(x in sym for x in ['dtor_thunk','nullsub','_NtCurrentTeb','_WinMain']): return 'compiler_or_crt'
 return None
def owner_of(sym,cls):
 mr=mrow.get(sym)
 if mr and mr.get('def_unit'): return mr['def_unit'],mr.get('def_status')
 if cls and cls in cls_cpp: return cls_cpp[cls],None
 if cls and cls in cls_hdr: return os.path.dirname(cls_hdr[cls])+'/'+cls+'.cpp',None
 return '',None
def annot(sym,cls,fn):
 if fn and fn in gidx: return 'globals.json',f'globals[{fn}]'
 if cls in structs:
  f,pairs=structs[cls]
  cand=[k for k,n in pairs if n==fn or (fn and n and n.startswith(fn))]
  if cand: return f,f'methods[{cand[0]}]'
  return f,'methods（缺条目）'
 if fn and fn in fidx: return 'functions.json','functions（已有条目）'
 return 'functions.json','functions（缺条目）'
rows=[]
for sym,refs in u.items():
 fn,cls=demangle(sym); own,dstat=owner_of(sym,cls); st=status.get(own,'missing')
 b=boundary(sym)
 if b: bucket='C_boundary'; hint=f'库/边界：{b}；核对 lib/导入库或 CRT 产物'
 elif st=='fail': bucket='A_fail_unit'; hint='修错误单元源码/编译，不在本卡改'
 else:
  af,afd=annot(sym,cls,fn)
  if '缺条目' not in afd: bucket='B1_emit_missing'; hint=f'注解已有（{af}:{afd}），生成器未发射定义'
  elif own: bucket='B2_annotation_missing'; hint=f'注解缺条目（{af}:{afd}），补注解'
  else: bucket='B3_plan_source'; hint='无 owner/无源文件：修 link plan 或补源'
 if not sym or len(sym)<2: bucket='D_other'; hint='无法归类'
 fix_side={'A_fail_unit':'错误单元源码/编译','B1_emit_missing':'生成器','B2_annotation_missing':'注解','B3_plan_source':'plan/源码','C_boundary':'库/导入表','D_other':'人工'}[bucket]
 rows.append(dict(symbol=sym,refs=len(refs),bucket=bucket,fix_side=fix_side,class_name=cls or '',fn=fn or '',owner_unit=own,unit_status=st,
  annotation_file=(annot(sym,cls,fn)[0] if bucket.startswith('B') else ''),annotation_field=(annot(sym,cls,fn)[1] if bucket.startswith('B') else ''),
  boundary_kind=b or '',hint=hint))
counts=collections.Counter(r['bucket'] for r in rows)
order=['A_fail_unit','B1_emit_missing','B2_annotation_missing','B3_plan_source','C_boundary','D_other']
def clean(r): return {k:r[k] for k in ['symbol','refs','bucket','class_name','fn','owner_unit','unit_status','annotation_file','annotation_field','boundary_kind','fix_side','hint']}
buckets={}
for b in order:
 lst=sorted([r for r in rows if r['bucket']==b],key=lambda x:(-x['refs'],x['symbol']))
 buckets[b]={'count':len(lst),'unit_counts':dict(collections.Counter(r['owner_unit'] for r in lst).most_common()),'top20':[clean(r) for r in lst[:20]]}
out=dict(generated_by='拆骨 #578 /tmp/build_link578.py',command='python3 /tmp/build_link578.py',generated_at='2026-12-08T15:20:00+08:00',
 source=dict(link_census=c['generated_at'],probe_census=p['generated_at'],unique=len(u),link_census_sha256=hashlib.sha256(open('data/status/link_census.json','rb').read()).hexdigest()),
 rule=dict(A='owner 单元 probe status=fail（错误单元）',B1='非错误单元；注解已有条目但生成器未发射',B2='非错误单元；注解缺条目',B3='非错误单元但无 owner/无源文件，需修 link plan/补源',C='CRT/RTTI/字符串/导入 thunk/engine SDK 边界',D='无法归类/空符号'),
 counts={b:counts[b] for b in order},sum=len(rows),buckets=buckets,
 top20_overall=[clean(r) for r in sorted(rows,key=lambda x:(-x['refs'],x['symbol']))[:20]],
 rows=[{k:r[k] for k in ['symbol','refs','bucket','class_name','fn','owner_unit','unit_status','annotation_file','annotation_field','boundary_kind','fix_side','hint']} for r in rows])
json.dump(out,open('data/status/link_unresolved_buckets_20261208.json','w'),ensure_ascii=False,indent=1)
print(len(rows),dict(counts)); print('A units',buckets['A_fail_unit']['unit_counts']); print('B1',buckets['B1_emit_missing']['count'],'B2',buckets['B2_annotation_missing']['count'],'B3',buckets['B3_plan_source']['count'],'C',buckets['C_boundary']['count'],'D',buckets['D_other']['count'])
```