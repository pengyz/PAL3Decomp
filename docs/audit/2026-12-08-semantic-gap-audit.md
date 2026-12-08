# 语义缺口整体审计：四本账 + 可读性抽样（#583，只读）

生成时点 2026-12-08T19:56；基线 `probe_census` = **230 / ok 217 / fail 13**，`generated_at=2026-12-08T19:32:46`；`check` = `0 new errors + 17 frozen(advisory), 52 warnings — PASS`（19:34）。

## 0 口径与命令

- 全局：`python3 -c "import json;print(len(json.load(open('asm/pal3/ida_structs.json'))['_globals']))"` → 3777。
- 洞：`data/status/struct_holes_20261125.json` `_meta`（186 类 / 831 洞 / 113463B / overlay twins 919151B / unresolved_type_members 5）。
- 命名：`check_annotations` 的 `N26/N27/N28` 计数行。
- 可读性：对 `pal3/src/**/*.cpp` 行数>100 的文件统计 `casts`（`(_DWORD|_BYTE|unsigned long|int|char)*`）、`dword`（`*(_DWORD*)`）、`goto`、伪名（`m_unk_/_todo_/byte_/dword_/off_/unk_`），密度=加权/行×1000。

## 1 全局伪影账（3777 条）

（按族全清单见 §C）

| 前缀族 | 条数 | 说明 |
|---|---|---|
| `dword_` | 751 | 4B 无名数据槽，多为数组元素/未建模字段 |
| `g_` | 717 | 有语义名（含结构体/句柄/单例） |
| `off_` | 699 | vtable/函数表指针槽 |
| 其它（`a`/`unk`/`loc`/`sub`/`byte`…） | 625+ | 字符串、代码地址、无名字节槽 |
| `byte_` | 463 | 1B 无名槽 |
| `word_` | 166 | 2B 无名槽 |
| `stru_` | 113 | IDA 结构实例 |
| `asc_` | 79 | ASCII 字面量 |

判据：名字前缀来自 IDA 默认命名，非语义证据；`off_` 可直接用于 vtable 归属排序，`dword_/byte_` 需先定所属结构或 pool。

**尺寸不可证**：`struct_holes._meta.unresolved_type_members = 5`（5 个成员偏移闭合但类型未定，尺寸不可证）；`globals` 侧全量 size 均有 IDA 字节数（0 条缺尺寸），因此「尺寸不可证」=5 条，全部是成员级。

### 1.1 全局清单抽样（10 条）

`dword_5D8C3C`、`byte_583A1C`、`off_56B0B4`、`unk_5F0A20`、`g_pVFileSys`、`g_EffTable`、`g_pRoleSystem`、`byte_D8BC2C`、`off_5704C8`、`aDatascriptComb`（前四=无名伪影，后六=有语义名；完整 3777 条由 `asm/pal3/ida_structs.json` 直接导出）。

## 2 命名债账

（完整 62/139 条清单见 §A/§B）

| 类 | 计数 | 命令/来源 |
|---|---|---|
| N26 析构伴生名（`~X_N`）硬错 | 0（已清零，规则保留） | `check` N26 行 |
| N27 占位名（`_todo_`）advisory | **62** | `check` N27 行（例 `ARC_RoleAtt:0x6 _todo_006`、`PalScript:0x728 _todo_730`） |
| N28 地址后缀缺依据 advisory | **139** | `check` N28 行（例 `PalScriptMgr:0x13b0 m_nField_13AC`） |
| 占位名成员（`_todo_`/`m_unk_`） | **385 / 9084 成员** | 遍历 `data/annotations/structs/*.json` |
| 命名覆盖率（非占位成员） | ≈ **95.8%** | (9084−385)/9084 |

### 2.1 命名清单抽样（10 条）

`ARC_RoleAtt:0x6 _todo_006`、`ARC_RoleAtt:0x74 _todo_074`、`PalScript:0x728 _todo_730`、`PalScript:0x764 _todo_764`、`PalScriptSlotStateOverlay:0x1d0 _todo_35c`、`PalScriptMgr:0x13b0 m_nField_13AC`、`PalScriptMgr:0x146c m_nField_1468`、`PalScriptMgr:0x1494 m_nField_1490`、`EffMultiPassNode:0x0 _tail_000`、`PalScriptMgr:0x1568 m_nField_1564`。

## 3 类型账（成员 9084）

- 占位类型/名字成员 385；其中「有明确容器类型但名字未知」占多数（下表 10 例，均已有类型证据可正名，不需改布局）。

| 类 | 偏移 | 现名 | 现类型 | 可定真型依据 |
|---|---|---|---|---|
| `UITitle_JDHY` | 0x468 | `m_unk_0x468` | `UIFrameContainer` | 同址 ctor/成员访问形 |
| `UITitle_JDHY` | 0x1118 | `m_unk_0x1118` | `UIFrameContainer` | 同上 |
| `UITitle_JDHY` | 0x11b0 | `m_unk_0x11B0` | `int[4]` | 数组步进/索引 |
| `UITitle_JDHY` | 0x25af0 | `m_unk_0x25AF0` | `int[8]` | 同上 |
| `UITitle_JDHY` | 0x25b10 | `m_unk_0x25B10` | `int[6][4]` | 二维索引 |
| `UITitle_JDHY` | 0x25cac | `m_unk_0x25CAC` | `UIPushButton` | 成员调用 |
| `UITitle_JDHY` | 0x45a18 | `m_unk_0x45A18` | `int[4]` | 数组步进 |
| `PalScriptMgr` | 0x13b0 | `m_nField_13AC` | `int` | 偏移别名（N28） |
| `PalScriptMgr` | 0x146c | `m_nField_1468` | `int` | 同上 |
| `PalScript` | 0x728 | `_todo_730` | `unsigned int` | 计数/循环变量 |

- 类型不确定成员：`struct_holes._meta.unresolved_type_members = 5`（5 条 offset 闭合兜底未定类型）。

### 3.1 尺寸不可证清单（5 条，均为名字/语义不可证，size 仅按 offset 差）

| 类:偏移 | 成员 | 现类型 | 为何尺寸不可证 |
|---|---|---|---|
| `ARC_RoleAtt:0x6` | `_todo_006` | `int`(按 offset 差) | 无访问形，无法区分 int/指针/枚举 |
| `PalScript:0x728` | `_todo_730` | `unsigned int` | 仅作循环上界，无类型证据 |
| `PalScriptSlotStateOverlay:0x1d0` | `_todo_35c` | `int` | union 视图内，真实成员名/类型未知 |
| `PalScriptMgr:0x13b0` | `m_nField_13AC` | `int` | 地址后缀名，偏移别名 13AC/13B0 差4 |
| `EffMultiPassNode:0x0` | `_tail_000` | `char[]`(尾部) | 尾部对齐占位，无成员访问 |

## 4 空洞账（186 类）

| 档 | 洞数 | 字节 | 代表类 |
|---|---|---|---|
| arena（已判合法复用，不入洞） | 0 | **919,151B**（`overlay_twins` 5 个） | tagCpkAudioOvl/tagRoleSlot/tagTeamSlotsBOverlay/FightItemScriptBlock/RoleAttRemarkSkills |
| 未建模（本账主体） | **831** | **113,463B** | CG_UI/UISceneMap/MUIDialog/RoleSystem |
| 真未知 | 0 | 0 | —（未知类型只记 `unresolved_type_members=5`，不计洞） |

代表类：`CG_UI`（尾部 172B 到 0x99f4）、`UISceneMap`（1108 型内尾部）、`MUIDialog`（1384 型尾部）、`RoleSystem`（union 覆盖 0x18c..0x50c）。

## 5 可读性抽样

### 5.1 top10 密度（伪名/铸造/goto 加权）

| 文件 | 行 | casts | dword | goto | 伪名 | 密度 |
|---|---|---|---|---|---|---|
| `pal3/src/Misc/BINK.cpp` | 174 | 49 | 46 | 0 | 0 | 810.3 |
| `pal3/src/Misc/ARC_PlayerAtt.cpp` | 169 | 67 | 29 | 2 | 0 | 775.1 |
| `pal3/src/Misc/s_RoleState.cpp` | 151 | 45 | 36 | 0 | 0 | 774.8 |
| `pal3/src/Misc/ArcSceneMonster.cpp` | 661 | 358 | 60 | 0 | 0 | 723.1 |
| `pal3/src/Misc/LineupUI.cpp` | 7555 | 2455 | 1170 | 80 | 593 | 674.3 |
| `pal3/src/Misc/SaleUI.cpp` | 9237 | 2522 | 1431 | 112 | 2828 | 649.9 |
| `pal3/src/Misc/UIRoleSelectDialog.cpp` | 858 | 216 | 137 | 18 | 4 | 634.5 |
| `pal3/src/Misc/EffCallBackNode.cpp` | 194 | 54 | 22 | 7 | 0 | 613.4 |
| `pal3/src/Render/RenderTarget2.cpp` | 1858 | 439 | 292 | 7 | 6 | 562.2 |
| `pal3/src/Misc/UISceneFrm.cpp` | 1180 | 248 | 165 | 1 | 5 | 492.8 |

### 5.2 20 文件抽样（伪名/cast 密度）

`CEffExplosive` 1100/160.2、`RenderTarget3` 468/141.0、`CUtil` 520/467.3、`Actor` 3645/224.1、`Object3D` 1028/97.3、`UICamera` 270/107.8、`CCBResultWindow` 294/146.3、`CCBMagicWindow` 295/193.2、`CCBSystem` 3172/112.3、`CEffect` 358/167.6、`CScreenModeNode` 323/27.9、`Config` 281/249.1、`UICaption` 187/101.6、`CEffBink` 543/314.9、`CCBUI` 2006/207.0、`UIRoleDialog` 208/360.6、`PalScriptMgr` 3493/228.0、`InputSystem` 102/88.2、`SkillUI` 1050/307.2、`DealData` 497/191.1。

## 6 缺口排行（前 15）与建议卡

| # | 缺口 | 量 | 目标 | 写域 | 判据 |
|---|---|---|---|---|---|
| 1 | 全局 `dword_/byte_` 无名槽 | 751+463 | 1214 中 ≥200 条归到 struct/pool 名 | `data/annotations/globals.json`、`asm/pal3/globals_notes.json` | `python3 -c "import json;g=json.load(open('data/annotations/globals.json'));print(sum(1 for x in g['globals'] if not x['name'].startswith(('dword_','byte_'))))"` ≥200 且 check PASS |
| 2 | `off_` 699 未挂 vtable 名 | 699 | ≥400 条挂到 类::槽名 | `data/annotations/structs/`（vtables.slots.name） | `grep -rc '"name": "off_' data/annotations/structs | wc -l` 计数 ≤299 且 check N31=0 |
| 3 | N28 地址后缀名缺依据 | 139 | ≥100 条改名并在 name_note 留证 | `data/annotations/structs/` | check 尾行 N28 ≤39 |
| 4 | N27 `_todo_` 占位名 | 62 | 62→≤10 | `data/annotations/structs/` | check 尾行 N27 ≤10 |
| 5 | 占位名成员 | 385 | ≥200 条正名 | `data/annotations/structs/` | `python3 tools/check_member_extent.py | grep 占位` ≤185 |
| 6 | 空洞 831/113463B | 831 | ≥300 洞补显式成员 | `data/annotations/structs/` | `struct_holes` total_holes ≤531 且 check PASS |
| 7 | 可读性 top10 | 10 文件 | top10 密度降 ≥30% | `pipeline/gen/stages/stage5_fixup.py` | `python3 tools/readability_scan.py data/annotations/structs | head` 密度表降 30% |
| 8 | `unresolved_type_members` | 5 | 5→0 | `data/annotations/structs/` | `struct_holes._meta.unresolved_type_members == 0` |
| 9 | C 档失败单元 7 | 7 单元 | ≥3 单元翻 ok | `pipeline/gen/`、`data/annotations/structs/` | `probe_census` ok ≥220 |
| 10 | `_E68/_MEMORY` 残名 | 少量 | 归零 | `pipeline/gen/`（574 已默认开） | `grep -rn '_E68\|MEMORY' pal3/src | wc -l` = 0 |
| 11 | `m_nField_` 家族 | 约40 | 40→≤10 | `data/annotations/structs/` | `grep -rc 'm_nField_' data/annotations/structs | wc -l` ≤10 |
| 12 | arena twin 919151B | 5 twin | 5 twin 全部声明复用依据 | `data/annotations/structs/`、`data/status/struct_holes_arena_registry_*.json` | registry `consistency==true` 且每 twin 有 source |
| 13 | `stru_` 实例 113 | 113 | ≥50 正名 | `data/annotations/globals.json` | 非 `stru_` 前缀计数 ≥50 |
| 14 | `asc_` 字面量 79 | 79 | 抽样≥20 条改语义名 | `data/annotations/globals.json` | `grep -c 'asc_' data/annotations/globals.json` ≤59 |
| 15 | `byte_` 全局 463 | 463 | 并入 #1 后清零 | `data/annotations/globals.json` | 与 #1 同判据，`byte_` 计数 ≤263 |

## 6.1 复核命令原文

```text
$ python3 pipeline/check_annotations.py | tail -1
0 new errors + 17 frozen(advisory), 52 warnings — PASS
$ python3 -c "import json;d=json.load(open('data/status/probe_census.json'));print(d['generated_at'],d['s2']['total'],d['s2']['ok'],d['s2']['fail_own'])"
2026-12-08T19:32:46 230 217 13
```


## §A 命名债全清单（N27 `_todo_` 62 条）

- `PalScriptSlotStateOverlay:0x1d0 _todo_35c`
- `PalScriptSlotStateOverlay:0x1d4 _todo_360`
- `PalScriptSlotStateOverlay:0x1e0 _todo_36c`
- `PalScriptSlotStateOverlay:0x35c _todo_4e8`
- `ARC_RoleAtt:0x6 _todo_006`
- `ARC_RoleAtt:0x74 _todo_074`
- `tagFormationSceneState:0x1d0 _todo_35c`
- `tagFormationSceneState:0x1d4 _todo_360`
- `tagFormationSceneState:0x1e0 _todo_36c`
- `tagFormationSceneState:0x35c _todo_4e8`
- `tagCombatTaskData:0x6c _todo_06C`
- `tagCombatTaskData:0x90 _todo_090`
- `tagCombatTaskData:0xf4 _todo_0F4`
- `tagCombatTaskData:0x10c _todo_10C`
- `tagCombatTaskData:0x110 _todo_110`
- `tagCombatTaskData:0x114 _todo_114`
- `tagCombatTaskData:0x118 _todo_118`
- `tagCombatTaskData:0x11c _todo_11C`
- `tagCombatTaskData:0x120 _todo_120`
- `tagCombatTaskData:0x124 _todo_124`
- `tagCombatTaskData:0x128 _todo_128`
- `tagCombatTaskData:0x12c _todo_12C`
- `tagCombatTaskData:0x130 _todo_130`
- `tagCombatTaskData:0x134 _todo_134`
- `tagCombatTaskData:0x138 _todo_138`
- `tagCombatTaskData:0x150 _todo_150`
- `tagCombatTaskData:0x154 _todo_154`
- `tagCombatTaskData:0x158 _todo_158`
- `tagCombatTaskData:0x15c _todo_15C`
- `tagCombatTaskData:0x164 _todo_164`
- `tagCombatTaskData:0x168 _todo_168`
- `tagCombatTaskData:0x16c _todo_16C`
- `tagCombatTaskData:0x170 _todo_170`
- `tagCombatTaskData:0x174 _todo_174`
- `tagCombatTaskData:0x178 _todo_178`
- `tagCombatTaskData:0x17c _todo_17C`
- `tagStageRoleData:0x6c _todo_06C`
- `tagStageRoleData:0x74 _todo_074`
- `PalScript:0x728 _todo_730`
- `PalScript:0x764 _todo_764`
- `UIRoleDialog:0x50 _todo_050`
- `tagRoleSystemData:0x64 _todo_064`
- `tagRoleSystemData:0x104 _todo_104`
- `tagRoleSystemData:0x118 _todo_118`
- `tagRoleSystemData:0x154 _todo_154`
- `tagRoleSystemData:0x168 _todo_168`
- `tagRoleSystemData:0x17c _todo_17C`
- `tagRoleSystemData:0x190 _todo_190`
- `tagRoleActionState:0x1 _todo_18D`
- `tagRoleActionState:0x24 _todo_1B0`
- `tagRoleActionState:0x4c _todo_1B8`
- `tagRoleActionState:0x54 _todo_01E0`
- `tagRoleActionState:0x58 _todo_1C4`
- `tagRoleActionState:0x5c _todo_1C8`
- `tagRoleActionState:0x60 _todo_1CC`
- `tagRoleActionState:0x64 _todo_1D0`
- `tagRoleActionState:0x68 _todo_1F4`
- `tagRoleActionState:0x6c _todo_1F8`
- `tagRoleActionState:0x70 _todo_1FC`
- `tagRoleActionState:0x2dc _todo_468`
- `tagRoleActionState:0x374 _todo_500`
- `tagRoleActionState:0x37c _todo_508`

## §B 地址后缀同形全清单（398 条；checker N28 口径 139，差异为 `m_nTodo_/m_unk_` 变体）

