# EquipUI 三处缺口补齐（#67 · 只读）

日期：2026-11-27 · 卡号 #67（`tsk_01M8CTQJ1P94HTC1RMVGAB`）· 生成器 `docs/ui-inventory/2026-11-27-equipui-gap-fill-gen.py`

## §0 口径

- **读什么**：#51 清单（`docs/audit/2026-11-27-r7-placement-exec-plans.md` §2 EquipUI 48 行表 + §7 缺口注记）、注解 `data/annotations/structs/EquipUI.json`、census `data/status/struct_holes_20261125.json`、汇编 `original/PAL3.exe.asm`。
- **行号**：汇编文件行号（非 VA）。本文件所有 asm 行号由生成器 `locate()` 在指定区间内正则求得，必须唯一命中，否则断言失败、不出稿。
- **不做的事**：不裁决归属、不命名、不改注解、不跑管线。类型列写的是「按现有证据能写进注解的形态」，名字沿用 #51 候选或标「待补证」。
- **为什么要补**：#51 的三处缺口注记（§7）只写了「漏建 + 注解现状」，没有写「应当落成什么」。实施卡照 §7 只能知道有问题，不能照它落位。

## §1 三处缺口清册

| # | 缺口 | 偏移 / 长度 | #51 清单现在怎么写 | 注解现在是什么 | 本卡结论（应当落成什么） |
|---|---|---|---|---|---|
| G1 | `0x26C–0x1414` 整段 | `0x26C` / 4,520B（头块尾 40B + 19 个子段 4,480B） | 表里拆成 19 行（#3–#21）都在，但 §7 只写「注解在 0x26C 后直接跳到 0x1414」 | `0x178 m_EquipData st_Manager`（244B，止 `0x26C`）之后无任何成员，直到 `0x1414 m_par` | `0x26C` 补 `m_unk_0x26C char[40]` + 5 个私有 152B 容器落成员 + 共用层 14 段并入整块 `m_sharedTabBarBlock`（0x45C，3,720B），见 §4；**不引入 `m_header`/`m_rcWindow`/`m_szBuf`** |
| G2 | `UIRoleDialog@0x25CA0` | `0x25CA0` / 1,368B | 第 25 行 `UIRoleDialog 1368B` → `m_roleDialog`，A 级 | census 洞（`0x25C14–0x261F8` 共 1,508B，含前面 `m_fxState` 140B） | 建 `m_roleDialog : UIRoleDialog`（1368B），落位后该洞剩 140B（`m_fxState`），见 §2 |
| G3 | `6×1208@0x2DB10` | `0x2DB10` / 7,248B | 第 38 行 `cls_43dfc0 1208B ×6（对话框）` → `m_dialogs[6]`，A- 级 | census 洞（整段 7,248B），注解无成员 | 建 `m_dialogs[6]`，元素 1,208B；**类名未证**，类型列必须写「未归属具名类（vtable `0x56AD40`）」，见 §3 |

## §2 `UIRoleDialog@0x25CA0`：元素尺寸的独立证据

清单与注解都说 1,368B，但卡面要求「不能只引注解」。三条互相独立的读数：

1. **ctor 最高写偏移**：`sub_4A12F0`（L236287）里最高一笔写是 `mov     [esi+550h], al`（L236332）→ 对象至少到 `0x551`；
2. **EquipUI 内实例步长**：`0x25CA0` 的 ctor 调用（L223749）之后，下一段起点 `0x261F8` → 步长 `0x558` = **1,368**；
3. **SkillUI 内同 ctor 两个实例步长**：L441674 `lea     ecx, [esi+18384h]` / L441680 `lea     ecx, [esi+188DCh]` → `0x188DC − 0x18384 = 0x558` = **1,368**（与 EquipUI 同一 ctor、不同宿主类，互相独立）。

结论：`UIRoleDialog` 元素尺寸 = **1,368B**（`0x558`）。ctor 写止于 `0x551`，余 7B 为对齐填充；基类为 `UIFrameWnd`（首调 `call    sub_43BB70` L236306，注解同口径），本类表 `0x56E190`（L236336 写）。

