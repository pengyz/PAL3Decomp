# 地址后缀名成员正名第 1 批（前 40 条逐条取证，466 全表见附录）

> 卡：#321。写域：`data/annotations/structs/*.json` + 本 doc。
> 返工 rev4：§2 截到前 40 并新增 `站点/函数`、`缺什么/结论` 两列；41–466 放附录。

## 0. 结论

- 466 个地址后缀成员按“本类方法内出现次数”排序，取前 40 逐条取证（§2）；落地 **12** 条 A 级改名（§3）。
- 读数：`check` PASS `0 new errors + 19 frozen(advisory), 110 warnings`；`probe_census` 22:53 = 229 / ok **174** / fail55 / sum_errors **489**；`match` **L1=241**。
- 未落地 28 条全部给出站点/函数与缺口（§2 两列），不再用“见 §4”代替。

## 1. 口径

引用数=本类方法集合（`function_identity.json` 的 owners/ann_class）的 `decompiled_c` 中该 token 出现次数；不是全语料同名 token（`_tail_000` 会跨类串台）。站点列取该类方法内第一次出现的函数@VA+原文。

## 2. 前 40 条逐条取证

| # | 类 | 偏移 | 现名 | 引用 | 站点/函数（原文） | 缺什么/结论 |
|---|---|---|---|---|---|---|
| 1 | `RenderTarget2` | `0x0` | `_tail_000` | 217 | `RenderTarget2::Init(void)@0x004bf780`：*(_DWORD *)&this->_tail_000[16] = 0; | 无成员语义：类末对齐填充，保留 tail。缺：无访问形（预期） |
| 2 | `UISceneFrm` | `0x43c` | `m_face` | 138 | `UISceneFrm::~UISceneFrm(void)@0x00459260`：UIFrameContainer::~UIFrameContainer((UIFrameContainer *)((char *)&this->m_face + 2020)); | 语义名被正则误收（face 字母全十六进制）；不改。缺：无（名字已语义） |
| 3 | `RoleSystem` | `0x1968` | `dword_17AA450` | 80 | `RoleSystem::UpdatePosition(void)@0x004122c0`：*((float *)&this->dword_17AA450 + 546) = v6; | 是 `g_RoleSlotBuf` 同址全局视图，不是独立成员。缺：全局/overlay 卡 |
| 4 | `ScriptVM` | `0x358` | `m_nTodo_358` | 70 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_pPathCursor`（name_note 见 §3） |
| 5 | `ScriptVM` | `0xa8` | `m_nTodo_0A8` | 41 | `ScriptVM::ExecuteBlock(void)@0x00424c20`：v2 = *((_BYTE *)&this->m_nTodo_0A8 + 6); | 注解 int 与 `(BYTE*)&m+6`、`(DWORD*)&m+11/+12` 访问冲突，实为结构/数组基。缺：结构布局卡（字段边界） |
| 6 | `ScriptVM` | `0xf4` | `m_nTodo_0F4` | 26 | `ScriptVM::ExecuteBlock(void)@0x00424c20`：switch ( this->m_nTodo_0F4 ) | switch 判别值 + `+1/+2` 参数块，疑似脚本指令状态。缺：opcode→状态表 |
| 7 | `PalScriptMgr` | `0x28` | `m_nTodo_024` | 21 | `PalScriptMgr::SaveExecutionState(void)@0x0042afa0`：*(_DWORD *)&this->m_pTodo_84 = this->m_nTodo_024; | 未落地：`PalScriptMgr::SaveExecutionState(void)@0x0042afa0`：*(_DWORD *)&this->m_pTodo_84 = this->m_nTodo_024;；缺：SaveExecutionState 把该 DWORD 存进 `m_pTodo_84`，UpdateScriptRoles 又从它恢复并赋给 v29；是跨帧保存的脚本角色/槽状态。缺：调用方语义（保存的是 roleId 还是 script slot） |
| 8 | `EffCallBackNode` | `0x0` | `_tail_000` | 20 | `EffCallBackNode::~EffCallBackNode(void)@0x004c3340`：v2 = *(_DWORD *)&this->_tail_000[28]; | 无成员语义：类末对齐填充，保留 tail。缺：无访问形（预期） |
| 9 | `UIScenePanel` | `0x3700` | `m_Static_14080` | 18 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_settingsUI`（name_note 见 §3） |
| 10 | `RenderTargetNode` | `0x0` | `_tail_000` | 17 | `RenderTargetNode::RenderTargetNode(void)@0x004bd830`：*(_DWORD *)&this->_tail_000[92] = 0; | 无成员语义：类末对齐填充，保留 tail。缺：无访问形（预期） |
| 11 | `RenderTarget` | `0xbc` | `m_nTodo_0BC` | 16 | `RenderTarget::InitParticleRenders(void)@0x0047a400`：int m_nTodo_0BC; // ebx | `this[1044].m_nTodo_0BC` 取址，注解偏移落在嵌入数组元素。缺：RenderTarget 布局重排 |
| 12 | `Scene` | `0x78650` | `m_nTodo_78650` | 14 | `Scene::Reset(void)@0x0041f6f0`：this->m_nTodo_78650 = 0; | 未落地：`Scene::Reset(void)@0x0041f6f0`：this->m_nTodo_78650 = 0;；缺：Scene 尾部大块，类内只有 memset/sizeof 类访问，无逐字段读写。缺：访问形证据（需跨类/全局引用扫描） |
| 13 | `UIParticle` | `0x84` | `_fade` | 14 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_fFade`（name_note 见 §3） |
| 14 | `RoleSystem` | `0x690` | `m_nTodo_690` | 12 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_defaultPositionData`（name_note 见 §3） |
| 15 | `RenderTarget` | `0x28` | `m_nTodo_028` | 12 | `RenderTarget::InitNPCPanel(void)@0x004870c0`：UIFrameContainer::~UIFrameContainer((UIFrameContainer *)&this[1059].m_nTodo_028); | `this[1535]/[279]` 取址作 UIParticle*，注解偏移落嵌入数组。缺：布局重排 |
| 16 | `EffBinkNode` | `0x0` | `_tail_000` | 12 | `EffBinkNode::DestroyEffAudio(void *,char)@0x004c1f70`：v4 = *(_DWORD *)&this->_tail_000[28]; | 无成员语义：类末对齐填充，保留 tail。缺：无访问形（预期） |
| 17 | `UI3DModelNode` | `0x68` | `m_nTodo_068` | 11 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_transformRing`（name_note 见 §3） |
| 18 | `UI3DModelNode` | `0x64` | `m_nTodo_064` | 11 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_renderEffectHandle`（name_note 见 §3） |
| 19 | `EffMultiPassNode` | `0x0` | `_tail_000` | 11 | `EffMultiPassNode::_adjustor_c(void *)@0x004c2030`：CEffBink::UpdateFrame((CEffBink *)&this[-1]._tail_000[20], *(float *)&a2); | 无成员语义：类末对齐填充，保留 tail。缺：无访问形（预期） |
| 20 | `UIRoleSelectDialog` | `0x1b0` | `m_face` | 10 | `UIRoleSelectDialog::Render(void)@0x00529cf0`：p_m_ratioh = &this->m_face.m_ratioh; | 语义名被正则误收（face 字母全十六进制）；不改。缺：无（名字已语义） |
| 21 | `UI3DModelNode` | `0x5c` | `m_nTodo_05C` | 9 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_nTransformRingIndex`（name_note 见 §3） |
| 22 | `RenderTarget` | `0x3c` | `m_nTodo_03C` | 9 | `RenderTarget::InitNPCPanel(void)@0x004870c0`：sub_43E120((UIListBox *)&this[1235].m_nTodo_03C); | `this[1235]` 取址作 UIListBox*，注解偏移落嵌入数组。缺：布局重排 |
| 23 | `RenderTarget` | `0x2c` | `m_nTodo_02C` | 9 | `RenderTarget::InitNPCPanel(void)@0x004870c0`：sub_43E120((UIListBox *)&this[1223].m_nTodo_02C); | 类内无该 token 访问（仅 ctor/memset）。缺：访问形证据 |
| 24 | `UIManager` | `0x4` | `_gap_004` | 9 | `UIManager::Render(void)@0x0041f370`：v2 = *(gbTexture **)this->_gap_004; | 填充视图（String gap），不是成员。缺：无 |
| 25 | `String` | `0xc` | `_gap_000` | 9 | `String::_Tidy(bool)@0x00402fb0`：this->_gap_000 = 0; | 填充视图，不是成员。缺：无 |
| 26 | `ScriptSystem` | `0x36d` | `m_nTodo_36D` | 8 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_scriptEventFlags`（name_note 见 §3） |
| 27 | `UIScenePanel` | `0x2c2c` | `m_nTodo_11308` | 8 | `UIScenePanel::UIScenePanel(void)@0x0044ba60`：CCBResultWindow::Create((CCBResultWindow *)&this->m_nTodo_11308); | ctor 调 `CCBResultWindow::Create`，注解 unsigned int 实为子对象。缺：两窗口模板区分 + 类型/布局卡 |
| 28 | `UIScenePanel` | `0x2b6c` | `m_nTodo_11116` | 8 | `UIScenePanel::UIScenePanel(void)@0x0044ba60`：CCBResultWindow::Create((CCBResultWindow *)&this->m_nTodo_11116); | 同上 |
| 29 | `UI3DModelNode` | `0xf0` | `m_nTodo_0F0` | 8 | `UI3DModelNode::UI3DModelNode(void)@0x004b74a0`：this->m_nTodo_0F0 = 0; | 类内无该 token 访问（仅 ctor/memset）。缺：访问形证据 |
| 30 | `UIRoleDialog` | `0x278` | `_todo_278` | 8 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_captionObject`（name_note 见 §3） |
| 31 | `UI3DModelNode` | `0xf4` | `m_nTodo_0F4` | 7 | `UI3DModelNode::UI3DModelNode(void)@0x004b74a0`：this->m_nTodo_0F4 = 0; | switch 判别值 + `+1/+2` 参数块，疑似脚本指令状态。缺：opcode→状态表 |
| 32 | `UITitle` | `0x7c` | `m_nTodo_07C` | 7 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_roleContainer`（name_note 见 §3） |
| 33 | `UIScene` | `0x50` | `m_nTodo_050` | 7 | `UIScene::CreateScrollWidget(void)@0x0043c7b0`：*(_DWORD *)&this->m_nTodo_050 = this->m_nRectW; | 同偏移有 int（滚动选择）与 float（缩放）两视图。缺：union 语义/使用域表 |
| 34 | `PalScriptMgr` | `0x1d98` | `m_nField_1D94` | 7 | `PalScriptMgr::CheckTileScript(void *,float,char)@0x00420b40`：nX = (__int64)((*((float *)a2 + 2173) - *((float *)&this[51].m_nField_1D94 + 41 * v6 + 3)) / g_fTileScale); | 未落地：`PalScriptMgr::CheckTileScript(void *,float,char)@0x00420b40`：nX = (__int64)((*((float *)a2 + 2173) - *((float *)&this[51].m_nField_1D94 + 41 * v6 + 3)) / g_fTileScale);；缺：类内仅 CheckTileScript 一次读取，无写入/调用契约；缺保存/恢复点（暂不足以命名） |
| 35 | `UIRenderObj` | `0x0` | `_tail_000` | 7 | `UIRenderObj::UIRenderObj(void)@0x00541640`：if ( this->_tail_000[29] ) | 无成员语义：类末对齐填充，保留 tail。缺：无访问形（预期） |
| 36 | `UITitle` | `0x70` | `m_nTodo_070` | 6 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_nWidgetTop`（name_note 见 §3） |
| 37 | `UITitle` | `0x6c` | `m_nTodo_06C` | 6 | 类内 decomp 无该 token（仅 ctor/memset 或纯注解） | 已改名 `m_nWidgetLeft`（name_note 见 §3） |
| 38 | `Scene` | `0x8c` | `m_aabb` | 6 | `Scene::Reset(void)@0x0041f6f0`：this->m_aabb.min.x = 0.0; | 语义名被正则误收（aabb 字母全十六进制）；不改。缺：无 |
| 39 | `UIRoleDialog` | `0x1c8` | `_todo_1c8` | 6 | `UIRoleDialog::UIRoleDialog(void)@0x004a12f0`：ResetContainerState((UIWnd *)this->_todo_1c8); | ctor `call 0x4422E0` 写 UIFrameContainer 表；容器语义可定但基类链未核。缺：基类链/容器角色 |
| 40 | `UIRoleDialog` | `0x130` | `_todo_130` | 6 | `UIRoleDialog::UIRoleDialog(void)@0x004a12f0`：ResetContainerState((UIWnd *)this->_todo_130); | 同上 |

## 3. 落地 12 条（A 证据 + name_note 摘要）

| 类 | 偏移 | 新名 | 证据链（函数+原文） |
|---|---|---|---|
| `UI3DModelNode` | `0x5c` | `m_nTransformRingIndex` | `_todo_7B60`：`++idx; if(idx>=16) idx=0`；`RenderActorTransform2`：`ring[16]=ring[idx]` ⇒ 16 槽环写索引 |
| `UI3DModelNode` | `0x64` | `m_renderEffectHandle` | `Render`：`(gbRenderEffect*)this->m_...` 作 RenderGeomQuad 的 pEffect；`RenderActorTransform2` 写 `v4->pEffect` |
| `UI3DModelNode` | `0x68` | `m_transformRing` | `RenderActorTransform2`：`ring[16]=ring[idx]`；`Render`：`&ring[16]` 作 gbTextureArray*；ctor memset 0x40 |
| `UITitle` | `0x6c` | `m_nWidgetLeft` | `InitRoles`：`rcWidgetRect.left=field; right=field+68`，ctor 赋 360 |
| `UITitle` | `0x70` | `m_nWidgetTop` | `InitRoles`：`rcWidgetRect.top=field; bottom=field+32`，ctor 赋 136 |
| `UITitle` | `0x7c` | `m_roleContainer` | `ResetContainerState(&field)`、`UIPushButton::CreateFromTemplate((UIPushButton*)&field,...)` ⇒ UIFrameContainer 子对象 |
| `ScriptVM` | `0x358` | `m_pPathCursor` | `ExecuteOpcode`：`cursor=p[7]; p[7]=cursor+76;` 与 `m_fPathEndY` 比较 ⇒ 路径游标 |
| `UIParticle` | `0x84` | `m_fFade` | `Update*`：`HIBYTE(color)-fade` 后 `±fade` ⇒ 淡出量（float） |
| `ScriptSystem` | `0x36d` | `m_scriptEventFlags` | `ProcessScriptEvent`：`ptr=&field; while(*ptr){...++ptr}` 扫事件标志字节 |
| `RoleSystem` | `0x690` | `m_defaultPositionData` | `InitDefaultPositions`：`*((DWORD*)&field+11/12/63/64/115/116/167/168)=128/64/256/590...` ⇒ 默认坐标表基 |
| `UIScenePanel` | `0x3700` | `m_settingsUI` | `CreateSettingsUI`：`ResetContainerState(&field)`、`UIPushButton::CreateFromTemplate(...off_59DDDC...)` ⇒ 设置界面容器 |
| `UIRoleDialog` | `0x278` | `m_captionObject` | `~UIRoleDialog`：`UICaption::Destroy2((UICaption*)field)`；`Update`：虚调用+`field[100]=1` ⇒ caption 对象 |

## 4. 未落地归因汇总（28 条）

- 填充/误收 5 条：`_tail_000`3、`_gap_000/004`2；`m_face`/`m_aabb` 为语义名误收；均不改。
- 布局可疑 6 条：RenderTarget `0x28/0x2c/0x3c/0xbc`、UIScenePanel `0x2b6c/0x2c2c`——decomp 以 `this[1535]/[1235]/[1044]/[279]` 或子对象 Create 访问，注解偏移落在嵌入数组/子对象。
- 类型/结构错 4 条：ScriptVM `0xa8`、UIScenePanel 两窗口、UIRoleDialog `0x1c8/0x130`（容器链未核）。
- 语义不足 7 条：ScriptVM `0xf4`、PalScriptMgr `0x28/0x1d98`、UIScene `0x50`、UI3DModelNode `0xf0`、Scene `0x78650`、RoleSystem `dword_17AA450`（全局视图）。

## 5. 读数与回归

```text
python3 pipeline/cli.py check → 0 new errors + 19 frozen(advisory), 110 warnings — PASS
probe_census 2026-12-02T22:53:36 → total 229 / ok 174 / fail_own 55 / imported-only 0 / sum_errors 489
python3 pipeline/cli.py match → L1 241 (ratchet 229→241; matched 1484/1611)
```

改名前后同一函数对照：

- UITitle::InitRoles：`left=m_nTodo_06C; right=+68` → `left=m_nWidgetLeft; right=+68`。
- ScriptVM::ExecuteOpcode：`(int)(m_nTodo_358+76)` → `(int)(m_pPathCursor+76)`，比较/自增结构不变。
- UIParticle::Update*：`HIBYTE(color)-_fade` → `HIBYTE(color)-m_fFade`。

## 附录：466 条全表（仅清单，不含逐条取证）

| # | 类 | 偏移 | 现名 | 引用 |
|---|---|---|---|---|
| 1 | `RenderTarget2` | `0x0` | `_tail_000` | 217 |
| 2 | `UISceneFrm` | `0x43c` | `m_face` | 138 |
| 3 | `RoleSystem` | `0x1968` | `dword_17AA450` | 80 |
| 4 | `ScriptVM` | `0x358` | `m_nTodo_358` | 70 |
| 5 | `ScriptVM` | `0xa8` | `m_nTodo_0A8` | 41 |
| 6 | `ScriptVM` | `0xf4` | `m_nTodo_0F4` | 26 |
| 7 | `PalScriptMgr` | `0x28` | `m_nTodo_024` | 21 |
| 8 | `EffCallBackNode` | `0x0` | `_tail_000` | 20 |
| 9 | `UIScenePanel` | `0x3700` | `m_Static_14080` | 18 |
| 10 | `RenderTargetNode` | `0x0` | `_tail_000` | 17 |
| 11 | `RenderTarget` | `0xbc` | `m_nTodo_0BC` | 16 |
| 12 | `Scene` | `0x78650` | `m_nTodo_78650` | 14 |
| 13 | `UIParticle` | `0x84` | `_fade` | 14 |
| 14 | `RoleSystem` | `0x690` | `m_nTodo_690` | 12 |
| 15 | `RenderTarget` | `0x28` | `m_nTodo_028` | 12 |
| 16 | `EffBinkNode` | `0x0` | `_tail_000` | 12 |
| 17 | `UI3DModelNode` | `0x68` | `m_nTodo_068` | 11 |
| 18 | `UI3DModelNode` | `0x64` | `m_nTodo_064` | 11 |
| 19 | `EffMultiPassNode` | `0x0` | `_tail_000` | 11 |
| 20 | `UIRoleSelectDialog` | `0x1b0` | `m_face` | 10 |
| 21 | `UI3DModelNode` | `0x5c` | `m_nTodo_05C` | 9 |
| 22 | `RenderTarget` | `0x3c` | `m_nTodo_03C` | 9 |
| 23 | `RenderTarget` | `0x2c` | `m_nTodo_02C` | 9 |
| 24 | `UIManager` | `0x4` | `_gap_004` | 9 |
| 25 | `String` | `0xc` | `_gap_000` | 9 |
| 26 | `ScriptSystem` | `0x36d` | `m_nTodo_36D` | 8 |
| 27 | `UIScenePanel` | `0x2c2c` | `m_nTodo_11308` | 8 |
| 28 | `UIScenePanel` | `0x2b6c` | `m_nTodo_11116` | 8 |
| 29 | `UI3DModelNode` | `0xf0` | `m_nTodo_0F0` | 8 |
| 30 | `UIRoleDialog` | `0x278` | `_todo_278` | 8 |
| 31 | `UI3DModelNode` | `0xf4` | `m_nTodo_0F4` | 7 |
| 32 | `UITitle` | `0x7c` | `m_nTodo_07C` | 7 |
| 33 | `UIScene` | `0x50` | `m_nTodo_050` | 7 |
| 34 | `PalScriptMgr` | `0x1d98` | `m_nField_1D94` | 7 |
| 35 | `UIRenderObj` | `0x0` | `_tail_000` | 7 |
| 36 | `UITitle` | `0x70` | `m_nTodo_070` | 6 |
| 37 | `UITitle` | `0x6c` | `m_nTodo_06C` | 6 |
| 38 | `Scene` | `0x8c` | `m_aabb` | 6 |
| 39 | `UIRoleDialog` | `0x1c8` | `_todo_1c8` | 6 |
| 40 | `UIRoleDialog` | `0x130` | `_todo_130` | 6 |
| 41 | `PAL3` | `0xf9c` | `m_nTodo_F9C` | 5 |
| 42 | `Scene` | `0x78658` | `m_nTodo_78658` | 5 |
| 43 | `RoleSystem` | `0x74` | `m_nTodo_074` | 5 |
| 44 | `Camera` | `0x2c` | `m_nTodo_02C` | 5 |
| 45 | `UIRoleDialog` | `0x3d0` | `_todo_3d0` | 5 |
| 46 | `UI3DModelNode` | `0xec` | `m_nTodo_0EC` | 4 |
| 47 | `ScriptVM` | `0xe0` | `m_nTodo_0E0` | 4 |
| 48 | `UI3DModelNode` | `0x60` | `m_nTodo_060` | 4 |
| 49 | `UIScenePanel` | `0x168` | `m_Static_360` | 4 |
| 50 | `UIScenePanel` | `0x2ac8` | `m_Static_10952` | 4 |
| 51 | `UIScenePanel` | `0x2a30` | `m_Static_10800` | 4 |
| 52 | `UIScenePanel` | `0x2998` | `m_Static_10648` | 4 |
| 53 | `UIScenePanel` | `0x2900` | `m_Static_10496` | 4 |
| 54 | `UIRoleDialog` | `0x550` | `_todo_550` | 4 |
| 55 | `UIRoleDialog` | `0x54c` | `_todo_54c` | 4 |
| 56 | `UIManager` | `0x10` | `_slots_010` | 4 |
| 57 | `UIRoleDialog` | `0x551` | `_gap_551` | 4 |
| 58 | `Scene` | `0x78654` | `m_nTodo_78654` | 3 |
| 59 | `RoleSystem` | `0x624` | `m_nTodo_624` | 3 |
| 60 | `ScriptVM` | `0xdc` | `m_nTodo_0DC` | 3 |
| 61 | `PalScriptIdleObj` | `0x8` | `m_nTodo_008` | 3 |
| 62 | `UIRoleDialog` | `0x548` | `_todo_548` | 3 |
| 63 | `MiniGame2Scene` | `0x0` | `_tail_000` | 3 |
| 64 | `ExternalStatistics` | `0x0` | `_tail_000` | 3 |
| 65 | `PalScriptMgr` | `0x128` | `m_pTodo_128` | 2 |
| 66 | `PAL3` | `0x894` | `m_nTodo_894` | 2 |
| 67 | `PAL3` | `0x6d0` | `m_nTodo_6D0` | 2 |
| 68 | `CUtil` | `0x544` | `m_nTodo_544` | 2 |
| 69 | `UIScenePanel` | `0x2cd8` | `m_nTodo_2CD8` | 2 |
| 70 | `UIScenePanel` | `0x2c18` | `m_nTodo_2C18` | 2 |
| 71 | `UIScenePanel` | `0x2b60` | `m_nTodo_2B60` | 2 |
| 72 | `CUtil` | `0x160` | `m_nTodo_160` | 2 |
| 73 | `PAL3` | `0x140` | `m_nTodo_140` | 2 |
| 74 | `PathObj` | `0x101c` | `m_nTodo_101C` | 2 |
| 75 | `UI3DModelNode` | `0xe8` | `m_nTodo_0E8` | 2 |
| 76 | `CEffGroupNode` | `0x5c` | `m_nTodo_05C` | 2 |
| 77 | `RenderTarget` | `0x38` | `m_nTodo_038` | 2 |
| 78 | `NPC` | `0x24` | `m_nTodo_024` | 2 |
| 79 | `PalScriptMgr` | `0xe74` | `m_nField_0E70` | 2 |
| 80 | `UIScenePanel` | `0x3650` | `m_Static_13904` | 2 |
| 81 | `PalScript` | `0x768` | `_todo_768` | 2 |
| 82 | `UIRoleDialog` | `0x555` | `_todo_555` | 2 |
| 83 | `SoundContext` | `0x0` | `_tail_000` | 2 |
| 84 | `MatrixStack` | `0x0` | `_tail_000` | 2 |
| 85 | `PAL3` | `0xf94` | `m_nTodo_F94` | 1 |
| 86 | `CCBAI` | `0xe08` | `m_nTodo_E08` | 1 |
| 87 | `PAL3` | `0xcd0` | `m_nTodo_CD0` | 1 |
| 88 | `PAL3` | `0xccc` | `m_nTodo_CCC` | 1 |
| 89 | `Scene` | `0x78660` | `m_nTodo_78660` | 1 |
| 90 | `Scene` | `0x7865c` | `m_nTodo_7865c` | 1 |
| 91 | `PAL3` | `0x6d8` | `m_nTodo_6D8` | 1 |
| 92 | `PAL3` | `0x6d4` | `m_nTodo_6D4` | 1 |
| 93 | `PAL3` | `0x6c8` | `m_nTodo_6C8` | 1 |
| 94 | `PropUI` | `0x4870` | `m_nTodo_4870` | 1 |
| 95 | `PropUI` | `0x486c` | `m_nTodo_486C` | 1 |
| 96 | `PropUI` | `0x3c90` | `m_nTodo_3C90` | 1 |
| 97 | `PropUI` | `0x3650` | `m_nTodo_3650` | 1 |
| 98 | `UIScenePanel` | `0x2cd4` | `m_nTodo_2CD4` | 1 |
| 99 | `UIScenePanel` | `0x2cd0` | `m_nTodo_2CD0` | 1 |
| 100 | `UIScenePanel` | `0x2ccc` | `m_nTodo_2CCC` | 1 |
| 101 | `UIScenePanel` | `0x2cc8` | `m_nTodo_2CC8` | 1 |
| 102 | `UIScenePanel` | `0x2c14` | `m_nTodo_2C14` | 1 |
| 103 | `UIScenePanel` | `0x2c10` | `m_nTodo_2C10` | 1 |
| 104 | `UIScenePanel` | `0x2c0c` | `m_nTodo_2C0C` | 1 |
| 105 | `UIScenePanel` | `0x2c08` | `m_nTodo_2C08` | 1 |
| 106 | `UIScenePanel` | `0x2b64` | `m_nTodo_2B64` | 1 |
| 107 | `UIGameFrm` | `0x282` | `m_nTodo_282` | 1 |
| 108 | `UIGameFrm` | `0x281` | `m_nTodo_281` | 1 |
| 109 | `UIGameFrm` | `0x280` | `m_nTodo_280` | 1 |
| 110 | `RoleCamera` | `0x1e8` | `m_nTodo_1E8` | 1 |
| 111 | `RoleCamera` | `0x1e4` | `m_nTodo_1E4` | 1 |
| 112 | `RoleCamera` | `0x1e0` | `m_nTodo_1E0` | 1 |
| 113 | `RoleCamera` | `0x1d4` | `m_nTodo_1D4` | 1 |
| 114 | `PAL3` | `0x150` | `m_nTodo_150` | 1 |
| 115 | `PathObj` | `0x1010` | `m_nTodo_1010` | 1 |
| 116 | `CCBStage` | `0x94` | `m_nTodo_094` | 1 |
| 117 | `CEffGroupNode` | `0x70` | `m_nTodo_070` | 1 |
| 118 | `CEffGroupNode` | `0x6c` | `m_nTodo_06C` | 1 |
| 119 | `CEffGroupNode` | `0x68` | `m_nTodo_068` | 1 |
| 120 | `CEffGroupNode` | `0x64` | `m_nTodo_064` | 1 |
| 121 | `CEffGroupNode` | `0x60` | `m_nTodo_060` | 1 |
| 122 | `UIItem` | `0x5c` | `m_nTodo_05C` | 1 |
| 123 | `PalScript` | `0x4c` | `m_nTodo_04C` | 1 |
| 124 | `ScriptSystem` | `0x20` | `m_nTodo_020` | 1 |
| 125 | `ScriptSystem` | `0x1c` | `m_nTodo_01C` | 1 |
| 126 | `ScriptSystem` | `0x18` | `m_nTodo_018` | 1 |
| 127 | `ScriptSystem` | `0x14` | `m_nTodo_014` | 1 |
| 128 | `PalScriptMgr` | `0x146c` | `m_nField_1468` | 1 |
| 129 | `UIGameFrm` | `0x44` | `m_nField_044` | 1 |
| 130 | `Combat` | `0x0` | `_tail_000` | 1 |
| 131 | `PalScriptMgr` | `0xcd4` | `m_pTodo_CD4` | 0 |
| 132 | `PalScriptMgr` | `0x370` | `m_pTodo_370` | 0 |
| 133 | `PalScriptMgr` | `0x318` | `m_pTodo_318` | 0 |
| 134 | `PalScriptMgr` | `0x2510` | `m_pTodo_2510` | 0 |
| 135 | `PalScriptMgr` | `0x250c` | `m_pTodo_250C` | 0 |
| 136 | `RoleSystem` | `0xff8` | `m_nTodo_FF8` | 0 |
| 137 | `ScriptSystemData` | `0xfb0` | `m_nTodo_FB0` | 0 |
| 138 | `PAL3` | `0xf98` | `m_nTodo_F98` | 0 |
| 139 | `PAL3` | `0xf74` | `m_nTodo_F74` | 0 |
| 140 | `PAL3` | `0xf70` | `m_nTodo_F70` | 0 |
| 141 | `PAL3` | `0xf6c` | `m_nTodo_F6C` | 0 |
| 142 | `ScriptSystemData` | `0xbd4` | `m_nTodo_D8BEEC` | 0 |
| 143 | `PalScriptMgr` | `0xced` | `m_nTodo_CE9` | 0 |
| 144 | `PAL3` | `0xca8` | `m_nTodo_CA8` | 0 |
| 145 | `PAL3` | `0xca4` | `m_nTodo_CA4` | 0 |
| 146 | `PAL3` | `0xca0` | `m_nTodo_CA0` | 0 |
| 147 | `RoleSystem` | `0xb90` | `m_nTodo_B90` | 0 |
| 148 | `PalScriptMgr` | `0x940` | `m_nTodo_93C` | 0 |
| 149 | `ScriptSystemData` | `0x900` | `m_nTodo_900` | 0 |
| 150 | `ScriptSystemData` | `0x8fc` | `m_nTodo_8FC` | 0 |
| 151 | `ScriptSystemData` | `0x8f8` | `m_nTodo_8F8` | 0 |
| 152 | `ScriptSystemData` | `0x8f4` | `m_nTodo_8F4` | 0 |
| 153 | `ScriptSystemData` | `0x8f0` | `m_nTodo_8F0` | 0 |
| 154 | `ScriptSystemData` | `0x8ec` | `m_nTodo_8EC` | 0 |
| 155 | `ScriptSystemData` | `0x8e8` | `m_nTodo_8E8` | 0 |
| 156 | `ScriptSystemData` | `0x8e4` | `m_nTodo_8E4` | 0 |
| 157 | `ScriptSystemData` | `0x8e0` | `m_nTodo_8E0` | 0 |
| 158 | `ScriptSystemData` | `0x8dc` | `m_nTodo_8DC` | 0 |
| 159 | `ScriptSystemData` | `0x8d8` | `m_nTodo_8D8` | 0 |
| 160 | `PAL3` | `0x890` | `m_nTodo_890` | 0 |
| 161 | `PAL3` | `0x88c` | `m_nTodo_88C` | 0 |
| 162 | `PAL3` | `0x86c` | `m_nTodo_86C` | 0 |
| 163 | `PAL3` | `0x868` | `m_nTodo_868` | 0 |
| 164 | `PAL3` | `0x864` | `m_nTodo_864` | 0 |
| 165 | `PalScriptMgr` | `0x778` | `m_nTodo_774` | 0 |
| 166 | `tagCombatTimerState` | `0x70` | `m_nTodo_704` | 0 |
| 167 | `tagCombatTimerState` | `0x6c` | `m_nTodo_700` | 0 |
| 168 | `tagCombatTimerState` | `0x68` | `m_nTodo_6FC` | 0 |
| 169 | `tagCombatTimerState` | `0x5c` | `m_nTodo_6F0` | 0 |
| 170 | `tagCombatTimerState` | `0x58` | `m_nTodo_6EC` | 0 |
| 171 | `tagCombatTimerState` | `0x54` | `m_nTodo_6E8` | 0 |
| 172 | `PAL3` | `0x6b0` | `m_nTodo_6B0` | 0 |
| 173 | `PAL3` | `0x6ac` | `m_nTodo_6AC` | 0 |
| 174 | `PAL3` | `0x6a8` | `m_nTodo_6A8` | 0 |
| 175 | `PAL3` | `0x6a0` | `m_nTodo_6A0` | 0 |
| 176 | `tagCombatTimerState` | `0x8` | `m_nTodo_69C` | 0 |
| 177 | `RoleSystem` | `0x68c` | `m_nTodo_68C` | 0 |
| 178 | `RoleSystem` | `0x61c` | `m_nTodo_61C` | 0 |
| 179 | `ScriptSystem` | `0x5c4` | `m_nTodo_5C4` | 0 |
| 180 | `ScriptSystem` | `0x5c0` | `m_nTodo_5C0` | 0 |
| 181 | `ScriptSystem` | `0x5bc` | `m_nTodo_5BC` | 0 |
| 182 | `RoleSystem` | `0x5ac` | `m_nTodo_5AC` | 0 |
| 183 | `ScriptSystem` | `0x56c` | `m_nTodo_56C` | 0 |
| 184 | `UIRoleDialog` | `0x556` | `m_nTodo_556` | 0 |
| 185 | `CUtil` | `0x540` | `m_nTodo_540` | 0 |
| 186 | `PalScript` | `0x510` | `m_nTodo_510` | 0 |
| 187 | `PropUI` | `0x490` | `m_nTodo_490` | 0 |
| 188 | `PropUI` | `0x48c` | `m_nTodo_48C` | 0 |
| 189 | `ScriptSystem` | `0x43c` | `m_nTodo_43C` | 0 |
| 190 | `PropUI` | `0x3648` | `m_nTodo_3648` | 0 |
| 191 | `UIScenePanel` | `0x3632` | `m_nTodo_3632` | 0 |
| 192 | `UIScenePanel` | `0x3631` | `m_nTodo_3631` | 0 |
| 193 | `UIScenePanel` | `0x3614` | `m_nTodo_3614` | 0 |
| 194 | `UIScenePanel` | `0x3610` | `m_nTodo_3610` | 0 |
| 195 | `UIScenePanel` | `0x360c` | `m_nTodo_360C` | 0 |
| 196 | `UIScenePanel` | `0x3609` | `m_nTodo_3609` | 0 |
| 197 | `UIScenePanel` | `0x3608` | `m_nTodo_3608` | 0 |
| 198 | `PropUI` | `0x320` | `m_nTodo_320` | 0 |
| 199 | `PropUI` | `0x2e0` | `m_nTodo_2E0` | 0 |
| 200 | `PropUI` | `0x2dc` | `m_nTodo_2DC` | 0 |
| 201 | `PropUI` | `0x2d8` | `m_nTodo_2D8` | 0 |
| 202 | `PropUI` | `0x2d4` | `m_nTodo_2D4` | 0 |
| 203 | `PropUI` | `0x2d0` | `m_nTodo_2D0` | 0 |
| 204 | `UIScenePanel` | `0x2ce0` | `m_nTodo_2CE0` | 0 |
| 205 | `UIScenePanel` | `0x2cdc` | `m_nTodo_2CDC` | 0 |
| 206 | `UIScenePanel` | `0x2c20` | `m_nTodo_2C20` | 0 |
| 207 | `UIScenePanel` | `0x2c1c` | `m_nTodo_2C1C` | 0 |
| 208 | `CameraCtrl` | `0x2bc` | `m_nTodo_2BC` | 0 |
| 209 | `ScriptSystem` | `0x27c` | `m_nTodo_27C` | 0 |
| 210 | `UICamera` | `0x278` | `m_nTodo_278` | 0 |
| 211 | `PalScriptMgr` | `0x27c` | `m_nTodo_278` | 0 |
| 212 | `PropUI` | `0x260` | `m_nTodo_260` | 0 |
| 213 | `PropUI` | `0x258` | `m_nTodo_258` | 0 |
| 214 | `PropUI` | `0x22c` | `m_nTodo_22C` | 0 |
| 215 | `UIScenePanel` | `0x20e0` | `m_nTodo_20E0` | 0 |
| 216 | `UIScenePanel` | `0x204` | `m_nTodo_204` | 0 |
| 217 | `PropUI` | `0x1f8` | `m_nTodo_1F8` | 0 |
| 218 | `RoleCamera` | `0x1f4` | `m_nTodo_1F4` | 0 |
| 219 | `PropUI` | `0x1f4` | `m_nTodo_1F4` | 0 |
| 220 | `CCBStageRole` | `0x1e8` | `m_nTodo_1E8` | 0 |
| 221 | `CCBStageRole` | `0x1d8` | `m_nTodo_1D8` | 0 |
| 222 | `CameraCtrl` | `0x1d0` | `m_nTodo_1D0` | 0 |
| 223 | `CCBStageRole` | `0x1c4` | `m_nTodo_1C4` | 0 |
| 224 | `ScriptSystem` | `0x1c0` | `m_nTodo_1C0` | 0 |
| 225 | `CCBStageRole` | `0x19c` | `m_nTodo_19C` | 0 |
| 226 | `PropUI` | `0x190` | `m_nTodo_190` | 0 |
| 227 | `PropUI` | `0x178` | `m_nTodo_178` | 0 |
| 228 | `RoleSystem` | `0x170` | `m_nTodo_170` | 0 |
| 229 | `UIScenePanel` | `0x160` | `m_nTodo_160` | 0 |
| 230 | `UIScenePanel` | `0x15c` | `m_nTodo_15C` | 0 |
| 231 | `UIScenePanel` | `0x13e0` | `m_nTodo_13E0` | 0 |
| 232 | `PalScript` | `0x138` | `m_nTodo_138` | 0 |
| 233 | `Logger` | `0x12f8` | `m_nTodo_12F8` | 0 |
| 234 | `PalScriptMgr` | `0x120` | `m_nTodo_11C` | 0 |
| 235 | `PalScriptMgr` | `0x11e` | `m_nTodo_11A` | 0 |
| 236 | `RoleSystem` | `0x1188` | `m_nTodo_1188` | 0 |
| 237 | `RoleSystem` | `0x1184` | `m_nTodo_1184` | 0 |
| 238 | `PropUI` | `0x1118` | `m_nTodo_1118` | 0 |
| 239 | `ScriptSystem` | `0x10c` | `m_nTodo_10C` | 0 |
| 240 | `ScriptSystemData` | `0x1008` | `m_nTodo_1008` | 0 |
| 241 | `ScriptSystemData` | `0x1004` | `m_nTodo_1004` | 0 |
| 242 | `GeomNode` | `0x100` | `m_nTodo_100` | 0 |
| 243 | `PalScriptMgr` | `0xfb` | `m_nTodo_0F7` | 0 |
| 244 | `PalScriptMgr` | `0xf9` | `m_nTodo_0F5` | 0 |
| 245 | `NPC` | `0xe0` | `m_nTodo_0E0` | 0 |
| 246 | `PalScript` | `0xd8` | `m_nTodo_0D8` | 0 |
| 247 | `ScriptSystem` | `0xd0` | `m_nTodo_0D0` | 0 |
| 248 | `PlayerAtts` | `0xcc` | `m_nTodo_0CC` | 0 |
| 249 | `UIScene` | `0xc9` | `m_nTodo_0C9` | 0 |
| 250 | `ScriptSystem` | `0xc8` | `m_nTodo_0C8` | 0 |
| 251 | `PalScriptMgr` | `0xcc` | `m_nTodo_0C8` | 0 |
| 252 | `PlayerAtts` | `0xc4` | `m_nTodo_0C4` | 0 |
| 253 | `PlayerAtts` | `0xc0` | `m_nTodo_0C0` | 0 |
| 254 | `ScriptSystem` | `0xb0` | `m_nTodo_0B0` | 0 |
| 255 | `ScriptVM` | `0xa4` | `m_nTodo_0A4` | 0 |
| 256 | `ScriptVM` | `0xa0` | `m_nTodo_0A0` | 0 |
| 257 | `PalScriptMgr` | `0x80` | `m_nTodo_07C` | 0 |
| 258 | `PalScriptMgr` | `0x7c` | `m_nTodo_078` | 0 |
| 259 | `PalScriptMgr` | `0x78` | `m_nTodo_074` | 0 |
| 260 | `PalScriptMgr` | `0x74` | `m_nTodo_070` | 0 |
| 261 | `PalScriptMgr` | `0x70` | `m_nTodo_06C` | 0 |
| 262 | `PalScriptMgr` | `0x6c` | `m_nTodo_068` | 0 |
| 263 | `PalScriptMgr` | `0x68` | `m_nTodo_064` | 0 |
| 264 | `PalScriptMgr` | `0x64` | `m_nTodo_060` | 0 |
| 265 | `UIItem` | `0x58` | `m_nTodo_058` | 0 |
| 266 | `SceneMgrCamBlock` | `0x58` | `m_nTodo_058` | 0 |
| 267 | `UIItem` | `0x54` | `m_nTodo_054` | 0 |
| 268 | `UIItem` | `0x50` | `m_nTodo_050` | 0 |
| 269 | `UIItem` | `0x4c` | `m_nTodo_04C` | 0 |
| 270 | `CLoad3DS` | `0x20` | `m_nTodo_020` | 0 |
| 271 | `CLoad3DS` | `0x1c` | `m_nTodo_01C` | 0 |
| 272 | `CLoad3DS` | `0x18` | `m_nTodo_018` | 0 |
| 273 | `TaskMgr_SceneObjParam_SceneObj` | `0x0` | `m_nTodo_000` | 0 |
| 274 | `RoleSystem` | `0xfe4` | `m_nField_FE4` | 0 |
| 275 | `ScriptSystemData` | `0xda8` | `m_nField_DA8` | 0 |
| 276 | `ScriptSystemData` | `0xd88` | `m_nField_D88` | 0 |
| 277 | `ScriptSystemData` | `0xd68` | `m_nField_D68` | 0 |
| 278 | `PalScriptMgr` | `0xcd8` | `m_nField_CD4` | 0 |
| 279 | `PalScriptMgr` | `0x1c10` | `m_nField_1C0C` | 0 |
| 280 | `PalScriptMgr` | `0x1b64` | `m_nField_1B60` | 0 |
| 281 | `PalScriptMgr` | `0x1b14` | `m_nField_1B10` | 0 |
| 282 | `PalScriptMgr` | `0x162c` | `m_nField_1628` | 0 |
| 283 | `PalScriptMgr` | `0x1600` | `m_nField_15FC` | 0 |
| 284 | `PalScriptMgr` | `0x1568` | `m_nField_1564` | 0 |
| 285 | `PalScriptMgr` | `0x1494` | `m_nField_1490` | 0 |
| 286 | `PalScriptMgr` | `0x13b0` | `m_nField_13AC` | 0 |
| 287 | `PalScriptMgr` | `0xc74` | `m_nField_0C70` | 0 |
| 288 | `PalScriptMgr` | `0xc68` | `m_nField_0C64` | 0 |
| 289 | `PalScriptMgr` | `0xc08` | `m_nField_0C04` | 0 |
| 290 | `PalScriptMgr` | `0xb78` | `m_nField_0B74` | 0 |
| 291 | `PalScriptMgr` | `0xb40` | `m_nField_0B3C` | 0 |
| 292 | `PalScriptMgr` | `0x970` | `m_nField_096C` | 0 |
| 293 | `PalScriptMgr` | `0x7d4` | `m_nField_07D0` | 0 |
| 294 | `PalScriptMgr` | `0x1a8` | `m_nField_01A4` | 0 |
| 295 | `PalScriptMgr` | `0x16c` | `m_nField_0168` | 0 |
| 296 | `PalScriptMgr` | `0x11c` | `m_nField_0118` | 0 |
| 297 | `UISceneFace` | `0x22c` | `m_face` | 0 |
| 298 | `CScreenMode` | `0x330` | `m_Static_816` | 0 |
| 299 | `PalScript` | `0x764` | `_todo_764` | 0 |
| 300 | `PalScript` | `0x728` | `_todo_730` | 0 |
| 301 | `tagRoleActionState` | `0x37c` | `_todo_508` | 0 |
| 302 | `tagRoleActionState` | `0x374` | `_todo_500` | 0 |
| 303 | `tagFormationSceneState` | `0x35c` | `_todo_4e8` | 0 |
| 304 | `PalScriptSlotStateOverlay` | `0x35c` | `_todo_4e8` | 0 |
| 305 | `tagRoleActionState` | `0x2dc` | `_todo_468` | 0 |
| 306 | `tagFormationSceneState` | `0x1e0` | `_todo_36c` | 0 |
| 307 | `PalScriptSlotStateOverlay` | `0x1e0` | `_todo_36c` | 0 |
| 308 | `tagFormationSceneState` | `0x1d4` | `_todo_360` | 0 |
| 309 | `PalScriptSlotStateOverlay` | `0x1d4` | `_todo_360` | 0 |
| 310 | `tagFormationSceneState` | `0x1d0` | `_todo_35c` | 0 |
| 311 | `PalScriptSlotStateOverlay` | `0x1d0` | `_todo_35c` | 0 |
| 312 | `ARC_RoleAtt` | `0x224` | `_todo_224` | 0 |
| 313 | `ARC_RoleAtt` | `0x1c8` | `_todo_1c8` | 0 |
| 314 | `tagRoleActionState` | `0x70` | `_todo_1FC` | 0 |
| 315 | `tagRoleActionState` | `0x6c` | `_todo_1F8` | 0 |
| 316 | `tagRoleActionState` | `0x68` | `_todo_1F4` | 0 |
| 317 | `tagRoleActionState` | `0x64` | `_todo_1D0` | 0 |
| 318 | `tagRoleActionState` | `0x60` | `_todo_1CC` | 0 |
| 319 | `tagRoleActionState` | `0x5c` | `_todo_1C8` | 0 |
| 320 | `tagRoleActionState` | `0x58` | `_todo_1C4` | 0 |
| 321 | `tagRoleActionState` | `0x4c` | `_todo_1B8` | 0 |
| 322 | `tagRoleActionState` | `0x24` | `_todo_1B0` | 0 |
| 323 | `tagRoleSystemData` | `0x190` | `_todo_190` | 0 |
| 324 | `tagRoleActionState` | `0x1` | `_todo_18D` | 0 |
| 325 | `tagRoleSystemData` | `0x17c` | `_todo_17C` | 0 |
| 326 | `tagCombatTaskData` | `0x17c` | `_todo_17C` | 0 |
| 327 | `tagCombatTaskData` | `0x178` | `_todo_178` | 0 |
| 328 | `tagCombatTaskData` | `0x174` | `_todo_174` | 0 |
| 329 | `tagCombatTaskData` | `0x170` | `_todo_170` | 0 |
| 330 | `tagCombatTaskData` | `0x16c` | `_todo_16C` | 0 |
| 331 | `tagRoleSystemData` | `0x168` | `_todo_168` | 0 |
| 332 | `tagCombatTaskData` | `0x168` | `_todo_168` | 0 |
| 333 | `tagCombatTaskData` | `0x164` | `_todo_164` | 0 |
| 334 | `tagCombatTaskData` | `0x15c` | `_todo_15C` | 0 |
| 335 | `tagCombatTaskData` | `0x158` | `_todo_158` | 0 |
| 336 | `tagRoleSystemData` | `0x154` | `_todo_154` | 0 |
| 337 | `tagCombatTaskData` | `0x154` | `_todo_154` | 0 |
| 338 | `tagCombatTaskData` | `0x150` | `_todo_150` | 0 |
| 339 | `tagCombatTaskData` | `0x138` | `_todo_138` | 0 |
| 340 | `tagCombatTaskData` | `0x134` | `_todo_134` | 0 |
| 341 | `tagCombatTaskData` | `0x130` | `_todo_130` | 0 |
| 342 | `ARC_RoleAtt` | `0x130` | `_todo_130` | 0 |
| 343 | `tagCombatTaskData` | `0x12c` | `_todo_12C` | 0 |
| 344 | `tagCombatTaskData` | `0x128` | `_todo_128` | 0 |
| 345 | `tagCombatTaskData` | `0x124` | `_todo_124` | 0 |
| 346 | `tagCombatTaskData` | `0x120` | `_todo_120` | 0 |
| 347 | `tagCombatTaskData` | `0x11c` | `_todo_11C` | 0 |
| 348 | `tagRoleSystemData` | `0x118` | `_todo_118` | 0 |
| 349 | `tagCombatTaskData` | `0x118` | `_todo_118` | 0 |
| 350 | `tagCombatTaskData` | `0x114` | `_todo_114` | 0 |
| 351 | `tagCombatTaskData` | `0x110` | `_todo_110` | 0 |
| 352 | `tagCombatTaskData` | `0x10c` | `_todo_10C` | 0 |
| 353 | `tagRoleSystemData` | `0x104` | `_todo_104` | 0 |
| 354 | `tagCombatTaskData` | `0xf4` | `_todo_0F4` | 0 |
| 355 | `tagCombatTaskData` | `0x90` | `_todo_090` | 0 |
| 356 | `tagStageRoleData` | `0x74` | `_todo_074` | 0 |
| 357 | `ARC_RoleAtt` | `0x74` | `_todo_074` | 0 |
| 358 | `ARC_RoleAtt` | `0x70` | `_todo_070` | 0 |
| 359 | `ARC_RoleAtt` | `0x6c` | `_todo_06c` | 0 |
| 360 | `tagStageRoleData` | `0x6c` | `_todo_06C` | 0 |
| 361 | `tagCombatTaskData` | `0x6c` | `_todo_06C` | 0 |
| 362 | `ARC_RoleAtt` | `0x68` | `_todo_068` | 0 |
| 363 | `tagRoleSystemData` | `0x64` | `_todo_064` | 0 |
| 364 | `ARC_RoleAtt` | `0x64` | `_todo_064` | 0 |
| 365 | `ARC_RoleAtt` | `0x60` | `_todo_060` | 0 |
| 366 | `ARC_RoleAtt` | `0x5c` | `_todo_05c` | 0 |
| 367 | `ARC_RoleAtt` | `0x58` | `_todo_058` | 0 |
| 368 | `ARC_RoleAtt` | `0x54` | `_todo_054` | 0 |
| 369 | `UIRoleDialog` | `0x50` | `_todo_050` | 0 |
| 370 | `ARC_RoleAtt` | `0x50` | `_todo_050` | 0 |
| 371 | `ARC_RoleAtt` | `0x4c` | `_todo_04c` | 0 |
| 372 | `ARC_RoleAtt` | `0x48` | `_todo_048` | 0 |
| 373 | `tagRoleActionState` | `0x54` | `_todo_01E0` | 0 |
| 374 | `ARC_RoleAtt` | `0x6` | `_todo_006` | 0 |
| 375 | `vertexalpha_particle_graph` | `0x0` | `_tail_000` | 0 |
| 376 | `tagEffMgrData` | `0x0` | `_tail_000` | 0 |
| 377 | `tagEffClass` | `0x0` | `_tail_000` | 0 |
| 378 | `std` | `0x0` | `_tail_000` | 0 |
| 379 | `sizemulti_emitter_graph` | `0x0` | `_tail_000` | 0 |
| 380 | `size_particle_graph` | `0x0` | `_tail_000` | 0 |
| 381 | `rotmulti_emitter_graph` | `0x0` | `_tail_000` | 0 |
| 382 | `rotation_particle_graph` | `0x0` | `_tail_000` | 0 |
| 383 | `rgbcolor_particle_graph` | `0x0` | `_tail_000` | 0 |
| 384 | `gbVolumeModifier` | `0x0` | `_tail_000` | 0 |
| 385 | `gbSceneNode` | `0x0` | `_tail_000` | 0 |
| 386 | `gbRenderEffect_D3D` | `0x0` | `_tail_000` | 0 |
| 387 | `gbMeshData` | `0x0` | `_tail_000` | 0 |
| 388 | `gbFileStream` | `0x0` | `_tail_000` | 0 |
| 389 | `filebuf` | `0x0` | `_tail_000` | 0 |
| 390 | `emissionrate_emitter_graph` | `0x0` | `_tail_000` | 0 |
| 391 | `elerandvec_emitter_graph` | `0x0` | `_tail_000` | 0 |
| 392 | `elelife_emitter_graph` | `0x0` | `_tail_000` | 0 |
| 393 | `direction_emitter_graph` | `0x0` | `_tail_000` | 0 |
| 394 | `collision` | `0x0` | `_tail_000` | 0 |
| 395 | `_Console__ConCmd` | `0x0` | `_tail_000` | 0 |
| 396 | `WeatherEffectNode` | `0x0` | `_tail_000` | 0 |
| 397 | `VideoPlayer` | `0x0` | `_tail_000` | 0 |
| 398 | `VertPoolMgr` | `0x0` | `_tail_000` | 0 |
| 399 | `UIStaticFlex_State` | `0x0` | `_tail_000` | 0 |
| 400 | `UISlider` | `0x0` | `_tail_000` | 0 |
| 401 | `UISelectDialog` | `0x0` | `_tail_000` | 0 |
| 402 | `UIScrollBar_SB_AREA` | `0x0` | `_tail_000` | 0 |
| 403 | `UISceneObj` | `0x0` | `_tail_000` | 0 |
| 404 | `UIQuadManager` | `0x0` | `_tail_000` | 0 |
| 405 | `UIParabolaCtrl` | `0x0` | `_tail_000` | 0 |
| 406 | `UIObj` | `0x0` | `_tail_000` | 0 |
| 407 | `UIListView` | `0x0` | `_tail_000` | 0 |
| 408 | `UIInventory` | `0x0` | `_tail_000` | 0 |
| 409 | `UIButton_UIBUTTON_STATE` | `0x0` | `_tail_000` | 0 |
| 410 | `UIBigDialog` | `0x0` | `_tail_000` | 0 |
| 411 | `UIBase` | `0x0` | `_tail_000` | 0 |
| 412 | `UIAnimCtrl` | `0x0` | `_tail_000` | 0 |
| 413 | `TileMap` | `0x0` | `_tail_000` | 0 |
| 414 | `TextureLib_Data` | `0x0` | `_tail_000` | 0 |
| 415 | `SoundSystem` | `0x0` | `_tail_000` | 0 |
| 416 | `ScriptObj` | `0x0` | `_tail_000` | 0 |
| 417 | `ScriptHelper` | `0x0` | `_tail_000` | 0 |
| 418 | `SceneVisNode` | `0x0` | `_tail_000` | 0 |
| 419 | `SceneObj_SubObj` | `0x0` | `_tail_000` | 0 |
| 420 | `SceneObj_Common_State` | `0x0` | `_tail_000` | 0 |
| 421 | `SaleUI_SortData` | `0x0` | `_tail_000` | 0 |
| 422 | `SPECIAL_ACTION` | `0x0` | `_tail_000` | 0 |
| 423 | `Role_SPECIAL_ACTION` | `0x0` | `_tail_000` | 0 |
| 424 | `RenderTarget4` | `0x0` | `_tail_000` | 0 |
| 425 | `ParticleVisNode` | `0x0` | `_tail_000` | 0 |
| 426 | `Parent_Data` | `0x0` | `_tail_000` | 0 |
| 427 | `ParabolaCalculator_PRBL_STATE` | `0x0` | `_tail_000` | 0 |
| 428 | `OpenSceneFile` | `0x0` | `_tail_000` | 0 |
| 429 | `NameSys_NAMEFLAG` | `0x0` | `_tail_000` | 0 |
| 430 | `MvcViewport` | `0x0` | `_tail_000` | 0 |
| 431 | `MvcController` | `0x0` | `_tail_000` | 0 |
| 432 | `MiniGame3` | `0x0` | `_tail_000` | 0 |
| 433 | `MiniGame1` | `0x0` | `_tail_000` | 0 |
| 434 | `MeshFxCreator` | `0x0` | `_tail_000` | 0 |
| 435 | `Math` | `0x0` | `_tail_000` | 0 |
| 436 | `Iostream_init` | `0x0` | `_tail_000` | 0 |
| 437 | `InputSystem` | `0x0` | `_tail_000` | 0 |
| 438 | `EffAudioNode` | `0x0` | `_tail_000` | 0 |
| 439 | `ECBRoleSpecState` | `0x0` | `_tail_000` | 0 |
| 440 | `DPINFO___unnamed` | `0x0` | `_tail_000` | 0 |
| 441 | `CameraSystem` | `0x0` | `_tail_000` | 0 |
| 442 | `CSimplePosPolicy` | `0x0` | `_tail_000` | 0 |
| 443 | `CSimpleDirPolicy` | `0x0` | `_tail_000` | 0 |
| 444 | `CRenderTarget2` | `0x0` | `_tail_000` | 0 |
| 445 | `CRenderTarget` | `0x0` | `_tail_000` | 0 |
| 446 | `CRandomColorPolicy` | `0x0` | `_tail_000` | 0 |
| 447 | `CParticleSystem_ParticleUnit` | `0x0` | `_tail_000` | 0 |
| 448 | `CParticleSystem_ParticleAttribute` | `0x0` | `_tail_000` | 0 |
| 449 | `CG_Scene_ArrayErase` | `0x0` | `_tail_000` | 0 |
| 450 | `CFadeOutAlphaPolicy` | `0x0` | `_tail_000` | 0 |
| 451 | `CFadeInAlphaPolicy` | `0x0` | `_tail_000` | 0 |
| 452 | `CEffectSimple` | `0x0` | `_tail_000` | 0 |
| 453 | `CEffectBubble` | `0x0` | `_tail_000` | 0 |
| 454 | `CDamplyCentripetalPolicy` | `0x0` | `_tail_000` | 0 |
| 455 | `CCentripetalPolicy` | `0x0` | `_tail_000` | 0 |
| 456 | `CAccelCentripetalPolicy` | `0x0` | `_tail_000` | 0 |
| 457 | `C3DSpark_tagSpark` | `0x0` | `_tail_000` | 0 |
| 458 | `CCBTaskSlot208` | `0xb8` | `_ovl_0B8` | 0 |
| 459 | `tagPartyInitView` | `0x0` | `_gap_50814` | 0 |
| 460 | `RoleSystem` | `0x169` | `_gap_169` | 0 |
| 461 | `SceneMgrCamBlock` | `0x0` | `_gap_000` | 0 |
| 462 | `CEffect` | `0x4` | `_field_004` | 0 |
| 463 | `_CLOUD` | `0xb8` | `_fade` | 0 |
| 464 | `CScreenMode` | `0x2d8` | `_embed_UIFrameWnd_968` | 0 |
| 465 | `CScreenMode` | `0x27c` | `_embed_UIFrameWnd_816` | 0 |
| 466 | `EffectInfo` | `0xc` | `_bbb` | 0 |
