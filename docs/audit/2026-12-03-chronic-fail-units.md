# 长期红单元审计：229 单元时间线、长期 fail 分桶与派单建议（只读）

> 只读。产物只有本文件；未改代码、注解、基线。现场 `git status` 里 data/annotations/pipeline 的 M 是他卡在途，不由本卡产生。

## 0. 口径与数据源

| 标签 | 文件 | 单元 | ok | 总错 |
|---|---|---:|---:|---:|
| 11-26 | `data/status/archive/probe_census_after_sefmgr_20261126.json` | 229 | 158 | 630 |
| 11-27 | `data/status/archive/probe_census_after_mainpropui_20261127.json` | 230 | 159 | 618 |
| 12-02 | `data/status/archive/probe_census_20261202T150244.json` | 229 | 165 | 687 |
| now | `data/status/probe_census.json` | 229 | 182 | 415 |

- 时间线：`ok`/`fail`；`n/a` 表示该快照没有这个单元（无法判断，不按 fail/ok 计）。当前快照已由 lead clean-window 重新产出（229/182/415），不再用 n/a。
- 长期红：当前为 fail，且它出现的所有历史快照（≥2 份）都为 fail；共 46 个单元。
- 覆盖：先按单元 basename 精确匹配看板标题；匹配不到再按该单元首错代码匹配覆盖该族的卡；都无则“无直接卡”。标题取自 ledger `task/created`，表中截断 120 字符。

## 1. 229 单元时间线 + 首错 + 覆盖

