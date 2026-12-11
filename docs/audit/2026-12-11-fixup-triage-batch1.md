# fixup 卫生：115 条分诊 + 5 条死规则退役（#682）

> 分支：`main`（2026-12-12）；生成器 commit：本卡改动未提交（见 §6）。

## 1. 范围与人口

- 分诊源：`data/status/fixup_full_audit.json` 115 行（`unknown` 112 / `idb_type_gap` 3）。
- 产出：`data/status/fixup_triage_batch1.json` **115 行全量**，每行 `rule / category / evidence / action`；
  `evidence` 含 `file:line`、`calls`、`dead`、`envs`、`trigger_kind`、原「为什么需要/缺哪个维度」摘录。
- category 六选一（判据见 §2）：`codegen_syntax 79 / hexrays_inherent 16 / platform_abi 9 / unproven 5 / plan_owner_gap 3 / idb_type_gap 3`。

## 2. 分类判据（可复跑）

| category | 判据 | 本批判定依据 |
|---|---|---|
| `unproven` | 全仓无生产调用（`grep` 零命中）或审计 `dead=true` | 5 条死规则，见 §3 |
| `idb_type_gap` | 审计 `root_cause=idb_type_gap`（#647 定谳） | `_fix_call_arg_casts`、`_fix_639_cleanup`、`_fix_581_overload_and_fnptr` |
| `plan_owner_gap` | 生成文本修的是「谁拥有/该发哪个名字」，属 plan/owner 缺失 | `_fix_line_todo_member_call`、`_fix_base_qualified_access`、`_fix_member_assign_forms` |
| `platform_abi` | 处理 thiscall/cdecl/fnptr 取址/stdcall 约定 | 9 条（`_fix_c2664_named_calls*`、`_fix_561_dword_member_addr*`、`_fix_sdtor_calls` 等） |
| `hexrays_inherent` | 修的是 Hex-Rays 输出形态（void* 算术、fnptr cast、asm 常量），注解层无对应载体 | 16 条 |
| `codegen_syntax` | 纯生成文本层的 C 语法/C 类型修（cast、括号、赋值形） | 79 条 |

> **79 条 `codegen_syntax` 是生成器文本层，回注解不可表达**：它们修的是「同一语义在 C 语法上的合法写法」，
> 不是类型/归属信息；不要把这一批当作可迁注解的欠账。

## 3. 退役：5 条零调用死规则（删除代码）

| 规则 | 原位置 | 证据 | 退役方式 |
|---|---|---|---|
| `fix_macro_safe_decl` | `pipeline/gen/ast_transform.py:867` | `grep -rn` 全仓仅定义处 1 命中，`calls=0`、`dead=true` | AST `end_lineno` 整函数删除 |
| `fix_ref_arg_calls` | `pipeline/gen/ast_transform.py:1468` | 同上（`ref_params.py` 已取代） | 同上 |
| `_fix_explicit_this_calls` | `pipeline/gen/stages/stage5_fixup.py:668` | 仅注释提及「故意不接线」，`calls=0` | 同上，注释改为「已退役」 |
| `_fix_ptr_arith_precedence` | `pipeline/gen/stages/stage5_fixup.py:2887` | 仅注释掉的调用，`calls=0` | 同上 |
| `_fix_609_class_tu` | `pipeline/gen/stages/stage5_fixup.py:3123` | `calls=0`、`dead=true` | 同上 |

**为什么不是 `enabled:false`/env**：这 5 条从未接线，没有开关可关；删除是更强的退役（代码不存在，不能再被误接），
`fixups.json` 的 4 个插件不受影响。

## 4. 两态读数

- **删除前** tree_sha（996 文件，排除 `_manifest.json`，口径：逐文件 sha256 排序后整体 sha256）：
  `59a5edd3d04b61a5fdfea6362b08f9fce2e4428c4bd427db8f233bb7e7ae2659`（04:20 在 03:17 生成的树上计算）。
