# SwordUI 四个未名尺寸族（344B/556B/1208B/40B）类身份与语义取证（#94）

> **一句话结论**：四族里 **2 族本来就有类名**（556B=`PurgeEffect` 428B、40B=`Inventory` 40B，注解已登记、只是落位时按几何写了 `unsigned char[N]`）、**1 族由 #93 刚定名**（1208B=`UITextListPanel`），**只有 344B 族是真未名**——表 `0x56AC70` 在注解库里没有任何类登记，它是「分帧贴图按钮」（基类 UIWnd + 68B 贴图数组子对象 + 3~4 帧贴图 + 128B 标题缓冲），SwordUI 里 34 个实例全部是这一族。

## §0 口径与只读声明

- **段口径**：#70 §1 的 78 段（`docs/ui-inventory/2026-11-27-swordui-ui-semantics.md` 逐行解析，脚本断言 78 行、首尾相接、Σ=402,824）。
- **族口径**：段的构造器 + 形态列判族；元素数取该段「实例」列（单对象 1 / `??_L` 数组为元素数）。
- **元素尺寸**：取元素 ctor 的**写偏移上界**与数组步长（两条独立证据，见 §2–§5），不沿用别卡记忆。
- **四级标注**：`A`=指令+资产串双证；`A-`=指令直证（结构/数量/偏移）；`B`=指令+名字线索；`C`=仅几何。
- **不做的事**：不裁决类名归属（只给候选）、不改 `data/annotations/`、不跑 `pipeline/cli.py`。

## §1 四族总表

| 族 | 元素 ctor（asm 行） | 写哪张 vtable | 元素尺寸证据 | 元素数 | 段（#70 段号） | 角色判定 | 语义名候选 | 级 |
|---|---|---|---:|---:|---|---|---|---|
| 344B | `sub_43A770`（L91303） | 0x56AC70 | ctor 最高写 `+0xD4`+128B rep stosd ⇒ 0x154；数组步长 0x158=344 | 34 | 10、11、12、13、14、15、16、17、18、34、35、37、40、43、44、48、70、71、72、73、74、75 | 分帧贴图按钮（图文按钮） | `UIImageButton`（分帧贴图按钮） | A- |
| 556B | `sub_4A6730`（L243867） | —（无表，数据对象） | 两个 gbImage2D(200B) @+4/@+0xCC + 尾字段 @+0x1A8 ⇒ 0x1AC=428（注解一致） | 1 | 45 | 提纯（purge）特效对象 | 沿用 `PurgeEffect`（不新起名）；段多出的 128B 单列待核 | B |
| 1208B | `sub_43DFC0`（L96953） | 0x56AD40 | ctor 最高写 `+0x4B4` dword ⇒ 0x4B8=1,208；数组步长 0x4B8（#93） | 6 | 59、60、61、62、63、64 | 文本列表面板 | 沿用 `UITextListPanel`（#93 结论，不另起名） | A- |
| 40B | `sub_40CC60`（L18251） | —（无表，数据对象） | ctor 写至 `+0x24` dword ⇒ 0x28=40（注解一致） | 1 | 76 | 背包数据对象（非控件） | 沿用 `Inventory`（不新起名） | B |

段长合计（含各段尾部未归类字节）：344B 族 11996 B / 556B 556 B / 1208B 族 7264 B / 40B 40 B；四族占 30 行段。

## §2 344B 族（唯一真未名族）

### 2.1 类身份：表 `0x56AC70` 无任何注解类登记

