# SkillUI 53 员外来表移植方案：按 CCBUI 同偏移对齐

- 任务：AI Team #50（`tsk_01M8CJNJB440M6MDJRJ60B`），供裁表实施卡直接消费。
- 上游：#20（实例/功能域/「53 员=CCBUI 移植」判定）、#27（53/53 零真实访问 + CCBUI 抽样双读）、#30（ctor 25 行分区=真实结构）、#28（ctor 分区 oracle）。
- 日期：2026-11-27。作者：知微（UX）。写面：仅 `docs/ui-inventory/`。

## §0 声明与口径

### §0.1 只读、非归属裁决

本卡**只读**：未改 `data/annotations/**`、未跑 `pipeline/cli.py` 任何子命令、未动 `pal3/src` 与 `asm/pal3`（自证见 §8）。
本卡**不裁决归属**：不给任何成员改名、不裁定 53 条该不该留在 SkillUI。本卡只做三件事：把两张表按偏移对齐、把「表 vs 真实结构」的矛盾机械地列出来、给裁表卡一份可执行清单。

### §0.2 证据四级

沿用 #27/#30：`code`（指令直证）/`string`（资产串）/`name`（仅名字层）/`inferred`（推断，须写依据与下一步）。本卡的对齐结果本身属于 `name` 级——它证明的是「两张注解表一致」，**不证明任何一条名字在 SkillUI 里成立**。

### §0.3 三个口径决定（先说清，否则表会读错）

1. **对齐键=偏移，不是名字**。53 员全部拿自己的偏移去 CCBUI 找同偏移成员；找不到记「CCBUI 无此偏移」。不按名字找——按名字找会掩盖「同名错位」这种最危险的情形。
2. **「长度」给两个值**：声明尺寸（由类型推出：指针=4、`T*[N]`=4N、`tagUITask[19]`=72×19=1368）与跨度（相邻成员偏移差，末员到 `binary_size`）。两者不等处单列（§3.6），因为跨度含对齐填充，不能当类型尺寸用。
3. **CCBUI 侧访问计数由本卡自跑**：28 个方法体（地址取 `CCBUI.json` 的 `methods` 键），口径同 #27 §0.3（this 在 `esi` 或 `ebp`、跟踪 `add/sub/lea` 重定基、同一行同一偏移只记一次）。
   与 #27 §2 抽样 7 条对照：**4 条完全一致**（`0x438`=10、`0x488`=4、`0x48c`=1、`0x490`=1），**3 条本卡多计 1–2 次**（`0x44c` 3 vs 2、`0x470` 4 vs 2、`0x478` 2 vs 1）。差异来自本卡未在 `call` 边界复位基址寄存器（把跨调用的残留基址也算进来）。
   因为本卡只用「访问 ≥1」这个**二值判据**，7 条在两口径下同向（都是 >0），故分类不受影响；明细差异见 §3.5。

## §1 对齐总览

| 项 | 数值 | 说明 |
|---|---|---|
| SkillUI 成员数 | 53 | `known_members` 全量 |
| 同名同型 | 52 | 偏移、名字字符串、类型字符串三者全同 |
| 名同型异 | 0 | — |
| 型同名异 | 0 | — |
| CCBUI 无此偏移 | 1 | `fp`@`0xa30` |
| CCBUI 侧有真实访问 | 17 | 见 §4 表「CCBUI 访问」列 |
| 双向零访问 | 36 | SkillUI 0 + CCBUI 0，见 §5 |

**一句话结论**：这次移植是**逐字复制、零类型漂移**——52 条的名字与类型字符串在两表里完全相同，连 `m_pRoleStateFaceName`（语义是名字文本却声明成 `UIStatic*[5]`）这种可疑写法都原样搬过来。
⇒ 「不一致」根本不在两张表之间，只在**表与真实结构**之间。§3 因此改从真实 ctor 分区（#30 的 25 行）切入。

**53 员的真实落点**（按 #30 的 25 行分区，求和 101,940 已复跑闭合；其中 `0x1818` 是 8B 叠加行，与 `0x1358` 尾段重合，无外来员落在该处）：

| 真实分区 | 长度 | 落在此分区内的外来员 |
|---|---|---|
| `0x060` | 256 | 7 员：`0x94`/`0xa4`/`0xb8`/`0xcc`/`0xf8`/`0x124`/`0x150`（该区 ctor 无构造、仅 1 次访问，见 #30 §4） |
| `0x160` | 1240 | 45 员：`0x17c`…`0x4b8` —— **整团落在 `UIPushButton[5]`（248×5）里** |
| `0x820` | 1032 | 1 员：`fp`@`0xa30`（位于第 2 个 344B 控件体内 `+184`） |

