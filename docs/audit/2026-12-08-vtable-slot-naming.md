# vtable 无名槽全量定名：218 槽 / 76 类

> 任务 #584（只读）。对象是 `asm/pal3/ida_structs.json` 里 name 为空的 vtable 槽：134 张表共 921 槽，其中 **218 槽无名、分布 76 类**（与卡面 218/76 一致）。产物 `data/status/vtable_slot_naming.json` 逐槽给映射与证据；本文给分级标准、统计、抽样与定不了名的清单。

## 1. 分级标准

| 级 | 判定 | 用什么当语义名 |
|---|---|---|
| A | 槽地址在**本类或祖先**的 `methods[addr].name` 有名字 | 该方法名；`source_class` 记录本类/祖先，`basis` 记 same_class/ancestor |
| B | 槽地址只在**异族类**的 `methods[addr]` 有名字（同址共享/ICF/thunk） | 仅作跨族候选名，`basis=cross_family_shared_addr`，不主张归属 |
| C | 槽地址在所有类的 `methods` 都没有名字 | 不给名；`missing` 按机器码形态分类（见 §6），不再把 CRT 错误桩叫 purecall |

证据字段：`vtable_addr`、`slot`、`slot_addr`、`source_class`、`alternatives`（同址全部方法名）、`instruction`（`_disasm_cache.txt` 首条指令，218/218 已填）、`evidence`（类.方法[地址].name + 表/槽；C 行含机器码原文）。

## 2. 总量与分级

| 项 | 数值 |
|---|---:|
| 表数 | 134 |
| 槽总数 | 921 |
| 无名槽 | 218 |
| 类数 | 76 |
| A | 123 |
| B | 74 |
| C | 21 |

C 级缺口：`crt_error_stub` 11、`iat_import_jump` 9、`this_adjust_entry` 1。

口径说明：134 表含 `gbLightObj.vtables[0].addr="external"`（6 槽，非 PE 地址；其中 1 个无名槽按槽值判为 B）。

## 3. 76 类聚簇统计

| 类 | A | B | C | 合计 |
|---|---:|---:|---:|---:|
| PAL3VisNode | 0 | 4 | 7 | 11 |
| Role | 6 | 0 | 2 | 8 |
| ScreenEffectNode | 0 | 5 | 2 | 7 |
| UI3DModelNode | 0 | 5 | 2 | 7 |
| RenderTargetNode | 0 | 4 | 1 | 5 |
| SceneObj | 5 | 0 | 0 | 5 |
| SceneVisNode | 0 | 3 | 2 | 5 |
| ScriptObj | 0 | 4 | 1 | 5 |
| UIEmote | 0 | 5 | 0 | 5 |
| UIFrameWnd | 5 | 0 | 0 | 5 |
| UIScene | 5 | 0 | 0 | 5 |
| scScriptInstance | 0 | 5 | 0 | 5 |
| UI3DCtrl | 4 | 0 | 0 | 4 |
| UICoverFrm | 4 | 0 | 0 | 4 |
| UIListBox | 4 | 0 | 0 | 4 |
| UISceneMap | 3 | 1 | 0 | 4 |
| UITitle_BBTY | 4 | 0 | 0 | 4 |
| CCBFiveNimbusWindow | 3 | 0 | 0 | 3 |
| CCBItemWindow | 3 | 0 | 0 | 3 |
| CCBResultWindow | 3 | 0 | 0 | 3 |
| CEffAction | 0 | 3 | 0 | 3 |
| CEffBink | 0 | 3 | 0 | 3 |
| CEffCallBack | 0 | 3 | 0 | 3 |
| CEffExplosive | 0 | 3 | 0 | 3 |
| EffAudioNode | 0 | 3 | 0 | 3 |
| PalScript | 0 | 3 | 0 | 3 |
| RoleCameraCtrl | 3 | 0 | 0 | 3 |
| UIAnimateCtrlEX | 3 | 0 | 0 | 3 |
| UIFrameContainer | 3 | 0 | 0 | 3 |
| UIProgressBar | 3 | 0 | 0 | 3 |
| UIPushButton | 3 | 0 | 0 | 3 |
| UIScenePanel | 2 | 1 | 0 | 3 |
| gbLightObj | 0 | 3 | 0 | 3 |
| CCBControlWindow | 2 | 0 | 0 | 2 |
| CCBPanelSlot | 0 | 2 | 0 | 2 |
| CCBRoleState | 2 | 0 | 0 | 2 |
| CCBSkillWindow | 2 | 0 | 0 | 2 |
| CCBStage | 2 | 0 | 0 | 2 |
| CCBUI | 2 | 0 | 0 | 2 |
| CCBUIPanel | 2 | 0 | 0 | 2 |
| CEffGrid | 1 | 1 | 0 | 2 |
| CEffQuad | 0 | 1 | 1 | 2 |
| CEffQuake | 0 | 2 | 0 | 2 |
| CEffectSystem | 2 | 0 | 0 | 2 |
| EquipUI | 2 | 0 | 0 | 2 |
| JusticeBookUI | 2 | 0 | 0 | 2 |
| LineupUI | 2 | 0 | 0 | 2 |
| MainEquipUI | 2 | 0 | 0 | 2 |
| MainPropUI | 2 | 0 | 0 | 2 |
| PropUI | 2 | 0 | 0 | 2 |
| RenderTarget | 0 | 2 | 0 | 2 |
| RenderTarget3 | 0 | 0 | 2 | 2 |
| SaleUI | 2 | 0 | 0 | 2 |
| StateUI | 2 | 0 | 0 | 2 |
| TaskBookUI | 2 | 0 | 0 | 2 |
| UIButton | 2 | 0 | 0 | 2 |
| UILoadingFrm | 2 | 0 | 0 | 2 |
| UIMap | 2 | 0 | 0 | 2 |
| UIRoleDialog | 2 | 0 | 0 | 2 |
| UIRoleSelectDialog | 2 | 0 | 0 | 2 |
| UISceneFrm | 2 | 0 | 0 | 2 |
| UITextArea | 2 | 0 | 0 | 2 |
| UITitle | 2 | 0 | 0 | 2 |
| UITitle_ArcSave | 2 | 0 | 0 | 2 |
| UITitle_JDHY | 2 | 0 | 0 | 2 |
| UITitle_YXXX | 2 | 0 | 0 | 2 |
| gbBinkVideo | 0 | 2 | 0 | 2 |
| CCBLineupWindow | 1 | 0 | 0 | 1 |
| CCBParabolaWindow | 1 | 0 | 0 | 1 |
| CEffCylinder | 0 | 1 | 0 | 1 |
| CEffMeteor | 0 | 1 | 0 | 1 |
| CEffModel | 0 | 1 | 0 | 1 |
| CEffShock | 0 | 1 | 0 | 1 |
| CEffgbParticle | 0 | 1 | 0 | 1 |
| RoleAtt | 0 | 1 | 0 | 1 |
| TextureLib | 0 | 0 | 1 | 1 |

