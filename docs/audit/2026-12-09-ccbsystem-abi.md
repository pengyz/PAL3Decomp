# #614 CCBSystem 单类攻坚：7 错 → 0（ok）

## 0. 结论

`pal3/src/Combat/CCBSystem.cpp` **ok（0 错）**；全树 `235 units / ok 225 / fail 10 / sum 42`（开工 224/11/49），`check 0 new + 17 frozen, 58w PASS`。两处根因：P-A5 泄漏局部的指针位面、cdecl 函数指针与 PMF 比较。

## 1. 逐条（开工 7）

- 2148/2149 `(void *)GetControl() != nVal3`：`nVal3` 是 P-A5 补的 `int`，却按指针位面赋值（`(unsigned long)((void*)…)`）⇒ void* 与 int 比较。
- 3000 `(bool (*)(CCBSystem*,int,tagCmdData*))i->fp[0] != CCBSystem::PassCmdToThread`：cdecl 函数指针与 PMF 直接比较。
- 3020 `(int (*)(CCBSystem*))a2 == CCBSystem::CheckBattleEnd`；同函数 `!CCBSystem::CheckBattleEnd`（PMF 当 bool）。
- 另有 3 条同根。

## 2. 修复（两处生成端规则，均带 env）

1. `pipeline/gen/stages/stage5_fixup.py::_fix_614_nval_ptr`（env `PAL3_DISABLE_614_NVAL`）：P-A5 补的 `int nValN;` 若被指针位面赋值（`= (unsigned long)((void *)…)`），声明改 `void *`、赋值同步 `= (void *)…`。
2. `_fix_614_pmf`（env `PAL3_DISABLE_614_PMF`）：`(RET (*)(CLS *, …))EXPR OP CLS::Method` → 两侧取位面比较：
   `((unsigned long)(RET (*)(…))EXPR OP _PmfToInt((RET (__thiscall CLS::*)(…))&CLS::Method))`，PMF 实参表由 LHS cast 去 this 得到 ⇒ 消重载歧义；裸 `!CLS::Method` 同样改成 `!_PmfToInt((…))`。

## 3. 两态

| 项 | 开工 `2026-12-09T14:2x` | 终态 `2026-12-09T15:0x` |
|---|---|---|
| CCBSystem | fail 7 | **ok 0** |
| 全树 ok/fail_own | 224 / 11 | **225 / 10** |
| sum_errors | 49 | **42** |
| check | 0 new + 17 frozen | 0 new + 17 frozen, 58w PASS |

## 4. 边界与复现

- 只改 `pipeline/gen/stages/stage5_fixup.py`、`data/annotations/structs/CCBSystem.json`（未改；本轮无需注解）、doc。
- 复现：`python3 pipeline/cli.py codegen all --skip-probe` → `probe_unit('pal3/src/Combat/CCBSystem.cpp')` → `probe all` → `check`。
- 备注：`_fix_614_pmf` 目前按 LHS cast 推 PMF 返回型；若以后出现「LHS 无 cast、RHS 重载」的比较，仍需判型信息（可接 `store.method_sigs`）。