| # | 单元 | 11-26 | 11-27 | 12-02 | now | 首错（now） | 覆盖 |
|---:|---|---|---|---|---|---|---|
| 1 | `pal3/src/Combat/CCBAI.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 2 | `pal3/src/Combat/CCBAIWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 3 | `pal3/src/Combat/CCBAttackSequen.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 4 | `pal3/src/Combat/CCBCamControl.cpp` | fail | fail | ok | ok |  | #222 身份正名落地（lead 亲自）：CCBCamControl/ObjectCamera 四条非 dtor 改名 + g_CCBCamControlData 尺寸 0x620（承接 #219+#220） |
| 5 | `pal3/src/Combat/CCBControl.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 6 | `pal3/src/Combat/CCBControlWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 7 | `pal3/src/Combat/CCBItemWindow.cpp` | ok | ok | ok | ok |  | #100 落地 #98 定谳：C2DSpark C2440 cast 家族 + CCBItemWindow 编译超时 |
| 8 | `pal3/src/Combat/CCBLineupWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 9 | `pal3/src/Combat/CCBMagicWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 10 | `pal3/src/Combat/CCBParabolaWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 11 | `pal3/src/Combat/CCBProtectWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 12 | `pal3/src/Combat/CCBResultWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 13 | `pal3/src/Combat/CCBRoleState.cpp` | fail | fail | fail | fail | C2440:259 'type cast' : cannot convert from 'class UIWnd' to 'void (__cdecl ** )(class UIWnd *,unsigned long)' | #56 R6批次A落地（QA复核版）：①UITitle_JDHY/Note_Item + ③CCBStage + ⑤CCBRoleState |
| 14 | `pal3/src/Combat/CCBSkillWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 15 | `pal3/src/Combat/CCBStage.cpp` | fail | fail | fail | fail | C2440:2248 '=' : cannot convert from 'int (__cdecl *)(class CCBStage *,int)' to 'unsigned long' | #361 CCBStage 672KB 大洞第 2 批：按区域图落地 ≥10 成员（步长/上界证据为准） |
| 16 | `pal3/src/Combat/CCBStageCam.cpp` | fail | fail | fail | fail | C2512:2002 'RoleCamera' : no appropriate default constructor available | #66 0x005044F0：修 codegen 把 skip 首实参当 this 的推断（收口 CCBStageCam.cpp:123 C2039） |
| 17 | `pal3/src/Combat/CCBStageEffect.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 18 | `pal3/src/Combat/CCBStageRole.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 19 | `pal3/src/Combat/CCBStageScene.cpp` | fail | fail | fail | fail | C2440:1299 '=' : cannot convert from 'void *' to 'class gbVisNode *' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 20 | `pal3/src/Combat/CCBStageShadow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 21 | `pal3/src/Combat/CCBSystem.cpp` | fail | fail | fail | fail | C2664:1662 'EditorUpdate' : cannot convert parameter 1 from 'class CCBStage *' to 'float' | #364 失败单元第 6 批：C2664 族（72 条/21 单元）三轴分组 + 修 3 个单元到 ok |
| 22 | `pal3/src/Combat/CCBUI.cpp` | ok | ok | ok | ok |  | #275 N20b 类级载体全空：CCBUI/CEffObj 等五类 dtor 符号双丢的判定与落地（≥2 条） |
| 23 | `pal3/src/Combat/CUtil.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 24 | `pal3/src/Combat/Combat.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 25 | `pal3/src/Data/PAL_GDB.cpp` | fail | fail | fail | fail | C2440:747 '=' : cannot convert from 'unsigned long [5]' to 'unsigned int *' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 26 | `pal3/src/Effect/C2DSpark.cpp` | ok | ok | ok | ok |  | #100 落地 #98 定谳：C2DSpark C2440 cast 家族 + CCBItemWindow 编译超时 |
| 27 | `pal3/src/Effect/C3DSpark.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 28 | `pal3/src/Effect/CEffCylinder.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 29 | `pal3/src/Effect/CEffExplosive.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 30 | `pal3/src/Effect/CEffGrid.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 31 | `pal3/src/Effect/CEffMeteor.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 32 | `pal3/src/Effect/CEffMgr.cpp` | fail | fail | fail | fail | C2440:623 '=' : cannot convert from 'class gbRenderEffect *' to 'unsigned long' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 33 | `pal3/src/Effect/CEffModel.cpp` | fail | fail | fail | fail | C2440:118 'return' : cannot convert from 'class CEffModel' to 'void *' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 34 | `pal3/src/Effect/CEffQuad.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 35 | `pal3/src/Effect/CEffQuake.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 36 | `pal3/src/Effect/CEffSParticle.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 37 | `pal3/src/Effect/CEffShock.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 38 | `pal3/src/Effect/CEffect.cpp` | ok | ok | ok | ok |  | #235 0x004c5850 解排 + R91 路由：回收 CEffectSystem::Create 的 L1 |
| 39 | `pal3/src/Effect/CEffectSystem.cpp` | ok | ok | ok | ok |  | #235 0x004c5850 解排 + R91 路由：回收 CEffectSystem::Create 的 L1 |
| 40 | `pal3/src/Effect/CEffgbParticle.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 41 | `pal3/src/Effect/CMeteorChain.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 42 | `pal3/src/Effect/ScreenEffect.cpp` | ok | ok | ok | ok |  | #63 2b：修 codegen 基类子对象表达式重写（箭头形接收者分派），恢复 ScreenEffectMgr 编译与 codegen rc=0 |
| 43 | `pal3/src/Effect/ScreenEffectMgr.cpp` | ok | ok | ok | ok |  | #63 2b：修 codegen 基类子对象表达式重写（箭头形接收者分派），恢复 ScreenEffectMgr 编译与 codegen rc=0 |
| 44 | `pal3/src/GameBase/Config.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 45 | `pal3/src/GameBase/GRPinput.cpp` | fail | fail | fail | fail | C2664:40 'int (struct IDirectInput8A *,int *,struct IDirectInputDevice8A ** ,unsigned long)' : cannot convert parameter 2 from 'int' to 'in | #364 失败单元第 6 批：C2664 族（72 条/21 单元）三轴分组 + 修 3 个单元到 ok |
| 46 | `pal3/src/GameBase/InputSystem.cpp` | fail | fail | fail | fail | C2036:35 'void *' : unknown size | 无直接卡 |
| 47 | `pal3/src/GameBase/Logger.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 48 | `pal3/src/GameBase/PAL3.cpp` | fail | fail | fail | fail | C2440:797 '=' : cannot convert from 'class RoleSystem *' to 'unsigned long' | #279 varargs 收尾：#270 三处未验证发射点（recover_extern_decls / 类头兜底 / PAL3.h 样本） |
| 49 | `pal3/src/GameBase/SoundContext.cpp` | fail | fail | fail | fail | C2440:39 'type cast' : cannot convert from 'class PAL_GDB *' to 'class SoundContext' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 50 | `pal3/src/GameBase/SoundSystem.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 51 | `pal3/src/MiniGame/MiniGame1.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 52 | `pal3/src/MiniGame/MiniGame3.cpp` | fail | fail | fail | fail | C2451:35 conditional expression of type 'class MiniGame3' is illegal | 无直接卡 |
| 53 | `pal3/src/Misc/ARC_PlayerAtt.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 54 | `pal3/src/Misc/AStarPathFinder.cpp` | fail | fail | fail | fail | C2556:147 'unsigned __int8 __thiscall AStarPathFinder::GetHeuristicIdx(int,int)' : overloaded function differs only by return type from 'uns | #101 按 #95 复核修正 #92 审计文档三处证据错（AStarPathFinder 实存 / .text 对调 / 3536→71） |
| 55 | `pal3/src/Misc/ArcLocaleRole.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 56 | `pal3/src/Misc/ArcPastScene.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 57 | `pal3/src/Misc/ArcSceneMonster.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 58 | `pal3/src/Misc/ArcSceneObject.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 59 | `pal3/src/Misc/Array.cpp` | fail | fail | fail | fail | C2440:535 '=' : cannot convert from 'unsigned long' to 'class NPC *' | #355 CCBStage 671,952B 未覆盖区段：区域图 + 三分类（array/arena/unreached）+ 有证据的落地 |
| 60 | `pal3/src/Misc/ArraySlots.cpp` | ok | ok | ok | ok |  | #52 PSWO 三槽归属定谳：PSWO 是否多态、0x44AB40 归 UICaption 还是 ArraySlots、0x4AF760 共享认领可否删（只读） |
| 61 | `pal3/src/Misc/BINK.cpp` | ok | ok | ok | ok |  | #274 C7「自有槽无 methods 条目」定义路由断链：CCBPanelSlot/RenderTarget/gbBinkVideo 落地 |
| 62 | `pal3/src/Misc/CCBEditor.cpp` | ok | ok | ok | ok |  | #173 globals overlaps_with 两处修正：g_CCBEditorInst 字符串→数组 + g_UIListBoxDlg 补数组（预期 frozen 33→31） |
| 63 | `pal3/src/Misc/CCBFiveNimbusWindow.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 64 | `pal3/src/Misc/CCBPanelSlot.cpp` | ok | ok | ok | ok |  | #274 C7「自有槽无 methods 条目」定义路由断链：CCBPanelSlot/RenderTarget/gbBinkVideo 落地 |
| 65 | `pal3/src/Misc/CCBUICtrl.cpp` | fail | fail | fail | fail | C2664:625 'CreateUIObj' : cannot convert parameter 1 from 'int *' to 'class CCBUI ** ' | #364 失败单元第 6 批：C2664 族（72 条/21 单元）三轴分组 + 修 3 个单元到 ok |
| 66 | `pal3/src/Misc/CCBUIPanel.cpp` | fail | fail | ok | ok |  | #207 修三单元编译错（CCBUIPanel / UIPushButton / UIScenePanel）让 7 条 L1 回到比对 |
| 67 | `pal3/src/Misc/CEffAction.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 68 | `pal3/src/Misc/CEffBink.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 69 | `pal3/src/Misc/CEffCallBack.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 70 | `pal3/src/Misc/CEffGroupNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 71 | `pal3/src/Misc/CEffObj.cpp` | ok | ok | ok | ok |  | #275 N20b 类级载体全空：CCBUI/CEffObj 等五类 dtor 符号双丢的判定与落地（≥2 条） |
| 72 | `pal3/src/Misc/CG_Entry.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 73 | `pal3/src/Misc/CIniFile.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 74 | `pal3/src/Misc/CJ_FindFile.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 75 | `pal3/src/Misc/CPK.cpp` | ok | ok | ok | ok |  | #362 `Ovl` 残留全量扫描与清理（tagCpkAudioOvl 等 live 名改名 + 历史文本标注 + 假阳性清单） |
| 76 | `pal3/src/Misc/CScreenModeNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 77 | `pal3/src/Misc/ChoseCompose.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 78 | `pal3/src/Misc/Comp_Donate.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 79 | `pal3/src/Misc/Comp_DonateUI.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 80 | `pal3/src/Misc/ComposeUI.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 81 | `pal3/src/Misc/DealData.cpp` | ok | ok | ok | ok |  | #122 DealData 17,260B（1 处）洞的逐洞定界与可建模性判定（零落地） |
| 82 | `pal3/src/Misc/EffBinkNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 83 | `pal3/src/Misc/EffCallBackNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 84 | `pal3/src/Misc/EffMultiPassNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 85 | `pal3/src/Misc/EffObjectPool.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 86 | `pal3/src/Misc/EffTargetPool.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 87 | `pal3/src/Misc/ExternalStatistics.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 88 | `pal3/src/Misc/GeomNode.cpp` | fail | fail | fail | fail | C2446:36 '==' : no conversion from 'const int' to 'class gbChain1DNode *' | #352 C2446/C2040 指针↔整数比较族（27+26 条）：形态归类 + 通用归一，不逐行改 |
| 89 | `pal3/src/Misc/Iostream_init.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 90 | `pal3/src/Misc/JusticeBookUI.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 91 | `pal3/src/Misc/LineupComp.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 92 | `pal3/src/Misc/LineupUI.cpp` | fail | fail | fail | fail | C2664:503 'void (char *,int,void ** ,class LineupUI *,unsigned long,int,int)' : cannot convert parameter 1 from 'unsigned char *' to 'char * | #364 失败单元第 6 批：C2664 族（72 条/21 单元）三轴分组 + 修 3 个单元到 ok |
| 93 | `pal3/src/Misc/MUIDialog.cpp` | ok | ok | ok | ok |  | #190 MUIDialog 1384 取证结论收口：三种 A 级全空 + 5 处间距冲突 ⇒ 从尺寸队列摘除（零落地，无 structs 写域） |
| 94 | `pal3/src/Misc/MainEquipUI.cpp` | fail | fail | fail | ok |  | #157 #123 收尾落地：UIButton.m_bBigFont BYTE→char（单行 diff + MainEquipUI scoped probe 证明 L3029 C2664 消失） |
| 95 | `pal3/src/Misc/MainPropUI.cpp` | fail | fail | fail | fail | C2065:1110 'SceneMgr_FormatStatusCaption' : undeclared identifier | 无直接卡 |
| 96 | `pal3/src/Misc/MatrixStack.cpp` | fail | fail | fail | fail | C2678:183 binary '==' : no operator defined which takes a left-hand operand of type 'class MatrixStack' (or there is no acceptable conversio | 无直接卡 |
| 97 | `pal3/src/Misc/MiniGame2Scene.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 98 | `pal3/src/Misc/NameSys.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 99 | `pal3/src/Misc/NavFaceLayer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 100 | `pal3/src/Misc/OpenBaseFile.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 101 | `pal3/src/Misc/OpenNULLFile.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 102 | `pal3/src/Misc/OpenSceneFile.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 103 | `pal3/src/Misc/PAL3VisNode.cpp` | ok | ok | ok | ok |  | #19 R4 落地：ScreenEffectMgr 成员补全与 PAL3VisNode 尺寸级联（按 #16 施工图，annotation 层） |
| 104 | `pal3/src/Misc/PalScriptAnimTimer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 105 | `pal3/src/Misc/PalScriptBlendTimer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 106 | `pal3/src/Misc/PalScriptFadeInTimer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 107 | `pal3/src/Misc/PalScriptFadeOutTimer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 108 | `pal3/src/Misc/PalScriptIdleObj.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 109 | `pal3/src/Misc/PalScriptProgressTimer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 110 | `pal3/src/Misc/PalScriptWaitObj.cpp` | ok | ok | ok | ok |  | #59 PSWO 槽身份收口：修 codegen 退出码 1（~PalScriptWaitObj 无 dtor 标记）并恢复 ScreenEffectMgr 编译 |
| 111 | `pal3/src/Misc/PalScriptWaitTimer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 112 | `pal3/src/Misc/Parent_Data.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 113 | `pal3/src/Misc/ParticleEffect.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 114 | `pal3/src/Misc/ParticleVisNode.cpp` | ok | ok | ok | ok |  | #245 adjthunk 残名批次 2：WeatherEffectNode/ParticleVisNode 等按类清零 |
| 115 | `pal3/src/Misc/PathObj.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 116 | `pal3/src/Misc/PlayerAtt.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 117 | `pal3/src/Misc/PtrArray.cpp` | ok | ok | ok | fail | C2440:527 '=' : cannot convert from 'unsigned long [5]' to 'int *' | #347 vfptr 槽位静态化成员缺定义（LNK2001）：PtrArray/TextureLib/gbVisNode 三符号收口 |
| 118 | `pal3/src/Misc/PtrVec.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 119 | `pal3/src/Misc/RenderTargetNode.cpp` | fail | fail | ok | ok |  | 无直接卡 |
| 120 | `pal3/src/Misc/RoleAtt.cpp` | fail | fail | fail | fail | C2556:74 'int __thiscall RoleAtt::OnMessage(int,int,int)' : overloaded function differs only by return type from '__int32 __thiscall RoleAt | #178 三方 vtable 归属裁决：UISceneMap / RoleAtt / 0x450DC0 与 0x56B0B4(7 槽) / 0x56B140(10 槽) 的矛盾（零落地） |
| 121 | `pal3/src/Misc/RoleCamera.cpp` | fail | fail | fail | ok |  | #281 RoleCamera C10 归因记录（doc-only，替代 #278 的落地口径） |
| 122 | `pal3/src/Misc/RoleCameraCtrl.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 123 | `pal3/src/Misc/RoleShadow.cpp` | fail | fail | ok | ok |  | 无直接卡 |
| 124 | `pal3/src/Misc/RoleStatePanel.cpp` | ok | ok | ok | ok |  | #8 修复基类投影缺陷：RoleStatePanel/UIFrameContainer 的 bases 丢失导致成员偏移 +0x2A8、sizeof 不符 |
| 125 | `pal3/src/Misc/SaleUI.cpp` | fail | fail | fail | fail | C2440:296 '=' : cannot convert from 'int' to 'int *' | #203 SaleUI m_ListBoxes 绝对偏移访问审计（只读，供 UIListBox 1288 落地决策） |
| 126 | `pal3/src/Misc/SceneInfo.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 127 | `pal3/src/Misc/SceneMapPlayer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 128 | `pal3/src/Misc/SceneObjParam.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 129 | `pal3/src/Misc/SceneProp.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 130 | `pal3/src/Misc/SceneVisNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 131 | `pal3/src/Misc/ScreenEffectNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 132 | `pal3/src/Misc/ScreenEffectRingNode.cpp` | n/a | ok | ok | ok |  | #30 R4 收口：定谳 gbVisNode+0x44 类型并消除 ScreenEffectRingNode C2039 |
| 133 | `pal3/src/Misc/ScriptPoolPage.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 134 | `pal3/src/Misc/ScriptVM.cpp` | fail | fail | fail | fail | C2660:318 '_ftol' : function does not take 0 parameters | 无直接卡 |
| 135 | `pal3/src/Misc/SkillUI.cpp` | ok | ok | fail | ok |  | 无直接卡 |
| 136 | `pal3/src/Misc/String.cpp` | ok | ok | ok | ok |  | #354 C2784（30 条 / 2 单元）`std::string` operator+ 模板签名残留：判定 + 通用归一 |
| 137 | `pal3/src/Misc/SwordUI.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 138 | `pal3/src/Misc/TaskBookUI.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 139 | `pal3/src/Misc/TextureLibDataBase.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 140 | `pal3/src/Misc/TxtFile.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 141 | `pal3/src/Misc/UI3DCtrl.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 142 | `pal3/src/Misc/UI3DModelNode.cpp` | fail | fail | fail | fail | C2440:262 '=' : cannot convert from 'char' to 'char *' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 143 | `pal3/src/Misc/UIAnimateCtrl.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 144 | `pal3/src/Misc/UIAnimateCtrlEX.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 145 | `pal3/src/Misc/UIBigMap.cpp` | fail | fail | fail | fail | C2440:282 'type cast' : cannot convert from '' to 'struct gbVec3D *(__cdecl *)(struct gbVec3D *,struct gbVec3D *)' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 146 | `pal3/src/Misc/UIButton.cpp` | fail | fail | fail | fail | C2440:99 '=' : cannot convert from 'long' to 'enum UIButton::UIBUTTON_STATE' | #157 #123 收尾落地：UIButton.m_bBigFont BYTE→char（单行 diff + MainEquipUI scoped probe 证明 L3029 C2664 消失） |
| 147 | `pal3/src/Misc/UICaption.cpp` | ok | ok | ok | ok |  | #64 PSWO 槽身份收口（重开验收）：UICaption 标量删除析构 adjustor thunk 身份 + check/match/写域四条 |
| 148 | `pal3/src/Misc/UICoverFrm.cpp` | ok | ok | ok | ok |  | #93 L1 复失归因：CCBItemWindow×3 + UICoverFrm::SetCoverTexture + C2DSpark 单元 |
| 149 | `pal3/src/Misc/UIEmote.cpp` | fail | fail | fail | fail | C2440:144 '=' : cannot convert from 'unsigned long [23]' to 'long *' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 150 | `pal3/src/Misc/UIFrameContainer.cpp` | ok | ok | ok | ok |  | #8 修复基类投影缺陷：RoleStatePanel/UIFrameContainer 的 bases 丢失导致成员偏移 +0x2A8、sizeof 不符 |
| 151 | `pal3/src/Misc/UIFrameWnd.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 152 | `pal3/src/Misc/UIGameFrm.cpp` | fail | fail | fail | fail | C2440:563 '=' : cannot convert from 'class UIScenePanel *' to 'class CCBUI *' | #20 R5 战役技术纪要：SaleUI 主锚与 MagicUI/UIGameFrm 副线的可复刻路径（docs/knowledge） |
| 153 | `pal3/src/Misc/UIGameOver.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 154 | `pal3/src/Misc/UILoadingFrm.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 155 | `pal3/src/Misc/UIMap.cpp` | ok | ok | ok | ok |  | #132 MUIDialog 尺寸修正落地设计：1288 vs 1384 直证状态 + 与 UIMap 类关系互校（零落地） |
| 156 | `pal3/src/Misc/UIParabolaCtrl.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 157 | `pal3/src/Misc/UIParticle.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 158 | `pal3/src/Misc/UIProgressBar.cpp` | ok | ok | ok | ok |  | #257 #257 修正 UIProgressBar 0x00439110 的 product_of 非法地址（9 位 → 0x00439130） |
| 159 | `pal3/src/Misc/UIPushButton.cpp` | fail | fail | ok | ok |  | #299 gbLightObj::ProcessFrame 与 UIPUSHBUTTON_STATE 枚举：两个 C 错误根因取证（只读） |
| 160 | `pal3/src/Misc/UIRoleDialog.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 161 | `pal3/src/Misc/UIRoleSelect.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 162 | `pal3/src/Misc/UIRoleSelectDialog.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 163 | `pal3/src/Misc/UISceneFace.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 164 | `pal3/src/Misc/UISceneFrm.cpp` | fail | fail | ok | ok |  | #172 UISceneFrm.m_map 1012 vs UISceneMap 1108 矛盾定谳：窄类型 / m_face 偏移标错 / 空洞未建模 三假说取证 |
| 165 | `pal3/src/Misc/UISceneMap.cpp` | ok | ok | ok | ok |  | #178 三方 vtable 归属裁决：UISceneMap / RoleAtt / 0x450DC0 与 0x56B0B4(7 槽) / 0x56B140(10 槽) 的矛盾（零落地） |
| 166 | `pal3/src/Misc/UIScenePanel.cpp` | fail | fail | ok | ok |  | #207 修三单元编译错（CCBUIPanel / UIPushButton / UIScenePanel）让 7 条 L1 回到比对 |
| 167 | `pal3/src/Misc/UIScrollBar.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 168 | `pal3/src/Misc/UITabCtrl.cpp` | fail | fail | fail | fail | C2065:21 'MEMORY' : undeclared identifier | 无直接卡 |
| 169 | `pal3/src/Misc/UITextArea.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 170 | `pal3/src/Misc/UITitle.cpp` | ok | ok | ok | ok |  | #76 未登记全局取址降级：off_56F314 触发 C2109 的定谳与修复（单点收口 UITitle_JDHY） |
| 171 | `pal3/src/Misc/UITitle_ArcSave.cpp` | fail | fail | fail | fail | C2059:91 syntax error : ')' | #336 生成器缺陷：复合赋值被拆成 `+ =`（C2059）——定位规则并修，ok≥180、sum 下降 |
| 172 | `pal3/src/Misc/UITitle_BBTY.cpp` | fail | fail | fail | fail | C2664:75 'void (char *,int,struct tagRECT *,class UITitle_BBTY *)' : cannot convert parameter 1 from 'unsigned char *' to 'char *' | #364 失败单元第 6 批：C2664 族（72 条/21 单元）三轴分组 + 修 3 个单元到 ok |
| 173 | `pal3/src/Misc/UITitle_JDHY.cpp` | fail | fail | fail | ok |  | #76 未登记全局取址降级：off_56F314 触发 C2109 的定谳与修复（单点收口 UITitle_JDHY） |
| 174 | `pal3/src/Misc/UITitle_QCYM.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 175 | `pal3/src/Misc/UITitle_XJTM.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 176 | `pal3/src/Misc/UITitle_YXXX.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 177 | `pal3/src/Misc/VideoPlayer.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 178 | `pal3/src/Misc/WeatherEffectNode.cpp` | ok | ok | ok | ok |  | #245 adjthunk 残名批次 2：WeatherEffectNode/ParticleVisNode 等按类清零 |
| 179 | `pal3/src/Misc/_Console.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 180 | `pal3/src/Misc/_Texture_Info.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 181 | `pal3/src/Misc/gbBinkVideo.cpp` | fail | fail | fail | fail | C2440:1426 '=' : cannot convert from 'void' to 'int' | #274 C7「自有槽无 methods 条目」定义路由断链：CCBPanelSlot/RenderTarget/gbBinkVideo 落地 |
| 182 | `pal3/src/Misc/gbCamera.cpp` | fail | fail | fail | ok |  | #278 C10 布局冲突：RoleCamera 两个成员落入 gbCamera 子对象区，裁决并落地 |
| 183 | `pal3/src/Misc/gbChain1DNode.cpp` | fail | fail | fail | ok |  | #309 清理未记录的错归属改动 + `[D] FAIL` 两类（gbChain1DNode / gbLightObj） |
| 184 | `pal3/src/Misc/gbLightObj.cpp` | ok | ok | fail | ok |  | #309 清理未记录的错归属改动 + `[D] FAIL` 两类（gbChain1DNode / gbLightObj） |
| 185 | `pal3/src/Misc/gbMatrixStack.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 186 | `pal3/src/Misc/gbOBBox.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 187 | `pal3/src/Misc/gbSound2DNode.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 188 | `pal3/src/Misc/gbVec3D.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 189 | `pal3/src/Misc/s_RoleState.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 190 | `pal3/src/Misc/scAsmDecoder.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 191 | `pal3/src/Misc/sg_emission_control.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 192 | `pal3/src/Misc/sg_emitter.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 193 | `pal3/src/Misc/tagPlayerSet.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 194 | `pal3/src/Render/RenderTarget.cpp` | fail | fail | fail | ok |  | #274 C7「自有槽无 methods 条目」定义路由断链：CCBPanelSlot/RenderTarget/gbBinkVideo 落地 |
| 195 | `pal3/src/Render/RenderTarget2.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 196 | `pal3/src/Render/RenderTarget3.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 197 | `pal3/src/Render/TextureLib.cpp` | ok | ok | ok | ok |  | #347 vfptr 槽位静态化成员缺定义（LNK2001）：PtrArray/TextureLib/gbVisNode 三符号收口 |
| 198 | `pal3/src/Role/Actor.cpp` | fail | fail | fail | fail | C2664:2331 'LoadAudioFromFile' : cannot convert parameter 2 from 'int' to 'struct _iobuf *' | #364 失败单元第 6 批：C2664 族（72 条/21 单元）三轴分组 + 修 3 个单元到 ok |
| 199 | `pal3/src/Role/NPC.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 200 | `pal3/src/Role/Object3D.cpp` | fail | fail | fail | ok |  | 无直接卡 |
| 201 | `pal3/src/Role/ObjectCamera.cpp` | ok | ok | ok | ok |  | #222 身份正名落地（lead 亲自）：CCBCamControl/ObjectCamera 四条非 dtor 改名 + g_CCBCamControlData 尺寸 0x620（承接 #219+#220） |
| 202 | `pal3/src/Role/Role.cpp` | ok | ok | ok | ok |  | #281 RoleCamera C10 归因记录（doc-only，替代 #278 的落地口径） |
| 203 | `pal3/src/Role/RoleSystem.cpp` | fail | fail | fail | fail | C2679:1141 binary '=' : no operator defined which takes a right-hand operand of type 'const double' (or there is no acceptable conversion) | 无直接卡 |
| 204 | `pal3/src/Scene/Camera.cpp` | fail | fail | fail | ok |  | #281 RoleCamera C10 归因记录（doc-only，替代 #278 的落地口径） |
| 205 | `pal3/src/Scene/CameraCtrl.cpp` | fail | fail | fail | fail | C2440:236 '=' : cannot convert from 'float' to 'float *' | #356 C2440 113 条（最大错误族）：分族表 + 至少一族归一 −10 条，注解根因交回 |
| 206 | `pal3/src/Scene/CameraSystem.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 207 | `pal3/src/Scene/Scene.cpp` | fail | fail | fail | fail | C2446:65 '<' : no conversion from 'void *' to 'int' | #207 修三单元编译错（CCBUIPanel / UIPushButton / UIScenePanel）让 7 条 L1 回到比对 |
| 208 | `pal3/src/Scene/SceneObj.cpp` | fail | fail | fail | fail | C2446:215 '==' : no conversion from 'char *' to 'unsigned char *' | #352 C2446/C2040 指针↔整数比较族（27+26 条）：形态归类 + 通用归一，不逐行改 |
| 209 | `pal3/src/Script/PalScript.cpp` | fail | fail | fail | fail | C2664:635 'CopyFrom' : cannot convert parameter 2 from 'char [5]' to 'unsigned long *' | #59 PSWO 槽身份收口：修 codegen 退出码 1（~PalScriptWaitObj 无 dtor 标记）并恢复 ScreenEffectMgr 编译 |
| 210 | `pal3/src/Script/PalScriptMgr.cpp` | fail | fail | fail | fail | C2664:109 'SetAt' : cannot convert parameter 1 from 'void *' to 'int' | #364 失败单元第 6 批：C2664 族（72 条/21 单元）三轴分组 + 修 3 个单元到 ok |
| 211 | `pal3/src/Script/ScriptSystem.cpp` | fail | fail | fail | fail | C2446:101 '<' : no conversion from 'void *' to 'int' | #156 F3 族落地：ScriptSystemData 0x100c 类型修正（单字段 diff + card_gate 三段证明 9 条错误下降） |
| 212 | `pal3/src/UI/EquipUI.cpp` | fail | fail | fail | fail | C2664:1695 'void (char *,int,int *,class EquipUI *)' : cannot convert parameter 1 from 'unsigned char *' to 'char *' | #157 #123 收尾落地：UIButton.m_bBigFont BYTE→char（单行 diff + MainEquipUI scoped probe 证明 L3029 C2664 消失） |
| 213 | `pal3/src/UI/MagicUI.cpp` | ok | ok | ok | ok |  | #191 MagicUI 8,800B 两族证据落盘（doc-only 承接 #187，零落地） |
| 214 | `pal3/src/UI/PropUI.cpp` | fail | fail | fail | fail | C2440:864 'type cast' : cannot convert from 'char *' to 'enum UIButton::UIBUTTON_STATE' | #194 UIListBox 72→1288 落地（A9 九成员 + PropUI 定界，SaleUI 排除）【补齐 qaRequired 版】 |
| 215 | `pal3/src/UI/StateUI.cpp` | fail | fail | fail | fail | C2660:1266 'RenderObjectScene' : function does not take 3 parameters | #114 StateUI 12,139B（6 处）洞的逐洞定界与可建模性判定 |
| 216 | `pal3/src/UI/UICamera.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 217 | `pal3/src/UI/UICursor.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 218 | `pal3/src/UI/UIDialog.cpp` | ok | ok | ok | ok |  | #190 MUIDialog 1384 取证结论收口：三种 A 级全空 + 5 处间距冲突 ⇒ 从尺寸队列摘除（零落地，无 structs 写域） |
| 219 | `pal3/src/UI/UIItem.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 220 | `pal3/src/UI/UILBColumn.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 221 | `pal3/src/UI/UIListBox.cpp` | fail | fail | ok | ok |  | #204 UIListBox 基类改名 `UIListBoxBase` 影响面清单（21 继承类 bases 逐类核对，只读） |
| 222 | `pal3/src/UI/UIManager.cpp` | fail | fail | fail | fail | C2039:108 'type' : is not a member of 'gbFogParam' | #320 失败单元第二批：C2664 ABI 与 C2039 缺声明两条通用修（ok 170→≥173） |
| 223 | `pal3/src/UI/UINote.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 224 | `pal3/src/UI/UIQuadManager.cpp` | ok | ok | ok | ok |  | #283 #283 UIQuadManager::atexit 实参签名归因修（InitUIQuadManagerSingleton 应零参） |
| 225 | `pal3/src/UI/UIRenderObj.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 226 | `pal3/src/UI/UIScene.cpp` | fail | fail | fail | fail | C2660:95 'Normalize' : function does not take 1 parameters | #207 修三单元编译错（CCBUIPanel / UIPushButton / UIScenePanel）让 7 条 L1 回到比对 |
| 227 | `pal3/src/UI/UIWnd.cpp` | ok | ok | ok | ok |  | 无直接卡 |
| 228 | `pal3/src/free_functions.cpp` | fail | fail | fail | fail | C2446:1511 '<' : no conversion from 'void *' to 'int' | #229 占位名正名：free_functions.h 残留 15 个 sub_/_todo_ 逐条取证改名 |
| 229 | `pal3/src/globals.cpp` | fail | fail | fail | ok |  | #263 D 线收尾：functions.json 26 条 + globals.json 16 条 declaration_only 逐条定属性 |

## 2. 长期红分桶（错误族，≥3 单元；同一单元可属多族）

| 族 | chronic 单元数 | chronic 全错误数 | 代表 1 | 代表 2 | 代表 3 |
|---|---:|---:|---|---|---|
| C2440 | 29 | 109 | `pal3/src/Combat/CCBRoleState.cpp:259` — `C2440` 'type cast' : cannot convert from 'class UIWnd' to 'void (__cdecl ** )(class UIW | `pal3/src/Combat/CCBStage.cpp:2248` — `C2440` '=' : cannot convert from 'int (__cdecl *)(class CCBStage *,int)' to 'unsigned l | `pal3/src/Combat/CCBStageScene.cpp:1299` — `C2440` '=' : cannot convert from 'void *' to 'class gbVisNode *' |
| C2664 | 21 | 74 | `pal3/src/Combat/CCBSystem.cpp:1662` — `C2664` 'EditorUpdate' : cannot convert parameter 1 from 'class CCBStage *' to 'float' | `pal3/src/GameBase/GRPinput.cpp:40` — `C2664` 'int (struct IDirectInput8A *,int *,struct IDirectInputDevice8A ** ,unsigned lon | `pal3/src/GameBase/InputSystem.cpp:50` — `C2664` 'SetAt' : cannot convert parameter 1 from 'void *' to 'int' |
| C2446 | 8 | 27 | `pal3/src/Combat/CCBSystem.cpp:2985` — `C2446` '!=' : no conversion from 'int (__thiscall CCBSystem::*)(int,class tagCmdData *) | `pal3/src/Misc/GeomNode.cpp:36` — `C2446` '==' : no conversion from 'const int' to 'class gbChain1DNode *' | `pal3/src/Misc/SaleUI.cpp:8967` — `C2446` '>=' : no conversion from 'const int' to 'unsigned long *' |
| C2040 | 7 | 26 | `pal3/src/Combat/CCBSystem.cpp:2985` — `C2040` '!=' : 'int (__cdecl *)(class CCBSystem *,int,class tagCmdData *)' differs in le | `pal3/src/Misc/GeomNode.cpp:36` — `C2040` '==' : 'class gbChain1DNode *' differs in levels of indirection from 'const int' | `pal3/src/Misc/SaleUI.cpp:8967` — `C2040` '>=' : 'unsigned long *' differs in levels of indirection from 'const int' |
| C2109 | 7 | 23 | `pal3/src/Combat/CCBStage.cpp:7414` — `C2109` subscript requires array or pointer type | `pal3/src/GameBase/PAL3.cpp:802` — `C2109` subscript requires array or pointer type | `pal3/src/Misc/ScriptVM.cpp:348` — `C2109` subscript requires array or pointer type |
| C2065 | 11 | 22 | `pal3/src/Combat/CCBStage.cpp:10025` — `C2065` 'aWd' : undeclared identifier | `pal3/src/Combat/CCBSystem.cpp:2968` — `C2065` 'aPal3CombatSyst' : undeclared identifier | `pal3/src/Data/PAL_GDB.cpp:1046` — `C2065` 'index_0' : undeclared identifier |
| C2660 | 6 | 16 | `pal3/src/Combat/CCBStage.cpp:10204` — `C2660` 'Destroy' : function does not take 1 parameters | `pal3/src/GameBase/PAL3.cpp:1288` — `C2660` 'ReadSectionAsInt' : function does not take 4 parameters | `pal3/src/Misc/ScriptVM.cpp:318` — `C2660` '_ftol' : function does not take 0 parameters |
| C2059 | 4 | 13 | `pal3/src/Misc/CCBUICtrl.cpp:636` — `C2059` syntax error : ')' | `pal3/src/Misc/UIGameFrm.cpp:573` — `C2059` syntax error : ')' | `pal3/src/Misc/UITitle_ArcSave.cpp:91` — `C2059` syntax error : ')' |
| C2653 | 4 | 6 | `pal3/src/Combat/CCBStage.cpp:10204` — `C2653` 'UISystem' : is not a class or namespace name | `pal3/src/Misc/UIGameFrm.cpp:566` — `C2653` 'UIScenePanel' : is not a class or namespace name | `pal3/src/Script/PalScriptMgr.cpp:3422` — `C2653` 'UIListBox' : is not a class or namespace name |
| C2039 | 3 | 6 | `pal3/src/Misc/UIGameFrm.cpp:566` — `C2039` 'UIScenePanel' : is not a member of 'CCBUI' | `pal3/src/Script/PalScript.cpp:2893` — `C2039` 'ProcessKeyboard_2' : is not a member of 'InputSystem' | `pal3/src/UI/UIManager.cpp:108` — `C2039` 'type' : is not a member of 'gbFogParam' |
| C2102 | 4 | 5 | `pal3/src/GameBase/PAL3.cpp:1469` — `C2102` '&' requires l-value | `pal3/src/Misc/SaleUI.cpp:755` — `C2102` '&' requires l-value | `pal3/src/Script/PalScript.cpp:4535` — `C2102` '&' requires l-value |
| C2297 | 3 | 4 | `pal3/src/GameBase/PAL3.cpp:3253` — `C2297` '*' : illegal, right operand has type 'char *' | `pal3/src/Misc/Array.cpp:945` — `C2297` '+=' : illegal, right operand has type 'class ScriptSystem *' | `pal3/src/free_functions.cpp:8133` — `C2297` '+=' : illegal, right operand has type 'char *' |

未进入这 12 个桶的 chronic 单元（首错族 <3 单元）：

| 单元 | 首错 | 单元 | 首错 |
|---|---|---|---|
| `pal3/src/Combat/CCBStageCam.cpp` | `C2512:2002` | `pal3/src/GameBase/InputSystem.cpp` | `C2036:35` |
| `pal3/src/MiniGame/MiniGame3.cpp` | `C2451:35` | `pal3/src/Misc/AStarPathFinder.cpp` | `C2556:147` |
| `pal3/src/Misc/MatrixStack.cpp` | `C2678:183` | `pal3/src/Misc/RoleAtt.cpp` | `C2556:74` |
| `pal3/src/Role/RoleSystem.cpp` | `C2679:1141` |  | |

## 3. 下一批最该派的 5 张卡（按 chronic 全错误数排序）

### 建议 1：C2440（109 条 / 29 单元）

- 单元：`pal3/src/Combat/CCBRoleState.cpp, pal3/src/Combat/CCBStage.cpp, pal3/src/Combat/CCBStageScene.cpp, pal3/src/Combat/CCBSystem.cpp, pal3/src/Data/PAL_GDB.cpp, pal3/src/Effect/CEffMgr.cpp, pal3/src/Effect/CEffModel.cpp, pal3/src/GameBase/GRPinput.cpp…`。
- 动作：指针级标错+全局≡成员别名族；#356 已分五族、0 落地，#357 已落别名机制。下一张按 #356 §3 每族选 3–5 个代表单元做注解级修，不再用 stage5 文本归一。
- 预计影响：上限 ok +29 / sum −109；按 3–5 单元/批时 ok +3~5、sum −15~30。

### 建议 2：C2664（74 条 / 21 单元）

- 单元：`pal3/src/Combat/CCBSystem.cpp, pal3/src/GameBase/GRPinput.cpp, pal3/src/GameBase/InputSystem.cpp, pal3/src/Misc/CCBUICtrl.cpp, pal3/src/Misc/LineupUI.cpp, pal3/src/Misc/SaleUI.cpp, pal3/src/Misc/ScriptVM.cpp, pal3/src/Misc/UIBigMap.cpp…`。
- 动作：签名形参类型错/实参类型错；#364 的 F1（IDA 内建类型拼写）已修、Scene.cpp 20→0，但 #364 未达 185/400。下一张继续 F2 有符号性、F3 指针层级，按 3 单元/批。
- 预计影响：上限 ok +21 / sum −74；按 3–5 单元/批时 ok +3~5、sum −15~30。

### 建议 3：C2446（27 条 / 8 单元）

- 单元：`pal3/src/Combat/CCBSystem.cpp, pal3/src/Misc/GeomNode.cpp, pal3/src/Misc/SaleUI.cpp, pal3/src/Scene/Scene.cpp, pal3/src/Scene/SceneObj.cpp, pal3/src/Script/PalScript.cpp, pal3/src/Script/ScriptSystem.cpp, pal3/src/free_functions.cpp`。
- 动作：成员/变量未声明、隐式声明；#352 三层取证后判 0 生成器修复，A+B16 站、C4 站待注解卡。下一张按 #352 §4 的 A/B/C 分组派。
- 预计影响：上限 ok +8 / sum −27；按 3–5 单元/批时 ok +3~5、sum −15~30。

### 建议 4：C2040（26 条 / 7 单元）

- 单元：`pal3/src/Combat/CCBSystem.cpp, pal3/src/Misc/GeomNode.cpp, pal3/src/Misc/SaleUI.cpp, pal3/src/Scene/Scene.cpp, pal3/src/Script/PalScript.cpp, pal3/src/Script/ScriptSystem.cpp, pal3/src/free_functions.cpp`。
- 动作：同 C2446 的“表达式必须含 bool 或函数指针”族；#352 已判 0 生成器修复，与 C2446 合并为一张注解卡，先做 A+B 组。
- 预计影响：上限 ok +7 / sum −26；按 3–5 单元/批时 ok +3~5、sum −15~30。

### 建议 5：C2109（23 条 / 7 单元）

- 单元：`pal3/src/Combat/CCBStage.cpp, pal3/src/GameBase/PAL3.cpp, pal3/src/Misc/ScriptVM.cpp, pal3/src/Misc/UIBigMap.cpp, pal3/src/Misc/UITabCtrl.cpp, pal3/src/Role/RoleSystem.cpp, pal3/src/Script/PalScriptMgr.cpp`。
- 动作：字面量下标/整型字面量形；#338 曾把 42 清到 23，doc 记“当前 0”，但当前 census 仍有 23 条/7 单元。下一张先复测 #338 后是否复失，再决定复清。
- 预计影响：上限 ok +7 / sum −23；按 3–5 单元/批时 ok +3~5、sum −15~30。

## 4. 复现命令

```bash
python3 /tmp/gen_369b.py
python3 - <<'PY'
import json
for p in ["data/status/archive/probe_census_after_sefmgr_20261126.json","data/status/archive/probe_census_after_mainpropui_20261127.json","data/status/archive/probe_census_20261202T150244.json","data/status/probe_census.json"]:
 d=json.load(open(p))["s2"];print(p,d["total"],d["ok"],sum(len(r["errors"]) for r in d["results"]))
PY
```
