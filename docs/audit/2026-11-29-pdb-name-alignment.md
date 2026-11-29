# PDB 名层对齐：887 对同名映射 + 54 条差异分桶（#96）

> 本表/本文不含 PAL3 侧 VA。下游若需 PAL3 地址，必须按函数体/长度/调用点在 PAL3 侧重新定位。
> **定位：PDB（PAL3A.exe）只是参考；本表不写注解、不覆盖 `data/annotations/`。任何要落到 PAL3 注解的结论，都必须另出 PAL3 侧二进制证据（反汇编/字节比对）后才能改。**

生成时间：`2026-11-29T14:17:00+08:00`（rev3：按 #96 退回补 §6 十条佐证、更正 .text 与同 VA 多名字口径、对齐 §2 四行）；资产：`original/PAL3A.pdb`（经 `data/pdb/pdb_v2_export.json`，11411 函数）、`data/annotations/structs/*.json`（3545 条 methods）。

## 0. 结论

- 同名映射表：**887 条**（807 个唯一 `(类名,方法名)` 键），落 `data/status/pdb_name_alignment_20261129.json` 的 `pairs`。
- 54 条差异分桶：**同物异名 1 / 不同物 38 / 证据不足 15**。
- `qaChecklist` 第 4 条（≥10 条同物异名佐证）：**54 条地址碰撞集内只有 1 条**（§3）；另做**全库消歧后缀名扫描**，按「同类+同根名+返回型一致+参数个数一致」严格口径有 **10 条**（§6）——两类合计 11 条，均逐条给证据。
- 给 #88 的可用物有两类：①`pairs`（同名→mangled→seg/off）；②`discrepancies` 中 9 条「注解名在 PDB 另有同名函数」的硬映射（见 §5）。禁用 PDB RVA 当 PAL3 VA。

## 1. 数据与方法

**54 条的来源与口径（必须先说清局限）**：这 54 条来自 #92 seq23 的 VA 对号集合——对每条注解方法取 `off = PAL3_VA & 0x3fffff`，在 PDB `.text` 里找 `(seg=1, off)` 的函数；名字尾名不同者即入选。该映射等价于假定 PDB(PAL3A) 的 VA = `0x401000 + off`（即比 PAL3 VA 高 0x1000），**它是地址碰撞的枚举口径，不是身份映射**：#92 已实测两端 `.text`：**PDB/PAL3A `0x36fa76`（3.6MB）vs PAL3.exe `0x1685d0`（1.47MB）**（`objdump -h original/PAL3.exe`；`0x156c57` 是 PAL3A.exe 的 `.text`，见 §0b）；887 对同名函数里地址相同的只有 14 对（1.6%）；PDB 模块符号原始 proc 记录 **11412 条 → 唯一 `(seg,off)` 11411 条**，仅 1 个地址重复（`_strcmpi`/`_stricmp`），导出件按地址去重后 **0 条重复**（故 54 条不能用 ICF 别名解释）。所以本卡的任务正是把「看起来像同地址」的 54 条逐条判成三类，而不是假设它们同一。

**分桶判据（名字之外看什么）**：
1. `same_thing_diff_name`（同物异名）：PDB 类 == 注解类，且 PDB 方法尾名与注解方法名**去歧义后缀后同根**（注解侧存在 `SetRect_589c` 这类消歧名），且返回型一致。
2. `different_thing`（不同物）：满足任一硬判据——①注解 `(类,方法)` 在 PDB 另有同名函数（真对应不在本地址）；②本处 PDB 函数是 `std::*` 模板实例 / `$E##` 链接器 thunk / `scalar deleting destructor` / `type_XXXX` 折叠体，不可能与注解函数同一；③两侧类名库存互不相交（注解类不在 PDB、PDB 类不在注解）。
3. `insufficient_evidence`（证据不足）：两侧类名都存在，但缺函数体/源文件证据——**写明缺什么，不猜**。
> 说明：PDB 的模块符号记录（S_GPROC32/S_LPROC32）不携带源文件名，`data/pdb/pdb_v2_export.json` 也没有 `source_file` 字段，因此「源文件名一致」这一证据本卡用不上；可用的独立证据是：类名库存、返回型、元数（部分记录参数表解析为空，元数不可靠）、PDB 名字形态（模板/thunk）。