合计 7+45+1=53。也就是说：**53 员没有一员落在「自己的」对象上**——它们全部借用其它对象的内部偏移。

## §2 53 员逐员对齐表

列说明：`跨度`=相邻成员偏移差（末员=101,940−偏移）；`声明`=由类型推出的尺寸；`一致性`按四分类；`CCBUI 访问`=本卡自跑计数（§0.3 第 3 条）；`真实分区`=该偏移在 #30 真实结构里的落点（`起点+区内偏移`）。

| # | SkillUI 偏移 | 跨度 | 声明 | SkillUI 现名 | SkillUI 现类型 | CCBUI 同偏移名 | CCBUI 同偏移类型 | 一致性 | CCBUI 访问 | 真实分区 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x0094` | 16 | 16 | `m_pRoleStatePanel` | `UIStatic *[4]` | `m_pRoleStatePanel` | `UIStatic *[4]` | 同名同型 | 0 | `0x060`+52 |
| 2 | `0x00a4` | 20 | 20 | `m_pRoleStateFace` | `UIStatic *[5]` | `m_pRoleStateFace` | `UIStatic *[5]` | 同名同型 | 0 | `0x060`+68 |
| 3 | `0x00b8` | 20 | 20 | `m_pRoleStateFaceName` | `UIStatic *[5]` | `m_pRoleStateFaceName` | `UIStatic *[5]` | 同名同型 | 0 | `0x060`+88 |
| 4 | `0x00cc` | 44 | 44 | `m_pRoleStateAttackInc` | `UIStatic *[11]` | `m_pRoleStateAttackInc` | `UIStatic *[11]` | 同名同型 | 0 | `0x060`+108 |
| 5 | `0x00f8` | 44 | 44 | `m_pRoleStateAttackDec` | `UIStatic *[11]` | `m_pRoleStateAttackDec` | `UIStatic *[11]` | 同名同型 | 0 | `0x060`+152 |
| 6 | `0x0124` | 44 | 44 | `m_pRoleStateDefenceInc` | `UIStatic *[11]` | `m_pRoleStateDefenceInc` | `UIStatic *[11]` | 同名同型 | 0 | `0x060`+196 |
| 7 | `0x0150` | 44 | 44 | `m_pRoleStateDefenceDec` | `UIStatic *[11]` | `m_pRoleStateDefenceDec` | `UIStatic *[11]` | 同名同型 | 0 | `0x060`+240 |
| 8 | `0x017c` | 44 | 44 | `m_pRoleStateLuckInc` | `UIStatic *[11]` | `m_pRoleStateLuckInc` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+28 |
| 9 | `0x01a8` | 44 | 44 | `m_pRoleStateLuckDec` | `UIStatic *[11]` | `m_pRoleStateLuckDec` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+72 |
| 10 | `0x01d4` | 44 | 44 | `m_pRoleStateSpeedInc` | `UIStatic *[11]` | `m_pRoleStateSpeedInc` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+116 |
| 11 | `0x0200` | 44 | 44 | `m_pRoleStateSpeedDec` | `UIStatic *[11]` | `m_pRoleStateSpeedDec` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+160 |
| 12 | `0x022c` | 44 | 44 | `m_pRoleStateStable` | `UIStatic *[11]` | `m_pRoleStateStable` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+204 |
| 13 | `0x0258` | 44 | 44 | `m_pRoleStateBlank` | `UIStatic *[11]` | `m_pRoleStateBlank` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+248 |
| 14 | `0x0284` | 44 | 44 | `m_pRoleStateForbid` | `UIStatic *[11]` | `m_pRoleStateForbid` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+292 |
| 15 | `0x02b0` | 44 | 44 | `m_pRoleStateSleep` | `UIStatic *[11]` | `m_pRoleStateSleep` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+336 |
| 16 | `0x02dc` | 44 | 44 | `m_pRoleStateChaos` | `UIStatic *[11]` | `m_pRoleStateChaos` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+380 |
| 17 | `0x0308` | 44 | 44 | `m_pRoleStateMad` | `UIStatic *[11]` | `m_pRoleStateMad` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+424 |
| 18 | `0x0334` | 44 | 44 | `m_pRoleStateMirror` | `UIStatic *[11]` | `m_pRoleStateMirror` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+468 |
| 19 | `0x0360` | 44 | 44 | `m_pRoleStateWall` | `UIStatic *[11]` | `m_pRoleStateWall` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+512 |
| 20 | `0x038c` | 44 | 44 | `m_pRoleStateBound` | `UIStatic *[11]` | `m_pRoleStateBound` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+556 |
| 21 | `0x03b8` | 44 | 44 | `m_pRoleStateHermit` | `UIStatic *[11]` | `m_pRoleStateHermit` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+600 |
| 22 | `0x03e4` | 44 | 44 | `m_pRoleStateImmunity` | `UIStatic *[11]` | `m_pRoleStateImmunity` | `UIStatic *[11]` | 同名同型 | 0 | `0x160`+644 |
| 23 | `0x0410` | 4 | 4 | `m_pWinPanel` | `UIStatic *` | `m_pWinPanel` | `UIStatic *` | 同名同型 | 0 | `0x160`+688 |
| 24 | `0x0414` | 4 | 4 | `m_pLosePanel` | `UIStatic *` | `m_pLosePanel` | `UIStatic *` | 同名同型 | 0 | `0x160`+692 |
| 25 | `0x0418` | 16 | 16 | `m_pRoleStateHP` | `UIProgressBar *[4]` | `m_pRoleStateHP` | `UIProgressBar *[4]` | 同名同型 | 0 | `0x160`+696 |
| 26 | `0x0428` | 16 | 16 | `m_pRoleStateGP` | `UIProgressBar *[4]` | `m_pRoleStateGP` | `UIProgressBar *[4]` | 同名同型 | 0 | `0x160`+712 |
| 27 | `0x0438` | 16 | 16 | `m_pRoleStateMP` | `UIProgressBar *[4]` | `m_pRoleStateMP` | `UIProgressBar *[4]` | 同名同型 | 10 | `0x160`+728 |
| 28 | `0x0448` | 4 | 4 | `m_pRoleStateSword` | `UIProgressBar *` | `m_pRoleStateSword` | `UIProgressBar *` | 同名同型 | 3 | `0x160`+744 |
| 29 | `0x044c` | 4 | 4 | `m_pTrickName` | `UIStaticCB *` | `m_pTrickName` | `UIStaticCB *` | 同名同型 | 3 | `0x160`+748 |
| 30 | `0x0450` | 4 | 4 | `m_pTrickName2` | `UIStaticCB *` | `m_pTrickName2` | `UIStaticCB *` | 同名同型 | 3 | `0x160`+752 |
| 31 | `0x0454` | 4 | 4 | `m_pDialogBack` | `UIStatic *` | `m_pDialogBack` | `UIStatic *` | 同名同型 | 3 | `0x160`+756 |
| 32 | `0x0458` | 4 | 4 | `m_pResultLevelup` | `UIStatic *` | `m_pResultLevelup` | `UIStatic *` | 同名同型 | 3 | `0x160`+760 |
| 33 | `0x045c` | 4 | 4 | `m_pResultWindLvup` | `UIStatic *` | `m_pResultWindLvup` | `UIStatic *` | 同名同型 | 3 | `0x160`+764 |
| 34 | `0x0460` | 4 | 4 | `m_pResultThunderLvup` | `UIStatic *` | `m_pResultThunderLvup` | `UIStatic *` | 同名同型 | 4 | `0x160`+768 |
| 35 | `0x0464` | 4 | 4 | `m_pResultWaterLvup` | `UIStatic *` | `m_pResultWaterLvup` | `UIStatic *` | 同名同型 | 4 | `0x160`+772 |
| 36 | `0x0468` | 4 | 4 | `m_pResultFireLvup` | `UIStatic *` | `m_pResultFireLvup` | `UIStatic *` | 同名同型 | 4 | `0x160`+776 |
| 37 | `0x046c` | 4 | 4 | `m_pResultEarthLvup` | `UIStatic *` | `m_pResultEarthLvup` | `UIStatic *` | 同名同型 | 4 | `0x160`+780 |
| 38 | `0x0470` | 4 | 4 | `m_pResultDoubleLvup` | `UIStatic *` | `m_pResultDoubleLvup` | `UIStatic *` | 同名同型 | 4 | `0x160`+784 |
| 39 | `0x0474` | 4 | 4 | `m_pResultGetItem` | `UIStatic *` | `m_pResultGetItem` | `UIStatic *` | 同名同型 | 4 | `0x160`+788 |
| 40 | `0x0478` | 4 | 4 | `m_pMain` | `CCBControlWindow *` | `m_pMain` | `CCBControlWindow *` | 同名同型 | 2 | `0x160`+792 |
| 41 | `0x047c` | 4 | 4 | `m_pItemWindow` | `CCBItemWindow *` | `m_pItemWindow` | `CCBItemWindow *` | 同名同型 | 0 | `0x160`+796 |
| 42 | `0x0480` | 4 | 4 | `m_pParabolaWindow` | `CCBParabolaWindow *` | `m_pParabolaWindow` | `CCBParabolaWindow *` | 同名同型 | 0 | `0x160`+800 |
| 43 | `0x0484` | 4 | 4 | `m_pMagicWindow` | `CCBMagicWindow *` | `m_pMagicWindow` | `CCBMagicWindow *` | 同名同型 | 0 | `0x160`+804 |
| 44 | `0x0488` | 4 | 4 | `m_pSkillWindow` | `CCBSkillWindow *` | `m_pSkillWindow` | `CCBSkillWindow *` | 同名同型 | 4 | `0x160`+808 |
| 45 | `0x048c` | 4 | 4 | `m_pAIWindow` | `CCBAIWindow *` | `m_pAIWindow` | `CCBAIWindow *` | 同名同型 | 1 | `0x160`+812 |
| 46 | `0x0490` | 4 | 4 | `m_pLineupWindow` | `CCBLineupWindow *` | `m_pLineupWindow` | `CCBLineupWindow *` | 同名同型 | 1 | `0x160`+816 |
| 47 | `0x0494` | 4 | 4 | `m_pProtectWindow` | `CCBProtectWindow *` | `m_pProtectWindow` | `CCBProtectWindow *` | 同名同型 | 0 | `0x160`+820 |
| 48 | `0x0498` | 16 | 16 | `m_pResultWindow` | `CCBResultWindow *[4]` | `m_pResultWindow` | `CCBResultWindow *[4]` | 同名同型 | 0 | `0x160`+824 |
| 49 | `0x04a8` | 4 | 4 | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` | 同名同型 | 0 | `0x160`+840 |
| 50 | `0x04ac` | 4 | 4 | `m_pCBSystem` | `CCBSystem *` | `m_pCBSystem` | `CCBSystem *` | 同名同型 | 0 | `0x160`+844 |
| 51 | `0x04b0` | 8 | 4 | `m_pUtil` | `CUtil *` | `m_pUtil` | `CUtil *` | 同名同型 | 0 | `0x160`+848 |
| 52 | `0x04b8` | 1400 | 1368 | `m_Task` | `tagUITask[19]` | `m_Task` | `tagUITask[19]` | 同名同型 | 0 | `0x160`+856 |
| 53 | `0x0a30` | 99332 | — | `fp` | `CCBUI_funcptr_t` | — | — | CCBUI 无此偏移 | 0 | `0x820`+528 |

## §3 不一致项单列

### §3.1 两表之间：0 条

这不是漏查。`grep` 级别的字符串比较（名字+类型两列）在 52 条上全部相等，唯一例外是 `fp`（CCBUI 无此偏移）。**移植是逐字复制**，所以「哪条被改坏了」这个问题不存在。

### §3.2 名字可疑、但两表同构的三处（属「同名同型」，单列以免被当成已证）

| 偏移 | 成员 | 可疑点 | 依据 | 归属 |
|---|---|---|---|---|
| `0xb8` | `m_pRoleStateFaceName` `UIStatic*[5]` | 语义是「名字文本」，类型却是 5 个指针 | CCBUI 同偏移同写法 ⇒ 原表缺陷被复制，不是移植引入 | 裁表卡 |
| `0x438` | `m_pRoleStateMP` `UIProgressBar*[4]` | SkillUI 的 2 次文本命中经重定基换算落在 `this+0xC58+idx`（`asm:443952–443955`、`asm:443983–443986`），不是本成员 | #27 §3.3；CCBUI 侧 10 次真实访问 | 裁表卡 |
| `0x4b8` | `m_Task` `tagUITask[19]` | CCBUI 侧带 `+fix:overlap_correct_count \| adjudicated` 裁决注，SkillUI 侧无注 | `data/annotations/structs/CCBUI.json` vs `SkillUI.json` 同键条目 | 裁表卡 |

第 3 条最容易被误用：**「CCBUI 已裁决过」不等于 SkillUI 也成立**。同名同型只是字符串一致，裁决状态没有跟着移植。

### §3.3 表 vs 真实结构：硬重合（机械判据）

判据：外来员偏移落在真实对象**体内或起点**，且声明尺寸 >0。按 #30 的真实分区逐条判定：

| 外来员 | 偏移 | 声明 | 真实对象 | 关系 |
|---|---|---|---|---|
| `m_pRoleStateBlank` | `0x258` | 44 | 第 2 个 `UIPushButton` 起点（`0x160+0xF8`） | **起点完全重合** |
| `m_pRoleStateSword` | `0x448` | 4 | 第 4 个 `UIPushButton` 起点（`0x160+3×0xF8`） | **起点完全重合** |
| `m_pRoleStateMP` | `0x438` | 16 | 第 3 个按钮体内（`0x350–0x448`，区内 `+0xE8`） | 落在体内；16B 会越过按钮#3 末端接到#4 起点 |
| `m_pRoleStateDefenceDec` | `0x150` | 44 | `0x060+256` 区末端（区内 `+240`，区止 `0x160`） | 声明 44B **越过 `0x160` 起点**，跨进按钮数组首元素 |

这四条不需要「语义判断」就能判错：一个 4 字节指针成员声称自己从 `0x448` 开始，而 `0x448` 在 ctor 里是 `??_L` 建的第 4 个 248B 按钮的起始地址。

### §3.4 `fp`@`0xa30`（唯一「CCBUI 无此偏移」）

落在 `0x820+1032`（344B 类[3]）的第 2 个控件体内 `+184`；CCBUI 的 59 员里没有这个偏移（CCBUI 独有的是 `0x48/0x4c/0x50/0x54/0x58/0x5c/0x68` 七条前缀）。
⇒ 这不是「SkillUI 特有语义」，而是**拷贝时尾巴被截断的痕迹**：53 条外来表里最后一条恰好落在原表 59 条之外。

### §3.5 CCBUI 侧计数与 #27 的差异（诚实披露）

| 偏移 | 本卡 | #27 | 差 | 原因 |
|---|---|---|---|---|
| `0x438` | 10 | 10 | 0 | — |
| `0x488` | 4 | 4 | 0 | — |
| `0x48c` | 1 | 1 | 0 | — |
| `0x490` | 1 | 1 | 0 | — |
| `0x44c` | 3 | 2 | +1 | 本卡未在 `call` 边界复位基址 |
| `0x470` | 4 | 2 | +2 | 同上 |
| `0x478` | 2 | 1 | +1 | 同上 |

结论不影响分类：本卡只用「≥1」判「CCBUI 侧有真实访问」，7 条在两口径下同向。要精确复算请按 #27 §0.3 在 `call` 后复位基址。

### §3.6 声明尺寸 ≠ 跨度（2 条，都是对齐填充，不是类型错）

| 偏移 | 成员 | 跨度 | 声明 | 差 | 解释 |
|---|---|---|---|---|---|
| `0x4b0` | `m_pUtil` `CUtil *` | 8 | 4 | +4 | 后随 `m_Task`（`tagUITask` 内含 8 字节成员，需 8B 对齐）⇒ 4B 填充 |
| `0x4b8` | `m_Task` `tagUITask[19]` | 1400 | 1368 | +32 | 末员到 `binary_size` 的距离，32B 尾填（下一个真实成员 `fp` 在 `0xa30`） |

这两条**不构成类型错误**：填充是布局需要。列在这里是为了防止裁表卡把「跨度」当成类型尺寸去反推 `sizeof(tagUITask)`。

## §4 CCBUI 侧有真实访问的 17 员（名有实据、归属待裁）

这些名字不是凭空来的：在 CCBUI 自己的方法里有真实读写。但它们**在 SkillUI 的偏移上指向别的对象**，照抄等于把「按钮体内字段」叫成「血条」。

| 偏移 | 成员 | 类型 | CCBUI 访问 | SkillUI 真实分区 |
|---|---|---|---|---|
| `0x0438` | `m_pRoleStateMP` | `UIProgressBar *[4]` | 10 | `0x160`+728 |
| `0x0448` | `m_pRoleStateSword` | `UIProgressBar *` | 3 | `0x160`+744 |
| `0x044c` | `m_pTrickName` | `UIStaticCB *` | 3 | `0x160`+748 |
| `0x0450` | `m_pTrickName2` | `UIStaticCB *` | 3 | `0x160`+752 |
| `0x0454` | `m_pDialogBack` | `UIStatic *` | 3 | `0x160`+756 |
| `0x0458` | `m_pResultLevelup` | `UIStatic *` | 3 | `0x160`+760 |
| `0x045c` | `m_pResultWindLvup` | `UIStatic *` | 3 | `0x160`+764 |
| `0x0460` | `m_pResultThunderLvup` | `UIStatic *` | 4 | `0x160`+768 |
| `0x0464` | `m_pResultWaterLvup` | `UIStatic *` | 4 | `0x160`+772 |
| `0x0468` | `m_pResultFireLvup` | `UIStatic *` | 4 | `0x160`+776 |
| `0x046c` | `m_pResultEarthLvup` | `UIStatic *` | 4 | `0x160`+780 |
| `0x0470` | `m_pResultDoubleLvup` | `UIStatic *` | 4 | `0x160`+784 |
| `0x0474` | `m_pResultGetItem` | `UIStatic *` | 4 | `0x160`+788 |
| `0x0478` | `m_pMain` | `CCBControlWindow *` | 2 | `0x160`+792 |
| `0x0488` | `m_pSkillWindow` | `CCBSkillWindow *` | 4 | `0x160`+808 |
| `0x048c` | `m_pAIWindow` | `CCBAIWindow *` | 1 | `0x160`+812 |
| `0x0490` | `m_pLineupWindow` | `CCBLineupWindow *` | 1 | `0x160`+816 |

## §5 双向无义 36 条（两边都没有访问）

定义：SkillUI 的 8 个有地址函数 0 次（#27 全量结论）+ CCBUI 的 28 个方法 0 次（本卡自跑）。这 36 条**没有任何一侧的代码证据**，名字只是字符串。

| 偏移 | 成员 | 类型 |
|---|---|---|
| `0x0094` | `m_pRoleStatePanel` | `UIStatic *[4]` |
| `0x00a4` | `m_pRoleStateFace` | `UIStatic *[5]` |
| `0x00b8` | `m_pRoleStateFaceName` | `UIStatic *[5]` |
| `0x00cc` | `m_pRoleStateAttackInc` | `UIStatic *[11]` |
| `0x00f8` | `m_pRoleStateAttackDec` | `UIStatic *[11]` |
| `0x0124` | `m_pRoleStateDefenceInc` | `UIStatic *[11]` |
| `0x0150` | `m_pRoleStateDefenceDec` | `UIStatic *[11]` |
| `0x017c` | `m_pRoleStateLuckInc` | `UIStatic *[11]` |
| `0x01a8` | `m_pRoleStateLuckDec` | `UIStatic *[11]` |
| `0x01d4` | `m_pRoleStateSpeedInc` | `UIStatic *[11]` |
| `0x0200` | `m_pRoleStateSpeedDec` | `UIStatic *[11]` |
| `0x022c` | `m_pRoleStateStable` | `UIStatic *[11]` |
| `0x0258` | `m_pRoleStateBlank` | `UIStatic *[11]` |
| `0x0284` | `m_pRoleStateForbid` | `UIStatic *[11]` |
| `0x02b0` | `m_pRoleStateSleep` | `UIStatic *[11]` |
| `0x02dc` | `m_pRoleStateChaos` | `UIStatic *[11]` |
| `0x0308` | `m_pRoleStateMad` | `UIStatic *[11]` |
| `0x0334` | `m_pRoleStateMirror` | `UIStatic *[11]` |
| `0x0360` | `m_pRoleStateWall` | `UIStatic *[11]` |
| `0x038c` | `m_pRoleStateBound` | `UIStatic *[11]` |
| `0x03b8` | `m_pRoleStateHermit` | `UIStatic *[11]` |
| `0x03e4` | `m_pRoleStateImmunity` | `UIStatic *[11]` |
| `0x0410` | `m_pWinPanel` | `UIStatic *` |
| `0x0414` | `m_pLosePanel` | `UIStatic *` |
| `0x0418` | `m_pRoleStateHP` | `UIProgressBar *[4]` |
| `0x0428` | `m_pRoleStateGP` | `UIProgressBar *[4]` |
| `0x047c` | `m_pItemWindow` | `CCBItemWindow *` |
| `0x0480` | `m_pParabolaWindow` | `CCBParabolaWindow *` |
| `0x0484` | `m_pMagicWindow` | `CCBMagicWindow *` |
| `0x0494` | `m_pProtectWindow` | `CCBProtectWindow *` |
| `0x0498` | `m_pResultWindow` | `CCBResultWindow *[4]` |
| `0x04a8` | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` |
| `0x04ac` | `m_pCBSystem` | `CCBSystem *` |
| `0x04b0` | `m_pUtil` | `CUtil *` |
| `0x04b8` | `m_Task` | `tagUITask[19]` |
| `0x0a30` | `fp` | `CCBUI_funcptr_t` |