- `CUtil:0x540 m_nTodo_540`
- `UIButton_UIBUTTON_STATE:0x0 _tail_000`
- `UIInventory:0x0 _tail_000`
- `gbMeshData:0x0 _tail_000`
- `OpenSceneFile:0x0 _tail_000`
- `CameraSystem:0x0 _tail_000`
- `PlayerAtts:0xc0 m_nTodo_0C0`
- `PlayerAtts:0xc4 m_nTodo_0C4`
- `PlayerAtts:0xcc m_nTodo_0CC`
- `std:0x0 _tail_000`
- `UIParabolaCtrl:0x0 _tail_000`
- `CFadeOutAlphaPolicy:0x0 _tail_000`
- `elelife_emitter_graph:0x0 _tail_000`
- `Parent_Data:0x0 _tail_000`
- `direction_emitter_graph:0x0 _tail_000`
- `ScriptSystemData:0x64c m_nArrData_2C`
- `ScriptSystemData:0x650 m_nArrData_30`
- `ScriptSystemData:0x8d8 m_nTodo_8D8`
- `ScriptSystemData:0x8dc m_nTodo_8DC`
- `ScriptSystemData:0x8e0 m_nTodo_8E0`
- `ScriptSystemData:0x8e4 m_nTodo_8E4`
- `ScriptSystemData:0x8e8 m_nTodo_8E8`
- `ScriptSystemData:0x8ec m_nTodo_8EC`
- `ScriptSystemData:0x8f0 m_nTodo_8F0`
- `ScriptSystemData:0x8f4 m_nTodo_8F4`
- `ScriptSystemData:0x8f8 m_nTodo_8F8`
- `ScriptSystemData:0x8fc m_nTodo_8FC`
- `ScriptSystemData:0x900 m_nTodo_900`
- `ScriptSystemData:0xd64 m_nArgDef_10`
- `ScriptSystemData:0xd68 m_nField_D68`
- `ScriptSystemData:0xd6c m_nArgDef_11`
- `ScriptSystemData:0xd74 m_nArgDef_12`
- `ScriptSystemData:0xd78 m_nArgDef_13`
- `ScriptSystemData:0xd7c m_nArgDef_14`
- `ScriptSystemData:0xd80 m_nArgDef_15`
- `ScriptSystemData:0xd84 m_nArgDef_16`
- `ScriptSystemData:0xd88 m_nField_D88`
- `ScriptSystemData:0xd8c m_nArgDef_17`
- `ScriptSystemData:0xd94 m_nArgDef_18`
- `ScriptSystemData:0xd98 m_nArgDef_19`
- `ScriptSystemData:0xd9c m_nArgDef_20`
- `ScriptSystemData:0xda0 m_nArgDef_21`
- `ScriptSystemData:0xda4 m_nArgDef_22`
- `ScriptSystemData:0xda8 m_nField_DA8`
- `ScriptSystemData:0xdac m_nArgDef_23`
- `ScriptSystemData:0xdb0 m_nArgDef_24`
- `ScriptSystemData:0xdb4 m_nArgDef_25`
- `ScriptSystemData:0xdb8 m_nArgDef_26`
- `ScriptSystemData:0xdc4 m_nArgDef_27`
- `ScriptSystemData:0xdcc m_nArgDef_28`
- `ScriptSystemData:0xdd4 m_nArgDef_29`
- `ScriptSystemData:0xdd8 m_nArgDef_30`
- `ScriptSystemData:0xde4 m_nArgDef_31`
- `ScriptSystemData:0xdec m_nArgDef_32`
- `ScriptSystemData:0xdf0 m_nArgDef_33`
- `ScriptSystemData:0xfb0 m_nTodo_FB0`
- `ScriptSystemData:0x1004 m_nTodo_1004`
- `ScriptSystemData:0x1008 m_nTodo_1008`
- `Role_SPECIAL_ACTION:0x0 _tail_000`
- `MvcController:0x0 _tail_000`
- `EffMultiPassNode:0x0 _tail_000`
- `SoundContext:0x0 _tail_000`
- `RoleCamera:0x1f4 m_nTodo_1F4`
- `RoleCamera:0x1d4 m_nTodo_1D4`
- `RoleCamera:0x1e0 m_nTodo_1E0`
- `RoleCamera:0x1e4 m_nTodo_1E4`
- `RoleCamera:0x1e8 m_nTodo_1E8`
- `SaleUI_SortData:0x0 _tail_000`
- `PalScriptMgr:0x64 m_nTodo_060`
- `PalScriptMgr:0x68 m_nTodo_064`
- `PalScriptMgr:0x6c m_nTodo_068`
- `PalScriptMgr:0x70 m_nTodo_06C`
- `PalScriptMgr:0x74 m_nTodo_070`
- `PalScriptMgr:0x78 m_nTodo_074`
- `PalScriptMgr:0x7c m_nTodo_078`
- `PalScriptMgr:0x80 m_nTodo_07C`
- `PalScriptMgr:0xcc m_nTodo_0C8`
- `PalScriptMgr:0xf9 m_nTodo_0F5`
- `PalScriptMgr:0xfb m_nTodo_0F7`
- `PalScriptMgr:0x11c m_nField_0118`
- `PalScriptMgr:0x11e m_nTodo_11A`
- `PalScriptMgr:0x120 m_nTodo_11C`
- `PalScriptMgr:0x16c m_nField_0168`
- `PalScriptMgr:0x1a8 m_nField_01A4`
- `PalScriptMgr:0x27c m_nTodo_278`
- `PalScriptMgr:0x318 m_pTodo_318`
- `PalScriptMgr:0x370 m_pTodo_370`
- `PalScriptMgr:0x778 m_nTodo_774`
- `PalScriptMgr:0x7d4 m_nField_07D0`
- `PalScriptMgr:0x940 m_nTodo_93C`
- `PalScriptMgr:0x970 m_nField_096C`
- `PalScriptMgr:0xb40 m_nField_0B3C`
- `PalScriptMgr:0xb78 m_nField_0B74`
- `PalScriptMgr:0xc08 m_nField_0C04`
- `PalScriptMgr:0xc68 m_nField_0C64`
- `PalScriptMgr:0xc74 m_nField_0C70`
- `PalScriptMgr:0xcd4 m_pTodo_CD4`
- `PalScriptMgr:0xcd8 m_nField_CD4`
- `PalScriptMgr:0xced m_nTodo_CE9`
- `PalScriptMgr:0x13b0 m_nField_13AC`
- `PalScriptMgr:0x146c m_nField_1468`
- `PalScriptMgr:0x1494 m_nField_1490`
- `PalScriptMgr:0x1568 m_nField_1564`
- `PalScriptMgr:0x1600 m_nField_15FC`
- `PalScriptMgr:0x162c m_nField_1628`
- `PalScriptMgr:0x1b14 m_nField_1B10`
- `PalScriptMgr:0x1b64 m_nField_1B60`
- `PalScriptMgr:0x1c10 m_nField_1C0C`
- `PalScriptMgr:0x250c m_pTodo_250C`
- `PalScriptMgr:0x2510 m_pTodo_2510`
- `CEffGroupNode:0x60 m_nTodo_060`
- `CEffGroupNode:0x64 m_nTodo_064`
- `CEffGroupNode:0x68 m_nTodo_068`
- `CEffGroupNode:0x6c m_nTodo_06C`
- `CEffGroupNode:0x70 m_nTodo_070`
- `UIStaticFlex_State:0x0 _tail_000`
- `C3DSpark_tagSpark:0x0 _tail_000`
- `tagRoleTaskData:0x18 _gap_18`
- `CParticleSystem_ParticleUnit:0x0 _tail_000`
- `Math:0x0 _tail_000`
- `UIQuadManager:0x0 _tail_000`
- `RenderTargetNode:0x0 _tail_000`
- `WeatherEffectNode:0x0 _tail_000`
- `CSimplePosPolicy:0x0 _tail_000`
- `CLoad3DS:0x18 m_nTodo_018`
- `CLoad3DS:0x1c m_nTodo_01C`
- `CLoad3DS:0x20 m_nTodo_020`
- `NPC:0x30 m_nTodo_30`
- `NPC:0xe0 m_nTodo_0E0`
- `CameraCtrl:0x2bc m_nTodo_2BC`
- `CameraCtrl:0x1d0 m_nTodo_1D0`
- `UIRenderObj:0x0 _tail_000`
- `ScriptSystem:0x14 m_nTodo_014`
- `ScriptSystem:0x18 m_nTodo_018`
- `ScriptSystem:0x1c m_nTodo_01C`
- `ScriptSystem:0x20 m_nTodo_020`
- `ScriptSystem:0x28 m_nTodo_28`
- `ScriptSystem:0x5bc m_nTodo_5BC`
- `ScriptSystem:0x5c0 m_nTodo_5C0`
- `ScriptSystem:0x5c4 m_nTodo_5C4`
- `ScriptSystem:0xb0 m_nTodo_0B0`
- `ScriptSystem:0xc8 m_nTodo_0C8`
- `ScriptSystem:0xd0 m_nTodo_0D0`
- `ScriptSystem:0x10c m_nTodo_10C`
- `ScriptSystem:0x1c0 m_nTodo_1C0`
- `ScriptSystem:0x27c m_nTodo_27C`
- `ScriptSystem:0x43c m_nTodo_43C`
- `ScriptSystem:0x56c m_nTodo_56C`
- `CParticleSystem_ParticleAttribute:0x0 _tail_000`
- `SceneObj_SubObj:0x0 _tail_000`
- `Camera:0x28 m_nTodo_28`
- `Camera:0x30 m_nTodo_30`
- `rotation_particle_graph:0x0 _tail_000`
- `UIItem:0x4c m_nTodo_04C`
- `UIItem:0x50 m_nTodo_050`
- `UIItem:0x54 m_nTodo_054`
- `UIItem:0x58 m_nTodo_058`
- `UIItem:0x5c m_nTodo_05C`
- `CCBAI:0xe08 m_nTodo_E08`
- `Logger:0x12f8 m_nTodo_12F8`
- `ScriptObj:0x0 _tail_000`
- `CCBStage:0x94 m_nTodo_094`
- `CCBStage:0x99 m_nTodo_99`
- `CCBStage:0x9a m_nTodo_9A`
- `CCBStage:0x9b m_nTodo_9B`
- `VideoPlayer:0x0 _tail_000`
- `CCentripetalPolicy:0x0 _tail_000`
- `CEffectSimple:0x0 _tail_000`
- `tagPartyInitView:0x0 _gap_50814`
- `gbVolumeModifier:0x0 _tail_000`
- `GeomNode:0x100 m_nTodo_100`
- `Scene:0x8c m_aabb`
- `Scene:0x7865c m_nTodo_7865c`
- `Scene:0x78660 m_nTodo_78660`
- `ScriptHelper:0x0 _tail_000`
- `String:0xc _gap_000`
- `gbSceneNode:0x0 _tail_000`
- `EffectInfo:0xc _bbb`
- `RenderTarget4:0x0 _tail_000`
- `EffCallBackNode:0x0 _tail_000`
- `UIRoleSelectDialog:0x1b0 m_face`
- `Iostream_init:0x0 _tail_000`
- `_Console__ConCmd:0x0 _tail_000`
- `UIScenePanel:0x15c m_nTodo_15C`
- `UIScenePanel:0x160 m_nTodo_160`
- `UIScenePanel:0x168 m_Static_360`
- `UIScenePanel:0x204 m_nTodo_204`
- `UIScenePanel:0x13e0 m_nTodo_13E0`
- `UIScenePanel:0x20e0 m_nTodo_20E0`
- `UIScenePanel:0x2900 m_Static_10496`
- `UIScenePanel:0x2998 m_Static_10648`
- `UIScenePanel:0x2a30 m_Static_10800`
- `UIScenePanel:0x2b64 m_nTodo_2B64`
- `UIScenePanel:0x2c08 m_nTodo_2C08`
- `UIScenePanel:0x2c0c m_nTodo_2C0C`
- `UIScenePanel:0x2c10 m_nTodo_2C10`
- `UIScenePanel:0x2c14 m_nTodo_2C14`
- `UIScenePanel:0x2c1c m_nTodo_2C1C`
- `UIScenePanel:0x2c20 m_nTodo_2C20`
- `UIScenePanel:0x2cc8 m_nTodo_2CC8`
- `UIScenePanel:0x2ccc m_nTodo_2CCC`
- `UIScenePanel:0x2cdc m_nTodo_2CDC`
- `UIScenePanel:0x2ce0 m_nTodo_2CE0`
- `UIScenePanel:0x3608 m_nTodo_3608`
- `UIScenePanel:0x3609 m_nTodo_3609`
- `UIScenePanel:0x360c m_nTodo_360C`
- `UIScenePanel:0x3610 m_nTodo_3610`
- `UIScenePanel:0x3614 m_nTodo_3614`
- `UIScenePanel:0x3631 m_nTodo_3631`
- `UIScenePanel:0x3632 m_nTodo_3632`
- `RoleSystem:0x74 m_nTodo_074`
- `RoleSystem:0x7c m_nTodo_7C`
- `RoleSystem:0x9c m_nTodo_9C`
- `RoleSystem:0x169 _gap_169`
- `RoleSystem:0x170 m_nTodo_170`
- `RoleSystem:0x5ac m_nTodo_5AC`
- `RoleSystem:0x61c m_nTodo_61C`
- `RoleSystem:0xb90 m_nTodo_B90`
- `RoleSystem:0xfe4 m_nField_FE4`
- `RoleSystem:0xff8 m_nTodo_FF8`
- `RoleSystem:0x1184 m_nTodo_1184`
- `RoleSystem:0x1188 m_nTodo_1188`
- `RoleSystem:0x68c m_nTodo_68C`
- `RoleSystem:0x1968 dword_17AA450`
- `sizemulti_emitter_graph:0x0 _tail_000`
- `D3DXMATRIX:0x0 _11`
- `D3DXMATRIX:0x4 _12`
- `D3DXMATRIX:0x8 _13`
- `D3DXMATRIX:0xc _14`
- `D3DXMATRIX:0x10 _21`
- `D3DXMATRIX:0x14 _22`
- `D3DXMATRIX:0x18 _23`
- `D3DXMATRIX:0x1c _24`
- `D3DXMATRIX:0x20 _31`
- `D3DXMATRIX:0x24 _32`
- `D3DXMATRIX:0x28 _33`
- `D3DXMATRIX:0x2c _34`
- `D3DXMATRIX:0x30 _41`
- `D3DXMATRIX:0x34 _42`
- `D3DXMATRIX:0x38 _43`
- `D3DXMATRIX:0x3c _44`
- `SceneVisNode:0x0 _tail_000`
- `UIParticle:0x84 m_fFade`
- `UIObj:0x0 _tail_000`
- `CEffectBubble:0x0 _tail_000`
- `ScriptVM:0xa0 m_nTodo_0A0`
- `ScriptVM:0xa4 m_nTodo_0A4`
- `rgbcolor_particle_graph:0x0 _tail_000`
- `_CLOUD:0xb8 _fade`
- `CFadeInAlphaPolicy:0x0 _tail_000`
- `UIListView:0x0 _tail_000`
- `UISceneObj:0x0 _tail_000`
- `TaskMgr_SceneObjParam_SceneObj:0x0 m_nTodo_000`
- `TextureLib_Data:0x0 _tail_000`
- `MatrixStack:0x0 _tail_000`
- `UIGameFrm:0x280 m_nTodo_280`
- `UIGameFrm:0x281 m_nTodo_281`
- `UIGameFrm:0x282 m_nTodo_282`
- `UIGameFrm:0x44 m_nField_044`
- `Combat:0x0 _tail_000`
- `UICamera:0x278 m_nTodo_278`
- `TileMap:0x0 _tail_000`
- `elerandvec_emitter_graph:0x0 _tail_000`
- `MiniGame2Scene:0x0 _tail_000`
- `InputSystem:0x0 _tail_000`
- `filebuf:0x0 _tail_000`
- `UISceneFrm:0x43c m_face`
- `PalScript:0xd8 m_nTodo_0D8`
- `PalScript:0x138 m_nTodo_138`
- `PalScript:0x510 m_nTodo_510`
- `CG_Scene_ArrayErase:0x0 _tail_000`
- `SSE4xMatrix:0x0 _11`
- `SSE4xMatrix:0x10 _12`
- `SSE4xMatrix:0x20 _13`
- `SSE4xMatrix:0x30 _14`
- `SSE4xMatrix:0x40 _21`
- `SSE4xMatrix:0x50 _22`
- `SSE4xMatrix:0x60 _23`
- `SSE4xMatrix:0x70 _24`
- `SSE4xMatrix:0x80 _31`
- `SSE4xMatrix:0x90 _32`
- `SSE4xMatrix:0xa0 _33`
- `SSE4xMatrix:0xb0 _34`
- `SSE4xMatrix:0xc0 _41`
- `SSE4xMatrix:0xd0 _42`
- `SSE4xMatrix:0xe0 _43`
- `SSE4xMatrix:0xf0 _44`
- `ParabolaCalculator_PRBL_STATE:0x0 _tail_000`
- `VertPoolMgr:0x0 _tail_000`
- `collision:0x0 _tail_000`
- `CScreenMode:0x27c _embed_UIFrameWnd_816`
- `CScreenMode:0x2d8 _embed_UIFrameWnd_968`
- `CScreenMode:0x330 m_Static_816`
- `UISlider:0x0 _tail_000`
- `CSimpleDirPolicy:0x0 _tail_000`
- `UIBase:0x0 _tail_000`
- `UIRoleDialog:0x551 _gap_551`
- `UIRoleDialog:0x556 m_nTodo_556`
- `vertexalpha_particle_graph:0x0 _tail_000`
- `CRenderTarget2:0x0 _tail_000`
- `CRenderTarget:0x0 _tail_000`
- `CDamplyCentripetalPolicy:0x0 _tail_000`
- `EffBinkNode:0x0 _tail_000`
- `UISceneFace:0x22c m_face`
- `CEffect:0x4 _field_004`
- `emissionrate_emitter_graph:0x0 _tail_000`
- `rotmulti_emitter_graph:0x0 _tail_000`
- `UIManager:0x4 _gap_004`
- `PropUI:0x1118 m_nTodo_1118`
- `PropUI:0x178 m_nTodo_178`
- `PropUI:0x190 m_nTodo_190`
- `PropUI:0x1f4 m_nTodo_1F4`
- `PropUI:0x1f8 m_nTodo_1F8`
- `PropUI:0x22c m_nTodo_22C`
- `PropUI:0x258 m_nTodo_258`
- `PropUI:0x260 m_nTodo_260`
- `PropUI:0x2d0 m_nTodo_2D0`
- `PropUI:0x2d4 m_nTodo_2D4`
- `PropUI:0x2d8 m_nTodo_2D8`
- `PropUI:0x2dc m_nTodo_2DC`
- `PropUI:0x2e0 m_nTodo_2E0`
- `PropUI:0x320 m_nTodo_320`
- `PropUI:0x3648 m_nTodo_3648`
- `PropUI:0x3650 m_nTodo_3650`
- `PropUI:0x3c90 m_nTodo_3C90`
- `PropUI:0x486c m_nTodo_486C`
- `PropUI:0x4870 m_nTodo_4870`
- `PropUI:0x48c m_nTodo_48C`
- `PropUI:0x490 m_nTodo_490`
- `EffAudioNode:0x0 _tail_000`
- `UIAnimCtrl:0x0 _tail_000`
- `PAL3:0x140 m_nTodo_140`
- `PAL3:0x150 m_nTodo_150`
- `PAL3:0x6c8 m_nTodo_6C8`
- `PAL3:0x6d0 m_nTodo_6D0`
- `PAL3:0x6d4 m_nTodo_6D4`
- `PAL3:0x6d8 m_nTodo_6D8`
- `PAL3:0x88c m_nTodo_88C`
- `PAL3:0x890 m_nTodo_890`
- `PAL3:0x894 m_nTodo_894`
- `PAL3:0xccc m_nTodo_CCC`
- `PAL3:0xcd0 m_nTodo_CD0`
- `PAL3:0xf94 m_nTodo_F94`
- `PAL3:0xf98 m_nTodo_F98`
- `PAL3:0xf9c m_nTodo_F9C`
- `PAL3:0x6a0 m_nTodo_6A0`
- `PAL3:0x6a8 m_nTodo_6A8`
- `PAL3:0x6ac m_nTodo_6AC`
- `PAL3:0x6b0 m_nTodo_6B0`
- `PAL3:0x864 m_nTodo_864`
- `PAL3:0x868 m_nTodo_868`
- `PAL3:0x86c m_nTodo_86C`
- `PAL3:0xca0 m_nTodo_CA0`
- `PAL3:0xca4 m_nTodo_CA4`
- `PAL3:0xca8 m_nTodo_CA8`
- `PAL3:0xf6c m_nTodo_F6C`
- `PAL3:0xf70 m_nTodo_F70`
- `PAL3:0xf74 m_nTodo_F74`
- `ParticleVisNode:0x0 _tail_000`
- `SPECIAL_ACTION:0x0 _tail_000`
- `UIScene:0x50 m_nTodo_050`
- `UIScene:0xc9 m_nTodo_0C9`
- `gbFileStream:0x0 _tail_000`
- `ExternalStatistics:0x0 _tail_000`
- `ECBRoleSpecState:0x0 _tail_000`
- `MvcViewport:0x0 _tail_000`
- `UIScrollBar_SB_AREA:0x0 _tail_000`
- `SoundSystem:0x0 _tail_000`
- `SceneMgrCamBlock:0x0 _gap_000`
- `SceneMgrCamBlock:0x58 m_nTodo_058`
- `CCBStageRole:0x19c m_nTodo_19C`
- `CCBStageRole:0x1c4 m_nTodo_1C4`
- `CCBStageRole:0x1d8 m_nTodo_1D8`
- `CCBStageRole:0x1e8 m_nTodo_1E8`
- `tagEffClass:0x0 _tail_000`
- `tagCombatTimerState:0x8 m_nTodo_69C`
- `tagCombatTimerState:0x54 m_nTodo_6E8`
- `tagCombatTimerState:0x58 m_nTodo_6EC`
- `tagCombatTimerState:0x5c m_nTodo_6F0`
- `tagCombatTimerState:0x68 m_nTodo_6FC`
- `tagCombatTimerState:0x6c m_nTodo_700`
- `tagCombatTimerState:0x70 m_nTodo_704`
- `RenderTarget:0x38 m_nTodo_038`
- `RenderTarget:0xbc m_nTodo_0BC`
- `MeshFxCreator:0x0 _tail_000`
- `gbRenderEffect_D3D:0x0 _tail_000`
- `MiniGame1:0x0 _tail_000`
- `SceneObj_Common_State:0x0 _tail_000`
- `CRandomColorPolicy:0x0 _tail_000`
- `UISelectDialog:0x0 _tail_000`
- `CAccelCentripetalPolicy:0x0 _tail_000`
- `DPINFO___unnamed:0x0 _tail_000`
- `size_particle_graph:0x0 _tail_000`
- `NameSys_NAMEFLAG:0x0 _tail_000`
- `RenderTarget2:0x0 _tail_000`
- `UIBigDialog:0x0 _tail_000`
- `PathObj:0x1010 m_nTodo_1010`
- `PathObj:0x101c m_nTodo_101C`

