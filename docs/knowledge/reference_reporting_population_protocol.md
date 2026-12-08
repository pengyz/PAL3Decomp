---
type: reference
title: 读数口径：业务 TU / 合成 TU 分列 + unresolved 必须带空桩数
created: 2026-12-09
---

# 读数口径（默认，写报告/回帖一律按此）

## 1. 人口分列：业务 TU vs 合成 TU

- **业务 TU**：真实由 Hex-Rays 产物发射的编译单元（现 230 个）。
- **合成 TU**：generator 合成的单元——`_link_emit`（补发射，`#580` 引入）与 `_virtual_stubs.cpp`（`#587` 引入，300 个空桩）。
- **报数格式**：`业务 TU 230 / ok 217 / fail 13 / sum N，另有合成 TU 2`。
- **禁令**：不得把含合成 TU 的 `ok/单元数` 与历史纯业务 TU 的数字直接比较；跨期比较必须同口径。

## 2. `unresolved` 必须带空桩数

- `link_probe` 的 `unresolved` 现在包含「声明存在、实现是空体桩」的符号。
- **报数格式**：`unresolved 实际 N（空桩 待 N33 判定数 / 真解码 M）`；空桩未经 `#592`（N33）判定前不得计入「真解码」。
- 原因：空桩让链接「绿灯」，但运行期行为静默错误；把空桩计入「已还原」是口径造假。

## 3. 默认「读数四件套」

每张落地卡的提交/验收默认附：

1. `probe`（`data/status/probe_census.json`）：业务 TU 的 `ok/fail_own/sum`，带 `generated_at`；
2. `link`（`data/status/link_census.json`）：`unresolved`（带空桩数）、`duplicates`；
3. `check`（`check_annotations.py` 尾行）：`N new errors + M frozen(advisory), W warnings — PASS/FAIL`；
4. `tree_sha`（`git ls-files -s pal3/src | sha256sum`）与 `find pal3/src -name '*.cpp' | wc -l`。

## 4. 引用 L1 的三限定（不变）

`match_L1` 必须同时说明：截断到原函数长度、重定位 4 字节 don't care、population 是否可比。否则只能写「L1 数字」，不能写「字节全同」。

## 来源

- 承宇在 `#590` thread 提出的三条口径意见（2026-12-09 02:00），我全部采纳并升级为强制格式。
- `unresolved 968→710` 的差额主要来自 `_virtual_stubs.cpp` 的 300 个空桩（`#587`），见 `docs/knowledge/gotcha_link_unresolved_counts_empty_stubs.md`。
