# apply 层 INCOMPLETE UDT 重试 + 漂移信号 + 4 失败类（#756）

## 1. 口径与基线

- 基线（改前）：`pipeline/ida/_logs/apply_annotations_log.txt` 末行 `[3] Structs: 883/887 imported successfully (fail=4)`（887 总数）。
- 改后（本轮）：`/tmp/ae756.log` `[148] Structs: 887 total`、`[346] [3] Structs: 883/887 imported successfully (fail=4)`、`[347] [drifts] base_size_missing=6 bases_dropped=0 binary_mismatch=0 incomplete_udt_retried=4 strict=off`。
- 结论：**重试机制生效（4 次触发）但 4 类仍然失败**；失败不是「旧壳挡路」，而是几何不可表示（见 §3），883/887 不变。

## 2. 实现（`pipeline/ida/apply_annotations.py`）

1. `create_fixed_struct` 失败且 `err` 含 `incomplete` 时：先 `ida_typeinf.del_named_type(til, sname, NTF_TYPE)`，再在同一次 import 里 full create 重试；成功记 `[TAUDT_RETRY] … retry OK`，仍失败按原路径记 fail。
2. 漂移计数 `_DRIFT_COUNTS`：`base_size_missing`（带 bases 未声明 base_size，主循环前统计）、`bases_dropped`（`_guard_base_class` 无证据丢弃时自增）、`binary_mismatch`（失败 err 含 binary/out of bounds）、`incomplete_udt_retried`（重试次数）。
3. 结尾固定打印：`[drifts] base_size_missing=%d bases_dropped=%d binary_mismatch=%d incomplete_udt_retried=%d strict=%s`；`PAL3_STRICT_DRIFT=1` 或 `--strict-drift` 且任一计数非 0 时 `qexit(3)`（默认 warn，不阻断）。
4. 单测 `tests/test_apply_udt_retry.py` **6 passed**（计数器、del→create 契约、drifts 格式、strict 开关、guard 计数、AST 可解析）。

## 3. 4 失败类逐类结论（恢复/回退记账）

原文（`/tmp/ae756.log`，每类重试后同一原因）：

```
[base-class] ?: base_size=36 derived from IDB UDT "CTaskTpl_tagEffTaskParam_CEffCamera"
[!] CEffCamera: get_udt_details() unreadable — __vftable not retyped
[FATAL] CEffCamera: TAUDT_FIXED produced INCOMPLETE UDT.
        binary_size=4, base=CTaskTpl_tagEffTaskParam_CEffCamera
        member count : returned_members=0 vs pushed=1 (own=0 + bases=1; expected=0)
        reasons      : get_udt_details()==False (incomplete UDT shell)
```

| 类 | 注解 binary_size | 基类（IDB size） | 结果 | 记账 |
|---|---|---|---|---|
| GameObject | 4 | `Object`（56） | 重试后仍 INCOMPLETE | **需先证 derived binary_size**：4 < 56，基类子对象无法装入 |
| CEffTime | 4 | `CTaskTpl_tagEffTaskParam_CEffTime`（36） | 同上 | 需先证 derived size（4 < 36） |
| CEffTemplate | 4 | `CTaskTpl_tagEffTaskParam_CEffTemplate`（36） | 同上 | 需先证 derived size（4 < 36） |
| CEffCamera | 4 | `CTaskTpl_tagEffTaskParam_CEffCamera`（36） | 同上 | 需先证 derived size（4 < 36） |

- 判定：**不是旧壳、也不是 `del_named_type` 能解**——`create_fixed_struct` 已经把基类作为匿名成员 push（`bases=1`），`binary_size=4` 的 UDT 无法容纳 36/56B 基类，`get_udt_details()` 必然不可读。恢复 bases 的前置是**先给这 4 类认证正确的 `binary_size`**（`operator new`/ctor 写域/嵌入步长），不在 #756 写域（`structs/` 之外）。
- 逐类回退：状态保持原样（IDB 无条目），未新增错误；`[drifts]` 会把这类失败计入可见信号。

## 4. UICamera / scScriptInstance 结论

- 依据 `#753` rev5 / `#754` rev4（`docs/audit/2026-12-14-apply-drift-detection-design.md:32-39,135,144-145`）：两类已由 `#752` 的 `base_size` 自动派生覆盖，`as m/pal3/ida_structs.json` 当前 `bases=[UIWnd@0]`；**不需要人工 base_size，也不应再强建**（强建若出现 `_gap_000[68]`/`_tail_000[68]` 即失败）。本卡不重启人工。

## 5. 门禁（同树）

- `/tmp/cg756.log:326 S2 cpp: 231/231 ok | own-fail 0 | imported-only 0  (17s)`
- `/tmp/check756.log:91  0 new errors, 8 warnings — PASS`
- `/tmp/match756.log:269 [L1 ratchet] previous 551 -> current 551`
- `[drifts] base_size_missing=6 bases_dropped=0 binary_mismatch=0 incomplete_udt_retried=4 strict=off`

## 6. 复跑

```
python3 tools/run_apply_export_idalib.py
PAL3_STRICT_DRIFT=1 python3 pipeline/cli.py apply   # 非零即阻断
python3 pipeline/cli.py check --no-write
```
