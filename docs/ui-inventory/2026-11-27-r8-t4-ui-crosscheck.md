# MainEquipUI 落位后界面侧三方对照 + 命名准入抽检（R8-T4）

- 卡号：`tsk_01M8E8GTRKXD7VHVJEEGBV`（#142）；对象＝`MainEquipUI`（#113 排序第四位）
- 只读：不改 annotation、不跑管线；写面 `docs/ui-inventory/`。三源快照：

| 源 | 文件 | sha256[:16] | mtime | 用途 |
|---|---|---|---|---|
| 注解（落位后） | `data/annotations/structs/MainEquipUI.json` | `df4e3ffcce26fc9e` | 2026-11-27 17:32:14 | 成员名/类型/等级 |
| #132 oracle 六列 | `docs/audit/2026-11-27-r8-batch1-oracle-4.md` | `5f221df35bc93237` | 2026-11-27 17:23:56 | 洞面 40 段 / 尺寸三证 / bases |
| #130 界面语义 | `docs/ui-inventory/2026-11-27-r8-batch1-ui-4.md` | `518898d12129b2cd` | 2026-11-27 17:14:48 | 39 段角色与可见行为 |

## §0 口径

- **行数**：§2 与 §4 各 76 行 = `known_members` 数（断言）。
- **三源分层**：#132 的六列清单是「40 个 census 洞段」，与成员不同层，故不逐员配对；洞面关系放在 §2.1（成员跨度内包含哪些洞）与 §5.2（哪些段没有成员）。成员级三方对照用的是 #130 的 39 段角色。
- **取据优先序**：asm 写点/构造点 > #132 洞面与尺寸三证 > #130 界面语义段。上游文字一律当待核摘要，与本卡实测冲突时以实测为准并点名。
- **命中口径**：只扫本类 5 个自有方法体（ctor `sub_479300` L179511–179720、Init `sub_479890` L179880–180671、Render `sub_47B200` L181911–182068、Update `sub_47B3B0` L182075–182337、OnMessage `sub_47B6C0` L182344–182708），按 `[reg+offh]` 形式取偏移，基址寄存器限 eax/ebx/ecx/edx/esi/edi/ebp；含 `*` 的索引形单列「间接命中」不计入直接命中。全库 grep 不计（必撞别类）。
- **等级**：#130 段等级沿用（A/A-/B+/B/C）；注解成员等级全为 `unverified`（本卡不升级）。
- **命名形态**：F1 语义名 / F1o 真实序数（`m_X2` 这类单数字紧邻）/ F2 `m_unk_0x…` 留白 / F3 数字后缀 / F4 地址式伪名 / F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_`。

## §1 落位状态与三源一致性

| 项 | 落位后注解 | #132 / #130 | 本卡判定 |
|---|---|---|---|
| binary_size | 209008（0x33070） | #132 三证同值 | 一致 |
| 成员数 | 76 | #132 §0 记 76 | 一致 |
| bases | UIListBox@0 | #132 §3 定谳 UIListBox@0 | 一致（原 UIFrameWnd 矛盾已由落位修掉，见 K0） |
| vtable | `0x0056b820` | #132 记 0x56B820 | 一致 |
| 洞面 | census 40 段 / 10148B | #132 §4/§5 同值 | 一致 |
| 未建模段 | — | #130 39 段中 29 段无成员起点 | 见 §5.2（本卡新增） |

## §2 逐成员三方对照（76 行 = 成员数）

| # | 偏移 | 成员名 : 类型 | #130 段（角色） | 期望可见行为 | 实际证据 | 一致/冲突 |
|---|---|---|---|---|---|---|
| 1 | `0x000048` | `m_rcLayout` : `tagRECT` | 2 窗口矩形 tagRECT | 面板整体可点击/绘制矩形，ctor 后由 Init 覆盖 | 本类命中 1 次（L179949） | 一致 |
| 2 | `0x000058` | `m_nBkWndX` : `int` | 3 面板尺寸 800×600 | 不可见：窗口布局基准尺寸 | 本类命中 5 次（L179686、L179953、L180032） | 一致 |
| 3 | `0x00005c` | `m_nBkWndY` : `int` | 3 面板尺寸 800×600 | 不可见：窗口布局基准尺寸 | 本类命中 5 次（L179687、L179948、L180027） | 一致 |
| 4 | `0x000060` | `m_nListIdx` : `int` | 4 ctor 清零的两个 int | 内部索引，无独立可见形态 | 本类命中 3 次（L179689、L180588、L180621） | 一致 |
| 5 | `0x000064` | `m_nListIdx2` : `int` | 4 ctor 清零的两个 int | 内部索引，无独立可见形态 | 本类命中 3 次（L179688、L180589、L180622） | 一致 |
| 6 | `0x000068` | `m_szListBuf` : `char[256]` | 5 字符串缓冲 | 不可见：拼道具/装备模型与贴图路径 | 本类命中 3 次（L180596、L180630、L182123） | 一致 |
| 7 | `0x000168` | `m_IsMsg` : `unsigned char` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 8 | `0x000169` | `m_Is` : `unsigned char[5]` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 9 | `0x00016e` | `m_IsActive` : `unsigned char` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 10 | `0x00016f` | `m_IsCreateable` : `unsigned char` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 11 | `0x000170` | `m_SelNum` : `int` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 12 | `0x000174` | `m_PutOnType` : `int` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 13 | `0x000178` | `m_CurType` : `PlayerItem_Type` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 14 | `0x00017c` | `pStateUI` : `StateUI *` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 15 | `0x000180` | `m_Frame` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 16 | `0x000220` | `m_TimeMoney` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K5 见 §3；K6 见 §3 | 冲突（K5/K6） |
| 17 | `0x0002c0` | `m_TopFrame` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 18 | `0x000360` | `m_TopFrameZB` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 19 | `0x000400` | `m_ScrollHB` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 20 | `0x0004a0` | `m_OutFrameT` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 21 | `0x000540` | `m_OutFrameR` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K6 见 §3 | 冲突（K6） |
| 22 | `0x0005e0` | `m_OutFrameL` : `UIStatic` | 6 99×12B 记录表 #1 | 待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源 | K2 见 §3；K6 见 §3 | 冲突（K2/K6） |
| 23 | `0x000680` | `m_OutFrameB` : `UIStatic` | 7 99×12B 记录表 #2 | 待证：第二组 99 格 | K6 见 §3 | 冲突（K6） |
| 24 | `0x000720` | `stp_BarL` : `UIStatic` | 7 99×12B 记录表 #2 | 待证：第二组 99 格 | K6 见 §3 | 冲突（K6） |
| 25 | `0x0007c0` | `stp_BarM` : `UIFlexBar` | 7 99×12B 记录表 #2 | 待证：第二组 99 格 | K6 见 §3 | 冲突（K6） |
| 26 | `0x000814` | `stp_BarR` : `UIStatic` | 7 99×12B 记录表 #2 | 待证：第二组 99 格 | K6 见 §3 | 冲突（K6） |
| 27 | `0x0008b4` | `stp_State` : `UIButton` | 7 99×12B 记录表 #2 | 待证：第二组 99 格 | K6 见 §3 | 冲突（K6） |
| 28 | `0x000a0c` | `stp_Magic` : `UIButton` | 7 99×12B 记录表 #2 | 待证：第二组 99 格 | K2 见 §3；K6 见 §3 | 冲突（K2/K6） |
| 29 | `0x000b64` | `stp_Equip` : `UIButton` | 8 99×12B 记录表 #3 | 待证：第三组 99 格 | K6 见 §3 | 冲突（K6） |
| 30 | `0x000cbc` | `stp_Prop` : `UIButton` | 8 99×12B 记录表 #3 | 待证：第三组 99 格 | K6 见 §3 | 冲突（K6） |
| 31 | `0x000e14` | `stp_BattleArray` : `UIButton` | 8 99×12B 记录表 #3 | 待证：第三组 99 格 | K2 见 §3；K6 见 §3 | 冲突（K2/K6） |
| 32 | `0x000f6c` | `stp_TaskBook` : `UIButton` | 9 99×12B 记录表 #4 | 待证：第四组 99 格 | K6 见 §3 | 冲突（K6） |
| 33 | `0x0010c4` | `stp_System` : `UIButton` | 9 99×12B 记录表 #4 | 待证：第四组 99 格 | K6 见 §3 | 冲突（K6） |
| 34 | `0x00121c` | `stp_Exit` : `UIButton` | 9 99×12B 记录表 #4 | 待证：第四组 99 格 | K6 见 §3 | 冲突（K6） |
| 35 | `0x001374` | `stp_Effect` : `UIStatic` | 9 99×12B 记录表 #4 | 待证：第四组 99 格 | K2 见 §3；K6 见 §3 | 冲突（K2/K6） |
| 36 | `0x001414` | `stp_Rect` : `tagRECT` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3 | 冲突（K3） |
| 37 | `0x001424` | `m_GameTime` : `UIStatic` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3；K5 见 §3 | 冲突（K3/K5） |
| 38 | `0x0014c4` | `m_GameMoney` : `UIStatic` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3；K5 见 §3 | 冲突（K3/K5） |
| 39 | `0x001564` | `m_DlgEx` : `MUIDialog` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3 | 冲突（K3） |
| 40 | `0x001acc` | `m_btnPar` : `UIParticle[16][7]` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3；K4 见 §3 | 冲突（K3/K4） |
| 41 | `0x011dcc` | `m_btnPar2` : `UIParticle[16][7]` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3；K4 见 §3 | 冲突（K3/K4） |
| 42 | `0x0220cc` | `m_btnParRc` : `tagRECT[7]` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3 | 冲突（K3） |
| 43 | `0x02213c` | `_isParBtn` : `unsigned char[7]` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3 | 冲突（K3） |
| 44 | `0x022144` | `_curParEffect` : `int` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K3 见 §3 | 冲突（K3） |
| 45 | `0x022148` | `me_Role` : `me_RoleState[5]` | 10 ctor 未构造区 | 注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]… | K2 见 §3；K3 见 §3 | 冲突（K2/K3） |
| 46 | `0x02debc` | `m_WeaponName` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 47 | `0x02df5c` | `m_ClothName` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 48 | `0x02dffc` | `m_ShoesName` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 49 | `0x02e09c` | `m_HatName` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 50 | `0x02e13c` | `m_Adorn1Name` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 51 | `0x02e1dc` | `m_Adorn2Name` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 52 | `0x02e27c` | `m_RemarkBk` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 53 | `0x02e31c` | `m_Remark` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 54 | `0x02e3bc` | `m_RemarkVal` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 55 | `0x02e45c` | `m_typeWord` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 56 | `0x02e4fc` | `m_remarkRc` : `tagRECT` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 57 | `0x02e50c` | `m_role` : `RoleAtt[5]` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 58 | `0x02f5b0` | `m_Dlg` : `MUIDialog` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 59 | `0x02fb18` | `m_Ctrlbtn` : `UIButton[5]` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 60 | `0x0301d0` | `m_ClothIcon` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 61 | `0x030270` | `m_HatIcon` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 62 | `0x030310` | `m_ShoesIcon` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 63 | `0x0303b0` | `m_WeaponIcon` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 64 | `0x030450` | `m_AdornIcon1` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 65 | `0x0304f0` | `m_AdornIcon2` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 66 | `0x030590` | `m_SelRc` : `tagRECT` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 67 | `0x0305a0` | `m_SelRole` : `UIButton[5]` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 68 | `0x030c58` | `m_CurSelRole` : `int` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 69 | `0x030c5c` | `m_ListTitle` : `UIFlexBar` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 70 | `0x030cb0` | `m_ListFrame` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 71 | `0x030d50` | `m_ListGrid` : `UIStatic[14]` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | K4 见 §3 | 冲突（K4） |
| 72 | `0x031610` | `m_title` : `UIStatic` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 73 | `0x0316b0` | `ml_Equiplist` : `UIListBox` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 74 | `0x031bb8` | `last_index` : `int` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 75 | `0x031bbc` | `m_SortRc` : `tagRECT` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |
| 76 | `0x031bcc` | `mb_SortDefault` : `UIButton` | 38 `??_L | 待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vta… | 段写点 `L179677` | 一致 |

