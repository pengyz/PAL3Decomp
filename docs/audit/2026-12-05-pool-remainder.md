# check name_drift「池余部病」59→0：literal_pool 覆盖关系

日期：2026-12-05 · 执行：承宇 · 卡：#469（替代 #467）

## §0 结论

`check_annotations.check_name_drift()` 的 W3 汇总行「59 个池余部病」清零：判据从「decomp 引用的地址后缀标识符在 ida/注解中无同名条目」改为「**且该地址不落在 literal_pool 条目的覆盖区间内**」。59 条全部落在池条目区间内（0 条保留），warnings `109→108`，`0 new errors PASS`。

## §1 实现（单点）

- 新增 `pipeline/check_annotations.py::_literal_pool_coverage_ranges(root)`：读 `data/annotations/literal_pool.json#entries`，按 `type` 推宽度（`char[N]→N`、`double/qword/long long→8`、其余 `4`），返回 `[(addr, addr+size)]` 右开区间。
- 新增纯函数 `_literal_pool_covers(addr, ranges)`。
- `check_name_drift()` 第 4 段在生成 `orphan` 后过滤：地址落在任一池区间内即跳过，不记为池余部病；**没有降级为 info、没有整体 waive**（diff 仅新增过滤与两个函数）。
- 语义：`literal_pool` 的语义就是「这些字节是字符串池/常量池的一部分」，池内以 `dword_/flt_` 形式被 decomp 引用的标识符不是「无主全局」，而是池条目的内部视图；原先要求补 `globals.json` 会违反 `POOL-GLOBAL-MUTEX`（#467 已实测 59 条硬错）。

## §2 单测（3 例）

`tests/test_pool_remainder.py`：
1. `test_covered_inside_range`：区间内地址覆盖；
2. `test_adjacent_not_covered`：右端点/左邻地址不覆盖（右开区间）；
3. `test_real_pool_ranges_cover_known_orphan`：实盘 `dword_56AEE8` 被池区间覆盖。
`pytest -q tests/test_pool_remainder.py` → `3 passed`。

## §3 前后读数（同版本 check）

| 项 | 改前 | 改后 |
|---|---|---|
| 池余部病汇总行 | `59 个 … 无 ida/注解条目` | **0 行**（grep -c=0） |
| warnings 总数 | 109 | **108** |
| 尾行 | `0 new errors + 17 frozen(advisory), 109 warnings — PASS` | `0 new errors + 17 frozen(advisory), 108 warnings — PASS` |
| S2 census | `193/229 ok、own-fail36`（2026-12-05T20:0x，`data/status/probe_census.json`） | 未跑 codegen（只改 check，生成面零改动），同一 census |

命令：`python3 pipeline/check_annotations.py`（RC=0），日志 `/tmp/chk469a.log`（前）/`/tmp/chk469b.log`（后）。

## §4 边界

- 只改 `pipeline/check_annotations.py`（+2 函数+1 过滤）、新增 `tests/test_pool_remainder.py`、本 doc。
- 未改 `globals.json`/`literal_pool.json`/生成器；未跑 `apply/export/codegen`。
- 残留 FROZEN 5 条（#465/#470 口径）与本卡无关。
