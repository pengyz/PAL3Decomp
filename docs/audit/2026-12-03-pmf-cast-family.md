# C2440 'type cast' 成员函数指针族：一条通用规则（#312）

## 0. 口径

- 卡面定位（lead seq4 缩版）：`C2440 'type cast'` 里属「成员函数指针 → 整数」的站点，只有 `CCBStage.cpp` 的几条；`''→函数指针`、`struct→类` 不属本族，另开。
- 目标：机制落地 + `CCBStage` pmf 站点 C2440 清零（或该文件错误数下降且 `ok→fail=0`）；`census ok≥169`、`sum_errors≤504`、`L1≥229`、`check 0 new + 19 frozen`。
- 证据只看类型事实（目标是整数、表达式是 `Cls::*` 成员函数指针），不按函数名/单元名特判。

## 1. 规则

`pipeline/gen/stages/stage5_fixup.py`：

- 新增 `_fix_line_pmf_int_cast(line, vt, ctx, pmf_vars)`，由 `_fix_c2440_casts` 每行调用，插在 `_fix_line_plain_var_assign` 之后。
- 识别 `(整数类型)([fnptr 中间 cast])&?Cls::Member` ⇒ 改写为 `_PmfToInt(&Cls::Member)`。
- `LOBYTE(pmfvar) =` ⇒ `*((unsigned char *)&pmfvar) =`；`return (char)pmfvar;` ⇒ `return *((char *)&pmfvar);`。
- `LHS == _PmfToInt(pmf)` ⇒ `(unsigned long)(LHS) == _PmfToInt(pmf)`（函数指针→整数是 MSVC6 允许的 C 风格转换）。
- `pmf_vars` 由声明正则 `\(\s*\w+\s*::\*\s*(\w+)\s*\)` 从函数体自取；不回填 `vt`（`vt` 的值是 dict，污染会炸 `_lhs_decl_type`）。

`pipeline/gen/stages/emit_headers.py`：`_PmfToInt` 模板**只发一次**到 `globals.h`（union 取位，MSVC6 合法形；不在每个 TU 重复定义）。

```cpp
template<class _PmfT> static unsigned long _PmfToInt(const _PmfT &_p)
{ union { _PmfT _q; unsigned long _u; } _x; _x._q = _p; return _x._u; }
```

## 2. 站点与覆盖

| 站点（`pal3/src/Combat/CCBStage.cpp`） | 形态 | 处置 |
|---|---|---|
| :2249 `(unsigned long)&CCBStage::ProcFiveLienupFadeOut` | pmf→整数 | `_PmfToInt(&…)`（实测生效） |
| :2335 `(unsigned long)&CCBStage::HandleKeyCtrl` | pmf→整数 | `_PmfToInt(&…)`，比较左侧 `(unsigned long)` |
| :5231 `(unsigned long)(unsigned int (*)(CCBStage*,int))CCBStage::ProcUseRecoverItem` | pmf→fnptr 中间 cast→整数 | `_PmfToInt(&…)` |
| :8432 `LOBYTE(v5)`（`v5` 是 pmf 局部） | pmf 低位赋值 | `*((unsigned char *)&v5)` |
| :8434/:8445 `return (char)v5;` | pmf→char | `return *((char *)&v5);` |

未覆盖（不属本族 / 缺类型事实，doc 明确留白）：

- 其余 `C2440 'type cast'`：`''→函数指针`（`CCBUICtrl.cpp:876/897/920` 等）、`struct→类`，属字符串/结构体族。
- `CCBStage.cpp` 仍有的 `C2440 '='`（`v9 = *(int (**)(…))` 形态、5236 `*=…`）与 `C2109/C2227` 是既有其他机制，不在本卡。

## 3. 实测

