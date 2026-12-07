# `_tail_` 794KB/237 处三桶普查（只读）+ 零命中导出

## 0. 口径与读数

- 卡面 794KB/237 处是旧快照；开工实测 `python3 tools/measure_gap_decls.py --json` = `_tail_` **1,178,705 B / 228 条**，`_gap_` 840,826 B / 1,181 条；总2,019,531 B/1,409条/413文件。本报告按实测228条为人口，取**字节最大的60条**。

- 访问聚类：`asm/pal3/function_identity.json` **rows=3502、有 ann_class 的类=234**，`rows` 含 ctor/dtor（未排除）；`[reg+0xOFF]` 从 `data/status/_disasm_cache.txt` 精确解析，基址不限（esp 也计入，故是上界）。

- 三桶：`hidden_member`=尾部起点有访问；`type_error`=尾部区间内有访问但起点无；`true_tail`=区间内零访问。60条：**true_tail 48 / hidden_member 6 / type_error 6**，合计1,177,623B（占全部 `_tail_` 99.9%）。

- 零命中导出：`data/status/tail_holes_zero_hit.json` 的 `rows`=60（与本表同序），其中 `zero_hit_rows=48`；字段含 class/off/bytes/size/at_start/inside/verdict/file/line。

- 只读：未改 annotations/pal3/src。结论：**本批不落成员**；6 条 hidden_member 是后续逐条取证候选，6 条 type_error 是类型补全候选。

## 1. 聚类命令与行数
```text
$ python3 tools/measure_gap_decls.py
_gap_  : 840826 B / 1181 条
_tail_ : 1178705 B / 228 条
合计   : 2019531 B / 1409 条（413 个文件）

$ python3 - <<PY
import json
r=json.load(open("asm/pal3/function_identity.json"))["rows"]
print(len(r), len({x.get("ann_class") for x in r if x.get("ann_class")}))
PY
3502 234
```

## 2. 60 条逐条表