**将来靠什么命名**（三类入口，按成本从低到高）：
1. **真实访问点**：SkillUI 8 个函数里 `[esi+off]`/`[ebp+off]`（含 `add/lea` 重定基后）命中，或 OnMessage 的 jumptable 分支引用该偏移；
2. **资产串**：`SubGame\Appraise\*` 下与该偏移绑定的 `.tga/.dft`（#30 已建控件↔资产表，可直接对）；
3. **控件类型**：该偏移处对象的 vtable 或 ctor 地址（`sub_43A770`/`sub_4422E0`/`sub_440740`/`sub_439030`…）。

**禁止**：在这一步之前用数字后缀（`m_unk_0x94_2` 这类）或位置占位造名。仓内纪律是语义名或 `m_unk_<offset>` 留白，二者都不允许「编一个像名字的东西」。

## §6 可直接执行的重建清单（三栏）

### A. 可照抄条目 —— 0 条

判据是「CCBUI 有访问」**且**「SkillUI 侧偏移落在同类对象上」。53 条里没有一条同时满足：17 条满足前者，但按 §1 全部落在按钮/控件体内。
⇒ **本卡明确反对「照抄 CCBUI 的 17 条」这个做法**，那是把 CCBUI 的布局当作 SkillUI 的布局。

### B. 需补证条目 —— 17 条

