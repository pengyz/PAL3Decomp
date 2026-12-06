# #483 ScriptSystem：C2446/C2040 指针↔整数 10 条收口

## 1. 10 条逐条形态表（均 `pal3/src/Script/ScriptSystem.cpp`）

| 行号 | 两个错误码 | 源码形 | 应 cast 哪侧 |
|---|---|---|---|
| 1194 | C2446 + C2040 | `v45 = (bool)nVal2c == (ScriptSystem *)g_nActiveRoleIndex;` | RHS `g_nActiveRoleIndex` 是 int 全局；应去掉 `(ScriptSystem *)`，按整型比较 |
| 1205 | 同上 | 同上 | 同上 |
| 1216 | 同上 | 同上 | 同上 |
| 1226 | 同上 | 同上 | 同上 |
| 1236 | 同上 | 同上 | 同上 |

5 行 × 2 码 = 10 条。`g_nActiveRoleIndex` 在 `globals.h` 是 `int`；decomp 把 int 强转成 `ScriptSystem *` 后与 `(bool)nVal2c` 比，两侧一指一整数。

## 2. 规则（stage5_fixup.py，独立 env）

```python
_RE_BOOL_EQ_PTRCAST = re.compile(r'\(bool\)(\w+)\s*==\s*\(\w+\s*\*\)(g_n[A-Z]\w*)\b')
# 替换：(bool)\1 == \2
# 开关：PAL3_DISABLE_483_BOOL_PTRCAST=1（默认开）
# 不该匹配（文本层无法定类型，用 g_n 命名约定限定）：
#   (bool)x == (T *)pReal（真指针）、(bool)x == (T *)g_pObject（真指针全局）
```

调用点：`fix_bool_eq_ptr_cast` 在 `fix_reg_write_and_literal_subscripts` 之后一行。

## 3. 单测

`tests/test_ptr_int_compare_forms.py`：5 passed
- 修正例：`(bool)nVal2c == (ScriptSystem *)g_nActiveRoleIndex` → `(bool)nVal2c == g_nActiveRoleIndex`
- 不误伤：真指针 `pReal`、指针全局 `g_pObject`、无 `(bool)`、指针==指针

## 4. 两态（同树、完整 codegen+probe）

| 态 | generated_at | 单元 | ok | own-fail | 总错 | ScriptSystem |
|---|---|---|---|---|---|---|
| OFF（`PAL3_DISABLE_483_BOOL_PTRCAST=1`） | 2026-12-06T02:46:59 | 229 | 193 | 36 | 148 | 10（C2446=5/C2040=5） |
| ON（默认） | 2026-12-06T02:51:29 | 229 | **194** | **35** | **138** | **0** |

- `ok→fail = 0`；`fail→ok = ScriptSystem.cpp`。
- `check_annotations`：`0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- 未改 `check_annotations.py`、未 waive 任何检查。
- `codegen all` 退出码 1 归因 `regression_detector` 对 2026-11-27 旧 baseline 的既有漂移（OFF/ON 两态同款）。