## 2. 分桶结果（54 条）

| 注解侧 类::方法 | PDB mangled | (seg,off) | PDB返回/注解返回 | 桶 |
|---|---|---|---|---|
| `CUtil::InitGameSystems` | `??1UIAnimate@@QAE@XZ` | (1, 1188528) | void / int | insufficient_evidence |
| `CUtil::RenderFrameY` | `?SetDisablePicDw@BtnGroup@@QAEXPBD@Z` | (1, 1189600) | void / signed __int32 | insufficient_evidence |
| `CUtil::Update` | `?GetSrcPos@UIAnimate@@QAEXUtagRECT@@@Z` | (1, 1189920) | void / BOOL | insufficient_evidence |
| `Actor::ApplyStateArray` | `?_ClickDouble@GRPinput@@QAEHK@Z` | (1, 351968) | int / int | insufficient_evidence |
| `PalScriptMgr::_CON_ReLoadScript` | `?SetRoleValue@PlayerMgr@@SAXGW4RoleValue@@H@Z` | (1, 201856) | void / void | different_thing |
| `CEffGroupNode::SetComponent` | `??_EUIAnimateCtrlEX@@UAEPAXI@Z` | (1, 746448) | type_0403 / int | different_thing |
| `PalScriptBlendTimer::IsBlendComplete` | `??0Reoccupy@@QAE@XZ` | (1, 212256) | void / int | different_thing |
| `CEffModel::~CEffModel` | `??_EUITabCtrl@@UAEPAXI@Z` | (1, 860704) | type_0403 / void * | different_thing |
| `CameraCtrl::SetAsCurrent` | `??0?$matrix@$03$00M@@QAE@ABV0@@Z` | (1, 112176) | void / void | different_thing |
| `CameraCtrl::SetupDirect` | `?IfFlag@PAL3@@SAHK@Z` | (1, 114624) | int / int | insufficient_evidence |
| `Camera::Camera` | `?texture@?$vert@M@@QAEAAV?$matrix@$01$00M@@XZ` | (1, 110208) | matrix<2,1,float> * / struct CameraCtrl * | different_thing |
| `LineupComp::SetVisible` | `?copy@std@@YAPAPAV?$primitive@$02M@@PAPAV2@00@Z` | (1, 107616) | primitive<3,float> * * / int | different_thing |
| `CCBStage::ProcShowName` | `$E48` | (1, 80224) | void / signed __int32 | different_thing |
| `SceneObj::LoadData` | `?construct@?$allocator@URC_ARG@@@std@@QAEXPAURC_ARG@@ABU3@@Z` | (1, 338144) | void / char | different_thing |
| `Scene::Destroy` | `??A?$bitset@$0DA@@std@@QAE?AVreference@01@I@Z` | (1, 138736) | std::bitset<48>::reference / void | different_thing |
| `UIScenePanel::ProcessMessage` | `?deallocate@?$allocator@UPlayerSkill@@@std@@QAEXPAXI@Z` | (1, 239872) | void / BOOL | different_thing |
| `UIScenePanel::OnMessage` | `??1?$queue@UScriptCmd@Role@@V?$deque@UScriptCmd@Role@@V?$allocator@UScriptCmd@Role@@@std@@@std@@@std@@QAE@XZ` | (1, 315328) | void / int | different_thing |
| `RoleSystem::ApproachTarget` | `??2@YAPAXI@Z` | (1, 79904) | type_0403 / char | insufficient_evidence |
| `RoleSystem::ExecScriptDataA` | `$E48` | (1, 80224) | void / int | different_thing |
| `RoleSystem::UpdateMoveInterpolation` | `?g_eGetSameFN@@YA?AW4ECBFiveNimbus@@W4ECBMagicKind@@@Z` | (1, 80064) | enum ECBFiveNimbus / float * | insufficient_evidence |
| `RoleSystem::AllocPathPage` | `?insert@?$vector@V?$primitive@$02M@@V?$allocator@V?$primitive@$02M@@@std@@@std@@QAEPAV?$primitive@$02M@@PAV3@ABV3@@Z` | (1, 103856) | primitive<3,float> * / int | different_thing |
| `UIWnd::SetRect_589c` | `?SetRect@UIWnd@@QAEXABUtagRECT@@@Z` | (1, 870556) | void / void | same_thing_diff_name |
| `UIListBox::ShouldProcessInput` | `??0?$stack@URC_ARG@@V?$deque@URC_ARG@@V?$allocator@URC_ARG@@@std@@@std@@@std@@QAE@ABV?$allocator@URC_ARG@@@1@@Z` | (1, 333504) | void / BOOL | different_thing |
| `UIListBox::RenderMagic` | `?size@?$stack@URC_ARG@@V?$deque@URC_ARG@@V?$allocator@URC_ARG@@@std@@@std@@@std@@QBEIXZ` | (1, 333552) | unsigned int / int | different_thing |
| `CEffectSystem::SetEffectVisible` | `??4_Texture_uv@@QAEAAU0@AAU0@@Z` | (1, 805776) | _Texture_uv * / void | insufficient_evidence |
| `ScriptVM::CallFunction` | `?end@?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@QAEPADXZ` | (1, 179600) | type_0470 / int | different_thing |
| `gbLightObj::GetAABBox` | `?EnableFlag@PAL3@@SAXK@Z` | (1, 177824) | void / void | insufficient_evidence |
| `gbLightObj::GetGfxManager` | `??_EgbGeomNode@@UAEPAXI@Z` | (1, 177888) | type_0403 / gbGfxManager * | different_thing |
| `gbLightObj::~gbLightObj` | `??0out_of_range@std@@QAE@ABV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@1@@Z` | (1, 141056) | void / void | different_thing |
| `RoleStatePanel::Create` | `?destroy@scScriptBlock@@QAEXXZ` | (1, 670752) | void / int | different_thing |
| `UICamera::FindNearestTarget` | `?size@?$vector@UPlayerSkill@@V?$allocator@UPlayerSkill@@@std@@@std@@QBEIXZ` | (1, 139472) | unsigned int / int | different_thing |
| `UISceneFrm::Update` | `?fill@std@@YAXPAPAV?$primitive@$02M@@0ABQAV2@@Z` | (1, 107840) | void / BOOL | different_thing |
| `UISceneFrm::OnMessage` | `?_Construct@std@@YAXPAUsCollision@@ABU2@@Z` | (1, 108080) | void / int | different_thing |
| `PalScript::Op_GetHS_Period_type` | `?UpdateMagicByLV@PlayerMgr@@SAXH_N@Z` | (1, 220112) | void / void | insufficient_evidence |
| `CG_Entry::GetCGEntry` | `?inst@?1??GetCGEntry@CG_Entry@@SAPAV1@XZ@$AV1@A` | (1, 178464) | void / CG_Entry * | different_thing |
| `NavFaceLayer::_todo_ctor` | `?GetFaceNum@NavFaceLayer@@QAEHXZ` | (1, 333184) | int / void * | insufficient_evidence |
| `ScreenEffectRingNode::~ScreenEffectRingNode` | `??_EUIDragBar@@UAEPAXI@Z` | (1, 778064) | type_0403 / CCBAIWindow * | different_thing |
| `CCBUIPanel::~CCBUIPanel` | `?destroy@?$allocator@UCOLLIDE_DATA@@@std@@QAEXPAUCOLLIDE_DATA@@@Z` | (1, 339568) | void / void | different_thing |
| `CCBUIPanel::RenderIfUnlocked` | `?_Allocate@std@@YAPAUsCollision@@HPAU2@@Z` | (1, 107744) | sCollision * / int | different_thing |
| `CCBUIPanel::OnMessage_4590` | `?fill@std@@YAXPAPAV?$primitive@$02M@@0ABQAV2@@Z` | (1, 107840) | void / int | different_thing |
| `UIEmote::HideUIBars` | `?front@?$deque@UScriptCmd@Role@@V?$allocator@UScriptCmd@Role@@@std@@@std@@QAEAAUScriptCmd@Role@@XZ` | (1, 317616) | Role::ScriptCmd * / void | different_thing |
| `CCBRoleState::InitRoleFiveMagic` | `??0?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@QAE@ABV?$allocator@D@1@@Z` | (1, 125504) | void / unsigned int | different_thing |
| `CCBRoleState::GetDeadRoleNumInForce` | `?SetIsReadFinishSave@UICoverFrm@@QAEX_N@Z` | (1, 984096) | void / char | different_thing |
| `CCBRoleState::GetActionTypeBySlot` | `?GetPal3SetUpPath@FindArc@@QAEPADXZ` | (1, 1020720) | type_0470 / int | insufficient_evidence |
| `PAL3::LoadUnlockFlags` | `?GetNpc@Scene@@QAEPAVRole@@H@Z` | (1, 316432) | Role * / char * | insufficient_evidence |
| `CCBSystem::ProcessKeyboard` | `?texture@?$vert@M@@QAEAAV?$matrix@$01$00M@@XZ` | (1, 110208) | matrix<2,1,float> * / void | insufficient_evidence |
| `UIScene::CombatCheck` | `?_Trim@?$bitset@$0DA@@std@@AAEXXZ` | (1, 140496) | void / int | different_thing |
| `UIScene::SetupRenderClip` | `?begin@?$vector@KV?$allocator@K@std@@@std@@QAEPAKXZ` | (1, 237536) | type_0422 / unsigned char | different_thing |
| `UIScene::RefreshLayout` | `?_Freeptr@?$deque@UScriptCmd@Role@@V?$allocator@UScriptCmd@Role@@@std@@@std@@IAEXPAPAUScriptCmd@Role@@@Z` | (1, 242480) | void / int | different_thing |
| `UIScene::SetProgress` | `?_Ucopy@?$vector@UPlayerSkill@@V?$allocator@UPlayerSkill@@@std@@@std@@IAEPAUPlayerSkill@@PBU3@0PAU3@@Z` | (1, 243024) | PlayerSkill * / void | different_thing |
| `gbBinkVideo::GetWidth` | `??0FightItem@@QAE@XZ` | (1, 1292048) | void / int | insufficient_evidence |
| `gbBinkVideo::CloseBinkVideo` | `$E51` | (1, 78732) | void / int | different_thing |
| `gbBinkVideo::Method` | `$E48` | (1, 80224) | void / _DWORD * | different_thing |
| `RenderTarget2::ProcessCameraPass` | `?erase@?$vector@HV?$allocator@H@std@@@std@@QAEPAHPAH@Z` | (1, 796800) | type_0474 / int | different_thing |