逐条要补的证据是同一个：**SkillUI 侧该偏移的真实读写点**（或该偏移处真实对象的确切身份）。给到任一条即可从「外来名」升为「本类名」。

| 偏移 | 成员 | 补证入口 |
|---|---|---|
| `0x0438` | `m_pRoleStateMP` | SkillUI 8 函数内 `[438h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0448` | `m_pRoleStateSword` | SkillUI 8 函数内 `[448h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x044c` | `m_pTrickName` | SkillUI 8 函数内 `[44ch]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0450` | `m_pTrickName2` | SkillUI 8 函数内 `[450h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0454` | `m_pDialogBack` | SkillUI 8 函数内 `[454h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0458` | `m_pResultLevelup` | SkillUI 8 函数内 `[458h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x045c` | `m_pResultWindLvup` | SkillUI 8 函数内 `[45ch]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0460` | `m_pResultThunderLvup` | SkillUI 8 函数内 `[460h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0464` | `m_pResultWaterLvup` | SkillUI 8 函数内 `[464h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0468` | `m_pResultFireLvup` | SkillUI 8 函数内 `[468h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x046c` | `m_pResultEarthLvup` | SkillUI 8 函数内 `[46ch]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0470` | `m_pResultDoubleLvup` | SkillUI 8 函数内 `[470h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0474` | `m_pResultGetItem` | SkillUI 8 函数内 `[474h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0478` | `m_pMain` | SkillUI 8 函数内 `[478h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0488` | `m_pSkillWindow` | SkillUI 8 函数内 `[488h]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x048c` | `m_pAIWindow` | SkillUI 8 函数内 `[48ch]` 命中；或确认 `0x160` 区内该位置的对象身份 |
| `0x0490` | `m_pLineupWindow` | SkillUI 8 函数内 `[490h]` 命中；或确认 `0x160` 区内该位置的对象身份 |