### §2.1 成员 × #132 洞面（成员跨度内包含的洞）

| 成员 | 跨度 | 包含洞（#132 §5 段号/偏移/长度） | 判读 |
|---|---|---|---|
| `0x180` m_Frame | 160 | #1 0x218/8B | 对齐缝 |
| `0x220` m_TimeMoney | 160 | #2 0x2b8/8B | 对齐缝 |
| `0x2c0` m_TopFrame | 160 | #3 0x358/8B | 对齐缝 |
| `0x360` m_TopFrameZB | 160 | #4 0x3f8/8B | 对齐缝 |
| `0x400` m_ScrollHB | 160 | #5 0x498/8B | 对齐缝 |
| `0x4a0` m_OutFrameT | 160 | #6 0x538/8B | 对齐缝 |
| `0x540` m_OutFrameR | 160 | #7 0x5d8/8B | 对齐缝 |
| `0x5e0` m_OutFrameL | 160 | #8 0x678/8B | 对齐缝 |
| `0x680` m_OutFrameB | 160 | #9 0x718/8B | 对齐缝 |
| `0x720` stp_BarL | 160 | #10 0x7b8/8B | 对齐缝 |
| `0x814` stp_BarR | 160 | #11 0x8ac/8B | 对齐缝 |
| `0x1374` stp_Effect | 160 | #12 0x140c/8B | 对齐缝 |
| `0x1424` m_GameTime | 160 | #13 0x14bc/8B | 对齐缝 |
| `0x14c4` m_GameMoney | 160 | #14 0x155c/8B | 对齐缝 |
| `0x1564` m_DlgEx | 1384 | #15 0x1a6c/96B | 对齐缝 |
| `0x1acc` m_btnPar | 66304 | #16 0x11a4c/896B | 数组 stride 填充 / 对齐缝（非独立对象） |
| `0x11dcc` m_btnPar2 | 66304 | #17 0x21d4c/896B | 数组 stride 填充 / 对齐缝（非独立对象） |
| `0x22148` me_Role | 48500 | #18 0x2d854/1640B | 对齐缝 |
| `0x2debc` m_WeaponName | 160 | #19 0x2df54/8B | 对齐缝 |
| `0x2df5c` m_ClothName | 160 | #20 0x2dff4/8B | 对齐缝 |
| `0x2dffc` m_ShoesName | 160 | #21 0x2e094/8B | 对齐缝 |
| `0x2e09c` m_HatName | 160 | #22 0x2e134/8B | 对齐缝 |
| `0x2e13c` m_Adorn1Name | 160 | #23 0x2e1d4/8B | 对齐缝 |
| `0x2e1dc` m_Adorn2Name | 160 | #24 0x2e274/8B | 对齐缝 |
| `0x2e27c` m_RemarkBk | 160 | #25 0x2e314/8B | 对齐缝 |
| `0x2e31c` m_Remark | 160 | #26 0x2e3b4/8B | 对齐缝 |
| `0x2e3bc` m_RemarkVal | 160 | #27 0x2e454/8B | 对齐缝 |
| `0x2e45c` m_typeWord | 160 | #28 0x2e4f4/8B | 对齐缝 |
| `0x2f5b0` m_Dlg | 1384 | #29 0x2fab8/96B | 对齐缝 |
| `0x301d0` m_ClothIcon | 160 | #30 0x30268/8B | 对齐缝 |
| `0x30270` m_HatIcon | 160 | #31 0x30308/8B | 对齐缝 |
| `0x30310` m_ShoesIcon | 160 | #32 0x303a8/8B | 对齐缝 |
| `0x303b0` m_WeaponIcon | 160 | #33 0x30448/8B | 对齐缝 |
| `0x30450` m_AdornIcon1 | 160 | #34 0x304e8/8B | 对齐缝 |
| `0x304f0` m_AdornIcon2 | 160 | #35 0x30588/8B | 对齐缝 |
| `0x30cb0` m_ListFrame | 160 | #36 0x30d48/8B | 对齐缝 |
| `0x30d50` m_ListGrid | 2240 | #37 0x315a0/112B | 数组 stride 填充 / 对齐缝（非独立对象） |
| `0x31610` m_title | 160 | #38 0x316a8/8B | 对齐缝 |
| `0x316b0` ml_Equiplist | 1288 | #39 0x316f8/1216B | 对齐缝 |
| `0x31bcc` mb_SortDefault | 5284 | #40 0x31d24/4940B | 对齐缝 |