## 3. 同物异名桶（1 条，full evidence）

- `UIWnd::SetRect_589c` ↔ `?SetRect@UIWnd@@QAEXABUtagRECT@@@Z`（seg=1, off=870556）：同类 `UIWnd`、同根名 `SetRect`、返回型同为 `void`；注解名 `SetRect_589c` 是消歧后缀形态。**判定：同物异名（1 条）**。该条 PDB 参数个数=1、注解参数个数=1（`ABUtagRECT`）一致；返回型同为 `void`。

## 4. 独立佐证（12 条，覆盖非同名桶）

### 4.1 9 条「注解名在 PDB 另有同名函数」= 本处必为碰撞（硬证据）

| 注解侧 | 本处 PDB 函数 | 为什么是不同物 |
|---|---|---|
| `PalScriptMgr::_CON_ReLoadScript` | `?SetRoleValue@PlayerMgr@@SAXGW4RoleValue@@H@Z` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `CEffModel::~CEffModel` | `??_EUITabCtrl@@UAEPAXI@Z` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `CCBStage::ProcShowName` | `$E48` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `Scene::Destroy` | `??A?$bitset@$0DA@@std@@QAE?AVreference@01@I@Z` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `UISceneFrm::Update` | `?fill@std@@YAXPAPAV?$primitive@$02M@@0ABQAV2@@Z` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `UISceneFrm::OnMessage` | `?_Construct@std@@YAXPAUsCollision@@ABU2@@Z` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `CG_Entry::GetCGEntry` | `?inst@?1??GetCGEntry@CG_Entry@@SAPAV1@XZ@$AV1@A` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `CCBRoleState::InitRoleFiveMagic` | `??0?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@QAE@ABV?$allocator@D@1@@Z` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |
| `CCBRoleState::GetDeadRoleNumInForce` | `?SetIsReadFinishSave@UICoverFrm@@QAEX_N@Z` | 注解的 `(类,方法)` 在 PDB 同名表里有自己的记录（不在本 off），本处只是同名碰撞 |