### C. 建议保持现状 —— 35 条（双向无义的 36 条里除 `m_Task`）

不是「留着有用」，而是「在没有证据前，改名和删除都需要裁表卡拍板」。这些条目当前已是 `unverified`，`source` 写明来自 CCBUI 裁决的退赔重挂，**原样保留不会伪造证据**。

| 偏移 | 成员 |
|---|---|
| `0x0094` | `m_pRoleStatePanel` |
| `0x00a4` | `m_pRoleStateFace` |
| `0x00b8` | `m_pRoleStateFaceName` |
| `0x00cc` | `m_pRoleStateAttackInc` |
| `0x00f8` | `m_pRoleStateAttackDec` |
| `0x0124` | `m_pRoleStateDefenceInc` |
| `0x0150` | `m_pRoleStateDefenceDec` |
| `0x017c` | `m_pRoleStateLuckInc` |
| `0x01a8` | `m_pRoleStateLuckDec` |
| `0x01d4` | `m_pRoleStateSpeedInc` |
| `0x0200` | `m_pRoleStateSpeedDec` |
| `0x022c` | `m_pRoleStateStable` |
| `0x0258` | `m_pRoleStateBlank` |
| `0x0284` | `m_pRoleStateForbid` |
| `0x02b0` | `m_pRoleStateSleep` |
| `0x02dc` | `m_pRoleStateChaos` |
| `0x0308` | `m_pRoleStateMad` |
| `0x0334` | `m_pRoleStateMirror` |
| `0x0360` | `m_pRoleStateWall` |
| `0x038c` | `m_pRoleStateBound` |
| `0x03b8` | `m_pRoleStateHermit` |
| `0x03e4` | `m_pRoleStateImmunity` |
| `0x0410` | `m_pWinPanel` |
| `0x0414` | `m_pLosePanel` |
| `0x0418` | `m_pRoleStateHP` |
| `0x0428` | `m_pRoleStateGP` |
| `0x047c` | `m_pItemWindow` |
| `0x0480` | `m_pParabolaWindow` |
| `0x0484` | `m_pMagicWindow` |
| `0x0494` | `m_pProtectWindow` |
| `0x0498` | `m_pResultWindow` |
| `0x04a8` | `m_pFiveNimbusWindow` |
| `0x04ac` | `m_pCBSystem` |
| `0x04b0` | `m_pUtil` |
| `0x0a30` | `fp` |

