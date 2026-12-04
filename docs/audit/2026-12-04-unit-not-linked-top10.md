# `unit_not_linked` Top10 单元取证与“修好能消多少 unresolved”账

> 只读取证，未改任何注解，未跑 codegen/probe/match。

## 0. 数据来源与快照时间

- `data/status/link_unresolved_buckets.json`：`meta` 内 `generated_at 2026-12-04T07:51:07`，来源 census 提交 `73f84f7f3278`（999），live_unique=990；本桶 `unit_not_linked` 实际 **381** 条（卡片标题写 371，是更早快照）。
- `data/status/link_census.json`：`generated_at 2026-12-04T07:53:10`，linked 182、unresolved 990、LNK2001 1922。
- `data/status/probe_census.json`：`generated_at 2026-12-04T07:49:08`，229 单元、182 ok；首错/错误数取自其 `s2.results`。
- 工作树：`git rev-parse --short HEAD` = `725de6efe`；`git status --porcelain data/annotations pal3/src` 输出为空。

## 1. Top10 单元表（按本单元定义的未链接符号数排序）

| 单元 | 符号数 | 引用点合计 | 首错 code | 首错位置 | 首错原文 | 该单元错误数 |
|---|---:|---:|---|---|---|---:|
| `free_functions.cpp` | 46 | 105 | C2446 | free_functions.cpp:1513 | '<' : no conversion from 'void *' to 'int' | 41 |
| `CCBRoleState.cpp` | 41 | 47 | C2440 | CCBRoleState.cpp:258 | 'type cast' : cannot convert from 'class UIWnd' to 'void (__cdecl ** )(class UIWnd *,unsigned long)' | 7 |
| `UIScene.cpp` | 29 | 88 | C2660 | UIScene.cpp:95 | 'Normalize' : function does not take 1 parameters | 1 |
| `CameraCtrl.cpp` | 22 | 25 | C2440 | CameraCtrl.cpp:236 | '=' : cannot convert from 'float' to 'float *' | 8 |
| `CCBStage.cpp` | 21 | 37 | C2440 | CCBStage.cpp:2030 | '=' : cannot convert from 'unsigned char *' to 'char *' | 21 |
| `RoleSystem.cpp` | 20 | 29 | C2679 | RoleSystem.cpp:1141 | binary '=' : no operator defined which takes a right-hand operand of type 'const double' (or there is no acceptable conversion) | 21 |
| `PalScript.cpp` | 18 | 33 | C2664 | PalScript.cpp:635 | 'CopyFrom' : cannot convert parameter 2 from 'char [5]' to 'unsigned long *' | 24 |
| `CCBUICtrl.cpp` | 18 | 19 | C2664 | CCBUICtrl.cpp:625 | 'CreateUIObj' : cannot convert parameter 1 from 'int *' to 'class CCBUI ** ' | 17 |
| `Actor.cpp` | 15 | 24 | C2664 | Actor.cpp:2324 | 'LoadAudioFromFile' : cannot convert parameter 2 from 'int' to 'struct _iobuf *' | 1 |
| `StateUI.cpp` | 15 | 16 | C2660 | StateUI.cpp:1266 | 'RenderObjectScene' : function does not take 3 parameters | 4 |

## 2. 每单元前 5 个被引用的符号（grep 原文）

引用点 `refs` 来自 `link_census.json` 该符号的未解析引用对象列表长度；`grep_line` 是该符号 key 在 `link_census.json` 的行号，命令：
```bash
grep -nF '?DestroyEffect@' data/status/link_census.json
```

### `free_functions.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `DestroyEffect` | 15 | 270 | `"(?DestroyEffect@@YAXXZ)": [` |
| 2 | `ClearSubArraySlot` | 10 | 422 | `"(?ClearSubArraySlot@@YAHXZ)": [` |
| 3 | `gbUIQuad_RenderTextured` | 7 | 578 | `"(?gbUIQuad_RenderTextured@@YAHXZ)": [` |
| 4 | `UITextArea_Destroy` | 7 | 596 | `"(?UITextArea_Destroy@@YAXXZ)": [` |
| 5 | `UIRenderPar` | 5 | 699 | `"(?UIRenderPar@@YAHHHHHPAUgbColorQuad@@PAUgbTextureArray@@PAV_PlugInfo@@@Z)": [` |

