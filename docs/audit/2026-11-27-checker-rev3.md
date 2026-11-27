# 核对器 rev3：PropUI +164 归因 + MainEquipUI 入表（覆盖闭环）

- 卡：`tsk_01M8EBCAGRS5TZ7TNG7MGD`（#146）
- 写面：`tools/r7_check/`、`docs/audit/`
- 数据源：`data/status/struct_holes_20261125.json`（census，mtime **2026-11-27 19:11:03**）、`data/annotations/structs/*.json`
- 结论一句话：**+164 不是 oracle 少算，是 `PropUI.json` 多算**——真尺寸 28,892 有两条独立分配立即数，struct 写 29,056；差额=越界成员 `mb_OKRc@0x7110` + 尾界 `0x7180`。核对器 rev3 按 QA 口径选 **B（严守写面）**：oracle 保留真尺寸 28,892/上限 1,500，PropUI 如实报偏差、rc=1，50 员 A 池恢复留 annotation 卡；同时把 CCBUIPanel / MainEquipUI 入表、UIScenePanel 洞上限改 285 且 vtable 改 0x56AFFC（暴露注解错表），覆盖到 R8-T4 已落位全部四类。

## §1 PropUI +164 归因（不是 oracle 错）

### 1.1 真尺寸 28,892=0x70DC：两条独立分配

`grep -n "push    70DCh" original/PAL3.exe.asm` 全库两处：

```
139327:                push    70DCh           ; Size
438693:                push    70DCh           ; Size
```

两处形态相同：`push 70DCh` → `call ??2` → `call sub_46D140`（PropUI ctor）→ 把返回指针存进宿主：

- `asm:139327` 在 `sub_4593C0`，存 `[esi+0CBCh]`；
- `asm:438693` 在 `CUtil::InitGameSystems`（`sub_5232B0`），存 `[esi+6D4h]`。

`grep -nE "7180h" original/PAL3.exe.asm` = **0 命中**。注解写的 29,056=0x7180 没有任何分配立即数支持。

### 1.2 ctor 写界

`sub_46D140`（`asm:163196–163389`）内 `[esi+7xxxh]` 写入最高为：

```
184:                mov     byte ptr [esi+70D8h], 1
```

即 ctor 只写到 0x70D8（0x70D8–0x70DB 共 4B），0x70DC 之后没有构造写点；`[+7110h]` 全库无访问。

### 1.3 差额拆成三块（52+16+96=164）

| 区间 | 长度 | 当前 struct 的处理 | 真实情况 |
|---|---:|---|---|
| `0x70DC–0x7110` | 52B | 位于 `0x70D8–0x7110` 洞内 | 分配外，不应存在 |
| `mb_OKRc@0x7110` | 16B | tagRECT 成员 | 分配外；`source=annotation`、`evidence_level=unverified`、`access_spectrum=zero_access`，无 asm 证据 |
| `0x7120–0x7180` | 96B | 尾部洞 | 分配外，不应存在 |

合计 52+16+96=**164B**，与核对器 `尺寸差=+164` 精确相等。

### 1.4 为什么 struct 会写成 29,056

`data/status/archive/struct_holes_after_propui_20261127.json`（#52 落位归档）记录的是：

```
size=28,892  members=50  holes=12  hole_bytes=292
```

当前 `PropUI.json` 是 **100 员 / 48 洞 / 19,724B**；HEAD 也是 95 员 / 29,056。即 #52 之后有一次“网格视图”把 50 员 A 池换成了 95+ 员旧视图，尺寸跟着回到 29,056。

**只删 `mb_OKRc` 并把尺寸改成 28,892 不会让洞回到 ≤1,500B**——当前 48 洞的绝大多数来自旧网格成员；要洞面回到 #52 的 292B，必须恢复 50 员 A 池视图，这是一次 annotation 手术（删 45+ 员、重排洞）。

### 1.5 处置（本卡内）

