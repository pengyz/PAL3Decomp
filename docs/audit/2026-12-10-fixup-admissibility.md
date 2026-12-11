# fixup 准入分级：113 条逐条判 Hex-Rays 固有限制 vs IDB 类型缺口

任务 `#647` · 只读 · 2026-12-10 · 数据 `data/status/fixup_full_audit.json`

## 0 人口口径

任务卡要求 113 条；#644 清点为 115 条工作树函数，其中 113 条在旧快照内，2 条是后加的 `_fix_639_cleanup` / `_fix_641_cleanup`。本文主表按 **113 条**逐条判；两条后加项单列在 §4，不混入 113 的计数。

## 1 三值定义（先定口径，避免“看名字猜根因”）

| root_cause | 含义 | 允许的 verdict |
|---|---|---|
| `hexrays_inherent` | Hex-Rays 输出形态本身无法由 IDB 类型修复；必须附外部文档（链接+原文，或 SDK 文件:行号）| `allow_pipeline` |
| `idb_type_gap` | 根因是 IDB annotation/plan/sig_model 缺失或错误，修注解后可退掉 fixup | `back_to_idb` |
| `unknown` | 本卡未取得足以判前两类的文档/readback 证据；按“无文档证据一律不认”处理 | `needs_evidence` |

> 本卡 **0 条**能给出 `hexrays_inherent` 所需的外部文档证据，因此没有把任何条目判成“Hex-Rays 固有限制”；这不等于它们已被证明是 IDB 缺口，绝大多数只能先记 `unknown`。

## 2 汇总

- 主表 113：`hexrays_inherent` 0、`idb_type_gap` 2、`unknown` 111。
- 后加 2 条：`idb_type_gap` 1、`unknown` 1。
- 全部 115 条：`idb_type_gap` 3、`unknown` 112、`hexrays_inherent` 0。

## 3 逐条（113 条）