## §C 全局伪影全清单（按前缀族，3777 条）


### g_（717）

`g_pVFileSys`, `g_fHeuristicScale`, `g_bActorFlag`, `g_CBUICommandIdTable`, `g_pszTaskBookUISaveDataHandle`, `g_nSaleUIInitCombatUITable`, `g_pszSaleUIInitCombatUITable`, `g_nPropUIInitPlayerListTable`, `g_pszLineupUIInitListViewAcbdataPal3SoftstarGdb`, `g_pszUITitleYXXXInitTable`, `g_pLineupNameStrs`, `g_pMonsterEntryTemplates`, `g_apsSaveSlotNames`, `g_MonsterEntryTable`, `g_ArcSceneMonsterTable`, `g_nUIBigMapGetChildCountHandle`, `g_pPropUINameStrs`, `g_pfnCallback`, `g_pMonsterEntry2Templates`, `g_ArcSceneMonsterTable2`, `g_nStateUIGetChildPtrHandle`, `g_ComposeUIChildIDs`, `g_apsSwordMenuNames`, `g_HelpNoteIdxCol0`, `g_HelpNoteIdxCol1`, `g_HelpNoteIdxCol2`, `g_HelpNoteIdxCol3`, `g_HelpNoteIdxCol4`, `g_pszStateUISaveDataOCUUITitleJDHYLoadData`, `g_pszStateUISaveDataOCU`, `g_nStatePanelL`, `g_nStatePanelT`, `g_fEffectLinkerScale`, `g_nItemTypeBase`, `g_nSkillTabIDs`, `g_nMagicTabIDs`, `g_nItemTabIDs`, `g_nItemIDs_69`, `g_nSkillItemIDTable`, `g_nPropIDs_208`, `g_nWindowPropIDs`, `g_nStatePanelL_dup`, `g_nStatePanelT_dup`, `g_nSpriteSize_64`, `g_nSpriteSize_82`, `g_nSpriteSize_20`, `g_nUnkDataTable`, `g_nUnkTable_24C`, `g_nUnkTable_268`, `g_nCCBParabolaWindowCCBParaHandle`, `g_pszCCBParabolaWindowCCBParaTable`, `g_pszCCBSkillWindowCreateTable`, `g_pszUIEmoteRenderTable`, `g_panelNameTable`, `g_pStarTemplates`, `g_pszUIScenePanelActivatePaneIPD`, `g_pszGRPinputCheckKeyEventsPAL3TimeNoteFileNote`, `g_nPAL3_5833B8`, `g_dwGameFlags`, `g_bFullScreen`, `g_bGameFlag2`, `g_nKeyMap1`, `g_nKeyMap2`, `g_nKeyMap3`, `g_szGamePath`, `g_szAssisLangLang`, `g_pszPAL3ParseCmdLineExceptionInitCombatError`, `g_nPtrArray_586154`, `g_nFrameRate`, `g_nUpdateInterval`, `g_pszDefaultScene`, `g_pszScene1`, `g_pszScene2`, `g_pfnUpdateFuncs`, `g_szFormat105`, `g_pszSceneSlot2`, `g_pszSceneSlot1`, `g_pszScriptSystemRunEventEffectGbParticleSlhtPar`, `g_CCBStageData`, `g_nCameraUpdateCount`, `g_nRoleSystem_58B234`, `g_fCameraDefaultDist`, `g_RoleSystemData`, `g_pszScriptSystemInitGfxscriptShadowF2Gbf`, `g_LanguageCode`, `g_szGBinhua`, `g_fEffectTimer`, `g_sz2Pol`, `g_sz4C1Cvd`, `g_sz4CCvd`, `g_szSaveStateEndMarker`, `g_pszLoadResourceDProjectPAL3ScriptPalScr`, `g_pszPtrArrayInsertAtDProjectPAL3ScriptPalScr`, `g_pszObject3DLoadPAL3TimeNoteFileNotePalScriptLoadModel`, `g_pszObject3DLoadPAL3TimeNoteFileNote`, `g_pszUIPushButtonUpdatePAL3TimeNoteFileNote`, `g_pszCCBUIPanelFocusCurrentRoMName`, `g_pszCCBUIPanelUpdateMNameCCBUIPanelInitPanel`, `g_pszCCBUIPanelUpdateMName`, `g_szDataPath`, `g_pCScreenMode`, `g_nInitParticlesValueUITitleXJTMCreateSubWidg`, `g_pszRoleSystemInitUICtrlArraMID`, `g_pszRoleSystemInitUICtrlArraMNameUITitleXJTMCreateSubWidg`, `g_pszRoleSystemInitUICtrlArraMName`, `g_bSceneLoaded`, `g_fDefaultFOV`, `g_nMiniGameParam`, `g_szUiDlgBigbkTga`, `g_pszUITitleBBTYOnMessageEndKey`, `g_pszRoleShadowInitFromTemplaForceAcptTalkbackRoleShadowCreateFromTemp`, `g_pszRoleShadowInitFromTemplaRceAcptTalkback`, `g_pszRoleShadowInitFromTemplaCptTalkback`, `g_pszRoleShadowInitFromTemplaAlkback`, `g_pszRoleShadowInitFromTemplaUIGameMainUILineupJingti`, `g_bAudioEnabled`, `g_pszTaskBookUIHandleInputEndKey`, `g_nTaskBookUICreateEntryHandle`, `g_pszTaskBookUICreateEntryUIGameMainUISystemCqdkTg`, `g_bEffectEnabled`, `g_szConfigEndToken`, `g_pszUISceneFrmOnMessageEndKey`, `g_pBgmPathSaleUI`, `g_szPlayerInfoFormat`, `g_szMoneyPriceFormat`, `g_pszLineupUIOnMessageEndKey`, `g_pszLineupUIInitListViewUIGameMainUIEquipCloth2T`, `g_pCombatUIData`, `g_pszMainEquipUIOnMessageEndKey`, `g_pCScreenMode_5BC918`, `g_pszUITitleArcSaveOnMessageEndKey`, `g_pBgmPathLineupUI`, `g_pBgmPathLineupUI_B`, `g_pBgmPathStateUI`, `g_pBgmPathRenderTarget`, `g_pszRenderTargetOnRenderEndKey`, `g_pBgmPathScriptEvent`, `g_pszCameraCtrlUpdateBlendWeiEndKey`, `g_pszCameraCtrlCreateCameraUIPAL3TimeNoteFileNote`, `g_pBgmPathMainPropUI`, `g_pBgmPathEquipUI`, `g_pszEquipUIOnMessageEndKey`, `g_pszEquipUIOnMessageEndKeyArrayHandleItemPage`, `g_pszUIRoleDialogOnMessageUIGameMainUIMUIDialogNor`, `g_pBgmPathRoleStatePanel`, `g_bDebugMode`, `g_bRoleEquipDirty`, `g_pBgmPathSwordUI_B`, `g_pszSwordUIOnMessageEndKey`, `g_pszSwordUIOnMessageEndKeyUIListBoxInsertUIListBox`, `g_pBgmPathSwordUI_A`, `g_pszSwordUIUpdateEndKey`, `g_nFiveNimbusCount`, `g_pBgmPathUITitle_A`, `g_pBgmPathUITitle_B`, `g_pszUITitleJDHYScrollUpEndKey`, `g_pszUITitleJDHYUpdateEndKey`, `g_nUITitleJDHYUpdateTable`, `g_afParticleColorTable`, `g_nTextureDefault`, `g_fConst400`, `g_fRenderHeight`, `g_fRenderWidth`, `g_EffCylinderEditorData`, `g_pszEditorDesc`, `g_EffMgrData`, `g_EffMgr`, `g_effectLogger`, `g_bUIWndLastVisibleState`, `g_pszCCBUICtrlUpdateStateDatascriptCombatBEIni`, `g_szCCBEditorStatusText`, `g_pszCEffectSystemCreateEffecSBuildSSRelease`, `g_pszCEffectSystemCreateEffecSBuildSSReleaseCCBStageCamUpdateEditorS`, `g_pszCCBRoleStateUpdateDebugTCbscene`, `g_pszCCBUICtrlFormatCombatBufNewItem`, `g_szCCBStageCamName`, `g_pszCCBStageCamApplyShakeNewItem`, `g_cameraConfigBuffer`, `g_pszCCBUICtrlDlgProcCameraCoWarning`, `g_pszCCBUICtrlDlgProcCameraCo12f`, `g_pszCCBUICtrlDlgProcCameraCoEmpty`, `g_szDatascriptCombatIni`, `g_pszCCBRoleStateCalcCombatDaDProjectPAL3CombatCBRole`, `g_pszCCBRoleStateGetRoleNumDProjectPAL3CombatCBRole`, `g_pszCCBRoleStateSetRoleHPCombatCBRoleStateCpp`, `g_pszCCBRoleStateSetRoleHPWd018`, `g_pszCCBRoleStateSetRoleHPGPFullD`, `g_pszCCBRoleStatePopulateTargPAL3TimeNoteFileNote`, `g_pszCIniFileLoadStructuredCoCouldnTOpenCbCctCamDataF`, `g_szIniLineBufferZ`, `g_szIniLineBuffer`, `g_pszCCBStageGetOBBoxDProjectPAL3CombatCBStag`, `g_strColHeadQuantity`, `g_strColHeadLevelCost`, `g_strColHeadCost`, `g_bDamageScaleTenthEnabled`, `g_nCombatRandSeed`, `g_pszUICoverFrmOnMessageExEndKey`, `g_pszJusticeBookUIOnMessageEndKey`, `g_pszUIRoleSelectDialogUpdateMNameUIRoleSelectDialogOnMess`, `g_pszUIRoleSelectDialogUpdateMName`, `g_pszGbBinkVideoInitPlayerDatEndKey`, `g_pszUICoverFrmUpdateMName`, `g_pszUICoverFrmLoadFromFileAmeEncampmentEncampRmk`, `g_pszSceneObjLoadGeomFromFileSubGameSkeeSkeeSceneBall`, `g_pszInitialize06A0EndKey`, `g_pszActorUpdateFrameEndKey`, `g_pszMiniGame3LoadModelsPAL3TimeNoteFileNote`, `g_pszLoggerRegisterCallbacksCONSOLEErrorCommandBuffe`, `g_TileData`, `g_VFileSystem`, `g_BaseVFileSystem`, `g_pszOpenSceneFileOpenSceneFiName`, `g_fPAL3Timer`, `g_PAL3_Instance`, `g_nLoadBufferSize`, `g_pGDB`, `g_UITemplateData`, `g_cameraUICreateParam`, `g_pageStateParam`, `g_pageMagicParam`, `g_pageEquipParam`, `g_pagePropParam`, `g_pageSwordParam`, `g_pageJusticeParam`, `g_pageBattleArrayParam`, `g_pageTimeMoneyParam`, `g_nKeyCodeBound`, `g_nMainEquipUICreateFromDatState`, `g_pszEquipUIOnMessageState`, `g_nMainEquipUICreateListPanState`, `g_pszProcessTreeHandle`, `g_pszMainEquipUICreateUIValueProcessTree`, `g_pszMainEquipUICreateUIValueLineupUIOnMessage`, `g_bNoteItemsInitFlag`, `g_nUITitleJDHYOnMessageState`, `g_pszGbBinkVideoOnMessageValueUISceneInitScriptScene`, `g_pszGbBinkVideoOnMessageState`, `g_pszUpdateState`, `g_nRenderFlags`, `g_nRenderMode`, `g_pVolModNode`, `g_nPAL3RenderState`, `g_ScreenMode`, `g_PlayerAttBuffer`, `g_PalScriptTemplate`, `g_nUITitleInitRolesState`, `g_PlayerAttBuffer2`, `g_ScriptSlots`, `g_Input`, `g_DrvInfo`, `g_nGameTime`, `g_nTickCount`, `g_fDeltaTime`, `g_fGameSpeed`, `g_pDropGroup`, `g_nPAL3_BFDA3C`, `g_bRoleFadeInFlag`, `g_bSwitch2MenuFlag`, `g_nWolfIndex`, `g_hMainWindow`, `g_hCCBStageDialog`, `g_hMainWnd`, `g_fFadeAngle`, `g_fTimeScale`, `g_pActorMgr`, `g_pCameraCtrl`, `g_nSceneState`, `g_pEffectSystem`, `g_pCBSystem`, `g_pSceneManager`, `g_pMiniGame2`, `g_pMiniGame1`, `g_pMiniGame3`, `g_bSceneLoaded_0`, `g_nCombatMode`, `g_bTestCombat`, `g_bPAL3_BFDA91`, `g_hCursor`, `g_bEditorMode`, `g_fGameTimer`, `g_fRoleGridScale`, `g_pUITextArea`, `g_nMagicSlotCountA`, `g_nMagicSlotCountB`, `g_bScriptObjArrayInited`, `g_pScriptObjArray`, `g_nScriptEventParam`, `g_fScriptEventParam2`, `g_nScriptRolePosX`, `g_nScriptRolePosY`, `g_nScriptRolePosZ`, `g_nCurrentEventId`, `g_fActorAnimSpeed`, `g_dSceneTransitionTimer`, `g_RoleSystemExtra0`, `g_RoleSystemExtra1`, `g_fCamRoleParams`, `g_ScriptCounters`, `g_ScriptCountersEnd`, `g_nLoadGameStateState`, `g_RoleSystemMain`, `g_C10Data`, `g_nRoleInitLevel`, `g_SceneMgrPrefix`, `g_RoleTeamArray`, `g_nSceneFlags`, `g_SceneArray`, `g_SceneArray2`, `g_RoleSlotBuf`, `g_roleStateTable`, `g_RoleSystemArrayEnd`, `g_palScript`, `g_nMovePartyFollowersState`, `g_nUIManagerRenderState`, `g_nUICameraFindNearestTargeState`, `g_pszPAL3FullInitState`, `g_nPAL3FullInitBuffer`, `g_nPAL3FullInitValueSetRoleLevelAndRefresh`, `g_nPAL3FullInitValueInitSceneRoles`, `g_bParticleSlhtInitFlag`, `g_bPartyFormationFlag`, `g_bNpcSceneEventFlag`, `g_nPrevActiveRoleIndex`, `g_nActiveRoleIndex`, `g_fScriptTimeScale`, `g_nMagicWaitCounter`, `g_nUICaptionSaveFlag`, `g_nRoleFollowDelayFrames`, `g_fRoleMoveSubModeThreshold`, `g_fRoleMoveSpeedThreshold`, `g_pszRoleSystemUpdateMovementTable`, `g_pszRoleSystemRenderRoleTable`, `g_pszRoleSystemUpdatePositionTable`, `g_pathFinder`, `g_pszScriptUpdateState`, `g_nPAL3EndWolfState`, `g_nRoleRoleState`, `g_nRoleSystemPlayActionState`, `g_pBGMTable`, `g_pAmbientTable`, `g_fCheckCollision1Out`, `g_fCameraResetParam`, `g_fCameraBoundZ`, `g_fTileSize`, `g_bPathEnabled`, `g_pRoleSystem`, `g_nCameraCtrlUpdateInternalState`, `g_pCurrentBGM`, `g_fCameraBlendWeight`, `g_nPartyRoles`, `g_nPartyCount`, `g_nScriptFadeDistance`, `g_szFoundFileName`, `g_nCameraPathMode`, `g_nMonsterType`, `g_bViewFadeActive`, `g_nCameraCtrlInitPathStateState`, `g_bDialogFadeActive`, `g_pszPAL3StartCombatState`, `g_pszLoadSceneState`, `g_pCombatRole`, `g_UIManager`, `g_fTileScale`, `g_nLastUpdateTime`, `g_lastupdateloading`, `g_fIdleRotateX`, `g_fIdleRotateY`, `g_fIdleRotateZ`, `g_nunknown_libname_331_C12B38`, `g_nunknown_libname_331_C12B3C`, `g_effectUpdateNode`, `g_RoleSystemInstance`, `g_SceneBuf`, `g_nUICameraFindNearestTargeValueAnimUpdate`, `g_pSceneBufferEnd`, `g_ScriptSystemData`, `g_nSceneDestroyState`, `g_fRoleAnimFrameTime`, `g_vRotateAxis`, `g_pBigMapRoleSystem`, `g_fScriptTimerB`, `g_iniReadBuf`, `g_pScriptScopeSentinel`, `g_ScriptMgrStringBuffer`, `g_nFindScriptState`, `g_nConditionalCleanupState`, `g_pszFindScriptTable`, `g_apSceneScriptPtrs`, `g_pszPAL3UpdateTable`, `g_pszInitScriptEventArrayTable`, `g_scriptInstanceArray`, `g_nPtrArraySetSizeState`, `g_nInitOpcodeEntryState`, `g_ScriptSlotIdx`, `g_nPtrArraySetSizeBuffer`, `g_anScriptSlotValues`, `g_nInitSceOpcodeTableBuffer`, `g_pszPalScriptProcessGBKStrinState`, `g_nPalScriptProcessGBKStrinCounter`, `g_nInitSceOpcodeTableRandom`, `g_pLoadBuffer`, `g_nPtrArrayCount`, `g_nScriptFogParamA`, `g_nScriptFogParamB`, `g_nPAL3_D8E488`, `g_GameData`, `g_fDonateValue`, `g_fUILBFrameTime`, `g_fMagicConstant`, `g_fSubItemOffset`, `g_fDefaultColumnWidth`, `g_pbkLastCreated`, `g_fUIColorParam`, `g_bRoleLoadFlags`, `g_bGameUpdating`, `g_nMiniGameParamBackup`, `g_bUICoverPending`, `g_SceneTransitionBuffer`, `g_gamefrm`, `g_nPalScriptOpCombatState`, `g_textBoxManager`, `g_pScenePanelConfig`, `g_pszPalScriptMgrIsWaitCompleTable`, `g_UIListBoxDlg`, `g_nPalScriptOpAddMoneyState`, `g_nPalScriptOpAddItemState`, `g_UISceneMapDlg`, `g_CCBEditorInst`, `g_nPalScriptOpSKEEEntryState`, `g_loadingProgressUI`, `g_nMiniGameState`, `g_bUIAnimateCtrlInitFlag`, `g_bStateFlags`, `g_bListNeedsRefresh`, `g_pszSaleUISaleUIText`, `g_szCombatSlotNameBuffer`, `g_szCombatSlotLabelBuffer`, `g_fCameraBlendFactor`, `g_nSaleUIUpdateSkillPanelState`, `g_nSaleUIGetValueState`, `g_bSlotFlag`, `g_szAttributeLabel`, `g_szAttributeNameBuffer`, `g_szAttrValuePrimaryFormat`, `g_szAttrValueSecondaryFormat`, `g_szAttrPercentSuffix`, `g_szRoleName0`, `g_szRoleName1`, `g_szRoleName2`, `g_szRoleName3`, `g_bSaveFlag`, `g_szSaveSectionLabelB`, `g_szPlayTimeFormat`, `g_szRoleCaptionBuffer`, `g_szSkillElementSuffix`, `g_szSceneName`, `g_szRoleNameTable`, `g_pszUIBigMapUpdateElementText`, `g_nRoleSystemShowHideUIValueCCBUICtrlUpdateCaptions`, `g_nUICoverFrmOnMessageExFormat`, `g_nCCBUICtrlUpdateCaptionsValueCCBUICtrlPlayResultSound`, `g_nCCBUICtrlUpdateCaptionsFormat`, `g_nCameraCtrlInitBlendStateFormat`, `g_nRenderTargetOnRenderFormat`, `g_nUIListBoxInsertUIListBoxFormat`, `g_nSwordUIUpdateFormat`, `g_szCaptionIndentBuffer`, `g_nCCBRoleStateInitState`, `g_szChineseDigitTable`, `g_nFormatChineseNumberState`, `g_szCombatFieldName`, `g_szSkillNamePrefix`, `g_szSkillDescriptionFormat`, `g_szSkillElementPrefix`, `g_szUIHintLabel`, `g_szBinkPlayerDataLabel`, `g_nMainEquipUIUpdateValueRoleSystemApplyRotationA`, `g_szBlendWeightTextBuffer`, `g_szTooltipTextBuffer`, `g_szCCBTooltipBuffer`, `g_pszUITitleArcSaveInitEquipSTooltip`, `g_nSaleUISetupPlayerDisplayState`, `g_nRoleSystemShowHideUIFormat`, `g_nSwordUIRenderSwordState`, `g_nCCBUICtrlPlayResultSoundFormat`, `g_nComposeUIRefreshRecipeLiState`, `g_ComposeRecipeTable`, `g_nComposeUIProcessFrameFormat`, `g_nUIEmoteRenderFormat`, `g_nUITitleJDHYOnMessageFormat`, `g_nSwordUIOnMessageFormat`, `g_szItemPageHintBuffer`, `g_nSaleUISetSelectionFlagsFormat`, `g_szItemPageTextBuffer`, `g_szUILineBufferA`, `g_szUILineBufferB`, `g_szAttrSuffixPrimary`, `g_szAttrSuffixSecondary`, `g_nUITitleJDHYOnMessageFormatUITitleJDHYHandleNavigat`, `g_nStateUIOnMessageFormat`, `g_szSaveSectionLabelA`, `g_nMainEquipUIUpdateLayoutFormat`, `g_nMainEquipUIUpdateTable`, `g_nMainEquipUIValidateRolesTable`, `g_pszSwordUIOnMessageFormat`, `g_nUIBigMapUpdateElementState`, `g_nUIBigMapUpdateElementFormat`, `g_nActorProcessActorFrameTable`, `g_nJusticeBookUIOnMessageState`, `g_nCameraInitUIElementsTable`, `g_nGbBinkVideoOnMessageState`, `g_nUITitleJDHYLoadDataFormat`, `g_nUITitleJDHYSaveDataFormat`, `g_nUITitleJDHYHandleInputFormat`, `g_szStringFormatBuffer`, `g_nGetDataPtr2State`, `g_nGetDataPtr1State`, `g_fObjectCameraInitGlobalDEState`, `g_fMagicAnimSpeed`, `g_SaveSlotFlags`, `g_ArcSceneObjBuffer`, `g_nUILayoutFlags`, `g_bRoleFlag1`, `g_bRoleFlag2`, `g_nActorState`, `g_nSwordTransitionMode`, `g_nRoleParam`, `g_nRoleState`, `g_nActor_DE5FA8`, `g_bSceneTransitionUIWndFlag`, `g_nRenderTarget3GetInstanceState`, `g_pRenderTarget3Singleton`, `g_bRenderTarget3InitFlag`, `g_RenderTarget3`, `g_nActorCleanupStaticState`, `g_fActorSetDefaultSpeedState`, `g_fActorSetDefaultRangeState`, `g_nFileVersion`, `g_szParticleTexName`, `g_PAL3`, `g_fSceneRoleTransitionProgress`, `g_nRenderTarget2_DE8DFC`, `g_nRenderTarget2_DE8E00`, `g_fRenderTarget2ColorR`, `g_fRenderTarget2ColorG`, `g_fRenderTarget2ColorB`, `g_nRenderTarget2_DE8E18`, `g_nRenderTarget2_DE8E1C`, `g_nRenderTarget2_DE8E20`, `g_renderTarget2State`, `g_nRenderSceneSeq`, `g_nSoundTargetSeq`, `g_nVideoTargetSeq`, `g_nEffectTargetSeq`, `g_nCameraTargetSeq`, `g_bEffCylinderStaticsInited`, `g_nCylinderInitSeq`, `g_effectInstancePool`, `g_nCEffectSystemUpdateState`, `g_pCEffectSystemInstance`, `g_pszCEffectSystemDestroyAllETable`, `g_fCEffectSystemDestroyEffeState`, `g_nCEffectSystemCreateEffecState`, `g_nShockEffectSeq`, `g_nParticleQuadSeq`, `g_nParticleEffectPassCount`, `g_pszCEffGridDestroyTable`, `g_nGridEffectPassCount`, `g_pszCEffMeteorDestroyTable`, `g_nMeteorTargetSeq`, `g_nCEffMgrCEffMgrState`, `g_nSaveSlot0`, `g_nSaveSlot1`, `g_nSaveSlotBase`, `g_nCCBStageCamUpdateStageCaState`, `g_pszCCBStageCamSetViewDistanTable`, `g_nCEffGridCreateState`, `g_pszPalScriptOpRoleActiveState`, `g_pszStateUICreatePreviewScenState`, `g_EffTable`, `g_nCEffMgr_17A7B50`, `g_17A7BData`, `g_bRenderPassMatrixStackFlags`, `g_nEffectUID`, `g_nSceneObjCount`, `g_EffTaskEnd`, `g_nQuakeEffectSeq`, `g_vShockAxisX`, `g_vShockAxisY`, `g_vShockAxisZ`, `g_nEffShockCount`, `g_SParticleSys`, `g_17A8Data`, `g_RoleSystemCombat`, `g_nCCBRoleStateEndRoundTaskState`, `g_MagicUseTimeByRole`, `g_pCCBRoleStateArrayEnd`, `g_fCBTimer`, `g_CCBStageCamBuffer`, `g_szPreviewSpeedText`, `g_nCombatViewMode`, `g_hCombatDlg1`, `g_hCombatDlg2`, `g_nActorRenderCount`, `g_hCBStageCamDlg`, `g_bCCBDisplayInitialized`, `g_bEditorMainDialogActive`, `g_bWPARAM_17A9926`, `g_bEffectChainActive`, `g_bCombatDialogActive`, `g_bSettingsDialogActive`, `g_nCCBUISelectedRole`, `g_nCCBUI_17A9940`, `g_bCommandEdited`, `g_bPartySetupDialogActive`, `g_nCCBRoleStatePopulateTargFormat`, `g_nCCBRoleStatePopulateMagiFormat`, `g_nCCBRoleStatePopulateItemFormat`, `g_AISelectItems`, `g_AISelectSkills`, `g_AISelectHealItems`, `g_nCCBRoleStateAISelectMagiState`, `g_nCCBRoleStateCalcMagicDamState`, `g_nCCBRoleStateCalcPhysicalState`, `g_nCCBRoleStateAISelectItemState`, `g_nCCBRoleStateProcessMagicState`, `g_nActorUpdateFrameLookup`, `g_afRoleDebuffTickFactor`, `g_fMethodC490State`, `g_CCBStageState`, `g_nCBStageFlags`, `g_nCBRoleAnimData`, `g_pszCCBStageGetRoleTaskNumFormat`, `g_fCBAnimTime`, `g_CombatTaskData`, `g_bCircleSetInited`, `g_pszCCBStageLoadFullConfigFormat`, `g_pszCCBCamControlUpdateCirclState`, `g_CCBCamControlData`, `g_nCCBStageEffectCCBStageEfState`, `g_nCBFormation1`, `g_nCBFormation2`, `g_nCBFormation3`, `g_nCBFormation4`, `g_nCBRoleAttackTable`, `g_nCBRoleMoveTable`, `g_pszActorGetAnimDurationByInFormat`, `g_pszCCBStageSetParamFormat`, `g_nCBRoleHitTable`, `g_nCCBStageGetRoleHeightState`, `g_nCCBStageIsCollideRayState`, `g_StageRoleData`, `g_pszCCBStageSceneRenderFormat`, `g_pszCCBStageSceneUpdateFormat`, `g_CCBStageSceneData`, `g_bCBFlag`, `g_pszCCBSystemCreateUIObjMessage`, `g_fCBDeltaTime`, `g_nCBRoundCount`, `g_fCBSpeed`, `g_bCBActive`, `g_fCBTimeScale`, `g_nCCBStageShadowRenderState`, `g_nCBRolePos`, `g_pszCCBUIShowControlWindowFormat`, `g_nAIWindowBase`, `g_nCCBAIWindow_17ACB8C`, `g_fCBCamParam`, `g_nCBCamState`, `g_TempBuffer1024`, `g_CCBProtectData`, `g_fCUtilInitState`, `g_nCUtilCreateState`, `g_bgbGeomNodeFlag_17AF5C4`, `g_fSceneScale`, `g_fActorSetDefaultDistState`, `g_nActorSetDefaultFOVState`, `g_fActorSetDefaultDist2State`, `g_nActorSetDefaultFOV2State`, `g_ActorSaveData`, `g_pszLoggerWriteState`, `g_InputState`, `g_nCBResultState`, `g_pszLogMessageFormat`, `g_bSoundListInited`, `g_fActorMethodD390State`, `g_CScreenMode`, `g_textureLibData`, `g_fParentDataSpstrState`, `g_nParentDataCheckStrState`, `g_pUIAnimateRenderEffect`, `g_pUITileRenderEffect`, `g_pUINotRenderEffect`, `g_pUITexRenderEffect`, `g_pTexColorEffect`, `g_pUIParticleRenderEffect`, `g_pUIAlphaRenderEffect`, `g_pUIAddRenderEffect`, `g_pRenderEffect_1895068`, `g_nParent_Data_189506C`, `g_dLastFrameTime`, `g_nScriptState`, `g_bStageParamInited`, `g_bEffMgrShutdownRegistered`, `g_bEffSystemFlags`, `g_bScriptFlag`, `g_pCEffMgrBackup`, `g_nCEffect_1895980`, `g_nRandSeed`, `g_nRandCount`, `g_bSceneChangeFlags`, `g_bStaticInitFlags`, `g_nUIState`, `g_Block_1896CF0`, `g_nScriptCounter`, `g_vtbl_UITitle_YXXX`


