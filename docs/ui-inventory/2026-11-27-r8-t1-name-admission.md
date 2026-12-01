# R8-T1 落位后命名准入抽检：CCBRoleState（#121，只读）

对象与范围取自 `#116`（`tsk_01M8DRWREZT0XWDW7777HK`）Thread seq2 的落位说明原话：「落位对象＝**`CCBRoleState`**」「`binary_size` 22,224→**20,568**」「删偏移≥0x5058 的 23 员」⇒ 本卡对象＝`data/annotations/structs/CCBRoleState.json`（当前 69 员）。

本卡只做**命名形态准入**：逐条判形态、分两栏计数、给改方向与缺什么证据；**不裁决归属、不改注解、不起名定谳**。


## §0 口径与判据

| 口径 | 定义 |
|---|---|
| 成员总体 | 注解 `known_members` 全部键（当前 69 条），偏移升序 |
| 形态码 | F1 语义名 / F2 `m_unk_0x…` 留白（#97 R-C 认可形态）/ F3 数字后缀 / F4 地址式伪名 / F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_` |
| 「note」 | 成员条目里出现 `name_note`、`note`、`_rename_evidence`、`repro_pointer`、`audit` 任一字段即计「有 note」；strict `name_note` 单独计数 |
| 证据等级 | 直接取注解 `evidence_level`，不升级 |
| 访问计数 | 只扫本类 9 个 UI 方法体（`sub_456AB0`@134615–134667、`sub_456B60`@134676–134693、`sub_456B80`@134702–134746、`sub_456C20`@134754–134920、`sub_456E20`@134928–135012、`sub_456EE0`@135020–135042、`sub_457020`@135177–135207、`sub_457070`@135215–135393、`sub_524970`@440769–440772），按 `[reg+offh]` 计命中，逐行现算 |
| 数字后缀 | 取标识符本体（`^(m_[A-Za-z0-9_]+)`）再判末位是否数字；数组维度 `[26]/[18]` 不算后缀（与 #107 同口径） |

## §1 对象与输入

| 项 | 值 |
|---|---|
| 文件 | `data/annotations/structs/CCBRoleState.json` |
| sha256[:16] / mtime | `4c5600b6f76bb2dc` / 2026-11-27 13:52 |
| binary_size | 20568（0x5058） |
| base_size / bases | 72 / [{"name": "UIListBox", "offset": 0}] |
| 成员 / 方法 | 69 / 204 |
| vtable | 0x0056b364 |
| 构造链（ctor `sub_456AB0` 134615–134667） | 72B 基类 + 152B@0x168 + `??_L(0x200,0x178,0x34)`@134646 + 344B@0x4E60 + 152B@0x4FB8 = 20568 |
| 三处结构基准 | 元素数组 0x200–0x4E60（52×0x178）；`_sprintf` 缓冲 0x68–0x168（`lea [esi+68h]`@134815 + `_sprintf`@134819、@135283）；矩形四连 0x48–0x57（`call sub_43DD60`@134788） |

## §2 全部 69 员逐条

