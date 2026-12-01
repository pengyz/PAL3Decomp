# MUIDialog 尺寸修正落地设计：1288 vs 1384 直证状态 + 与 UIMap 类关系互校

- 日期：2026-12-01
- 任务：`tsk_01M8M1SFHZMVVXDBWY8W7S`（#132，claim rev2）
- 写域：本文件 + `data/status/muidialog_plan_20261201.json`
- 边界：只读设计；不改 `data/annotations/structs/`，不跑 apply/export/codegen/probe/match

## §0 结论一句话

**本次不可落地。** `1288(0x508)` 已被 PAL3 指令直接否证（`[esi+0x554]` 读 ⇒ 下界 1368）；`1384(0x568)` 只有 PDB + 内联间距 + PDB 尾序三类旁证，**缺 0x558..0x567 的实例访问直证**。缺的探针只有一条：找到 MUIDialog 实例对 `+0x558..+0x567`（`_m_timeMgr` 12B / `_haveSound`）的访问，或 `push 0x568` 后接 ctor。

## §1 现状

| 项 | 值 | 依据 |
|---|---|---|
| 注解 `binary_size` | **1288（0x508）** | `data/annotations/structs/MUIDialog.json`（sha 见提交） |
| PDB(PAL3A) | **1384（0x568）** | `data/pdb/pdb_v2_export.json` MUIDialog 实记录 |
| 差 | **96B** | 1384−1288 |
| 注解成员 | 11 个，末 `pCallbackVtable2@0x3d0` | 同上；`0x3d4..0x508` 本身已是空洞 |
| PDB 尾段 | 0x538 Lacune / 0x53c m_type / 0x540 m_getMsg / 0x544 dft_W / 0x548 dft_H / 0x54c m_IsModel / 0x54d m_isDoModel / 0x550 m_xOffset / 0x554 m_yOffset / 0x558 _m_timeMgr(12B) / 0x564 _m_canEndDlg / 0x565 _haveSound | #118 复核记录；0x565+1 按 4 对齐到 0x568 |

## §2 目标形态与逐项落地清单

目标值二选一：**1368（0x558，仅按已见访问的下界）** 或 **1384（0x568，PDB）**。两者都 > 1288，所以「保持 1288」已不可能。

若最终裁 1384，落地顺序（本卡不执行）：

1. `MUIDialog.binary_size` 1288→1384；
2. 补尾段成员（0x538..0x568），并把 `0x3d4..0x508` 空洞逐项定界（#118 只做了尾段，中段未做）；
3. 修 `UIChatRest` 的内联偏移：现 4 个 MUIDialog 成员间距 `0x544/0x52c/0x52c`，**< 0x568**，与 1368/1384 都不自洽（见 §4）；
4. 其余 7 个内联类的间距已是 0x568 或单例，不受影响；
5. 回测点：`MUIDialog::InvokeCallback`（0x4a1620）的 4 条访问必须仍落在合法成员内。

## §3 指令级证据表

**A 级（类内访问，identity 归属 MUIDialog）只有 4 条**，全部在 `MUIDialog::InvokeCallback`（0x4a1620，159B，identity ann_class=MUIDialog）：

| VA | 字节 | 原文 | 落点 | 含义 |
|---|---|---|---|---|
| 0x4a1623 | `8a 86 54 05 00 00` | `mov al,BYTE PTR [esi+0x554]` | m_yOffset | 下界 0x555 → 对齐 0x558=**1368** |
| 0x4a1641 | `8b 86 2c 05 00 00` | `mov eax,DWORD PTR [esi+0x52c]` | m_getMsg 邻域 | 0x52c |
| 0x4a16aa | `c6 86 3d 05 00 00 00` | `mov BYTE PTR [esi+0x53d],0x0` | m_IsModel 邻域 | 0x53d |
| 0x4a16b1 | `c6 86 3c 05 00 00 00` | `mov BYTE PTR [esi+0x53c],0x0` | m_type | 0x53c |

**B 级旁证（不是 VA 指令，不能当直证）**：

