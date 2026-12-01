# UIListBox 尺寸直证补齐：1288 有无 sizeof/stride 直证，72 是估计还是指令支持

- 任务：#127（`tsk_01M8M0DKD5KYMF4ZJPBGNY`），承接 #80 定谳与 #117 复核
- 产物：本文件 + `data/status/uilistbox_stride_sites_20261201.json`
- 边界：**零落地**——`data/annotations/`、`pal3/src`、`pipeline/` 本卡未改；未跑 apply/export/codegen/probe/match。
- 现树 `git status --porcelain data/annotations/structs` 的 1 行 `M UIButton.json` 是 **#123 已验收未提交**的改动，与本卡无关
- 数据源：`data/status/_disasm_cache.txt`（objdump of `original/PAL3.exe`），行号为该文件行号
- 说明：本卡不重跑 #117 的逐类普查，只回答「1288 有没有 sizeof/stride 直证」「72 是不是估计」

## 1. 结论摘要

1. **1288（0x508）没有 sizeof/stride 直证。** 全库 `push 0x508` 命中 **0** 次；没有任何 `lea ecx,[esi+base]; call 0x43dfc0` 序列的相邻间距等于 0x508。
2. **反过来，stride 证据给出上界**：`0x43dfc0` 的连续构造站点相邻间距实测为 **0x4B8 / 0x4BC**（另有注解侧 0x4C8 / 0x4DC），全部 **< 0x508**。内联成员的步长不可能小于该类型自身 size（步长=size+尾部填充），故「UIListBox size = 1288」被这些站点直接排除。
3. **72 不是估计，是另一类的真实尺寸**：`0x43dcd0`（vtable `0x56ad20`）体内最后写 `[esi+0x44]` 即返回，size=`0x48`=72，属指令支持（A 级）。但 `0x43dfc0`（vtable `0x56ad40`）是**另一个类**，它体内写到 `[esi+0x4b4]`，size ≥ `0x4B8`=1208。因此「72」的数值有指令支持，「UIListBox 这个名字绑哪一类」仍未裁决。
4. **对 #80 的影响**：`#80 §1`（`docs/audit/2026-11-28-uilistbox-uistatic-layout.md:7`）与 `§3`（同文件 :22–:30）的「1288 步长」结论**不成立**；同文件 :17 自己记录的「最大写点 0x4b4 ⇒ 尺寸 ≥ 0x4B8」才是与二进制一致的下界。PropUI 的 `+0x508 = 0x697C` 闭合（同文件 :34）依赖「`m_nCaptionOverlay@0x6950` 属于 listbox 内部」，而按 0x4B8 该成员落在 listbox **之外**，两种解释互斥，需按实际成员归属裁决。

## 2. 指令级证据表（VA + 原文）

