# UISceneMap 尺寸修正落地设计（1012 vs 1208，零落地）

> 任务 #128。输入：#120（UISceneMap 核实，rev3 done）。本卡只给取证状态、内联影响与落地顺序，**不改注解、不跑管线**。

## 0. 摘要

| 项 | 值 |
|---|---|
| 当前注解 `UISceneMap.binary_size` | **1012**（6 成员，HEAD/工作区一致） |
| PDB(PAL3A) `UISceneMap` | **1208**（11 成员） |
| 差 | **196 = 20(前缀)+160(m_addin)+8(UIStatic)+8(UIStaticEX)** |
| PAL3 直接 sizeof 见证 | **无**（1208 与 1012 都没有） |
| 内联者（类型化按值） | CG_UI 1208、UISceneFrm 1012；UIGameFrm 另有 `_BYTE[1108]` 字节占位 |
| 结论 | **证据不足·不可落地**；且发现 #120 的两个「UISceneMap ctor 候选」都不是 UISceneMap |

## 1. 现状

- `UISceneMap`：1012B，6 成员 `m_probe@0x44(UIButton)`、`m_base@0x19c(UIStatic)`、`m_compass@0x234(UIStaticEX)`、`m_mapbk@0x2ec(UIStaticFlex)`、`m_icons@0x3ac(UITextureArray)`、`m_state@0x3f0(int)`。
- PDB：1208B，11 成员，比注解多 `m_bLeft@68`、`m_bPlayer@69`、`m_lastZ@72`、`m_lastLookAt@76`、`m_addin@592(UIStatic)`；其余成员整体后移 44B（`m_probe` 88、`m_base` 432、`m_compass` 752、`m_mapbk` 944、`m_icons` 1136、`m_state` 1204）。
- 差值 196B 与成员表自洽（§2.1），但这只是 **注解间距 + PDB 尺寸** 的算术闭合，不是 PAL3 二进制见证。

## 2. 目标形态与 1012 vs 1208 取证状态

### 2.1 若目标 1208（PDB 形态）

补 4 个前缀成员（20B）+ `m_addin`(UIStatic,160B)，并把 UIStatic/UIStaticEX 的尺寸按 152/184 的旧注解改成 160/192，算术 `1012+20+160+8+8=1208`。

### 2.2 两者取证状态

| 候选 | 支持 | PAL3 直证 | 判定 |
|---|---|---|---|
| **1208** | PDB `size=1208`；CG_UI `m_SceneMap@0x4eb0→m_Exit@0x5368`=1208（annotation 与 ida_structs 一致） | **无**：全 .text 无 `new(0x4B8)→UISceneMap ctor` 站点 | 只有 PDB+未证内联间距 |
| **1012** | 当前注解 size；UISceneFrm `m_map@0x48→m_face@0x43c`=1012（annotation 与 ida_structs 一致） | **无**：无类内 sizeof/分配点 | 只有未证内联间距 |
| 1108（第三候选） | UIGameFrm `m_SceneMap@0xf40` 为 `_BYTE[1108]`；`0x450DC0` ctor 写到 +0x448、vtable 0x56B14C | 间接（字节占位，未类型化） | 不能证明是同一类 |

**结论：1012 与 1208 都没有 PAL3 直接支持，二者都只有「内联间距+PDB/注解尺寸」，按本仓证据纪律不可落地。**

### 2.3 新证据：232B/1100B 两个「候选」都不是 UISceneMap

`0x44F8D0` 是一个**多类工厂 switch**（每个 case new 不同尺寸再调不同 ctor）：

- case4：`push 379Ch`（14,236）→ `call sub_44BA60`（identity: UIScenePanel ctor）→ `call sub_44C120`（UIScenePanel method）；
- case15：`push 0E8h`（232）→ `call sub_44FFE0` → 返回后 `call sub_4500F0`（identity: **UIGameOver** method, 161B）；UIGameOver 注解 `binary_size=232`，与 `0xE8` **完全一致**。

