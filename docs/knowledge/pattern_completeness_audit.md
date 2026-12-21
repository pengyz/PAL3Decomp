---
name: struct-completeness-audit
description: 结构完整度（声明洞/填充占位）与语义完整度（字段非语义名）的统一审计口径、规则与审计例外、advisory 工作流。
type: pattern
created: 2026-12-20
sources: [session 2026-12-20 struct completeness worktree]
---

结构完整度与字段语义完整度统一由 `tools/completeness_audit.py`（`python3 pipeline/cli.py completeness`）核算。**advisory，只警告不做门禁**：它会打印指标/回归/例外提醒，但不会让 `check` 或 `loop` 因可读性/完整度指标失败；不得替代 S2/L1/字节匹配。旧 `check_annotations` 中的成员 R6、N27/N28 成员告警与 N23[STRUCT-HOLE] 段已停止重复输出（方法 N12/N26/N27/N28 不在此变更范围）。

## 两个口径（不重复计）

### 结构完整度 `structure`

- 单一实现复用 `tools/census_struct_holes.py` 的 VC6 `type_size/type_align/_type_table/_member_list/_overlay_twins`；不再把 `measure_gap_decls` 的生成头 `_gap_`/`_tail_` 统计并进来（那是 codegen 合成填充，和声明洞同源）。
- 覆盖 = 顶层成员区间 ∪ 可解析基类子对象区间；`vtables` 在册 class 的 `[0,4)` vptr 槽豁免；`_gap_/_tail_/_pad_` 计入覆盖，但另报 `explicit_filler_bytes/entries`。
- 自然对齐 pad 不算洞；`hole_bytes` 只计超出自然 pad 的缺口。小洞（<4B）、无成员类（`no_members`）、未知 size、未知类型成员（offset 闭合兜底）均保留计数，不静默丢弃。
- overlay 孪生类（union 变体引用类）单列 `overlay_twin_bytes/overlay_classes`，不混入目标面。
- 基线保存总声明数与文件摘要，避免通过删类/改名把手写填充搬走。

### 语义完整度 `semantic`

- 单位 = **声明单元** `(class, path, offset, name)`；顶层 `known_members/0xNN` 与 inline 成员（`.../type.struct[i]` 等）都计入，**不按名字去重、不展开 bases**。
- 结构填充名 `_gap_*`/`_tail_*`/`_pad_*` 记 `filler_declarations`，不进内容成员分母。
- 规则配置：`data/naming/non_semantic_rules.json`（每条规则固定 `category`，作用于名字）。
- 命中唯一规则 ⇒ 非语义；命中多条 ⇒ `ambiguous`（**仍算非语义，且不得被例外豁免**）。
- `missing_name` 单列；`excepted` 是唯一规则命中且有审计例外；`excepted` 属语义侧已审核结果。baseline 同时保留 `content_total`/`non_semantic` 与 `ambiguous`，防止改规则/改名绕过。

## 规则与审计例外

例外文件：`data/naming/semantic_name_exceptions.json`。每条必须**精确单条**，禁止通配：

```json
{
  "schema_version": 1,
  "exceptions": [{
    "rule": "address_suffix",
    "class": "SomeClass",
    "path": "known_members/0x123",
    "offset": "0x123",
    "member": "ExistingName",
    "reason": "为什么这个名字是语义名（不能只写历史）",
    "evidence": "name_note / decomp / 调用点 / commit / ev id",
    "reviewed_by": "reviewer",
    "reviewed_at": "2026-12-20",
    "decl_sha256": "64位小写hex"
  }]
}
```

- 例外绑定 `(class, path, offset, member, type, decl_sha256)`；改名/改偏移/改类型后旧例外自动 stale，不继承、不传播。
- 必须 `matched_rules == {rule}` 唯一匹配才可豁免；`ambiguous`、规则不匹配、offset/name/hash 不一致、缺审字段都不会生效。
- 通配/正则/重复键、未来日期、错误日期格式或坏 JSON 是工具/配置错误（exit 2）；stale/不匹配只 WARN。
- 写/改例外后，pre-commit 会调用 `completeness --review-commit` 打印新增/修改条目的 `reason/evidence/reviewed_by/reviewed_at`，**失败也不阻断**；但提醒不等于强认证，审核纪律由 reviewer 负责。
- 旧伪语义台账 `data/annotations/archive/pseudo_semantic_names_20261118.json` 不再是运行时豁免源（旧 R6 保护已停用）；已用 `--migrate-legacy-ledger` 将 82 条唯一命中精确迁移到新例外文件，其余不自动豁免；新豁免必须按新 schema 逐条给出审计字段。

