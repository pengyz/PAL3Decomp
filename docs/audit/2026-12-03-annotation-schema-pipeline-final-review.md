# 注解 / schema / 管线特化 总审报告（给 Human）

> 综合 `2026-12-02-annotation-field-inventory.md`（#290）、`2026-12-02-pipeline-specificity-and-mapping.md`（#291）、
> `2026-12-02-pipeline-genericization-d1-d5-d7.md`（#292/#293 落地）与 12-01～12-03 的管线改动，按「现状—退役—缺口—映射」给一页结论。
> 数据时点：2026-12-03 13:10，HEAD `cfd45927f`。

## 1. 注解到底有哪些字段

**结构体（`data/annotations/structs/<Cls>.json`，887 份）**

| 层 | 字段 | 含义 | 消费者 |
|---|---|---|---|
| 类级必需 | `name` / `binary_size` / `known_members` | 类名、真尺寸（字节）、成员表 | `check_annotations`、`emit_headers` |
| 类级常用 | `bases`(+`base_size`) / `methods` / `vtables` | 基类（可带 `offset`）、方法表（`sig_model`）、静态 vtable 槽 | 类型链、调用发射、vtable 定界 |
| 类级元数据 | `members_note` / `note` / `name_source_note` / `size_evidence` / `pdb_size` … | 人读证据与出处，**不参与生成** | 审计、复核 |
| 成员级 | `name` / `type` / `offset` / `source` / `evidence_level` / `access_spectrum` / `note` | 名字、类型（支持 inline union/struct）、偏移、证据指针、A/B/C 级、访问位面 | 生成、审计 |
| 方法级 | `sig_model{return,cc,params[],varargs}` / `role` / `product_of` / `flags` / `declaration_only`(已退役) | 签名结构化标注、dtor 产物对、特殊角色 | 声明/定义发射、N22/N16 检查 |

**全局/自由函数（`data/annotations/globals.json` / `functions.json`）**
`{name,type,size?,source,evidence_level,sig_model?}` 与 `methods` 同构；`functions.json` 是**扁平 dict（键=8 位 VA）**，没有 `functions` 包装层。

**排除与决策（`data/annotations/decompile_plan/`）**
`class_exclusions.json`(121) / `external_exclusions.json`(963) / `entity_decisions.json`(1051)：函数级「导出/跳过」的唯一真值，`pipeline/ida/export_full.py` 只从这里构建 `skip_addrs`。

## 2. 该退役的字段（现状）

| 字段 | 现状 | 判定 |
|---|---|---|
| `signature` | 41（迁移中，N16 报 0 new） | 已有 `sig_model` 平替，**继续迁完** |
| `sig` | 0 | 已清空，N16 禁写 |
| `declaration_only` | 0 | 12-01 迁到 `decompile_plan` 的 `migrated_declaration_only`；N16 直接扫 |
| `type: skip/exclude`（structs 方法条目） | 遗留少量 | 迁 `entity_decisions` 的 `decision` |
| `skip_functions.json` | **1909 条仍在** | 计划退役（#212 第 3 步未执行），消费点 7 处 |
| 地址后缀名（`m_nState_4968`） | 466 条 | 命名铁律禁新增；存量走改名战役（#318/#326/#343/#348 已清 98 条） |
| `_todo_` / `slot_N` / `sub_XXXXXX` | 0 / 0 / N/A | 已禁 |

## 3. JSON schema 的真实状态

- **仓库没有正式 JSON Schema**：`data/annotations/annotation_schema.json` 只是字段名清单（不是约束），`apply_annotations` 也不做 schema 校验。
- 真实约束分散在 `pipeline/check_annotations.py`：`N16`（退役字段）、`N20`（dtor 对偶）、`C7`（自有槽无 methods）、`C9`（vtable 槽全空）、`C10`（成员落基类子对象区）、`N22`（carrier 槽位）、`FROZEN`（双注）。
- **未知键静默忽略** ⇒ 拼错字段名不会报错，只在生成阶段无声丢信息。这是当前最大的结构性缺口。
- 建议（未做）：给 `structs/*.json` 与 `function_identity` 形状写 `jsonschema` 定义 + `check` 里 `additionalProperties=false` 试运行（灰度，只警告）。

## 4. 管线的特异性处理（11 处 → 现状）

原审计 11 处：**已删 4**（`PAL3_EMIT_TRACE`、`_BO_PREFIX` 表、`base_names` 写死、`_NEWTEXTURE_RE`/`_SETLIB_RE` 迁通用引擎）、**已迁数据 3**（`hardcode_policies.json` 的 `call_arg_casts`/`ptr_disguise_stride4` 证据表/冻结表）、**保留 4**（`::ShowWindow` 规则、`type_aliases`、`declared_char_ptr_arg`、`pmf_address_to_int_param`）。

判定规则（#306 已确认）：**只有「存在合法的 C++ 表达、但语义在 Hex-Rays 输出里丢失」才配特化**；能靠注解表达的必须落注解；能靠 VC6 头/声明面推断的不得写死名字表。

## 5. 「二进制机制 → 注解 → 源码」七类映射（可直接复用）

| 二进制可观测 | 注解字段 | 发射形态 |
|---|---|---|
| vtable 数组（`0x56xxxx`） | `vtables[].slots[]` | `virtual` 成员 + 槽序 |
| 删除式/完全形 dtor 对（`??_G`/`??1`） | `role` + `product_of` | 一个 `~Cls()`，产物对折叠 |
| adjustor thunk（`sub [esp+4],N; jmp`） | `role=adjustor_thunk` + `product_of` | 基类 dtor/virtual 调用 |
| 编译期模板实例 | `template_bases` + `sig_model` | 模板基类 + 显式实例化 |
| CRT 边界（`__imp_`/`sub_` 未命名） | `external_exclusions`/`functions.json` | `extern` 声明或直接调用 |
| 名字修饰（`?m@Cls@@2HA`） | `name` + `flags` | 成员定义/静态成员 |
| 对象尺寸/填充 | `binary_size` + 成员 `offset`/`type` | 布局 + 合成 `_gap_` 填充 |

## 6. 现状（12-03 13:10）

- `census`：`229 单元 / ok 182 / fail 47 / sum 427`。
- `match`：`L1 254`（`population 1577/1721`，重定位站点 `mismatch 0`）。
- `check`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`；`[Holes]` 已进 check（872 类 / 2,179,845B 未覆盖 / 尾 247B / 内部 1,331 条）。
- `link_probe`：`duplicates 0 / unresolved 1004`（`[Holes]` 与链接层均未 gates 化，属仪表盘）。

## 7. 我建议的下一步（按收益排序）

1. `skip_functions.json` 退役收尾（#212 第 3 步）：1909 条搬进 `decompile_plan`，7 个消费点归零——它是最后一处「双份真值」。
2. schema 灰度：`structs/*.json` 未知键报错（先 warning），能拦住一类静默丢字段。
3. `[Holes]` 的 blob/arena 分类固化进基线（`tagCpkAudioOvl`/`CCBStage`/`ParticleEffect` 三个占 1.95MB），避免每轮被当缺陷追。
4. 可读性指标与 L1 同一快照发布，按「每千行密度」而非绝对值比较。