- 含洞成员共 **40** 个；40 个洞的 10148B **全部**落在成员跨度内、且都从成员本体结束处或其 stride 内部开始（断言：洞字节合计 == 10148；无洞与成员本体重叠）⇒ 洞＝「注解成员尾到下一成员起点之间的对齐缝 / 数组 stride 尾」。
- 这条对落位的含义：census 显示「有洞」不等于「漏建模」——本类的洞都能被现有成员跨度的填充解释；真正的漏建模在 §5.2 的 29 段（那些段根本没有成员起点，也不在 census 洞里）。

## §3 冲突逐条（只报不改）

| 码 | 冲突 | 命中条数 | 成员（偏移:名字） | 最小修正方向 |
|---|---|---|---|---|
| K0 | bases：注解原写 UIFrameWnd@0，落位后已改为 UIListBox@0 | 0 | — | #132 §3 已定谳真 bases=UIListBox@0（ctor L179531 首调 sub_43DCD0 → L96584 写 off_56AD20）；本卡复核现注解 bases=UIListBox@0，一致 ⇒ 无动作，登记为已闭合 |
| K1 | 成员起点不在任何 #130 段内 | 0 | — | 退回留白或按段补成员（先补段） |
| K2 | 成员跨度越过所在段尾 | 5 | `0x5e0` m_OutFrameL、`0xa0c` stp_Magic、`0xe14` stp_BattleArray、`0x1374` stp_Effect、`0x22148` me_Role | 按段长改类型（或拆成两个成员），不越段 |
| K3 | 成员落在 #130「无写点」段（本类 ctor 不构造） | 10 | `0x1414` stp_Rect、`0x1424` m_GameTime、`0x14c4` m_GameMoney、`0x1564` m_DlgEx、`0x1acc` m_btnPar、`0x11dcc` m_btnPar2、`0x220cc` m_btnParRc、`0x2213c` _isParBtn、`0x22144` _curParEffect、`0x22148` me_Role | 保留名字但把 source 明标「无构造证据」并降为 C；或退回 m_unk_0x<off> 留白 |
| K4 | 数组声明尺寸 < 实际跨度（元素真实步进更大：对齐或尾部附加） | 3 | `0x1acc` m_btnPar、`0x11dcc` m_btnPar2、`0x30d50` m_ListGrid | 按实测步进改类型：显式 pad 元素（如 `struct{ UIParticle p; int pad; }`）或改 `char[span]` 并注明 stride |
| K5 | 强语义名（时间/金钱/游戏）但本类方法体内 0 命中 | 3 | `0x220` m_TimeMoney、`0x1424` m_GameTime、`0x14c4` m_GameMoney | 改名（语义无据）或补访问证据后升等级 |
| K6 | 成员落在「99×12B 记录表」段内：注解控件模型与 ctor 记录表模型互斥 | 29 | `0x168` m_IsMsg、`0x169` m_Is、`0x16e` m_IsActive、`0x16f` m_IsCreateable、`0x170` m_SelNum、`0x174` m_PutOnType、`0x178` m_CurType、`0x17c` pStateUI、`0x180` m_Frame、`0x220` m_TimeMoney、`0x2c0` m_TopFrame、`0x360` m_TopFrameZB …（共 29 条） | 列归属/布局卡定谳（本卡只报）：要么承认 ctor 的四张表、把该区成员退回留白；要么给出这些控件各自的构造点，推翻记录表模型 |