## §3 `6×1208@0x2DB10`：类名结论与占位法

### 3.1 结论：类名**未证**，不能直接引用

- 元素 ctor 是 `sub_43DFC0`（`proc` L96953）：首调 `sub_445AA0`（`UIWnd` 族基类 ctor），末尾 `mov     dword ptr [esi], offset off_56AD40`（L97036）→ 类表 `0x56AD40`。
- `0x56AD40` 是 **8 槽表**（表头 L535694）：`sub_445E70` / `sub_43E8A0` / `sub_43EBE0` / `sub_43E520` / `sub_445B90` / `sub_43E100` / `sub_43E480` / `sub_43E1C0`。与 `UIListBox`（`0x56AD20`，7 槽，Render `sub_43DDF0`）不同表、不同槽数；与 `UIButton`（`0x56AD64`）也不同表。
- **名字层不可用**：`asm/pal3/pal3_names.json` 把 `0x0043DFC0` 记作 `UIListBox::UpdateKeyCtrl` —— 与该地址的实际形态矛盾（它先调基类 ctor、再写本类表、`retn` 无参数，是**构造函数**，不可能是 `UpdateKeyCtrl`）。名字层另有已证错的例子（#59 E5），故只作线索。
- ⇒ 现有注解里**没有**同类（无 1,208B 且表 `0x56AD40` 的类条目），所以这一行**不能直接引用类型名**。

### 3.2 元素尺寸：两条独立证据

1. **ctor 最高写偏移**：`mov     [esi+4B4h], edi`（L97019，dword）→ 对象到 `0x4B8` = **1,208B**；
2. **实例步长**：六次 ctor 调用步长恒为 `0x4B8`，见下表。

| # | 实例偏移 | `lea` 行（ctor 内） | `call` 行 |
|---|---|---|---|
| 1 | `0x2db10` | L223808 `lea     ecx, [esi+2DB10h]` | L223810 `call    sub_43DFC0` |
| 2 | `0x2dfc8` | L223811 `lea     ecx, [esi+2DFC8h]` | L223813 `call    sub_43DFC0` |
| 3 | `0x2e480` | L223814 `lea     ecx, [esi+2E480h]` | L223816 `call    sub_43DFC0` |
| 4 | `0x2e938` | L223817 `lea     ecx, [esi+2E938h]` | L223819 `call    sub_43DFC0` |
| 5 | `0x2edf0` | L223820 `lea     ecx, [esi+2EDF0h]` | L223822 `call    sub_43DFC0` |
| 6 | `0x2f2a8` | L223823 `lea     ecx, [esi+2F2A8h]` | L223825 `call    sub_43DFC0` |

末实例 `0x2F2A8 + 0x4B8 = 0x2F760` = 下一段（`0x2F760`）起点 ⇒ 尺寸闭合，无尾缝。

### 3.3 占位法（禁 void* / 字节数组 / 地址名）

- 允许：`m_dialogs[6]`，类型列写 **「未归属具名类（vtable `0x56AD40`，1,208B）」**，并在实施卡里挂一条前置：「为 `0x56AD40` 的类建条目并定名（归属卡）」。
- 禁止：`void*`、`unsigned char[7248]`（等于把 #51 已证的东西退回去）；也禁止把 `cls_43dfc0` 当最终名（地址名属伪语义命名，违反命名铁律）。
- 若落位卡必须先落位：不能把 7,248B 写成单个 `unsigned char[7248]`；正确形式是保留 6 个实例的结构（`m_dialogs[6]`），只把元素类型写「具名类待定」，这样后续定名时不需要重排偏移。

### 3.4 可见行为（能证到的部分）

`OnMessage` 的 `switch`（`cmp ebx, 5` / `jmp ds:jpt_49AF2E[ebx*4]`，L226525–226529）有 6 个 case；每个 case 对 6 个实例都调 slot0，**只有一个收到 `push 1`（显示/激活），其余 5 个收到 `push ebp`=`0`（关闭）**。逐 case 机器读数：

