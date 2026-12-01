# R5 命名证据底稿：MagicUI / SaleUI / UIGameFrm 界面与控件清单

- 卡片：#5 `tsk_01M8BX3144K2EYS8PPPJXF`（owner 知微 / mem_ux）
- 日期：2026-11-26
- 用途：给已批准的 R5 轮（结构洞落位战役）准备**界面语义证据**，供 #9（SaleUI 落地）、#7（MagicUI 身份裁决，已 done）、#8（UIGameFrm 第二视图裁决，in_progress）引用
- 范围（按 PMO 2026-11-26 决定收窄）：**SaleUI 全量逐条；MagicUI / UIGameFrm 只给归属初判 + 顶层结构 + 证据缺口**
- ⚠️ **并发变更**：本卡取证期间 #9 于 **2026-11-26 21:29:00** 重写了 `data/annotations/structs/SaleUI.json`（62→55 成员，语义名→A 级池 `m_unk_0x…`），census 21:46 重生成（SaleUI 洞 44,560B→7,684B）。因此 §1.2 的控件级清单按**两版并列**给出（旧语义视图 + 旧视图→新池宿主对齐），偏移与类型以新池为准。
- 只读取证：注解 `data/annotations/`、语料 `asm/pal3/decomp/`、反汇编 `original/PAL3.exe.asm`、生成源 `pal3/src/`、普查 `data/status/struct_holes_20261125.json`

## §0 非命名裁决声明（本底稿的边界）

**本底稿不做命名裁决，也不构成任何 annotation 修改授权。**

- 判定权在 R5 实施卡（#9）与 `check_annotations` / `loop` 门禁；本底稿只提供「这个类/这个成员在界面上是什么」的证据指针与推断等级。
- 底稿里出现的现有成员名（如 `stp_Magic`、`m_ListSaleTitle`）是**被引用对象**，不是被背书的结论；凡等级标 `name` 的一律只表示「现注解如此写」，不表示已验证。
- §1–§3 的界面域判定是**功能域判定**（这段代码驱动哪个界面），不是类身份裁决。类身份已由 #7 定谳（MagicUI = C 合成类 + B 名字嫁接）、#8 在裁（UIGameFrm 是否 g_gamefrm 第二视图），本底稿不重复、不推翻。
- 本底稿未写 annotation、未跑管线、未改生成树（自证见 §5）。

### 推断等级定义（全文统一）

| 等级 | 含义 | 本底稿的最低门槛 |
|---|---|---|
| `code` | 代码直证：指令级序列、调用点、分配点、ctor 写序、跨函数一致的 disp 聚类 | 给 VA / 反汇编行 / 生成源行号 |
| `string` | 字符串直证：资产名、界面文本、路径字面量被某函数引用 | 给 `original/PAL3.exe.asm` 行号 + 被引用函数 VA + 偏移 |
| `name` | 沿用现有命名：注解里已这么叫，无独立证据 | 明确写「仅名字」，并给注解键 |
| `inferred` | 由结构/尺寸/相邻关系推断 | 必写**依据**与**下一步取证方法** |

## §1 SaleUI —— 全量底稿（界面域：PAL3 商店买卖界面）

### §1.1 界面/功能域判定

**结论：SaleUI = 「买卖/交易」界面（玩家与商店之间买入、卖出、讨价还价、装备与消耗品分类列表），不是战斗 UI、不是人物属性 UI。**

证据链（逐条给指针）：

