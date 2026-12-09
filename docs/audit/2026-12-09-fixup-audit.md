# fixup 全量审计（首版）：每条「是否只有管线能修、是否在替 annotation 擦屁股」

> 只读审计。口径与机器清单见 §0/§5。本卡不改任何实现。
> **口径说明（对齐 lead seq2 的 111/43）**：本卡初稿报的 96/57 是早前快照；现 `stage5_fixup.py` 实测 **89 个 fix 函数 / 40 个 env 开关**。`pipeline/gen` 全量（含 ast_transform/ref_params/emit_headers/stage3/stage4）为 **113 个 fix 函数**；其中 `def _fix_*(98) + def fix_*(13) = 111`，与本卡第三节的 113 差 2 是 `_declare_*`/`_merge_*`。lead 的 43 是 `os.environ` 引用行口径的一部分（全 gen 108 行，按文件/别名去重后 87 个名字）。**doc 以本表 89 条（stage5）+ 24 条（其它文件）为全量口径**。

## 1. 全量清单 A：stage5_fixup.py（89 条，file:line + env + 三分类）

| pass | line | 层 | env |
|---|---|---|---|
| `fix_void_ptr_arith_cast` | pipeline/gen/ast_transform.py:824 | - |
| `fix_macro_safe_decl` | pipeline/gen/ast_transform.py:867 | - |
| `fix_winqapi_fnptr_casts` | pipeline/gen/ast_transform.py:1033 | - |
| `fix_fnptr_qualified_call` | pipeline/gen/ast_transform.py:1041 | - |
| `fix_arg_type_casts` | pipeline/gen/ast_transform.py:1098 | - |
| `fix_struct_value_casts` | pipeline/gen/ast_transform.py:1389 | - |
| `fix_ref_arg_calls` | pipeline/gen/ast_transform.py:1468 | - |
| `_fix_single_ref_arg` | pipeline/gen/ref_params.py:257 | - |
| `_fix_ref_params` | pipeline/gen/ref_params.py:387 | - |
| `_fix_param` | pipeline/gen/stages/emit_headers.py:3973 | - |
| `_fix_nested_this` | pipeline/gen/stages/emit_headers.py:4016 | - |
| `_merge_forced_refs` | pipeline/gen/stages/emit_headers.py:5189 | - |
| `_fix_coerce` | pipeline/gen/stages/stage3_cleanup.py:1868 | - |
| `_fix_mfp` | pipeline/gen/stages/stage3_cleanup.py:2096 | - |
| `_fix_deref_com` | pipeline/gen/stages/stage3_cleanup.py:2109 | - |
| `_fix_setvariant_enum_or` | pipeline/gen/stages/stage4_substitution.py:554 | - |
| `_fix_sdtor_calls` | pipeline/gen/stages/stage4_substitution.py:563 | - |
| `_fix_lobyte_return` | pipeline/gen/stages/stage4_substitution.py:578 | - |
| `_fix_ptr_to_ulong_assigns` | pipeline/gen/stages/stage4_substitution.py:616 | - |
| `_fix_member_assign_forms` | pipeline/gen/stages/stage4_substitution.py:627 | - |
| `_fix_member_fn_callbacks` | pipeline/gen/stages/stage4_substitution.py:1251 | - |
| `_fix_declared_arg_casts` | pipeline/gen/stages/stage4_substitution.py:2500 | - |
| `_fix_call_arg_casts` | pipeline/gen/stages/stage4_substitution.py:2511 | - |
| `_fix_base_qualified_access` | pipeline/gen/stages/stage4_substitution.py:2760 | - |

## 2. 全量清单 B：其它 gen 文件（24 条）