### off_（699）

`off_56A618`, `off_56A66C`, `off_56A694`, `off_56A6A8`, `off_56A7CC`, `off_56AB28`, `off_56ABA4`, `off_56ABD4`, `off_56B044`, `off_56B24C`, `off_56B384`, `off_56B388`, `off_56B38C`, `off_56B3B4`, `off_56B3B8`, `off_56B3BC`, `off_56B3C0`, `off_56B3C4`, `off_56B3E0`, `off_56B3EC`, `off_56B3F0`, `off_56B3F4`, `off_56B3FC`, `off_56B400`, `off_56B404`, `off_56B408`, `off_56B40C`, `off_56B418`, `off_56B428`, `off_56B434`, `off_56B438`, `off_56B450`, `off_56B454`, `off_56B458`, `off_56B45C`, `off_56B464`, `off_56B468`, `off_56B46C`, `off_56B470`, `off_56B474`, `off_56B478`, `off_56B47C`, `off_56B480`, `off_56B484`, `off_56B488`, `off_56B48C`, `off_56B490`, `off_56B494`, `off_56B498`, `off_56B49C`, `off_56B4A0`, `off_56B4A4`, `off_56B4A8`, `off_56B4C8`, `off_56B4CC`, `off_56B4D0`, `off_56B4D4`, `off_56B4D8`, `off_56B504`, `off_56B518`, `off_56B5F4`, `off_56B5F8`, `off_56B5FC`, `off_56B600`, `off_56B604`, `off_56B620`, `off_56B630`, `off_56B634`, `off_56B638`, `off_56B63C`, `off_56B64C`, `off_56B650`, `off_56B660`, `off_56B66C`, `off_56B670`, `off_56B6AC`, `off_56B6B0`, `off_56B6B4`, `off_56B6B8`, `off_56B6BC`, `off_56B6C4`, `off_56B6CC`, `off_56B6D4`, `off_56B6DC`, `off_56B6E4`, `off_56B6EC`, `off_56B708`, `off_56B718`, `off_56B71C`, `off_56B720`, `off_56B724`, `off_56B728`, `off_56B72C`, `off_56B730`, `off_56B734`, `off_56B738`, `off_56B73C`, `off_56B740`, `off_56B74C`, `off_56B750`, `off_56B768`, `off_56B76C`, `off_56B770`, `off_56B774`, `off_56B778`, `off_56B7D8`, `off_56B7DC`, `off_56B7E0`, `off_56B7E4`, `off_56B7E8`, `off_56B7EC`, `off_56B7F0`, `off_56B7FC`, `off_56B800`, `off_56B808`, `off_56B810`, `off_56B814`, `off_56B818`, `off_56B81C`, `off_56B840`, `off_56B844`, `off_56B848`, `off_56B8C4`, `off_56B8C8`, `off_56B8CC`, `off_56B8D0`, `off_56B8D4`, `off_56B8D8`, `off_56B900`, `off_56B904`, `off_56B92C`, `off_56B930`, `off_56B934`, `off_56B938`, `off_56B93C`, `off_56B940`, `off_56B968`, `off_56B96C`, `off_56B970`, `off_56B974`, `off_56B978`, `off_56B97C`, `off_56B990`, `off_56BA08`, `off_56BA5C`, `off_56BA64`, `off_56BA68`, `off_56BA6C`, `off_56BA70`, `off_56BA74`, `off_56BA78`, `off_56BAA0`, `off_56BAA4`, `off_56BAA8`, `off_56BAAC`, `off_56C4B0`, `off_56C4B4`, `off_56C4B8`, `off_56C4BC`, `off_56C4C0`, `off_56C4C4`, `off_56C4C8`, `off_56C4CC`, `off_56C4D0`, `off_56C4D4`, `off_56C4D8`, `off_56C4DC`, `off_56C4E0`, `off_56C4E4`, `off_56C4E8`, `off_56C4EC`, `off_56C4F0`, `off_56C514`, `off_56C518`, `off_56C51C`, `off_56C520`, `off_56C524`, `off_56C528`, `off_56C52C`, `off_56C530`, `off_56C5B4`, `off_56C5BC`, `off_56C5C0`, `off_56C5C4`, `off_56C5C8`, `off_56C5CC`, `off_56C5D0`, `off_56C5D4`, `off_56C5D8`, `off_56C5DC`, `off_56C5E0`, `off_56C5E4`, `off_56C5E8`, `off_56C5EC`, `off_56C614`, `off_56C618`, `off_56C61C`, `off_56C620`, `off_56D024`, `off_56D028`, `off_56D02C`, `off_56D030`, `off_56D040`, `off_56D044`, `off_56D048`, `off_56D04C`, `off_56D050`, `off_56D054`, `off_56D058`, `off_56D05C`, `off_56D060`, `off_56D068`, `off_56D070`, `off_56D078`, `off_56D080`, `off_56D088`, `off_56D08C`, `off_56D090`, `off_56D094`, `off_56D098`, `off_56D09C`, `off_56D5A0`, `off_56D5A4`, `off_56D5AC`, `off_56D5C4`, `off_56D638`, `off_56D640`, `off_56D644`, `off_56D648`, `off_56D64C`, `off_56D650`, `off_56D654`, `off_56D658`, `off_56D664`, `off_56D668`, `off_56D698`, `off_56D69C`, `off_56D6A0`, `off_56D6A4`, `off_56E0A8`, `off_56E0AC`, `off_56E0B0`, `off_56E0B4`, `off_56E0B8`, `off_56E0C8`, `off_56E0CC`, `off_56E0D0`, `off_56E0D4`, `off_56E0D8`, `off_56E0DC`, `off_56E0E0`, `off_56E0E4`, `off_56E0E8`, `off_56E0F0`, `off_56E0F8`, `off_56E100`, `off_56E108`, `off_56E110`, `off_56E118`, `off_56E130`, `off_56E1B0`, `off_56E1B4`, `off_56E1B8`, `off_56E1BC`, `off_56E1C0`, `off_56E1C4`, `off_56E1EC`, `off_56E1F0`, `off_56E1F4`, `off_56E1F8`, `off_56E6FC`, `off_56E700`, `off_56E704`, `off_56E708`, `off_56E70C`, `off_56E710`, `off_56E714`, `off_56F060`, `off_56F070`, `off_56F074`, `off_56F078`, `off_56F07C`, `off_56F080`, `off_56F084`, `off_56F088`, `off_56F0B4`, `off_56F0B8`, `off_56F0C0`, `off_56F0C8`, `off_56F0D0`, `off_56F0D8`, `off_56F0E0`, `off_56F0E8`, `off_56F0F0`, `off_56F0F4`, `off_56F0F8`, `off_56F0FC`, `off_56F100`, `off_56F104`, `off_56F108`, `off_56F114`, `off_56F118`, `off_56F11C`, `off_56F120`, `off_56F124`, `off_56F128`, `off_56F12C`, `off_56F130`, `off_56F138`, `off_56F13C`, `off_56F144`, `off_56F14C`, `off_56F150`, `off_56F158`, `off_56F160`, `off_56F164`, `off_56F16C`, `off_56F174`, `off_56F178`, `off_56F180`, `off_56F188`, `off_56F18C`, `off_56F194`, `off_56F1A4`, `off_56F1B8`, `off_56F1CC`, `off_56F1E0`, `off_56F208`, `off_56F2C8`, `off_56F2CC`, `off_56F2D0`, `off_56F2D4`, `off_56F2D8`, `off_56F2DC`, `off_56F304`, `off_56F308`, `off_56F30C`, `off_56F310`, `off_56FCC0`, `off_56FD4C`, `off_56FD50`, `off_56FD54`, `off_56FE28`, `off_56FE2C`, `off_56FE30`, `off_56FE38`, `off_56FE3C`, `off_56FE5C`, `off_56FE64`, `off_56FE68`, `off_56FE70`, `off_56FFF0`, `off_56FFF4`, `off_5702AC`, `off_5702E0`, `off_5702F0`, `off_5702F4`, `off_5702F8`, `off_5702FC`, `off_570300`, `off_570304`, `off_57030C`, `off_57033C`, `off_570340`, `off_570344`, `off_570348`, `off_57034C`, `off_570350`, `off_570354`, `off_570358`, `off_57035C`, `off_570360`, `off_570364`, `off_570368`, `off_57036C`, `off_570374`, `off_570378`, `off_57037C`, `off_5703A4`, `off_5703AC`, `off_5703B4`, `off_5703BC`, `off_5703C4`, `off_5703D0`, `off_5703D8`, `off_5703E0`, `off_5703E8`, `off_5703F0`, `off_5703F4`, `off_5703F8`, `off_5703FC`, `off_570400`, `off_570404`, `off_570408`, `off_57040C`, `off_570410`, `off_570414`, `off_570418`, `off_57041C`, `off_570420`, `off_570424`, `off_570428`, `off_57042C`, `off_570440`, `off_570454`, `off_570458`, `off_57045C`, `off_570460`, `off_570464`, `off_570468`, `off_57046C`, `off_570470`, `off_570474`, `off_570478`, `off_57047C`, `off_570480`, `off_570484`, `off_570488`, `off_57048C`, `off_570490`, `off_570494`, `off_570498`, `off_57049C`, `off_5704A0`, `off_5704A4`, `off_5705B8`, `off_5705BC`, `off_5705C0`, `off_5705C4`, `off_5705C8`, `off_5705CC`, `off_570614`, `off_570628`, `off_57062C`, `off_570674`, `off_570678`, `off_57067C`, `off_570684`, `off_57068C`, `off_570690`, `off_570698`, `off_5706A0`, `off_5706A4`, `off_5706A8`, `off_5706AC`, `off_5706C0`, `off_570710`, `off_570714`, `off_570718`, `off_57071C`, `off_570720`, `off_570748`, `off_570758`, `off_57075C`, `off_570760`, `off_570764`, `off_570768`, `off_5707E4`, `off_5707E8`, `off_5707EC`, `off_5707F4`, `off_5707F8`, `off_5707FC`, `off_570800`, `off_570804`, `off_570808`, `off_57080C`, `off_570810`, `off_570814`, `off_570818`, `off_570904`, `off_5709F8`, `off_5709FC`, `off_570A4C`, `off_5995A4`, `off_5995A8`, `off_59BA88`, `off_59BA8C`, `off_59BA90`, `off_59BA94`, `off_59DC84`, `off_59DC90`, `off_59DD08`, `off_59DD0C`, `off_59DD10`, `off_59DD14`, `off_59DD18`, `off_59DD70`, `off_59DDB4`, `off_59DDB8`, `off_59DDBC`, `off_59DDC0`, `off_59DDC4`, `off_59DDC8`, `off_59DDCC`, `off_59DDD0`, `off_59DDD4`, `off_59DDDC`, `off_5A6234`, `off_5A6238`, `off_5A623C`, `off_5A6244`, `off_5ABBE0`, `off_5AC080`, `off_5AC084`, `off_5AC088`, `off_5AC098`, `off_5AC09C`, `off_5AC0A0`, `off_5AE380`, `off_5AE38C`, `off_5AE3A8`, `off_5AE3C4`, `off_5B0DA4`, `off_5B0E28`, `off_5B0E2C`, `off_5B1604`, `off_5B46C4`, `off_5B7650`, `off_5B7660`, `off_5B9DF4`, `off_5BC914`, `off_5BC940`, `off_5C5EC8`, `off_5C641C`, `off_5C6420`, `off_5C7764`, `off_5C7770`, `off_5C7774`, `off_5C9370`, `off_5D11C4`, `off_5DFF88`, `off_5DFF90`, `off_5DFF94`, `off_5E2BC4`, `off_5E524C`, `off_5E525C`, `off_5E7ECC`, `off_5E7F20`, `off_5E7F24`, `off_5EFAB4`, `off_5EFF90`, `off_5EFF98`, `off_5F50BC`, `off_5F50C0`, `off_5F50C4`, `off_5F7790`, `off_5F7820`, `off_5F7824`, `off_5F7828`, `off_6088D8`, `off_6090A8`, `off_6090AC`, `off_6090B0`, `off_6090B4`, `off_6090BC`, `off_6090C0`, `off_6090C4`, `off_6090CC`, `off_6090D0`, `off_6090E0`, `off_6090E4`, `off_6090EC`, `off_6090F0`, `off_6090F4`, `off_6090FC`, `off_60910C`, `off_609110`, `off_60911C`, `off_609120`, `off_609124`, `off_609128`, `off_60912C`, `off_609134`, `off_609138`, `off_60913C`, `off_609140`, `off_609144`, `off_609148`, `off_60914C`, `off_609150`, `off_609154`, `off_609158`, `off_60915C`, `off_609164`, `off_609168`, `off_60916C`, `off_609170`, `off_609174`, `off_609178`, `off_60917C`, `off_609180`, `off_609184`, `off_609188`, `off_609194`, `off_609198`, `off_60919C`, `off_6091A0`, `off_6091A4`, `off_6091A8`, `off_6091AC`, `off_6091B0`, `off_6091B4`, `off_6091B8`, `off_6091BC`, `off_6091C0`, `off_6091C4`, `off_6091C8`, `off_60AC20`, `off_60ACA0`, `off_60ACB8`, `off_60ACC0`, `off_60ACD0`, `off_60ACE4`, `off_56ABB8`, `off_56AC70`, `off_56AC90`, `off_56AD40`, `off_56ADF0`, `off_56AE10`, `off_56AE48`, `off_56AE64`, `off_56AFB0`, `off_56AFF4`, `off_56AFFC`, `off_56B0E0`, `off_56B1BC`, `off_56B22C`, `off_56B390`, `off_56B3DC`, `off_56B3F8`, `off_56B410`, `off_56B414`, `off_56B42C`, `off_56B430`, `off_56B4C0`, `off_56B4C4`, `off_56B61C`, `off_56B62C`, `off_56B664`, `off_56B668`, `off_56B704`, `off_56B714`, `off_56B744`, `off_56B748`, `off_56B794`, `off_56B804`, `off_56B80C`, `off_56B84C`, `off_56B8E4`, `off_56B8E8`, `off_56B8EC`, `off_56B8FC`, `off_56B94C`, `off_56B950`, `off_56B954`, `off_56B964`, `off_56BA84`, `off_56BA88`, `off_56BA8C`, `off_56BA9C`, `off_56C5F8`, `off_56C5FC`, `off_56C600`, `off_56C610`, `off_56D67C`, `off_56D680`, `off_56D684`, `off_56D694`, `off_56E1D0`, `off_56E1D4`, `off_56E1D8`, `off_56E1E8`, `off_56F094`, `off_56F098`, `off_56F09C`, `off_56F0AC`, `off_56F10C`, `off_56F110`, `off_56F154`, `off_56F168`, `off_56F2E8`, `off_56F2EC`, `off_56F2F0`, `off_56F300`, `off_56F6BC`, `off_56F768`, `off_56F844`, `off_5705B4`, `off_5705F4`, `off_570688`, `off_570890`, `off_5708E8`, `off_5B46C0`, `off_5B765C`, `off_5B9DF0`, `off_5C5EC4`, `off_5C9378`, `off_5E7ED8`


