# 管线全量审计（#576）：重复实现 / 硬编码 / 是否掩盖 annotation（只读）

**口径**：只读；行号以本报告生成时 `grep -n` 为准，代码漂移后按 §6 命令复核。范围 `pipeline/**`（含 `pipeline/gen/stages/*`），不含 `tests/` 与 `data/`（数据表单列）。
**结论摘要**：三问都有实质问题——重复实现 18 组、硬编码表/常量 26 组、有注释证据的「生成端改写」15 处；其中 6 处会**掩盖 annotation 层错误**，2 处是近期卡引入且默认开启的（P-A9、#571 lvar），需要拍板。

## §1 重复实现（18 组）

| # | 实现 A | 实现 B | 重复内容 | 风险 | 处置建议 |
|---|---|---|---|---|---|
| 1 | `pipeline/gen/data.py:281 merge_globals` | `pipeline/gen/stages/emit_headers.py:6085 generate_globals_cpp` | 同一份 globals 双源合并 + 初始化值解析 | 两侧对 `[]`/字符串/别名的判据曾分叉（#574 C2117） | 收敛到 `data.merge_globals`，cpp 侧只消费 |
| 2 | `emit_headers.py:5826` 内联 `_PmfToInt` 模板串 | `stage5_fixup.py:1680 _PMF_HELPER` | 同一 union 位型 helper 两份文本 | 改一处漏一处 → 编译期同签名异体 | 单点定义，另一侧 import 文本 |
| 3 | `stage5_fixup.py:2513 _fix_typed_fnptr_calls` | `stage5_fixup.py:2358 _C2664_RULES` | 函数指针实参 cast 规则 | 两套匹配顺序互相覆盖（同文件） | 合并为「按声明形→按名字表」一条链 |
| 4 | `stage5_fixup.py:2358 _C2664_RULES` | `stage4_substitution.py:2087 _CRT_ARG_TYPES` | 「cdecl 函数实参类型」表 | 同一 CRT 函数可能两处不同答案 | 迁一张表，stage4 只查 |
| 5 | `literal_globals.py:37 is_literal_only_global` | `emit_headers.py:5670` P-A9 无界化 | 「哪些 global 是字符串字面量」判据 | 两侧口径不同 → C2117/C2372 | 合并到 literal_globals，P-A9 只调 |
| 6 | `check_annotations.py:380 _member_at_or_nested` | `gen/global_overlap.py:36 member_at_offset` | 成员递归/union 下钻 | 两处解析深度不同（#473 OVERLAP） | 抽公共 `member_path()` |
| 7 | `tools/check_member_extent.py norm_offset` | `check_annotations.py` 同名 `_norm_offset` | `_N` 后缀 offset 归一 | #266 修了一处漏一处 | 已抽 `annotation_view.normalize_offset` |
| 8 | `emit_headers.py:1534 _phantom_ctor_should_skip` | `reattrib.py:44 ROUTED_BATCH0_NAMES` 相关 G3 跳过 | 「哪些 ctor/dtor 不发射」 | 幻影判据两处，漂移即漏 | 统一到 `registry.method_shape` |
| 9 | `gen/dtor_intent.py resolve_dtor_intent` | `emit_headers.py` 槽/方法 dtor 分支 | dtor 角色/伴生判定 | 唯一源律（#391）靠约定 | 发射侧只读 intent |
| 10 | `emit_headers.py:1326 parse_signature` | `gen/registry.py method_signature`（#501 新增，调用 parse） | 签名解析入口 | parse 被两处直接调（registry 外仍有） | registry 之外禁止直接 parse |
| 11 | `annotation_view.sm_text` | `emit_headers.py` 顶部 `sm_text = ...` 别名 | 签名文本化 | 别名绕过单读点审计 | 删别名，统一 `_annview.sm_text` |
| 12 | `generate_globals`（`emit_headers.py:5226`） | `generate_globals_cpp`（`:6085`） | globals 读初值/写定义 | 两个独立的初值解析器 | 见 #1 |
| 13 | `stage3_cleanup.py` lvar 去重（#571 改） | `stage5_fixup.py:2245 _fix_stale_pointer_lvar` | 局部变量声明/类型修正 | 一个「保首」一个「保末」，语义相反 | 合并为一次声明表裁决 |
| 14 | `stage5_fixup.py:2922 _fix_574_absolute_memory` | `stage5_fixup.py:4904 _fix_568_ptr_store_to_char` | 文本层 store 改写 | 规则叠加顺序敏感 | 统一成「store 形→类型」表 |
| 15 | `stage5_fixup.py:4758 _fix_572_overloaded_pmf` | `stage5_fixup.py:4790 _fix_531_explicit_this_calls` | 成员函数指针/显式 this 调用改写 | 两类都改调用形，互相回退（#572 负结果） | 合并，按 PMF 类型判 |
| 16 | `stage5_fixup.py:2587 _fix_c2440_casts` | `stage5_fixup.py:4185/4213` 两个 c2440 pass | C2440 补 cast | 三个 pass 顺序决定结果 | 收敛为单 pass+规则表 |
| 17 | `emit_cpp.py` 自由函数 include 逻辑 | `emit_headers.py` forward decl/签名 | 「需要哪些头」 | 同一符号两处判据 | 抽 `symbol_headers()` |
| 18 | `tools/asm_diff.py --obj` 归一 | `tools/asm_v5_diff.py --cod` 归一 | 指令归一 | 同 obj 结果 58/0 vs 44/14（#532 实测） | 单归一器，测试固定 |