## 4. A 级抽样（10 条）

| 类 | 表 | 槽 | 槽地址 | 定名 | 来源 | 指令 |
|---|---|---:|---|---|---|---|
| CCBControlWindow | `0x0057051c` | 0 | `0x00445e70` | `ShowClipped` | UIWnd (ancestor) | `mov    eax,DWORD PTR [ecx+0x34]` |
| CCBControlWindow | `0x0057051c` | 4 | `0x00445b90` | `Create` | UIWnd (ancestor) | `mov    eax,DWORD PTR [esp+0x4]` |
| CCBFiveNimbusWindow | `0x005704e4` | 0 | `0x00445e70` | `ShowClipped` | UIWnd (ancestor) | `mov    eax,DWORD PTR [ecx+0x34]` |
| CCBFiveNimbusWindow | `0x005704e4` | 4 | `0x00445b90` | `Create` | UIWnd (ancestor) | `mov    eax,DWORD PTR [esp+0x4]` |
| CCBFiveNimbusWindow | `0x005704e4` | 7 | `0x00445e70` | `ShowClipped` | UIWnd (ancestor) | `mov    eax,DWORD PTR [ecx+0x34]` |
| CCBItemWindow | `0x00570500` | 0 | `0x00445e70` | `ShowClipped` | UIWnd (ancestor) | `mov    eax,DWORD PTR [ecx+0x34]` |
| CCBItemWindow | `0x00570500` | 4 | `0x00445b90` | `Create` | UIWnd (ancestor) | `mov    eax,DWORD PTR [esp+0x4]` |
| CCBItemWindow | `0x00570500` | 7 | `0x00445e70` | `ShowClipped` | UIWnd (ancestor) | `mov    eax,DWORD PTR [ecx+0x34]` |
| CCBLineupWindow | `0x00570538` | 4 | `0x00445b90` | `Create` | UIWnd (ancestor) | `mov    eax,DWORD PTR [esp+0x4]` |
| CCBParabolaWindow | `0x0057058c` | 4 | `0x00445b90` | `Create` | UIWnd (ancestor) | `mov    eax,DWORD PTR [esp+0x4]` |

## 5. B 级抽样（5 条，跨族候选，不主张归属）

| 类 | 槽 | 槽地址 | 候选名 | 同址全部候选 |
|---|---:|---|---|---|
| CCBPanelSlot | 4 | `0x00445b90` | `Create` | Create |
| CCBPanelSlot | 6 | `0x00445d10` | `OnMessage` | OnMessage |
| CEffAction | 0 | `0x004c1550` | `UpdateFrame` | UpdateFrame |
| CEffAction | 1 | `0x004c2850` | `ForwardToCallee` | ForwardToCallee |
| CEffAction | 2 | `0x004c1560` | `vfunc` | vfunc |

