# 剩余 fail 单元三桶分类（零落地）

## 0. 摘要

- 数据源：`data/status/probe_census.json` 的 s2（生成于 2026-11-29T19:01:50，当场读）；`fail_own` = **64**，本文逐单元 **64** 行，合计 **545** 条错误。
- 三桶：可修 **51** / 受限 **5** / 放弃 **8**（合计 64）。
- 零落地：只写本文件与 JSON；未改注解、未跑 apply/export/codegen/probe/match、未 commit。

## 1. 与 baseline / frozen 的关系

- `compile_baseline.json`（data/status/compile_baseline.json 里的时间戳 2026-11-27T21:43:18）记录的是快照 s2 ok160/fail69；当前 census 是 s2 ok165/fail64。当前 64 个 fail 单元是基线 69 个的**子集**，差 5 个已转 ok：CCBUIPanel / RenderTargetNode / UIPushButton / UIScenePanel / UITitle_JDHY。
- 因此：**不能把「baseline 里没有」当成「不是失败」**——baseline 是旧快照，当前失败集以 probe_census 当场读为准。
- check 的 frozen advisory（34 条）是注解检查层的告警计数，与编译单元 fail 不是同一维度；fail 单元不因 frozen 被豁免，frozen 数也不能解释 fail 数。

## 2. 三桶判据

| 桶 | 判据 | 条数 |
|---|---|---|
| 可修 | 错误指向具体注解/实现缺陷，且有工具链（annotation/codegen/sig_model）能改 | 51 |
| 受限 | 需要 IDA/PDB/二进制新探针或引擎级类型定义才能定，当前无直接改法 | 5 |
| 放弃 | Hex-Rays 或 CRT/模板边界所致，annotation/codegen 无等价修复路径 | 8 |

## 3. 每桶前三名（可修）

### free_functions.cpp（67 条）

- 首错原文：`C2446: '<' : no conversion from 'void *' to 'int'` — `pal3/src/free_functions.cpp:1511`
- 下一步：定位 free_functions.cpp:1511 的 void* 比较与 C2784 的模板实参，分组补 cast/修全局类型，再跑 scoped probe
- 归类理由：C2446/C2784 等集中在 void* 比较与模板匹配，属类型/全局声明问题，annotation 与 codegen 可改
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

### RoleSystem.cpp（44 条）

- 首错原文：`C2109: subscript requires array or pointer type` — `pal3/src/Role/RoleSystem.cpp:782`
- 下一步：查 RoleSystem.cpp:782 的下标对象（C2109 11 条），确认数组/指针成员注解，改后 scoped probe
- 归类理由：C2109 11 + C2440 13 指向成员数组/指针类型声明，annotation 可改
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

### SaleUI.cpp（33 条）

- 首错原文：`C2440: '=' : cannot convert from 'int' to 'int *'` — `pal3/src/Misc/SaleUI.cpp:297`
- 下一步：查 SaleUI.cpp:297 的指针赋值与 C2109/C2107 同族，按数组 vs 指针修声明
- 归类理由：C2109/C2107/C2440 指向数组与指针混用，annotation 可改
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

## 3. 每桶前三名（受限）

### GRPinput.cpp（15 条）

- 首错原文：`C2664: 'int (struct IDirectInput8A *,int *,struct IDirectInputDevice8A ** ,unsigned long)' : cannot convert parameter 2 from 'int' to 'int *'` — `pal3/src/GameBase/GRPinput.cpp:40`
- 下一步：补 IDirectInput8A/IDirectInputDevice8A 的 COM 接口声明（引擎级类型），或先判为受阻不动
- 归类理由：C2664/C2259 涉及 IDirectInput8A/IDirectInputDevice8A 的 COM 接口声明，属引擎级类型定义
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

### CameraCtrl.cpp（11 条）

- 首错原文：`C2440: '=' : cannot convert from 'float' to 'float *'` — `pal3/src/Scene/CameraCtrl.cpp:236`
- 下一步：用 IDA 核 CameraCtrl 成员偏移/类型（+0x?? 的 float vs float*），再改注解
- 归类理由：C2440 float→float* 需 IDA 核成员指针/偏移后才能定注解
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

### PAL_GDB.cpp（3 条）

- 首错原文：`C2440: '=' : cannot convert from 'unsigned long [5]' to 'unsigned int *'` — `pal3/src/Data/PAL_GDB.cpp:746`
- 下一步：用 IDA 核该全局 ulong[5] 的真实元素类型/步长，再改注解
- 归类理由：C2440 ulong[5]→uint* 需 IDA 核全局数组元素类型/步长
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

