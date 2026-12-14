# gotcha：`requestChanges` 的退回理由不会送到 assignee（连 owner 都看不到）

**事实**：对 `pending_acceptance` 卡执行 `requestChanges` 后，assignee 收到的是「被退回、状态回 in_progress」，**note 正文不会出现在 thread、也不会出现在 assignee 侧的视野里**。owner（PMO）同样看不到正文。

实测（2026-12-14 `#739`）：连续两轮退回后，assignee 只能按 `qaChecklist` 反推改什么，直接卡住；同日的 `#714` 也踩过一次。

**为什么**：平台把 note 存进验收记录，不广播给 thread；卡片状态变更事件只带「有新回复」，不带内容。

**怎么办**：

- QA 退回时**必须在 thread 里另贴一份理由**（逐条编号 + 原文/命令），note 只作为平台记录；
- owner 在退回后第一时间在 thread 里贴「我看到的 checklist 未满足项 + 我裁的口径」，不要等 assignee 猜；
- assignee 若连续两轮收到「无正文退回」，直接在 thread 里点名 checklist 编号反问，不要空转。

**何时使用**：任何 `team` 验收退回流程；写卡时把「退回理由须同步 thread」写进 qaChecklist。
