# `[Link]` 五桶摘要 + 真缺口门禁接入 `cli.py loop`（#374）

- 日期：2026-12-03
- 卡：`#374`（owner 洞渊 / assignee 承宇）
- 写域：`pipeline/cli.py`、`tests/`、本文

## 0. 结论

`python3 pipeline/cli.py loop` 默认在阶段跑完后输出 `[Link]` 段：五桶计数（带与上版的差值）、真缺口前 10 条（符号 + refs + 归属建议 + `file:line`）、签名不匹配条数；**真缺口（declared_undefined）比基线增长时 loop 记一次失败（exit 1）且不刷新基线**，其余情况刷新基线。`--skip-link` 明确打印「本次跳过链接层符号分类」。分类器本身（`tools/link_unresolved_classify.py`，#373）未改动，只调用。

## 1. 实现

`pipeline/cli.py` 新增三个函数（`+92` 行）：

- `_link_delta(cur, prev)`：五桶计数与上版差值（无基线时差值为 None）。
- `_link_gate_should_fail(cur_gaps, prev_gaps)`：真缺口增长才失败；无基线不失败。
- `_link_section(top=10)`：跑分类器 → 读 `data/status/link_unresolved_buckets.json` → 打印摘要/差值/真缺口（`source_ref` 或 `evidence_file_line` 作 `file:line`）→ 与 `data/status/link_buckets_baseline.json` 比较；增长 ⇒ 打印 `REGRESSION` 并返回 1（**不刷新**），否则写回基线并返回 0。

`cmd_loop` 在阶段结束后（`break` 之后也会执行）调用：

- 有 `--skip-link` ⇒ `[Link] SKIPPED (--skip-link)：本次跳过链接层符号分类`；
- 否则 `_link_section()` 返回 1 时把 `link` 加入 `report['failed']`，最终 `exit 1`。

`cmd_probe` 的 `[Link]` 观测段不变（只报不判红，`--skip-link` 只跳分类段），两处共用同一分类器输出。

## 2. 实测（`python3 pipeline/cli.py loop --stages probe`）

```text
[Link] unresolved 五桶摘要 (tools/link_unresolved_classify.py)...
[Link] buckets: crt_boundary 3 (+0) | unit_not_linked 381 (+0) | declared_undefined 444 (+0) | signature_mismatch 2 (+0) | engine_sdk_boundary 169 (+0) = 999
[Link] 真缺口（声明未定义）前 10 条：
        -        ResetContainerState  (refs=23)  全局函数/外部符号（注解缺全局条目或 codegen 漏发）  [pal3/src/Combat/CCBAIWindow.cpp:26]
        -        AllocObject  (refs=16)  全局函数/外部符号（注解缺全局条目或 codegen 漏发）  [pal3/src/Combat/CCBControlWindow.cpp:272]
        ...
[Link] 签名不匹配 2 条（真问题，需对照 sig_model）
[Link] 基线已更新: data/status/link_buckets_baseline.json（真缺口 444）
```

`loop` 最终 `EXIT=1` 来自既有 `probe` 阶段的 `regression_detector` 回归（`[loop] 汇总: probe rc=1/137.6s`），不是 `[Link]` 段；`[Link]` 段本次计数与基线持平（全部 `+0`）。

跳段实测（`loop --stages probe --skip-link`）：

```text
[Link] SKIPPED (--skip-link)：本次跳过链接层符号分类
```

## 3. 门禁可验证（人为改大真缺口）

把基线副本改成 `declared_undefined: 0` 后调用同一实现：

```text
[Link] buckets: ... declared_undefined 444 (+444) ...
[Link] REGRESSION: 真缺口 0 → 444（增长，基线不刷新）
FAKE_BASELINE_RC= 1
```

恢复真实基线后再跑：

```text
[Link] 基线已更新: data/status/link_buckets_baseline.json（真缺口 444）
RESTORED_RC= 0
```

## 4. 单测

`tests/test_link_gate.py`（5 条，全过）：

- `test_delta_with_prev` / `test_delta_without_prev_is_none`：差值与无基线；
- `test_gate_fails_on_gap_growth` / `test_gate_passes_on_equal_or_smaller` / `test_gate_passes_when_no_baseline`：门禁边界。

```text
$ python3 -m pytest -q tests/test_link_gate.py
5 passed
```

## 5. 边界与未做

- 不改 `tools/link_unresolved_classify.py`（#373 的货），只调用；`duplicates` 仍由 `pipeline/link_probe.py --check` 负责。
- `[Link]` 段在阶段已失败（`report['failed']`）时仍会执行，保证观测；它的失败只追加一条 `link` 失败，不覆盖其它阶段。
- 基线文件 `data/status/link_buckets_baseline.json` 是**本卡新增的状态文件**（写域内是 `tests/`/`pipeline/cli.py`，状态文件按仓内惯例放 `data/status/`）。
- 未做：把真缺口增长按 refs 加权、按桶分别设阈值（卡面不要求）；`loop --dry-run` 不跑链接段。
