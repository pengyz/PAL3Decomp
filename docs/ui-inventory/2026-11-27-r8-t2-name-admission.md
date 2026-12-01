# #129 R8-T2 落位后命名准入抽检：UIScenePanel

> 只读抽检。未改任何 annotation、未跑管线；写面仅本报告与生成器。

## 0 口径

**对象来源**：`#120`（`tsk_01M8DVD81660ZPN73EA3XV`）提交说明——目标类 `UIScenePanel`，落位后
`data/annotations/structs/UIScenePanel.json` 成员 71→100、`binary_size` 14,232→14,236、`bases` UIScene→UIListBox、`methods` 删 1 条。

**形态码**（沿用 `#121` §0，便于两类横向对照）：

| 码 | 含义 | 本类是否违规 |
|---|---|---|
| F1 | 语义名 | 否 |
| F1o | 语义名+单数字序数，且同族连续（`m_pPanelSlot0…8`、`m_bFlags0/1`） | 否（同 `#107` 口径：单数字真实序数不算数字后缀） |
| F0 | 其它 | 待判 |
| F3 | 数字后缀（词根不是同族、纯序号） | **是** |
| F4 | 地址式伪名（`m_nTodo_15C`/`m_Static_360`/`m_nTodo_11116`） | **是** |
| F5 | `slot_N` | **是** |
| F6 | `sub_XXXXXX` | **是** |
| F7 | `_todo_` | **是** |
| P1 | `m_unk_0x<off>` 合规留白（`#97` R-C 认可） | 否（只按有无 note 分档） |
| P2 | `m_gap_0x<off>` 间隙形 | 否（同上） |

**note 定义**：成员条目带 `name_note` / `note` / `rename_evidence` / `repro_pointer` 任一即算；`source` 只记来源，不算 note。

**两栏定义**（卡面要求两栏之和 = 成员数）：

- 栏 A =**仍占位且无 note**（P1/P2/F3–F7 且 note 为空）。
- 栏 B =**其余成员**，并拆两小栏：B1 = 占位形但有 note；B2 = 已具语义名（F1/F1o，本身不算占位）。
- 本类 strict note 命中 **0/100**，若按严格口径则「有 note 的过渡态」= 0、A = 100；两种口径都在 §3 给出，避免把语义名冒充过渡态。

**访问计数口径**：任意基址寄存器（esi/ebp/ebx/eax/ecx/edx/edi）+ 允许 `[reg+reg*n+off]` 索引形；
只在本类 12 个自有方法体内计（下表），并给全库命中数作对照——全库命中多数来自别类，不能当本类证据。

| 函数 | 角色 | asm 行区间 |
|---|---|---|
| `sub_44BA60` | ctor | 117643–117828 |
| `sub_44C120` | CreateSettingsUI/init | 118166–118674 |
| `sub_44C840` | 字幕展开 | 118682–118704 |
| `sub_44C8A0` | 字幕滚动 | 118713–118752 |
| `sub_44C910` | Destroy | 118758–118792 |
| `sub_44C970` | 子页显隐 | 118800–119009 |
| `sub_44DAC0` | PostRender | 120328–120389 |
| `sub_44DB70` | Update | 120420–120824 |
| `sub_44DFC0` | OnMessage | 120839–121101 |
| `sub_44E390` | 写 MOVIE 注册表位 | 121232–121286 |
| `sub_52CAF0` | ActivatePanel | 452140–452350 |
| `sub_52CD40` | LayoutSlot | 452358–452591 |

不进统计的 6 条（`#120` §5.1 已登记 `ev_0048`：属 0x2CEC 起 344B/392B 元素类）：`sub_43AD40`、`sub_43B1E0`、`sub_43B570`、`sub_43B900`、`sub_43B4D0`、`sub_43BE00`。

## 1 被检对象

| 项 | 值 |
|---|---|
| 文件 | `data/annotations/structs/UIScenePanel.json` |
| sha256[:16] | `d97ed0d40ce55f94` |
| mtime | 2026-11-27 15:11:47 |
| binary_size | 0x379c = 14236 |
| base_size | 72 |
| bases | UIListBox@0 |
| 成员数 | 100 |
| 方法数 | 16 |

## 2 全成员逐条（100 条）