| 证据 | 内容 | 为什么只是 B |
|---|---|---|
| PDB | 1384、24 成员、尾段到 0x565 | PDB 是 PAL3A，不是 PAL3 |
| 内联间距 | CG_UI 6 对、Comp_DonateUI 2 对、MagicUI 1 对连续成员间距=0x568 | 间距是上界；偏移来自注解，非机器码 |
| 算术闭合 | 1368+16pad=1384；`_haveSound@0x565` 后对齐 0x568 | 算术闭合 ≠ 直证 |

**关键否证**：`1288` 被 0x4a1623 直接否证（0x554 > 0x508）。
**关键缺口**：0x558..0x567 无任何 A 级访问（对 22 个按值内联起点的 `+0x558/+0x565` 操作数全库扫，0 命中）；`push 0x568`/`push 0x508` 全库均为 0 ⇒ 1368 与 1384 在机器码上不可区分。
**缺的探针**：P-MD-1「找 MUIDialog 实例 +0x558..+0x567 的访问，或 push 0x568 后接 ctor」。

**一个必须单列的 identity 风险**：`function_identity.json` 把 `0x00527130`（255B）标为 MUIDialog，但该函数体访问 `[esi+0x3ab8]`/`[esi+0x1340]`/`[esi+0x134c]`，远超 1384 —— 要么这条 identity 归属误判，要么 MUIDialog 远大于 1384；两种都不改变 1288 已否证，但**不能用这条 identity 作尺寸证据**。列风险交复核，不改 identity 文件。

## §4 内联者影响（谁按值内联 MUIDialog、各自步长）

全库 22 个成员 / 8 类：

| 类 | 成员偏移 | 相邻间距 |
|---|---|---|
| CG_UI | 0x28c8/0x2e30/0x3398/0x3900/0x3e68/0x43d0/0x4938 | 全部 **0x568**（6 对） |
| Comp_DonateUI | 0x9d78/0xa2e0/0xa848 | 0x568×2 |
| MagicUI | 0xb964/0x2c550/0x2cab8 | 0x20bec/0x568 |
| MainEquipUI | 0x1564/0x2f5b0 | 0x2e04c |
| UIChatRest | 0x780/0xcc4/0x11f0/0x171c | **0x544/0x52c/0x52c（冲突）** |
| UIBigMap | 0x1b78 | 单例 |
| TaskBookUI | 0xfec | 单例 |
| PropUI | 0x5088 | 单例 |

结论：CG_UI/Comp_DonateUI/MagicUI 的间距已按 1384 排布，改尺寸不动它们；**UIChatRest 必须先重排**（Δ+96 量级），否则改 1384 会越界/串位。

## §5 与 #127/#129 的 UIMap 结论互校

- #127/#129 的 **1208 = UIListBox**（vtable `0x56ad40`，ctor `0x43dfc0`，`push 0x4b8` 直接分配；#129 §1:18）。
- 本卡 **1288 = MUIDialog**（bases UIDialog 72）。
- **`UIMap` 是第三类**：size 152、bases UIWnd(68)，与 MUIDialog 无继承/内联关系。
- 三者互不相等，也不存在「1288 与 1208 是同一类」的情况；两个数字相差 80B，不能互相替代。若有人把它们混为一谈，属口径错误（#130 已把 UIListBox 的 1288 判为「放弃」）。

## §6 回滚点与零落地

- 回滚锁：`data/annotations/structs/MUIDialog.json` 当前 sha256（提交回复给出）；落地前再取一次，回滚=恢复该 sha。
- 未改 `data/annotations/structs/` 任何文件；未跑 apply/export/codegen/probe/match。
- 写域外 `git status` 见提交回复（他卡遗留逐行说明）。

复现命令（提交前已原样执行）：

```
objdump -d -M intel --start-address=0x4a1620 --stop-address=0x4a16bf original/PAL3.exe | grep -E '0x5[0-9a-f]{2}'
objdump -d -M intel original/PAL3.exe | grep -cE 'push\s+0x(568|508)\b'
objdump -d -M intel --start-address=0x527130 --stop-address=0x527240 original/PAL3.exe
```
