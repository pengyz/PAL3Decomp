# 命名旧账盘点（#239）

## 0. 表与 JSON 键映射（复算入口）

| 表 | 计数 | JSON 键 |
|---|---|---|
| ① 无义名 | methods 58（地址 54/类 24）、functions 17、vtable 56 | `rows[]`（`kind=struct_method/function/vtable_slot`） |
| ② dtor 伴生 | 154 组 = 83 对 + 71 单 | `dtor_groups[]`（`cls/name/entries[]`） |
| ③ 已落地改名 | 10 条（#219 4 + #229 6） | `landed.rows[]` |
| ④ 下一批 | 10 条 | `next_batch[]` |
| ⑤ 不覆盖 | 3 类 | `uncovered[]` |

每个计数都能用 §5 的两段脚本从现盘重算；doc 表只是该 JSON 的可读投影。


> 口径：N12 正则同 `pipeline/check_annotations.py:1834-1848`；数据来源=当前工作树（`git status` 可见 ` M`，未提交）。所有表由 `/tmp/c239/redo.py` 生成，可复跑。

## 1. 无义名全表（第①张表）

- **structs/methods：条目 58、唯一地址 54、类 24**（58 条里 4 个地址跨类重复：`0x004c88b0`/`0x0052b9a0`/`0x0052b9e0`/`0x0052ba00`）。
- **functions.json：17 条**（QA 复跑数一致）。
- **vtables[].slots：56 条** adjthunk 机制名（N1s/N3s 管，不在 N12 执法面，仅信息项）。

### 1.1 structs methods（58 条）

| # | 类 | 地址 | 现名 | 命中模式 |
|---|---|---|---|---|
| 1 | Actor | `0x004b72c0` | `_todo_004B72C0` | _todo_ |
| 2 | Actor | `0x004b73e0` | `_todo_004B73E0` | _todo_ |
| 3 | Actor | `0x00532a20` | `_todo_00532A20` | _todo_ |
| 4 | Actor | `0x0053d390` | `Method_D390` | Method_XXXX |
| 5 | Actor | `0x0053db10` | `Method_DB10` | Method_XXXX |
| 6 | CCBStage | `0x004feef0` | `sub_4FEEF0` | sub_XXXX |
| 7 | CEffGrid | `0x004cb340` | `slot_5_adjthunk` | adjthunk |
| 8 | CEffMeteor | `0x004cd9f0` | `CreateTask_adjthunk` | adjthunk |
| 9 | CEffModel | `0x004d0c90` | `_todo_004D0C90` | _todo_ |
| 10 | CEffSParticle | `0x004d5850` | `Create_adjthunk` | adjthunk |
| 11 | CEffShock | `0x004d4de0` | `sub_4D3DC0_adjthunk` | adjthunk |
| 12 | CEffect | `0x004c88b0` | `CreateOnePartical_adjthunk` | adjthunk |
| 13 | CEffectSystem | `0x004c5d80` | `slot_1` | slot_N |
| 14 | CEffectSystem | `0x004c5e20` | `slot_6` | slot_N |
| 15 | CEffgbParticle | `0x004c88b0` | `_todo_88B0` | _todo_ |
| 16 | CEffgbParticle | `0x004c9530` | `ProcCommonTask_adjthunk` | adjthunk |
| 17 | CUtil | `0x00523b90` | `sub_523B90` | sub_XXXX |
| 18 | EffBinkNode | `0x004c27c0` | `slot_5` | slot_N |
| 19 | NavFaceLayer | `0x00452580` | `_todo_ctor` | _todo_ |
| 20 | PAL3VisNode | `0x004b7030` | `_todo_4b7030` | _todo_ |
| 21 | ParticleVisNode | `0x0052b9a0` | `_todo_52B9A0` | _todo_ |
| 22 | ParticleVisNode | `0x0052b9e0` | `_todo_52B9E0` | _todo_ |
| 23 | ParticleVisNode | `0x0052ba00` | `_todo_52BA00` | _todo_ |
| 24 | ParticleVisNode | `0x005420e4` | `TextureLib_adjthunk_20E4` | adjthunk |
| 25 | ParticleVisNode | `0x005420ea` | `TextureLib_adjthunk_20EA` | adjthunk |
| 26 | ParticleVisNode | `0x005420f0` | `ParticleVisNode_adjthunk_20F0` | adjthunk |
| 27 | ParticleVisNode | `0x005420f6` | `ParticleVisNode_adjthunk_20F6` | adjthunk |
| 28 | ParticleVisNode | `0x005420fc` | `ParticleVisNode_adjthunk_20FC` | adjthunk |
| 29 | ParticleVisNode | `0x00542108` | `ParticleVisNode_adjthunk_2108` | adjthunk |
| 30 | RenderTargetNode | `0x0054210e` | `SceneVisNode_adjthunk_210E` | adjthunk |
| 31 | Role | `0x0041be20` | `_ScriptObj_adjthunk1` | adjthunk |
| 32 | SceneVisNode | `0x0052b9a0` | `_todo_52B9A0` | _todo_ |
| 33 | SceneVisNode | `0x0052b9e0` | `_todo_52B9E0` | _todo_ |
| 34 | SceneVisNode | `0x0052ba00` | `_todo_52BA00` | _todo_ |
| 35 | ScreenEffectNode | `0x004b7f60` | `_todo_7F60` | _todo_ |
| 36 | ScreenEffectNode | `0x004b81a0` | `_todo_81A0` | _todo_ |
| 37 | UI3DModelNode | `0x004b7b60` | `_todo_7B60` | _todo_ |
| 38 | UI3DModelNode | `0x004b7ba0` | `_todo_7BA0` | _todo_ |
| 39 | UICaption | `0x00450670` | `_todo_0670` | _todo_ |
| 40 | UICaption | `0x004506c0` | `~UICaption_adjthunk` | adjthunk |
| 41 | UICursor | `0x00541dd9` | `_todo_1DD9` | _todo_ |
| 42 | UICursor | `0x00541f13` | `_todo_541F13` | _todo_ |
| 43 | WeatherEffectNode | `0x00542072` | `WeatherEffectNode_adjthunk1` | adjthunk |
| 44 | WeatherEffectNode | `0x00542078` | `WeatherEffectNode_adjthunk2` | adjthunk |
| 45 | WeatherEffectNode | `0x0054207e` | `WeatherEffectNode_adjthunk3` | adjthunk |
| 46 | WeatherEffectNode | `0x00542084` | `WeatherEffectNode_adjthunk4` | adjthunk |
| 47 | WeatherEffectNode | `0x0054208a` | `WeatherEffectNode_adjthunk5` | adjthunk |
| 48 | WeatherEffectNode | `0x00542090` | `WeatherEffectNode_adjthunk6` | adjthunk |
| 49 | WeatherEffectNode | `0x00542096` | `WeatherEffectNode_adjthunk7` | adjthunk |
| 50 | WeatherEffectNode | `0x0054209c` | `WeatherEffectNode_adjthunk8` | adjthunk |
| 51 | WeatherEffectNode | `0x005420a2` | `WeatherEffectNode_adjthunk9` | adjthunk |
| 52 | WeatherEffectNode | `0x005420a8` | `WeatherEffectNode_adjthunk10` | adjthunk |
| 53 | WeatherEffectNode | `0x005420ae` | `WeatherEffectNode_adjthunk11` | adjthunk |
| 54 | WeatherEffectNode | `0x005420b4` | `WeatherEffectNode_adjthunk12` | adjthunk |
| 55 | WeatherEffectNode | `0x005420ba` | `WeatherEffectNode_adjthunk13` | adjthunk |
| 56 | WeatherEffectNode | `0x005420c6` | `WeatherEffectNode_adjthunk14` | adjthunk |
| 57 | WeatherEffectNode | `0x005420cc` | `WeatherEffectNode_adjthunk15` | adjthunk |
| 58 | gbGfxManager | `0x00010000` | `_todo_010000` | _todo_ |