## §2 硬编码清单（26 组，可迁/保留判定）

| # | 位置 | 形态 | 条数/内容 | 判定 | 理由 |
|---|---|---|---|---|---|
| 1 | `gen/stages/collect.py:21` | `CLASS_DIRS` 类→目录 | 104 键 | 迁注解/schema | 类目录是数据，应由 structs `dir` 或 schema 给 |
| 2 | `gen/stages/stage5_fixup.py:813` | `_PTR_RETURN_FUNCS` 名字集 | 4 | 保留 | 与签名表同源，全活 |
| 3 | `stage5_fixup.py:2358` | `_C2664_RULES` 名字表 | 19 | 迁注解 | 实参类型可由 sig_model 派生（#504 已部分） |
| 4 | `stage4_substitution.py:2087` | `_CRT_ARG_TYPES` | 13（2 死键） | 保留 | CRT 原型不在 annotation，属平台表 |
| 5 | `emit_headers.py:66` | `_MACRO_CONFLICT_NAMES` | 10（1 在用） | 保留 | 平台宏冲突，非游戏语义 |
| 6 | `gen/reattrib.py:44` | `ROUTED_BATCH0_NAMES` | 28+2（5 死名） | 迁 plan | 路由名单应由 `entity_decisions` 给 |
| 7 | `check_annotations.py:1735` | `_KNOWN_DECL` 名字+地址白名单 | 8（全死） | 删 | `declaration_only` 全库 0（#498 两态） |
| 8 | `gen/hardcode_policies.json` | 规则/别名表 | 26 行 | 保留 | #246 已收为数据表，键是规则名不是符号 |
| 9 | `gen/data.py:989-992` | RDATA 地址区间 | 0x56A000–0x571000 | 保留 | PE section 常量，随 exe 变 |
| 10 | `ida/export_full.py:132-136` | TEXT/RDATA 起止 | 4 个 VA | 保留 | 同上 |
| 11 | `stage4_substitution.py:112/125` | 地址范围常量 | 2 | 保留 | 同上 |
| 12 | `emit_cpp.py:349-355` | 地址/名前缀判据 | 3 | 保留 | 编译产物命名约定 |
| 13 | `emit_headers.py:5155-5159` | 地址范围常量 | 2 | 保留 | 同上 |
| 14 | `emit_headers.py:585` | `_GLOB_ARRAY_FIX`（#574 新） | 运行期填 | 保留 | 由 annotation 尺寸驱动，非硬编码 |
| 15 | `stage5_fixup.py:2922` | `MEMORY[`/`_E<hex>` 规则（#574 新） | 2 正则 | 保留 | Hex-Rays 语法形态，通用 |
| 16 | `stage5_fixup.py:2245` | stale pointer lvar 规则（#408） | 1 pass | 保留 | decomp 局部类型错，通用 |
| 17 | `stage5_fixup.py:4869/4904` | 568 枚举++/char 槽 | 2 pass | 保留 | 语法形态 |
| 18 | `stage5_fixup.py:4758` | 572 重载 PMF cast | 1 pass（默认关） | 待定 | 实测负结果（#572） |
| 19 | `stage5_fixup.py:4790` | 531 显式 this 调用 | 1 pass | 保留 | ABI 形态 |
| 20 | `emit_headers.py:1534` | 幻影 ctor 两判据 | 1 函数 | 保留 | #566 已验证 |
| 21 | `emit_headers.py:5670` | P-A9 char 数组无界化 | 1 处 | **需拍板** | 掩盖尺寸；#574 已加例外 |
| 22 | `stage3_cleanup.py` 571 lvar 去重 | 保末条类型 | 1 函数 | 保留 | #571 两态 +2 单元 |
| 23 | `check_annotations.py` FROZEN/advisory 清单 | 冻结豁免 | 17 frozen | 保留 | 门禁机制，需定期清零 |
| 24 | `stage5_fixup.py:5056` | 561 buckets 规则 | 1 pass | 保留 | 位型中转 |
| 25 | `emit_headers.py:5223` | P-A9c 八进制转义 | 1 | 保留 | VC6 字符串转义坑 |
| 26 | `gen/tables.py:6` 注记的 `_GB_REF_PARAM_FUNCS` | 已删除（历史） | 0 | 删（已完成） | #248 已迁移 |