### §3.1 K6 的直接证据（四张 99×12B 记录表 vs 29 个控件成员）

ctor `sub_479300` 在 `0x168`–`0x13F8` 只做一件事：连续建 4 张 99×12B 记录表，每张 `ecx=63h`(99) 循环、步进 12B、首 dword 写 `0FFFFh`：

| 表 | 起点 | 循环写点（asm 行） | 表尾 |
|---|---|---|---|
| 99×12B 记录表 #1（ctor 循环… | `0x000168` | `L179533` | `0x00060c` |
| 99×12B 记录表 #2（同上循环） | `0x00060c` | `L179545` | `0x000ab0` |
| 99×12B 记录表 #3（同上循环） | `0x000ab0` | `L179555` | `0x000f54` |
| 99×12B 记录表 #4（同上循环） | `0x000f54` | `L179565` | `0x0013f8` |

⇒ 同一区间内注解登记了 29 个控件成员（`m_IsMsg`…`stp_Effect`、`m_TimeMoney` 等），类型为 `UIStatic`/`UIButton`/`int`；两边互斥，必须由归属或布局卡定谳。本卡只报，不改任何一边。

## §4 命名准入抽检（76 行 = 成员数）

| # | 偏移 | 现名 | 类型 | 形态 | name_note | 证据等级 | 入 #139 批次 |
|---|---|---|---|---|---|---|---|
| 1 | `0x000048` | `m_rcLayout` | `tagRECT` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 2 | `0x000058` | `m_nBkWndX` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 3 | `0x00005c` | `m_nBkWndY` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 4 | `0x000060` | `m_nListIdx` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 5 | `0x000064` | `m_nListIdx2` | `int` | F1o 真实序数 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 6 | `0x000068` | `m_szListBuf` | `char[256]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 7 | `0x000168` | `m_IsMsg` | `unsigned char` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 8 | `0x000169` | `m_Is` | `unsigned char[5]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 9 | `0x00016e` | `m_IsActive` | `unsigned char` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 10 | `0x00016f` | `m_IsCreateable` | `unsigned char` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 11 | `0x000170` | `m_SelNum` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 12 | `0x000174` | `m_PutOnType` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 13 | `0x000178` | `m_CurType` | `PlayerItem_Type` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 14 | `0x00017c` | `pStateUI` | `StateUI *` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 15 | `0x000180` | `m_Frame` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 16 | `0x000220` | `m_TimeMoney` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 17 | `0x0002c0` | `m_TopFrame` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 18 | `0x000360` | `m_TopFrameZB` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 19 | `0x000400` | `m_ScrollHB` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 20 | `0x0004a0` | `m_OutFrameT` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 21 | `0x000540` | `m_OutFrameR` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 22 | `0x0005e0` | `m_OutFrameL` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 23 | `0x000680` | `m_OutFrameB` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 24 | `0x000720` | `stp_BarL` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 25 | `0x0007c0` | `stp_BarM` | `UIFlexBar` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 26 | `0x000814` | `stp_BarR` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 27 | `0x0008b4` | `stp_State` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 28 | `0x000a0c` | `stp_Magic` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 29 | `0x000b64` | `stp_Equip` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 30 | `0x000cbc` | `stp_Prop` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 31 | `0x000e14` | `stp_BattleArray` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 32 | `0x000f6c` | `stp_TaskBook` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 33 | `0x0010c4` | `stp_System` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 34 | `0x00121c` | `stp_Exit` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 35 | `0x001374` | `stp_Effect` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 36 | `0x001414` | `stp_Rect` | `tagRECT` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 37 | `0x001424` | `m_GameTime` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 38 | `0x0014c4` | `m_GameMoney` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 39 | `0x001564` | `m_DlgEx` | `MUIDialog` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 40 | `0x001acc` | `m_btnPar` | `UIParticle[16][7]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 41 | `0x011dcc` | `m_btnPar2` | `UIParticle[16][7]` | F1o 真实序数 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 42 | `0x0220cc` | `m_btnParRc` | `tagRECT[7]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 43 | `0x02213c` | `_isParBtn` | `unsigned char[7]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 44 | `0x022144` | `_curParEffect` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 45 | `0x022148` | `me_Role` | `me_RoleState[5]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 46 | `0x02debc` | `m_WeaponName` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 47 | `0x02df5c` | `m_ClothName` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 48 | `0x02dffc` | `m_ShoesName` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 49 | `0x02e09c` | `m_HatName` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 50 | `0x02e13c` | `m_Adorn1Name` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 51 | `0x02e1dc` | `m_Adorn2Name` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 52 | `0x02e27c` | `m_RemarkBk` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 53 | `0x02e31c` | `m_Remark` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 54 | `0x02e3bc` | `m_RemarkVal` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 55 | `0x02e45c` | `m_typeWord` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 56 | `0x02e4fc` | `m_remarkRc` | `tagRECT` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 57 | `0x02e50c` | `m_role` | `RoleAtt[5]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 58 | `0x02f5b0` | `m_Dlg` | `MUIDialog` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 59 | `0x02fb18` | `m_Ctrlbtn` | `UIButton[5]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 60 | `0x0301d0` | `m_ClothIcon` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 61 | `0x030270` | `m_HatIcon` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 62 | `0x030310` | `m_ShoesIcon` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 63 | `0x0303b0` | `m_WeaponIcon` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 64 | `0x030450` | `m_AdornIcon1` | `UIStatic` | F1o 真实序数 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 65 | `0x0304f0` | `m_AdornIcon2` | `UIStatic` | F1o 真实序数 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 66 | `0x030590` | `m_SelRc` | `tagRECT` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 67 | `0x0305a0` | `m_SelRole` | `UIButton[5]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 68 | `0x030c58` | `m_CurSelRole` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 69 | `0x030c5c` | `m_ListTitle` | `UIFlexBar` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 70 | `0x030cb0` | `m_ListFrame` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 71 | `0x030d50` | `m_ListGrid` | `UIStatic[14]` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 72 | `0x031610` | `m_title` | `UIStatic` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 73 | `0x0316b0` | `ml_Equiplist` | `UIListBox` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 74 | `0x031bb8` | `last_index` | `int` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 75 | `0x031bbc` | `m_SortRc` | `tagRECT` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |
| 76 | `0x031bcc` | `mb_SortDefault` | `UIButton` | F1 语义名 | 无 | unverified | —（本类 0 条硬违规/0 条占位 ⇒ 无批次） |

### §4.1 两栏与小计

- 硬违规（F3/F5/F6/F7）：**0**（断言）；`m_unk_0x` 占位：**0**（本类 76 员全是语义名）。
- 有 name_note：**0/76**；证据等级 `unverified`：**76/76** ⇒ 名字有，准入证据未升（与 #107 的「语义名但等级未证」同型，不属命名违规）。
- 形态分布：F1 语义名 72、F1o 真实序数 4。

### §4.2 风格不一致（只报，不算违规、不入 #139 批次）

- `0x17c` `pStateUI`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。
- `0x2213c` `_isParBtn`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。
- `0x22144` `_curParEffect`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。
- `0x22148` `me_Role`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。
- `0x316b0` `ml_Equiplist`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。
- `0x31bb8` `last_index`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。
- `0x31bcc` `mb_SortDefault`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。

### §4.3 与 #139 正名执行清单的归属

- **违规归属：0 条**。本类没有 F3–F7 形态违规、没有 `m_unk_0x` 占位，因此 §4 每一行的「入 #139 批次」都是「—」。不新造分类。
- **#139 遗漏（单列）**：本类**整体不在 #139 的五源范围**里——#139 合的是 `#107`（R7 六类：PropUI/MainPropUI/EquipUI/LineupUI/SwordUI/UITitle_JDHY/UIGameFrm）、`#121`（CCBRoleState）、`#129`（UIScenePanel）、`#135`（CCBUIPanel）、`#127`（StateUI 错名族），而 `MainEquipUI` 是 R8 第四类、不在其中。建议 PMO 决定是否把本类（76 员、0 违规、76 员等级未证）并入 #139 的后续扩类。