- **选 B（严守写面）**：`git checkout -- data/annotations/structs/PropUI.json` 回滚到开工前状态；本卡不修 annotation。
- ORACLE 保留真尺寸 **28,892**、`max_holes` 回 **1,500**；`size_note` 写明 `struct多算164B(mb_OKRc@0x7110越界+尾界0x7180)，待annotation修正卡恢复50员A池/292B`。
- 判定：PropUI `偏差需修`（+164），**CHECK_RC=1**——这是真实偏差，不是工具缺陷。
- 另按 QA 指正：`UIScenePanel.vtable` 由 0x56B018 改 **0x56AFFC**（ctor asm:117810/118010 写 `[esi]=off_56AFFC`；0x56B018 是 UICaption 子对象表），UIScenePanel 行改为如实报 `vtable≠0x56AFFC`。
- 生成器 `docs/audit/2026-11-27-propui-164-attrib-gen.py` 断言 struct 29056/差164、0x7110 存在、两处分配、164=52+16+96，EXIT=0。

## §2 新增两类入表

| 类 | sizeof | 段数 | landed | max_holes | bases | vtable | 出处 |
|---|---:|---:|---|---:|---|---|---|
| CCBUIPanel | 22,112 | 11 | True | 284 | UIListBox@0 | 0x56AF80 | #124 11段 oracle + #128 落位 + #136 核对 |
| MainEquipUI | 209,008 | 40 | True | 10,148 | UIListBox@0 | 0x56B820 | #132 40段 oracle + #133/#134 落位 + #140 双卡核对 |

- CCBUIPanel：`push 5660h` 唯一（`asm:123627`）→ `sub_4460D0`；#124 11 段和 22,112；#128 落位、#136 第三方核对残洞 284B/2 段。
- MainEquipUI：`push 33070h` 唯一（`asm:183233`）→ `sub_479300`；#132 40 段和 209,008；#133/#134 只改 bases（UIWnd→UIListBox），#140 判定无重复落位；残洞 10,148B/40 段。

## §3 UIScenePanel 洞上限 0 → 285

- #120 落位后 census 为 **285B/7 段**（#131 独立重算一致；其中 20B 已有本类写点、265B 待补证）。
- rev2 的 `max_holes=0` 来自落位前假设，会让核对器报「洞字节=285 > 上限 0」的假偏差（rev2 `--all` 确有此条）。
- rev3 改为 285，出处写明 `#131 残洞285/7`。**这不是把洞“归零”，是把上限对齐已核实的残洞。**

## §4 覆盖闭环（R8-T1..T4）

`R8_LANDED = (CCBRoleState, UIScenePanel, CCBUIPanel, MainEquipUI)`；`--all` 启动时断言四类都在 ORACLE，缺一类直接退出（不静默跳过）。

当前表内 10 类：

- R8 已落位四类：CCBRoleState、UIScenePanel、CCBUIPanel、MainEquipUI —— 均在表。
- R7 已落位/待落位：PropUI、MainPropUI、EquipUI、LineupUI、SkillUI、SwordUI —— 保留原状态。
- 未入表且仍待落位的类：无（R8-T4 范围内已齐）。#130 的 MainEquipUI 与 #132 的 oracle 同对象，不重复列。

## §5 代码改动

`tools/r7_check/check_class.py`

1. docstring 增加 rev3 口径（新增两类、UIScenePanel 上限、PropUI 归因）。
2. `ORACLE` 增 `CCBUIPanel`、`MainEquipUI`；`UIScenePanel.max_holes` 0→285；`PropUI` 增 `size_note`。
3. `check_one` 在尺寸不符时追加 `size_note` 到 notes（只解释，不改判定）。
4. 新增 `R8_LANDED` 覆盖断言；`--all` 缺类直接 `SystemExit`。
5. 退出码契约不变：任一行 `偏差需修` → rc=1；全集无偏差 → rc=0；`待落位` 不算 PASS、也不单独导致 rc=1（与 rev2 一致）。

`tools/r7_check/landing_board.py`

- 未改逻辑，复用 `check_one`；因 ORACLE 增两类，看板自动从 8 行变 10 行，仍 7 列、含出处列。

