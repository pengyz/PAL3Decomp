# R6 UI 语义取证（只读）：UITitle_JDHY Note_Item 双布局 + PropUI 差 164

- 卡号：#17 / `tsk_01M8C2W1G8YVFR90V801PH`（owner 知微）
- 日期：2026-11-26 22:0x（取证窗口 22:06–22:2x）
- 上游：#11 `docs/audit/2026-11-26-r6-backlog-dossier.md` §3（Note_Item 双布局）/ §5（PropUI 差 164）
- 范围：只读取证。**不做落位、不改任何注解、不跑管线写盘项、不写 `data/status/`、不动生成树。**

## §0 声明：只读 / 非命名裁决 / 证据四级

1. **只读**。本卡唯一写面是 `docs/ui-inventory/`（本文件）。未改动 `data/annotations/`、基线、`asm/pal3/`、`pal3/src/`；`git status` 见 §5 自证。
2. **非命名裁决**。本文只给「二进制上是什么形状、界面上对应哪块面板」的证据与差额复算，**不给成员定名、不给类改名**。命名与落位决定权在后续实施卡与 `cli.py check` 门禁；本文若出现现有成员名，一律是「引用现状」而非「认可其语义」。
3. **证据四级**（全文逐条标注）：
   - `code` 代码直证：反汇编/构造器写点/`operator new` 立即数/向量构造器参数，改注解也不变；
   - `string` 字符串直证：资产串、标签串与其 xref；
   - `name` 沿用现有命名：`data/annotations/structs/*.json` 成员名、`asm/pal3/pal3_names.json` 函数名（二者都可能错，本文凡引用必注明）；
   - `inferred` 推断：必须写依据 + 下一步取证方法，不得当结论用。
4. 本文所有数字均为本轮实测，复现命令见 §4。

---

## §1 PropUI：差 164 的来源（先复算，再谈用途）

### 1.1 三个数先摆出来

| 口径 | 数值 | 出处 |
|---|---|---|
| 注解 `binary_size` | **29,056** = `0x7180` | `data/annotations/structs/PropUI.json`（95 成员，全 `unverified`，`bases=[UIFrameWnd]`） |
| 二进制分配尺寸 | **28,892** = `0x70DC` | `original/PAL3.exe.asm:139327` 与 `:438693` 两处 `push 70DCh ; Size` |
| 差额 | **164** | 29,056 − 28,892 |

`data/status/probe_heap_alloc_census_20261126.json` 同口径两行（`size=28892`，ctor 记 `?InitUI@PropUI@@QAEHXZ`）：

- `site 0x45975e`，`store esi+0xCC0`，`caller ?InitGameUI@UISceneFrm@@QAEXXZ`；
- `site 0x523431`，`store esi+0x6D4`，`caller ?InitGameSystems@CUtil@@QAEHXZ`。

⇒ PropUI **有两个实例、同一构造器**，两处都是 `operator new(0x70DC)` 后 `mov ecx,eax; call sub_46D140`（`code`）。

两条顺手的旁证（都属 `code`，只用来定位"它在界面体系的哪一层"，不用来命名）：

- 第一个实例的槽位 `+0x0CC0` 紧邻 `SaleUI` 的槽位 `+0x0CBC`（同一条 `?InitGameUI@UISceneFrm` 函数里先后 `new` 出来，`probe_heap_alloc_census` 两行 `site 0x459729` / `0x45975e`）⇒ PropUI 与商店界面同时驻留在"游戏主界面"上，而不是独立弹窗；
- 同一个函数在 `pal3_names.json` 里记成 `CScreenMode::InitGameUI`，而 census 记成 `?InitGameUI@UISceneFrm`：**同一地址两套类名**（`name` 层冲突，本卡不裁决，仅记录）。

### 1.2 28,892 为什么就是 sizeof（`code`）

`sub_46D140`（`pal3_names` 记 `PropUI / InitUI`，**该名字是"非 ctor 名"，函数体证据表明它就是构造器**）体尾：

```asm
; original/PAL3.exe.asm 内 sub_46D140 尾部
lea     ecx, [esi+701Ch] ; void *
...
call    sub_4422E0       ; 152B 容器控件 ctor，写完 [esi+70B4h] 为止
mov     dword ptr [esi+70B4h], ...
...
mov     byte ptr [esi+70D8h], 1      ; ← 最高写点
```

