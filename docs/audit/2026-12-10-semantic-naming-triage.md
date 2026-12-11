# N27 30 + N28 59 语义缺口逐条定谳（#642，只读）

- 生成时点：2026-12-10T10:23:21+08:00
- 口径：`pipeline/check_annotations.py:65/66` 的 `_N27_RE`/`_N28_RE`；只扫 `structs/*.json` 的 methods/known_members。
- 人口：N27 **30** + N28 **59** = **89**；分类 N27 A/B/C = 0/2/28；N28 A/B/C = 3/26/30。
- 只读：未改 `data/annotations/structs/`、`functions.json`、`globals.json`；A 类只给建议名，不落库。

## 0 结论

- A 类 3 条：`Scene:0x8c m_aabb`（N28 误收，建议保留并补 note）、`UIListBox:0x43e8a0 Render_E8A0`（体为列表行绘制，建议 `RenderItems`）、`UISceneMap:0x529c80 Render_529c80`（体为 offset quad 渲染，建议 `RenderOffsetQuad`）。
- B 类 26 条：都有结构位/弱访问，但缺“谁消费/什么语义”；每条给出下一个 VA 或入口，不把地址后缀直接改成语义名。
- C 类 58 条：无独立访问点/语义，按命名铁律保留诚实占位；两族各给 ≤5 批建议，C 批预期下降 0，不用改名硬凑。

## 1 口径与命令

```bash
python3 - <<'PY'
import sys; sys.path.insert(0,"pipeline")
import check_annotations as c
e,w27,w28=c.naming_rule_checks(".")
print(len(e),len(w27),len(w28))
PY
# 期望输出：0 30 59
```

首次出现位置按 `data/annotations/structs/<Cls>.json` 内首个 `"name": "<现名>"` 行号记录；同址在两族各出现一次，不合并。

## 2 N27 30 条逐条

