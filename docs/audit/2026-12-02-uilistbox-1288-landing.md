# UIListBox 72→1288 落地尝试：A9 组与 PropUI 定界（#193）

> 结论：**1288 不能按本卡口径单点落地**——改 `UIListBox.binary_size=1288` 会波及 21 个继承类、新增 318 条 C10；SaleUI 已有 `UIListBox[17]` 直接越界 15,188B。已**整批回滚**，树回到改动前（`git status --porcelain data/annotations/structs` 为空）。PropUI 与 UIRoleSelect 的正确定界分别是 **1244** 与 **1208**，不是 1288。

## 1. 尝试内容（可复跑）

1. `UIListBox.json`：`binary_size 72 → 1288`（known_members 不动）。
2. `PropUI.ml_ListProp@0x6474`：`UIListBox → unsigned char[1244]`（保留语义视图，避免与下一成员重叠）。
3. `UIRoleSelect.m_list@0x58`：`UIListBox → unsigned char[1208]`。
4. 未动 MagicUI / MainEquipUI / UIRoleSelectDialog 的 9 个成员（它们本已是 `UIListBox` 类型、span 恰 1288）。

`python3 pipeline/check_annotations.py` 结果：

```
318 new errors + 22 frozen (advisory), 114 warnings — FAIL (新增违规阻断; 存量冻结请修后从基线移除)
```

## 2. 318 条新增的分布（21 个类）

| 类 | 新增条数 | 类 | 新增条数 |
|---|---|---|---|
| CScreenMode | 60 | LineupUI | 14 |
| CCBUI | 59 | MainPropUI | 10 |
| CCBRoleState | 29 | UITitle_ArcSave | 9 |
| EquipUI | 25 | SaleUI | 7（+2 结构错） |
| MainEquipUI | 20 | SkillUI | 5 |
| CCBStage | 17 | UITitle_YXXX | 4 |
| SwordUI / RoleStatePanel | 16 / 16 | UICoverFrm / StateUI | 3 / 3 |
| UIScenePanel | 14 | CCBUIPanel / CCBUICtrl | 3 / 2 |

机理：这些类以 `UIListBox` 为基类或直接成员，基类子对象区从 72 变 1288 后，类内落在 `[72,1288)` 的成员全部变成“落入基类子对象区”。

SaleUI 另报两条结构错（其 `UIListBox[17]` 现为 17×72=1224 布局）：

```
ERROR: structs[SaleUI]: member overlap: m_ListBoxes(UIListBox[17], size=21896)@99204 ends@121100 > next m_unk_0x1884c@100428
ERROR: structs[SaleUI]: members extend to +121100 but binary_size=105912 (gap=-15188)
```

## 3. PropUI.ml_ListProp 定界 = **1244**（A 级）

- `0x46D387 lea ecx,[esi+0x6950]` → `0x46D392 call 0x4422E0`（UIFrameContainer 构造）；
- 紧接下一构造点 `0x46D397 lea ecx,[esi+0x69E8]` → `0x46D3A2 call 0x4422E0`，跨度 `0x69E8−0x6950=0x98=152B`；
- `0x6474 + 1244 = 0x6950` **正好**是 UIFrameContainer 起点 ⇒ `ml_ListProp` 到 `0x694F` 结束，**1244 是硬边界**，1288 会侵入该容器 44B。
- 附注：`m_nCaptionOverlay@0x6950` 的现有 `int` 视图与该构造点矛盾（实际是 UIFrameContainer 子对象），属另一张布局卡的未闭合项。

## 4. UIRoleSelect.m_list 定界 = **1208**（A+B）

- `m_list@0x58`，下一成员 `m_bk@0x510`；`0x58 + 0x4B8 = 0x510` 紧贴；
- UIListBox ctor `0x43DFC0` 的最大写偏移是 `+0x4B4`（`mov [esi+0x4b4],…`），4B 字段 ⇒ 对象至少占 `0x4B8=1208`；
- 1288 会占 `0x58..0x560`，覆盖 `m_bk`（`UIRoleSelect` binary_size 1488）。