| # | VA | 原文（objdump，Tab 分隔已省） | 说明 | cache 行 |
|---|---|---|---|---|
| E1 | `0x43dcd0` | `push esi; mov esi,ecx; call 0x445aa0` | 小类 ctor：先调基类 ctor | 82386 |
| E2 | `0x43dcd8` | `mov DWORD PTR [esi],0x56ad20` | 写 vtable `0x56ad20`（小类） | 82389 |
| E3 | `0x43dcde` | `mov DWORD PTR [esi+0x44],0x0` | 最后写偏移 `0x44` | 82390 |
| E4 | `0x43dce5` | `mov eax,esi; pop esi; ret` | 无更多写 ⇒ size=`0x48`=72 | 82391 |
| E5 | `0x43dfc0` | `push 0xffffffff; push 0x55fd73; ...` | 大 ctor（带 SEH） | 82708 |
| E6 | `0x43e00e` | `lea ecx,[esi+0x50]; call 0x4410f0` | 构造 `+0x50` 的 `UIMap` 子对象 | 82733 |
| E7 | `0x43e024` | `push 0x8; lea ecx,[esi+0x1b4]; push 0x54` | 初始化 `+0x1b4` 的容器（元素 0x54） | 82738 |
| E8 | `0x43e045` | `mov BYTE PTR [esi+0x49b],0xc8` | 写 `0x49b`（>0x48） | 82747 |
| E9 | `0x43e066` | `mov BYTE PTR [esi+0x4a8],al` | 写 `0x4a8` | 82754 |
| E10 | `0x43e071` | `mov DWORD PTR [esi+0x4ac],edi` | 写 `0x4ac`（指针槽，dtor 释放） | 82756 |
| E11 | `0x43e0cb` | `mov DWORD PTR [esi+0x4a4],edi` | 「超越 72B 的写」直接证据 | 82771 |
| E12 | `0x43e0d1` | `mov DWORD PTR [esi+0x48],edi` | 写 `0x48` | 82772 |
| E13 | `0x43e0e0` | `mov DWORD PTR [esi],0x56ad40` | 写 vtable `0x56ad40`（大类） | 82775 |
| E14 | `0x43e0e6` | `mov DWORD PTR [esi+0x460],0xffffffff` | 写 `0x460` | 82776 |
| E15 | `0x43e153` | `mov eax,[esi+0x4ac]; push eax; call 0x541d10` | dtor 释放 `+0x4ac`（与 E10 对称） | 82812 |
| E16 | `0x486b79` / `0x486b89` | `lea ecx,[esi+0x3a8c4]` / `lea ecx,[esi+0x3ad7c]`，各后接 `call 0x43dfc0` | 连续构造，Δ=`0x4B8` | 171203/171206 |
| E17 | `0x498b19` / `0x498b29` | `lea ecx,[esi+0x2db10]` / `lea ecx,[esi+0x2dfc8]`，各后接 `call 0x43dfc0` | Δ=`0x4B8` | 192867/192870 |
| E18 | `0x470c9f` / `0x470caf` | `lea ecx,[esi+0x1bcb4]` / `lea ecx,[esi+0x1c170]` | Δ=`0x4BC` | 144590/144593 |
| E19 | `0x4a745f` / `0x4a746f` | `lea ecx,[esi+0x5f360]` / `lea ecx,[esi+0x5f818]` | Δ=`0x4B8` | 211029/211032 |
| E20 | `0x451888` / `0x451895` | `lea ecx,[esi+0x58]` → `call 0x43dfc0`；`lea ecx,[esi+0x510]` → `call 0x444f60` | 同一外层类里 listbox 之后的下一对象在 `+0x510`，Δ=`0x4B8`；`+0x510` 起是另一个 ctor | 108501/108504 |
| E21 | `0x4794f8` / `0x479508` | `lea ecx,[esi+0x28d40]` / `lea ecx,[esi+0x291f8]` | Δ=`0x4B8`；下一个是别的 ctor | 154928/154931 |
| E22 | 全库 | `grep -cE 'push +0x508' data/status/_disasm_cache.txt` → **0** | 没有 1288 的分配/栈帧立即数 | — |

> 读法：E16–E21 都是「同一外层类里连续构造同一 ctor 的对象」，相邻起点差 = 内联对象占位（size 向上取整到对齐）。E18 的 0x4BC 与 E16/E17 的 0x4B8 不同，说明这些内联成员不是同一个派生类型（或外层给了不同对齐），但**没有一处达到 0x508**。

## 3. 若 1288 成立，需要重排的类与步长清单

下表按现树注解（`data/annotations/structs/*.json`）列出全部**按值内联** `UIListBox` 的类；「现步长」= 与下一个成员的偏移差（末成员用类 size 推）。若把基类 size 定为 1288，每个内联实例之后的所有成员整体后移 Δ=1288−现占位：

| 类 | 现 size | 内联成员（偏移） | 现步长/下一成员 | 若 1288 成立 | 位移 Δ |
|---|---|---|---|---|---|
| MagicUI | 267300 | ml_SpeList@0x3366C、ml_FengList@0x33B74、ml_LeiList@0x3407C、ml_ShuiList@0x34584、ml_HuoList@0x34A8C、ml_TuList@0x34F94、ml_SuangList@0x3549C | 0x508（7 连排） | 已按 0x508 排，**不需位移**；但需先证明 0x508 | 0 |
| MainEquipUI | 209008 | ml_Equiplist@0x316B0 | 0x508 | 同上，不需位移 | 0 |
| UIRoleSelectDialog | 2292 | m_list@0x318 | 0x508 | 同上，不需位移 | 0 |
| PropUI | 29056 | ml_ListProp@0x6474 | 0x4DC（下一成员 m_nCaptionOverlay@0x6950） | 若 1288：该成员落进 listbox 内部（#80 口径）；若 1208：该成员在 listbox 之外，应为 PropUI 自有成员 | +0x2C（44B） |
| SaleUI | 105912 | m_ListBoxes@0x18384（声明 `[17]`） | 0x4C8（下一成员 0x1884C） | 声明 17 个 ⇒ 整体后移 17×0x40=0x440；二进制只构造 1 个，先改声明 | +0x440 |
| UIRoleSelect | 1488 | m_list@0x58 | 0x4B8（下一成员 0x510） | 后移 0x50 | +0x50 |

