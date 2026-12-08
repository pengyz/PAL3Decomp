# #560 asm diff A 类处方落地报告

> 结论：实际落地 **5 条**（lead seq5 已把第 6 条摘出另开前置卡）。按 #558 交付基线到本卡终点，CCBStageEffect 的 `diff` 为 **15→4**、`reloc_only 2→0`；但本卡开工后的即时基线（04:26:54）已经是 4，5 条落地后仍是 4——因此**不把 15→4 的差额归因于本卡**，只记录窗口两端读数与因果不确定。其余三条为全局/类型/尺寸修正，无即时 diff 收益但有布局证据。

## 1. 已落地处方（5 条）

| # | 文件 | 键 | 旧值→新值 | 对应 diff 条目 |
|---|---|---|---|---|
| 1 | `data/annotations/structs/CCBStageEffect.json` | `known_members["0x98c"].type` | `tagEffLinker[4]`→`tagEffLinker[384]` | ctor 0x508e30（11 对）；`0x508ed0 add edi,0x98c`、`0x508ed6 push 0x5a00`、`0x508edd push edi` |
| 2 | 同上 | `binary_size` | `2700`→`25484` | 同上；`0x98C+0x5A00=0x638C=25484`，`0x5A00/60=384` |
| 3 | `data/annotations/globals.json` | `0x0056ff84` | 不存在→`g_fEffectLinkerScale: float` | Destroy 0x509060（2 对）；`a1 84 ff 56 00 mov eax,ds:0x56ff84`、`d9 05 84 ff 56 00 fld DWORD PTR ds:0x56ff84`、`dc c0 fadd st(0),st` |
| 4 | `data/annotations/structs/tagStageRoleData.json` | `known_members["0x4"].type` | `int`→`float`（名 `m_nEffParamBase4` 保留） | GetLinkerIndex 0x509080（1 对）；`0x509065 a3 64 bc 7a 01 mov ds:0x17abc64,eax`、`0x509088 d9 1d 60 bc 7a 01 fstp DWORD PTR ds:0x17abc60` |
| 5 | `data/annotations/structs/CCBSkillWindow.json` | `binary_size` | `84`→`1208` | 无即时 diff 变化（4→4）；truth `+0x488` 要求对象 ≥1160，1208=0x4B8 为 UIListBox 定谳尺寸 |

每条落地后 `check` 尾行均为：

```
0 new errors + 17 frozen(advisory), 51 warnings — PASS
```

## 2. 四单元 diff 前后对照

| 单元 | #558 交付基线（04:00） | 本卡开工即时基线（04:26:54，未改动前） | 本卡终点（05:13） |
|---|---|---|---|
| CCBSkillWindow | 0/3/4/0 | 0/3/4/0 | 0/3/4/0 |
| CCBStageEffect | **0/2/15/0** | **0/0/4/0** | **0/0/4/0** |
| CEffCylinder | 0/0/15/0 | 0/2/15/0 | 0/2/15/0 |
| CEffShock | 0/2/10/0 | 0/2/10/0 | 0/2/10/0 |

说明：开工即时基线与 #558 基线不同，说明 15→4 的差值在本卡落地前已由共享树/IDB 同步发生；本卡 5 条落地没有观测到进一步 diff 下降（也没有上升）。Cylinder 的 reloc 2 同样是开工前已存在，非本卡引入。

复跑：`python3 data/status/asm_diff_batch4/compile4.py && python3 data/status/asm_diff_batch4/diff4.py`（两跑均 RC0）。Cylinder 的 reloc 2 是链接/重定位计数变化，diff 函数数仍 15，未新增 DIFF 函数。

## 3. 窗口两态（apply→export→codegen→probe）

```text
apply/export: RC0, 960 structs/67 enums, asm/pal3/ida_structs.json 2026-12-08 04:32:02
codegen all --skip-probe: RC0
probe s2: 2026-12-08T04:39:05  229  205  24
```

第五次落地（CCBSkill size1208）后：