**硬编码总量**：`grep -rcE '0x[0-9A-Fa-f]{5,}' pipeline/gen` = **83 文件 / 192 命中**；其中表类 8 组（#1–#8）是主要可迁对象，地址常量类 5 组（#9–#13）保留。

## §3 是否掩盖 annotation（15 处，含 A/B 证据）

| # | 位置 | 生成端行为 | 被掩盖的 annotation 事实 | 证据（A/B） | 判定 |
|---|---|---|---|---|---|
| 1 | `emit_headers.py:5670` P-A9 | 所有 `char[N]` → `char[]` | 数组真实尺寸（含 NUL 差） | A：`g_EffTable char[370720]` 被无界化 → `sizeof` C2070（#574）；B：`byte_583A1C[]=" %s"` 若加界即 C2117 | **部分掩盖**：字符串字面量必须无界，其余需有界 |
| 2 | `emit_headers.py:3677` #571 sig fallback | 注解 `sig_inferred` 时改用 decomp 签名 | 注解 params 列表 | A：`CEffModel::UpdateFrameAdjustor` 注解 `void()` vs decomp 3 参 → C2511；B：fallback 后头/定义一致，翻单元 | 掩盖=**修正**（占位签本来无信息） |
| 3 | `emit_headers.py:1534` #566 幻影 ctor | 不发射「method==cls 且 addr 无真体」的 ctor | 注解 methods 里登记的 ctor | A：`??0UIWnd` 985→974 unresolved；B：真 ctor（0x51d710 等）仍发射 | 掩盖=**按证据抑制**，需人工核名单 |
| 4 | `stage5_fixup.py:2245` #408 stale lvar | 指针局部被当整型用时改写 | 局部声明类型（decomp） | A：SaleUI 35→3（#408）；B：改写后 L1 不变 | 掩盖=**decomp 错误**，非 annotation |
| 5 | `stage3_cleanup.py` #571 lvar 去重 | 同名 lvar 保末条类型 | decomp 的首条类型 | A：PAL3.cpp char 槽 C2440；B：保末条后翻（#571） | 掩盖=**decomp 矛盾** |
| 6 | `emit_headers.py:5275` `_GLOB_ARRAY_FIX`（#574） | 用 annotation 尺寸覆盖 `char[]` | 反过来**读** annotation | A：g_EffTable[370720]；B：非 sizeof 使用者仍无界 | 不掩盖（修复 P-A9） |
| 7 | `stage5_fixup.py:2587` `_fix_c2440_casts` | 按目标类型补 `(T)` | 注解成员/参数的真实类型 | A：RoleSystem/CCBStage 大量 C2440 被 cast 消；B：同规则曾误伤 `*(int)v2`（C2100，#429） | **可能掩盖**：补 cast 让类型错误静默 |
| 8 | `stage5_fixup.py:4758` #572 重载 PMF | 给 `_PmfToInt(&Cls::Name)` 先 cast | 重载选择 | A：C2914→C2440（MSVC6 拒 thiscall cast）；B：默认关，无行为变化 | 不掩盖（负结果） |
| 9 | `stage5_fixup.py:4790` #531 显式 this | `Cls::M(ptr,...)` → `ptr->Cls::M(...)` | 调用约定/首参类型 | A：修 `__thiscall 1 参` 135 条中部分；B：AST 分支曾误伤 7 条（已回退） | **部分掩盖**：把「首参误当 this」固化 |
| 10 | `check_annotations.py:1735` `_KNOWN_DECL` | 白名单跳过「名字+地址」校验 | 该地址的声明缺失 | A：8 条全 `declaration_only=0`（#498）；B：置空后 check 无变化 | 掩盖=**死规则**，应删 |
| 11 | `stage4_substitution.py:2087` CRT 表 | CRT 实参按表 cast | 注解里该函数签名 | A：`MessageBoxW` 死键；B：ts 侧 `_mbschr` 死键 | 平台表，不涉游戏 annotation |
| 12 | `stage5_fixup.py:2922` #574 绝对地址 | `MEMORY[0x44]`→`*(_DWORD*)(0x44)` | Hex-Rays 伪名 | A：UITabCtrl 3→0；B：`_E68` 首版错映射成 0x68（已修） | 不掩盖（伪名→真地址） |
| 13 | `gen/data.py:554` store.plan 查询 | skip/plan 覆盖注解 methods | 注解里已声明的方法 | A：`_Cls_N` 泄漏（#391）；B：plan 解排后 2 单元翻 | 掩盖=**plan 优先**，需 owner 门 |
| 14 | `emit_cpp.py` 自由函数后缀化 | `Cls::X` 无头时发 `X_1` | 类成员归属 | A：`UIFrameContainer_2` 6→0（#391）；B：后缀名再次出现即泄漏 | 掩盖=**归属缺失**，需 G3 同名门 |
| 15 | `stage5_fixup.py:5056` 561 位型桶 | 指针/int 比较补 cast | 成员真实类型 | A：ok205→212 分族；B：`+4*i` 形态被 Human 否决（改 array[i]） | **可能掩盖**：拿 cast 代替类型修正 |

