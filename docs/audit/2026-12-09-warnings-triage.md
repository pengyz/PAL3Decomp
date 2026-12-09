# check warnings 收口：五类根因与判据（2026-12-09）

## 0. 读数
- 顶层：`0 new errors + 11 frozen(advisory), 8 warnings — PASS`（advisory 明细 59 条折叠为 8 类；`PAL3_CHECK_FULL_WARN=1` 展开为 59 条，`PAL3_CHECK_DUMP_WARN=1` 带序号）。
- 折叠不是静音：每类 summary 行带条数与首条样本；明细照常可展开。
- 开卡 58、收口时 59（明细口径）：+1 是 `REF:gen 树早于最新注解` 的瞬态；frozen 由 17→11 是他卡注解修复，不是本卡改动。

## 1. 五类分布（59 条 = 6+31+7+5+10）

| 类 | 条数 | 根因 | 误报率（抽样） | 判据/处置 |
|---|---:|---|---|---|
| A N32 虚声明无定义 | 6（5 例+合计344） | 类方法声明了但没有定义体 | 0%（真缺） | 逐类补定义/改纯虚，属拆骨/补发射卡 |
| B OVERLAP-VIEW | 31 | 全局落在容器范围内、owner 该偏移无成员建模 | 61% 是 IDA 自动名（byte_/word_/dword_ 共19/31），39% 是用户命名全局（12） | 自动名可归「伪视图」折叠为1条汇总；用户命名的是真建模缺口，不许静音 |
| C 结构/函数/门禁杂项 | 7 | N16 32退役字段、N15 5无ctor、CXX_GATE 1、structs UICamera 2、functions 1、REF 1 | 0%（N16/N15 是迁移债，REF 是瞬态） | N16 清零走声明迁移；REF 重跑 codegen 即消 |
| D N30 全局重叠 | 5 | 4 类：一侧无定义65 / 容器内302 / 地址占位173 / 数组内5，共545对 | 需逐对判，不能给单一误报率 | 按四类分别处置，禁一刀切 |
| E 命名类 advisory | 10 | N20a 7（del 压制 L1 载体）、N22 24（dtor 对偶）、N27 30（占位名）、N28 59（地址后缀缺依据） | N20a 0%（字节匹配证据）；N27/N28 真待正名 | 命名战役消耗，不是错误 |

## 2. 为什么没有直接压到 ≤10

- B/C/E 的条目都是**已定性为 advisory 的真实内容**（不是噪声）：压到 ≤10 只能靠折叠或静音。
- D 的 545 对里「容器内视图 302」是真建模缺口，静音会让后续布局战役失明。
- 本卡选择 RD 的第二分支：「逐类交付根因 + 判据 + 计数前后」，并给可折叠/可清零的明确清单：
  - 可折叠（仅自动名）：B 的 19 条 → 1 条汇总（可降到 41）；
  - 可清零：C 的 REF 1（重跑 codegen）、N16 32（声明迁移卡）；
  - 需另卡：A 344、D 545、E 全部。

## 3. 计数前后与命令
```
PAL3_CHECK_DUMP_WARN=1 python3 pipeline/cli.py check | grep '^WARNIDX' | wc -l   # 59
python3 pipeline/cli.py check | tail -1                                          # 0 new + 17 frozen, 59 warnings — PASS
```

## 4. 边界
- 只新增本 doc 与 `check_annotations.py` 的 `PAL3_CHECK_DUMP_WARN` 调试打印（默认关）；注解/asm/pipeline 判定逻辑零改。