| # | class | off | 字节 | size | 起点访问 | 区间访问 | 判定 | 依据 |
|---|---|---|---|---|---|---|---|---|
| 1 | tagCpkAudioView | `0x294` | 916844 | 917504 | 0 | 0 | true_tail | `pal3/src/Misc/tagCpkAudioView.h:11` 声明；区间内 0 命中 |
| 2 | tagCPKGlobalViews | `0xB72AC` | 167252 | 917504 | 0 | 0 | true_tail | `pal3/src/Misc/tagCPKGlobalViews.h:46` 声明；区间内 0 命中 |
| 3 | CG_UI | `0x55D1` | 17271 | 39240 | 0 | 0 | true_tail | `pal3/src/Misc/CG_UI.h:114` 声明；区间内 0 命中 |
| 4 | elerandvec_emitter_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/elerandvec_emitter_graph.h:7` 声明；区间内 0 命中 |
| 5 | sizemulti_emitter_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/sizemulti_emitter_graph.h:7` 声明；区间内 0 命中 |
| 6 | emissionrate_emitter_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/emissionrate_emitter_graph.h:7` 声明；区间内 0 命中 |
| 7 | direction_emitter_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/direction_emitter_graph.h:7` 声明；区间内 0 命中 |
| 8 | size_particle_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/size_particle_graph.h:7` 声明；区间内 0 命中 |
| 9 | rgbcolor_particle_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/rgbcolor_particle_graph.h:7` 声明；区间内 0 命中 |
| 10 | vertexalpha_particle_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/vertexalpha_particle_graph.h:7` 声明；区间内 0 命中 |
| 11 | rotmulti_emitter_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/rotmulti_emitter_graph.h:7` 声明；区间内 0 命中 |
| 12 | rotation_particle_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/rotation_particle_graph.h:7` 声明；区间内 0 命中 |
| 13 | elelife_emitter_graph | `0x0` | 5300 | 5300 | 0 | 0 | true_tail | `pal3/src/Misc/elelife_emitter_graph.h:7` 声明；区间内 0 命中 |
| 14 | UITitle_QCYM | `0x3128` | 5092 | 17676 | 0 | 0 | true_tail | `pal3/src/Misc/UITitle_QCYM.h:26` 声明；区间内 0 命中 |
| 15 | RenderTarget2 | `0x0` | 4292 | 4292 | 2 | 907 | hidden_member | `pal3/src/Render/RenderTarget2.h:12` 声明；0x4BF78D : `lea    edx,[esp+0x44]`；0x4BF791 : `mov    DWORD PTR [esi+0x10],ebx`；0x4BF79C : `mov    eax,DWORD PTR [ebp+0x718]` |
| 16 | UITitle_BBTY | `0xE38` | 1612 | 5252 | 0 | 0 | true_tail | `pal3/src/Misc/UITitle_BBTY.h:40` 声明；区间内 0 命中 |
| 17 | Logger | `0x12FC` | 1500 | 6360 | 0 | 0 | true_tail | `pal3/src/GameBase/Logger.h:22` 声明；区间内 0 命中 |
| 18 | tagEffMgrData | `0x0` | 1500 | 1500 | 0 | 0 | true_tail | `pal3/src/Misc/tagEffMgrData.h:7` 声明；区间内 0 命中 |
| 19 | TextureLib_Data | `0x0` | 1116 | 1116 | 0 | 0 | true_tail | `pal3/src/Misc/TextureLib_Data.h:7` 声明；区间内 0 命中 |
| 20 | PAL3 | `0xFA0` | 936 | 4936 | 0 | 4 | type_error | `pal3/src/GameBase/PAL3.h:69` 声明；0x40634B : `mov    ebp,DWORD PTR [esp+0x1168]`；0x406401 : `mov    DWORD PTR [esp+0x116c],ebx`；0x4065B9 : `mov    DWORD PTR [esp+0x1168],0xffffffff` |
| 21 | tagRoleSlot | `0x2` | 894 | 896 | 0 | 0 | true_tail | `pal3/src/Misc/tagRoleSlot.h:8` 声明；区间内 0 命中 |
| 22 | CameraCtrl | `0xD1C` | 732 | 4088 | 0 | 0 | true_tail | `pal3/src/Scene/CameraCtrl.h:131` 声明；区间内 0 命中 |
| 23 | CCBStage | `0xA3E60` | 712 | 672040 | 0 | 0 | true_tail | `pal3/src/Combat/CCBStage.h:45` 声明；区间内 0 命中 |
| 24 | _Item_List_Info | `0x1448` | 592 | 5784 | 0 | 0 | true_tail | `pal3/src/Misc/_Item_List_Info.h:26` 声明；区间内 0 命中 |
| 25 | ProtectPanel | `0x2DC` | 476 | 1208 | 0 | 0 | true_tail | `pal3/src/Misc/ProtectPanel.h:16` 声明；区间内 0 命中 |
| 26 | MUIDialog | `0x3D4` | 308 | 1288 | 0 | 0 | true_tail | `pal3/src/Misc/MUIDialog.h:30` 声明；区间内 0 命中 |
| 27 | PalScript | `0x76C` | 276 | 2176 | 0 | 0 | true_tail | `pal3/src/Script/PalScript.h:110` 声明；区间内 0 命中 |
| 28 | ConfigFile | `0x4` | 256 | 260 | 0 | 0 | true_tail | `pal3/src/Misc/ConfigFile.h:8` 声明；区间内 0 命中 |
| 29 | CScreenMode | `0x147C` | 252 | 5496 | 0 | 0 | true_tail | `pal3/src/Render/CScreenMode.h:101` 声明；区间内 0 命中 |
| 30 | st_Manager | `0x2` | 242 | 244 | 0 | 0 | true_tail | `pal3/src/Misc/st_Manager.h:9` 声明；区间内 0 命中 |
| 31 | TaskBookUI | `0x23048` | 240 | 143672 | 0 | 0 | true_tail | `pal3/src/Misc/TaskBookUI.h:91` 声明；区间内 0 命中 |
| 32 | Comp_DonateUI | `0xB628` | 208 | 46840 | 0 | 0 | true_tail | `pal3/src/Misc/Comp_DonateUI.h:70` 声明；区间内 0 命中 |
| 33 | UIRoleSelectDialog | `0x830` | 196 | 2292 | 0 | 9 | type_error | `pal3/src/Misc/UIRoleSelectDialog.h:35` 声明；0x52974F : `mov    DWORD PTR [esi+0x88c],ebx`；0x529755 : `mov    BYTE PTR [esi+0x898],0x1`；0x52A084 : `mov    BYTE PTR [esi+0x888],0x0` |
| 34 | tagTeamSlotsBOverlay | `0x25F` | 193 | 800 | 0 | 0 | true_tail | `pal3/src/Misc/tagTeamSlotsBOverlay.h:21` 声明；区间内 0 命中 |
| 35 | UIItem | `0x60` | 136 | 232 | 0 | 0 | true_tail | `pal3/src/UI/UIItem.h:16` 声明；区间内 0 命中 |
| 36 | _Console__ConCmd | `0x0` | 136 | 136 | 0 | 0 | true_tail | `pal3/src/Misc/_Console__ConCmd.h:7` 声明；区间内 0 命中 |
| 37 | UIScene | `0xE0` | 120 | 344 | 30 | 243 | hidden_member | `pal3/src/UI/UIScene.h:62` 声明；0x4220B6 : `lea    esi,[ebx+0xe0]`；0x43A4DC : `mov    ebx,DWORD PTR [esp+0x11c]`；0x43A515 : `mov    DWORD PTR [esp+0x130],edi` |
| 38 | PropUI | `0x7120` | 96 | 29056 | 0 | 0 | true_tail | `pal3/src/UI/PropUI.h:166` 声明；区间内 0 命中 |
| 39 | DPINFO___unnamed | `0x0` | 96 | 96 | 0 | 0 | true_tail | `pal3/src/Misc/DPINFO___unnamed.h:7` 声明；区间内 0 命中 |
| 40 | RenderTargetNode | `0x0` | 96 | 96 | 0 | 22 | type_error | `pal3/src/Misc/RenderTargetNode.h:19` 声明；0x4BD83E : `mov    DWORD PTR [esi+0x5c],0x0`；0x4BD8A9 : `mov    DWORD PTR [esp+0x8],esi`；0x4BD8B1 : `mov    DWORD PTR [esp+0x14],ecx` |
| 41 | CCBAIWindow | `0x80` | 80 | 208 | 0 | 0 | true_tail | `pal3/src/Combat/CCBAIWindow.h:24` 声明；区间内 0 命中 |
| 42 | UIGameFrm | `0x6E1C` | 80 | 28268 | 0 | 0 | true_tail | `pal3/src/Misc/UIGameFrm.h:66` 声明；区间内 0 命中 |
| 43 | CCBAI | `0xE09` | 71 | 3664 | 0 | 0 | true_tail | `pal3/src/Combat/CCBAI.h:34` 声明；区间内 0 命中 |
| 44 | CCBControlWindow | `0x80` | 68 | 196 | 0 | 0 | true_tail | `pal3/src/Combat/CCBControlWindow.h:35` 声明；区间内 0 命中 |
| 45 | scScriptInstance | `0x0` | 68 | 68 | 0 | 0 | true_tail | `pal3/src/Misc/scScriptInstance.h:14` 声明；区间内 0 命中 |
| 46 | UIInventory | `0x0` | 68 | 68 | 0 | 0 | true_tail | `pal3/src/Misc/UIInventory.h:7` 声明；区间内 0 命中 |
| 47 | CCBItemWindow | `0x80` | 60 | 188 | 0 | 0 | true_tail | `pal3/src/Combat/CCBItemWindow.h:28` 声明；区间内 0 命中 |
| 48 | C3DSpark_tagSpark | `0x0` | 56 | 56 | 0 | 0 | true_tail | `pal3/src/Misc/C3DSpark_tagSpark.h:7` 声明；区间内 0 命中 |
| 49 | InputSystem | `0x0` | 36 | 36 | 0 | 25 | type_error | `pal3/src/GameBase/InputSystem.h:7` 声明；0x410395 : `mov    DWORD PTR [esp+0x4],eax`；0x41039B : `mov    DWORD PTR [esp+0x10],0x0`；0x4103B2 : `mov    eax,DWORD PTR [esp+0x18]` |
| 50 | Role_SPECIAL_ACTION | `0x0` | 36 | 36 | 0 | 0 | true_tail | `pal3/src/Misc/Role_SPECIAL_ACTION.h:7` 声明；区间内 0 命中 |
| 51 | SceneObj_SubObj | `0x0` | 36 | 36 | 0 | 0 | true_tail | `pal3/src/Misc/SceneObj_SubObj.h:7` 声明；区间内 0 命中 |
| 52 | TaskMgr_SceneObjParam_SceneObj | `0x4` | 36 | 40 | 0 | 0 | true_tail | `pal3/src/Misc/TaskMgr_SceneObjParam_SceneObj.h:13` 声明；区间内 0 命中 |
| 53 | UIRenderObj | `0x0` | 32 | 32 | 0 | 16 | type_error | `pal3/src/UI/UIRenderObj.h:7` 声明；0x54165B : `mov    al,BYTE PTR [esi+0x1d]`；0x541666 : `mov    al,BYTE PTR [esi+0x1c]`；0x541671 : `lea    ecx,[esp+0x8]` |
| 54 | Actor | `0x314` | 32 | 820 | 8 | 27 | hidden_member | `pal3/src/Role/Actor.h:168` 声明；0x51E0F1 : `mov    edx,DWORD PTR [esi+0x330]`；0x51E102 : `lea    ebx,[esi+0x330]`；0x530AB1 : `mov    DWORD PTR [esi+0x314],ebx` |
| 55 | ArcSceneObject | `0x26C` | 32 | 652 | 3 | 5 | hidden_member | `pal3/src/Misc/ArcSceneObject.h:13` 声明；0x49AC43 : `mov    DWORD PTR [esi+0x274],ecx`；0x525503 : `lea    edi,[esi+0x284]`；0x533F54 : `fadd   DWORD PTR [ecx+0x26c]` |
| 56 | EffCallBackNode | `0x0` | 32 | 32 | 6 | 59 | hidden_member | `pal3/src/Misc/EffCallBackNode.h:9` 声明；0x4C3343 : `mov    eax,DWORD PTR [esi+0x1c]`；0x4C3361 : `mov    eax,DWORD PTR [esi+0xc]`；0x4C336D : `mov    edx,DWORD PTR [esi+0xc]` |
| 57 | EffBinkNode | `0x0` | 32 | 32 | 3 | 18 | hidden_member | `pal3/src/Misc/EffBinkNode.h:7` 声明；0x4C1F73 : `mov    eax,DWORD PTR [esi+0x1c]`；0x4C1F91 : `mov    eax,DWORD PTR [esi+0xc]`；0x4C1F9D : `mov    edx,DWORD PTR [esi+0xc]` |
| 58 | AudioContext | `0x20` | 32 | 64 | 0 | 0 | true_tail | `pal3/src/Misc/AudioContext.h:15` 声明；区间内 0 命中 |
| 59 | EffAudioNode | `0x0` | 32 | 32 | 0 | 0 | true_tail | `pal3/src/Misc/EffAudioNode.h:9` 声明；区间内 0 命中 |
| 60 | EffMultiPassNode | `0x0` | 32 | 32 | 0 | 8 | type_error | `pal3/src/Misc/EffMultiPassNode.h:7` 声明；0x4C2703 : `mov    eax,DWORD PTR [esi+0x1c]`；0x4C2721 : `mov    eax,DWORD PTR [esi+0xc]`；0x4C272D : `mov    edx,DWORD PTR [esi+0xc]` |

## 3. 六条 hidden_member 候选（起点有访问）

- `RenderTarget2` +0x0（4292B，size 4292）：0x4BF78D  `lea    edx,[esp+0x44]`；0x4BF791  `mov    DWORD PTR [esi+0x10],ebx`；0x4BF79C  `mov    eax,DWORD PTR [ebp+0x718]`
- `UIScene` +0xE0（120B，size 344）：0x4220B6  `lea    esi,[ebx+0xe0]`；0x43A4DC  `mov    ebx,DWORD PTR [esp+0x11c]`；0x43A515  `mov    DWORD PTR [esp+0x130],edi`
- `Actor` +0x314（32B，size 820）：0x51E0F1  `mov    edx,DWORD PTR [esi+0x330]`；0x51E102  `lea    ebx,[esi+0x330]`；0x530AB1  `mov    DWORD PTR [esi+0x314],ebx`
- `ArcSceneObject` +0x26C（32B，size 652）：0x49AC43  `mov    DWORD PTR [esi+0x274],ecx`；0x525503  `lea    edi,[esi+0x284]`；0x533F54  `fadd   DWORD PTR [ecx+0x26c]`
- `EffCallBackNode` +0x0（32B，size 32）：0x4C3343  `mov    eax,DWORD PTR [esi+0x1c]`；0x4C3361  `mov    eax,DWORD PTR [esi+0xc]`；0x4C336D  `mov    edx,DWORD PTR [esi+0xc]`
- `EffBinkNode` +0x0（32B，size 32）：0x4C1F73  `mov    eax,DWORD PTR [esi+0x1c]`；0x4C1F91  `mov    eax,DWORD PTR [esi+0xc]`；0x4C1F9D  `mov    edx,DWORD PTR [esi+0xc]`

## 4. 六条 type_error 候选（区间内有访问、起点无字段）

- `PAL3` +0xFA0（936B，size 4936）：0x40634B  `mov    ebp,DWORD PTR [esp+0x1168]`；0x406401  `mov    DWORD PTR [esp+0x116c],ebx`；0x4065B9  `mov    DWORD PTR [esp+0x1168],0xffffffff`
- `UIRoleSelectDialog` +0x830（196B，size 2292）：0x52974F  `mov    DWORD PTR [esi+0x88c],ebx`；0x529755  `mov    BYTE PTR [esi+0x898],0x1`；0x52A084  `mov    BYTE PTR [esi+0x888],0x0`
- `RenderTargetNode` +0x0（96B，size 96）：0x4BD83E  `mov    DWORD PTR [esi+0x5c],0x0`；0x4BD8A9  `mov    DWORD PTR [esp+0x8],esi`；0x4BD8B1  `mov    DWORD PTR [esp+0x14],ecx`
- `InputSystem` +0x0（36B，size 36）：0x410395  `mov    DWORD PTR [esp+0x4],eax`；0x41039B  `mov    DWORD PTR [esp+0x10],0x0`；0x4103B2  `mov    eax,DWORD PTR [esp+0x18]`
- `UIRenderObj` +0x0（32B，size 32）：0x54165B  `mov    al,BYTE PTR [esi+0x1d]`；0x541666  `mov    al,BYTE PTR [esi+0x1c]`；0x541671  `lea    ecx,[esp+0x8]`
- `EffMultiPassNode` +0x0（32B，size 32）：0x4C2703  `mov    eax,DWORD PTR [esi+0x1c]`；0x4C2721  `mov    eax,DWORD PTR [esi+0xc]`；0x4C272D  `mov    edx,DWORD PTR [esi+0xc]`

## 5. 结论与后续

本批只做普查，**不落成员**。后续卡建议：①6条 hidden_member 逐条看访问宽度/类型，能定类型再落；②6条 type_error 先查访问是否是别的子对象/基类，再决定补字段或缩 tail；③true_tail 占绝大多数，保留为填充证据，不做命名。

## 6. 复跑命令
```bash
python3 tools/measure_gap_decls.py
python3 - <<PY
# 解析 pal3/src/**/*.h 的 _tail_ 行 + identity/disasm 计数（见本卡 /tmp/tail534_raw.json 生成脚本）
PY
```