## §4 三档处置

**立即清理（低风险、可两态证明）**
1. `_KNOWN_DECL` 死白名单（§2#7）——置空 check 逐字同（#498 两态）。
2. `_GB_REF_PARAM_FUNCS` 历史表残注（§2#26）——已删，仅文档留痕。
3. `_CRT_ARG_TYPES` 两死键（§2#4）——删键，check/编译不变。
4. `ROUTED_BATCH0_NAMES` 5 死名（§2#6）——删名，routing 不变。

**迁注解/schema（需另卡授权）**
5. `CLASS_DIRS` 104 键（§2#1）——迁 `structs/<Cls>.dir` 或 schema 目录字段。
6. `_C2664_RULES` 19 键（§2#3）——签名可从 `sig_model` 派生，逐类迁。
7. `_GLOB_ARRAY_FIX`（§2#14）——已是 annotation 驱动，长期应进 globals schema。
8. P-A9 的尺寸例外（§3#1）——把「哪些数组必须有界」写成 annotation 字段（如 `sizeof_user:true`），而不是扫树。

**保留（平台/形态判据，不做）**
9. 地址区间常量（§2#9–#13）。
10. `_MACRO_CONFLICT_NAMES`、`_PTR_RETURN_FUNCS`、`_CRT_ARG_TYPES`（平台/签名同源）。
11. 574/568/408/566 等 Hex-Rays 形态规则（env 默认关或已验证）。
12. `check_annotations` FROZEN/advisory（门禁机制）。

## §5 需要拍板（Human/lead）

1. **P-A9 边界**：是保留「字符串字面量无界、sizeof 使用者有界」的扫描判据，还是给 annotation 加 `sizeof_user` 字段？（当前是扫树+decomp，属隐式数据）
2. **默认开关策略**：#571 lvar 去重、#574 绝对地址两规则目前默认开；#572 重载 PMF 默认关。是否统一「新规则默认关、两态+amend 后才转默认开」？
3. **C2440 补 cast 面**（§3#7/#15）：大量 cast 让类型错误静默，是否要求每条 cast 规则必须带「annotation 不可表达」证明？
4. **重复实现合并优先级**：§1 的 18 组里，先做哪 3 组？（建议 #1 globals、#5 literal、#10 registry 单点）
5. **CLASS_DIRS 迁移**：104 键迁注解会动 `structs/*.json`（写域大），是否单开卡？

## §6 复核命令与计数

```bash
# 硬编码总量
grep -rcE '0x[0-9A-Fa-f]{5,}' pipeline/gen --include='*.py'        # 83 文件 / 192 命中
# 表类
grep -rn 'CLASS_DIRS = {\|_PTR_RETURN_FUNCS = \|_C2664_RULES = {\|_CRT_ARG_TYPES = {\|_MACRO_CONFLICT_NAMES = \|ROUTED_BATCH0_NAMES = \|_KNOWN_DECL = {' pipeline --include='*.py'
# 重复实现（示例）
grep -rn 'def merge_globals\|def generate_globals_cpp\|def _fix_typed_fnptr_calls\|def is_literal_only_global' pipeline --include='*.py'
# 掩盖点
grep -rn 'P-A9\|sig_inferred\|_phantom_ctor_should_skip\|_GLOB_ARRAY_FIX\|_KNOWN_DECL = {' pipeline --include='*.py'
# 门禁
python3 pipeline/check_annotations.py 2>&1 | tail -1   # 0 new errors + 17 frozen(advisory), 52 warnings — PASS
```

**抽样复核**：§1#1/#5/#10、§2#1/#6/#7/#14、§3#1/#2/#10 共 10 条可按上面命令独立复核；其余行号随重构漂移，以同命令重取为准。

