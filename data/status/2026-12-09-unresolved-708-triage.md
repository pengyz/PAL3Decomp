# unresolved 708 条四桶普查（只读，rev6）

- 快照：`data/status/link_census.json` `generated_at=2026-12-09T11:39:48`，`units_linked=224`，`unresolved` 唯一符号 **708**。
- `probe_census.json` `generated_at=2026-12-09T11:34:44`，S2 `229/231 ok / 11 fail_own`；失败单元 11 个（CCBStage、CCBStageCam、CCBSystem、GRPinput、MainPropUI、ScriptVM、UIBigMap、PalScriptMgr、StateUI、UIManager、free_functions）。
- 四桶合计：**19 + 20 + 604 + 65 = 708**。
- 本卡只读：未跑 codegen/probe，未改 `pal3/src`、注解或生成物；唯一写入本文件。

## 1 判定规则（可复核）

| 桶 | 判据 | 证据 |
|---|---|---|
| 真外部 | 名字是 CRT/异常/RTTI/系统 API/Bink/Reg/D3DX 等外部符号，或 link_census 的 `unresolved external symbol <C API>` 诊断串；无游戏类 owner | `_TI`/`_CT`/`__imp_`/`_Bink`/`_Reg` 前缀；`pdb_export` 无游戏类归属 |
| 判据错 | 符号是 pipeline 生成的伪名字（`_import_`/`_adjustor_`/`_purevi_`/`_nearby_`/`dtor_thunk`）或 `lib_overrides` 覆盖项；不是应发射的游戏函数 | 这些名字没有源码定义、没有 decomp 真实体；`??1gbLightObj` 在 `link_census.lib_overrides` |
| 游戏真缺 | 符号能归到游戏类（注解/PDB/decomp/function_identity），或能在 `pal3/src` 找到调用点；link 侧无定义 | 表内 VA 来自 PDB/decomp/functions/globals，类来自注解/PDB/identity；**另加 `def_in_fail_unit` 列区分“已有定义但单元编译失败”** |
| 无法定位 | 自由函数/数据符号：无类、无 VA/decomp/PDB 映射、`pal3/src` 无调用点；无法判断 owner | 仅符号名与引用 obj，无其他索引命中 |

> 边界（rev6）：**“游戏真缺” ≠ “未发射”**。604 条里 167 条在失败单元中已有函数体（`def_in_fail_unit`），0 条在 ok 单元已有体；它们缺的是“单元能编译/定义能被链接”，不是“写函数”。候选人口必须排除这 167 条。

## 2 四桶总计

| 桶 | 数量 | 占比 |
|---|---:|---:|
| 真外部 | 19 | 2.7% |
| 判据错 | 20 | 2.8% |
| 游戏真缺 | 604 | 85.3% |
| 无法定位 | 65 | 9.2% |
| **合计** | **708** | **100%** |

- **B1 无定义 = 434**；**B2 有定义 = 167**（失败单元167 / ok单元0，附录B）；**B3 签名不符 = 3**（附录C，不进候选）；B1+B2+B3=604。
- B2 的处方是“修编译单元/让它能链接”，不是“补函数”；**B2 不进本批发射清单**，归 #609 轨道。
- dtor 自检（rev6）：`??1CEffectSystem`→0x4c5d50、`??1CScreenModeNode`→0x53d3d0、`??1GRPinput`→0x402bd0、`??1RenderTargetNode`→VA—（无dtor条目）；前两者无cpp dtor体、GRPinput体在:573但虚性不符、RenderTarget回B1。
- 238 条“有 VA”的构成：无定义 **68** / 失败单元有定义 **167** / ok 单元有定义 **0**。候选只取前者。

## 3.1 真外部（19 条，前 20）

| # | 符号 | 类 | VA | 来源判断 | refs |
|---|---|---|---|---|---|
| 1 | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | — | — | 外部 API/CRT | 30 |
| 2 | `unresolved external symbol _NtCurrentTeb` | — | — | 外部 API/CRT | 6 |
| 3 | `unresolved external symbol __imp__RegCloseKey@4` | — | — | 外部 API/CRT | 2 |
| 4 | `unresolved external symbol __imp__RegOpenKeyExA@20` | — | — | 外部 API/CRT | 2 |
| 5 | `unresolved external symbol _BinkClose` | — | — | 外部 API/CRT | 1 |
| 6 | `unresolved external symbol _BinkCopyToBuffer` | — | — | 外部 API/CRT | 1 |
| 7 | `unresolved external symbol _BinkDoFrame` | — | — | 外部 API/CRT | 1 |
| 8 | `unresolved external symbol _BinkNextFrame` | — | — | 外部 API/CRT | 1 |
| 9 | `unresolved external symbol _BinkOpen` | — | — | 外部 API/CRT | 1 |
| 10 | `unresolved external symbol _BinkOpenDirectSound` | — | — | 外部 API/CRT | 1 |
| 11 | `unresolved external symbol _BinkOpenMiles` | — | — | 外部 API/CRT | 1 |
| 12 | `unresolved external symbol _BinkSetSoundSystem` | — | — | 外部 API/CRT | 1 |
| 13 | `unresolved external symbol _BinkSetVolume` | — | — | 外部 API/CRT | 1 |
| 14 | `unresolved external symbol _BinkWait` | — | — | 外部 API/CRT | 1 |
| 15 | `unresolved external symbol _D3DXVec3Normalize@8` | — | — | 外部 API/CRT | 1 |
| 16 | `unresolved external symbol _WinMain@16` | — | — | 外部 API/CRT | 1 |
| 17 | `unresolved external symbol __imp__RegCreateKeyExA@36` | — | — | 外部 API/CRT | 1 |
| 18 | `unresolved external symbol __imp__RegQueryValueExA@24` | — | — | 外部 API/CRT | 1 |
| 19 | `unresolved external symbol __imp__RegSetValueExA@24` | — | — | 外部 API/CRT | 1 |

## 3.2 判据错（20 条，前 20）

| # | 符号 | 类 | VA | 来源判断 | refs |
|---|---|---|---|---|---|
| 1 | `?_purevi_1@PAL3VisNode@@UAEXXZ` | PAL3VisNode | — | pipeline 伪符号 | 5 |
| 2 | `?_import_2@PAL3VisNode@@UAEXXZ` | PAL3VisNode | — | pipeline 伪符号 | 3 |
| 3 | `?_import_6@PAL3VisNode@@UAEXXZ` | PAL3VisNode | — | pipeline 伪符号 | 3 |
| 4 | `?dtor_thunk@RoleAtt@@UAEXXZ` | RoleAtt | — | pipeline 伪符号 | 3 |
| 5 | `?_adjustor_17@CEffQuad@@UAEXXZ` | CEffQuad | — | pipeline 伪符号 | 1 |
| 6 | `?_adjustor_c@CEffBink@@UAEXPAX@Z` | CEffBink | — | pipeline 伪符号 | 1 |
| 7 | `?_adjustor_c@CEffCallBack@@UAEXPAX@Z` | CEffCallBack | — | pipeline 伪符号 | 1 |
| 8 | `?_import_2@RenderTargetNode@@UAEXXZ` | RenderTargetNode | — | pipeline 伪符号 | 1 |
| 9 | `?_import_2@ScreenEffectNode@@UAEXXZ` | ScreenEffectNode | — | pipeline 伪符号 | 1 |
| 10 | `?_import_2@UI3DModelNode@@UAEXXZ` | UI3DModelNode | — | pipeline 伪符号 | 1 |
| 11 | `?_import_6@ScreenEffectNode@@UAEXXZ` | ScreenEffectNode | — | pipeline 伪符号 | 1 |
| 12 | `?_import_6@UI3DModelNode@@UAEXXZ` | UI3DModelNode | — | pipeline 伪符号 | 1 |
| 13 | `?_nearby_41cbc0@CameraCtrl@@QAEXXZ` | CameraCtrl | — | pipeline 伪符号 | 1 |
| 14 | `?_nearby_452570@UITitle_BBTY@@QAEXXZ` | UITitle_BBTY | — | pipeline 伪符号 | 1 |
| 15 | `?_purevi_0@RenderTarget3@@UAEXXZ` | RenderTarget3 | — | pipeline 伪符号 | 1 |
| 16 | `?_purevi_0@TextureLib@@UAEXXZ` | TextureLib | — | pipeline 伪符号 | 1 |
| 17 | `?_purevi_1@Role@@UAEXXZ` | Role | — | pipeline 伪符号 | 1 |
| 18 | `?dtor_thunk@CEffGrid@@UAEXXZ` | CEffGrid | — | pipeline 伪符号 | 1 |
| 19 | `?dtor_thunk@CEffMeteor@@UAEXXZ` | CEffMeteor | — | pipeline 伪符号 | 1 |
| 20 | `?dtor_thunk@CEffShock@@UAEXXZ` | CEffShock | — | pipeline 伪符号 | 1 |

## 3.3 游戏真缺（604 条，前 20）

