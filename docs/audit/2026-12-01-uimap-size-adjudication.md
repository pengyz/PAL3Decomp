# UIMap 族尺寸身份裁决：0x56ad20(72) vs 0x56ad40(>=1208)、0x4B8 vs 0x508

- 任务：#129（`tsk_01M8M13EXK8V7TKTS5CYQW`），承接 #127/#117/#80
- 产物：本文件 + `data/status/uimap_size_adjudication_20261201.json`
- 边界：**零落地**。`data/annotations/`、`pal3/src`、`pipeline/` 本卡未改；未跑 apply/export/codegen/probe/match。
- 现树 `git status --porcelain data/annotations/structs` 只有 1 行 `M UIButton.json`，是 #123 已验收未提交的改动（`0x5c` BYTE→char），与本卡无关。
- 数据源：`data/status/_disasm_cache.txt`（objdump of `original/PAL3.exe`）、`original/PAL3.exe` 的 `.rdata` 直读、`data/pdb/pdb_export.json`（PAL3A 的 PDB，只能当参考，地址不通用）。

## 1. 结论摘要

| 符号 | ctor | vtable | PAL3 二进制 size | PAL3A PDB size | 判定 |
|---|---|---|---|---|---|
| **UIFrameWnd** | `0x43dcd0` | `0x56ad20` | **72（0x48）** | 72 | A 级 |
| **UIListBox** | `0x43dfc0` | `0x56ad40` | **1208（0x4B8）** | 1288（0x508） | A 级 |
| UIDialog（推断） | `0x43bb70` | `0x56acb8` | 72（0x48） | 72 | B 级，待独立卡确认 |

1. **0x56ad20 不是 UIListBox，是 UIFrameWnd。** 依据：它的 ctor `0x43dcd0` 被 PDB 里 41 个 UIFrameWnd 子类的 ctor 调用（SwordUI `0x4a6f32`、MainEquipUI `0x47931f`、UIScenePanel `0x44ba81`、CCBUIPanel `0x4460ed` 等 42 个调用点）；它的 slot3 `0x43de40` 把 `[esi+0x44]` 当 `gbTexture *` 释放（`test ecx,ecx; call [0x56a58c]; mov [esi+0x44],0`），正好是 PDB UIFrameWnd 的 `m_pbktex`。
2. **0x56ad40 才是 UIListBox，PAL3 size = 0x4B8 = 1208。** 依据：ctor `0x43dfc0` 写 `[esi+0x44..0x47]` 四字节颜色（PDB `m_selcolor@68`）、在 `+0x50` 构造 UIScrollBar（`call 0x4410f0`）、在 `+0x1b4` 建 8×0x54 的列数组（`0x553627/0x553549`），尾部写到 `[esi+0x4b4]`；另有 `push 0x4b8; call operator new(0x55353b); call 0x43dfc0` 的直接分配证据（`0x519d05→0x519d27`，另两处 `0x51a558`/`0x51aeaa`）。PDB 的 1288 是 PAL3A 版本，多出的 0x50 在 PAL3 里不存在。
3. **0x4B8 vs 0x508 的裁决**：0x4B8 是 PAL3 二进制的真实占位；0x508 只存在于注解/PDB 层（PAL3A 的 `UIListBox=1288=0x508`）。全库没有任何一处二进制构造步长是 0x508（`push 0x508` 命中 0，见 #127 E22）；9 组连续构造站点实测 0x4B8/0x4BC。**不存在「0x508 指向第三类」的情况**——它是同一类在另一版本 PDB 里的尺寸。
4. **1208 现在不能直接落地**：当前 `UIListBox.json` 的 72B/`0x56ad20` 身份实为 UIFrameWnd，直接改 `binary_size=1208` 会把 UIFrameWnd 的全部子类布局抬 0x458，而真 UIListBox 的方法/成员仍挂在错的类上。落地必须先做名称-身份互换与偏移重推（§4）。

5. **UIMap 不是本题的两个 72B/1208B 类**：注释侧 `UIMap` 是 152B、vtable `0x56adac`（`data/annotations/structs/UIMap.json:3`），独立于 `0x56ad20`/`0x56ad40`；本卡的「UIMap 族」只取任务标题的宽义，实际裁决对象是 UIFrameWnd 与 UIListBox。

## 2. 身份裁决证据（>=8 条，VA + 原文）

