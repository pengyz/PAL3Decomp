# SaleUI `m_ListBoxes` 绝对偏移访问审计（只读，供 1288 落地卡）

> 任务 #192。零落地：未改 `data/annotations/`、未跑 apply/export/codegen/probe/match。
> 数据源：`data/status/_disasm_cache.txt`（全量 objdump，139 万行）；扫描按正则 `\+0x([0-9a-fA-F]{2,6})\]` 提取位移。

**命中总数 548 条**：SaleUI 自有函数 **323** 条，其他类 **225** 条。

## ① 区间定义与算式（逐项重算）

| 算式 | 结果 | 说明 |
|---|---|---|
| `0x1884C − 0x18384` | `0x4C8 = 1,224` | 恰等于下一个成员 `m_unk_0x1884c` 的起点差，也是现注解对 `m_ListBoxes` 的步长假设 |
| `17 × 0x508` | `0x55B8 = 21,944` | 17 个 1288B 元素的理论总宽 |
| `0x18384 + 0x55B8` | `0x1D93C` | **≠ `0x19C86`**：按 17×1288 推不出区间终点（差 `0x3CB6 = 15,542B`） |
| `0x19C86 − 0x18384` | `0x1902 = 6,402` | 实际区间宽；`6,402 ÷ 17 ≈ 376.6`，不是任何整数步长 |
| `0x19C86` 的实际归属 | `m_unk_0x19c86` 起点 | 注解 `unsigned char[306]`，ctor `0x45AC86` lstrcpyA 目标 |

**区间来源更正**：卡面写 `0x19c86 = 0x18384 + 17*0x508`，实算为 `0x1D93C`，两者不等。`0x19C86` 是 `m_unk_0x19c86` 的成员起点，与 17×1288 无算术关系。本次审计按字面区间 `[0x1884C, 0x19C86]` 全量扫描，并把"按 1224 步长恰为第 k 个元素起点"的偏移单独标注（见 ③ 末句）。

## ② 逐条访问表（按成员聚合，代表指令；完整 548 条见附录）

| 成员 | 起点 | 命中 | 代表指令（VA / 原文） | 判读 |
|---|---|---|---|---|
| `m_unk_0x18fdc` | `0x18fdc` | 54 | `0x45abeb` `lea    ecx,[esi+0x18fdc]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x19aec` | `0x19aec` | 43 | `0x45ac6b` `lea    ecx,[esi+0x19aec]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x19974` | `0x19974` | 30 | `0x45ac5b` `lea    ecx,[esi+0x19974]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x189a4` | `0x189a4` | 29 | `0x45bf1c` `mov    DWORD PTR [esi+0x18b24],ebx` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x1884c` | `0x1884c` | 27 | `0x45ab44` `lea    edi,[esi+0x1884c]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18e70` | `0x18e70` | 22 | `0x45abe0` `lea    ecx,[esi+0x18e70]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18C78` | `0x18c78` | 13 | `0x45abab` `lea    ecx,[esi+0x18c78]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18DC8` | `0x18dc8` | 13 | `0x45abcb` `lea    ecx,[esi+0x18dc8]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x19414` | `0x19414` | 11 | `0x45ac1b` `lea    ecx,[esi+0x19414]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18BD0` | `0x18bd0` | 10 | `0x45ab9b` `lea    ecx,[esi+0x18bd0]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x192ac` | `0x192ac` | 10 | `0x45ac0b` `lea    ecx,[esi+0x192ac]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x1956c` | `0x1956c` | 10 | `0x45ac2b` `lea    ecx,[esi+0x1956c]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x19144` | `0x19144` | 9 | `0x45abfb` `lea    ecx,[esi+0x19144]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x196c4` | `0x196c4` | 9 | `0x45ac3b` `lea    ecx,[esi+0x196c4]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x1981c` | `0x1981c` | 8 | `0x45ac4b` `lea    ecx,[esi+0x1981c]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18D20` | `0x18d20` | 7 | `0x45abbb` `lea    ecx,[esi+0x18d20]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18DB8` | `0x18db8` | 5 | `0x45c0b8` `lea    eax,[esi+0x18db8]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18E60` | `0x18e60` | 5 | `0x45c12a` `lea    eax,[esi+0x18e60]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x18b38` | `0x18b38` | 4 | `0x45ab8b` `lea    ecx,[esi+0x18b38]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x19b86` | `0x19b86` | 3 | `0x45ac81` `lea    ecx,[esi+0x19b86]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |
| `m_unk_0x19c86` | `0x19c86` | 1 | `0x45ace6` `lea    edx,[esi+0x19c86]` | 不在 `m_ListBoxes` 元素内；属该成员自身 |

## ③ 判读：SaleUI 的 `UIListBox[17]` 是否支持 1288 —— **反对**

> 按 1,224 步长恰为元素起点的偏移：`0x1884C = 0x18384 + 1×0x4C8` 一处；`0x18D14/0x191DC…` 等后续元素起点在扫描中**无任何访问**。

**三条硬证据**

1. **只构造一次**：`SaleUI::SaleUI` 在 `0x45AB34 lea ecx,[esi+0x18384]` 后 `0x45AB3F call 0x43DFC0`（UIListBox 构造），全类没有第二个 `[esi+0x18384+k*step]` 构造点，也没有构造循环；数组 17 元素应有 17 次构造。
2. **只析构一次**：`SaleUI::~SaleUI` 里 `sub_43E120(this->m_ListBoxes)` 单次调用（`0x45AExx` 段），其余 20 余子对象各自 `UICaption::Destroy2` / `UIFrameContainer::~UIFrameContainer` 逐个析构，没有数组循环。
3. **布局冲突（决定性）**：`m_ListBoxes` 起点 `0x18384`，下一成员 `m_unk_0x1884c` 起点 `0x1884C`，可用宽度恰 `0x4C8=1,224B`。改成 1288（+64B）后 `m_ListBoxes` 尾到 `0x1888C`，覆盖 `m_unk_0x1884c`（344B，dtor `0x45AFF8` 引用）与 `m_unk_0x189a4`（404B）。若真按 17 个元素（21,944B），尾到 `0x1D93C`，越过类尾 `0x19DB8`（binary_size 105,912）并覆盖其后 20 余成员。

**缺哪条指令**（补齐任一条才可能翻案）

- 缺「17 次 `0x43DFC0` 调用或一个 17 次构造循环」：全库 `call 0x43DFC0` 的 SaleUI 站点只有 `0x45AB3F` 一处。
- 缺 `push 0x508` / `imul reg,0x508` 的 SaleUI 类内构造步长：全库 `push 0x508` = 0 条（#189 已实测）。
- 缺 `0x1884C..0x19C86` 这 6,402B 迁出 SaleUI 的布局方案：现有 20 余成员在此区间内各自被构造/析构。

## ⑤ 只在「现注解 1,224B」下成立、按 1288 会指到别处的访问（单列）

| 访问 | VA | 原文 | 按 1224 | 按 1288 的影响 |
|---|---|---|---|---|
| `m_ListBoxes` 尾 4B | `0x18848..0x1884B` | 无指令访问 | 数组尾与 `m_unk_0x1884c` 间 4B 空隙 | 该 4B+后续 64B 变成 `m_ListBoxes` 内部，`m_unk_0x1884c` 起整体后移 64B，dtor `0x45AFF8` 的 `Destroy2` 目标变成错位对象 |
| 单次析构 | dtor `sub_43E120` | 无循环 | 单对象 | 17 元素需逐元素析构，现无循环 ⇒ 仅析构首元素或错位 |
| 首元素构造 | `0x45AB3F` | `call 0x43DFC0` | 单对象 | 余 16 元素未构造 ⇒ 数组假设不成立 |