## §7 边界

- 只新增本 doc；`pipeline/**`、`data/annotations/**`、`asm/**` 零改动。
- `git status --porcelain` 本卡仅 `?? docs/audit/2026-12-08-pipeline-full-audit.md`（其他 M/?? 属在途卡）。

## §8 附录 A：重复实现逐条说明（18 组）
1. **data.merge_globals** ↔ **emit_headers.generate_globals_cpp** — 重复：同一职责；合并建议：并入同一合并函数；cpp 侧只消费；风险：曾因两侧对 []/字符串判据分叉出 C2117（#574）。
2. **emit_headers 内联 _PmfToInt** ↔ **stage5_fixup._PMF_HELPER** — 重复：同一职责；合并建议：模板文本单点化；风险：两份模板若签名漂移 → 同 TU 冲突。
3. **_fix_typed_fnptr_calls** ↔ **_C2664_RULES** — 重复：同一职责；合并建议：合并为「声明形优先、名字表兜底」；风险：同文件两 pass 顺序敏感。
4. **_C2664_RULES** ↔ **_CRT_ARG_TYPES** — 重复：同一职责；合并建议：CRT 实参表只留一份；风险：同函数两答案会互相覆盖。
5. **is_literal_only_global** ↔ **P-A9 无界化** — 重复：同一职责；合并建议：判据统一到 literal_globals；风险：P-A9 单独改曾造 C2117。
6. **check._member_at_or_nested** ↔ **global_overlap.member_at_offset** — 重复：同一职责；合并建议：抽 member_path()；风险：两处递归深度不同（#473）。
7. **check_member_extent.norm_offset** ↔ **check_annotations._norm_offset** — 重复：同一职责；合并建议：已抽 annotation_view.normalize_offset；风险：#266 修一漏一。
8. **_phantom_ctor_should_skip** ↔ **reattrib G3** — 重复：同一职责；合并建议：统一到 registry.method_shape；风险：幻影判据两处。
9. **dtor_intent.resolve_dtor_intent** ↔ **emit_headers dtor 分支** — 重复：同一职责；合并建议：发射侧只读 intent；风险：唯一源律靠约定。
10. **emit_headers.parse_signature** ↔ **registry.method_signature** — 重复：同一职责；合并建议：registry 外禁止直接 parse；风险：#501 只收敛了三条路径。
11. **annotation_view.sm_text** ↔ **emit_headers 顶部别名** — 重复：同一职责；合并建议：删别名；风险：别名绕过单读点审计。
12. **generate_globals** ↔ **generate_globals_cpp** — 重复：同一职责；合并建议：见 #1；风险：两个初值解析器。
13. **stage3 lvar 去重** ↔ **stage5 stale-lvar** — 重复：同一职责；合并建议：合并声明表裁决；风险：一个保首一个保末。
14. **_fix_574_absolute_memory** ↔ **_fix_568_ptr_store_to_char** — 重复：同一职责；合并建议：统一 store 形→类型表；风险：文本 pass 叠加顺序敏感。
15. **_fix_572_overloaded_pmf** ↔ **_fix_531_explicit_this_calls** — 重复：同一职责；合并建议：合并按 PMF 类型判；风险：#572 负结果，默认关。
16. **_fix_c2440_casts** ↔ **两个 c2440 pass** — 重复：同一职责；合并建议：收敛单 pass+规则表；风险：三 pass 顺序决定结果。
17. **emit_cpp include 逻辑** ↔ **emit_headers 前向声明** — 重复：同一职责；合并建议：抽 symbol_headers()；风险：同符号两处判据。
18. **asm_diff --obj 归一** ↔ **asm_v5 --cod 归一** — 重复：同一职责；合并建议：单归一器+测试；风险：58/0 vs 44/14（#532）。