| # | VA | 原文 | 说明 | cache 行 |
|---|---|---|---|---|
| I1 | `0x43dcd0` | `push esi; mov esi,ecx; call 0x445aa0; mov [esi],0x56ad20; mov [esi+0x44],0; mov eax,esi; ret` | 72B 类 ctor，写表 `0x56ad20` | 82386–82391 |
| I2 | `0x43de40` | `mov ecx,[esi+0x44]; test ecx,ecx; call [0x56a58c]; mov [esi+0x44],0; call 0x445c10` | slot3 把 `+0x44` 当纹理指针释放 ⇒ `m_pbktex` | 82523–82533 |
| I3 | `0x43bb70` | `call 0x445aa0; mov [esi],0x56acb8; mov [esi+0x44],0; ret` | 另一个 72B 类 ctor（推断 UIDialog，`m_bmodal` int 不释放） | 79765–79772 |
| I4 | `0x4a130d` | UIRoleDialog ctor 内 `call 0x43bb70` | PDB：UIRoleDialog 的基类=UIDialog ⇒ `0x43bb70` 是对话框基类 | 203489 |
| I5 | `0x4a6f32` / `0x47931f` / `0x44ba81` / `0x4460ed` | SwordUI/MainEquipUI/UIScenePanel/CCBUIPanel ctor 首调 `call 0x43dcd0` | PDB：SwordUI/MainEquipUI 基类=UIFrameWnd ⇒ `0x43dcd0`=UIFrameWnd | 210755 / 154823 / 100571 / 94368 |
| I6 | `0x43dfc0` | `call 0x445aa0; ...; mov [esi],0x56ad40` | 大 ctor 直接调 UIWnd ctor（PDB：UIListBox 基类=UIWnd），不经过 `0x43dcd0` | 82708 / 82775 |
| I7 | `0x43e00e` | `lea ecx,[esi+0x50]; call 0x4410f0` | `+0x50` = PDB `m_scrollbar`（UIScrollBar） | 82733 |
| I8 | `0x43e024` | `push 8; lea ecx,[esi+0x1b4]; push 0x54; call 0x553627` | 8 列×0x54 的列数组 = PDB `m_column UILBColumn[8]` | 82738 |
| I9 | `0x43e0cb` | `mov [esi+0x4a4],edi`（同段还有 `[esi+0x4ac]`、`[esi+0x4b4]`） | 体内最大写 `0x4b4` ⇒ size >= `0x4B8` | 82771 |
| I10 | `0x519d05` / `0x519d27` | `push 0x4b8; call 0x55353b(operator new)` … `call 0x43dfc0` | **直接分配 0x4B8 字节**，同一对象交给 ctor `0x43dfc0` ⇒ size=0x4B8 | 365533 / 365542 |
| I11 | `.rdata 0x56ad20` | 7 个代码指针 + `0x41400000` 表尾：`445e70,43ddf0,445c60,43de40,445b90,43dcf0,445d10` | 72B 类表 | PE 直读 |
| I12 | `.rdata 0x56ad40` | 8 个代码指针 + 表尾：`445e70,43e8a0,43ebe0,43e520,445b90,43e100,43e480,43e1c0` | 大类的表（slot0/4 与 72B 类同址=共同 UIWnd 基） | PE 直读 |

> 表尾 `0x41400000` 是 float 256.0，作为 vtable 结束哨兵（本仓既有识别法），不是函数指针。

## 3. 步长归属拆分：0x4B8/0x4BC 是谁、0x508 在哪

### 3.1 二进制里连续构造 UIListBox 的站点（全量，9 组）

| 函数 | 首偏移 | 个数 | 步长 | cache 行 |
|---|---|---|---|---|
| `RenderTarget::InitChildPanels`（0x4867f0） | 0x3a8c4 | 8 | **0x4B8** | 171203+ |
| `EquipUI::EquipUI`（0x498820） | 0x2db10 | 6 | **0x4B8** | 192867+ |
| `SwordUI::SwordUI`（0x4a6f10） | 0x5f360 | 6 | **0x4B8** | 211029+ |
| `UIListBox::InitWithPalScript`（0x470a60，类名待重核） | 0x1bcb4 | 6 | **0x4BC** | 144590+ |
| `MainEquipUI::MainEquipUI`（0x479300） | 0x28d40 | 1 | — | 154928 |
| `PropUI::InitUI`（0x46d140） | 0x6104 | 1 | — | 140447 |
| `SaleUI::SaleUI`（0x45a7b0） | 0x18384 | 1 | — | 120683 |
| `MainPropUI::MainPropUI`（0x4909f0） | 0x35144 | 1 | — | 183496 |
| `UIListBox::UIListBox_Init`（0x451850） | 0x58，下一成员 0x510 | 1 | **0x4B8** | 108501/108504 |