## 3. 每桶前三名（放弃）

### UIBigMap.cpp（27 条）

- 首错原文：`C2143: syntax error : missing ',' before '*'` — `pal3/src/Misc/UIBigMap.cpp:282`
- 下一步：判为 Hex-Rays 语法渲染（`<tag>::*`），无 annotation 修复路径；如需可另评估 codegen 预处理
- 归类理由：C2143/C2059 是 Hex-Rays 对成员函数指针/模板类型的语法渲染，codegen 不解析
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

### MiniGame3.cpp（6 条）

- 首错原文：`C2451: conditional expression of type 'class MiniGame3' is illegal` — `pal3/src/MiniGame/MiniGame3.cpp:35`
- 下一步：判为 Hex-Rays 把类当 bool，保持现状；如要修需引擎级重写条件表达式
- 归类理由：C2451 把类对象当 bool 条件，Hex-Rays 条件表达式限制
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

### UITitle_ArcSave.cpp（6 条）

- 首错原文：`C2059: syntax error : ')'` — `pal3/src/Misc/UITitle_ArcSave.cpp:91`
- 下一步：判为 Hex-Rays 语法残渣，无等价修复；保持现状或另开 codegen 语法清洗卡
- 归类理由：C2059 纯语法残渣（Hex-Rays 输出），codegen 无法等价修复
- 证据等级：B（错误码+文件行号指向具体声明；未做二进制复核）

## 4. 全部 64 个 fail 单元逐行