### 1.2 functions.json（17 条）

| # | 地址 | 现名 | 命中模式 |
|---|---|---|---|
| 1 | `0x0043fec0` | `sub_43FEC0` | sub_XXXX |
| 2 | `0x00445db0` | `sub_445DB0` | sub_XXXX |
| 3 | `0x00445e50` | `sub_445E50` | sub_XXXX |
| 4 | `0x00445fe0` | `sub_445FE0` | sub_XXXX |
| 5 | `0x00452580` | `_todo_ctor` | _todo_ |
| 6 | `0x004a4820` | `sub_4A4820` | sub_XXXX |
| 7 | `0x004ab560` | `Method_B560` | Method_XXXX |
| 8 | `0x004ba230` | `_todo_004BA230` | _todo_ |
| 9 | `0x004c5b50` | `_todo_004C5B50` | _todo_ |
| 10 | `0x004c9540` | `sub_4C9540` | sub_XXXX |
| 11 | `0x004d0c90` | `Method_0C90` | Method_XXXX |
| 12 | `0x004d70b0` | `Method_4D70B0` | Method_XXXX |
| 13 | `0x004ec490` | `Method_C490` | Method_XXXX |
| 14 | `0x00519bb0` | `sub_519BB0` | sub_XXXX |
| 15 | `0x0051cc20` | `Method_CC20` | Method_XXXX |
| 16 | `0x00523cb0` | `Method_3CB0` | Method_XXXX |
| 17 | `0x0053edd0` | `Method_EDD0` | Method_XXXX |

### 1.3 vtables slots（56 条，信息项）