## ⑥ 其他类命中（225 条，单列不并入结论）

| 归属函数 | 条数 |
|---|---|
| `LineupUI::BuildListItems(void)` | 56 |
| `LineupUI::InitListView(void)` | 51 |
| `LineupUI::OnMessage_7bb0(int,int,int)` | 42 |
| `UIListBox::InitWithPalScript(int,int)` | 26 |
| `GRPinput::ProcessButtonHold(float)` | 16 |
| `LineupUI::~LineupUI(void)` | 13 |
| `PAL3::SetPanelStates(uchar)` | 5 |
| `LineupUI::Render3DModels(void)` | 3 |
| `SwordUI::Render(void)` | 2 |
| `CCBUICtrl::PlayResultSound(void)` | 2 |
| `LineupUI::GetUpdateFlag(void)` | 1 |
| `LineupUI::PopulateList(void)` | 1 |

这些位移落在 `LineupUI`、`UIListBox::InitWithPalScript` 等别的对象上（同一 dsP 出现在不同类），不是 SaleUI 实例，按纪律单列。

## ⑦ 现场快照

- `python3 pipeline/check_annotations.py` 末三行：`0 new errors + 22 frozen(advisory), 114 warnings — PASS`
- `git status --porcelain data/annotations/`：只有 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`（他人未跟踪归档），**本卡未改任何注解**
- 本卡**未跑** apply / export / codegen / probe / match（零落地）
- 文档行数与 sha 见提交说明；扫描命令：见文首数据源与正则，命中 548 条可逐行复跑

```
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突

