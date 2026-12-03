# 提交与推送纪律（2026-12-03 Human 要求，硬约束）

## 为什么

工作区长期挂着 30+ 项未提交修改，导致：①读数无法归因（分不清「已验收」与「在途」）②卡虽然 done，产物却不在历史里 ③成员之间互相覆盖。Human 明确要求：**该提交就提交，提交后 push 到远端**。

## 规则

1. **一卡一提交**：卡验收通过后 10 分钟内，由该卡 owner 提交；message 必带 `Evidence:` 与 `Confidence:`（`commit-msg` 钩子对 annotations 类强制）。
2. **提交即推送**：同一动作里 `git push origin master`；推失败必须在卡的 Thread 报告，不允许「先本地存着」。
3. **在途半成品允许脏，但必须声明归属**：未验收的注解/生成器改动留在工作区时，在对应 Thread 写明「哪张卡、谁在改、预计何时交」，避免他人误提交或误判读数。
4. **submodule 指针禁止随手提交**：`thirdparty/ghidra-mcp`、`thirdparty/pal3-redivivus` 的指针变动不属于任何卡，必须单独开卡并说明理由。
5. **lock 清理**：`data/status/.PIPELINE.lock`（含点前缀的 `.PIPELINE.lock`）谁持有谁删；收尾时 lead 统一检查。
6. **读数提交**：`data/status/probe_census.json`、`s4_baseline.json` 等共享读数只在「干净窗口」后提交，并附 `generated_at`。

## 判据（可复跑）

```
$ git status --porcelain | wc -l          # 收尾时应只剩在途卡文件
$ git log -1 --format='%h %s' origin/master   # 应等于本地 HEAD
```
