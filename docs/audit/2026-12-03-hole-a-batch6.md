# A 类洞第 6 批：候选筛选、试落与回退（2026-12-03）

## 0 结论先行
本批**净落地 0 处**，树回到干净基线：`2026-12-03T07:06:18`，229 / ok 182 / fail_own 47 / sum(errors) 451；`check` = `0 new errors + 19 frozen(advisory), 110 warnings — PASS`；`char _gap_*` 声明 1155 条 / 139220 字节（与 #337 收口值相同）。

结论不是"没找到候选"，而是：按「≥2 访问站点 + 类型可判 + 不破布局」筛出的候选在现证据下落地都会破坏读数或布局，按 lead 裁决 A 如实交 0 落地 + 排除理由。

## 1 已落地清单（防重，前五批）
| 批次 | 类:偏移 |
|---|---|
| #323 | UIRoleDialog:0x548/0x54c/0x550；Scene:0x78654；UIManager:0x10；RoleSystem:0x624；CEffGroupNode:0x5c；PalScriptMgr:0x128；UI3DModelNode:0xe8/0xec |
| #331 | LineupUI 四 RECT 族；StateUI 四 RECT 族；ScriptVM 六字段（0x38 因 lint 删除） |
| #334 | UISceneMap int[25]；UIFrameContainer int[13] 等 12 处 |
| #335 | CCBRoleState 0x68/0x50/0x54/0x60/0x120；UIScenePanel 0x48/0x4c/0x68/0x6c/0x70/0xd4/0x3798 |
| #337 | CCBStage 0x48/0x4c；CEffModel 0x34；SwordUI 0x5554/0x5558/0x555c/0x5560/0x5564；UICoverFrm 0x48；CEffMgr 0xa91c；UIGameFrm 0x4c/0x8c |

## 2 候选与试落（10 处，全部回退）
### 2.1 CEffMgr 0x0–0x18（7 处）
PDB `CEffMgr`：`m_pDisplay gbGfxManager*@0x0`、`m_pCBSystem CCBSystem*@0x4`、`m_pAdditiveBlendNoZ gbRenderEffect*@0x8`、`m_pAlphaBlendNoZ@0xc`、`m_pAdditiveBlend@0x10`、`m_pAlphaBlend@0x14`、`m_pCam gbCamera*@0x18`。当前头文件 `char _gap_000[2332] // +0x0`。

落地后实测 `2026-12-03T06:59:17`：229 / **181** / 48 / 453，`CEffMgr.cpp` 新增 2 条：
```
848: error C2065: '_E68' : undeclared identifier
975: error C2070: 'sizeof' : illegal operand
```
→ 回退。

### 2.2 PalScript 0x4/0x8/0x18（3 处）
PDB `m_pinst scScriptInstance*@0x4`、`m_waitobj PtrArray@0x8`、`m_CamObj PtrArray@0x18`；站点 `0x40101a 89 46 04`、`0x40101d 89 46 08`、0x401097（esp+0x18 槽）。落地后 `2026-12-03T06:52:15`：229 / 181 / 48 / 454，`PalScript.cpp` **25 条**新增，代表：
```
477: error C2110: pointer can only be subtracted from another pointer
636: error C2664: 'CopyFrom' : cannot convert parameter 2 from 'char [5]' to 'unsigned long *'
642: error C2664: 'CopyFrom' : cannot convert parameter 1 from 'int *' to 'char *'
```
→ 回退。

### 2.3 回退与干净态
```
cp /tmp/effmgr_before.json data/annotations/structs/CEffMgr.json
cp /tmp/palscript_before.json data/annotations/structs/PalScript.json
python3 tools/run_apply_export_idalib.py   # RC=0
python3 pipeline/cli.py codegen all --skip-probe  # RC=1 链尾旧基线，cpp=229
python3 pipeline/probe_compile.py all
```
回退后读数见 §0。

## 3 33 条候选里 23 条排除理由分类
| 类别 | 数量 | 代表 | 判定依据 |
|---|---|---|---|
| PDB 与现注解整体错位 | 11 | GRPinput `m_keyRaw` PDB0x176 vs 注解0x178；UIProgressBar PDB `m_ProgressRc@0x4c` vs 注解0x48；UIScrollBar PDB 0xac/0xb0 vs 注解0x9c/0xa0 | 前移 2–16B；硬填会覆盖既有成员，`binary_size` 与布局双破 |
| 落库引出新编译错 | 8 | CEffMgr 7 指针、PalScript `m_pinst` | 实测 181/453、181/454，见 §2 |
| 类型不可判/复合类型缺定义 | 3 | CEffMgr `m_EffClass tagEffClass[32]`、`m_EffObjType tagEffObjType[2048]`、`m_EffGroup tagEffGroup[1024]` | 类型 size 未在 `ida_types` 确认；试落 `tagEffClass[32]` 时读数曾掉到 163/486 |
| 与既有成员同偏移（union 视图） | 1 | `m_EffObjType@0x0` 与 7 指针同址 | PDB 导出把 union 各视图都写成 offset 0，不能当同一结构顺序成员 |

## 4 未覆盖
- 未能证明任何一个 A 类洞在现结构下可安全落 12 处；需要先修 `pipeline/gen` 对这些 PDB 类型的发射（复合类型、前置声明、成员命名后的表达式类型），或改由 B 类/类型错配批次补量。
- 受并发窗口影响，06:39–07:0x 曾出现 163/181 读数；最终以 07:06:18 的干净重跑为准。

## 5 复跑命令
```
python3 pipeline/cli.py check
python3 pipeline/probe_compile.py all
python3 tools/run_apply_export_idalib.py
```
