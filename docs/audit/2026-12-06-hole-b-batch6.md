# B 类洞第 6 批（121–150 名）：四桶判定

## 0. 口径与读数

- 洞来源：`data/status/struct_holes_20261125.json` **17:40 刷新版**（675 洞，`start>0`、`1<=bytes<=128`），按 `(-bytes,class,start)` 排序取 121–150 名。
- 新四桶（lead seq3 裁 A 后的定义）：`real_padding`（零访问+边界证据）、`accessed_unidentified`（区间有访问但推不出语义，只记录不落）、`array_body`（有步长双访问）、`misdeclared`（声明宽度/类型与访问矛盾且有语义才落）。
- 读数快照：`_gap_ 840826 B/1181 条`、`_tail_ 1178705 B/228 条`；census `2026-12-06T15:54:06` 229/197/32/0 sum106；check `0 new errors + 17 frozen(advisory), 44 warnings — PASS`。本卡零注解改动。

## 1. 30 处逐条

| # | 类 | 偏移 | 字节 | 区间访问 | 桶 |
|---:|---|---:|---:|---:|---|
| 121 | `RoleSystem` | 0x668 | 36 | 0 | **real_padding** |
| 122 | `RoleSystem` | 0xfc0 | 36 | 0 | **real_padding** |
| 123 | `ScriptSystemData` | 0x654 | 36 | 0 | **real_padding** |
| 124 | `ScriptSystemData` | 0x954 | 36 | 0 | **real_padding** |
| 125 | `ScriptSystemData` | 0xbb0 | 36 | 0 | **real_padding** |
| 126 | `ScriptSystemData` | 0xf4c | 36 | 0 | **real_padding** |
| 127 | `TaskMgr_SceneObjParam_SceneObj` | 0x4 | 36 | 0 | **real_padding** |
| 128 | `TextureLib` | 0x15c | 36 | 0 | **real_padding** |
| 129 | `UIChatRest` | 0xc88 | 36 | 0 | **real_padding** |
| 130 | `UIChatRest` | 0x11cc | 36 | 0 | **real_padding** |
| 131 | `UIChatRest` | 0x16f8 | 36 | 0 | **real_padding** |
| 132 | `UIChatRest` | 0x1c24 | 36 | 0 | **real_padding** |
| 133 | `tagRoleSystemData` | 0x130 | 36 | 0 | **real_padding** |
| 134 | `Actor` | 0x2b4 | 32 | 7 | **accessed_unidentified** |
| 135 | `Actor` | 0x314 | 32 | 7 | **accessed_unidentified** |
| 136 | `ArcSceneObject` | 0x26c | 32 | 1 | **accessed_unidentified** |
| 137 | `AudioContext` | 0x20 | 32 | 0 | **real_padding** |
| 138 | `CScreenMode` | 0x248 | 32 | 0 | **real_padding** |
| 139 | `JusticeBookUI` | 0x12cc | 32 | 0 | **real_padding** |
| 140 | `SceneObj` | 0x3b8 | 32 | 0 | **real_padding** |
| 141 | `ScriptSystem` | 0x54c | 32 | 0 | **real_padding** |
| 142 | `StateUI` | 0x27340 | 32 | 6 | **accessed_unidentified** |
| 143 | `TextureLib` | 0x1ac | 32 | 0 | **real_padding** |
| 144 | `TextureLib` | 0x1ec | 32 | 0 | **real_padding** |
| 145 | `tagRoleActionState` | 0x4 | 32 | 0 | **real_padding** |
| 146 | `ArcLocale` | 0x154 | 28 | 0 | **real_padding** |
| 147 | `CCBRoleState` | 0x4940 | 28 | 0 | **real_padding** |
| 148 | `Camera` | 0x160 | 28 | 0 | **real_padding** |
| 149 | `CameraCtrl` | 0x210 | 28 | 0 | **real_padding** |
| 150 | `Config` | 0x8 | 28 | 1 | **accessed_unidentified** |

合计：`real_padding` 25、`accessed_unidentified` 5、`array_body` 0、`misdeclared` 0。

## 2. real_padding 边界证据