| # | 偏移 | 现名 | 类型 | 形态 | note 字段 | 等级 | UI 方法命中 | 所在层 | 台账 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x0048` | `m_unk_0x48` | `int` | F2 m_unk 留白 | — | B | 2 | 头区(<0x200) | — |
| 2 | `0x004C` | `m_nState_04C` | `int` | F4 地址式伪名 | — | unverified | 1 | 头区(<0x200) | — |
| 3 | `0x0050` | `m_unk_0x50` | `int` | F2 m_unk 留白 | — | B | 1 | 头区(<0x200) | — |
| 4 | `0x0054` | `m_unk_0x54` | `int` | F2 m_unk 留白 | — | B | 1 | 头区(<0x200) | — |
| 5 | `0x0060` | `m_nState_060` | `int` | F4 地址式伪名 | — | unverified | 0 | 头区(<0x200) | — |
| 6 | `0x0064` | `m_nCombatResult` | `int` | F1 语义名 | _rename_evidence | unverified | 0 | 头区(<0x200) | — |
| 7 | `0x0084` | `m_nState` | `int[4]` | F1 语义名 | repro_pointer | unverified | 0 | 头区(<0x200) | — |
| 8 | `0x0094` | `m_nTargetRoleIdx` | `int` | F1 语义名 | _rename_evidence | unverified | 0 | 头区(<0x200) | — |
| 9 | `0x009C` | `m_nSelectedAction` | `int` | F1 语义名 | _rename_evidence | unverified | 0 | 头区(<0x200) | — |
| 10 | `0x00A0` | `m_nSelectedTarget` | `int` | F1 语义名 | _rename_evidence | unverified | 0 | 头区(<0x200) | — |
| 11 | `0x00A4` | `m_nSelectedItem` | `int` | F1 语义名 | _rename_evidence | unverified | 0 | 头区(<0x200) | — |
| 12 | `0x00A8` | `m_nState2` | `int[26]` | F3 数字后缀 | repro_pointer | unverified | 0 | 头区(<0x200) | 在册 |
| 13 | `0x0118` | `m_nDamageThisRound` | `int` | F1 语义名 | _rename_evidence | unverified | 0 | 头区(<0x200) | — |
| 14 | `0x0120` | `m_nState3` | `int[18]` | F3 数字后缀 | — | unverified | 0 | 头区(<0x200) | 在册 |
| 15 | `0x0168` | `m_unk_0x168` | `UIFrameContainer` | F2 m_unk 留白 | — | A- | 6 | 头区(<0x200) | — |
| 16 | `0x0200` | `m_fLastDialogTime` | `float` | F1 语义名 | — | unverified | 4 | 元素数组(0x200–0x4E60) | — |
| 17 | `0x0204` | `m_bCombatDialog` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 18 | `0x0208` | `m_pCBSystem` | `CCBSystem *` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 19 | `0x020C` | `m_pStage` | `CCBStage *` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 20 | `0x0210` | `m_pUI` | `CCBUI *` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 21 | `0x0214` | `m_pUtil` | `CUtil *` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 22 | `0x0218` | `m_bWeSneakAttackEnemy` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 23 | `0x0219` | `m_bEnemySneakAttackUs` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 24 | `0x021C` | `m_nMaxRound` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 25 | `0x0220` | `m_nBossRound` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 26 | `0x0224` | `m_bMustFail` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 27 | `0x0225` | `m_bFleeAlwaysSuccess` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 28 | `0x0226` | `m_bCreatedNewRole` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 29 | `0x0228` | `m_Role` | `tagRoleState[11]` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 30 | `0x1DFC` | `m_byteFlags` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 31 | `0x2870` | `m_nTodo_2870` | `unsigned char` | F4 地址式伪名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 32 | `0x287C` | `m_BufferData` | `char[1628]` | F1 语义名 | note | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 33 | `0x2ED8` | `m_RoleXor` | `tagRoleState[11]` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 34 | `0x48B8` | `m_SlotUIWnd` | `UIWnd` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 35 | `0x490C` | `m_fLerpCurX` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 36 | `0x4910` | `m_fLerpCurY` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 37 | `0x4914` | `m_nLerpTargetX` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 38 | `0x4918` | `m_nLerpTargetY` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 39 | `0x491C` | `m_nLerpDestX` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 40 | `0x4920` | `m_nLerpDestY` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 41 | `0x492C` | `m_nLerpDir` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 42 | `0x4939` | `m_bLerpDone` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 43 | `0x493C` | `m_fLerpSpeed` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 44 | `0x495C` | `m_fSpringPosX` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 45 | `0x4960` | `m_fSpringPosY` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 46 | `0x4964` | `m_fSpringTargX` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 47 | `0x4968` | `m_fSpringTargY` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 48 | `0x496C` | `m_fSpringPrevX` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 49 | `0x4970` | `m_fSpringPrevY` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 50 | `0x4974` | `m_nSpringTargetX` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 51 | `0x4978` | `m_nSpringTargetY` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 52 | `0x497C` | `m_nSpringDir` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 53 | `0x4980` | `m_fSpringAccelX` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 54 | `0x4984` | `m_fSpringAccelY` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 55 | `0x4988` | `m_bSpringDoneX` | `unsigned char` | F1 语义名 | audit | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 56 | `0x4989` | `m_bSpringDoneY` | `unsigned char` | F1 语义名 | audit | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 57 | `0x498C` | `m_fSpringSpeed` | `float` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 58 | `0x4A70` | `m_SlotWidgets` | `UIWnd` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 59 | `0x4CD0` | `m_SlotRects` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 60 | `0x4D74` | `m_SlotRightEdge` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 61 | `0x4DB8` | `m_nSlotStartY` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 62 | `0x4DBC` | `m_nSlotSpacing` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 63 | `0x4DC0` | `m_nSlotHeight` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 64 | `0x4DC4` | `m_nSlotWidth` | `int` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 65 | `0x4DC8` | `m_bySlotVisible` | `unsigned char` | F1 语义名 | — | unverified | 0 | 元素数组(0x200–0x4E60) | — |
| 66 | `0x4E60` | `m_unk_0x4E60` | `unsigned char[344]` | F2 m_unk 留白 | — | A- | 6 | 尾区(≥0x4E60) | — |
| 67 | `0x4FB8` | `m_unk_0x4FB8` | `UIFrameContainer` | F2 m_unk 留白 | — | A- | 7 | 尾区(≥0x4E60) | — |
| 68 | `0x5050` | `m_bVideoPlayed` | `unsigned char` | F1 语义名 | — | unverified | 4 | 尾区(≥0x4E60) | — |
| 69 | `0x5054` | `m_nVideoState` | `int` | F1 语义名 | — | unverified | 3 | 尾区(≥0x4E60) | — |