- 0x4B8 = 1208 = `sizeof(UIListBox)`（PAL3），与 I10 的 `operator new(0x4b8)` 互证。
- 0x4BC = 1212 = 1208 + 4：该函数构造的是 1208 基类 + 4 字节的派生类型（或多一层对齐），仍是 >=0x4B8 的上界，不影响「小于 0x508」的结论。
- 全库没有任何一处 `push 0x508`、`imul *,0x508`、`add reg,0x508` 的构造/数组索引步长。

### 3.2 注解里的 0x508 从哪来

| 类 | 注解 | 二进制 | 裁决 |
|---|---|---|---|
| MagicUI | 7 个 `ml_*` @0x3366c..0x3549c，步长 0x508 | 这些偏移处无任何 ctor 调用；二进制内联 UIListBox 步长 0x4B8 | 注解按 PAL3A PDB 布局，PAL3 需重推 |
| MainEquipUI | `ml_Equiplist@0x316b0` | ctor 在 0x28d40 构造 1 个 | 偏移不符，需重推 |
| PropUI | `ml_ListProp@0x6474` | InitUI 在 0x6104 构造 | 偏移差 0x370，需重推 |
| SaleUI | `m_ListBoxes[17]@0x18384` | 只在 0x18384 构造 1 个 | 偏移对，数组个数 17 需重推 |
| UIRoleSelect | `m_list@0x58` | `lea [esi+0x58]` 构造，下一成员 +0x510 | 与 0x4B8 一致 |

结论：0x508 不是第三类的步长，而是 PAL3A PDB 的 `UIListBox=0x508` 被注解沿用；PAL3 真类是 0x4B8。

## 4. 1208 能否落地、要同步哪些类

**结论：现在不能直接落地（`can_land_1208_directly=false`）。** 原因：当前 `UIListBox` 注解的 72B/`0x56ad20` 身份实为 UIFrameWnd，直接改尺寸会同时犯两个错——抬升 41 个 UIFrameWnd 子类，且真 UIListBox 的方法/成员仍挂错类。

落地需要的步骤（建议独立卡，四道门）：

1. **名称-身份互换**：`UIListBox.json` → UIFrameWnd（ctor `0x43dcd0`、vtable `0x56ad20`、size 72）；`UIFrameWnd.json` → UIDialog（ctor `0x43bb70`、vtable `0x56acb8`、size 72，B 级待确认）。
2. **新建真 UIListBox**：ctor `0x43dfc0`、vtable `0x56ad40`、size `0x4B8`；成员按 PAL3 写点重推：`m_selcolor@0x44`（4B 颜色）、`m_scrollbar@0x50`（UIScrollBar，size 由 0x4410f0 定）、`m_column@0x1b4`（UILBColumn[8]，元素 0x54）、尾部指针 `@0x4ac` 等；PDB 的成员偏移（0x1C4/0x4C8）只能当参考。
3. **内联消费类按 0x4B8 重排**（6 类）：MagicUI（7 个）、MainEquipUI（1）、PropUI（1）、SaleUI（`[17]` 先核个数）、UIRoleSelect（1）、UIRoleSelectDialog（1）。4 个指针类（CCBItemWindow/CCBMagicWindow/CCBParabolaWindow/CCBSkillWindow）只存 `UIListBox *`，不受尺寸传递影响。
4. **波及面**：`data/annotations/structs/` 下共 24 个文件提到 `UIListBox`（16 处内联声明 + 指针/方法引用），任何一步都要过布局等价、错误不增、L1 不降、证据自校验四道门。

## 5. 冲突与待裁决项

- **与 #80**：`docs/audit/2026-11-28-uilistbox-uistatic-layout.md` 的「UIListBox=1288、9 类 0x508 步长」应降级为 PDB 参考；其 :17 的「最大写 0x4b4 ⇒ >=0x4B8」与本卡 I9 一致，保留。
- **与 #117**：`docs/audit/2026-11-30-uilistbox-1288-verify.md` 的「不能证实也不能否证」应改为「已有 operator new(0x4b8) 直接证据」。
- **与 #127**：`docs/audit/2026-12-01-uilistbox-1288-evidence.md` 的「1288 被 stride 反证」方向正确，但应补一句「1288 是 PAL3A 版本的 size，不是测量错误」。
- **待裁决（本卡不裁）**：`0x43bb70/0x56acb8` 是否就是 UIDialog——需要一条 UIFrameWnd 子类 ctor 调 `0x43bb70`（而非 `0x43dcd0`）或 `m_bmodal` 语义使用点；以及 `0x470a60` 被标成 `UIListBox::InitWithPalScript` 的函数真实归属（它构造 6 个 UIListBox，不可能是 UIListBox 自己的成员函数）。