- 最高写点 `0x70D8`（1 字节）⇒ 对象至少 `0x70D9` 字节；
- 分配 `0x70DC` ⇒ 恰好容下，尾部 3 字节对齐余量；
- 身份旁证：函数体内 `mov dword ptr [esi], offset off_56B688`，而 `off_56B688` 正是 `PropUI.json` 记录的 vtable `0x0056b688`（`code`）。

⇒ **28,892 是真实的 `sizeof(PropUI)`，不是推算值。**

### 1.3 164 = 68 + 96（可复算的分解）

注解尾部两个成员（`name`，引用现状）：

| 成员 | 偏移 | 类型/尺寸 | 末端 |
|---|---|---|---|
| `mb_OK` | `0x6FB8` | `UIButton`（344B） | `0x7110` |
| `mb_OKRc` | `0x7110` | `tagRECT`（16B） | `0x7120` |

算式：

```
0x7120 − 0x70DC = 0x44 = 68     ← 声明内容越过真实末尾的字节数
0x7180 − 0x7120 = 0x60 = 96     ← binary_size 在"最后成员之后"的尾部填充
                          68 + 96 = 164   ✓ 与 29,056 − 28,892 一致
```

⇒ 差额**不是一段洞，也不是某个成员尺寸错了一个数量级**，而是两笔：①尾部成员声明过了真实末尾（68B，其中 `mb_OK` 越界 52B，`mb_OKRc` 整块 16B 在对象外）；②`binary_size` 比"最后成员末端"又高出 96B。两笔都是 `name` 层的形状错误，`code` 只给出 `0x70DC` 这一个真值。

### 1.4 二进制的真实尾部对象簇（`code`）

构造器尾段逐个 `lea ecx,[esi+Xh]` + `call <ctl-ctor>`，控件类型由被调构造器写入的 vtable 判定（vtable→类名映射取自 `data/annotations/structs/*.json` 的 `vtables[].addr`）：

| 偏移 | 构造器 | 写入 vtable | 类型判定 | 元素尺寸 |
|---|---|---|---|---|
| `0x68B8` `0x6950` `0x69E8` `0x6A80` `0x6B28` | `sub_4422E0` | `0x56ADD0` | `UIFrameContainer`（152B） | 152 |
| `0x6BD0` `0x6D3C` `0x6EA4` | `sub_43A770` | `0x56AC70` | **未挂牌类**（vtable 不属于任何已注解类；步长实测 JDHY 侧 0x158=344B、PropUI 侧 364B/360B，同族但非同一尺寸） | 344 |
| `0x701C` | `sub_4422E0` | `0x56ADD0` | `UIFrameContainer`（152B），止于 `0x70B4` | 152 |

- 那 5 个连排 152B 容器正好对应 PropUI 的 5 个分类页（`pal3_names` 有 `ShowCategory0..4` 五个函数，`name`+`code` 双证），位置在对象尾部之前——`inferred`：这 5 个容器即分类页容器。
- `0x6BD0/0x6D3C/0x6EA4` 三个 344B 控件是尾部操作按钮区：`inferred`，依据=位置（页面最末、`0x701C` 提示条之前）+ 344B 与 `UIButton` 等价尺寸；**但 vtable `0x56AC70` 不是 `UIButton`（`0x56AD64`）**，故不能直接判成 `UIButton`。

**注解尾部与实测的错位（三例，`code` vs `name`）**——这解释了为什么差额只能靠"越界 + 尾填"来算、而不能靠"改一个成员尺寸"：

| 注解（`name`） | 实测（`code`） | 冲突 |
|---|---|---|
| `0x6950 m_nCaptionOverlay int` | `0x6950` 起是 152B `UIFrameContainer`（`sub_4422E0`） | 同偏移，类型与尺寸互斥 |
| `0x698c m_btnGroup BtnGroup` → 下一条 `0x6c70` | `0x69E8`/`0x6A80`/`0x6B28` 各有一个 152B 容器 | 注解把三个容器吞进一个 `BtnGroup`（跨度 740B） |
| `0x6c78 m_PropRemarkBk UIStatic` | 该地址落在 `0x6BD0` 那个 344B 控件（`0x6BD0–0x6D28`）内部 | 注解把"控件内部字节"当成独立 `UIStatic` |

