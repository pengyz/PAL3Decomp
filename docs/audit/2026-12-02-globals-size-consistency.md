# globals 尺寸文本一致性审计（binary_size ↔ 类型宽度）

- 任务：#171（`tsk_01M8N08JJGH1SNM3Z53NNW`）
- 产物：本文件 + `data/status/globals_size_consistency_20261202.json`
- 边界：**零落地**——未改 `data/annotations/`、未跑 apply/export/codegen/probe/match；本卡只新增两份文件。
- 读入现场：`data/annotations/globals.json`（2,433 条，sha256 `ae1260e0…`，mtime 2026-11-30 09:15:06，工作树带 #170 未提交改动）；`data/annotations/structs/*.json` 当刻版本。**排除 `0x00dbaf10 g_UISceneMapDlg`**（#170 在改；读入时已是 `binary_size=1108`、`overlaps_with` 为数组）。

## 1. 口径

逐条判定规则（与 JSON `meta.totals` 同口径）：

1. 只比较「`type` 解析为一个同名 struct JSON」的条目；解析规则：`type` 为单个标识符、不含 `*`/`[`/空格/`const`。
2. 比较 `globals[addr].binary_size` 与 `structs[type].binary_size`（两级尺寸），差值为「结构体尺寸 − 全局尺寸」。
3. 本表剔除 `0x00dbaf10`（#170 在改）后 2,432 条；结构型 43 条（6 条有 `binary_size`：5 等 1 不等；37 条无 size）；**结构型之外 2,389 条**按显式规则四分类：标量 **2,079** 条、数组 **207** 条、指针 **99** 条、`const`/复合表达式 **4** 条（规则：type 含 `[`=数组、含 `*`=指针、含 `(` 或 `const`=复合、其余=标量）。
4. 结果（本表剔除 #170 那条后）：**可比较的结构体型 global 共 6 条**（5 条相等 + 1 条不等）；未写 `binary_size` 共 37 条（无法比较，归 C）。全量含 `0x00dbaf10` 时为 7 条（6 等 + 1 不等），与 seq1 口径一致。

## 2. 全量清单（不等项，1 条）

| address | name | type | global binary_size | struct binary_size | 差值 |
|---|---|---|---|---|---|
| `0x00dba260` | `g_UIListBoxDlg` | `UIListBox` | 1208 | 72 | −1,136 |

其余 **5** 条结构体型且有 `binary_size` 的条目全部相等（`g_ScreenMode` 1835912、`g_RoleSystemMain` 8704、`g_CCBEditorInst` 9624、`g_RoleSystemCombat` 8704、`g_ActorSaveData` 820；JSON `totals.struct_typed_with_size=6` 中有 1 条是不等项 `g_UIListBoxDlg`，另 1 条 `0x00dbaf10` 被剔除）。

## 3. 三分类

### A 需改（0 条）

判据：类型解析明确、结构体尺寸有 A/B 级证据、且无身份歧义。

**0 条。** 唯一的不等项不能进 A，理由见 C-1：#127 明确「72 是 `0x43dcd0`（vtable `0x56ad20`，末写 `[esi+0x44]`）的指令支持尺寸；`0x43dfc0`（vtable `0x56ad40`，写至 `[esi+0x4b4]`）是另一个类，size ≥ 0x4B8=1208」，而 **`UIListBox` 这个名字绑哪一类仍未裁决**（`docs/audit/2026-12-01-uilistbox-1288-evidence.md:14`）。把全局 `binary_size` 从 1208 改 72 等于断言该切片是 72B 类；但该切片是 `UIGameFrm+0x290` 容器段、实际对象宽 1208（与全局声明一致）⇒ 这不是「尺寸文本笔误」，先要裁类型名。

### B 形态问题（1 条）

判据：字段形态导致比较/门禁失效，而非尺寸本身错。

| address | name | 形态 | 最小修法 | 风险 |
|---|---|---|---|---|
| `0x00dbb364` | `g_CCBEditorInst` | `overlaps_with` 是字符串 `'g_gamefrm'` | 改成数组 `['g_gamefrm']` | 不改类型/尺寸，仅形态；不影响 check 门槛 |