## 5. A9 组 9 成员的几何（支持 1288，但不是“改宽”而是“宿主已按 1288 留位”）

| 宿主 | 成员 | offset | 到下一成员 | 结论 |
|---|---|---|---|---|
| MagicUI | ml_SpeList…ml_SuangList（7 个） | 0x3366C/0x33B74/0x3407C/0x34584/0x34A8C/0x34F94/0x3549C | 均 0x508=1288 | 留位已按 1288 |
| MainEquipUI | ml_Equiplist | 0x316B0 | 0x508=1288 | 同上 |
| UIRoleSelectDialog | m_list | 0x318 | 0x508=1288 | 同上 |

9 处 offset 不变、9 个宿主 binary_size 不变，这一点与卡面一致；问题只在 `UIListBox` 这个类型本身的尺寸会影响继承类。

## 6. 为什么本卡不硬落

`UIListBox` 不是只在 9 个成员里出现：`data/annotations/structs` 里以它为基类的类有 21 个（上表），它们的成员偏移是按 72B 基类选择的。把基类改成 1288 等于要求这些类的成员整体后移 1216B，属 #82 那种闭包迁移，不是“9 处改宽”。

## 7. 回滚与门禁（当前树）

- 回滚：三个文件从 sha 还原（见 §8），`git status --porcelain data/annotations/structs` = 空。
- `python3 pipeline/check_annotations.py` 末行：`0 new errors + 22 frozen(advisory), 114 warnings — PASS`
- `probe_census.json`（generated_at 2026-11-30T12:29:28）：229 单元、ok **166**。
- `s4_baseline.json`：`match_L1=207`、`symbols=1389`、`matched=1273`、`rebaseline=null`。
- 未手改 `data/status/*`、未跑 apply/export/codegen/probe/match。

## 8. 文件 sha256（改前 / 改后 / 回滚后）

| 文件 | 改前 | 改后（尝试） | 回滚后 |
|---|---|---|---|
| `data/annotations/structs/UIListBox.json` | `a34081a02987d075207a86d81f88e4bbb920d80334ecd47502a8f4b314e238d6` | `9956374fe53f2f402158037633101736f8b2c3c99766e60b16dfad80639c4dae` | `a34081a02987d075207a86d81f88e4bbb920d80334ecd47502a8f4b314e238d6` |
| `data/annotations/structs/PropUI.json` | `2017e25c9193f220ca33ced525bc8054ca161752134dcb6f5ea1693cb65b3bdd` | `601e69f4b4bf2b41f1be3671fe3159537eb27bac5e51b50669c7112e49c9b321` | `2017e25c9193f220ca33ced525bc8054ca161752134dcb6f5ea1693cb65b3bdd` |
| `data/annotations/structs/UIRoleSelect.json` | `55de86fca52595d9a354c38e9f252f013592807a1f3bf4a6de6334721faa73d6` | `04a5df307cb810f67641d062b5d49b72f3692a70b1b091a3da40e5a474a854ba` | `55de86fca52595d9a354c38e9f252f013592807a1f3bf4a6de6334721faa73d6` |

## 9. 建议（交 lead 裁）

- **A**：另开闭包卡，按 21 个继承类逐一后移 1216B（工程量≈#82 的 39 类），完成后本卡 9 成员自动成立；
- **B**：放弃全局 1288，按宿主分别建模（MagicUI 9 处保留 `UIListBox` 语义，PropUI 1244、UIRoleSelect 1208 用显式视图），并把 `UIListBox.binary_size` 保持 72 或改成“按用途分型”的 union；
- **C**：把 `UIListBox` 拆成 `UIListBoxBase(1208/72)` 与 `UIListBoxFull(1288)` 两个类型，9 个成员显式选后者，继承类维持前者。
