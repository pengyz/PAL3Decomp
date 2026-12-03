# `unit_not_linked` 381 条：符号→单元→首错清单 + Top10 解锁候选

- 数据源：`data/status/link_unresolved_buckets.json → buckets.unit_not_linked`（381 条，未解析 999 的桶之一）。
- 单元状态/首错：`data/status/probe_census.json`（generated_at `2026-12-03T23:47:16`，S2 152/229 ok，fail_own 77）。
- 归属口径：取 bucket 条目的 `definition`（`pal3/src/...cpp:line`）冒号前的单元；`unit_status` 与 `first_error` 取该单元在 census 的 `status` 与 `errors[0]`。
- 只读：未改注解/生成器，未跑 codegen/match；本清单是现状快照，不声称修复。

## 1. 总览

| 指标 | 值 |
|---|---|
| 符号 | 381 |
| 所属失败单元 | 36 |
| 首错错误码族 | 10 |
| 当前 census | 152/229 ok / 77 own-fail |

381 条符号全部落在当前 `status=fail` 的单元；没有 `unknown` 归属。按首错错误码聚合见 §3；按单元聚合见 §2。

## 2. 失败单元与首错（36 个）

| # | 单元 | 符号数 | 单元错误数 | 首错码 | 首错位置 | 首错原文 | 成本 |
|---|---|---:|---:|---|---|---|---|
| 1 | `pal3/src/free_functions.cpp` | 46 | 42 | C2446 | `pal3/src/free_functions.cpp:1511` | '<' : no conversion from 'void *' to 'int' | 高 |
| 2 | `pal3/src/Combat/CCBRoleState.cpp` | 41 | 10 | C2039 | `pal3/src/Combat/CCBRoleState.cpp:238` | 'Destroy2' : is not a member of 'UICaption' | 中 |
| 3 | `pal3/src/UI/UIScene.cpp` | 29 | 5 | C2660 | `pal3/src/UI/UIScene.cpp:95` | 'Normalize' : function does not take 1 parameters | 中 |
| 4 | `pal3/src/Scene/CameraCtrl.cpp` | 22 | 8 | C2440 | `pal3/src/Scene/CameraCtrl.cpp:236` | '=' : cannot convert from 'float' to 'float *' | 中 |
| 5 | `pal3/src/Combat/CCBStage.cpp` | 21 | 31 | C2440 | `pal3/src/Combat/CCBStage.cpp:2030` | '=' : cannot convert from 'unsigned char *' to 'char *' | 高 |
| 6 | `pal3/src/Role/RoleSystem.cpp` | 20 | 21 | C2679 | `pal3/src/Role/RoleSystem.cpp:1141` | binary '=' : no operator defined which takes a right-hand operand of type 'const double' (or there is no acceptable conversion) | 高 |
| 7 | `pal3/src/Misc/CCBUICtrl.cpp` | 18 | 18 | C2065 | `pal3/src/Misc/CCBUICtrl.cpp:599` | 'g_bCCBDisplayInitialized' : undeclared identifier | 高 |
| 8 | `pal3/src/Script/PalScript.cpp` | 18 | 24 | C2664 | `pal3/src/Script/PalScript.cpp:635` | 'CopyFrom' : cannot convert parameter 2 from 'char [5]' to 'unsigned long *' | 高 |
| 9 | `pal3/src/Role/Actor.cpp` | 15 | 1 | C2664 | `pal3/src/Role/Actor.cpp:2324` | 'LoadAudioFromFile' : cannot convert parameter 2 from 'struct _iobuf *' to 'int' | 低 |
| 10 | `pal3/src/UI/StateUI.cpp` | 15 | 4 | C2660 | `pal3/src/UI/StateUI.cpp:1266` | 'RenderObjectScene' : function does not take 3 parameters | 中 |
| 11 | `pal3/src/Combat/CCBSystem.cpp` | 14 | 9 | C2065 | `pal3/src/Combat/CCBSystem.cpp:594` | 'stru_5D550C' : undeclared identifier | 中 |
| 12 | `pal3/src/Data/PAL_GDB.cpp` | 12 | 3 | C2440 | `pal3/src/Data/PAL_GDB.cpp:747` | '=' : cannot convert from 'unsigned long [5]' to 'unsigned int *' | 低 |
| 13 | `pal3/src/Misc/RoleAtt.cpp` | 9 | 4 | C2039 | `pal3/src/Misc/RoleAtt.cpp:40` | 'BBB0' : is not a member of 'UIFrameWnd' | 中 |
| 14 | `pal3/src/Misc/UIBigMap.cpp` | 9 | 30 | C2440 | `pal3/src/Misc/UIBigMap.cpp:282` | 'type cast' : cannot convert from '' to 'struct gbVec3D *(__cdecl *)(struct gbVec3D *,struct gbVec3D *)' | 高 |
| 15 | `pal3/src/Misc/PtrArray.cpp` | 8 | 2 | C2440 | `pal3/src/Misc/PtrArray.cpp:527` | '=' : cannot convert from 'unsigned long [5]' to 'int *' | 低 |
| 16 | `pal3/src/Effect/CEffMgr.cpp` | 8 | 5 | C2440 | `pal3/src/Effect/CEffMgr.cpp:623` | '=' : cannot convert from 'class gbRenderEffect *' to 'unsigned long' | 中 |
| 17 | `pal3/src/Scene/Scene.cpp` | 7 | 2 | C2446 | `pal3/src/Scene/Scene.cpp:65` | '<' : no conversion from 'void *' to 'int' | 低 |
| 18 | `pal3/src/Misc/LineupUI.cpp` | 7 | 16 | C2039 | `pal3/src/Misc/LineupUI.cpp:66` | 'Destroy2' : is not a member of 'UICaption' | 高 |
| 19 | `pal3/src/Misc/UIGameFrm.cpp` | 6 | 10 | C2440 | `pal3/src/Misc/UIGameFrm.cpp:565` | '=' : cannot convert from 'class UIScenePanel *' to 'class CCBUI *' | 中 |
| 20 | `pal3/src/GameBase/GRPinput.cpp` | 6 | 15 | C2664 | `pal3/src/GameBase/GRPinput.cpp:40` | 'int (struct IDirectInput8A *,int *,struct IDirectInputDevice8A ** ,unsigned long)' : cannot convert parameter 2 from 'int' to 'int *' | 高 |
| 21 | `pal3/src/GameBase/PAL3.cpp` | 6 | 20 | C2440 | `pal3/src/GameBase/PAL3.cpp:798` | '=' : cannot convert from 'class RoleSystem *' to 'unsigned long' | 高 |
| 22 | `pal3/src/Script/PalScriptMgr.cpp` | 5 | 6 | C2664 | `pal3/src/Script/PalScriptMgr.cpp:109` | 'SetAt' : cannot convert parameter 1 from 'void *' to 'int' | 中 |
| 23 | `pal3/src/Misc/MainPropUI.cpp` | 5 | 25 | C2039 | `pal3/src/Misc/MainPropUI.cpp:657` | 'Destroy2' : is not a member of 'UICaption' | 高 |
| 24 | `pal3/src/Scene/SceneObj.cpp` | 4 | 2 | C2446 | `pal3/src/Scene/SceneObj.cpp:215` | '==' : no conversion from 'char *' to 'unsigned char *' | 低 |
| 25 | `pal3/src/UI/EquipUI.cpp` | 4 | 2 | C2664 | `pal3/src/UI/EquipUI.cpp:1695` | 'void (char *,int,int *,class EquipUI *)' : cannot convert parameter 1 from 'unsigned char *' to 'char *' | 低 |
| 26 | `pal3/src/Misc/Array.cpp` | 4 | 2 | C2440 | `pal3/src/Misc/Array.cpp:535` | '=' : cannot convert from 'unsigned long' to 'class NPC *' | 低 |
| 27 | `pal3/src/UI/PropUI.cpp` | 4 | 3 | C2440 | `pal3/src/UI/PropUI.cpp:864` | 'type cast' : cannot convert from 'char *' to 'enum UIButton::UIBUTTON_STATE' | 低 |
| 28 | `pal3/src/Script/ScriptSystem.cpp` | 4 | 15 | C2446 | `pal3/src/Script/ScriptSystem.cpp:101` | '<' : no conversion from 'void *' to 'int' | 高 |
| 29 | `pal3/src/Misc/MatrixStack.cpp` | 3 | 2 | C2678 | `pal3/src/Misc/MatrixStack.cpp:183` | binary '==' : no operator defined which takes a left-hand operand of type 'class MatrixStack' (or there is no acceptable conversion) | 低 |
| 30 | `pal3/src/Misc/UITabCtrl.cpp` | 3 | 3 | C2065 | `pal3/src/Misc/UITabCtrl.cpp:21` | 'MEMORY' : undeclared identifier | 低 |
| 31 | `pal3/src/Combat/CCBStageCam.cpp` | 2 | 1 | C2512 | `pal3/src/Combat/CCBStageCam.cpp:2002` | 'RoleCamera' : no appropriate default constructor available | 低 |
| 32 | `pal3/src/Misc/SaleUI.cpp` | 2 | 70 | C2039 | `pal3/src/Misc/SaleUI.cpp:225` | 'Destroy2' : is not a member of 'UICaption' | 高 |
| 33 | `pal3/src/Misc/UITitle_BBTY.cpp` | 1 | 1 | C2664 | `pal3/src/Misc/UITitle_BBTY.cpp:75` | 'void (char *,int,struct tagRECT *,class UITitle_BBTY *)' : cannot convert parameter 1 from 'unsigned char *' to 'char *' | 低 |
| 34 | `pal3/src/Effect/CEffModel.cpp` | 1 | 2 | C2440 | `pal3/src/Effect/CEffModel.cpp:118` | 'return' : cannot convert from 'class CEffModel' to 'void *' | 低 |
| 35 | `pal3/src/GameBase/InputSystem.cpp` | 1 | 4 | C2036 | `pal3/src/GameBase/InputSystem.cpp:35` | 'void *' : unknown size | 中 |
| 36 | `pal3/src/Misc/UIButton.cpp` | 1 | 5 | C2440 | `pal3/src/Misc/UIButton.cpp:99` | '=' : cannot convert from 'long' to 'enum UIButton::UIBUTTON_STATE' | 中 |

