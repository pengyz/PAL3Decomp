# CG_UI 尾部尺寸修正落地设计（零落地）

> 任务 #126。输入：#119（CG_UI 尾部核实，rev5 done）、#122（DealData st_Manager 244B 不动）、#125（UIStatic=152 前提）。本卡只给设计与顺序，**不改注解、不跑管线**。

## 0. 先报卡面与盘上漂移

| 项 | 卡面/派工说法 | 盘上实测（2026-12-01 00:0x，HEAD） | 差 |
|---|---:|---:|---:|
| CG_UI 当前 `binary_size` | 39,024 | **39,240（0x9948）** | 216 |
| PDB CG_UI `length` | — | 39,504（0x9a50） | — |
| 到 PDB 的差 | 480 | **264** | 216 |
| `m_pHP` 值成员贡献 | 152 | **0（类型修正不改变类尺寸）** | 152 |

- `39024` 在 `data/annotations/structs/CG_UI.json` 的工作区与 `HEAD` 都不存在（均为 `39240`）。
- 39504−39240=**264**，可完整拆成：类尾到 `m_PropData` 起点 236B（`0x9948→0x9a34`）+ 尾成员 28B（`0x9a34→0x9a50`）。
- 480−264=**216B** 在成员表里没有任何落点可解释；本卡不拿它凑数。**卡面 `39024→39504` 需要 lead 修订或书面豁免**（见 §5.3）。

## 1. 现状

- `CG_UI`：`binary_size=39240`、63 个成员、base `UIFrameWnd`(72)；注解 `m_pHP@0x218c` 类型为 **`UIStatic *`**（4B 指针）。
- `m_pHP@0x218c` 到下一成员 `m_pBossHP@0x222c` 的槽位是 **160B**；若按值 `UIStatic=152` 放入，槽内有 8B 尾部空隙。
- `m_PropData@0x55d4` **未声明**，注解 `st_Manager` 当前 244B（2 成员，unverified）；从 0x55d4 到类尾 0x9948 是 17,268B 洞（#119/#122 已核）。
- PDB（仅参考，PAL3A）：`CG_UI length=39504`，`m_pHP` 为 **`UIStatic`（值）**，`m_pHP@0x218c` → `m_pBossHP@0x222c`（span 160，因 PAL3A 的 UIStatic=160）；尾段 `m_PropData@0x55d4` 类型 `st_Manager`（PDB 17,504B），其后 `bUseKeyLocked@0x9a34`、`m_nPropNum@0x9a38`、`m_dwCurPropID@0x9a4c`，到 `0x9a50`。

## 2. 目标形态与两种候选

共同事实：**改 `m_pHP` 的类型不会改变 `binary_size`**——0x218c..0x222c 的 160B 槽位现在就在，指针只占走 4B，其余 156B 是隐式空洞；换成 152B 值成员只是把空洞填实，类尺寸不变。

| | (a) `m_pHP` 改值成员（推荐） | (b) 保持指针、`binary_size` 扩到 39504 |
|---|---|---|
| 注解改动 | `UIStatic *` → `UIStatic` | 保持 `UIStatic *`；声明 `m_PropData st_Manager` 17,504B；补 3 个尾成员 |
| `binary_size` | **39,240 不变** | 39,504（+264） |
| 依据 | pointer 证据被证伪（§4 E1）；PDB 明确值为 `UIStatic`；160B 槽位已存在 | PDB 的 17,504B 尾段 |
| 主要风险 | 若生成代码存在 `m_pHP->` 用法会编译报错；实测 `pal3/src` 无 CG_UI 侧用法 | **与 #122 冲突**：PAL3 侧 `st_Manager` 只证到 +0x1eb8(7,864B)，尾部 232B 无逐字段证据，等于按 PDB 数字凑尺寸 |
| 传递影响 | 无按值内联者（§3），布局只影响 CG_UI 自身，C10 无新增 | 同上，但尺寸+264 会让所有按值内联者平移（若有） |
| 结论 | **选 (a)** | 退回：证据不足 + 违反 #122 硬约束 |

## 3. 本类是否被按值内联

- `data/annotations/structs/*.json` 全库查 `type` 含 `CG_UI`：只有 `CG_Entry::m_pUI @0x8`，类型 **`CG_UI *`**（指针）。
- 按值内嵌 `CG_UI` 的类：**0 个**。
- ⇒ 改动局部，无跨类尺寸传递；`CG_UI` 的实例尺寸变化只影响它自己的 `operator new`/静态分配点（本卡不定位分配点）。

## 4. 指令级证据表（≥6 条，含反证）