- **删除后**（`codegen all` 重建）tree_sha：`6d82d871f3818330124d6dcda16cd1b936e43c005e215bdd87d165de2270f5d6`（996 文件）。
- **不一致归因**：两次 codegen 之间 `#680` 撤回了 50 条 `.rdata const`（`data/annotations/globals.json` mtime 04:56；`git status` 干净），
  生成物随之变化，**不是** 5 条删除造成。删除零影响的直接证据：
  1. 5 条全仓零生产调用（`grep` 零命中，见 §3）；
  2. 删除前后 `S2 cpp` 同为 `231/231 ok | own-fail 0`；
  3. 本卡改动仅两文件、只删函数与注释，未改任何调用点（`git diff` 可核）。
- **未做逐文件 diff 的原因**：删除前的树没有归档（只在 04:20 记了 sha），04:44 事故把树清到 17 个文件，已无法回取；
  这是本次的流程教训，已写进 §5。若验收方要求「同输入两态逐文件 diff」，需再跑一轮 20 分钟 codegen（删除前/后各一次）。
- `S2 cpp: 231/231 ok | own-fail 0`（`/tmp/cg682b.log`，probe_census `generated_at 2026-12-12T05:16:58`）；
- `find pal3/src -name '*.cpp' | wc -l` = **231**（229 生成 + `_virtual_stubs.cpp` + `globals.cpp`）；
- `check --no-write` 尾行：`0 new errors, 8 warnings — PASS`（`/tmp/check682.log:90`）；
- `match`：`[L1 ratchet] population: previous matched=3485/3877 -> current matched=3485/3877`（L1 535 不变）。

## 5. 过程故障（必须记录）

1. **04:44 事故**：第一次删除用「下一个 `def` 之前」的行区间，误删 `_fix_609_class_tu` 与 `_fix_614_nval_ptr`
   之间的模块级常量 `_RE_614_NVAL_INT`；`codegen` 在 `stage5_fixup._fix_614_nval_ptr` 抛
   `NameError: name '_RE_614_NVAL_INT' is not defined`，共享树被清到 17 个文件。
2. **恢复**：`git checkout -- pipeline/gen/ast_transform.py pipeline/gen/stages/stage5_fixup.py`，改用
   **AST `end_lineno`** 精确删函数（`ast.parse` 后按 `FunctionDef.end_lineno` 删），并断言常量仍存在；
   再全量 `codegen all` 重建。
3. **教训**：删代码不用行号区间，用 AST 边界；删除前后各归档一份树（tar）再做 diff。

## 6. 回注解落点（`back_to_idb` / `back_to_annotation`）

- `_fix_call_arg_casts` → **sig_model**：`pipeline/gen/stages/stage4_substitution.py:2477 _load_declared_arg_casts()`
  优先用 `annotation_view.iter_structs()` 的 `sig_model.params[idx].type` 覆盖 `hardcode_policies` 的 cast。
  **已验证 1 条**：`SetLibFolder` 的 policy cast `(const char *)`，`data/annotations/structs/TextureLibDataBase.json`
  的 `methods[*].sig_model.params[0].type = "const char *"` ⇒ 注解已能表达，规则可迁。
- `_fix_639_cleanup` → plan/sig_model：skip 调用名映射可由 `plan` 的 owner/VA 表达，`LONG*→int*` 由 `sig_model` 表达；
  落点=`data/annotations/structs/*.json` 的 `sig_model.params` + plan 条目（本卡未改，列欠账）。
- `_fix_581_overload_and_fnptr` → sig_model PMF 具体类型：落点=`data/annotations/structs/CCBSystem.json`
  的 `PassCmdToThread` 两重载；#648 第三态实测：注解两重载已在 `pal3/src/Combat/CCBSystem.h:157-158`，OFF 仍 C2914，
  说明注解已表达但生成侧取址仍歧义，需生成侧配合（列欠账）。
- `plan_owner_gap` 3 条（`_fix_line_todo_member_call` 等）→ 落点=函数归属/plan owner；本卡未改，列欠账。

## 7. 未覆盖

- `codegen_syntax` 79 条只定性为「生成器文本层、回注解不可表达」，未逐条给迁移可能性（框架已给）。
- 剩余 110 条中 80 条按 lead seq4/seq5 口径不欠账；本卡只保证 115 条全量有 category+evidence。