## CLI / 基线

```bash
python3 pipeline/cli.py completeness --check                  # 只 WARN，exit 0；缺基线也 WARN
python3 pipeline/cli.py completeness --update-baseline        # 显式更新；指标上升需 --accept-regression
python3 pipeline/cli.py completeness --review-commit          # pre-commit 例外提醒，始终 exit 0
python3 pipeline/cli.py completeness --json-out report.json   # 报告（含全类结构明细入口）
```

- `--check` 永不写基线；缺 baseline 只报 WARN 并 exit 0。
- `--update-baseline` 原子写；旧基线存在且任一结构/语义指标上升、未带 `--accept-regression` 时拒绝（exit 2）。scope 变化（文件摘要/rules/exceptions sha 变化）在 check 时 WARN。
- `pipeline/cli.py check` 已接 advisory 调用：**不影响 check 的退出码**；若本工具自身报错，只打印 WARN，不把自身错误伪装成“指标失败”。
- 基线只在权威 main `loop` 之后、人工确认后更新；分支 loop 产物/日志不提交。

## 初始基线（2026-12-20，worktree 合并前）

- structure: classes 889 / target 882 / hole 114,539B / 837 seg / explicit filler 59,520B / 101 entries / unresolved 49 / no_members 17 / size_unknown 0 / overlay 919,151B / 7 classes。
- semantic: declarations 9,453 / content 9,344 / semantic 8,498 / non_semantic 845 / excepted 82 / ambiguous 266 / missing_name 1 / filler 109。
- 旧伪语义台账迁移：账本条目 235 条精确匹配当前声明，其中 82 条命中唯一规则并生成审计例外；153 条未命中新规则（无需例外）；88 条失效。迁移命令 `completeness --migrate-legacy-ledger` 只追加精确命中、不覆盖手工例外。
- 这些数字是审计起点；后续改名/补字段/登记审计例外应使其改善，但指标不是语义正确性的证明。

## 权威 loop 后 struct source digest 刷新（2026-12-21）

主库权威 loop（`b26f68c9c`，S2 249/249、errors 0、L1 644）之后，`completeness --check` 仍 PASS，但打印 WARN `struct source files changed since baseline`。逐文件对比 2026-12-20 初始基线（`92877d077`）与当前 `data/annotations/structs/*.json` 后，确认是 **12 个结构注解文件的合法方法级变化**，结构/语义指标完全不变：

- 2026-12-20 基线 `files_digest` `b18e956e55575ed99ec85039231a81af227daf1445cb740ace1429118f64c01d` → 当前 `0b51af69364a0ff335bd985f0b9350542b25d090f3a6614c26ed263b3c137023`；`rules_sha256`、`exceptions_sha256` 未变；结构 JSON 文件数仍为 889（无新增/删除）。
- 删除的旧方法条目：`3e0e8de78`（PMF callback 迁移）删除 `CCBStage` 的 `ClearRoleState`(0x5220e0)、`RenderTarget` 的 `Init`(0x486ce0)、`exception` 的构造器(0x408930)；`d13acda9e`（ev_0468）删除 5 个 NOP-padding phantom：`EquipUI::ControlDealBTWnd`(0x5137ef)、`RoleCamera::SetPitch`(0x4518fe)、`UIProgressBar::SetRadiusWidth`(0x4c6831)、`UIWnd::SetRect_589c`(0x4d589c)、`scAsmDecoder::GetGlobalUserVar`(0x4a1a7c)。
- 新增方法条目：`18feb051c`（ev_0465）添加 `MainPropUI::FormatStatusCaption`(0x493e40)、`RoleSystem::LoadSceneData`(0x4221d0)、`UIQuadManager::Destroy`(0x5415c0)。
- 修改方法签名：`6c22a7360`（ev_0469）把 `Scene::UIUpdate`(0x420150) 从返回 `double`、双 `double` 参数改为返回 `void`、单 `double dFrameDelta` 参数。
- 指标复核（与初始基线相同）：structure `classes 889 / target 882 / hole 114539B / 837 seg / filler 59520B / 101 entries / unresolved 49 / no_members 17 / size_unknown 0 / overlay 919151B / 7 classes`；semantic `decl 9453 / content 9344 / semantic 8498 / non_semantic 845 / excepted 82 / ambiguous 266 / missing_name 1 / filler 109`。这些变化只增删/修改 `methods` 条目，不改 `known_members`、偏移或类型，因此不改变结构洞或字段名统计。
- 按规则显式运行 `completeness --update-baseline` 刷新 source digest（无指标上升，无需 `--accept-regression`；提交 `b784db655`）。刷新后 `completeness --check` exit 0 且不再 WARN。此处仅刷新 advisory 基线，未修改生成源码或 annotation 语义。

