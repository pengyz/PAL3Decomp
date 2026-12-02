# 注解字段清单与 schema 覆盖审查（2026-12-02）

> 只读盘点：依据 `data/annotations/` 盘上文件 + `pipeline/` 消费点实读；未改注解、未跑管线。
> 目的：给「字段含义 / 退役候选 / 校验缺口」一张可复核的表，供 #290 验收与后续退役工程引用。

## 0. 口径与复现

```bash
ls data/annotations/*.json | sed 's|.*/||' | wc -l      # 23
ls data/annotations/structs/*.json | wc -l              # 887
# 字段计数（structs 顶层键）
python3 - <<'PY'
import json,glob,collections
c=collections.Counter()
for f in glob.glob('data/annotations/structs/*.json'): c.update(json.load(open(f)).keys())
print(c.most_common())
PY
```

统计时点：2026-12-02 14:0x（工作树）；`structs/*.json` **887** 份；`data/annotations/*.json` 顶层 **23** 份（含 `annotation_schema.json`/`manifest.json` 元数据）。

## 1. 注解字段全集

### 1.1 structs/*.json（887 份）

顶层键（出现次数）：
| `name` | 887 |
| `binary_size` | 887 |
| `known_members` | 887 |
| `methods` | 500 |
| `bases` | 193 |
| `base_size` | 184 |
| `members_note` | 143 |
| `vtables` | 130 |
| `name_source_note` | 101 |
| `note` | 98 |
| `pdb_size` | 64 |
| `known_methods` | 29 |
| `source` | 26 |
| `bases_note` | 23 |
| `size_evidence` | 16 |
| `_phantom_tables_removed` | 16 |
| `_size_note` | 15 |
| `bases_source` | 14 |
| `_purge_reverted` | 14 |
| `binary_size_source` | 12 |
| `table_adjudication_pending` | 11 |
| `nested_types` | 10 |
| `_origin` | 10 |
| `_doc` | 6 |
| `_attribution_migrations` | 6 |
成员 `known_members[*]`（成员级；`known_members` 有 list 与 dict 两种形态，dict 时 `offset→member`）：
| `name` | 8892 |
| `type` | 8892 |
| `evidence_level` | 8757 |
| `source` | 8337 |
| `offset` | 440 |
| `access_spectrum` | 426 |
| `note` | 256 |
| `interim` | 118 |
| `audit` | 108 |
| `name_note` | 85 |
| `belongs_to` | 69 |
| `span_bytes` | 66 |
| `comment` | 31 |
| `boundary_note` | 21 |
| `interim_note` | 20 |
| `size` | 15 |
| `repro_pointer` | 6 |
| `_rename_evidence` | 6 |
| `superseded` | 4 |
| `_evidence` | 2 |
| `union` | 1 |
| `name_old` | 1 |
`methods[<addr>]` 条目级：
| `name` | 3559 |
| `sig_model` | 3558 |
| `evidence_level` | 3439 |
| `sig_note` | 1873 |
| `source` | 1158 |
| `name_note` | 657 |
| `flags` | 643 |
| `flags_evidence` | 518 |
| `ordinal` | 248 |
| `override_of` | 228 |
| `name_source` | 221 |
| `_misattrib_evidence` | 205 |
| `adjudication` | 88 |
| `reason` | 67 |
| `role` | 63 |
| `product_of` | 52 |
| `type` | 43 |
| `lvars` | 29 |
| `lvars_source` | 28 |
| `evidence` | 16 |
| `owner` | 15 |
| `note` | 14 |
| `name_evidence` | 13 |
| `class` | 12 |
| `signature_note` | 12 |
| `restore_note` | 11 |
| `local_vars` | 8 |
| `_migrated_from` | 7 |
| `_evidence` | 7 |
| `alt_signature` | 5 |
| `lvars_evidence` | 3 |
| `attribution_evidence` | 3 |
| `confidence` | 3 |
| `naming_note` | 1 |
| `non_virtual` | 1 |
| `lvars_note` | 1 |
| `sig_inferred` | 1 |
| `adjudication_note` | 1 |
| `_attribution_evidence` | 1 |
| `alt_source` | 1 |
`vtables[*]` 与 `vtables[*].slots[*]`：
| `addr` | 136 |
| `slots` | 136 |
| `base` | 118 |
| `source` | 71 |
| `evidence_level` | 23 |
| `note` | 15 |
| `base_note` | 1 |
| `external` | 1 |

