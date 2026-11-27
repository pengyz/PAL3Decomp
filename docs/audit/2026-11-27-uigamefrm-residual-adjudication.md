# UIGameFrm 三处遗留二义裁决

- 日期：2026-11-27
- 卡：#85（tsk_01M8D0B2M4PM29Q68BQ1VS）
- 底稿：`docs/audit/2026-11-26-uigamefrm-expectation-baseline.md`（#32）
- 性质：只读裁决。本卡不改 annotation、不跑管线；仅新增本文件。
- 我的写面：`docs/audit/2026-11-27-uigamefrm-residual-adjudication.md`（新建）。

## 0. 结论摘要

| # | 事项 | 结论 | 采信值 |
|---|---|---|---|
| ① | 0x1394 资产族 | **交易（HockShop / Deal）面板标题对象**，不是剧情标题。`g_story` 只在同类另一个方法里做一次全局联动，不构成命名依据 | 保留对象，改语义名 |
| ② | 0xF40 96B | **96B 是对象尾部成员，不是 pad**。最终口径 **1108（0x454）**；1012 是声明侧（globals/注解）尺寸，不能容纳代码已访问的 +0x448/+0x44C/+0x450 | 1108 |
| ③ | 三处注解不符 | 0x104→UICaption(96)、0x164→RoleCameraCtrl(76)、0x38D0→UIEmote[6](13632)；另 0x1394 的 `char*` 同属错项，一并给处置 | 三处均判「注解错，应改类型」 |

三条都不是「待核收尾」：①②给结论，③给逐条处置；只有「0xF40 对象的**类身份**（RoleAtt 852 vs 声明名 UISceneMap 1012）」本身留下一步取证动作，且不影响本卡采信的 1108 口径。

## 1. 0x1394：剧情标题 vs 交易资产族

### 结论
**交易（当铺买卖）面板标题对象**。不是剧情标题。

### 证据（asm 行号 + 原文）

对象由 UIGameFrm ctor 原地构造、dtor 原地析构：

- ctor `sub_44F130`（asm:122358）：
  - `122552  lea ecx, [esi+1394h]`
  - `122553  call sub_44ADE0`（对象 ctor）
- dtor `sub_44F050`（asm:122290）：
  - `122319  lea ecx, [esi+1394h] ; this`
  - `122321  call sub_44ACE0`（对象 dtor；内部 `116353/116417 mov dword ptr [esi], offset off_56AFD4` 写表）

对象 ctor `sub_44ADE0`（asm:116472，decomp 名 `UITitle::InitRoles(int)`）全部资产：

| asm 行 | 原文 | 资产 |
|---|---|---|
| 116514 | `mov eax, off_59BA88 ; "UI\Assistant\Deal\FlagT.tga"` | 交易旗 T |
| 116533 | `mov ecx, off_59BA90 ; "UI\Assistant\Deal\FlagM.tga"` | 交易旗 M（循环 3 次） |
| 116554 | `mov ecx, off_59BA8C ; "UI\Assistant\Deal\FlagB.tga"` | 交易旗 B |
| 116586 | `mov ecx, off_59BA94 ; "SubGame\HockShop\Control\rawbtn"` | 当铺按钮底图 |
| 116655 / 116724 | 同上 `rawbtn` | 当铺按钮 ×2 |

尺寸常量也写在对象内：`116486 mov dword ptr [esi+54h], 320h`、`116493 mov dword ptr [esi+58h], 258h`（320×258，交易面板窗口尺寸）。

反侧（为什么不是剧情标题）：

- 同 ctor 内**没有任何剧情资产**（无 story/plot 图；116472–116720 区全部资产只有上述 4 个 Deal/HockShop 文件）。
- 全库 `g_story` 仅 1 处：`116901 push offset aGStory ; "g_story"`，位于**另一个方法** `sub_44B0F0`（asm:116720，`.rdata:0056AFDC` 挂同一张表）。它是对全局剧情变量的读写（`dword_C05F54`、`[esi+210Ch]`），说明该类在剧情场景有联动，**不足以把整对象命名为「剧情标题」**。
- 名字 `UITitle/InitRoles` 来自 decomp 语义推测，不是资产证据；命名铁律下不能反过来当归属依据。

### 不改会怎样
- `0x1394` 继续是 `m_pDialog char*`（8B），后面 9,512B 被当洞/被 UITitle 自身覆盖，错两处：成员类型错、语义名把交易面板标成剧情。
- 按名找剧情逻辑的人会落到交易资产构造函数，后续排障方向错误。

