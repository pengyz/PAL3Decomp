# L1 复失归因：204 → 197/193 的 7 条（附 CEffExplosive 4 条中间态）

卡：#81。只读取证，未跑 apply/export/codegen/probe/match，未改 `s4_baseline.json`、`data/annotations/structs/**`。

## 0. 结论速览

| # | 符号 | VA | 单元编译态（census 03:58:33） | 三态 | 修法落点 | ev |
|---|------|----|------------------------------|------|----------|
| 1 | `CCBPanelSlot::\`scalar deleting destructor'` | 0x004431b0 | CCBUIPanel.cpp fail 4 | 真退化（可修） | 补 `CCBPanelSlot::~CCBPanelSlot` 定义 | ev_0085 |
| 2 | `CCBUIPanel::FocusCurrentRole` | 0x00449b90 | CCBUIPanel.cpp fail 4 | 真退化（可修） | 先修 CCBUIPanel.cpp 的 4 条编译错 | ev_0086 |
| 3 | `CCBUIPanel::SetUserData` | 0x00449980 | CCBUIPanel.cpp fail 4 | 真退化（可修） | 补 `CCBUIPanel::SetUserData(int)` 定义 | ev_0087 |
| 4 | `CCBUIPanel::\`scalar deleting destructor'` | 0x004461d0 | CCBUIPanel.cpp fail 4 | 真退化（可修） | 先修 CCBUIPanel.cpp 的 4 条编译错 | ev_0088 |
| 5 | `UICoverFrm::SetCoverTexture` | 0x0044db50 | UIScenePanel.cpp fail 4 | 真退化（可修） | 修 UIScenePanel.cpp 编译错，让 0x44db50 以新归属发射 | ev_0089 |
| 6 | `UIPushButton::IsHidden` | 0x004538d0 | UIPushButton.cpp fail 4 | 真退化（可修） | 先修 UIPushButton.cpp 的 4 条 C2660 | ev_0090 |
| 7 | `UIPushButton::\`scalar deleting destructor'` | 0x004407a0 | UIPushButton.cpp fail 4 | 真退化（可修） | 先修 UIPushButton.cpp 的 4 条 C2660 | ev_0091 |

一句话：这 7 条的共同退出分类是 **单元编译 fail ⇒ 该单元整体不参与比对**，不是 match 比较逻辑丢函数，也不是符号人口重算；
它们上次成为 L1 是在 03:1x 那版 `pal3/src` 上，03:21（#177 六方法重挂注解）→ 03:25 codegen 之后三个单元重新生成成编译不过的形态。

## 1. 证据基线与口径

| 读数 | 文件 / 命令 | 时间 |
|---|---|---|
| 204 基线（l1=204, partial=882） | `data/status/s4_baseline.json`（工作树，match 之后被 ratchet 还原的上一轮） | mtime 2026-11-28 03:58:22 |
| HEAD 基线（l1=189） | `git show HEAD:data/status/s4_baseline.json`（HEAD=40cf49fbd） | — |
| 03:51 同一次 LOST 明细（l1=193, partial=843） | `data/status/archive/s4_diff_detail_regressed_20261128T035104.json` | 03:51:04 |
| 03:58 同一次 LOST 明细（l1=197, partial=839） | `data/status/archive/s4_diff_detail_regressed_20261128T035822.json` | 03:58:22 |
| 204 那版的比对面（有 CCBUIPanel.cpp 19 条 partial） | `data/status/s4_diff_detail.json`（l1=204, partial=882） | mtime 03:58 |
| 单元编译态 | `data/status/probe_census.json`（generated_at 2026-11-28T03:58:33，229/161/68） | 03:58:33 |
| 源码时间戳 | `pal3/src/Misc/CCBUIPanel.cpp` 03:25:56、`UIPushButton.cpp` 03:27:24、`UIScenePanel.cpp` 03:27:28、`CCBPanelSlot.cpp` 03:25:22 | — |

比对口径：`match` 只比对**编译出 obj 的函数**；某单元编译 fail 则整单元退出比对（明细 `units` 里该单元整体缺席），不产生 partial 行。`s4_baseline` 的 rows 保留「上次成为 L1」的状态，因此单元一旦不再参与比对，下一次 ratchet 就把它记成 LOST。

## 2. 逐条四列

> 列②「是否发射」= `pal3/src` 里能否 grep 到该符号的**定义**（不是调用点）；列③「是否进比对」= 是否出现在 03:58 明细的 `units[*]` 的 partial 行（该明细只存 partial，L1 不入表），或该单元整体缺席。