| `addr` | 929 |
| `name` | 724 |
| `name_note` | 74 |
| `flags` | 15 |
| `source` | 8 |
| `semantic_name` | 3 |
| `product_of` | 1 |
### 1.2 functions.json / globals.json

`functions.json`（243 条；下列字段出现次数合计 510 次）：
| `name` | 243 |
| `sig_model` | 239 |
| `source` | 235 |
| `source_note` | 56 |
| `name_note` | 46 |
| `name_source` | 32 |
| `evidence_level` | 31 |
| `free_helper_confirmed` | 8 |
| `object_addr` | 6 |
| `source_owner` | 6 |
| `regen_path` | 6 |
| `face3_rule` | 5 |
| `alt_signature` | 4 |
| `evidence_note` | 2 |
| `flags` | 1 |
| `sig_note` | 1 |
| `_misattrib_evidence` | 1 |
`globals.json`（2435 条）：
| `type` | 2435 |
| `source` | 2432 |
| `name` | 2429 |
| `category` | 2381 |
| `reason` | 156 |
| `address` | 47 |
| `evidence_level` | 27 |
| `comment` | 18 |
| `name_note` | 17 |
| `orig_type` | 16 |
| `note` | 11 |
| `overlaps_with` | 11 |
| `name_source` | 10 |
| `binary_size` | 7 |
| `deleted` | 7 |
| `audit` | 5 |
| `decomp_name` | 1 |
| `naming_note` | 1 |
| `rename_deferred` | 1 |
| `name_old` | 1 |
| `type_old` | 1 |
| `overlap_evidence` | 1 |
| `rename_reason` | 1 |
| `skip_reason` | 1 |
### 1.3 decompile_plan（三份真源，2135 行）

entity_decisions 1051 + external_exclusions 963 + class_exclusions 121 = 2135 行（2014 只是 entity+external）。实体/类/符号行级键：`decision/reason/basis/rule_fired/va/name/evidence_level/provenance`；实体侧另带 `skip_payload/skip_reason/kind`（迁移中）。

### 1.4 其余顶层文件

| 文件 | 用途 | 关键键 |
|---|---|---|
| `annotation_schema.json` | 格式白名单/退役字段定义（N16 读） | structs_class/functions_json/methods_entry/banned |
| `manifest.json` | 文件清单/计数 | version/stats/struct_files |
| `enums.json` | 枚举值→整数 | values/source/scope |
| `literal_pool.json` | 字面量池 | type/ida_name/_value_preview/_auto/_binary_evidence |
| `type_aliases.json`/`type_leak_allowlist.json`/`sig3_allowlist.json`/`mrect_allowlist.json`/`fcg_tail_allowlist.json`/`ac_family_cast_allowlist.json` | 别名与四类站点放行清单 | base/evidence；file/line/current/target |
| `field_overrides.json`/`_incomplete_udt_overrides.json`/`sdk_types.json`/`detached_nested_types.json`/`template_bases.json`/`templates.json`/`thunk_registry.json`/`system_lib_statics.json`/`fold_carrier_aliases.json`/`domain_exclude.json`/`sce_opcodes.json` | 布局/模板/thunk/系统库/领域排除等专用表 | 各表文件头 `_doc/_schema` |

## 2. 逐字段：含义 / 消费者 / 唯一真源 / 退役建议