### 建议下一步（交实施卡）
- 类型改 `UITitle m_title`（9,520B）；校验 `sizeof(UITitle)=0x2530` 与 `0x1394+0x2530=0x38C4` 收口（dtor 下一段 `0x38C4` 对齐后接 `0x38D0` 数组）。
- 语义名按交易族正名（建议 `UIDealTitle`/`UIHockShopTitle`，name_note 记：ctor 资产 4 件全为 Deal/HockShop、尺寸 320×258、`g_story` 仅 1 处联动）；旧名 `UITitle` 进 CHANGE_LOG。

## 2. 0xF40：96B 二义（1012 vs 1108）

### 结论
**最终口径 1108（0x454）**。96B（0xF40+0x3F4=0x1334 至 0x1394）是**对象尾部真实成员存储**，不是对齐 pad、不是洞；1012 是声明侧尺寸（globals 切片类型 / 注解 `UISceneMap` size），与实例真实跨度不符。

### 证据（asm 行号 + 原文）

对象在 UIGameFrm 内原地构造/析构，物理边界由下一个子对象钉死：

- ctor：`122498 lea edi, [esi+0F40h]` → `122506 call sub_450F90`（对象 ctor）
- dtor：`122325 lea ecx, [esi+0F40h]` → `122327 call sub_450EB0`（对象 dtor）
- 下一个子对象 UITitle 在 `0x1394` 构造/析构（§1 的 122552/122319）⇒ 该对象可用跨度 = `0x1394-0xF40 = 0x454 = 1108`。

代码实际访问越过 1012：

| asm 行 | 原文 | 含义 |
|---|---|---|
| 126229 | `mov eax, [esi+448h]` | 尾部状态字段（0x448 > 1012=0x3F4） |
| 126239 | `mov dword ptr [esi+450h], 1` | 尾部标志置位 |
| 126245 | `fadd dword ptr [esi+44Ch]` / `fst dword ptr [esi+44Ch]` | 尾部浮点累加 |
| 126253 | `mov dword ptr [esi+450h], 0` | 尾部标志清零 |

这些指令在 `sub_4515E0`（`asm:126151`，`.rdata:0056B154` 即表 `0x56B140` 槽 5，`HandleInput`），而 `0xF40` 对象 dtor 写两层表：

- `125510 mov dword ptr [esi], offset off_56B14C`
- `125511 mov dword ptr [edi], offset off_56B140`（`edi=esi+48h`）

⇒ `0x448/0x44C/0x450` 是该对象自己的成员访问，1012（0x3F4）根本容不下，**1108 才闭合**。

1012 的来源与不可采信理由：

- 1012 出现在 globals 切片类型声明与注解 `UISceneMap`（`data/annotations/structs/UISceneMap.json`：size 1012、vt `0x56B0B4`、末员 `m_state@0x3F0`）。
- 但 `0xF40` 对象写的是 `0x56B14C/0x56B140`，与 `0x56B0B4` **不是同一张表**；且 dtor 名 `~RoleAtt`（注解 `RoleAtt.json` size 852、vt `0x56B140`）。
- ⇒ 1012 是**声明侧（类型/globals）尺寸**，RoleAtt 852 是**注解侧被截断的尺寸**；两者都小于代码已访问的 0x450。实例尺寸以物理跨度 1108 为准。

### 不改会怎样
- 当前注解 `unsigned char[1108]` 虽碰巧盖住 96B，但类型是裸字节：`0x448/0x44C/0x450` 三个活字段不落成员，洞计量把它们当「已覆盖」，实际是**无类型覆盖**，换任何工具读都拿不到语义。
- 若改回 1012，96B 变洞，且 `HandleInput` 的访问越界（注释/审计都会报错），还会把 `0x1334–0x1394` 误记为 pad。

### 建议下一步（交实施卡）
- `0xF40` 采用 `X m_sceneAtt`（1108B）或 `X + char pad[96]` 两段式；X 的类身份与 size 单独立卡：以 `HandleInput` 的 0x448/0x44C/0x450 为下界，补 RoleAtt 尾部成员（现 852/0x354 明显截断），并裁决 `UISceneMap 1012 / RoleAtt 852` 两个注解谁是真类。
- 本卡口径已定：**UIGameFrm 侧成员跨度 1108，96B 计入对象内部，不计洞**。

