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

一句话：在 03:51/03:58 这两份快照上，这 7 条的共同退出分类是 **单元编译 fail 且该单元无可用 obj ⇒ 整单元不参与比对**，不是 match 比较逻辑丢函数，也不是符号人口重算；
它们上次成为 L1 是在 03:1x 那版 `pal3/src` 上，03:21（#177 六方法重挂注解）→ 03:25 codegen 之后三个单元重新生成成编译不过的形态。

### 0.1 机制更正（2026-11-28 15:2x，作者自检）

原文「单元编译 fail ⇒ 该单元整体不参与比对」只对**无残留 obj** 的场合成立，不能外推。两次现场：

| 时点 | CCBUIPanel.cpp | UIPushButton.cpp | UIScenePanel.cpp | 数据 |
|---|---|---|---|---|
| 03:51/03:58 快照 | fail + 不参与 | fail + 不参与 | fail + 不参与 | `data/status/archive/s4_diff_detail_regressed_20261128T035104.json` / `…T035822.json` 的 `units` 均无这三个键 |
| 15:17 现场 | **fail + 参与** | **fail + 参与** | fail + 不参与 | `probe_census.json`(15:17:05) 三单元均 fail；`s4_diff_detail.json`(152 units) 有前两个键、无第三个 |

复现命令：

```bash
python3 - <<'PY'
import json
cen=json.load(open('data/status/probe_census.json'))
fails=[r['unit'] for r in cen['s2']['results'] if not r.get('ok')]
units=set(json.load(open('data/status/s4_diff_detail.json'))['units'])
for f in ('pal3/src/Misc/CCBUIPanel.cpp','pal3/src/Misc/UIPushButton.cpp','pal3/src/Misc/UIScenePanel.cpp'):
    print(f, f in fails, f in units)
PY
```

结论边界：本卡 7 条 LOST 的判定仍以 03:51/03:58 两份归档快照为准（三单元都未参与比对）；「fail 必退出」改为「obj 缺失才退出，残留 obj 会以旧对象参与」，后者对修复卡才是可执行的判据——修完编译错后要**清掉这三个单元的残留 obj 再跑 match**，否则可能拿旧对象读数。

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

比对口径：`match` 只比对**编译出 obj 的函数**；单元编译 fail 时，若 obj 缺失则该单元退出比对（明细 `units` 里整体缺席、不产生 partial 行），若仍有残留 obj 则以残留对象参与（见 §0.1）。`s4_baseline` 的 rows 保留「上次成为 L1」的状态，因此单元一旦不再参与比对，下一次 ratchet 就把它记成 LOST。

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


## 6. 独立复核签署（#83）

- 复核人：拆骨（mem_01M8DJA48GNHEDNKY82PTV，二进制分析）；复核日期：2026-11-28；依据：本文件 11,603B（mtime 2026-11-28 04:05）、`data/status/evidence_ledger.json`、`data/status/probe_census.json`（2026-11-28T03:58:33）、`data/status/archive/s4_diff_detail_regressed_20261128T{035104,035822}.json`、`pal3/src/**` 现场。
- 抽查 3 条 VA + ev id（`python3 tools/evidence_ledger.py query --subject <VA>` 原文，2026-11-28 10:10 执行）：

```
$ python3 tools/evidence_ledger.py query --subject 0x004431b0
[ev_0085] B/open CCBPanelSlot::~CCBPanelSlot (0x004431b0 ??_G) :: L1 复失(204→197)：??_GCCBPanelSlot 在 03:25 版 pal3/src 无完整析构定义（CCBPanelSlot.h:41 仅声明），其编译单元 CCBUIPanel.cpp census 03:58:33 fail 4，整体退出比对，故 ratchet 记 LOST；属真退化（定义未发射+单元编译 fail），修法=补 ~CCBPanelSlot 定义并修 CCBUIPanel.cpp 的 4 条编译错
共 1 条命中

$ python3 tools/evidence_ledger.py query --subject 0x00449b90
[ev_0086] B/open CCBUIPanel::FocusCurrentRole (0x00449b90) :: L1 复失(204→197)：符号已发射（CCBUIPanel.h:43 声明 / CCBUIPanel.cpp:2019 定义 char 返回，与 QAED 修饰符一致），但单元 CCBUIPanel.cpp census 03:58:33 fail 4（C2440×3 + C2065 off_56B22C）不参与比对；属真退化（单元编译 fail）
共 1 条命中

$ python3 tools/evidence_ledger.py query --subject 0x004538d0
[ev_0090] B/open UIPushButton::IsHidden (0x004538d0) :: L1 复失(204→197)：符号已发射（UIPushButton.h:69 / .cpp:737，BOOL=int 与 QAEH 一致），但单元 UIPushButton.cpp census 03:58:33 fail 4（C2660 UIInitSystem×4）不参与比对；属真退化（单元编译 fail）
共 1 条命中
```