### 4.2 3 条「落在模板/thunk/折叠体」（形态证据）

| 注解侧 | 本处 PDB 函数 | 为什么是不同物 |
|---|---|---|
| `CEffGroupNode::SetComponent` | `??_EUIAnimateCtrlEX@@UAEPAXI@Z` | PDB 名字是 `std::`/`$E`/折叠体，函数实体不属于任何注解类 |
| `LineupComp::SetVisible` | `?copy@std@@YAPAPAV?$primitive@$02M@@PAPAV2@00@Z` | PDB 名字是 `std::`/`$E`/折叠体，函数实体不属于任何注解类 |
| `SceneObj::LoadData` | `?construct@?$allocator@URC_ARG@@@std@@QAEXPAURC_ARG@@ABU3@@Z` | PDB 名字是 `std::`/`$E`/折叠体，函数实体不属于任何注解类 |

### 4.3 证据不足 15 条的缺口（不猜）

这 15 条两侧类名都存在（例如 `CUtil`、`CameraCtrl`、`RoleSystem` 在两侧都有类）。**缺的证据是函数体**：PAL3A 无 exe、PDB 不带字节，PAL3 侧的 VA 又不能反推 PAL3A 的偏移，所以既不能证同也不能证异。按要求落 `insufficient_evidence`，不写成「不同物」也不写成「同物」。