- ctor `sub_43A770`（L91303）：`call sub_445AA0`（基类 UIWnd）→ `lea ecx,[esi+74h]` + `call sub_445EA0`（L91327，68B 子对象零初始化）→ `mov [esi+60h],0` / `[esi+0C4h]=0` → `mov dword ptr [esi], offset off_56AC70`（L91334）→ `[esi+0CCh]=1` → `lea edi,[esi+0D4h]` + `rep stosd`(ecx=20h=128B)（L91336）→ `[esi+48h]=[esi+4Ch]=1.0f`、`[esi+0D0h]=1`。
- dtor `sub_43A810`（L91384）复写同表，随后 `call sub_43AB00`（Destroy）、`lea ecx,[esi+74h]` + `call sub_445EC0`（子对象 dtor）、`??1ios_base`（基类 dtor）⇒ 结构闭合。
- **表 `0x56AC70` 八槽**（L535638）：`sub_445E70`(基类共用) / `sub_43AD40`(Render) / `sub_43AB20`(Update2) / `sub_43AB00`(Destroy) / `sub_445B90`(基类) / `sub_43A7F0`(deleting dtor) / `sub_445D10`(OnMessage) / `sub_43A870`(CreateChildWidget)。
- 注解库 grep：`0x56AC70` 只在 EquipUI/RoleStateDialog/SwordUI 等文件的 **source 文本**里出现，**没有任何类的 `vtables.addr` 是它** ⇒ 这是全库范围的未注解类，不是 SwordUI 私有问题。

### 2.2 界面角色：分帧贴图按钮（图文按钮）

- **建帧**：`CreateChildWidget`（槽 7 = `sub_43A870`，L91426）用 `_sprintf("%s%d.tga")`（L91473）循环 i=0..2，把三帧塞进 `[esi+0B8h]/[esi+0BCh]/[esi+0C0h]`；再探测 `"%s3.tga"` 是否存在（`FileExistNum`，L91522）决定是否加载第 4 帧；成功路径置 `[esi+154h]=1`（L91513）、`[esi+64h]=1`、`[esi+0C8h]=0`。
- **贴图**：`+0xB8/+0xBC/+0xC0` 三帧 + 可选第 4 帧 ⇒ 典型「常态/悬停/按下(+禁用)」四态贴图按钮；`+0x74` 的 68B 子对象是贴图数组/图元容器（`sub_445EA0` 建、`sub_445EC0` 析构、`sub_445ED0(name,flag)` 追加）。
- **标题**：`+0xD4` 起 128B 在 ctor 中 `rep stosd` 清零 ⇒ 与 `UIButton` 的 `m_caption char[128]` 同形（UIButton 在 `+0xC0`；本类在 `+0xD4`，是**另一布局版本**，不能直接并成一类）。
- **绘制**：Render = 槽 1 `sub_43AD40`（L91947），按 `[esi+18h]/[esi+10h]/[esi+1Ch]` 计算中心，用 `fsub [esi+48h]`（L91980）做缩放 ⇒ 2D 贴图四边绘制，不做文字排版（文字由 `+0xD4` 标题缓冲交给绘制链）。
- **完整类角色**：一个「可带标题的分帧贴图按钮」，与页签/槽位/对话框按钮的用法完全一致（见 2.4 的 PDB 名）。

### 2.3 尺寸 344B 的两条独立证据

1. ctor 写偏移上界：`+0xD4` 起 128B 清到 `+0x154`，末笔标量 `+0xD0` ⇒ 对象至少 0x154；`+0x154/+0x158` 两个字节在 `CreateChildWidget` 里写 `[esi+154h]=1` ⇒ 对象到 0x158 = **344**。
2. 数组步长 + 计数闭合：ctor 里 3 组 `??_L(158h, 5, sub_43A770)`（`push 158h` 于 L244914/L244930/L244995）+ 19 次直接 `call sub_43A770` ⇒ 19+3×5=34 个实例，元素总字节 34×344=11,696。

### 2.4 34 个实例分布（按 #70 段）

