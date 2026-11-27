# SkillUI 落位第三方核对（101,940 / 25 分区 / 53 员外来表）

- 日期：2026-11-27
- 卡号：`#119` tsk_01M8DT6TWM5TF3DZY54Y96（只读；writeScope 仅 `docs/audit/`）
- 对象：`SkillUI`（六类中唯一未做第三方二进制核对的一类）
- 输入：`#84` 落位报告 `docs/specs/2026-11-27-r7-t6-skillui-placement.md`、`#99` 预期 `docs/audit/2026-11-27-skillui-expectation-baseline.md`、`#56`/`#30` 的 25 分区表 `docs/ui-inventory/2026-11-27-skillui-widget-checktable.md:24`

## §0 结论表

| 项 | 第三方实测 | 与 #84 | 判定 |
|---|---|---|---|
| 尺寸 | **101,940 = 0x18E34** | 一致 | PASS |
| 三证 | alloc `push 18E34h` 唯一；ctor 建链 24 段求和 101,940；写界 ≤0x18E00 | 一致 | PASS |
| 注解 | size 101,940、39 员、bases UIListBox@0、表 0x5706CC | #84 终稿 39 员 | PASS |
| 洞面 | before 53 员/4 段/**99,428B** → after explicit 34 员/**0B/0 段**；当前 39 员内存重算 0 洞 | 一致 | PASS（逐笔见 §2） |
| 25 分区 | 25 行、Σ=101,940、端点 0x18E34，无断点缺口 | 一致 | PASS |
| 53 员外来表 | 52/53 与 CCBUI 同名同偏移同型；抽样 10 条两侧访问均 0 | #99 的 B 级结论 | 保留但无义（§4） |
| checker | SkillUI `101940/101940 +0 39 25 待落位(census无条目)`；全表 rc=1 由 PropUI +164 造成 | — | 说明见 §5 |

## §1 尺寸三证

### 1.1 分配立即数

```
$ grep -n "push    18E34h" original/PAL3.exe.asm
445068:                push    18E34h          ; Size
```

asm:445068–445087：`push 18E34h` → `445069 call ??2` → `445076 call sub_525120`（ctor）→ `445087 mov [esi+6C0h],eax`（工厂 `sub_527A80` 存宿主）。`grep -c 18E34h` 全库 1。

### 1.2 ctor 建链（`sub_525120`，asm:441500 起）

| 段 | 偏移 | 长度 | 构造指令 |
|---|---|---:|---|
| 基类 UIListBox | 0x0 | 72 | `441525 call sub_43DCD0` |
| 窗口矩形 | 0x48 | 16 | Init 写 0/0/800/600 |
| 宽高 | 0x58 | 8 | `441534 [58h]=320h`、`441535 [5Ch]=258h` |
| 文本缓冲 | 0x60 | 256 | `sub_5273D0` `_sprintf` 目标（§4 抽样不谈） |
| UIPushButton[5] | 0x160 | 1,240 | `push 0F8h; push 5; ??_L` @441531/441536 |
| 空隙 | 0x638 | 32 | ctor 0 命中 |
| UIFrameContainer[3] | 0x658 | 456 | `sub_4422E0` ×3 @441539/542/545 |
| 344B 类[3] | 0x820 | 1,032 | `??_L(0x158,3)` @441550/553 |
| 3×16B 矩形+旗标 | 0xC28 | 52 | ctor @441694–441709 |
| UIPushButton[2] | 0xC5C | 496 | `sub_440740` ×2 @441554/557 |
| 344B 类 | 0xE4C | 344 | `sub_43A770` @441560 |
| 308B 类[3] | 0xFA4 | 924 | `sub_439030` ×3 @441565/568/571 |
| gbVec3D[2] | 0x1340 | 24 | `??_FgbVec3D` 循环 2 @441573 |
| UIFrameContainer[8] | 0x1358 | 1,216 | `sub_4422E0` ×8 @441583–441604 |
| 标量区 | 0x1818 | 40 | ctor @441702–441705 |
| UIButton 244 | 0x1840 | 244 | `sub_43F7F0` @441611 |
| tagRECT | 0x1934 | 16 | Init @442647–442650 |
| UITextArea | 0x1944 | 192 | `sub_444F60` @441614 |
| UIFrameContainer[2]+8 | 0x1A04 | 312 | `sub_4422E0` ×2 + 0x1B34 8B |
| 5×1,608 槽记录 | 0x1B3C | 8,040 | `sub_401810(...,0x320,2,sub_5254C0)` ×5，步长 0x648 @441630 |
| 槽状态块 | 0x3AA4 | 56 | ctor 写 3AA4/3AAA/3AAC/3AB8/3ABC–3ABE |
| UIParticle[36]×4 | 0x3ADC | 84,096 | `??_L(0x248,0x24)` ×4 @441638/654/662/670 |
| 尾部 40B | 0x1835C | 40 | 2 rect + 2 旗标 + 指针 |
| UIRoleDialog[2] | 0x18384 | 2,736 | `sub_4A12F0` ×2 @441679/682，末 +0x558=0x18E34 |
| **合计** | | **101,940** | 脚本 `assert 101940==sum` |

### 1.3 写界

- ctor 最后构造 `0x188DC+0x558=0x18E34`；全库成员访问最高 `[esi+18E00h]`（asm:168453/168454），无 ≥0x18E34 访问。
- `grep -nE "\+18E3[4-9A-F]h|\+18E[4-9][0-9A-F]{2}h"` 0 命中。
- 三证一致：alloc 101,940 = ctor 链 101,940 = 注解 size 101,940。

## §2 洞面归零复核（99,428 → 0，逐笔）

| 快照 | 成员 | 洞段 | 洞字节 | 来源 |
|---|---:|---:|---:|---|
| before | 53 | 4 | **99,428** | `data/status/archive/struct_holes_before_skillui_20261127.json`（v3 口径内存重算 `git show HEAD` 版） |
| after（explicit） | 34 | 0 | **0** | `data/status/archive/struct_holes_after_skillui_explicit_20261127.json`（中间态：34 员即已零洞） |
| 当前（HEAD+工作树） | **39** | 0 | **0** | 本卡用 `tools/census_struct_holes.census_class()` 对当前 JSON 内存重算，返回 None=零洞；未写 data/ |

**逐笔归因（4 个旧洞 → 谁覆盖，不是改名）**

| 旧洞 | 长度 | 覆盖成员（当前） | 归因 |
|---|---:|---|---|
| 0x48–0x94 | 76 | `m_rcWindow`(16)+`m_nWidth`(4)+`m_nHeight`(4)+`m_szEntryNameBuf`(256，起 0x60) 覆盖 76/76 | 旧注解 0x60 起无成员；新表用文本缓冲填满 |
| 0x4B4–0x4B8 | 4 | `m_aOpButton UIPushButton[5]@0x160`（1,240B，止 0x638）覆盖 4/4 | 旧表把 0x4B4 当独立成员，实际在按钮数组元素内部 |
| 0xA10–0xA30 | 32 | `m_aZoomButton uchar[3][344]@0x820`（1,032B，止 0xC28）覆盖 32/32 | 旧表与 344B 元素构造冲突 |
| 0xA40–0x18E34 | 99,316 | 0xC28…0x18E34 共 30 个成员连续覆盖 99,316/99,316（`m_aZoomRect`…`m_dlgRole`） | 旧表整段未建模；新表按 ctor 段连续铺满 |

**“改名/漂移藏洞”否证**：
- 当前 39 员从 0x48 到 0x18E34 **无 gap**（脚本逐成员 `prev==off`，`sum=101940`）。
- 4 个旧洞的覆盖者都有**构造证据**（上表右列），不是把旧名换到同偏移：例如 0x4B4 的覆盖者是 `??_L(0xF8,5)` 的按钮数组，不是旧 `m_Task` 改名。
- after explicit 快照 34 员已是 0 洞，说明归零发生在成员重建阶段（#84），后续 5 员只是细化，不是靠改名补洞。

## §3 25 分区核对（脚本断言）

数据源：`docs/ui-inventory/2026-11-27-skillui-widget-checktable.md:24` §1，25 行。

| # | 偏移 | 长度 | 控件/数据 | 落位类型 |
|---:|---|---:|---|---|
| 1 | 0x000 | 72 | UIListBox 基类 | 基类，不落成员 |
| 2 | 0x048 | 16 | 窗口矩形 | tagRECT |
| 3 | 0x058 | 8 | 800×600 | int×2 |
| 4 | 0x060 | 256 | 文本缓冲 | char[256] |
| 5 | 0x160 | 1,240 | UIPushButton[5] | UIPushButton[5] |
| 6 | 0x638 | 32 | 空隙 | uchar[32] |
| 7 | 0x658 | 456 | UIFrameContainer[3] | UIFrameContainer[3] |
| 8 | 0x820 | 1,032 | 344B 类[3] | uchar[3][344]（类未登记） |
| 9 | 0xC28 | 52 | 3×16B+旗标 | uchar[52] |
| 10 | 0xC5C | 496 | UIPushButton[2] | UIPushButton[2] |
| 11 | 0xE4C | 344 | 344B 类 | uchar[344] |
| 12 | 0xFA4 | 924 | 308B 类[3] | uchar[3][308] |
| 13 | 0x1340 | 24 | gbVec3D[2] | gbVec3D[2] |
| 14 | 0x1358 | 1,216 | UIFrameContainer[8] | UIFrameContainer[8] |
| 15 | 0x1818 | 8 | 文本/常量 | int[2] |
| 16 | 0x1820 | 32 | 标量区 | int[8] |
| 17 | 0x1840 | 260 | UIButton 244 + tagRECT 16 | uchar[244]+tagRECT |
| 18 | 0x1944 | 192 | UITextArea | UITextArea |
| 19 | 0x1A04 | 304 | UIFrameContainer[2] | UIFrameContainer[2]（另 0x1B34 8B 单列） |
| 20 | 0x1B34 | 8 | 空隙/活数组 | uchar[8] |
| 21 | 0x1B3C | 8,040 | 5×1,608 槽记录 | uchar[5][1608] |
| 22 | 0x3AA4 | 56 | 5 槽状态块 | uchar[8]+int+uchar[5]+… |
| 23 | 0x3ADC | 84,096 | UIParticle[36]×4 | UIParticle[144] |
| 24 | 0x1835C | 40 | 2 rect+2 旗标+指针 | tagRECT[2]+int[2] |
| 25 | 0x18384 | 2,736 | UIRoleDialog[2] | UIRoleDialog[2] |
| — | **合计** | **101,940** | | 脚本：25 行、Σ=101,940、末=0x18E34 |

**断点检查**：25 行逐行 `prev_end == next_off`，无缺口；唯一“行内额外字节”是第 17 行 260=244+16（已拆 2 成员）与第 19 行 304 之外的 8B（第 20 行单列），不存在未解释字节。

**25 分区 → 39 员**：分区是“对象级”，39 员是“类型/数组级”；差 14 行来自：第 5 行 1 员、8/11/12 行各 1 员、17 行拆 2 员、22 行拆 8 员、23/24/25 各 1–2 员等，合并后逐段连续（§2 末行）。#84 把 25 行合并成 39 员不改变 Σ。

## §4 53 员外来表（双向双读）

**来源核对**：`git show HEAD:data/annotations/structs/SkillUI.json` 的 53 员 vs `CCBUI.json` 59 员——**52/53 同名同偏移同型**；唯一不同是 `0xA30 fp`（CCBUI 无同名）。

**抽样 10 条双读**（SkillUI 8 方法 vs CCBUI 28 方法，函数内 `+NNNh]` 字面计数）

| 偏移 | 名称 | 类型 | SkillUI 访问 | CCBUI 访问 | 判定 |
|---|---|---|---:|---:|---|
| 0x94 | m_pRoleStatePanel | UIStatic*[4] | 0 | 0 | 保留但无义 |
| 0xA4 | m_pRoleStateFace | UIStatic*[5] | 0 | 0 | 保留但无义 |
| 0xB8 | m_pRoleStateFaceName | UIStatic*[5] | 0 | 0 | 保留但无义 |
| 0xCC | m_pRoleStateAttackInc | UIStatic*[11] | 0 | 0 | 保留但无义 |
| 0xF8 | m_pRoleStateAttackDec | UIStatic*[11] | 0 | 0 | 保留但无义 |
| 0x124 | m_pRoleStateDefenceInc | UIStatic*[11] | 0 | 0 | 保留但无义 |
| 0x150 | m_pRoleStateDefenceDec | UIStatic*[11] | 0 | 0 | 保留但无义 |
| 0x17C | m_pRoleStateLuckInc | UIStatic*[11] | 0 | 0 | 保留但无义 |
| 0x1A8 | m_pRoleStateLuckDec | UIStatic*[11] | 0 | 0 | 保留但无义 |
| 0x1D4 | m_pRoleStateSpeedInc | UIStatic*[11] | 0 | 0 | 保留但无义 |

**全量 53 条分布**（同法计数）：

| 类别 | 条数 | 说明 |
|---|---:|---|
| SkillUI=0 且 CCBUI=0 | **34** | 双向无义，可整批“保留但无义” |
| SkillUI=0、CCBUI>0 | **18** | 只在 CCBUI 侧有访问（0x448–0x4B0 段），来源确为 CCBUI |
| 两侧均>0 | **1** | `0x438 m_pRoleStateMP`（SkillUI 2 / CCBUI 10）；SkillUI 两处均为 `[ecx+esi+438h]` 索引寻址，落在 UIPushButton 数组内，不构成本类成员语义 |
| 合计 | 53 | 34+18+1；52 条与 CCBUI 同名同偏移 |

结论：#99 的 B 级判断成立——53 员是 CCBUI 视图，SkillUI 自身 8 方法对 52/53 条的独立成员访问为 0（唯一 0x438 命中是数组索引寻址）；保留在 HEAD 仅为历史，落位后由新 39 员承接，不应作为 SkillUI 语义。

## §5 checker 原样输出

```
$ python3 tools/r7_check/check_class.py --all
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 12:08:13)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
------  --------  --------  ------  ------  --------  ---------  ------
EquipUI  266260    266260    +0      55      39        -          待落位 (census无条目)
LineupUI 162772    162772    +0      60      48        210        待落位
MainPropUI 219984  219984    +0      36      30        -          待落位 (census无条目)
PropUI  28892     29056     +164    100     39        292        偏差需修 (尺寸差=+164,census可能陈旧(注解晚于census))
SkillUI  101940    101940    +0      39      25        -          待落位 (census无条目)
SwordUI  402824    402824    +0      106     39        536        待落位

汇总: 6 类 · 偏差需修 1，待落位 5
RC=1
```

**SkillUI 判定说明**：
- 尺寸差 0、成员 39、oracle 段 25 全对；`census无条目` 是零洞类的正常表现（census 不列 0 洞类）。
- 判“待落位”只因 `tools/r7_check/check_class.py` ORACLE 的 `landed:False`（#80 入表时 #84 尚未验收）；内存置 True 后 `check_one` 返回 `PASS`（本卡临时探测，不改仓库）。
- 全表 rc=1 来自 **PropUI +164**（28892→29056），与 SkillUI 无关；PropUI 是另一张在途卡的读数，本卡只标注不追因。

## §6 差异与已知债

| 项 | 状态 | 说明 |
|---|---|---|
| after explicit 34 员 vs 当前 39 员 | 已解释 | 34 是 #84 中间态；最终 39 员仍 0 洞，不是回退 |
| 344B / 308B / 244B 类未登记 | 已知债 | 344B 表 0x56AC70、308B 表 0x56AC20、244B 表 0x56AD64；本卡按 span 落，不造类名 |
| `0x3AA0` 归属 | 已知债 | 落在末槽尾部 8B 与 #59 E2 类级索引冲突；#84 `ev_0039`/`ev_0040` 已挂账 |
| `UIButton.json` 344 vs 244 | 外部债 | 不在本卡写面 |
| checker `landed:False` | 工具债 | 属 `tools/r7_check/`，不在本卡写面 |

## §7 检查点（供白砚逐条对）

1. 尺寸三证：`push 18E34h` 唯一（asm:445068）；ctor 24 段求和 101,940；写界 ≤0x18E00。
2. 洞面：before 53/4/99,428 → after explicit 34/0/0；4 个旧洞逐笔给出覆盖成员与构造证据。
3. 当前 39 员内存重算 0 洞，且 0x48→0x18E34 无 gap、Σ=101,940。
4. 25 分区 25 行、Σ=101,940、端点 0x18E34，逐行无断点缺口。
5. 53 员：52/53 与 CCBUI 同名同偏移；抽样 10 条两侧均 0 访问；全量分布 34/19/1 已列。
6. checker 原样输出含 rc=1；SkillUI diff0/39/25，待落位仅因 landed=False。
7. 只读：本卡仅新增本报告；未改 annotation/data/、未跑管线。

## §8 只读自证

- `git status --short` 中本卡仅 `?? docs/audit/2026-11-27-skillui-landing-review.md`；`data/annotations/structs/SkillUI.json` 等为他人既有 M（mtime 早于本卡 14:13 开工或属 #84 在途）。
- 未运行 `pipeline/cli.py`；未写 `data/status/`；checker 仅执行只读脚本 `--all`。
- 复现：`python3 tools/census_struct_holes.py --class SkillUI` 会写 data/（本卡未跑）；本卡用其 `census_class()` 内存调用，见 §2。
