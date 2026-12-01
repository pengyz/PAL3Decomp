# UIListBox 宽度四形态收口与 A/B/C 决策表（零落地）

> 收口对象：同一份 PAL3 二进制里，`vtable 0x56AD40`（`ctor 0x43DFC0`）的对象宽度有四种读法：**72 / 1208 / 1244 / 1288**。
> 本卡零落地：不改 JSON、不建新类型、不跑 apply/export/codegen/probe/match；产物只有本文。

## 1 四形态证据表

### 1.1 72（A 级，但是「基类视图」）

- 依据：`0x43DCD0` 体内写 `[esi+0x44]` 后 `ret`（`data/status/_disasm_cache.txt` 行 82390/82391 为 `0x43DCE5/0x43DCE9` 附近），`0x43DE40` 把 `[esi+0x44]` 当 `gbTexture*` 释放（`test ecx,ecx; call [0x56a58c]; mov [esi+0x44],0; call 0x445c10`）。
- 判读：72 只覆盖到 `m_pbktex@0x44` 的基类部分；它与 `0x43DFC0`（同一 vtable 家族、体写到 `[esi+0x4B4]`）**不是同一个对象的完整宽度**。19 个注解子类当前都以这个 72 视图为基类（偏移 0）。

### 1.2 1208 = 0x4B8（A 级，宿主 `UIRoleSelect`）

- `UIRoleSelect.m_list` 声明在 `@0x58`；`0x58 + 0x4B8 = 0x510`，而 `0x510` 正是 `m_bk` 的起点（`UIRoleSelect.json` 相邻成员链）。
- `ctor 0x43DFC0` 体内最大写为 `[esi+0x4B4]`（`0x43E0CB`），`+0x4B8` 是首个未写边界 ⇒ 该宿主里对象实际跨度 0x4B8。
- 同族 `0x43DCD0`（72 视图）写到 `[esi+0x44]` 即止，二者并存说明二进制里存在「同一 vtable 家族、两种宽度」的两个构造入口。

### 1.3 1244 = 0x4DC（A 级，宿主 `PropUI.ml_ListProp@0x6474`）

- `0x46D387 lea [esi+0x6950]`、`0x46D392 call 0x4422E0`（`UIFrameContainer::Create`），下一条容器构造在 `0x69E8`。
- 从 `0x6474` 到下一构造点 `0x69E8` 的跨度 `0x574=1396`，扣掉 `UIFrameContainer.binary_size=152`（`0x98`，见 `UIStatic.json` 同族的 `UIFrameContainer.json`）后为 `0x574−0x98=0x4DC=1244`；`ml_ListProp` 元素跨度按 0x4DC 计，且 `+0x14` 处有 `m_nDimH` 一类标量成员（`0x46D4xx` 段）。
- 限定：1244 是 **PropUI 宿主里的定界值**，不是 `sizeof(UIListBox)` 的直接证据（无 `sizeof`/`new` 直证）。

### 1.4 1288 = 0x508（A 级，宿主 `MagicUI` 七成员）

五条类内 `lea`（全部落在 `MagicUI::InitUILayout 0x48A390..0x48B34A`）：

| VA | 指令 | 指向 |
|---|---|---|
| `0x48B2F4` | `mov edx,[esi+0x33D48]` | `ml_FengList` 首元素 +0x1D4 |
| `0x48B2FA` | `lea ecx,[esi+0x33D48]` | `ml_FengList` |
| `0x48B311` | `lea ecx,[esi+0x33C18]` | `ml_CardList` |
| `0x48B323` | `lea ecx,[esi+0x33CB0]` | `ml_ItemList` |
| `0x48B335` | `lea ecx,[esi+0x33DE0]` | `ml_EquipList` |

七个成员首地址（`InitUILayout` 内连续构造，`0x3366C` 起）：`0x3366C→0x33B74→0x3407C→0x34584→0x34A8C→0x34F94→0x3549C`，相邻差均为 **0x508=1288**；末元素跨度止于 `0x3549C+0x508=0x359A4`。

> 更正原稿一处笔误：此前写的 `0x364A0` 不是本组的下一构造点——`grep 0x364a0 data/status/_disasm_cache.txt` 命中 0，`0x364A0−0x3549C=0x1004` 也不是 0x508。`InitUILayout` 内另有第二组数组 `0x3A8C4→0x3AD7C→0x3B234→0x3B6EC→0x3BBA4→0x3C05C→0x3C514→0x3C9CC`（差 0x4B8=1208），属另一成员，不在本表 1288 的判据内。

