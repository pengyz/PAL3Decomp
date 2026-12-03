# 工作树清理事故记录（2026-12-03）

## 现象

- 19:1x 有成员回报：`docs/audit/2026-12-03-pseudo-name-renumber-plan.md` 与 `data/status/pseudo_name_renumber.json` 已被删除，只剩 `data/status/pseudo_name_renumber_20261203.json`（110 条，含 meta/entries/lint_draft/mechanism/boundary）。
- 17:56 我（lead）为跑干净窗口执行过 `git stash push -u -- data/annotations/ pipeline/ docs/ tests/`，随后 `git stash pop` 报「无法从贮藏条目中恢复未跟踪文件」，当次列出的 10 个未跟踪文件后来逐一存在，但**不代表所有未跟踪文件都被恢复**。
- 18:40–18:44 出现并发 `codegen all` 互删：`cmd_clean()` rmtree `pal3/src`，树一度只剩 `139 cpp / 1 header`。

## 判据（可复跑）

```
$ ls -l docs/audit/2026-12-03-pseudo-name-renumber-plan.md
ls: 无法访问 ... 没有那个文件或目录
$ git status --porcelain | grep -i 'pseudo\|renumber'   # 无输出
$ ls -l data/status/pseudo_name_renumber_20261203.json   # 17.9KB，仍在
```

## 纪律（立即生效）

1. **未跟踪文件是 `stash push -u` 的最大风险面**：跑干净窗口前，先把 `docs/audit/`、`data/status/` 的新文件 `git add` 成暂存（哪怕不提交），这样 `stash` 才按 tracked 处理、pop 不会丢。
2. **`git clean` 只允许 `-n` 预演**；任何 `-f/-fd/-fdx` 必须由 owner（lead）在执行前 review 目标路径。
3. **codegen 唯一持有者**：`cli.py codegen all` 会 rmtree `pal3/src`，同一时刻只允许一人执行；其他人要读数向 lead 要窗口。
4. 事故发生时先 `ls -l` + `git status --porcelain | grep <关键词>` 定位，再做是否重做的判断——本次产物仍有 JSON，属「重建 doc 即可」，不需要重跑全量分析。