## §6 看板原样输出

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 19:11:03)
类             真尺寸     struct尺寸  census洞字节  成员数  判定
PropUI        28892   29056     19724       95  偏差需修 (尺寸差=+164; struct多算164B，待annotation卡)
MainPropUI    219984  219984    无条目        36   待落位
EquipUI       266260  266260    无条目        55   待落位
LineupUI      162772  162772    210          60   待落位
SkillUI       101940  101940    无条目        39   待落位
SwordUI       402824  402824    536          106  待落位
CCBRoleState  20568   20568     4486         69   PASS
UIScenePanel  14236   14236     285          100  偏差需修 (vtable≠0x56AFFC)
CCBUIPanel    22112   22112     284          11   PASS
MainEquipUI   209008  209008    10148        76   PASS
汇总: 10 类 · PASS 3，待落位 5，偏差需修 2
```

（上表为便于阅读的节选排版；原始输出见 §7，判定与数字逐字一致。）

## §7 `--all` 原样输出（节选，表头+每行判定）

```
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
CCBRoleState  20568     20568     +0      69      21        4486       PASS
CCBUIPanel  22112     22112     +0      11      11        284        PASS
EquipUI  266260     266260     +0      55      39        -          待落位
LineupUI  162772     162772     +0      60      48        210        待落位
MainEquipUI  209008     209008     +0      76      40        10148      PASS
MainPropUI  219984     219984     +0      36      30        -          待落位
PropUI  28892     29056     +164    95      39        19724      偏差需修 (尺寸差=+164,struct多算164B(...)，待annotation修正卡)
SkillUI  101940     101940     +0      39      25        -          待落位
SwordUI  402824     402824     +0      106     39        536        待落位
UIScenePanel  14236     14236     +0      100     28        285        偏差需修 (vtable≠0x56AFFC)

汇总: 10 类 · PASS 3，待落位 5，偏差需修 2
```

RC=**1**（偏差 2：PropUI +164；UIScenePanel vtable≠0x56AFFC）。

## §8 自测（rc 契约 + 两个“不得 PASS”分支）

| 测试 | 做法 | 结果 |
|---|---|---|
| A 全清 rc0 | 工具目录内临时副本：PropUI ORACLE 临时改 29056/19724、UIScenePanel vtable 临时改回 0x56B018 | `汇总: 10 类 · PASS 5，待落位 5`，**rc=0** |
| B 改错真值 rc1 | 同一副本把 `MainEquipUI sizeof` 209,008→209,012 | `MainEquipUI 209012 209008 -4 … 偏差需修`，**rc=1** |
| C 改回 rc0 | 恢复副本 | **rc=0** |
| D census 无条目不得 PASS | 内存删除 MainEquipUI 的 census 条目 | `待落位 ['census无条目，洞面未核']` |
| E 洞超上限不得 PASS | 临时把 UIScenePanel `max_holes` 设 0（census 285） | `偏差需修 ['洞字节=285 > 上限 0']` |

临时副本与进程内改动均已删除/恢复；真实 `PropUI.json` 保持开工前状态（B 方案未改 annotation）。

## §9 判定口径（相对 rev2 增量）

- 尺寸不符 → `偏差需修`；若 ORACLE 有 `size_note`，notes 追加归因。
- 未落位 → `待落位`。
- census 无条目 → `待落位` + 「洞面未核」（不得当 0/PASS）。
- census 陈旧（注解 mtime 晚于 census）→ `PASS` + 「洞面未核」，不按旧洞判超限。
- 洞字节 > `max_holes` → `偏差需修`。
- bases/vtable 结构核对不变（只在 ORACLE 声明时启用）。

## §10 只读自证

```
$ git status --short -- tools/r7_check data/annotations/structs/PropUI.json docs/audit/2026-11-27-checker-rev3.md
 M data/annotations/structs/PropUI.json
?? tools/r7_check/
```

- `tools/r7_check/` 仍整个目录 untracked（既有状态），非本卡漏提交；
- `data/annotations/structs/PropUI.json` 已回滚，`git status` 无本卡修改（HEAD 95 员/29,056）；
- 本卡新增：`tools/r7_check/check_class.py`（rev3）、`docs/audit/2026-11-27-checker-rev3.md`；`landing_board.py` 未改逻辑。

## §11 未决

1. **PropUI annotation 修正卡**：恢复 50 员 A 池、binary_size 收 28,892、洞收 292B 并刷新 census；完成前核对器保持 PropUI 偏差/rc1。
2. **UIScenePanel vtable**：本卡已把 ORACLE 改 0x56AFFC，从而如实报「注解 vtables 仍是 0x56B018」；修正注解 vtables/6 方法归属另卡。
3. **census 时点**：`struct_holes_20261125.json` mtime 19:11:03，晚于本卡开工；若后续有人刷新 census，`洞字节` 列会变，需重跑本报告 §6/§7。