**结论**：这张表的两列是互斥的——前 3 类说明现注解是**按 1288 排的**，后 3 类说明二进制实际占位是 **0x4B8–0x4DC**。若按 1288 落地，前 3 类「不用改」，后 3 类要平移；但 E16–E21 的 stride 直接否掉了 1288，正确方向是把前 3 类按 0x4B8（或各自派生 size）重排，而不是把后 3 类往 0x508 靠。

指针成员（`CCBItemWindow`/`CCBMagicWindow`/`CCBParabolaWindow`/`CCBSkillWindow` 的 `UIListBox *`）不涉及尺寸传递，不在本表。

## 4. 缺什么 / 与 #80、#117 的对齐

### 4.1 还缺哪条证据

- **真 sizeof**：需要 `push 0x508`/`sub esp,0x508`/`mov eax,0x508; call operator new` 之一，或 `sizeof(UIListBox)` 参与算术（如 `imul reg,0x508`）。全库均 0 命中（E22）。
- **若坚持 1288**：需要给出一个 stride=0x508 的连续构造序列（E16–E21 均不符），或证明 `0x43dfc0` 的对象尾部有 0x50 字节未被任何指令触碰的填充——现有 E10/E11/E14 已把尾部写到 `0x4b4`，无 0x50 空隙的迹象。
- **类身份**：`0x43dcd0`（72B）与 `0x43dfc0`（≥1208B）谁才是源码里的 `UIListBox`，需要按 vtable `0x56ad20`/`0x56ad40` 的槽内容与调用点类型裁决（本卡不裁）。

### 4.2 与 #80 的冲突（逐行）

| #80 位置 | 原文要点 | 本卡读数 | 裁决建议 |
|---|---|---|---|
| `docs/audit/2026-11-28-uilistbox-uistatic-layout.md:7` | 「UIListBox = 1288，证据在二进制里能闭合成整数步长」 | 无 0x508 stride；步长实测 0x4B8/0x4BC | 该句应降级为「PDB 参考值，PAL3 未证实」 |
| 同文件 :17 | 「最大写点 0x4b4 ⇒ 尺寸 ≥ 1208」 | 与本卡 E11 一致 | 保留，作为下界 |
| 同文件 :22–:30 | 九类内联步长 0x508 | 注解确按 0x508 排，但二进制 ctor 站点差 0x4B8 | 注解偏移需重核，不能当二进制证据 |
| 同文件 :34 | `ml_ListProp+0x508=0x697C` 闭合 | 现树下一成员在 0x6950（+0x4DC）；0x697C 是再下一成员 | 闭合依赖成员归属，需先裁 `m_nCaptionOverlay` 归属 |
| 同文件 :140 | 「UIListBox = 1288 仍成立并可排期」 | 被 stride 上界否掉 | 建议撤回，改为「待重核」 |

### 4.3 与 #117 的冲突（逐行）

| #117 位置 | 原文要点 | 本卡读数 | 裁决建议 |
|---|---|---|---|
| `docs/audit/2026-11-30-uilistbox-1288-verify.md:13` | 「没有拿到 sizeof/operator new/stride 证据，1288 既不能证实也不能否证」 | 拿到 stride：0x4B8/0x4BC（E16–E19），可作上界 | 该句改为「有 stride 上界，1288 被排除」 |
| 同文件 :42–:53 | 「连续 ctor 的间距是外层上下文间距，不是 stride」 | 同一外层类里连续构造**同一类型**的对象，间距就是该类型占位（含填充）；不同类出现 0x4B8/0x4BC 只说明派生类型不同 | 结论方向应反转：这些间距不是「不能证明」，而是「能反证」 |
| 同文件 :48 | 「同一 ctor 两种 stride ⇒ 只能是外层上下文间距」 | 两种 stride ⇒ 两个不同派生类型（或不同对齐），仍都 < 0x508 | 同上 |
| 同文件 :15 | 「未观测到 0x508 步长的构造循环」 | 一致（本卡 E22 同样 0 命中） | 保留 |

**方法论说明（供复核）**：一个按值内联的对象在数组/连续成员中的步长 ≥ 该类型的 `sizeof`（可能因对齐更大）。所以「步长 0x4B8」只能推出「sizeof ≤ 0x4B8」，不能推出「sizeof = 0x4B8」；但足以否掉「sizeof = 0x508」，因为 0x4B8 < 0x508。这是本卡与 #117「不能反证」的分歧点。