成本口径：该单元 census 错误数 ≤3=低、≤10=中、>10=高；只作派单排序，不是修复工时。

## 3. 按错误码聚合：一处同类修法能解锁多少符号

| 错误码 | 符号数 | 涉及单元 | 样例位置 | 样例原文 |
|---|---:|---:|---|---|
| C2440 | 102 | 12 | `pal3/src/Effect/CEffMgr.cpp:623` | '=' : cannot convert from 'class gbRenderEffect *' to 'unsigned long' |
| C2039 | 64 | 5 | `pal3/src/Combat/CCBRoleState.cpp:238` | 'Destroy2' : is not a member of 'UICaption' |
| C2446 | 61 | 4 | `pal3/src/free_functions.cpp:1511` | '<' : no conversion from 'void *' to 'int' |
| C2664 | 49 | 6 | `pal3/src/GameBase/GRPinput.cpp:40` | 'int (struct IDirectInput8A *,int *,struct IDirectInputDevice8A ** ,unsigned long)' : cannot convert parameter 2 from 'int' to 'int *' |
| C2660 | 44 | 2 | `pal3/src/UI/UIScene.cpp:95` | 'Normalize' : function does not take 1 parameters |
| C2065 | 35 | 3 | `pal3/src/Combat/CCBSystem.cpp:594` | 'stru_5D550C' : undeclared identifier |
| C2679 | 20 | 1 | `pal3/src/Role/RoleSystem.cpp:1141` | binary '=' : no operator defined which takes a right-hand operand of type 'const double' (or there is no acceptable conversion) |
| C2678 | 3 | 1 | `pal3/src/Misc/MatrixStack.cpp:183` | binary '==' : no operator defined which takes a left-hand operand of type 'class MatrixStack' (or there is no acceptable conversion) |
| C2512 | 2 | 1 | `pal3/src/Combat/CCBStageCam.cpp:2002` | 'RoleCamera' : no appropriate default constructor available |
| C2036 | 1 | 1 | `pal3/src/GameBase/InputSystem.cpp:35` | 'void *' : unknown size |

说明：这是“按首错码归并”的上界；同一码里仍可能有多种生成器/注解根因（例如 C2440 同时有指针、数组、枚举三类），派单前需再按 §3.1 的子族细分。

### 3.1 子族（码 + 首错文本前缀）

| 错误码 | 首错前缀 | 符号数 |
|---|---|---:|
| C2440 | '=' : cannot convert fro | 88 |
| C2446 | '<' : no conversion from | 57 |
| C2039 | 'Destroy2' : is not a me | 55 |
| C2660 | 'Normalize' : function d | 29 |
| C2679 | binary '=' : no operator | 20 |
| C2664 | 'CopyFrom' : cannot conv | 18 |
| C2065 | 'g_bCCBDisplayInitialize | 18 |
| C2664 | 'LoadAudioFromFile' : ca | 15 |
| C2660 | 'RenderObjectScene' : fu | 15 |
| C2065 | 'stru_5D550C' : undeclar | 14 |
| C2440 | 'type cast' : cannot con | 13 |
| C2039 | 'BBB0' : is not a member | 9 |
| C2664 | 'int (struct IDirectInpu | 6 |
| C2664 | 'SetAt' : cannot convert | 5 |
| C2446 | '==' : no conversion fro | 4 |
| C2664 | 'void (char *,int,int *, | 4 |
| C2065 | 'MEMORY' : undeclared id | 3 |
| C2678 | binary '==' : no operato | 3 |
| C2512 | 'RoleCamera' : no approp | 2 |
| C2440 | 'return' : cannot conver | 1 |

## 4. Top10 解锁候选（按 解锁符号数/成本 排序）