| # | 类:key | 现名 | 类型 | 首次出现 | 判定 | 依据/缺什么 | 建议名/下一个 VA | 批次 |
|---|---|---|---|---|---|---|---|---|
| N27-01 | `ARC_RoleAtt:0x6` | `_todo_006` | `char[66]` | `data/annotations/structs/ARC_RoleAtt.json:18#0x6` | **C** | Remark[512] 布局与 PDB 不一致，0x6..0x47 为 Create 0x4A16C0 写集之外的未访问区；缺字段类型/消费点。 | — / 0x4A16C0 | N27-3 |
| N27-02 | `ARC_RoleAtt:0x74` | `_todo_074` | `char[188]` | `data/annotations/structs/ARC_RoleAtt.json:103#0x74` | **C** | 0x74..0x12F 为 Create 0x4A16C0 写集间隔，未访问；缺类型/消费点。 | — / 0x4A16C0 | N27-3 |
| N27-03 | `PalScript:0x728` | `_todo_730` | `float` | `data/annotations/structs/PalScript.json:1227#0x728` | **B** | 仅 Array::_nearby_411780 内 fstp flt_C11098 一处写，未证消费语义；先查 0x411780 与 0xC11098 的读点。 | — / 0x411780 | N27-2 |
| N27-04 | `PalScript:0x764` | `_todo_764` | `int` | `data/annotations/structs/PalScript.json:1249#0x764` | **B** | 仅 Role_Role ctor 内 mov dword_C110CC 一处写，未证消费语义；先查 0xC110CC 的读写点。 | — / 0xC110CC | N27-2 |
| N27-05 | `PalScriptSlotStateOverlay:0x35c` | `_todo_4e8` | `int` | `data/annotations/structs/PalScriptSlotStateOverlay.json:54#0x35c` | **C** | 与 PalScript 槽状态 0x35c 同布局但 PalScript 同偏移仍 _todo_4e8；无独立名证据。 | — / PalScript.script_state+0x35c | N27-2 |
| N27-06 | `UIRoleDialog:0x50` | `_todo_050` | `char[32]` | `data/annotations/structs/UIRoleDialog.json:12#0x50` | **C** | char[32]，ctor 0x4A12F0 不构造 0x50..0x6F；无访问点。 | — / 0x4A12F0 | N27-4 |
| N27-07 | `tagFormationSceneState:0x35c` | `_todo_4e8` | `int` | `data/annotations/structs/tagFormationSceneState.json:49#0x35c` | **C** | 与 PalScript/Overlay 的 0x35c 同布局；无独立名证据。 | — / PalScript.script_state+0x35c | N27-2 |
| N27-08 | `tagRoleActionState:0x1` | `_todo_18D` | `_BYTE` | `data/annotations/structs/tagRoleActionState.json:6#0x1` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-09 | `tagRoleActionState:0x24` | `_todo_1B0` | `int` | `data/annotations/structs/tagRoleActionState.json:11#0x24` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-10 | `tagRoleActionState:0x4c` | `_todo_1B8` | `float` | `data/annotations/structs/tagRoleActionState.json:26#0x4c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-11 | `tagRoleActionState:0x54` | `_todo_01E0` | `float` | `data/annotations/structs/tagRoleActionState.json:31#0x54` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-12 | `tagRoleActionState:0x58` | `_todo_1C4` | `float` | `data/annotations/structs/tagRoleActionState.json:36#0x58` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-13 | `tagRoleActionState:0x5c` | `_todo_1C8` | `float` | `data/annotations/structs/tagRoleActionState.json:41#0x5c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-14 | `tagRoleActionState:0x60` | `_todo_1CC` | `float` | `data/annotations/structs/tagRoleActionState.json:46#0x60` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-15 | `tagRoleActionState:0x64` | `_todo_1D0` | `float` | `data/annotations/structs/tagRoleActionState.json:51#0x64` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-16 | `tagRoleActionState:0x68` | `_todo_1F4` | `float` | `data/annotations/structs/tagRoleActionState.json:56#0x68` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-17 | `tagRoleActionState:0x6c` | `_todo_1F8` | `float` | `data/annotations/structs/tagRoleActionState.json:61#0x6c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-18 | `tagRoleActionState:0x70` | `_todo_1FC` | `float` | `data/annotations/structs/tagRoleActionState.json:66#0x70` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-19 | `tagRoleActionState:0x2dc` | `_todo_468` | `int` | `data/annotations/structs/tagRoleActionState.json:171#0x2dc` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-20 | `tagRoleActionState:0x374` | `_todo_500` | `int` | `data/annotations/structs/tagRoleActionState.json:186#0x374` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-21 | `tagRoleActionState:0x37c` | `_todo_508` | `int` | `data/annotations/structs/tagRoleActionState.json:191#0x37c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N27-1 |
| N27-22 | `tagRoleSystemData:0x64` | `_todo_064` | `int` | `data/annotations/structs/tagRoleSystemData.json:36#0x64` | **C** | effect 参数区与型字段交插，跨结构同名多视图；source 明记“参数区与型字段交插、共享 effect 参数布局”，无独立位面语义。 | — / 跨结构同偏移对照（无单 VA） | N27-1 |
| N27-23 | `tagRoleSystemData:0x104` | `_todo_104` | `float` | `data/annotations/structs/tagRoleSystemData.json:66#0x104` | **C** | effect 参数区与型字段交插，跨结构同名多视图；source 明记“参数区与型字段交插、共享 effect 参数布局”，无独立位面语义。 | — / 跨结构同偏移对照（无单 VA） | N27-1 |
| N27-24 | `tagRoleSystemData:0x118` | `_todo_118` | `float` | `data/annotations/structs/tagRoleSystemData.json:72#0x118` | **C** | effect 参数区与型字段交插，跨结构同名多视图；source 明记“参数区与型字段交插、共享 effect 参数布局”，无独立位面语义。 | — / 跨结构同偏移对照（无单 VA） | N27-1 |
| N27-25 | `tagRoleSystemData:0x154` | `_todo_154` | `int` | `data/annotations/structs/tagRoleSystemData.json:78#0x154` | **C** | effect 参数区与型字段交插，跨结构同名多视图；source 明记“参数区与型字段交插、共享 effect 参数布局”，无独立位面语义。 | — / 跨结构同偏移对照（无单 VA） | N27-1 |
| N27-26 | `tagRoleSystemData:0x168` | `_todo_168` | `int` | `data/annotations/structs/tagRoleSystemData.json:84#0x168` | **C** | effect 参数区与型字段交插，跨结构同名多视图；source 明记“参数区与型字段交插、共享 effect 参数布局”，无独立位面语义。 | — / 跨结构同偏移对照（无单 VA） | N27-1 |
| N27-27 | `tagRoleSystemData:0x17c` | `_todo_17C` | `int` | `data/annotations/structs/tagRoleSystemData.json:90#0x17c` | **C** | effect 参数区与型字段交插，跨结构同名多视图；source 明记“参数区与型字段交插、共享 effect 参数布局”，无独立位面语义。 | — / 跨结构同偏移对照（无单 VA） | N27-1 |
| N27-28 | `tagRoleSystemData:0x190` | `_todo_190` | `int` | `data/annotations/structs/tagRoleSystemData.json:96#0x190` | **C** | effect 参数区与型字段交插，跨结构同名多视图；source 明记“参数区与型字段交插、共享 effect 参数布局”，无独立位面语义。 | — / 跨结构同偏移对照（无单 VA） | N27-1 |
| N27-29 | `tagStageRoleData:0x6c` | `_todo_06C` | `float` | `data/annotations/structs/tagStageRoleData.json:66#0x6c` | **C** | 仅定义/初始化写，无函数消费；缺消费点。 | — / tagStageRoleData ctor | N27-3 |
| N27-30 | `tagStageRoleData:0x74` | `_todo_074` | `float` | `data/annotations/structs/tagStageRoleData.json:78#0x74` | **C** | 仅定义/初始化写，无函数消费；缺消费点。 | — / tagStageRoleData ctor | N27-3 |

## 3 N28 59 条逐条