⇒ `0x44FFE0` 是 **UIGameOver ctor**，不是 UISceneMap；#120 §5「0x44FFE0/0x450090 是 UISceneMap 候选」不成立。
⇒ `0x450DC0` 写 vtable `0x56B14C`、构造子对象到 `+0x350`、写 `+0x448`，规模≈`0x44C`，是**约 1108B 的另一个类**（与 UIGameFrm 的 1108B 占位吻合），也不是 1012/1208 的 UISceneMap。

因此 UISceneMap 在 PAL3 侧**没有已确认的 ctor/dtor**，尺寸只能靠内联间距与 PDB 猜——这正是不能落地的根本原因。

## 3. 逐项落地清单（仅在 lead 裁决后执行；本卡零落地）

### 3.1 先做身份裁决（阻断）

1. 认领/另开卡：确认 UISceneMap 在 PAL3 的真 ctor/dtor 与 vtable；现有两条 identity 已被 §2.3 证伪，不能再用。
2. 若找不到，则 UISceneMap 尺寸保持 1012，本批不改。

### 3.2 若 lead 裁 1208（按先后顺序）

| 步 | 动作 | 变更 |
|---|---|---|
| 1 | `UISceneMap.binary_size` 1012→1208，补前缀 20B + `m_addin` 160B，UIStatic/EX 尺寸修正 | +196 |
| 2 | `UISceneFrm.m_face` 0x43c→0x4c8（+196，size 3288→3484） | +196 |
| 3 | `CG_UI` 不动（`m_SceneMap` 间距已=1208） | 0 |
| 4 | `UIGameFrm.m_SceneMap` 的 1108B 字节占位若确为同类，需另裁（1208/1108 二选一） | 待裁 |
| 5 | 落地轮回测 C10；任何新增 C10 即回滚 | — |

### 3.3 若裁 1012（保持现状）

- 不改 `UISceneMap`；把 PDB 的 4 个前缀成员与 `m_addin` 记为「PDB 参考、PAL3 无证据」，不落地。
- `UISceneFrm.m_face` 不动；`CG_UI` 的 1208 间距则意味着 `CG_UI.m_Exit` 之后可能有 196B 未声明——另卡核实。

## 4. 指令级证据表（VA/原文/落点）

| # | VA / 位置 | 原文/事实 | 落点 |
|---|---|---|---|
| E1 | `0x44f9dd`（asm 123199） | `push 379Ch` ; `call sub_44BA60` ; `call sub_44C120` | 工厂 case4 建 UIScenePanel(14,236B)；证明该 switch 每 case 不同类 |
| E2 | `0x44f96d`（asm 123165） | `push 0E8h` ; `call ??2@YAPAXI@Z` ; `call sub_44FFE0` | case15 建 232B 对象 |
| E3 | `0x4500f0` | identity: size=161, ann_class=UIGameOver, kind=method | 0x44FFE0 返回即调用；证明 0x44FFE0=UIGameOver ctor |
| E4 | `UIGameOver.json` | `binary_size=232` | 与 E2 的 0xE8 精确吻合 |
| E5 | `0x450dc0` | `mov [esi],off_56B14C`；`mov [esi+48h],off_56B140`；`mov [esi+448h],0` | 约0x44C 类的 ctor，非 1012/1208 |
| E6 | `loc_519D05` / `loc_51AEAA` | `push 4B8h` → `call sub_43DFC0` | 4B8 分配点是 UIListBox 链（#117 已核） |
| E7 | `loc_51A558`（asm 425905） | `push 4B8h` → `call sub_442C60`（UIFrameWnd, 17B） | 第三条 4B8 站点不是 UIListBox，也不是 UISceneMap |
| E8 | `ida_structs: CG_UI.m_SceneMap` | type=UISceneMap @0x4eb0，下一成员 m_Exit@0x5368 | 1208 间距（端点未证） |
| E9 | `ida_structs: UISceneFrm.m_map` | type=UISceneMap @0x48，下一成员 m_face@0x43c | 1012 间距（端点未证） |
| E10 | `ida_structs: UIGameFrm.m_SceneMap` | type=`_BYTE[1108]` @0xf40，下一成员 m_pDialog@0x1394 | 第三候选 1108 |