| 字段 | 含义 | 消费者（文件:行） | 唯一真源 | 建议 |
|---|---|---|---|---|
| `structs.name` | 类名 | `annotation_view.py`、`emit_headers.py`、`check_annotations.py:1245` | 是 | 保留 |
| `structs.binary_size` | 类字节数 | `emit_headers.py:1996/2805`、`apply_annotations.py:490`、`check_annotations.py:820` | 是（`pdb_size` 旧备用） | 保留；`pdb_size` 收敛后退役 |
| `structs.known_members` | 成员 | `annotation_view.py`、`emit_headers.py`、`check_annotations.py:161` | 是 | 保留 |
| `members[*].access_spectrum` | 访问频谱 | 无代码消费（grep 0） | 否 | 可迁 note/审计文档；本卡不动 |
| `members[*].interim` | 过渡态标记 | `emit_headers.py:3998`（只与 `_tail_` 前缀联动） | 否 | 候选退役 |
| `methods[addr].sig_model` | 签名唯一真源 | `emit_headers.py`、`stage4_substitution.py`、`check_annotations.py` N16/N19/N23 | 是 | 保留 |
| `methods[addr].signature`/`.sig` | **退役**旧签名 | `check_annotations.py:1127`（WARN 计数） | 否 | **退役**（清零转硬错） |
| `methods[addr].declaration_only` | **退役**仅声明 | `check_annotations.py:1266`（8 条白名单） | 否 | **退役**（→product_of/role，#255/#289） |
| `methods[addr].product_of` | 产物对伴生关系 | `tools/sot/generate.py:215`；N22 门 | 是（新） | 保留（与 role 同批落地） |
| `methods[addr].role` | 产物角色 | `pipeline/gen/dtor_intent.py`、`emit_cpp.py`、`check_annotations.py` N22 | 是（新） | 保留 |
| `methods[addr].flags` | dtor/ctor/override/static/deleting/noinline | `emit_headers.py`、`transform.py`、N16/N18/N23 | 是 | 保留 |
| `methods[addr].flags_evidence` | flags 证据指针 | 无代码消费（grep 0） | 否 | 建议 WARN「flags 无证据」 |
| `methods[addr].ordinal`/`.override_of` | 槽序/覆盖 | `emit_headers.py`、`check_annotations.py:1270` | 是 | 保留 |
| `methods[addr].lvars` | 局部变量表 | emit 侧 lvars 消费 | 是（lvars.json 已退役并入） | 保留 |
| `vtables[*].addr/base/slots` | vtable 地址/基/槽 | `emit_headers.py`、`check_annotations.py:1455` | 是 | 保留 |
| `vtables[*].slots[*].name/flags` | 槽名/槽级身份 | `emit_headers.py` 槽扫描 | 是 | 保留（`slots[].product_of` 仅 1 条，待统一） |
| `globals.type/source/name/category` | 全局类型与来源 | `apply_annotations.py`、`check_annotations.py:491` | 是 | 保留 |
| `globals.reason`(157) | 忽略/存疑原因 | `check_annotations.py` POOL-GLOBAL 等 | 是 | 保留 |
| `functions.type/sig_model` | 自由函数签名 | `emit_headers.py`、`apply_annotations.py` | 是 | 保留 |
| `functions.source/source_note/name_note` | 来源/命名证据 | 只读审计 | 否 | 保留（审计需要） |
| `plan.decision/reason/basis/provenance` | 反编译空间唯一真源 | `data.py:PlanStore`、`annotation_view.py`、`export_full.py` | 是 | 保留 |
| `plan.skip_payload` | 旧 skip 行载荷 | `annotation_view.py:196`、`export_full.py:452` | 否（上游快照） | **迁移中退役**（#288 已删2行） |
| `plan.skip_reason` | 旧 skip 原因 | 同上 | 否 | **迁移中退役** |

## 3. JSON schema / 校验覆盖矩阵

校验源：`data/annotations/annotation_schema.json`（N16）+ `pipeline/check_annotations.py`（N10–N24）+ `annotation_view.py` 读点断言。