### dword_（751）

`dword_56A6E8`, `dword_56A898`, `dword_56B294`, `dword_56B3C8`, `dword_56B4DC`, `dword_56B4F0`, `dword_56B540`, `dword_56B554`, `dword_56B568`, `dword_56B57C`, `dword_56B590`, `dword_56B5A4`, `dword_56B5B8`, `dword_56B608`, `dword_56B6F0`, `dword_56B77C`, `dword_56D5F0`, `dword_56E148`, `dword_56FCC4`, `dword_56FD08`, `dword_56FE98`, `dword_570078`, `dword_572E60`, `dword_572EF0`, `dword_580A5C`, `dword_58B440`, `dword_590528`, `dword_5D87F8`, `dword_5D87FC`, `dword_5D88C8`, `dword_5D88D4`, `dword_5D88E0`, `dword_5D8950`, `dword_5D8954`, `dword_5D8958`, `dword_5D895C`, `dword_5D8960`, `dword_5D8964`, `dword_5D8A40`, `dword_5D8A48`, `dword_5D8A50`, `dword_5D8A5C`, `dword_5D8A64`, `dword_5D8B00`, `dword_5D8B0C`, `dword_5D8C04`, `dword_5D8C08`, `dword_5D8DB8`, `dword_5D8DBC`, `dword_5D8DC0`, `dword_5D8DC4`, `dword_5DB6C4`, `dword_608940`, `dword_60B34C`, `dword_60B538`, `dword_A00234`, `dword_A00500`, `dword_A00510`, `dword_A00710`, `dword_A00B08`, `dword_A01B01`, `dword_A01B05`, `dword_A01B09`, `dword_A01B10`, `dword_A01B14`, `dword_A01B18`, `dword_A01B20`, `dword_AABC03`, `dword_ABC000`, `dword_ABC00B`, `dword_ABE000`, `dword_ABE00B`, `dword_C02060`, `dword_C02070`, `dword_C02080`, `dword_C0209C`, `dword_C020AC`, `dword_C020BC`, `dword_C020CC`, `dword_C020DC`, `dword_C020EC`, `dword_C08150`, `dword_C08154`, `dword_C08158`, `dword_C0815C`, `dword_C0E760`, `dword_C0EC50`, `dword_C10A18`, `dword_C10A1C`, `dword_C10A20`, `dword_C10A28`, `dword_C10A2C`, `dword_C10A30`, `dword_C10A38`, `dword_C10A3C`, `dword_C10A40`, `dword_C10A48`, `dword_C10A4C`, `dword_C10A50`, `dword_C10A58`, `dword_C10A5C`, `dword_C10A60`, `dword_C10A68`, `dword_C10A6C`, `dword_C10A70`, `dword_C10A78`, `dword_C10A7C`, `dword_C10A80`, `dword_C10A88`, `dword_C10A8C`, `dword_C10A90`, `dword_C10A98`, `dword_C10A9C`, `dword_C10AA0`, `dword_C10AA8`, `dword_C10AAC`, `dword_C10AB0`, `dword_C10AB8`, `dword_C10ABC`, `dword_C10AC0`, `dword_C10AC8`, `dword_C10ACC`, `dword_C10AD0`, `dword_C10AD8`, `dword_C10ADC`, `dword_C10AE0`, `dword_C10AE8`, `dword_C10AEC`, `dword_C10AF0`, `dword_C10AF8`, `dword_C10AFC`, `dword_C10B00`, `dword_C10B08`, `dword_C10B0C`, `dword_C10B10`, `dword_C10B18`, `dword_C10B1C`, `dword_C10B20`, `dword_C10B28`, `dword_C10B2C`, `dword_C10B30`, `dword_C10B38`, `dword_C10B3C`, `dword_C10B40`, `dword_C10B48`, `dword_C10B4C`, `dword_C10B50`, `dword_C10B58`, `dword_C10B5C`, `dword_C10B60`, `dword_C10B68`, `dword_C10B6C`, `dword_C10B70`, `dword_C10B78`, `dword_C10B7C`, `dword_C10B80`, `dword_C10B88`, `dword_C10B8C`, `dword_C10B90`, `dword_C10B98`, `dword_C10B9C`, `dword_C10BA4`, `dword_C10BA8`, `dword_C10BAC`, `dword_C10BB0`, `dword_C10BB4`, `dword_C10BB8`, `dword_C10BBC`, `dword_C10BC0`, `dword_C10BC4`, `dword_C10BC8`, `dword_C10BCC`, `dword_C10BD0`, `dword_C10BD4`, `dword_C10BDC`, `dword_C10BE0`, `dword_C10BE4`, `dword_C10BE8`, `dword_C10BEC`, `dword_C10BF0`, `dword_C10BF4`, `dword_C10BF8`, `dword_C10BFC`, `dword_C10C00`, `dword_C10C04`, `dword_C10C08`, `dword_C10C0C`, `dword_C10C10`, `dword_C10C14`, `dword_C10C18`, `dword_C10C1C`, `dword_C10C20`, `dword_C10C24`, `dword_C10C28`, `dword_C10C2C`, `dword_C10C30`, `dword_C10C34`, `dword_C10C38`, `dword_C10C3C`, `dword_C10C40`, `dword_C10C44`, `dword_C10C48`, `dword_C10C4C`, `dword_C10C50`, `dword_C10C54`, `dword_C10C58`, `dword_C10C5C`, `dword_C10C60`, `dword_C10C64`, `dword_C10C68`, `dword_C10C6C`, `dword_C10C70`, `dword_C10C74`, `dword_C10C78`, `dword_C10C7C`, `dword_C10C80`, `dword_C10C84`, `dword_C10C88`, `dword_C10C8C`, `dword_C10D50`, `dword_C10D54`, `dword_C10D58`, `dword_C10D5C`, `dword_C10D60`, `dword_C10D64`, `dword_C10D68`, `dword_C10D6C`, `dword_C10D70`, `dword_C10D74`, `dword_C10D78`, `dword_C10D7C`, `dword_C10D88`, `dword_C10D8C`, `dword_C10D90`, `dword_C10D98`, `dword_C10D9C`, `dword_C10DA0`, `dword_C1109C`, `dword_C11438`, `dword_C9A63C`, `dword_D8B4A0`, `dword_D8BBEC`, `dword_D8BBF0`, `dword_D8BBF4`, `dword_D8BBF8`, `dword_D8BC00`, `dword_D8BC04`, `dword_D8BC08`, `dword_D8BC10`, `dword_D8BC14`, `dword_D8BC18`, `dword_D8BC30`, `dword_D8BC34`, `dword_D8BC38`, `dword_D8BEC4`, `dword_D8C17C`, `dword_D8C31C`, `dword_D8C320`, `dword_D8C478`, `dword_D8C488`, `dword_D8C498`, `dword_D8C4A8`, `dword_D8C4B8`, `dword_D8C4C8`, `dword_D8C4D8`, `dword_D8C4E8`, `dword_D8C4F8`, `dword_D8C508`, `dword_D8C518`, `dword_D8C528`, `dword_D8C538`, `dword_D8C548`, `dword_D8C558`, `dword_D8C568`, `dword_D8C578`, `dword_D8C598`, `dword_D8C5A8`, `dword_D8C5B8`, `dword_D8C5C8`, `dword_D8C5D8`, `dword_D8C5E8`, `dword_D8C5F8`, `dword_D8C608`, `dword_D8C618`, `dword_D8C628`, `dword_D8C638`, `dword_D8C648`, `dword_D8C658`, `dword_D8C668`, `dword_D8C678`, `dword_D8C688`, `dword_D8C698`, `dword_D8C6A8`, `dword_D8C6B8`, `dword_D8C6C8`, `dword_D8C6D8`, `dword_D8C6E8`, `dword_D8C6F8`, `dword_D8C708`, `dword_D8C718`, `dword_D8C728`, `dword_D8C738`, `dword_D8C748`, `dword_D8C758`, `dword_D8C768`, `dword_D8C778`, `dword_D8C788`, `dword_D8C798`, `dword_D8C7A8`, `dword_D8C7B8`, `dword_D8C7C8`, `dword_D8C828`, `dword_D8C838`, `dword_D8C848`, `dword_D8C858`, `dword_D8C868`, `dword_D8C878`, `dword_D8C888`, `dword_D8C898`, `dword_D8C8A8`, `dword_D8C8B8`, `dword_D8C8C8`, `dword_D8C8D8`, `dword_D8C8E8`, `dword_D8C8F8`, `dword_D8C908`, `dword_D8C928`, `dword_D8C938`, `dword_D8C948`, `dword_D8C958`, `dword_D8C968`, `dword_D8C978`, `dword_D8C988`, `dword_D8C998`, `dword_D8C9A8`, `dword_D8C9B8`, `dword_D8C9C8`, `dword_D8C9D8`, `dword_D8C9E8`, `dword_D8C9F8`, `dword_D8CA08`, `dword_D8CA18`, `dword_D8CAA8`, `dword_D8CAB8`, `dword_D8CAC8`, `dword_D8CAD8`, `dword_D8CAE8`, `dword_D8CAF8`, `dword_D8CB08`, `dword_D8CB18`, `dword_D8CB28`, `dword_D8CB38`, `dword_D8CB48`, `dword_D8CB58`, `dword_D8CB68`, `dword_D8CB78`, `dword_D8CB88`, `dword_D8CB98`, `dword_D8CBA8`, `dword_D8CBB8`, `dword_D8CBC8`, `dword_D8CBD8`, `dword_D8CBE8`, `dword_D8CBF8`, `dword_D8CC08`, `dword_D8CC18`, `dword_D8CC28`, `dword_D8CC38`, `dword_D8CC48`, `dword_D8CC58`, `dword_D8CC68`, `dword_D8CC78`, `dword_D8CC88`, `dword_D8CC98`, `dword_D8CCA8`, `dword_D8CCB8`, `dword_D8CCC8`, `dword_D8CCD8`, `dword_D8CCE8`, `dword_D8CCF8`, `dword_D8CD08`, `dword_D8CD18`, `dword_D8CD28`, `dword_D8CD38`, `dword_D8CD48`, `dword_D8CD58`, `dword_D8CD68`, `dword_D8CD78`, `dword_D8CD88`, `dword_D8CD98`, `dword_D8CDA8`, `dword_D8CDB8`, `dword_D8CDC8`, `dword_D8CDD8`, `dword_D8CDE8`, `dword_D8CDF8`, `dword_D8CE08`, `dword_D8CE18`, `dword_D8CE28`, `dword_D8CE38`, `dword_D8CE48`, `dword_D8CE58`, `dword_D8D0F8`, `dword_D8D108`, `dword_D8D118`, `dword_D8D128`, `dword_D8D138`, `dword_D8D148`, `dword_D8D158`, `dword_D8D168`, `dword_D8D178`, `dword_D8D188`, `dword_D8D198`, `dword_D8D1A8`, `dword_D8D1B8`, `dword_D8D1C8`, `dword_D8D238`, `dword_D8D408`, `dword_D8D418`, `dword_D8DAE8`, `dword_D8E48C`, `dword_D8E490`, `dword_D8E494`, `dword_D8E498`, `dword_D8E4A4`, `dword_D8E4AC`, `dword_D8E4B0`, `dword_D8E4B4`, `dword_D8E4B8`, `dword_DBA014`, `dword_DBA118`, `dword_DBA240`, `dword_DBA244`, `dword_DBA248`, `dword_DBA24C`, `dword_DBA254`, `dword_DC25E8`, `dword_DC25EC`, `dword_DC25F0`, `dword_DC383C`, `dword_DC3A3C`, `dword_DC483C`, `dword_DC493C`, `dword_DC4A3C`, `dword_DC4B3C`, `dword_DC4C3C`, `dword_DC4D3C`, `dword_DC4E3C`, `dword_DC4F3C`, `dword_DC503C`, `dword_DC513C`, `dword_DC523C`, `dword_DC533C`, `dword_DC543C`, `dword_DC553C`, `dword_DC563C`, `dword_DC573C`, `dword_DC583C`, `dword_DC593C`, `dword_DC5A3C`, `dword_DC5B3C`, `dword_DC5C3C`, `dword_DC673C`, `dword_DC683C`, `dword_DC743C`, `dword_DC753C`, `dword_DC763C`, `dword_DC783C`, `dword_DC7F3C`, `dword_DC803C`, `dword_DC813C`, `dword_DC823C`, `dword_DC833C`, `dword_DC853C`, `dword_DC863C`, `dword_DC883C`, `dword_DC8B3C`, `dword_DC8C3C`, `dword_DC923C`, `dword_DC933C`, `dword_DCA03C`, `dword_DCA23C`, `dword_DCB23C`, `dword_DCB33C`, `dword_DCB43C`, `dword_DCB53C`, `dword_DCB63C`, `dword_DCB73C`, `dword_DCB83C`, `dword_DCB93C`, `dword_DCBA3C`, `dword_DCBB3C`, `dword_DCBC3C`, `dword_DCBD3C`, `dword_DCBE3C`, `dword_DCBF3C`, `dword_DCC13C`, `dword_DCC23C`, `dword_DCC33C`, `dword_DCC43C`, `dword_DCC53C`, `dword_DCC63C`, `dword_DCC73C`, `dword_DCC83C`, `dword_DCC93C`, `dword_DCCA3C`, `dword_DCCD3C`, `dword_DCCF3C`, `dword_DCD23C`, `dword_DCD33C`, `dword_DCD53C`, `dword_DCD63C`, `dword_DCD93C`, `dword_DCDA3C`, `dword_DCDB3C`, `dword_DCDC3C`, `dword_DCDE3C`, `dword_DCDF3C`, `dword_DCE03C`, `dword_DCE13C`, `dword_DCE23C`, `dword_DCE43C`, `dword_DCE53C`, `dword_DCE63C`, `dword_DCE73C`, `dword_DCE93C`, `dword_DCEA3C`, `dword_DCEC3C`, `dword_DCEF3C`, `dword_DCF03C`, `dword_DCF13C`, `dword_DCF53C`, `dword_DCF73C`, `dword_DCF83C`, `dword_DCF93C`, `dword_DCFA3C`, `dword_DCFB3C`, `dword_DCFC3C`, `dword_DCFE3C`, `dword_DD013C`, `dword_DD023C`, `dword_DD1E3C`, `dword_DD1F3C`, `dword_DD213C`, `dword_DD253C`, `dword_DD273C`, `dword_DD293C`, `dword_DD2A3C`, `dword_DD2B3C`, `dword_DD2C3C`, `dword_DD2D3C`, `dword_DD2E3C`, `dword_DD2F3C`, `dword_DD303C`, `dword_DD313C`, `dword_DD323C`, `dword_DD333C`, `dword_DD343C`, `dword_DD353C`, `dword_DD363C`, `dword_DD373C`, `dword_DD393C`, `dword_DD3A3C`, `dword_DD3B3C`, `dword_DD3F3C`, `dword_DD413C`, `dword_DD423C`, `dword_DD433C`, `dword_DD453C`, `dword_DD463C`, `dword_DD473C`, `dword_DD483C`, `dword_DD493C`, `dword_DD513C`, `dword_DD523C`, `dword_DD553C`, `dword_DD893C`, `dword_DD8B3C`, `dword_DD8D3C`, `dword_DD8E3C`, `dword_DD8F3C`, `dword_DD903C`, `dword_DD913C`, `dword_DD953C`, `dword_DD963C`, `dword_DD973C`, `dword_DD983C`, `dword_DD993C`, `dword_DD9C3C`, `dword_DD9E3C`, `dword_DD9F3C`, `dword_DDA03C`, `dword_DDA13C`, `dword_DDA23C`, `dword_DDA33C`, `dword_DDA43C`, `dword_DDA53C`, `dword_DDA63C`, `dword_DDA73C`, `dword_DDA93C`, `dword_DDAA3C`, `dword_DDB03C`, `dword_DDB13C`, `dword_DDB23C`, `dword_DDB33C`, `dword_DDB43C`, `dword_DDB53C`, `dword_DDB93C`, `dword_DDBA3C`, `dword_DDBB3C`, `dword_DDBC3C`, `dword_DDBD3C`, `dword_DDBE3C`, `dword_DDBF3C`, `dword_DDC03C`, `dword_DDC23C`, `dword_DE54D4`, `dword_DE54DA`, `dword_DE54E0`, `dword_DE54E6`, `dword_DE5F74`, `dword_DE5F7A`, `dword_DE5F80`, `dword_DE5F86`, `dword_DE5F8C`, `dword_DE6A44`, `dword_DE6A48`, `dword_DE8DE8`, `dword_DE8DEC`, `dword_DE8DF0`, `dword_DE9350`, `dword_DE9354`, `dword_DE9358`, `dword_DE9360`, `dword_DE9364`, `dword_DE9368`, `dword_DE9370`, `dword_DE9374`, `dword_DE9378`, `dword_DE9980`, `dword_DE9984`, `dword_DE9988`, `dword_DE9990`, `dword_DE9994`, `dword_DE9998`, `dword_DE99A0`, `dword_DE99A4`, `dword_DE99A8`, `dword_DE99B8`, `dword_DE99BC`, `dword_DE99C0`, `dword_DE99C8`, `dword_DE99CC`, `dword_DE99D0`, `dword_DE99D8`, `dword_DE99DC`, `dword_DE99E0`, `dword_DE99F0`, `dword_DE99F4`, `dword_DE99F8`, `dword_DE9A00`, `dword_DE9A04`, `dword_DE9A08`, `dword_DE9A10`, `dword_DE9A14`, `dword_DE9A18`, `dword_EC9EB0`, `dword_1000000`, `dword_17A89C8`, `dword_17A89CC`, `dword_17A89D0`, `dword_17A89D4`, `dword_17A89D8`, `dword_17A89DC`, `dword_17A89E0`, `dword_17A89E4`, `dword_17A8E6C`, `dword_17A8E74`, `dword_17A8E78`, `dword_17A8E7C`, `dword_17A8E80`, `dword_17A8E84`, `dword_17A8E88`, `dword_17A8E8C`, `dword_17A8E90`, `dword_17A8E94`, `dword_17A8E98`, `dword_17A8E9C`, `dword_17A8EA0`, `dword_17A8EA4`, `dword_17A8EA8`, `dword_17A8EAC`, `dword_17A8EB0`, `dword_17A8EB4`, `dword_17A8EB8`, `dword_17A8EBC`, `dword_17A8EC0`, `dword_17A8EC4`, `dword_17A8EC8`, `dword_17A8ECC`, `dword_17A8ED0`, `dword_17A8EDC`, `dword_17AA808`, `dword_17AA818`, `dword_17AA828`, `dword_17AA838`, `dword_17AA848`, `dword_17AA858`, `dword_17AA914`, `dword_17AA918`, `dword_17AAA20`, `dword_17AAA24`, `dword_17AAA28`, `dword_17AB9B8`, `dword_17AB9BC`, `dword_17AB9C0`, `dword_17AB9C8`, `dword_17AB9CC`, `dword_17AD59C`, `dword_17AD5C8`, `dword_17AD5CC`, `dword_17AF5A8`, `dword_17AF5AC`, `dword_17AF5B0`, `dword_17AF5B8`, `dword_17AF5BC`, `dword_17AF5C0`, `dword_17AFAE8`, `dword_17AFAEC`, `dword_17AFAF0`, `dword_17AFAF8`, `dword_17AFAFC`, `dword_17AFB00`, `dword_1895040`, `dword_1895044`, `dword_1895324`, `dword_1895328`, `dword_1895390`, `dword_1895394`, `dword_18953A8`, `dword_18953B8`, `dword_18953E0`, `dword_18954F8`, `dword_189555C`, `dword_5702B0`, `dword_5702B4`, `dword_5702B8`, `dword_5702BC`, `dword_5702C0`, `dword_5702D4`, `dword_5702D8`