| # | VA | 原文 | 归属（identity） | 落点/用途 |
|---|---|---|---|---|
| E1 | `0x442e2a` | `mov DWORD PTR [esi+0x9c],eax` | CCBResultWindow | **反证**：注解把这条当 CG_UI `m_pHP=0` 的 A 级证据；实际是 CCBResultWindow 自己 `+0x9c` 的 m_pHP，既非 CG_UI 也非 0x218c |
| E2 | `0x44ce00` | `mov ecx,DWORD PTR [edx+ebx*1+0x218c]` | RoleSystem | 0x218c 是 RoleSystem 的数组元素，不是 CG_UI |
| E3 | `0x44d105` | `mov DWORD PTR [esi+0x218c],eax` | UIEmote | 写 4B 属 UIEmote |
| E4 | `0x44d6d1` | `mov edx,DWORD PTR [esi+0x218c]` | UIGameOver | 读 4B 属 UIGameOver |
| E5 | `0x44d718` | `fstp DWORD PTR [esi+0x2194]` | UIGameOver | +0x2194 float 属 UIGameOver，不能证明 CG_UI 值布局 |
| E6 | `0x448003` | `mov BYTE PTR [esi+0x2198],bl` | CCBUIPanel | +0x2198 属 CCBUIPanel |
| E7 | `0x4572a8` | `lea ecx,[esi+0xc837c]` | DealData ctor | st_Manager StoreID 容量区；PAL3 可证区到 +0x1eb8，不能扩到 PDB 0x4460 |
| E8 | `0x457cd4` | `cmp DWORD PTR [ebp+0xc837c],0xc8` | DealData::LoadStoreConfig | 容量 200，确认前缀区，但尾部无逐字段证据 |

**证据强度与缺口**
- `m_pHP` 按值的**正面**证据只到 PDB 结构（类型 `UIStatic`、下一成员 0x222c、span160）+ 槽位算术；**PAL3 类内没有 `+0x218c` 的直接指令**（disasm_cache 全 .text 扫，0 命中）。
- 因此本卡判 (a) 为「B 级：pointer 证据被证伪 + PDB 类型 + 槽位闭合」，**不冒充 A 级**；落地卡若要求 A 级，需 IDA 在 `CG_UI` 方法范围内补「值成员取址/字段访问」探针（本卡零落地，不做）。
- `m_PropData` 17,268B 跨度与尾部 264B 的拆分见 §0/§1；本卡不重做 #119/#122 的取证。

## 5. 逐项落地顺序、风险与回滚

### 5.1 落地清单（下一张落地卡执行，本卡零落地）

1. `data/annotations/structs/CG_UI.json`：`0x218c` 的 `type` 由 `UIStatic *` 改为 `UIStatic`；**offset 不变**。
2. **不改 `binary_size`**（保持 39240）；0x218c..0x222c 内允许 8B 尾部 padding。
3. `m_PropData/st_Manager` 维持现状（244B），等 #122 的 PAL3 侧逐字段证据；本卡不声明 17,504B。
4. 若未来 #122 被推翻且有 PAL3 证据，再按 §2(b) 把 size 改 39504 并补 3 个尾成员——需 lead 裁决，不在本卡。

### 5.2 风险与回滚

- 风险：`CG_UI.h` 当前 `UIStatic * m_pHP;`，若有代码 `m_pHP->` 会编译报错；现状 `pal3/src` 只有 `CCBResultWindow::m_pHP`（不同类），**CG_UI 侧 0 用法**。
- 风险：改类型后 `check_annotations` 可能报 layout diff；预期 C10 无新增（槽位不变）。
- **回滚点**：只需 `git checkout -- data/annotations/structs/CG_UI.json`；`binary_size` 未动，无尺寸回滚。
- 验证命令（落地卡）：`python3 pipeline/check_annotations.py`、`git diff -- data/annotations/structs/CG_UI.json`、`python3 tools/audit_type_layout.py --only CG_UI`。

### 5.3 卡面口径（需裁决）

- 卡面「39024→39504、m_pHP 贡献152、480差额」与盘上「39240、264差额、m_pHP 贡献0」不一致；216B 无成员落点。
- 本卡按**盘上 39240** 设计并明确标注；卡面是否修订为「m_pHP 类型修正（尺寸不变）＋ st_Manager 尾段另卡」由 lead 决定，本卡不替卡面改数。

## 6. 与 #122 的对齐

- `st_Manager` 保持 **244B** 注解；本卡**不改**。
- PDB 17,504B 不采用：PAL3 ctor/LoadStoreConfig 只证到 `+0x1eb8`(7,864B)，Store 三数组偏移与 PDB 统一差 9,640B（跨构建），不能按 PDB 补位。
- 因此本卡不产生与 #122 的冲突；若走 (b) 才冲突，已在 §2 明确退回。

## 7. 复现与产物

- 本卡新增：`docs/audit/2026-12-01-cgui-tail-design.md`、`data/status/cgui_tail_plan_20261201.json`。
- 关键读法：
```text
python3 - <<'PY'
import json
d=json.load(open('data/annotations/structs/CG_UI.json'))
print(d['binary_size'], d['known_members']['0x218c']['type'])
p=json.load(open('data/pdb/pdb_v2_export.json'))
for c in p['classes']:
    if c['name']=='CG_UI' and not c['fwdref']:
        print(c['size'], [(m['offset'],m['name'],m['type']) for m in c['data_members'] if m['offset'] in (8588,8748,21972,39476,39500)])
PY
```
- 边界：零落地（本卡两个写域外零改动）；未跑 apply/export/codegen/probe/match；PDB 仅作参考，不作落地证据。
- 现场漂移（非本卡）：2026-11-29 23:51:31 `data/annotations/structs/UIButton.json` 被并发卡改为 `m_bBigFont: BYTE→char`（2 行，mtime 早于本卡 claim 23:57）；`git status --porcelain -- data/annotations/structs` 因此非空，本卡未触碰该文件。核本卡相关范围：`git status --porcelain -- data/annotations/structs/CG_UI.json data/annotations/structs/st_Manager.json` 为空。