## §5 同族偏移整组扫

### §5.1 同型族（成员级）

| 族 | 条数 | 偏移 | 判读 |
|---|---|---|---|
| MUIDialog | 2 | `0x1564`、`0x2f5b0` | 同型，整组一起改/一起留 |
| UIButton[5] 344B×5 | 2 | `0x2fb18`、`0x305a0` | 两组成员均为 5×344B；#130 段 30–32 只有 3 个 344B（Init 里另有 1,208B/308B），两处 `[5]` 数组需回 asm 核对构造点 |
| UIParticle 584B 数组 | 2 | `0x1acc`、`0x11dcc` | 两池跨度均 66304（0x10300 = 112×592），而类型 `UIParticle[16][7]`×584 = 65408 ⇒ K4 |
| UIStatic 152B | 32 | `0x180`、`0x220`、`0x2c0`、`0x360`、`0x400`、`0x4a0`、`0x540`、`0x5e0`、`0x680`、`0x720`… | 步进 0xA0（152+8 对齐），census 洞正是这些 8B 缝；成员名与 #130 角色逐个比对见 §2 |
| tagRECT 16B | 5 | `0x48`、`0x1414`、`0x2e4fc`、`0x30590`、`0x31bbc` | 同型，整组一起改/一起留 |

### §5.2 注解未建模段（#130 段里没有成员起点）