### byte_（463）

`byte_573298`, `byte_59050C`, `byte_5B1A26`, `byte_5D8848`, `byte_5D88FC`, `byte_5D8974`, `byte_5D897C`, `byte_5D8984`, `byte_5D8994`, `byte_5D899C`, `byte_5D89A4`, `byte_5D89B0`, `byte_5D8A00`, `byte_5D8A18`, `byte_5D8A1C`, `byte_5D8A20`, `byte_5D8A24`, `byte_5D8A28`, `byte_5D8A2C`, `byte_5D8A30`, `byte_5D8A6C`, `byte_5D8A90`, `byte_5D8AB4`, `byte_5D8ABC`, `byte_5D8AC4`, `byte_5D8AD4`, `byte_5D8AF4`, `byte_5D8B44`, `byte_5D8B6C`, `byte_5D8B88`, `byte_5D8BE4`, `byte_5D8C20`, `byte_5DE9E4`, `byte_60AF58`, `byte_60B710`, `byte_60B72C`, `byte_A00002`, `byte_A00215`, `byte_A00217`, `byte_A00218`, `byte_A00219`, `byte_A00220`, `byte_A00221`, `byte_A00222`, `byte_A00223`, `byte_A00224`, `byte_A00225`, `byte_A00226`, `byte_A00227`, `byte_A00228`, `byte_A00229`, `byte_A00230`, `byte_A00231`, `byte_A00319`, `byte_A00321`, `byte_A00323`, `byte_A00324`, `byte_A00400`, `byte_A00401`, `byte_A00403`, `byte_A00404`, `byte_A00405`, `byte_A00406`, `byte_A00407`, `byte_A00416`, `byte_A00417`, `byte_A00418`, `byte_A00419`, `byte_A00420`, `byte_A00421`, `byte_A00428`, `byte_A00429`, `byte_A00517`, `byte_A00518`, `byte_A00519`, `byte_A00520`, `byte_A00521`, `byte_A00522`, `byte_A00523`, `byte_A00524`, `byte_A00525`, `byte_A00526`, `byte_A00527`, `byte_A00529`, `byte_A00530`, `byte_A00531`, `byte_A00532`, `byte_A00533`, `byte_A00534`, `byte_A00536`, `byte_A00537`, `byte_A00539`, `byte_A00540`, `byte_A00541`, `byte_A00542`, `byte_A00543`, `byte_A00544`, `byte_A00545`, `byte_A00546`, `byte_A00547`, `byte_A00548`, `byte_A00549`, `byte_A00550`, `byte_A00551`, `byte_A00555`, `byte_A00556`, `byte_A00557`, `byte_A00558`, `byte_A00559`, `byte_A00560`, `byte_A00561`, `byte_A00562`, `byte_A00563`, `byte_A00564`, `byte_A00565`, `byte_A00566`, `byte_A00567`, `byte_A00568`, `byte_A00569`, `byte_A00570`, `byte_A00571`, `byte_A00604`, `byte_A00605`, `byte_A00607`, `byte_A00608`, `byte_A00609`, `byte_A00610`, `byte_A00611`, `byte_A00630`, `byte_A00700`, `byte_A00701`, `byte_A00702`, `byte_A00704`, `byte_A00705`, `byte_A00708`, `byte_A00B00`, `byte_A00B02`, `byte_A00B03`, `byte_A00B04`, `byte_A00B05`, `byte_A00B06`, `byte_ABAB09`, `byte_D8BC2C`, `byte_D8C47C`, `byte_D8C48C`, `byte_D8C49C`, `byte_D8C4BC`, `byte_D8C4CC`, `byte_D8C4CD`, `byte_D8C4DC`, `byte_D8C4DD`, `byte_D8C4EC`, `byte_D8C4ED`, `byte_D8C4FC`, `byte_D8C4FD`, `byte_D8C50C`, `byte_D8C50D`, `byte_D8C51C`, `byte_D8C51D`, `byte_D8C52C`, `byte_D8C53C`, `byte_D8C53D`, `byte_D8C54C`, `byte_D8C54D`, `byte_D8C55C`, `byte_D8C55D`, `byte_D8C56C`, `byte_D8C57C`, `byte_D8C57D`, `byte_D8C59C`, `byte_D8C59D`, `byte_D8C59E`, `byte_D8C5AC`, `byte_D8C5AD`, `byte_D8C5AE`, `byte_D8C5AF`, `byte_D8C5BC`, `byte_D8C5BD`, `byte_D8C5BE`, `byte_D8C5CC`, `byte_D8C5CD`, `byte_D8C5CE`, `byte_D8C5DC`, `byte_D8C5DD`, `byte_D8C5EC`, `byte_D8C5ED`, `byte_D8C61C`, `byte_D8C62C`, `byte_D8C62D`, `byte_D8C63C`, `byte_D8C63D`, `byte_D8C64C`, `byte_D8C65C`, `byte_D8C65D`, `byte_D8C65E`, `byte_D8C66C`, `byte_D8C66D`, `byte_D8C66E`, `byte_D8C67C`, `byte_D8C67D`, `byte_D8C67E`, `byte_D8C67F`, `byte_D8C68C`, `byte_D8C68D`, `byte_D8C68E`, `byte_D8C68F`, `byte_D8C690`, `byte_D8C69C`, `byte_D8C69D`, `byte_D8C69E`, `byte_D8C69F`, `byte_D8C6AC`, `byte_D8C6AD`, `byte_D8C6AE`, `byte_D8C6AF`, `byte_D8C6B0`, `byte_D8C6B1`, `byte_D8C6BC`, `byte_D8C6EC`, `byte_D8C6ED`, `byte_D8C6EE`, `byte_D8C6FC`, `byte_D8C6FD`, `byte_D8C6FE`, `byte_D8C70C`, `byte_D8C71C`, `byte_D8C71D`, `byte_D8C72C`, `byte_D8C72D`, `byte_D8C73C`, `byte_D8C73D`, `byte_D8C73E`, `byte_D8C74C`, `byte_D8C74D`, `byte_D8C75C`, `byte_D8C76C`, `byte_D8C77C`, `byte_D8C78C`, `byte_D8C78D`, `byte_D8C79C`, `byte_D8C79D`, `byte_D8C7AC`, `byte_D8C7BC`, `byte_D8C7CC`, `byte_D8C7CD`, `byte_D8C82C`, `byte_D8C82D`, `byte_D8C83C`, `byte_D8C84C`, `byte_D8C85C`, `byte_D8C85D`, `byte_D8C86C`, `byte_D8C86D`, `byte_D8C87C`, `byte_D8C88C`, `byte_D8C89C`, `byte_D8C89D`, `byte_D8C89E`, `byte_D8C8AC`, `byte_D8C8DC`, `byte_D8C8EC`, `byte_D8C8ED`, `byte_D8C8FC`, `byte_D8C8FD`, `byte_D8C8FE`, `byte_D8C8FF`, `byte_D8C90C`, `byte_D8C90D`, `byte_D8C92C`, `byte_D8C93C`, `byte_D8C94C`, `byte_D8C95C`, `byte_D8C95D`, `byte_D8C96C`, `byte_D8C96D`, `byte_D8C96E`, `byte_D8C96F`, `byte_D8C970`, `byte_D8C971`, `byte_D8C98C`, `byte_D8C9AC`, `byte_D8C9BC`, `byte_D8C9BD`, `byte_D8C9CC`, `byte_D8C9CD`, `byte_D8C9DC`, `byte_D8C9EC`, `byte_D8C9FC`, `byte_D8C9FD`, `byte_D8C9FE`, `byte_D8CA0C`, `byte_D8CA0D`, `byte_D8CA0E`, `byte_D8CA0F`, `byte_D8CA10`, `byte_D8CAAC`, `byte_D8CABC`, `byte_D8CACC`, `byte_D8CADC`, `byte_D8CB0C`, `byte_D8CB1C`, `byte_D8CB2C`, `byte_D8CB3C`, `byte_D8CB4C`, `byte_D8CB5C`, `byte_D8CB9C`, `byte_D8CBAC`, `byte_D8CBAD`, `byte_D8CBBC`, `byte_D8CBBD`, `byte_D8CBBE`, `byte_D8CBCC`, `byte_D8CBCD`, `byte_D8CBDC`, `byte_D8CBDD`, `byte_D8CBDE`, `byte_D8CBDF`, `byte_D8CBEC`, `byte_D8CBFC`, `byte_D8CC0C`, `byte_D8CC1C`, `byte_D8CC2C`, `byte_D8CC3C`, `byte_D8CC3D`, `byte_D8CC4C`, `byte_D8CC4D`, `byte_D8CC4E`, `byte_D8CC5C`, `byte_D8CC5D`, `byte_D8CC6C`, `byte_D8CC6D`, `byte_D8CC6E`, `byte_D8CC7C`, `byte_D8CC8C`, `byte_D8CC8D`, `byte_D8CCAC`, `byte_D8CCBC`, `byte_D8CCBD`, `byte_D8CCDC`, `byte_D8CCEC`, `byte_D8CCFC`, `byte_D8CD0C`, `byte_D8CD1C`, `byte_D8CD1D`, `byte_D8CD1E`, `byte_D8CD1F`, `byte_D8CD2C`, `byte_D8CD3C`, `byte_D8CD4C`, `byte_D8CD4D`, `byte_D8CD4E`, `byte_D8CD5C`, `byte_D8CD6C`, `byte_D8CD7C`, `byte_D8CD7D`, `byte_D8CD8C`, `byte_D8CDAC`, `byte_D8CDBC`, `byte_D8CDCC`, `byte_D8CDCD`, `byte_D8CDDC`, `byte_D8CDEC`, `byte_D8CE0C`, `byte_D8CE0D`, `byte_D8CE0E`, `byte_D8CE1C`, `byte_D8CE3C`, `byte_D8CE4C`, `byte_D8D0FC`, `byte_D8D0FD`, `byte_D8D0FE`, `byte_D8D0FF`, `byte_D8D10C`, `byte_D8D10D`, `byte_D8D11C`, `byte_D8D11D`, `byte_D8D12C`, `byte_D8D13C`, `byte_D8D13D`, `byte_D8D14C`, `byte_D8D14D`, `byte_D8D15C`, `byte_D8D15D`, `byte_D8D16C`, `byte_D8D16D`, `byte_D8D17C`, `byte_D8D17D`, `byte_D8D18C`, `byte_D8D18D`, `byte_D8D1BC`, `byte_D8D1BD`, `byte_D8D1BE`, `byte_D8D1BF`, `byte_D8D1CC`, `byte_D8D1CD`, `byte_D8D1CE`, `byte_D8D1CF`, `byte_D8D23C`, `byte_D8D40C`, `byte_D8D41C`, `byte_D8DAEC`, `byte_D8DAED`, `byte_D8DAEE`, `byte_D8DAEF`, `byte_D8DAF0`, `byte_D8DAF1`, `byte_D8DAF2`, `byte_DBA0AC`, `byte_DC7E3C`, `byte_DD8C3C`, `byte_DE5784`, `byte_DE5787`, `byte_DE578A`, `byte_DE578D`, `byte_DE5790`, `byte_DE5793`, `byte_DE5796`, `byte_DE5799`, `byte_DE579C`, `byte_DE579F`, `byte_DE5A34`, `byte_DE5A37`, `byte_DE5A3A`, `byte_DE5A3D`, `byte_DE5A40`, `byte_DE5A43`, `byte_DE5A46`, `byte_DE5A49`, `byte_DE5A4C`, `byte_DE5A4F`, `byte_DE93A8`, `byte_DE93A9`, `byte_17A7BBC`, `byte_17A7E84`, `byte_17A8EF5`, `byte_17A8EF6`, `byte_17A8EF7`, `byte_17A8EF8`, `byte_17A9927`, `byte_17A9931`, `byte_17A9932`, `byte_17A9933`, `byte_17A9935`, `byte_17A9936`, `byte_17A9938`, `byte_17A9944`, `byte_17A9945`, `byte_17A9947`, `byte_17A9948`, `byte_17A9949`, `byte_17A994A`, `byte_17A994B`, `byte_17A994C`, `byte_17A994D`, `byte_17A994F`, `byte_17AA91C`, `byte_17AAA2C`, `byte_17AB9C4`, `byte_17AFB04`, `byte_18953F0`, `byte_189598C`, `byte_18969C0`, `byte_1896AC1`