> 全库内联扫描（`asm/pal3/ida_structs.json`，按 `data_members[].type` 含 `UISceneMap` 且非指针）：**2 个类型化按值成员**（CG_UI `m_SceneMap`@0x4eb0、UISceneFrm `m_map`@0x48），**1 个字节占位**（UIGameFrm `_BYTE[1108]`）。注解侧同为 2 个类型化成员。

## 5. 传递影响与回滚

- **CG_UI**：若 1208，`m_SceneMap@0x4eb0` 间距已 1208，`m_Exit` 不动；若 1012，CG_UI 的 `m_Exit` 前会多出 196B 未声明（现注解按 1208 排），需另卡核实。
- **UISceneFrm**：若 1208，`m_face` 0x43c→0x4c8，类 size 3288→3484；`UISceneFace` 及其后成员整体 +196，必须回测 C10。
- **UIGameFrm**：`m_SceneMap` 是 `_BYTE[1108]`，不随类型变化；若裁 1208 并把它改成类型化成员，`m_pDialog@0x1394` 会 +100（1108→1208），这是第二处传递影响，本卡不预设。
- **回滚点**：改动前对 `UISceneMap.json`/`UISceneFrm.json` 记 sha；回滚 `git checkout -- <file>`。本卡零落地，无回滚动作。
- **验证命令（落地卡）**：`check_annotations.py`、`audit_type_layout.py --only UISceneMap`、`audit_type_layout.py --only UISceneFrm`、C10 前后对比。

## 6. 与 #120 复核的对齐与冲突（指行号）

**沿用**：`docs/audit/2026-11-30-uiscenemap-verify.md` §0（1012/1208/196）、§2.1 差值表、§4 内联三处（1208/1012/1108）、§3 无独立 sizeof 见证——本卡复跑一致。

**冲突（本卡新证据优先）**
1. #120 `:12` 与 `:57-62`：「0x4B8 全部落在 UIListBox 链」——**不成立**：第三条 `loc_51A558` 调 `sub_442C60`（UIFrameWnd, 17B），不是 `sub_43DFC0`。裁决：该条改为「2 条 UIListBox + 1 条 UIFrameWnd」。
2. #120 `:110`：「`0x44FFE0/0x450090` 与 `0x450DC0/0x450EB0` 哪组是 UISceneMap 真 ctor/dtor」——**两个候选都不成立**：`0x44FFE0`=UIGameOver ctor（E2/E3/E4）；`0x450DC0`≈1108B 第三类（E5）。裁决：UISceneMap 真 ctor 未知，需另开身份卡；本卡不静默改 #120，按新证据单列。

## 7. 边界与产物

- 零落地：未改 `data/annotations/structs/*`、未跑 apply/export/codegen/probe/match；PDB 只作候选，不作落地依据。
- 新增：`docs/audit/2026-12-01-uiscenemap-design.md`、`data/status/uiscenemap_plan_20261201.json`。
- 复现：
```text
python3 -c "import json;d=json.load(open('data/annotations/structs/UISceneMap.json'));print(d['binary_size'])"
python3 -c "import json;p=json.load(open('data/pdb/pdb_v2_export.json'));print([c['size'] for c in p['classes'] if c['name']=='UISceneMap' and not c['fwdref']])"
python3 -c "import json;ida=json.load(open('asm/pal3/ida_structs.json'));print([(c,m['offset'],m['name'],m['type']) for c,d in ida.items() if isinstance(d,dict) for m in d.get('data_members') or [] if 'UISceneMap' in str(m.get('type',''))])"
sed -n '123160,123175p;125400,125455p' original/PAL3.exe.asm
```
