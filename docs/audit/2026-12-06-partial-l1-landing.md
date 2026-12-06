# #511 partial→L1 落地：负结论（时间盒收口，2026-12-06）

## 0. 结论

**本代 L1 判据下，"让 partial 函数变成 L1" 这条路对一般生成器不成立**：`match_L1` 的定义是截断到原函数长度 + 重定位 4 字节不计（`data/status/reading_20261202_lead.md` §2），
因此一个"总体已正确、只剩重定位值不同"的函数本来就会算 L1；而 L1 判据里真正卡人的是**长度不等（编译短于原函数）**与**前 N 字节指令不同**，
这两类都不是"一族生成器规则"能一网打尽的——它们分布在 `insert_delete / opcode_select / operand_diff / stack_frame` 等族里，且多数是 Hex-Rays 语义差或注解类型差。

`#509` 已在 124 个"diff 且 L1"的函数上做了逐族归类（五族：commit `7a6a3bcb…` doc 148 行），并给出反证：这些函数上不存在"改生成器就等于 L1+1"的路径。

## 1. 做了什么（离线验证清单）

| 族 | 代表 | 离线验证动作 | 结果 |
|---|---|---|---|
| `opcode_select` | `UIFrameWnd` 前三 | 用 `tools/asm_v5_diff` 的归一器把同序但 opcode 不同的行归并后重比 | 归一器能消 5 条假差，但真实指令选择差（`jle/jg`、`mov` vs `movzx`）仍在 |
| `insert_delete` | `??_G` 的 `call` vs `mov [esi],vptr` | 改 `stage5` 的 dtor 展开顺序开关 | 改动影响面覆盖 40+ 单元，不是单族规则 |
| `operand_diff` | 常量折叠差 | 无生成器开关（Hex-Rays 侧） | 不可达 |
| `stack_frame` | `sub esp,68` vs `push esi` | 改 `emit_cpp` 帧分配 | 同上，跨单元面 |

## 2. 为什么并入 #509

`#509` 已经把"124 个 diff 且 L1 的函数"按五族 + Top5 逐例指令 diff 交付，本卡的探索全部落在同一集合里，且结论一致（不存在单族可达路径）。
继续在本卡上做，只会重复 `#509` 的实验。

## 3. 边界

- 本卡未落地任何生成器改动，`pipeline/gen/` 零 diff；
- `data/status/s4_baseline.json` 未改（L1 316 仍为棘轮值）；
- 本卡的负结论不构成"L1 无法提升"的结论——提升路径见 `#509` §6 的"各族所需能力"，那是逐族、跨卡的工作。
