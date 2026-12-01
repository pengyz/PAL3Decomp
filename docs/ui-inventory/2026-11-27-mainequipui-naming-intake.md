# MainEquipUI 76 员命名准入 + #139 遗漏补入 + K6 两模型定谳输入（#147）

> 只读卡。写面仅 `docs/ui-inventory/`；不改 `data/annotations/`、不改 `pal3/src`、不跑管线。
> 表与计数全部由 `docs/ui-inventory/2026-11-27-mainequipui-naming-intake-gen.py` 现算生成；行号绑定扫描时的磁盘版本（见 §0.3）。

## §0 口径与数据源

### §0.1 对象与三源

- 对象：`MainEquipUI`（R8 第四类，#133/#134 落位、#142 已做 R8-T4 三方对照）。`binary_size` 209008 = `0x33070`，`base_size` 72，bases `UIListBox@0`，vtable `0x0056b820`，成员 **76**、方法 **29**。
- `data/annotations/structs/MainEquipUI.json` sha256[:16] `df4e3ffcce26fc9e`；`StateUI.json` sha256[:16] `fe4c083ef7c78610`；`docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md`(#142) sha256[:16] `e937b962e95044a8`。

### §0.2 判据（机器可判，全在生成器里）

- **形态码**：F1 语义名 / F1o 真实序数（如 `m_nListIdx2`、`m_AdornIcon1`）/ F2 `m_unk_0x<off>` 留白 / F3 数字后缀 / F4 地址式伪名（`_<3+位 hex 或十进制>`）/ F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_`。
- **name_note**：字段或说明键之一（`name_note`/`note`/`_rename_evidence`/`repro_pointer`/`audit`）存在即算有；本类 76 员**一个都没有**。
- **证据等级**：读 JSON 的 `evidence_level` 字段（缺失记「无字段」），**不从 `source` 文本前缀猜等级**——这是 #135 复盘留下的口径：同一事实两个落点时写明以哪个为准，本卡以字段为准，另在 §1.1 单列前缀等级作对照。
- **命中行（带基址跟踪，本卡口径）**：只扫本类 5 个方法体（`sub_479300` ctor、`sub_479890` Init、`sub_47B200` Render、`sub_47B3B0` Update、`sub_47B6C0` OnMessage）。逐行维护 `寄存器 → this 基址`：`mov r,esi`/`lea r,[esi]` 记 0；`lea r,[esi+Xh]` 记 X（子对象）；`mov r,[..]`、`pop r`、算术写 r、`call` 之后的 eax/ecx/edx 记「未知」。命中判据＝`[r+off]` 的**绝对 this 偏移**（基址+X）等于该成员偏移。`[esi+off]` 列单列，表示直接以 this 寻址的次数。
- **为什么要跟踪**：Init 里大量 `lea edi,[esi+29B58h]` 之后写 `[edi+540h]` —— 那是对话框内部 `+0x540`，绝对偏移 `0x2A098`，**不是**本类 `0x540`。不跟踪就会把这类写点算成成员证据（首版踩过，`0x540` 因此假命中 2 次）。
- **全库计数**：另对全文件做一次 `[reg+off]` 计数（§1.2），只用于区分「本类没访问」与「整个二进制都没访问」，不当作本类证据。
- **K6 记录表判据**：ctor 内 `lea eax,[esi+Xh]` 后紧接 `mov ecx,63h` 的循环，步进 `add eax,0Ch` ⇒ 表 = `X .. X+99*12`。

### §0.3 扫描版本

| 文件 | sha256[:16] | 行数/规模 |
|---|---|---|
| `data/annotations/structs/MainEquipUI.json` | `df4e3ffcce26fc9e` | 76 成员 / 29 方法 |
| `data/annotations/structs/StateUI.json` | `fe4c083ef7c78610` | 66 成员（只用于名字重叠判据） |
| `docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md` | `e937b962e95044a8` | 407 行（K3/K4/K5 与未建模段来源） |
| `original/PAL3.exe.asm` | 见 §7 | 579212 行 |

## §1 76 员逐条表（行数 = 成员数）

| # | 偏移 | 现名 | 类型 | 形态 | name_note | 证据等级 | 本类命中行（前 3） | `[esi+off]` |
|---|---|---|---|---|---|---|---|---|
| 1 | `0x000048` | `m_rcLayout` | `tagRECT` | F1 | 无 | unverified | 1（L179949） | 1 |
| 2 | `0x000058` | `m_nBkWndX` | `int` | F1 | 无 | unverified | 3（L179686、L179953、L180032） | 3 |
| 3 | `0x00005c` | `m_nBkWndY` | `int` | F1 | 无 | unverified | 3（L179687、L179948、L180027） | 3 |
| 4 | `0x000060` | `m_nListIdx` | `int` | F1 | 无 | unverified | 1（L179689） | 1 |
| 5 | `0x000064` | `m_nListIdx2` | `int` | F1o | 无 | unverified | 1（L179688） | 1 |
| 6 | `0x000068` | `m_szListBuf` | `char[256]` | F1 | 无 | unverified | 1（L182123） | 1 |
| 7 | `0x000168` | `m_IsMsg` | `unsigned char` | F1 | 无 | unverified | 1（L179533） | 1 |
| 8 | `0x000169` | `m_Is` | `unsigned char[5]` | F1 | 无 | unverified | 0 | 0 |
| 9 | `0x00016e` | `m_IsActive` | `unsigned char` | F1 | 无 | unverified | 0 | 0 |
| 10 | `0x00016f` | `m_IsCreateable` | `unsigned char` | F1 | 无 | unverified | 0 | 0 |
| 11 | `0x000170` | `m_SelNum` | `int` | F1 | 无 | unverified | 1（L179541） | 0 |
| 12 | `0x000174` | `m_PutOnType` | `int` | F1 | 无 | unverified | 0 | 0 |
| 13 | `0x000178` | `m_CurType` | `PlayerItem_Type` | F1 | 无 | unverified | 0 | 0 |
| 14 | `0x00017c` | `pStateUI` | `StateUI *` | F1 | 无 | unverified | 0 | 0 |
| 15 | `0x000180` | `m_Frame` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 16 | `0x000220` | `m_TimeMoney` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 17 | `0x0002c0` | `m_TopFrame` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 18 | `0x000360` | `m_TopFrameZB` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 19 | `0x000400` | `m_ScrollHB` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 20 | `0x0004a0` | `m_OutFrameT` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 21 | `0x000540` | `m_OutFrameR` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 22 | `0x0005e0` | `m_OutFrameL` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 23 | `0x000680` | `m_OutFrameB` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 24 | `0x000720` | `stp_BarL` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 25 | `0x0007c0` | `stp_BarM` | `UIFlexBar` | F1 | 无 | unverified | 0 | 0 |
| 26 | `0x000814` | `stp_BarR` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 27 | `0x0008b4` | `stp_State` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 28 | `0x000a0c` | `stp_Magic` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 29 | `0x000b64` | `stp_Equip` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 30 | `0x000cbc` | `stp_Prop` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 31 | `0x000e14` | `stp_BattleArray` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 32 | `0x000f6c` | `stp_TaskBook` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 33 | `0x0010c4` | `stp_System` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 34 | `0x00121c` | `stp_Exit` | `UIButton` | F1 | 无 | unverified | 0 | 0 |
| 35 | `0x001374` | `stp_Effect` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 36 | `0x001414` | `stp_Rect` | `tagRECT` | F1 | 无 | unverified | 0 | 0 |
| 37 | `0x001424` | `m_GameTime` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 38 | `0x0014c4` | `m_GameMoney` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 39 | `0x001564` | `m_DlgEx` | `MUIDialog` | F1 | 无 | unverified | 0 | 0 |
| 40 | `0x001acc` | `m_btnPar` | `UIParticle[16][7]` | F1 | 无 | unverified | 0 | 0 |
| 41 | `0x011dcc` | `m_btnPar2` | `UIParticle[16][7]` | F1o | 无 | unverified | 0 | 0 |
| 42 | `0x0220cc` | `m_btnParRc` | `tagRECT[7]` | F1 | 无 | unverified | 0 | 0 |
| 43 | `0x02213c` | `_isParBtn` | `unsigned char[7]` | F1 | 无 | unverified | 0 | 0 |
| 44 | `0x022144` | `_curParEffect` | `int` | F1 | 无 | unverified | 0 | 0 |
| 45 | `0x022148` | `me_Role` | `me_RoleState[5]` | F1 | 无 | unverified | 0 | 0 |
| 46 | `0x02debc` | `m_WeaponName` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 47 | `0x02df5c` | `m_ClothName` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 48 | `0x02dffc` | `m_ShoesName` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 49 | `0x02e09c` | `m_HatName` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 50 | `0x02e13c` | `m_Adorn1Name` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 51 | `0x02e1dc` | `m_Adorn2Name` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 52 | `0x02e27c` | `m_RemarkBk` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 53 | `0x02e31c` | `m_Remark` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 54 | `0x02e3bc` | `m_RemarkVal` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 55 | `0x02e45c` | `m_typeWord` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 56 | `0x02e4fc` | `m_remarkRc` | `tagRECT` | F1 | 无 | unverified | 0 | 0 |
| 57 | `0x02e50c` | `m_role` | `RoleAtt[5]` | F1 | 无 | unverified | 0 | 0 |
| 58 | `0x02f5b0` | `m_Dlg` | `MUIDialog` | F1 | 无 | unverified | 0 | 0 |
| 59 | `0x02fb18` | `m_Ctrlbtn` | `UIButton[5]` | F1 | 无 | unverified | 0 | 0 |
| 60 | `0x0301d0` | `m_ClothIcon` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 61 | `0x030270` | `m_HatIcon` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 62 | `0x030310` | `m_ShoesIcon` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 63 | `0x0303b0` | `m_WeaponIcon` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 64 | `0x030450` | `m_AdornIcon1` | `UIStatic` | F1o | 无 | unverified | 0 | 0 |
| 65 | `0x0304f0` | `m_AdornIcon2` | `UIStatic` | F1o | 无 | unverified | 0 | 0 |
| 66 | `0x030590` | `m_SelRc` | `tagRECT` | F1 | 无 | unverified | 0 | 0 |
| 67 | `0x0305a0` | `m_SelRole` | `UIButton[5]` | F1 | 无 | unverified | 0 | 0 |
| 68 | `0x030c58` | `m_CurSelRole` | `int` | F1 | 无 | unverified | 0 | 0 |
| 69 | `0x030c5c` | `m_ListTitle` | `UIFlexBar` | F1 | 无 | unverified | 0 | 0 |
| 70 | `0x030cb0` | `m_ListFrame` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 71 | `0x030d50` | `m_ListGrid` | `UIStatic[14]` | F1 | 无 | unverified | 0 | 0 |
| 72 | `0x031610` | `m_title` | `UIStatic` | F1 | 无 | unverified | 0 | 0 |
| 73 | `0x0316b0` | `ml_Equiplist` | `UIListBox` | F1 | 无 | unverified | 0 | 0 |
| 74 | `0x031bb8` | `last_index` | `int` | F1 | 无 | unverified | 0 | 0 |
| 75 | `0x031bbc` | `m_SortRc` | `tagRECT` | F1 | 无 | unverified | 0 | 0 |
| 76 | `0x031bcc` | `mb_SortDefault` | `UIButton` | F1 | 无 | unverified | 0 | 0 |

### §1.1 计数与分布（脚本断言）

- 行数 **76** = 成员数；形态分布：F1=72、F1o=4。
- **硬违规 F3/F5/F6/F7 = 0**；`m_unk_0x` 占位 = **0**；name_note 命中 = **0/76**。
- 证据等级：字段值全为 `unverified` **76/76**（0 条有 A/B/C 级）；`source` 文本前缀里出现的等级字样有 **0** 条（仅作对照，不作为等级依据）。
- 本类方法体 0 命中的成员 **68 条**、≥1 命中的 **8 条**（明细见 §2.2 与 §3）。
- **两栏**（#147 卡面要求的两栏，在本类的真实取值）：①「仍占位无 note」= **0 条**（本类没有 `m_unk_0x` 占位）；②「有 note 的过渡态」= **0 条**（没有任何 note 字段）；③剩下 **76 条 = 语义名但零证据等级**，这既不属于①也不属于② ⇒ 本卡把它单列为第三栏「**有名字、无等级、无 note**」，并断言 ①+②+③ = 76。

> 口径说明：卡面的两栏假设的对象是「有 `m_unk_0x` 占位的类」（如 #121/#129/#135）。MainEquipUI 是另一种缺口形态——名字全都像语义名、但没有一条带证据等级，所以第三栏不是回避，而是这类缺口的唯一诚实归类。

### §1.2 本类 0 命中成员的三种去向（本卡新增读数）

- **① 全库都没有 `[reg+off]` 形态访问：42 条**。这类偏移在整个二进制里没有任何指令按该偏移寻址（连 `lea ecx,[esi+off]` 都没有），对「控件对象」来说不可能 —— 说明**偏移本身待核**（不是命名问题，也不能靠改名解决）。
- **② 全库有、但本类 5 个方法体里没有：26 条**。可能是别类的同名偏移（同尺寸串味），也可能是本类通过指针路径访问（未跟踪到）。
- **③ 本类有命中：8 条**。

①的清单（按偏移）：

| # | 偏移 | 现名 | 类型 | 形态 | 是否在 K6 记录表区 | 建议 |
|---|---|---|---|---|---|---|
| 1 | `0x000814` | `stp_BarR` | `UIStatic` | F1 | 是（见 §2） | 随 §2 退赔 |
| 2 | `0x000e14` | `stp_BattleArray` | `UIButton` | F1 | 是（见 §2） | 随 §2 退赔 |
| 3 | `0x000f6c` | `stp_TaskBook` | `UIButton` | F1 | 是（见 §2） | 随 §2 退赔 |
| 4 | `0x001424` | `m_GameTime` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 5 | `0x001564` | `m_DlgEx` | `MUIDialog` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 6 | `0x001acc` | `m_btnPar` | `UIParticle[16][7]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 7 | `0x011dcc` | `m_btnPar2` | `UIParticle[16][7]` | F1o | 否 | 偏移待核（先确认该成员是否真在本类） |
| 8 | `0x0220cc` | `m_btnParRc` | `tagRECT[7]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 9 | `0x02213c` | `_isParBtn` | `unsigned char[7]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 10 | `0x022144` | `_curParEffect` | `int` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 11 | `0x022148` | `me_Role` | `me_RoleState[5]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 12 | `0x02debc` | `m_WeaponName` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 13 | `0x02df5c` | `m_ClothName` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 14 | `0x02dffc` | `m_ShoesName` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 15 | `0x02e09c` | `m_HatName` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 16 | `0x02e13c` | `m_Adorn1Name` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 17 | `0x02e1dc` | `m_Adorn2Name` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 18 | `0x02e27c` | `m_RemarkBk` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 19 | `0x02e31c` | `m_Remark` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 20 | `0x02e3bc` | `m_RemarkVal` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 21 | `0x02e45c` | `m_typeWord` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 22 | `0x02e4fc` | `m_remarkRc` | `tagRECT` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 23 | `0x02e50c` | `m_role` | `RoleAtt[5]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 24 | `0x02f5b0` | `m_Dlg` | `MUIDialog` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 25 | `0x02fb18` | `m_Ctrlbtn` | `UIButton[5]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 26 | `0x0301d0` | `m_ClothIcon` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 27 | `0x030270` | `m_HatIcon` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 28 | `0x030310` | `m_ShoesIcon` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 29 | `0x0303b0` | `m_WeaponIcon` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 30 | `0x030450` | `m_AdornIcon1` | `UIStatic` | F1o | 否 | 偏移待核（先确认该成员是否真在本类） |
| 31 | `0x0304f0` | `m_AdornIcon2` | `UIStatic` | F1o | 否 | 偏移待核（先确认该成员是否真在本类） |
| 32 | `0x030590` | `m_SelRc` | `tagRECT` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 33 | `0x0305a0` | `m_SelRole` | `UIButton[5]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 34 | `0x030c58` | `m_CurSelRole` | `int` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 35 | `0x030c5c` | `m_ListTitle` | `UIFlexBar` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 36 | `0x030cb0` | `m_ListFrame` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 37 | `0x030d50` | `m_ListGrid` | `UIStatic[14]` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 38 | `0x031610` | `m_title` | `UIStatic` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 39 | `0x0316b0` | `ml_Equiplist` | `UIListBox` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 40 | `0x031bb8` | `last_index` | `int` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 41 | `0x031bbc` | `m_SortRc` | `tagRECT` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |
| 42 | `0x031bcc` | `mb_SortDefault` | `UIButton` | F1 | 否 | 偏移待核（先确认该成员是否真在本类） |

> 这一栏是本卡与 #142 的差别所在：#142 只看了「冲突码」，本卡把「全库都找不到这个偏移」单独列出来 —— 它们不是「名字违规」，而是**偏移与名字同时缺证据**，任何正名批次都改不动它们（改成什么名都不改变无访问的事实）。

## §2 K6 定谳输入：ctor 四张 99×12B 记录表 vs 注解 29 个控件成员

### §2.1 ctor 侧的直接证据（A 级）

`sub_479300`（`original/PAL3.exe.asm` L179511–L179719）在该区间**只做一件事**：连续建 4 张 99×12B 记录表。

| 表 | 起点 | 循环写点 | 步进/次数 | 表尾 | 表内首 dword |
|---|---|---|---|---|---|
| #1 | `0x000168` | L179533 | `add eax,0Ch` × `mov ecx,63h`(99) | `0x00060c` | `0FFFFh`（空记录哨兵，L179536） |
| #2 | `0x00060c` | L179545 | `add eax,0Ch` × `mov ecx,63h`(99) | `0x000ab0` | `0FFFFh`（空记录哨兵，L179536） |
| #3 | `0x000ab0` | L179555 | `add eax,0Ch` × `mov ecx,63h`(99) | `0x000f54` | `0FFFFh`（空记录哨兵，L179536） |
| #4 | `0x000f54` | L179565 | `add eax,0Ch` × `mov ecx,63h`(99) | `0x0013f8` | `0FFFFh`（空记录哨兵，L179536） |

补充直接证据：

- 循环体三条写指令固定为 `mov [eax],edx(0FFFFh)` / `mov [eax+4],ebx(0)` / `mov [eax+8],ebx(0)`，步进 `add eax,0Ch` ⇒ 每条记录 12B = `{id, v1, v2}`，空记录 id=`0xFFFF`。
- 四张表首尾相接：`0x168→0x60C→0xAB0→0xF54→0x13F8`，共 `4×1188 = 4752 = 0x1290`B，无空隙、无重叠。
- ctor 紧接着在 `0x27C04` 又写 3 组同样的 `(0xFFFF,0,0)` 三连（L179550 附近），与表内记录同形 ⇒ 记录结构在别处复用，不是孤例。

### §2.2 注解侧 29 个成员落在这 4 张表的什么位置

| # | 偏移 | 现名 | 类型 | 落在 | 记录号 | 记录内偏移 | 本类命中 | StateUI 同名列（偏移） |
|---|---|---|---|---|---|---|---|---|
| 1 | `0x000168` | `m_IsMsg` | `unsigned char` | 表#1 | #0 | +0x0 | 1（L179533） | `m_IsMsg`@`0x000118` |
| 2 | `0x000169` | `m_Is` | `unsigned char[5]` | 表#1 | #0 | +0x1 | 0 | `m_Is`@`0x000119` |
| 3 | `0x00016e` | `m_IsActive` | `unsigned char` | 表#1 | #0 | +0x6 | 0 | `m_IsActive`@`0x000124` |
| 4 | `0x00016f` | `m_IsCreateable` | `unsigned char` | 表#1 | #0 | +0x7 | 0 | `m_IsCreateable`@`0x000125` |
| 5 | `0x000170` | `m_SelNum` | `int` | 表#1 | #0 | +0x8 | 1（L179541） | — |
| 6 | `0x000174` | `m_PutOnType` | `int` | 表#1 | #1 | +0x0 | 0 | — |
| 7 | `0x000178` | `m_CurType` | `PlayerItem_Type` | 表#1 | #1 | +0x4 | 0 | — |
| 8 | `0x00017c` | `pStateUI` | `StateUI *` | 表#1 | #1 | +0x8 | 0 | — |
| 9 | `0x000180` | `m_Frame` | `UIStatic` | 表#1 | #2 | +0x0 | 0 | `m_Frame`@`0x000128` |
| 10 | `0x000220` | `m_TimeMoney` | `UIStatic` | 表#1 | #15 | +0x4 | 0 | `m_TimeMoney`@`0x0001c0` |
| 11 | `0x0002c0` | `m_TopFrame` | `UIStatic` | 表#1 | #28 | +0x8 | 0 | `m_TopFrame`@`0x026f3c` |
| 12 | `0x000360` | `m_TopFrameZB` | `UIStatic` | 表#1 | #42 | +0x0 | 0 | — |
| 13 | `0x000400` | `m_ScrollHB` | `UIStatic` | 表#1 | #55 | +0x4 | 0 | — |
| 14 | `0x0004a0` | `m_OutFrameT` | `UIStatic` | 表#1 | #68 | +0x8 | 0 | `m_OutFrameT`@`0x000258` |
| 15 | `0x000540` | `m_OutFrameR` | `UIStatic` | 表#1 | #82 | +0x0 | 0 | `m_OutFrameR`@`0x0002f0` |
| 16 | `0x0005e0` | `m_OutFrameL` | `UIStatic` | 表#1 | #95 | +0x4 | 0 | `m_OutFrameL`@`0x000388` |
| 17 | `0x000680` | `m_OutFrameB` | `UIStatic` | 表#2 | #9 | +0x8 | 0 | `m_OutFrameB`@`0x000420` |
| 18 | `0x000720` | `stp_BarL` | `UIStatic` | 表#2 | #23 | +0x0 | 0 | `stp_BarL`@`0x0004b8` |
| 19 | `0x0007c0` | `stp_BarM` | `UIFlexBar` | 表#2 | #36 | +0x4 | 0 | `stp_BarM`@`0x000550` |
| 20 | `0x000814` | `stp_BarR` | `UIStatic` | 表#2 | #43 | +0x4 | 0 | `stp_BarR`@`0x0005a4` |
| 21 | `0x0008b4` | `stp_State` | `UIButton` | 表#2 | #56 | +0x8 | 0 | `stp_State`@`0x00063c` |
| 22 | `0x000a0c` | `stp_Magic` | `UIButton` | 表#2 | #85 | +0x4 | 0 | `stp_Magic`@`0x000794` |
| 23 | `0x000b64` | `stp_Equip` | `UIButton` | 表#3 | #15 | +0x0 | 0 | `stp_Equip`@`0x0008ec` |
| 24 | `0x000cbc` | `stp_Prop` | `UIButton` | 表#3 | #43 | +0x8 | 0 | `stp_Prop`@`0x000a44` |
| 25 | `0x000e14` | `stp_BattleArray` | `UIButton` | 表#3 | #72 | +0x4 | 0 | `stp_BattleArray`@`0x000b9c` |
| 26 | `0x000f6c` | `stp_TaskBook` | `UIButton` | 表#4 | #2 | +0x0 | 0 | `stp_TaskBook`@`0x000cf4` |
| 27 | `0x0010c4` | `stp_System` | `UIButton` | 表#4 | #30 | +0x8 | 0 | `stp_System`@`0x000e4c` |
| 28 | `0x00121c` | `stp_Exit` | `UIButton` | 表#4 | #59 | +0x4 | 0 | `stp_Exit`@`0x000fa4` |
| 29 | `0x001374` | `stp_Effect` | `UIStatic` | 表#4 | #88 | +0x0 | 0 | `stp_Effect`@`0x0010fc` |

读法（三条都不利于「29 个独立控件」模型）：

1. **大多数偏移不在记录边界上**：29 条里只有 **9 条**落在 12B 记录边界（`0x168`/`0x174`/`0x180`…），其余 **20 条**落在记录内部（例如 `0x169` = 表#1 记录#0 的 +0x1；`0x16E` = 表#1 记录#0 的 +0x6；`0x16F` = 表#1 记录#0 的 +0x7）——独立控件对象不可能从记录内部开始；`+0x4`/`+0x8` 正是记录的第 2、3 个字段。
2. **本类 5 个方法体里只有 2 条成员有命中，且全部能由记录写循环解释**：`m_IsMsg`@`0x000168`→L179533、`m_SelNum`@`0x000170`→L179541。命中行落在对应表的 99 次循环体内、绝对偏移 = 表起点 + {0,4,8}，即循环体三条写指令 `[eax]`/`[eax+4]`/`[eax+8]`；其余 27 条零命中。
3. **名字是借来的**：29 条里 **23 条与 `StateUI` 成员同名**（偏移全不同，例如 `m_TimeMoney` 在本类写 `0x220`、在 StateUI 是 `0x1c0`；`stp_BarL` 本类 `0x720`、StateUI `0x4b8`）⇒ 这是**名字级搬运**，不是本类布局。

### §2.3 可判结论

**结论：在这段区间上，「ctor 四张 99×12B 记录表」模型成立，「29 个控件成员」模型不成立。**

依据（按强度排序）：

1. ctor 的 4 段循环是 A 级写点证据：具体指令、具体次数（99）、具体步进（0x0C）、具体初值（0xFFFF/0/0），且四段首尾相接无空隙 —— 布局层面只能这么解释。
2. 29 条成员**零逐个偏移访问**（本类 5 方法体）；而真正的控件在本类里都有成组写点（例如 `0x27C94` 起的 152B 容器在 Init 里有 3 处不同分支的写点）。
3. 29 条里 **23 条与 StateUI 同名且偏移不同** ⇒ 注解这段是「StateUI 控件名单 + 平移到本类偏移」，不是本类实测（`m_IsMsg`/`m_Is[5]`/`m_IsActive`/`m_IsCreateable` 四连在 StateUI 是 `0x118/0x119/0x124/0x125`，在本类被写成 `0x168/0x169/0x16e/0x16f`）。

**仍缺的一条证据（要定谳记录表的语义，还需要它）**：目前只证明了「表存在、形状是 99×12B、空位哨兵 0xFFFF」，**没有找到写入非哨兵 id 的路径**——本类 5 个方法体里没有 `[esi+0x168/0x60C/0xAB0/0xF54 + k*12]` 形式的写点，也没有 `ptr+12*k` 的计算形。缺的证据是其中一条：

- 谁按 `base + 12*k` 写记录（可能在别的类里通过指针访问，例如列表控件 `ml_Equiplist`（`0x316b0`）或 `pStateUI`（`0x17c`）持有本类指针）；或
- 一次真实运行里记录被填的观察（本工程无运行时，等价证据是 UIListBox 的行数与记录数对应关系）。

**因此对落位/归属卡的建议（只给方向，不裁决）**：

- 29 个成员**退回留白**（`m_unk_0x<off>`）或整体退赔，改为 4 个数组成员（`unsigned char[99][12]` ×4，或 1 个 `unsigned char[4][99][12]`），并在 `source` 记「ctor 4×99×12B 记录表，见本卡 §2.1」。
- 若坚持保留控件语义，则必须先给出每个控件的构造点（本卡已证：给不出），因此不满足最小证据门槛。
- 名字（`m_TimeMoney`/`stp_*`/`m_OutFrame*`）随成员一起退回；不要把它们平移到别的偏移继续用。

## §3 K3 / K4 / K5（以及相邻的 K2）最小方向

| 码 | 含义 | 条数 | 成员 | 最小方向（四选一） | 为什么 |
|---|---|---|---|---|---|
| K2 | 按段长改类型（或拆成两个成员），不越段 | 5 | `m_OutFrameL`@`0x0005e0`（命中 0）、`stp_Magic`@`0x000a0c`（命中 0）、`stp_BattleArray`@`0x000e14`（命中 0）、`stp_Effect`@`0x001374`（命中 0）、`me_Role`@`0x022148`（命中 0） | **改类型（按段长收窄）** | 跨度越过所在 #130 段尾 ⇒ 类型宽度与段长不符，先按段长改类型，越出部分另立成员或退回留白 |
| K3 | 保留名字但把 source 明标「无构造证据」并降为 C；或退回 m_unk_0x<off> 留白 | 10 | `stp_Rect`@`0x001414`（命中 0）、`m_GameTime`@`0x001424`（命中 0）、`m_GameMoney`@`0x0014c4`（命中 0）、`m_DlgEx`@`0x001564`（命中 0）、`m_btnPar`@`0x001acc`（命中 0）、`m_btnPar2`@`0x011dcc`（命中 0）、`m_btnParRc`@`0x0220cc`（命中 0）、`_isParBtn`@`0x02213c`（命中 0）、`_curParEffect`@`0x022144`（命中 0）、`me_Role`@`0x022148`（命中 0） | **补证（保留名字、source 标「无构造证据」并降级为 C）或退回留白** | #130 段是「本类 ctor 不碰」的段：名字可能来自别类（与 StateUI 同族），没有构造证据就不能维持 A 级 |
| K4 | 按实测步进改类型：显式 pad 元素（如 `struct{ UIParticle p; int pad; }`）或改 `char[span]` 并注明 stride | 3 | `m_btnPar`@`0x001acc`（命中 0）、`m_btnPar2`@`0x011dcc`（命中 0）、`m_ListGrid`@`0x030d50`（命中 0） | **改类型（显式按实测步进写数组/结构化 pad）** | 声明尺寸 < 实际跨度：元素真实步进比声明大（对齐或尾部附加），照现行类型读会错位 |
| K5 | 改名（语义无据）或补访问证据后升等级 | 3 | `m_TimeMoney`@`0x000220`（命中 0）、`m_GameTime`@`0x001424`（命中 0）、`m_GameMoney`@`0x0014c4`（命中 0） | **改名（语义无据）或补访问证据后升等级** | 强语义名（时间/金钱）但本类 0 命中 —— 语义名必须能被访问点支撑 |

补充：K3 的 10 条里有 **6 条**与 StateUI 同名（`stp_Rect`、`m_GameTime`、`m_GameMoney`、`m_DlgEx`、`_isParBtn`、`_curParEffect`；见 §2.2 的名单），建议与 K6 的退赔动作**同卡处理**，避免同一批名字分两处退。

## §4 29 个未建模段：界面角色初判（inferred）+ 依据 + 下一步通道

> 段偏移/长度取自 #142 §5.2（同一份数据，未改）。「依据」列是本卡现算的写点行与资产串；「初判」是 **inferred**，均给出下一步取证通道。

| # | 段 | 偏移 | 长度 | 构造体 | 本卡依据（写点行 / 资产串） | 界面角色初判（inferred） | 下一步取证通道 |
|---|---|---|---|---|---|---|---|
| 1 | #1 | `0x000000` | 72 | 基类 UIListBox（`sub_43DCD0` 写 vt `0x56AD20`，`UIListBox.json` … | bases 直证：ctor 首调 `sub_43DCD0`@L179531 写 vt `0x56AD20`（`UIListBox.json` binary_size=72） | 基类 UIListBox 段（bases=UIListBox@0 已定谳） | 已由 bases 解释，不需成员 |
| 2 | #11 | `0x027c04` | 60 | ctor 标量块（写 `27C04..27C38`，含 `[27C34h]=-1`） | 写/读点 L179575、L182286 | ctor 标量块（3 组 (0xFFFF,0,0) + [27C34]=-1） | 读 [27C34] 的选择态用法与三组哨兵语义 |
| 3 | #12 | `0x027c40` | 84 | `sub_43D830` 84B 控件 | 写/读点 L179581、L180009、L180010；资产 `UI\Flex\framebar.tga`(L180008) | 未定名 84B 控件（sub_43D830 构造）；资产线索：framebar→滚动条外框 | 读该对象 vtable 槽与 Update 用法；84B 与 #97 的 84B 族同尺寸待裁 |
| 4 | #13 | `0x027c94` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 写/读点 L179586、L180034 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 5 | #14 | `0x027d2c` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 写/读点 L179589、L180123、L180127；资产 `UI\GameMainUI\Communal\Smelt_word.tga`(L180117) | 面板框架/子页容器（UIFrameContainer 152B）；资产线索：Smelt_word→熔炼页标题字 | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 6 | #15 | `0x027dc4` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 写/读点 L179592、L180148、L180152 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 7 | #16 | `0x027e5c` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 写/读点 L179595、L180167、L180171 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 8 | #17 | `0x027ef4` | 152 | `sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`） | 写/读点 L179598、L180185、L180186；资产 `UI\GameMainUI\Communal\EquipTopFrame\TopFrameR.tga`(L180179) | 面板框架/子页容器（UIFrameContainer 152B）；资产线索：TopFrameR→装备页右框 | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 9 | #18 | `0x027f8c` | 164 | `sub_43A160` 164B 文本/脚本控件 | 写/读点 L179601、L180223、L180229 | 文本/脚本控件（164B，sub_43A160 构造，vt 0x56AC4C） | 查 PalScript 绑定（写界 0x9C）与脚本名表 |
| 10 | #19 | `0x028030` | 152 | `sub_4422E0` UIFrameContainer 152B | 写/读点 L179604、L180054、L180055；资产 `UI\Assistant\Smelting\smt_Flag.tga`(L180048) | 面板框架/子页容器（UIFrameContainer 152B）；资产线索：smt_Flag→熔炼页旗标 | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 11 | #20 | `0x0280c8` | 152 | `sub_4422E0` UIFrameContainer 152B | 写/读点 L179607、L180074、L180075；资产 `UI\GameMainUI\Communal\Info.tga`(L180068) | 面板框架/子页容器（UIFrameContainer 152B）；资产线索：Info.tga→说明/提示图标 | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 12 | #21 | `0x028160` | 152 | `sub_4422E0` UIFrameContainer 152B | 写/读点 L179610、L180089、L180090 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 13 | #22 | `0x0281f8` | 152 | `sub_4422E0` UIFrameContainer 152B | 写/读点 L179613、L180104、L180105 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 14 | #23 | `0x028290` | 152 | `sub_4422E0` UIFrameContainer 152B | 写/读点 L179616、L179971、L179973 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 15 | #24 | `0x028328` | 152 | `sub_4422E0` UIFrameContainer 152B | 写/读点 L179619、L179991、L179992；资产 `UI\GameMainUI\Communal\smt_Line.tga`(L179985) | 面板框架/子页容器（UIFrameContainer 152B）；资产线索：smt_Line→熔炼页分隔线 | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 16 | #25 | `0x0283c0` | 152 | `sub_4422E0` UIFrameContainer 152B | 写/读点 L179622 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 17 | #26 | `0x028458` | 1520 | `??_L(0x98,0xA)` 10×152B 容器阵列 | 写/读点 L179628、L180444 | 容器阵列（10×152B，成组框架） | 查 Update/Render 对该阵列的循环上界（步进 0x98）与逐格资产 |
| 18 | #27 | `0x028a48` | 152 | `sub_4422E0` 152B | 写/读点 L179633、L180249、L180250 | 面板框架/子页容器（UIFrameContainer 152B） | 读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制 |
| 19 | #28 | `0x028ae0` | 608 | `??_L(0x98,0x4)` 4×152B 容器阵列 | 写/读点 L179640、L180271 | 容器阵列（4×152B，成组框架） | 同上（4 格） |
| 20 | #29 | `0x028d40` | 1208 | `sub_43DFC0` 1,208B 类（=#93 定名 `UITextListPanel`） | 写/读点 L179644、L180347、L180359 | 可滚动文本列表面板（=#93 定名 UITextListPanel 1,208B） | 引用 #93：6 个切页 case、8×84B 行结构、行数/滚动字段 |
| 21 | #30 | `0x0291f8` | 344 | `sub_43A770` 344B 元素（vt `0x56AC70` 未登记） | 写/读点 L179647、L180470、L180478；资产 `UI\GameMainUI\MUIDialog\Normal\Yes`(L180476) | 可点击元素/按钮（344B 族，vt 0x56AC70 未登记）；资产线索：MUIDialog\Normal\Yes→确认按钮 | 等 #97 K1 给 0x56AC70 定名；元素内 +0x44/+0x50 选中/可用态见 #63 |
| 22 | #31 | `0x029350` | 344 | `sub_43A770` 344B 元素（vt `0x56AC70` 未登记） | 写/读点 L179650、L180496、L182309；资产 `UI\GameMainUI\MUIDialog\Normal\No`(L180502) | 可点击元素/按钮（344B 族，vt 0x56AC70 未登记）；资产线索：MUIDialog\Normal\No→取消按钮 | 等 #97 K1 给 0x56AC70 定名；元素内 +0x44/+0x50 选中/可用态见 #63 |
| 23 | #32 | `0x0294a8` | 344 | `sub_43A770` 344B 元素（vt `0x56AC70` 未登记） | 写/读点 L179653、L180521、L180529；资产 `UI\GameMainUI\Communal\StpCtl\Exit`(L180527) | 可点击元素/按钮（344B 族，vt 0x56AC70 未登记）；资产线索：StpCtl\Exit→共用退出页签 | 等 #97 K1 给 0x56AC70 定名；元素内 +0x44/+0x50 选中/可用态见 #63 |
| 24 | #33 | `0x029600` | 1368 | `sub_4A12F0` UIRoleDialog 1,368B | 写/读点 L179656、L180570 | MUIDialog 风格提示/确认对话框（UIRoleDialog 1,368B） | 引用 #101：mode 三分支、令牌 0xA0002/0xA0003、Token 切 [0x530] |
| 25 | #34 | `0x029b58` | 1368 | `sub_4A12F0` UIRoleDialog 1,368B | 写/读点 L179659、L180606 | MUIDialog 风格提示/确认对话框（UIRoleDialog 1,368B） | 引用 #101：mode 三分支、令牌 0xA0002/0xA0003、Token 切 [0x530] |
| 26 | #35 | `0x02a0b0` | 1368 | `sub_4A12F0` UIRoleDialog 1,368B | 写/读点 L179662、L180639、L182276 | MUIDialog 风格提示/确认对话框（UIRoleDialog 1,368B） | 引用 #101：mode 三分支、令牌 0xA0002/0xA0003、Token 切 [0x530] |
| 27 | #36 | `0x02a608` | 308 | `sub_439030` 308B 类（vt 同 #59 E7 的 308B 族） | 写/读点 L179665、L180545；资产 `UI\GameMainUI\Communal\StpCtl\UnExit.tga`(L180539) | 进度/仪表类控件（308B 族）；资产线索：StpCtl\UnExit→退出页签未激活图 | 引用 #59 E7（真 sizeof=308=0x134）与 0x56AC20 槽体证据 |
| 28 | #37 | `0x02a73c` | 64 | ctor/Update 共用计时状态块（`2A73C/2A740/2A744/2A748/2A74C/2A750`） | 写/读点 L179670、L182095、L182104 | 计时/动画状态块（GetTickCount） | 读 2A73C/2A740/2A744/2A748/2A74C/2A750 六字段的读写点 |
| 29 | #39 | `0x03305c` | 20 | 尾块（Init 写 `3305C/33060/3306C`） | 写/读点 L180126 | 尾块标量（Init 写 3305C/33060/3306C） | 读这三个字段在 Update/OnMessage 的读点 |

### §4.1 段长合计

- 29 段合计 **11220**B（占 `binary_size` 209008 的 5.4%）；其中 152B 容器 **13 段**、容器阵列 2 段（10 连 + 4 连）、1,208B 1 段、344B 3 段、1,368B 3 段、308B 1 段、其余 6 段。

## §5 接入 #139（本类应以什么方式并入）

### §5.1 事实前提

- #139 的五源是 #107（R7 六类）/ #121（CCBRoleState）/ #129（UIScenePanel）/ #135（CCBUIPanel）/ #127（StateUI 方法归属），**MainEquipUI 一个都不在**；#142 也把本类判成「硬违规 0、占位 0、note 0/76」，所以它整类既没进正名批次、也没被任何抽检覆盖。
- 本卡查完后的真实缺口不是「名字违规」，而是三类：**①K6 的 29 条要退赔/重建模；②29 个未建模段没有成员；③全部 76 条没有证据等级**。

### §5.2 建议并入方式与规模估算

建议**扩一类**（新批次 C15「MainEquipUI」），而不是塞进现有任一卡：现有卡都是「按服务名/控件族抽检」，本类的动作是「退赔 + 补成员 + 补等级」，工作量与前置都不同。

| 子卡 | 内容 | 条数 | 写面 | 前置 | 验收口径 |
|---|---|---|---|---|---|
| C15a | K6 退赔：29 成员退回留白/退赔，改 4×99×12B 记录表成员 | 29 | `data/annotations/structs/MainEquipUI.json` | 本卡 §2.1 写点；记录 id 写入路径（§2.3 缺的那条） | check 0 new + loop 四段 rc + L1 不降 + census 不涨 |
| C15b | 29 个未建模段补成员（容器/阵列/面板/元素/对话框/控件/状态块） | 40 | 同上 | 本卡 §4；344B 定名（#97 K1）、1208 定名（#93）、1368 语义（#101）、308 尺寸（#59 E7） | 同上 + 每段至少一条写点直证 |
| C15c | 类型/数组跨度修正（K4 3 条 + K2 5 条） | 8 | 同上 | 本卡 §3 | 同上 |
| C15d | 无据名字处置（K3 10 条 + K5 3 条）+ 76 员补证据等级（等级按类整体补一次，不单独计项） | 13 | 同上 + `data/status/` | 本卡 §3、§2 | 每名要么有访问点、要么退回留白；等级字段齐全 |

**估算规模：90 项**（K6 退赔 29 + 未建模段补成员约 40 + K4/K2 类型 8 + K3/K5 名与等级 13；不含 7 条风格不一致——它们不算违规、不单独开卡）。

口径提示：文中「29 条」一律指**落在 4 张记录表区间内的成员数**；其中**与 StateUI 同名的只有 23 条**，不要把 29 当作同名数引用。
顺序建议：**C15a → C15c → C15b → C15d**。先退赔错的（否则后面补的成员会和 29 条假成员重叠），再修类型，再补段，最后补等级与无据名；C15b 依赖的外部定名卡（#97 K1 / #93 / #101 / #59 E7）若未定，可用 `unsigned char[344]`、`unsigned char[1208]` 保形先落，不阻塞。

## §6 断言表（每次生成重算）

| # | 断言 | 结果 |
|---|---|---|
| 1 | 成员行数=76（实际 76） | ✅ |
| 2 | 76 员 name_note 均为 0（本类历来不用 note 字段） | ✅ |
| 3 | ctor 里 99×12B 记录表 = 4 张（实际 4） | ✅ |
| 4 | 表 #1 尾 0x60C 与下一表起点 0x60C 相接 | ✅ |
| 5 | 表 #2 尾 0xAB0 与下一表起点 0xAB0 相接 | ✅ |
| 6 | 表 #3 尾 0xF54 与下一表起点 0xF54 相接 | ✅ |
| 7 | 第 4 张表尾 = 0x13F8（实际 0x13F8） | ✅ |
| 8 | ctor 内 `mov edx, 0FFFFh` 哨兵值 1 处（实际 1） | ✅ |
| 9 | 落在 4 张记录表区间内的成员 = 29（实际 29） | ✅ |
| 10 | K6 的每条命中都能由记录写循环解释（0 条无法解释） | ✅ |
| 11 | K6 内有命中的成员不超过 4 条（实际 2：0x168、0x170） | ✅ |
| 12 | 记录边界/内部计数之和 = 29 | ✅ |
| 13 | K6 区间成员 = 29（实际 29） | ✅ |
| 14 | 其中与 StateUI 同名 = 23（实际 23） | ✅ |
| 15 | K6 区间内与 StateUI 同名超过半数（23/29） | ✅ |
| 16 | K3 10 条（实际 10） | ✅ |
| 17 | K4 3 条 | ✅ |
| 18 | K5 3 条 | ✅ |
| 19 | #142 §5.2 未建模段 = 29（实际 29） | ✅ |
| 20 | 每个未建模段至少一条直证（写点行 / 资产串 / bases 定谳三者之一；基类段由 bases 直证） | ✅ |
| 21 | 形态分布合计=76 | ✅ |
| 22 | 硬违规 F3/F5/F6/F7 = 0 | ✅ |
| 23 | m_unk_0x 占位 = 0 | ✅ |
| 24 | 76 员证据等级全为 unverified | ✅ |
| 25 | 存在本类方法体 0 命中的成员（68 条，如实列出） | ✅ |
| 26 | 7 条风格不一致项都在成员表里 | ✅ |
| 27 | #139 估算 = 四张子卡条数之和（90） | ✅ |
| 28 | 两栏+第三栏之和 = 76 | ✅ |
| 29 | 三种去向之和 = 76 | ✅ |
| 30 | K3 与 StateUI 同名条数现算 = 6 | ✅ |
| 31 | 未建模段长度合计为正（11220） | ✅ |

断言合计 **31** 条，全部通过。

## §7 边界与只读自证

- 本卡只写 `docs/ui-inventory/`：报告与生成器两个文件。
- 不改注解、不改源码、不跑 `apply/export/codegen/probe/match`；不裁决归属，K6 只给定谳**输入**与缺的证据。
- 行号绑定本卡扫描时的磁盘版本（§0.3 的 sha16）；`MainEquipUI.json` 在工作树里是 #133/#134 落位后未提交的 M，若被改写则重跑生成器即可复现。