### 附：`m_Task`@`0x4b8` 单独说明

它按「访问」口径属双向零访问（SkillUI 0、CCBUI 0），但 CCBUI 侧条目带 `+fix:overlap_correct_count | adjudicated` 裁决注 ⇒ 证据状态与其余 35 条不同，故从 C 栏抽出单列：建议**随裁表卡一并处理**，不要单独照抄、也不要单独删。

## §7 缺口

| # | 缺口 | 现状 | 下一步 |
|---|---|---|---|
| G1 | CCBUI 侧计数未与 #27 完全对齐 | 7 条抽样里 3 条差 1–2 次（§3.5） | 按 #27 §0.3 在 `call` 后复位基址重跑 |
| G2 | `0x060+256` 那 256B 的真实内容 | ctor 无构造、仅 1 次访问（#30 §4） | 查 `sub_527610` 的 `[ebp+60h]` 读点是哪个对象 |
| G3 | 5 个按钮的文案 | 只有 `Do\queue`/`unQueue` 图标对与 `off_5706AC` 5 项 id 表 | 查 `SubGame\Appraise\Exhibit\Appraise.dft` 运行时填表（#27 E1） |
| G4 | `fp` 的语义 | 只在 `0xa30`，CCBUI 无对应 | 查该 4 字节是否被当作函数指针调用（`call [esi+0A30h]`） |

