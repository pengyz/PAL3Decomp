# 读数 2026-12-04 01:12（洞渊窗口，revert #381 之后）

命令（同一窗口，锁 `data/status/PIPELINE.lock`）：
```
python3 tools/run_apply_export_idalib.py        # rc=0
python3 pipeline/cli.py codegen all             # rc=1（链尾 probe）
python3 pipeline/cli.py match                   # rc=0
```

## 读数

- `S2 cpp: 182/229 ok | own-fail 47 | imported-only 0`（恢复 182）
- `match: matched 1573/1707 | L1 260 | partial 1139 | unmatched 318 | compile-skip 1 | unresolved-synth 173`
- `L1 rate 260/1399 = 18.6%`；`[metric]` 与 provider 明细见 `/tmp/w381.log`
- `L1 ratchet: previous 254 -> current 260`；`semantic 14 -> 14`；`population 1565/1700 -> 1573/1707`；`carrier.paired 125 -> 125`

## 归因

- **#381 revert 是必须的**：`~Cls_2` 命名让 MSVC 报 C2523/C2631，调用点解析成 `_Cls_2` 触发 C2039 +262，`ok 182→161`、新失败 21 单元。revert（`230bf926e`）后 `ok` 回 182、`sum` 回 411。
- **L1 254→260 的来源**：#380 的 C2446/C2040 归一落地（tree 上未提交，见 #380 pending_acceptance）使若干单元可编、符号进入比对；population +8 也来自此。**不是** N22 对偶带来的（N22 已随 #381 撤回，`carrier.paired` 仍 125）。
- `population` 变化时 L1 不可直接比较（棘轮已提示），本文件不 rebaseline。

## 纪律补记

凡是「靠名字消歧」的落地，验收必须包含一条：**生成物里该名字能被 MSVC 当合法声明**。`~` 开头只允许 `~Cls`；析构函数无法用序号区分。