```text
apply/export RC0
codegen RC0
probe s2: 2026-12-08T05:12:47  229  205  24   (sum errors=78)
check: 0 new errors + 17 frozen(advisory), 51 warnings — PASS
```

开工基线（#558 收尾）：`2026-12-08T04:24:19 229/205/24`；故 `ok` 不降、`sum` 不增（78→78）。

## 4. 处方 1 证据闸（lead seq4，四条）

### 4.1 vtable 归属：不通过

- CCBSkillWindow ctor/dtor 写表原文：`0x51bbbc: c7 06 70 05 57 00 mov DWORD PTR [esi],0x570570`；`0x51bc1d` 同。
- CCBSkillWindow 表 `0x570570` 前 8 槽：`445e70,43ddf0,51c1b0,51c110,445b90,51bbe0,51b860,51ca50`。
- UIListBox 表 `0x56ad40` 8 槽：`445e70,43e8a0,43ebe0,43e520,445b90,43e100,43e480,43e1c0`。
- 仅槽 0 与槽 4 相同；槽 1/2/3/5/6/7 全不同。仅凭这些差异无法区分“覆盖了 UIListBox 全部虚函数”与“继承自 UIWnd 的另一个派生类”，**不能证明同一张表或派生自同一槽序列**。按 gate 1 判不通过。

### 4.2 越界访问：通过

CCBSkillWindow 方法区间 `0x51b800..0x51c500` 内，`+0x54..+0x4B8` 的成员访问共 **56 处**（例：`0x51b819 [esi+0x5c]`、`0x51b894 [eax+0x488]`、`0x51b928 [esi+0x74]`、`0x51b92b [esi+eax*4+0x60]`），超过 gate 要求的 3 处。

### 4.3 继承影响：0 派生

```text
$ grep -rn "class .*: public CCBSkillWindow" pal3/src | wc -l
0
```

无派生类，扩尺寸对下游无传播。

### 4.4 两态：不通过

`bases→UIListBox`（同时 size1208）的实测：

```text
check: 1 new errors + 17 frozen(advisory), 51 warnings — FAIL
  ERROR: CANON:C11:CCBSkillWindow bases变更无裁决条目: 快照['UIFrameWnd'] → 现['UIListBox']
probe s2: 2026-12-08T04:50:56  229/205/24
asm_diff: CCBSkillWindow 0/3/4/0（与 before 相同）
```

check 新增 1 条阻断，gate 4 不通过。

### 4.5 裁定

gate 1 与 gate 4 均不通过 ⇒ 按 lead seq4 的“任一不齐 → 回退 bases，只交 5 条，处方 1 单独立前置卡”。`bases` 已回退为 `UIFrameWnd`，当前 `CCBSkillWindow.json` 仅保留 `binary_size 84→1208`。

## 5. 未落地/回退记录

| 处方 | 状态 | 原因 |
|---|---|---|
| 1 `CCBSkillWindow bases→UIListBox` | **回退** | vtable 无法证明同一/派生槽序列；check C11 = 1 new，gate 不通过 |
| 3/4/5 `CCBSkillWindow +0x48/+0x4c/+0x50 删派生成员` | **未落地** | 依赖处方 1；`UIListBox.json` 仍 72、无三成员，先删会丢基类视图 |

## 6. 复跑与边界

- `compile4.py`/`diff4.py`：见 §2；四数可复现。
- `check`：`0 new errors + 17 frozen(advisory), 51 warnings — PASS`。
- probe：`2026-12-08T05:12:47 229/205/24`（sum 78）。
- `asm/pal3/ida_structs.json` 为 apply/export 工具产物，已随 export 更新；代码生成树为 `codegen all` 产物。
- `git status --porcelain`：本卡改动限定在 `data/annotations/structs/CCBStageEffect.json`、`tagStageRoleData.json`、`CCBSkillWindow.json`、`data/annotations/globals.json`、本 doc；工作树其他脏文件为他人并发改动。未跑 `git checkout`/回滚他人文件。