### 1.5 这段在界面上的用途（`name` + `inferred`）

- `pal3_names` 给该类的方法面：`InitUI`(ctor) / `Init` / `~PropUI` / `DisplayItemInfo` / `UpdateItemDetail` / `UpdateItemList` / `UpdateCaptions` / `InitListUI` / `InitPlayerList` / `HandleInput` / `ShowCategory0..4` / `SetSlotLock` / `CheckMode` / `SetSceneStates` / `SetPendingMessage` / `GetInputFlag`（`name`，来源是函数名表，非解码定谳；其中 `ShowCategory0..4` 在 `code` 层有对应构造簇支撑）。
  ⇒ 功能域 = **物品/道具面板**：5 个分类页 + 物品列表 + 物品详情 + 玩家列（`inferred`，依据=方法名面 + 5 容器聚类 + 对象头 `[esi+48h]=0x320(800)`、`[esi+4Ch]=0x258(600)`）。
- 界面尺寸：构造函数写 `800 × 600`（`0x320`/`0x258`，`code`）；另有 `[esi+50h]=0x12C(300)`、`[esi+54h]=0x190(400)`（`code`，`inferred`：子面板尺寸）。
- 与 SaleUI 的关系：SaleUI 的构造器同样写 800×600（`0x45A7F6`/`0x45A7FD`），且 `sub_46DF40`（=PropUI::InitPlayerList）被 `UI\Assistant\Communal\{Buy_Grid,BuyFlag,Sale_Grid,SaleFlag,…}` 资产串 xref（`string`，见 R5 底稿 §1.1）⇒ 两个 800×600 面板共用同一套"买卖/物品"资产族（`inferred`：PropUI 与 SaleUI 是同一交易流程里的一对面板）。

### 1.6 下一步取证（把 `inferred` 抬成 `code`）

1. **`0x56AC70` 类身份**：IDA UDT readback（或 `idb_open` + 结构体视图）确认该 vtable 的类名与 `binary_size`；本轮未用 IDA（只读约束内可用，但当时以 asm 已足）。
2. **三个 344B 控件的资产串**：对 `sub_46D140` 中三处 `lea` 之后的 `CreateFromTemplate` 参数做 string xref，取回 `UI\GameMainUI\Prop\*` 具体文件名（本轮已知资产族存在，未取到逐控件对应）。
3. **`mb_OK`/`mb_OKRc` 两个成员究竟对应哪个真实控件**：拿 `sub_46D140` 尾段 `0x6EA4` 那个 344B 控件与 `0x701C` 那个 152B 容器分别做资产串/调用点回溯。

---

## §2 UITitle_JDHY：Note_Item 双布局

### 2.1 分配点与类身份（`code`）

```asm
; original/PAL3.exe.asm:240582 起（sub_4A4220 = ?Init@EquipUI 内）
loc_4A46B5:
                push    46EB8h          ; Size = 290,488
                mov     [esi+2AFCCh], eax
                call    ??2@YAPAXI@Z    ; operator new(uint)
                ...
                mov     ecx, eax
                call    sub_4B01D0      ; ← 真构造器
loc_4A46E7:
                mov     [esi+2AFD0h], eax   ; 对象存进 EquipUI 的成员槽
```

- 调用者 `sub_4A4220` = `?Init@EquipUI`（`name`；`probe_heap_alloc_census` 另记 `site 0x4a46c4`、`ctor ?DestroyPages@UITitle_JDHY@@QAEHXZ`、`store esi+0x2AFD0`）。
- `sub_4B01D0` 末尾 `mov dword ptr [esi], offset off_56F33C`，而 `off_56F33C` = `UITitle_JDHY.json` 记录的 vtable `0x0056f33c` ⇒ 类身份 `code`。
- `pal3_names` 把 `sub_4B01D0` 记作 `UITitle_JDHY_DestroyPages`、把 `sub_4B0520` 记作 `UITitle_JDHY::??0`，**两个名字都是错的**（`code` 反证：`sub_4B01D0` 首次写 vtable 并在末尾把整套子对象建完＝构造器；`sub_4B0520` 是 `vtables[0].slots[5]` 的删除式析构器，函数体先 `call sub_4B0540` 再按 `arg_0&1` 调 `operator delete`）。
- `~` 侧闭合：`sub_4B0540`（析构体）开头同样写 `off_56F33C`，末尾 `lea ecx,[esi+46960h]; call sub_4A1410` ⇒ 从 `0x46960` 那个对象开始拆，与下面构造链的末对象一致（`code`）。