### word_（166）

`word_D8C484`, `word_D8C494`, `word_D8C4A4`, `word_D8C4B4`, `word_D8C4C4`, `word_D8C4D4`, `word_D8C4E4`, `word_D8C4F4`, `word_D8C504`, `word_D8C514`, `word_D8C524`, `word_D8C534`, `word_D8C544`, `word_D8C554`, `word_D8C564`, `word_D8C574`, `word_D8C584`, `word_D8C594`, `word_D8C5A4`, `word_D8C5B4`, `word_D8C5C4`, `word_D8C5D4`, `word_D8C5E4`, `word_D8C5F4`, `word_D8C604`, `word_D8C614`, `word_D8C624`, `word_D8C634`, `word_D8C644`, `word_D8C654`, `word_D8C664`, `word_D8C674`, `word_D8C684`, `word_D8C694`, `word_D8C6A4`, `word_D8C6B4`, `word_D8C6C4`, `word_D8C6D4`, `word_D8C6E4`, `word_D8C6F4`, `word_D8C704`, `word_D8C714`, `word_D8C724`, `word_D8C734`, `word_D8C744`, `word_D8C754`, `word_D8C764`, `word_D8C774`, `word_D8C784`, `word_D8C794`, `word_D8C7A4`, `word_D8C7B4`, `word_D8C7C4`, `word_D8C7D4`, `word_D8C834`, `word_D8C844`, `word_D8C854`, `word_D8C864`, `word_D8C874`, `word_D8C884`, `word_D8C894`, `word_D8C8A4`, `word_D8C8B4`, `word_D8C8C4`, `word_D8C8D4`, `word_D8C8E4`, `word_D8C8F4`, `word_D8C904`, `word_D8C914`, `word_D8C934`, `word_D8C944`, `word_D8C954`, `word_D8C964`, `word_D8C974`, `word_D8C984`, `word_D8C994`, `word_D8C9A4`, `word_D8C9B4`, `word_D8C9C4`, `word_D8C9D4`, `word_D8C9E4`, `word_D8C9F4`, `word_D8CA04`, `word_D8CA14`, `word_D8CA24`, `word_D8CAB4`, `word_D8CAC4`, `word_D8CAD4`, `word_D8CAE4`, `word_D8CAF4`, `word_D8CB04`, `word_D8CB14`, `word_D8CB24`, `word_D8CB34`, `word_D8CB44`, `word_D8CB54`, `word_D8CB64`, `word_D8CB74`, `word_D8CB84`, `word_D8CB94`, `word_D8CBA4`, `word_D8CBB4`, `word_D8CBC4`, `word_D8CBD4`, `word_D8CBE4`, `word_D8CBF4`, `word_D8CC04`, `word_D8CC14`, `word_D8CC24`, `word_D8CC34`, `word_D8CC44`, `word_D8CC54`, `word_D8CC64`, `word_D8CC74`, `word_D8CC84`, `word_D8CC94`, `word_D8CCA4`, `word_D8CCB4`, `word_D8CCC4`, `word_D8CCD4`, `word_D8CCE4`, `word_D8CCF4`, `word_D8CD04`, `word_D8CD14`, `word_D8CD24`, `word_D8CD34`, `word_D8CD44`, `word_D8CD54`, `word_D8CD64`, `word_D8CD74`, `word_D8CD84`, `word_D8CD94`, `word_D8CDA4`, `word_D8CDB4`, `word_D8CDC4`, `word_D8CDD4`, `word_D8CDE4`, `word_D8CDF4`, `word_D8CE04`, `word_D8CE14`, `word_D8CE24`, `word_D8CE34`, `word_D8CE44`, `word_D8CE54`, `word_D8CE64`, `word_D8D104`, `word_D8D114`, `word_D8D124`, `word_D8D134`, `word_D8D144`, `word_D8D154`, `word_D8D164`, `word_D8D174`, `word_D8D184`, `word_D8D194`, `word_D8D1A4`, `word_D8D1B4`, `word_D8D1C4`, `word_D8D1D4`, `word_D8D244`, `word_D8D414`, `word_D8D424`, `word_D8DAF4`, `word_A00232`, `word_A00552`, `word_A00572`


### stru_（113）

`stru_56A620`, `stru_56A6B4`, `stru_56A784`, `stru_56A9BC`, `stru_56AA84`, `stru_56AA90`, `stru_56AAD8`, `stru_56AB34`, `stru_56AB9C`, `stru_56ABC4`, `stru_56ABE0`, `stru_56ABEC`, `stru_56AC08`, `stru_56AC20`, `stru_56AC4C`, `stru_56ACB8`, `stru_56ACD8`, `stru_56ACFC`, `stru_56AD20`, `stru_56AD88`, `stru_56ADAC`, `stru_56AE2C`, `stru_56AE84`, `stru_56AEA4`, `stru_56AEC8`, `stru_56AF80`, `stru_56AFA4`, `stru_56AFD4`, `stru_56B018`, `stru_56B050`, `stru_56B094`, `stru_56B0B4`, `stru_56B100`, `stru_56B120`, `stru_56B140`, `stru_56B19C`, `stru_56B1DC`, `stru_56B364`, `stru_56B394`, `stru_56B5CC`, `stru_56B820`, `stru_56B850`, `stru_56B90C`, `stru_56BA30`, `stru_56C590`, `stru_56D618`, `stru_56E170`, `stru_56E190`, `stru_56F29C`, `stru_56F36C`, `stru_56F37C`, `stru_56F3B8`, `stru_56F3C0`, `stru_56F404`, `stru_56F450`, `stru_56F4B0`, `stru_56F508`, `stru_56F580`, `stru_56F5D8`, `stru_56F5E4`, `stru_56F62C`, `stru_56F668`, `stru_56F674`, `stru_56F710`, `stru_56F71C`, `stru_56F758`, `stru_56F7BC`, `stru_56F7C8`, `stru_56F824`, `stru_56F86C`, `stru_56F878`, `stru_56F8C0`, `stru_56F8CC`, `stru_56F914`, `stru_56F920`, `stru_56F96C`, `stru_56F978`, `stru_56F9D0`, `stru_56F9DC`, `stru_56FA24`, `stru_56FA30`, `stru_56FA7C`, `stru_56FA88`, `stru_56FAD0`, `stru_56FADC`, `stru_56FB28`, `stru_56FB70`, `stru_56FD78`, `stru_5704A8`, `stru_5704C8`, `stru_570500`, `stru_570538`, `stru_57058C`, `stru_5705D0`, `stru_570630`, `stru_5706CC`, `stru_5706EC`, `stru_570728`, `stru_57076C`, `stru_570794`, `stru_570830`, `stru_5708CC`, `stru_570A04`, `stru_570A24`, `stru_570A58`, `stru_60BDC8`, `stru_C0A360`, `stru_17A7B90`, `stru_17A7BA0`, `stru_17A7BB0`, `stru_17AB828`, `stru_17B3EB0`, `stru_17B3ED8`


### asc_（79）

`asc_5736A8`, `asc_5736C8`, `asc_5C9190`, `asc_5D41EC`, `asc_5D54E0`, `asc_5D8938`, `asc_5D893C`, `asc_5D8940`, `asc_5D8944`, `asc_5D8948`, `asc_5D89F0`, `asc_5D89F8`, `asc_5D8B80`, `asc_5D8E20`, `asc_5D8E30`, `asc_5D8E3C`, `asc_5D8E48`, `asc_5D8EB0`, `asc_5D8EB8`, `asc_5D8EC0`, `asc_5D8F28`, `asc_5D8F30`, `asc_5D8F38`, `asc_5D8F40`, `asc_5D8F48`, `asc_5D8F50`, `asc_5D8F58`, `asc_5D8F60`, `asc_5D8F68`, `asc_5D8F70`, `asc_5D8F78`, `asc_5D8F80`, `asc_5D8F88`, `asc_5D8F90`, `asc_5D8F98`, `asc_5DBFB0`, `asc_5DBFD0`, `asc_5DC254`, `asc_5DEA3C`, `asc_5DEA64`, `asc_5DEA8C`, `asc_5DEAB0`, `asc_5DEAD4`, `asc_5DEAFC`, `asc_5DEB20`, `asc_5DEB44`, `asc_5DEB68`, `asc_5DEB90`, `asc_5DEBB4`, `asc_5DEBDC`, `asc_5DEC04`, `asc_5DEC2C`, `asc_5DEC54`, `asc_5DEC7C`, `asc_5DECA8`, `asc_5DECD4`, `asc_5DECFC`, `asc_5DEF18`, `asc_5DEF44`, `asc_5DEF70`, `asc_5DF320`, `asc_5DF348`, `asc_5DF370`, `asc_5DF394`, `asc_5DF3BC`, `asc_5DF3E4`, `asc_5DF408`, `asc_5DF42C`, `asc_5DF450`, `asc_5DF59C`, `asc_5DF6AC`, `asc_5DF6D0`, `asc_5DF6F4`, `asc_5DF718`, `asc_5DF73C`, `asc_5E2A38`, `asc_5E2A3C`, `asc_5E9090`, `asc_5F9D04`


### unk_（7）

`unk_5D3C6C`, `unk_A00320`, `unk_D8B628`, `unk_D8B7B0`, `unk_D8C338`, `unk_D92894`, `unk_DE54EC`


### other（782）