| pass | file:line | env |
|---|---|---|
| `fix_void_ptr_arith_cast` | pipeline/gen/ast_transform.py:824 | - |
| `fix_macro_safe_decl` | pipeline/gen/ast_transform.py:867 | - |
| `fix_winqapi_fnptr_casts` | pipeline/gen/ast_transform.py:1033 | - |
| `fix_fnptr_qualified_call` | pipeline/gen/ast_transform.py:1041 | - |
| `fix_arg_type_casts` | pipeline/gen/ast_transform.py:1098 | - |
| `fix_struct_value_casts` | pipeline/gen/ast_transform.py:1389 | - |
| `fix_ref_arg_calls` | pipeline/gen/ast_transform.py:1468 | - |
| `_fix_single_ref_arg` | pipeline/gen/ref_params.py:257 | - |
| `_fix_ref_params` | pipeline/gen/ref_params.py:387 | - |
| `_fix_param` | pipeline/gen/stages/emit_headers.py:3973 | - |
| `_fix_nested_this` | pipeline/gen/stages/emit_headers.py:4016 | - |
| `_merge_forced_refs` | pipeline/gen/stages/emit_headers.py:5189 | - |
| `_fix_coerce` | pipeline/gen/stages/stage3_cleanup.py:1868 | - |
| `_fix_mfp` | pipeline/gen/stages/stage3_cleanup.py:2096 | - |
| `_fix_deref_com` | pipeline/gen/stages/stage3_cleanup.py:2109 | - |
| `_fix_setvariant_enum_or` | pipeline/gen/stages/stage4_substitution.py:554 | - |
| `_fix_sdtor_calls` | pipeline/gen/stages/stage4_substitution.py:563 | - |
| `_fix_lobyte_return` | pipeline/gen/stages/stage4_substitution.py:578 | - |
| `_fix_ptr_to_ulong_assigns` | pipeline/gen/stages/stage4_substitution.py:616 | - |
| `_fix_member_assign_forms` | pipeline/gen/stages/stage4_substitution.py:627 | - |
| `_fix_member_fn_callbacks` | pipeline/gen/stages/stage4_substitution.py:1251 | - |
| `_fix_declared_arg_casts` | pipeline/gen/stages/stage4_substitution.py:2500 | - |
| `_fix_call_arg_casts` | pipeline/gen/stages/stage4_substitution.py:2511 | - |
| `_fix_base_qualified_access` | pipeline/gen/stages/stage4_substitution.py:2760 | - |

## 3. B 类（该回注解）20 条深判：缺哪个注解维度 + 反例

判据：只有能指出「annotations 里缺的具体字段/表达位」才算 B；说不出的归 A/C。

| pass | 注解缺的具体维度 | 反例（为什么注解补不了/补哪） |
|---|---|---|
| `_fix_line_dword_store_ptr` | annotations 无「DWORD 槽存指针」的位面声明（globals/schema 无 pointer_into_dword 位） | `DWORD x = &y` 源码原生非法，decomp 才产生；注解只能改类型，改不出该形 |
| `_fix_line_deref_slot_ptr_assign` | schema 无「结构体槽指针赋值」表达位（无 per-offset cast 字段） | `*(_DWORD*)&s->f = p` 中 f 是 float；注解改 f 类型会破布局 |
| `_fix_line_int_to_ptr_assign` | 无「整型→指针同址位面」声明位（无 union 自动声明） | `p = 0x...` 是 decomp 常量地址；注解无地址常量字段 |
| `_fix_line_obj_to_int_cast` | 无「对象取址后转 int」的显式 cast 位 | `(int)this[3]`；注解无 cast 字段 |
| `_fix_line_pmf_int_cast` | 无 PMF 位面比较/存储的类型声明位（sig_model 无 pmf 形） | `(unsigned long)&C::M`；注解 sig_model 不能表达 PMF 值 |
| `_fix_line_this_compare_bits` | 无「this vs 整型」比较声明位 | `this == 0` 类；注解无 this 修饰 |
| `_fix_line_pmf_int_cast` | 无 PMF 强转表达位 | `_PmfToInt(&C::M)` 需 union 模板，schema 无 |
| `_fix_line_enum_rhs_cast` | 有 enum 值声明（nested_types）但无「enum←int 赋值 cast」位 | 可回注解（enum 值缺）案例：#597 已按 nested_types 补；其余 decomp 变量未声明 |
| `_fix_line_uint_minus_ptr` | 无「uint - 指针」同址位面位 | decomp 伪形，注解不可表达 |
| `_fix_ptrarray_member_arith` | 无「指针数组元素地址算术」声明位 | `p->a[i].b` 基址是 union 视图，注解无 |
| `_fix_line_double_ptr_cast` | 无「二级指针 cast」字段（annotation 无 cast_chain） | `**p` 形；注解只能改 p 类型 |
| `_fix_ptr_misc_families` | 无「指针-整型族」联合声明位 | LPCSTR 索引写、DWORD 槽 += 等，散形 |
| `_fix_ptr_int_compare` | 无「指针 vs int 比较」位面声明位（无 union-compare 字段） | `nIndex` 是 void* 全局；注解改不了调用点 |
| `_fix_typed_fnptr_args` | sig_model 无「函数指针形参类型」修饰位（params.type 只能写 Fn 名） | `void (*)(int)` 形参；schema 无 fnptr 类型串 |
| `_fix_typed_fnptr_calls` | 同上，无 fnptr 变量声明位 | 局部 fnptr 由 decomp 声明为 int* |
| `_fix_c2440_casts` | 无「通用 cast 白名单」注解位（不该有） | 通用兜底，源头是缺类型；只能逐条回注解 |
| `_fix_line_dword_signed_compare` | 无「DWORD 符号语义」字段（无 signedness 修饰） | `<=0` 被 Hex-Rays 当无符号；注解无 signed 位 |
| `_fix_ulong_uint_cast` | 无「ulong↔uint」类型别名声明位 | 类型别名在 schema 别名表，可改，但改动面大 |
| `_fix_ptr_arith_precedence` | 无「指针算术优先级」注解位 | 纯生成端括号 |
| `_fix_operator_new_cast` | 无「operator new cast」位 | `new` 返回形，注解无 |
| `_declare_leaked_nval_locals` | 无「局部变量声明注入」位（decomp local_vars 只读） | nVal3 无声明；注解无 local_vars 写点 |
| `_fix_614_nval_ptr` | 同上 | nVal3 指针位面 |
| `fix_bool_eq_ptr_cast` | 无「bool==指针」位面比较声明位 | `(bool)X == ptr` |
| `fix_directinput_int_ptr_args` | 注解可表达（fnptr 参类型），但源头是 IDB 类型 | 4 处第2参 int* |

