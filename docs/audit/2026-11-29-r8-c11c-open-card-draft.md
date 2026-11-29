# C11c 正名准备包：开卡草案（SwordUI 5 条）

- 来源：`docs/audit/2026-11-28-r8-c11c-rename-pack-review.md`（#178 复核）+ `docs/audit/2026-11-28-r8-c11c-rename-pack.md`（#165 原包，只读副本）
- 状态：**已认领后的草案**。写面已释放（#165 已重提），#168 `team claim` 成功；正本复核落 `docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-review.md`，本文作为开卡草案随卡提交。
- 性质：只读整理，不改 annotation、不跑管线。

## §0 结论

1. **5 条没有一条可立即改名**：#178 复核维持“0 条可立即开卡”；5 条中 2 条有读写但缺语义锚（`0x204`、`0x5551`），3 条建议保留占位（`0x5548` 0 命中、`0x61AA8` 40B POD、`0x62585` 尾对齐）。
2. 因此 C11c 的“正名”应拆成 **2 张补证卡 + 3 条保留 note**，不是一次批量改名。
3. #165 rev6 已采纳 3 处修正（影响面 `globals/methods/头文件` 重算并定谳“不动签名/发射”；`0x5551` span 3、止点 0x5554、8 写/6 读）；**仅剩 1 处需作者更正**：`0x62588` 不是“激活标志字节”，是对象分配终点/尺寸（rev6 §3 第 5 行与 §6 组 D 仍写“激活标志”）。

## §1 五条现状（回读 struct × census）

| # | 偏移 | 长度 | 现名 | 类型 | 证据等级 | 读写 | census 洞 |
|---|---:|---:|---|---|---|---|---|
| 1 | 0x204 | 8 | `m_unk_0x204` | `int[2]` | A- | 6 写/3 读 | 否 |
| 2 | 0x5548 | 8 | `m_unk_0x5548` | `uchar[8]` | C | 0/0 | 否 |
| 3 | 0x5551 | 3 | `m_unk_0x5551` | `uchar[3]` | A | 8 写/6 读 | 否（成员止于 0x5554；其后 0x5554–0x5559 为既有 5B 洞，不属本成员） |
| 4 | 0x61AA8 | 40 | `m_unk_0x61AA8` | `uchar[40]` | C | 1 取址/0 读 | 否 |
| 5 | 0x62585 | 3 | `m_unk_0x62585` | `uchar[3]` | C | 0/0 | 否 |

## §2 开卡草案 A：`SwordUI 0x204/0x208` 双 int 语义补证

- **目标**：判定 `0x204` 是否为“每格尺寸/单位”、`0x208` 是否为六条 `m_avg*` 的“总数/分母”；证不出则明确保留 `m_unk_0x204`。
- **写面**：`docs/ui-inventory/`（取证报告）。
- **必做**：
  1. 找 `0x204/0x208` 在 `Update` 之前的赋值源，给出 `ebp` 取值来源（ctor 置 0、Update L253039/253040 置 ebp、OnMessage L253326/253328 清 0 已证）。
  2. 回读 `RenderSword` L249681/L249734/L249735 的 `idiv/imul` 链，确认“`0x208` 当除数、`0x204` 当单位”的几何式。
  3. 查 `dword_C047A0` 夹取 1..0x14 的消费，判断 0x204 是否即该夹取上界。
- **验收**：给出至少 1 条“赋值源→消费点”的直证行；证不出则写“保留 `m_unk_0x204`，已覆盖 6 写 3 读”。
- **不做**：不改 `SwordUI.json`；不推断 `m_nSwordUnitW/m_nSwordTotal` 之类名字，除非有资产串/常量锚。

## §3 开卡草案 B：`SwordUI 0x5551` 三字节开关语义补证

- **目标**：判定 `0x5551/0x5552/0x5553` 三字节各自代表什么状态；证不出则保留占位。
- **写面**：`docs/ui-inventory/`。
- **必做**：
  1. 列 `5553` 两支分支（`RenderSword` L249792 后、`Render` L252486 后）各自调用的绘制/逻辑函数。边界先钉死：`0x5551` 只到 `0x5554`，`0x5554–0x5559` 是既有 census 洞，不要把洞算进成员跨度。
  2. 对照 `OnMessage` 写点（L253351/L254233 置 1、L254313 置 0；L253694/L253847 管 5552），判定是否“剑列表刷新/技能列表刷新”二态。
  3. 若一支走剑、一支走技能，给 `m_bSwordDirty/m_bSkillDirty` 类命名；否则保留。
- **验收**：两支分支各给 1 条调用链直证；给不出语义锚则保留。

## §4 三条保留（不开卡，只补 note）

| # | 偏移 | 处理 | note 内容 |
|---|---:|---|---|
| 2 | 0x5548 | 保留 `m_unk_0x5548` | 6 方法体 0 命中（含 lea）；0x5550 才是活字段 `m_IsMsg`；census 无洞，属未触碰数据区 |
| 4 | 0x61AA8 | 保留 `m_unk_0x61AA8` | ctor `lea ecx,[esi+61AA8h]`→`sub_40CC60` 纯 POD（无 vtable）；后邻 0x61AD0/0x62028 两个 UIRoleDialog |
| 5 | 0x62585 | 保留 `m_unk_0x62585` | 上一员 `m_bHasWeapon@0x62584` 活；对象止于 0x62588=`push 62588h` 分配终点；3B 为对齐 pad |

## §5 影响面（#178 C1 定谳）

- 5 个名字只出现在 `data/annotations/structs/SwordUI.json`（自身 5 条定义）与 `archive/placeholder_names_frozen_20261127.json`（5 条历史冻结）；`functions/`、`globals.json` 均 0。
- 改名**不动签名、不动 globals/vtables 发射、不动字节**；只动 `SwordUI.h` 字段名与注释（`pal3/src/Misc/SwordUI.cpp` 内 0 处引用）。
- 若只补 note，则连字段名都不动，零编译影响。

## §6 验收口径（给未来实施卡）

1. 两张补证卡各给出“赋值/调用链直证行”，或明确“保留占位”。
2. 若真改名：`SwordUI.json` 5→实际改名条数；`grep -rn "m_unk_0x204" data/annotations pal3/src docs` 只允许命中原定义与历史冻结档。
3. 跑 `python pipeline/cli.py loop --expect-errors <当前>` 与 `match`，L1 不回退；note-only 变更要求字节零变化。
4. 报告落 `docs/ui-inventory/`，正本副本落 `docs/audit/`（写面解锁前）。

## §7 只读自证

- 本草案仅新增本文件；未改 `data/annotations/`、`pal3/src/`、`data/status/`；未跑 apply/export/loop/match。
- 引用 #178 复核报告 md5 `51b822f035595da26f176d8553f58d3a`；#165 原包当前实测用**钉快照** `docs/audit/2026-11-29-r8-c11c-rename-pack-snapshot.md`：144 行 / md5 `e9ab44b1a98235c45571e5675464f03c`（rev6）。#178 文内写 `5b63703a…`、本草案更早版本写 `cc976fc2…`/`bcde28fd…` 都是当时值，引用时以快照为准。
