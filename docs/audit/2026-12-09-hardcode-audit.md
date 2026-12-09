# 全管线硬编码强审计（2026-12-09）

## 0. 结论

- 五类全量扫描（115 py、tokenize 去注释/文档串、排除 tests 与 _archive），去重 **607** 条：B 地址105/E 窗口217/A 符号名130/D ABI122/C 偏移尺寸33。
- 三桶（裁决后）：**必须179 / 应进配置347 / 应回注解58 / 待定23**；PE 段边界 39 条从「应回注解」改判「必须」。
- **5 条注解反证实验全部实跑**（4 条整树、1 条 check 级）：E2/E5 删名后 tree_sha 与 T0 相同（注解已覆盖、名单可删）；E3/E4 删名后 tree_sha 变（规则仍必需、注解不可表达）。冻结输入 = `ida_structs sha 2e858d02…` + 3729 decomp JSON + annotations 快照，T0=`tree_sha 400847f0…`。

## 1. 口径

- 五类、全量 token 扫描、去重键 `(file,func,category,literal)`；字段 8 个：`file,line,func,category,literal,annotation_gap,bucket,note`。`_archive/` 314 条单列（死代码）。
- 三桶判据：必须=平台/ABI/PE 边界/掩码；应进配置=调用点补偿/窗口阈值/名字名单；应回注解=结构布局/归属/返回型等注解可表达项。

## 2. 三桶计数 + Top10

### 应回注解（58）

-   5  `pipeline/ida/master_pipeline.py::<module>`
-   4  `pipeline/ida/apply_annotations.py::_sm_full_decl`
-   4  `pipeline/ida/export_full.py::_strict_struct_entries`
-   3  `pipeline/check_annotations.py::_is_inherited_slot`
-   3  `pipeline/ida/apply_annotations.py::apply_annotations`
-   2  `pipeline/link_probe.py::main`
-   2  `pipeline/find_function_by_va.py::main`
-   2  `pipeline/compare.py::<module>`
-   2  `pipeline/callgraph.py::<module>`
-   2  `pipeline/callgraph.py::cmd_init`

### 应进配置（347）

-  14  `pipeline/gen/ast_transform.py::process_node`
-  11  `pipeline/gen/stages/stage5_fixup.py::_pa2_rewrite`
-   9  `pipeline/gen/stages/stage5_fixup.py::_bal`
-   8  `pipeline/gen/stages/emit_headers.py::simplify_stl_type`
-   6  `pipeline/compare_pal3.py::main`
-   6  `pipeline/gen/stages/stage5_fixup.py::_apply_text_substitutions`
-   6  `pipeline/ida/apply_annotations.py::_sm_full_decl`
-   5  `pipeline/compare_pal3.py::_ctor_dtor_family`
-   5  `pipeline/compare_pal3.py::compare_units`
-   5  `pipeline/gen/stages/stage4_substitution.py::_fix_base_qualified_access`

### 必须（179）

-   4  `pipeline/ida/apply_annotations.py::_sm_full_decl`
-   4  `pipeline/ida/probe_a2pol.py::<module>`
-   3  `pipeline/gen/ref_params.py::_build_var_types`
-   3  `pipeline/gen/data.py::<module>`
-   3  `pipeline/gen/data.py::free_sig_decl`
-   3  `pipeline/gen/stages/stage4_substitution.py::_method_return_index`
-   3  `pipeline/gen/stages/stage1_structural.py::run`
-   3  `pipeline/gen/stages/stage1_structural.py::_regex_fallback`
-   3  `pipeline/gen/stages/emit_headers.py::parse_signature`
-   3  `pipeline/gen/stages/emit_headers.py::generate_header`

### 待定（23）

-   4  `pipeline/gen/stages/stage4_substitution.py::_try_literal_replacement`
-   4  `pipeline/gen/stages/emit_cpp.py::generate_forward_decls`
-   2  `pipeline/gen/data.py::try_read_rdata_dword`
-   2  `pipeline/gen/stages/emit_headers.py::_read_init_array`
-   2  `pipeline/gen/stages/emit_headers.py::_read_init_value`
-   1  `pipeline/compare.py::<module>`
-   1  `pipeline/gen/sig_resolve.py::try_struct_member_resolution`
-   1  `pipeline/gen/stages/emit_headers.py::_forced_global_entries`
-   1  `pipeline/gen/stages/emit_headers.py::generate_globals`
-   1  `pipeline/gen/stages/emit_headers.py::read_init_value`

## 3. 代表样例