| #70 段 | 偏移段 | 长度 | 构造形式 | 元素数 | 注解成员（段起点） |
|---:|---|---:|---|---:|---|
| 10 | `0x5E98`–`0x5FF0` | 344 | 单对象 `sub_43A770` | 1 | stp_State |
| 11 | `0x5FF0`–`0x6148` | 344 | 单对象 `sub_43A770` | 1 | stp_Magic |
| 12 | `0x6148`–`0x62A0` | 344 | 单对象 `sub_43A770` | 1 | stp_Equip |
| 13 | `0x62A0`–`0x63F8` | 344 | 单对象 `sub_43A770` | 1 | stp_Prop |
| 14 | `0x63F8`–`0x6550` | 344 | 单对象 `sub_43A770` | 1 | stp_BattleArray |
| 15 | `0x6550`–`0x66A8` | 344 | 单对象 `sub_43A770` | 1 | stp_System |
| 16 | `0x66A8`–`0x6800` | 344 | 单对象 `sub_43A770` | 1 | stp_Exit |
| 17 | `0x6800`–`0x6958` | 344 | 单对象 `sub_43A770` | 1 | m_unk_0x6800 |
| 18 | `0x6958`–`0x6AB0` | 344 | 单对象 `sub_43A770` | 1 | m_unk_0x6958 |
| 34 | `0x2BBA4`–`0x2BD34` | 400 | 单对象 `sub_43A770` | 1 | m_Yjfx |
| 35 | `0x2BD34`–`0x2C3EC` | 1720 | `??_L` 数组（元素 ctor `sub_43A770`） | 5 | mb_Positive |
| 37 | `0x2C6E4`–`0x2CD9C` | 1720 | `??_L` 数组（元素 ctor `sub_43A770`） | 5 | mb_Lunar |
| 40 | `0x2D390`–`0x2D4E8` | 344 | 单对象 `sub_43A770` | 1 | mb_Test |
| 43 | `0x5D378`–`0x5D4D0` | 344 | 单对象 `sub_43A770` | 1 | m_PositiveBtn |
| 44 | `0x5D4D0`–`0x5D718` | 584 | 单对象 `sub_43A770` | 1 | m_LunarBtn |
| 48 | `0x5D9EC`–`0x5E0A4` | 1720 | `??_L` 数组（元素 ctor `sub_43A770`） | 5 | m_Pushbtn |
| 70 | `0x61294`–`0x613EC` | 344 | 单对象 `sub_43A770` | 1 | m_aDlgButtons |
| 71 | `0x613EC`–`0x61544` | 344 | 单对象 `sub_43A770` | 1 | — |
| 72 | `0x61544`–`0x6169C` | 344 | 单对象 `sub_43A770` | 1 | — |
| 73 | `0x6169C`–`0x617F4` | 344 | 单对象 `sub_43A770` | 1 | — |
| 74 | `0x617F4`–`0x6194C` | 344 | 单对象 `sub_43A770` | 1 | — |
| 75 | `0x6194C`–`0x61AA8` | 348 | 单对象 `sub_43A770` | 1 | — |

> 读法：段 10–18 = 9 个页签按钮（State/Magic/Equip/Prop/Sword/JusticeBook/BattleArray/System/Exit）；段 34/40/43/44 = 4 个独立按钮（`m_Yjfx`/`mb_Test`/`m_PositiveBtn`/`m_LunarBtn`）；段 35/37 = `mb_Positive[5]`/`mb_Lunar[5]`（正/太阴五行按钮）；段 48 = `m_Pushbtn[5]`；段 70–75 = `m_aDlgButtons[6]`（OK/Cancel/排序按钮）。段 34/44/75 长度 400/584/348 是「344 + 未归类尾」，尾字节不属于本族。

### 2.5 与 #86 的「5 个 344B 按钮」对齐（卡面重点）

- #86 记录的 `lea edi,[esi+5D9ECh]` + `add edi,158h` ×5 正对应 **#70 段 48（`0x5D9EC`–`0x5E0A4`，5×344）**；`add edi,158h` 与本节 0x158 步长完全一致 ⇒ **同一族，同一结论**：这 5 个就是本族实例（`m_Pushbtn[5]`，1001 分支里 `sub_445E50(1)` 置灰 / `sub_4A9ED0(idx)` 启亮的那组按钮）。
- 因此本卡不需要为「5 个按钮」另起名字：它们与 9 个页签、5+5 正/太阴按钮、6 个对话框按钮同属 344B 族，只是实例用途不同。

### 2.6 候选名与建议