| 字段 | 级别 | 校验位置 / 规则 |
|---|---|---|
| `structs.name` | 强 | N16 文件名一致 `:1245` |
| `structs.binary_size` | 浅 | schema required；无「>0 且与成员闭合」硬校验 |
| `known_members[*].offset` | 强（键形） | N10/N10b `:1904`；越界另由 `check_member_extent` 工具旁路 |
| `known_members[*].type` | 浅 | `_check_type_object :207` 仅可解析，不校语义 |
| `members[*].access_spectrum` | 无 | 无 schema、无消费 |
| `members[*].interim` | 无 | 无 schema、无独立校验 |
| `methods[addr]` 键 | 强 | N10/N10b `:1904` |
| `methods[*].name` | 强 | N12 `:1917`、N18 `:1272` |
| `methods[*].sig_model` | 强 | N16 required `:1314`、N19、N23 |
| `methods[*].signature/sig` | 强（禁） | N16 退役扫描 WARN `:1127` |
| `methods[*].declaration_only` | 强（禁新增） | `:1266`（8条过渡白名单，#254） |
| `methods[*].product_of/role` | 浅 | N22 `:2483` 查对偶链；不校 product_of 目标存在性 |
| `methods[*].flags` | 强 | 词表 `:1260` + N18/N23 |
| `methods[*].flags_evidence` | 无 | 无 schema、无校验 |
| `vtables[*]` | 浅 | `:1455` 仅槽地址可解析 |
| `slots[*].name` | 浅 | N12 只扫 methods，slots 未覆盖（缺口） |
| `globals[*].type/name` | 浅 | `:491` 只做尺寸推导 |
| `functions[*].name` | 强 | N16 禁 `::` `:1378` |
| `plan.decision` | 浅 | `export_full.py:452` 单判据；`reason/basis` 无枚举校验 |
| `plan.skip_reason` | 无 | 迁移期字段 |
| `enums/literal_pool/…` | 无/自定义 | 各文件 `_schema`，无统一门禁 |

**当前无校验字段（建议补）**：`members[*].access_spectrum`、`members[*].interim`、`methods[*].flags_evidence`、`slots[*].name`(N12 未覆盖)、`plan.reason/basis`、`plan.skip_reason`。最小规则：
1. flags 含身份值但 `flags_evidence` 缺失 → WARN（新增区硬错）。
2. `vtables[*].slots[*].name` 纳入 N12 扫描。
3. `plan.decision∈{decompile,exclude}`、`reason` 非空；`skip_reason` 只许随 `skip_payload` 出现。

## 4. 退役不再新增：可机检规则表

| 规则 | 检测方式 | 现有实现 |
|---|---|---|
| 退役字段硬禁（structs 顶层/methods） | 递归 JSON 键 → `_RETIRED_HARD` ERROR | `check_annotations.py:1229/1255` |
| 退役字段遗留（迁移期） | 计数 WARN `declaration_only/signature/sig` | `:1358` |
| `declaration_only` 新增即硬错 | 出现即 ERROR（8条白名单） | `:1266` |
| `signature/sig` 退役警告 | 全层计数 WARN（清零转硬错） | `:1127` |
| `type:"skip"/"exclude"` 旧形态 | N16 扫描；实体空间以 plan 为真源 | `:1236`、`export_full.py:452` |
| lvars.json 独立文件禁止 | 文件存在即报 | `annotation_schema.json` `_doc` |
| 非语义名 `_todo_/sub_/slot_N` | 正则 + 基线 ratchet | `:1917`（N12） |
| 地址键非 `0x%08x` | 键格式校验 | `:1904/1908/1914` |
| 一地址多类认领 | 全局唯一映射 | `:1084/1119`（N17） |
| dtor 名形/删除式配对 | N18/N22 | `:1272`、`:2483` |
| flags 词表外值 | 白名单 | `:1260` |
| static+thiscall 矛盾 | 组合禁准入 | `:1305`（N23） |
| 裸 void 参数 | 参数扫描 | `:1319`（N19） |

**本卡不动注解**：本卡未写入任何 `data/annotations/` 文件；现场 `git status data/annotations` 的 30 项 M 全部属已验收未提交的 #288（latest mtime 2026-12-02 13:26:57，早于本卡 claim 13:37），不在本卡写域。退役项的实际删除由各自迁移卡执行。