### 2.2 布局 A：注解现状（99 项）

`data/annotations/structs/UITitle_JDHY.json`（`name`）：

- `binary_size = 377,700 = 0x5C364`；`bases=[UIFrameWnd]`、`base_size=72`；28 个成员，**全部 `evidence_level=unverified`**，且 `source` 字段 28 条**全都是 `annotation`**（没有任何更具体出处）；文件级 `note` 只记 C8 伴生治理，不含布局来源。
- 关键三个成员：`m_isItemShow unsigned char[99] @0x5d0`、`m_NoteItem Note_Item[99] @0x634`、下一员 `m_Title_JDHY UIStatic @0x5a7e4`；另有 `m_pbPage UIPushButton[10] @0x5ab04`、`m_LoadBtn UIButton @0x5b66c`、`m_DeleteBtn UIButton @0x5b7c4`、`m_noteState @0x5b91c`。
- 算术自洽性检查：`Note_Item.json` 的 `binary_size = 3,560 = 0xDE8`，`99 × 3,560 = 352,440`，自 `0x634`(1,588) 起算 ⇒ 末元素末端 `0x566EC`(354,028)，**越出分配尺寸 `0x46EB8`(290,488) 达 63,540B**（与 `binary_size` 自身的 87,212B 超额同源）。注解自己是自洽的（下一成员就摆在 `0x5a7e4`），但**放不进这个对象**。

⇒ 布局 A 的全部数字都来自注解互相推导，`source` 字段自述不是二进制证据。

### 2.3 布局 B：构造器实测（36 项 + 两片 128 元素网格）

`sub_4B01D0`（范围 `original/PAL3.exe.asm:257244–257424`）完整建链，逐段如下（全部 `code`）：

| 偏移 | 构造方式 | 元素/尺寸 | 终止 | 判读（vtable → 类） |
|---|---|---|---|---|
| `0x170` `0x208` `0x2A0` `0x338` `0x3D0` `0x468` | 6× `call sub_4422E0` | 152B | `0x500` | `UIFrameContainer`（`0x56ADD0`） |
| `0x500` `0x658` `0x7B0` `0x908` `0xA60` `0xBB8` `0xD10` `0xE68` `0xFC0`（步长 `0x158`） | 9× `call sub_43A770` | 344B | `0x1118` | **未挂牌类**（`0x56AC70`） |
| `0x1118` `0x11C0` `0x1258` | 3× `call sub_4422E0` | 152B | `0x12F0` | `UIFrameContainer` |
| `0x12F0` | `??_L` 向量构造 | 0x248(584) × 0x80(**128**) | `0x136F0` | 元素 ctor `sub_4B4690`（非多态：无 vtable 写；首字段 `[esi]=0x64`，`+0x1A4` 内嵌 152B 容器） |
| `0x136F0` | `??_L` 同参 | 584 × 128 | `0x25AF0` | 同上 |
| `0x25B7C` `0x25C14` | 2× `sub_4422E0` | 152B | `0x25CAC` | `UIFrameContainer` |
| `0x25CAC` `0x25DA4` | 2× `sub_440740` | 252B | `0x25E9C` | `UIPushButton`（`0x56AD88`） |
| `0x25E9C` `0x25FF4` `0x2614C` | 3× `sub_43A770` | 344B | `0x262A4` | 未挂牌类（`0x56AC70`） |
| `0x262A4` | `lea edi,[esi+262A4h]; mov ecx,9; rep stosd` | 36B 清零 | `0x262C8` | 36 字节状态位区（紧邻数组，`inferred`：与 36 项一一对应的按项状态） |
| **`0x262C8`** | **`??_L` 向量构造** | **0xDE8(3,560) × 0x24(36)** | **`0x45768`** | **`Note_Item`**：元素 ctor `sub_4549A0` 正是 Note_Item 构造体（`+0x10` 建 344B `sub_43A770`、`+0x168`/`+0x200` 建 152B、`+0x298` 起 5 元素向量）⇒ 元素类型与 `Note_Item.json` 的 3,560B 完全一致 |
| `0x45768` `0x458C0` | 2× `sub_43A770` | 344B | `0x45A18` | 未挂牌类 |
| `0x45A28` `0x45B40` `0x45C50` | 3× `sub_43BCE0` | 280B 实测步长 | — | `UIScene`（`0x56ACD8`） |
| `0x45D60` `0x45DF8` | 2× `sub_4422E0` | 152B | — | `UIFrameContainer` |
| `0x45EB0` `0x46408` `0x46960` | 3× `sub_4A12F0` | 0x558(1,368) | **`0x46EB8`** | `UIRoleDialog`（`0x56E190`） |