形态分布：F1 语义名=58、F2 m_unk 留白=6、F3 数字后缀=2、F4 地址式伪名=3（合计 69，断言）。

## §3 两栏计数

| 栏 | 定义 | 条数 |
|---|---|---|
| A 仍占位无 note | 形态属 F2–F7 且无任一 note 字段 | **10** |
| B 有 note 的过渡态 / 已具语义名 | 其余全部（含 B1–B3 细分） | **59** |
| 合计 | 断言 A+B = 成员数 | **69 = 69** |

B 栏细分（避免把语义名混进「过渡态」）：

| 细分 | 定义 | 条数 |
|---|---|---|
| B1 占位/伪名 + 有 note | 属 F2–F7 且有 note 字段 | 1 |
| B2 语义名 + 有 note | F1 且有 note 字段 | 10 |
| B3 语义名 + 无 note | F1 且无 note 字段 | 48 |

strict `name_note` 字段命中：**0 / 69**（本类成员条目历来用 `note`/`_rename_evidence`/`repro_pointer`/`audit` 记事，没有一个用 `name_note`）⇒ 「有 note 的过渡态」在本类实际只 1 条（B1），其余靠语义名或未处置。

A 栏明细（10 条）：

| 偏移 | 现名 | 形态 | 等级 | 备注 |
|---|---|---|---|---|
| `0x0048` | `m_unk_0x48` | F2 m_unk 留白 | B | #115 §4 行2 / #76 §1.2：ctor asm:134655 写 [48h]=0；与既有 0x4C m_nState_04C 并列而非成组，故按单 int 落位（清单 int[4] 需拆开） |
| `0x004C` | `m_nState_04C` | F4 地址式伪名 | unverified | ida_gap_1refs |
| `0x0050` | `m_unk_0x50` | F2 m_unk 留白 | B | #115 §4 行2 / #76 §1.2：ctor asm:134658 写 [50h]=320h(800) |
| `0x0054` | `m_unk_0x54` | F2 m_unk 留白 | B | #115 §4 行2 / #76 §1.2：ctor asm:134659 写 [54h]=258h(600) |
| `0x0060` | `m_nState_060` | F4 地址式伪名 | unverified | ida_gap_1refs |
| `0x0120` | `m_nState3` | F3 数字后缀 | unverified | [伪语义批 3 折叠 2026-10-16] 簇4 288..356 ×13 纯 int（步距 4/8/16 连跑） → int[18]@288（13 散名 → 1 声明）。证据等级：数组语义=命名来历推断（m_nState_ 偏移编码族同前缀+纯 int 连跑）+布局等价（常量下标折叠）；**无索引访问证据**（批 1/2 全图 disp 谱制式）。名=族基名+组序（去地址后缀伪语义形 ✓ 禁伪语义命名条款）；组语义仅布局连续性推断。 / [T56 修正] 名 m_nState2→m_nState3（与拆分件 @168 撞名消歧；组序=偏移序 132/168/288） |
| `0x0168` | `m_unk_0x168` | F2 m_unk 留白 | A- | #116 按 #115 §2/§4 行18：ctor asm:134636 lea ecx,[esi+168h] → 134638 call sub_4422E0(UIFrameContainer ctor，152B)，下一构造 0x200；旧名 m_nTodo_168 作废（#115 §2 表） |
| `0x2870` | `m_nTodo_2870` | F4 地址式伪名 | unverified | A:LOBYTE_access / [批4 诚实化 2026-10-16] A偏移形：m_bFlag2870⇒m_nTodo_2870（地址后缀伪语义→诚实标记，后缀保留；零表达式/零布局改动） |
| `0x4E60` | `m_unk_0x4E60` | F2 m_unk 留白 | A- | #116 按 #115 §4 行20：ctor asm:134647/134649 lea ecx,[esi+4E60h] → call sub_43A770（表 0x56AC70，未登记类），0x4E60+0x158=0x4FB8；按 #63 C7 / EquipUI:243 / LineupUI:91 既有口径不造类、留白 344B；旧名 m_pScene(UIScene*) 作废（#115 §2） |
| `0x4FB8` | `m_unk_0x4FB8` | F2 m_unk 留白 | A- | #116 按 #115 §4 行21：ctor asm:134650/134652 lea ecx,[esi+4FB8h] → call sub_4422E0(UIFrameContainer，152B)，+0x98=0x5050；旧名 m_Static_20408 作废 |