## 5. 给 #88 的消费说明

1. **可用**：`pairs` 887 条——给定注解 `(类名,方法名)`，查 PDB mangled 与 `(seg,off)`，再按 mangled 去 PAL3 侧重定位（IDA 按名字搜、或按函数体/长度/调用点匹配）。
2. **可用（碰撞桶里的真对应）**：上表 9 条 `另有同名函数` 的行——它们说明「本地址的函数不是你要的」，而注解函数在 PDB 有自己的同名记录；#88 应改用 `pairs` 里的那条。
3. **不可用**：`discrepancies` 的 `(pdb_seg,pdb_off)` 是 PAL3A 偏移，**禁止**当作 PAL3 VA；本表不提供任何 PAL3 VA。
4. **禁用按地址对号**：`off = VA & 0x3fffff` 只用于固定样本，不是映射规则。

## 6. checklist 第 4 条：同物异名佐证（54 集内 1 + 全库后缀名 10）

54 条地址碰撞集内同物异名只有 1 条（`UIWnd::SetRect_589c`，§3）。但这不等于全库只有 1 条同物异名——注解侧的消歧后缀名（`X_<VA 后缀>`）与 PDB 同类同根名之间存在更多对：

- **扫描规则**：对每条注解方法名取 `^(.*)_[0-9A-Fa-f]{2,}$` 的根名 root，在 `data/pdb/pdb_v2_export.json` 里查同 `(类名, root)`；命中 **24 个唯一 `(类,方法名)`**（早期口头说的 26 是含重复条目口径）。
- **严格口径**：返回型一致 **且** 参数个数一致 ⇒ **10 条**成立（下表）。地址不参与判定（跨构建；10 条中只有 `SetRect_589c` 与 PDB 地址恰好相同，其余 9 条地址不同），判定依据只有「所属类、根名、返回型、参数个数」四项。
- 其余 14 条不成立的原因：返回型不一致（如 PDB `unsigned char` vs 注解 `bool`、PDB `void` vs 注解 `int`）或参数个数不一致（如 PDB 3 vs 注解 2）。逐条证据在 JSON 顶层 `suffix_alias_evidence`（10 条）与 `meta.suffix_name_hits_unique=24 / suffix_alias_strict_pass=10`。

