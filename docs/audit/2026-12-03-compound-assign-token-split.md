# 2026-12-03 生成器缺陷：复合赋值被拆成 `+ =`（#336）

结论：`_INT_SLOT_CAST_RE` 的 LHS 正则不排除复合赋值，把 `*(_DWORD *)(p_bAlive + 14) += x` 拆成
`*(_DWORD *)(p_bAlive + 14) + = (unsigned long)(x)`。修法是赋值号加负向后顾；全树拆形 5→0。

## 1. 复现（改动前）

```bash
grep -rnE '\) \+ = |[A-Za-z0-9_\]] \+ = ' pal3/src --include=*.cpp
# 5 条，全部在 pal3/src/Combat/CCBRoleState.cpp：
#   11187 *(_DWORD *)(p_bAlive + 14) + = (unsigned long)(v20 - v19);
#   11190/11193/11196/11201 同形
```

对照 decomp（`asm/pal3/decomp/CCBRoleState_UpdateRoleMP_a930char_int_004fa930.json`）原文是：

```c
*(_DWORD *)(p_bAlive + 14) += v20 - v19;
```

## 2. 定位到唯一产出点

`pipeline/gen/stages/stage5_fixup.py:1164`：

```python
_INT_SLOT_CAST_RE = re.compile(
    r'^(\s*)\*\(\s*(?:_DWORD|DWORD|unsigned long|unsigned int|int|long)\s*\*\s*\)\s*(.+?)\s*=(?!=)\s*(.+?);\s*$')
```

对 `*(_DWORD *)(p_bAlive + 14) += v20 - v19;`：

- `(.+?)` 惰性吃掉 `(p_bAlive + 14) +` 作为 LHS（组 2）；
- `\s*=(?!=)` 匹配空格后的 `=`（`+=` 的后半）；
- 组 3 = `(v20 - v19)`，规则按「整数槽赋值」补 cast 并重建为
  `%s*(%s *)%s = (unsigned long)(%s);` ⇒ `+ = (unsigned long)(v20 - v19)`。

即：正则把 `+=` 的 `+` 当成 LHS 的一部分，运算符与赋值号之间被插入空格。

## 3. 修

`stage5_fixup.py:1165` 赋值号前加负向后顾，排除复合赋值：

```python
r'^(\s*)\*\(\s*(?:_DWORD|DWORD|unsigned long|unsigned int|int|long)\s*\*\s*\)\s*(.+?)\s*(?<![+\-*/|&%^])=(?!=)\s*(.+?);\s*$')
```

效果：复合赋值整行不匹配该规则（原样保留 `+=`，RHS 不再套 `(unsigned long)`）；普通 `=` 行为不变。

单测（`pipeline/gen/test_pipeline.py` 新增 `TestCompoundAssignNotSplit`）：

```bash
python3 -m pytest pipeline/gen/test_pipeline.py -k CompoundAssign -q
# 2 passed
```

覆盖：`*(_DWORD *)(p_bAlive + 14) += v20 - v19;` 输出必须含 `+=`、不含 `+ =`；普通 `= v20` 仍补
`(unsigned long)(v20)`。

## 4. 读数（同一工作树、同一注解）

| 口径 | total | ok | fail_own | sum_errors |
|---|---|---|---|---|
| 改前（#333 终读数，`04:50:36`） | 229 | 180 | 49 | 467 |
| 改后（`05:08:46` probe s2） | 229 | 180 | 49 | **462** |

- 拆形：`grep … '\+ = '` 5→0（CCBRoleState:11187 现为 `+= v20 - v19;`）。
- `ok→fail=0`：改前 ok=180、改后 ok=180，ok 单元数不变即无 ok 单元转失败。
- 改后失败单元仍 49 个（CCBRoleState 本来就在其中）。

## 5. `check` 与现场漂移

- 改后第一次 `check`（05:00，改前树）：`0 new errors + 19 frozen(advisory),199 warnings — PASS`。
- 05:09 另一张卡把 `data/annotations/structs/PalScript.json` 改了（`git status` 显示 M，mtime 05:09），
  新增 `0x4 "_gap_004" unsigned char[64]` 覆盖 `UIWnd` 子对象区，触发
  `CANON:C10:PalScript:_gap_004 布局冲突`。这是本卡写域外的并发改动，不是本卡的 regression：
  `git diff data/annotations/structs/PalScript.json` 可复现该新增块；本卡只改 `pipeline/gen/` 两文件。

## 6. 复现命令

```bash
python3 pipeline/probe_compile.py s2      # 229/180/49/462，generated_at 05:08:46
grep -rnE '\) \+ = |[A-Za-z0-9_\]] \+ = ' pal3/src --include=*.cpp | wc -l   # 0
python3 -m pytest pipeline/gen/test_pipeline.py -k CompoundAssign -q          # 2 passed
```

注意：`pipeline/cli.py probe all` 不是本口径（S1 头 + S2 会给出 125/101），本卡读数一律用
`probe_compile.py s2` / `codegen all` 内嵌的 s2；`codegen all` 退出码 1 来自 regression_detector 对
2026-11-27 旧基线的 (code,msg) 漂移，与本次 1 行正则改动无关（改前改后 `180/49` 单元数不变）。

## 7. 边界

- 只改 `pipeline/gen/stages/stage5_fixup.py`（1 行正则）与 `pipeline/gen/test_pipeline.py`（新增 2 测）。
- 未改注解、未跑 match、未刷新任何 baseline；实验日志在 `/tmp/cg336*.log`。