**闭包校验（本卡最强的一条 `code`）**：

```
最后一个对象 0x46960 + 0x558 = 0x46EB8  ==  operator new 的立即数 46EB8h
Note_Item 数组 0x262C8 + 36 × 0xDE8 = 0x45768  ==  紧随其后的下一个对象起点
```

两处算术都精确闭合，没有任何"剩余空间需要解释"⇒ 布局 B 是这个二进制里唯一可构建的形状。

另外构造器写入的标量：`[0x58]=0x320(800)`、`[0x5C]=0x258(600)`、`[0x45E90]=0x5C(92)`、`[0x45E94]=0x262(610)`、`[0x168]=[0x16C]=0`、`[0x25B70]=[0x25B74]=[0x25B78]=0`（`code`）。

### 2.4 第三种推算：槽跨度 3,728（`inferred`，已否）

`#11` 底稿记录过一条"用相邻成员槽跨度反推元素尺寸"的算法：`(0x5a7e4 − 0x634) / 99 = 369,072 / 99 = 3,728.0`。它整除得很漂亮，但 `99 × 3,728 = 369,072` 加上基址 `0x634` 同样越出 `0x46EB8`，且 `3,728` 这个尺寸在 `code` 层无任何来源（元素 ctor `sub_4549A0` 的构造链明确闭合到 `0xDE8`）。⇒ **该值只是注解自洽的副产品，不可用于落位。**

### 2.5 为什么"两种布局"会同时存在（三假说逐个验）

| 假说 | 检验 | 结论 |
|---|---|---|
| **两个对象 / 切换态**（同一类两份实例，各 99 项与 36 项） | 全库非栈 `operator new` 普查里 `UITitle_JDHY` 只有一处分配 `0x46EB8`（`probe_heap_alloc_census` 单行 `site 0x4a46c4`）；`0x5C364`(377,700) 在整个 `original/PAL3.exe.asm` 里 **零命中**（无 `5C364h` 立即数、无 `377700`） | **否** |
| **版本差异**（注解形状来自另一份构建/头文件） | 注解 28 员全 `unverified`、`source` 一律只写 `annotation`（无出处），`binary_size` 无二进制来源；而实测形状有构造器/析构器/分配点三处闭合 | **唯一还与全部证据相容的解释（`inferred`）** |
| **同一次构建内的两个布局**（如不同页用不同形状） | 构造器只有一份，且建链完全确定（上表）；同一函数内不存在第二条 `??_L` 建 Note_Item 的分支 | **否** |

⇒ 一句话：**这不是"两个布局都在用"，而是"注解里那份 99 项的形状在这个 exe 里从未被构造过"。** 面板只有一个实例、一种形状（36 项）。`inferred` 部分：99 更像是旧版页面容量/头文件假设（下一步取证见 §2.8）。

### 2.6 为什么语料（`asm/pal3/decomp/UITitle_JDHY_*.json`）不能当裁判（关键方法学）

语料里 20 个函数共出现 15 种 `m_NoteItem[i]` 索引：`0`(32 次)、`6`(30)、`7`(24)、`8`(23)、`17`(240)、`18`(40)、`21`(2)、`23`(6)、`24`(6)、`42`(56)、`43`(55)、`44`(5)、`79`(335)、`80`(36)、`81`(3)，另有 `m_NoteItem[v12 / 0xDE8 + 44]` 这类运行时下标；最大常量索引 `81` 看起来"支持至少 82 项"。但（统计口径：`grep -ho "m_NoteItem\[[0-9]*\]" asm/pal3/decomp/UITitle_JDHY_*.json | sort | uniq -c`）：