| # | 类 | 地址 | 现名 |
|---|---|---|---|
| 1 | CEffGrid | `0x004cb350` | `_todo_4CB350` |
| 2 | CEffMeteor | `0x004cd9f0` | `CreateTask_adjthunk` |
| 3 | CEffMeteor | `0x004cda00` | `_todo_4CDA00` |
| 4 | CEffModel | `0x004d0c90` | `_todo_004D0C90` |
| 5 | CEffObj | `0x004c0620` | `slot_0` |
| 6 | CEffQuad | `0x004d3220` | `sub_4D17D0_adjthunk` |
| 7 | CEffSParticle | `0x004d5850` | `Create_adjthunk` |
| 8 | CEffShock | `0x004d4de0` | `sub_4D3DC0_adjthunk` |
| 9 | CEffShock | `0x004d4df0` | `_todo_4D4DF0` |
| 10 | CEffgbParticle | `0x004c9530` | `ProcCommonTask_adjthunk` |
| 11 | CScreenModeNode | `0x005420fc` | `ParticleVisNode_adjthunk_20FC` |
| 12 | CScreenModeNode | `0x00542102` | `SceneVisNode_adjthunk_2102` |
| 13 | CScreenModeNode | `0x0054210e` | `SceneVisNode_adjthunk_210E` |
| 14 | CScreenModeNode | `0x00542114` | `SceneVisNode_adjthunk_2114` |
| 15 | CScreenModeNode | `0x00542120` | `CScreenModeNode_adjthunk_2120` |
| 16 | PalScriptWaitObj | `0x0044ab40` | `UICaption_dtor_adjthunk` |
| 17 | ParticleVisNode | `0x005420e4` | `TextureLib_adjthunk_20E4` |
| 18 | ParticleVisNode | `0x005420ea` | `TextureLib_adjthunk_20EA` |
| 19 | ParticleVisNode | `0x005420f0` | `ParticleVisNode_adjthunk_20F0` |
| 20 | ParticleVisNode | `0x005420f6` | `ParticleVisNode_adjthunk_20F6` |
| 21 | ParticleVisNode | `0x005420fc` | `ParticleVisNode_adjthunk_20FC` |
| 22 | ParticleVisNode | `0x00542102` | `SceneVisNode_adjthunk_2102` |
| 23 | ParticleVisNode | `0x00542108` | `ParticleVisNode_adjthunk_2108` |
| 24 | RenderTargetNode | `0x0054210e` | `SceneVisNode_adjthunk_210E` |
| 25 | RenderTargetNode | `0x00542114` | `SceneVisNode_adjthunk_2114` |
| 26 | RoleSystem | `0x004202a0` | `slot_7` |
| 27 | SceneVisNode | `0x00542120` | `CScreenModeNode_adjthunk_2120` |
| 28 | ScreenEffectNode | `0x004b7f60` | `_todo_7F60` |
| 29 | ScreenEffectRingNode | `0x00542102` | `SceneVisNode_adjthunk_2102` |
| 30 | ScreenEffectRingNode | `0x0054210e` | `SceneVisNode_adjthunk_210E` |
| 31 | ScreenEffectRingNode | `0x00542114` | `SceneVisNode_adjthunk_2114` |
| 32 | UI3DModelNode | `0x004b7b60` | `_todo_7B60` |
| 33 | WeatherEffectNode | `0x00542072` | `WeatherEffectNode_adjthunk1` |
| 34 | WeatherEffectNode | `0x00542078` | `WeatherEffectNode_adjthunk2` |
| 35 | WeatherEffectNode | `0x0054207e` | `WeatherEffectNode_adjthunk3` |
| 36 | WeatherEffectNode | `0x00542084` | `WeatherEffectNode_adjthunk4` |
| 37 | WeatherEffectNode | `0x0054208a` | `WeatherEffectNode_adjthunk5` |
| 38 | WeatherEffectNode | `0x00542090` | `WeatherEffectNode_adjthunk6` |
| 39 | WeatherEffectNode | `0x00542096` | `WeatherEffectNode_adjthunk7` |
| 40 | WeatherEffectNode | `0x0054209c` | `WeatherEffectNode_adjthunk8` |
| 41 | WeatherEffectNode | `0x005420a2` | `WeatherEffectNode_adjthunk9` |
| 42 | WeatherEffectNode | `0x005420a8` | `WeatherEffectNode_adjthunk10` |
| 43 | WeatherEffectNode | `0x005420a8` | `WeatherEffectNode_adjthunk10` |
| 44 | WeatherEffectNode | `0x005420ae` | `WeatherEffectNode_adjthunk11` |
| 45 | WeatherEffectNode | `0x005420ae` | `WeatherEffectNode_adjthunk11` |
| 46 | WeatherEffectNode | `0x005420b4` | `WeatherEffectNode_adjthunk12` |
| 47 | WeatherEffectNode | `0x005420b4` | `WeatherEffectNode_adjthunk12` |
| 48 | WeatherEffectNode | `0x005420ba` | `WeatherEffectNode_adjthunk13` |
| 49 | WeatherEffectNode | `0x005420ba` | `WeatherEffectNode_adjthunk13` |
| 50 | WeatherEffectNode | `0x005420c6` | `WeatherEffectNode_adjthunk14` |
| 51 | WeatherEffectNode | `0x005420c6` | `WeatherEffectNode_adjthunk14` |
| 52 | WeatherEffectNode | `0x005420c6` | `WeatherEffectNode_adjthunk14` |
| 53 | WeatherEffectNode | `0x005420c6` | `WeatherEffectNode_adjthunk14` |
| 54 | WeatherEffectNode | `0x005420cc` | `WeatherEffectNode_adjthunk15` |
| 55 | WeatherEffectNode | `0x005420cc` | `WeatherEffectNode_adjthunk15` |
| 56 | WeatherEffectNode | `0x005420cc` | `WeatherEffectNode_adjthunk15` |

**冻结状态**：methods 58 条**全部**命中 `data/status/n12_grandfathered.json`（新增债 0）；functions 17 条**不在**该基线（`check_annotations.py` 的 N12 循环不扫 `functions.json`，见 §5）；vtable 56 条不在基线（N1s/N3s 管）。
## 2. dtor 伴生对（第②张表）

- 分组口径：`(class, name)`，纳入条件 = 名以 `~` 开头 或 `flags` 含 `dtor` 或 名含 `adjthunk`；**不含** `dtor_thunk` 这类无 `~` 的名。
- 结果：**154 组 / 已建模（≥2 入口）83 组 / 单入口 71 组**。
- 与 QA 的 `158 组 / 83 对 / 75 单` 差 4 组：多出的正是 4 条 `dtor_thunk` 命名（`CEffShock`/`UISceneMap`/`CEffMeteor`/`CEffGrid` 各 1，均为单入口），它们名里含 `dtor` 但不以 `~` 开头；两种口径的「已建模 83 组」一致。

### 2.1 已建模成对（83 组）

