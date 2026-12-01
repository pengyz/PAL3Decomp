# 命名候选器全库批跑：top-10 占位类候选与 PDB 三态对账（#108）

- 日期：2026-11-30
- 作者：承宇（mem_architect）
- 任务：#108 `tsk_01M8K7WJRGWPEJDEGPQ9NN`
- 口径：只读。本卡不写任何 annotation，不跑 apply / export / codegen / probe / match。
- 产物：
  - [`data/status/naming_batch_20261130.json`](../../data/status/naming_batch_20261130.json)（928 类全量统计 + top 列表 + 59 个占位类的成员级候选行）
  - [`tools/naming/suggest.py`](../../tools/naming/suggest.py)（新增 `--top N` / `--out` 批量入口与三态对账）

## 0. 摘要（给验收人先读这 6 行）

1. 全库 **928 类、0 error**；占位类 **59**、占位成员 **617**、占位字节 **98,914B**。
2. 严格 B 级候选（同名 + 同偏移 + 类型一致 + 宽度一致）**全库 0 条**；这 10 条「同偏移有 PDB 名」的线索**全部类型不符**，即 PDB 不能直接给出任何一条可定名结论。
3. 与 #106 终局对账的逐类三态矛盾 **0 类**（重算口径与 #106 完全对齐，见 §5）。
4. `not_in_pdb` 工具口径 271 类，`#106` 口径 227 类，差 44 类是「PDB 有类记录但没有实例成员」——两种口径都保留在 JSON（`tool_in_pdb` / `not_in_pdb_106`），不合并、不取平均。
5. 主排名公式（可定名 B 数 ÷ 占位字节）因分子恒 0 无法排序，已声明退化并改用同族次级指标 `placeholder_leads ÷ 占位字节`（不改变 B 判定）。
6. 下一批建议先做 **PalScriptIdleObj、ARC_RoleAtt、MainPropUI** 三个小类：各自 1–2 条同偏移线索、占位字节 4–816B，是「最省力地把能核的先核掉」的选择；但这 3 条线索也全部类型不符，能产出的是**排除证据**而不是定名。

## 1. 占位命名的定义与规模（617 vs 627、54 vs 57 的差异）

工具使用的可复现正则（`PLACEHOLDER_RE`）：

```
^(m_unk_|m_nTodo_|m_todo_|m_nPlaceholder|_unk_|unk_)|_todo_
```

覆盖当前注解树 `data/annotations/structs/*.json` 的 `known_members` 名称，得到 **617 个占位成员 / 59 个类**。

- 任务卡 thread 里写的是 **627**；我按各命名族重新点数：`m_unk_` 292、`m_nTodo_` 237、`m_todo_` 1、`_todo_` 88、`_tail_` 94，核心并集（不含 `_tail_`）= **617**，若并入 `_tail_` 会到 711。**差的 10 个无法从当前注解树复现**（不是某一族漏数），本卡按 617 交付，并把差异写在这里，不硬凑 627。
- SaleUI 的占位成员：本工具数 **54**（正则命中）；#105 文档写 **57**，其口径是「64 个成员 − 7 个已有语义名」——分母不同，不是矛盾。本卡表格用 54，并在 §3 标注。

## 2. 全库汇总（`python3 tools/naming/suggest.py --top 10 --json` 实跑）

```
classes=928 errors=0 placeholder_classes=59 placeholders=617 placeholder_bytes=98914
B=0 missing=6225 not_in_pdb_tool=271 not_in_pdb_106=227 recon_mismatch=0
placeholder_leads_total=10  b_pending_non_placeholder_total=2871
```

- `missing=6225`：869 个非占位类里缺证成员 4136 + 59 个占位类 2089（占位行几乎全缺证），是「候选器要求的证据项没凑齐」，不是解析失败。
- `placeholder_leads=10`：占位成员中「PDB 同偏移存在候选名」的条数；这是全库唯一能往下核的 10 个点。
- `recon_mismatch=0`：#106 的 928 类三态与工具现算逐类一致（口径见 §5）。

