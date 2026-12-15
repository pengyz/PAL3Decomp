# 2026-12-15 管线读数登记（Phase B 完成后）

## 当轮完整读数

命令：`python3 pipeline/cli.py loop --expect-s2 231/231 --expect-errors 0`

| 指标 | 值 | 来源 |
|---|---|---|
| S2 | 231/231 | `_loop_last.json` stages.codegen.s2_ok/s2_total |
| 总错误 | 0 | `_loop_last.json` expect.errors |
| L1（字节全同函数数） | 557 | `_loop_last.json` stages.match.L1 |
| L1+semantic | 592（557+35） | `loop_match.log` [L1 ratchet] |
| matched | 3492/3887 | `loop_match.log` |
| partial | 2693 | `loop_match.log` |
| oob | 1 | `loop_match.log` |
| unmatched | 655 | `loop_match.log` |
| compile-skip | 2 | `loop_match.log` |
| unresolved-synth | 241 | `loop_match.log` |
| carrier.paired | 173 | `loop_match.log` |
| link unresolved | 279 | `data/status/link_census.json` |

## L1 三限定（引用 557 时必须带）

1. 编译产物截断到原函数长度再比较（尾部不可见）；
2. 截断后两侧长度必须相等；
3. 重定位覆盖的 4 字节 = don't care（本轮 L1=557/22291 字节：重定位覆盖 4592/22291≈20.6%，其中隐藏差异 3223/22291≈14.5%）。

## L1 ratchet 说明

父提交 `a21b2544d` 的 s4_baseline 是 **match_L1=555 / partial 2695 / unmatched 654**；当前 **557 / 2693 / 655**。
真实变化：**L1 555→557（+2）**、partial 2695→2693（−2）、unmatched 654→655（+1）。
population `3886 -> 3887`（+1：PushMatrixStacks 导出后新符号）。
⚠️ 可比总体已变化，两次 L1 不可直接比较——L1 计数相同（557），分母+1，可接受。

## 链接层

- unresolved 283 → 279（−4）：
  - PopMatrixStacks（ev_0107）9 refs
  - PushMatrixStacks（ev_0108）9 refs
  - FileSysInit（ev_0109）1 ref
  - Initialize_8190（ev_0110）1 ref
- sub_515C90 仍 unresolved（1 ref）——真签名 `int __thiscall(CCBSystem*, int,int,int,int)`，无 decomp/注解，需补 decompile + 语义命名（后续工作，非 B2 已完成项）。

## 日志路径

- apply: `pipeline/_logs/loop_apply.log`
- export: `pipeline/_logs/loop_export.log`
- codegen: `pipeline/_logs/loop_codegen.log`
- probe: `pipeline/_logs/loop_probe.log`
- match: `pipeline/_logs/loop_match.log`
- 汇总: `data/status/_loop_last.json`

## 阶段耗时

apply 62.0s · export 140.8s · codegen 412.9s · probe 612.6s · match 570.1s
