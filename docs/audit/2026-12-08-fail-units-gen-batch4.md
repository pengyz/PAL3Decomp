# 失败单元生成器侧第四批（#574）：Hex-Rays 绝对地址伪名（MEMORY / _E68）

结论：两条通用生成端规则落地（env 默认关），`UITabCtrl` 与 `CEffMgr` 两单元 fail→ok，实测 `ok 212→214`；check PASS、link 无回归。

## 1. 两单元最小复现与规则

| 单元 | 条数 | 首错 | 生成端根因 | 规则 |
|---|---|---|---|---|
| Misc/UITabCtrl | 3（22 行） | `C2065 'MEMORY'` | Hex-Rays 绝对地址伪名 `MEMORY[0x44]=v3`（真值 `xor eax,eax; mov [eax+0x44],edx`，asm 0046d0c9） | `MEMORY[EXPR]=RHS;` → `*(_DWORD *)(EXPR)=RHS;` |
| Effect/CEffMgr | 2（838/965 行） | `C2065 '_E68'` | ① `_E68(this)` = 绝对地址调用 `0xE68`（Hex-Rays `_E<hex>` 伪名）；② `sizeof(g_EffTable)` 需有界 extern，生成器 P-A9 把所有 char 数组无界化成 `char[]` | ① `_E68(args);` → `((void (__cdecl *)(void *))0xE68)(args);`；② 对 decomp/树中存在 `sizeof(Name)` 的全局，声明保留注解数值尺寸 `char Name[370720]` |

实现：`pipeline/gen/stages/stage5_fixup.py::_fix_574_absolute_memory`（`PAL3_ENABLE_574_ABS=1`）；`pipeline/gen/stages/emit_headers.py` 的 `_GLOB_ARRAY_FIX`（同一 env）；单测 `tests/test_574_absolute_memory.py` 3 passed（store / abs-call / 默认关不变量）。

## 2. 两态（同树同窗口）

| 态 | generated_at | ok | fail_own | 备注 |
|---|---|---|---|---|
| OFF（默认） | 2026-12-08T13:19 | 212 | 17 | 规则关闭，基线 |
| ON（`PAL3_ENABLE_574_ABS=1`） | 2026-12-08T14:12:42 | **214** | **15** | UITabCtrl、CEffMgr fail→ok；`ok→fail=0` |

- 中间态曾出现 `globals.cpp` C2117（把字符串字面量数组也加了界）：已收窄为「只对 sizeof 使用者保留尺寸」，复跑后回 212→214。
- `check`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`；`link_probe --check`：duplicates 0、unresolved 未恶化。

## 3. 剩余 15 单元（一句话归属，不再挑）

CCBStage/CCBSystem/CCBAI（注解签名与重载，写域外）、ScriptVM（`_ftol` 0 参声明 + 局部类型）、UIBigMap（decomp `operator-` 名残 + 局部类型）、RoleAtt/RoleSystem/CameraCtrl/StateUI（decomp 局部类型）、GRPinput（COM 句柄）、CEffMgr 已翻、MainPropUI/UIManager（plan/注解）、free_functions（decomp/IDA 名缺失）、PalScriptMgr（注解视图缺数组成员）。

## 4. 边界

- `git status` 仅写域：`stage5_fixup.py`、`emit_headers.py`、`tests/test_574_absolute_memory.py`、本 doc；`data/annotations/**`、`asm/**` 零改。
- 默认关，off 态读数与 #572 后现状一致（212/17）。