| case（`ebx`） | 被激活实例 | `push 1` 行（本卡回读） | 同一 case 内其余 5 个实例 |
|---|---|---|---|
| 0 | `0x2db10` | L226534 `push    1` | `push ebp`（=0，关闭） |
| 1 | `0x2dfc8` | L226578 `push    1` | `push ebp`（=0，关闭） |
| 2 | `0x2e480` | L226622 `push    1` | `push ebp`（=0，关闭） |
| 3 | `0x2e938` | L226666 `push    1` | `push ebp`（=0，关闭） |
| 4 | `0x2edf0` | L226710 `push    1` | `push ebp`（=0，关闭） |
| 5 | `0x2f2a8` | L226764 `push    1` | `push ebp`（=0，关闭） |

⇒ 6 个实例 = **互斥的 6 个列表/对话框页**（case k 激活第 k 个实例，k=0..5）。被激活的那个还额外调 `sub_43F5B0(idx)`（L99226 起，体里 `[esi+0x460] = idx − [esi+0x45C]`、钳到 ≥0）⇒ 语义是「把列表滚到第 idx 项」。这足以支撑「元素是 1,208B 的列表类控件」这一形态判断，但不足以命名该类。

## §4 `0x26C–0x1414`：为什么会漏、应当怎么落

### 4.1 漏因（可核对）

- 注解在 `0x178 m_EquipData st_Manager`（244B）之后直接跳到 `0x1414 m_par`；`0x178 + 244 = 0x26C` 正好是断点 ⇒ 缺的正是「头块剩下 40B + 19 个 ctor 内联构建的子对象」。
- 这 19 个子对象**全部由 ctor 内联建**（`sub_4422E0` / `sub_43A770` / `??_L`，L223665 起），不是间接构造；所以漏因不是「构造藏在别处」，而是**注解只把头部当成一个 `st_Manager` 就收了尾，没有走到 ctor 的后半段**。
- 佐证：#51 清单本身是照 ctor 建的（19 行齐全、行号可回指），所以这一段是「注解缺、清单不缺」；census 只能把它记成一个 4,520B 的洞。

### 4.2 应当落成的形态（先列已证事实，再给无重叠方案）

**已证事实（逐条可回指）**

| 偏移 | 宽度 | 事实 | 证据 |
|---|---:|---|---|
| `0x48` / `0x4C` | 4 + 4 | 注解现有 `bkWndX` / `bkWndY`（int）；**本卡与 #63 C5 都没找到写点** ⇒ 内容未证，名字不动、也不作为事实引用 | 注解；#63 §C5 |
| `0x50` | 256 | 注解 `buf char[256]`（`0x50–0x150`）；本卡在 EquipUI 方法区未见 `[esi+50h]` 直接访问 ⇒ 只作注解现状 | 注解 |
| `0x58` / `0x5C` | 4 + 4 | **宽 800 / 高 600**：ctor 写 `mov     dword ptr [esi+58h], 320h`（L223667）/ `mov     dword ptr [esi+5Ch], 258h`（L223668）；方法里又读同一对 `mov     edx, [esi+5Ch]`（L224670）/ `mov     eax, [esi+58h]`（L224673）⇒ 这两个 dword 是尺寸而非位置，落在 `buf+8` / `buf+0xC` | L223667 / L223668 / L224670 / L224673 |
| `0x68` | 4 | ctor 写 0 | L223669 |
| `0x178` | 244 | `st_Manager`（头块内 `+0x130`），止 `0x26C` | 注解 `binary_size` |
| `0x26C–0x294` | 40 | 尾 40B，ctor 逐字段写 `0x26C/0x274/0x279/0x27C/0x280/0x284/0x288/0x28D/0x28E/0x28F/0x290`，从 L223670 到 L223680 | L223670–L223680 |

**方案 A（推荐，零重叠）**：现有成员一个都不动（`0x48/0x4C/0x50/0x150/0x154/…/0x178`），只做两件事：

