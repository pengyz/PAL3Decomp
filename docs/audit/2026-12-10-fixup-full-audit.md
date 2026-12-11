# fixup 全量审计 v2：逐条「做什么 / 通用 vs 特异 / 必要性 / 能否回注解」

生成时间：2026-12-10T11:34:43+08:00 · HEAD `0533b2d29` · stage5 mtime `2026-12-10T11:09:01+08:00` · 数据 `data/status/fixup_full_audit.json`

## 0 人口口径：旧说 113 / HEAD 114 / 工作树 115

旧审计 `data/status/fixup_audit.json` 的 `genwide_defs=113` 是 2026-12-09 的旧快照。当前对账：

- **HEAD 口径 114**（`0533b2d29`）：stage5 95 + 其它 19；已含 `_fix_639_cleanup`，不含未提交的 `_fix_641_cleanup`。
- **工作树口径 115**：HEAD 114 + 在途未提交的 `_fix_641_cleanup`（`git status` 显示 `M pipeline/gen/stages/stage5_fixup.py`；该文件 mtime `2026-12-10T11:09:01+08:00`，早于本次扫描）。

本 doc/JSON 用工作树口径；新克隆按 §7 在 HEAD 上复跑会得到 114，差集应为 `_fix_641_cleanup`。`_fix_639_cleanup` 已在 HEAD，`_fix_641_cleanup` 未提交；两条相对 113 旧快照均为新增，JSON 里 `in_113_snapshot=false`。

人口分布：stage5_fixup.py 96、stage4_substitution.py 9、ast_transform.py 7、ref_params.py 2、emit_headers.py 1；`_fix_hex` 是内嵌函数，不计。
环境开关：含 env 引用的 pass **49** 行；逐函数去重合计 **63** 处，全局 distinct **59** 个（统计 `PAL3_[A-Z0-9_]+`，见 §7 命令）。

## 1 判据（先定口径，再逐条套）

| 维度 | 判据 | 证据落点 |
|---|---|---|
| 通用 vs 特异 | 通用=按语法/声明/类型形态判定，不依赖类名、VA、allowlist；特异=代码里有硬编码类名、VA 或按名/地址清册 | 每条 `what` 的来源、`file:line` 与规则生效行/分支 |
| 必要性 | `refs=0` 为 dead；有调用且默认开为 necessity；默认关/条件执行单列 | `refs` 是 `pipeline/gen/**/*.py` 的 AST Call 计数；env 开关从函数体提取 |
| 能否回注解 | 有 annotation/plan 位可表达=是；纯 free-function 文本/VA 替换或 Hex-Rays 无类型产物=否 | `annotation_expressible`、`missing_dimension`、`papering_over` |

“做什么”优先取函数 docstring 首行；docstring 为空时取 body 首条语句并在表中标 `body`，不凭函数名猜语义。

## 2 三张账（计数与依据）

| 账 | 条数 | 依据 |
|---|---:|---|
| 通用账 | 110 | 通用语法/声明/ABI 形；不依赖类名/VA/清册，其中 5 条 dead、6 条默认关 |
| 可表达应迁账 | 3 | 特异规则存在对应 annotation/plan 位（`_fix_call_arg_casts`、`_fix_581_overload_and_fnptr`、`_fix_639_cleanup`） |
| 不可表达保留账 | 2 | 特异规则无 annotation 位（`_fix_618_free_artifacts` 的 free-function VA 替换、`_fix_641_cleanup` 的 Hex-Rays 未定型产物） |
| 合计 | 115 | 与 `fixup_full_audit.json` 的 `rows` 一致 |

三账是处置归属，不是“必要/不必要”的同义词：通用账内仍有 5 条 dead，可在另卡删除；默认关的 6 条保留但不应计为现役必要。

## 3 逐条总表（115 条）