| # | 类 | 洞 | 前一成员 | 后一成员 |
|---:|---|---|---|---|
| 121 | `RoleSystem` | 0x668+36 | `m_waypointPanel`@0x624 (UIWnd) | `m_nTodo_68C`@0x68c (int) |
| 122 | `RoleSystem` | 0xfc0+36 | `m_pScriptBuf`@0xfbc (int) | `m_nField_FE4`@0xfe4 (int) |
| 123 | `ScriptSystemData` | 0x654+36 | `m_nArrData_30`@0x650 (int) | `m_nArrData`@0x678 (int[20]) |
| 124 | `ScriptSystemData` | 0x954+36 | `m_fScriptTimer2`@0x950 (float) | `m_nScriptDelay`@0x978 (int) |
| 125 | `ScriptSystemData` | 0xbb0+36 | `m_g_fTimeDelta`@0xbac (float) | `m_nTodo_D8BEEC`@0xbd4 (RoleSystem *) |
| 126 | `ScriptSystemData` | 0xf4c+36 | `m_nCmdParam10`@0xf48 (int) | `m_nCmdParam11`@0xf70 (short) |
| 127 | `TaskMgr_SceneObjParam_SceneObj` | 0x4+36 | `m_nTodo_000`@0x0 (void *) | — |
| 128 | `TextureLib` | 0x15c+36 | `m_nTexFormat`@0x158 (int) | `m_nBPP`@0x180 (int) |
| 129 | `UIChatRest` | 0xc88+36 | `m_answerDlg`@0x780 (MUIDialog) | `m_bAnswer`@0xcac (BYTE) |
| 130 | `UIChatRest` | 0x11cc+36 | `m_noenoughmsg`@0xcc4 (MUIDialog) | `m_enough`@0x11f0 (MUIDialog) |
| 131 | `UIChatRest` | 0x16f8+36 | `m_enough`@0x11f0 (MUIDialog) | `m_restover`@0x171c (MUIDialog) |
| 132 | `UIChatRest` | 0x1c24+36 | `m_restover`@0x171c (MUIDialog) | `m_status`@0x1c48 (UINT) |
| 133 | `tagRoleSystemData` | 0x130+36 | `m_unk_0x12C`@0x12c (int) | `_todo_154`@0x154 (int) |
| 137 | `AudioContext` | 0x20+32 | `m_nFadeTarget`@0x1c (int) | — |
| 138 | `CScreenMode` | 0x248+32 | `m_StaticArray`@0x1b0 (UIStatic) | `m_nVolNode0`@0x268 (int) |
| 139 | `JusticeBookUI` | 0x12cc+32 | `m_Sorcery`@0x106c (UIStatic[4]) | `m_SorceryRc`@0x12ec (tagRECT[4]) |
| 140 | `SceneObj` | 0x3b8+32 | `m_subobj`@0x3b4 (int) | `m_mdl`@0x3d8 (MyMdl) |
| 141 | `ScriptSystem` | 0x54c+32 | `m_fTargetDir`@0x548 (float) | `m_nTodo_56C`@0x56c (int) |
| 143 | `TextureLib` | 0x1ac+32 | `m_bLoaded`@0x1a8 (unsigned char) | `m_nPaletteSize`@0x1cc (int) |
| 144 | `TextureLib` | 0x1ec+32 | `m_nTexFlags`@0x1e8 (int) | `m_szText`@0x20c (int) |
| 145 | `tagRoleActionState` | 0x4+32 | `_todo_18D`@0x1 (_BYTE) | `_todo_1B0`@0x24 (int) |
| 146 | `ArcLocale` | 0x154+28 | `pstate`@0x150 (PlayerMgr::PoisonState *) | `g_bYouDi`@0x170 (BYTE) |
| 147 | `CCBRoleState` | 0x4940+28 | `m_fLerpSpeed`@0x493c (float) | `m_fSpringPosX`@0x495c (float) |
| 148 | `Camera` | 0x160+28 | `m_pRayHitPoint`@0x15c (void *) | `m_nCameraTick`@0x17c (int) |
| 149 | `CameraCtrl` | 0x210+28 | `m_vecUpDir`@0x204 (gbVec3D) | `m_fViewDistance`@0x22c (float) |