- **候选**：`UIImageButton`（分帧贴图按钮）——证据链：①基类 UIWnd；②`+0x74` 68B 贴图数组子对象；③3~4 帧 `"%s%d.tga"` 贴图；④`+0xD4` 128B 标题缓冲；⑤Render 只做四边贴图。
- **不建议**并成 `UIButton`：注解 `UIButton` 是 344B 但表 `0x56AD64`、`m_caption@0xC0`、`m_texarray@0x60`；本类表 `0x56AC70`、标题 `@0xD4`、贴图数组 `@0x74` ⇒ 两套不同布局，视为两个类。
- **落位建议**：类型写「未注解类（表 0x56AC70，344B）」或候选名 + `name_note`；**禁用** `cls_43a770` 一类地址式名。等类名裁决卡（需 IDA UDT 与更广调用面）后再定名。

## §3 556B 族：`PurgeEffect`（428B）+128B 段尾待核

- ctor `sub_4A6730`（L243867）：`lea ecx,[esi+4]` + `call gbImage2D::gbImage2D`（L243889）→ `lea ecx,[esi+0CCh]` + 同 ctor（L243892）⇒ **两个 200B gbImage2D**（源图/目标图）；尾部 `[198h]=al`（`m_isUpdateMerge`/`EffItem` 区）、`[194h]=0`、`[19Ch]/[1A0h]/[1A4h]=0`、`[1A8h]=bl`（L243903）；`[esi]=0`（**无 vtable**）。
- 注解 `PurgeEffect` 428B 与 ctor 上界 `0x1AC`(428) 一致；但 #70 段 45 长 **556**（`0x5D718`–`0x5D944`）⇒ 多出 **128B**（0x1AC–0x22C）。
- 判定：**族名可用 `PurgeEffect`**（不需要新名）；128B 差额标「待核」，下一步取证动作：在 `0x4A6730` 的调用方（`sub_4A6F10+0x420`）附近找紧随其后的写点（`0x5D8C4`–`0x5D8E0` 有 6 个 dword 清零，属另一对象的 `sub_4A6730` 调用前状态），必要时用 IDA UDT 读回 `PurgeEffect` 真实尺寸。
- 界面角色：提纯（purge）特效对象——两张 2D 图像（源/目标）+ 条目编号 + EffectItem 向量 + 合并标志；**非控件**，由 `sub_4AA320`/`sub_43F650` 等流程读写，不直接接输入。

## §4 1208B 族：`UITextListPanel`（#93 定名，直接沿用）

- ctor `sub_43DFC0`（L96953），写表 `0x56AD40`（L97036）；8×84B 行结构 `??_L(8,0x54)` @`+0x1B4`、行数 `+0x1B0`、顶行 `+0x45C`、选中 `+0x460`(=-1)、滚动状态 `+0x50`、Render `sub_43E8A0` 逐行绘字（详见 `docs/ui-inventory/2026-11-27-equipui-0x2db10-six-objects.md`）。
- SwordUI 里 6 个实例：段 59、60、61、62、63、64；元素总字节 6×1,208=7,248（段 64 长 1,224 = 1,208+16 尾）。
- 界面角色：**文本列表面板**（可滚动列表 + 行文本 + 选中/顶行），SwordUI 里作为武器/装备/杂项列表的显示面；OnMessage 1008 的 6 个「对话框」正是这 6 个面板（`sub_43F560` 开/关）。
- 名字：**沿用 #93 的 `UITextListPanel`**（同 ctor、同表、同行结构证据），不另起名；落位类型可写 `UITextListPanel[6]`。

## §5 40B 族：`Inventory`（注解已登记，无需新名）

- ctor `sub_40CC60`（L18251）：`[eax]=cl`、`[4]/[8]/[0Ch]=0`（`m_items` 向量 12B）→ `[eax+10h]=0FFFFFFFFh`（L18269，`m_curtype=-1`）→ `[14h]/[18h]/[1Ch]/[20h]=0`（`m_typeitems` 向量）→ `[24h]=0`（`m_money`）⇒ 0x28=40B，与注解 `Inventory` 40B 逐字段吻合。
- SwordUI 里 1 个实例：段 76（`0x61AA8`–`0x61AD0`）。
- 界面角色：**背包数据对象**（两个物品向量 + 当前分类 + 金钱），非控件、不绘制；SwordUI 用它承载「装备/杂项」两栏的物品源数据。
- 名字：沿用 `Inventory`；落位类型 `Inventory`（40B），不要写 `unsigned char[40]`。