## 3. top-10 占位类：候选数与 PDB 三态对账

按占位成员数取前 10（`top_by_placeholder`）。`#106 状态` 取自 `data/status/pdb_annotation_consistency_20261129.json`；`工具 in_pdb` 与 `#106 不覆盖` 的差异见脚注。

| # | 类 | 占位成员 | 占位字节 | B 级候选 | 缺证 | 同偏移线索(leads) | #106 状态 | 工具 in_pdb |
|---|---|---:|---:|---:|---:|---:|---|---|
| 1 | UIScenePanel | 56 | 10,507 | 0 | 100 | 0 | PDB不覆盖 | False |
| 2 | SaleUI | 54 | 51,004 | 0 | 61 | 1 | 不一致 | True |
| 3 | RoleStatePanel | 39 | 3,473 | 0 | 55 | 0 | PDB不覆盖 | False |
| 4 | LineupUI | 33 | 4,648 | 0 | 53 | 1 | 不一致 | True |
| 5 | PAL3 | 27 | 100 | 0 | 43 | 0 | 不一致 | False ※ |
| 6 | tagCombatTaskData | 26 | 104 | 0 | 69 | 0 | PDB不覆盖 | False |
| 7 | UITitle_JDHY | 21 | 977 | 0 | 43 | 0 | 不一致 | True |
| 8 | MainPropUI | 21 | 532 | 0 | 34 | 1 | 不一致 | True |
| 9 | PropUI | 21 | 84 | 0 | 73 | 0 | 不一致 | True |
| 10 | StateUI | 20 | 15,067 | 0 | 20 | 2 | 不一致 | True |

- 每类候选行数 = `members_total`，均 ≥ 占位成员数（JSON 里 `classes[].members` 保存了这些行，可直接逐行核）。
- ※ PAL3：PDB 里有同名类记录但没有实例成员（0 个 data_members），工具因此判 `in_pdb=False`；#106 按「类名在 PDB 记录里」判「不一致」。同一事实两种口径，未强行统一。
- 10 条 leads 的 PDB 候选全部与注解类型不符（详见 §4），因此 B=0；这不是工具没跑到，是数据本身没有「同名+同偏移+同类型」的占位成员。

## 4. 下一批该点哪 3 个类

**排序公式**：任务卡要求「可定名候选数 ÷ 占位字节」。全库可定名候选数（严格 B）为 0 ⇒ 主公式退化为全 0，无法排序。按同一族指标改用 `placeholder_leads ÷ 占位字节`（占位字节=占位成员注解宽度之和），并把三个数原样写出：

| 排名 | 类 | leads | 占位字节 | leads/100B | 现有 1–2 条线索 | 预计工作量 |
|---:|---|---:|---:|---:|---|---|
| 1 | PalScriptIdleObj | 1 | 4 | 25.0 | 0x8 `m_nTodo_008` int vs PDB `m_time` float（类型不符） | 0.25 人日：PAL3 反汇编确认该 4B 是时间还是计数 |
| 2 | ARC_RoleAtt | 2 | 816 | 0.245 | `_todo_006` char[66] vs char[512]；`_todo_224` char[304] vs char[30] | 0.5 人日：两处数组边界在 PAL3 侧取证 |
| 3 | MainPropUI | 1 | 532 | 0.188 | 0x64 `m_unk_0x64` unsigned char[260] vs int | 0.25 人日：确认该字段是 260B 缓冲还是 int |

说明：

- 选小类的理由不是「重要」，而是**每条线索的取证成本最低**（类字节小、accessor 少），符合任务卡「最省力」的提问。
- 这 3 个类同样**不能直接定名**：线索都是类型冲突，正确产出是「该成员不是 PDB 那个名字」的排除证据 + 一条新的二进制取证任务。
- 若按占位量优先（而非省力），前 3 是 UIScenePanel / SaleUI / RoleStatePanel，但它们 leads=0（UIScenePanel/RoleStatePanel）或线索类型不符且类很大（SaleUI 51KB），不满足「省力」。