## 3. 三处注解与二进制不符（逐条处置）

判定一律「注解错」，依据是 UIGameFrm ctor/dtor 的原地构造/析构调用点（A 级：lea + call 目标唯一、目标 dtor 写表可核）。

### 3.1 `0x104`：`m_nInit UIWnd*` → `UICaption`（96B）

| asm 行 | 原文 |
|---|---|
| 122566 | `mov edx, [esi+104h]` |
| 122567 | `lea edi, [esi+104h]`（随后 `call dword ptr [...]`，对象方法调用） |
| 122338 | `lea ecx, [esi+104h]` → `122340 call sub_44A7F0`（UICaption dtor） |

反证：`UICaption.json` size 96、vt `0x56AFB0`/`0x56AFA4`；dtor `sub_44A7F0` 内 `115848 mov dword ptr [esi], offset off_56AFB0`。指针写法（8B）与 96B 对象构造/dtor 直接矛盾。

**处置**：改 `UICaption m_caption;`（96B）。不改会怎样：0x104–0x164 的 96B 被当指针+洞，紧邻的 0x164 起点也会被误算。

### 3.2 `0x164`：`m_nSaveSlot int` → `RoleCameraCtrl`（76B）

| asm 行 | 原文 |
|---|---|
| 122549 | `lea ecx, [esi+164h]` → `122550 call sub_450B30`（RoleCameraCtrl ctor） |
| 122335 | `lea ecx, [esi+164h]` → `122337 call sub_450AD0`（dtor；`125000/125060 mov dword ptr [esi], offset off_56B120` 写表） |

`RoleCameraCtrl.json` size 76=0x4C、vt `0x56B120`，与 `0x164+0x4C=0x1B0` 对齐（#32 段 6 预期）。

**处置**：改 `RoleCameraCtrl m_cameraCtrl;`（76B）。不改会怎样：`int` 只占 4B，后面 72B 被计洞，且把 ctor 调用 `sub_450B30` 当普通函数调用漏归属。

### 3.3 `0x38D0`：`m_aItemData int` → `UIEmote[6]`（6×2272=13,632）

| asm 行 | 原文 |
|---|---|
| 122314 | `lea eax, [esi+38D0h]` |
| 122316 | `push 8E0h` |
| 122317 | `push eax` |
| 122319 | `call ??_M@YGXPAXIHP6EX0@Z@Z`（eh vector destructor iterator，参数含 6 与 `sub_44E5E0`） |

ctor 侧同址：`122483 lea edi, [esi+38D0h]`（随后 `??_L` 构造 6 个元素）。`UIEmote.json` size 2272=0x8E0，`0x8E0×6=0x3540=13,632`，`0x38D0+0x3540=0x6E10`，与下一指针成员 `0x6E10` 收口。

反证：#32 已记「0x38D0 仍是单个 int 且 0x38D0–0x6E10 报洞 ⇒ 与 `??_M(0x8E0,6)` 矛盾」。

**处置**：改 `UIEmote m_emotes[6];`（13,632B）。不改会怎样：13,632B 全进洞，且 ctor 的 `??_L` 构造点无法归属；这也是 UIGameFrm 洞量最大的单点。

## 4. 三段结论的证据强度与已知风险

| 项 | 强度 | 风险/边界 |
|---|---|---|
| 0x1394=交易族 | A（ctor 资产全表 + 尺寸常量 + 反侧 g_story 仅 1 处） | 「剧情联动」说明该类可跨场景使用；命名取交易语义是资产证据优先，非「唯一使用场景」断言 |
| 0xF40=1108 | B+（物理跨度 A，代码访问 A；类身份/尺寸注解互相矛盾） | 对象**类身份**（RoleAtt 852 vs UISceneMap 1012）未定，另立卡；本卡只定 UIGameFrm 成员跨度 |
| 三处注解 | A（ctor/dtor 成对 lea+call，dtor 写表可核） | 改类型会改变 codegen 产物（成员声明），须走 loop 门禁；不改则继续算错 |

## 5. 只读自证

```
$ git status --porcelain
?? docs/audit/2026-11-27-uigamefrm-residual-adjudication.md
```

- 未修改 `data/annotations/`、`pal3/src`、`data/status/`。
- 未运行 `pipeline/cli.py` 任何子命令、未跑 match/loop。
- 所有数字与行号均来自本次 `original/PAL3.exe.asm` 只读检索（grep/sed 输出见 §1–§3）。