- `0x26C` 补尾成员 `m_unk_0x26C char[40]`：40B 的**写点**已证，但 `0x26C/0x274/0x279…` 各自语义未证，所以按 `m_unk_<offset>` 落，不拆成 `flags`；
- 19 个子段按 §4.3 落（5 个私有 152B 容器逐个 + 共用层 3,720B 整块），使 40 + 760 + 3,720 = 4,520 全部有落位形态。

**宽高的落法（关键）**：`0x58/0x5C` 在 `buf[256]` 内（`buf+8` / `buf+0xC`）。要显式化只能把 `buf` 换成 **视图 struct**（`{ char pad[8]; int w; int h; char pad2[240]; }`），**不能**另立 `m_rcWindow`（16B `tagRECT` 会与 `0x50` 起 8 字节重叠）、也不能并列第二个 `m_szBuf`（同一存储两成员）。

**方案 B（若实施卡坚持要 588B 的 `m_header` 一行）**：必须把现有 `0x48/0x4C/0x50/0x150/0x154/…/0x178` 全部搬进 inline struct，宽高作为 `buf` 视图字段；代价是一次牵动 7+ 个现有成员，且 `0x48/0x4C/0x50` 语义仍未证也要跟着搬。两种方案都不再用 `m_rcWindow` / `m_szBuf` 这两个无 asm 证据的名字。

### 4.3 19 个子段（本卡逐行回读 ctor 行号）

**构造与归属要分开说**：这 19 个实例**都在 EquipUI ctor 里内联构造**（下文每行都能回指 `lea`/`call`），但其中 14 个（#6–#19）是共用层控件——同一套偏移/资产在 A5 `sub_4993D0` 里还会被再建一次（wrapper `sub_49F2E0` 以宿主为 this 调用，L240615），所以**落位不逐个命名**，用整块收口（与 #61 对 MainPropUI 共用层的 `m_sharedTabBarBlock` 同形）。

共用层整块：`m_sharedTabBarBlock`，`0x45C`–`0x12E4`，**3,720B** = 3×152（StpBar）+ 9×344（页签）+ 152（Effect）+ 16（页签栏状态）。

| # | 偏移 | 长度 | 类型（#51） | 拟用名（#51） | 等级 | ctor/构造行（本卡回读） | 落位方式 |
|---|---|---|---|---|---|---|---|
| 3 | `0x294` | 152 | UIFrameContainer 152B | m_frame152_0 | A- | L223665 `lea     ecx, [esi+294h] ; void *` | 落成员 |
| 4 | `0x32C` | 152 | UIFrameContainer 152B | m_frame152_1 | A- | L223682 `lea     ecx, [esi+32Ch] ; void *` | 落成员 |
| 5 | `0x3C4` | 152 | UIFrameContainer 152B | m_frame152_2 | A- | L223685 `lea     ecx, [esi+3C4h] ; void *` | 落成员 |
| 6 | `0x45C` | 152 | UIFrameContainer 152B（共用层 StpBarL） | —（共用层，随整块落） | A | L223688 `lea     ecx, [esi+45Ch] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x000） |
| 7 | `0x4F4` | 152 | UIFrameContainer 152B（共用层 StpBarM） | —（共用层，随整块落） | A | L223691 `lea     ecx, [esi+4F4h] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x098） |
| 8 | `0x58C` | 152 | UIFrameContainer 152B（共用层 StpBarR） | —（共用层，随整块落） | A | L223694 `lea     ecx, [esi+58Ch] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x130） |
| 9 | `0x624` | 344 | UIButton 344B（共用层 State 页签） | —（共用层，随整块落） | A | L223697 `lea     ecx, [esi+624h] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x1C8） |
| 10 | `0x77C` | 344 | UIButton 344B（共用层 Magic 页签） | —（共用层，随整块落） | A | L223700 `lea     ecx, [esi+77Ch] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x320） |
| 11 | `0x8D4` | 344 | UIButton 344B（共用层 Equip 页签） | —（共用层，随整块落） | A | L223703 `lea     ecx, [esi+8D4h] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x478） |
| 12 | `0xA2C` | 344 | UIButton 344B（共用层 Prop 页签，身份页） | —（共用层，随整块落） | A | L223706 `lea     ecx, [esi+0A2Ch] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x5D0） |
| 13 | `0xB84` | 344 | UIButton 344B（共用层 Sword 页签） | —（共用层，随整块落） | A | L223709 `lea     ecx, [esi+0B84h] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x728） |
| 14 | `0xCDC` | 344 | UIButton 344B（共用层 JusticeBook 页签） | —（共用层，随整块落） | A | L223712 `lea     ecx, [esi+0CDCh] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x880） |
| 15 | `0xE34` | 344 | UIButton 344B（共用层 Battle_Array 页签） | —（共用层，随整块落） | A | L223715 `lea     ecx, [esi+0E34h] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0x9D8） |
| 16 | `0xF8C` | 344 | UIButton 344B（共用层 System 页签） | —（共用层，随整块落） | A | L223718 `lea     ecx, [esi+0F8Ch] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0xB30） |
| 17 | `0x10E4` | 344 | UIButton 344B（共用层 Exit 页签） | —（共用层，随整块落） | A | L223721 `lea     ecx, [esi+10E4h] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0xC88） |
| 18 | `0x123C` | 152 | UIStatic 152B（共用层 Effect 页签） | —（共用层，随整块落） | A | L223724 `lea     ecx, [esi+123Ch] ; void *` | 并入 `m_sharedTabBarBlock`（块内 +0xDE0） |
| 19 | `0x12D4` | 16 | 4×dword（共用层页签栏状态） | —（共用层，随整块落） | A- | L224421 `lea     edi, [esi+12D4h]` | 并入 `m_sharedTabBarBlock`（块内 +0xE78） |
| 20 | `0x12E4` | 152 | UIFrameContainer 152B | m_frame152_3 | A- | L223727 `lea     ecx, [esi+12E4h] ; void *` | 落成员 |
| 21 | `0x137C` | 152 | UIFrameContainer 152B | m_frame152_4 | A- | L223730 `lea     ecx, [esi+137Ch] ; void *` | 落成员 |