### 应回注解
| file:line | func | literal | annotation_gap | note |
|---|---|---|---|---|
| `pipeline/check_annotations.py:509` | fold_advisory_warnings | `90` | binary_size / known_members[].offset | 结构布局量应回注解 |
| `pipeline/check_annotations.py:522` | fold_overlap_view_warnings | `100` | binary_size / known_members[].offset | 结构布局量应回注解 |
| `pipeline/check_annotations.py:2328` | _is_inherited_slot | `0x55434f` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |
| `pipeline/check_annotations.py:2331` | _is_inherited_slot | `0x542000` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |
| `pipeline/check_annotations.py:2331` | _is_inherited_slot | `0x542200` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |

### 应进配置
| file:line | func | literal | annotation_gap | note |
|---|---|---|---|---|
| `pipeline/check_annotations.py:93` | naming_rule_checks | `5` | fixups.json policy (window/limit)  | 规则窗口/阈值应进配置 |
| `pipeline/check_annotations.py:181` | needs_member_attr_warning | `Cls::Meth` | methods[].name / sig_model / flags | 限定名匹配是特化判断；优先回注解，其次配置 |
| `pipeline/check_annotations.py:457` | _member_at_or_nested | `4` | fixups.json policy (window/limit)  | 规则窗口/阈值应进配置 |
| `pipeline/check_annotations.py:851` | _check_n31_slot_names | `5` | fixups.json policy (window/limit)  | 规则窗口/阈值应进配置 |
| `pipeline/check_annotations.py:858` | _check_n32_virtual_no_def | `Class::name` | methods[].name / sig_model / flags | 限定名匹配是特化判断；优先回注解，其次配置 |

### 必须
| file:line | func | literal | annotation_gap | note |
|---|---|---|---|---|
| `pipeline/check_annotations.py:49` | _exe_text_span | `0x400000` | functions[].address / globals[].address / sid | PE 段边界/对齐（审计裁决：非注解可表达） |
| `pipeline/check_annotations.py:181` | needs_member_attr_warning | `__thiscall` | sig_model.cc | MSVC 平台 ABI |
| `pipeline/check_annotations.py:1007` | check | `__thiscall` | sig_model.cc | MSVC 平台 ABI |
| `pipeline/compare_pal3.py:277` | build_mangled_map | `__thiscall` | sig_model.cc | MSVC 平台 ABI |
| `pipeline/find_function_by_va.py:16` | read_bytes | `0x400000` | functions[].address / globals[].address / sid | PE 段边界/对齐（审计裁决：非注解可表达） |

### 待定
| file:line | func | literal | annotation_gap | note |
|---|---|---|---|---|
| `pipeline/compare.py:41` | <module> | `0x1685D0` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |
| `pipeline/gen/sig_resolve.py:147` | try_struct_member_resolution | `0x01800000` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |
| `pipeline/gen/data.py:1045` | try_read_rdata_dword | `0x16A000` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |
| `pipeline/gen/data.py:1045` | try_read_rdata_dword | `0x16000` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |
| `pipeline/gen/stages/stage4_substitution.py:112` | _try_literal_replacement | `0x1897000` | functions[].address / globals[].address / sid | 游戏镜像地址应回注解；掩码必须 |

## 4. 注解反证实验（全实跑）

### E1 `check_annotations._KNOWN_DECL`（done_full）
- 两态：删白名单 → check 输出逐字同（0 new + 12 frozen, 8 warnings PASS）
- 判定：应回注解：注解 declaration_only 已覆盖，可删

### E2 `reattrib.ROUTED_BATCH0_NAMES.ResetDefaultState`（done_full）
- 两态：冻结输入（ida_structs sha 2e858d02…）删名整树 codegen，tree_sha 400847f0… == T0
- 判定：应回注解：注解路由已覆盖，名单项可删

### E3 `stage5._C2664_RULES.BinkSetVolume`（done_full）
- 两态：冻结输入删规则，tree_sha eae3f379… != T0 400847f0…
- 判定：应进配置：decomp 调用点缺 cast，注解改不了实参形

### E4 `stage5._PTR_RETURN_FUNCS.malloc`（done_full）
- 两态：冻结输入删名，tree_sha f3155aad… != T0
- 判定：必须：CRT 返回型补铸，注解 schema 不可表达

### E5 `stage4._ARRAY_INDEX_CONSTANTS[(_todo_694,89)]`（done_full）
- 两态：冻结输入删映射，tree_sha 400847f0… == T0
- 判定：应回注解：映射已死，可删/回注解

## 5. 复现
```bash
python3 /tmp/scan626b.py            # 607 行 → data/status/hardcode_audit.json
# E2/E3/E4/E5：rsync 回 /tmp/fz626 输入 → 改一处 → python3 pipeline/cli.py codegen all --skip-probe → 算 pal3/src tree_sha
```

## 6. 边界
- 判桶为启发式+人工裁决，58 条「应回注解」仍需逐条落地卡；E2–E5 均为单条删除的两态，不代表同族全量。
- 整树两态均已冻结输入（ida_structs/decomp/annotations），跑前/跑后输入哈希一致（2e858d02…）。