| # | 符号 | VA / size | ①HEAD 基线 L1 | ②是否发射 | ③是否进比对（03:58） | ④退出分类 | 三态 |
|---|------|-----------|---------------|-----------|----------------------|-----------|------|
| 1 | `CCBPanelSlot::\`scalar deleting destructor'` | 0x004431b0 / 30 | 否（HEAD 189 无此名） | **否**：`CCBPanelSlot.h:41` 只声明 `virtual ~CCBPanelSlot();`，`grep -rn 'CCBPanelSlot::~CCBPanelSlot' pal3/src` 0 命中 | 否：单元 CCBUIPanel.cpp 整体缺席（census fail 4） | 单元编译 fail（连带定义未发射） | 真退化 | ev_0085 |
| 2 | `CCBUIPanel::FocusCurrentRole` | 0x00449b90 / 66 | 否 | 是：`CCBUIPanel.h:43` 声明、`CCBUIPanel.cpp:2019` 定义 `char CCBUIPanel::FocusCurrentRole()` | 否：CCBUIPanel.cpp 缺席 | 单元编译 fail | 真退化 | ev_0086 |
| 3 | `CCBUIPanel::SetUserData` | 0x00449980 / 13 | 否 | **否**：`CCBUIPanel.h:41` 有声明，`grep -rn 'CCBUIPanel::SetUserData' pal3/src` 只命中调用点（:428/:467/:508/…），无函数定义 | 否：CCBUIPanel.cpp 缺席 | 单元编译 fail + 定义未发射 | 真退化 | ev_0087 |
| 4 | `CCBUIPanel::\`scalar deleting destructor'` | 0x004461d0 / 30 | 否 | 编译器产物：`CCBUIPanel.h:36` `virtual ~CCBUIPanel();`、`CCBUIPanel.cpp:56` 有体；??_G 由编译器生成 | 否：CCBUIPanel.cpp 缺席 | 单元编译 fail | 真退化 | ev_0088 |
| 5 | `UICoverFrm::SetCoverTexture` | 0x0044db50 / 20 | **是**（HEAD 189 行：match_L1 / size 20 / UICoverFrm.cpp） | 旧名**否**：`pal3/src` 只在 `UIScenePanel.h:146` / `UIScenePanel.cpp:912` 以 `int UIScenePanel::SetCoverTexture(int)` 发射（#177 重挂后归属改为 UIScenePanel） | 否：新归属单元 UIScenePanel.cpp 缺席（census fail 4） | 单元编译 fail（源头是归属迁移） | 真退化 | ev_0089 |
| 6 | `UIPushButton::IsHidden` | 0x004538d0 / 11 | 否 | 是：`UIPushButton.h:69` 声明、`UIPushButton.cpp:737` 定义 `BOOL UIPushButton::IsHidden()` | 否：UIPushButton.cpp 缺席 | 单元编译 fail | 真退化 | ev_0090 |
| 7 | `UIPushButton::\`scalar deleting destructor'` | 0x004407a0 / 30 | 否 | 编译器产物：`UIPushButton.h:51` `virtual ~UIPushButton();`、`UIPushButton.cpp:126` 有体 | 否：UIPushButton.cpp 缺席 | 单元编译 fail | 真退化 | ev_0091 |

### 2.1 三个 fail 单元的原始报错（我本地单单元 cl 复跑，仅写 /tmp，未跑管线）

```
pal3/src/Misc/CCBUIPanel.cpp  2434 C2440 '=' : cannot convert from 'const int' to 'int *'
pal3/src/Misc/CCBUIPanel.cpp  2450 C2065 'off_56B22C' : undeclared identifier
pal3/src/Misc/CCBUIPanel.cpp  2477 C2440 '=' : cannot convert from 'const int' to 'int *'
pal3/src/Misc/CCBUIPanel.cpp  2522 C2440 '=' : cannot convert from 'const int' to 'int *'

pal3/src/Misc/UIPushButton.cpp 654/662/675/683 C2660 'UIInitSystem' : function does not take 5 parameters

pal3/src/Misc/UIScenePanel.cpp 617/636 C2440 'type cast' : cannot convert from 'class UIWnd' to 'int'
pal3/src/Misc/UIScenePanel.cpp 1060 C2440 'type cast' : cannot convert from 'double' to 'class TaskBookUI *'
pal3/src/Misc/UIScenePanel.cpp 1060 C2227 left of '->_todo_456200' must point to class/struct/union
```

census 03:58:33 三单元状态：`CCBUIPanel.cpp fail 4`、`UIPushButton.cpp fail 4`、`UIScenePanel.cpp fail 4`；同批 `CCBPanelSlot.cpp ok`、`UICoverFrm.cpp ok`、`CEffExplosive.cpp ok`。

### 2.2 时间线（为什么说 03:25 那一版把单元改坏了）

| 时间 | 事件 | 证据 |
|---|---|---|
| 03:07 前后 | 204 那轮比对面里 CCBUIPanel.cpp 有 19 条 partial ⇒ 当时编译通过，7 条可参与比对 | `data/status/s4_diff_detail.json` 的 `units['pal3/src/Misc/CCBUIPanel.cpp']` 19 行 |
| 03:21 | `UICoverFrm.json` / `UIScenePanel.json` / `UIGameFrm.json` / `SkillUI.json` mtime 03:21（#177「UICoverFrm 六个旧类方法按 #166 重挂」注解） | 文件 mtime；commit `450db46e2`（03:46:54）标题即该重挂 |
| 03:25–03:27 | codegen 重新生成：`CCBUIPanel.cpp` 03:25:56、`CCBPanelSlot.cpp` 03:25:22、`CEffExplosive.cpp` 03:25:58、`UIPushButton.cpp` 03:27:24、`UIScenePanel.cpp` 03:27:28 | 文件 mtime |
| 03:37 / 03:51 / 03:58 | 三次 match 报 LOST（7/11/7） | 见 §1 明细文件 |