| # | 类:key | 现名 | 类型 | 首次出现 | 判定 | 依据/缺什么 | 建议名/下一个 VA | 批次 |
|---|---|---|---|---|---|---|---|---|
| N28-31 | `PalScriptMgr:0x13b0` | `m_nField_13AC` | `int` | `data/annotations/structs/PalScriptMgr.json:1241#0x13b0` | **B** | source=binary_scan:1refs；偏移别名 13AC/13B0，只有 1 个引用，未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-32 | `PalScriptMgr:0x146c` | `m_nField_1468` | `int` | `data/annotations/structs/PalScriptMgr.json:1248#0x146c` | **B** | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-33 | `PalScriptMgr:0x1494` | `m_nField_1490` | `int` | `data/annotations/structs/PalScriptMgr.json:1254#0x1494` | **B** | source=binary_scan:1refs；0x1490 别名，未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-34 | `PalScriptMgr:0x1568` | `m_nField_1564` | `int` | `data/annotations/structs/PalScriptMgr.json:1261#0x1568` | **B** | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-35 | `PalScriptMgr:0x1600` | `m_nField_15FC` | `int` | `data/annotations/structs/PalScriptMgr.json:1268#0x1600` | **B** | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-36 | `PalScriptMgr:0x162c` | `m_nField_1628` | `int` | `data/annotations/structs/PalScriptMgr.json:1275#0x162c` | **B** | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-37 | `PalScriptMgr:0x1b14` | `m_nField_1B10` | `int` | `data/annotations/structs/PalScriptMgr.json:1282#0x1b14` | **B** | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-38 | `PalScriptMgr:0x1b64` | `m_nField_1B60` | `int` | `data/annotations/structs/PalScriptMgr.json:1289#0x1b64` | **B** | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-39 | `PalScriptMgr:0x1c10` | `m_nField_1C0C` | `int` | `data/annotations/structs/PalScriptMgr.json:1296#0x1c10` | **B** | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | — / binary_scan 1ref（未记入口） | N28-1 |
| N28-40 | `PalScriptSlotStateOverlay:0x35c` | `_todo_4e8` | `int` | `data/annotations/structs/PalScriptSlotStateOverlay.json:54#0x35c` | **C** | 与 PalScript 同布局但 PalScript 0x35C 仍 _todo_4e8；无独立名证据。 | — / PalScript.script_state+0x35c | N28-5 |
| N28-41 | `RenderTarget2:0x004c5740` | `Render_5740` | `—` | `data/annotations/structs/RenderTarget2.json:579#0x004c5740` | **B** | 体 129B 是释放 +0xC 数组（步长 152）并清零，不是渲染；名称与体冲突，需调用点/上层语义。 | — / 0x4C5740 | N28-1 |
| N28-42 | `Scene:0x8c` | `m_aabb` | `gbAABBox` | `data/annotations/structs/Scene.json:18#0x8c` | **A** | A：`Scene::Reset(void)@0x0041F6F0` 直接写 `this->m_aabb.min.x = 0.0`（docs/audit/2026-12-03-addr-suffix-rename-batch1.md 行 38）；类型 gbAABBox，N28 因 `_aabb` 字母全为十六进制而误收。 | m_aabb（保留；补 name_note「AABB，非地址后缀」） / 0x8c | N28-4 |
| N28-43 | `String:0xc` | `_gap_000` | `int` | `data/annotations/structs/String.json:154#0xc` | **C** | 0xC 是 gap，`_gap_000` 的后缀 000 不是当前偏移（0xC），也不是 VA；无成员访问。 | — / String 方法/ctor | N28-5 |
| N28-44 | `TaskMgr_SceneObjParam_SceneObj:0x0` | `m_nTodo_000` | `void *` | `data/annotations/structs/TaskMgr_SceneObjParam_SceneObj.json:6#0x0` | **C** | source 记 33 处 1/0 flag 存取，但名字串扰、33 命中散在他类；既有 note 对“对象指针槽 vs flag”自相矛盾。 | — / TaskMgr 调用点（无单 VA） | N28-5 |
| N28-45 | `UICamera:0x278` | `m_nTodo_278` | `int` | `data/annotations/structs/UICamera.json:114#0x278` | **B** | source=binary_scan:1refs；未证语义；先查该 ref 所属 UICamera 方法。 | — / binary_scan 1ref（未记入口） | N28-4 |
| N28-46 | `UIGameFrm:0x0044f8d0` | `_init_44f8d0` | `—` | `data/annotations/structs/UIGameFrm.json:403#0x0044f8d0` | **B** | source 指 IDB 限定名 CGameData::_init_44f8d0，归属应先迁 CGameData；当前 UIGameFrm 条目为错归属。 | — / 0x44F8D0 / CGameData | N28-4 |
| N28-47 | `UIGameFrm:0x44` | `m_nField_044` | `int` | `data/annotations/structs/UIGameFrm.json:178#0x44` | **B** | ctor memset 只能证清零；source 记为 gap_r2，语义未证；先查 0x44F130/0x44F4C0 对 +0x44 的读写。 | — / 0x44F130 | N28-4 |
| N28-48 | `UIItem:0x4c` | `m_nTodo_04C` | `int` | `data/annotations/structs/UIItem.json:18#0x4c` | **B** | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem ctor 与渲染方法的 +0x4C 读点。 | — / UIItem ctor | N28-4 |
| N28-49 | `UIItem:0x50` | `m_nTodo_050` | `int` | `data/annotations/structs/UIItem.json:24#0x50` | **B** | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem 方法对 +0x50 的读点。 | — / UIItem ctor | N28-4 |
| N28-50 | `UIItem:0x54` | `m_nTodo_054` | `int` | `data/annotations/structs/UIItem.json:30#0x54` | **B** | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem 方法对 +0x54 的读点。 | — / UIItem ctor | N28-4 |
| N28-51 | `UIItem:0x58` | `m_nTodo_058` | `int` | `data/annotations/structs/UIItem.json:36#0x58` | **B** | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem 方法对 +0x58 的读点。 | — / UIItem ctor | N28-4 |
| N28-52 | `UIItem:0x5c` | `m_nTodo_05C` | `int` | `data/annotations/structs/UIItem.json:42#0x5c` | **B** | source=reverted_auto_semantic:2x_access；两次访问不足且曾回退，缺稳定语义。 | — / UIItem 方法 +0x5C | N28-4 |
| N28-53 | `UIListBox:0x0043def0` | `Render_DEF0` | `—` | `data/annotations/structs/UIListBox.json:245#0x0043def0` | **B** | 体 26B = Release(this->UIWnd)+memset(this,0)，是清理而非 Render；名称与体冲突，需调用点判 Clear/Reset。 | — / 0x43DEF0 | N28-2 |
| N28-54 | `UIListBox:0x0043e8a0` | `Render_E8A0` | `—` | `data/annotations/structs/UIListBox.json:517#0x0043e8a0` | **A** | A：decomp `UIListBox_Render_E8A0void_0043e8a0.json` size 764；体读 m_bvisible/m_bfocus/m_pData/m_rect/firstshow 并调 gbUIQuad_RenderTextured，逐项绘制列表行；入口即 0x43E8A0。 | RenderItems / 0x0043e8a0 | N28-2 |
| N28-55 | `UIManager:0x4` | `_gap_004` | `char[12]` | `data/annotations/structs/UIManager.json:11#0x4` | **C** | 0x4 char[12] gap，无访问点；后缀 004 不是当前偏移。 | — / UIManager ctor | N28-5 |
| N28-56 | `UIRoleDialog:0x50` | `_todo_050` | `char[32]` | `data/annotations/structs/UIRoleDialog.json:12#0x50` | **C** | char[32]，ctor 0x4A12F0 不构造 0x50..0x6F；无访问点。 | — / 0x4A12F0 | N28-5 |
| N28-57 | `UIScene:0x50` | `m_nTodo_050` | `unsigned char` | `data/annotations/structs/UIScene.json:32#0x50` | **B** | source=binary:raw_1vote；单票 unsigned char，无消费语义；先查 UIScene Update/Render 对 +0x50 的读写。 | — / UIScene Update/Render | N28-4 |
| N28-58 | `UIScene:0xc9` | `m_nTodo_0C9` | `unsigned char` | `data/annotations/structs/UIScene.json:219#0xc9` | **C** | source=raw_decomp:Hex-Rays_type_cast / raw_1vote；仅类型转换或单票，无消费语义。 | — / UIScene Update/Render | N28-5 |
| N28-59 | `UISceneMap:0x00529c80` | `Render_529c80` | `—` | `data/annotations/structs/UISceneMap.json:308#0x00529c80` | **A** | A：decomp `UISceneMap_Render_529c80void_00529c80.json` size 103；体 `if (this[1].m_state[18]) gbUIQuad_RenderOffsetQuad();`，入口即 0x529C80。 | RenderOffsetQuad / 0x00529c80 | N28-2 |
| N28-60 | `UIScenePanel:0x2900` | `m_Static_10496` | `UIStatic` | `data/annotations/structs/UIScenePanel.json:286#0x2900` | **B** | ctor 调 UIStatic::_UIStatic 只能证类型/构造，未证业务角色；先查 CreateSettingsUI/ProcessMessage 对该 static 的读写。 | — / 0x44C120 | N28-3 |
| N28-61 | `UIScenePanel:0x2998` | `m_Static_10648` | `UIStatic` | `data/annotations/structs/UIScenePanel.json:292#0x2998` | **B** | ctor 调 UIStatic::_UIStatic 只能证类型/构造，未证业务角色；先查 CreateSettingsUI/ProcessMessage。 | — / 0x44C120 | N28-3 |
| N28-62 | `UIScenePanel:0x2a30` | `m_Static_10800` | `UIStatic` | `data/annotations/structs/UIScenePanel.json:298#0x2a30` | **B** | ctor 调 UIStatic::_UIStatic 只能证类型/构造，未证业务角色；先查 CreateSettingsUI/ProcessMessage。 | — / 0x44C120 | N28-3 |
| N28-63 | `UIScenePanel:0x3614` | `m_nTodo_3614` | `int` | `data/annotations/structs/UIScenePanel.json:604#0x3614` | **C** | source 记 corpus 无用法或仅 ctor 清零/走查基；#75 已判五面不闭合不赋名。 | — / Update 0x43B1E0 / ProcessMessage 0x43B900 | N28-3 |
| N28-64 | `UIScenePanel:0x3631` | `m_nTodo_3631` | `unsigned char` | `data/annotations/structs/UIScenePanel.json:628#0x3631` | **C** | source 记 corpus 无用法或仅 ctor 清零/走查基；#75 已判五面不闭合不赋名。 | — / Update 0x43B1E0 / ProcessMessage 0x43B900 | N28-3 |
| N28-65 | `UIScenePanel:0x3632` | `m_nTodo_3632` | `unsigned char` | `data/annotations/structs/UIScenePanel.json:634#0x3632` | **C** | source 记 corpus 无用法或仅 ctor 清零/走查基；#75 已判五面不闭合不赋名。 | — / Update 0x43B1E0 / ProcessMessage 0x43B900 | N28-3 |
| N28-66 | `UIWnd:0x004d589c` | `SetRect_589c` | `—` | `data/annotations/structs/UIWnd.json:124#0x004d589c` | **B** | source=pdb，但同类已有 SetRect 0x445FA0；0x4D589C 可能是另一 owner/转发，需 xref 与 PDB 双查。 | — / 0x4D589C | N28-2 |
| N28-67 | `WeatherEffectNode:0x005420b4` | `GetBoundSphere_5420b4` | `—` | `data/annotations/structs/WeatherEffectNode.json:242#0x005420b4` | **B** | source 记 thunk 地址注册+declaration_only；同类已有 GetBoundSphere 0x54207E，需 import/PDB 对账确认是否同义。 | — / 0x5420B4 | N28-2 |
| N28-68 | `WeatherEffectNode:0x005420c6` | `Update_5420c6` | `—` | `data/annotations/structs/WeatherEffectNode.json:267#0x005420c6` | **B** | source 记 thunk 地址注册+declaration_only；同类已有 Update 0x54208A，需 import/PDB 对账确认是否同义。 | — / 0x5420C6 | N28-2 |
| N28-69 | `tagCombatTimerState:0x8` | `m_nTodo_69C` | `int` | `data/annotations/structs/tagCombatTimerState.json:11#0x8` | **C** | source 记 usage 命中 0（zero-corpus）；无读写点。 | — / 全类 usage 扫描（0 命中） | N28-5 |
| N28-70 | `tagCombatTimerState:0x5c` | `m_nTodo_6F0` | `float` | `data/annotations/structs/tagCombatTimerState.json:31#0x5c` | **C** | source 记 usage 命中 0（zero-corpus）；无读写点。 | — / 全类 usage 扫描（0 命中） | N28-5 |
| N28-71 | `tagCombatTimerState:0x68` | `m_nTodo_6FC` | `float` | `data/annotations/structs/tagCombatTimerState.json:37#0x68` | **C** | source 记 usage 命中 0（zero-corpus）；无读写点。 | — / 全类 usage 扫描（0 命中） | N28-5 |
| N28-72 | `tagCombatTimerState:0x6c` | `m_nTodo_700` | `float` | `data/annotations/structs/tagCombatTimerState.json:43#0x6c` | **C** | source 记 usage 命中 0（zero-corpus）；无读写点。 | — / 全类 usage 扫描（0 命中） | N28-5 |
| N28-73 | `tagCombatTimerState:0x70` | `m_nTodo_704` | `float` | `data/annotations/structs/tagCombatTimerState.json:49#0x70` | **C** | source 记 usage 命中 0（zero-corpus）；无读写点。 | — / 全类 usage 扫描（0 命中） | N28-5 |
| N28-74 | `tagFormationSceneState:0x35c` | `_todo_4e8` | `int` | `data/annotations/structs/tagFormationSceneState.json:49#0x35c` | **C** | 与 PalScript/Overlay 的 0x35C 同布局，PalScript 同偏移仍 _todo_4e8；无独立语义。 | — / PalScript.script_state+0x35c | N28-5 |
| N28-75 | `tagPartyInitView:0x0` | `_gap_50814` | `_BYTE[2]` | `data/annotations/structs/tagPartyInitView.json:6#0x0` | **C** | 0x0 是 2B gap，`_gap_50814` 是合成型哈希后缀，不是当前偏移/VA；无成员访问。 | — / SceneMgr 合成型布局 | N28-5 |
| N28-76 | `tagRoleActionState:0x1` | `_todo_18D` | `_BYTE` | `data/annotations/structs/tagRoleActionState.json:6#0x1` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-77 | `tagRoleActionState:0x24` | `_todo_1B0` | `int` | `data/annotations/structs/tagRoleActionState.json:11#0x24` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-78 | `tagRoleActionState:0x4c` | `_todo_1B8` | `float` | `data/annotations/structs/tagRoleActionState.json:26#0x4c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-79 | `tagRoleActionState:0x54` | `_todo_01E0` | `float` | `data/annotations/structs/tagRoleActionState.json:31#0x54` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-80 | `tagRoleActionState:0x58` | `_todo_1C4` | `float` | `data/annotations/structs/tagRoleActionState.json:36#0x58` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-81 | `tagRoleActionState:0x5c` | `_todo_1C8` | `float` | `data/annotations/structs/tagRoleActionState.json:41#0x5c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-82 | `tagRoleActionState:0x60` | `_todo_1CC` | `float` | `data/annotations/structs/tagRoleActionState.json:46#0x60` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-83 | `tagRoleActionState:0x64` | `_todo_1D0` | `float` | `data/annotations/structs/tagRoleActionState.json:51#0x64` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-84 | `tagRoleActionState:0x68` | `_todo_1F4` | `float` | `data/annotations/structs/tagRoleActionState.json:56#0x68` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-85 | `tagRoleActionState:0x6c` | `_todo_1F8` | `float` | `data/annotations/structs/tagRoleActionState.json:61#0x6c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-86 | `tagRoleActionState:0x70` | `_todo_1FC` | `float` | `data/annotations/structs/tagRoleActionState.json:66#0x70` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-87 | `tagRoleActionState:0x2dc` | `_todo_468` | `int` | `data/annotations/structs/tagRoleActionState.json:171#0x2dc` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-88 | `tagRoleActionState:0x374` | `_todo_500` | `int` | `data/annotations/structs/tagRoleActionState.json:186#0x374` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |
| N28-89 | `tagRoleActionState:0x37c` | `_todo_508` | `int` | `data/annotations/structs/tagRoleActionState.json:191#0x37c` | **C** | 14 个字段仅在 decomp 中经指针基址访问，无绝对地址/类内命名引用；#582 已判 C（docs/audit/2026-12-08-n27-todo-names.md §3）。 | — / 全量 disp 谱/指针基址分析（无单 VA） | N28-5 |