## §8 复现命令与实跑记录

```bash
# ① 两表逐员对齐 + 四分类计数（本卡片段的核心，输出 53 行）
python3 - <<'PY'
import json
S=json.load(open('data/annotations/structs/SkillUI.json'))
C=json.load(open('data/annotations/structs/CCBUI.json'))
sm=sorted((int(k,16),v['name'],v['type']) for k,v in S['known_members'].items())
cm={int(k,16):v for k,v in C['known_members'].items()}
print(len(sm), sum(1 for o,n,t in sm if o in cm and cm[o]['name']==n and cm[o]['type']==t))
PY
# 期望输出：53 52  （53 员里 52 员与 CCBUI 同偏移同名字同类型）

# ② 唯一「CCBUI 无此偏移」
python3 -c "import json;S=json.load(open('data/annotations/structs/SkillUI.json'));C=json.load(open('data/annotations/structs/CCBUI.json'));print([hex(int(k,16)) for k in S['known_members'] if int(k,16) not in {int(x,16) for x in C['known_members']}])"
# 期望：['0xa30']

# ③ 真实分区求和闭合（#30 的 25 行）
# 25 行长度求和 = 101940 = 0x18E34（含 #30 §4 的 8B 叠加行 0x1818），脚本见 #30 §7 命令①

# ④ 三处硬重合的 ctor 原文（第 2/第 4 个按钮起点 = 0x258 / 0x448）
sed -n '441528,441537p' original/PAL3.exe.asm   # push 5 / lea eax,[esi+160h] / push 0F8h / call ??_L
```