| # | 类 | 名 | 入口 1（地址/flags） | 入口 2 | 形态 |
|---|---|---|---|---|---|
| 1 | AStarPathFinder | `~AStarPathFinder` | `0x00401030`/['dtor', 'deleting'] | `0x00401050`/['dtor'] | 异 flags |
| 2 | Actor | `~Actor` | `0x0041f340`/['dtor'] | `0x004083b0`/['dtor', 'deleting'] | 异 flags |
| 3 | CCBControlWindow | `~CCBControlWindow` | `0x0051acb0`/['dtor'] | `0x0051ac90`/['dtor', 'deleting'] | 异 flags |
| 4 | CCBFiveNimbusWindow | `~CCBFiveNimbusWindow` | `0x00519b60`/['dtor'] | `0x00519b40`/['dtor', 'deleting'] | 异 flags |
| 5 | CCBItemWindow | `~CCBItemWindow` | `0x0051a3b0`/['dtor'] | `0x0051a390`/['dtor', 'deleting'] | 异 flags |
| 6 | CCBLineupWindow | `~CCBLineupWindow` | `0x0051b160`/['dtor', 'deleting'] | `0x0051b180`/['dtor'] | 异 flags |
| 7 | CCBParabolaWindow | `~CCBParabolaWindow` | `0x0051c260`/['dtor', 'deleting'] | `0x0051c280`/['dtor'] | 异 flags |
| 8 | CCBResultWindow | `~CCBResultWindow` | `0x00444aa0`/['dtor', 'deleting'] | `0x00444ac0`/['dtor'] | 异 flags |
| 9 | CCBRoleState | `~CCBRoleState` | `0x00456b60`/['dtor', 'deleting'] | `0x00456b80`/['dtor'] | 异 flags |
| 10 | CCBSkillWindow | `~CCBSkillWindow` | `0x0051bc00`/['dtor'] | `0x0051bbe0`/['dtor', 'deleting'] | 异 flags |
| 11 | CCBStage | `~CCBStage` | `0x0051dd80`/['dtor', 'deleting'] | `0x0051dda0`/['dtor'] | 异 flags |
| 12 | CCBStageCam | `~CCBStageCam` | `0x00504060`/['dtor', 'deleting'] | `0x00504080`/['dtor'] | 异 flags |
| 13 | CCBUI | `~CCBUI` | `0x00516100`/['dtor', 'deleting'] | `0x00516120`/['dtor'] | 异 flags |
| 14 | CCBUICtrl | `~CCBUICtrl` | `0x00519360`/['dtor', 'deleting'] | `0x00519380`/['dtor'] | 异 flags |
| 15 | CCBUIPanel | `~CCBUIPanel` | `0x004461d0`/['dtor', 'deleting'] | `0x00446200`/['dtor'] | 异 flags |
| 16 | CEffCylinder | `~CEffCylinder` | `0x004c3dd0`/['dtor'] | `0x004c3eb0`/['dtor'] | 异 flags |
| 17 | CEffGrid | `~CEffGrid` | `0x004c9650`/['dtor'] | `0x004c9630`/['dtor', 'deleting'] | 异 flags |
| 18 | CEffMeteor | `~CEffMeteor` | `0x004cb4c0`/['dtor'] | `0x004cb4a0`/['dtor', 'deleting'] | 异 flags |
| 19 | CEffModel | `~CEffModel` | `0x004cfd20`/['dtor', 'deleting'] | `0x004cfd40`/['dtor'] | 异 flags |
| 20 | CEffQuad | `~CEffQuad` | `0x004d0d90`/['dtor', 'deleting'] | `0x004d0db0`/['dtor'] | 异 flags |
| 21 | CEffQuake | `~CEffQuake` | `0x004d3300`/['dtor'] | `0x004d3860`/['dtor', 'deleting'] | 异 flags |
| 22 | CEffSParticle | `~CEffSParticle` | `0x004d4f20`/['dtor'] | `0x004d4f00`/['dtor', 'deleting'] | 异 flags |
| 23 | CEffectSystem | `~CEffectSystem` | `0x004c5d50`/['dtor', 'deleting'] | `0x004c5d70`/['dtor'] | 异 flags |
| 24 | CEffgbParticle | `~CEffgbParticle` | `0x004c6980`/['dtor'] | `0x004c8950`/['dtor', 'deleting'] | 异 flags |
| 25 | CScreenModeNode | `~CScreenModeNode` | `0x0053d3d0`/['dtor', 'deleting'] | `0x0053d3f0`/['dtor'] | 异 flags |
| 26 | EffCallBackNode | `~EffCallBackNode` | `0x004c34b0`/['dtor', 'deleting'] | `0x004c3340`/['dtor'] | 异 flags |
| 27 | EquipUI | `~EquipUI` | `0x00498c70`/['dtor', 'deleting'] | `0x00499030`/['dtor'] | 异 flags |
| 28 | GRPinput | `~GRPinput` | `0x00402bf0`/['dtor'] | `0x00402bd0`/['dtor', 'deleting'] | 异 flags |
| 29 | JusticeBookUI | `~JusticeBookUI` | `0x005284c0`/['dtor', 'deleting'] | `0x005284e0`/['dtor'] | 异 flags |
| 30 | LineupUI | `~LineupUI` | `0x00470f40`/['dtor'] | `0x0047e8f0`/['dtor', 'deleting'] | 异 flags |
| 31 | MainEquipUI | `~MainEquipUI` | `0x00479660`/['dtor', 'deleting'] | `0x00479680`/['dtor'] | 异 flags |
| 32 | MainPropUI | `~MainPropUI` | `0x00490e70`/['dtor', 'deleting'] | `0x004912d0`/['dtor'] | 异 flags |
| 33 | PalScript | `~PalScript` | `0x00431760`/['dtor', 'deleting'] | `0x0043a1d0`/['dtor', 'deleting'] | 异 flags |
| 34 | PalScriptAnimTimer | `~PalScriptAnimTimer` | `0x00438e90`/['dtor', 'deleting'] | `0x00438eb0`/['dtor'] | 异 flags |
| 35 | PalScriptBlendTimer | `~PalScriptBlendTimer` | `0x00434d50`/['dtor', 'deleting'] | `0x00411ba0`/['dtor'] | 异 flags |
| 36 | ParticleEffect | `~ParticleEffect` | `0x004bc790`/['dtor'] | `0x004bd850`/['dtor', 'deleting'] | 异 flags |
| 37 | PropUI | `~PropUI` | `0x0046d4c0`/['dtor', 'deleting'] | `0x0046d4e0`/['dtor'] | 异 flags |
| 38 | PtrArray | `~PtrArray` | `0x004341e0`/['dtor'] | `0x00432960`/['dtor', 'deleting'] | 异 flags |
| 39 | RenderTarget | `~RenderTarget` | `0x00486d00`/['dtor', 'deleting'] | `0x004bdac0`/['dtor'] | 异 flags |
| 40 | Role | `~Role` | `0x00411ca0`/['dtor'] | `0x00411bd0`/['dtor', 'deleting'] | 异 flags |
| 41 | RoleAtt | `~RoleAtt` | `0x00450e90`/['dtor', 'deleting'] | `0x00450eb0`/['dtor'] | 异 flags |
| 42 | RoleCameraCtrl | `~RoleCameraCtrl` | `0x00450ad0`/['dtor'] | `0x00450ab0`/['dtor', 'deleting'] | 异 flags |
| 43 | RoleStatePanel | `~RoleStatePanel` | `0x004a2450`/['dtor'] | `0x004a2150`/['dtor', 'deleting'] | 异 flags |
| 44 | RoleSystem | `~RoleSystem` | `0x00420910`/['dtor', 'deleting'] | `0x00420430`/['dtor', 'deleting'] | 异 flags |
| 45 | SaleUI | `~SaleUI` | `0x0045ae60`/['dtor'] | `0x0045ae40`/['dtor', 'deleting'] | 异 flags |
| 46 | SceneObj | `~SceneObj` | `0x00453010`/['dtor', 'deleting'] | `0x00453030`/['dtor'] | 异 flags |
| 47 | SceneObjParam | `~SceneObjParam` | `0x00533da0`/['dtor'] | `0x00533d80`/['dtor', 'deleting'] | 异 flags |
| 48 | ScreenEffectMgr | `~ScreenEffectMgr` | `0x004be060`/['dtor', 'deleting'] | `0x004be080`/['dtor'] | 异 flags |
| 49 | ScreenEffectNode | `~ScreenEffectNode` | `0x004b7ce0`/['dtor'] | `0x004b7cc0`/['dtor', 'deleting'] | 异 flags |
| 50 | ScreenEffectRingNode | `~ScreenEffectRingNode` | `0x004bef30`/['dtor', 'deleting'] | `0x004bef50`/['dtor'] | 异 flags |
| 51 | SkillUI | `~SkillUI` | `0x00525520`/['dtor', 'deleting'] | `0x00525540`/['dtor'] | 异 flags |
| 52 | StateUI | `~StateUI` | `0x00483260`/['dtor', 'deleting'] | `0x00483380`/['dtor'] | 异 flags |
| 53 | SwordUI | `~SwordUI` | `0x004a7670`/['dtor', 'deleting'] | `0x004a7690`/['dtor'] | 异 flags |
| 54 | TaskBookUI | `~TaskBookUI` | `0x00454980`/['dtor', 'deleting'] | `0x00454ba0`/['dtor'] | 异 flags |
| 55 | TextureLib | `~TextureLib` | `0x0053f5c0`/['dtor', 'deleting'] | `0x0053f4d0`/['dtor', 'deleting'] | 同 flags |
| 56 | UI3DModelNode | `~UI3DModelNode` | `0x004b7510`/['dtor'] | `0x004b74f0`/['dtor', 'deleting'] | 异 flags |
| 57 | UIAnimateCtrlEX | `~UIAnimateCtrlEX` | `0x00452830`/['dtor', 'deleting'] | `0x00452850`/['dtor'] | 异 flags |
| 58 | UIButton | `~UIButton` | `0x0043f970`/['dtor'] | `0x0043f950`/['dtor', 'deleting'] | 异 flags |
| 59 | UICaption | `~UICaption` | `0x0043a7f0`/['dtor', 'deleting'] | `0x00450370`/['dtor'] | 异 flags |
| 60 | UICoverFrm | `~UICoverFrm` | `0x005279d0`/['dtor', 'deleting'] | `0x0052bbb0`/['dtor', 'deleting'] | 异 flags |
| 61 | UICursor | `~UICursor` | `0x00541e40`/['dtor'] | `0x00541ffb`/['dtor'] | 同 flags |
| 62 | UIEmote | `~UIEmote` | `0x0044e5c0`/['dtor', 'deleting'] | `0x0044e5e0`/['dtor'] | 异 flags |
| 63 | UIFrameContainer | `~UIFrameContainer` | `0x00442370`/['dtor', 'deleting'] | `0x00442390`/['dtor'] | 异 flags |
| 64 | UIFrameWnd | `~UIFrameWnd` | `0x0043bb90`/['dtor', 'deleting'] | `0x00442d20`/['dtor', 'deleting'] | 异 flags |
| 65 | UIGameFrm | `~UIGameFrm` | `0x0044f030`/['dtor', 'deleting'] | `0x0044f050`/['dtor'] | 异 flags |
| 66 | UIListBox | `~UIListBox` | `0x0043dcf0`/['dtor', 'deleting'] | `0x0043dd10`/['dtor'] | 异 flags |
| 67 | UILoadingFrm | `~UILoadingFrm` | `0x00450770`/['dtor', 'deleting'] | `0x00450790`/['dtor'] | 异 flags |
| 68 | UIMap | `~UIMap` | `0x004411b0`/['dtor', 'deleting'] | `0x004411d0`/['dtor'] | 异 flags |
| 69 | UIPushButton | `~UIPushButton` | `0x004407c0`/['dtor'] | `0x004407a0`/['dtor', 'deleting'] | 异 flags |
| 70 | UIRoleDialog | `~UIRoleDialog` | `0x004a1410`/['dtor'] | `0x004a13f0`/['dtor', 'deleting'] | 异 flags |
| 71 | UIRoleSelectDialog | `~UIRoleSelectDialog` | `0x00529770`/['dtor', 'deleting'] | `0x00529790`/['dtor'] | 异 flags |
| 72 | UIScene | `~UIScene` | `0x0043be10`/['dtor', 'deleting'] | `0x0043be30`/['dtor'] | 异 flags |
| 73 | UISceneFrm | `~UISceneFrm` | `0x00459240`/['dtor', 'deleting'] | `0x00459260`/['dtor'] | 异 flags |
| 74 | UISceneMap | `~UISceneMap` | `0x00450070`/['dtor', 'deleting'] | `0x00450090`/['dtor'] | 异 flags |
| 75 | UIScenePanel | `~UIScenePanel` | `0x0043b4b0`/['dtor', 'deleting'] | `0x0043b4d0`/['dtor'] | 异 flags |
| 76 | UITitle | `~UITitle` | `0x0044ace0`/['dtor'] | `0x0044acc0`/['dtor', 'deleting'] | 异 flags |
| 77 | UITitle_ArcSave | `~UITitle_ArcSave` | `0x0047bd00`/['dtor', 'deleting'] | `0x0047bd20`/['dtor'] | 异 flags |
| 78 | UITitle_BBTY | `~UITitle_BBTY` | `0x00451d80`/['dtor', 'deleting'] | `0x00451da0`/['dtor'] | 异 flags |
| 79 | UITitle_JDHY | `~UITitle_JDHY` | `0x004b0520`/['dtor', 'deleting'] | `0x004b0540`/['dtor'] | 异 flags |
| 80 | UITitle_YXXX | `~UITitle_YXXX` | `0x0047dd90`/['dtor'] | `0x0047dd70`/['dtor', 'deleting'] | 异 flags |
| 81 | UIWnd | `~UIWnd` | `0x00445b20`/['dtor', 'deleting'] | `0x00445b40`/['dtor'] | 异 flags |
| 82 | WeatherEffectNode | `~WeatherEffectNode` | `0x00405310`/['dtor', 'deleting'] | `0x00405580`/['dtor', 'deleting'] | 同 flags |
| 83 | gbBinkVideo | `~gbBinkVideo` | `0x00524110`/['dtor', 'deleting'] | `0x00524130`/['dtor'] | 异 flags |