## §4 违规与待处置项（逐条：改什么方向 / 缺哪类证据）

形态违规 5 条（F1 之外的 F3/F4；本类无 F5/F6）：

| 偏移 | 现名 | 违规 | 等级 | 改的方向 | 缺什么证据才改得动 |
|---|---|---|---|---|---|
| `0x004C` | `m_nState_04C` | F4 地址式伪名 | unverified | 与 0x48/0x50/0x54 合并为窗口矩形（候选 `m_rcWindow : tagRECT`）；若不愿合并，退回 `m_unk_0x4C` | `sub_43DD60` 的类归属与槽位语义（4-dword 矩形操作）；合并属落位动作，需落位卡 |
| `0x0060` | `m_nState_060` | F4 地址式伪名 | unverified | 退回 `m_unk_0x60`（现名无界面依据） | 0x58–0x67 这 16B 的读写点：全库扫以本类为 this 的 `+58h/+5Ch/+60h/+64h` 访问（本类 9 个 UI 方法 0 命中） |
| `0x00A8` | `m_nState2` | F3 数字后缀 | unverified | 按缓冲视角退回 `m_unk_0xA8`；或保留但需在 `name_note` 写明序数由来 | 与 0x68–0x168 sprintf 缓冲的关系（`_sprintf` 134819 / 135283 写入点）；拆出成员属落位动作 |
| `0x0120` | `m_nState3` | F3 数字后缀 | unverified | 按缓冲视角退回 `m_unk_0x120`；台账在册（registry 0x120）不等于已定名 | 同 0xA8：确认它是缓冲残片后由落位卡合并 |
| `0x2870` | `m_nTodo_2870` | F4 地址式伪名 | unverified | 保留 `m_unk_0x2870`（`_todo_` 与地址后缀双违规，但无证据不能起名） | 该字节的唯一访问点及其容器语义（是否属 0x228 `tagRoleState[11]` 数据层内部） |

「语义明显不对」单列（不计形态违规，按卡面第 4 条只给方向+缺证据）：

| 组 | 偏移 | 现名举例 | 依据（为何说不对） | 改的方向 | 缺什么证据 |
|---|---|---|---|---|---|
| 战斗视图族 | 0x200–0x228 等 50 条 | `m_pCBSystem`/`m_pStage`/`m_nMaxRound`/`m_bWeSneakAttackEnemy` | 本类界面用途是主菜单「QCYM」影片/章节选择（#114 §3 判定、本类 Init `sub_456C20` 载 `UI\Menu\QCYM\background.tga`@134799 等）；这些名字来自战斗 PDB 视图，且全部落在元素数组区内、本类 9 个 UI 方法 0 命中 | 不在此改名；若保留必须在 `name_note` 标明「战斗视图旧名，本类界面用途为主菜单 QCYM 影片选择」 | 这些偏移落在 0x200–0x4E60 的 52×376B 元素数组区内，是否应改为元素成员由落位卡定 |

## §5 同族扫描（成组同型偏移全组一起看）

### 344B 未登记类族（表 0x56AC70） —— 1 条

| 偏移 | 现名 | 形态 | 等级 | 命中 |
|---|---|---|---|---|
| `0x4E60` | `m_unk_0x4E60` | F2 m_unk 留白 | A- | 6 |

### 152B 容器族（UIFrameContainer） —— 2 条