说明：`0x00dba260 g_UIListBoxDlg` 也是字符串形态，但主分类归 C（先裁身份，再一并改数组）。字符串形态为何是问题见 #168：check 端对字符串做 `set(str)` 永不匹配，告警会被冻结而不是消除（`docs/audit/2026-12-02-uiscenemap-1108-landing.md` 的 34→33 先例）。

### C 证据不足（38 条 = 1 + 37）

**C 类前三例**：

| address | name | type | global size | struct size | 为什么归 C |
|---|---|---|---|---|---|
| `0x00dba260` | `g_UIListBoxDlg` | `UIListBox` | 1208 | 72 | #127 身份未裁决（72=0x43dcd0 A级；0x43dfc0 另一类≥1208），切片实际宽 1208 与声明一致，不是笔误 |
| `0x005888a8` | `g_CCBStageData` | `tagCCBStageData` | 无 | 无 | 结构体型但两侧都无 `binary_size`，无法比较（缺字段非写错） |
| `0x0058b260` | `g_RoleSystemData` | `tagRoleSystemData` | 无 | 无 | 同上 |

1. **`0x00dba260 g_UIListBoxDlg`**：尺寸不等，但身份未裁决（见 A 的说明）。下一步：等 #170 落地后，按身份裁决二选一——(a) 若确认该切片的真实类型是「1208 类」，把 `type` 改为该类（需先建 struct JSON）并保持 `binary_size=1208`；(b) 若确认是 72B 类，把 `binary_size` 改 72。两者都需先补 vtable `0x56ad20`/`0x56ad40` 的槽内容与调用点类型证据，不能在本卡裁。
2. **37 条结构体型但无 `binary_size`**：`g_gamefrm(UIGameFrm)`、`g_PAL3_Instance(PAL3)`、`g_Input(GRPinput)`、`g_RoleSystemInstance(RoleSystem)`、`g_EffMgrData(tagEffMgrData)`、`g_UIManager(UIManager)`、`g_pathFinder(AStarPathFinder)` 等。它们没有可比较的全局尺寸文本，属「缺字段」而非「写错」；是否补 `binary_size` 不在本卡（补了也不会自动校验，除非工具加门禁）。

## 4. 与在途卡写域重叠对照

| 在途卡 | 写域 | 与本次修正的关系 |
|---|---|---|
| #170（拆骨，in_progress） | `data/annotations/structs/CG_UI.json`、`data/annotations/globals.json`、`docs/audit/2026-12-02-cgui-scenemap-1108.md` | **重叠**：`globals.json` 是 #170 在改的文件；本卡零落地，不写它。C-1 的修正（改 `type` 或 `binary_size`）必须等 #170 落地后另开小卡 |
| #168（已 done） | `UISceneMap/UISceneFrm/globals` | 已完成 A 案；其 `overlaps_with` 已改数组，可作为 B 类修法的先例 |
| #166/#167（已 done） | `UISceneMap.json`、`CG_UI.json` | 与本次无关（本卡未提案改这两类） |

## 5. 复现

```bash
python3 /tmp/gen_globals_audit.py   # 逐条比较，输出 JSON 并打印 sha
sha256sum data/annotations/globals.json   # 期望 ae1260e00b049c5fbb59d2a150881e7ee5db4f2f144fe2020510ca183d3c5098
```

脚本逻辑与 §1 口径一一对应；`excluded = '0x00dbaf10'`。

## 6. 结论

- 全库 2,433 条 globals 中，结构体型且有尺寸文本的只有 7 条（含被剔除的 `0x00dbaf10`），其中 **1 条不等**（`g_UIListBoxDlg` 1208 vs `UIListBox` 72）。
- **A=0**：不等项不是笔误，而是 #127 遗留的「名字绑哪一类」未裁决；不应在本卡硬改。
- **B=1**：`g_CCBEditorInst.overlaps_with` 字符串→数组（一行、零尺寸风险），可另开极小卡。
- **C=38**：1 条身份待裁 + 37 条无 `binary_size`（缺字段，非写错）。
- 与 #170 的 `globals.json` 写域重叠，任何落地都排在 #170 之后。