## 3. 为什么 7 条变 11 条又回落（§0 的必答段）

7 条是稳定集合：它们所在三个单元从 03:25 那版起就编译 fail，三次 match 都没有比对它们，ratchet 每次都相对「204 基线」记 LOST。

11 条多出来的 4 条是 `CEffExplosive::AllocEffect`(0x…、size27)、`GetEditorObjDescription`(size104)、`GetEditorTaskDescription`(size172)、`??_G`(size30)：
- 03:51 明细（`…T035104.json`）里这 4 条**作为 partial 行出现**，diff 数分别 23/68/109/25；同明细里 CEffExplosive 共 13 行 partial，diff 普遍很大（如 `Create` diff 721/774、`UpdateFrame` 713/761）——这是一个**整体走样**的编译结果，不是单点差异。
- 03:58 明细（`…T035822.json`）里这 4 条**从 partial 消失**（即回到 L1/不再计 partial），其余 9 条 CEffExplosive partial 仍在、diff 明显收小（`ResetState` 311→150、`Create` 721→563、`Destroy` 372→274…）。
- `pal3/src/Effect/CEffExplosive.cpp` 的 mtime 是 **03:25:58**，早于两次 match，说明这 4 条的回落在**没有改源**的情况下发生。

结论：11 条里的那 4 条是 03:51 那一次比对的**中间态**——匹配侧在该轮拿到的 CEffExplosive 编译/比对状态与 03:58 那轮不同（明细 diff 整体偏大），在源文件未变的前提下于 03:58 自行回落。能确定的是「不是新退化、也没回到最终态以外」，**具体是哪一步（03:25 codegen 与 03:51 之间是否有别人重编译/用了不同 include 链或 worktree）缺当时 obj 与运行环境快照**，按卡面三态判 **证据不足**，需的探针就是两次 run 的 obj 校验和与 cwd/include 参数。

这 4 条（4 行，供后续卡引用，不进 7 条主表）：`CEffExplosive::AllocEffect` / `GetEditorObjDescription` / `GetEditorTaskDescription` / `\`scalar deleting destructor'`（单元 03:58 为 ok；03:51 为 partial 中间态，03:58 回落；登记 `ev_0092`）。

## 4. 修法落点（按单元分组，不按符号）

1. **CCBUIPanel.cpp（4 条）**：先修 4 条编译错——`C2440 const int → int *`（:2434/:2477/:2522）与 `C2065 off_56B22C`（:2450）；修好后再补 `CCBUIPanel::SetUserData(int)` 定义（:41 目前只有声明）与 `CCBPanelSlot::~CCBPanelSlot` 定义（`CCBPanelSlot.h:41` 只有声明）——这两个定义缺失即使编译过了也会让符号不发射。两个 ??_G 是编译器产物，前两步修好自然回来。
2. **UIPushButton.cpp（2 条）**：4 条 `C2660 'UIInitSystem' : function does not take 5 parameters`（:654/:662/:675/:683）先修；??_G 依赖同一单元编译通过。
3. **UIScenePanel.cpp（1 条，`UICoverFrm::SetCoverTexture` 0x44db50 的现归属）**：`C2440 UIWnd→int`（:617/:636）、`C2440 double→TaskBookUI*` + `C2227 _todo_456200`（:1060）先修；归属迁移本身是 #177/#166 的决定，不要求改回旧类，只要求新归属单元编译通过、0x44db50 能再次以 `?SetCoverTexture@UIScenePanel@@QAEHH@Z` 参与比对。

## 5. 归属与只读声明

- 7 条结论全部登记 `data/status/evidence_ledger.json`：`ev_0085`–`ev_0091`（§2 主表行尾逐条对应，均 `status=open`，authority=B）；§3 的 4 条中间态登记 `ev_0092`（authority=C，证据不足）。
- 本卡未跑 `apply/export/codegen/probe/match`；§2.1 的编译错来自我本地对单个 `.cpp` 的 cl 复跑（输出只写 `/tmp`，不触碰仓库产物），用于复核 census 的 fail 行号与报错原文。
- `s4_baseline.json` 未被本卡改动、无 rebaseline 键；`data/annotations/structs/**` 未改。
- 读数三限定：L1 数字按 `match` 当轮输出记；本轮 03:58 的 197 是在 l1=204 的上一基线下的 ratchet 结论，且 population 已被外部改动影响（`1234/1349` 一族），跨轮 L1 不宜直接外推为总体质量。