1. `decompiled_c` 里出现 `this->m_NoteItem[79].m_NotePicName.m_ppic` 这种**成员链**，说明语料是"注解已 apply 到 IDB 之后"由 Hex-Rays 生成的 ⇒ 索引是按**注解的基址 `0x634` + 步长 `0xDE8`** 反算出来的，属**注解自证**，不是独立证据。
2. 用注解布局换算字节地址即可证伪：`0x634 + 81 × 0xDE8 = 0x46C9C`，而按构造器实测该地址落在**第三个 `UIRoleDialog` 对象内部**（该对象占 `0x46960–0x46EB8`），即"索引 81"在真实布局里根本不是 Note_Item，而是另一个对象里的字节。
3. 语料与构造器相容的部分恰好是**元素尺寸**：`v12 / 0xDE8` 里的除数 `0xDE8=3,560` 与 `??_L` 的元素尺寸一致，也与 `Note_Item.json` 的 `binary_size` 一致（三处互证，`code`）。

⇒ 语料可用于"这个页面有哪些交互动作"（滚动/翻页/选中等），**不可用于**"数组有几项、基址在哪"。

### 2.7 两种布局在界面上的用法差异（`inferred`，依据在前）

| | 布局 A（注解 99 项） | 布局 B（实测 36 项 + 2×128 元素网格） |
|---|---|---|
| 列表容量 | 99 条 | 36 条 |
| 每条内容 | `Note_Item` 12 个成员：`m_ItemRc` / `m_NoteItemBk`(344B 按钮) / `m_NoteID`(152B) / `m_NoteState`(152B) / `m_HeadShot_NO_SEL[5]` / `m_HeadShot[5]` / `m_isHead[5]` / `m_NoteTime` / `m_NoteMoney` / `m_NoteLv[5]` / `m_NotePic` / `m_NotePicName`（`name`，`Note_Item.json` 逐员闭合到 `0xDE8`：`0x0→0x10→0x168→0x200→0x298→0x590→0x888→0x890→0x928→0x9C0→0xCB8→0xD50→0xDE8`） | 同左（元素尺寸互证），但**没有**依据支持 99 项 |
| 页面主体 | 只有"长列表"一种主体 | 36 项列表 **+ 两片 128×584B 的格子网格**（`0x12F0` / `0x136F0`，元素 ctor `sub_4B4690`） |
| 头部 | 5×152B 容器 + 1×344B 按钮（`0x158/0x1F8/0x298/0x338/0x3D8` + `0x478`） | 6×152B 容器 + 9×344B 控件 + 3×152B（`0x170..0x468`、`0x500..0xFC0`、`0x1118..0x1258`） |
| 界面用法 | — | 一个"**带角色头像/等级/时间/金额/图标的条目列表**（36 条）+ 两片 128 格网格"的页面，由 `EquipUI::Init` 创建并挂在装备界面上（`code`：调用点 `sub_4A4220`＝`?Init@EquipUI`），尺寸 800×600（`code`：`[0x58]/[0x5C]`） |

`inferred` 依据与下一步：条目字段组合（头像 5 槽 / 等级 5 槽 / 时间 / 金额 / 图 + 名称）在 PAL3 UI 语义里更像"**便签/情报/家丁条目**"而非装备格；两片 128 格网格则更像"物品/角色候选格"。**未取得字符串证据前不下结论**——下一步见 §2.8。

### 2.8 下一步取证

1. **IDA UDT readback `UITitle_JDHY`**：确认 IDB 里该类当前真实成员与尺寸（只读操作，`idb_open` + 结构体视图），把"注解 99 项"与"IDB 形状"分开记录。
2. **`Note_Item` 成员语义**：`m_NoteMoney` / `m_NoteTime` / `m_NoteLv[5]` / `m_HeadShot[5]` 目前全是 `unverified`；需对 `PopulateContent`（`0x4B0820`，3,412B）做**不带注解成员名**的原始 asm 读点走查（按 disp 聚类），确认这 12 个成员的首尾。
3. **两片 128×584B 网格的身份**：元素 ctor `sub_4B4690` 首字段写 `0x64(100)`、`+0x1A4` 内嵌 152B 容器；需找它的消费函数（`lea [esi+12F0h]` / `[esi+136F0h]` 的 xref）与资产串，才能判"物品格/角色格"。
4. **99 的来源**：查 `UITitle_JDHY` 是否在 PDB（`PAL3A` 参考）里有 99 项版本的记录；若是，则该布局属"跨构建形状"，应在实施卡里显式标注"不采信"。
5. **`5C364` 零命中复核**：用 `probe_heap_alloc_census` 全表 + asm 全文双查（本轮已查，作复现项）。