| # | 证据 | 指向 | 等级 |
|---|---|---|---|
| 1 | 资产族 `UI\Assistant\Communal\`：`Buy_Grid.tga` / `BuyFlag.tga` / `Sale_Grid.tga` / `SaleFlag.tga` / `bDicker` / `UnDicker.tga` / `Add` / `Sub` / `UnAdd.tga` / `UnSub.tga` / `Frame.tga` / `ListBoxSelPic.tga` | 买入/卖出两套网格与旗标 + 加/减数量 + **讨价还价（Dicker）** 按钮 + 列表框选中框 = 交易界面控件族 | `string` |
| 2 | 上述串的代码引用点：`sub_45B990`（=SaleUI::InitCombatUI，注解 `methods["0x0045b990"]`）、`sub_45B7A0`（=SaleUI::LoadState）、`sub_46DF40`（未名）、`sub_471590`（pal3_names 记 LineupUI_InitListView，名疑，见 §1.3-E4） | 字符串→函数→SaleUI 方法的三段闭合 | `string` + `code` |
| 3 | 分配点：`original/PAL3.exe.asm:139310` `push 19DB8h ; Size`（105,912），随后 `call operator new` → ctor `0x45A7B0` | 类尺寸 = 0x19DB8，与 `SaleUI.json binary_size=105912` 一致 | `code` |
| 4 | vtable `0x0056B5CC`（注解 `_naming_note`：`~SaleUI` 在 `0x45AE81` 写表；槽 Render `0x43DDF0` / Update `0x46B040` / HideAll `0x43DE40` / OnMessage `0x46B4B0`） | 虚表实例存在 → 有真实对象，不是合成类 | `code` |
| 5 | 交易数据布局（**旧 62 员版名字，新池未再出现该形状**）：`m_SaleData PlayerItem[299][5]@0xa43c`、`m_sort int[299][5]@0x46b4`、`m_ListSelNum[299][5]@0x756c`、`m_Max[299][5]@0x8cc8`、`m_Sum[5]@0xa424`、`m_NotesNull[299][5]@0x13064`、`m_IsEquip uchar[299][5]@0x147c0` | 读法：299×5 的「商品池 × 栏位」二维池（排序键 / 选中 / 上限 / 空标记 / 是否装备），是商店货架与背包格子共用的池模型。**注意**：#9 重写后新池里没有 299×5 的成员，该形状目前只有旧注解视图支持，是否成立需按 ctor 清零循环（旧注记 `rep stosd`）重核 | `name`（形状）+ `inferred`（业务含义） |
| 6 | 交易动作方法：`ConsumeItems 0x46acd0`（消耗/扣除）、`AddItem 0x469d50`、`SetValue 0x461fd0` / `GetValue 0x462220` / `SetRange 0x462080`（夹取范围）、`SetSelectionFlags 0x462120`、`ToggleSlot0..4 0x471220/0x4712d0/0x471380/0x471430/0x4714e0`（五栏位勾选切换） | 增减/选择/合法性判定 = 交易交互动词 | `code`（函数存在与命名来源=注解）+ `name`（动作语义） |
| 7 | 弹窗与角色（旧 62 员版名字）：`m_Msg MUIDialog@0x15d2c`（提示框）、`m_TalkFrame@0x163d8` + `m_entryTalk char[256]@0x16528`（NPC 对话）、`m_3DObj UI3DCtrl@0x16294`（3D 展示物） | 买卖界面标配：提示、掌柜对白、物品 3D 预览 | `name` + `inferred` |

**功能域边界提示（给 #9 落位时防串类）**：`UI\Assistant\Equip\*`（Weapon/Cloth/Hat/Shoes/Adorn）与 `UI\Assistant\Smelting\*` 也被 `sub_45B990` 引用，说明买卖界面内嵌了**装备/熔炼分类页**；它们与 `MainEquipUI`（`CreateFromData 0x49E8E0`、`InitMainEquipUI 0x479890`）共用资产名，**不能**据资产串把 SaleUI 判成装备界面。

### §1.2 控件/子对象清单（两版并列：界面语义视图 vs #9 池重建）

> **版本注记（必读）**：本卡取证期间 #9（R5-SaleUI 首版）于 **2026-11-26 21:29:00** 重写了 `data/annotations/structs/SaleUI.json`（成员 62 → 55，语义名被 A 级池成员 `m_unk_0x…` 取代），census 于 21:46 重生成，SaleUI 洞从 **44,560B 降到 7,684B**（`data/status/struct_holes_20261125.json` 现读数：3 洞 / 7,684B）。
> 因此本节分两块：**A 块 = 界面语义视图**（旧 62 员版的控件清单，回答「这个界面有哪些控件」，**偏移与类型不可直接回贴**）；**B 块 = 旧视图 → 新池宿主对齐**（本卡实算，给 #9 判断哪些语义可继承、哪些必须弃）。

#### A. 界面语义视图（旧 62 员版；等级按旧注解+语料）

来源列：`ann`=旧注解 known_members；`corpus`=语料成员访问；`ctor`=构造/分配点。

**A1 窗口骨架与边框**

| 旧偏移 | 名字 | 类型 | 来源 | 界面语义等级 | 说明 |
|---|---|---|---|---|---|
| 0x48/0x4c | `bkWidth`/`bkHeight` | int ×2 | ann+ctor | `code` | **新池仍保留为 A 级**（ctor `0x45A7F6` 写 800 / `0x45A7FD` 写 600）→ 窗口 800×600 |
| 0x50 | `buf` | char[256] | ann+corpus | `code`（访问） | 12 方法命中 |
| 0x150 | `remarkbuf` | char[256] | ann+corpus | `code`（访问） | 文件名/备注缓冲 |
| 0x15384 | `m_Frame` | UIStatic | ann+ctor | `name` | 外框 |
| 0x15424 | `m_FrameBar` | UIFlexBar | ann | `name` | 无独立证据 |
| 0x15478 | `m_Flag` | UIStatic | ann | `name` | 无独立证据 |
| 0x15518/0x155b8/0x15658/0x156f8 | `m_OutFrameT/R/L/B` | UIStatic ×4 | ann | `name` | 四边外框；stride 实测 160 |
| 0x15798 | `mb_Exit` | UIButton | ann+corpus | `code`（访问） | 退出按钮 |
| 0x158f0 | `m_ExitRc` | tagRECT | ann | `name` | 退出按钮 rect（推断） |

**A2 列表、标题与网格**

| 旧偏移 | 名字 | 类型 | 来源 | 界面语义等级 | 说明 |
|---|---|---|---|---|---|
| 0x16cf0 | `m_ListSaleTitle` | UIStatic | ann+corpus | `name` | 卖出列标题（命名依据：`Sale_Grid.tga` 同族） |
| 0x16d90 | `m_ListEquipTitleRc` | tagRECT | ann+corpus | `name` | 装备列标题 rect |
| 0x16da0 | `m_Icon` | UIStaticRM[5][5] | ann+corpus | `name`（形状不成立，见 B 块） | 25 格图标位 |
| 0x17ffc | `m_ListFrame` | UIStatic | ann | `name` | 列表容器框 |
| 0x1809c | `m_ScrollHB` | UIFlexBar | ann | `name` | 横向滚动条 |
| 0x1813c | `m_ListGrid` | UIStatic[14] | ann+corpus | `name`（形状不成立） | stride 实测 160（2240/14 整除） |
| 0x189fc | `m_ListRc` | tagRECT | ann | `name` | 列表区 rect |
| 0x18a0c | `ml_ResumeList` | UIListBox | ann+corpus | `name`（类型被池证据否证） | 恢复品列表 |
| 0x18f18 | `ml_TreasureList` | UIListBox | ann+corpus | 同上 | 宝物列表 |
| 0x19424 | `ml_AttackList` | UIListBox | ann+corpus | 同上 | 攻击/战斗道具列表 |
| 0x18f14/0x19420/0x1992c | `ResumeNum`/`TreasureNum`/`AttackNum` | int ×3 | ann+corpus | `name` | 各列表条目数 |

**A3 角色栏与页签**

| 旧偏移 | 名字 | 类型 | 来源 | 界面语义等级 |
|---|---|---|---|---|
| 0x159a4 | `m_Role` | UIStatic[5] | ann+corpus | `name`（跨度装不下，见 B） |
| 0x15cc4 | `m_RoleRc` | tagRECT[5] | ann | `name` |
| 0x15d14–0x15d20 | `RoleX`/`RoleY`/`HeadW`/`HeadH` | int ×4 | ann | `name` |
| 0x15d24 | `m_Is` | uchar[5] | ann | `name` |
| 0x16628 | `m_btn` | UIButton[5] | ann+corpus | `name`（stride 1720/5=344 与 UIButton 一致，旧注解里唯一自洽的大数组） |
| 0x16ce0 | `m_TabRc` | tagRECT | ann | `name` |
| 0x250 | `m_SelNum` | int | ann | `name` |

**A4 交易数据与状态（这块不依赖旧偏移，见 §1.1-E5/E6，形状来自方法体访问）**

`m_data st_Manager@0x254`、`m_inventory Inventory(40B)@0x488`、`m_reoccupy Reoccupy@0x4b0`、`dwWeaponWU int@0x4c0`（13 方法高频访问）、5 张 299×5 池表（`m_Sort`/`m_ListSelNum`/`m_Max`/`m_NotesNull`/`m_IsEquip`）+ `m_SaleData PlayerItem[299][5]` + `m_TempData[158]` + `m_Sum[5]`、`m_bNGHS`/`m_bWPXS int@0xf1b8/0xf1bc`、`_isCreatable uchar@0xa438`、`m_TempIsEquip@0x14d97`。等级：`code`（池形状与高频访问）/`inferred`（业务含义）。

**A5 其他子对象**：`m_ani UIAnimateCtrl@0x15900`、`m_Msg MUIDialog@0x15d2c`、`m_3DObj UI3DCtrl@0x16294`、`m_TalkFrame@0x163d8`/`m_Ready@0x16478`（UIStatic）、`m_ReadyRc@0x16518`/`m_FlagRc@0x163c8`（tagRECT）、`m_entryTalk char[256]@0x16528`。等级：`name`（仅 `m_Msg`/`m_3DObj` 有语料访问 → `code` 访问级）。

#### B. 旧视图 → 新池宿主对齐（本卡实算，2026-11-26 22:0x 读当前注解）

方法：取当前 55 员池的成员边界（以相邻成员起点为跨度），把 A 块 34 条旧视图的偏移与推测尺寸投上去，判断「装得下 / 装不下」。

| 旧视图 | 旧偏移 | 推测尺寸 | 新池宿主 | 宿主跨度 | 装得下？ |
|---|---|---|---|---|---|
| m_Frame / m_FrameBar / m_Flag / m_OutFrame×4 / mb_Exit / m_ExitRc / m_ani | 0x15384–0x15900 | 152–344 | `m_unk_0x14618` | 0x14618–0x15B30（5400B）**CCBResultWindow[30]** | 是 |
| m_Role | 0x159a4 | 760 | 同上 | 同上 | **否（超 364B）** |
| m_RoleRc / m_Is / m_Msg / m_3DObj / m_FlagRc / m_TalkFrame / m_Ready / m_ReadyRc / m_entryTalk / m_btn / m_TabRc | 0x15cc4–0x16ce0 | 5–1720 | `m_unk_0x15b30` | 0x15B30–0x16D00（4560B）**UIFrameContainer[30]** | 是 |
| m_ListSaleTitle | 0x16cf0 | 152 | 同上 | 同上 | **否（超 136B，正好跨界到下一段）** |
| m_ListEquipTitleRc | 0x16d90 | 0 | `m_unk_0x16d00` | 0x16D00–0x16DB0（176B）uchar[176] | 是（仅 1 字段） |
| m_Icon | 0x16da0 | 4500 | 同上 | 176B | **否（超 4484B）** |
| m_ListFrame / m_ScrollHB | 0x17ffc/0x1809c | 152/0 | `m_unk_0x17a9c` | 0x17A9C–0x18254（1976B）**UIFrameContainer[13]** | 是 |
| m_ListGrid | 0x1813c | 2128 | 同上 | 1976B | **否（超 1848B）** |
| m_ListRc | 0x189fc | 0 | `m_unk_0x189a4` | 0x189A4–0x18B38（404B）uchar[404] | 是 |
| ml_ResumeList | 0x18a0c | 1288 | 同上 | 404B | **否（超 988B）** |
| ResumeNum | 0x18f14 | 4 | `m_unk_0x18e70` | 0x18E70–0x18FDC（364B）uchar[364] | 是 |
| ml_TreasureList | 0x18f18 | 1288 | 同上 | 364B | **否（超 1092B）** |
| TreasureNum | 0x19420 | 4 | `m_unk_0x19414` | 0x19414–0x1956C（344B）uchar[344] | 是 |
| ml_AttackList | 0x19424 | 1288 | 同上 | 344B | **否（超 960B）** |
| AttackNum | 0x1992c | 4 | `m_unk_0x1981c` | 0x1981C–0x19974（344B）uchar[344] | 是 |

**B 块结论（给 #9）**
1. **27/34 条旧视图落在某个新池成员跨度内**，但「装得下」**不等于**名字对：这些宿主里有 4 个是同类数组（`CCBResultWindow[30]`、`UIFrameContainer[30]`、`UIFrameContainer[240]@0x66f4`、`UIFrameContainer[13]`），说明旧名把「某数组的第 N 个元素」当成了独立控件。
2. **7 条旧视图装不下自己的宿主**：`m_Role`（超 364B）、`m_ListSaleTitle`（超 136B）、`m_Icon`（超 4484B）、`m_ListGrid`（超 1848B）、`ml_ResumeList`（超 988B）、`ml_TreasureList`（超 1092B）、`ml_AttackList`（超 960B）。这 7 条的**类型+形状**在池证据下不成立。
3. 其中 `ml_*List` 三段的当前证据是 dtor 侧 `?Destroy2@UICaption`（段长 344/364/360B），指向 **UICaption** 而非 `UIListBox(72B)`；`m_Icon` 段的当前证据只有 176B 的 `uchar[176]`（A 级 ctor 写 0x16D00/0x16D…），装不下 25×180 的图标网格。⇒ 三列表与图标网格的**真实起点不在此处**，需按新池的 A 级构造点重找。
4. **可继承的语义（不需要偏移）**：界面域判定（§1.1）、800×600 窗口尺寸（A 级）、299×5 交易池模型（形状）、买卖双列 / 讨价还价 / 三分类列表 / 五角色栏 / 五页签的**功能存在性**（来自资产串与方法名）。
5. **不可继承**：A 块所有具体偏移与控件类型（尤其上表 7 条 + 4 个数组宿主里的「第 N 元素」名）。

### §1.3 SaleUI 证据缺口（更新版）

- **E1（已被 #9 闭合，保留记录）**：原 23 洞 / 44,560B（`0x4c4–0x46b4` 16,880B 等）。现读数 **3 洞 / 7,684B**（census 21:46 重生成）。本底稿不为残留 3 洞提供成员语义。
- **E2（形状互斥，已升级为缺口）**：`m_Icon` 原判 `UIStaticRM[5][5]` 需 4500B，宿主只有 176B → 图标网格真实位置未知。下一步：在 `0x14618–0x19974` 区段按 `UIStaticRM(180B)` 的 A 级构造点（`?ctor@UIStaticRM`）扫描起点，或确认图标位其实是 `UIFrameContainer[240]` 里的元素。
- **E3（类型互斥，已升级）**：`ml_*List` 三段现证据指向 `?Destroy2@UICaption`（344/364/360B 段），与 `UIListBox(72B)`、旧 stride 1288 都不符。下一步：取这三段的 ctor 调用（`??0UICaption`?）与 `UIListBox` 真身尺寸，二者只能留一个。
- **E4（引用归属存疑）**：`sub_46DF40`（无名）与 `sub_471590`（pal3_names 记 `LineupUI_InitListView`）都引用买卖资产串；`Sale_Grid.tga`/`SaleFlag.tga` 仅由 `sub_471590` 引用。→ `sub_46DF40` 取 ecx 定类；`sub_471590` 名字与「引用卖列网格」矛盾，需复核。
- **E5（旧注解遗留的 20 条 `_misattrib_evidence`）**：#9 重写后 methods 仍 29 条、misattrib 注记仍在（如 `InitColumnWidths max_offset=383296>class_size=111488`）。属方法归属/类型未定，本底稿不裁决。
- **E6（新）**：新池 55 员里仍有 1 条 `unverified`（`buf char[256]@0x50`，source 自述「既有成员，本轮未取得二进制证据」），其余 54 条 A 级。→ #9 收尾时按验收口径给 `buf` 补证据或降级处理。
- **E7（新，跨卡）**：`bkWidth/bkHeight=800×600` + 窗口族布局，与 UIGameFrm 的 `pRect{0,0,800,600}`（`InitUIComponents` 体）一致 ⇒ 整个 UI 按 800×600 设计，可作为各面板 rect 取值的边界约束。

## §2 MagicUI —— 归属初判 + 证据缺口（不做逐条盘点）

### §2.1 归属初判

**已由 #7 定谳，本底稿引用不重复：`MagicUI` = C 合成类（无实例）+ B 名字嫁接（14 个方法分属 4 个 RoleStatePanel 槽对象与 2 个其它类）。** 依据见 `docs/specs/2026-11-26-r5-magicui-identity-verdict.md` §0：267,300 是末成员推导值（`0x413d4 m_parRc tagRECT[5]` + 0x50），`.text` 无 `$0x41424` 立即数、无 ctor、`.rdata/.data` 对 14 个方法地址零 dword 引用。

**因此本类的「界面域判定」只能对『这套函数/成员区驱动哪个界面』下结论，不能对『哪个对象拥有它们』下结论：**

**功能域 = 主界面（GameMainUI）的魔法/技能页与页签切换中枢。**
- 资产串：`UI\GameMainUI\Magic\Skill_Grid.tga`（`original/PAL3.exe.asm:536958` 表项 `off_56C4D0`，xref `sub_48A390+121` 与 `sub_48D5D0+8D8`）、`Magic_Grid.tga`（`sub_48A390+27A`）、`Com_Grid.tga`（`sub_48A390+E26`）→ `sub_48A390` = 注解 `InitUILayout`。等级 `string`+`code`。
- 另一引用点 `sub_48D5D0` 一口气引用 20 个 Magic 资产（Frame/ListFrame/Info/xs + Skill/Feng/Lei/Shui/Huo/Tu/Suang/Combo 及 *2 变体），pal3_names 记其名为 `CameraCtrl_CreateCameraUI`（**名字可疑**：与 20 个魔法面板资产不符，且紧邻 MagicUI 方法 0x48A010/0x48B8F0）。等级 `string`，归属 `inferred`。→ 见 §2.3-G1。
- 页签方法族：`SelectTab3/4 0x484ed0/0x484ef0`、`SelectSubTab3/4 0x48a350/0x48a370`、`SelectBigMapTab3/4 0x494620/0x494640`、`SelectXJTMTab3/4 0x49e8a0/0x49e8c0`；调用点 `pal3/src/Misc/RoleStatePanel.cpp:302-305` 与 `:311-314`、`325-328`、`334-335` 把同一页签动作**扇出到 4 个面板**（`m_pSubTabPanel`→SelectSubTab3、`m_pMainPropUI`→SelectBigMapTab3、`m_pEquipUI`→SelectXJTMTab3、`m_pTabPanel`→SelectTab3）。等级 `code`。
- `InitUILayout(nVal)` 体首行 `MainPropUI::SetPage((MainPropUI *)this, 1u)`，随后 `switch(nVal)` 分页刷新 5 个角色槽 / 8 个 `m_parRainbow` / 4 个 `m_btnPar` 并创建 7 系技能网格；调用点 `pal3/src/Render/RenderTarget.cpp:419` `InitUILayout(7)`、`:1239` `InitUILayout(v9)`。等级 `code`（体）+ `name`（`SetPage` 的接收者类型）。**这条只说明「这套槽位属某个 MainPropUI 系面板」，不构成身份裁决。**

### §2.2 已知顶层结构（只给分区，不逐条）

| 分区 | 范围 | 内容 | 等级 |
|---|---|---|---|
| 页签按钮族 `stp_*` | 0xa8d8–0xb3c4（13 项） | BarL/BarM/BarR + State/Magic/Equip/Prop/BattleArray/TaskBook/System/Exit/Effect | `name`（**同一 13 名块在 7 个类里各出现一次、偏移各不同**，见 §2.3-G3） |
| 主界面 HUD | 0xa5e0–0xb8cc | `m_TimeMoney`(UIStatic)、`m_Frame`、`m_OutFrame[T/R/L/B]`、`m_title[4]`、`m_GameTime`、`m_GameMoney` | `name`（`m_title` 的 stride 实测 608/4=152 = UIStatic 尺寸，`code` 支持数组形状） |
| 7 系技能列表 `ml_*` | 0x3366c–0x359ec | Spe/Feng/Lei/Shui/Huo/Tu/Suang，步长统一 **1288**（0x508） | `code`（步长）/`name`（七系命名） |
| 角色与对话框 | 0x2c550–0x2d898 | `m_Dlg`/`m_Msg`(MUIDialog)、`m_DlgMsg`、`m_ListFrame`、`m_Remark*`、`m_UnCom`、`m_Role m_RoleState[5]@0x2d930` | `name` |
| 粒子/动画区 | 0xbecc、0x1c1cc、0x35ad4、0x3b754、0x2d024 | `m_btnPar[16][7]`、`m_btnPar2[16][7]`、`m_parRainbow[8][5]`、`m_parRise[8][5]`、`m_Animate[5]` | `name` |
| 顶部框 | 0x359a4 / 0x35a3c | `m_TopFrame` / `m_TopFrameXS` | `name` |

### §2.3 MagicUI 证据缺口

- **G1**：`sub_48D5D0` 的真实身份未定（引用 20 个 Magic 资产却被记名 `CameraCtrl_CreateCameraUI`）。→ 下一步：取该函数体的 `this->` 成员集与 vtable 写入，再对表；方法：`python3 tools/...`/IDA 反编译 `sub_48D5D0`，统计 `this+disp` 是否落在某个已知面板类尺寸内。
- **G2**：本类 76 成员里 **62 个 `zero_access`、75 个 `unverified`**，14 个方法 **100% unverified**，其中 4 个带 `_misattrib_evidence`（`ProcessInput max_offset=215196>class_size=4280`、`RefreshAndLayout 205784>4088`、`InitUILayout 249552>4088`、`UpdateViewListItems 248268>4088`）。→ 缺的是「方法体 disp 落在哪个类尺寸内」的归属证据；方法：逐函数跑 `audit_attribution_evidence.py`。
- **G3**：`stp_*` 13 名块在 7 类重复（MainPropUI 0x798 起、MainEquipUI 0x720 起、StateUI 0x4b8 起、TaskBookUI 0x2e8 起、LineupUI 0x530 起、SwordUI 0x5ce8 起、MagicUI 0xa8d8 起）。→ 说明这是「每个主面板各自一份顶栏」的模板，**名字级沿用**；要升到 `code` 级须做「各面板各自的 tab 创建点」取证（每类至少一个 `CreateFromTemplate` 串引用）。
- **G4**：`0x25d8–0xa544` 32,620B 是全类最大洞，且正好落在 HUD 区之前。→ #7 判 C 后该类条目应整体删除，此洞**不建议**再投入；若 #7 结论被推翻（保留聚合体），需要先做「267KB 是否真是单一对象」的分配点取证（当前 0 处）。
- **建议**：按 #7 结论（C+B）走「删类 + 方法迁改」，本类**不必**再展开逐条盘点；若后续要保留某个真实类（如 353,840B 的 `SelectSubTab` 宿主），应新开取证卡从该类自己的分配点做起。

## §3 UIGameFrm —— 归属初判 + 证据缺口（不做逐条盘点）

### §3.1 归属初判

**功能域 = 游戏主框架窗口（`g_gamefrm`）：模式切换中枢 + 场景装载 + 子对象族。** 是否「g_gamefrm 内存第二视图」由 #8 裁决，本底稿只给界面证据。

| # | 证据 | 指针 | 等级 |
|---|---|---|---|
| 1 | 全局锚 `g_gamefrm @0x00db9fd0` 类型 UIGameFrm、category `anchor_object`，source 记「type定谳20261120: UIGameFrm（类改名裁定+38 调用点 this 直证）」 | `data/annotations/globals.json["0x00db9fd0"]` | `code`（38 调用点） |
| 2 | 同类名证据：实例名 `g_gamefrm`（game frame）+ `UI\*Frm` 命名族 + 旧 patch 注 `PAL3patch:UIGameFrm*` | `data/annotations/structs/UIGameFrm.json` note | `name` |
| 3 | vtable `0x0056B094`：ShowClipped `0x445e70` / Render `0x44f5b0` / Update `0x44f4c0` / HideAll `0x44f430` / Create `0x445b90` / scalar_dtor `0x44f030` / OnMessage `0x445d10` | 注解 `vtables`；`UIGameFrm_*` 语料 11 个文件 | `code` |
| 4 | 子对象创建链（见 §3.2 表）：`InitUIComponents 0x44f130` 一次创建 9 类子对象 | `asm/pal3/decomp/UIGameFrm_InitUIComponentsvoid_0044f130.json`；生成源 `pal3/src/Misc/UIGameFrm.cpp:119-189` | `code` |
| 5 | 场景/模式方法：`Load 0x44f610`、`SetMode 0x44f8a0`、`GetMode 0x44ff60`、`HideAll 0x44f430`、`Render 0x44f5b0` | 注解 methods + 语料 | `code`（存在）/`name`（语义） |

### §3.2 顶层结构：`InitUIComponents` 的子对象创建链（这张表是可用证据）

`UIGameFrm::InitUIComponents`（0x44f130，763B）体与生成源逐行对齐（`pal3/src/Misc/UIGameFrm.cpp` 行号）：

| 偏移 | 子对象 | 创建方式 | 生成源行 | 等级 |
|---|---|---|---|---|
| +0x6E10（`m_pGameObj`） | NavFaceLayer（2864B = 0xB30） | `operator new(0xB30)` → ctor → `this->m_pGameObj = v3`；随后 `PropUI::Init(v3)` | :119-128 | `code` |
| +0x6E14（`m_nMode`） | RoleStatePanel / EquipUI（176,256B = 0x2B080，与 `original/PAL3.exe.asm:122423 push 2B080h` 一致） | `operator new(0x2B080)` → `RoleStatePanel::InitUI()` → `this->m_nMode = (int)inited`；`EquipUI::Init()` | :129-138 | `code` |
| +0x6E18（`m_pGameObjB`） | UITitle_YXXX（3832B = 0xEF8） | `operator new(0xEF8)` → `UITitle_YXXX::Create` → `m_pGameObjB = v12`；`UITitle_YXXX::Init` | :149-158 | `code` |
| +0x38D0（`m_aItemData`） | 6 × UIEmote（步长 568） | 循环 `v14=6`：`UIEmote::InitItems((UIEmote*)p_m_aItemData, this)`，`p_m_aItemData += 568` | :163 | `code` |
| +0xF40 | CJ_FindFile | `CJ_FindFile::Create((CJ_FindFile*)(&m_bDialogActive+75), 1001, &pRect, 0, tex)`（0xEF5+75） | :170 | `code` |
| +0x290 | UIRoleSelectDialog | `UIRoleSelectDialog::CreateDialog((UIRoleSelectDialog*)(&m_bSceneActive+3), 1011, ...)`（0x28D+3） | :187 | `code` |
| +0x164 | UIDialog | `UIDialog::Init((UIDialog*)&this->m_nSaveSlot, this)` | :189 | `code` |
| +0x11F0 | UITitle（InitRoles） | `UITitle::InitRoles((UITitle*)(&m_nUIColorMode+140), this)`（0x1164+140） | — | `code` |
| +0x860 起，步长 352 | UIDialog × N | 循环 `UIDialog::Create(v16, 1002, 180, 50, this, aUiDlgHeadbkTga)`，起点 `&m_bAnimLoop+304`，until `g_RoleSystemArrayEnd` | — | `code` |

**另**：全局切片对象与上述偏移互证（不是独立分配）——`g_UIListBoxDlg @0x00dba260`（=+0x290）、`g_UISceneMapDlg @0x00dbaf10`（=+0xF40）、`g_CCBEditorInst @0x00dbb364`（=+0x1394），`binary_size` 分别 1208 / 1012 / 9624，且前两条 `overlaps_with: g_gamefrm`。

### §3.3 UIGameFrm 证据缺口

- **G5（成员语义与子对象类型冲突，最常见的一类）**：`m_pGameObj`/`m_nMode`/`m_pGameObjB` 的**名字**说「对象/模式/对象」，但创建链说明它们分别是 **NavFaceLayer* / RoleStatePanel* 的指针位 / UITitle_YXXX***。→ 下一步：按 #8 判「第二视图」时，先确认这三个字段是「指针」还是「内嵌区首地址」；方法：取三处的写入宽度（`mov [this+0x6E10], eax` = 4B 指针 vs 内嵌拷贝）。
- **G6（0x1394 归属矛盾）**：注解 `_subclass_verdict` 记「dtor 0x44f050 清理 0x1394 = UITitle（9236B）」，`globals.json` 记 `g_CCBEditorInst @0x00dbb364`（= +0x1394）类型 `CCBEditor`、`binary_size 9624`。两个尺寸（9236 vs 9624）与两个类名互斥。→ 下一步：读 dtor 0x44f050 在该偏移上实际调用的 dtor 地址，再对 vtable；方法：`UIGameFrm_UIGameFrm_0_0044f030.json` 与 `0x44f050` 反汇编交叉。
- **G7（27,916B 洞）**：`0x42d4–0x6e10` 11,068B 等 37 洞。本底稿**不**填；#8 若判「第二视图」，这些洞多半属切片对象（`g_UISceneMapDlg` 17 处引用 / `g_UIListBoxDlg` 29 处 / `g_CCBEditorInst` 1 处），应按对象切而非按字段填。
- **G8（本类 63 成员仅 1 条 A 级）**：`m_pItemArray int[13]@0x8ac`（source 记 `InitItems memset32 count 13`）。其余 62 条 `unverified`，方法 11 个里 4 unverified / 2 verified / 3 A / 2 chain_unified。→ 逐条盘点前需要「init 写序 + dtor 拆序」双证据，成本高于本卡预算（PMO 已裁定不展开）。

## §4 跨类证据缺口汇总（按「缺口类型」而不是按类）

| # | 类型 | 对象 | 下一步取证方法 | 阻塞谁 |
|---|---|---|---|---|
| X1 | 类身份（无实例） | MagicUI 267,300B | 已由 #7 判 C+B；等实施卡 | #7 已完成，等实施 |
| X2 | 第二视图判定 | UIGameFrm 27,916B | #8 正在做：引用面 17/29/1 + 写者 imm32/stride | #8 |
| X3 | 类型尺寸互斥（**已部分被 #9 池证据取代**） | `UIListBox=72` vs 旧步长 1288（现证据指向 `?Destroy2@UICaption` 344/364/360B 段）；`UIStaticRM=180` vs `m_Icon` 需 4500B 但宿主仅 176B；`UIStatic=152`(MagicUI) vs 160(SaleUI) | 读 ctor 调用点名（`??0UICaption` / `??0UIListBox`）定真身 + IDA UDT 读 sizeof | #9 收尾 + MagicUI 若保留时 |
| X4 | 方法归属越界 | SaleUI 20 条 `_misattrib_evidence`；MagicUI 4 条 | `audit_attribution_evidence.py` + 取调用点 ecx | #9 / 后续卡 |
| X5 | 引用函数无名/名疑 | `sub_46DF40`（无名）、`sub_48D5D0`（名 CameraCtrl_* 疑）、`sub_471590`（名 LineupUI_* 疑） | 反编译取 `this+disp` 与 vtable 写点 | R6 可能 |
| X6 | 方法语义=名称级 | MagicUI 14 方法 100% unverified；SaleUI 25/29 unverified | 需要「体语义 + 调用点上下文」两证据 | 后续卡 |

## §5 未做的事（自证）

- 未写任何 annotation：`git status --short data/annotations/` 为空（或只有并发成员卡的改动，非本卡写入）。
- 未跑管线：本卡只跑过只读命令（`ls` / `grep` / `python3` 解析 JSON 与 asm / `sort` / `census` 读数引用），未运行 `pipeline/cli.py` 的任何子命令，也未跑 `apply/export/codegen/probe/match`。
- 未改生成树：未编辑 `pal3/src/` 下任何文件；`git status --short pal3/src` 与 `git status --short asm/pal3` **均为 0 行**（取证期间 21:0x–21:5x 有并发卡跑 loop 重渲出这些文件，mtime 变但内容无 diff —— 本卡未写入）。
- 未写 `data/status/`：census 只引用现有 `data/status/struct_holes_20261125.json`（2026-11-26 生成：201 类 / 1142 洞 / 1,275,908B）。
- 本卡唯一写面：本文件 `docs/ui-inventory/2026-11-26-r5-ui-inventory.md`（+ 由 mkdir 产生的目录）。

## §6 复现指针（每条都能重跑）

```bash
# 1) 类尺寸与成员（注解）
python3 -c "import json;d=json.load(open('data/annotations/structs/SaleUI.json'));print(d['binary_size'],len(d['known_members']),len(d['methods']))"