### 1.5 四形态关系（不是同一数字的四个版本）

| 形态 | 覆盖范围 | 强度 |
|---|---|---|
| 72 | 基类视图（`m_pbktex@0x44` 为止） | A（指令），但**不是完整对象宽度** |
| 1208 | `UIRoleSelect` 宿主内元素跨度 | A（宿主） |
| 1244 | `PropUI` 宿主内 `ml_ListProp` 定界 | A（宿主），非 `sizeof` 直证 |
| 1288 | `MagicUI` 七个列表成员跨度 | A（宿主） |

结论：72 是「基类」，1208/1244/1288 是三个**不同宿主**里量到的元素宽度；四者不能互相替代。

## 2 不可单点落：量化

### 2.0 关于卡面「21 个继承类」——实为 19 类（行数与类数分开）

`/tmp/c193/errclasses.txt` 共 21 行，`awk` 逐行看：**19 行是类名**，另 2 行是同一次 check 里 SaleUI 的 `ERROR`（`member overlap`、`gap=-15188`），不是类。两种独立数法都得到 19：

- `bases[].name=="UIListBox"` 直接子类：**19**（#204 清单：CCBRoleState/CCBStage/CCBUI/CCBUICtrl/CCBUIPanel/CScreenMode/EquipUI/LineupUI/MainEquipUI/MainPropUI/RoleStatePanel/SaleUI/SkillUI/StateUI/SwordUI/UICoverFrm/UIScenePanel/UITitle_ArcSave/UITitle_YXXX）；
- 含间接继承的传递闭包：**19**（上述类均未再被二级继承）。

因此下文按 **19 类** 计；若卡面坚持 21，需要指出第 20、21 个类名——目前盘上找不到。

实验（#193，已回滚）：把 `UIListBox.binary_size` 由 72 改 1288、其余不动，`python3 pipeline/check_annotations.py` → **`318 new errors + 22 frozen(advisory), 114 warnings — FAIL`**。

逐类条数（`/tmp/c193/check_after.txt`，`grep -oE 'C10:([A-Za-z0-9_]+):'` 计数）：

| 类 | 条数 | 类 | 条数 |
|---|---|---|---|
| CScreenMode | 60 | MainPropUI | 10 |
| CCBUI | 59 | UITitle_ArcSave | 9 |
| CCBRoleState | 29 | SaleUI | 7（另 2 条结构错） |
| EquipUI | 25 | SkillUI | 5 |
| MainEquipUI | 20 | UITitle_YXXX | 4 |
| CCBStage | 17 | UICoverFrm | 3 |
| SwordUI | 16 | StateUI | 3 |
| RoleStatePanel | 16 | CCBUIPanel | 3 |
| UIScenePanel | 14 | CCBUICtrl | 2 |
| LineupUI | 14 | **小计（19 类）** | **316** |

- 另 **2 条属 `RoleCamera`**（`m_nStackSize` 落进 `gbCamera` 子对象区），它不是 UIListBox 子类，属同次 check 的既有 C10（22 条 frozen 之一）；因此「318 全由 UIListBox 引起」不成立，**UIListBox 直接造成 316 条/19 类**，318−316=2 条需归到既有冻结项。
- SaleUI 越界：`m_ListBoxes(UIListBox[17])@99204 ends@121100 > next m_unk_0x1884c@100428`、`members extend to +121100 but binary_size=105912 (gap=-15188)`；17×1288=21896，越界 **15188B**。
- 机理：基类子对象区由 72 扩到 1288 后，19 个派生类里原本落在 `[72,1288)` 的字段全部「落入基类子对象区」触发 CANON C10；这不是补成员能解的（成员越补越往后顶）。

## 3 A/B/C 决策表