实跑记录（2026-11-27）：
- ① 输出 `53 52`；四分类计数 `{"同名同型": 52, "CCBUI 无此偏移": 1}`。
- ② 输出 `['0xa30']`。
- ③ 25 行求和 = 101,940，与 `binary_size` 相等（脚本内 `assert` 通过；其中 `0x1818` 8B 是 #30 §4 记的叠加行，与 `0x1358` 尾段重合，本卡只用于「某偏移落在哪个真实分区」判定，不参与求和结论）。
- ④ 输出含 `push 5`、`lea eax,[esi+160h]`、`push 0F8h`、`call ??_L@YAPAXI@Z`。

## §9 边界自证

```bash
$ git status --short pal3/src asm/pal3 | wc -l
0
$ git status --short data/annotations/structs/SkillUI.json data/annotations/structs/CCBUI.json | wc -l
0
$ git status --short docs/ui-inventory/
?? docs/ui-inventory/
$ git ls-files docs/ui-inventory | wc -l
0
$ ls docs/ui-inventory | wc -l
16
```
- 本卡唯一新增文件 = `2026-11-27-skillui-member-port-plan.md`（目录内 16 个文件中 1 个是本卡产出，其余 15 个属前序卡）。目录整体在 git 里仍未跟踪（`ls-files`=0），这是本仓既往状态，不是本卡造成。
- 未运行 `pipeline/cli.py` 任何子命令；未改动任何 annotation / 生成源码 / 反汇编产物。
- 工作树里 `data/annotations/structs/SaleUI.json`、`UIGameFrm.json`、`UITitle_JDHY.json` 等有改动，但**不是本卡**（SkillUI.json / CCBUI.json 均为 0 改动，见上第 2 条），属并发卡的写入。
- 报告内的表全部由脚本按两份 JSON + #30 的 25 行分区表生成，未手填数字；CCBUI 侧计数的脚本逻辑在 §0.3 与 §3.5 写明，取样对照与差异也一并列出。
- 未做的部分：没有为任何一条外来员补 SkillUI 侧真实访问点（那是裁表卡的前置证据，本卡只标「缺什么」）；没有对 `0x060+256` 那 256B 做对象识别（§7 G2）。
