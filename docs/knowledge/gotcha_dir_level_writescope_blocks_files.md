---
type: gotcha
title: 目录级 writeScopes 会吃掉其下所有单文件——并行卡写具体文件路径
created: 2026-12-09
---

# 目录级 `writeScopes` 会吃掉其下所有单文件

**事实**：`team` 平台的写域重叠判定是「目录 vs 文件」前缀式——某卡声明 `docs/audit/`，则任何 `docs/audit/xxx.md` 的另一张卡都 `E_CONFLICT`；反过来，把另一张卡收窄到单文件**不能**解除冲突，冲突仍由目录那侧决定。

**实测**（2026-12-09，PAL3Decomp）：
- `#590` 写域含 `docs/audit/` → `#591`（`docs/audit/2026-12-09-n28-round3.md`）claim 失败；
- `#593` 把 doc 收成同一单文件后仍失败：`E_CONFLICT: write scope docs/audit/2026-12-09-n28-round3.md overlaps docs/audit/ of in-progress task ...`；
- `#592` 写域含 `tests/` 同样被 `#590` 的 `tests/` 挡住。

**做法**：并行卡的 `writeScopes` 一律写**具体文件**（`pipeline/gen/stages/emit_headers.py`、`docs/audit/2026-12-09-xxx.md`），不要写目录；需要目录级时，同一时间只让一张卡持有它。报告类产物若只想独占一个文件，可放 `data/status/` 这类不被别人整目录占用的位置。

**不要**为了 claim 而「临时缩窄写域、实际却写进冲突区」——写域是防覆盖的，缩窄必须与实际写入一致。

**来源**：我自己在 `#590` 里写了 `docs/audit/`，连带卡住拆骨两张卡（`#591`→`#593`→`#594` 三次返工）。
