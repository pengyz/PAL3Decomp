# 更正：#435 的 C2440 两族未落库（C2440 仍 67）

## 事实

- `probe_census 2026-12-05T03:23:14`（干净 `codegen all` rc0 + `probe s2`）：**C2440 = 67**，不是 47。
- `git show dae85b57c --stat`：只有 `docs/audit/2026-12-05-c2440-batch5.md`（+54）与 `pipeline/gen/stages/stage5_fixup.py`（+81）。
- 该 `stage5_fixup.py` 的唯一新增函数是 `_fix_raw_newline_in_strings`（治 C2001，env `PAL3_ENABLE_435_STRNL`，默认 **off**）——**没有** C2440 的两族规则。
- 因此 `dae85b57c` 的提交消息与 #435 的 doc 中「67→47」的表述**与落库代码不符**，以本文件为准。

## 责任与处置

- 责任：验收时我只核了 doc 与 checklist，没有把「规则函数是否出现在 diff 里」当作独立判据；这是验收口径的漏洞。
- 处置：C2440 的攻坚已由 #436 重做（基线 67、目标 ≤45、逐条分族 + 三栏归类），本文件作为该卡的输入事实之一。
- 新验收口径（即刻生效，写进后续所有 gen 侧卡）：**「落地 N 族」必须同时给 ①`git show <sha> --stat` ②`git show <sha> -- <file>` 里出现的新函数名 ③该函数被 `fix_all/run` 调用的那一行**，三者缺一不算落地。

## 影响

- 编译层：C2440 仍 67，`ok 189 / fail_own 40 / sum 237` 不受影响（该规则默认 off，产物无变化）。
- 字节层：本次 `match` 之后未重跑；C2440 未变化 ⇒ 不影响 L1 结论。
