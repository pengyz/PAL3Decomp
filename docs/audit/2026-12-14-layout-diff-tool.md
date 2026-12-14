# 布局差异分类器（#747）

纯离线工具：只看 `s4_diff_detail.json` 里的字节字段，把每个 partial 函数归到
`layout_shift / array_stride / stack_frame / const_pool / non_layout`，并把统计行嵌进
`match` 输出。**不接反汇编器、不写反汇编串**（`orig_ins/comp_ins` 留空）。

## 1. 输入面（口径）

| 字段 | 来源 | 说明 |
|---|---|---|
| `orig_hex` / `comp_hex` | `pipeline/compare_pal3.py` 新增 | 原像 `.text` 与编译产物各截 256B；`comp_hex` 是「截到原函数长度」后的字节 |
| `diffs` | 既有 | 字节差异偏移（已扣除重定位 4 字节窗口） |
| `size` / `compiled_len` | 既有 | 原函数长度 / 编译产物长度 |
| `sem_reg` / `sem_real` | 既有 | 寄存器语义差（供 `non_layout` 参考，不参与硬判据） |

复跑：`python3 pipeline/cli.py match`（自动打印统计行）；只重算统计（不编译）：
`python3 tools/layout_diff_classify.py --stats` → `data/status/layout_diff_classification.json`。

## 2. 五类判据（实现见 `tools/layout_diff_classify.py`）

| 类 | 判据 | 关键阈值 |
|---|---|---|
| `layout_shift` | 存在整体平移 k（2..8）：**差异位置**在错位后与原字节相等（`comp[d]==orig[d-k]` 或 `orig[d+k]`） | `≥80%` 差异位置、差异数 `≥3` |
| `array_stride` | 差异位置按步长 p 成组、且**相邻组代码字节相似**（`orig[g:g+p)` vs `orig[g+p:g+2p)` 重合率） | `p∈{8,12,16,20,24,28,32,40,48,64}`，组数 `≥4`，相似度 `≥60%` |
| `stack_frame` | 差异集中在函数首/尾（函数体则为 prologue/epilogue 或栈帧初始化差异） | `size≥16`、差异数 `≥3`、首 12B+尾 4B 覆盖 `≥80%` 差异 |
| `const_pool` | 差异位置是 4 字节地址常量，且值 ∈ 「已知全局地址集」（`literal_pool.json` entries ∪ `ida_structs.json._globals`） | 只认这两份已知地址，不用 `.rdata` 区间猜 |
| `non_layout` | 以上都不命中（语义/寄存器/分支极性等），或字节不足 | — |

主类按上表顺序取第一命中，其余命中写进 `evidence` 的 `secondary=`；`properties` 带 `n_diff/size/compiled_len/hits`。

## 3. 单测

`python3 -m pytest -q tests/test_layout_diff_classify.py` → **8 passed**：
平移 k=2、数组步长 8、栈帧首尾、常量池、散点 non_layout、分支极性 `JZ/JNZ` 单字节差不算布局、
多类命中（array + const 同时命中）、3 组等差不算数组步长（防过判）。

## 4. 集成与读数（同窗口 2026-12-14 15:2x–15:3x）

- `match` 默认末尾多一行；`--no-layout`（或 env `PAL3_NO_LAYOUT=1`，供 `cli.py match` 路径）关闭。
- 关闭时：`matched 3490/3866 symbols | L1 543 | partial 2713 | ...`
- 开启时：同一行 **L1 543 / matched 3490/3866 不变**，仅多出
  `[LayoutDiff] layout=69 array=8 stack=184 const=789 non_layout=1656 (items=2706)`。
- 说明：分类器只在 compare 末尾做纯读统计，不参与 `perfect/partial` 判定、不改退出码、不写基线。

## 5. 已知边界

- `orig_ins/comp_ins` 为空（不接反汇编器）：寄存器/指令语义类只能落 `non_layout`，本工具不细判。
- `const_pool=789` 偏高：`.rdata` 地址常以立即数出现，工具只能证明「操作数与已知全局地址相等」，
  不能证明「该操作数就是该全局」——按「分类供下钻」使用，不直接当结论。
- 截断 256B：超长函数只看前缀；差异若只在 256B 之后，分类会退化为 `non_layout`。
- `diff` 已扣除重定位窗口（don't care 4B），分类同样不感知重定位站点。