## 4 A 类证据（3 条）

### N28-42 `Scene:0x8c` → `m_aabb（保留；补 name_note「AABB，非地址后缀」）`

- 现名：`m_aabb`；类型：`gbAABBox`；首次出现：`data/annotations/structs/Scene.json:18#0x8c`
- 证据：A：`Scene::Reset(void)@0x0041F6F0` 直接写 `this->m_aabb.min.x = 0.0`（docs/audit/2026-12-03-addr-suffix-rename-batch1.md 行 38）；类型 gbAABBox，N28 因 `_aabb` 字母全为十六进制而误收。
- 落地建议：只读卡不改；若后续开卡，先补 `name_note` 再改名，跑 `check`/`probe` 两态。

### N28-54 `UIListBox:0x0043e8a0` → `RenderItems`

- 现名：`Render_E8A0`；类型：`None`；首次出现：`data/annotations/structs/UIListBox.json:517#0x0043e8a0`
- 证据：A：decomp `UIListBox_Render_E8A0void_0043e8a0.json` size 764；体读 m_bvisible/m_bfocus/m_pData/m_rect/firstshow 并调 gbUIQuad_RenderTextured，逐项绘制列表行；入口即 0x43E8A0。
- 落地建议：只读卡不改；若后续开卡，先补 `name_note` 再改名，跑 `check`/`probe` 两态。