求和校验：19 行 = 4,480B；加头块尾 40B = **4,520B = `0x1414 − 0x26C`**。

**落位形态的闭合**：头块尾 40（`m_unk_0x26C`）+ 5 个私有 152B 容器（760B）+ 共用层整块（3,720B）= **4,520B** = `0x1414 − 0x26C` ⇒ G1 的 4,520B 全部有落法，**不留洞**。

头块的两个可直接核对的锚点：`mov     dword ptr [esi+58h], 320h`（L223667）/ `mov     dword ptr [esi+5Ch], 258h`（L223668）⇒ 宽高真值在 `0x58`/`0x5C`（注解读 `0x48 bkWndX`/`0x4C bkWndY` 是错位，见 #63 C5）；尾 40B 从 `mov     [esi+26Ch], bl`（L223670）到 `mov     [esi+290h], ebx`（L223680）。

## §5 闭合

| 项 | 字节 | 算式 |
|---|---:|---|
| G1 `0x26C–0x1414` | 4,520 | 40（`m_unk_0x26C`）+ 760（5×152 私有容器）+ 3,720（共用层整块）= 4,520 |
| G2 `UIRoleDialog` | 1,368 | 1,508（census 洞）− 140（`m_fxState`） |
| G3 `6×1208` | 7,248 | 6 × 1,208 |
| 三处合计 | 13,136 | 4,520 + 1,368 + 7,248 |
| 其余 census 洞 | 2,824 | 776（`0x2C184`）+ 388（`0x2D26C`）+ 1,440（`0x2F864`）+ 80（`0x40FC4`）+ 140（`m_fxState`） |
| **census 洞合计** | **15,960** | 13,136 + 2,824 |
| 注解已声明区 | 250,300 | 266,260 − 15,960 |
| **类尺寸** | **266,260** | 洞 + 已声明 |

## §6 复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 docs/ui-inventory/2026-11-27-equipui-gap-fill-gen.py   # 直接写报告（不靠 shell 重定向）
```

## §7 只读自证（生成时实跑，照抄）

```
(pal3/src asm/pal3 无输出)
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
?? docs/ui-inventory/
```