### `CCBRoleState.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `SetRoleField` | 3 | 1067 | `"(?SetRoleField@CCBRoleState@@QAEHHH@Z)": [` |
| 2 | `InitUI` | 3 | 1072 | `"(?InitUI@CCBRoleState@@QAEHH@Z)": [` |
| 3 | `GetRoleField` | 2 | 1327 | `"(?GetRoleField@CCBRoleState@@QAEDHH@Z)": [` |
| 4 | `IsRoleAlive` | 2 | 1331 | `"(?IsRoleAlive@CCBRoleState@@QAEDH@Z)": [` |
| 5 | `GetRoleAttr` | 1 | 1747 | `"(?GetRoleAttr@CCBRoleState@@QAEHH@Z)": [` |

### `UIScene.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `SetShow` | 12 | 359 | `"(?SetShow@UIScene@@QAEHH@Z)": [` |
| 2 | `GetChildAt` | 8 | 464 | `"(?GetChildAt@UIScene@@QAEHXZ)": [` |
| 3 | `GetChildCount` | 8 | 474 | `"(?GetChildCount@UIScene@@QAEHXZ)": [` |
| 4 | `SetPosY` | 6 | 613 | `"(?SetPosY@UIScene@@QAEXH@Z)": [` |
| 5 | `CalcViewTransform` | 5 | 776 | `"(?CalcViewTransform@UIScene@@QAEHH@Z)": [` |

### `CameraCtrl.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `GetViewTarget` | 2 | 1351 | `"(?GetViewTarget@CameraCtrl@@QAEPAXPAXPAM@Z)": [` |
| 2 | `SetAsCurrent` | 2 | 1359 | `"(?SetAsCurrent@CameraCtrl@@QAEXH@Z)": [` |
| 3 | `HandleCameraEvent` | 2 | 1711 | `"(?HandleCameraEvent@CameraCtrl@@QAEHHH@Z)": [` |
| 4 | `OnIdle` | 1 | 2479 | `"(?OnIdle@CameraCtrl@@QAEXXZ)": [` |
| 5 | `OnIdleB` | 1 | 2482 | `"(?OnIdleB@CameraCtrl@@QAEXXZ)": [` |

### `CCBStage.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `SetTaskState` | 6 | 645 | `"(?SetTaskState@CCBStage@@QAEDH@Z)": [` |
| 2 | `GetTaskParam` | 6 | 653 | `"(?GetTaskParam@CCBStage@@QAEHHH@Z)": [` |
| 3 | `PassCmd` | 3 | 1217 | `"(?PassCmd@CCBStage@@QAEHPAX@Z)": [` |
| 4 | `GetAlive` | 3 | 1222 | `"(?GetAlive@CCBStage@@QAEPADPAH@Z)": [` |
| 5 | `CheckValid` | 2 | 1547 | `"(?CheckValid@CCBStage@@QAEHH@Z)": [` |

### `RoleSystem.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `SetBlendMode` | 4 | 1031 | `"(?SetBlendMode@RoleSystem@@QAEXM@Z)": [` |
| 2 | `RecalcAggregatedStats` | 4 | 1049 | `"(?RecalcAggregatedStats@RoleSystem@@QAEHD@Z)": [` |
| 3 | `FlushCommandQueue` | 2 | 1591 | `"(?FlushCommandQueue@RoleSystem@@QAEHXZ)": [` |
| 4 | `GetRolePtr` | 2 | 1691 | `"(?GetRolePtr@RoleSystem@@QAEHH@Z)": [` |
| 5 | `UpdateTransform_2710` | 2 | 1695 | `"(?UpdateTransform_2710@RoleSystem@@QAEHXZ)": [` |

### `PalScript.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `OpenScript` | 7 | 587 | `"(?OpenScript@PalScript@@QAEPAVgbVFileSystem@@PBDD@Z)": [` |
| 2 | `Cleanup` | 3 | 1202 | `"(?Cleanup@PalScript@@QAEXXZ)": [` |
| 3 | `LoadModel` | 3 | 1237 | `"(?LoadModel@PalScript@@QAEPAVgbGeomNode@@PBDH@Z)": [` |
| 4 | `SetAppName` | 2 | 1403 | `"(?SetAppName@PalScript@@QAEPADPAD@Z)": [` |
| 5 | `ResetAll` | 2 | 1471 | `"(?ResetAll@PalScript@@QAEHXZ)": [` |

### `CCBUICtrl.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `LoadTextureSequence` | 2 | 1667 | `"(?LoadTextureSequence@CCBUICtrl@@QAEHFD@Z)": [` |
| 2 | `ChangeNumTxt` | 1 | 1876 | `"(?ChangeNumTxt@CCBUICtrl@@QAEIXZ)": [` |
| 3 | `CountAttackSequences` | 1 | 1960 | `"(?CountAttackSequences@CCBUICtrl@@QAEDXZ)": [` |
| 4 | `AddTask` | 1 | 2083 | `"(?AddTask@CCBUICtrl@@QAEHPAVtagUITask@@H@Z)": [` |
| 5 | `LoadSceneByIndex` | 1 | 2467 | `"(?LoadSceneByIndex@CCBUICtrl@@QAEHH@Z)": [` |