| 段 | 偏移 | 长度 | 角色 | 说明 |
|---|---|---|---|---|
| 1 | `0x000000` | 72 | 基类 UIListBox（`sub_43DCD0` 写 vt `0x56AD20`，`UIListBox.json` … | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 11 | `0x027c04` | 60 | ctor 标量块（写 `27C04..27C38`，含 `[27C34h]=-1`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 12 | `0x027c40` | 84 | `sub_43D830` 84B 控件 | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 13 | `0x027c94` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 14 | `0x027d2c` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 15 | `0x027dc4` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 16 | `0x027e5c` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 17 | `0x027ef4` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 18 | `0x027f8c` | 164 | `sub_43A160` 164B 文本/脚本控件 | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 19 | `0x028030` | 152 | `sub_4422E0` UIFrameContainer 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 20 | `0x0280c8` | 152 | `sub_4422E0` UIFrameContainer 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 21 | `0x028160` | 152 | `sub_4422E0` UIFrameContainer 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 22 | `0x0281f8` | 152 | `sub_4422E0` UIFrameContainer 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 23 | `0x028290` | 152 | `sub_4422E0` UIFrameContainer 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 24 | `0x028328` | 152 | `sub_4422E0` UIFrameContainer 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 25 | `0x0283c0` | 152 | `sub_4422E0` UIFrameContainer 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 26 | `0x028458` | 1520 | `??_L(0x98,0xA)` 10×152B 容器阵列 | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 27 | `0x028a48` | 152 | `sub_4422E0` 152B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 28 | `0x028ae0` | 608 | `??_L(0x98,0x4)` 4×152B 容器阵列 | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 29 | `0x028d40` | 1208 | `sub_43DFC0` 1,208B 类（=#93 定名 `UITextListPanel`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 30 | `0x0291f8` | 344 | `sub_43A770` 344B 元素（vt `0x56AC70` 未登记） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 31 | `0x029350` | 344 | `sub_43A770` 344B 元素（vt `0x56AC70` 未登记） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 32 | `0x0294a8` | 344 | `sub_43A770` 344B 元素（vt `0x56AC70` 未登记） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 33 | `0x029600` | 1368 | `sub_4A12F0` UIRoleDialog 1,368B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 34 | `0x029b58` | 1368 | `sub_4A12F0` UIRoleDialog 1,368B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 35 | `0x02a0b0` | 1368 | `sub_4A12F0` UIRoleDialog 1,368B | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 36 | `0x02a608` | 308 | `sub_439030` 308B 类（vt 同 #59 E7 的 308B 族） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 37 | `0x02a73c` | 64 | ctor/Update 共用计时状态块（`2A73C/2A740/2A744/2A748/2A74C/2A750`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |
| 39 | `0x03305c` | 20 | 尾块（Init 写 `3305C/33060/3306C`） | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |

## §6 断言表（每次生成重算）

| # | 断言 | 实测 |
|---|---|---|
| 1 | annotation size == 0x33070 | PASS 0x33070 |
| 2 | members == 76 | PASS 76 |
| 3 | bases == UIListBox@0 | PASS [{'name': 'UIListBox', 'offset': 0}] |
| 4 | members sorted & non-overlap | PASS  |
| 5 | #130 segments == 39 | PASS 39 |
| 6 | #130 segment sum == size | PASS 209008 |
| 7 | seg 1 contiguous | PASS 0x0 |
| 8 | seg 2 contiguous | PASS 0x48 |
| 9 | seg 3 contiguous | PASS 0x58 |
| 10 | seg 4 contiguous | PASS 0x60 |
| 11 | seg 5 contiguous | PASS 0x68 |
| 12 | seg 6 contiguous | PASS 0x168 |
| 13 | seg 7 contiguous | PASS 0x60c |
| 14 | seg 8 contiguous | PASS 0xab0 |
| 15 | seg 9 contiguous | PASS 0xf54 |
| 16 | seg 10 contiguous | PASS 0x13f8 |
| 17 | seg 11 contiguous | PASS 0x27c04 |
| 18 | seg 12 contiguous | PASS 0x27c40 |
| 19 | seg 13 contiguous | PASS 0x27c94 |
| 20 | seg 14 contiguous | PASS 0x27d2c |
| 21 | seg 15 contiguous | PASS 0x27dc4 |
| 22 | seg 16 contiguous | PASS 0x27e5c |
| 23 | seg 17 contiguous | PASS 0x27ef4 |
| 24 | seg 18 contiguous | PASS 0x27f8c |
| 25 | seg 19 contiguous | PASS 0x28030 |
| 26 | seg 20 contiguous | PASS 0x280c8 |
| 27 | seg 21 contiguous | PASS 0x28160 |
| 28 | seg 22 contiguous | PASS 0x281f8 |
| 29 | seg 23 contiguous | PASS 0x28290 |
| 30 | seg 24 contiguous | PASS 0x28328 |
| 31 | seg 25 contiguous | PASS 0x283c0 |
| 32 | seg 26 contiguous | PASS 0x28458 |
| 33 | seg 27 contiguous | PASS 0x28a48 |
| 34 | seg 28 contiguous | PASS 0x28ae0 |
| 35 | seg 29 contiguous | PASS 0x28d40 |
| 36 | seg 30 contiguous | PASS 0x291f8 |
| 37 | seg 31 contiguous | PASS 0x29350 |
| 38 | seg 32 contiguous | PASS 0x294a8 |
| 39 | seg 33 contiguous | PASS 0x29600 |
| 40 | seg 34 contiguous | PASS 0x29b58 |
| 41 | seg 35 contiguous | PASS 0x2a0b0 |
| 42 | seg 36 contiguous | PASS 0x2a608 |
| 43 | seg 37 contiguous | PASS 0x2a73c |
| 44 | seg 38 contiguous | PASS 0x2a77c |
| 45 | last seg ends at size | PASS 0x33070 |
| 46 | #132 §5 rows == 40 | PASS 40 |
| 47 | #132 §5 sum == 10148 | PASS 10148 |
| 48 | census holes == 40 | PASS 40 |
| 49 | census hole bytes == 10148 | PASS 10148 |
| 50 | oracle §5 == census holes offsets | PASS  |
| 51 | ctor 首条 call 是 sub_43DCD0 | PASS call    sub_43DCD0 |
| 52 | member-hole rows >= 2 | PASS  |
| 53 | rows == members == 76 | PASS 76 |
| 54 | every member covered by a #130 segment | PASS 0 |
| 55 | unmodeled = 39 - modeled | PASS 29/39 |
| 56 | no F3/F5/F6/F7 among members | PASS F1,F1o |
| 57 | no m_unk_0x placeholder among members | PASS  |
| 58 | has_note == 0/76 | PASS 0 |
| 59 | evidence_level unverified == 76 | PASS  |
| 60 | all hole bytes fall inside member spans | PASS 10148 |
| 61 | no hole overlaps a member body | PASS  |
| 62 | conflict members all covered | PASS  |

## §7 边界与只读自证

- 只做界面侧对照与命名抽检：**不改名、不改类型、不改偏移**；冲突只给最小方向。
- 不改 annotation、不跑管线；本卡写面仅 `docs/ui-inventory/`（报告 + 本生成器）。
- 行号与 sha/mtime 绑定本卡扫描时的三源版本；若三源被并发改写，重跑生成器即可复现。
- 复核命令：`python3 docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck-gen.py`；报告与两次生成 md5 由执行记录给出。