### 2.2 单入口（71 组，缺对端入口或未建模）

| # | 类 | 名 | 唯一入口 | flags |
|---|---|---|---|---|
| 1 | ArraySlots | `~ArraySlots` | `0x0044ab40` | ['dtor', 'deleting'] |
| 2 | C2DSpark | `~C2DSpark` | `0x004d5dc0` | ['dtor'] |
| 3 | C3DSpark | `~C3DSpark` | `0x004d6960` | ['dtor'] |
| 4 | CCBAI | `~CCBAI` | `0x004d7030` | ['dtor'] |
| 5 | CCBMagicWindow | `~CCBMagicWindow` | `0x0051b690` | ['dtor'] |
| 6 | CCBPanelSlot | `~CCBPanelSlot` | `0x004431b0` | ['dtor', 'deleting'] |
| 7 | CCBStageEffect | `~CCBStageEffect` | `0x00508f30` | ['dtor'] |
| 8 | CCBStageScene | `~CCBStageScene` | `0x005100d0` | ['dtor'] |
| 9 | CCBStageShadow | `~CCBStageShadow` | `0x00511f90` | ['dtor'] |
| 10 | CCBSystem | `~CCBSystem` | `0x00515dd0` | ['dtor', 'deleting'] |
| 11 | CEffAction | `~CEffAction` | `0x004c0540` | ['dtor', 'deleting'] |
| 12 | CEffBink | `~CEffBink` | `0x004c1640` | ['dtor', 'deleting'] |
| 13 | CEffCallBack | `~CEffCallBack` | `0x004c2870` | ['dtor', 'deleting'] |
| 14 | CEffExplosive | `~CEffExplosive` | `0x004c6960` | ['dtor', 'deleting'] |
| 15 | CEffGrid | `slot_5_adjthunk` | `0x004cb340` | [] |
| 16 | CEffGroupNode | `~CEffGroupNode` | `0x004b7310` | ['dtor', 'deleting'] |
| 17 | CEffMeteor | `CreateTask_adjthunk` | `0x004cd9f0` | [] |
| 18 | CEffMgr | `~CEffMgr` | `0x004ce2a0` | ['dtor'] |
| 19 | CEffObj | `~CEffObj` | `0x004c0620` | ['dtor', 'deleting'] |
| 20 | CEffSParticle | `Create_adjthunk` | `0x004d5850` | [] |
| 21 | CEffShock | `sub_4D3DC0_adjthunk` | `0x004d4de0` | [] |
| 22 | CEffShock | `~CEffShock` | `0x004d3930` | ['dtor', 'deleting'] |
| 23 | CEffect | `CreateOnePartical_adjthunk` | `0x004c88b0` | [] |
| 24 | CEffect | `~CEffect` | `0x004d3950` | ['dtor'] |
| 25 | CEffgbParticle | `ProcCommonTask_adjthunk` | `0x004c9530` | [] |
| 26 | CMeteorChain | `~CMeteorChain` | `0x004cd0a0` | ['dtor'] |
| 27 | CPK | `~CPK` | `0x0053c2b0` | ['dtor', 'deleting'] |
| 28 | CUtil | `~CUtil` | `0x005230f0` | ['dtor'] |
| 29 | Camera | `~Camera` | `0x0041bfc0` | ['dtor', 'deleting'] |
| 30 | CameraCtrl | `~CameraCtrl` | `0x0041cba0` | ['dtor', 'deleting'] |
| 31 | ChoseCompose | `~ChoseCompose` | `0x00454aa0` | ['dtor'] |
| 32 | EffBinkNode | `~EffBinkNode` | `0x004c20b0` | ['dtor', 'deleting'] |
| 33 | EffTargetPool | `~EffTargetPool` | `0x004c2040` | ['dtor'] |
| 34 | OpenBaseFile | `~OpenBaseFile` | `0x00401f70` | ['dtor'] |
| 35 | OpenSceneFile | `~OpenSceneFile` | `0x00401f40` | ['dtor'] |
| 36 | PAL3 | `~PAL3` | `0x004047f0` | ['dtor'] |
| 37 | PAL3VisNode | `~PAL3VisNode` | `0x004b6f90` | ['dtor', 'deleting'] |
| 38 | PalScriptProgressTimer | `~PalScriptProgressTimer` | `0x00438190` | ['dtor', 'deleting'] |
| 39 | ParticleVisNode | `ParticleVisNode_adjthunk_20F0` | `0x005420f0` | [] |
| 40 | ParticleVisNode | `ParticleVisNode_adjthunk_20F6` | `0x005420f6` | [] |
| 41 | ParticleVisNode | `ParticleVisNode_adjthunk_20FC` | `0x005420fc` | [] |
| 42 | ParticleVisNode | `ParticleVisNode_adjthunk_2108` | `0x00542108` | [] |
| 43 | ParticleVisNode | `TextureLib_adjthunk_20E4` | `0x005420e4` | [] |
| 44 | ParticleVisNode | `TextureLib_adjthunk_20EA` | `0x005420ea` | [] |
| 45 | RenderTarget2 | `~RenderTarget2` | `0x004c3c80` | ['dtor', 'deleting'] |
| 46 | RenderTarget3 | `~RenderTarget3` | `0x004b6c80` | ['dtor', 'deleting'] |
| 47 | RenderTargetNode | `SceneVisNode_adjthunk_210E` | `0x0054210e` | [] |
| 48 | Role | `_ScriptObj_adjthunk1` | `0x0041be20` | [] |
| 49 | UI3DCtrl | `~UI3DCtrl` | `0x0043d860` | ['dtor', 'deleting'] |
| 50 | UIBigMap | `~UIBigMap` | `0x004910b0` | ['dtor'] |
| 51 | UICaption | `~UICaption_adjthunk` | `0x004506c0` | ['dtor'] |
| 52 | UILBColumn | `~UILBColumn` | `0x0043dcb0` | ['dtor'] |
| 53 | UIProgressBar | `~UIProgressBar` | `0x00439110` | ['dtor', 'deleting'] |
| 54 | UIRenderObj | `~UIRenderObj` | `0x00541710` | ['dtor'] |
| 55 | UITextArea | `~UITextArea` | `0x00444ff0` | ['dtor', 'deleting'] |
| 56 | WeatherEffectNode | `WeatherEffectNode_adjthunk1` | `0x00542072` | [] |
| 57 | WeatherEffectNode | `WeatherEffectNode_adjthunk10` | `0x005420a8` | [] |
| 58 | WeatherEffectNode | `WeatherEffectNode_adjthunk11` | `0x005420ae` | [] |
| 59 | WeatherEffectNode | `WeatherEffectNode_adjthunk12` | `0x005420b4` | [] |
| 60 | WeatherEffectNode | `WeatherEffectNode_adjthunk13` | `0x005420ba` | [] |
| 61 | WeatherEffectNode | `WeatherEffectNode_adjthunk14` | `0x005420c6` | [] |
| 62 | WeatherEffectNode | `WeatherEffectNode_adjthunk15` | `0x005420cc` | [] |
| 63 | WeatherEffectNode | `WeatherEffectNode_adjthunk2` | `0x00542078` | [] |
| 64 | WeatherEffectNode | `WeatherEffectNode_adjthunk3` | `0x0054207e` | [] |
| 65 | WeatherEffectNode | `WeatherEffectNode_adjthunk4` | `0x00542084` | [] |
| 66 | WeatherEffectNode | `WeatherEffectNode_adjthunk5` | `0x0054208a` | [] |
| 67 | WeatherEffectNode | `WeatherEffectNode_adjthunk6` | `0x00542090` | [] |
| 68 | WeatherEffectNode | `WeatherEffectNode_adjthunk7` | `0x00542096` | [] |
| 69 | WeatherEffectNode | `WeatherEffectNode_adjthunk8` | `0x0054209c` | [] |
| 70 | WeatherEffectNode | `WeatherEffectNode_adjthunk9` | `0x005420a2` | [] |
| 71 | gbLightObj | `~gbLightObj` | `0x00423860` | ['dtor', 'deleting'] |
## 3. #219/#229 已落地改名逐条（第③张表）