## 6. C 级「定不了名」全量（21 条）与机器码依据

| 类 | 表 | 槽 | 槽地址 | 缺什么 | 机器码/依据 |
|---|---|---:|---|---|---|
| CEffQuad | `0x0056fa24` | 2 | `0x004d3230` | this_adjust_entry | `sub    ecx,0xc`；0x004d3230: sub ecx,0xc (this-adjust entry) |
| PAL3VisNode | `0x0056f37c` | 1 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| PAL3VisNode | `0x0056f37c` | 2 | `0x00542102` | iat_import_jump | `jmp    DWORD PTR ds:0x56a288`；0x00542102: jmp DWORD PTR ds:0x56a288 (IAT import jump) |
| PAL3VisNode | `0x0056f37c` | 3 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| PAL3VisNode | `0x0056f37c` | 4 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| PAL3VisNode | `0x0056f37c` | 6 | `0x00542114` | iat_import_jump | `jmp    DWORD PTR ds:0x56a3a8`；0x00542114: jmp DWORD PTR ds:0x56a3a8 (IAT import jump) |
| PAL3VisNode | `0x0056f37c` | 10 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| PAL3VisNode | `0x0056f37c` | 11 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| RenderTarget3 | `0x0056f36c` | 0 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| RenderTarget3 | `0x0056f36c` | 1 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| RenderTargetNode | `0x0056f4b0` | 2 | `0x00542102` | iat_import_jump | `jmp    DWORD PTR ds:0x56a288`；0x00542102: jmp DWORD PTR ds:0x56a288 (IAT import jump) |
| Role | `0x0056a9bc` | 2 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| Role | `0x0056a9c0` | 1 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| SceneVisNode | `0x00570794` | 2 | `0x00542102` | iat_import_jump | `jmp    DWORD PTR ds:0x56a288`；0x00542102: jmp DWORD PTR ds:0x56a288 (IAT import jump) |
| SceneVisNode | `0x00570794` | 6 | `0x00542114` | iat_import_jump | `jmp    DWORD PTR ds:0x56a3a8`；0x00542114: jmp DWORD PTR ds:0x56a3a8 (IAT import jump) |
| ScreenEffectNode | `0x0056f450` | 2 | `0x00542102` | iat_import_jump | `jmp    DWORD PTR ds:0x56a288`；0x00542102: jmp DWORD PTR ds:0x56a288 (IAT import jump) |
| ScreenEffectNode | `0x0056f450` | 6 | `0x00542114` | iat_import_jump | `jmp    DWORD PTR ds:0x56a3a8`；0x00542114: jmp DWORD PTR ds:0x56a3a8 (IAT import jump) |
| ScriptObj | `0x0056a9bc` | 2 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| TextureLib | `0x00570a58` | 0 | `0x0055434f` | crt_error_stub | `push   0x19`；0x55434f: push 0x19 |
| UI3DModelNode | `0x0056f404` | 2 | `0x00542102` | iat_import_jump | `jmp    DWORD PTR ds:0x56a288`；0x00542102: jmp DWORD PTR ds:0x56a288 (IAT import jump) |
| UI3DModelNode | `0x0056f404` | 6 | `0x00542114` | iat_import_jump | `jmp    DWORD PTR ds:0x56a3a8`；0x00542114: jmp DWORD PTR ds:0x56a3a8 (IAT import jump) |

- `crt_error_stub`（11 条，0x0055434f）：`6a 19 / e8 … / 59 / c3`；目标 0x555172 为 CRT 错误路径（`cmp ds:0x1895320,1`、`call 0x55acd4`、`push 0xff`、`call ds:0x60aca0`），**不是 MSVC6 `_purecall`**。
- `iat_import_jump`（9 条，0x00542102/0x00542114）：`ff 25 88 a2 56 00` / `ff 25 a8 a3 56 00`，即 `jmp DWORD PTR ds:0x56a288/0x56a3a8` 的 IAT 导入跳板，不是 this 调整 thunk。
- `this_adjust_entry`（1 条，0x004d3230）：`sub ecx,0xc`，是调整 this 的入口；decomp `CEffQuad_sdtor_39` 仅 8B、无体名，故仍不给语义名。

## 7. 复现与只读边界

1. `asm/pal3/ida_structs.json` 中 `vtables[*].slots[*].name` 为空的槽即 218 条；表/槽计数 `134/921/218/76`。
2. 名字来源：`methods[addr].name`，按 `bases` 向上求祖先集合；A=本类/祖先命中，B=仅异族命中，C=无命中。
3. 指令：`data/status/_disasm_cache.txt` 以槽地址取首条指令；218/218 非空（地址按整数归一，去掉前导零差异）。
4. 本卡只新增 `data/status/vtable_slot_naming.json` 与本文件，未改 `data/annotations/**`、`asm/**`、代码或基线。