| 方案 | 做法 | 影响面/风险 | 工作量 | 复跑命令 | 判定 |
|---|---|---|---|---|---|
| **A 闭包后移** | 改 `UIListBox=1288`，把 19 个派生类 `[72,1288)` 内字段整体后移 1216B，并补齐九成员 | 316 条 C10；#82 同型迁移前科（L1 204→199）；SaleUI 17×1288 越界 15188B | 19 类×数十偏移 + SaleUI 数组改声明 | `check_annotations.py`、`cli.py probe all`、`cli.py match` | **否**：风险>收益 |
| **B 宿主内联尾** | 基类保持 72；在 9 处 A9 宿主把「1216B 内联尾」写成宿主自己的成员（`unsigned char m_ListBoxTail[1216]` 或等价显式 struct），不建新类型 | 9 处各自 +1216B；需证明每处宿主类尾有足够空间（MagicUI 七处跨度 1288 已含尾；PropUI/MainEquipUI/UIRoleSelectDialog 需逐处验）；缺语义名，需 `name_note` 说明为跨度占位 | 9 处成员+9 段 note；不动 19 个派生类 | 同上 + `git diff --stat` | **否**：9 处内联尾会与 #82 的「占位填充污染证据」同型，且 PropUI 1244 与 1288 的差 44B 无法用同一尾长解释 |
| **C 两类型**（推荐） | ①现 72B 类型改名 `UIListBoxBase`，19 个直接子类只改 `bases` 指代；②新建 `UIListBox`=1288，只给 `MagicUI` 七个 + `MainEquipUI.ml_Equiplist@0x316b0` + `UIRoleSelectDialog.m_list@0x318`；③`PropUI` 1244、`UIRoleSelect` 1208 各自专名类型；④SaleUI 不动 | 新增 3 个类型 + 19 处 bases 改指（#204 清单已交：偏移全 0、binary_size 不变、check 0 new）；A9 九处逐宿主落地可分卡 | 改名卡 + 3 个宿主落地卡 | 同上 | **推荐**：与四形态证据一致，且不动 SaleUI |

**B 的验法（若将来仍要试）**：先在 `MagicUI` 单点写 1216B 尾，`check` 预期 0 new（宿主是值容器，不涉及派生类），再用该宿主单元 scoped probe 与 `match` 确认 population 不缩；PropUI 1244 同法验，差 44B 单独记。

## 4 为什么不是「72 改名了事」

72 的 `ctor 0x43DCD0`/`dtor 0x43DE40` 只覆盖基类（`m_pbktex@0x44`），而 `0x43DFC0` 体写到 `[esi+0x4B4]`——同一 vtable 家族、两种宽度。C 方案正是把两个身份拆开（`UIListBoxBase` 与 `UIListBox`），而不是给 72 续命。

## 5 零落地证明

```
$ git status --porcelain data/annotations/
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
?? data/annotations/decompile_plan.json
```

- 两条 `??` 为他人未跟踪文件（#201 归档与解压计划），`structs/` 0 改动；`UIListBox.json` 仍 `binary_size=72`。
- 本卡未跑 apply/export/codegen/probe/match；`data/status/s4_baseline.json` 未动。

```
$ python3 pipeline/check_annotations.py | tail -3
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突

0 new errors + 22 frozen(advisory), 158 warnings — PASS
```

> 口径：卡面 checklist 写的是「`0 new errors + 22 frozen(advisory), 114 warnings — PASS`」，那是本卡提交时刻的读数；本机现读为 **158 warnings**（同日并发改动在增删 warning 文本），**`0 new errors + 22 frozen` 三段不变**。三个读数（113 → 114 → 158）的 `0 new`/`22 frozen` 一致，故以「0 new + 22 frozen」为门禁，warning 数随并发漂移。

```
$ python3 -c "import json;d=json.load(open('data/status/s4_baseline.json'));print(d['stats'])" | cut -c1-160
{'symbols': 1389, 'matched': 1273, 'unmatched': 269, 'match_L1': 207, 'match_L1_semantic': 12, 'partial': 914, 'oob': 0, 'compile_skip': 1, ...
```

- `baseline_l1=207`、`matched=1273`、`rebaseline` 键不存在（无重锚）。

## 6 自述可核

本文件行数/**sha256**/`git diff --stat` 均以提交时刻实测为准（提交说明里给原文）。`git diff --stat` 当场为 14 files changed / 3852 insertions / 973 deletions，其中本卡贡献仅本文件；其余为当日并发改动与 `s4_*` 基线文件（非本卡写域）。`git status --porcelain data/annotations/structs` 为 0 行。