### N28-59 `UISceneMap:0x00529c80` → `RenderOffsetQuad`

- 现名：`Render_529c80`；类型：`None`；首次出现：`data/annotations/structs/UISceneMap.json:308#0x00529c80`
- 证据：A：decomp `UISceneMap_Render_529c80void_00529c80.json` size 103；体 `if (this[1].m_state[18]) gbUIQuad_RenderOffsetQuad();`，入口即 0x529C80。
- 落地建议：只读卡不改；若后续开卡，先补 `name_note` 再改名，跑 `check`/`probe` 两态。

## 5 B 类逐条缺什么（26 条）

| # | 类:key | 现名 | 缺什么 | 下一个 VA/入口 |
|---|---|---|---|---|
| N27-03 | `PalScript:0x728` | `_todo_730` | 仅 Array::_nearby_411780 内 fstp flt_C11098 一处写，未证消费语义；先查 0x411780 与 0xC11098 的读点。 | `0x411780` |
| N27-04 | `PalScript:0x764` | `_todo_764` | 仅 Role_Role ctor 内 mov dword_C110CC 一处写，未证消费语义；先查 0xC110CC 的读写点。 | `0xC110CC` |
| N28-31 | `PalScriptMgr:0x13b0` | `m_nField_13AC` | source=binary_scan:1refs；偏移别名 13AC/13B0，只有 1 个引用，未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-32 | `PalScriptMgr:0x146c` | `m_nField_1468` | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-33 | `PalScriptMgr:0x1494` | `m_nField_1490` | source=binary_scan:1refs；0x1490 别名，未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-34 | `PalScriptMgr:0x1568` | `m_nField_1564` | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-35 | `PalScriptMgr:0x1600` | `m_nField_15FC` | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-36 | `PalScriptMgr:0x162c` | `m_nField_1628` | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-37 | `PalScriptMgr:0x1b14` | `m_nField_1B10` | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-38 | `PalScriptMgr:0x1b64` | `m_nField_1B60` | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-39 | `PalScriptMgr:0x1c10` | `m_nField_1C0C` | source=binary_scan:1refs；未证语义；先取该 ref 函数入口。 | `binary_scan 1ref（未记入口）` |
| N28-41 | `RenderTarget2:0x004c5740` | `Render_5740` | 体 129B 是释放 +0xC 数组（步长 152）并清零，不是渲染；名称与体冲突，需调用点/上层语义。 | `0x4C5740` |
| N28-45 | `UICamera:0x278` | `m_nTodo_278` | source=binary_scan:1refs；未证语义；先查该 ref 所属 UICamera 方法。 | `binary_scan 1ref（未记入口）` |
| N28-46 | `UIGameFrm:0x0044f8d0` | `_init_44f8d0` | source 指 IDB 限定名 CGameData::_init_44f8d0，归属应先迁 CGameData；当前 UIGameFrm 条目为错归属。 | `0x44F8D0 / CGameData` |
| N28-47 | `UIGameFrm:0x44` | `m_nField_044` | ctor memset 只能证清零；source 记为 gap_r2，语义未证；先查 0x44F130/0x44F4C0 对 +0x44 的读写。 | `0x44F130` |
| N28-48 | `UIItem:0x4c` | `m_nTodo_04C` | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem ctor 与渲染方法的 +0x4C 读点。 | `UIItem ctor` |
| N28-49 | `UIItem:0x50` | `m_nTodo_050` | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem 方法对 +0x50 的读点。 | `UIItem ctor` |
| N28-50 | `UIItem:0x54` | `m_nTodo_054` | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem 方法对 +0x54 的读点。 | `UIItem ctor` |
| N28-51 | `UIItem:0x58` | `m_nTodo_058` | 只有 decomp this->0+N 访问形，无命名/调用语义；先查 UIItem 方法对 +0x58 的读点。 | `UIItem ctor` |
| N28-52 | `UIItem:0x5c` | `m_nTodo_05C` | source=reverted_auto_semantic:2x_access；两次访问不足且曾回退，缺稳定语义。 | `UIItem 方法 +0x5C` |
| N28-53 | `UIListBox:0x0043def0` | `Render_DEF0` | 体 26B = Release(this->UIWnd)+memset(this,0)，是清理而非 Render；名称与体冲突，需调用点判 Clear/Reset。 | `0x43DEF0` |
| N28-57 | `UIScene:0x50` | `m_nTodo_050` | source=binary:raw_1vote；单票 unsigned char，无消费语义；先查 UIScene Update/Render 对 +0x50 的读写。 | `UIScene Update/Render` |
| N28-60 | `UIScenePanel:0x2900` | `m_Static_10496` | ctor 调 UIStatic::_UIStatic 只能证类型/构造，未证业务角色；先查 CreateSettingsUI/ProcessMessage 对该 static 的读写。 | `0x44C120` |
| N28-61 | `UIScenePanel:0x2998` | `m_Static_10648` | ctor 调 UIStatic::_UIStatic 只能证类型/构造，未证业务角色；先查 CreateSettingsUI/ProcessMessage。 | `0x44C120` |
| N28-62 | `UIScenePanel:0x2a30` | `m_Static_10800` | ctor 调 UIStatic::_UIStatic 只能证类型/构造，未证业务角色；先查 CreateSettingsUI/ProcessMessage。 | `0x44C120` |
| N28-66 | `UIWnd:0x004d589c` | `SetRect_589c` | source=pdb，但同类已有 SetRect 0x445FA0；0x4D589C 可能是另一 owner/转发，需 xref 与 PDB 双查。 | `0x4D589C` |
| N28-67 | `WeatherEffectNode:0x005420b4` | `GetBoundSphere_5420b4` | source 记 thunk 地址注册+declaration_only；同类已有 GetBoundSphere 0x54207E，需 import/PDB 对账确认是否同义。 | `0x5420B4` |
| N28-68 | `WeatherEffectNode:0x005420c6` | `Update_5420c6` | source 记 thunk 地址注册+declaration_only；同类已有 Update 0x54208A，需 import/PDB 对账确认是否同义。 | `0x5420C6` |