# 2) 资产串 → 引用函数（asm 数据段 XREF 注释）
grep -n "Buy_Grid\|SaleFlag\|UnDicker" original/PAL3.exe.asm | head

# 3) 字符串标签 → 引用点（表项行）
sed -n '536945,536975p' original/PAL3.exe.asm

# 4) 分配点
grep -n "push    19DB8h" original/PAL3.exe.asm

# 5) 洞清单（只读引用，不写 data/status）
python3 -c "import json;d=json.load(open('data/status/struct_holes_20261125.json'));[print(c['cls'],c['size'],len(c['holes']),c['hole_bytes']) for c in d['classes'] if c['cls'] in ('MagicUI','SaleUI','UIGameFrm')]"

# 6) 子对象创建链（生成源）
sed -n '110,195p' pal3/src/Misc/UIGameFrm.cpp

# 7) 页签扇出（生成源）
sed -n '298,340p' pal3/src/Misc/RoleStatePanel.cpp

# 8) 当前 SaleUI 池成员边界（B 块对齐的输入）
python3 -c "
import json
d=json.load(open('data/annotations/structs/SaleUI.json'))
ms=sorted((int(k,16),v['name'],v.get('type')) for k,v in d['known_members'].items())
size=d['binary_size']
for i,(o,n,t) in enumerate(ms):
    nxt=ms[i+1][0] if i+1<len(ms) else size
    print(hex(o),hex(nxt),nxt-o,n,t)