| 偏移 | 现名 | 形态 | 等级 | 命中 |
|---|---|---|---|---|
| `0x0168` | `m_unk_0x168` | F2 m_unk 留白 | A- | 6 |
| `0x4FB8` | `m_unk_0x4FB8` | F2 m_unk 留白 | A- | 7 |

### int 四连（窗口矩形 0x48–0x57） —— 4 条

| 偏移 | 现名 | 形态 | 等级 | 命中 |
|---|---|---|---|---|
| `0x0048` | `m_unk_0x48` | F2 m_unk 留白 | B | 2 |
| `0x004C` | `m_nState_04C` | F4 地址式伪名 | unverified | 1 |
| `0x0050` | `m_unk_0x50` | F2 m_unk 留白 | B | 1 |
| `0x0054` | `m_unk_0x54` | F2 m_unk 留白 | B | 1 |

### 数字后缀族（m_nState*） —— 3 条

| 偏移 | 现名 | 形态 | 等级 | 命中 |
|---|---|---|---|---|
| `0x00A8` | `m_nState2` | F3 数字后缀 | unverified | 0 |
| `0x0120` | `m_nState3` | F3 数字后缀 | unverified | 0 |
| `0x0084` | `m_nState` | F1 语义名 | unverified | 0 |

### sprintf 缓冲内成员（0x68–0x168） —— 8 条

| 偏移 | 现名 | 形态 | 等级 | 命中 |
|---|---|---|---|---|
| `0x0084` | `m_nState` | F1 语义名 | unverified | 0 |
| `0x0094` | `m_nTargetRoleIdx` | F1 语义名 | unverified | 0 |
| `0x009C` | `m_nSelectedAction` | F1 语义名 | unverified | 0 |
| `0x00A0` | `m_nSelectedTarget` | F1 语义名 | unverified | 0 |
| `0x00A4` | `m_nSelectedItem` | F1 语义名 | unverified | 0 |
| `0x00A8` | `m_nState2` | F3 数字后缀 | unverified | 0 |
| `0x0118` | `m_nDamageThisRound` | F1 语义名 | unverified | 0 |
| `0x0120` | `m_nState3` | F3 数字后缀 | unverified | 0 |

### 元素数组内成员（0x200–0x4E60） —— 50 条

