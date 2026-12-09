# #606 CCBStage/CCBStageCam 注解侧处方落地判定（只读）

状态：**零注解改动**。#605 的 12 条里注解可表达仅 1 条，且不在本卡写域；本卡按 lead 裁定交“只读实验 + 分类 + 生成器规则入口”。

## 1 两态

| 项 | 值 |
|---|---|
| probe_census | `2026-12-09T10:29:52` S2 `231/220/11` |
| CCBStage.cpp | 11 条 |
| CCBStageCam.cpp | 1 条 |
| check | `0 new errors + 17 frozen(advisory), 58 warnings — PASS` |

## 2 12 条分类（lead 口径）

- **注解可表达 1**：`CCBStage.cpp:8303` ← `tagStageSubTask.json:0x38 nEffLinker`（不在本卡写域）。
- **生成器 8**：`5248/5250`（PMF 降级）、`6561`（j_ 全局调用）、`8581`（函数指针双调用）、`10247×3`（UISystem 退役映射）、`2012`（RoleCamera 基类默认 ctor）。
- **需 IDA 再取证 3**：`3174`（局部 gbVec3D 视图）、`10069`（aWd）、`10258`（aWe）。

## 3 只读实验：nEffLinker 直接改 raw 函数指针（未落盘）

- 备份 `pal3/src/Misc/tagStageSubTask.h` → `/tmp/tagStageSubTask.h.bak606`。
- 临时把 `int nEffLinker` 改为 `int (__thiscall *nEffLinker)(char *, int)`，单编 `CCBStage.cpp`：
  - 结果 **fail 58 条**（原 11 条），新增 C2440/C2110/C2297/C2664 大量点，`8303` 仍在（raw 被生成器再包成 PMF）。
  - 结论：**不能直接把成员改成裸函数指针**；必须做“位面函数指针”（int 位面与 raw fnptr 位面共存/按使用点取视图），并验证所有调用点，不是一处 type 替换。
- 已恢复：`grep nEffLinker` 回到 `int`，`git diff pal3/src/Misc/tagStageSubTask.h` 为空。

## 4 生成器 8 条的规则入口

| 行 | 规则入口 | 说明 |
|---|---|---|
| 5248/5250 | `pipeline/gen/stages/emit_cpp.py:626-637` + `stage5_fixup.py:1673-1680` | PMF↔raw fnptr 降级/包装规则 |
| 6561 | `pipeline/gen/stages/collect.py:112`（j_ wrapper 收集）→ 无调用点重写规则 | 需新增“j_ 全局函数按普通函数调用”规则 |
| 8581 | 无入口 | 需新增 `(**v44)(v44,0)` 双解引用调用规则 |
| 10247×3 | `pipeline/gen/stages/emit_headers.py:519` 附近 | UISystem→Scene 已定谳退役，但无类型别名/发射映射 |
| 2012 | 无入口 | 生成器未发基类 ctor；需 base_init 规则，不是 RoleCamera 注解 |

## 5 转出

- `nEffLinker` 类型修正 → **#608**（写域 `structs/tagStageSubTask.json` + 单文件 doc）。
- #2012 按 lead 裁定归生成器，不给 `RoleCamera.json` 写域。

## 6 写域

本卡只新增本文件；`CCBStage.json`/`CCBStageCam.json` 零改动；未改生成器/源码/IDB。