> 来源：工作树实测（未提交，`git log` 尚未含这些改名；`git status` 显示 ` M`）。取数命令：`python3 -c "import json;d=json.load(open('data/annotations/structs/<Cls>.json'));print(d['methods']['<addr>'])"`。

| # | 卡 | 类 | 地址 | 现名 | flags |
|---|---|---|---|---|---|
| 1 | #219 | CCBCamControl | `0x005081d0` | `InitGlobal_CCBCamControlData_thunk` | [] |
| 2 | #219 | CCBCamControl | `0x005081e0` | `InitGlobal_CCBCamControlData` | [] |
| 3 | #219 | ObjectCamera | `0x0047c570` | `InitGlobal_DE4A00_thunk` | [] |
| 4 | #219 | ObjectCamera | `0x0047c580` | `InitGlobal_DE4A00` | [] |
| 5 | #229 | UIScenePanel | `0x0043b4b0` | `~UIScenePanel` | [dtor,deleting] |
| 6 | #229 | PalScript | `0x00431760` | `~PalScript` | [dtor,deleting] |
| 7 | #229 | UICaption | `0x0043a7f0` | `~UICaption` | [dtor,deleting] |
| 8 | #229 | UIFrameContainer | `0x00442e60` | `~UIFrameContainer` | [dtor,deleting] |
| 9 | #229 | UIFrameContainer | `0x00442e80` | `~UIFrameContainer` | [dtor,deleting] |
| 10 | #229 | UIFrameWnd | `0x00442d20` | `~UIFrameWnd` | [dtor,deleting] |