| 偏移 | 现名 | 形态 | 等级 | 命中 |
|---|---|---|---|---|
| `0x0200` | `m_fLastDialogTime` | F1 语义名 | unverified | 4 |
| `0x0204` | `m_bCombatDialog` | F1 语义名 | unverified | 0 |
| `0x0208` | `m_pCBSystem` | F1 语义名 | unverified | 0 |
| `0x020C` | `m_pStage` | F1 语义名 | unverified | 0 |
| `0x0210` | `m_pUI` | F1 语义名 | unverified | 0 |
| `0x0214` | `m_pUtil` | F1 语义名 | unverified | 0 |
| `0x0218` | `m_bWeSneakAttackEnemy` | F1 语义名 | unverified | 0 |
| `0x0219` | `m_bEnemySneakAttackUs` | F1 语义名 | unverified | 0 |
| `0x021C` | `m_nMaxRound` | F1 语义名 | unverified | 0 |
| `0x0220` | `m_nBossRound` | F1 语义名 | unverified | 0 |
| `0x0224` | `m_bMustFail` | F1 语义名 | unverified | 0 |
| `0x0225` | `m_bFleeAlwaysSuccess` | F1 语义名 | unverified | 0 |
| `0x0226` | `m_bCreatedNewRole` | F1 语义名 | unverified | 0 |
| `0x0228` | `m_Role` | F1 语义名 | unverified | 0 |
| `0x1DFC` | `m_byteFlags` | F1 语义名 | unverified | 0 |
| `0x2870` | `m_nTodo_2870` | F4 地址式伪名 | unverified | 0 |
| `0x287C` | `m_BufferData` | F1 语义名 | unverified | 0 |
| `0x2ED8` | `m_RoleXor` | F1 语义名 | unverified | 0 |
| `0x48B8` | `m_SlotUIWnd` | F1 语义名 | unverified | 0 |
| `0x490C` | `m_fLerpCurX` | F1 语义名 | unverified | 0 |
| `0x4910` | `m_fLerpCurY` | F1 语义名 | unverified | 0 |
| `0x4914` | `m_nLerpTargetX` | F1 语义名 | unverified | 0 |
| `0x4918` | `m_nLerpTargetY` | F1 语义名 | unverified | 0 |
| `0x491C` | `m_nLerpDestX` | F1 语义名 | unverified | 0 |
| `0x4920` | `m_nLerpDestY` | F1 语义名 | unverified | 0 |
| `0x492C` | `m_nLerpDir` | F1 语义名 | unverified | 0 |
| `0x4939` | `m_bLerpDone` | F1 语义名 | unverified | 0 |
| `0x493C` | `m_fLerpSpeed` | F1 语义名 | unverified | 0 |
| `0x495C` | `m_fSpringPosX` | F1 语义名 | unverified | 0 |
| `0x4960` | `m_fSpringPosY` | F1 语义名 | unverified | 0 |
| `0x4964` | `m_fSpringTargX` | F1 语义名 | unverified | 0 |
| `0x4968` | `m_fSpringTargY` | F1 语义名 | unverified | 0 |
| `0x496C` | `m_fSpringPrevX` | F1 语义名 | unverified | 0 |
| `0x4970` | `m_fSpringPrevY` | F1 语义名 | unverified | 0 |
| `0x4974` | `m_nSpringTargetX` | F1 语义名 | unverified | 0 |
| `0x4978` | `m_nSpringTargetY` | F1 语义名 | unverified | 0 |
| `0x497C` | `m_nSpringDir` | F1 语义名 | unverified | 0 |
| `0x4980` | `m_fSpringAccelX` | F1 语义名 | unverified | 0 |
| `0x4984` | `m_fSpringAccelY` | F1 语义名 | unverified | 0 |
| `0x4988` | `m_bSpringDoneX` | F1 语义名 | unverified | 0 |
| `0x4989` | `m_bSpringDoneY` | F1 语义名 | unverified | 0 |
| `0x498C` | `m_fSpringSpeed` | F1 语义名 | unverified | 0 |
| `0x4A70` | `m_SlotWidgets` | F1 语义名 | unverified | 0 |
| `0x4CD0` | `m_SlotRects` | F1 语义名 | unverified | 0 |
| `0x4D74` | `m_SlotRightEdge` | F1 语义名 | unverified | 0 |
| `0x4DB8` | `m_nSlotStartY` | F1 语义名 | unverified | 0 |
| `0x4DBC` | `m_nSlotSpacing` | F1 语义名 | unverified | 0 |
| `0x4DC0` | `m_nSlotHeight` | F1 语义名 | unverified | 0 |
| `0x4DC4` | `m_nSlotWidth` | F1 语义名 | unverified | 0 |
| `0x4DC8` | `m_bySlotVisible` | F1 语义名 | unverified | 0 |

### Slot 词根族 —— 9 条

| 偏移 | 现名 | 形态 | 等级 | 命中 |
|---|---|---|---|---|
| `0x48B8` | `m_SlotUIWnd` | F1 语义名 | unverified | 0 |
| `0x4A70` | `m_SlotWidgets` | F1 语义名 | unverified | 0 |
| `0x4CD0` | `m_SlotRects` | F1 语义名 | unverified | 0 |
| `0x4D74` | `m_SlotRightEdge` | F1 语义名 | unverified | 0 |
| `0x4DB8` | `m_nSlotStartY` | F1 语义名 | unverified | 0 |
| `0x4DBC` | `m_nSlotSpacing` | F1 语义名 | unverified | 0 |
| `0x4DC0` | `m_nSlotHeight` | F1 语义名 | unverified | 0 |
| `0x4DC4` | `m_nSlotWidth` | F1 语义名 | unverified | 0 |
| `0x4DC8` | `m_bySlotVisible` | F1 语义名 | unverified | 0 |

### 同族结论

- **0x68–0x168 是 sprintf 缓冲（8 条成员落在里面：`0x0084 m_nState`、`0x0094 m_nTargetRoleIdx`、`0x009C m_nSelectedAction`、`0x00A0 m_nSelectedTarget`、`0x00A4 m_nSelectedItem`、`0x00A8 m_nState2`、`0x0118 m_nDamageThisRound`、`0x0120 m_nState3`）**：`lea eax,[esi+68h]`@134815 后接 `_sprintf`@134819（逐格名），OnMessage 里 `_sprintf`@135283（`Movie\%s.bik`）。缓冲尾 0x168 正好是 0x168 容器的起点 ⇒ 这 8 条都是缓冲区的旧视图碎片（含唯一的数字后缀族与 4 条选中/伤害旧名），不是独立字段。