## §9 附录 B：硬编码逐条判定（26 组）
1. `collect.py:21 CLASS_DIRS` — 规模 104 键；判定 **迁 schema dir**；理由：类目录是数据。
2. `stage5:813 _PTR_RETURN_FUNCS` — 规模 4；判定 **保留**；理由：与签名表同源。
3. `stage5:2358 _C2664_RULES` — 规模 19；判定 **迁注解**；理由：实参类型可由 sig_model 派生。
4. `stage4:2087 _CRT_ARG_TYPES` — 规模 13（2 死）；判定 **保留**；理由：平台原型。
5. `emit_headers:66 _MACRO_CONFLICT_NAMES` — 规模 10（1 用）；判定 **保留**；理由：平台宏冲突。
6. `reattrib:44 ROUTED_BATCH0_NAMES` — 规模 28+2（5 死）；判定 **迁 plan**；理由：路由名单属 plan。
7. `check_annotations:1735 _KNOWN_DECL` — 规模 8（全死）；判定 **删**；理由：declaration_only 全库 0。
8. `hardcode_policies.json` — 规模 26 行；判定 **保留**；理由：规则名非符号。
9. `data.py:989-992 RDATA 区间` — 规模 2 常量；判定 **保留**；理由：PE section。
10. `export_full.py:132-136 起止` — 规模 4 VA；判定 **保留**；理由：PE section。
11. `stage4:112/125 地址范围` — 规模 2；判定 **保留**；理由：PE section。
12. `emit_cpp:349-355 前缀判据` — 规模 3；判定 **保留**；理由：编译产物命名。
13. `emit_headers:5155-5159 地址范围` — 规模 2；判定 **保留**；理由：PE section。
14. `emit_headers:585 _GLOB_ARRAY_FIX` — 规模 运行期；判定 **保留**；理由：annotation 驱动。
15. `stage5:2922 MEMORY/_E` — 规模 2 正则；判定 **保留**；理由：Hex-Rays 语法。
16. `stage5:2245 stale lvar` — 规模 1 pass；判定 **保留**；理由：decomp 局部类型。
17. `stage5:4869/4904 568 规则` — 规模 2 pass；判定 **保留**；理由：语法形态。
18. `stage5:4758 572 PMF` — 规模 1 pass（默认关）；判定 **待定**；理由：负结果。
19. `stage5:4790 531 显式 this` — 规模 1 pass；判定 **保留**；理由：ABI 形态。
20. `emit_headers:1534 幻影 ctor` — 规模 1 函数；判定 **保留**；理由：#566 已验证。
21. `emit_headers:5670 P-A9` — 规模 1 处；判定 **需拍板**；理由：掩盖尺寸。
22. `stage3 lvar 保末条` — 规模 1 函数；判定 **保留**；理由：#571 两态。
23. `check FROZEN 清单` — 规模 17 frozen；判定 **保留**；理由：门禁机制。
24. `stage5:5056 561 buckets` — 规模 1 pass；判定 **保留**；理由：位型中转。
25. `emit_headers:5223 P-A9c 转义` — 规模 1；判定 **保留**；理由：VC6 转义坑。
26. `tables.py:6 已删表` — 规模 0；判定 **删（完成）**；理由：#248 迁移。

## §10 附录 C：掩盖判定逐条（15 处）
1. `emit_headers:5670 P-A9` — 行为：char[N]→char[]；被掩盖：数组真实尺寸；证据：g_EffTable sizeof C2070（#574）；byte_583A1C 加界 C2117；判定：**部分掩盖**。
2. `emit_headers:3677 #571 签名回落` — 行为：占位签改用 decomp；被掩盖：params 列表；证据：CEffModel void() vs 3 参 C2511 → 翻；判定：**修正**。
3. `emit_headers:1534 #566 幻影 ctor` — 行为：不发射无体 ctor；被掩盖：methods 里的 ctor；证据：??0UIWnd unresolved 985→974；真 ctor 仍在；判定：**按证据抑制**。
4. `stage5:2245 #408 stale lvar` — 行为：指针局部当整型；被掩盖：局部声明；证据：SaleUI 35→3；L1 不变；判定：**decomp 错误**。
5. `stage3 #571 lvar 去重` — 行为：保末条类型；被掩盖：首条类型；证据：PAL3 char 槽 C2440 → 翻；判定：**decomp 矛盾**。
6. `emit_headers:5275 _GLOB_ARRAY_FIX` — 行为：用注解尺寸；被掩盖：反向读注解；证据：g_EffTable[370720]；非 sizeof 仍无界；判定：**修复 P-A9**。
7. `stage5:2587 c2440 casts` — 行为：按目标补 cast；被掩盖：成员/参数类型；证据：大量 C2440 被 cast 消；曾误伤 C2100；判定：**可能掩盖**。
8. `stage5:4758 572 PMF` — 行为：先 cast 再 _PmfToInt；被掩盖：重载选择；证据：C2914→C2440；默认关；判定：**负结果**。
9. `stage5:4790 531 显式 this` — 行为：Cls::M(ptr)→ptr->M；被掩盖：首参类型；证据：修 135 条中部分；AST 分支误伤 7 条；判定：**部分掩盖**。
10. `check:1735 _KNOWN_DECL` — 行为：跳过校验；被掩盖：声明缺失；证据：8 条全死；置空无变化；判定：**死规则**。
11. `stage4:2087 CRT 表` — 行为：按表 cast；被掩盖：函数签名；证据：两死键 MessageBoxW/_mbschr；判定：**平台表**。
12. `stage5:2922 574 绝对地址` — 行为：MEMORY/_E 改写；被掩盖：Hex-Rays 伪名；证据：UITabCtrl 3→0；_E68 首版错映射 0x68；判定：**伪名→真地址**。
13. `data.py:554 plan 查询` — 行为：plan 覆盖 methods；被掩盖：已声明方法；证据：_Cls_N 泄漏；plan 解排 2 单元翻；判定：**plan 优先**。
14. `emit_cpp 自由函数后缀` — 行为：无头时发 X_1；被掩盖：类成员归属；证据：UIFrameContainer_2 6→0；再出现即泄漏；判定：**归属缺失**。
15. `stage5:5056 561 位型` — 行为：比较补 cast；被掩盖：成员类型；证据：ok205→212；+4*i 被 Human 否决；判定：**可能掩盖**。