---

## §3 证据缺口（单列）

| 编号 | 缺口 | 影响 | 下一步 |
|---|---|---|---|
| E1 | `0x56AC70` 这个 vtable 不属于任何已注解类，但 PropUI 尾部 3 个、UITitle_JDHY 里 11 个 344B 控件都用它 | 两类的"按钮/控件"清单都无法定名，`inferred` 只能写"344B 控件族" | IDA UDT readback + 找该类 ctor 的 `operator new` 尺寸 |
| E2 | PropUI 尾部 `0x6BD0/0x6D3C/0x6EA4` 三个控件的资产串未取到 | §1.5 的"操作按钮"仍是 `inferred` | `CreateFromTemplate` 参数回溯 |
| E3 | `Note_Item` 12 个成员全是 `unverified` | §2.7 的"条目=便签/情报"只能是 `inferred` | `PopulateContent` 原始 asm 走查（§2.8-2） |
| E4 | 两片 128×584B 网格的元素语义未定（ctor 只写 `0x64` 与内嵌容器） | 无法判该页是"列表页"还是"格子页" | 消费点 xref + 资产串 |
| E5 | 注解 99 项的来源未知（28 条 `source` 全写 `annotation`，无任何更细出处；`note` 也不含布局来源） | "版本差异"虽与全部证据相容，仍只是 `inferred`，不是定论 | `git log -p data/annotations/structs/UITitle_JDHY.json` 追引入提交 + PDB 参考核对 |
| E6 | 两份注解都记 `bases=[UIFrameWnd]`，但两个构造器首个调用都是 `call sub_43DCD0`，而 `sub_43DCD0` 写 `off_56AD20`（= `UIListBox` 的 vtable） | 基类可能有误，影响成员偏移起点（`base_size=72`） | IDA UDT 读基类；本卡不裁决（超范围） |
| E7 | `pal3_names.json` 对这两个类有明确错名：`?DestroyPages@UITitle_JDHY` 实为构造器、`?InitUI@PropUI` 实为构造器 | 任何"按函数名推用途"的结论都可能被带偏 | 实施卡里显式记录错名，不要据此改名 |
| E8 | JDHY 里三个 `sub_43BCE0`（`UIScene` vtable `0x56ACD8`）对象的实测步长是 280B（`0x45B40−0x45A28`），而 `UIScene` 注解 `binary_size=344` | 该段落位时不能直接按 344B 步进；280 vs 344 需定谳 | IDA UDT readback `UIScene`；或对 `sub_43BCE0` 最高写点求 sizeof |

---

## §4 复现命令（本轮逐条实跑）