## §6 与 #70/#72 的 78 段逐段对账（只列四族占用段）

| 族 | 占用段（#70 段号） | 段数 | 段长合计 | 元素字节合计 | 差额（段尾未归类） |
|---|---|---:|---:|---:|---:|
| 344B | 10、11、12、13、14、15、16、17、18、34、35、37、40、43、44、48、70、71、72、73、74、75 | 22 | 11996 | 11696 | 300 |
| 556B | 45 | 1 | 556 | 428 | 128 |
| 1208B | 59、60、61、62、63、64 | 6 | 7264 | 7248 | 16 |
| 40B | 76 | 1 | 40 | 40 | 0 |

78 段 = 四族占用 30 段 + 其余 48 段（基类/头块/152B 容器/848 等其它族）；四族元素字节合计 19412，占 SwordUI 402824 的 4.8%。

## §7 未决与下一步

1. **344B 族类名**：全库未注解（表 0x56AC70 无登记）。候选 `UIImageButton`；定名需另开归属卡，取证动作=①IDA UDT 读回 ctor 字段名；②在 Non-SwordUI 宿主（EquipUI 6×344 页签、RoleStatePanel 6×344）里找同一族的语义实例；③与 `UIButton`(0x56AD64) 的布局差异做成对照表供裁决。
2. **556B 段尾 128B**：`PurgeEffect` 428B 与段 556 差 128B，段内无第二个构造点 ⇒ 或为类真尺寸 556（PDB 428 陈旧）、或为对齐/保留；取证动作=读 `0x5D8C4` 起的 6 个 dword 写点与 `sub_4A6730` 调用方，必要时 IDA UDT。
3. **40B 实例用途**：类名确定（`Inventory`），但它在 SwordUI 里承载哪两栏物品、与 `m_ItemArray Inventory`（旧布局 0x5E458）是否同一对象待核；取证动作=找 `0x61AA8` 的读写者（`OnMessage`/`sub_4AA320` 流程）。
4. **344B 实例用途细分**：9 页签 / 5+5 正太阴 / 5 槽按钮 / 6 对话框按钮的**语义**已由 #86 的 case 分支给出（1001/1002/1008），但「段 34/40/43/44 四个独立按钮」各对应哪个功能未逐一确认，取证动作=按 `[2BBA4h]`/`[2D390h]`/`[5D378h]`/`[5D4D0h]` 的读点回查 OnMessage。

## §8 复现命令与自检

```
python3 docs/ui-inventory/2026-11-27-swordui-unclassed-families-gen.py
```

断言（全部实跑）：78 段解析 / 首尾相接 / Σ=402,824 / 四族元素数 34·1·6·1 / 元素字节 11,696·428·7,248·40 / ctor 直接 call 数 19·6 / `push 158h` 数组 3 处（19 直接 + 3×5 = 34） / 各证据行 `find()` 命中。

**只读自证**（生成时实跑照抄）：

```
$ git status --short pal3/src asm/pal3
(无输出)
```

`git status --short` 首 20 行：

```
M README.md
 M data/annotations/structs/EquipUI.json
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/Scene.json
 M data/annotations/structs/SwordUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
 M data/status/adjudication_queue.json
 M data/status/bases_adjudications.json
 M data/status/evidence_ledger.json
 M data/status/n22_pair_closure.json
 M data/status/pal3_registry.jsonl
 M data/status/s4_baseline.json
 M data/status/s4_diff_detail.json
 M data/status/s4_l1_identity_cur.json
 M data/status/struct_holes_20261125.json
 M data/status/vtable_transform_failures.md
```

未运行 `pipeline/cli.py` 任何子命令；本卡唯一写面 = `docs/ui-inventory/`（本报告 + 生成器）。