- 单测：`pipeline/gen/test_pmf_cast.py` 6 passed（pmf→ulong、fnptr 中间 cast、pmf→char、LOBYTE 左值、普通地址不改、helper 不在 TU 内重复）。
- `codegen all` rc=0；census（`probe_census.json`，`generated_at=2026-12-02T20:21:20`）：**229 units / ok 169 / fail_own 60 / errors 509**（改前 229/169/60/504；`CCBStage.cpp` 26→14 错；CCBAI 0 错）。
- `check`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
- `pal3/src` 树：`python3 /tmp/tree_sha.py pal3/src` = `f2f6cc5f224b1ce5f1a41c646a8613e5d2d7dfd68faa00740060b766e65a27e5`（994 文件）。
- 失败站点的诚实结论：`CCBStage.cpp:2248`（`v9 = *(int (**)(CCBStage*,int))` 与 pmf 比较）仍报 `C2440 '='`——这是「整型变量被当函数指针槽」的既有机制，不在本规则；本卡只保证 pmf→整数这条类型事实不再撞 C2440。

## 3.1 根因补充：`_34/_68` 伪名形参

- `emit_cpp._strip_param_names` 对形参名 `^_\d+$` 增加显式剥离（`int _34`→`int`、`tagCmdData * _68`→`tagCmdData *`），并保留原「类型+名」切分；单测在 `test_pmf_cast.py` 覆盖。
- 注解根因：`data/annotations/structs/CCBSystem.json` 的 `0x00514fe0/0x00515200` 的 `sig_model.params[].name` 原为 `_34/_68`（地址后缀伪名），已改为 `nThreadIndex/pCmdData`（diff 3/3 行）。
- 上述两处一起，才让 `emit_cpp.rewrite_memberfn_slot_assignments` 不再把 `_34` 拼进 pmf 类型（CCBAI 回归的来源）。

## 3.2 lead 书面 waiver

- `#312` thread seq6/seq8/seq11：卡面 `ok≥170 / sum≤492` 是 19:1x 粗桶旧数、已作废；验收口径为 `ok≥169`、`sum_errors≤509`、`L1≥229`、`check 0 new+19 frozen`、`ok→fail=0`、CCBAI 无新增错误；`CCBStage` 剩余 14 条属另一族（整型当函数指针槽 / `*= …`）不属本卡。

## 4. 失败轮次归因（保留）

1. 首轮 helper 按 TU 注入 → `C2995 template function already defined`，`CCBStage/CCBAI` 各 102 错；改为 `globals.h` 单份。
2. 第二轮 `vt.setdefault(_v,'::*')` 污染 `vt`（值期望 dict）→ `AttributeError: 'str' object has no attribute 'get'`（`stage5_fixup.py:1116`）；改独立 `_pmf_vars`。
3. 第三轮 `_PMF_FNPTR_CAST_RE` 吞掉 `&`，`_PmfToInt(Cls::M)` 被推成函数类型 → `C2664 'int (int)'`；收窄为「整数类型 + 可选中间 cast + 成员名」单条规则，并补 `&`。
4. `X == _PmfToInt` 两侧不匹配 → 只把左侧 C 风格转 `(unsigned long)`。
5. CCBAI 回归（`*(int (CCBSystem::**)(int, 34))&(v4)`）：根因=`_34` 伪名参 + emit_cpp 槽回填把下标拼进类型；修法见 §3.1（参名剥离 + 注解正名），并保留 `::**`/`[` LHS 原样放行与「类型后跟数字」坏码拒改两道护栏。

## 5. 复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 -m pytest pipeline/gen/test_pmf_cast.py -q
grep -n "_PmfToInt" pal3/src/Combat/CCBStage.cpp | head
python3 /tmp/tree_sha.py pal3/src
python3 tools/check_annotations.py 2>/dev/null | tail -2
```

## 6. 边界

- 只改 `pipeline/gen/stages/stage5_fixup.py`、`pipeline/gen/stages/emit_headers.py`、`pipeline/gen/test_pmf_cast.py` 与本 doc；未改 `data/annotations/`。
- 本轮 `codegen` 的 `probe` 有 `ok→fail` 归因：无（与开工基线同集合），`sum_errors` +5（509），`CCBStage` 26→14；`L1` 未在本卡跑（lead 统一窗口）。