`RegOpenKeyA`, `RegSetValueExA`, `RegOpenKeyExA`, `RegCreateKeyExA`, `RegCloseKey`, `RegQueryValueExA`, `__imp_DirectInput8Create`, `lstrcmpA`, `lstrlenA`, `FindNextFileA`, `FindFirstFileA`, `GetModuleFileNameA`, `GetTickCount`, `lstrcatA`, `GetDriveTypeA`, `VirtualAlloc`, `VirtualFree`, `Sleep`, `GetPrivateProfileStringA`, `lstrcpyA`, `FormatMessageA`, `LocalFree`, `CreateDirectoryA`, `FindClose`, `SetStdHandle`, `GetCommandLineA`, `FlushFileBuffers`, `GetStringTypeW`, `LoadLibraryA`, `GetProcAddress`, `IsProcessorFeaturePresent`, `OutputDebugStringA`, `HeapAlloc`, `GetModuleHandleA`, `__imp_RtlUnwind`, `RaiseException`, `HeapFree`, `GetLastError`, `CloseHandle`, `GetLocalTime`, `CreateFileA`, `GetStartupInfoA`, `GetFileType`, `ExitProcess`, `HeapDestroy`, `GetVersion`, `HeapReAlloc`, `IsBadWritePtr`, `HeapCreate`, `GetCurrentProcess`, `HeapSize`, `TerminateProcess`, `SetFilePointer`, `SetHandleCount`, `SetUnhandledExceptionFilter`, `GetStringTypeA`, `IsBadCodePtr`, `IsBadReadPtr`, `GetEnvironmentStringsW`, `GetEnvironmentStrings`, `FreeEnvironmentStringsW`, `FreeEnvironmentStringsA`, `UnhandledExceptionFilter`, `SetEndOfFile`, `LCMapStringW`, `ReadFile`, `GetOEMCP`, `GetACP`, `GetCPInfo`, `WriteFile`, `GetStdHandle`, `LCMapStringA`, `MultiByteToWideChar`, `WideCharToMultiByte`, `MessageBoxA`, `UpdateWindow`, `DefWindowProcA`, `ShowWindow`, `LoadCursorA`, `FindWindowA`, `PostQuitMessage`, `GetMessageA`, `IsWindow`, `SetWindowsHookExA`, `GetKeyState`, `GetActiveWindow`, `UnhookWindowsHookEx`, `TranslateMessage`, `CallNextHookEx`, `PeekMessageA`, `EndDialog`, `DispatchMessageA`, `EnableWindow`, `SendMessageA`, `SetWindowPos`, `GetDlgItem`, `CreateDialogParamA`, `SetActiveWindow`, `DestroyWindow`, `SetRect`, `PtInRect`, `RegisterClassA`, `SystemParametersInfoA`, `AdjustWindowRect`, `CreateWindowExA`, `SetCursor`, `GetCursorPos`, `SetCursorPos`, `timeGetTime`, `ArgList`, `pszAction`, `flt_56AB18`, `flt_56AB7C`, `dwVal2`, `nData`, `aCbdataPal3Soft`, `aUiGamemainuiSt`, `nVal5`, `lpFileName`, `flt_56FD04`, `fVal`, `nVal1`, `bVisible`, `animId`, `flt_56FFA8`, `flt_570054`, `index`, `aPal3logTxt`, `aStringTooLong`, `aInvalidStringP`, `SubKey`, `aDisabled3dxpsg`, `aDisablepsgp`, `aD3dxWarnD3dxRe`, `aD3dxWarnLeastZ`, `aD3dxWarnAnAllo`, `OutputString`, `ProcName`, `ModuleName`, `aE000`, `SrcStr`, `aRuntimeErrorPr`, `aProgramNameUnk`, `aGetlastactivep`, `aGetactivewindo`, `aMessageboxa`, `LibFileName`, `a1Qnan`, `a1Inf`, `riidltf`, `ValueName_0`, `crt_initterm`, `crt_initterm_0`, `First`, `Last`, `crt_initterm_1`, `crt_initterm_2`, `crt_initterm_3`, `crt_initterm_4`, `Format`, `aGfxscriptSprit`, `aBasedataSystem`, `aSS`, `Mode`, `aWd003`, `aObjectG03Cvd`, `aObjectG02Cvd`, `aCouldNotAlloca_0`, `msg`, `aGameCreateOk`, `aSBulidSS`, `a163941`, `aEffectSnowTga`, `a03d`, `aWindowCreateFa`, `aRate`, `aDepthbits`, `aColorbits`, `aHeight`, `aDisplay`, `param_2`, `param_1`, `aRegisterclassF`, `WindowName`, `aScursor`, `aMotionblur`, `aSync`, `aXmusic`, `aXsnd`, `aSoftcursor`, `CmdLine`, `aMisc`, `aS`, `aSoftwareSoftst`, `aSGameA`, `aWriteRegError`, `szCaption`, `aExceptionInitC`, `aFivemagic`, `tex`, `pszRoleDir`, `aGetmoney`, `aLossmoney`, `name`, `aWe015`, `aEffectGbpartic`, `aYlfSS`, `pszOpt1`, `pszOpt2`, `aTagWeapon2`, `aTagWeapon1`, `aOver`, `pszMsgName`, `aOutdist`, `aRoleSSTga`, `aS4`, `aGetitem`, `aGetexp`, `aS3`, `aWeaponSSSTga`, `aWeaponSSPol`, `aSndWe022CWav`, `aSndWe021CWav`, `dir`, `filename`, `aViewm`, `aGfxscriptShado_0`, `aGfxscriptShado`, `aN05`, `aQ02`, `a1n07a`, `aM26`, `aSSLgt`, `aSSCvd`, `aSSPol_0`, `aS1SPol`, `aSSNav`, `aXmouse`, `aSScn`, `aM02`, `aSSce`, `aQ08p`, `aQ08f`, `pszBuf`, `aM25`, `aM20_0`, `aM19_0`, `a4_0`, `aObjectS`, `aItemSSPol_0`, `aSS_1`, `aSndSWav`, `aLessweight`, `aM09`, `aNothing`, `aAddluck`, `aAddspeed`, `a368`, `aNotmoney`, `aThrow0`, `aThrow100`, `aThrow10`, `aThrow1`, `aChestNotopen`, `aChestFailed`, `aObjectWz20DCvd`, `aPol`, `aCvd`, `aM22`, `a3`, `aM15`, `a2`, `aG01Cvd`, `a3_0`, `aM22_0`, `pszName2`, `lpDefault`, `aPal3lang`, `aBegin`, `aBigmapScriptLo`, `aUiBigmapBigmap`, `aSystemScriptLo`, `pszName`, `aScriptSysInitF`, `pszFileName`, `aSS_5`, `aChangqing`, `aZixuan`, `aLongkui`, `aXuejian`, `aJingtian`, `String1`, `a13i2`, `a14i1`, `a15b1`, `a15c1`, `a15h1`, `aRemoveteam`, `aAddteam`, `aLoseitem`, `a106`, `aAddskill`, `aM08`, `aD1`, `aC1`, `aB1`, `aA1`, `aD_5`, `aC_0`, `aB`, `aA`, `aCaptionSTga`, `aMovieSBik`, `aEnd`, `aMovieB`, `szSubKey`, `szValueName`, `pTemplate`, `aM16`, `aSDTga`, `aS_2`, `pData`, `String2`, `aQ07`, `aDatascriptScen`, `aSSS_0`, `aMId`, `aGStory`, `aNSDS_0`, `aSec1`, `a13i2_0`, `a14i1_0`, `a15b1_0`, `a15c1_0`, `a15h1_0`, `aSGameC`, `aSGameB`, `aUiEmoteEm02dTg`, `aUiDlgSelbkTga`, `aUiDlgHeadbkTga`, `aUiGameoverDiTg`, `aUiSceneTimepTg`, `aUiSceneTimebkT`, `aUiSceneTimeclo`, `aUiFlexDlg`, `aSeldlg`, `aUiSceneFaceHpT`, `aUiSceneFaceMpT`, `aUiSceneFaceBkT`, `aUiSceneFaceFac`, `aUiSceneMapComp`, `aUiSceneMapBase`, `aUiFlexMap`, `aP`, `aSNSNS`, `aSNSNSNS`, `aUiGamemainuiSy_3`, `aUiGamemainuiSy_0`, `aUiGamemainuiSy`, `aUiGamemainuiSy_5`, `aUiGamemainuiSy_16`, `aNS_3`, `aNS_0`, `aSavePal304dJpg`, `aSS_4`, `aSD`, `aS02d02d02d`, `aSoftwareSoftst_0`, `aSeek`, `a13i2_1`, `a14i1_1`, `a15b1_1`, `a15c1_1`, `a15h1_1`, `aMovieSBik_0`, `aSt_0`, `aAcptquantum`, `aItemId`, `aS10`, `aSD_4`, `aSD_3`, `aSD_2`, `aSD_1`, `aSD_0`, `aS_1`, `aSS_8`, `aItemSSPol`, `aNone`, `aNum1`, `aPrice`, `aName`, `aSSS`, `aNS_4`, `aSD_10`, `aItemSSTga`, `aSSSS`, `aCombatDataCoul`, `aSmelt`, `aBone`, `szFilename`, `aSubgameHocksho_1`, `aUiFlexNote`, `aNS_5`, `aUiGamemainuiJu`, `aUiGamemainuiJu_23`, `aUiGamemainuiJu_22`, `aUiGamemainuiJu_9`, `aUiGamemainuiJu_4`, `aUiGamemainuiJu_3`, `aUiGamemainuiJu_1`, `a02d02d02d`, `aUiGamemainuiJu_21`, `aUiGamemainuiJu_20`, `aUiGamemainuiJu_19`, `aUiGamemainuiJu_18`, `aUiGamemainuiJu_17`, `aUiGamemainuiJu_16`, `aUiGamemainuiJu_15`, `aUiGamemainuiJu_14`, `aUiGamemainuiJu_13`, `aUiGamemainuiJu_12`, `aUiGamemainuiJu_11`, `aUiGamemainuiJu_10`, `aD_4`, `aSD_8`, `fVal2`, `aUiGamemainuiLi_2`, `aUiGamemainuiLi_1`, `aUiGamemainuiLi_4`, `aUiGamemainuiLi_3`, `aNS_6`, `aDD`, `aNS`, `aSSSN`, `aNNSSSDSN`, `aD_0`, `aNNNS`, `aSDN`, `aPercent`, `aCom3`, `aCom2`, `aCom1`, `aUsetimes`, `aLv`, `aNSNS`, `aNS_2`, `aD_3`, `aD_2`, `aD_1`, `aSS_6`, `aNSS`, `aNSSSNNS`, `aSS_7`, `aSNS_0`, `aSND`, `aSDSDSDSD`, `aGu`, `aSSSS_0`, `aNNS`, `aNSNS_0`, `aSS_3`, `aSD_5`, `aN`, `aSS_2`, `pszPath`, `aUiGamemainuiSw`, `aUiGamemainuiPa_0`, `aUiGamemainuiPa_1`, `aNNSDNSS`, `aQ14`, `aNNS_1`, `aNNS_0`, `aNSNS_1`, `aUiGamemainuiSy_14`, `aUiGamemainuiSy_13`, `aUiGamemainuiSy_12`, `aUiGamemainuiSy_11`, `aUiGamemainuiSy_9`, `aUiGamemainuiSy_7`, `aUiGamemainuiSy_19`, `aM05`, `aM04`, `aDS_1`, `aGfxscriptGeomG`, `aGfxscriptGlowG`, `aEffectscnLampL`, `aGfxscriptAddit`, `aEffectStonePol`, `aNotSupportedFi`, `aInfo`, `Text`, `Caption`, `aEffectGbpartic_0`, `aLockBackBuffer`, `aGfxscriptGeomF`, `aCouldNotMalloc_1`, `aCouldNotMalloc_0`, `aCouldNotMalloc`, `aFewOfNodeInMet`, `aGfxscriptAlpha_0`, `aGfxscriptAddit_0`, `aGfxscriptAlpha`, `aBink`, `aShock`, `nGroup`, `aMeteor`, `aExplosive`, `aGrid`, `aCallback`, `aModel`, `aCylinder`, `pTarget`, `aAction`, `aQuad`, `pSrc`, `roleIdx`, `index_0`, `aDatascriptComb`, `aPal3CombatSyst`, `aSpeed12f`, `ppUI`, `aStopped`, `a03d03d`, `aSBuildSSReleas`, `a164229`, `aBasedataCbscen`, `a03dS`, `aY`, `a15f`, `aSmp`, `aSgp`, `aShp`, `aSid`, `AppName`, `KeyName`, `aDS`, `aWarning`, `a12f`, `aEmpty`, `a02f`, `aO`, `aLevel`, `aFailToCreateWe`, `aGpfullD`, `aSsleepD`, `aPoisonD`, `aShplowD`, `aDyingD`, `aSCombatdialog`, `aZ39`, `aD02d`, `aNewFailedAtCre`, `aEnemysneakatta`, `aWesneakattacke`, `aSD_6`, `aWitch`, `aMoney`, `aFleefail`, `aSSDS`, `aLevelup`, `aSSD`, `aSDS_0`, `aGetitem_0`, `aSSS_1`, `aMastered`, `aSSSDS`, `aRoll`, `aPitch`, `aEditorcamD`, `aCamFovF`, `aCamYawFPitchFR`, `aCamXFYFZF`, `aCouldnTOpenCbC`, `FileName`, `aGfxscriptGeomD_0`, `aGfxscriptGeomD`, `aCouldnTOpenEff_0`, `aCbdataEfflinke`, `aCouldnTOpenCbE_0`, `aFlydown`, `aFlyup`, `aPause`, `a203`, `aRoleSSIni`, `aWe011b`, `aWe011`, `aZ02d`, `aWe014`, `aWe013`, `aWe012`, `aCouldnTCreateT`, `aGfxscriptAddit_1`, `aItemSSSTga`, `aDS_0`, `aCbsceneSSLgt`, `aCbsceneSSCvd`, `aCbsceneSSPol`, `aRoleDZ`, `aRoleDX`, `aRolepos`, `aFivelineup`, `aEnemyfivelineu`, `aRadius`, `nVal3`, `aRoleDXFZFRotF`, `aEffectTimerF`, `aEffectObjectsD`, `aDeltatimeF`, `aTimefundF`, `aTimesOfCombatD`, `aThreadDStageta`, `aS_2_0`, `aWt`, `aRb`, `aNSSS`, `aNSS_1`, `aNSS_0`, `aNSDS`, `aHlE`, `aSale`, `aResume`, `aLoPeriodplus`, `aSD_11`, `aHockshopGut`, `aSubgameHocksho`, `aSubgameApprais_17`, `aUiGamemainuiPa_2`, `pszTexBase`, `aSSPol`, `aNNSNN`, `aNNSS`, `aNNSDNSDNSDN`, `aNS_7`, `aSubgameApprais`, `aSNSN`, `aSD_7`, `aNNSDSNSD`, `aSubgameEncampm`, `aSubgameEncampm_3`, `pszModelName`, `aSubgameEncampm_5`, `aSSSD`, `aNSS10`, `aNSS_2`, `aFFF`, `aSUd`, `aR`, `aSSDPol`, `aBasedataSkeePa`, `aSubgameSkeeSke`, `aObstruct`, `pszFilename`, `lpString2`, `aSubgameSkeeWea`, `aSubgameApprais_0`, `aN_0`, `aNSSNNS`, `aNSD`, `aNSSNNSN`, `pszModel1`, `a1`, `PathName_0`, `aSNS`, `aRoleS02dIni`, `aSavePal02dArc`, `PathName`, `aConsoleErrorCo`, `aBadCommandOrFi`, `aSD_9`, `aFv`, `desc`, `aExceptionS`, `aSDS`, `aSDSS`, `aLogAtS`, `aS_0`, `aSLogAt`, `aEnginelogTxt`, `aAt`, `aGfxscriptSkybo`, `aDatascriptMusi`, `aMusicSMp3`, `aScene`, `aCombat`, `aLuLuMp3`, `lpString1`, `aTName`, `aEndKey`, `aEndfile`, `Delimiter`, `aGfxscriptGeomN`, `aGfxscriptUiAdd`, `aGfxscriptUiAlp`, `aGfxscriptUiPar`, `aGfxscriptUiTex_0`, `aGfxscriptUiTex`, `aGfxscriptUiNot_0`, `aGfxscriptUiNot`, `aGfxscriptUiTlG`, `aC`, `aPal3Exception`, `aPal3`, `aPleaseInsertDi`, `aSmovie`, `aSoftwareSoftst_1`, `ValueName`, `__ctype`, `cbMultiByte`, `jpt_55C6DD`, `p_WORD`, `hInstance`, `gfxMgr`, `Default`, `nIndex`, `KEEP_dword_0205C`, `nVal`, `pPos`, `p_DWORD`, `Block`, `nVal4`, `p_BYTE`, `Destination`, `szText`, `Buffer`, `flt_17A8E68`, `nID`, `pfVal`, `formal`, `dwInitParam`, `pnVal`, `fBladeTime`, `uType`, `flt_17AD598`, `Source`, `Data`, `Filename`, `Str`, `lp`, `lpTopLevelExceptionFilter`, `MessageBoxA_0`, `GetActiveWindow_0`, `GetLastActivePopup`, `Count`, `CodePage`, `Locale`, `uNumber`, `lpMem`, `hHeap`, `aUiGamemainuiCo_1`, `aUiGamemainuiCo_2`, `aUiGamemainuiCo_3`, `aUiGamemainuiCo_4`, `aUiGamemainuiEq`, `aUiGamemainuiCo_5`, `aUiGamemainuiCo_6`, `aUiGamemainuiCo_0`, `aUiGamemainuiSt_0`, `aGenuineintel`, `aAuthenticamd`, `aUnknownvendr`, `aUnknownExcepti`, `aMicrosoftVisua`, `a1Ind`, `a1Snan`, `arr`, `aDProjectPal3Co`, `aDProjectPal3Co_0`, `aDProjectPal3Co_6`, `aTooManyCharact`, `aUiCombatContro_6`, `aUiCombatContro_5`, `aUiCombatContro_4`, `aUiCombatContro_7`, `aUiCombatContro_3`, `aUiCombatContro_2`, `aUiCombatContro_1`, `aUiCombatContro_0`, `aUiCombatContro_8`, `aDProjectPal3Co_7`, `pElem`, `gbVec3D_ctor`, `gbVec3D_Normalize`


## §D 尺寸不可证清单（5 条）

- _todo_006 (ARC_RoleAtt:0x6, int)
- _todo_730 (PalScript:0x728, unsigned int)
- _todo_35c (PalScriptSlotStateOverlay:0x1d0)
- m_nField_13AC (PalScriptMgr:0x13b0, int, N28 偏移别名)
- _tail_000 (EffMultiPassNode:0x0, 尾部字节无访问点)

## 7 边界

- 只新增本 doc；pipeline/annotations/globals/asm 零改。
- 数字均为 2026-12-08 19:3x 现场读数，命令在 §0；`check` 尾行原文见 §0。
