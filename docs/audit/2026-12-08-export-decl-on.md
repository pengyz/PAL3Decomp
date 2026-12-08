# 导出面 xref 声明规则：ON 态量化与默认值决定（#559）

时间：2026-12-08 03:55–04:25

## 1. 两态并排（同一窗口，各一次 apply→export + codegen all + probe s2）

| 态 | generated_at | ok | fail_own | sum_errors | C2065 | C2027 | `xref data decls` |
|---|---|---|---|---|---|---|---|
| ON（`PAL3_EXPORT_DECL_XREF=1`） | 2026-12-08T04:02:34 | 205 | 24 | 78 | 11 | 0 | 264（targets=2531, candidates=7723） |
| OFF（默认 env） | 2026-12-08T04:12:37 | 204 | 25 | 79 | 12 | 0 | 无（规则未跑） |
| 默认值改为 ON 后不设 env | 2026-12-08T04:24:19 | 205 | 24 | 78 | 11 | 0 | 264 |

结论：ON 比 OFF 多 1 个 ok 单元、C2065 12→11、sum 79→78，**有净收益**；`C2027=0`。

## 2. `_ns_udts.h` 正常输出

```
include/pal3/gen/_ns_udts.h:216:union _inline_PalScript_m_RoleSlotArray {
```

修前 ON 态此头报 `C2027 use of undefined type '_inline_PalScript_m_RoleSlotArray'`（#555 已修：不再为 `_inline_*` 合成类型另发独立 class 头）。

## 3. 默认值变更

`pipeline/ida/export_full.py:1485`：

```python
if os.environ.get('PAL3_EXPORT_DECL_XREF', '1') == '0':
    raise RuntimeError('disabled')
```

- 默认开；`PAL3_EXPORT_DECL_XREF=0` 可关闭复核。
- 理由：C2027 已由 #555 修，ON 态有净收益（见 §1）。

## 4. 单测

`tests/test_export_decls.py` **6 passed**（新增：4B 无 NUL ⇒ `unsigned long` 按宽度导出；宽度 0 ⇒ 不导出返回 None）。

## 5. 窗口与边界

- `apply→export` 一次 rc0；`asm/pal3/ida_structs.json` mtime 2026-12-08 04:16:59（默认 ON 链），`_globals` 3776；`git status --porcelain asm` 空（asm/ 未跟踪）。
- `check` 尾行：`0 new errors + 17 frozen(advisory), 50 warnings — PASS`。
- `git diff --stat`：`pipeline/ida/export_full.py`（默认值 1 行 + 注释）+ `pipeline/ida/export_data_decls.py`（#553 已有，本卡新增测试断言）+ tests/doc；无 annotations/asm/pal3/src 改动。
- 遗留：`include/pal3/gen/_inline_PalScript_m_RoleSlotArray.h` 是 2026-10-17 的陈旧文件，无人 include，未清（清理不在写域）。