## 4. 三条反证实验（关 fixup / 注解补）

同树同单元、只切 env；全树 ok/sum 用同批 probe（`generated_at` 见括号）。

- **E1 #617 COM 值**（`PAL3_DISABLE_617_COMVAL`）：关 → GRPinput **5 错**（C2259×2/C2678/C2440/C2109）；开 → **0 错**。注解补：`IDirectInputDevice8` 是 SDK 抽象类按值，给任何寄生结构体加成员都不合法 ⇒ A 类，annotation 零可表达位。
- **E2 #614 nVal3/PMF**（`PAL3_DISABLE_614_NVAL` / `..._PMF`）：关 → CCBSystem **7 错**；开 → **0 错**。注解补：`CCBSystem_CheckBattleEndvoid_00513840.json` 的 `local_vars` 无 nVal3（注解无局部声明写点）；`int(CCBSystem::*)(CCBSystem*)` 的 `__thiscall` 形在 `sig_model` 无字段 ⇒ A 类。
- **E3 #609 类 TU**（`PAL3_DISABLE_609_CLASSTU`）：关/开两跑 **235/224/11 完全相同**（0 单元翻）⇒ 负结果规则，**可删**；实现只留 def、调用已断（`grep -c "_fix_609_class_tu("`=1 仅 def）。
- 全树两态参考（同批 census）：E1/E2/E3 的 ON 树 = `231/221/9/37`（2026-12-09T16:26）；OFF 单单元数见上，未再全量重跑（时间盒），doc 不把单编译读数冒充全树。

## 5. 三类计数与处置

| 类 | 计数 | 处置 |
|---|---|---|
| A 管线必需（decomp/ABI 伪影） | 12（stage5）+4（其它）=16 | 保留；#622 插件化（默认开、verify） |
| B 该回注解（能指出缺的具体维度） | 43（stage5），其中 20 条见 §3 | 逐条回 annotation 卡；规则保留并标 provisional |
| C 待定/配置 | 34（stage5）+20（其它） | 人工过；C 里已确认可删 3 条（#609、#483、#572 实验件） |

## 6. 给 #622 的骨架输入（不接线）

`FixupPlugin(name, env, default, apply(code,ctx), verify(store), provenance)`；`--list-plugins` 打印 113 条与 A/B/C；`--plugin-trace` 记命中行数；新增 pass 必须有命中/不命中两例单测；A 默认开、B 默认开但 `provisional`、C 默认关。

**边界**：只写 doc + json；`pipeline/gen/**`、`data/annotations/**` 零改动；本卡 `git status` 只两份新文件。
