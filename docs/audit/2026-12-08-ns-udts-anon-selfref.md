# `_ns_udts.h` union 内嵌匿名 struct 限定名自引用（#555）

时间：2026-12-08 03:0x–03:35

## 1. 缺陷原文

修前（ON 态 `PAL3_EXPORT_DECL_XREF=1`）编译报：

```
include/pal3/gen/_ns_udts.h(216): error C2027: use of undefined type '_inline_PalScript_m_RoleSlotArray'
```

生成端同时产出两套同名声明：

```
# pal3/src/_ns_udts.h:216（提升发射，正确形）
union _inline_PalScript_m_RoleSlotArray {
    tagRoleSlot slot; // +0x18C
    struct { ... } ;  // 匿名 struct 变体
};

# include/pal3/gen/_inline_PalScript_m_RoleSlotArray.h（多余独立头，错误形）
class _inline_PalScript_m_RoleSlotArray { ... };
```

`union` 与 `class` 同名冲突；独立头被 `PalScript.h` 链 include 后，`union` 定义在它之前尚未出现（或反之）⇒ C2027。
264 条字符串声明（#553）只是把该 TU 的 include/声明顺序推到了临界，缺陷本体与 #553 无关。

## 2. 修法（通用判据）

`pipeline/gen/stages/emit_headers.py`：

- 新增 `is_synthetic_inline_type(cls_name)`：`_inline_*` 前缀或 `::$` 形态 ⇒ True；只看名字形态，**无类名特例**。
- 独立头发射循环里加 `if is_synthetic_inline_type(cls_name): continue`（这些类型的声明统一由 `_ns_udts.h` 提升发射）。
- 单测 `tests/test_ns_udts_selfref.py` 3 passed：`_inline_*` 基名、`Cls::$hash` 变体、普通类不跳过。

## 3. 两态（同一窗口，各一次 apply→export + codegen all + probe s2）

| env | generated_at | ok | fail_own | sum_errors | C2027 |
|---|---|---|---|---|---|
| `PAL3_EXPORT_DECL_XREF=1` | 2026-12-08T03:23:22 | 205 | 24 | 78 | 0 |
| 默认 0 | 2026-12-08T03:34:24 | 204 | 25 | 79 | 0 |

ON 态修前：`ok 0 / sum 994 / C2027`（见 #553 doc §2）；修后 `ok 205 / C2027 0`。

`check` 尾行：`0 new errors + 17 frozen(advisory), 49 warnings — PASS`。

## 4. 复现

```bash
PAL3_EXPORT_DECL_XREF=1 python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
python3 - <<'PY'
import json;d=json.load(open('data/status/probe_census.json'));s=d['s2']
print(s['ok'],s['fail_own'],sum(len(r.get('errors') or []) for r in s['results']))
PY
python3 pipeline/check_annotations.py | tail -1
```

## 5. 边界

- 只改 `emit_headers.py` 的独立头发射判据；`_ns_udts.h` 的提升逻辑、union 体渲染未动。
- 未改注解、`asm/**`、`pal3/src/**`（生成产物）。
- `codegen all` rc=1 仍是 `regression_detector` 对 2026-11-27 旧 baseline 的既有漂移，两态同源，非本卡引入。