### `Actor.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `PlayAction` | 4 | 1061 | `"(?PlayAction@Actor@@QAEHH@Z)": [` |
| 2 | `LoadActionSequences` | 3 | 1317 | `"(?LoadActionSequences@Actor@@QAEXPBDH@Z)": [` |
| 3 | `LoadSaveData` | 2 | 1647 | `"(?LoadSaveData@Actor@@QAEHPAD@Z)": [` |
| 4 | `DispatchAction` | 2 | 1671 | `"(?DispatchAction@Actor@@QAEHH@Z)": [` |
| 5 | `QueryState` | 2 | 1675 | `"(?QueryState@Actor@@QAEHH@Z)": [` |

### `StateUI.cpp`

| # | 符号（方法） | 引用点 | grep 行号 | grep 原文 |
|---:|---|---:|---:|---|
| 1 | `DispatchSlotMethod` | 2 | 1579 | `"(?DispatchSlotMethod@StateUI@@QAEHHI@Z)": [` |
| 2 | `UpdateScrollValues` | 1 | 2524 | `"(?UpdateScrollValues@StateUI@@QAEHXZ)": [` |
| 3 | `DisplayCaption` | 1 | 2527 | `"(?DisplayCaption@StateUI@@QAEXH@Z)": [` |
| 4 | `SetSelectedTab` | 1 | 2956 | `"(?SetSelectedTab@StateUI@@QAEHE@Z)": [` |
| 5 | `SelectTab1` | 1 | 2965 | `"(?SelectTab1@StateUI@@QAEHE@Z)": [` |

## 3. “修好该单元可减少多少 unresolved”估算

算法（上界，不是承诺）：
1. 对每个单元，取本桶中 `definition` 落在该单元的符号数 N——这些符号当前各自占 1 条 unresolved 条目；单元完整修复并链接后，这 N 条消失。
2. 参考权重 R = 该单元所有符号的 `ref_sites` 之和，表示修复后一并消失的引用点数量。
3. 汇总：Top10 合计 **245 个唯一符号 / 423 个引用点**；全部 36 个单元合计 **381 / 648**。因此“全修”理论上最多消 381 条（100%），Top10 最多消 245 条（64.3%）。
4. 上界成立的前提：一次修好整单元且不引入新错误；若只修部分函数、符号仍被别的定义覆盖、或修复暴露新的 C 错误，实际消减会小于该值。引用点不是唯一符号数，不能直接与 990 总 unresolved 相加。

| 口径 | 唯一符号 | 占比 | 引用点 | 占比 |
|---|---:|---:|---:|---:|
| Top10 | 245 | 64.3% | 423 | 65.3% |
| 全部36单元 | 381 | 100% | 648 | 100% |
| 全库 unresolved 总数 | 990 | — | — | — |

## 4. 排序说明

主序=本单元定义的未链接符号数（直接对应可消 unresolved 条目数），次序=引用点合计（反映波及面）。不按“错误数”排序：错误数受 C1003 截断/宏展开影响，且修一个函数可能顺带清掉多条错误，不能一一映射到链接符号。

## 5. 未改注解 / 未跑编译

- 本卡只写本文件；`git status --porcelain data/annotations pal3/src` 为空。
- 未运行 `codegen`、`probe`、`match`；未触碰 `globals.json`/`pipeline/`。

## 6. 复跑命令

```bash
python3 - <<'PY'
import json,collections,os
b=json.load(open("data/status/link_unresolved_buckets.json"))
u=b["buckets"]["unit_not_linked"]
units=collections.defaultdict(list)
for it in u: units[it["definition"].split(":")[0]].append(it)
rows=sorted(((len(v),sum((x.get("ref_sites") or 0) for x in v),k) for k,v in units.items()),reverse=True)
print("units",len(rows),"symbols",sum(r[0] for r in rows),"refs",sum(r[1] for r in rows))
for n,refs,k in rows[:10]: print(n,refs,os.path.basename(k))
PY
```

## 7. 边界

- 引用对象是链接器 `.obj` 名，未反解回源单元；`ref_sites` 是引用点计数，不等于“其他单元”数。
- 首错来自当前 `probe_census`（07:49），若之后树被重生成，首错会漂移；重跑前先核对本文件 §0 时间戳。
