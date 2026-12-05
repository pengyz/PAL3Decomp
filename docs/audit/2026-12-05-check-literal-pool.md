# check「池余部病」59 名对账：literal_pool 条目精确地址归零（#467）

日期：2026-12-05 · 执行：承宇 · 卡：#467（取代 #469 的区间判据）

## §0 结论

59 个「池余部病」名**全部是 `literal_pool.json` 条目的精确地址**（键存在），0 个在 `globals.json`，0 个两者都没有。它们不是「无主全局」，而是池条目自身的 dword_/flt_ 视图。check 的 W3 汇总行归零，warnings 108，POOL-GLOBAL-MUTEX 新增 0。

## §1 check 哪一处读「有条目」集合

- 判据在 `pipeline/check_annotations.py::check_name_drift()` 第 3/4 段：第 3 段 `ann = load_annotations().get('globals', {})`（键=0x 地址）；第 4 段 `ann_names` 取 name，orphan 条件=token 既不在 idb_names 也不在 ann_names，且地址不在 ann 键里。
- 这是**单点**：全仓 `grep -rn 'name_drift' pipeline/` 只有这一处生成该告警，没有第二份「有条目」集合。
- #469 加的是区间过滤（同函数内），语义偏宽：池条目区间内的非条目地址也会被放过。
- #467 改为**精确地址集合**：新增 `_literal_pool_entry_addrs(root)`（读 `literal_pool.json#entries` 的键），在同一个 orphan 循环里先查 `addr in _lp_entry_addrs`，命中即跳过；区间过滤块已删除（`_literal_pool_covers/_coverage_ranges` 保留仅供 #469 单测，不参与生产判据）。
- 未往 `globals.json` 加任何 59 名（否则触发 POOL-GLOBAL-MUTEX），`literal_pool.json` 未改。

## §2 59 名逐条三态

| 名 | 地址 | 在 literal_pool | 在 globals | 都没有 |
|---|---|---|---|---|
| `byte_A01B00` | 0x00A01B00 | 是（键存在） | 否 | 否 |
| `dword_56AEE8` | 0x0056AEE8 | 是（键存在） | 否 | 否 |
| `dword_56B884` | 0x0056B884 | 是（键存在） | 否 | 否 |
| `dword_570324` | 0x00570324 | 是（键存在） | 否 | 否 |
| `dword_573800` | 0x00573800 | 是（键存在） | 否 | 否 |
| `dword_573810` | 0x00573810 | 是（键存在） | 否 | 否 |
| `dword_573A5C` | 0x00573A5C | 是（键存在） | 否 | 否 |
| `dword_573C64` | 0x00573C64 | 是（键存在） | 否 | 否 |
| `dword_5D41AC` | 0x005D41AC | 是（键存在） | 否 | 否 |
| `dword_5D4D44` | 0x005D4D44 | 是（键存在） | 否 | 否 |
| `dword_5D4D58` | 0x005D4D58 | 是（键存在） | 否 | 否 |
| `dword_5D4D70` | 0x005D4D70 | 是（键存在） | 否 | 否 |
| `dword_5D4D88` | 0x005D4D88 | 是（键存在） | 否 | 否 |
| `dword_5D4D94` | 0x005D4D94 | 是（键存在） | 否 | 否 |
| `dword_5D4DA0` | 0x005D4DA0 | 是（键存在） | 否 | 否 |
| `dword_5D8800` | 0x005D8800 | 是（键存在） | 否 | 否 |
| `dword_5D8C0C` | 0x005D8C0C | 是（键存在） | 否 | 否 |
| `dword_5D8C14` | 0x005D8C14 | 是（键存在） | 否 | 否 |
| `dword_5D8C3C` | 0x005D8C3C | 是（键存在） | 否 | 否 |
| `flt_56A610` | 0x0056A610 | 是（键存在） | 否 | 否 |
| `flt_56A63C` | 0x0056A63C | 是（键存在） | 否 | 否 |
| `flt_56A644` | 0x0056A644 | 是（键存在） | 否 | 否 |
| `flt_56A648` | 0x0056A648 | 是（键存在） | 否 | 否 |
| `flt_56A64C` | 0x0056A64C | 是（键存在） | 否 | 否 |
| `flt_56A658` | 0x0056A658 | 是（键存在） | 否 | 否 |
| `flt_56A65C` | 0x0056A65C | 是（键存在） | 否 | 否 |
| `flt_56A668` | 0x0056A668 | 是（键存在） | 否 | 否 |
| `flt_56A6C0` | 0x0056A6C0 | 是（键存在） | 否 | 否 |
| `flt_56A6C8` | 0x0056A6C8 | 是（键存在） | 否 | 否 |
| `flt_56A744` | 0x0056A744 | 是（键存在） | 否 | 否 |
| `flt_56A768` | 0x0056A768 | 是（键存在） | 否 | 否 |
| `flt_56A774` | 0x0056A774 | 是（键存在） | 否 | 否 |
| `flt_56A77C` | 0x0056A77C | 是（键存在） | 否 | 否 |
| `flt_56A984` | 0x0056A984 | 是（键存在） | 否 | 否 |
| `flt_56A99C` | 0x0056A99C | 是（键存在） | 否 | 否 |
| `flt_56A9D0` | 0x0056A9D0 | 是（键存在） | 否 | 否 |
| `flt_56A9D4` | 0x0056A9D4 | 是（键存在） | 否 | 否 |
| `flt_56A9F0` | 0x0056A9F0 | 是（键存在） | 否 | 否 |
| `flt_56A9F4` | 0x0056A9F4 | 是（键存在） | 否 | 否 |
| `flt_56A9F8` | 0x0056A9F8 | 是（键存在） | 否 | 否 |
| `flt_56A9FC` | 0x0056A9FC | 是（键存在） | 否 | 否 |
| `flt_56AA00` | 0x0056AA00 | 是（键存在） | 否 | 否 |
| `flt_56AA04` | 0x0056AA04 | 是（键存在） | 否 | 否 |
| `flt_56AA08` | 0x0056AA08 | 是（键存在） | 否 | 否 |
| `flt_56AA24` | 0x0056AA24 | 是（键存在） | 否 | 否 |
| `flt_56AA3C` | 0x0056AA3C | 是（键存在） | 否 | 否 |
| `flt_56AA54` | 0x0056AA54 | 是（键存在） | 否 | 否 |
| `flt_56AA5C` | 0x0056AA5C | 是（键存在） | 否 | 否 |
| `flt_56AB10` | 0x0056AB10 | 是（键存在） | 否 | 否 |
| `flt_56AB20` | 0x0056AB20 | 是（键存在） | 否 | 否 |
| `flt_56AB24` | 0x0056AB24 | 是（键存在） | 否 | 否 |
| `flt_56AB40` | 0x0056AB40 | 是（键存在） | 否 | 否 |
| `flt_56AB44` | 0x0056AB44 | 是（键存在） | 否 | 否 |
| `flt_56AB48` | 0x0056AB48 | 是（键存在） | 否 | 否 |
| `flt_56AB4C` | 0x0056AB4C | 是（键存在） | 否 | 否 |
| `flt_56B5E8` | 0x0056B5E8 | 是（键存在） | 否 | 否 |
| `flt_5F4B9C` | 0x005F4B9C | 是（键存在） | 否 | 否 |
| `flt_5FC3A8` | 0x005FC3A8 | 是（键存在） | 否 | 否 |
| `off_56B794` | 0x0056B794 | 是（键存在） | 否 | 否 |