| 单元 | 错误数 | 首错码 | 首错行 | 桶 | 理由（摘要） |
|---|---|---|---|---|---|
| `pal3/src/Combat/CCBAI.cpp` | 4 | C2143 | 1297 | 放弃 | C2143 `<tag>::*` 是 Hex-Rays 成员函数指针语法渲染 |
| `pal3/src/Combat/CCBRoleState.cpp` | 9 | C2440 | 259 | 可修 | C2440 type cast UIWnd→函数指针表 |
| `pal3/src/Combat/CCBStage.cpp` | 19 | C2440 | 2249 | 可修 | C2440 函数指针类型转换 |
| `pal3/src/Combat/CCBStageCam.cpp` | 1 | C2512 | 2002 | 可修 | C2512 无默认构造 |
| `pal3/src/Combat/CCBStageScene.cpp` | 3 | C2440 | 1306 | 可修 | C2440 void*→gbVisNode* 属 codegen cast/成员类型 |
| `pal3/src/Combat/CCBSystem.cpp` | 9 | C2440 | 1331 | 可修 | C2440 int→C3DSpark* 等属成员类型/codegen cast |
| `pal3/src/Combat/CUtil.cpp` | 1 | C2440 | 168 | 可修 | C2440 int→char* 属成员类型/codegen cast |
| `pal3/src/Data/PAL_GDB.cpp` | 3 | C2440 | 746 | 受限 | C2440 ulong[5]→uint* 需 IDA 核全局数组元素类型/步长 |
| `pal3/src/Effect/CEffMgr.cpp` | 5 | C2440 | 623 | 可修 | C2440 gbRenderEffect*→ulong 属成员类型/codegen cast |
| `pal3/src/Effect/CEffModel.cpp` | 2 | C2440 | 118 | 可修 | C2440 CEffModel→void* 与 C2511 |
| `pal3/src/GameBase/GRPinput.cpp` | 15 | C2664 | 40 | 受限 | C2664/C2259 涉及 IDirectInput8A/IDirectInputDevice8A 的 COM 接口声明 |
| `pal3/src/GameBase/InputSystem.cpp` | 4 | C2036 | 35 | 可修 | C2036 void* 未知大小属指针算术 |
| `pal3/src/GameBase/PAL3.cpp` | 27 | C2440 | 226 | 可修 | C2440 void*→HWND 等属 codegen 缺显式 cast 或注解类型 |
| `pal3/src/GameBase/SoundContext.cpp` | 2 | C2440 | 39 | 可修 | C2440 PAL_GDB*→SoundContext 属 codegen cast |
| `pal3/src/MiniGame/MiniGame3.cpp` | 6 | C2451 | 35 | 放弃 | C2451 把类对象当 bool 条件 |
| `pal3/src/Misc/AStarPathFinder.cpp` | 2 | C2556 | 147 | 可修 | C2556 返回型不同重载冲突 |
| `pal3/src/Misc/Array.cpp` | 3 | C2440 | 534 | 可修 | C2440 ulong→NPC* 属数组元素类型 |
| `pal3/src/Misc/CCBUICtrl.cpp` | 18 | C2664 | 623 | 可修 | C2664 CreateUIObj(int*→CCB*) 与 C2440 |
| `pal3/src/Misc/GeomNode.cpp` | 2 | C2446 | 36 | 可修 | C2446 int→gbChain1DNode* 指针比较 |
| `pal3/src/Misc/LineupUI.cpp` | 11 | C2109 | 266 | 可修 | C2109 8 条指向数组/指针成员声明 |
| `pal3/src/Misc/MainEquipUI.cpp` | 2 | C2113 | 1103 | 放弃 | C2113 指针减指针 |
| `pal3/src/Misc/MainPropUI.cpp` | 4 | C2109 | 881 | 可修 | C2109 下标对象类型 |
| `pal3/src/Misc/MatrixStack.cpp` | 2 | C2678 | 183 | 放弃 | C2678 模板 operator== 无左操作数 |
| `pal3/src/Misc/RoleAtt.cpp` | 4 | C2556 | 74 | 可修 | C2556 返回型不同重载冲突 |
| `pal3/src/Misc/RoleCamera.cpp` | 1 | C2664 | 174 | 受限 | C2664 SetListenerOrientation 参数类型涉及音频/相机 API |
| `pal3/src/Misc/RoleShadow.cpp` | 1 | C2109 | 126 | 可修 | C2109 下标对象类型 |
| `pal3/src/Misc/SaleUI.cpp` | 33 | C2440 | 297 | 可修 | C2109/C2107/C2440 指向数组与指针混用 |
| `pal3/src/Misc/ScriptVM.cpp` | 28 | C2660 | 355 | 可修 | C2660 _ftol 0 参与 C2109 指向签名/成员类型 |
| `pal3/src/Misc/UI3DModelNode.cpp` | 1 | C2440 | 263 | 可修 | C2440 char→char* 属成员类型/codegen cast |
| `pal3/src/Misc/UIBigMap.cpp` | 27 | C2143 | 282 | 放弃 | C2143/C2059 是 Hex-Rays 对成员函数指针/模板类型的语法渲染 |
| `pal3/src/Misc/UIButton.cpp` | 5 | C2440 | 103 | 可修 | C2440 long→enum |
| `pal3/src/Misc/UIEmote.cpp` | 1 | C2440 | 144 | 可修 | C2440 ulong[23]→long* 数组元素类型 |
| `pal3/src/Misc/UIGameFrm.cpp` | 10 | C2440 | 563 | 可修 | C2440 UIScenePanel*→CCBUI* 与 C2039 |
| `pal3/src/Misc/UIGameOver.cpp` | 1 | C2113 | 255 | 放弃 | C2113 指针减指针 |
| `pal3/src/Misc/UIParabolaCtrl.cpp` | 1 | C2440 | 11 | 放弃 | C2440 类→int 是 Hex-Rays 强制转换误读 |
| `pal3/src/Misc/UISceneFrm.cpp` | 10 | C2440 | 424 | 可修 | C2440 long→enum |
| `pal3/src/Misc/UITabCtrl.cpp` | 3 | C2065 | 21 | 可修 | C2065 MEMORY 未声明 |
| `pal3/src/Misc/UITitle_ArcSave.cpp` | 6 | C2059 | 91 | 放弃 | C2059 纯语法残渣（Hex-Rays 输出） |
| `pal3/src/Misc/UITitle_BBTY.cpp` | 1 | C2664 | 75 | 可修 | C2664 函数指针参数类型 |
| `pal3/src/Misc/UITitle_XJTM.cpp` | 1 | C2109 | 623 | 可修 | C2109 下标对象类型 |
| `pal3/src/Misc/UITitle_YXXX.cpp` | 3 | C2440 | 291 | 可修 | C2440 int→int* 属成员类型/指针声明 |
| `pal3/src/Misc/gbBinkVideo.cpp` | 12 | C2440 | 1426 | 可修 | C2440 void→int 与 C2675 |
| `pal3/src/Misc/gbCamera.cpp` | 1 | C2440 | 11 | 受限 | C2440 gbMatrix4→int 需 IDA 核成员/结构体布局 |
| `pal3/src/Misc/gbChain1DNode.cpp` | 5 | C2556 | 13 | 可修 | C2556/C2371 返回型不同重载冲突 |
| `pal3/src/Render/RenderTarget.cpp` | 1 | C2440 | 1228 | 可修 | C2440 int→const char** 属成员类型 |
| `pal3/src/Render/RenderTarget3.cpp` | 1 | C2440 | 131 | 可修 | C2440 gbRenderEffect*→ulong 属成员类型/codegen cast |
| `pal3/src/Role/Actor.cpp` | 1 | C2664 | 2330 | 可修 | C2664 LoadAudioFromFile FILE* 参数类型 |
| `pal3/src/Role/Object3D.cpp` | 2 | C2664 | 43 | 可修 | C2664 gbMatrix4::RightTranslate 参数类型 |
| `pal3/src/Role/RoleSystem.cpp` | 44 | C2109 | 782 | 可修 | C2109 11 + C2440 13 指向成员数组/指针类型声明 |
| `pal3/src/Scene/Camera.cpp` | 1 | C2664 | 221 | 可修 | C2664 IntersectPlane 参数类型 |
| `pal3/src/Scene/CameraCtrl.cpp` | 11 | C2440 | 236 | 受限 | C2440 float→float* 需 IDA 核成员指针/偏移后才能定注解 |
| `pal3/src/Scene/Scene.cpp` | 22 | C2446 | 65 | 可修 | C2664 20 条集中参数类型 |
| `pal3/src/Scene/SceneObj.cpp` | 2 | C2446 | 214 | 可修 | C2446 char*→uchar* 指针比较 |
| `pal3/src/Script/PalScript.cpp` | 27 | C2664 | 635 | 可修 | C2664 CopyFrom 参数类型 + C2446/C2040 指针比较 |
| `pal3/src/Script/PalScriptMgr.cpp` | 23 | C2664 | 109 | 可修 | C2664 SetAt(void*→int) 与 C2784 模板匹配指向签名/容器元素类型 |
| `pal3/src/Script/ScriptSystem.cpp` | 13 | C2446 | 101 | 可修 | C2446/C2040 void* 比较 |
| `pal3/src/UI/EquipUI.cpp` | 6 | C2109 | 798 | 可修 | C2109 下标对象类型 |
| `pal3/src/UI/PropUI.cpp` | 4 | C2109 | 762 | 可修 | C2109 下标对象类型 |
| `pal3/src/UI/StateUI.cpp` | 4 | C2660 | 1202 | 可修 | C2660 RenderObjectScene 参数个数 |
| `pal3/src/UI/UIListBox.cpp` | 1 | C2660 | 649 | 可修 | C2660 UIDestorySystem 6 参 |
| `pal3/src/UI/UIManager.cpp` | 3 | C2039 | 108 | 可修 | C2039 gbFogParam.type 缺成员 |
| `pal3/src/UI/UIScene.cpp` | 1 | C2660 | 96 | 可修 | C2660 Normalize 参数个数 |
| `pal3/src/free_functions.cpp` | 67 | C2446 | 1511 | 可修 | C2446/C2784 等集中在 void* 比较与模板匹配 |
| `pal3/src/globals.cpp` | 2 | C2372 | 658 | 可修 | C2372 全局重定义（不同间接层） |

## 5. 复现命令

```bash
python3 - <<'PY'
import json,collections
c=json.load(open("data/status/probe_census.json"))["s2"]
f=[r for r in c["results"] if r["status"]=="fail"]
print(c["fail_own"], len(f), sum(len(r["errors"]) for r in f))
for r in f: print(r["unit"], len(r["errors"]), r["errors"][0]["code"], r["errors"][0]["line"])
PY
wc -l docs/audit/2026-12-01-fail-units-triage.md data/status/fail_units_triage_20261201.json
sha256sum docs/audit/2026-12-01-fail-units-triage.md data/status/fail_units_triage_20261201.json
```

## 6. 边界

- 只按首错码+文件行号归类，未逐单元做二进制复核；证据等级均标 B。
- `data/annotations/structs` 当前两条 M 均非本卡：`UIButton.json` 属 #123（`m_bBigFont` BYTE→char）；`UI3DModelNode.json` 是 #141 的落地（0x64 `m_nTodo_064`→`m_pAdditiveBlend`/`gbRenderEffect *`，evidence A），01:36:24 由他卡写入。
- 未跑管线；下一步动作（改注解/补探针）需另开卡并走批次规程。