## §11 独立复核清单（20 条）
- [ ] 1. 打开 `emit_headers:5670 P-A9` 原文，确认 §3 表所述行为与其一致。
- [ ] 2. 打开 `emit_headers:3677 #571 签名回落` 原文，确认 §3 表所述行为与其一致。
- [ ] 3. 打开 `emit_headers:1534 #566 幻影 ctor` 原文，确认 §3 表所述行为与其一致。
- [ ] 4. 打开 `stage5:2245 #408 stale lvar` 原文，确认 §3 表所述行为与其一致。
- [ ] 5. 打开 `stage3 #571 lvar 去重` 原文，确认 §3 表所述行为与其一致。
- [ ] 6. 打开 `emit_headers:5275 _GLOB_ARRAY_FIX` 原文，确认 §3 表所述行为与其一致。
- [ ] 7. 打开 `stage5:2587 c2440 casts` 原文，确认 §3 表所述行为与其一致。
- [ ] 8. 打开 `stage5:4758 572 PMF` 原文，确认 §3 表所述行为与其一致。
- [ ] 9. 打开 `stage5:4790 531 显式 this` 原文，确认 §3 表所述行为与其一致。
- [ ] 10. 打开 `check:1735 _KNOWN_DECL` 原文，确认 §3 表所述行为与其一致。
- [ ] 11. `grep -n` 复核 `collect.py:21 CLASS_DIRS`，确认规模与处置判定仍成立。
- [ ] 12. `grep -n` 复核 `stage5:813 _PTR_RETURN_FUNCS`，确认规模与处置判定仍成立。
- [ ] 13. `grep -n` 复核 `stage5:2358 _C2664_RULES`，确认规模与处置判定仍成立。
- [ ] 14. `grep -n` 复核 `stage4:2087 _CRT_ARG_TYPES`，确认规模与处置判定仍成立。
- [ ] 15. `grep -n` 复核 `emit_headers:66 _MACRO_CONFLICT_NAMES`，确认规模与处置判定仍成立。
- [ ] 16. `grep -n` 复核 `reattrib:44 ROUTED_BATCH0_NAMES`，确认规模与处置判定仍成立。
- [ ] 17. `grep -n` 复核 `check_annotations:1735 _KNOWN_DECL`，确认规模与处置判定仍成立。
- [ ] 18. `grep -n` 复核 `hardcode_policies.json`，确认规模与处置判定仍成立。
- [ ] 19. `grep -n` 复核 `data.py:989-992 RDATA 区间`，确认规模与处置判定仍成立。
- [ ] 20. `grep -n` 复核 `export_full.py:132-136 起止`，确认规模与处置判定仍成立。

## §12 附录 D：原文摘录（生成时点，供独立复核）