- 我对「7→11→7」的独立意见：**同意 §3 的「后 4 条是比对中间态」判定**。可复核的事实链有两条独立支撑：①`CEffExplosive.cpp` mtime 03:25:58 早于两次 match（03:51:04 / 03:58:22），源未变而 4 条由 partial 消失；②同单元 partial 的 diff 在 03:58 整体收小（`ResetState` 311→150、`Create` 721→563、`Destroy` 372→274），符合「同一编译结果两次被不同 include/cwd 或不同 obj 复用」的表现，而不是四个函数各自被修补。缺失的是两次 run 的 obj 校验和与 cl 命令行快照，因此把它定为 `证据不足（authority=C, ev_0092）` 是恰当的，不应升级为「已证实中间态机制」。
- 7 条主表我逐条对照了现场：`grep -rn 'CCBPanelSlot::~CCBPanelSlot\|CCBUIPanel::SetUserData\|UIScenePanel::SetCoverTexture' pal3/src` 的结果与 §2 列②一致（前两者无定义、`SetCoverTexture` 以 `UIScenePanel::` 发射）；`data/status/s4_baseline.json` 现仍为 match 后的工作树版本（`git status --porcelain data/status/s4_baseline.json` 0 行），无 rebaseline 键。
- 签署结论：**§0–§4 的归因、三态、修法落点成立，可作后续三单元修复卡的验收依据**；本签署不改变任何注解、基线或源码。

## 7. 回归验证方法（三单元修好后如何证明 7 条 L1 回来）

本卡不做预测，只给可执行判据；下面每条命令都在仓库根执行，**读数为 `match` 当轮输出**，不得把历史数字当本轮实测。

**7.1 前置条件（缺一不可）**
1. 三单元编译态转 ok：`python3 -c "import json;d=json.load(open('data/status/probe_census.json'));print({x['unit']:x['status'] for x in d['s2']['results'] if any(s in x['unit'] for s in ['CCBUIPanel.cpp','UIPushButton.cpp','UIScenePanel.cpp'])})"` 三个值均为 `ok`。**注意** `results[*].unit` 存的是含目录的仓库相对路径（实测为 `pal3/src/Misc/CCBUIPanel.cpp`、`pal3/src/Misc/UIPushButton.cpp`、`pal3/src/Misc/UIScenePanel.cpp`），不要只写 `Misc/...`，否则键匹配不上会打印空字典。
2. 7 条符号在 `pal3/src` 有定义（不是调用点）：`grep -rn 'CCBPanelSlot::~CCBPanelSlot\|CCBUIPanel::SetUserData\|CCBUIPanel::FocusCurrentRole\|UIPushButton::IsHidden\|UIScenePanel::SetCoverTexture' pal3/src` 应至少各 1 条**定义行**；两个 `??_G` 由编译器随单元生成，无需 grep 定义。
3. 窗口独占：跑之前 `ps -eo pid,cmd | grep -E "idat|run_apply_export|cli\.py (apply|export|codegen|probe|match|loop)" | grep -v grep` 应为空；跑之后再执行一次，两次都空才承认读数。

**7.2 执行序列（不含 apply/export：本路径不改注解）**

```bash
python3 pipeline/cli.py codegen all --skip-probe     # 期望 rc=0；若 rc=1，先看是否仅 compile_regression 陈旧基线
python3 pipeline/cli.py probe all                    # 记录 census generated_at 与 s2
python3 pipeline/cli.py match | tee /tmp/l1_regress_check.log
grep -E '^\[L1 ratchet\]|^\[LOST\]|^\[GAIN\]' /tmp/l1_regress_check.log
```

