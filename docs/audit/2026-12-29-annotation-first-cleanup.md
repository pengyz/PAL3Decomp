# 2026-12-29 annotation-first 清理审计

依据用户 m65879/m65882：禁止“按函数名在 stage5 改生成源码”的脏实现；所有类似修复必须
回到 annotation / 通用类型机制，或者作为 A 类 schema 缺口明确登记。

## 已清理（本批）

### 删除的四张函数级表（stage5_fixup.py）

| 表 | 原函数 | 处理 |
|---|---|---|
| `_UNSIGNED_TRUTHY_BY_METHOD` | `_fix_unsigned_truthiness` | 删除；对应测试 `tests/test_unsigned_truthiness_fixup.py` 删除 |
| `_CONST_FOLDED_GLOBALS_BY_METHOD` | `_fix_const_folded_globals` | 删除；对应测试 `tests/test_const_folded_globals_fixup.py` 删除 |
| `_NEAR_MATCH_CONDITIONS_BY_METHOD` | `_fix_near_match_conditions` | 删除；对应测试 `tests/test_near_match_conditions.py` 删除 |
| `_BOOL_RETURN_FORMS_BY_METHOD` | `_fix_bool_return_forms` | 删除；对应测试 `tests/test_bool_return_forms.py` 删除 |

### 删除的 PMF 目标级表（stage5_fixup.py）

- `_PMF_UNSAFE_TARGETS`
- `_PMF_FREE_HELPER_TARGETS`
- `_PMF_MI_LOW4_TARGETS`

PMF 安全判定统一走 annotation catalog：唯一同名方法、非 ctor/dtor、非虚、无
`bases>1` 限制（MI 方法的低 4 字节 PMF 代码地址同样由 `_PmfToInt` union 读取）。
`_PASS_CMD_SITE_TABLE`/`_PASS_CMD_SIGNATURES` 保留：PMF 重载目标信息不在
`annotation_schema.json` 可表达范围内，属 A 类 schema 缺口（当前 14 处 PassCmdToThread）。

### 迁移到 annotation / 通用机制

- `data/annotations/globals.json`：26 个常量全局加 `volatile`（5 个 `const volatile float`，
  21 个 `volatile int`），避免 Hex-Rays 折叠；`pipeline/type_resolver.py` 支持 volatile
  前缀；`pipeline/gen/sig_resolve.py` 对数组起始成员返回 `.field[0]`。
- `pipeline/gen/stages/stage5_fixup.py`：新增通用 `_fix_et_assign`，删除 volatile 全局
  触发的 `_ETn = g_...;` 伪寄存器赋值（`_ETn` 为 `0` 宏；真实 x87 指令在 asm 块）。
- `data/annotations/structs/CCBControlWindow.json`：新增 `0xB0 m_bMainStateFlag`（bool），
  证据 A：`CCBUI::GetMainStateFlag` 0x00518b20 读 `m_pMain+0xB0`；ev_0652。
- `data/annotations/structs/UI3DModelNode.json`：`0x60 m_fRotationAccum` `int→float`，
  证据 A：`0x004b7b60` x87 `fld/fadd [ecx+0x60]/fst/fstp`；ev_0653。

## 验证

- worktree `/tmp/pal3_wt_effectpass`（HEAD `6f97bc010`；Python 3.10）完整 loop：
  S2 **249/249**、errors **0**、link 0；**L1 1492→1445（−47，0 新增）**、
  matched 4406/4726。47 个丢失函数恰为四张被删表处理的函数；match ratchet 保持旧基线，
  归档 detail `data/status/archive/s4_diff_detail_regressed_20261229T155119.json`。
- 通用 PMF 清理后的 `--skip-ida-if-fresh` loop：S2 249/249、errors 0、L1 仍 1445、
  0 新增；codegen 327.2s / probe 269.0s / match 164.9s。
- 相关测试：117 passed, 3 skipped；`python3 pipeline/cli.py check` PASS（0 new errors,
  7 warnings）。
- 证据：ev_0652（CCBControlWindow 字段）、ev_0653（UI3DModelNode 字段）、ev_0654（清理与 L1 代价）。

## 仍存在的函数级/硬编码债务（全量审计入口）

1. `stage5_fixup.py` 的 `_PASS_CMD_SITE_TABLE` / `_PASS_CMD_SIGNATURES`：PMF 重载逐站点表，
   A 类 schema 缺口（无 PMF overload/site annotation 位）；不是本批新增，未删除以避免
   重新引入 C2440/C2664。
2. `pipeline/gen/fixups/fixups.json`：`c2664_named_calls` 20 条、`ptr_return_funcs` 4 条、
   `dword_member_addr_561` 1 条；均为既有 C 类/未知 proof_status，代码在
   `pipeline/gen/fixups/plugins.py`。
3. `docs/audit/2026-12-09-fixup-audit.md` 记录的 89 个 stage5 fix 函数：
   A 12+4、B 43（该回 annotation）、C 34+20；本批只删除了由上一批新增的四张表，
   其余 B/C 债务仍在，需逐条按 annotation 补齐或显式删除。
4. 注意：`_PASS_CMD_SITE_TABLE` 之外，`fixups.json` 的 C2664 规则会影响大量 partial 函数；
   删除前必须确认 annotation 已承载对应参数/返回类型，否则会引入编译错误。

## 结论

本批完成了用户指出的“函数级源码改写表”清理：4 张最近新增表 + 3 张失效 PMF 目标表已删除，
迁移路径以 annotation 字段/类型 + 通用类型机制为主；S2 与编译错误已恢复全绿。
L1 主动回退 47 是移除脏实现的直接代价，需主库权威 loop 后显式接受或继续 annotation 迁移。