## 6 落地批次建议（每族 ≤5 批）

### N27-1 指针基址/共享视图再取证（tagRoleActionState+tagRoleSystemData）

- 条数：21（N27-08, N27-09, N27-10, N27-11, N27-12, N27-13, N27-14, N27-15, N27-16, N27-17, N27-18, N27-19, N27-20, N27-21, N27-22, N27-23, N27-24, N27-25, N27-26, N27-27, N27-28）
- 文件：`data/annotations/structs/tagRoleActionState.json`, `data/annotations/structs/tagRoleSystemData.json`
- 预期下降：N27/N28 合计 **0** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：需要指针基址/全量 disp 谱与跨结构位面对照，本轮只读不落地

### N27-2 PalScript 槽状态/overlay 同布局对账

- 条数：4（N27-03, N27-04, N27-05, N27-07）
- 文件：`data/annotations/structs/PalScript.json`, `data/annotations/structs/PalScriptSlotStateOverlay.json`, `data/annotations/structs/tagFormationSceneState.json`
- 预期下降：N27/N28 合计 **2** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：0x728/0x764 先查 0x411780/0xC110CC；0x35C 需 PalScript 先正名，否则三视图无法独立

### N27-3 Remark/舞台角色数据剩余占位

- 条数：4（N27-01, N27-02, N27-29, N27-30）
- 文件：`data/annotations/structs/ARC_RoleAtt.json`, `data/annotations/structs/tagStageRoleData.json`
- 预期下降：N27/N28 合计 **0** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：Remark 布局与 PDB 不一致，先做跨结构布局对账；tagStageRoleData 只有初始化写