0 new errors + 22 frozen(advisory), 114 warnings — PASS
```

## 附录：548 条完整访问表

| # | VA | 指令原文 | 所属函数 | 命中成员 | 判读 |
|---|---|---|---|---|---|
| 1 | `0x45ab44` | `lea    edi,[esi+0x1884c]` | `SaleUI::SaleUI(void)` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 2 | `0x45ab8b` | `lea    ecx,[esi+0x18b38]` | `SaleUI::SaleUI(void)` | `m_unk_0x18b38` | 不在数组内（属 `m_unk_0x18b38`） |
| 3 | `0x45ab9b` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::SaleUI(void)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 4 | `0x45abab` | `lea    ecx,[esi+0x18c78]` | `SaleUI::SaleUI(void)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 5 | `0x45abbb` | `lea    ecx,[esi+0x18d20]` | `SaleUI::SaleUI(void)` | `m_unk_0x18D20` | 不在数组内（属 `m_unk_0x18D20`） |
| 6 | `0x45abcb` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::SaleUI(void)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 7 | `0x45abe0` | `lea    ecx,[esi+0x18e70]` | `SaleUI::SaleUI(void)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 8 | `0x45abeb` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::SaleUI(void)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 9 | `0x45abfb` | `lea    ecx,[esi+0x19144]` | `SaleUI::SaleUI(void)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 10 | `0x45ac0b` | `lea    ecx,[esi+0x192ac]` | `SaleUI::SaleUI(void)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 11 | `0x45ac1b` | `lea    ecx,[esi+0x19414]` | `SaleUI::SaleUI(void)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 12 | `0x45ac2b` | `lea    ecx,[esi+0x1956c]` | `SaleUI::SaleUI(void)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 13 | `0x45ac3b` | `lea    ecx,[esi+0x196c4]` | `SaleUI::SaleUI(void)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 14 | `0x45ac4b` | `lea    ecx,[esi+0x1981c]` | `SaleUI::SaleUI(void)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 15 | `0x45ac5b` | `lea    ecx,[esi+0x19974]` | `SaleUI::SaleUI(void)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 16 | `0x45ac6b` | `lea    ecx,[esi+0x19aec]` | `SaleUI::SaleUI(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 17 | `0x45ac81` | `lea    ecx,[esi+0x19b86]` | `SaleUI::SaleUI(void)` | `m_unk_0x19b86` | 不在数组内（属 `m_unk_0x19b86`） |
| 18 | `0x45ac90` | `mov    BYTE PTR [esi+0x19b84],bl` | `SaleUI::SaleUI(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 19 | `0x45ac96` | `mov    BYTE PTR [esi+0x19b85],bl` | `SaleUI::SaleUI(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 20 | `0x45ace6` | `lea    edx,[esi+0x19c86]` | `SaleUI::SaleUI(void)` | `m_unk_0x19c86` | 不在数组内（属 `m_unk_0x19c86`） |
| 21 | `0x45af08` | `lea    ecx,[esi+0x19aec]` | `SaleUI::~SaleUI(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 22 | `0x45af18` | `lea    ecx,[esi+0x19974]` | `SaleUI::~SaleUI(void)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 23 | `0x45af28` | `lea    ecx,[esi+0x1981c]` | `SaleUI::~SaleUI(void)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 24 | `0x45af38` | `lea    ecx,[esi+0x196c4]` | `SaleUI::~SaleUI(void)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 25 | `0x45af48` | `lea    ecx,[esi+0x1956c]` | `SaleUI::~SaleUI(void)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 26 | `0x45af58` | `lea    ecx,[esi+0x19414]` | `SaleUI::~SaleUI(void)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 27 | `0x45af68` | `lea    ecx,[esi+0x192ac]` | `SaleUI::~SaleUI(void)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 28 | `0x45af78` | `lea    ecx,[esi+0x19144]` | `SaleUI::~SaleUI(void)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 29 | `0x45af88` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::~SaleUI(void)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 30 | `0x45af98` | `lea    ecx,[esi+0x18e70]` | `SaleUI::~SaleUI(void)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 31 | `0x45afa8` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::~SaleUI(void)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 32 | `0x45afb8` | `lea    ecx,[esi+0x18d20]` | `SaleUI::~SaleUI(void)` | `m_unk_0x18D20` | 不在数组内（属 `m_unk_0x18D20`） |
| 33 | `0x45afc8` | `lea    ecx,[esi+0x18c78]` | `SaleUI::~SaleUI(void)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 34 | `0x45afd8` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::~SaleUI(void)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 35 | `0x45afe8` | `lea    ecx,[esi+0x18b38]` | `SaleUI::~SaleUI(void)` | `m_unk_0x18b38` | 不在数组内（属 `m_unk_0x18b38`） |
| 36 | `0x45aff8` | `lea    edi,[esi+0x1884c]` | `SaleUI::~SaleUI(void)` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 37 | `0x45b949` | `lea    esi,[ebp+0x18fdc]` | `SaleUI::LoadState(void const *)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 38 | `0x45be25` | `lea    eax,[esi+0x19adc]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 39 | `0x45be2b` | `mov    DWORD PTR [esi+0x19ae0],ebp` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 40 | `0x45be31` | `lea    edi,[esi+0x19aec]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 41 | `0x45be3a` | `mov    DWORD PTR [esi+0x19ae4],0x5a` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 42 | `0x45be44` | `mov    ecx,DWORD PTR [esi+0x19ae0]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 43 | `0x45be53` | `mov    DWORD PTR [esi+0x19ae8],ecx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 44 | `0x45be7a` | `lea    edi,[esi+0x1884c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 45 | `0x45bf1c` | `mov    DWORD PTR [esi+0x18b24],ebx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 46 | `0x45bf50` | `mov    DWORD PTR [esi+0x18b28],0x14` | `SaleUI::InitCombatUI(int)` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 47 | `0x45bf75` | `mov    eax,DWORD PTR [esi+0x18b38]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18b38` | 不在数组内（属 `m_unk_0x18b38`） |
| 48 | `0x45bf7b` | `lea    edi,[esi+0x18b38]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18b38` | 不在数组内（属 `m_unk_0x18b38`） |
| 49 | `0x45bfcc` | `mov    edx,DWORD PTR [esi+0x18bd0]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 50 | `0x45bfd2` | `lea    edi,[esi+0x18bd0]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 51 | `0x45c012` | `mov    edx,DWORD PTR [esi+0x18c78]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 52 | `0x45c018` | `lea    edi,[esi+0x18c78]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 53 | `0x45c0b8` | `lea    eax,[esi+0x18db8]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18DB8` | 不在数组内（属 `m_unk_0x18DB8`） |
| 54 | `0x45c0be` | `mov    DWORD PTR [esi+0x18dbc],0x188` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18DB8` | 不在数组内（属 `m_unk_0x18DB8`） |
| 55 | `0x45c0ce` | `mov    DWORD PTR [esi+0x18dc0],0x270` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18DB8` | 不在数组内（属 `m_unk_0x18DB8`） |
| 56 | `0x45c0d8` | `mov    ecx,DWORD PTR [esi+0x18dbc]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18DB8` | 不在数组内（属 `m_unk_0x18DB8`） |
| 57 | `0x45c0de` | `lea    edi,[esi+0x18d20]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18D20` | 不在数组内（属 `m_unk_0x18D20`） |
| 58 | `0x45c0e8` | `mov    DWORD PTR [esi+0x18dc4],ecx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18DB8` | 不在数组内（属 `m_unk_0x18DB8`） |
| 59 | `0x45c12a` | `lea    eax,[esi+0x18e60]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18E60` | 不在数组内（属 `m_unk_0x18E60`） |
| 60 | `0x45c130` | `mov    DWORD PTR [esi+0x18e64],0x188` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18E60` | 不在数组内（属 `m_unk_0x18E60`） |
| 61 | `0x45c13a` | `lea    edi,[esi+0x18dc8]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 62 | `0x45c147` | `mov    DWORD PTR [esi+0x18e68],0x2fc` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18E60` | 不在数组内（属 `m_unk_0x18E60`） |
| 63 | `0x45c151` | `mov    ecx,DWORD PTR [esi+0x18e64]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18E60` | 不在数组内（属 `m_unk_0x18E60`） |
| 64 | `0x45c160` | `mov    DWORD PTR [esi+0x18e6c],ecx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18E60` | 不在数组内（属 `m_unk_0x18E60`） |
| 65 | `0x45e417` | `lea    eax,[esi+0x18fc8]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 66 | `0x45e41d` | `mov    DWORD PTR [esi+0x18fcc],0x239` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 67 | `0x45e427` | `mov    edx,DWORD PTR [esi+0x18e70]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 68 | `0x45e42d` | `lea    edi,[esi+0x18e70]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 69 | `0x45e439` | `mov    DWORD PTR [esi+0x18fd0],0x186` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 70 | `0x45e443` | `mov    ecx,DWORD PTR [esi+0x18fcc]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 71 | `0x45e44c` | `mov    DWORD PTR [esi+0x18fd4],ecx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 72 | `0x45e48f` | `mov    eax,DWORD PTR [esi+0x18fd4]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 73 | `0x45e495` | `mov    edx,DWORD PTR [esi+0x18fcc]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 74 | `0x45e49b` | `mov    DWORD PTR [esi+0x19140],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 75 | `0x45e4a1` | `mov    eax,DWORD PTR [esi+0x18fd0]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 76 | `0x45e4a7` | `lea    ecx,[esi+0x19134]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 77 | `0x45e4b0` | `mov    DWORD PTR [esi+0x19138],edx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 78 | `0x45e4bb` | `mov    DWORD PTR [esi+0x1913c],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 79 | `0x45e4c7` | `mov    edx,DWORD PTR [esi+0x18fdc]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 80 | `0x45e4cd` | `lea    edi,[esi+0x18fdc]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 81 | `0x45e511` | `mov    ecx,DWORD PTR [esi+0x19138]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 82 | `0x45e517` | `mov    eax,DWORD PTR [esi+0x1913c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 83 | `0x45e51d` | `mov    edx,DWORD PTR [esi+0x19140]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 84 | `0x45e523` | `mov    DWORD PTR [esi+0x192a0],ecx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 85 | `0x45e529` | `lea    ecx,[esi+0x1929c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 86 | `0x45e532` | `mov    DWORD PTR [esi+0x192a8],edx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 87 | `0x45e543` | `mov    DWORD PTR [esi+0x192a4],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 88 | `0x45e54f` | `mov    eax,DWORD PTR [esi+0x19144]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 89 | `0x45e55c` | `lea    edi,[esi+0x19144]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 90 | `0x45e598` | `lea    edx,[esi+0x19404]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 91 | `0x45e5a4` | `lea    edi,[esi+0x192ac]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 92 | `0x45e5af` | `mov    DWORD PTR [esi+0x19408],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 93 | `0x45e5b5` | `mov    DWORD PTR [esi+0x1940c],ecx` | `SaleUI::InitCombatUI(int)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 94 | `0x45e5c4` | `mov    DWORD PTR [esi+0x19410],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 95 | `0x45e6ee` | `lea    edi,[esi+0x19acc]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 96 | `0x45e6f4` | `mov    DWORD PTR [esi+0x19ad0],0x1b7` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 97 | `0x45e6fe` | `mov    DWORD PTR [esi+0x19ad4],0x240` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 98 | `0x45e70e` | `mov    DWORD PTR [esi+0x19ad8],0x1e9` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 99 | `0x45e71e` | `mov    edx,DWORD PTR [esi+0x19414]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 100 | `0x45e72a` | `lea    ecx,[esi+0x19414]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 101 | `0x45e74e` | `lea    ecx,[esi+0x19414]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 102 | `0x45e75b` | `mov    eax,DWORD PTR [esi+0x19ad4]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 103 | `0x45e761` | `mov    edx,DWORD PTR [esi+0x1956c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 104 | `0x45e76c` | `mov    DWORD PTR [esi+0x19ad4],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 105 | `0x45e778` | `lea    ecx,[esi+0x1956c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 106 | `0x45e7a8` | `lea    ecx,[esi+0x1956c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 107 | `0x45e7b5` | `mov    eax,DWORD PTR [esi+0x19ad4]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 108 | `0x45e7bb` | `mov    edx,DWORD PTR [esi+0x196c4]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 109 | `0x45e7c6` | `mov    DWORD PTR [esi+0x19ad4],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 110 | `0x45e7d2` | `lea    ecx,[esi+0x196c4]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 111 | `0x45e802` | `lea    ecx,[esi+0x196c4]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 112 | `0x45e80f` | `mov    eax,DWORD PTR [esi+0x19ad8]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 113 | `0x45e81e` | `mov    DWORD PTR [esi+0x19ad4],0x240` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 114 | `0x45e828` | `mov    DWORD PTR [esi+0x19ad0],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 115 | `0x45e831` | `mov    DWORD PTR [esi+0x19ad8],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 116 | `0x45e83d` | `mov    edx,DWORD PTR [esi+0x1981c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 117 | `0x45e843` | `lea    ecx,[esi+0x1981c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 118 | `0x45e873` | `lea    ecx,[esi+0x1981c]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 119 | `0x45e880` | `mov    eax,DWORD PTR [esi+0x19ad4]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 120 | `0x45e886` | `mov    edx,DWORD PTR [esi+0x19974]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 121 | `0x45e891` | `mov    DWORD PTR [esi+0x19ad4],eax` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 122 | `0x45e89d` | `lea    ecx,[esi+0x19974]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 123 | `0x45e8cd` | `lea    ecx,[esi+0x19974]` | `SaleUI::InitCombatUI(int)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 124 | `0x460c42` | `mov    BYTE PTR [esi+0x19b85],0x0` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 125 | `0x46108c` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 126 | `0x46109f` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 127 | `0x4611bb` | `mov    BYTE PTR [esi+0x19b85],0x1` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 128 | `0x4611df` | `mov    BYTE PTR [esi+0x19b85],0x0` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 129 | `0x46124f` | `mov    BYTE PTR [esi+0x19b85],0x0` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 130 | `0x46127a` | `mov    BYTE PTR [esi+0x19b85],0x0` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 131 | `0x461420` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 132 | `0x461433` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 133 | `0x4614b5` | `mov    BYTE PTR [esi+0x19b85],0x1` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 134 | `0x4614dd` | `mov    BYTE PTR [esi+0x19b85],0x0` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 135 | `0x46155f` | `lea    ecx,[esi+0x18d20]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x18D20` | 不在数组内（属 `m_unk_0x18D20`） |
| 136 | `0x46156d` | `mov    edx,DWORD PTR [esi+0x1886c]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 137 | `0x461573` | `lea    ecx,[esi+0x1886c]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 138 | `0x46157d` | `mov    eax,DWORD PTR [esi+0x189c4]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 139 | `0x461583` | `lea    ecx,[esi+0x189c4]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 140 | `0x46158d` | `mov    edx,DWORD PTR [esi+0x19aec]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 141 | `0x461593` | `lea    ecx,[esi+0x19aec]` | `SaleUI::UpdateSkillPanel(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 142 | `0x4615fb` | `cmp    BYTE PTR [esi+0x19b85],bl` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 143 | `0x46175d` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 144 | `0x461834` | `lea    ecx,[esi+0x18c78]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 145 | `0x461845` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 146 | `0x461a71` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 147 | `0x461b27` | `mov    BYTE PTR [esi+0x19b85],bl` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 148 | `0x461b3b` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 149 | `0x461ba9` | `lea    ecx,[esi+0x18c78]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 150 | `0x461bb4` | `mov    edx,DWORD PTR [esi+0x1886c]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 151 | `0x461bba` | `lea    ecx,[esi+0x1886c]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 152 | `0x461bc3` | `mov    eax,DWORD PTR [esi+0x189c4]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 153 | `0x461bc9` | `lea    ecx,[esi+0x189c4]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 154 | `0x461bd2` | `mov    edx,DWORD PTR [esi+0x19aec]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 155 | `0x461bd8` | `lea    ecx,[esi+0x19aec]` | `SaleUI::DestroySubFrames(void)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 156 | `0x461d88` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::InitMode(int)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 157 | `0x461da0` | `mov    BYTE PTR [esi+0x19b85],0x0` | `SaleUI::InitMode(int)` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 158 | `0x461ebe` | `lea    ecx,[esi+0x19414]` | `SaleUI::InitMode(int)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 159 | `0x461edc` | `lea    ecx,[esi+0x19414]` | `SaleUI::InitMode(int)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 160 | `0x461ee9` | `lea    ecx,[esi+0x1956c]` | `SaleUI::InitMode(int)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 161 | `0x461f07` | `lea    ecx,[esi+0x19414]` | `SaleUI::InitMode(int)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 162 | `0x461f14` | `lea    ecx,[esi+0x1956c]` | `SaleUI::InitMode(int)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 163 | `0x461f21` | `lea    ecx,[esi+0x196c4]` | `SaleUI::InitMode(int)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 164 | `0x461f3f` | `lea    ecx,[esi+0x19414]` | `SaleUI::InitMode(int)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 165 | `0x461f4c` | `lea    ecx,[esi+0x1956c]` | `SaleUI::InitMode(int)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 166 | `0x461f59` | `lea    ecx,[esi+0x196c4]` | `SaleUI::InitMode(int)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 167 | `0x461f66` | `lea    ecx,[esi+0x1981c]` | `SaleUI::InitMode(int)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 168 | `0x461fde` | `mov    eax,DWORD PTR [edi+0x19414]` | `SaleUI::SetValue(uchar)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 169 | `0x461fe4` | `lea    ecx,[edi+0x19414]` | `SaleUI::SetValue(uchar)` | `m_unk_0x19414` | 不在数组内（属 `m_unk_0x19414`） |
| 170 | `0x461fed` | `mov    edx,DWORD PTR [edi+0x1956c]` | `SaleUI::SetValue(uchar)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 171 | `0x461ff3` | `lea    ecx,[edi+0x1956c]` | `SaleUI::SetValue(uchar)` | `m_unk_0x1956c` | 不在数组内（属 `m_unk_0x1956c`） |
| 172 | `0x461ffc` | `mov    eax,DWORD PTR [edi+0x196c4]` | `SaleUI::SetValue(uchar)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 173 | `0x462002` | `lea    ecx,[edi+0x196c4]` | `SaleUI::SetValue(uchar)` | `m_unk_0x196c4` | 不在数组内（属 `m_unk_0x196c4`） |
| 174 | `0x46200b` | `mov    edx,DWORD PTR [edi+0x1981c]` | `SaleUI::SetValue(uchar)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 175 | `0x462011` | `lea    ecx,[edi+0x1981c]` | `SaleUI::SetValue(uchar)` | `m_unk_0x1981c` | 不在数组内（属 `m_unk_0x1981c`） |
| 176 | `0x46201a` | `mov    eax,DWORD PTR [edi+0x19974]` | `SaleUI::SetValue(uchar)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 177 | `0x462020` | `lea    ecx,[edi+0x19974]` | `SaleUI::SetValue(uchar)` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 178 | `0x46203f` | `lea    ecx,[edi+0x19414]` | `PAL3::SetPanelStates(uchar)` | `m_unk_0x19414` | 不在 SaleUI 实例（属 `PAL3::SetPanelStates(uchar)`） |
| 179 | `0x46204b` | `lea    ecx,[edi+0x1956c]` | `PAL3::SetPanelStates(uchar)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `PAL3::SetPanelStates(uchar)`） |
| 180 | `0x462057` | `lea    ecx,[edi+0x196c4]` | `PAL3::SetPanelStates(uchar)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `PAL3::SetPanelStates(uchar)`） |
| 181 | `0x462063` | `lea    ecx,[edi+0x1981c]` | `PAL3::SetPanelStates(uchar)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `PAL3::SetPanelStates(uchar)`） |
| 182 | `0x46206f` | `lea    ecx,[edi+0x19974]` | `PAL3::SetPanelStates(uchar)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `PAL3::SetPanelStates(uchar)`） |
| 183 | `0x46208f` | `lea    ecx,[esi+0x192ac]` | `SaleUI::SetRange(uchar)` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 184 | `0x46209b` | `lea    ecx,[esi+0x18e70]` | `SaleUI::SetRange(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 185 | `0x4620bb` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::SetRange(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 186 | `0x4620c7` | `lea    ecx,[esi+0x19144]` | `SaleUI::SetRange(uchar)` | `m_unk_0x19144` | 不在数组内（属 `m_unk_0x19144`） |
| 187 | `0x469e21` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::SetupPlayerDisplay(int)` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 188 | `0x469e79` | `lea    ecx,[esi+0x18c78]` | `SaleUI::SetupPlayerDisplay(int)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 189 | `0x46aec6` | `lea    edi,[esi+0x1885c]` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 190 | `0x46aefb` | `lea    ecx,[esi+0x1884c]` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 191 | `0x46af17` | `mov    BYTE PTR [esi+0x18b34],bl` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 192 | `0x46af1d` | `mov    BYTE PTR [esi+0x18b35],bl` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 193 | `0x46af4f` | `cmp    BYTE PTR [esi+0x18b35],bl` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 194 | `0x46af5f` | `fadd   DWORD PTR [esi+0x18b30]` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 195 | `0x46af65` | `mov    BYTE PTR [esi+0x18b34],0x1` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 196 | `0x46af6c` | `mov    BYTE PTR [esi+0x18b35],bl` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 197 | `0x46af72` | `fst    DWORD PTR [esi+0x18b30]` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 198 | `0x46afbd` | `lea    eax,[esi+0x1884c]` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 199 | `0x46afd9` | `cmp    BYTE PTR [esi+0x18b34],bl` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 200 | `0x46afe5` | `fadd   DWORD PTR [esi+0x18b30]` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 201 | `0x46afeb` | `mov    BYTE PTR [esi+0x18b34],bl` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 202 | `0x46aff1` | `mov    BYTE PTR [esi+0x18b35],cl` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 203 | `0x46aff7` | `fst    DWORD PTR [esi+0x18b30]` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 204 | `0x46b026` | `mov    DWORD PTR [esi+0x18b30],ebx` | `GRPinput::ProcessButtonHold(float)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `GRPinput::ProcessButtonHold(float)`） |
| 205 | `0x46b639` | `mov    BYTE PTR [esi+0x19b85],0x1` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 206 | `0x46b675` | `mov    eax,DWORD PTR [esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 207 | `0x46b67b` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 208 | `0x46b684` | `mov    edx,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 209 | `0x46b68a` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 210 | `0x46b694` | `lea    ecx,[esi+0x192ac]` | `SaleUI::sub_46B4B0` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 211 | `0x46b69f` | `mov    eax,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 212 | `0x46b6a5` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 213 | `0x46b6e6` | `mov    edx,DWORD PTR [esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 214 | `0x46b6ec` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 215 | `0x46b6f6` | `mov    eax,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 216 | `0x46b6fc` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 217 | `0x46b718` | `mov    eax,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 218 | `0x46b71e` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 219 | `0x46b78c` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::sub_46B4B0` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 220 | `0x46b7d0` | `lea    ecx,[esi+0x192ac]` | `SaleUI::sub_46B4B0` | `m_unk_0x192ac` | 不在数组内（属 `m_unk_0x192ac`） |
| 221 | `0x46b7d6` | `mov    BYTE PTR [esi+0x19b84],0x1` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 222 | `0x46b7e4` | `mov    BYTE PTR [esi+0x18b35],0x1` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 223 | `0x46b7eb` | `mov    BYTE PTR [esi+0x18b34],0x1` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 224 | `0x46b80f` | `lea    ecx,[esi+0x18d20]` | `SaleUI::sub_46B4B0` | `m_unk_0x18D20` | 不在数组内（属 `m_unk_0x18D20`） |
| 225 | `0x46b906` | `mov    eax,DWORD PTR [esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 226 | `0x46b90c` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 227 | `0x46b916` | `mov    edx,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 228 | `0x46b91c` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 229 | `0x46b936` | `mov    edx,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 230 | `0x46b93c` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 231 | `0x46b9c4` | `mov    edx,DWORD PTR [esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 232 | `0x46b9ca` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 233 | `0x46b9d4` | `mov    eax,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 234 | `0x46b9da` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 235 | `0x46b9f4` | `mov    eax,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 236 | `0x46b9fa` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 237 | `0x46ba3f` | `lea    ecx,[eax+esi*1+0x19b86]` | `SaleUI::sub_46B4B0` | `m_unk_0x19b86` | 不在数组内（属 `m_unk_0x19b86`） |
| 238 | `0x46ba86` | `mov    eax,DWORD PTR [esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 239 | `0x46ba8c` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 240 | `0x46ba96` | `mov    edx,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 241 | `0x46ba9c` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 242 | `0x46baa6` | `mov    eax,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 243 | `0x46baac` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 244 | `0x46bae8` | `mov    edx,DWORD PTR [esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 245 | `0x46baee` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 246 | `0x46baf8` | `mov    eax,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 247 | `0x46bafe` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 248 | `0x46bb18` | `mov    eax,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 249 | `0x46bb1e` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 250 | `0x46bb51` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::sub_46B4B0` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 251 | `0x46bb94` | `mov    BYTE PTR [esi+0x19b84],0x1` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 252 | `0x46bd58` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 253 | `0x46bd64` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 254 | `0x46bdaa` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 255 | `0x46bdb6` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 256 | `0x46beef` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::sub_46B4B0` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 257 | `0x46bf4c` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::sub_46B4B0` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 258 | `0x46bf75` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::sub_46B4B0` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 259 | `0x46c002` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 260 | `0x46c00f` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 261 | `0x46c02e` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 262 | `0x46c03a` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 263 | `0x46c241` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::sub_46B4B0` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 264 | `0x46c25b` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::sub_46B4B0` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 265 | `0x46c280` | `lea    ecx,[esi+0x18fdc]` | `SaleUI::sub_46B4B0` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 266 | `0x46c29a` | `mov    edx,DWORD PTR [esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 267 | `0x46c2a0` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 268 | `0x46c2aa` | `mov    eax,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 269 | `0x46c2b0` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 270 | `0x46c2ba` | `mov    edx,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 271 | `0x46c2c0` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 272 | `0x46c61f` | `lea    ecx,[esi+0x19adc]` | `SaleUI::sub_46B4B0` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 273 | `0x46c625` | `lea    edi,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 274 | `0x46c63c` | `mov    DWORD PTR [esi+0x19ae0],ebp` | `SaleUI::sub_46B4B0` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 275 | `0x46c642` | `mov    DWORD PTR [esi+0x19ae4],eax` | `SaleUI::sub_46B4B0` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 276 | `0x46c648` | `mov    DWORD PTR [esi+0x19ae8],edx` | `SaleUI::sub_46B4B0` | `m_unk_0x19974` | 不在数组内（属 `m_unk_0x19974`） |
| 277 | `0x46c693` | `mov    eax,DWORD PTR [esi+0x18b24]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 278 | `0x46c699` | `lea    edi,[esi+0x1884c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 279 | `0x46c8f4` | `lea    ecx,[esi+0x18bd0]` | `SaleUI::sub_46B4B0` | `m_unk_0x18BD0` | 不在数组内（属 `m_unk_0x18BD0`） |
| 280 | `0x46c8ff` | `lea    ecx,[esi+0x1886c]` | `SaleUI::sub_46B4B0` | `m_unk_0x1884c` | 不在数组内（属 `m_unk_0x1884c`） |
| 281 | `0x46c910` | `mov    eax,DWORD PTR [esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 282 | `0x46c916` | `lea    ecx,[esi+0x189c4]` | `SaleUI::sub_46B4B0` | `m_unk_0x189a4` | 不在数组内（属 `m_unk_0x189a4`） |
| 283 | `0x46c91f` | `mov    edx,DWORD PTR [esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 284 | `0x46c925` | `lea    ecx,[esi+0x19aec]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 285 | `0x46cb3e` | `lea    eax,[eax+esi*1+0x19b86]` | `SaleUI::sub_46B4B0` | `m_unk_0x19b86` | 不在数组内（属 `m_unk_0x19b86`） |
| 286 | `0x46cbc4` | `mov    al,BYTE PTR [esi+0x19b85]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 287 | `0x46cc7c` | `mov    al,BYTE PTR [esi+0x19b85]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 288 | `0x46cd65` | `mov    al,BYTE PTR [esi+0x19b84]` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 289 | `0x46cd9c` | `mov    BYTE PTR [esi+0x19b84],0x0` | `SaleUI::sub_46B4B0` | `m_unk_0x19aec` | 不在数组内（属 `m_unk_0x19aec`） |
| 290 | `0x46cf4b` | `lea    ecx,[esi+0x18dc8]` | `SaleUI::sub_46B4B0` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 291 | `0x470b22` | `lea    ecx,[esi+0x18940]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 292 | `0x470b28` | `mov    DWORD PTR [esi+0x1892c],ebx` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 293 | `0x470b33` | `lea    ecx,[esi+0x189d8]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 294 | `0x470b43` | `lea    ecx,[esi+0x18a2c]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 295 | `0x470b53` | `lea    ecx,[esi+0x18ac4]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 296 | `0x470b63` | `lea    ecx,[esi+0x18c2c]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 297 | `0x470b7f` | `lea    edx,[esi+0x18cd0]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18C78` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 298 | `0x470b95` | `lea    ecx,[esi+0x19030]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 299 | `0x470ba0` | `mov    DWORD PTR [esi+0x19018],0xfa` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 300 | `0x470baa` | `mov    DWORD PTR [esi+0x1901c],0x96` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 301 | `0x470bb9` | `lea    ecx,[esi+0x19588]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 302 | `0x470bc9` | `lea    ecx,[esi+0x196cc]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 303 | `0x470bd9` | `lea    ecx,[esi+0x19764]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 304 | `0x470be9` | `lea    ecx,[esi+0x197fc]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 305 | `0x470bf9` | `lea    ecx,[esi+0x19894]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 306 | `0x470c15` | `lea    eax,[esi+0x19a3c]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 307 | `0x470e47` | `mov    BYTE PTR [esi+0x19028],0x1` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 308 | `0x470e4e` | `mov    BYTE PTR [esi+0x1902c],bl` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 309 | `0x470e54` | `mov    BYTE PTR [esi+0x1902b],bl` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 310 | `0x470e5a` | `mov    BYTE PTR [esi+0x1902a],bl` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 311 | `0x470e60` | `mov    BYTE PTR [esi+0x19029],bl` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 312 | `0x470ebb` | `lea    eax,[esi+0x1993c]` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 313 | `0x470ed3` | `mov    DWORD PTR [esi+0x19018],0x44` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 314 | `0x470edf` | `mov    DWORD PTR [esi+0x19020],0x41` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 315 | `0x470eec` | `mov    DWORD PTR [esi+0x1901c],eax` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 316 | `0x470ef2` | `mov    DWORD PTR [esi+0x19024],0x56` | `UIListBox::InitWithPalScript(int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `UIListBox::InitWithPalScript(int,int)`） |
| 317 | `0x47111c` | `lea    edx,[esi+0x19a3c]` | `LineupUI::~LineupUI(void)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 318 | `0x471132` | `lea    ecx,[esi+0x19894]` | `LineupUI::~LineupUI(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 319 | `0x471142` | `lea    ecx,[esi+0x197fc]` | `LineupUI::~LineupUI(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 320 | `0x471152` | `lea    ecx,[esi+0x19764]` | `LineupUI::~LineupUI(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 321 | `0x471162` | `lea    ecx,[esi+0x196cc]` | `LineupUI::~LineupUI(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 322 | `0x471172` | `lea    ecx,[esi+0x19588]` | `LineupUI::~LineupUI(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 323 | `0x471182` | `lea    ecx,[esi+0x19030]` | `LineupUI::~LineupUI(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 324 | `0x471199` | `lea    eax,[esi+0x18cd0]` | `LineupUI::~LineupUI(void)` | `m_unk_0x18C78` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 325 | `0x4711af` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::~LineupUI(void)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 326 | `0x4711c4` | `lea    ecx,[esi+0x18ac4]` | `LineupUI::~LineupUI(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 327 | `0x4711cf` | `lea    ecx,[esi+0x18a2c]` | `LineupUI::~LineupUI(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 328 | `0x4711df` | `lea    ecx,[esi+0x189d8]` | `LineupUI::~LineupUI(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 329 | `0x4711ef` | `lea    ecx,[esi+0x18940]` | `LineupUI::~LineupUI(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::~LineupUI(void)`） |
| 330 | `0x47122a` | `mov    edx,DWORD PTR [esi+0x18cd0]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 331 | `0x471230` | `lea    edi,[esi+0x18cd0]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 332 | `0x471236` | `mov    BYTE PTR [esi+0x19028],al` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 333 | `0x47124e` | `lea    edi,[esi+0x18fcc]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 334 | `0x471254` | `mov    al,BYTE PTR [esi+ebx*1+0x19028]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 335 | `0x47125f` | `mov    ecx,DWORD PTR [esi+0x1901c]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 336 | `0x471265` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 337 | `0x471280` | `mov    eax,DWORD PTR [esi+0x19018]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 338 | `0x471288` | `mov    edx,DWORD PTR [esi+0x19020]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 339 | `0x471296` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot0(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 340 | `0x4712da` | `mov    edx,DWORD PTR [esi+0x18d68]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18D20` | 不在数组内（属 `m_unk_0x18D20`） |
| 341 | `0x4712e0` | `lea    ecx,[esi+0x18d68]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18D20` | 不在数组内（属 `m_unk_0x18D20`） |
| 342 | `0x4712e6` | `mov    BYTE PTR [esi+0x19029],al` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 343 | `0x4712f6` | `lea    ebp,[esi+0x18cd0]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 344 | `0x471300` | `lea    edi,[esi+0x18fcc]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 345 | `0x471306` | `mov    al,BYTE PTR [esi+ebx*1+0x19028]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 346 | `0x471311` | `mov    ecx,DWORD PTR [esi+0x1901c]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 347 | `0x471317` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 348 | `0x471332` | `mov    eax,DWORD PTR [esi+0x19018]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 349 | `0x47133a` | `mov    edx,DWORD PTR [esi+0x19020]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 350 | `0x471348` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot1(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 351 | `0x47138a` | `mov    edx,DWORD PTR [esi+0x18e00]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 352 | `0x471390` | `lea    ecx,[esi+0x18e00]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18DC8` | 不在数组内（属 `m_unk_0x18DC8`） |
| 353 | `0x471396` | `mov    BYTE PTR [esi+0x1902a],al` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 354 | `0x4713a6` | `lea    ebp,[esi+0x18cd0]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 355 | `0x4713b0` | `lea    edi,[esi+0x18fcc]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 356 | `0x4713b6` | `mov    al,BYTE PTR [esi+ebx*1+0x19028]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 357 | `0x4713c1` | `mov    ecx,DWORD PTR [esi+0x1901c]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 358 | `0x4713c7` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 359 | `0x4713e2` | `mov    eax,DWORD PTR [esi+0x19018]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 360 | `0x4713ea` | `mov    edx,DWORD PTR [esi+0x19020]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 361 | `0x4713f8` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot2(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 362 | `0x47143a` | `mov    edx,DWORD PTR [esi+0x18e98]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 363 | `0x471440` | `lea    ecx,[esi+0x18e98]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 364 | `0x471446` | `mov    BYTE PTR [esi+0x1902b],al` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 365 | `0x471456` | `lea    ebp,[esi+0x18cd0]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 366 | `0x471460` | `lea    edi,[esi+0x18fcc]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 367 | `0x471466` | `mov    al,BYTE PTR [esi+ebx*1+0x19028]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 368 | `0x471471` | `mov    ecx,DWORD PTR [esi+0x1901c]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 369 | `0x471477` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 370 | `0x471492` | `mov    eax,DWORD PTR [esi+0x19018]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 371 | `0x47149a` | `mov    edx,DWORD PTR [esi+0x19020]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 372 | `0x4714a8` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot3(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 373 | `0x4714ea` | `mov    edx,DWORD PTR [esi+0x18f30]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 374 | `0x4714f0` | `lea    ecx,[esi+0x18f30]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 375 | `0x4714f6` | `mov    BYTE PTR [esi+0x1902c],al` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 376 | `0x471506` | `lea    ebp,[esi+0x18cd0]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18C78` | 不在数组内（属 `m_unk_0x18C78`） |
| 377 | `0x471510` | `lea    edi,[esi+0x18fcc]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18e70` | 不在数组内（属 `m_unk_0x18e70`） |
| 378 | `0x471516` | `mov    al,BYTE PTR [esi+ebx*1+0x19028]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 379 | `0x471521` | `mov    ecx,DWORD PTR [esi+0x1901c]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 380 | `0x471527` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 381 | `0x471542` | `mov    eax,DWORD PTR [esi+0x19018]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 382 | `0x47154a` | `mov    edx,DWORD PTR [esi+0x19020]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 383 | `0x471558` | `mov    edx,DWORD PTR [esi+0x19024]` | `SaleUI::ToggleSlot4(uchar)` | `m_unk_0x18fdc` | 不在数组内（属 `m_unk_0x18fdc`） |
| 384 | `0x47159e` | `lea    edi,[esi+0x18930]` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 385 | `0x4715a5` | `mov    DWORD PTR [esi+0x18934],ebp` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 386 | `0x4715b7` | `mov    DWORD PTR [esi+0x18938],ebx` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 387 | `0x4715bd` | `mov    DWORD PTR [esi+0x1893c],0x258` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 388 | `0x4715e8` | `mov    DWORD PTR [esi+0x18934],ebp` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 389 | `0x4715f3` | `mov    edx,DWORD PTR [esi+0x18934]` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 390 | `0x4715fc` | `mov    DWORD PTR [esi+0x1893c],ecx` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 391 | `0x471607` | `lea    edi,[esi+0x18a2c]` | `LineupUI::InitListView(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 392 | `0x471616` | `mov    DWORD PTR [esi+0x18938],edx` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 393 | `0x47166e` | `mov    edx,DWORD PTR [esi+0x189d8]` | `LineupUI::InitListView(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 394 | `0x471674` | `lea    edi,[esi+0x189d8]` | `LineupUI::InitListView(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 395 | `0x4716be` | `mov    edx,DWORD PTR [esi+0x18940]` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 396 | `0x4716c4` | `lea    edi,[esi+0x18940]` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 397 | `0x47171c` | `lea    ebx,[esi+0x18cd0]` | `LineupUI::InitListView(void)` | `m_unk_0x18C78` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 398 | `0x471722` | `mov    ecx,DWORD PTR [esi+0x19018]` | `LineupUI::InitListView(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 399 | `0x471728` | `mov    edx,DWORD PTR [esi+0x19020]` | `LineupUI::InitListView(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 400 | `0x47172e` | `mov    eax,DWORD PTR [esi+0x1901c]` | `LineupUI::InitListView(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 401 | `0x47173a` | `mov    ecx,DWORD PTR [esi+0x19024]` | `LineupUI::InitListView(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 402 | `0x472294` | `mov    edx,DWORD PTR [esi+0x19a3c]` | `LineupUI::InitListView(void)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 403 | `0x47229b` | `lea    edi,[esi+0x19a3c]` | `LineupUI::InitListView(void)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 404 | `0x4722ee` | `mov    edx,DWORD PTR [esi+0x19b94]` | `LineupUI::InitListView(void)` | `m_unk_0x19b86` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 405 | `0x4722f4` | `lea    edi,[esi+0x19b94]` | `LineupUI::InitListView(void)` | `m_unk_0x19b86` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 406 | `0x4725c3` | `mov    eax,DWORD PTR [esi+0x196cc]` | `LineupUI::InitListView(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 407 | `0x4725c9` | `lea    edi,[esi+0x196cc]` | `LineupUI::InitListView(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 408 | `0x472617` | `mov    edx,DWORD PTR [esi+0x19764]` | `LineupUI::InitListView(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 409 | `0x47262a` | `lea    edi,[esi+0x19764]` | `LineupUI::InitListView(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 410 | `0x472659` | `lea    edi,[esi+0x197fc]` | `LineupUI::InitListView(void)` | `m_unk_0x196c4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 411 | `0x472690` | `lea    eax,[esi+0x1992c]` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 412 | `0x472696` | `mov    edx,DWORD PTR [esi+0x19894]` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 413 | `0x47269c` | `mov    DWORD PTR [esi+0x19930],0x1bf` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 414 | `0x4726a6` | `lea    edi,[esi+0x19894]` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 415 | `0x4726b2` | `mov    ecx,DWORD PTR [esi+0x19930]` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 416 | `0x4726bc` | `mov    DWORD PTR [esi+0x19938],ecx` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 417 | `0x4726ca` | `mov    DWORD PTR [esi+0x19934],0x2e9` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 418 | `0x4726e8` | `mov    eax,DWORD PTR [esi+0x19938]` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 419 | `0x4726ee` | `mov    ecx,DWORD PTR [esi+0x19934]` | `LineupUI::InitListView(void)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 420 | `0x4726f7` | `mov    edx,DWORD PTR [esi+0x18c2c]` | `LineupUI::InitListView(void)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 421 | `0x472718` | `lea    edi,[esi+0x18c2c]` | `LineupUI::InitListView(void)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 422 | `0x4728ac` | `mov    ecx,DWORD PTR [esi+0x18938]` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 423 | `0x4728b2` | `mov    eax,DWORD PTR [esi+0x1893c]` | `LineupUI::InitListView(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 424 | `0x4728b8` | `lea    edx,[esi+0x18c1c]` | `LineupUI::InitListView(void)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 425 | `0x4728c4` | `mov    edi,DWORD PTR [esi+0x18ac4]` | `LineupUI::InitListView(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 426 | `0x4728cc` | `mov    DWORD PTR [esi+0x18c20],eax` | `LineupUI::InitListView(void)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 427 | `0x4728d8` | `mov    DWORD PTR [esi+0x18c28],eax` | `LineupUI::InitListView(void)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 428 | `0x4728e4` | `mov    DWORD PTR [esi+0x18c24],ecx` | `LineupUI::InitListView(void)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 429 | `0x4728f0` | `lea    ecx,[esi+0x18ac4]` | `LineupUI::InitListView(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 430 | `0x472903` | `lea    edi,[esi+0x19588]` | `LineupUI::InitListView(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 431 | `0x472984` | `lea    ecx,[esi+0x195d0]` | `LineupUI::InitListView(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 432 | `0x472996` | `mov    DWORD PTR [esi+0x195d4],0x0` | `LineupUI::InitListView(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 433 | `0x4729a0` | `mov    DWORD PTR [esi+0x195cc],0x1` | `LineupUI::InitListView(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 434 | `0x4729db` | `lea    edi,[esi+0x19030]` | `LineupUI::InitListView(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::InitListView(void)`） |
| 435 | `0x47352b` | `lea    edi,[esi+0x19a3c]` | `LineupUI::Render3DModels(void)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `LineupUI::Render3DModels(void)`） |
| 436 | `0x473559` | `lea    ecx,[esi+ecx*8+0x19a3c]` | `LineupUI::Render3DModels(void)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `LineupUI::Render3DModels(void)`） |
| 437 | `0x4735a2` | `mov    DWORD PTR [esi+0x195d4],ebx` | `LineupUI::Render3DModels(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::Render3DModels(void)`） |
| 438 | `0x474994` | `mov    al,BYTE PTR [esi+0x1956d]` | `LineupUI::GetUpdateFlag(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::GetUpdateFlag(void)`） |
| 439 | `0x474d54` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 440 | `0x474d7b` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 441 | `0x474d8c` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 442 | `0x474d9c` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 443 | `0x474db5` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 444 | `0x474de0` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 445 | `0x474df6` | `inc    DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 446 | `0x474e5a` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 447 | `0x474f3f` | `mov    DWORD PTR [esi+0x1892c],0x0` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 448 | `0x47503b` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 449 | `0x475062` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 450 | `0x475073` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 451 | `0x475083` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 452 | `0x47509c` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 453 | `0x4750c7` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 454 | `0x4750dd` | `inc    DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 455 | `0x475141` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 456 | `0x475226` | `mov    DWORD PTR [esi+0x1892c],0x0` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 457 | `0x475322` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 458 | `0x475349` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 459 | `0x47535a` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 460 | `0x47536a` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 461 | `0x475383` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 462 | `0x4753ae` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 463 | `0x4753c4` | `inc    DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 464 | `0x475428` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 465 | `0x475511` | `mov    DWORD PTR [esi+0x1892c],0x0` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 466 | `0x47560e` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 467 | `0x475635` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 468 | `0x475646` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 469 | `0x475656` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 470 | `0x47566f` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 471 | `0x47569a` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 472 | `0x4756b0` | `inc    DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 473 | `0x475714` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 474 | `0x4757f9` | `mov    DWORD PTR [esi+0x1892c],0x0` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 475 | `0x4758f5` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 476 | `0x47591c` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 477 | `0x47592d` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 478 | `0x47593d` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 479 | `0x475956` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 480 | `0x475981` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 481 | `0x475997` | `inc    DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 482 | `0x4759fb` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 483 | `0x475ae2` | `mov    DWORD PTR [esi+0x1892c],0x0` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 484 | `0x475c1d` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 485 | `0x475c34` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 486 | `0x475c58` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 487 | `0x475c69` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 488 | `0x475c79` | `mov    ecx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 489 | `0x475c92` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 490 | `0x475cbd` | `mov    edx,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 491 | `0x475cd3` | `inc    DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 492 | `0x475d3b` | `mov    eax,DWORD PTR [esi+0x1892c]` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 493 | `0x475e99` | `mov    DWORD PTR [esi+0x1892c],0x0` | `LineupUI::BuildListItems(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 494 | `0x475f2a` | `mov    DWORD PTR [esi+0x195d4],0x0` | `LineupUI::BuildListItems(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::BuildListItems(void)`） |
| 495 | `0x476560` | `mov    DWORD PTR [esi+0x195d4],ebp` | `LineupUI::PopulateList(void)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::PopulateList(void)`） |
| 496 | `0x477869` | `lea    edi,[esi+0x19a3c]` | `LineupUI::RefreshDisplayEx(void)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `LineupUI::RefreshDisplayEx(void)`） |
| 497 | `0x477bfa` | `lea    ebx,[esi+0x18fcc]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18e70` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 498 | `0x477c0a` | `mov    cl,BYTE PTR [esi+eax*1+0x19028]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 499 | `0x477d32` | `mov    edx,DWORD PTR [esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 500 | `0x477d38` | `lea    edi,[esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 501 | `0x477d5d` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 502 | `0x477e39` | `lea    ecx,[esi+edx*8+0x19a3c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x19974` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 503 | `0x477e54` | `lea    ecx,[esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 504 | `0x477e5f` | `mov    eax,DWORD PTR [esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 505 | `0x477e65` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 506 | `0x477ec4` | `lea    ecx,[esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 507 | `0x477ecf` | `mov    edx,DWORD PTR [esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 508 | `0x477ed5` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 509 | `0x477ee4` | `mov    eax,DWORD PTR [esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 510 | `0x477eea` | `lea    edi,[esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 511 | `0x477f06` | `mov    edx,DWORD PTR [esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 512 | `0x477f0c` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 513 | `0x477f40` | `lea    ecx,[esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 514 | `0x477f4b` | `mov    edx,DWORD PTR [esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 515 | `0x477f51` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 516 | `0x478021` | `lea    ecx,[esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 517 | `0x47802c` | `mov    edx,DWORD PTR [esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 518 | `0x478032` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 519 | `0x47807e` | `lea    edi,[esi+0x19588]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 520 | `0x4780a5` | `lea    edi,[esi+0x19588]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 521 | `0x4780d3` | `lea    edi,[esi+0x19588]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 522 | `0x4780f1` | `lea    edi,[esi+0x19588]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 523 | `0x47819f` | `lea    ecx,[esi+0x195d0]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 524 | `0x47825f` | `mov    ecx,DWORD PTR [esi+0x195e0]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 525 | `0x47826c` | `mov    DWORD PTR [esi+0x195d4],0x1` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 526 | `0x4783bc` | `mov    al,BYTE PTR [esi+edi*1+0x19028]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 527 | `0x478403` | `mov    al,BYTE PTR [esi+edi*1+0x19028]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 528 | `0x47844a` | `mov    al,BYTE PTR [esi+edi*1+0x19028]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 529 | `0x478491` | `mov    al,BYTE PTR [esi+edi*1+0x19028]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 530 | `0x4784d5` | `mov    al,BYTE PTR [esi+edi*1+0x19028]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 531 | `0x478693` | `mov    DWORD PTR [esi+0x195d4],0x0` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1956c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 532 | `0x4786db` | `mov    edx,DWORD PTR [esi+0x1992c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 533 | `0x4786ef` | `cmp    eax,DWORD PTR [esi+0x19934]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 534 | `0x4786f7` | `cmp    ecx,DWORD PTR [esi+0x19930]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 535 | `0x4786ff` | `cmp    ecx,DWORD PTR [esi+0x19938]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 536 | `0x47870e` | `lea    ecx,[esi+0x19894]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x1981c` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 537 | `0x478719` | `mov    edx,DWORD PTR [esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 538 | `0x47871f` | `lea    ecx,[esi+0x18c2c]` | `LineupUI::OnMessage_7bb0(int,int,int)` | `m_unk_0x18BD0` | 不在 SaleUI 实例（属 `LineupUI::OnMessage_7bb0(int,int,int)`） |
| 539 | `0x4a7144` | `lea    edx,[esi+0x19088]` | `SwordUI::SwordUI(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `SwordUI::SwordUI(void)`） |
| 540 | `0x4a7abb` | `lea    edx,[esi+0x19088]` | `SwordUI::~SwordUI(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `SwordUI::~SwordUI(void)`） |
| 541 | `0x4ad4ff` | `lea    ecx,[esi+edx*8+0x19088]` | `SwordUI::Render(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `SwordUI::Render(void)`） |
| 542 | `0x4ad522` | `lea    ecx,[esi+edx*8+0x19088]` | `SwordUI::Render(void)` | `m_unk_0x18fdc` | 不在 SaleUI 实例（属 `SwordUI::Render(void)`） |
| 543 | `0x525423` | `lea    ecx,[esi+0x188dc]` | `SkillUI::SkillUI(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `SkillUI::SkillUI(void)`） |
| 544 | `0x525563` | `lea    ecx,[esi+0x188dc]` | `SkillUI::~SkillUI(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `SkillUI::~SkillUI(void)`） |
| 545 | `0x526177` | `lea    edi,[esi+0x188dc]` | `SkillUI::InitSkillUI(int)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `SkillUI::InitSkillUI(int)`） |
| 546 | `0x526748` | `lea    ecx,[esi+0x188dc]` | `SkillUI::Update(int,int)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `SkillUI::Update(int,int)`） |
| 547 | `0x527462` | `lea    ecx,[esi+0x18aa4]` | `CCBUICtrl::PlayResultSound(void)` | `m_unk_0x189a4` | 不在 SaleUI 实例（属 `CCBUICtrl::PlayResultSound(void)`） |
| 548 | `0x527471` | `lea    ecx,[esi+0x188dc]` | `CCBUICtrl::PlayResultSound(void)` | `m_unk_0x1884c` | 不在 SaleUI 实例（属 `CCBUICtrl::PlayResultSound(void)`） |