| # | 偏移 | 跨度 | 现名 | 类型 | 形态 | note | 等级 | 本类访问 | 全库命中 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x0048` | 4 | `m_unk_0x48` | int | P1 | — | — | 2 | 471 |
| 2 | `0x004c` | 4 | `m_unk_0x4c` | int | P1 | — | — | 1 | 516 |
| 3 | `0x0050` | 4 | `m_nWndWidth` | int | F1 | — | — | 1 | 803 |
| 4 | `0x0054` | 4 | `m_nWndHeight` | int | F1 | — | — | 1 | 371 |
| 5 | `0x0158` | 4 | `m_SlotData` | int | F1 | — | unverified | 6 | 33 |
| 6 | `0x015c` | 4 | `m_nTodo_15C` | int | F4 | — | unverified | 0 | 35 |
| 7 | `0x0160` | 4 | `m_nTodo_160` | int | F4 | — | unverified | 0 | 87 |
| 8 | `0x0164` | 4 | `m_nCategoryIdx` | int | F1 | — | unverified | 0 | 1092 |
| 9 | `0x0168` | 152 | `m_Static_360` | UIStatic | F4 | — | unverified | 2 | 186 |
| 10 | `0x0200` | 4 | `m_pSubPanel` | float | F1 | — | A | 1 | 70 |
| 11 | `0x0204` | 4 | `m_nTodo_204` | int | F4 | — | unverified | 0 | 40 |
| 12 | `0x0208` | 638 | `m_unk_0x208` | unsigned char[638] | P1 | — | — | 0 | 146 |
| 13 | `0x0486` | 1 | `m_bPanelActive` | unsigned char | F1 | — | unverified | 1 | 4 |
| 14 | `0x0488` | 1264 | `m_unk_0x488` | unsigned char[1264] | P1 | — | — | 0 | 65 |
| 15 | `0x0978` | 4 | `m_pPanelSlot0` | int | F1o | — | unverified | 3 | 12 |
| 16 | `0x097c` | 148 | `m_unk_0x97c` | unsigned char[148] | P1 | — | — | 0 | 2 |
| 17 | `0x0a10` | 4 | `m_pPanelSlot1` | int | F1o | — | unverified | 0 | 0 |
| 18 | `0x0a14` | 148 | `m_unk_0xa14` | unsigned char[148] | P1 | — | — | 0 | 0 |
| 19 | `0x0aa8` | 4 | `m_pPanelSlot2` | int | F1o | — | unverified | 0 | 0 |
| 20 | `0x0aac` | 148 | `m_unk_0xaac` | unsigned char[148] | P1 | — | — | 0 | 0 |
| 21 | `0x0b40` | 4 | `m_pPanelSlot3` | int | F1o | — | unverified | 0 | 0 |
| 22 | `0x0b44` | 148 | `m_unk_0xb44` | unsigned char[148] | P1 | — | — | 0 | 0 |
| 23 | `0x0bd8` | 4 | `m_pPanelSlot4` | int | F1o | — | A | 0 | 0 |
| 24 | `0x0bdc` | 240 | `m_unk_0xbdc` | unsigned char[240] | P1 | — | — | 0 | 0 |
| 25 | `0x0ccc` | 4 | `m_pPanelSlot5` | int | F1o | — | unverified | 0 | 0 |
| 26 | `0x0cd0` | 148 | `m_unk_0xcd0` | unsigned char[148] | P1 | — | — | 0 | 0 |
| 27 | `0x0d64` | 4 | `m_pPanelSlot6` | int | F1o | — | unverified | 0 | 0 |
| 28 | `0x0d68` | 148 | `m_unk_0xd68` | unsigned char[148] | P1 | — | — | 0 | 0 |
| 29 | `0x0dfc` | 4 | `m_pPanelSlot7` | int | F1o | — | unverified | 0 | 0 |
| 30 | `0x0e00` | 240 | `m_unk_0xe00` | unsigned char[240] | P1 | — | — | 0 | 0 |
| 31 | `0x0ef0` | 4 | `m_pPanelSlot8` | int | F1o | — | unverified | 0 | 0 |
| 32 | `0x0ef4` | 1260 | `m_unk_0xef4` | unsigned char[1260] | P1 | — | — | 0 | 0 |
| 33 | `0x13e0` | 4 | `m_nTodo_13E0` | void * | F4 | — | unverified | 1 | 4 |
| 34 | `0x13e4` | 3324 | `m_unk_0x13e4` | unsigned char[3324] | P1 | — | — | 0 | 0 |
| 35 | `0x20e0` | 4 | `m_nTodo_20E0` | void * | F4 | — | unverified | 1 | 4 |
| 36 | `0x20e4` | 2076 | `m_unk_0x20e4` | unsigned char[2076] | P1 | — | — | 0 | 0 |
| 37 | `0x2900` | 152 | `m_Static_10496` | UIStatic | F4 | — | unverified | 3 | 4 |
| 38 | `0x2998` | 152 | `m_Static_10648` | UIStatic | F4 | — | unverified | 3 | 4 |
| 39 | `0x2a30` | 152 | `m_Static_10800` | UIStatic | F4 | — | unverified | 3 | 4 |
| 40 | `0x2ac8` | 152 | `m_Static_10952` | UIStatic | F4 | — | unverified | 4 | 6 |
| 41 | `0x2b60` | 4 | `m_nTodo_2B60` | int | F4 | — | unverified | 3 | 5 |
| 42 | `0x2b64` | 4 | `m_nTodo_2B64` | int | F4 | — | unverified | 5 | 9 |
| 43 | `0x2b6c` | 68 | `m_nTodo_11116` | UIWnd | F4 | — | unverified | 3 | 4 |
| 44 | `0x2bb0` | 88 | `m_unk_0x2bb0` | unsigned char[88] | P1 | — | — | 0 | 0 |
| 45 | `0x2c08` | 4 | `m_nTodo_2C08` | int | F4 | — | unverified | 2 | 2 |
| 46 | `0x2c0c` | 4 | `m_nTodo_2C0C` | int | F4 | — | unverified | 1 | 1 |
| 47 | `0x2c10` | 4 | `m_nTodo_2C10` | int | F4 | — | unverified | 1 | 1 |
| 48 | `0x2c14` | 4 | `m_nTodo_2C14` | int | F4 | — | unverified | 2 | 2 |
| 49 | `0x2c18` | 4 | `m_nTodo_2C18` | int | F4 | — | unverified | 3 | 3 |
| 50 | `0x2c1c` | 4 | `m_nTodo_2C1C` | int | F4 | — | unverified | 1 | 1 |
| 51 | `0x2c20` | 4 | `m_nTodo_2C20` | int | F4 | — | unverified | 1 | 1 |
| 52 | `0x2c24` | 8 | `m_unk_0x2c24` | unsigned char[8] | P1 | — | — | 0 | 0 |
| 53 | `0x2c2c` | 68 | `m_nTodo_11308` | UIWnd | F4 | — | unverified | 3 | 4 |
| 54 | `0x2c70` | 88 | `m_unk_0x2c70` | unsigned char[88] | P1 | — | — | 0 | 0 |
| 55 | `0x2cc8` | 4 | `m_nTodo_2CC8` | int | F4 | — | unverified | 2 | 7 |
| 56 | `0x2ccc` | 4 | `m_nTodo_2CCC` | int | F4 | — | unverified | 1 | 5 |
| 57 | `0x2cd0` | 4 | `m_nTodo_2CD0` | int | F4 | — | unverified | 1 | 2 |
| 58 | `0x2cd4` | 4 | `m_nTodo_2CD4` | int | F4 | — | unverified | 2 | 3 |
| 59 | `0x2cd8` | 4 | `m_nTodo_2CD8` | int | F4 | — | unverified | 3 | 4 |
| 60 | `0x2cdc` | 4 | `m_nTodo_2CDC` | int | F4 | — | unverified | 1 | 2 |
| 61 | `0x2ce0` | 4 | `m_nTodo_2CE0` | int | F4 | — | unverified | 1 | 2 |
| 62 | `0x2ce4` | 8 | `m_unk_0x2ce4` | unsigned char[8] | P1 | — | — | 0 | 1 |
| 63 | `0x2cec` | 344 | `m_SceneA` | UIScene | F1 | — | unverified | 3 | 5 |
| 64 | `0x2e44` | 48 | `m_unk_0x2e44` | unsigned char[48] | P1 | — | — | 0 | 0 |
| 65 | `0x2e74` | 344 | `m_SceneB` | UIScene | F1 | — | unverified | 3 | 4 |
| 66 | `0x2fcc` | 48 | `m_unk_0x2fcc` | unsigned char[48] | P1 | — | — | 0 | 0 |
| 67 | `0x2ffc` | 344 | `m_SceneC` | UIScene | F1 | — | unverified | 3 | 4 |
| 68 | `0x3154` | 48 | `m_unk_0x3154` | unsigned char[48] | P1 | — | — | 0 | 0 |
| 69 | `0x3184` | 344 | `m_SceneD` | UIScene | F1 | — | unverified | 3 | 4 |
| 70 | `0x32dc` | 48 | `m_unk_0x32dc` | unsigned char[48] | P1 | — | — | 0 | 0 |
| 71 | `0x330c` | 344 | `m_SceneE` | UIScene | F1 | — | unverified | 3 | 4 |
| 72 | `0x3464` | 48 | `m_unk_0x3464` | unsigned char[48] | P1 | — | — | 0 | 1 |
| 73 | `0x3494` | 344 | `m_SceneF` | UIScene | F1 | — | unverified | 3 | 9 |
| 74 | `0x35ec` | 28 | `m_unk_0x35ec` | unsigned char[28] | P1 | — | — | 0 | 0 |
| 75 | `0x3608` | 1 | `m_nTodo_3608` | unsigned char | F4 | — | unverified | 0 | 0 |
| 76 | `0x3609` | 1 | `m_nTodo_3609` | unsigned char | F4 | — | unverified | 0 | 0 |
| 77 | `0x360c` | 4 | `m_nTodo_360C` | int | F4 | — | unverified | 0 | 1 |
| 78 | `0x3610` | 4 | `m_nTodo_3610` | int | F4 | — | unverified | 0 | 0 |
| 79 | `0x3614` | 4 | `m_nTodo_3614` | int | F4 | — | unverified | 0 | 5 |
| 80 | `0x3618` | 4 | `m_nObjStore` | int | F1 | — | unverified | 0 | 3 |
| 81 | `0x3628` | 4 | `m_hSettingsUI` | int | F1 | — | unverified | 10 | 11 |
| 82 | `0x3630` | 1 | `m_bPanelFlagA` | unsigned char | F1 | — | unverified | 6 | 7 |
| 83 | `0x3631` | 1 | `m_nTodo_3631` | unsigned char | F4 | — | unverified | 0 | 0 |
| 84 | `0x3632` | 1 | `m_nTodo_3632` | unsigned char | F4 | — | unverified | 0 | 0 |
| 85 | `0x3634` | 4 | `m_nPanelState` | int | F1 | — | unverified | 6 | 9 |
| 86 | `0x3638` | 4 | `m_bCoverReady` | int | F1 | — | unverified | 4 | 5 |
| 87 | `0x363c` | 4 | `m_nSceneIdx` | int | F1 | — | unverified | 6 | 7 |
| 88 | `0x3644` | 1 | `m_bFlags0` | unsigned char | F1o | — | unverified | 4 | 5 |
| 89 | `0x3645` | 1 | `m_bFlags1` | unsigned char | F1o | — | unverified | 3 | 3 |
| 90 | `0x364c` | 4 | `m_pCoverTexture` | int | F1 | — | unverified | 1 | 3 |
| 91 | `0x3650` | 152 | `m_Static_13904` | UIStatic | F4 | — | unverified | 1 | 4 |
| 92 | `0x36e8` | 4 | `m_nCoverLeft` | int | F1 | — | unverified | 3 | 3 |
| 93 | `0x36ec` | 4 | `m_nCoverTop` | int | F1 | — | unverified | 3 | 3 |
| 94 | `0x36f0` | 4 | `m_nCoverRight` | int | F1 | — | unverified | 1 | 1 |
| 95 | `0x36f4` | 4 | `m_nCoverBottom` | int | F1 | — | unverified | 4 | 4 |
| 96 | `0x36f8` | 4 | `m_fAnimRate` | int | F1 | — | unverified | 3 | 3 |
| 97 | `0x36fc` | 4 | `m_fAnimBase` | int | F1 | — | unverified | 4 | 4 |
| 98 | `0x3700` | 152 | `m_Static_14080` | UIStatic | F4 | — | unverified | 7 | 8 |
| 99 | `0x3798` | 1 | `m_unk_0x3798` | unsigned char | P1 | — | — | 11 | 11 |
| 100 | `0x3799` | 3 | `m_gap_0x3799` | unsigned char[3] | P2 | — | — | 0 | 0 |