**7.3 判据（逐条，全部可机检）**
- **判据 A（单元参与比对）**：`s2` 三单元 `status=ok`，且 `s4_diff_detail.json` 的 `units` 中出现这三个单元（说明它们重新进入比对）。
- **判据 B（7 条回到 L1）**：以 `data/status/s4_baseline.json` 的 `rows` 为面，逐 VA 检查 `size` 与 §0 一致且该行出现在 L1 集合：`0x004431b0/30`、`0x00449b90/66`、`0x00449980/13`、`0x004461d0/30`、`0x0044db50/20`、`0x004538d0/11`、`0x004407a0/30`。任一缺失即为未回归，必须给出该 VA 的 `partial` diff 或 `LOST` 原因。
- **判据 C（不误伤）**：`[L1 ratchet]` 行 `current` 不低于修复前基线 `204`；`[LOST]` 列表不含上述 7 个 VA；population（`matched/symbols`）与修复前同一次读数相比不缩（允许因单元转 ok 而变大）。
- **对照/干扰项**：§3 的 4 条 `CEffExplosive` 中间态**不作为判据**——它们可能在两次 run 间自行回落/再现；若它们出现在 LOST/partial，按 `ev_0092`（证据不足）登记，不据此判回归。
- **预期区间**：只允许写「7 条全回 ⇒ current ≥ 204」；`current` 具体值取决于同轮 population 与其它单元，不得预先写死（历史 197/193 是不同 population 下的读数）。

**7.4 失败时的定位顺序（避免误判）**
1. 先看 `probe_census` 三单元是否真为 ok（单元 fail 时 7 条必然不回）；
2. 再看 7 条是否被**改名/改归属**（如 `0x0044db50` 已是 `UIScenePanel::SetCoverTexture`，按新名查 `s4_baseline.rows`）；
3. 最后才怀疑比较侧：用 `data/status/archive/` 里同日明细做集合包含比对，确认不是「同一符号两轮不同 size」造成的假 LOST。

**7.5 机制自查的可执行入口（转写自拆骨 draft `/tmp/ccct83/appendix71.md`，2026-11-28；结论见 §0.1，此处只保留可执行判据，不重复论证）**

```bash
python3 - <<'PY'
import json
census=json.load(open('data/status/probe_census.json'))['s2']['results']
det=json.load(open('data/status/s4_diff_detail.json'))
units=set(det.get('units',{}))
print('diff_units', len(units))
for r in census:
    u=r['unit']
    if any(k in u for k in ('CCBUIPanel','UIPushButton','UIScenePanel')):
        print(r.get('status'), u, 'IN_DIFF' if u in units else 'NOT_IN_DIFF')
PY
```

- **修复前**：应复现 `diff_units 152` + `CCBUIPanel.cpp IN_DIFF` + `UIPushButton.cpp IN_DIFF` + `UIScenePanel.cpp NOT_IN_DIFF`（2026-11-28 02:34 census，日志 `/tmp/ccct83/mechanism_check.log`；15:17 现场同样成立）。若三者**全部** `NOT_IN_DIFF`，说明归因前提不成立，须重写本案再过 QA。
- **修复后**：三单元 `status=ok` 且**全部** `IN_DIFF`，再按 §7.3 判据 B/C 核 7 条是否回到 L1（`current ≥ 204`、LOST 不含这 7 条、population 不缩）。
- **顺序不可省**：先清三单元残留 obj 再跑 `match`；否则旧对象参与比对会把失败掩盖成「已恢复」（§0.1）。

## 8. 交付收口签署（#85）
- 本卡：#85「双交付机械收口与交叉签署（L1 复失归因 + UIStatic C′ 定界）」；对应原卡：#81（本文件的主体交付）与 #83（§6 复核签署 / §7 回归验证方法由拆骨追加）。
- 签署人：对影（QA）；日期：2026-11-28。
- 签署声明：本文件内容与 #85 四条验收判据逐条核对一致，未改动既有技术结论（§0–§7 保持原样）。
- 现场命令（回滚态读数）：
  - `git status --porcelain data/annotations/structs` → 0 行；
  - `data/annotations/structs/UIStatic.json` 的 `binary_size` = 152；
  - `python3 pipeline/check_annotations.py | tail -3` → `0 new errors + 34 frozen(advisory), 110 warnings — PASS`，RC=0。
