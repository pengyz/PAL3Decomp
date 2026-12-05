# OVERLAP-VIEW 判据：成员/嵌套成员/基类子对象成员才算可解释（#473）

日期：2026-12-05 · 执行：承宇 · 卡：#473

> **AMEND（lead thread seq2 书面，验收按此判）**：#473 的 OVERLAP 目标从「85→≤20」改为「87→≤45 且剩余逐条给四类原因」，其余 checklist 不变。

## §0 结论

把「可分解视图」判据从「owner 偏移处**直接**有成员」扩展为「直接成员 / 嵌套成员（结构体/数组元素）/ **基类子对象成员**（含 offset=0 基类）三者任一命中即不报」。`OVERLAP-VIEW` **87→45**、check 总警告 **108→66**、`PASS`。未改注解、未降 info、未整体 waive、未跑 codegen。

## §1 判据（单源）

新增 `pipeline/check_annotations.py::_member_at_or_nested(structs, cls, off)`：

1. `cls` 成员表（`_member_offset_map`，含 inline union/struct 展开）在 `off` 命中且有 name → 可解释；
2. 否则回溯最近的成员，若类型是 `T[n]`（数组）或 `T`（结构体且 binary_size>0）且 `off` 落在成员跨度内，递归进 `T` 的 `off-moff`；
3. 最后按 **`annotation_view.base_entries(sd)`** 的 bases（含 offset=0 基类）判断：`off ∈ [base_off, base_off+base_size)` 时递归进基类；递归命中才可解释，基类区间内 padding/未建模仍返回 False（照报）。

没有第二份继承表：base 名/偏移全部来自 `annotation_view.base_entries`（#300），owner 成员来自注解 `known_members`/`data_members`。

## §2 前后读数

| 指标 | 改前 | 改后 |
|---|---|---|
| `OVERLAP-VIEW` 行数 | 87 | **45** |
| check 总 warnings | 108 | **66** |
| check 尾行 | `0 new errors + 17 frozen(advisory), 108 warnings — PASS` | `0 new errors + 17 frozen(advisory), 66 warnings — PASS` |

未改任何注解、未跑 codegen；`ok 193`/`sum 167`/L1 316 不受影响（census 见 #471 的 `generated_at=2026-12-05T20:59:43`）。

## §3 剩余 45 条四类（amend 口径）

> 计数口径：`OVERLAP-VIEW` 87 − 45 = **42 条被解释掉**；剩余为 **45 条**（amend 文字写「剩余 42」是按 87−45 的口径笔误；若按卡面 85 基线则为 43）。

| 类别 | 条数 | 代表（3 条） |
|---|---|---|
| 真冲突（owner 区间内、无成员/无基类可解释） | 8 | `g_EffEditorState` 落 `g_EffMgrData`(tagEffMgrData)+0x48；`g_pRoleSystems` 落 `g_RoleSlotBuf`(RoleSystem)+0x1bc0；`g_vRotateAxis` 落 `g_ScriptSystemData`+0x908 |
| padding（落在结构体/数组成员跨度内，但嵌套后无成员） | 36 | `FileName` 落 `g_effectLogger`(Logger)+0x80；`g_nTargetSlot` 落 +0xadc；`g_nSaveDataSize` 落 `g_BaseVFileSystem`(gbVFileSystem)+0xb7348 |
| 基类内但路径不可解释 | 1 | `g_PlayerAttTemplate` 落 `g_PlayerAttBuffer2`(ARC_PlayerAtt)+0x300 |
| 其它（类型缺失/无法解析） | 0 | — |

按 owner 分布：`g_ScreenMode`19、`g_BaseVFileSystem`12、`g_RoleSystemCombat`5、`g_palScript`2、`g_effectLogger`2、`g_EffMgrData`1、`g_PlayerAttBuffer2`1、`g_RoleSlotBuf`1、`g_ScriptSystemData`1、`g_gamefrm`1。

- 36 条 padding：落在已建模成员（大数组/结构体）跨度内但嵌套后无成员——补嵌套成员或成员内对齐洞，属字段注解卡。
- 8 条真冲突 + 1 条基类路径不可解释：需逐条布局/归属裁决（`g_EffMgrData`/`g_RoleSlotBuf` 成员建模、`ARC_PlayerAtt` 基类路径），不在本判据卡内 waive。

## §4 单测（正反 4 例）

`tests/test_overlap_base_subobject.py` 4 passed：
1. 基类子对象内有成员（Derived.bases=Base@0，off=0x10）→ True；
2. 基类子对象区间内 padding（off=0x20，Base 无成员）→ **False（照报）**；
3. 直接成员（off=0x150）→ True；
4. 未知类 → False。

## §5 amend 与真冲突去向

lead seq2 已书面改判「87→≤45 且剩余逐条四类原因」：本卡按此结；剩余 36 padding + 8 真冲突 + 1 基类路径不可解释，转字段注解卡/布局卡，不在本卡 waive。

## §5.1 CANON:C10 未受影响

`CANON:C10`（a 基类子对象区冲突 / b 越界 / c 非 union 重叠）是 **errors** 分支，本卡 diff 只改 `_overlap_view_warn` 调用侧与新增 `_member_at_or_nested`；`CANON:C10` 三个 append 点（`check_annotations.py:2280/2289/2300`）无 diff 行。改前/改后 `CANON:C10` 输出均 **0 条**（`/tmp/chk467.log`、`/tmp/chk473b.log`），没有把真自身重叠放过。

## §6 复现

```
python3 pipeline/check_annotations.py | tail -1
grep -c 'OVERLAP-VIEW' /tmp/chk473b.log   # 45
python3 -m pytest -q tests/test_overlap_base_subobject.py
```

## §7 边界

只改 `pipeline/check_annotations.py`（+`_member_at_or_nested`、warn 条件改调用）、新增 `tests/test_overlap_base_subobject.py`、本 doc；未改 `data/annotations/**`、未跑 apply/export/codegen/match。
