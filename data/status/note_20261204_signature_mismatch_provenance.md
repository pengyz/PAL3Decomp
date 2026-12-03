# `signature_mismatch 10` 的出处问题（洞渊 2026-12-04 05:40）

`data/status/link_unresolved_buckets.json` 的 `meta` 自报：

```json
"census_source": "history commit 73f84f7f3278 (999)",
"fallback_history_999": "73f84f7f3278438df67c68b8ff7302c31a004967",
"unique": 961, "live_unique": 961
```

含义：当前盘上 `link_census.json` 只有 **961** 个 unique unresolved（已按地址+签名去重），
分类工具**没有用现盘**，而是回退到历史快照（999 条，12-03 20:03 的 commit）。

## 判读

- `signature_mismatch 10` 与 `declared_undefined 446` 都是**历史口径**上的数，不能当作「现在的 10 条」去派修复卡。
- 抽查取样：`?GetAt@PtrArray@@QAEPAXPAXI@Z`、`?GetSize@PtrArray@@QAEHXZ`、`?Insert@PtrArray@@QAEPAXPAX@Z`、`?SetAt@PtrArray@@QAEXHH@Z` —— 盘上 `pal3/src/Misc/PtrArray.h:20-22/29` 与 `PtrArray.cpp:45/56/83/469` 的声明/定义**签名一致**，且全仓只有一份 `class PtrArray`（`include/` 下无第二份），因此这 4 条在当前树上大概率已经不成立。
- 结论：下一批「签名不匹配」卡必须**先用现盘 census 重算分类**（`python3 tools/link_unresolved_classify.py`），再逐条对照 `sig_model`；不得拿 999 口径的清单派活。

## 处置

- 分类工具的回退逻辑（现盘 unique 数 < 历史）应由 owner 解释并在 #378 收口 doc 里写明；本轮不动代码。
- 现盘 961 条的分布要在干净树上重算一次，作为下一批卡的输入。