### N27-4 UIRoleDialog 未建模区

- 条数：1（N27-06）
- 文件：`data/annotations/structs/UIRoleDialog.json`
- 预期下降：N27/N28 合计 **0** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：ctor 0x4A12F0 不构造 0x50..0x6F，先查 PalScriptWaitObj/UITextArea 边界

### N28-1 PalScriptMgr 1ref 字段 + RenderTarget2 非渲染体

- 条数：10（N28-31, N28-32, N28-33, N28-34, N28-35, N28-36, N28-37, N28-38, N28-39, N28-41）
- 文件：`data/annotations/structs/PalScriptMgr.json`, `data/annotations/structs/RenderTarget2.json`
- 预期下降：N27/N28 合计 **10** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：先补 binary_scan 的 1ref 函数入口；0x4C5740 需调用点定 Clean/Release

### N28-2 方法名地址后缀：Render/SetRect/Weather thunk

- 条数：6（N28-53, N28-54, N28-59, N28-66, N28-67, N28-68）
- 文件：`data/annotations/structs/UISceneMap.json`, `data/annotations/structs/UIListBox.json`, `data/annotations/structs/UIWnd.json`, `data/annotations/structs/WeatherEffectNode.json`
- 预期下降：N27/N28 合计 **4** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：A 类 2 条可直接改名；UIListBox 0x43DEF0/UIWnd/Weather 需 xref+PDB/import 对账