## 权威 loop 后 struct source digest 刷新（2026-12-21，L1 646）

主库权威 loop 在 `8122d2d1a`（`de92be11d` this-alias 重赋值修正合并后；S2 249/249、errors 0、L1 646、link buckets 0；ev_0487，`/home/peng/workspace/main_loop_after_this_alias.log`）之后，`completeness --check` 仍 PASS，但打印 WARN `struct source files changed since baseline`。逐文件核对 `data/annotations/structs/*.json` 与提交 `a038b27bb..HEAD` 后，确认只有 `RoleSystem.json` 一个结构注解文件发生变化：`25ee4580c` 将 `RoleSystem` 的局部变量注解 `pTargetPos` 从 `struct gbVec3D` 改为 `float`（配合退役 597 STRUCT0 的 `*(float *)&pTargetPos` 误改写；生成侧为 `float pTargetPos; pTargetPos = 0.0f; pTargetPos = v7;`）。结构/语义指标完全不变：

- structure（前后相同）：classes 889 / target 882 / hole 114539B / 837 seg / explicit filler 59520B / 101 entries / unresolved 49 / no_members 17 / size_unknown 0 / overlay 919151B / 7 classes。
- semantic（前后相同）：decl 9453 / content 9344 / semantic 8498 / non_semantic 845 / excepted 82 / ambiguous 266 / missing_name 1 / filler 109。
- struct JSON 文件数仍为 889（无新增/删除）；`rules_sha256` `360b8abdcd12a3363143cd4a890aa5a88464142d42e03235c28af733de1e42fb`、`exceptions_sha256` `74ba62aa0026f9ce5ebc8de5a55a6a0cd0f5a9faea2ed7ae0c16ae1c5bf7576e` 均未变。
- `files_digest` `0b51af69364a0ff335bd985f0b9350542b25d090f3a6614c26ed263b3c137023` → `2f2f870bab0a8df642e422ac64be70799481f4cb447a53490a770a9b7d6e931e`。按规则显式运行 `completeness --update-baseline` 刷新 source digest（无结构/语义指标上升，无需 `--accept-regression`）；刷新后 `completeness --check` EXIT=0 且不再 WARN。此处仅刷新 advisory 基线，未修改生成源码或 annotation 语义。

命令：`/home/peng/.pyenv/versions/3.10.14/bin/python pipeline/cli.py completeness --check`（更新前 WARN，更新后无 WARN）、`... completeness --update-baseline`；测试 `... -m pytest -q tests/test_readability_audit.py tests/test_completeness_audit.py`（25 passed）。

## 局限

- 规则是名字形状启发式，非语义证明；地址后缀/通用词可能误报，需人审或精确例外。
- 例外只描述声明身份，不证明字段真实含义；`reviewed_by` 是过程字段，不是密码学认证。
- 结构洞只读注解布局，不替代 IDA 布局/编译裁判；`type_align`/`type_size` 对未知类型的兜底会产生 `unresolved_type_members`，必须与 S2/L1 联合看。
- 不接入 `loop` 硬阻断；不替代 `docs/knowledge/pattern_readability_audit.md`（生成源码层）和 `tools/audit_member_semantics.py`（逐类三形态证据审计）。
