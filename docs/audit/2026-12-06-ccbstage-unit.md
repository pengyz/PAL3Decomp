# CCBStage 单单元：17 条归因复核与可落地边界

## 0. 口径

- census `2026-12-06T06:52:21`：229 total / ok195 / own-fail34 / imported0，sum114。
- `CCBStage.cpp` fail，17 条：
  - 生成器读形 12 条；
  - 注解/类型 3 条；
  - Hex-Rays 伪变量 2 条。
- 对比 #481（census `2026-12-06T01:02:30`，18 条）：**7446 C2109 已消失**（`0x3[v11]` 整数下标，生成器后续改动消除），其余 17 条逐条一致。

## 1. #481 原判 vs 现判

| 行号 | code | #481 原判 | 现判 | 变化 |
|---:|---|---|---|---|
| 2241 | C2100 | 生成器读形：非法间接强转 | 同左 | 不变 |
| 3691 | C2227/C2653 | 生成器读形：CCBRoleState 强转/未声明 | 同左 | 不变 |
| 3697 | C2227/C2653 | 生成器读形：CCBRoleState 强转/未声明 | 同左 | 不变 |
| 3698 | C2227/C2653 | 生成器读形：CCBRoleState 强转/未声明 | 同左 | 不变 |
| 5247 | C2440 | 注解/类型缺：成员函数指针槽 | 同左，属 `tagStageSubTask` | 不变 |
| 5249 | C2440 | 注解/类型缺：成员函数指针槽 | 同左 | 不变 |
| 6560 | C2227 | 生成器读形：`((int)this)->` 调用 | 同左 | 不变 |
| 7903 | C2440 | 生成器读形：成员函数当地址强转 | 同左 | 不变 |
| 8302 | C2440 | 注解/类型缺：`nEffLinker/fp` 槽 | 同左 | 不变 |
| 8580 | C2064 | 生成器读形：双重间接调用 | 同左 | 不变 |
| 10068 | C2065 | Hex-Rays 伪变量 aWd | 同左 | 不变 |
| 10246 | C2653/C2660 | 生成器读形：vtable 取 UISystem 类名 | 同左 | 不变 |
| 10257 | C2065 | Hex-Rays 伪变量 aWe | 同左 | 不变 |
| 7446 | C2109 | 生成器读形：`0x3[v11]` | 已不出现 | **消失** |

## 2. 三条注解项为什么本卡落不了

| 行号 | 报错表达式 | 所属类型 | 写域 |
|---:|---|---|---|
| 5247 | `*(unsigned int (CCBStage::**)(int))&(v21) = CCBStage::ProcTurnToRole;` | `tagStageSubTask.fp` 被当成员函数指针槽 | `data/annotations/structs/tagStageSubTask.json` |
| 5249 | `*(int (*)(...))&(v21) = CCBStage::ProcUseRecoverItem;` | 同上 | 同上 |
| 8302 | `nEffLinker = (int (*)(char *,int))&m_aTask[0].SubTask[2].nEffLinker;` | `tagStageSubTask.nEffLinker` 未按函数指针建模 | 同上 |

本卡 writeScope 只有 `data/annotations/structs/CCBStage.json` 与本文档；`tagStageSubTask` 是独立注解文件，不在写域。因此**当前写域内可落地的注解项为 0**，`17→≤10` 不可达。即使扩写域把 3 条全部重标，也只到 15。

## 3. 17 条逐条

| # | 行 | code | 层 | 归因 | 去向 |
|---:|---:|---|---|---|---|
| 1 | 2241 | C2100 | 生成器 | `*(int)((_DWORD*)v5+20)` 非法间接 | #429 生成器读形 |
| 2-3 | 3691 | C2227+C2653 | 生成器 | `((CCBRoleState*)this->m_fontcolor.Color)->CCBRoleState::InitUI`，类未声明 | 生成器 include/读形 |
| 4-5 | 3697 | C2227+C2653 | 生成器 | 同上 | 同上 |
| 6-7 | 3698 | C2227+C2653 | 生成器 | 同上 | 同上 |
| 8 | 5247 | C2440 | 注解/类型 | `tagStageSubTask.fp` 函数指针槽 | 扩写域后重标（本卡不可） |
| 9 | 5249 | C2440 | 注解/类型 | 同上 | 同上 |
| 10 | 6560 | C2227 | 生成器 | `((int)this)->ProcessKeyboard` | #429 |
| 11 | 7903 | C2440 | 生成器 | `gbOBBox::GetCenter` 成员函数当地址 | #429 |
| 12 | 8302 | C2440 | 注解/类型 | `nEffLinker` 函数指针槽 | 扩写域后重标 |
| 13 | 8580 | C2064 | 生成器 | `(**v43)(...)` 双重间接 | #429 |
| 14 | 10068 | C2065 | Hex-Rays | 伪变量 `aWd` | 不再追 |
| 15-16 | 10246 | C2653+C2660 | 生成器 | `UISystem::Destroy` 从 vtable 取类名 | #429 |
| 17 | 10257 | C2065 | Hex-Rays | 伪变量 `aWe` | 不再追 |

## 4. 读数与边界

- 注解改动：**0**；`git diff --stat data/annotations/structs/CCBStage.json` 为空。
- check：`0 new errors + 17 frozen(advisory), 44 warnings — PASS`（07:00 复跑）。
- binary_size：672040 未变。
- 未改 `pipeline/gen/**`，未 waive/plan skip。
- 责任层：生成器 12、注解/类型 3（写域外）、Hex-Rays 2。
- 结论：本卡在当前写域内只能交复核表；`17→≤10` 需生成器线处理 12 条，注解线扩写域最多再消 2 条。