```bash
cd /home/peng/workspace/PAL3Decomp

# 1) PropUI 两个分配点（都应打印 push 70DCh ; Size）
grep -n "70DCh           ; Size" original/PAL3.exe.asm

# 2) PropUI ctor 身份（应为 off_56B688）与最高写点（应为 70D8h）
sed -n '163196,163390p' original/PAL3.exe.asm | grep -nE "offset off_56B688|70D8h"

# 3) PropUI 注解两版数字（29056 / 末两员 0x6fb8 mb_OK、0x7110 mb_OKRc）
python3 -c "import json;d=json.load(open('data/annotations/structs/PropUI.json'));km=d['known_members'];print(d['binary_size']);print({k:km[k]['name'] for k in ('0x6fb8','0x7110')})"

# 4) 差额分解（应打印 68 / 96 / 164）
python3 -c "print(0x7120-0x70DC, 0x7180-0x7120, 0x7180-0x70DC)"

# 5) JDHY 分配点与 Note_Item 向量构造器参数（应看到 46EB8h / 0DE8h / 24h / 262C8h）
sed -n '240582,240596p' original/PAL3.exe.asm
sed -n '257360,257372p' original/PAL3.exe.asm

# 6) 闭包：(0x262C8 + 36*0xDE8) 应等于 0x45768；0x46960+0x558 应等于 0x46EB8
python3 -c "print(hex(0x262C8+36*0xDE8), hex(0x46960+0x558))"

# 7) 377,700 全库零分配证据（应为 0 行）
grep -c "5C364h" original/PAL3.exe.asm

# 8) 分配普查里的三类尺寸与 ctor 记名
python3 -c "import json;d=json.load(open('data/status/probe_heap_alloc_census_20261126.json'));print([a for a in d['allocs'] if a['size'] in (290488,28892,105912)])"

# 9) 语料索引自证：注解基址 + 81*0xDE8 = 0x46C9C，落在第三个 UIRoleDialog(0x46960–0x46EB8) 内
python3 -c "a=0x634+81*0xDE8;print(hex(a), 0x46960 < a < 0x46EB8)"

# 10) 只读性自证（生成树两处应为空输出）
git status --short pal3/src asm/pal3

# 11) 语料索引分布（最大 81；用于证明索引是注解产物）
grep -ho "m_NoteItem\[[0-9]*\]" asm/pal3/decomp/UITitle_JDHY_*.json | sort -t'[' -k2 -n | uniq -c

# 12) pal3_names 对几个关键地址的记名（应看到 DestroyPages / InitUI / InitGameUI / InitGameSystems / Init）
python3 -c "import json;d=json.load(open('asm/pal3/pal3_names.json'))['functions'];print([(f['address'],f.get('class'),f.get('name')) for f in d if f['address'] in ('0x0046D140','0x004B01D0','0x004593C0','0x005232B0','0x004A4220')])"
```

---

## §5 未做的事（边界自证）

- 未写任何 `data/annotations/` 文件；本轮开始时工作树里已有的 `M RoleStatePanel.json` / `M ScreenEffectMgr.json` / `M UIFrameContainer.json` / `M SaleUI.json` 均为并发成员写入，非本卡。
- 未跑 `pipeline/cli.py` 的 apply/export/codegen/probe/match/loop 任何写盘子命令；未跑 `tools/census_struct_holes.py`（引用现有 `data/status/struct_holes_20261125.json` 时点 21:46:48）；未写 `data/status/`。
  - 说明：本轮 `git status` 里 `M data/status/{adjudication_queue,evidence_ledger,pal3_registry,struct_holes_20261125,vtable_transform_failures}` 与 `?? data/status/archive/r4_*`、`?? data/status/archive/s4_*` 均为并发卡（#13/#15 玄策、#9 青岚）写入，非本卡；本卡只读引用。
- 未改 `asm/pal3/` 与 `pal3/src/`（`git status --short pal3/src asm/pal3` 为空）。
- 未用 IDA MCP（未启动 `idb_open`）；凡需 UDT readback 的项已列 §3 E1/E6 而非下结论。
- 未给任何成员定名、未改类名、未给 `binary_size` 提修改值（那属实施卡）。

---

## §6 给下游的一句话结论

1. **PropUI**：真 `sizeof` 是 **28,892**（`0x70DC`，两处分配 + ctor 最高写 `0x70D8` 双证）。注解 29,056 多出的 **164 = 68（尾部成员越过真实末尾）+ 96（binary_size 尾填）**；`mb_OK@0x6FB8` 与 `mb_OKRc@0x7110` 两个成员在真实对象里没有对应位置，**实施卡应按 ctor 对象簇重建尾段，而不是平移这两个名字**。
2. **UITitle_JDHY**：这个 exe 里只有**一种**布局——`Note_Item[36] @0x262C8`，总长 `0x46EB8` 精确闭包；注解那份 `Note_Item[99] @0x634`（377,700B）**在本 exe 里从未被构造过**，`5C364` 零命中、零第二处分配。→ 落位依据用 ctor，不要用注解自洽值，也不要用槽跨度反推的 3,728。
3. 两条实施提醒：①`asm/pal3/decomp/UITitle_JDHY_*.json` 的 `m_NoteItem[i]` 索引是注解产物，**不能**当"数组有几项"的证据；②`pal3_names` 里这两个类的"构造器"条目都记成了别的名字（`DestroyPages` / `InitUI`），别按函数名推语义。