| # | 单元 | 符号数 | 单元错误数 | 成本 | 分数 | 首错 |
|---|---|---:|---:|---|---:|---|
| 1 | `pal3/src/Combat/CCBRoleState.cpp` | 41 | 10 | 中 | 20.5 | C2039 `pal3/src/Combat/CCBRoleState.cpp:238` |
| 2 | `pal3/src/free_functions.cpp` | 46 | 42 | 高 | 15.33 | C2446 `pal3/src/free_functions.cpp:1511` |
| 3 | `pal3/src/Role/Actor.cpp` | 15 | 1 | 低 | 15.0 | C2664 `pal3/src/Role/Actor.cpp:2324` |
| 4 | `pal3/src/UI/UIScene.cpp` | 29 | 5 | 中 | 14.5 | C2660 `pal3/src/UI/UIScene.cpp:95` |
| 5 | `pal3/src/Data/PAL_GDB.cpp` | 12 | 3 | 低 | 12.0 | C2440 `pal3/src/Data/PAL_GDB.cpp:747` |
| 6 | `pal3/src/Scene/CameraCtrl.cpp` | 22 | 8 | 中 | 11.0 | C2440 `pal3/src/Scene/CameraCtrl.cpp:236` |
| 7 | `pal3/src/Misc/PtrArray.cpp` | 8 | 2 | 低 | 8.0 | C2440 `pal3/src/Misc/PtrArray.cpp:527` |
| 8 | `pal3/src/UI/StateUI.cpp` | 15 | 4 | 中 | 7.5 | C2660 `pal3/src/UI/StateUI.cpp:1266` |
| 9 | `pal3/src/Combat/CCBStage.cpp` | 21 | 31 | 高 | 7.0 | C2440 `pal3/src/Combat/CCBStage.cpp:2030` |
| 10 | `pal3/src/Combat/CCBSystem.cpp` | 14 | 9 | 中 | 7.0 | C2065 `pal3/src/Combat/CCBSystem.cpp:594` |

成本判断依据：错误数（单元内总错误）+ 首错族。低=1–3 条且首错为单点签名/枚举；中=4–10 条；高=>10 条或首错为 C2440/C2446 等易连锁族。分数=`符号数/成本权重(低1/中2/高3)`，仅用于排序，不代表工时。

优先建议：`Actor.cpp`（15 符号/1 错/低）和 `PAL_GDB.cpp`（12/3/低）先做单点签名；`CCBRoleState.cpp`（41/10/中）与 `UIScene.cpp`（29/5/中）收益最大但需先定位生成器共性；`free_functions.cpp`（46/42/高）虽然符号最多，42 条错误跨多族，先拆子族再派。

## 5. 附录：381 条符号明细

