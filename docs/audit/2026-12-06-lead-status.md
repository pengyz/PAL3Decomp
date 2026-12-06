# 项目状态与卡点（2026-12-06 22:00，洞渊）

## 一、当前读数（全部可复跑）

```
$ python3 pipeline/cli.py status
当前普查（data/status/probe_census.json）：
  S2 197/229 · 总错误 106 · 2026-12-06T15:54:06
s4_baseline.json           L1 棘轮=316
```

- 单元：229；`ok 197 / fail_own 32`；总错误 106（本日从 501 一路降到 106）。
- L1：**316**（11-30 的 217 → 316）。
- 链接层（`data/status/link_census.json`）：未解析 974、重复定义 0（`link_probe` 已把 `gbengine.lib` 计入，`#506`）。
- 结构洞：`_gap_` 840,826B / 1,181 条；`_tail_` 1,178,705B / 228 条（`#518` 判 25/30 为真填充）。
- 命名：N27 占位名 81、N28 地址后缀名 307（均在本日各批压降后）。

## 二、两处已知门禁不一致（不是本次引入）

`cli.py status` 自己就打印：

```
compile_baseline.json   S2 160/229 @ 2026-11-27T21:43:18
baselines/latest.json   S2 925/995 @ 2026-12-03T20:26:54
⇒ ❌ 两份 S2 基线互相矛盾（160/229 vs 925/995）
```

处理需人确认（`--update-baseline` / `--rebaseline` 都是棘轮决策，我不擅自改）。

## 三、卡点（需要 Human 一次操作）

- **#511**：`in_progress`、`assignee=承宇`、`submission=null`，时间盒三次到期，内容已并入已完成的 `#509`。
- 后果：承宇的单槽被占 ⇒ **#519**（两条生成器 cast 归一）无法被认领，已 pending 数小时。
- 我无 `cancel/edit/reassign`，也不能代签（`E_REVIEWER_NOT_ELIGIBLE: lead-delivery-only`）。
- 已提人工决策单：`inb_01M95Q2VZ1NB03V69XT1WS`（A 删卡 / B 让承宇交一页 doc-only 再由对影签掉 / C 改派 / D 放着）。

## 四、在飞与待办

| 卡 | 负责人 | 状态 | 内容 |
|---|---|---|---|
| #520 | 拆骨 | in_progress | N28 第 7 批 51–100 名 + 5 处 accessed_unidentified 再判 |
| #519 | 承宇 | pending（被占槽） | `CCBSystem.cpp:3005` PMF vs `__cdecl` 比较、`PalScript.cpp:928/964` `_this` vs `unsigned long` |

`#519` 的定位证据已写进卡：比较形（`X == Cls::Method`）未覆盖在 `emit_cpp.py:672 _memberfn_pmf_type` / `:735-755 _PmfToInt` 的改写范围里。

## 五、下一批候选（按收益排序）

1. 占位名（N27 81 条）与地址后缀名（N28 307 条）继续压降——每批 ≥40/≥50 条，带 name_note 依据。
2. B 类洞 `accessed_unidentified` 剩余项——每条必须有访问指令原文，否则不落库。
3. `partial` 且 asm diff ≤3 条的单元——按 `[AsmDiff]` 的 same/reloc_only/diff/missing 逐条判生成器缺陷。
4. 链接层 974 条未解析——按「静态数据成员 / 模板实例 / 导入符号」三类分流。