| 注解侧（消歧名） | 根名 | PDB mangled | 返回型 PDB/注解 | 参数个数 PDB/注解 |
|---|---|---|---|---|
| `UIFrameWnd::Render_3950` | `Render` | `?Render@UIFrameWnd@@UAEXXZ` | void / void | 0 / 0 |
| `LineupUI::OnMessage_7bb0` | `OnMessage` | `?OnMessage@LineupUI@@MAEHIKK@Z` | int / int | 3 / 3 |
| `UISceneMap::Render_529c80` | `Render` | `?Render@UISceneMap@@UAEXXZ` | void / void | 0 / 0 |
| `CCBStage::Update_C0A0` | `Update` | `?Update@CCBStage@@QAEXXZ` | void / void | 0 / 0 |
| `PAL_GDB::GDB_GetRoleNum_90F0` | `GDB_GetRoleNum` | `?GDB_GetRoleNum@PAL_GDB@@QAEHXZ` | int / int | 0 / 0 |
| `PAL_GDB::GDB_GetItemNum_9250` | `GDB_GetItemNum` | `?GDB_GetItemNum@PAL_GDB@@QAEHXZ` | int / int | 0 / 0 |
| `UIWnd::SetRect_589c` | `SetRect` | `?SetRect@UIWnd@@QAEXABUtagRECT@@@Z` | void / void | 1 / 1 |
| `UIListBox::Render_DEF0` | `Render` | `?Render@UIListBox@@UAEXXZ` | void / void | 0 / 0 |
| `UIListBox::OnMessage_1AA0` | `OnMessage` | `?OnMessage@UIListBox@@MAEHIKK@Z` | int / int | 3 / 3 |
| `PAL3::Render_47c260` | `Render` | `?Render@PAL3@@SAXXZ` | void / void | 0 / 0 |

> 说明：早期 §6 的「同物异名只有 1 条、凑不到 10」只在「54 条地址碰撞集」口径内成立，不能外推到全库；本版按 reviewer 要求补足 10 条全库佐证并改写本段。

## 7. 复现与边界

复现（三条关键读数，均在仓库根跑）：
1. 两二进制 `.text`：`objdump -h original/PAL3.exe | grep .text` → `001685d0`；`data/pdb/pdb_v2_export.json` 的 DBI 记录 `.text=0x36fa76`（PAL3A）。
2. 同 VA 重复：`python3 -c "import sys;sys.path.insert(0,'tools/pdb');import export_pdb2 as E;..."`（用 `E.load_streams`/`E.walk_symstream` 扫 proc 记录）→ 记录 11412、唯一 `(seg,off)` 11411、重复 1（`(1,3403728)` `_strcmpi`/`_stricmp`）；导出件按地址去重后 0 条重复。
3. §6 十条：对注解方法名取 `^(.*)_[0-9A-Fa-f]{2,}$` 根名，在 `data/pdb/pdb_v2_export.json` 按 `(类名,根名)` 查，保留「返回型一致且参数个数一致」者 → 24 命中 / 10 严格通过，逐条见 JSON `suffix_alias_evidence`。
- 分桶脚本为一次性只读脚本（读 `data/pdb/pdb_v2_export.json` + `data/annotations/structs/*.json` + `/tmp/name_mismatch.json` 的54条样本），产物先写显式路径 `/tmp/pdb_name_alignment.json` 再落到 `data/status/`，**未写库内已有 JSON**。
- 边界：`data/annotations/`、`original/`、`data/pdb/pdb_v2_export.json`、`data/status/pdb_real_vs_xml_20261129.json` 零改动；只新增本文件与 `data/status/pdb_name_alignment_20261129.json`；未跑 apply/export/codegen/probe/match。