| # | pass | root_cause | verdict | 证据/理由（可指到行） |
|---:|---|---|---|---|
| 1 | `fix_void_ptr_arith_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ast_transform.py:832 _re.compile(r'\(\s*void\s*\*\s*\)\s*([\w\)\]]+(?:\[[^\]]*\])*)\s*(\+\|-)\s*(\d+)'；#644 papering_over=无 |
| 2 | `fix_macro_safe_decl` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ast_transform.py:874 re.compile(r'\b(?:int\|void\|bool\|char\|float\|double\|[\w:]+\s*\*?)\s*\((\w+)\)\s*\(；#644 papering_over=无 |
| 3 | `fix_winqapi_fnptr_casts` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ast_transform.py:1037 ret.strip()；#644 papering_over=无 |
| 4 | `fix_fnptr_qualified_call` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ast_transform.py:1053 re.compile(；#644 papering_over=无 |
| 5 | `fix_arg_type_casts` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ast_transform.py:1109 re.compile(r'((?:->\|\.))(\w+)\(([^;]*?)\)\s*;')；#644 papering_over=无 |
| 6 | `fix_struct_value_casts` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ast_transform.py:1413 '\|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True))；#644 papering_over=无 |
| 7 | `fix_ref_arg_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ast_transform.py:1482 '\|'.join(re.escape(x) for x in sorted(struct_value_exprs, key=len, reverse=True)；#644 papering_over=无 |
| 8 | `_fix_single_ref_arg` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ref_params.py:293 arg.lstrip()；#644 papering_over=无 |
| 9 | `_fix_ref_params` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/ref_params.py:468 ''.join(result)；#644 papering_over=无 |
| 10 | `_merge_forced_refs` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/emit_headers.py:5237 if not disabled:；#644 papering_over=无 |
| 11 | `_fix_setvariant_enum_or` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:555 _SETVARIANT_ENUMOR_RE.sub(r'SetVariant((GBPARAMHANDLE)(\1),', code)；#644 papering_over=无 |
| 12 | `_fix_sdtor_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:564 return code；#644 papering_over=无 |
| 13 | `_fix_lobyte_return` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:579 _LOBYTE_RET_RE.sub(r'\1return \3;', code)；#644 papering_over=无 |
| 14 | `_fix_ptr_to_ulong_assigns` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:618 code.split('\n')；#644 papering_over=无 |
| 15 | `_fix_member_assign_forms` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:634 re.match(r'^(.*?)(->\|\.)(\w+)$', lhs)；#644 papering_over=无 |
| 16 | `_fix_member_fn_callbacks` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:1265 re.sub(；#644 papering_over=无 |
| 17 | `_fix_declared_arg_casts` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:2506 re.compile(r'\b%s\(\s*%s%s\s*([,)])' % (re.escape(callee), pre, arg))；#644 papering_over=无 |
| 18 | `_fix_call_arg_casts` | `idb_type_gap` | `back_to_idb` | 目标函数的 sig_model 参数类型（含 allowlist 中的类/函数名）；papering_over: 按函数名 allowlist 补 cast，遮住 IDB 签名缺口。；触发: pipeline/gen/stages/stage4_substitution.py:2534 _os.path.join(_os.path.dirname(_os.path.dirname( |
| 19 | `_fix_base_qualified_access` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage4_substitution.py:2785 re.compile(r'\bthis\s*->\s*' + re.escape(x) + r'\s*::\s*'；#644 papering_over=无 |
| 20 | `_fix_asm_float_constants` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:410 re.findall(r'ds:(-?\d+\.\d+[eE]?[+-]?\d*)[fF]?', code)；#644 papering_over=无 |
| 21 | `_fix_asm_data_labels` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:440 re.sub(r'\bds:([a-zA-Z_]\w*)\b', r'dword ptr [\1]', code)；#644 papering_over=无 |
| 22 | `_fix_asm_hex_ambiguity` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:452 re.sub(r'\b([0-9A-Fa-f]+)h\b', _fix_hex, code)；#644 papering_over=无 |
| 23 | `_fix_zero_param_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:496 re.compile(r'^(\s*)((?:std::)?)([A-Za-z_]\w*)\s*\(([^;()]*)\)\s*;$', re.M)；#644 papering_over=无 |
| 24 | `_fix_static_method_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:509 re.sub(；#644 papering_over=无 |
| 25 | `_fix_explicit_this_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:687 re.compile(r'\b([A-Za-z_]\w*)::([A-Za-z_]\w*)\s*\(')；#644 papering_over=无 |
| 26 | `_fix_register_this_alias` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:732 re.search(r'^\s*(\w+)\s*=\s*this\s*;\s*$', code, re.MULTILINE)；#644 papering_over=无 |
| 27 | `_fix_line_dword_slots` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1094 rhs.strip().startswith('(unsigned long)')；#644 papering_over=无 |
| 28 | `_fix_line_dword_store_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1130 re.match(r'^(\s*)\*\(\s*_DWORD\s*\*\s*\)([^=;]+?)\s*=\s*([A-Za-z_]\w*)\s*;\s*$',；#644 papering_over=无 |
| 29 | `_fix_line_implicit_conv_assign` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1202 re.match(r'^(\s*)([A-Za-z_]\w*)\s*=(?!=)\s*', line)；#644 papering_over=无 |
| 30 | `_fix_line_deref_slot_ptr_assign` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1277 _INT_SLOT_CAST_RE.match(line)；#644 papering_over=无 |
| 31 | `_fix_line_hex_base_subscript` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1305 re.sub(r'\b0x([0-9A-Fa-f]{5,8})\s*\[([^\[\]]+)\]', repl, line)；#644 papering_over=无 |
| 32 | `_fix_line_literal_subscript` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1320 re.compile(r'(?<![\w.])0x([0-9A-Fa-f]{2,8})\s*\[')；#644 papering_over=无 |
| 33 | `_fix_line_int_to_ptr_assign` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1345 re.match(r'^(\s*)([A-Za-z_]\w*)\s*=(?!=)\s*(.+?);\s*$', line)；#644 papering_over=无 |
| 34 | `_fix_line_obj_to_int_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1375 expr.startswith('this[')；#644 papering_over=无 |
| 35 | `_fix_line_plain_var_assign` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1424 re.match(r'^(\s*)([A-Za-z_]\w*)\s*=(?!=)\s*', line)；#644 papering_over=无 |
| 36 | `_fix_float_literal_form` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1615 re.findall(r'\(\s*\w+\s*::\*\s*(\w+)\s*\)', code)；#644 papering_over=无 |
| 37 | `_fix_singleton_byvalue_decls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1671 code.split("\n")；#644 papering_over=无 |
| 38 | `_fix_line_addr_of_member_call` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1704 _ADDR_OF_MEMBER_CALL_CAST_RE.sub('', line)；#644 papering_over=无 |
| 39 | `_fix_line_pmf_compare_bits` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1741 m.group('lhs').strip()；#644 papering_over=无 |
| 40 | `_fix_line_this_compare_bits` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1774 re.sub(r'\(int \*\*\)\s*([A-Za-z_]\w*(?:\[\d+\])*(?:\[\d+\])*)\s*(==\|!=)\s*(\(un；#644 papering_over=无 |
| 41 | `_fix_line_pmf_int_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1793 re.compile(r'\((unsigned long\|unsigned int\|unsigned char\|int\|char\|DWORD\|WORD\|BYT；#644 papering_over=无 |
| 42 | `_fix_line_enum_const_assign` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1916 _ASG_CONST_RE.match(line)；#644 papering_over=无 |
| 43 | `_fix_line_enum_rhs_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1940 _ASG_ANY_RE.match(line)；#644 papering_over=无 |
| 44 | `_fix_line_uint_minus_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:1972 re.match(r'^(\s*[\w\[\].\->]+\s*=\s*)\((?:unsigned int\|int\|unsigned long)\)\s*(.；#644 papering_over=无 |
| 45 | `_fix_ptrarray_member_arith` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2012 '\|'.join(re.escape(n) for n in sorted(names))；#644 papering_over=无 |
| 46 | `_fix_line_assign_type_families` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2108 _ASSIGN_SIMPLE_RE.match(line)；#644 papering_over=无 |
| 47 | `_fix_line_double_ptr_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2133 re.sub(r'\(\(\s*([A-Za-z_]\w*(?:::[A-Za-z_]\w*)*)\s*\*\s*\)\s*([A-Za-z_]\w*)\s*\；#644 papering_over=无 |
| 48 | `_fix_line_self_ctor_extra_args` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2141 re.match(r'^(\s*)(?:([A-Za-z_]\w*)::)?([A-Za-z_]\w*)\(\(\3 \*\)\(\(char \*\)this；#644 papering_over=无 |
| 49 | `_fix_line_todo_member_call` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2154 re.match(r'^(\s*)\(\(\(([A-Za-z_]\w*(?:::[A-Za-z_]\w*)*) \*\)(.*)\)\)->_todo_([0；#644 papering_over=无 |
| 50 | `_fix_ptr_misc_families` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2174 re.findall(r'\bconst\s+char\s*\*\s*([A-Za-z_]\w*)', code)；#644 papering_over=无 |
| 51 | `_fix_ptr_int_compare` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2201 re.findall(r'\bvoid\s*\*\s*([A-Za-z_]\w*)', code)；#644 papering_over=无 |
| 52 | `_fix_uchar_arg_to_char` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2237 code.split('\n')；#644 papering_over=无 |
| 53 | `_fix_coerce_macro` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2251 re.sub(r'COERCE_UNSIGNED_INT64\(([^()]*)\)', r'(*(unsigned __int64 *)(void *)&(\；#644 papering_over=无 |
| 54 | `_fix_597_rules` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2278 re.search(r'\(\s*\w+\s*\*+\s*\)\|&', rhs1)；#644 papering_over=无 |
| 55 | `_fix_stale_pointer_lvar` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2392 code.replace(decls[0].group(0), '').replace(assigns[0].group(0), '')；#644 papering_over=无 |
| 56 | `_fix_typed_fnptr_args` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2460 x.strip()；#644 papering_over=无 |
| 57 | `_fix_561_dword_member_addr_impl` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2539 _RE_561_DWORD_MEMBER_ADDR.sub(repl, code)；#644 papering_over=无 |
| 58 | `_fix_c2664_named_calls_impl` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2549 code.split('\n')；#644 papering_over=无 |
| 59 | `_fix_561_dword_member_addr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2609 if os.environ.get('PAL3_DISABLE_628_PLUGINS'):；#644 papering_over=无 |
| 60 | `_fix_c2664_named_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2635 if os.environ.get('PAL3_DISABLE_628_PLUGINS'):；#644 papering_over=无 |
| 61 | `_fix_typed_fnptr_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2659 x.strip()；#644 papering_over=无 |
| 62 | `_fix_c2440_casts` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2734 re.findall(r'\(\s*\w+\s*::\*\s*(\w+)\s*\)', code)；#644 papering_over=无 |
| 63 | `_fix_line_qualified_call_receiver` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2813 _RE_QUAL_CALL_RECEIVER.sub(_repl, line)；#644 papering_over=无 |
| 64 | `_fix_line_dword_signed_compare` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2825 _DWORD_SIGNED_CMP_RE.sub(_repl, line)；#644 papering_over=无 |
| 65 | `_fix_ulong_uint_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2837 code.replace(old, new)；#644 papering_over=无 |
| 66 | `_fix_ptr_arith_precedence` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2889 return code；#644 papering_over=无 |
| 67 | `_fix_operator_new_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:2906 m.group(1).strip()；#644 papering_over=无 |
| 68 | `_declare_leaked_nval_locals` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3016 re.findall(r'(?<![.>\w])nVal\d+\b', code)；#644 papering_over=无 |
| 69 | `_fix_574_absolute_memory` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3066 _RE_574_MEMORY_STORE.sub(lambda m: '%s*(_DWORD *)(%s) = %s;' % (m.group(1), m.gr；#644 papering_over=无 |
| 70 | `_fix_590_batch` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3078 _re.sub(r'(\w+)::operator\)([-+=])', lambda m: '%s::operator%s=' % (m.group(1), ；#644 papering_over=无 |
| 71 | `_fix_609_class_tu` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3129 _re.sub(r'::operator\)([-+*/=%!<>&\|^])', r'::operator\1', code)；#644 papering_over=无 |
| 72 | `_fix_614_nval_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3159 re.search(r'(?m)^\s*' + _n + r'\s*=\s*\(unsigned long\)\(\s*\(void \*\)', code)；#644 papering_over=无 |
| 73 | `_fix_614_pmf` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3176 x.strip()；#644 papering_over=无 |
| 74 | `_fix_617_com_value_locals` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3201 re.findall(r'^\s*IDirectInputDevice8\w*\s+(\w+)\s*;', code, re.M)；#644 papering_over=无 |
| 75 | `_fix_618_free_artifacts` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:3221 code.replace('(void *)(g_pScriptObjArray)', '(void **)(g_pScriptObjArray)')；#644 papering_over=按 VA/全局名做文本替换，只消除编译错，不恢复可读类型。 |
| 76 | `fix_bool_eq_ptr_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4189 _RE_BOOL_EQ_PTRCAST.sub(r'(bool)\1 == \2', code)；#644 papering_over=无 |
| 77 | `fix_directinput_int_ptr_args` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4205 _RE_DINPUT_INT_PTR_CALL.sub(；#644 papering_over=无 |
| 78 | `fix_pal3_unit_families` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4224 inner.lstrip().startswith('(')；#644 papering_over=无 |
| 79 | `fix_reg_write_and_literal_subscripts` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4260 _RE_REG_PTR_INDEX_WRITE.sub(；#644 papering_over=无 |
| 80 | `fix_reg_subscript_reads` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4278 _RE_REG_PTR_INDEX_READ.sub(r'((_DWORD *)\1)[\2]', code)；#644 papering_over=无 |
| 81 | `fix_reg_deref_forms` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4283 code.replace(' ', '')；#644 papering_over=无 |
| 82 | `_fix_raw_newline_in_strings` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4553 ''.join(out)；#644 papering_over=无 |
| 83 | `_fix_c2440_ulong_slots` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4566 _re.findall(r'\b(?:_DWORD\|unsigned long)\s+\*?\s*(\w+)\s*(?:\[\|;\|=\|,)', code)；#644 papering_over=无 |
| 84 | `_fix_c2440_ptr_from_int` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4593 _re.findall(r'\b([A-Za-z_]\w*(?:\s*\*+)?)\s*\*+\s*([A-Za-z_]\w*)\s*(?:;\|=\|,)', c；#644 papering_over=无 |
| 85 | `_fix_ptr_int_compare_families` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4622 code.split('\n')；#644 papering_over=无 |
| 86 | `_fix_c2440_ptr_to_ulong` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4684 re.findall(r'(?m)^[ \t]*(?:unsigned long\|_DWORD\|ULONG)[ \t]+([A-Za-z_]\w*)[ \t]*；#644 papering_over=无 |
| 87 | `_fix_c2440_numeric_to_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4721 re.findall(r'(?m)^[ \t]*([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*)[ \t]*\*+[ \t]*([A-；#644 papering_over=无 |
| 88 | `_fix_c2440_fnptr_name_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4759 code.split('\n')；#644 papering_over=无 |
| 89 | `_fix_c2440_deref_to_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4782 re.findall(r'(?m)^[ \t]*([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*)[ \t]*\*+[ \t]*([A-；#644 papering_over=无 |
| 90 | `_fix_c2440_cast_float_lvalue_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4809 code.split('\n')；#644 papering_over=无 |
| 91 | `_fix_c2440_int_cast_before_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4828 code.split('\n')；#644 papering_over=无 |
| 92 | `_fix_c2440_fnptr_pmf_address` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4850 code.split('\n')；#644 papering_over=无 |
| 93 | `_fix_c2440_fnptr_member` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4876 code.split('\n')；#644 papering_over=无 |
| 94 | `_fix_c2440_scalar_from_ptr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4923 re.findall(r'(?m)^[ \t]*(int\|long\|char\|short\|unsigned int\|unsigned long\|unsigned；#644 papering_over=无 |
| 95 | `_fix_c2440_ptr_recast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4951 re.findall(r'(?m)^[ \t]*([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*)[ \t]*\*+[ \t]*([A-；#644 papering_over=无 |
| 96 | `_fix_c2440_charptr_elem` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4979 re.findall(r'(?m)^[ \t]*char\s*\*+\s*([A-Za-z_]\w*)\s*\[', code)；#644 papering_over=无 |
| 97 | `_fix_c494_addr_of_ptr_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:4997 _re494.compile(r'&\s*\(\s*((?:const\s+\|unsigned\s+\|signed\s+\|struct\s+)*[A-Za-z_；#644 papering_over=无 |
| 98 | `_fix_c494_voidpp_assign` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5004 _re494b.findall(r'void\s*\*\*\s*([A-Za-z_]\w*)\s*;', code)；#644 papering_over=无 |
| 99 | `_fix_early_return_inversion` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5028 cond.strip()；#644 papering_over=无 |
| 100 | `_fix_c2059_noarg_call` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5063 _re455.sub(r'\(\(void\)\(\)\)', '()', code)；#644 papering_over=无 |
| 101 | `_fix_c2440_batch531` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5087 r.strip()；#644 papering_over=无 |
| 102 | `_fix_572_overloaded_pmf` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5153 _re.compile(r'_PmfToInt\(&([A-Za-z_]\w*)::([A-Za-z_]\w*)\)')；#644 papering_over=无 |
| 103 | `_fix_531_explicit_this_calls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5177 re.compile(r'(?m)^(\s*)([A-Za-z_]\w*)::([A-Za-z_]\w*)\(\s*\n\s*([A-Za-z_]\w*)\s*；#644 papering_over=无 |
| 104 | `_fix_568_enum_incr` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5257 code.split('\n')；#644 papering_over=无 |
| 105 | `_fix_568_ptr_store_to_char` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5280 re.findall(r'^\s*(?:char\|void\|unsigned char\|const char)\s*\*+\s*(\w+)\s*;', code；#644 papering_over=无 |
| 106 | `_fix_568_deref_array_elem` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5341 re.sub(r'\*\(\s*(\(\(\w+\s*\*\)\s*&[^;()]*?\)\[\d+\])\s*\)', r'\1', code)；#644 papering_over=无 |
| 107 | `_fix_637_asm_operand_decls` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5354 _RE_637_ASM_BLOCK.findall(code)；#644 papering_over=无 |
| 108 | `_fix_637_jumpout_return` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5378 m.group(1).strip()；#644 papering_over=无 |
| 109 | `_fix_637_unknown_libname` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5390 _RE_637_UNKLIB.findall(code)；#644 papering_over=无 |
| 110 | `_fix_637_member_zero_subscript` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5417 gh.read_text(encoding='utf-8', errors='replace').splitlines()；#644 papering_over=无 |
| 111 | `_fix_581_overload_and_fnptr` | `idb_type_gap` | `back_to_idb` | CCBSystem::PassCmdToThread 的 sig_model/PMF 具体类型；papering_over: 硬编码 CCBSystem::PassCmdToThread 类名与方法名，遮住签名层缺失。；触发: pipeline/gen/stages/stage5_fixup.py:5649 code.replace('_PmfToInt(&CCBSystem::PassCmdToThread)', |
| 112 | `_fix_c2440_mfp_void_cast` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5678 _RE546_MFP_CAST.sub(；#644 papering_over=无 |
| 113 | `_fix_561_buckets` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5699 code.split('\n')；#644 papering_over=无 |

## 4 后加 2 条（不在 113 人口内，单列）

| pass | root_cause | verdict | 证据/理由 |
|---|---|---|---|
| `_fix_639_cleanup` | `idb_type_gap` | `back_to_idb` | skip 调用的 owner/plan 与参数类型可由 sig_model/plan 表达；papering_over: `_639_skip_call_map` 按名→VA 直调，遮住 plan/owner 缺口。；触发: pipeline/gen/stages/stage5_fixup.py:5487 _639_LONG_PARAM_RX.sub(r'\1int *', code) |
| `_fix_641_cleanup` | `unknown` | `needs_evidence` | 未取得外部文档或 IDB readback，按“无文档证据不认”；触发: pipeline/gen/stages/stage5_fixup.py:5530 re.search(r'[A-Za-z_]', pre)；#644 papering_over=逐行位面/间接调用文本替换，只消 C 错，不恢复类型。 |

## 5 三张表（113 主表）

| 表 | 条数 | 条目 |
|---|---:|---|
| 允许管线 | 0 | （无） |
| 回 IDB | 2 | `_fix_call_arg_casts`、`_fix_581_overload_and_fnptr` |
| 待证 | 111 | 111 条，全表见 §3；未取得外部文档/readback，不冒充已判 |

## 6 建议删除清单

依据：调用点 0（AST Call refs=0），不承担现有生成链职责；删除前仍需单独回归，不在本卡执行。

| pass | 位置 | 理由 |
|---|---|---|
| `fix_macro_safe_decl` | `pipeline/gen/ast_transform.py:867` | refs=0，dead |
| `fix_ref_arg_calls` | `pipeline/gen/ast_transform.py:1468` | refs=0，dead |
| `_fix_explicit_this_calls` | `pipeline/gen/stages/stage5_fixup.py:668` | refs=0，dead |
| `_fix_ptr_arith_precedence` | `pipeline/gen/stages/stage5_fixup.py:2887` | refs=0，dead |
| `_fix_609_class_tu` | `pipeline/gen/stages/stage5_fixup.py:3123` | refs=0，dead |

## 7 复跑与边界

```bash
python3 - <<'PY'
import json,collections
d=json.load(open("data/status/fixup_full_audit.json"))
main=[r for r in d["rows"] if r["in_113_snapshot"]]
print(len(main),collections.Counter(r["root_cause"] for r in main))
print(collections.Counter(r["verdict"] for r in main))
print("hexrays_inherent with evidence:",sum(1 for r in main if r["root_cause"]=="hexrays_inherent" and r["evidence_ref"]))
PY
```

- 只读：未改 `pipeline/`、`data/annotations/structs/`；本卡只改 `docs/audit/2026-12-10-fixup-admissibility.md` 与 `data/status/fixup_full_audit.json`。
- `hexrays_inherent` 的外部文档证据数为 **0**：不是漏填，是本卡没有取得可引用的外部文档/SDK 行；按“无文档证据一律不认”保留为 `unknown`。
- `papering_over` 非空的条目全部不是 `hexrays_inherent`；其中 `_fix_call_arg_casts`、`_fix_581_overload_and_fnptr` 判 `idb_type_gap`，`_fix_618_free_artifacts` 等判 `unknown`。