| # | 符号 | 类 | VA | 来源判断 | refs | 现有定义 |
|---|---|---|---|---|---|---|
| 1 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | UIFrameContainer | 0x004422e0 | function_identity 类归属 | 34 | — |
| 2 | `??0UIWnd@@QAE@XZ` | UIWnd | 0x004D4A28 | PDB 函数表 | 23 | — |
| 3 | `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | GRPinput | 0x004022e0 | decomp 反编译索引 | 22 | fail: pal3/src/GameBase/GRPinput.cpp:130 |
| 4 | `?DestroyEffect@@YAXXZ` | — | — | pal3/src 调用点 | 20 | — |
| 5 | `?HideAll_3DE40@@YIXH@Z` | UIListBox | 0x0043de40 | function_identity 类归属 | 16 | — |
| 6 | `?DestroyEffect@CEffObj@@UAEXXZ` | CEffObj | — | 无 | 13 | — |
| 7 | `?sub_445FE0@@YAPAXPAX@Z` | — | 0x00445fe0 | decomp 反编译索引 | 11 | — |
| 8 | `?PollInputState@GRPinput@@QAEPADI@Z` | GRPinput | 0x00403000 | decomp 反编译索引 | 9 | fail: pal3/src/GameBase/GRPinput.cpp:775 |
| 9 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIFrameWnd | — | 无 | 8 | — |
| 10 | `?NullCallback@@YAXPAX@Z` | CCBSystem | 0x00408bd0 | function_identity 类归属 | 8 | — |
| 11 | `?nullsub_2@@YAXZZ` | — | — | pal3/src 调用点 | 8 | — |
| 12 | `?PopMatrixStacks@@YIXPAX@Z` | — | — | pal3/src 调用点 | 7 | — |
| 13 | `?ProcessKeyboard@CCBSystem@@QAEXH@Z` | CCBSystem | 0x0041c710 | decomp 反编译索引 | 7 | fail: pal3/src/Combat/CCBSystem.cpp:62 |
| 14 | `?PushMatrixStacks@@YIXPAX@Z` | — | — | pal3/src 调用点 | 7 | — |
| 15 | `?ctor@UIProgressBar@@QAEPAHXZ` | UIProgressBar | 0x00452580 | functions.json | 7 | — |
| 16 | `??0UIFrameContainer@@QAE@XZ` | UIFrameContainer | — | 无 | 6 | — |
| 17 | `?AllocEffect@CEffObj@@UAEPAXXZ` | CEffObj | 0x004c9610 | functions.json | 6 | — |
| 18 | `?UpdateFrame@CEffObj@@UAEXM@Z` | CEffObj | — | 无 | 6 | — |
| 19 | `??1PalScriptWaitObj@@UAE@XZ` | PalScriptWaitObj | 0x0044DEF0 | PDB 函数表 | 5 | — |
| 20 | `?BBB0@UIFrameWnd@@QAEXXZ` | UIFrameWnd | 0x0043bbb0 | decomp 反编译索引 | 5 | — |

## 3.4 无法定位（65 条，前 20）

| # | 符号 | 类 | VA | 来源判断 | refs |
|---|---|---|---|---|---|
| 1 | `(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)` | — | — | 无 | 5 |
| 2 | `?PalScript_Cleanup@@YAHZZ` | — | — | 无 | 2 |
| 3 | `?aDatascriptCbca@@3PADA` | — | — | 无 | 2 |
| 4 | `?aUiCombatPointe@@3PADA` | — | — | 无 | 2 |
| 5 | `(__imp_??0gbColorQuad@@QAE@K@Z)` | — | — | 无 | 1 |
| 6 | `(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | — | — | 无 | 1 |
| 7 | `(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | — | — | 无 | 1 |
| 8 | `?aCbscene@@3PADA` | — | — | 无 | 1 |
| 9 | `?aMiss@@3PADA` | — | — | 无 | 1 |
| 10 | `?aStore@@3PADA` | — | — | 无 | 1 |
| 11 | `?aUiCombatContro@@3PADA` | — | — | 无 | 1 |
| 12 | `?aUiCombatContro_0_0@@3PADA` | — | — | 无 | 1 |
| 13 | `?aUiCombatContro_1_0@@3PADA` | — | — | 无 | 1 |
| 14 | `?aUiCombatContro_2_0@@3PADA` | — | — | 无 | 1 |
| 15 | `?aUiCombatContro_33@@3PADA` | — | — | 无 | 1 |
| 16 | `?aUiCombatContro_3_0@@3PADA` | — | — | 无 | 1 |
| 17 | `?aUiCombatContro_4_0@@3PADA` | — | — | 无 | 1 |
| 18 | `?aUiCombatContro_5_0@@3PADA` | — | — | 无 | 1 |
| 19 | `?aUiCombatContro_6_0@@3PADA` | — | — | 无 | 1 |
| 20 | `?aUiCombatContro_7_0@@3PADA` | — | — | 无 | 1 |

## 4 下一批真发射候选（已排除失败单元已有定义）

- 候选人口：`游戏真缺` 且 `有 VA` 且 `无定义` = **68** 条；原239条有VA候选里1条无VA、167条B2、3条B3。
- **机检准入**：对68条候选按“沿签名扫到首个 `{`（遇 `;` 截止，dtor 用 `~Cls`）”重扫，**0 命中**；附录C 3条为签名不符体，不进入候选。
- 排序：引用 obj 数降序；前 30 条如下。`refs` 是 link_census 引用该符号的 obj 数，不是调用次数。

| # | 符号 | 类 | VA | 来源判断 | refs |
|---|---|---|---|---|---|
| 1 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | UIFrameContainer | 0x004422e0 | function_identity 类归属 | 34 |
| 2 | `??0UIWnd@@QAE@XZ` | UIWnd | 0x004D4A28 | PDB 函数表 | 23 |
| 3 | `?HideAll_3DE40@@YIXH@Z` | UIListBox | 0x0043de40 | function_identity 类归属 | 16 |
| 4 | `?sub_445FE0@@YAPAXPAX@Z` | — | 0x00445fe0 | decomp 反编译索引 | 11 |
| 5 | `?NullCallback@@YAXPAX@Z` | CCBSystem | 0x00408bd0 | function_identity 类归属 | 8 |
| 6 | `?ctor@UIProgressBar@@QAEPAHXZ` | UIProgressBar | 0x00452580 | functions.json | 7 |
| 7 | `?AllocEffect@CEffObj@@UAEPAXXZ` | CEffObj | 0x004c9610 | functions.json | 6 |
| 8 | `??1PalScriptWaitObj@@UAE@XZ` | PalScriptWaitObj | 0x0044DEF0 | PDB 函数表 | 5 |
| 9 | `?BBB0@UIFrameWnd@@QAEXXZ` | UIFrameWnd | 0x0043bbb0 | decomp 反编译索引 | 5 |
| 10 | `?Update@UIScene@@UAEHH@Z` | UIScene | 0x0051dfd0 | functions.json | 4 |
| 11 | `??0UIButton@@QAE@XZ` | UIButton | 0x004B74C4 | PDB 函数表 | 3 |
| 12 | `?ctor@UIScene@@QAEPAHXZ` | UIScene | 0x00452580 | functions.json | 3 |
| 13 | `??0UISceneMap@@QAE@XZ` | UISceneMap | 0x004ED894 | PDB 函数表 | 2 |
| 14 | `??1CScreenModeNode@@UAE@XZ` | CScreenModeNode | 0x0053d3d0 | decomp 反编译索引 | 2 |
| 15 | `?UIPushButton_SetParam@@YAHH@Z` | — | 0x0043a0e0 | functions.json | 2 |
| 16 | `?Update@CEffgbParticle@@UAEHH@Z` | CEffgbParticle | 0x0051dfd0 | functions.json | 2 |
| 17 | `?ctor@CCBResultWindow@@QAEXXZ` | CCBResultWindow | 0x00452580 | functions.json | 2 |
| 18 | `?g_apSceneScriptPtrs@@3VPtrArray@@A` | — | 0x00d8c328 | globals.json | 2 |
| 19 | `?sub_5044C0@@YAHPAVCCCTData@@H@Z` | — | 0x005044c0 | decomp 反编译索引 | 2 |
| 20 | `??0EquipUI@@QAE@XZ` | EquipUI | 0x00507824 | PDB 函数表 | 1 |
| 21 | `??0JusticeBookUI@@QAE@XZ` | JusticeBookUI | 0x005407B4 | PDB 函数表 | 1 |
| 22 | `??0UICoverFrm@@QAE@XZ` | UICoverFrm | 0x004DD004 | PDB 函数表 | 1 |
| 23 | `??0UILoadingFrm@@QAE@XZ` | UILoadingFrm | 0x004E99D4 | PDB 函数表 | 1 |
| 24 | `??0UISceneFrm@@QAE@XZ` | UISceneFrm | 0x004ED514 | PDB 函数表 | 1 |
| 25 | `??0UITitle_ArcSave@@QAE@XZ` | UITitle_ArcSave | 0x004F0644 | PDB 函数表 | 1 |
| 26 | `??1CEffectSystem@@UAE@XZ` | CEffectSystem | 0x004c5d50 | decomp 反编译索引 | 1 |
| 27 | `?CheckUIVisible@@YA_NH@Z` | — | 0x0042c1c0 | functions.json | 1 |
| 28 | `?Destroy@SkillUI@@UAEHXZ` | SkillUI | 0x004c6290 | functions.json | 1 |
| 29 | `?GetEditBoxText@@YAPADPAUHWND__@@@Z` | Average | 0x004e5410 | function_identity 类归属 | 1 |
| 30 | `?HandleDllEntryRoleSystem@@YGHHHH@Z` | — | 0x005329be | functions.json | 1 |

## 5 结论与建议

- **候选人口从 239 降到 68**：这 68 条才是“link 缺游戏实体且当前无源码体”；前 30 中 `ResetContainerState`（0x4422E0，34 refs）、`UIWnd::UIWnd`（0x4D4A28，23）、`HideAll_3DE40`（0x43DE40，16）证据最稳。
- 166 条“失败单元已有定义”应并入 #605/#606 的“修 fail 单元”轨道，不能当“补定义”发射；尤其 GRPinput 23、CCBSystem 40、StateUI 23、free_functions 19、CCBStageCam 16 已整族有体。
- 4 条 ok 单元已有定义（`LogMessage`、`CScreenModeNode::~`、`CEffectSystem::~`、`RenderTargetNode::~`）仍需单独解释：可能是重复定义/别名/生成器遮蔽，建议另开链接判据卡，不混入本轮候选。
- 20 条 `判据错` 不应进入发射队列；应回生成器/链接判据侧处理（`_import_`/`_adjustor_`/`_purevi_`/`_nearby_`/`dtor_thunk` 不生成声明，或按目标真实体归并）。
- 65 条 `无法定位` 建议先补 owner 映射（globals/PDB），再决定是否发射；本轮不把它们算进候选人口。

## 6 已知 VA/注解名不符（下一张真发射卡注意）

| 符号 | 当前VA | 实际目标 | 处理 |
|---|---|---|---|
| `?HideAll_3DE40@@YIXH@Z` | 0x0043de40 | 27 张表共享的 ICF 体 | 不要按 VA 发射；先定 owner |
| `?NullCallback@@YAXPAX@Z` | 0x00408bd0 | 约117槽共享空桩 | 不要当独立函数发射 |
| `?Method_EDD0@@...` | 0x0053edd0 | gbBinkVideo::GetPrevIndex | 按真实体归类 |
| `?GetEditBoxText@@...` | 0x004e5410 | Setsize | 按真实体归类 |
| `?VecEntry_Write@@...` | 0x00539700 | Actor::GetAnimDataBuffer | 按真实体归类 |

## 附录 A：708 条全量分桶

| 符号 | 桶 | VA | 类 |
|---|---|---|---|
| `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | 真外部 | — | — |
| `unresolved external symbol _BinkClose` | 真外部 | — | — |
| `unresolved external symbol _BinkCopyToBuffer` | 真外部 | — | — |
| `unresolved external symbol _BinkDoFrame` | 真外部 | — | — |
| `unresolved external symbol _BinkNextFrame` | 真外部 | — | — |
| `unresolved external symbol _BinkOpen` | 真外部 | — | — |
| `unresolved external symbol _BinkOpenDirectSound` | 真外部 | — | — |
| `unresolved external symbol _BinkOpenMiles` | 真外部 | — | — |
| `unresolved external symbol _BinkSetSoundSystem` | 真外部 | — | — |
| `unresolved external symbol _BinkSetVolume` | 真外部 | — | — |
| `unresolved external symbol _BinkWait` | 真外部 | — | — |
| `unresolved external symbol _D3DXVec3Normalize@8` | 真外部 | — | — |
| `unresolved external symbol _NtCurrentTeb` | 真外部 | — | — |
| `unresolved external symbol _WinMain@16` | 真外部 | — | — |
| `unresolved external symbol __imp__RegCloseKey@4` | 真外部 | — | — |
| `unresolved external symbol __imp__RegCreateKeyExA@36` | 真外部 | — | — |
| `unresolved external symbol __imp__RegOpenKeyExA@20` | 真外部 | — | — |
| `unresolved external symbol __imp__RegQueryValueExA@24` | 真外部 | — | — |
| `unresolved external symbol __imp__RegSetValueExA@24` | 真外部 | — | — |
| `?_adjustor_17@CEffQuad@@UAEXXZ` | 判据错 | — | CEffQuad |
| `?_adjustor_c@CEffBink@@UAEXPAX@Z` | 判据错 | — | CEffBink |
| `?_adjustor_c@CEffCallBack@@UAEXPAX@Z` | 判据错 | — | CEffCallBack |
| `?_import_2@PAL3VisNode@@UAEXXZ` | 判据错 | — | PAL3VisNode |
| `?_import_2@RenderTargetNode@@UAEXXZ` | 判据错 | — | RenderTargetNode |
| `?_import_2@ScreenEffectNode@@UAEXXZ` | 判据错 | — | ScreenEffectNode |
| `?_import_2@UI3DModelNode@@UAEXXZ` | 判据错 | — | UI3DModelNode |
| `?_import_6@PAL3VisNode@@UAEXXZ` | 判据错 | — | PAL3VisNode |
| `?_import_6@ScreenEffectNode@@UAEXXZ` | 判据错 | — | ScreenEffectNode |
| `?_import_6@UI3DModelNode@@UAEXXZ` | 判据错 | — | UI3DModelNode |
| `?_nearby_41cbc0@CameraCtrl@@QAEXXZ` | 判据错 | — | CameraCtrl |
| `?_nearby_452570@UITitle_BBTY@@QAEXXZ` | 判据错 | — | UITitle_BBTY |
| `?_purevi_0@RenderTarget3@@UAEXXZ` | 判据错 | — | RenderTarget3 |
| `?_purevi_0@TextureLib@@UAEXXZ` | 判据错 | — | TextureLib |
| `?_purevi_1@PAL3VisNode@@UAEXXZ` | 判据错 | — | PAL3VisNode |
| `?_purevi_1@Role@@UAEXXZ` | 判据错 | — | Role |
| `?dtor_thunk@CEffGrid@@UAEXXZ` | 判据错 | — | CEffGrid |
| `?dtor_thunk@CEffMeteor@@UAEXXZ` | 判据错 | — | CEffMeteor |
| `?dtor_thunk@CEffShock@@UAEXXZ` | 判据错 | — | CEffShock |
| `?dtor_thunk@RoleAtt@@UAEXXZ` | 判据错 | — | RoleAtt |
| `??0CCBStage@@QAE@XZ` | 游戏真缺 | 0x0051d710 | CCBStage |
| `??0CCBStageCam@@QAE@XZ` | 游戏真缺 | 0x00504e70 | CCBStageCam |
| `??0CCBSystem@@QAE@XZ` | 游戏真缺 | 0x006B9367 | CCBSystem |
| `??0CCBUICtrl@@QAE@XZ` | 游戏真缺 | — | CCBUICtrl |
| `??0EquipUI@@QAE@XZ` | 游戏真缺 | 0x00507824 | EquipUI |
| `??0GRPinput@@QAE@XZ` | 游戏真缺 | 0x0041D007 | GRPinput |
| `??0GameObject@@QAE@XZ` | 游戏真缺 | — | GameObject |
| `??0JusticeBookUI@@QAE@XZ` | 游戏真缺 | 0x005407B4 | JusticeBookUI |
| `??0MainPropUI@@QAE@XZ` | 游戏真缺 | 0x00572A24 | MainPropUI |
| `??0StateUI@@QAE@XZ` | 游戏真缺 | 0x005864B4 | StateUI |
| `??0UIButton@@QAE@XZ` | 游戏真缺 | 0x004B74C4 | UIButton |
| `??0UICoverFrm@@QAE@XZ` | 游戏真缺 | 0x004DD004 | UICoverFrm |
| `??0UIFrameContainer@@QAE@XZ` | 游戏真缺 | — | UIFrameContainer |
| `??0UILoadingFrm@@QAE@XZ` | 游戏真缺 | 0x004E99D4 | UILoadingFrm |
| `??0UISceneFrm@@QAE@XZ` | 游戏真缺 | 0x004ED514 | UISceneFrm |
| `??0UISceneMap@@QAE@XZ` | 游戏真缺 | 0x004ED894 | UISceneMap |
| `??0UITitle_ArcSave@@QAE@XZ` | 游戏真缺 | 0x004F0644 | UITitle_ArcSave |
| `??0UIWnd@@QAE@XZ` | 游戏真缺 | 0x004D4A28 | UIWnd |
| `??1CEffectSystem@@UAE@XZ` | 游戏真缺 | 0x004c5d50 | CEffectSystem |
| `??1CScreenModeNode@@UAE@XZ` | 游戏真缺 | 0x0053d3d0 | CScreenModeNode |
| `??1GRPinput@@UAE@XZ` | 游戏真缺 | 0x00402bd0 | GRPinput |
| `??1PalScriptWaitObj@@UAE@XZ` | 游戏真缺 | 0x0044DEF0 | PalScriptWaitObj |
| `??1RenderTarget3@@UAE@XZ` | 游戏真缺 | — | RenderTarget3 |
| `??1RenderTargetNode@@UAE@XZ` | 游戏真缺 | — | RenderTargetNode |
| `??1scScriptInstance@@UAE@XZ` | 游戏真缺 | — | scScriptInstance |
| `?AcquireMouse@GRPinput@@QAEPAV1@XZ` | 游戏真缺 | 0x00403370 | GRPinput |
| `?ActVecUninitCopy2@@YAPAHHPAH0PAPAD@Z` | 游戏真缺 | 0x0053b2d0 | — |
| `?ActVecUninitFill@@YAPAPADHHHPAPAD@Z` | 游戏真缺 | 0x0053b4d0 | — |
| `?AddCurCamToEditor@CCBStageCam@@QAEDHH@Z` | 游戏真缺 | 0x005051e0 | CCBStageCam |
| `?AllocEffect@CEffObj@@UAEPAXXZ` | 游戏真缺 | 0x004c9610 | CEffObj |
| `?ApplyShake@CCBStageCam@@QAEJPAUHWND__@@@Z` | 游戏真缺 | 0x004e7060 | CCBStageCam |
| `?Attach@CEffExplosive@@UAEHH@Z` | 游戏真缺 | — | CEffExplosive |
| `?Attach@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?AttachSelf@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?AttachSelf_5420FC@CScreenModeNode@@UAEXXZ` | 游戏真缺 | — | CScreenModeNode |
| `?Attach_542120@CScreenModeNode@@UAEXXZ` | 游戏真缺 | — | CScreenModeNode |
| `?BBB0@UIFrameWnd@@QAEXXZ` | 游戏真缺 | 0x0043bbb0 | UIFrameWnd |
| `?BeginMultiPassRender@CEffCallBack@@UAEXD@Z` | 游戏真缺 | — | CEffCallBack |
| `?BuildFullTransform@PalScriptMgr@@QAEXPAUgbMatrix4@@PAUgbVec3D@@@Z` | 游戏真缺 | 0x00429f90 | PalScriptMgr |
| `?CastProtect@CCBSystem@@QAEDHHM@Z` | 游戏真缺 | 0x00504d60 | CCBSystem |
| `?CategorizeRoles@StateUI@@QAEHXZ` | 游戏真缺 | 0x0047f450 | StateUI |
| `?CheckUIVisible@@YA_NH@Z` | 游戏真缺 | 0x0042c1c0 | — |
| `?ClampViewAngle@CCBStageCam@@QAEDXZ` | 游戏真缺 | 0x004e75e0 | CCBStageCam |
| `?ClearAllPointers@CCBSystem@@QAEHXZ` | 游戏真缺 | 0x004dc1c0 | CCBSystem |
| `?ClearTurnSlot@CCBStage@@QAEHH@Z` | 游戏真缺 | 0x00504420 | CCBStage |
| `?CloseCommandDialog@CCBUICtrl@@QAEHXZ` | 游戏真缺 | — | CCBUICtrl |
| `?CombatUpdate@CCBSystem@@QAEHN@Z` | 游戏真缺 | 0x00513060 | CCBSystem |
| `?Compute@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?Create@CCBFiveNimbusWindow@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | CCBFiveNimbusWindow |
| `?Create@CCBPanelSlot@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | CCBPanelSlot |
| `?Create@CCBParabolaWindow@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | CCBParabolaWindow |
| `?Create@CCBStageCam@@QAE_NXZ` | 游戏真缺 | 0x00695ABF | CCBStageCam |
| `?Create@CCBUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | CCBUI |
| `?Create@CCBUICtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | CCBUICtrl |
| `?Create@CCBUIPanel@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | CCBUIPanel |
| `?Create@CEffCallBack@@UAEDPAVtagEffObjType@@@Z` | 游戏真缺 | — | CEffCallBack |
| `?Create@CEffSParticle@@UAEDPAVtagEffObjType@@@Z` | 游戏真缺 | — | CEffSParticle |
| `?Create@EquipUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | EquipUI |
| `?Create@GRPinput@@QAEHPAPAUHINSTANCE__@@HH@Z` | 游戏真缺 | 0x004020e0 | GRPinput |
| `?Create@JusticeBookUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | JusticeBookUI |
| `?Create@LineupUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | LineupUI |
| `?Create@MainEquipUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | MainEquipUI |
| `?Create@PalScript@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | PalScript |
| `?Create@PropUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | PropUI |
| `?Create@RoleAtt@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | RoleAtt |
| `?Create@RoleCameraCtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | RoleCameraCtrl |
| `?Create@SaleUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | SaleUI |
| `?Create@SceneObj@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | SceneObj |
| `?Create@SkillUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | SkillUI |
| `?Create@SwordUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | SwordUI |
| `?Create@TaskBookUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | TaskBookUI |
| `?Create@UI3DCtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UI3DCtrl |
| `?Create@UIAnimateCtrlEX@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIAnimateCtrlEX |
| `?Create@UICoverFrm@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UICoverFrm |
| `?Create@UIEmote@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIEmote |
| `?Create@UIFrameContainer@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIFrameContainer |
| `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIFrameWnd |
| `?Create@UIGameFrm@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIGameFrm |
| `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIListBox |
| `?Create@UILoadingFrm@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UILoadingFrm |
| `?Create@UIProgressBar@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIProgressBar |
| `?Create@UIPushButton@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIPushButton |
| `?Create@UIRoleDialog@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIRoleDialog |
| `?Create@UIRoleSelectDialog@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIRoleSelectDialog |
| `?Create@UIScene@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIScene |
| `?Create@UISceneFrm@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UISceneFrm |
| `?Create@UISceneMap@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UISceneMap |
| `?Create@UIScenePanel@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UIScenePanel |
| `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UITextArea |
| `?Create@UITitle@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UITitle |
| `?Create@UITitle_ArcSave@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UITitle_ArcSave |
| `?Create@UITitle_BBTY@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UITitle_BBTY |
| `?Create@UITitle_JDHY@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | UITitle_JDHY |
| `?Create@gbBinkVideo@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | gbBinkVideo |
| `?Create@scScriptInstance@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 游戏真缺 | — | scScriptInstance |
| `?CreatePreviewScene@StateUI@@QAEXPAVRoleStatePanel@@@Z` | 游戏真缺 | 0x00483650 | StateUI |
| `?CreateProtectedObj@CCBSystem@@QAEHHHHHPBX@Z` | 游戏真缺 | 0x00515b20 | CCBSystem |
| `?CreateRoleStateObj@CCBSystem@@QAEDPAPAVCCBRoleState@@@Z` | 游戏真缺 | 0x00515ac0 | CCBSystem |
| `?CreateTask@CEffSParticle@@UAEPADD@Z` | 游戏真缺 | — | CEffSParticle |
| `?CreateUIObj@CCBSystem@@QAEHPAPAVCCBUI@@PBDI@Z` | 游戏真缺 | 0x005159a0 | CCBSystem |
| `?DelEditorCam@CCBStageCam@@QAEXH@Z` | 游戏真缺 | 0x006958E8 | CCBStageCam |
| `?Destroy@SkillUI@@UAEHXZ` | 游戏真缺 | 0x004c6290 | SkillUI |
| `?DestroyEffect@@YAXXZ` | 游戏真缺 | — | — |
| `?DestroyEffect@CEffObj@@UAEXXZ` | 游戏真缺 | — | CEffObj |
| `?DestroyFrames@UIBigMap@@QAEXXZ` | 游戏真缺 | 0x0052c8a0 | UIBigMap |
| `?DispatchSlotMethod@StateUI@@QAEHHI@Z` | 游戏真缺 | 0x00484e10 | StateUI |
| `?DisplayCaption@StateUI@@QAEXH@Z` | 游戏真缺 | 0x0049a360 | StateUI |
| `?Draw@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?EnableShadow@PAL3VisNode@@UAEXH@Z` | 游戏真缺 | — | PAL3VisNode |
| `?EnableShadow@RenderTargetNode@@UAEXH@Z` | 游戏真缺 | — | RenderTargetNode |
| `?EnableShadow@ScreenEffectNode@@UAEXH@Z` | 游戏真缺 | — | ScreenEffectNode |
| `?EnableShadow@ScreenEffectRingNode@@UAEXH@Z` | 游戏真缺 | — | ScreenEffectRingNode |
| `?EnableShadow@UI3DModelNode@@UAEXH@Z` | 游戏真缺 | — | UI3DModelNode |
| `?EnableShadow@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?ExecuteBlock@ScriptVM@@QAEXXZ` | 游戏真缺 | 0x00424c20 | ScriptVM |
| `?ExecuteOpcode@ScriptVM@@QAEHPAXEHH@Z` | 游戏真缺 | 0x0042c950 | ScriptVM |
| `?ExecuteScriptByID@PalScriptMgr@@QAEPAV1@XZ` | 游戏真缺 | 0x0042bf90 | PalScriptMgr |
| `?FileSysInit@@YAHZZ` | 游戏真缺 | 0x00401c70 | — |
| `?FindChild@StateUI@@QAEPAVUIWnd@@H@Z` | 游戏真缺 | 0x004a2f90 | StateUI |
| `?FindFreeThread@CCBSystem@@QAEHHHHHHHHHH@Z` | 游戏真缺 | 0x004dc650 | CCBSystem |
| `?FindThreadByID@CCBSystem@@QAEHH@Z` | 游戏真缺 | 0x004fca40 | CCBSystem |
| `?ForwardToBigMap@StateUI@@QAEHD@Z` | 游戏真缺 | 0x004945e0 | StateUI |
| `?ForwardToCallee@CEffAction@@UAEHXZ` | 游戏真缺 | — | CEffAction |
| `?ForwardToCallee@CEffBink@@UAEHXZ` | 游戏真缺 | — | CEffBink |
| `?ForwardToCallee@CEffCallBack@@UAEHXZ` | 游戏真缺 | — | CEffCallBack |
| `?ForwardToCallee@CEffCylinder@@UAEHXZ` | 游戏真缺 | — | CEffCylinder |
| `?ForwardToCallee@CEffExplosive@@UAEHXZ` | 游戏真缺 | — | CEffExplosive |
| `?ForwardToCallee@CEffGrid@@UAEHXZ` | 游戏真缺 | — | CEffGrid |
| `?ForwardToCallee@CEffMeteor@@UAEHXZ` | 游戏真缺 | — | CEffMeteor |
| `?ForwardToCallee@CEffModel@@UAEHXZ` | 游戏真缺 | — | CEffModel |
| `?ForwardToCallee@CEffQuad@@UAEHXZ` | 游戏真缺 | — | CEffQuad |
| `?ForwardToCallee@CEffShock@@UAEHXZ` | 游戏真缺 | — | CEffShock |
| `?ForwardToCallee@CEffgbParticle@@UAEHXZ` | 游戏真缺 | — | CEffgbParticle |
| `?GetAABBox@PAL3VisNode@@UAEHID@Z` | 游戏真缺 | — | PAL3VisNode |
| `?GetAABBox@RenderTargetNode@@UAEHID@Z` | 游戏真缺 | — | RenderTargetNode |
| `?GetAABBox@ScreenEffectNode@@UAEHID@Z` | 游戏真缺 | — | ScreenEffectNode |
| `?GetAABBox@ScreenEffectRingNode@@UAEHID@Z` | 游戏真缺 | — | ScreenEffectRingNode |
| `?GetAABBox@UI3DModelNode@@UAEHID@Z` | 游戏真缺 | — | UI3DModelNode |
| `?GetAABBox@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?GetBoundSphere@PAL3VisNode@@UAEXXZ` | 游戏真缺 | — | PAL3VisNode |
| `?GetBoundSphere@RenderTargetNode@@UAEXXZ` | 游戏真缺 | — | RenderTargetNode |
| `?GetBoundSphere@ScreenEffectNode@@UAEXXZ` | 游戏真缺 | — | ScreenEffectNode |
| `?GetBoundSphere@UI3DModelNode@@UAEXXZ` | 游戏真缺 | — | UI3DModelNode |
| `?GetBoundSphere@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?GetBoundSphere_5420b4@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?GetBoundSphere_54210E@CScreenModeNode@@UAEXXZ` | 游戏真缺 | — | CScreenModeNode |
| `?GetBoundSphere_54210e@ScreenEffectRingNode@@UAEXXZ` | 游戏真缺 | — | ScreenEffectRingNode |
| `?GetChildCount@UIBigMap@@QAEHHH@Z` | 游戏真缺 | 0x00491c30 | UIBigMap |
| `?GetChildPtr@StateUI@@QAEPAVUIWnd@@H@Z` | 游戏真缺 | 0x004a2bd0 | StateUI |
| `?GetCmdData@CCBSystem@@QAEPADH@Z` | 游戏真缺 | 0x004db750 | CCBSystem |
| `?GetCmdPtr@CCBSystem@@QAEPADH@Z` | 游戏真缺 | 0x004db710 | CCBSystem |
| `?GetCmdString@CCBSystem@@QAEPADH@Z` | 游戏真缺 | 0x004db8b0 | CCBSystem |
| `?GetCmdValue@CCBSystem@@QAEHH@Z` | 游戏真缺 | 0x004db700 | CCBSystem |
| `?GetCurrentState@CCBStage@@QAEDXZ` | 游戏真缺 | 0x0050b330 | CCBStage |
| `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | 游戏真缺 | 0x004022e0 | GRPinput |
| `?GetData@CCBStageCam@@QAEDXZ` | 游戏真缺 | 0x00504e60 | CCBStageCam |
| `?GetEditBoxText@@YAPADPAUHWND__@@@Z` | 游戏真缺 | 0x004e5410 | Average |
| `?GetEditorObjDescription@CEffAction@@UAEPBDH@Z` | 游戏真缺 | — | CEffAction |
| `?GetEditorObjDescription@CEffBink@@UAEPBDH@Z` | 游戏真缺 | — | CEffBink |
| `?GetEditorObjDescription@CEffCallBack@@UAEPBDH@Z` | 游戏真缺 | — | CEffCallBack |
| `?GetEditorObjDescription@CEffModel@@UAEPBDH@Z` | 游戏真缺 | — | CEffModel |
| `?GetEditorObjDescription@CEffQuad@@UAEPBDH@Z` | 游戏真缺 | — | CEffQuad |
| `?GetEditorObjDescription@CEffSParticle@@UAEPBDH@Z` | 游戏真缺 | — | CEffSParticle |
| `?GetEditorObjDescription@CEffgbParticle@@UAEPBDH@Z` | 游戏真缺 | — | CEffgbParticle |
| `?GetEffect@CEffAction@@UAEXM@Z` | 游戏真缺 | — | CEffAction |
| `?GetEffect@CEffBink@@UAEXM@Z` | 游戏真缺 | — | CEffBink |
| `?GetEffect@CEffCallBack@@UAEXM@Z` | 游戏真缺 | — | CEffCallBack |
| `?GetEffectOnPoint@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?GetJoystickFreePos@GRPinput@@QAEHHH@Z` | 游戏真缺 | 0x00403180 | GRPinput |
| `?GetKeyState@GRPinput@@QAEFG@Z` | 游戏真缺 | 0x004022c0 | GRPinput |
| `?GetMousePos@GRPinput@@QAEXPAX0@Z` | 游戏真缺 | 0x004022f0 | GRPinput |
| `?GetMouseSensitivity@GRPinput@@QAEHH@Z` | 游戏真缺 | 0x00402fa0 | GRPinput |
| `?GetObjectByID@ScriptVM@@SAHH@Z` | 游戏真缺 | 0x004366c0 | ScriptVM |
| `?GetRenderFlag@CCBSystem@@QAEHH@Z` | 游戏真缺 | 0x00513330 | CCBSystem |
| `?GetRolePosition@ScriptVM@@QAEHE@Z` | 游戏真缺 | 0x0042d670 | ScriptVM |
| `?GetRotAngle@CCBStage@@QAEHXZ` | 游戏真缺 | 0x00509410 | CCBStage |
| `?GetSameThreadNum@CCBSystem@@QAEHH@Z` | 游戏真缺 | 0x00514870 | CCBSystem |
| `?GetSaveDataManager@@YAPAXXZ` | 游戏真缺 | 0x005394f0 | — |
| `?GetScriptState@PalScriptMgr@@QAEDXZ` | 游戏真缺 | 0x0042af80 | PalScriptMgr |
| `?GetState@GRPinput@@QAEHXZ` | 游戏真缺 | 0x004031d0 | GRPinput |
| `?GetString@ScriptVM@@QAEPADXZ` | 游戏真缺 | 0x0042fb60 | ScriptVM |
| `?GetThreadBase@CCBSystem@@QAEPADXZ` | 游戏真缺 | 0x004c6170 | CCBSystem |
| `?GetThreadIndex@CCBSystem@@QAEHI@Z` | 游戏真缺 | 0x00514d60 | CCBSystem |
| `?GetTurnSlotData@CCBStage@@QAE_NH@Z` | 游戏真缺 | 0x00504440 | CCBStage |
| `?GetType@PalScriptWaitObj@@UAEXXZ` | 游戏真缺 | — | PalScriptWaitObj |
| `?GetType@UIEmote@@UAEXXZ` | 游戏真缺 | — | UIEmote |
| `?GetType@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?HandleDeviceInput@GRPinput@@QAEHHHH@Z` | 游戏真缺 | 0x004021e0 | GRPinput |
| `?HandleDllEntryRoleSystem@@YGHHHH@Z` | 游戏真缺 | 0x005329be | — |
| `?HandleDllEntryUITitle@@YGHHHH@Z` | 游戏真缺 | 0x0047e536 | — |
| `?HandleInput@CCBSystem@@QAEXXZ` | 游戏真缺 | 0x006B9EED | CCBSystem |
| `?HandleMagicCommand@CCBSystem@@QAEDH@Z` | 游戏真缺 | 0x004f70a0 | CCBSystem |
| `?HasTurnChanged@CCBStage@@QAE_NPAM@Z` | 游戏真缺 | 0x00504460 | CCBStage |
| `?HideAll@CCBResultWindow@@UAEXXZ` | 游戏真缺 | — | CCBResultWindow |
| `?HideAll@CCBRoleState@@UAEXXZ` | 游戏真缺 | — | CCBRoleState |
| `?HideAll@EquipUI@@UAEXXZ` | 游戏真缺 | — | EquipUI |
| `?HideAll@JusticeBookUI@@UAEXXZ` | 游戏真缺 | — | JusticeBookUI |
| `?HideAll@LineupUI@@UAEXXZ` | 游戏真缺 | — | LineupUI |
| `?HideAll@MainEquipUI@@UAEXXZ` | 游戏真缺 | — | MainEquipUI |
| `?HideAll@PropUI@@UAEXXZ` | 游戏真缺 | — | PropUI |
| `?HideAll@RenderTarget@@UAEXXZ` | 游戏真缺 | — | RenderTarget |
| `?HideAll@RoleCameraCtrl@@UAEXXZ` | 游戏真缺 | — | RoleCameraCtrl |
| `?HideAll@SaleUI@@UAEXXZ` | 游戏真缺 | — | SaleUI |
| `?HideAll@SceneObj@@UAEXXZ` | 游戏真缺 | — | SceneObj |
| `?HideAll@SwordUI@@UAEXXZ` | 游戏真缺 | — | SwordUI |
| `?HideAll@TaskBookUI@@UAEXXZ` | 游戏真缺 | — | TaskBookUI |
| `?HideAll@UIAnimateCtrlEX@@UAEXXZ` | 游戏真缺 | — | UIAnimateCtrlEX |
| `?HideAll@UICoverFrm@@UAEXXZ` | 游戏真缺 | — | UICoverFrm |
| `?HideAll@UIEmote@@UAEXXZ` | 游戏真缺 | — | UIEmote |
| `?HideAll@UIFrameContainer@@UAEXXZ` | 游戏真缺 | — | UIFrameContainer |
| `?HideAll@UIFrameWnd@@UAEXXZ` | 游戏真缺 | — | UIFrameWnd |
| `?HideAll@UIListBox@@UAEXXZ` | 游戏真缺 | — | UIListBox |
| `?HideAll@UILoadingFrm@@UAEXXZ` | 游戏真缺 | — | UILoadingFrm |
| `?HideAll@UIRoleSelectDialog@@UAEXXZ` | 游戏真缺 | — | UIRoleSelectDialog |
| `?HideAll@UIScene@@UAEXXZ` | 游戏真缺 | — | UIScene |
| `?HideAll@UITitle@@UAEXXZ` | 游戏真缺 | — | UITitle |
| `?HideAll@UITitle_BBTY@@UAEXXZ` | 游戏真缺 | — | UITitle_BBTY |
| `?HideAll@UITitle_JDHY@@UAEXXZ` | 游戏真缺 | — | UITitle_JDHY |
| `?HideAll@UITitle_YXXX@@UAEXXZ` | 游戏真缺 | — | UITitle_YXXX |
| `?HideAll@gbBinkVideo@@UAEXXZ` | 游戏真缺 | — | gbBinkVideo |
| `?HideAll@scScriptInstance@@UAEXXZ` | 游戏真缺 | — | scScriptInstance |
| `?HideAll_3DE40@@YIXH@Z` | 游戏真缺 | 0x0043de40 | UIListBox |
| `?IfAnyScriptRunning@PalScriptMgr@@QAE_NH@Z` | 游戏真缺 | 0x004322a0 | PalScriptMgr |
| `?InitChildPanels@RenderTarget@@QAEHXZ` | 游戏真缺 | — | RenderTarget |
| `?InitEffClass@CEffMgr@@QAEHXZ` | 游戏真缺 | — | CEffMgr |
| `?InitResultWindow@CCBSystem@@QAEXXZ` | 游戏真缺 | 0x00462340 | CCBSystem |
| `?InitRound@CCBStage@@QAEHHHHH@Z` | 游戏真缺 | 0x004dfaa0 | CCBStage |
| `?InitSceOpcodeTable@@YAHXZ` | 游戏真缺 | 0x004329b0 | — |
| `?InitUI@UIBigMap@@QAEHHH@Z` | 游戏真缺 | 0x004528f0 | UIBigMap |
| `?InitUIQuadManagerSingleton@@YAXXZ` | 游戏真缺 | 0x00541630 | — |
| `?Initialize_06A0@@YAXPAD@Z` | 游戏真缺 | 0x005306a0 | — |
| `?Initialize_8190@@YA_NPADKZZ` | 游戏真缺 | 0x00528190 | — |
| `?InterpolateAngle@CCBStageCam@@QAEJPAUHWND__@@@Z` | 游戏真缺 | 0x004e9950 | CCBStageCam |
| `?IsAnimDone@PalScriptProgressTimer@@UAEHXZ` | 游戏真缺 | — | PalScriptProgressTimer |
| `?IsCmdEmpty@CCBSystem@@QAE_NH@Z` | 游戏真缺 | 0x004db6e0 | CCBSystem |
| `?IsCmdReady@CCBSystem@@QAE_NH@Z` | 游戏真缺 | 0x004db6c0 | CCBSystem |
| `?IsGrabedBy@CCBStage@@QAE_NXZ` | 游戏真缺 | 0x0050a210 | CCBStage |
| `?IsMagicSlotMsg@CCBSystem@@QAE_NH@Z` | 游戏真缺 | 0x004f7050 | CCBSystem |
| `?IsRoleWaitForFlee@CCBSystem@@QAE_NH@Z` | 游戏真缺 | 0x006C0B8D | CCBSystem |
| `?IsStateFlagSet@CCBStage@@QAEHXZ` | 游戏真缺 | 0x00459f80 | CCBStage |
| `?LayoutBinkVideo@UIBigMap@@QAEHHH@Z` | 游戏真缺 | 0x00451360 | UIBigMap |
| `?LerpToTarget@CCBStageCam@@QAEDXZ` | 游戏真缺 | 0x004e7b50 | CCBStageCam |
| `?LoadEditorCam@CCBStageCam@@QAEXHHPBX@Z` | 游戏真缺 | 0x005050d0 | CCBStageCam |
| `?LoadGameSwitches@@YAPADXZ` | 游戏真缺 | 0x00437f40 | — |
| `?LoadResource@@YAHPAD@Z` | 游戏真缺 | 0x004339f0 | — |
| `?LoadScene@@YAXPAD0D@Z` | 游戏真缺 | 0x00422950 | — |
| `?LoadShadowTexture@UIManager@@QAEPAXXZ` | 游戏真缺 | 0x0041f5e0 | UIManager |
| `?LogMessage@@YAPAU_iobuf@@PADZZ` | 游戏真缺 | 0x0053d030 | — |
| `?Method_4D70B0@@YA_NPAX@Z` | 游戏真缺 | 0x004d70b0 | — |
| `?Method_B560@@YA_NHH@Z` | 游戏真缺 | 0x004ab560 | — |
| `?Method_CC20@@YGDPAPAH@Z` | 游戏真缺 | 0x0051cc20 | — |
| `?Method_EDD0@@YGHH@Z` | 游戏真缺 | 0x0053edd0 | gbBinkVideo |
| `?MiniGame3Update@@YGHM@Z` | 游戏真缺 | 0x005353a0 | — |
| `?NPCAnimUpdate@@YAHM@Z` | 游戏真缺 | 0x004105b0 | — |
| `?NullCallback@@YAXPAX@Z` | 游戏真缺 | 0x00408bd0 | CCBSystem |
| `?OnMessage@CCBPanelSlot@@UAEHHIH@Z` | 游戏真缺 | — | CCBPanelSlot |
| `?OnMessage@CCBRoleState@@UAEHHIH@Z` | 游戏真缺 | — | CCBRoleState |
| `?OnMessage@PalScript@@UAEHHIH@Z` | 游戏真缺 | — | PalScript |
| `?OnMessage@UIEmote@@UAEHHIH@Z` | 游戏真缺 | — | UIEmote |
| `?OnMessage@UIGameFrm@@UAEHHIH@Z` | 游戏真缺 | — | UIGameFrm |
| `?OnMessage@UIScene@@UAEHHIH@Z` | 游戏真缺 | — | UIScene |
| `?OnMessage@scScriptInstance@@UAEHHIH@Z` | 游戏真缺 | — | scScriptInstance |
| `?OnTest@CEffAction@@UAEDXZ` | 游戏真缺 | — | CEffAction |
| `?OnTest@CEffBink@@UAEDXZ` | 游戏真缺 | — | CEffBink |
| `?OnTest@CEffCylinder@@UAEDXZ` | 游戏真缺 | — | CEffCylinder |
| `?OnTest@CEffExplosive@@UAEDXZ` | 游戏真缺 | — | CEffExplosive |
| `?OnTest@CEffGrid@@UAEDXZ` | 游戏真缺 | — | CEffGrid |
| `?OnTest@CEffMeteor@@UAEDXZ` | 游戏真缺 | — | CEffMeteor |
| `?OnTest@CEffModel@@UAEDXZ` | 游戏真缺 | — | CEffModel |
| `?OnTest@CEffQuad@@UAEDXZ` | 游戏真缺 | — | CEffQuad |
| `?OnTest@CEffSParticle@@UAEDXZ` | 游戏真缺 | — | CEffSParticle |
| `?OnTest@CEffShock@@UAEDXZ` | 游戏真缺 | — | CEffShock |
| `?OnTest@CEffgbParticle@@UAEDXZ` | 游戏真缺 | — | CEffgbParticle |
| `?OpenSceneScript@ScriptVM@@QAEPAVgbVFileSystem@@XZ` | 游戏真缺 | 0x0042c730 | ScriptVM |
| `?PAL3_LoadUICursor@@YIXH@Z` | 游戏真缺 | 0x005414a0 | — |
| `?PartySetupDialogProc@@YAHPAUHWND__@@IIJ@Z` | 游戏真缺 | 0x004e5800 | — |
| `?PassCmdToThread@CCBSystem@@QAE_NHPAVtagCmdData@@@Z` | 游戏真缺 | 0x00515200 | CCBSystem |
| `?PassCmdViaThread@CCBSystem@@QAE_NHH@Z` | 游戏真缺 | 0x00515760 | CCBSystem |
| `?PauseAllStreams@@YAXPAXE@Z` | 游戏真缺 | 0x00456e20 | — |
| `?PlaySoundA@CCBStage@@QAEXPADH@Z` | 游戏真缺 | — | CCBStage |
| `?PollInputState@GRPinput@@QAEPADI@Z` | 游戏真缺 | 0x00403000 | GRPinput |
| `?PopMatrixStacks@@YIXPAX@Z` | 游戏真缺 | — | — |
| `?PopScript@PalScriptMgr@@QAEXXZ` | 游戏真缺 | 0x0042fcc0 | PalScriptMgr |
| `?PopulateCameraListView@CCBStageCam@@QAEHXZ` | 游戏真缺 | 0x004e7350 | CCBStageCam |
| `?ProcAI@CCBSystem@@QAEXM@Z` | 游戏真缺 | 0x00513600 | CCBSystem |
| `?ProcCatchED@CCBStage@@QAEIXZ` | 游戏真缺 | 0x0050b360 | CCBStage |
| `?ProcFlee@CCBSystem@@QAEDD@Z` | 游戏真缺 | 0x00513420 | CCBSystem |
| `?ProcFling@CCBSystem@@QAEDXZ` | 游戏真缺 | 0x00512ba0 | CCBSystem |
| `?ProcMagicWait@CCBSystem@@QAEDID@Z` | 游戏真缺 | 0x00512f40 | CCBSystem |
| `?ProcMessage@CCBSystem@@QAEDH@Z` | 游戏真缺 | 0x005136d0 | CCBSystem |
| `?ProcNormalAttack@CCBSystem@@QAEDXZ` | 游戏真缺 | 0x005125e0 | CCBSystem |
| `?ProcProtect@CCBSystem@@QAEIXZ` | 游戏真缺 | 0x005136a0 | CCBSystem |
| `?ProcessButtonHold@GRPinput@@QAEXM@Z` | 游戏真缺 | 0x0046aea0 | GRPinput |
| `?ProcessChildItem@UIBigMap@@QAEHHPAH@Z` | 游戏真缺 | 0x004929e0 | UIBigMap |
| `?ProcessKeyboard@CCBSystem@@QAEXH@Z` | 游戏真缺 | 0x0041c710 | CCBSystem |
| `?ProcessMouseInput@GRPinput@@QAEXM@Z` | 游戏真缺 | 0x0046f480 | GRPinput |
| `?ProcessRoleLoading@PalScriptMgr@@QAEXXZ` | 游戏真缺 | 0x0042b350 | PalScriptMgr |
| `?ProcessSlotResults@CCBSystem@@QAEXH@Z` | 游戏真缺 | 0x00462280 | CCBSystem |
| `?PushMatrixStacks@@YIXPAX@Z` | 游戏真缺 | — | — |
| `?RainUpdate@WeatherEffectNode@@UAEXM@Z` | 游戏真缺 | — | WeatherEffectNode |
| `?ReadStageCamConfig@@YADXZ` | 游戏真缺 | 0x00504f40 | — |
| `?ReleaseResource@StateUI@@QAEHXZ` | 游戏真缺 | 0x0047f410 | StateUI |
| `?Render@CCBControlWindow@@UAEXXZ` | 游戏真缺 | — | CCBControlWindow |
| `?Render@CCBFiveNimbusWindow@@UAEXXZ` | 游戏真缺 | — | CCBFiveNimbusWindow |
| `?Render@CCBItemWindow@@UAEXXZ` | 游戏真缺 | — | CCBItemWindow |
| `?Render@CCBLineupWindow@@UAEXXZ` | 游戏真缺 | 0x006D63A8 | CCBLineupWindow |
| `?Render@CCBRoleState@@UAEXXZ` | 游戏真缺 | — | CCBRoleState |
| `?Render@CCBSkillWindow@@UAEXXZ` | 游戏真缺 | — | CCBSkillWindow |
| `?Render@CCBUI@@UAEXXZ` | 游戏真缺 | 0x006CEC78 | CCBUI |
| `?Render@CCBUICtrl@@UAEXXZ` | 游戏真缺 | — | CCBUICtrl |
| `?Render@PropUI@@UAEXXZ` | 游戏真缺 | — | PropUI |
| `?Render@RoleCameraCtrl@@UAEXXZ` | 游戏真缺 | — | RoleCameraCtrl |
| `?Render@SaleUI@@UAEXXZ` | 游戏真缺 | — | SaleUI |
| `?Render@TaskBookUI@@UAEXXZ` | 游戏真缺 | 0x005AED9B | TaskBookUI |
| `?Render@UILoadingFrm@@UAEXXZ` | 游戏真缺 | 0x004E9BDD | UILoadingFrm |
| `?Render@UIManager@@QAEXXZ` | 游戏真缺 | 0x0041f370 | UIManager |
| `?Render@UITitle_BBTY@@UAEXXZ` | 游戏真缺 | 0x004F200B | UITitle_BBTY |
| `?Render@UITitle_YXXX@@UAEXXZ` | 游戏真缺 | 0x005001F9 | UITitle_YXXX |
| `?Render@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?Render@gbBinkVideo@@UAEXXZ` | 游戏真缺 | — | gbBinkVideo |
| `?Render@scScriptInstance@@UAEXXZ` | 游戏真缺 | — | scScriptInstance |
| `?RenderCheck@CCBSystem@@QAEDXZ` | 游戏真缺 | 0x00513120 | CCBSystem |
| `?RenderRole@UIBigMap@@QAEXPAVgbMatrixStack@@H@Z` | 游戏真缺 | 0x00424570 | UIBigMap |
| `?RenderShadowVolume@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?RenderShadowVolume_542102@CScreenModeNode@@UAEXXZ` | 游戏真缺 | — | CScreenModeNode |
| `?RenderShadowVolume_542102@ScreenEffectRingNode@@UAEXXZ` | 游戏真缺 | — | ScreenEffectRingNode |
| `?Reset@GRPinput@@QAEXXZ` | 游戏真缺 | 0x00402220 | GRPinput |
| `?Reset@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?ResetAllData@CCBStage@@QAEHXZ` | 游戏真缺 | 0x00504e30 | CCBStage |
| `?ResetContainerState@@YAXPAVUIWnd@@@Z` | 游戏真缺 | 0x004422e0 | UIFrameContainer |
| `?ResetState@CEffSParticle@@UAEXHHHH@Z` | 游戏真缺 | — | CEffSParticle |
| `?ResetTurnSystem@CCBStage@@QAEHXZ` | 游戏真缺 | 0x005040d0 | CCBStage |
| `?Reset_542114@CScreenModeNode@@UAEXXZ` | 游戏真缺 | — | CScreenModeNode |
| `?Reset_542114@RenderTargetNode@@UAEXXZ` | 游戏真缺 | — | RenderTargetNode |
| `?Reset_542114@ScreenEffectRingNode@@UAEXXZ` | 游戏真缺 | — | ScreenEffectRingNode |
| `?RunCommand@PalScriptMgr@@QAEXH@Z` | 游戏真缺 | 0x0042c440 | PalScriptMgr |
| `?SaveData@StateUI@@QAEHXZ` | 游戏真缺 | 0x004b2470 | StateUI |
| `?SaveEditorCam@CCBStageCam@@QAEXHHH@Z` | 游戏真缺 | 0x00505180 | CCBStageCam |
| `?SelectBigMapTab2@StateUI@@QAEHD@Z` | 游戏真缺 | 0x00494600 | StateUI |
| `?SelectSubTab1@StateUI@@QAEHE@Z` | 游戏真缺 | 0x0048a310 | StateUI |
| `?SelectSubTab2@StateUI@@QAEHE@Z` | 游戏真缺 | 0x0048a330 | StateUI |
| `?SelectTab1@StateUI@@QAEHE@Z` | 游戏真缺 | 0x00484e90 | StateUI |
| `?SelectTab2@StateUI@@QAEHE@Z` | 游戏真缺 | 0x00484eb0 | StateUI |
| `?SelectXJTMTab1@StateUI@@QAEHE@Z` | 游戏真缺 | 0x0049e860 | StateUI |
| `?SelectXJTMTab2@StateUI@@QAEHE@Z` | 游戏真缺 | 0x0049e880 | StateUI |
| `?SetBigMapState@PalScriptMgr@@QAEDD@Z` | 游戏真缺 | 0x0042fb40 | PalScriptMgr |
| `?SetBlendWeight@CCBStageCam@@QAEJPAUHWND__@@@Z` | 游戏真缺 | 0x004e9890 | CCBStageCam |
| `?SetBounds@UIBigMap@@QAEHHHH@Z` | 游戏真缺 | 0x0052e0f0 | UIBigMap |
| `?SetCameraTransition@CCBSystem@@QAEHHHHHHHH@Z` | 游戏真缺 | 0x0041c9a0 | CCBSystem |
| `?SetCmdParam@CCBSystem@@QAEHHH@Z` | 游戏真缺 | 0x004db920 | CCBSystem |
| `?SetElementVisible@UIBigMap@@QAEXU_iobuf@@0@Z` | 游戏真缺 | 0x00539810 | UIBigMap |
| `?SetEntryVisible@UIBigMap@@QAEHHE@Z` | 游戏真缺 | 0x00492e10 | UIBigMap |
| `?SetJoystickAbs@GRPinput@@QAEXXZ` | 游戏真缺 | 0x0041D409 | GRPinput |
| `?SetJoystickPos@GRPinput@@QAEXPBDH@Z` | 游戏真缺 | 0x00402c40 | GRPinput |
| `?SetMode@GRPinput@@QAEHH@Z` | 游戏真缺 | 0x004022b0 | GRPinput |
| `?SetMouseAbs@GRPinput@@QAEXHHH@Z` | 游戏真缺 | 0x00402a90 | GRPinput |
| `?SetMouseLimits@GRPinput@@QAEXHHHH@Z` | 游戏真缺 | 0x00402270 | GRPinput |
| `?SetMousePos@GRPinput@@QAEPAV1@XZ` | 游戏真缺 | 0x00402ba0 | GRPinput |
| `?SetMouseSensitivity@GRPinput@@QAEXXZ` | 游戏真缺 | 0x00402d20 | GRPinput |
| `?SetRenderFlag@CCBSystem@@QAEHD@Z` | 游戏真缺 | 0x00513390 | CCBSystem |
| `?SetScrollRange@UIBigMap@@QAEHHH@Z` | 游戏真缺 | 0x00441240 | UIBigMap |
| `?SetSelectedTab@StateUI@@QAEHE@Z` | 游戏真缺 | 0x00484e70 | StateUI |
| `?SetSelectedTab@UIBigMap@@QAEHE@Z` | 游戏真缺 | 0x004945c0 | UIBigMap |
| `?SetTargetRotation@RoleSystem@@QAEXPAUgbVec3D@@@Z` | 游戏真缺 | — | RoleSystem |
| `?SetThreadFlag@CCBSystem@@QAEHD@Z` | 游戏真缺 | 0x004db8e0 | CCBSystem |
| `?SetViewParams@UIBigMap@@QAEHHH@Z` | 游戏真缺 | 0x004431e0 | UIBigMap |
| `?ShowClipped@CCBControlWindow@@UAEXH@Z` | 游戏真缺 | — | CCBControlWindow |
| `?ShowClipped@CCBFiveNimbusWindow@@UAEXH@Z` | 游戏真缺 | — | CCBFiveNimbusWindow |
| `?ShowClipped@CCBItemWindow@@UAEXH@Z` | 游戏真缺 | — | CCBItemWindow |
| `?ShowClipped@CCBPanelSlot@@UAEXH@Z` | 游戏真缺 | — | CCBPanelSlot |
| `?ShowClipped@CCBResultWindow@@UAEXH@Z` | 游戏真缺 | — | CCBResultWindow |
| `?ShowClipped@CCBRoleState@@UAEXH@Z` | 游戏真缺 | — | CCBRoleState |
| `?ShowClipped@CCBSkillWindow@@UAEXH@Z` | 游戏真缺 | — | CCBSkillWindow |
| `?ShowClipped@CCBUI@@UAEXH@Z` | 游戏真缺 | — | CCBUI |
| `?ShowClipped@CCBUICtrl@@UAEXH@Z` | 游戏真缺 | — | CCBUICtrl |
| `?ShowClipped@CCBUIPanel@@UAEXH@Z` | 游戏真缺 | — | CCBUIPanel |
| `?ShowClipped@EquipUI@@UAEXH@Z` | 游戏真缺 | — | EquipUI |
| `?ShowClipped@JusticeBookUI@@UAEXH@Z` | 游戏真缺 | — | JusticeBookUI |
| `?ShowClipped@LineupUI@@UAEXH@Z` | 游戏真缺 | — | LineupUI |
| `?ShowClipped@MainEquipUI@@UAEXH@Z` | 游戏真缺 | — | MainEquipUI |
| `?ShowClipped@PalScript@@UAEXH@Z` | 游戏真缺 | — | PalScript |
| `?ShowClipped@PropUI@@UAEXH@Z` | 游戏真缺 | — | PropUI |
| `?ShowClipped@RenderTarget@@UAEXH@Z` | 游戏真缺 | — | RenderTarget |
| `?ShowClipped@RoleStatePanel@@UAEXH@Z` | 游戏真缺 | — | RoleStatePanel |
| `?ShowClipped@SaleUI@@UAEXH@Z` | 游戏真缺 | — | SaleUI |
| `?ShowClipped@SceneObj@@UAEXH@Z` | 游戏真缺 | — | SceneObj |
| `?ShowClipped@SkillUI@@UAEXH@Z` | 游戏真缺 | — | SkillUI |
| `?ShowClipped@SwordUI@@UAEXH@Z` | 游戏真缺 | — | SwordUI |
| `?ShowClipped@TaskBookUI@@UAEXH@Z` | 游戏真缺 | — | TaskBookUI |
| `?ShowClipped@UI3DCtrl@@UAEXH@Z` | 游戏真缺 | — | UI3DCtrl |
| `?ShowClipped@UIAnimateCtrlEX@@UAEXH@Z` | 游戏真缺 | — | UIAnimateCtrlEX |
| `?ShowClipped@UIButton@@UAEXH@Z` | 游戏真缺 | — | UIButton |
| `?ShowClipped@UICoverFrm@@UAEXH@Z` | 游戏真缺 | — | UICoverFrm |
| `?ShowClipped@UIEmote@@UAEXH@Z` | 游戏真缺 | — | UIEmote |
| `?ShowClipped@UIFrameContainer@@UAEXH@Z` | 游戏真缺 | — | UIFrameContainer |
| `?ShowClipped@UIFrameWnd@@UAEXH@Z` | 游戏真缺 | — | UIFrameWnd |
| `?ShowClipped@UIGameFrm@@UAEXH@Z` | 游戏真缺 | — | UIGameFrm |
| `?ShowClipped@UIListBox@@UAEXH@Z` | 游戏真缺 | — | UIListBox |
| `?ShowClipped@UILoadingFrm@@UAEXH@Z` | 游戏真缺 | — | UILoadingFrm |
| `?ShowClipped@UIMap@@UAEXH@Z` | 游戏真缺 | — | UIMap |
| `?ShowClipped@UIProgressBar@@UAEXH@Z` | 游戏真缺 | — | UIProgressBar |
| `?ShowClipped@UIPushButton@@UAEXH@Z` | 游戏真缺 | — | UIPushButton |
| `?ShowClipped@UIRoleDialog@@UAEXH@Z` | 游戏真缺 | — | UIRoleDialog |
| `?ShowClipped@UIRoleSelectDialog@@UAEXH@Z` | 游戏真缺 | — | UIRoleSelectDialog |
| `?ShowClipped@UISceneFrm@@UAEXH@Z` | 游戏真缺 | — | UISceneFrm |
| `?ShowClipped@UISceneMap@@UAEXH@Z` | 游戏真缺 | — | UISceneMap |
| `?ShowClipped@UIScenePanel@@UAEXH@Z` | 游戏真缺 | — | UIScenePanel |
| `?ShowClipped@UITitle@@UAEXH@Z` | 游戏真缺 | — | UITitle |
| `?ShowClipped@UITitle_ArcSave@@UAEXH@Z` | 游戏真缺 | — | UITitle_ArcSave |
| `?ShowClipped@UITitle_BBTY@@UAEXH@Z` | 游戏真缺 | — | UITitle_BBTY |
| `?ShowClipped@UITitle_JDHY@@UAEXH@Z` | 游戏真缺 | — | UITitle_JDHY |
| `?ShowClipped@UITitle_YXXX@@UAEXH@Z` | 游戏真缺 | — | UITitle_YXXX |
| `?ShowClipped@gbBinkVideo@@UAEXH@Z` | 游戏真缺 | — | gbBinkVideo |
| `?ShowClipped@scScriptInstance@@UAEXH@Z` | 游戏真缺 | — | scScriptInstance |
| `?ShowPage@StateUI@@QAEHXZ` | 游戏真缺 | 0x004998e0 | StateUI |
| `?SnowDraw@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?StoreThreadFlag@CCBSystem@@QAEHXZ` | 游戏真缺 | 0x004db940 | CCBSystem |
| `?UIDestorySystem@@YAXZZ` | 游戏真缺 | 0x00540c60 | — |
| `?UIPushButton_SetParam@@YAHH@Z` | 游戏真缺 | 0x0043a0e0 | — |
| `?UnacquireKeyboard@GRPinput@@QAEXXZ` | 游戏真缺 | 0x004034e0 | GRPinput |
| `?Update@CEffCylinder@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffCylinder |
| `?Update@CEffExplosive@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffExplosive |
| `?Update@CEffGrid@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffGrid |
| `?Update@CEffMeteor@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffMeteor |
| `?Update@CEffModel@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffModel |
| `?Update@CEffQuad@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffQuad |
| `?Update@CEffSParticle@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffSParticle |
| `?Update@CEffShock@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffShock |
| `?Update@CEffgbParticle@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | CEffgbParticle |
| `?Update@SceneObj@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | SceneObj |
| `?Update@UI3DCtrl@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | UI3DCtrl |
| `?Update@UIScene@@UAEHH@Z` | 游戏真缺 | 0x0051dfd0 | UIScene |
| `?Update@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | 0x0051dfd0 | WeatherEffectNode |
| `?Update@scScriptInstance@@UAEHHH@Z` | 游戏真缺 | 0x0051dfd0 | scScriptInstance |
| `?UpdateAttributeDisplay@StateUI@@QAEXHPADM@Z` | 游戏真缺 | 0x00493420 | StateUI |
| `?UpdateCamera@CCBStage@@QAEXH@Z` | 游戏真缺 | 0x005044f0 | CCBStage |
| `?UpdateElement@UIBigMap@@QAEXHH@Z` | 游戏真缺 | 0x00489ba0 | UIBigMap |
| `?UpdateFollowTarget@CCBStageCam@@QAEJPAUHWND__@@@Z` | 游戏真缺 | 0x004e9a70 | CCBStageCam |
| `?UpdateFrame@CEffCallBack@@UAEXM@Z` | 游戏真缺 | — | CEffCallBack |
| `?UpdateFrame@CEffObj@@UAEXM@Z` | 游戏真缺 | — | CEffObj |
| `?UpdateFrame@PalScriptWaitObj@@UAEXXZ` | 游戏真缺 | — | PalScriptWaitObj |
| `?UpdateFrame@Role@@UAEXXZ` | 游戏真缺 | — | Role |
| `?UpdateFrame@RoleAtt@@UAEXXZ` | 游戏真缺 | — | RoleAtt |
| `?UpdateFrame@UIEmote@@UAEXXZ` | 游戏真缺 | — | UIEmote |
| `?UpdateFrameAdjustor@CEffMeteor@@UAEXXZ` | 游戏真缺 | — | CEffMeteor |
| `?UpdateFrame_4c8bf0@CEffgbParticle@@UAEXXZ` | 游戏真缺 | — | CEffgbParticle |
| `?UpdateFrame_4c9ed0@CEffGrid@@UAEXXZ` | 游戏真缺 | — | CEffGrid |
| `?UpdateFrame_4d17d0@CEffQuad@@UAEPAXD@Z` | 游戏真缺 | — | CEffQuad |
| `?UpdateFrame_4d4fc0@CEffSParticle@@UAEXXZ` | 游戏真缺 | — | CEffSParticle |
| `?UpdateNPCAnimations@UIBigMap@@QAEHHH@Z` | 游戏真缺 | 0x00497450 | UIBigMap |
| `?UpdateOrbit@CCBStageCam@@QAEXXZ` | 游戏真缺 | 0x004e74e0 | CCBStageCam |
| `?UpdateParticles@CEffBink@@UAEXXZ` | 游戏真缺 | — | CEffBink |
| `?UpdateParticles@CEffCallBack@@UAEXXZ` | 游戏真缺 | — | CEffCallBack |
| `?UpdateParticles@CEffCylinder@@UAEXXZ` | 游戏真缺 | — | CEffCylinder |
| `?UpdateParticles@CEffExplosive@@UAEXXZ` | 游戏真缺 | — | CEffExplosive |
| `?UpdateParticles@CEffGrid@@UAEXXZ` | 游戏真缺 | — | CEffGrid |
| `?UpdateParticles@CEffMeteor@@UAEXXZ` | 游戏真缺 | — | CEffMeteor |
| `?UpdateParticles@CEffModel@@UAEXXZ` | 游戏真缺 | — | CEffModel |
| `?UpdateParticles@CEffQuad@@UAEXXZ` | 游戏真缺 | — | CEffQuad |
| `?UpdateParticles@CEffSParticle@@UAEXXZ` | 游戏真缺 | — | CEffSParticle |
| `?UpdateParticles@CEffShock@@UAEXXZ` | 游戏真缺 | — | CEffShock |
| `?UpdateParticles@CEffgbParticle@@UAEXXZ` | 游戏真缺 | — | CEffgbParticle |
| `?UpdateRoleTooltip@StateUI@@QAEXH@Z` | 游戏真缺 | 0x00492850 | StateUI |
| `?UpdateScrollBars@StateUI@@QAEXXZ` | 游戏真缺 | 0x004940f0 | StateUI |
| `?UpdateScrollValues@StateUI@@QAEHXZ` | 游戏真缺 | 0x0049ac70 | StateUI |
| `?UpdateSmooth@CCBStageCam@@QAEJXZ` | 游戏真缺 | 0x004e7280 | CCBStageCam |
| `?UpdateStageCamera@CCBStageCam@@QAEHPAMPAUHWND__@@HHH@Z` | 游戏真缺 | 0x004e8480 | CCBStageCam |
| `?UpdateTasks@CEffShock@@UAEXXZ` | 游戏真缺 | — | CEffShock |
| `?UpdateWindowPos@UIBigMap@@QAEHHH@Z` | 游戏真缺 | 0x0043bf90 | UIBigMap |
| `?Update_5420c6@WeatherEffectNode@@UAEXXZ` | 游戏真缺 | — | WeatherEffectNode |
| `?ValidateThreadAction@CCBSystem@@QAEDH@Z` | 游戏真缺 | 0x004f1c40 | CCBSystem |
| `?VecEntry_Write@@YAXPAU_iobuf@@@Z` | 游戏真缺 | 0x00539700 | Actor |
| `?VisUpdate@CScreenModeNode@@UAEXXZ` | 游戏真缺 | — | CScreenModeNode |
| `?VisUpdate@PAL3VisNode@@UAEXXZ` | 游戏真缺 | — | PAL3VisNode |
| `?VisUpdate@RenderTargetNode@@UAEXXZ` | 游戏真缺 | — | RenderTargetNode |
| `?VisUpdate@ScreenEffectNode@@UAEXXZ` | 游戏真缺 | — | ScreenEffectNode |
| `?VisUpdate@ScreenEffectRingNode@@UAEXXZ` | 游戏真缺 | — | ScreenEffectRingNode |
| `?VisUpdate@UI3DModelNode@@UAEXXZ` | 游戏真缺 | — | UI3DModelNode |
| `?_init_4530c0@SceneObj@@QAEXPBD@Z` | 游戏真缺 | — | SceneObj |
| `?_todo_4CB350@CEffGrid@@UAEXXZ` | 游戏真缺 | — | CEffGrid |
| `?_todo_4CDA00@CEffMeteor@@UAEXXZ` | 游戏真缺 | — | CEffMeteor |
| `?_todo_4D4DF0@CEffShock@@UAEXXZ` | 游戏真缺 | — | CEffShock |
| `?accessor_00452550@@YAHXZ` | 游戏真缺 | 0x00452550 | — |
| `?accessor_004792D0@@YAHXZ` | 游戏真缺 | 0x004792d0 | — |
| `?compiler_init_005090A0@@YAXXZ` | 游戏真缺 | 0x005090a0 | — |
| `?compiler_init_00511CA0@@YAHXZ` | 游戏真缺 | 0x00511ca0 | — |
| `?crt_sub_005415C0@@YAXPAPAVgbRefObject@@@Z` | 游戏真缺 | 0x005415c0 | — |
| `?ctor@CCBResultWindow@@QAEXXZ` | 游戏真缺 | 0x00452580 | CCBResultWindow |
| `?ctor@SceneObj@@QAEHXZ` | 游戏真缺 | 0x00452580 | SceneObj |
| `?ctor@UIListBox@@QAEHXZ` | 游戏真缺 | 0x00452580 | UIListBox |
| `?ctor@UIProgressBar@@QAEPAHXZ` | 游戏真缺 | 0x00452580 | UIProgressBar |
| `?ctor@UIScene@@QAEPAHXZ` | 游戏真缺 | 0x00452580 | UIScene |
| `?g_apSceneScriptPtrs@@3VPtrArray@@A` | 游戏真缺 | 0x00d8c328 | — |
| `?gbLoadLightFile@@YAPAXPBD@Z` | 游戏真缺 | — | — |
| `?nullsub@CEffGroupNode@@UAEHXZ` | 游戏真缺 | — | CEffGroupNode |
| `?nullsub@RenderTargetNode@@UAEHXZ` | 游戏真缺 | — | RenderTargetNode |
| `?nullsub@ScreenEffectNode@@UAEHXZ` | 游戏真缺 | — | ScreenEffectNode |
| `?nullsub@UI3DModelNode@@UAEHXZ` | 游戏真缺 | — | UI3DModelNode |
| `?nullsub_12@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_13@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_14@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_15@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_16@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_17@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_18@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_19@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_2@@YAXZZ` | 游戏真缺 | — | — |
| `?nullsub_31@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_4@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_5@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_69@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_6@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_70@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_71@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_72@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_76@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_77@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_78@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_80@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_81@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_82@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_83@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_84@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_85@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_86@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_87@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_88@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_89@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_90@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_91@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_92@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_93@@YAXXZ` | 游戏真缺 | — | — |
| `?nullsub_94@@YAXXZ` | 游戏真缺 | — | — |
| `?sub_401070@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_407790@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_407EC0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_408010@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4080F0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4202A0@@YAHPAVRoleSystem@@@Z` | 游戏真缺 | 0x004202a0 | — |
| `?sub_4202F0@@YAHPAVRoleSystem@@@Z` | 游戏真缺 | 0x004202f0 | — |
| `?sub_420380@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4204B0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4341E0@@YAXPAVPtrArray@@@Z` | 游戏真缺 | 0x004341e0 | — |
| `?sub_434760@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_445FE0@@YAPAXPAX@Z` | 游戏真缺 | 0x00445fe0 | — |
| `?sub_44F4C0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4A67B0@@YAXPAVCCCTData@@@Z` | 游戏真缺 | 0x004a67b0 | — |
| `?sub_4AB6B0@@YAHPAVEquipUI@@H@Z` | 游戏真缺 | 0x004ab6b0 | — |
| `?sub_4B7020@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4B70B0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4B70C0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4B7220@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4BA150@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4BA270@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4BA3D0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4BA770@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4BACA0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C55F0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C5910@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C5940@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C5CD0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C5D00@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C60E0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C90C0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4C9320@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CAB30@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CABE0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CAC70@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CAD10@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CB000@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CB0C0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CB130@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CCC60@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CCD10@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CD340@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CD3D0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CD500@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CE030@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4CE5C0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D1FD0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D3010@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D35E0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D36C0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D48B0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D4AB0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D4EA0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4D5A00@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_4E7D70@@YAJPAVCCCTData@@@Z` | 游戏真缺 | 0x004e7d70 | — |
| `?sub_5044C0@@YAHPAVCCCTData@@H@Z` | 游戏真缺 | 0x005044c0 | — |
| `?sub_5057B0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_5075E0@@YAXPAVCCCTData@@@Z` | 游戏真缺 | 0x005075e0 | — |
| `?sub_507B20@@YAXPAVCCCTData@@@Z` | 游戏真缺 | 0x00507b20 | — |
| `?sub_511630@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_511E20@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_516170@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_519180@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_51A400@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_51B6E0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_53D1D0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_53D2F0@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_5427A5@@YAHZZ` | 游戏真缺 | — | — |
| `?sub_543C42@@YAHZZ` | 游戏真缺 | — | — |
| `?v2_slot_1@CEffSParticle@@UAEXXZ` | 游戏真缺 | — | CEffSParticle |
| `?vfunc@CEffAction@@UAEPADD@Z` | 游戏真缺 | — | CEffAction |
| `(__imp_??0gbColorQuad@@QAE@K@Z)` | 无法定位 | — | — |
| `(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 无法定位 | — | — |
| `(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 无法定位 | — | — |
| `(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)` | 无法定位 | — | — |
| `?PalScript_Cleanup@@YAHZZ` | 无法定位 | — | — |
| `?aCbscene@@3PADA` | 无法定位 | — | — |
| `?aDatascriptCbca@@3PADA` | 无法定位 | — | — |
| `?aMiss@@3PADA` | 无法定位 | — | — |
| `?aStore@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_0_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_1_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_2_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_33@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_3_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_4_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_5_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_6_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_7_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatContro_8_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatDialog@@3PADA` | 无法定位 | — | — |
| `?aUiCombatPointe@@3PADA` | 无法定位 | — | — |
| `?aUiCombatResult@@3PADA` | 无法定位 | — | — |
| `?aUiCombatResult_14@@3PADA` | 无法定位 | — | — |
| `?aUiCombatResult_15@@3PADA` | 无法定位 | — | — |
| `?aUiCombatStateS@@3PADA` | 无法定位 | — | — |
| `?aUiCombatStateS_0@@3PADA` | 无法定位 | — | — |
| `?aUiCombatTrickn@@3PADA` | 无法定位 | — | — |
| `?aUiCombatTrickn_0@@3PADA` | 无法定位 | — | — |
| `?aWa014@@3PADA` | 无法定位 | — | — |
| `?aWa015@@3PADA` | 无法定位 | — | — |
| `?aWork1@@3PADA` | 无法定位 | — | — |
| `?aWork@@3PADA` | 无法定位 | — | — |
| `?dword_5D4D44@@3HA` | 无法定位 | — | — |
| `?dword_5D4D58@@3HA` | 无法定位 | — | — |
| `?dword_5D4D70@@3HA` | 无法定位 | — | — |
| `?dword_5D4D88@@3HA` | 无法定位 | — | — |
| `?dword_5D4D94@@3HA` | 无法定位 | — | — |
| `?dword_5D4DA0@@3HA` | 无法定位 | — | — |
| `?dword_5D8C0C@@3HA` | 无法定位 | — | — |
| `?dword_5D8C14@@3HA` | 无法定位 | — | — |
| `?dword_5D8C3C@@3HA` | 无法定位 | — | — |
| `?nullsub_74@@YAXXZ` | 无法定位 | — | — |
| `?sub_4019F0@@YAHZZ` | 无法定位 | — | — |
| `?sub_41F8C0@@YAHZZ` | 无法定位 | — | — |
| `?sub_420200@@YAHZZ` | 无法定位 | — | — |
| `?sub_420250@@YAHZZ` | 无法定位 | — | — |
| `?sub_420730@@YAHZZ` | 无法定位 | — | — |
| `?sub_426EB0@@YAHZZ` | 无法定位 | — | — |
| `?sub_429A90@@YAHZZ` | 无法定位 | — | — |
| `?sub_495CA0@@YAHZZ` | 无法定位 | — | — |
| `?sub_4B7AF0@@YAHZZ` | 无法定位 | — | — |
| `?sub_4B8290@@YAHZZ` | 无法定位 | — | — |
| `?sub_4B8300@@YAHZZ` | 无法定位 | — | — |
| `?sub_4B8570@@YAHZZ` | 无法定位 | — | — |
| `?sub_4CCDA0@@YAHZZ` | 无法定位 | — | — |
| `?sub_4CD3A0@@YAHZZ` | 无法定位 | — | — |
| `?sub_506340@@YAHZZ` | 无法定位 | — | — |
| `?sub_523CD0@@YAHZZ` | 无法定位 | — | — |
| `?sub_523D20@@YAHZZ` | 无法定位 | — | — |
| `?sub_523D70@@YAHZZ` | 无法定位 | — | — |
| `?sub_523DC0@@YAHZZ` | 无法定位 | — | — |
| `?sub_523E10@@YAHZZ` | 无法定位 | — | — |
| `?sub_53F570@@YAHZZ` | 无法定位 | — | — |
| `?sub_541470@@YAHZZ` | 无法定位 | — | — |

## 附录 B：170 条“已有定义”逐条（file:line）

判据：`pal3/src/**/*.cpp` 行首出现 `Class::Name(` / `Class::Class(` / `Name(`，且其后 5 行内先出现 `{` 再出现 `;`（排除纯声明）。单元状态取 `probe_census.s2.results[unit].status`。

| # | 符号 | 单元状态 | file:line | 定义行 |
|---|---|---|---|---|
| 1 | `?IsStateFlagSet@CCBStage@@QAEHXZ` | fail | pal3/src/Combat/CCBStage.cpp:618 | `int CCBStage::IsStateFlagSet()` |
| 2 | `?InitRound@CCBStage@@QAEHHHHH@Z` | fail | pal3/src/Combat/CCBStage.cpp:1013 | `int CCBStage::InitRound(int nVal1, int nVal2, int nVal3, int nVal4)` |
| 3 | `?ResetTurnSystem@CCBStage@@QAEHXZ` | fail | pal3/src/Combat/CCBStage.cpp:6138 | `int CCBStage::ResetTurnSystem()` |
| 4 | `?ClearTurnSlot@CCBStage@@QAEHH@Z` | fail | pal3/src/Combat/CCBStage.cpp:6216 | `int CCBStage::ClearTurnSlot(int nVal)` |
| 5 | `?GetTurnSlotData@CCBStage@@QAE_NH@Z` | fail | pal3/src/Combat/CCBStage.cpp:6226 | `bool CCBStage::GetTurnSlotData(int nVal)` |
| 6 | `?HasTurnChanged@CCBStage@@QAE_NPAM@Z` | fail | pal3/src/Combat/CCBStage.cpp:6232 | `bool CCBStage::HasTurnChanged(float *pfVal)` |
| 7 | `?UpdateCamera@CCBStage@@QAEXH@Z` | fail | pal3/src/Combat/CCBStage.cpp:6243 | `void CCBStage::UpdateCamera(int nIdx)` |
| 8 | `?ResetAllData@CCBStage@@QAEHXZ` | fail | pal3/src/Combat/CCBStage.cpp:6572 | `int CCBStage::ResetAllData()` |
| 9 | `?GetRotAngle@CCBStage@@QAEHXZ` | fail | pal3/src/Combat/CCBStage.cpp:7008 | `int CCBStage::GetRotAngle()` |
| 10 | `?IsGrabedBy@CCBStage@@QAE_NXZ` | fail | pal3/src/Combat/CCBStage.cpp:7581 | `bool CCBStage::IsGrabedBy()` |
| 11 | `?GetCurrentState@CCBStage@@QAEDXZ` | fail | pal3/src/Combat/CCBStage.cpp:8238 | `char CCBStage::GetCurrentState()` |
| 12 | `?ProcCatchED@CCBStage@@QAEIXZ` | fail | pal3/src/Combat/CCBStage.cpp:8258 | `unsigned int CCBStage::ProcCatchED()` |
| 13 | `??0CCBStage@@QAE@XZ` | fail | pal3/src/Combat/CCBStage.cpp:10750 | `CCBStage::CCBStage()` |
| 14 | `?ApplyShake@CCBStageCam@@QAEJPAUHWND__@@@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:581 | `LRESULT CCBStageCam::ApplyShake(HWND hDlg)` |
| 15 | `?UpdateSmooth@CCBStageCam@@QAEJXZ` | fail | pal3/src/Combat/CCBStageCam.cpp:655 | `LRESULT CCBStageCam::UpdateSmooth()` |
| 16 | `?PopulateCameraListView@CCBStageCam@@QAEHXZ` | fail | pal3/src/Combat/CCBStageCam.cpp:685 | `int CCBStageCam::PopulateCameraListView()` |
| 17 | `?UpdateOrbit@CCBStageCam@@QAEXXZ` | fail | pal3/src/Combat/CCBStageCam.cpp:736 | `void CCBStageCam::UpdateOrbit()` |
| 18 | `?ClampViewAngle@CCBStageCam@@QAEDXZ` | fail | pal3/src/Combat/CCBStageCam.cpp:760 | `char CCBStageCam::ClampViewAngle()` |
| 19 | `?LerpToTarget@CCBStageCam@@QAEDXZ` | fail | pal3/src/Combat/CCBStageCam.cpp:908 | `char CCBStageCam::LerpToTarget()` |
| 20 | `?UpdateStageCamera@CCBStageCam@@QAEHPAMPAUHWND__@@HHH@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:961 | `int CCBStageCam::UpdateStageCamera(` |
| 21 | `?SetBlendWeight@CCBStageCam@@QAEJPAUHWND__@@@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:1557 | `LRESULT CCBStageCam::SetBlendWeight(HWND hDlg)` |
| 22 | `?InterpolateAngle@CCBStageCam@@QAEJPAUHWND__@@@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:1591 | `LRESULT CCBStageCam::InterpolateAngle(HWND hDlg)` |
| 23 | `?UpdateFollowTarget@CCBStageCam@@QAEJPAUHWND__@@@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:1633 | `LRESULT CCBStageCam::UpdateFollowTarget(HWND hDlg)` |
| 24 | `?GetData@CCBStageCam@@QAEDXZ` | fail | pal3/src/Combat/CCBStageCam.cpp:2004 | `char CCBStageCam::GetData()` |
| 25 | `??0CCBStageCam@@QAE@XZ` | fail | pal3/src/Combat/CCBStageCam.cpp:2011 | `CCBStageCam::CCBStageCam()` |
| 26 | `?LoadEditorCam@CCBStageCam@@QAEXHHPBX@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:2059 | `void CCBStageCam::LoadEditorCam(int nVal, int nVal2, const void *pData)` |
| 27 | `?SaveEditorCam@CCBStageCam@@QAEXHHH@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:2099 | `void CCBStageCam::SaveEditorCam(int nVal, int nVal2, int nVal3)` |
| 28 | `?AddCurCamToEditor@CCBStageCam@@QAEDHH@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:2120 | `char CCBStageCam::AddCurCamToEditor(int nVal, int nVal2)` |
| 29 | `?DelEditorCam@CCBStageCam@@QAEXH@Z` | fail | pal3/src/Combat/CCBStageCam.cpp:2156 | `void CCBStageCam::DelEditorCam(int nCamIndex)` |
| 30 | `?Create@CCBStageCam@@QAE_NXZ` | fail | pal3/src/Combat/CCBStageCam.cpp:2197 | `bool CCBStageCam::Create()` |
| 31 | `?ProcessKeyboard@CCBSystem@@QAEXH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:62 | `void CCBSystem::ProcessKeyboard(int a1)` |
| 32 | `?ProcessSlotResults@CCBSystem@@QAEXH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:172 | `void CCBSystem::ProcessSlotResults(int nVal)` |
| 33 | `?InitResultWindow@CCBSystem@@QAEXXZ` | fail | pal3/src/Combat/CCBSystem.cpp:233 | `void CCBSystem::InitResultWindow()` |
| 34 | `?GetThreadBase@CCBSystem@@QAEPADXZ` | fail | pal3/src/Combat/CCBSystem.cpp:255 | `_BYTE *CCBSystem::GetThreadBase()` |
| 35 | `?IsCmdReady@CCBSystem@@QAE_NH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:431 | `bool CCBSystem::IsCmdReady(int idx)` |
| 36 | `?IsCmdEmpty@CCBSystem@@QAE_NH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:437 | `bool CCBSystem::IsCmdEmpty(int idx)` |
| 37 | `?GetCmdValue@CCBSystem@@QAEHH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:443 | `int CCBSystem::GetCmdValue(int idx)` |
| 38 | `?GetCmdPtr@CCBSystem@@QAEPADH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:449 | `char *CCBSystem::GetCmdPtr(int idx)` |
| 39 | `?GetCmdData@CCBSystem@@QAEPADH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:472 | `char *CCBSystem::GetCmdData(int idx)` |
| 40 | `?GetCmdString@CCBSystem@@QAEPADH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:497 | `char *CCBSystem::GetCmdString(int idx)` |
| 41 | `?SetThreadFlag@CCBSystem@@QAEHD@Z` | fail | pal3/src/Combat/CCBSystem.cpp:512 | `int CCBSystem::SetThreadFlag(char pData)` |
| 42 | `?SetCmdParam@CCBSystem@@QAEHHH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:526 | `int CCBSystem::SetCmdParam(int idx, int value)` |
| 43 | `?StoreThreadFlag@CCBSystem@@QAEHXZ` | fail | pal3/src/Combat/CCBSystem.cpp:536 | `int CCBSystem::StoreThreadFlag()` |
| 44 | `?ClearAllPointers@CCBSystem@@QAEHXZ` | fail | pal3/src/Combat/CCBSystem.cpp:630 | `int CCBSystem::ClearAllPointers()` |
| 45 | `?ValidateThreadAction@CCBSystem@@QAEDH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:760 | `char CCBSystem::ValidateThreadAction(int nVal)` |
| 46 | `?IsMagicSlotMsg@CCBSystem@@QAE_NH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:786 | `bool CCBSystem::IsMagicSlotMsg(int nVal)` |
| 47 | `?HandleMagicCommand@CCBSystem@@QAEDH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:795 | `char CCBSystem::HandleMagicCommand(int nVal)` |
| 48 | `?FindThreadByID@CCBSystem@@QAEHH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:897 | `int CCBSystem::FindThreadByID(int nID)` |
| 49 | `?CastProtect@CCBSystem@@QAEDHHM@Z` | fail | pal3/src/Combat/CCBSystem.cpp:943 | `char CCBSystem::CastProtect(int nCaster, int nTarget, float fVal)` |
| 50 | `?HandleInput@CCBSystem@@QAEXXZ` | fail | pal3/src/Combat/CCBSystem.cpp:957 | `void CCBSystem::HandleInput()` |
| 51 | `??0CCBSystem@@QAE@XZ` | fail | pal3/src/Combat/CCBSystem.cpp:1082 | `CCBSystem::CCBSystem()` |
| 52 | `?ProcNormalAttack@CCBSystem@@QAEDXZ` | fail | pal3/src/Combat/CCBSystem.cpp:1146 | `char CCBSystem::ProcNormalAttack()` |
| 53 | `?ProcFling@CCBSystem@@QAEDXZ` | fail | pal3/src/Combat/CCBSystem.cpp:1365 | `char CCBSystem::ProcFling()` |
| 54 | `?ProcMagicWait@CCBSystem@@QAEDID@Z` | fail | pal3/src/Combat/CCBSystem.cpp:1580 | `char CCBSystem::ProcMagicWait(unsigned int formal, char pData)` |
| 55 | `?CombatUpdate@CCBSystem@@QAEHN@Z` | fail | pal3/src/Combat/CCBSystem.cpp:1621 | `int CCBSystem::CombatUpdate(double dt)` |
| 56 | `?RenderCheck@CCBSystem@@QAEDXZ` | fail | pal3/src/Combat/CCBSystem.cpp:1665 | `char CCBSystem::RenderCheck()` |
| 57 | `?GetRenderFlag@CCBSystem@@QAEHH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:1784 | `int CCBSystem::GetRenderFlag(int a2)` |
| 58 | `?SetRenderFlag@CCBSystem@@QAEHD@Z` | fail | pal3/src/Combat/CCBSystem.cpp:1816 | `int CCBSystem::SetRenderFlag(char flag)` |
| 59 | `?ProcFlee@CCBSystem@@QAEDD@Z` | fail | pal3/src/Combat/CCBSystem.cpp:1837 | `char CCBSystem::ProcFlee(char formal)` |
| 60 | `?ProcAI@CCBSystem@@QAEXM@Z` | fail | pal3/src/Combat/CCBSystem.cpp:1891 | `void CCBSystem::ProcAI(float formal)` |
| 61 | `?ProcProtect@CCBSystem@@QAEIXZ` | fail | pal3/src/Combat/CCBSystem.cpp:1924 | `unsigned int CCBSystem::ProcProtect()` |
| 62 | `?ProcMessage@CCBSystem@@QAEDH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:1936 | `char CCBSystem::ProcMessage(int idx)` |
| 63 | `?IsRoleWaitForFlee@CCBSystem@@QAE_NH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:2231 | `bool CCBSystem::IsRoleWaitForFlee(int nRoleIndex)` |
| 64 | `?GetSameThreadNum@CCBSystem@@QAEHH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:2436 | `int CCBSystem::GetSameThreadNum(int fp)` |
| 65 | `?GetThreadIndex@CCBSystem@@QAEHI@Z` | fail | pal3/src/Combat/CCBSystem.cpp:2587 | `int CCBSystem::GetThreadIndex(unsigned int dwThreadID)` |
| 66 | `?PassCmdToThread@CCBSystem@@QAE_NHPAVtagCmdData@@@Z` | fail | pal3/src/Combat/CCBSystem.cpp:2648 | `bool CCBSystem::PassCmdToThread(int nThreadIndex)` |
| 67 | `?PassCmdViaThread@CCBSystem@@QAE_NHH@Z` | fail | pal3/src/Combat/CCBSystem.cpp:2870 | `bool CCBSystem::PassCmdViaThread(int nDestThread, int nSrcThread)` |
| 68 | `?CreateUIObj@CCBSystem@@QAEHPAPAVCCBUI@@PBDI@Z` | fail | pal3/src/Combat/CCBSystem.cpp:2949 | `BOOL CCBSystem::CreateUIObj(CCBUI **ppUI, const char *szName, UINT nFlags)` |
| 69 | `?CreateRoleStateObj@CCBSystem@@QAEDPAPAVCCBRoleState@@@Z` | fail | pal3/src/Combat/CCBSystem.cpp:2991 | `char CCBSystem::CreateRoleStateObj(CCBRoleState **a2)` |
| 70 | `?CreateProtectedObj@CCBSystem@@QAEHHHHHPBX@Z` | fail | pal3/src/Combat/CCBSystem.cpp:3011 | `int CCBSystem::CreateProtectedObj(int a2, int nVal, int nVal2, int nVal3, const void *a6)` |
| 71 | `?Create@GRPinput@@QAEHPAPAUHINSTANCE__@@HH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:27 | `int GRPinput::Create(HINSTANCE *hInst, int hwnd, int flag)` |
| 72 | `?HandleDeviceInput@GRPinput@@QAEHHHH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:72 | `int GRPinput::HandleDeviceInput(int nMouse, int nKeyboard, int nVal3)` |
| 73 | `?Reset@GRPinput@@QAEXXZ` | fail | pal3/src/GameBase/GRPinput.cpp:87 | `void GRPinput::Reset()` |
| 74 | `?SetMouseLimits@GRPinput@@QAEXHHHH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:99 | `void GRPinput::SetMouseLimits(int a, int b, int c, int d)` |
| 75 | `?SetMode@GRPinput@@QAEHH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:114 | `int GRPinput::SetMode(int mode)` |
| 76 | `?GetKeyState@GRPinput@@QAEFG@Z` | fail | pal3/src/GameBase/GRPinput.cpp:124 | `short GRPinput::GetKeyState(unsigned short key)` |
| 77 | `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | fail | pal3/src/GameBase/GRPinput.cpp:130 | `BOOL GRPinput::GetCursorPos(LPPOINT lpPoint)` |
| 78 | `?GetMousePos@GRPinput@@QAEXPAX0@Z` | fail | pal3/src/GameBase/GRPinput.cpp:136 | `void GRPinput::GetMousePos(void *pOut, void *pOut2)` |
| 79 | `??0GRPinput@@QAE@XZ` | fail | pal3/src/GameBase/GRPinput.cpp:216 | `GRPinput::GRPinput()` |
| 80 | `?SetMouseAbs@GRPinput@@QAEXHHH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:478 | `void GRPinput::SetMouseAbs(int nVal, int nVal2, int nVal3)` |
| 81 | `?SetJoystickAbs@GRPinput@@QAEXXZ` | fail | pal3/src/GameBase/GRPinput.cpp:517 | `void GRPinput::SetJoystickAbs()` |
| 82 | `?SetMousePos@GRPinput@@QAEPAV1@XZ` | fail | pal3/src/GameBase/GRPinput.cpp:558 | `GRPinput *GRPinput::SetMousePos()` |
| 83 | `??1GRPinput@@UAE@XZ` | fail | pal3/src/GameBase/GRPinput.cpp:573 | `GRPinput::~GRPinput()` |
| 84 | `?SetJoystickPos@GRPinput@@QAEXPBDH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:595 | `void GRPinput::SetJoystickPos(const char *x, int y)` |
| 85 | `?SetMouseSensitivity@GRPinput@@QAEXXZ` | fail | pal3/src/GameBase/GRPinput.cpp:655 | `void GRPinput::SetMouseSensitivity()` |
| 86 | `?GetMouseSensitivity@GRPinput@@QAEHH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:765 | `int GRPinput::GetMouseSensitivity(int nVal)` |
| 87 | `?PollInputState@GRPinput@@QAEPADI@Z` | fail | pal3/src/GameBase/GRPinput.cpp:775 | `_BYTE *GRPinput::PollInputState(unsigned int key)` |
| 88 | `?GetJoystickFreePos@GRPinput@@QAEHHH@Z` | fail | pal3/src/GameBase/GRPinput.cpp:863 | `BOOL GRPinput::GetJoystickFreePos(int x, int y)` |
| 89 | `?GetState@GRPinput@@QAEHXZ` | fail | pal3/src/GameBase/GRPinput.cpp:874 | `int GRPinput::GetState()` |
| 90 | `?AcquireMouse@GRPinput@@QAEPAV1@XZ` | fail | pal3/src/GameBase/GRPinput.cpp:970 | `GRPinput *GRPinput::AcquireMouse()` |
| 91 | `?UnacquireKeyboard@GRPinput@@QAEXXZ` | fail | pal3/src/GameBase/GRPinput.cpp:1034 | `void GRPinput::UnacquireKeyboard()` |
| 92 | `?ProcessButtonHold@GRPinput@@QAEXM@Z` | fail | pal3/src/GameBase/GRPinput.cpp:1761 | `void GRPinput::ProcessButtonHold(float fDelta)` |
| 93 | `?ProcessMouseInput@GRPinput@@QAEXM@Z` | fail | pal3/src/GameBase/GRPinput.cpp:1811 | `void GRPinput::ProcessMouseInput(float fVal)` |
| 94 | `??0MainPropUI@@QAE@XZ` | fail | pal3/src/Misc/MainPropUI.cpp:493 | `MainPropUI::MainPropUI()` |
| 95 | `?ExecuteBlock@ScriptVM@@QAEXXZ` | fail | pal3/src/Misc/ScriptVM.cpp:35 | `void ScriptVM::ExecuteBlock()` |
| 96 | `?OpenSceneScript@ScriptVM@@QAEPAVgbVFileSystem@@XZ` | fail | pal3/src/Misc/ScriptVM.cpp:2077 | `gbVFileSystem *ScriptVM::OpenSceneScript()` |
| 97 | `?ExecuteOpcode@ScriptVM@@QAEHPAXEHH@Z` | fail | pal3/src/Misc/ScriptVM.cpp:2141 | `int ScriptVM::ExecuteOpcode(void *pData, unsigned char nType, int nCount, int a5)` |
| 98 | `?GetRolePosition@ScriptVM@@QAEHE@Z` | fail | pal3/src/Misc/ScriptVM.cpp:2685 | `int ScriptVM::GetRolePosition(unsigned char pData)` |
| 99 | `?GetString@ScriptVM@@QAEPADXZ` | fail | pal3/src/Misc/ScriptVM.cpp:2810 | `char *ScriptVM::GetString()` |
| 100 | `?GetObjectByID@ScriptVM@@SAHH@Z` | fail | pal3/src/Misc/ScriptVM.cpp:2925 | `int ScriptVM::GetObjectByID(int nObjID)` |
| 101 | `?RenderRole@UIBigMap@@QAEXPAVgbMatrixStack@@H@Z` | fail | pal3/src/Misc/UIBigMap.cpp:836 | `void UIBigMap::RenderRole(gbMatrixStack *pStack, int visible)` |
| 102 | `?UpdateWindowPos@UIBigMap@@QAEHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1071 | `int UIBigMap::UpdateWindowPos(int deltatime, int haveinput)` |
| 103 | `?SetScrollRange@UIBigMap@@QAEHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1147 | `int UIBigMap::SetScrollRange(int nMin, int nMax)` |
| 104 | `?SetViewParams@UIBigMap@@QAEHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1177 | `int UIBigMap::SetViewParams(int deltatime, int haveinput)` |
| 105 | `?LayoutBinkVideo@UIBigMap@@QAEHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1188 | `int UIBigMap::LayoutBinkVideo(int lpString1, int a3)` |
| 106 | `?InitUI@UIBigMap@@QAEHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1259 | `int UIBigMap::InitUI(int id, int parent)` |
| 107 | `?UpdateElement@UIBigMap@@QAEXHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1316 | `void UIBigMap::UpdateElement(int element, int visible)` |
| 108 | `?GetChildCount@UIBigMap@@QAEHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1500 | `int UIBigMap::GetChildCount(int nVal, int nVal2)` |
| 109 | `?ProcessChildItem@UIBigMap@@QAEHHPAH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1577 | `int UIBigMap::ProcessChildItem(int arg0, int *p_DWORD)` |
| 110 | `?SetEntryVisible@UIBigMap@@QAEHHE@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1656 | `int UIBigMap::SetEntryVisible(int nIndex, unsigned char bParam)` |
| 111 | `?SetSelectedTab@UIBigMap@@QAEHE@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1715 | `int UIBigMap::SetSelectedTab(unsigned char nTab)` |
| 112 | `?UpdateNPCAnimations@UIBigMap@@QAEHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1722 | `int UIBigMap::UpdateNPCAnimations(int nVal, int nVal2)` |
| 113 | `?DestroyFrames@UIBigMap@@QAEXXZ` | fail | pal3/src/Misc/UIBigMap.cpp:1734 | `void UIBigMap::DestroyFrames()` |
| 114 | `?SetBounds@UIBigMap@@QAEHHHH@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1796 | `int UIBigMap::SetBounds(int msg, int wparam, int lparam)` |
| 115 | `?SetElementVisible@UIBigMap@@QAEXU_iobuf@@0@Z` | fail | pal3/src/Misc/UIBigMap.cpp:1808 | `void UIBigMap::SetElementVisible(FILE Buffer, FILE Stream)` |
| 116 | `?BuildFullTransform@PalScriptMgr@@QAEXPAUgbMatrix4@@PAUgbVec3D@@@Z` | fail | pal3/src/Script/PalScriptMgr.cpp:280 | `void PalScriptMgr::BuildFullTransform(gbMatrix4 *pMatrix, gbVec3D *pPos)` |
| 117 | `?GetScriptState@PalScriptMgr@@QAEDXZ` | fail | pal3/src/Script/PalScriptMgr.cpp:374 | `char PalScriptMgr::GetScriptState()` |
| 118 | `?ProcessRoleLoading@PalScriptMgr@@QAEXXZ` | fail | pal3/src/Script/PalScriptMgr.cpp:516 | `void PalScriptMgr::ProcessRoleLoading()` |
| 119 | `?ExecuteScriptByID@PalScriptMgr@@QAEPAV1@XZ` | fail | pal3/src/Script/PalScriptMgr.cpp:1005 | `PalScriptMgr *PalScriptMgr::ExecuteScriptByID()` |
| 120 | `?RunCommand@PalScriptMgr@@QAEXH@Z` | fail | pal3/src/Script/PalScriptMgr.cpp:1129 | `void PalScriptMgr::RunCommand(int a1)` |
| 121 | `?SetBigMapState@PalScriptMgr@@QAEDD@Z` | fail | pal3/src/Script/PalScriptMgr.cpp:3071 | `char PalScriptMgr::SetBigMapState(char nState)` |
| 122 | `?PopScript@PalScriptMgr@@QAEXXZ` | fail | pal3/src/Script/PalScriptMgr.cpp:3082 | `void PalScriptMgr::PopScript()` |
| 123 | `?IfAnyScriptRunning@PalScriptMgr@@QAE_NH@Z` | fail | pal3/src/Script/PalScriptMgr.cpp:3251 | `bool PalScriptMgr::IfAnyScriptRunning(int nVal)` |
| 124 | `?ReleaseResource@StateUI@@QAEHXZ` | fail | pal3/src/UI/StateUI.cpp:80 | `int StateUI::ReleaseResource()` |
| 125 | `?CategorizeRoles@StateUI@@QAEHXZ` | fail | pal3/src/UI/StateUI.cpp:92 | `int StateUI::CategorizeRoles()` |
| 126 | `??0StateUI@@QAE@XZ` | fail | pal3/src/UI/StateUI.cpp:133 | `StateUI::StateUI()` |
| 127 | `?CreatePreviewScene@StateUI@@QAEXPAVRoleStatePanel@@@Z` | fail | pal3/src/UI/StateUI.cpp:201 | `void StateUI::CreatePreviewScene(RoleStatePanel *pOwner)` |
| 128 | `?DispatchSlotMethod@StateUI@@QAEHHI@Z` | fail | pal3/src/UI/StateUI.cpp:1076 | `int StateUI::DispatchSlotMethod(int nIndex, unsigned int dwParam)` |
| 129 | `?SetSelectedTab@StateUI@@QAEHE@Z` | fail | pal3/src/UI/StateUI.cpp:1101 | `int StateUI::SetSelectedTab(unsigned char nTab)` |
| 130 | `?SelectTab1@StateUI@@QAEHE@Z` | fail | pal3/src/UI/StateUI.cpp:1108 | `int StateUI::SelectTab1(unsigned char nTab)` |
| 131 | `?SelectTab2@StateUI@@QAEHE@Z` | fail | pal3/src/UI/StateUI.cpp:1115 | `int StateUI::SelectTab2(unsigned char nTab)` |
| 132 | `?SelectSubTab1@StateUI@@QAEHE@Z` | fail | pal3/src/UI/StateUI.cpp:2153 | `int StateUI::SelectSubTab1(unsigned char nTab)` |
| 133 | `?SelectSubTab2@StateUI@@QAEHE@Z` | fail | pal3/src/UI/StateUI.cpp:2160 | `int StateUI::SelectSubTab2(unsigned char nTab)` |
| 134 | `?UpdateRoleTooltip@StateUI@@QAEXH@Z` | fail | pal3/src/UI/StateUI.cpp:2167 | `void StateUI::UpdateRoleTooltip(int nVal)` |
| 135 | `?UpdateAttributeDisplay@StateUI@@QAEXHPADM@Z` | fail | pal3/src/UI/StateUI.cpp:2225 | `void StateUI::UpdateAttributeDisplay(int arg0, char *pszBuf, float id)` |
| 136 | `?UpdateScrollBars@StateUI@@QAEXXZ` | fail | pal3/src/UI/StateUI.cpp:2561 | `void StateUI::UpdateScrollBars()` |
| 137 | `?ForwardToBigMap@StateUI@@QAEHD@Z` | fail | pal3/src/UI/StateUI.cpp:2608 | `int StateUI::ForwardToBigMap(char pData)` |
| 138 | `?SelectBigMapTab2@StateUI@@QAEHD@Z` | fail | pal3/src/UI/StateUI.cpp:2615 | `int StateUI::SelectBigMapTab2(char nTab)` |
| 139 | `?ShowPage@StateUI@@QAEHXZ` | fail | pal3/src/UI/StateUI.cpp:2622 | `int StateUI::ShowPage()` |
| 140 | `?DisplayCaption@StateUI@@QAEXH@Z` | fail | pal3/src/UI/StateUI.cpp:2650 | `void StateUI::DisplayCaption(int nVal)` |
| 141 | `?UpdateScrollValues@StateUI@@QAEHXZ` | fail | pal3/src/UI/StateUI.cpp:2772 | `int StateUI::UpdateScrollValues()` |
| 142 | `?SelectXJTMTab1@StateUI@@QAEHE@Z` | fail | pal3/src/UI/StateUI.cpp:2838 | `int StateUI::SelectXJTMTab1(unsigned char nTab)` |
| 143 | `?SelectXJTMTab2@StateUI@@QAEHE@Z` | fail | pal3/src/UI/StateUI.cpp:2845 | `int StateUI::SelectXJTMTab2(unsigned char nTab)` |
| 144 | `?GetChildPtr@StateUI@@QAEPAVUIWnd@@H@Z` | fail | pal3/src/UI/StateUI.cpp:2852 | `UIWnd *StateUI::GetChildPtr(int index)` |
| 145 | `?FindChild@StateUI@@QAEPAVUIWnd@@H@Z` | fail | pal3/src/UI/StateUI.cpp:2937 | `UIWnd *StateUI::FindChild(int id)` |
| 146 | `?SaveData@StateUI@@QAEHXZ` | fail | pal3/src/UI/StateUI.cpp:2989 | `int StateUI::SaveData()` |
| 147 | `?Render@UIManager@@QAEXXZ` | fail | pal3/src/UI/UIManager.cpp:21 | `void UIManager::Render()` |
| 148 | `?LoadShadowTexture@UIManager@@QAEPAXXZ` | fail | pal3/src/UI/UIManager.cpp:137 | `void *UIManager::LoadShadowTexture()` |
| 149 | `?FileSysInit@@YAHZZ` | fail | pal3/src/free_functions.cpp:61 | `int FileSysInit()` |
| 150 | `?NPCAnimUpdate@@YAHM@Z` | fail | pal3/src/free_functions.cpp:277 | `int NPCAnimUpdate(float fVal)` |
| 151 | `?LoadScene@@YAXPAD0D@Z` | fail | pal3/src/free_functions.cpp:411 | `void LoadScene(char *pszSceneName, char *pszDesc, char bMode)` |
| 152 | `?InitSceOpcodeTable@@YAHXZ` | fail | pal3/src/free_functions.cpp:636 | `int InitSceOpcodeTable()` |
| 153 | `?LoadResource@@YAHPAD@Z` | fail | pal3/src/free_functions.cpp:1236 | `int LoadResource(char *a1)` |
| 154 | `?LoadGameSwitches@@YAPADXZ` | fail | pal3/src/free_functions.cpp:1368 | `char *LoadGameSwitches()` |
| 155 | `?Method_B560@@YA_NHH@Z` | fail | pal3/src/free_functions.cpp:1661 | `bool Method_B560(int a2, int a3)` |
| 156 | `?Method_4D70B0@@YA_NPAX@Z` | fail | pal3/src/free_functions.cpp:1777 | `bool Method_4D70B0(void *a1)` |
| 157 | `?PartySetupDialogProc@@YAHPAUHWND__@@IIJ@Z` | fail | pal3/src/free_functions.cpp:1789 | `int PartySetupDialogProc(HWND hDlg, UINT a2, WPARAM a3, LPARAM a4)` |
| 158 | `?ReadStageCamConfig@@YADXZ` | fail | pal3/src/free_functions.cpp:1959 | `char ReadStageCamConfig()` |
| 159 | `?Method_CC20@@YGDPAPAH@Z` | fail | pal3/src/free_functions.cpp:1988 | `char __stdcall Method_CC20(int **a1)` |
| 160 | `?Initialize_8190@@YA_NPADKZZ` | fail | pal3/src/free_functions.cpp:2068 | `bool Initialize_8190(CHAR *lpSubKey, DWORD dwDisposition)` |
| 161 | `?Initialize_06A0@@YAXPAD@Z` | fail | pal3/src/free_functions.cpp:2115 | `void Initialize_06A0(char *pszRoleDir)` |
| 162 | `?MiniGame3Update@@YGHM@Z` | fail | pal3/src/free_functions.cpp:2170 | `int __stdcall MiniGame3Update(float fVal)` |
| 163 | `?GetSaveDataManager@@YAPAXXZ` | fail | pal3/src/free_functions.cpp:2270 | `void *GetSaveDataManager()` |
| 164 | `?ActVecUninitCopy2@@YAPAHHPAH0PAPAD@Z` | fail | pal3/src/free_functions.cpp:2322 | `int *ActVecUninitCopy2(int nVal, int *p_DWORD, int *p_DWORD2, char **a4)` |
| 165 | `?ActVecUninitFill@@YAPAPADHHHPAPAD@Z` | fail | pal3/src/free_functions.cpp:2422 | `char **ActVecUninitFill(int nVal, int nVal2, int nVal3, char **a4)` |
| 166 | `?PAL3_LoadUICursor@@YIXH@Z` | fail | pal3/src/free_functions.cpp:2525 | `void PAL3_LoadUICursor(int self)` |
| 167 | `?InitUIQuadManagerSingleton@@YAXXZ` | fail | pal3/src/free_functions.cpp:2579 | `void InitUIQuadManagerSingleton()` |

## 附录 C：3 条“有定义但签名不符”（def_sig_mismatch）

| 符号 | file:line | 源码签名 | 差异 |
|---|---|---|---|
| `?FindFreeThread@CCBSystem@@QAEHHHHHHHHHH@Z` | pal3/src/Combat/CCBSystem.cpp:713 | `int CCBSystem::FindFreeThread(` | 注解9参 / 符号10参 |
| `?LogMessage@@YAPAU_iobuf@@PADZZ` | pal3/src/_link_emit.cpp:7822 | `FILE *LogMessage(char *Format)` | 源码无 ... / 符号 varargs |
| `?SetCameraTransition@CCBSystem@@QAEHHHHHHHH@Z` | pal3/src/Combat/CCBSystem.cpp:139 | `int CCBSystem::SetCameraTransition(` | 注解7参 / 符号8参 |


> 与 QA rev3 的 79 条差异：本轮按上述统一判据复跑得 **170**（166 fail +4 ok），全部在附录 B 可逐行核；若 QA 的 79 条用了更窄的签名匹配，请以附录 B 的 file:line 为准重新裁定。