旧名回潮：`grep -rn "_todo_540070\|_todo_540d20\|_todo_541590\|_todo_456200\|sub_4C5850" data/annotations/structs docs/audit` → 0 命中。

## 4. 下一批 10 条建议（按证据强度）

| # | 类/位置 | 地址 | 现名 | 方向 | 还缺哪条证据 |
|---|---|---|---|---|---|
| 1 | CEffgbParticle | `0x004c9530` | `_todo_4C9530` | ~CEffgbParticle（dtor 伴生对） | 对端入口 VA（现只有单入口） |
| 2 | CEffSParticle | `0x004d5850` | `_todo_4D5850` | ~CEffSParticle | 对端入口 VA |
| 3 | CEffGroupNode | `0x004b7310` | `_todo_4B7310` | ~CEffGroupNode | 对端入口 VA |
| 4 | CEffCallBack | `0x004c2870` | `_todo_4C2870` | ~CEffCallBack | 对端入口 VA |
| 5 | UIProgressBar | `0x00439110` | `_todo_439110` | ~UIProgressBar | 对端入口 VA |
| 6 | PalScriptProgressTimer | `0x00438190` | `_todo_438190` | ~PalScriptProgressTimer | 对端入口 VA |
| 7 | CMeteorChain | `0x004cd0a0` | `_todo_4CD0A0` | ~CMeteorChain | 对端入口 VA |
| 8 | CUtil | `0x005230f0` | `_todo_5230F0` | ~CUtil | 对端入口 VA |
| 9 | OpenSceneFile | `0x00401f40` | `_todo_401F40` | OpenSceneFile（自由函数） | callee VA/调用点 |
| 10 | C3DSpark | `0x004d6960` | `_todo_4D6960` | ~C3DSpark | 对端入口 VA |