"
```

## §7 给下游卡的一句话结论

1. **给 #9（SaleUI 落地）**：界面域判定（商店买卖界面）与功能清单（§1.1 + §1.2 A 块）可直接用；但 **A 块的具体偏移/类型不可回贴到新池**——B 块实测 34 条旧视图里 7 条装不下自己的新池宿主（m_Role/ m_ListSaleTitle / m_Icon / m_ListGrid / ml_ResumeList / ml_TreasureList / ml_AttackList），4 个宿主是同类数组（CCBResultWindow[30]、UIFrameContainer[30]/[240]/[13]）。可继承的只有：功能存在性 + 800×600 + 299×5 池形状；具体控件需在新池上按 ctor 点重取。
2. **给 #7（已完成）**：本底稿独立得到与裁决一致的方向——MagicUI 这套槽位的运行时主人是 MainPropUI 系面板（`InitUILayout` 体首行 `MainPropUI::SetPage((MainPropUI*)this,1)`），MagicUI 头名只提供名字。
3. **给 #8（UIGameFrm 裁决）**：`InitUIComponents` 的创建链（§3.2）可作「子对象区 vs 字段」的判据；`+0x1394` 存在 UITitle(9236B) vs CCBEditor(9624B) 的**注解内部矛盾**（G6），建议裁决时显式覆盖这一条。