- **0x200–0x4E60 是 52×376B 元素数组（50 条成员落在里面）**：`??_L(eax=esi+0x200, 0x178, 0x34)`@134646（元素 ctor `sub_43B3E0`，表 `0x56AC90`）。这些成员偏移全部是「元素内偏移」，与元素数组并存即两套解释；本类 UI 方法只碰数组基址 0x200，不碰元素内偏移 ⇒ 名字无本类访问支撑。

- **0x48–0x57 是窗口矩形四连**：ctor 写 `[4C]=0`@134655、`[48]=0`@134656、`[50]=0x320`@134658、`[54]=0x258`@134659；Init 从 `[esi+48h]` 拷 4 个 dword 入栈后 `call sub_43DD60`@134788，并把同一矩形 `push ebx`@134794 交给 0x168 容器（`[edx+10h]`）⇒ (left,top,right,bottom)=(0,0,800,600)。其中 `0x4C` 被命名为 `m_nState_04C`，与矩形第二分量冲突。

- 344B 族在本类只有 1 例（`m_unk_0x4E60`），跨类 5 例属 #97 K1；152B 族 2 例（`0x168`/`0x4FB8`）都留白，其中 `0x4FB8` 已有类型（UIFrameContainer）与消息 1001/1002/1003 的用途，可作正名候选输入。

## §6 与 #116 落位的关系

`#116` 的落位只动了三件事：尺寸（三证）、删对象外 23 员、4 处类型；名字层面没有引入新伪名——本卡 5 条形态违规的名字全部能在 `source` 里追到落位前的来历（`ida_gap_1refs`、批3 折叠、批4 诚实化），断言在 §7。

但「没引入」不等于「过准入」：69 员里 50 条落在 0x200–0x4E60 元素数组区、8 条落在 0x68–0x168 缓冲内，这些名字在本类 9 个 UI 方法里 0 命中；59 条成员 UI 方法命中为 0。⇒ 落位卡完成不等于命名过准入，需要正名/落位卡接手。#116 复盘自己也登记了「0x4C/0x60/0x2870 三个旧名到收尾才摊开」。

## §7 断言（脚本每次重算）

| # | 断言 | 结果 |
|---|---|---|
| 1 | 成员总数 = 69 | ✅ 脚本现算 |
| 2 | A+B = 成员数（69 = 10 + 59） | ✅ 脚本现算 |
| 3 | B1+B2+B3 = B（1+10+48=59） | ✅ 脚本现算 |
| 4 | 形态分布合计 = 成员数（69） | ✅ 脚本现算 |
| 5 | 元素数组 0x200–0x4E60；元素 52×0x178 | ✅ 脚本现算 |
| 6 | sprintf 缓冲 0x68–0x168，两处调用 @134819/@135283 | ✅ 脚本现算 |
| 7 | 矩形四连 4 条，`sub_43DD60`@134788 | ✅ 脚本现算 |
| 8 | 台账在册 2 条（0xa8/0x120） | ✅ 脚本现算 |
| 9 | 形态违规 5 条（F3×2、F4×3） | ✅ 脚本现算 |
| 10 | UI 方法命中为 0 的成员 59 条 | ✅ 脚本现算 |
| 11 | strict name_note 命中 0 条 | ✅ 脚本现算 |
| 12 | 5 条形态违规名的 source 均可追到落位前来历 | ✅ 脚本现算 |

## §8 边界与只读自证

- 本卡只写 `docs/ui-inventory/`：`git status --porcelain pal3/src asm/pal3` 为空；`data/annotations/structs/CCBRoleState.json` 相对 HEAD 是 `M`，属 **#116 落位未提交** 的改动（HEAD `binary_size` 22,224 / 89 员 → 工作树 20568 / 69 员，工作树 sha256[:16] `4c5600b6f76bb2dc` 与本卡扫描时一致），本卡未写该文件。

- 不裁决归属、不改注解、不起名定谳；「改的方向」是候选或「保留留白」，落地需另开正名/落位卡。

- 行号绑定扫描时版本（sha256[:16] `4c5600b6f76bb2dc` / mtime 2026-11-27 13:52）；若被并发改动需重跑。

## §9 复现

```bash
python3 docs/ui-inventory/2026-11-27-r8-t1-name-admission-gen.py
```