## 3 两栏计数

| 栏 | 定义 | 条数 | 占比 |
|---|---|---|---|
| A | 仍占位且无 note | 64 | 64.0% |
| B1 | 占位形但有 note | 0 | 0.0% |
| B2 | 已具语义名（F1/F1o） | 36 | 36.0% |
| 合计 | A+B1+B2 | 100 | 100% |

按卡面严格口径（只问「有没有 note」）：**有 note = 0 条，无 note = 100 条**，无 note 的 100 条里 36 条是语义名、64 条是占位。

A 栏按形态拆：P1（`m_unk_0x` 合规留白）26 条、P2（`m_gap_0x`）1 条、F4（地址式伪名）37 条、F3/F5/F6/F7 共 0 条。

## 4 形态违规逐条：拟改方向与缺的证据

本类**没有** F3/F5/F6/F7；命中集中在 F4（地址式伪名）37 条：`m_nTodo_*(hex)` 28 条、`m_Static_*` 7 条、十进制偏移 2 条。其中本类方法体命中 0 的 **10 条**、命中 >0 的 **27 条**。按词根分三组，逐条给方向与缺口，不裁决归属。


### F4-a `m_nTodo_*` 十六进制偏移尾巴（28 条）

**拟改方向**：按用途分两类：真字段（有能力名证据）改成语义名；纯占位退回 `m_unk_0x<off>`。