| # | pass | 位置 | 做什么 | 形态 | 通用/特异 | 必要性 | 能回注解 | 触发行人（规则生效行/分支） | 来源 |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | `fix_void_ptr_arith_cast` | `pipeline/gen/ast_transform.py:824` | C2036 形修（TDD）：`(void *)p + N` → `(char *)p + N`（字节算术等价形）。 | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/ast_transform.py:832`（rule） | docstring |
| 2 | `fix_macro_safe_decl` | `pipeline/gen/ast_transform.py:867` | 宏规避形修（TDD 3 测）：`int (Name)(...)` → `int Name_(...)`（宏安全后缀）。 | 文本/正则 | 通用 | dead(refs=0) | 否：通用形，无缺失注解位 | `pipeline/gen/ast_transform.py:874`（rule） | docstring |
| 3 | `fix_winqapi_fnptr_casts` | `pipeline/gen/ast_transform.py:1033` | [F-CG#23] Win32 import 族 fnptr cast 补 `__stdcall`（幂等：已带约定的不动）。 | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/ast_transform.py:1037`（rule） | docstring |
| 4 | `fix_fnptr_qualified_call` | `pipeline/gen/ast_transform.py:1041` | C2273 fn-ptr 限定形（TDD 3 测）：`recv->Base(args)` → `((Base&)recv).M(args)`（子对象形）。 | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/ast_transform.py:1053`（rule） | docstring |
| 5 | `fix_arg_type_casts` | `pipeline/gen/ast_transform.py:1098` | codegen 参铸扩展（TDD 4 测·C2664 族通解）：签名参型 vs 实参型铸补。 | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/ast_transform.py:1109`（rule） | docstring |
| 6 | `fix_struct_value_casts` | `pipeline/gen/ast_transform.py:1389` | 挂账② B1 步 1（2026-10-06 方案复核证伪 &-插入）：结构体值铸标量的 **重解释重写**。 | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/ast_transform.py:1413`（rule） | docstring |
| 7 | `fix_ref_arg_calls` | `pipeline/gen/ast_transform.py:1468` | 批 15 返工（复核 B-1/B-2）：实参位丢 & 补全。 | 文本/正则 | 通用 | dead(refs=0) | 否：通用形，无缺失注解位 | `pipeline/gen/ast_transform.py:1482`（rule） | docstring |
| 8 | `_fix_single_ref_arg` | `pipeline/gen/ref_params.py:257` | Fix a single argument for a reference parameter. | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/ref_params.py:293`（rule） | docstring |
| 9 | `_fix_ref_params` | `pipeline/gen/ref_params.py:387` | Fix arguments passed to functions that take reference params. | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/ref_params.py:468`（rule） | docstring |
| 10 | `_merge_forced_refs` | `pipeline/gen/stages/emit_headers.py:5228` | [#551] 头决策缓存 ∪ 当前 decomp 引用（只增不减）。 | 语义/混合 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/emit_headers.py:5237`（branch） | docstring |
| 11 | `_fix_setvariant_enum_or` | `pipeline/gen/stages/stage4_substitution.py:554` | 把 SetVariant 的 enum|enum 实参归一为 `(GBPARAMHANDLE)` 形 | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:555`（rule） | manual |
| 12 | `_fix_sdtor_calls` | `pipeline/gen/stages/stage4_substitution.py:563` | 空操作：T23-F1 已退役，定义侧改源级析构，调用侧不再改写（保留调用点） | 语义/混合 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:564`（body） | manual |
| 13 | `_fix_lobyte_return` | `pipeline/gen/stages/stage4_substitution.py:578` | 把 `LOBYTE(v)=EXPR; return v;` 两行坍缩为 `return EXPR;`（thunk 直通） | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:579`（rule） | manual |
| 14 | `_fix_ptr_to_ulong_assigns` | `pipeline/gen/stages/stage4_substitution.py:616` | 指针 RHS 写入整型别名左值时补 `(unsigned long)`（C2440） | 语义/混合 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:618`（rule） | manual |
| 15 | `_fix_member_assign_forms` | `pipeline/gen/stages/stage4_substitution.py:627` | [T14] T13 重判行终文处理（dword→成员链改写后的赋值形）： | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:634`（rule） | docstring |
| 16 | `_fix_member_fn_callbacks` | `pipeline/gen/stages/stage4_substitution.py:1251` | 成员函数指针形（签名合成 this / cast / 地址比较）改写为 MSVC6 成员指针调用 | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:1265`（rule） | manual |
| 17 | `_fix_declared_arg_casts` | `pipeline/gen/stages/stage4_substitution.py:2500` | 字节等价：只改实参的静态类型，不引入指令；已带 cast 的不再匹配。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:2506`（rule） | docstring |
| 18 | `_fix_call_arg_casts` | `pipeline/gen/stages/stage4_substitution.py:2511` | 按 allowlist 对指定被调函数的实参补 cast | 文本/正则 | 特异 | 是(refs=1) | 是：目标函数的 sig_model 参数类型（含 allowlist 中的类/函数名） | `pipeline/gen/stages/stage4_substitution.py:2534`（rule） | manual |
| 19 | `_fix_base_qualified_access` | `pipeline/gen/stages/stage4_substitution.py:2760` | 把 `this->X::Y::member` 改写成 `this->Y::member`（X 是当前类的基类、Y 是 X 的基类）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage4_substitution.py:2785`（rule） | docstring |
| 20 | `_fix_asm_float_constants` | `pipeline/gen/stages/stage5_fixup.py:403` | Replace IDA 'ds:1.2f' style float constants with static const variable syntax. | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:410`（rule） | docstring |
| 21 | `_fix_asm_data_labels` | `pipeline/gen/stages/stage5_fixup.py:438` | Replace IDA ds:XXXXX references with dword ptr [...] syntax. | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:440`（rule） | docstring |
| 22 | `_fix_asm_hex_ambiguity` | `pipeline/gen/stages/stage5_fixup.py:445` | Fix MASM hex constants like 0E0h → 0xE0 to prevent C parser confusion. | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:452`（rule） | docstring |
| 23 | `_fix_zero_param_calls` | `pipeline/gen/stages/stage5_fixup.py:488` | 把 `f(<junk args>);` 收敛成 `f();`，仅当 f 在系统头里零参声明过。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:496`（rule） | docstring |
| 24 | `_fix_static_method_calls` | `pipeline/gen/stages/stage5_fixup.py:507` | Convert ((ClassName *)0)->Method() to ClassName::Method() for static methods. | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:509`（rule） | docstring |
| 25 | `_fix_explicit_this_calls` | `pipeline/gen/stages/stage5_fixup.py:668` | 扫描并改写显式 this 的类限定调用（`sig_lookup(Cls, M) -> sig\|None`）。 | 文本/正则 | 通用 | dead(refs=0) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:687`（rule） | docstring |
| 26 | `_fix_register_this_alias` | `pipeline/gen/stages/stage5_fixup.py:728` | C′ R1（复核判须修订·别名恢复）：寄存器 this 别名改写——**全用法形**改 this， | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:732`（rule） | docstring |
| 27 | `_fix_line_dword_slots` | `pipeline/gen/stages/stage5_fixup.py:1067` | 整型/DWORD 槽左值 ← 指针型 RHS 时补 `(unsigned long)`（C2440 行级） | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1094`（rule） | manual |
| 28 | `_fix_line_dword_store_ptr` | `pipeline/gen/stages/stage5_fixup.py:1122` | [#228] `*(_DWORD *)X = <指针变量>;` → `= (_DWORD)<指针变量>;`（泛型）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1130`（rule） | docstring |
| 29 | `_fix_line_implicit_conv_assign` | `pipeline/gen/stages/stage5_fixup.py:1201` | 局部指针变量赋 `(void*)`/`(int)`/整型变量时改为声明类型 cast | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1202`（rule） | manual |
| 30 | `_fix_line_deref_slot_ptr_assign` | `pipeline/gen/stages/stage5_fixup.py:1269` | `*(_DWORD *)X = <expr>;` —— 整数槽赋值统一补 `(unsigned long)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1277`（rule） | docstring |
| 31 | `_fix_line_hex_base_subscript` | `pipeline/gen/stages/stage5_fixup.py:1294` | `0xHEX[i]`（HEX 是镜像地址常量）→ `(*((_DWORD *)0xHEX + (i)))`，消 C2109。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1305`（rule） | docstring |
| 32 | `_fix_line_literal_subscript` | `pipeline/gen/stages/stage5_fixup.py:1310` | `0xHEX[i]`（任意位数的十六进制字面量作基址）→ `(*((_DWORD *)0xHEX + (i)))`，消 C2109。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1320`（rule） | docstring |
| 33 | `_fix_line_int_to_ptr_assign` | `pipeline/gen/stages/stage5_fixup.py:1343` | `ptrVar = <整数>;`（或整数全局）——补指向 LHS 声明类型的 cast。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1345`（rule） | docstring |
| 34 | `_fix_line_obj_to_int_cast` | `pipeline/gen/stages/stage5_fixup.py:1367` | `(int)this[N]` / `(int)this->Member`——对象取整型是「取地址位」， | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1375`（rule） | docstring |
| 35 | `_fix_line_plain_var_assign` | `pipeline/gen/stages/stage5_fixup.py:1416` | Statement `ident = RHS;` where the LHS is a declared local/param: | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1424`（rule） | docstring |
| 36 | `_fix_float_literal_form` | `pipeline/gen/stages/stage5_fixup.py:1601` | 浮点字面量形态（FPU 批次组件 3.5，2026-09-26）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1615`（rule） | docstring |
| 37 | `_fix_singleton_byvalue_decls` | `pipeline/gen/stages/stage5_fixup.py:1662` | [family rule 20261124] gbSingleton_<T> instances (PAL3A PDB: empty | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1671`（rule） | docstring |
| 38 | `_fix_line_addr_of_member_call` | `pipeline/gen/stages/stage5_fixup.py:1697` | [C2440/C2039] `(INT)&Cls::GetInstance()->member` 的 Hex-Rays 原意是 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1704`（rule） | docstring |
| 39 | `_fix_line_pmf_compare_bits` | `pipeline/gen/stages/stage5_fixup.py:1727` | [#519] `X == Cls::Method` / `Cls::Method != X` / `!Cls::Method` | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1741`（rule） | docstring |
| 40 | `_fix_line_this_compare_bits` | `pipeline/gen/stages/stage5_fixup.py:1766` | [#519] `(int **)v1[1][1] != (unsigned long)v1` / | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1774`（rule） | docstring |
| 41 | `_fix_line_pmf_int_cast` | `pipeline/gen/stages/stage5_fixup.py:1783` | [C2440 pmf->int] MSVC6 不允许成员函数指针直接转整数（C2440 'type cast'）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1793`（rule） | docstring |
| 42 | `_fix_line_enum_const_assign` | `pipeline/gen/stages/stage5_fixup.py:1912` | #370：LHS 末段是枚举类型成员、RHS 是整型常量 ⇒ `= (Enum)(rhs);`。 | 语义/混合 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1916`（rule） | docstring |
| 43 | `_fix_line_enum_rhs_cast` | `pipeline/gen/stages/stage5_fixup.py:1932` | #370：LHS 末段是枚举成员、RHS 是变量/调用等非常量整型表达式 ⇒ `(Enum)(rhs)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1940`（rule） | docstring |
| 44 | `_fix_line_uint_minus_ptr` | `pipeline/gen/stages/stage5_fixup.py:1965` | `(unsigned int)A - (char *)B` → `(unsigned int)((char *)A - (char *)B)`（C2113）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:1972`（rule） | docstring |
| 45 | `_fix_ptrarray_member_arith` | `pipeline/gen/stages/stage5_fixup.py:1998` | PtrArray 对象作数组基址的表达式 → 下标形态（最终形态是 `array[i]`，不是字节算术）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2012`（rule） | docstring |
| 46 | `_fix_line_assign_type_families` | `pipeline/gen/stages/stage5_fixup.py:2098` | [#396] 赋值两侧类型族的通用归一（不按函数名/地址）。 | 语义/混合 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2108`（rule） | docstring |
| 47 | `_fix_line_double_ptr_cast` | `pipeline/gen/stages/stage5_fixup.py:2121` | [#402] double 局部的位型指针铸：`(T *)vN` -> `(T *)LODWORD(vN)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2133`（rule） | docstring |
| 48 | `_fix_line_self_ctor_extra_args` | `pipeline/gen/stages/stage5_fixup.py:2136` | [#402] 自分对象构造少参：`C((C *)((char *)this - N), extra)` -> 去 trailing。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2141`（rule） | docstring |
| 49 | `_fix_line_todo_member_call` | `pipeline/gen/stages/stage5_fixup.py:2148` | [#402] 未落库的 `_todo_HHHHHH` 成员调用 -> 自包含函数指针调用。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2154`（rule） | docstring |
| 50 | `_fix_ptr_misc_families` | `pipeline/gen/stages/stage5_fixup.py:2163` | [#411] 剩余指针形态小族：const 指针写、DWORD 槽 += 指针、指针减法。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2174`（rule） | docstring |
| 51 | `_fix_ptr_int_compare` | `pipeline/gen/stages/stage5_fixup.py:2190` | [#411] `void *` 局部与整型的比较：`v2 < nIndex` -> `(int)v2 < nIndex`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2201`（rule） | docstring |
| 52 | `_fix_uchar_arg_to_char` | `pipeline/gen/stages/stage5_fixup.py:2226` | [#411] 函数指针调用实参 `&byte_X/&unk_X`（unsigned char[]）传给形参 `char *`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2237`（rule） | docstring |
| 53 | `_fix_coerce_macro` | `pipeline/gen/stages/stage5_fixup.py:2246` | [#411] `COERCE_UNSIGNED_INT64(x)` 是 IDA 伪宏，项目头未定义；展开为位型读取。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2251`（rule） | docstring |
| 54 | `_fix_597_rules` | `pipeline/gen/stages/stage5_fixup.py:2254` | [#597] 三条通用形态（各带 env）： | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2278`（rule） | docstring |
| 55 | `_fix_stale_pointer_lvar` | `pipeline/gen/stages/stage5_fixup.py:2365` | [#408] Hex-Rays 在 union 双视图注解后仍把局部判成整数指针（如 `_DWORD *v36`）， | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2392`（rule） | docstring |
| 56 | `_fix_typed_fnptr_args` | `pipeline/gen/stages/stage5_fixup.py:2406` | [#429] 带型 fnptr 间接调用逐实参补 cast。 | 语义/混合 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2460`（rule） | docstring |
| 57 | `_fix_561_dword_member_addr_impl` | `pipeline/gen/stages/stage5_fixup.py:2533` | `&((_DWORD*)reg)[N].member + K` 改写为 `((_DWORD*)reg)[N+K/4]`（C2228） | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2539`（rule） | manual |
| 58 | `_fix_c2664_named_calls_impl` | `pipeline/gen/stages/stage5_fixup.py:2542` | 按 fixups.json 规则表对指定被调函数实参补 C2664 cast（含 BinkOpen 多行合并） | 文本/正则 | 通用 | 是(refs=2) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2549`（rule） | manual |
| 59 | `_fix_561_dword_member_addr` | `pipeline/gen/stages/stage5_fixup.py:2607` | #628: 迁入 fixups/plugins.py（配置开关决定是否执行）。 | 语义/混合 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2609`（branch） | docstring |
| 60 | `_fix_c2664_named_calls` | `pipeline/gen/stages/stage5_fixup.py:2633` | #628: 规则表在 fixups.json，pass 本体在 fixups/plugins.py。 | 语义/混合 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2635`（branch） | docstring |
| 61 | `_fix_typed_fnptr_calls` | `pipeline/gen/stages/stage5_fixup.py:2644` | [#504] 通过函数指针类型的调用：把实参按声明的形参类型补 cast。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2659`（rule） | docstring |
| 62 | `_fix_c2440_casts` | `pipeline/gen/stages/stage5_fixup.py:2718` | Insert explicit casts where Hex-Rays relies on implicit pointer | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2734`（rule） | docstring |
| 63 | `_fix_line_qualified_call_receiver` | `pipeline/gen/stages/stage5_fixup.py:2797` | [#420] `v->Cls::Method(` 的接收者声明类型与 Cls 无继承关系 => 强转接收者。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2813`（rule） | docstring |
| 64 | `_fix_line_dword_signed_compare` | `pipeline/gen/stages/stage5_fixup.py:2816` | [#406] `*(_DWORD *)&this[N].x >0` 归一为有符号比较。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2825`（rule） | docstring |
| 65 | `_fix_ulong_uint_cast` | `pipeline/gen/stages/stage5_fixup.py:2827` | Add explicit casts for unsigned long* → unsigned int* conversions. | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2837`（rule） | docstring |
| 66 | `_fix_ptr_arith_precedence` | `pipeline/gen/stages/stage5_fixup.py:2887` | 已停用（对抗审核 F1 BLOCKER：语义破坏器）。 | 语义/混合 | 通用 | dead(refs=0) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2889`（body） | docstring |
| 67 | `_fix_operator_new_cast` | `pipeline/gen/stages/stage5_fixup.py:2892` | Add explicit casts for operator new return values. | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:2906`（rule） | docstring |
| 68 | `_declare_leaked_nval_locals` | `pipeline/gen/stages/stage5_fixup.py:3008` | #528: Hex-Rays 体引用但 local_vars 缺声明的 nValN → 函数体首补 int 声明。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:3016`（rule） | docstring |
| 69 | `_fix_574_absolute_memory` | `pipeline/gen/stages/stage5_fixup.py:3061` | [574] Hex-Rays 绝对地址伪名：MEMORY[addr]=v -> *(_DWORD *)(addr)=v；_E68(x) -> ((void (__cdecl *)(void *))0xE68)(x)。env … | 文本/正则 | 通用 | 默认关/条件 | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:3066`（rule） | docstring |
| 70 | `_fix_590_batch` | `pipeline/gen/stages/stage5_fixup.py:3073` | [#590] operator-= 断名 / _ftol() 补参 / char* 双指针加法 / struct 局部 0.0 赋值。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:3078`（rule） | docstring |
| 71 | `_fix_609_class_tu` | `pipeline/gen/stages/stage5_fixup.py:3123` | [#609] 五个类 TU 的通用可修形态：缺 label 的 goto、operator 断名、PMF 比较、void* 与 int 比较、类名当算术 cast。 | 文本/正则 | 通用 | dead(refs=0) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:3129`（rule） | docstring |
| 72 | `_fix_614_nval_ptr` | `pipeline/gen/stages/stage5_fixup.py:3153` | [#614] P-A5 补的 int nValN 若被赋过 void* 位面，则改为 void* 并同步赋值形。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:3159`（rule） | docstring |
| 73 | `_fix_614_pmf` | `pipeline/gen/stages/stage5_fixup.py:3169` | [#614] cdecl 函数指针与成员函数指针比较：两侧取位面(ulong)后比较，成员侧按 LHS 形参构造具体 PMF 类型消重载歧义。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:3176`（rule） | docstring |
| 74 | `_fix_617_com_value_locals` | `pipeline/gen/stages/stage5_fixup.py:3197` | [#617] Hex-Rays 把 COM 接口按值当局部（`IDirectInputDevice8 v9;`）时，改为字节视图并按位面读写。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:3201`（rule） | docstring |
| 75 | `_fix_618_free_artifacts` | `pipeline/gen/stages/stage5_fixup.py:3216` | free_functions 的地址 thunk 名/限定调用/伪 hook 形参文本修 | 文本/正则 | 特异 | 是(refs=1) | 否：free function 无类可挂 annotation；地址伪名没有成员/签名位可表达 | `pipeline/gen/stages/stage5_fixup.py:3221`（rule） | manual |
| 76 | `fix_bool_eq_ptr_cast` | `pipeline/gen/stages/stage5_fixup.py:4180` | [#483] `(bool)x == (T *)y` ⇒ `(bool)x == y`（y 为整型全局）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4189`（rule） | docstring |
| 77 | `fix_directinput_int_ptr_args` | `pipeline/gen/stages/stage5_fixup.py:4197` | [#485] DirectInput 函数指针签名含 `int *` 形参，decomp 直传全局 int | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4205`（rule） | docstring |
| 78 | `fix_pal3_unit_families` | `pipeline/gen/stages/stage5_fixup.py:4209` | #488 PAL3.cpp C2440/C2297 族（独立 env，默认开）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4224`（rule） | docstring |
| 79 | `fix_reg_write_and_literal_subscripts` | `pipeline/gen/stages/stage5_fixup.py:4251` | [#482] `reg_X[i] = ...` ⇒ `((_DWORD *)reg_X)[i] = ...`； | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4260`（rule） | docstring |
| 80 | `fix_reg_subscript_reads` | `pipeline/gen/stages/stage5_fixup.py:4268` | [#419] reg_X 伪名标量声明（F83）但按指针下标读 ⇒ `((_DWORD *)reg_X)[i]`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4278`（rule） | docstring |
| 81 | `fix_reg_deref_forms` | `pipeline/gen/stages/stage5_fixup.py:4281` | A) 真读补 `*(float *)` 铸；B) `_ETn` 占位镜像降为注释。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4283`（rule） | docstring |
| 82 | `_fix_raw_newline_in_strings` | `pipeline/gen/stages/stage5_fixup.py:4530` | #435: 生成串字面量里的真实换行转义成 \n（C2001 根因）。 | 语义/混合 | 通用 | 默认关/条件 | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4553`（rule） | docstring |
| 83 | `_fix_c2440_ulong_slots` | `pipeline/gen/stages/stage5_fixup.py:4556` | #435 F1: DWORD 槽（LODWORD/`*(_DWORD*)`/DWORD 数组元素）左值 ← 指针右值时补 `(unsigned long)`。 | 文本/正则 | 通用 | 默认关/条件 | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4566`（rule） | docstring |
| 84 | `_fix_c2440_ptr_from_int` | `pipeline/gen/stages/stage5_fixup.py:4584` | #435 F2: `T *v; v = <整数形表达式>` ⇒ `v = (T *)<expr>`。 | 文本/正则 | 通用 | 默认关/条件 | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4593`（rule） | docstring |
| 85 | `_fix_ptr_int_compare_families` | `pipeline/gen/stages/stage5_fixup.py:4608` | [#433] 指针↔整数比较三族（按声明形态判族，不认名字表）： | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4622`（rule） | docstring |
| 86 | `_fix_c2440_ptr_to_ulong` | `pipeline/gen/stages/stage5_fixup.py:4674` | [#436] 族1：`unsigned long` 左值 ← 指针右值 ⇒ 右值补 `(unsigned long)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4684`（rule） | docstring |
| 87 | `_fix_c2440_numeric_to_ptr` | `pipeline/gen/stages/stage5_fixup.py:4711` | [#436] 族2：指针变量/指针 cast ← 数值 ⇒ 补 `(T *)`（float 先经 `(unsigned long)`）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4721`（rule） | docstring |
| 88 | `_fix_c2440_fnptr_name_cast` | `pipeline/gen/stages/stage5_fixup.py:4749` | [#436] 族3：函数指针 cast 直接套在成员函数名上（C2440 from '' to fnptr）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4759`（rule） | docstring |
| 89 | `_fix_c2440_deref_to_ptr` | `pipeline/gen/stages/stage5_fixup.py:4772` | [#436] 族4：指针变量 ← 解引用/整型 cast 表达式 ⇒ 补 `(T *)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4782`（rule） | docstring |
| 90 | `_fix_c2440_cast_float_lvalue_ptr` | `pipeline/gen/stages/stage5_fixup.py:4800` | [#436] 族5：`(T *)((T *)floatLvalue)` ⇒ `(T *)(unsigned long)(floatLvalue)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4809`（rule） | docstring |
| 91 | `_fix_c2440_int_cast_before_ptr` | `pipeline/gen/stages/stage5_fixup.py:4819` | [#436] 族6：`= (int)(T *)X` 当左值是指针 ⇒ 去掉外层 (int)。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4828`（rule） | docstring |
| 92 | `_fix_c2440_fnptr_pmf_address` | `pipeline/gen/stages/stage5_fixup.py:4839` | [#436] 族7：`(DLGPROC)&Cls::Method` ⇒ `(DLGPROC)_PmfToInt(&Cls::Method)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4850`（rule） | docstring |
| 93 | `_fix_c2440_fnptr_member` | `pipeline/gen/stages/stage5_fixup.py:4866` | [#441] G2a：`(fnptr-type)this->member` ⇒ `(fnptr-type)(unsigned long)&(this->member)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4876`（rule） | docstring |
| 94 | `_fix_c2440_scalar_from_ptr` | `pipeline/gen/stages/stage5_fixup.py:4915` | [#441] G2b：标量（含标量数组元素）← 指针表达式 ⇒ `(标量)(unsigned long)(rhs)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4923`（rule） | docstring |
| 95 | `_fix_c2440_ptr_recast` | `pipeline/gen/stages/stage5_fixup.py:4942` | [#441] G2c：指针变量 ← 异类指针表达式 ⇒ `(T *)` 包一层（C 风格重解释）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4951`（rule） | docstring |
| 96 | `_fix_c2440_charptr_elem` | `pipeline/gen/stages/stage5_fixup.py:4971` | [#441] G2d：`char *Arr[N]`（或 `char *Arr[..]` 赋值）← `(char)<非指针>` ⇒ `(char *)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4979`（rule） | docstring |
| 97 | `_fix_c494_addr_of_ptr_cast` | `pipeline/gen/stages/stage5_fixup.py:4993` | C2102（#494）：`&(T *)NAME` 取的是 cast 临时量，改为 `&NAME`（外层 cast 决定类型）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:4997`（rule） | docstring |
| 98 | `_fix_c494_voidpp_assign` | `pipeline/gen/stages/stage5_fixup.py:5001` | C2440（#494）：函数内声明 `void **NAME;` 时，`NAME = (void *)EXPR;` 的 cast 改为 `(void **)`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5004`（rule） | docstring |
| 99 | `_fix_early_return_inversion` | `pipeline/gen/stages/stage5_fixup.py:5020` | 511：`if (COND) return A; else return B;` -> `if (!COND) return B; return A;` | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5028`（rule） | docstring |
| 100 | `_fix_c2059_noarg_call` | `pipeline/gen/stages/stage5_fixup.py:5059` | C2059-A2：无参函数指针调用被发成 `((void)())`（decomp 原文是无参）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5063`（rule） | docstring |
| 101 | `_fix_c2440_batch531` | `pipeline/gen/stages/stage5_fixup.py:5066` | [531] C2440/C2660 两族第一批：窄规则，只碰证据给过的语句形态。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5087`（rule） | docstring |
| 102 | `_fix_572_overloaded_pmf` | `pipeline/gen/stages/stage5_fixup.py:5129` | #572: `_PmfToInt(&Cls::M)` 当 M 是重载名时模板实参歧义(C2914) → | 文本/正则 | 通用 | 默认关/条件 | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5153`（rule） | docstring |
| 103 | `_fix_531_explicit_this_calls` | `pipeline/gen/stages/stage5_fixup.py:5161` | [531] 文本级修复：含 __asm 的函数 tree-sitter 解析失败，AST 转换到不了。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5177`（rule） | docstring |
| 104 | `_fix_568_enum_incr` | `pipeline/gen/stages/stage5_fixup.py:5240` | [568] 枚举变量 ++ 在 VC6 是 C2675（无 operator++）： | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5257`（rule） | docstring |
| 105 | `_fix_568_ptr_store_to_char` | `pipeline/gen/stages/stage5_fixup.py:5275` | VC6: `*(p - N) = ptr;` — char lvalue 存 4B 指针。转 `*((char **)(p - N)) = ptr;` | 文本/正则 | 通用 | 默认关/条件 | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5280`（rule） | docstring |
| 106 | `_fix_568_deref_array_elem` | `pipeline/gen/stages/stage5_fixup.py:5337` | [568] `*(((T *)&EXPR)[N])` 是「取 &EXPR 偏移 N 个 T 后的 T 值」再多余地解引用 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5341`（rule） | docstring |
| 107 | `_fix_637_asm_operand_decls` | `pipeline/gen/stages/stage5_fixup.py:5351` | C2094：__asm 内未声明的操作数名（arg_C/dword_XXXXXX）→ 文件级 static 声明。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5354`（rule） | docstring |
| 108 | `_fix_637_jumpout_return` | `pipeline/gen/stages/stage5_fixup.py:5375` | C4716：非 void 函数体仅 JUMPOUT（空宏）→ 补 return 0（不可达路径）。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5378`（rule） | docstring |
| 109 | `_fix_637_unknown_libname` | `pipeline/gen/stages/stage5_fixup.py:5389` | 为 `unknown_libname_N(...)` 生成 extern C 声明，消 C2065/C3861 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5390`（rule） | manual |
| 110 | `_fix_637_member_zero_subscript` | `pipeline/gen/stages/stage5_fixup.py:5410` | C2109：`g_glob.member[0]` 且 member 声明为标量（非数组/指针）→ 去 `[0]`。 | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5417`（rule） | docstring |
| 111 | `_fix_639_cleanup` | `pipeline/gen/stages/stage5_fixup.py:5482` | 六单元收尾：LONG*→int*、operator PMF、类 cast、FogParam.type→mode、skip 名→VA | 文本/正则 | 特异 | 是(refs=1) | 是：skip 调用的 owner/plan 与参数类型可由 sig_model/plan 表达 | `pipeline/gen/stages/stage5_fixup.py:5487`（rule） | manual |
| 112 | `_fix_641_cleanup` | `pipeline/gen/stages/stage5_fixup.py:5507` | 三单元 Hex-Rays 未定型产物：pmf 位面、((int)this)->、三间接 fnptr、_PmfToInt 剥层 | 文本/正则 | 特异 | 是(refs=1) | 否：Hex-Rays 未给出 C 类型（pmf 局部/三间接调用），annotation 无对应类型位 | `pipeline/gen/stages/stage5_fixup.py:5530`（rule） | manual |
| 113 | `_fix_581_overload_and_fnptr` | `pipeline/gen/stages/stage5_fixup.py:5645` | 把 CCBSystem::PassCmdToThread 的 PMF 套具体类型并同步 fnptr 声明 | 文本/正则 | 特异 | 是(refs=1) | 是：CCBSystem::PassCmdToThread 的 sig_model/PMF 具体类型 | `pipeline/gen/stages/stage5_fixup.py:5649`（rule） | manual |
| 114 | `_fix_c2440_mfp_void_cast` | `pipeline/gen/stages/stage5_fixup.py:5675` | 成员函数指针不能直接 cast 成 cdecl 函数指针（C2440），先经 unsigned long； | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5678`（rule） | docstring |
| 115 | `_fix_561_buckets` | `pipeline/gen/stages/stage5_fixup.py:5693` | C2109/C2297/C2675 family generic fixes (batch #561). | 文本/正则 | 通用 | 是(refs=1) | 否：通用形，无缺失注解位 | `pipeline/gen/stages/stage5_fixup.py:5699`（rule） | docstring |

## 4 可表达应迁账（3 条）

| pass | 做什么 | 为什么还要（why_needed） | 缺的注解维度 | 遮住了什么（papering_over） |
|---|---|---|---|---|
| `_fix_call_arg_casts` | 按 allowlist 对指定被调函数的实参补 cast | decomp 实参类型与目标声明不符，按 allowlist 逐函数补 cast；触发行是 `_load_declared_arg_casts()` 的调用。 | 目标函数的 sig_model 参数类型（含 allowlist 中的类/函数名） | 按函数名 allowlist 补 cast，遮住 IDB 签名缺口。 |
| `_fix_639_cleanup` | 六单元收尾：LONG*→int*、operator PMF、类 cast、FogParam.type→mode、skip 名→VA | 六单元收尾的 LONG*→int*、operator 形 PMF、类 cast、FogParam.type→mode、skip 名→VA 映射。 | skip 调用的 owner/plan 与参数类型可由 sig_model/plan 表达 | `_639_skip_call_map` 按名→VA 直调，遮住 plan/owner 缺口。 |
| `_fix_581_overload_and_fnptr` | 把 CCBSystem::PassCmdToThread 的 PMF 套具体类型并同步 fnptr 声明 | `_PmfToInt(&CCBSystem::PassCmdToThread)` 重载取址歧义，需套具体 PMF 类型并同步 fnptr 声明。 | CCBSystem::PassCmdToThread 的 sig_model/PMF 具体类型 | 硬编码 CCBSystem::PassCmdToThread 类名与方法名，遮住签名层缺失。 |

## 5 不可表达保留账（2 条）

| pass | 做什么 | 为什么还要（why_needed） | 为什么 annotation 表达不了 | 遮住了什么（papering_over） |
|---|---|---|---|---|
| `_fix_618_free_artifacts` | free_functions 的地址 thunk 名/限定调用/伪 hook 形参文本修 | free_functions 的地址编码 thunk 名/无类定义限定调用/伪 hook 形参是 Hex-Rays 文本产物，需按 VA 改成直接调用。 | free function 无类可挂 annotation；地址伪名没有成员/签名位可表达 | 按 VA/全局名做文本替换，只消除编译错，不恢复可读类型。 |
| `_fix_641_cleanup` | 三单元 Hex-Rays 未定型产物：pmf 位面、((int)this)->、三间接 fnptr、_PmfToInt 剥层 | 三单元 Hex-Rays 未定型产物：pmf 局部按整数中转、((int)this)-> 成员调用、三间接 fnptr 实参、_PmfToInt 引用多剥 *。 | Hex-Rays 未给出 C 类型（pmf 局部/三间接调用），annotation 无对应类型位 | 逐行位面/间接调用文本替换，只消 C 错，不恢复类型。 |

## 6 必要性分账

- 现役（有调用且默认开）：104 条
- dead（`refs=0`）：5 条
- 默认关/条件：6 条

dead（可直接另卡删除，不能当“必要”）：

- `fix_macro_safe_decl` — `pipeline/gen/ast_transform.py:867`；body 首语句 `pipeline/gen/ast_transform.py:874`；refs=0
- `fix_ref_arg_calls` — `pipeline/gen/ast_transform.py:1468`；body 首语句 `pipeline/gen/ast_transform.py:1482`；refs=0
- `_fix_explicit_this_calls` — `pipeline/gen/stages/stage5_fixup.py:668`；body 首语句 `pipeline/gen/stages/stage5_fixup.py:687`；refs=0
- `_fix_ptr_arith_precedence` — `pipeline/gen/stages/stage5_fixup.py:2887`；body 首语句 `pipeline/gen/stages/stage5_fixup.py:2889`；refs=0
- `_fix_609_class_tu` — `pipeline/gen/stages/stage5_fixup.py:3123`；body 首语句 `pipeline/gen/stages/stage5_fixup.py:3129`；refs=0

默认关/条件（保留但不算现役）：

- `_fix_574_absolute_memory` — `pipeline/gen/stages/stage5_fixup.py:3061`；env=PAL3_DISABLE_574_ABS, PAL3_ENABLE_574_ABS
- `_fix_raw_newline_in_strings` — `pipeline/gen/stages/stage5_fixup.py:4530`；env=PAL3_ENABLE_435_STRNL
- `_fix_c2440_ulong_slots` — `pipeline/gen/stages/stage5_fixup.py:4556`；env=PAL3_ENABLE_435_ULONGSLOT
- `_fix_c2440_ptr_from_int` — `pipeline/gen/stages/stage5_fixup.py:4584`；env=PAL3_ENABLE_435_PTRINT2
- `_fix_572_overloaded_pmf` — `pipeline/gen/stages/stage5_fixup.py:5129`；env=PAL3_ENABLE_572_PMF
- `_fix_568_ptr_store_to_char` — `pipeline/gen/stages/stage5_fixup.py:5275`；env=PAL3_ENABLE_568_PTRSTORE

## 7 复跑与自检

```bash
python3 - <<'PY'
import ast,glob,json
rows=json.load(open("data/status/fixup_full_audit.json"))["rows"]
mods={p:ast.parse(open(p).read()) for p in glob.glob("pipeline/gen/**/*.py",recursive=True) if "/test_" not in p}
defs={n.name for t in mods.values() for n in t.body if isinstance(n,ast.FunctionDef) and (n.name.startswith("_fix_") or n.name.startswith("fix_") or n.name in ("_declare_leaked_nval_locals","_merge_forced_refs"))}
print("json",len(rows),"defs",len(defs),"diff",defs^{r["name"] for r in rows})
print("counts",__import__("collections").Counter(r["ledger"] for r in rows))
PY
```

环境开关统计（逐函数去重合计 / 全局 distinct / 含 env 的行数）：

```bash
python3 - <<'PY'
import ast,glob,re,json
mods={p:ast.parse(open(p).read()) for p in glob.glob("pipeline/gen/**/*.py",recursive=True) if "/test_" not in p}
names=[]
for p,t in mods.items():
    for n in t.body:
        if isinstance(n,ast.FunctionDef) and (n.name.startswith("_fix_") or n.name.startswith("fix_") or n.name in ("_declare_leaked_nval_locals","_merge_forced_refs")):
            s=ast.get_source_segment(open(p).read(),n) or ""
            e=sorted(set(re.findall(r"PAL3_[A-Z0-9_]+",s)))
            if e: names.append(e)
print(len(names),sum(map(len,names)),len(set(sum(names,[]))))
PY
```

本卡只读：未改 `pipeline/`、`data/annotations/structs/`；交付文件只有本 doc 与 JSON。