## 5. 三态对账口径（与 #106 对齐，矛盾 0 的由来）

1. 状态权威：`cls -> state` 直接取 #106 `data/status/pdb_annotation_consistency_20261129.json` 的 `classes[]`（266 一致 / 435 不一致 / 227 PDB不覆盖）。
2. 工具现算 `tool_recon_status` 与 #106 同口径：
   - 成员按**名字**对齐（不是按偏移），先算 增字段/删字段/挪位/类型变；
   - 类型归一并采用 #106 的 `norm_type_106`（小写、去 const/struct/class/enum/volatile、`unsigned long`→`unsigned int`、`dword|uint|unsigned`→`unsigned int`）；
   - PDB 记录取「非 fwdref 的第一条」（#106 用 `setdefault`），同名重复的 9 个类也一致；
   - 静态成员不计入实例成员。
3. 结果：928 类逐类比较 `tool_recon_status == pdb_state_106`，**0 矛盾**（第一次实现按偏移对齐时曾有 169 类矛盾，已废弃；修正记录见工具注释与 git 历史）。
4. `not_in_pdb` 的 271 vs 227：271 是「工具找不到有实例成员的 PDB 记录」（含 44 个只有 fwdref/静态成员的类），227 是 #106 的「PDB 不覆盖」。本卡把 271 作为 `tool_in_pdb` 保留，把 227 作为 `not_in_pdb_106` 保留，排名与三态表用 227 口径。

## 6. 复现命令

```bash
python3 tools/naming/suggest.py --top 10 --json --out data/status/naming_batch_20261130.json   # 批量产 JSON + stdout 汇总
python3 tools/naming/suggest.py --top 10 --json > /tmp/nb.json && python3 - <<'PY'            # 计数自检
import json; d=json.load(open('/tmp/nb.json'))
print(d['meta']['annotation_classes_total'], d['meta']['placeholder_members_total'], d['meta']['recon_mismatch_count'])
PY
python3 tools/naming/suggest.py --class UIScenePanel                                           # 单类视图（与批量 members 逐行一致）
```

本卡实测：top-10 逐类 `--class --json` 与批量 `classes[].members` 的 JSON 序列化逐字节相同（diff_count=0）。

## 7. 边界与声明

- **候选不是命名结论**：A/B/缺证仍按 #104 流程逐条做二进制取证；本卡只回答「哪些类值得先看、每条线索差什么」。
- 本卡只读：`tools/naming/` 与两份数据/文档产物之外零改动；`git status --porcelain -- data/annotations pal3/src` 无 `M`（实测仅既有的未跟踪 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`，非本卡产生；见提交回执）。
- PDB 来自 PAL3A.exe，只作参考；任何落到 PAL3 注解的结论必须另出 PAL3 侧证据（与 #96 抬头纪律一致）。
- 占位字节是注解声明宽度的和（含类型不可比时按类型文本推算的近似值），不是二进制实测尺寸。

## 8. 回执（验收 checklist 逐项）

1. 928/928 覆盖、top-10 行数 ≥ 占位成员：见 §2、§3；filtered=59 占位类、total=928。
2. 单类 vs 批量逐行一致：diff_count=0（§6）。
3. 每 top-10 类 B/缺证/NOT_IN_PDB 三数：见 §3 表；#106 状态引用路径见 §3 首行，矛盾 0。
4. 「下一批 3 类」排序与依据：见 §4（公式、退化说明、每类线索与工作量）。
5. 写域外零改动 / 未跑管线：提交前执行 `git status --porcelain -- data/annotations pal3/src`（应无 `M`；仅既有未跟踪 archive）并回贴；本卡未运行 apply/export/codegen/probe/match。