**缺的证据**：每条至少一条本类方法体内的读写点（`[reg+off]`，含索引形）+ 该点的用途（计数/尺寸/开关/指针）。本组 28 条里本类方法体命中 0 的有 **10 条**，其余只有 1–2 次访问（逐条见 §2 末两列）。无访问条目只有 `source` 里的 `ida_gap_Nrefs` 记录，属落位前存量来源、不是本类用法。

**取证入口**：`ActivatePanel` `sub_52CAF0`（452140–452350）、`LayoutSlot` `sub_52CD40`（452358–452591）、`Update` `sub_44DB70`（120420–120824）、`OnMessage` `sub_44DFC0`（120839–121101）。

| 偏移 | 现名 | 类型 | 本类访问 | 全库命中 | source 摘要 |
|---|---|---|---|---|---|
| `0x015c` | `m_nTodo_15C` | int | 0 | 35 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x0160` | `m_nTodo_160` | int | 0 | 87 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x0204` | `m_nTodo_204` | int | 0 | 40 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x13e0` | `m_nTodo_13E0` | void * | 1 | 4 | binary_discovery:1refs;batch_fix:int_or_float_to_v*_LEA / [成 |
| `0x20e0` | `m_nTodo_20E0` | void * | 1 | 4 | binary_discovery:1refs;batch_fix:int_or_float_to_v*_LEA / [成 |
| `0x2b60` | `m_nTodo_2B60` | int | 3 | 5 | ida_gap_2refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2b64` | `m_nTodo_2B64` | int | 5 | 9 | ida_gap_5refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2c08` | `m_nTodo_2C08` | int | 2 | 2 | ida_gap_2refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2c0c` | `m_nTodo_2C0C` | int | 1 | 1 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2c10` | `m_nTodo_2C10` | int | 1 | 1 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2c14` | `m_nTodo_2C14` | int | 2 | 2 | ida_gap_2refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2c18` | `m_nTodo_2C18` | int | 3 | 3 | ida_gap_3refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2c1c` | `m_nTodo_2C1C` | int | 1 | 1 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2c20` | `m_nTodo_2C20` | int | 1 | 1 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2cc8` | `m_nTodo_2CC8` | int | 2 | 7 | ida_gap_2refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2ccc` | `m_nTodo_2CCC` | int | 1 | 5 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2cd0` | `m_nTodo_2CD0` | int | 1 | 2 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2cd4` | `m_nTodo_2CD4` | int | 2 | 3 | ida_gap_2refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2cd8` | `m_nTodo_2CD8` | int | 3 | 4 | ida_gap_3refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2cdc` | `m_nTodo_2CDC` | int | 1 | 2 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x2ce0` | `m_nTodo_2CE0` | int | 1 | 2 | ida_gap_1refs / [成员用法语义 2026-10-17 analyzer·UIScenePanel 批]  |
| `0x3608` | `m_nTodo_3608` | unsigned char | 0 | 0 | decomp:this->0+N access pattern / [成员用法语义 2026-10-17 analyze |
| `0x3609` | `m_nTodo_3609` | unsigned char | 0 | 0 | decomp:this->0+N access pattern / [成员用法语义 2026-10-17 analyze |
| `0x360c` | `m_nTodo_360C` | int | 0 | 1 | decomp:this->0+N access pattern / [成员用法语义 2026-10-17 analyze |
| `0x3610` | `m_nTodo_3610` | int | 0 | 0 | decomp:this->0+N access pattern / [成员用法语义 2026-10-17 analyze |
| `0x3614` | `m_nTodo_3614` | int | 0 | 5 | decomp:this->0+N access pattern / [成员用法语义 2026-10-17 analyze |
| `0x3631` | `m_nTodo_3631` | unsigned char | 0 | 0 | decomp:this->0+N access pattern / [成员用法语义 2026-10-17 analyze |
| `0x3632` | `m_nTodo_3632` | unsigned char | 0 | 0 | reverted_auto_semantic:7x_access/reverted:pseudo_semantic /  |

### F4-b `m_Static_*` 控件尾巴（7 条）

**拟改方向**：若确认是 `UIStatic` 子对象，按控件角色命名（如 `m_captionStatic`/`m_sceneNameStatic`）；否则退回留白。

**缺的证据**：控件构造点（`UIStatic::_UIStatic` 的 this 基址）+ 该控件被设文本/图的资产串或参数。目前 `source` 只写 `ctor:UIStatic::_UIStatic`，没写是第几个静态控件、也没写它显示什么。本组 7 条里本类方法体命中 0 的有 **0 条**。

**取证入口**：`sub_44BA60`（117643–117828）内 `lea ecx,[esi+2900h…3700h]` 调用点；`sub_44C120`（118166–118674）内对应 `sub_4426B0` 设图行。

| 偏移 | 现名 | 类型 | 本类访问 | 全库命中 | source 摘要 |
|---|---|---|---|---|---|
| `0x0168` | `m_Static_360` | UIStatic | 2 | 186 | ctor:UIStatic::_UIStatic |
| `0x2900` | `m_Static_10496` | UIStatic | 3 | 4 | ctor:UIStatic::_UIStatic |
| `0x2998` | `m_Static_10648` | UIStatic | 3 | 4 | ctor:UIStatic::_UIStatic |
| `0x2a30` | `m_Static_10800` | UIStatic | 3 | 4 | ctor:UIStatic::_UIStatic |
| `0x2ac8` | `m_Static_10952` | UIStatic | 4 | 6 | ctor:UIStatic::_UIStatic |
| `0x3650` | `m_Static_13904` | UIStatic | 1 | 4 | ctor:UIStatic::_UIStatic |
| `0x3700` | `m_Static_14080` | UIStatic | 7 | 8 | ctor:UIStatic::_UIStatic |

### F4-c 十进制偏移名（`m_nTodo_11116`/`m_nTodo_11308`）（2 条）

**拟改方向**：十进制地址尾巴最易误读成容量/序号，优先退回 `m_unk_0x<off>` 或按 192B 块角色命名。

**缺的证据**：192B 块内成员的真实角色（`sub_443190` 构造 → 表 `0x56AE48`）；需先确认该类身份。

**取证入口**：`#120` 报告 §5.1 与 `ev_0048`（344B/192B 元素类未注册）。

| 偏移 | 现名 | 类型 | 本类访问 | 全库命中 | source 摘要 |
|---|---|---|---|---|---|
| `0x2b6c` | `m_nTodo_11116` | UIWnd | 3 | 4 | ctor:UIWnd::sub_4431D0/443190 / [批4 诚实化 2026-10-16] A偏移形：m_W |
| `0x2c2c` | `m_nTodo_11308` | UIWnd | 3 | 4 | ctor:UIWnd::sub_4431D0/443190 / [批4 诚实化 2026-10-16] A偏移形：m_W |

## 4.1 名字与行为/类型不符（只报，不改名）

| 偏移 | 现名 | 注解类型 | 卡片/上游证据 | 不符点 | 建议方向 |
|---|---|---|---|---|---|
| `0x2cec`…`0x3494` | `m_SceneA`…`m_SceneF` | UIScene（344B） | `#118` §1：这六段是 **392B** 元素（`??_L(+0x158,0x10,3)` + 覆写表 `0x56B018`），`CreateSettingsUI` 对它们设 `btn_xindegushi/btn_qianchenyimeng/btn_zhizuoqun/btn_likaiyouxi/btn_babitongyou/btn_jiudehuiyi` 与 id `0xA1–0xA6` | 名说「场景」，实测是六个菜单按钮；类型写 344B 但步长 392B | 交命名卡：`m_aMenuButton[6]` 或 `m_aMainMenuItem[6]`，类型待 344B 元素类注册后落到该类 |
| `0x200` | `m_pSubPanel` | float（A 级） | `#118`：`??_L(0x200,0xD0,0x16)` 22×208B 元素数组起点 | 名字是「子面板指针」、类型是 float，实测是数组首元素 | 降级为数组或退回留白；A 级需重新标注（`m_aPanelGridA[22]` 之类由元素类定名后决定） |
| `0x158` | `m_SlotData` | int | `source` 记 `A:15refs_4xLEA_array` | 名说「槽数据」但 15 次引用里 4 次是 LEA 数组基址 | 需先定数组元素类型与个数；否则退回留白 |
| `0x3618` | `m_nObjStore` | int | `source` 记 `decomp_ptr_storage_and_byte_` | 名说 Store、类型是 int（存指针还是计数未定） | 按读写形（`mov [x],eax` 存指针 / `inc` 计数）二选一 |
| `0x3638` | `m_bCoverReady` | int | 名为 bool、类型 int | 类型与名不符 | 按 `mov byte/word/dword ptr` 实测宽度修类型 |

## 5 同族偏移整组扫描

### 5.1 392B 菜单按钮族（6 组）

| 起点 | 现名 | 跨度 | 元素内 48B 尾（`+0x158`） |
|---|---|---|---|
| `0x2cec` | `m_SceneA` | 344 | `0x2e44`（m_unk_0x2e44） |
| `0x2e74` | `m_SceneB` | 344 | `0x2fcc`（m_unk_0x2fcc） |
| `0x2ffc` | `m_SceneC` | 344 | `0x3154`（m_unk_0x3154） |
| `0x3184` | `m_SceneD` | 344 | `0x32dc`（m_unk_0x32dc） |
| `0x330c` | `m_SceneE` | 344 | `0x3464`（m_unk_0x3464） |
| `0x3494` | `m_SceneF` | 344 | `0x35ec`（m_unk_0x35ec） |

六个元素起点步长 [392] ⇒ 元素 392B；这与 `#118` 的 `??_L(+0x158,0x10,3)` 一致（344+3×16=392）。

### 5.2 `m_pPanelSlot0…8` 九条（`int`，每条后跟一段 `m_unk_0x` 大块）

| 偏移 | 现名 | 紧随的留白块 | 留白块长度 |
|---|---|---|---|
| `0x0978` | `m_pPanelSlot0` | `m_unk_0x97c` | 148 |
| `0x0a10` | `m_pPanelSlot1` | `m_unk_0xa14` | 148 |
| `0x0aa8` | `m_pPanelSlot2` | `m_unk_0xaac` | 148 |
| `0x0b40` | `m_pPanelSlot3` | `m_unk_0xb44` | 148 |
| `0x0bd8` | `m_pPanelSlot4` | `m_unk_0xbdc` | 240 |
| `0x0ccc` | `m_pPanelSlot5` | `m_unk_0xcd0` | 148 |
| `0x0d64` | `m_pPanelSlot6` | `m_unk_0xd68` | 148 |
| `0x0dfc` | `m_pPanelSlot7` | `m_unk_0xe00` | 240 |
| `0x0ef0` | `m_pPanelSlot8` | `m_unk_0xef4` | 1260 |

九条 + 九块留白恰好铺满 0x200–0x13E0 的 22×208B 元素区（`#118` 的 `m_aPanelGridA[22]` 判读）：
槽名若指「第 i 个元素里的面板指针」，应随元素数组一起改成 `m_aPanelGridA[i].pPanel` 形；否则退回留白。**结论：待元素类注册后统一改，不在本卡裁决。**

### 5.3 其余成组

| 族 | 条数 | 说明 |
|---|---|---|
| `m_unk_0x*` 留白 | 26 | 合规留白形；分三种来源：元素构造区（`0x200`/`0x13E0`/`0x20E0` 数组内）、192B 块内、尾部对齐 |
| `m_gap_0x*` | 1 | `0x3799` 3B 尾部对齐（`#117` 六列行 31） |
| 16B 矩形（`0x48–0x57`） | 4 | `m_unk_0x48`/`m_unk_0x4c`/`m_nWndWidth`/`m_nWndHeight`：ctor 写 `(0,0,800,600)`，前两条是坐标分量，与 `#121` 的 `CCBRoleState 0x4C` 同型问题 |
| `m_bFlags0/1`、`m_bPanelFlagA` | 3 | 单字节标志，名字区分度低（A/0/1），建议按位义命名 |

## 6 与 `#127`、`#120` 的关系

- `#127` 枚举面是 `data/annotations/structs/*.json` 的 `methods` 键里 **0x480000–0x48FFFF**（该报告 §0 记 85 条）；本类 `methods` 实测 16 条，地址前缀现算 `0x43xx`、`0x44xx`、`0x46xx`、`0x52xx`，**落进该段的有 0 条** ⇒ `#127` 的错名结论不涉及本类成员，无需标「待 #127 定谳」。
- 但 `#120` §5.1 已登记：本类 `methods` 里 `Render sub_43AD40`、`Update sub_43B1E0`、`CreateLabelWidget sub_43B570`、`ProcessMessage sub_43B900`、`~UIScenePanel sub_43B4D0`（以及 `sub_43BE00`）实属 0x2CEC 起 344B/392B 元素类，表 `0x56B018` 而非本类 `0x56AFFC`；`ev_0048`（A/open）。本卡沿用该结论，不重复裁决。
- `#120` 复盘第 2 条提到「命名 checklist 要分本卡新增与存量债」：本卡按此把 100 条全列，落位新增的 26 条 `m_unk_0x` 全部落在 P1（合规留白），37 条 F4 都是落位前存量。

## 7 断言

| # | 断言 | 结果 |
|---|---|---|
| 1 | 成员行数 = json 成员数 = 100（实测 100） | PASS |
| 2 | A+B1+B2 = 100（64+0+36） | PASS |
| 3 | 每条名字以 m_ 开头 | PASS |
| 4 | 全类 note 命中 0（实测 0） | PASS |
| 5 | m_SceneA–F 六条（实测 6） | PASS |
| 6 | m_pPanelSlot0–8 九条（实测 9） | PASS |
| 7 | F4 = nTodo+Static 两条族之和 | PASS |
| 8 | binary_size = 14,236（#120 落位后） | PASS |
| 9 | 末员止于 binary_size（0x379c） | PASS |
| 10 | 逐条回读 json 键命中 | PASS |
| 11 | m_pPanelSlot 族（9 条）末员 0xef4 之后的 m_unk_0xef4 止于 0x13E0（实测 0x13e0） | PASS |
| 12 | 方法地址前缀现算 = 0x43xx/0x44xx/0x46xx/0x52xx（16 条方法） | PASS |

## 8 边界与只读自证

```
git status --porcelain pal3/src asm/pal3        # 空
git status --porcelain docs/ui-inventory        # 仅 ?? 未跟踪
python3 docs/ui-inventory/2026-11-27-r8-t2-name-admission-gen.py
```

未做：不改任何 annotation（含本类 37 条存量 F4）；不裁决元素类归属与 vtable；不评价布局与尺寸（尺寸只作为「末员止于 14,236」的边界断言）。