| # | symbol | owner_unit | unit_status | ref_sites |
|---:|---|---|---|---:|
| 1 | `?InitUI@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 3 |
| 2 | `?SetRoleField@CCBRoleState@@QAEHHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 3 |
| 3 | `?GetRoleField@CCBRoleState@@QAEDHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 2 |
| 4 | `?IsRoleAlive@CCBRoleState@@QAEDH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 2 |
| 5 | `?AISelectHealItem@CCBRoleState@@QAEHIDH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 6 | `?AISelectItem@CCBRoleState@@QAEHHD@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 7 | `?AISelectItemForSkill@CCBRoleState@@QAEHIHD@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 8 | `?AISelectMagic@CCBRoleState@@QAEHIDH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 9 | `?AISelectSkill@CCBRoleState@@QAEHIHD@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 10 | `?AISelectSkillTarget@CCBRoleState@@QAEHIHD@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 11 | `?AISelectTarget@CCBRoleState@@QAEHIDH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 12 | `?CalSneakAttack@CCBRoleState@@QAE_NHI@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 13 | `?CalcHealAmount@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 14 | `?CalcMPCost@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 15 | `?CalcMPRegen@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 16 | `?CalcMagicAttack@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 17 | `?CalcMagicDamage@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 18 | `?CalcMagicDefense@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 19 | `?CalcPhysicalDamage@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 20 | `?CalcSpringForce@CCBRoleState@@QAE_JHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 21 | `?FindFirstEnemySlot@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 22 | `?GetRole@CCBRoleState@@QAEPAXH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 23 | `?GetRoleAI@CCBRoleState@@QAEDPAX@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 24 | `?GetRoleAttr@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 25 | `?GetRoleExp@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 26 | `?GetRoleForce@CCBRoleState@@QAEDH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 27 | `?GetRoleHP@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 28 | `?GetRoleMP@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 29 | `?GetRoleNum@CCBRoleState@@QAE_EPAH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 30 | `?GetRoleType@CCBRoleState@@QAEDH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 31 | `?GetSpeedBonus@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 32 | `?InitRoleSpecEquipAttrib@CCBRoleState@@QAEXH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 33 | `?Init_3360@CCBRoleState@@QAEHPADHPAH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 34 | `?IsActive@CCBRoleState@@QAEDH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 35 | `?IsForce1@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 36 | `?ProcessAttackResult@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 37 | `?ProcessItemEffect@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 38 | `?ProcessMagicResult@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 39 | `?ProcessSkillEffect@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 40 | `?RandomizeSpecialSkill@CCBRoleState@@QAEHH@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 41 | `?UpdateSpringAnim@CCBRoleState@@QAEHM@Z` | `pal3/src/Combat/CCBRoleState.cpp` | fail | 1 |
| 42 | `?GetTaskParam@CCBStage@@QAEHHH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 6 |
| 43 | `?SetTaskState@CCBStage@@QAEDH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 6 |
| 44 | `?GetAlive@CCBStage@@QAEPADPAH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 3 |
| 45 | `?PassCmd@CCBStage@@QAEHPAX@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 3 |
| 46 | `?CheckValid@CCBStage@@QAEHH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 2 |
| 47 | `?GetByIndex@CCBStage@@QAEPAHPAH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 2 |
| 48 | `?AddTextLabel@CCBStage@@QAEHHH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 49 | `?ClearAniMsg@CCBStage@@QAEXDM@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 50 | `?ClearBadPushTask@CCBStage@@QAEXM@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 51 | `?ForceEndTaskByPFN@CCBStage@@QAE_NXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 52 | `?GetActiveTaskCount@CCBStage@@QAEHXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 53 | `?GetWorldPos@CCBStage@@QAEPAMXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 54 | `?Init@CCBStage@@QAEXH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 55 | `?Proceed@CCBStage@@QAEXXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 56 | `?PushBackAllTask@CCBStage@@QAENXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 57 | `?RandomizePositions@CCBStage@@QAEHXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 58 | `?Reset@CCBStage@@QAEXXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 59 | `?SetParam@CCBStage@@QAEXHD@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 60 | `?SetWeaponSlotA@CCBStage@@QAEHXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 61 | `?SetWeaponSlotB@CCBStage@@QAEHXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 62 | `?UpdateWeaponSlots@CCBStage@@QAEHXZ` | `pal3/src/Combat/CCBStage.cpp` | fail | 1 |
| 63 | `?IsEditorCamValid@CCBStageCam@@QAE_NH@Z` | `pal3/src/Combat/CCBStageCam.cpp` | fail | 1 |
| 64 | `?ResetViewport@CCBStageCam@@QAEPAVCCBStage@@XZ` | `pal3/src/Combat/CCBStageCam.cpp` | fail | 1 |
| 65 | `?ProcessKeyboard@CCBSystem@@QAEXH@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 3 |
| 66 | `?CreateProtectedObj@CCBSystem@@QAEHHHHHPBX@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 67 | `?GetCmdPtr@CCBSystem@@QAEPADH@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 68 | `?GetSameThreadNum@CCBSystem@@QAEHH@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 69 | `?GetThreadBase@CCBSystem@@QAEPADXZ` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 70 | `?GetThreadIndex@CCBSystem@@QAEHI@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 71 | `?HandleInput@CCBSystem@@QAEXXZ` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 72 | `?IsCmdEmpty@CCBSystem@@QAE_NH@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 73 | `?IsRoleWaitForFlee@CCBSystem@@QAE_NH@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 74 | `?PassCmdToThread@CCBSystem@@QAEHH@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 75 | `?PassCmdToThread_5200@CCBSystem@@QAEHHPAVtagCmdData@@@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 76 | `?PassCmdViaThread@CCBSystem@@QAE_NHH@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 77 | `?ProcAI@CCBSystem@@QAEXM@Z` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 78 | `?ProcProtect@CCBSystem@@QAEIXZ` | `pal3/src/Combat/CCBSystem.cpp` | fail | 1 |
| 79 | `?GDB_GetSkillNum@PAL_GDB@@QAEHH@Z` | `pal3/src/Data/PAL_GDB.cpp` | fail | 8 |
| 80 | `?GDB_GetRoleNum@PAL_GDB@@QAEHH@Z` | `pal3/src/Data/PAL_GDB.cpp` | fail | 3 |
| 81 | `?GDB_GetRoleNum_90F0@PAL_GDB@@QAEHXZ` | `pal3/src/Data/PAL_GDB.cpp` | fail | 2 |
| 82 | `?GDB_GetItemNum@PAL_GDB@@QAEHH@Z` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 83 | `?GDB_GetItemNum_9250@PAL_GDB@@QAEHXZ` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 84 | `?GDB_GetSkillID@PAL_GDB@@QAEIXZ` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 85 | `?GetItemID@PAL_GDB@@QAEHI@Z` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 86 | `?IsRoleAlive2@PAL_GDB@@QAE_NH@Z` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 87 | `?IsSkillEmpty@PAL_GDB@@QAE_NH@Z` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 88 | `?LoadByType@PAL_GDB@@QAEDID@Z` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 89 | `?RefreshPartyStats@PAL_GDB@@QAEPAVgbGeomNode@@XZ` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 90 | `?ResetAllData@PAL_GDB@@QAEPAVMainEquipUI@@XZ` | `pal3/src/Data/PAL_GDB.cpp` | fail | 1 |
| 91 | `?Reset@CEffMgr@@QAEPAHXZ` | `pal3/src/Effect/CEffMgr.cpp` | fail | 14 |
| 92 | `?CreateEffect@CEffMgr@@QAEHHHHHH@Z` | `pal3/src/Effect/CEffMgr.cpp` | fail | 1 |
| 93 | `?EmitParticles@CEffMgr@@QAEHXZ` | `pal3/src/Effect/CEffMgr.cpp` | fail | 1 |
| 94 | `?FindEffByID@CEffMgr@@QAEHH@Z` | `pal3/src/Effect/CEffMgr.cpp` | fail | 1 |
| 95 | `?FindEffSlot@CEffMgr@@QAEHH@Z` | `pal3/src/Effect/CEffMgr.cpp` | fail | 1 |
| 96 | `?Init@CEffMgr@@QAE_NHHHHH@Z` | `pal3/src/Effect/CEffMgr.cpp` | fail | 1 |
| 97 | `?ReleaseCompletedEffects@CEffMgr@@QAEDXZ` | `pal3/src/Effect/CEffMgr.cpp` | fail | 1 |
| 98 | `?UpdateParticlePositions@CEffMgr@@QAEHXZ` | `pal3/src/Effect/CEffMgr.cpp` | fail | 1 |
| 99 | `?Reset@CEffModel@@QAEPAHXZ` | `pal3/src/Effect/CEffModel.cpp` | fail | 1 |
| 100 | `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | `pal3/src/GameBase/GRPinput.cpp` | fail | 17 |
| 101 | `?PollInputState@GRPinput@@QAEPADI@Z` | `pal3/src/GameBase/GRPinput.cpp` | fail | 5 |
| 102 | `?GetMousePos@GRPinput@@QAEXPAX0@Z` | `pal3/src/GameBase/GRPinput.cpp` | fail | 2 |
| 103 | `?Reset@GRPinput@@QAEXXZ` | `pal3/src/GameBase/GRPinput.cpp` | fail | 2 |
| 104 | `?GetKeyState@GRPinput@@QAE_F_G@Z` | `pal3/src/GameBase/GRPinput.cpp` | fail | 1 |
| 105 | `?GetState@GRPinput@@QAEHXZ` | `pal3/src/GameBase/GRPinput.cpp` | fail | 1 |
| 106 | `?ProcessFrame@InputSystem@@QAEXPAD@Z` | `pal3/src/GameBase/InputSystem.cpp` | fail | 1 |
| 107 | `?Init@PAL3@@SAPAV1@XZ` | `pal3/src/GameBase/PAL3.cpp` | fail | 6 |
| 108 | `?Render@PAL3@@QAEXXZ` | `pal3/src/GameBase/PAL3.cpp` | fail | 4 |
| 109 | `?DispatchModeCommand@PAL3@@QAEXH@Z` | `pal3/src/GameBase/PAL3.cpp` | fail | 1 |
| 110 | `?HandleDeviceReset@PAL3@@QAEDXZ` | `pal3/src/GameBase/PAL3.cpp` | fail | 1 |
| 111 | `?WriteRegistry@PAL3@@SA_NPADKZZ` | `pal3/src/GameBase/PAL3.cpp` | fail | 1 |
| 112 | `?WriteRegistryKey@PAL3@@SA_NPADKZZ` | `pal3/src/GameBase/PAL3.cpp` | fail | 1 |
| 113 | `?Erase@Array@@QAEPAXHH@Z` | `pal3/src/Misc/Array.cpp` | fail | 1 |
| 114 | `?Insert@Array@@QAEPAXPAX0@Z` | `pal3/src/Misc/Array.cpp` | fail | 1 |
| 115 | `?InsertBlocks@Array@@QAEPADPADIPAH@Z` | `pal3/src/Misc/Array.cpp` | fail | 1 |
| 116 | `?Size@Array@@QAEHXZ` | `pal3/src/Misc/Array.cpp` | fail | 1 |
| 117 | `?LoadTextureSequence@CCBUICtrl@@QAEH_FD@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 2 |
| 118 | `?AddTask@CCBUICtrl@@QAEHPAVtagUITask@@H@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 119 | `?ChangeNumTxt@CCBUICtrl@@QAEIXZ` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 120 | `?CountAttackSequences@CCBUICtrl@@QAEDXZ` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 121 | `?CreateButton@CCBUICtrl@@QAE_NHHHHPAPAVUIButton@@@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 122 | `?CreateImbibeNimbus@CCBUICtrl@@QAEXH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 123 | `?CreatePanelUI@CCBUICtrl@@QAEXXZ` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 124 | `?DestroyDynamic@CCBUICtrl@@QAEXH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 125 | `?GravityDown@CCBUICtrl@@QAEHI@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 126 | `?LoadSceneByIndex@CCBUICtrl@@QAEHH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 127 | `?PlayResultSound@CCBUICtrl@@QAEXXZ` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 128 | `?PopulateSceneList@CCBUICtrl@@QAEHH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 129 | `?SetCurPlayer@CCBUICtrl@@QAEXH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 130 | `?SetSelection@CCBUICtrl@@QAEHH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 131 | `?SetTargetPos@CCBUICtrl@@QAEHPAXD@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 132 | `?ShowEffect@CCBUICtrl@@QAEHHHH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 133 | `?UpdateCaptions@CCBUICtrl@@QAEXXZ` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 134 | `?VirtualCall@CCBUICtrl@@QAEHH@Z` | `pal3/src/Misc/CCBUICtrl.cpp` | fail | 1 |
| 135 | `?InitListView@LineupUI@@QAEHXZ` | `pal3/src/Misc/LineupUI.cpp` | fail | 2 |
| 136 | `?LoadRoleData@LineupUI@@QAEXXZ` | `pal3/src/Misc/LineupUI.cpp` | fail | 2 |
| 137 | `?CountVisibleItems@LineupUI@@QAEDH@Z` | `pal3/src/Misc/LineupUI.cpp` | fail | 1 |
| 138 | `?RebuildCaptionPage@LineupUI@@QAEHXZ` | `pal3/src/Misc/LineupUI.cpp` | fail | 1 |
| 139 | `?RebuildMainPage@LineupUI@@QAEHXZ` | `pal3/src/Misc/LineupUI.cpp` | fail | 1 |
| 140 | `?SetPageIndex@LineupUI@@QAEHH@Z` | `pal3/src/Misc/LineupUI.cpp` | fail | 1 |
| 141 | `?UpdateProtectPanel@LineupUI@@QAEPAHH@Z` | `pal3/src/Misc/LineupUI.cpp` | fail | 1 |
| 142 | `?DisplayCaption@MainPropUI@@QAEXH@Z` | `pal3/src/Misc/MainPropUI.cpp` | fail | 2 |
| 143 | `?SetPage@MainPropUI@@QAEH_E@Z` | `pal3/src/Misc/MainPropUI.cpp` | fail | 2 |
| 144 | `?FindValidSaveSlot@MainPropUI@@QAEHXZ` | `pal3/src/Misc/MainPropUI.cpp` | fail | 1 |
| 145 | `?SetCaption@MainPropUI@@QAEXHHH@Z` | `pal3/src/Misc/MainPropUI.cpp` | fail | 1 |
| 146 | `?ShowSubPanels@MainPropUI@@QAEHH@Z` | `pal3/src/Misc/MainPropUI.cpp` | fail | 1 |
| 147 | `?BeginScene@MatrixStack@@QAEXXZ` | `pal3/src/Misc/MatrixStack.cpp` | fail | 1 |
| 148 | `?BeginSceneWithRotation@MatrixStack@@QAEXXZ` | `pal3/src/Misc/MatrixStack.cpp` | fail | 1 |
| 149 | `?RenderScenePass@MatrixStack@@QAEXXZ` | `pal3/src/Misc/MatrixStack.cpp` | fail | 1 |
| 150 | `?GetAt@PtrArray@@QAEPAXPAXI@Z` | `pal3/src/Misc/PtrArray.cpp` | fail | 2 |
| 151 | `?GetSize@PtrArray@@QAEHXZ` | `pal3/src/Misc/PtrArray.cpp` | fail | 2 |
| 152 | `?Insert@PtrArray@@QAEPAXPAX@Z` | `pal3/src/Misc/PtrArray.cpp` | fail | 2 |
| 153 | `?SetAt@PtrArray@@QAEXHH@Z` | `pal3/src/Misc/PtrArray.cpp` | fail | 2 |
| 154 | `?Clear@PtrArray@@QAEPAHXZ` | `pal3/src/Misc/PtrArray.cpp` | fail | 1 |
| 155 | `?FindByName@PtrArray@@QAEXPBD@Z` | `pal3/src/Misc/PtrArray.cpp` | fail | 1 |
| 156 | `?FindFirst@PtrArray@@QAEHPAX@Z` | `pal3/src/Misc/PtrArray.cpp` | fail | 1 |
| 157 | `?RemoveAt@PtrArray@@QAEHHH@Z` | `pal3/src/Misc/PtrArray.cpp` | fail | 1 |
| 158 | `?FormatAttributeText@RoleAtt@@QAEXXZ` | `pal3/src/Misc/RoleAtt.cpp` | fail | 3 |
| 159 | `?Destroy@RoleAtt@@UAEHXZ` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 160 | `?HandleInput@RoleAtt@@UAEHHH@Z` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 161 | `?IsValid@RoleAtt@@UAEHXZ` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 162 | `?OnMessage@RoleAtt@@UAE_HHHH@Z` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 163 | `?Render@RoleAtt@@UAEXXZ` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 164 | `?ResetFightState@RoleAtt@@QAEHXZ` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 165 | `?ResetNameField@RoleAtt@@QAEHXZ` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 166 | `?ShowWindow@RoleAtt@@UAEPAVCCBAIWindow@@H@Z` | `pal3/src/Misc/RoleAtt.cpp` | fail | 1 |
| 167 | `?InitCombatUI@SaleUI@@QAEHH@Z` | `pal3/src/Misc/SaleUI.cpp` | fail | 1 |
| 168 | `?ResetGridState@SaleUI@@QAEHXZ` | `pal3/src/Misc/SaleUI.cpp` | fail | 1 |
| 169 | `?SetEntryVisible@UIBigMap@@QAEHH_E@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 2 |
| 170 | `?UpdateWindowPos@UIBigMap@@QAEHHH@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 2 |
| 171 | `?DestroyFrames@UIBigMap@@QAEXXZ` | `pal3/src/Misc/UIBigMap.cpp` | fail | 1 |
| 172 | `?ProcessChildItem@UIBigMap@@QAEHHPAH@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 1 |
| 173 | `?RenderRole@UIBigMap@@QAEXPAVgbMatrixStack@@H@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 1 |
| 174 | `?SetScrollRange@UIBigMap@@QAEHHH@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 1 |
| 175 | `?SetSelectedTab@UIBigMap@@QAEH_E@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 1 |
| 176 | `?SetViewParams@UIBigMap@@QAEHHH@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 1 |
| 177 | `?UpdateNPCAnimations@UIBigMap@@QAEHHH@Z` | `pal3/src/Misc/UIBigMap.cpp` | fail | 1 |
| 178 | `?ctor@UIButton@@QAEPAHXZ` | `pal3/src/Misc/UIButton.cpp` | fail | 5 |
| 179 | `?Load@UIGameFrm@@QAEHPAVCUtil@@@Z` | `pal3/src/Misc/UIGameFrm.cpp` | fail | 9 |
| 180 | `?GetMode@UIGameFrm@@QAEHXZ` | `pal3/src/Misc/UIGameFrm.cpp` | fail | 2 |
| 181 | `?SetMode@UIGameFrm@@QAEHH@Z` | `pal3/src/Misc/UIGameFrm.cpp` | fail | 2 |
| 182 | `?HideAll@UIGameFrm@@UAEXXZ` | `pal3/src/Misc/UIGameFrm.cpp` | fail | 1 |
| 183 | `?Render@UIGameFrm@@UAEXXZ` | `pal3/src/Misc/UIGameFrm.cpp` | fail | 1 |
| 184 | `?Update@UIGameFrm@@UAEHHH@Z` | `pal3/src/Misc/UIGameFrm.cpp` | fail | 1 |
| 185 | `?SetItemParam@UITabCtrl@@QAEHH@Z` | `pal3/src/Misc/UITabCtrl.cpp` | fail | 2 |
| 186 | `?InitAnimParams@UITabCtrl@@QAEHXZ` | `pal3/src/Misc/UITabCtrl.cpp` | fail | 1 |
| 187 | `?Render@UITabCtrl@@UAEXXZ` | `pal3/src/Misc/UITabCtrl.cpp` | fail | 1 |
| 188 | `?SetRemarkTextures@UITitle_BBTY@@QAEXH@Z` | `pal3/src/Misc/UITitle_BBTY.cpp` | fail | 1 |
| 189 | `?PlayAction@Actor@@QAEHH@Z` | `pal3/src/Role/Actor.cpp` | fail | 4 |
| 190 | `?LoadActionSequences@Actor@@QAEXPBDH@Z` | `pal3/src/Role/Actor.cpp` | fail | 3 |
| 191 | `?DispatchAction@Actor@@QAEHH@Z` | `pal3/src/Role/Actor.cpp` | fail | 2 |
| 192 | `?FastInit@Actor@@QAEXXZ` | `pal3/src/Role/Actor.cpp` | fail | 2 |
| 193 | `?LoadSaveData@Actor@@QAEHPAD@Z` | `pal3/src/Role/Actor.cpp` | fail | 2 |
| 194 | `?QueryState@Actor@@QAEHH@Z` | `pal3/src/Role/Actor.cpp` | fail | 2 |
| 195 | `?CompareActionName@Actor@@QAEHHH@Z` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 196 | `?DoSceneTransition@Actor@@QAEPAU_iobuf@@NH@Z` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 197 | `?GetAnimDurationByIndex@Actor@@QAEIH@Z` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 198 | `?GetArrayCount@Actor@@QAEHXZ` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 199 | `?InitActorComponents@Actor@@QAEHXZ` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 200 | `?InitParticles@Actor@@QAEHXZ` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 201 | `?LoadActorModel@Actor@@QAEHH@Z` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 202 | `?ProcessActorFrame@Actor@@QAEDXZ` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 203 | `?StoreParam@Actor@@QAEHHH@Z` | `pal3/src/Role/Actor.cpp` | fail | 1 |
| 204 | `?RecalcAggregatedStats@RoleSystem@@QAEHD@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 4 |
| 205 | `?SetBlendMode@RoleSystem@@QAEXM@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 4 |
| 206 | `?FlushCommandQueue@RoleSystem@@QAEHXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 2 |
| 207 | `?GetRolePtr@RoleSystem@@QAEHH@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 2 |
| 208 | `?UpdateTransform_2710@RoleSystem@@QAEHXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 2 |
| 209 | `?AdjustHeight@RoleSystem@@QAEXH@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 210 | `?AdvancePathStep@RoleSystem@@QAEHPAM@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 211 | `?ApplyRotationAxis@RoleSystem@@QAEHHD@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 212 | `?ClearColors@RoleSystem@@QAEPAHPAD@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 213 | `?ClearStateMode@RoleSystem@@QAEXXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 214 | `?GetRoleName@RoleSystem@@QAEPBDI@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 215 | `?GetStateMode@RoleSystem@@QAEHXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 216 | `?InitDefaultState@RoleSystem@@QAEHXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 217 | `?InitUICtrlArray@RoleSystem@@QAEHXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 218 | `?NegateStateMode@RoleSystem@@QAEXXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 219 | `?Notify@RoleSystem@@QAEHXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 220 | `?ProcessWaypoint@RoleSystem@@QAEHXZ` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 221 | `?RenderRole@RoleSystem@@QAEXPAVgbMatrixStack@@H@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 222 | `?ResetPathState@RoleSystem@@QAEDH@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 223 | `?SetActorTexture@RoleSystem@@QAEXPBD@Z` | `pal3/src/Role/RoleSystem.cpp` | fail | 1 |
| 224 | `?GetViewTarget@CameraCtrl@@QAEPAXPAXPAM@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 2 |
| 225 | `?HandleCameraEvent@CameraCtrl@@QAEHHH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 2 |
| 226 | `?SetAsCurrent@CameraCtrl@@QAEXH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 2 |
| 227 | `?BuildRenderLists@CameraCtrl@@QAEHXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 228 | `?CalcStatPower@CameraCtrl@@QAEXH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 229 | `?GetModeByIndex@CameraCtrl@@SAHH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 230 | `?InitBlendState@CameraCtrl@@QAEDHH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 231 | `?InitDefaultView@CameraCtrl@@QAEDXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 232 | `?IsAngleBelowTarget@CameraCtrl@@UAEHXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 233 | `?LoadRoleParams@CameraCtrl@@QAEPAHXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 234 | `?OnIdle@CameraCtrl@@QAEXXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 235 | `?OnIdleB@CameraCtrl@@QAEXXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 236 | `?PopState@CameraCtrl@@QAEXXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 237 | `?ProcessCameraTask@CameraCtrl@@QAEHHH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 238 | `?ProcessSaveSlotNav@CameraCtrl@@QAEDXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 239 | `?RenderFadeEffect@CameraCtrl@@QAEXXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 240 | `?RenderFadeEffectB@CameraCtrl@@QAEXXZ` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 241 | `?SetCameraSource@CameraCtrl@@QAEPAHHPAH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 242 | `?SetFOVIfValid@CameraCtrl@@QAEHH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 243 | `?SetupCameraArray@CameraCtrl@@QAEIH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 244 | `?UpdateBlendWeight@CameraCtrl@@QAEXHH@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 245 | `?UpdateTransition@CameraCtrl@@UAEHM@Z` | `pal3/src/Scene/CameraCtrl.cpp` | fail | 1 |
| 246 | `?GetMapNodePtr@Scene@@QAEPADH@Z` | `pal3/src/Scene/Scene.cpp` | fail | 1 |
| 247 | `?InitSlotEffects@Scene@@QAEHH@Z` | `pal3/src/Scene/Scene.cpp` | fail | 1 |
| 248 | `?IsTileInBounds@Scene@@QAEPAHHHH@Z` | `pal3/src/Scene/Scene.cpp` | fail | 1 |
| 249 | `?ReplaceTextures@Scene@@QAEXXZ` | `pal3/src/Scene/Scene.cpp` | fail | 1 |
| 250 | `?ShowPage@Scene@@QAEHXZ` | `pal3/src/Scene/Scene.cpp` | fail | 1 |
| 251 | `?UpdateNoteScroll@Scene@@QAEHXZ` | `pal3/src/Scene/Scene.cpp` | fail | 1 |
| 252 | `?UpdateNoteScrollAlt@Scene@@QAEHXZ` | `pal3/src/Scene/Scene.cpp` | fail | 1 |
| 253 | `?CreateUI@SceneObj@@QAEHXZ` | `pal3/src/Scene/SceneObj.cpp` | fail | 1 |
| 254 | `?LoadData@SceneObj@@QAEDXZ` | `pal3/src/Scene/SceneObj.cpp` | fail | 1 |
| 255 | `?ProcessNearby@SceneObj@@QAEXPAK@Z` | `pal3/src/Scene/SceneObj.cpp` | fail | 1 |
| 256 | `?UpdateAutoDelete@SceneObj@@QAEDI@Z` | `pal3/src/Scene/SceneObj.cpp` | fail | 1 |
| 257 | `?OpenScript@PalScript@@QAEPAVgbVFileSystem@@PBDD@Z` | `pal3/src/Script/PalScript.cpp` | fail | 7 |
| 258 | `?Cleanup@PalScript@@QAEXXZ` | `pal3/src/Script/PalScript.cpp` | fail | 3 |
| 259 | `?LoadModel@PalScript@@QAEPAVgbGeomNode@@PBDH@Z` | `pal3/src/Script/PalScript.cpp` | fail | 3 |
| 260 | `?DestroyScript@PalScript@@QAEHXZ` | `pal3/src/Script/PalScript.cpp` | fail | 2 |
| 261 | `?LoadFromFile@PalScript@@QAEPAXPAD@Z` | `pal3/src/Script/PalScript.cpp` | fail | 2 |
| 262 | `?ResetAll@PalScript@@QAEHXZ` | `pal3/src/Script/PalScript.cpp` | fail | 2 |
| 263 | `?SetAppName@PalScript@@QAEPADPAD@Z` | `pal3/src/Script/PalScript.cpp` | fail | 2 |
| 264 | `?SetDirectory@PalScript@@QAEHPAD@Z` | `pal3/src/Script/PalScript.cpp` | fail | 2 |
| 265 | `?CleanupInstances@PalScript@@QAEXXZ` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 266 | `?ClearFloatParams@PalScript@@QAEXXZ` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 267 | `?GetRayToScreen@PalScript@@QAEPAXPAXPAUtagPOINT@@@Z` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 268 | `?HasNext@PalScript@@QAEHXZ` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 269 | `?InitMainUIScripts@PalScript@@QAEHXZ` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 270 | `?LoadEncampConfig@PalScript@@QAEHXZ` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 271 | `?LoadNext@PalScript@@QAEHXZ` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 272 | `?LoadVisNode@PalScript@@QAEPAVgbVFileSystem@@NPAD0@Z` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 273 | `?ReleaseStateResource@PalScript@@QAEXXZ` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 274 | `?SetDialogTemplate@PalScript@@QAEPADDPAD@Z` | `pal3/src/Script/PalScript.cpp` | fail | 1 |
| 275 | `?Destroy@PalScriptMgr@@QAEXXZ` | `pal3/src/Script/PalScriptMgr.cpp` | fail | 3 |
| 276 | `?Get_result@PalScriptMgr@@QAEPAHXZ` | `pal3/src/Script/PalScriptMgr.cpp` | fail | 3 |
| 277 | `?BuildCmdTransform@PalScriptMgr@@QAEXPAUgbMatrix4@@@Z` | `pal3/src/Script/PalScriptMgr.cpp` | fail | 1 |
| 278 | `?ClearAllScript@PalScriptMgr@@SAXXZ` | `pal3/src/Script/PalScriptMgr.cpp` | fail | 1 |
| 279 | `?InitControlBlock@PalScriptMgr@@QAEHXZ` | `pal3/src/Script/PalScriptMgr.cpp` | fail | 1 |
| 280 | `?RunEvent@ScriptSystem@@QAEHHH@Z` | `pal3/src/Script/ScriptSystem.cpp` | fail | 2 |
| 281 | `?ClearTimerSlot@ScriptSystem@@QAEHXZ` | `pal3/src/Script/ScriptSystem.cpp` | fail | 1 |
| 282 | `?ProcessScriptEvent@ScriptSystem@@QAEDHHH@Z` | `pal3/src/Script/ScriptSystem.cpp` | fail | 1 |
| 283 | `?UpdatePositions@ScriptSystem@@QAEXXZ` | `pal3/src/Script/ScriptSystem.cpp` | fail | 1 |
| 284 | `?HandleInput@EquipUI@@QAEXHH@Z` | `pal3/src/UI/EquipUI.cpp` | fail | 1 |
| 285 | `?ResetProgressList@EquipUI@@QAEHXZ` | `pal3/src/UI/EquipUI.cpp` | fail | 1 |
| 286 | `?SetGroupVisible@EquipUI@@QAEH_E@Z` | `pal3/src/UI/EquipUI.cpp` | fail | 1 |
| 287 | `?SetSubTab2@EquipUI@@QAEH_E@Z` | `pal3/src/UI/EquipUI.cpp` | fail | 1 |
| 288 | `?InitPlayerList@PropUI@@QAEHH@Z` | `pal3/src/UI/PropUI.cpp` | fail | 2 |
| 289 | `?InitUI@PropUI@@QAEHXZ` | `pal3/src/UI/PropUI.cpp` | fail | 2 |
| 290 | `?SetSlotLock@PropUI@@QAEHH@Z` | `pal3/src/UI/PropUI.cpp` | fail | 1 |
| 291 | `?UpdateCaptions@PropUI@@QAEHXZ` | `pal3/src/UI/PropUI.cpp` | fail | 1 |
| 292 | `?DispatchSlotMethod@StateUI@@QAEHHI@Z` | `pal3/src/UI/StateUI.cpp` | fail | 2 |
| 293 | `?DisplayCaption@StateUI@@QAEXH@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 294 | `?ForwardToBigMap@StateUI@@QAEHD@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 295 | `?SaveData@StateUI@@QAEHXZ` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 296 | `?SelectBigMapTab2@StateUI@@QAEHD@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 297 | `?SelectSubTab1@StateUI@@QAEH_E@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 298 | `?SelectSubTab2@StateUI@@QAEH_E@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 299 | `?SelectTab1@StateUI@@QAEH_E@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 300 | `?SelectTab2@StateUI@@QAEH_E@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 301 | `?SelectXJTMTab1@StateUI@@QAEH_E@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 302 | `?SelectXJTMTab2@StateUI@@QAEH_E@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 303 | `?SetSelectedTab@StateUI@@QAEH_E@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 304 | `?UpdateRoleTooltip@StateUI@@QAEXH@Z` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 305 | `?UpdateScrollBars@StateUI@@QAEXXZ` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 306 | `?UpdateScrollValues@StateUI@@QAEHXZ` | `pal3/src/UI/StateUI.cpp` | fail | 1 |
| 307 | `?SetShow@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 12 |
| 308 | `?GetChildAt@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` | fail | 8 |
| 309 | `?GetChildCount@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` | fail | 8 |
| 310 | `?SetPosY@UIScene@@QAEXH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 6 |
| 311 | `?CalcViewTransform@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 5 |
| 312 | `?SetTooltipText@UIScene@@QAEXH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 5 |
| 313 | `?SetPosX@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 4 |
| 314 | `?CheckMouseHit@UIScene@@UAEHHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 3 |
| 315 | `?CreateScrollWidget@UIScene@@UAEPAVgbVFileSystem@@XZ` | `pal3/src/UI/UIScene.cpp` | fail | 3 |
| 316 | `?LoadResource@UIScene@@QAEXPAX@Z` | `pal3/src/UI/UIScene.cpp` | fail | 3 |
| 317 | `?ReleaseTexture@UIScene@@UAEXXZ` | `pal3/src/UI/UIScene.cpp` | fail | 3 |
| 318 | `?Render@UIScene@@UAEXXZ` | `pal3/src/UI/UIScene.cpp` | fail | 3 |
| 319 | `?SetController@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 3 |
| 320 | `?ProcessInput@UIScene@@QAEHDPAD@Z` | `pal3/src/UI/UIScene.cpp` | fail | 2 |
| 321 | `?SetParam@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 2 |
| 322 | `?SetProgress@UIScene@@QAEXM@Z` | `pal3/src/UI/UIScene.cpp` | fail | 2 |
| 323 | `?SetTextParam@UIScene@@QAEXXZ` | `pal3/src/UI/UIScene.cpp` | fail | 2 |
| 324 | `?SetTexture@UIScene@@QAEHPAXD@Z` | `pal3/src/UI/UIScene.cpp` | fail | 2 |
| 325 | `?UpdateLayout@UIScene@@QAEXM@Z` | `pal3/src/UI/UIScene.cpp` | fail | 2 |
| 326 | `?ClearColors@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 327 | `?GetChildWidget@UIScene@@QAE_EIIH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 328 | `?GetPixelChannel@UIScene@@QAE_EHHHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 329 | `?GetPlayerAttByIndex@UIScene@@QAEXH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 330 | `?InitScriptScene@UIScene@@QAEDH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 331 | `?RefreshLayout@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 332 | `?RenderUI@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 333 | `?ResizeContentAlt@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 334 | `?SetFirstShow@UIScene@@QAEXH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 335 | `?SetState@UIScene@@QAEXH@Z` | `pal3/src/UI/UIScene.cpp` | fail | 1 |
| 336 | `?DestroyEffect@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | 15 |
| 337 | `?ClearSubArraySlot@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 10 |
| 338 | `?UITextArea_Destroy@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | 7 |
| 339 | `?gbUIQuad_RenderTextured@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 7 |
| 340 | `?GetTableEntry16@@YAHI@Z` | `pal3/src/free_functions.cpp` | fail | 5 |
| 341 | `?UIRenderPar@@YAHHHHHPAUgbColorQuad@@PAUgbTextureArray@@PAV_PlugInfo@@@Z` | `pal3/src/free_functions.cpp` | fail | 5 |
| 342 | `?StopSceneScripts@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | 4 |
| 343 | `?NormalizeAngle@@YAXHM@Z` | `pal3/src/free_functions.cpp` | fail | 3 |
| 344 | `?ReadRegistryString@@YAHPBD0PAD@Z` | `pal3/src/free_functions.cpp` | fail | 3 |
| 345 | `?SyncUIRoleDialogMembers@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 3 |
| 346 | `?ArraySort@@YGHHHHH@Z` | `pal3/src/free_functions.cpp` | fail | 2 |
| 347 | `?EditBoxIsModified@@YAHPAUHWND__@@@Z` | `pal3/src/free_functions.cpp` | fail | 2 |
| 348 | `?EditBoxSetReadOnly@@YAJPAUHWND__@@H@Z` | `pal3/src/free_functions.cpp` | fail | 2 |
| 349 | `?LoadUISceneTexture@@YAHHH@Z` | `pal3/src/free_functions.cpp` | fail | 2 |
| 350 | `?fill@@YAXPAVPlayerItem@@00@Z` | `pal3/src/free_functions.cpp` | fail | 2 |
| 351 | `?gbFont_MakeGlyphQuads@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 2 |
| 352 | `?gbUIQuad_RenderOffsetQuad@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 2 |
| 353 | `?CCBCamControl_Init@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 354 | `?CEffCylinder_Update@@YAHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 355 | `?CalcWeightedOffset@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 356 | `?ClampToRange@@YAIIH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 357 | `?CopyRoleData@@YAXHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 358 | `?CreateDigitPair@@YAXHPAPAVUIWnd@@0PBDD@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 359 | `?DestroyScreenEffectSingleton@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 360 | `?EditBoxGetFloat@@YANPAUHWND__@@@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 361 | `?EditBoxGetInt@@YAHPAUHWND__@@@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 362 | `?EditBoxSetFloat@@YAJPAUHWND__@@M@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 363 | `?EditBoxSetInt@@YAJPAUHWND__@@H@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 364 | `?GetRoleDataOffset@@YAHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 365 | `?InitRenderTarget3Singleton@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 366 | `?InitUIQuadManagerSingleton@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 367 | `?LoadGameFrmRenderTarget@@YAHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 368 | `?LoadMainUITexture@@YAHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 369 | `?LoadRoleData@@YGXPAHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 370 | `?LogCreateFailureReport@@YAXHHHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 371 | `?Method_B560@@YA_NHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 372 | `?Method_CC20@@YGDPAPAH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 373 | `?MiniGame2_ClearState@@YGXXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 374 | `?PostDestroyAllEffects@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 375 | `?RandLerpF@@YANMM@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 376 | `?SetValue@@YAHH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 377 | `?SyncState@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 378 | `?Update@@YAXH@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 379 | `?Vec3CopyStruct@@YGPAUgbVec3D@@PAU1@00@Z` | `pal3/src/free_functions.cpp` | fail | 1 |
| 380 | `?gbFont_RenderString@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 1 |
| 381 | `?gbUIQuad_RenderRectQuad@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | 1 |

## 6. 复跑

```bash
python3 - <<'PY'
import json,collections
b=json.load(open("data/status/link_unresolved_buckets.json"))["buckets"]["unit_not_linked"]
c=json.load(open("data/status/probe_census.json"))["s2"]["results"]; u={r["unit"]:r for r in c}
print(len(b)); print(collections.Counter(u[x["definition"].split(":")[0]]["status"] for x in b))
PY
```

## 7. 边界

- 仅新增 `data/status/link_unit_not_linked_triage.json` 与本 doc；未改注解/生成器/代码/基线。
- 未跑 codegen/probe/match；census 状态可能随并发树变化，明细以 JSON 的 `meta.census.generated_at` 为准。