## 3. accessed_unidentified（只记录、不落地）

| # | 类@偏移 | 访问指令原文 | 所属函数 VA |
|---:|---|---|---:|
| 134 | `Actor@0x2b4` | `0x00530b0f mov DWORD PTR [esi+0x2c4],0x44430000` | `0x005309a0` |
|  |  | `0x00530b19 mov DWORD PTR [esi+0x2c8],0x42b40000` | `0x005309a0` |
|  |  | `0x00530b23 mov DWORD PTR [esi+0x2cc],0xc2600000` | `0x005309a0` |
|  |  | `0x00530b2d mov DWORD PTR [esi+0x2d0],0x41d00000` | `0x005309a0` |
|  |  | `0x00530c3b mov BYTE PTR [esi+0x2c1],0x1` | `0x00530c00` |
|  |  | `0x00531c1c mov BYTE PTR [ebp+0x2bc],0x1` | `0x00531260` |
|  |  | `0x00531c47 mov BYTE PTR [ebp+0x2bc],0x0` | `0x00531260` |
| | | 前一成员 `m_unk_0x2b0` / 后一成员 `m_nAnimCounter`；无字段语义 | |
| 135 | `Actor@0x314` | `0x00530b54 mov DWORD PTR [esi+0x330],0x3cf5c28f` | `0x005309a0` |
|  |  | `0x00530b76 mov DWORD PTR [esi+0x318],0x3df5c28f` | `0x005309a0` |
|  |  | `0x00530fb0 mov BYTE PTR [esi+0x31c],0x0` | `0x00530f70` |
|  |  | `0x005316e5 mov BYTE PTR [ebp+0x31f],0x0` | `0x00531260` |
|  |  | `0x0053189d cmp DWORD PTR [ebp+0x314],0x1` | `0x00531260` |
|  |  | `0x00531a71 mov BYTE PTR [ebp+0x31d],0x0` | `0x00531260` |
|  |  | `0x00531a78 mov BYTE PTR [ebp+0x31c],0x1` | `0x00531260` |
| | | 前一成员 `m_nUpdateMode` / 后一成员 `—`；无字段语义 | |
| 136 | `ArcSceneObject@0x26c` | `0x00533f82 mov BYTE PTR [ecx+0x27c],0x1` | `0x00533f50` |
| | | 前一成员 `subobj` / 后一成员 `—`；无字段语义 | |
| 142 | `StateUI@0x27340` | `0x00485a7c mov BYTE PTR [esi+0x27340],0x1` | `0x00485980` |
|  |  | `0x00485ac7 mov BYTE PTR [esi+0x27341],0x1` | `0x00485980` |
|  |  | `0x00485b12 mov BYTE PTR [esi+0x27343],0x1` | `0x00485980` |
|  |  | `0x00485b5d mov BYTE PTR [esi+0x27342],0x1` | `0x00485980` |
|  |  | `0x00485ba4 mov BYTE PTR [esi+0x27344],0x1` | `0x00485980` |
|  |  | `0x00485bef mov BYTE PTR [esi+0x27345],0x1` | `0x00485980` |
| | | 前一成员 `m_aRoleSceneFrames` / 后一成员 `m_unk_0x27360`；无字段语义 | |
| 150 | `Config@0x8` | `0x0042feb2 mov DWORD PTR [eax+0x20],0x0` | `0x0042feb0` |
| | | 前一成员 `m_ptr_4` / 后一成员 `—`；无字段语义 | |

## 4. array_body / misdeclared

- `array_body`：本批 30 处没有 `[base+i*stride]` 双访问证据，0 条。
- `misdeclared`：本批 0 条（5 个 accessed 只有宽度，不构成“有语义的错声明”）。

## 5. 落地

- 本卡按 lead amend=四桶判定交付，落地 0 条；`m_unk_*` 记录块不允许。落地另开卡，只接受 `misdeclared` 且有语义者。

## 6. 复跑

```bash
python3 tools/census_struct_holes.py
python3 tools/measure_gap_decls.py
python3 pipeline/cli.py check
```