### N28-3 UIScenePanel 静态控件与 0x3614 组

- 条数：6（N28-60, N28-61, N28-62, N28-63, N28-64, N28-65）
- 文件：`data/annotations/structs/UIScenePanel.json`
- 预期下降：N27/N28 合计 **3** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：CreateSettingsUI 0x44C120/ProcessMessage 0x43B900 读点；三个 m_Static 需 UI 资源角色

### N28-4 UIItem/Scene/UICamera/UIGameFrm 字段访问点

- 条数：10（N28-42, N28-45, N28-46, N28-47, N28-48, N28-49, N28-50, N28-51, N28-52, N28-57）
- 文件：`data/annotations/structs/UIItem.json`, `data/annotations/structs/Scene.json`, `data/annotations/structs/UICamera.json`, `data/annotations/structs/UIGameFrm.json`, `data/annotations/structs/UIScene.json`
- 预期下降：N27/N28 合计 **3** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：Scene m_aabb 只补 note；UIItem 5 字段需 ctor/渲染读点；UIGameFrm _init 先处理 CGameData 归属

### N28-5 剩余占位/gap（零证据不硬凑）

- 条数：26（N28-40, N28-43, N28-44, N28-55, N28-56, N28-58, N28-69, N28-70, N28-71, N28-72, N28-73, N28-74, N28-75, N28-76, N28-77, N28-78, N28-79, N28-80, N28-81, N28-82, N28-83, N28-84, N28-85, N28-86, N28-87, N28-88, N28-89）
- 文件：`data/annotations/structs/PalScriptSlotStateOverlay.json`, `data/annotations/structs/String.json`, `data/annotations/structs/TaskMgr_SceneObjParam_SceneObj.json`, `data/annotations/structs/UIManager.json`, `data/annotations/structs/UIRoleDialog.json`, `data/annotations/structs/UIScene.json`, `data/annotations/structs/tagCombatTimerState.json`, `data/annotations/structs/tagFormationSceneState.json`, `data/annotations/structs/tagPartyInitView.json`, `data/annotations/structs/tagRoleActionState.json`
- 预期下降：N27/N28 合计 **0** 条（只算有证据改名/补依据的条目；C 批为 0）
- 前置：tagRoleActionState/tagCombatTimerState/tagFormation/Party/String/UIManager/UIRoleDialog/UIScene 均无独立访问点；保留诚实占位

## 7 自检与边界

- 人口自检：`len(w27)==30`、`len(w28)==59`，machine json `population` 与 check 同口径。
- A 类 3 条均有体/访问点：Scene Reset 0x41F6F0、UIListBox 0x43E8A0 decomp 764B、UISceneMap 0x529C80 decomp 103B。
- B 类每条 `next_va` 非空；PalScriptMgr 9 条 source 只记 `binary_scan:1refs` 未记入口，已在 `next_va` 如实写“需先取 1ref 函数入口”，没有编造 VA。
- 未改 `data/annotations/structs/`、`functions.json`、`globals.json`；`git diff` 本卡仅本 doc + json。
- 机器清单：`data/status/semantic_naming_triage.json`（rows 89、batches 9、counts 齐全）。