合计：在 literal_pool 59 / 在 globals 0 / 都没有 0。

## §3 读数

- `python3 pipeline/check_annotations.py`：`0 new errors + 17 frozen(advisory), 108 warnings — PASS`；`grep -c name_drift` = 0；`grep -c POOL-GLOBAL-MUTEX` = 0（/tmp/chk467.log）。
- `python3 pipeline/cli.py match` RC=0：`data/status/s4_baseline.json` stats match_L1=316、semantic=23、matched=1950/2108、partial=1446；`[metric] L1 字节 13007 / 重定位覆盖 3080 (23.7%) / 隐藏差异 2132 (16.4%)`。
- 未跑 apply/export/codegen（只改 check 与 tests，生成面零改动），S2 census 保持 #471 的 229/ok193/own-fail36/错误167。

## §4 单测（新增 2 + 既有 3）

`tests/test_check_literal_pool.py`：1) `test_exact_pool_entry_is_known`：`_literal_pool_entry_addrs()` 含 0x56AEE8；2) `test_interior_not_exact_entry`：0x56B7B8（char[25]）是键、0x56B7C0 在区间内但不是键（证明精确集不是区间放大）。
`tests/test_pool_remainder.py` 3 例保留通过。`pytest -q tests/test_check_literal_pool.py tests/test_pool_remainder.py` → 5 passed。

## §5 复现

```
python3 pipeline/check_annotations.py | tail -1
grep -c name_drift /tmp/chk467.log      # 0
python3 -m pytest -q tests/test_check_literal_pool.py tests/test_pool_remainder.py
```

## §6 边界与关系

- 只改 `pipeline/check_annotations.py`（+`_literal_pool_entry_addrs`、orphan 循环精确查）、新增 `tests/test_check_literal_pool.py`、本 doc；`literal_pool.json` 零改；`globals.json` 的 90 行改名属 #463 在途，不在本卡。
- 与 #469 的关系：#469 把汇总清零（区间判据），本卡把判据收紧为「池条目精确地址」；结论一致，本卡取代其生产判据路径，#469 两个纯函数保留。
- 残留 N20a=4 与 FROZEN 5 条属 #468/#470 范围，不在本卡。