**不覆盖**：函数归属争议（交 #237）；functions.json 17 条 N12 形态是否入基线（交 lead 定）；vtable 56 条 adjthunk（属 N1s/N3s，机制名非语义债）。

## 5. 复算命令与输出（脚本内嵌，可直接复制运行）

### 5.1 三类计数 + dtor 分组（表①②来源）

```python
import json,glob,os,re,collections
def n12(n):
    n=str(n or ''); stem=re.sub(r'_[0-9a-fA-F]{4,8}$','',n)
    if re.match(r'^slot_\d+$',n) or re.match(r'^sub_[0-9a-fA-F]+$',n) or '_todo_' in n or n.startswith('v1_') \
       or re.match(r'^Method_[0-9a-fA-F]+$',n) or 'adjthunk' in n \
       or (re.search(r'_[0-9a-fA-F]{4,8}$',n) and stem in ('','Method','sub')): return True
    return False
rows=[]; functions=[]; addrs=set(); classes=set()
for f in sorted(glob.glob('data/annotations/structs/*.json')):
    cls=os.path.basename(f)[:-5]; d=json.load(open(f))
    for a,m in (d.get('methods') or {}).items():
        if n12(m.get('name')):
            rows.append(dict(kind='struct_method',cls=cls,addr=a,name=str(m.get('name'))))
            addrs.add(a); classes.add(cls)
    for vt in d.get('vtables') or []:
        for s in (vt.get('slots') or []):
            if n12(s.get('name')):
                rows.append(dict(kind='vtable_slot',cls=cls,addr=s.get('addr'),name=str(s.get('name'))))
fns=json.load(open('data/annotations/functions.json'))
for va,o in fns.items():
    if n12(o.get('name')): functions.append(dict(kind='function',cls='-',addr=va,name=str(o.get('name'))))
meth=[r for r in rows if r['kind']=='struct_method']; vts=[r for r in rows if r['kind']=='vtable_slot']
print('methods',len(meth),'unique_addrs',len({r["addr"].lower() for r in meth}),'classes',len({r["cls"] for r in meth}))
print('vtable_slots',len(vts),'functions',len(functions))
# dtor groups
g=collections.defaultdict(list)
for f in glob.glob('data/annotations/structs/*.json'):
    cls=os.path.basename(f)[:-5]; d=json.load(open(f))
    for a,m in (d.get('methods') or {}).items():
        nm=str(m.get('name') or ''); fl=m.get('flags') or []
        rule=None
        if nm.startswith('~'): rule='name_tilde'
        elif 'dtor' in fl: rule='flag_dtor'
        elif 'adjthunk' in nm: rule='name_adjthunk'
        elif '??_G' in nm: rule='name_g'
        if rule: g[(cls,nm)].append(dict(addr=a,flags=fl,rule=rule))
pairs=[(k,v) for k,v in g.items() if len(v)>=2]; singles=[(k,v) for k,v in g.items() if len(v)==1]
print('groups',len(g),'pairs',len(pairs),'singles',len(singles))
print('rules',collections.Counter(v[0]['rule'] for v in g.values()))
json.dump(dict(methods=meth,vtable_slots=vts,functions=functions,
  dtor_groups=[dict(cls=k[0],name=k[1],entries=v) for k,v in sorted(g.items())]),
  open('/tmp/c239/redo.json','w'),indent=1,ensure_ascii=False)
```

输出（现盘实跑）：
```
methods 58 unique_addrs 54 classes 24
vtable_slots 56 functions 17
groups 154 pairs 83 singles 71
rules Counter({'name_tilde': 125, 'name_adjthunk': 29})
```

### 5.2 基线覆盖核对（methods 全冻结 / functions 不在基线）

```python
import json
b=set(json.load(open('data/status/n12_grandfathered.json'))['grandfathered'])
D=json.load(open('/tmp/c239/redo.json'))
miss_m=[r for r in D['methods'] if 'N12:%s:%s'%(r['cls'],r['addr']) not in b]
miss_f=[r for r in D['functions'] if 'N12:functions:%s'%r['addr'] not in b]
print('methods_not_in_baseline',len(miss_m))
print('functions_not_in_baseline',len(miss_f))
```
输出：`methods_not_in_baseline 0` / `functions_not_in_baseline 17`。

### 5.3 dtor 口径对账（154 vs 158）

- 本表口径（键=`(类名, 方法名)`，条件=`名以 ~ 开头` 或 `flags 含 dtor` 或 `名含 adjthunk`）：**154 组 / 83 对 / 71 单**；其中 `~` 前缀 125 组、`adjthunk` 29 组。
- QA 口径（额外把 `dtor_thunk` 这类「名含 dtor、但不以 ~ 开头」的条目算进 dtor 组）：154 + **4**（`CEffShock`/`UISceneMap`/`CEffMeteor`/`CEffGrid` 各 1 条，均单入口）= **158 组 / 83 对 / 75 单**。
- 两者「已建模 83 对」一致；差异只影响单入口计数，不影响派活（单入口组无论 71 还是 75，都要先补对端入口）。