```text
### pipeline/gen/stages/collect.py:21
21: CLASS_DIRS = {
22:     # Combat system
23:     'CCBSystem': 'Combat', 'CCBRoleState': 'Combat', 'CCBStage': 'Combat',

### pipeline/gen/stages/stage5_fixup.py:813
813: _PTR_RETURN_FUNCS = frozenset((
814:     'operator new', 'GetDlgItem', 'malloc', 'calloc',
815: ))

### pipeline/gen/stages/stage5_fixup.py:2358
2358: _C2664_RULES = {
2359:     'PtrArray::SetAt': (0, 'int'),
2360:     'RoleSystem::GetPosition': (0, 'addr'),

### pipeline/gen/stages/stage4_substitution.py:2087
2087: _CRT_ARG_TYPES = {
2088:     'MessageBoxA': {2: 'const char *'},
2089:     'MessageBoxW': {2: 'const unsigned short *'},

### pipeline/gen/stages/emit_headers.py:66
66: _MACRO_CONFLICT_NAMES = {'CreateDialog', 'CreateWindow', 'DestroyWindow',
67:                          'LoadMenu', 'LoadBitmap', 'LoadImage', 'LoadCursor',
68:                          'PostMessage', 'SendMessage', 'DefWindowProc'}

### pipeline/gen/reattrib.py:44
44: ROUTED_BATCH0_NAMES = frozenset([
45:     'ClearActionArrays', 'ClearActionFlags', 'ClearAllActions', 'ClearAllocBuffers',
46:     'ClearModelFlag', 'ClearPathBuffer', 'CountAttackSequences', 'Create__ovl_1_0',

### pipeline/check_annotations.py:1735
1735:     _KNOWN_DECL = {('AStarPathFinder', '0x00401030'),
1736:                    ('PalScriptAnimTimer', '0x00438e90'),
1737:                    ('PalScriptBlendTimer', '0x00434d50'),

### pipeline/gen/stages/emit_headers.py:1534
1534: def _phantom_ctor_should_skip(method, cls, addr, bodies_norm):
1535:     """[#566] 两判据：method==cls（ctor）且 addr 无真体（bodies_norm）。缺一不可。"""
1536:     if not method or method != cls:

### pipeline/gen/stages/stage5_fixup.py:2245
2245: def _fix_stale_pointer_lvar(code):
2246:     """[#408] Hex-Rays 在 union 双视图注解后仍把局部判成整数指针（如 `_DWORD *v36`），
2247:     但其唯一赋值来自 `...dword[N]`（unsigned int）且无解引用/取址/成员访问 ⇒ 是

### pipeline/gen/stages/stage5_fixup.py:2922
2922: def _fix_574_absolute_memory(code, ctx):
2923:     """[574] Hex-Rays 绝对地址伪名：MEMORY[addr]=v -> *(_DWORD *)(addr)=v；_E68(x) -> ((void (__cdecl *)(void *))0xE68)(x)。env PAL3_ENABLE_574_ABS=1（默认关）。"""
2924:     import os as _os

### pipeline/gen/stages/stage5_fixup.py:4758
4758: def _fix_572_overloaded_pmf(code, ctx=None):
4759:     """#572: `_PmfToInt(&Cls::M)` 当 M 是重载名时模板实参歧义(C2914) →
4760:     先显式 cast 再取位（默认关：见 #572 doc 负结果）。env PAL3_ENABLE_572_PMF=1。"""

### pipeline/gen/stages/stage5_fixup.py:4790
4790: def _fix_531_explicit_this_calls(code):
4791:     """[531] 文本级修复：含 __asm 的函数 tree-sitter 解析失败，AST 转换到不了。
4792:     把 `Cls::M(指针表达式, rest)` 改 `((Cls *)(EXPR))->Cls::M(rest)`。

### pipeline/gen/stages/stage5_fixup.py:5056
5056: def _fix_561_buckets(code):
5057:     """C2109/C2297/C2675 family generic fixes (batch #561)."""
5058:     if os.environ.get('PAL3_DISABLE_561_BUCKETS') == '1':

### pipeline/gen/stages/emit_headers.py:5670
5670:         # P-A9 (2026-11-09): char 数组 extern 无界化——IDA 尺寸注解未计 NUL
5671:         # (extern char byte_583A1C[3] vs 定义 " %s"=4字节 → C2117 ×11 实证)。
5672:         # extern 数组声明不分配存储,无界 [] 合法;sizeof 依赖全树零命中(已验证)。

### pipeline/gen/stages/emit_headers.py:5275
5275:                 _GLOB_ARRAY_FIX[_nm] = _m.group(1)
5276:     except Exception:
5277:         pass

### pipeline/gen/literal_globals.py:37
37: def is_literal_only_global(name, literals, referenced=None, info=None):
38:     """len 的名字只用于字面量替换、且无代码引用 ⇒ True（可跳过声明与定义）。"""
39:     if not literals:

### pipeline/gen/data.py:281
281: def merge_globals(export_globs, ann_globs, referenced_names=None):
282:     """合并导出 globals 与注解 globals 的单一消费视图。
283: 

### pipeline/gen/global_overlap.py:36
36: def member_at_offset(store, type_name, offset):
37:     """返回 (member_path, member_type) 或 None；member_path 形如 '.m' 或 '.m.x'。"""
38:     members = store.struct_members.get(type_name) or {}

### pipeline/check_annotations.py:380
380: def _member_at_or_nested(structs, cls, off, depth=0):
381:     """[#473] owner 的 offset 是否可由成员或**基类子对象**成员解释（单源 bases/offset）。
382: 

### pipeline/ida/export_full.py:132
132: TEXT_START = 0x00401000
133: TEXT_END = 0x005695D0
134: 

```
