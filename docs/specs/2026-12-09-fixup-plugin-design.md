# fixup 插件体系设计（首版，不接线）

> 依据 #621 全量审计（89 条 stage5 + 24 条其它 gen，A16/B43/C54）与 #622 派工。
> 本文件只定契约与迁移路径，**不改任何实现**；#622 按此落骨架。

## 1. 目的与非目标

**目的**：把 `stage5_fixup.py` 里 89 个散落的 `_fix_*` 与 40 个 env 收成「可枚举、可开关、可验证、可留痕」的声明式插件；新增 pass 必须自证命中/不命中，不再靠读代码判断。

**非目标**：不改变现有改写顺序的语义；不把 B 类「该回注解」的规则永久化（B 类插件一律 `provisional`）；不引入动态加载（首版仍静态注册，避免导入期副作用）。

## 2. 插件模型

一个插件 = 一段**文本/结构改写**：`apply(ctx, code) -> code`，只做该插件声明的那一类改写，不做跨插件协调。调度器负责：按 stage/priority 排序、env 开关、异常隔离、命中计数、trace 落盘。

## 3. 接口字段（每个都写明为什么需要）

| 字段 | 类型 | 为什么需要 |
|---|---|---|
| `name` | str | 唯一 id；trace/配置/冲突引用都用它 |
| `doc` | str | 一句话说明「修什么伪影」；`--list-plugins` 直接打印 |
| `stage` | str `stage3/stage4/stage5` | 决定在哪个阶段调用；跨阶段顺序是硬约束（stage3 清洗→stage4 替换→stage5 修正） |
| `priority` | int | 同 stage 内的确定序；数字小先跑，避免「后写的往前插」 |
| `env` | str | 旧开关名兼容（`PAL3_DISABLE_*`/`PAL3_ENABLE_*`）；未配置时取 `default` |
| `default` | bool | 开关缺省；A 类 true，B 类 true 但 `provisional`，C 类 false |
| `layer` | str `A/B/C` | 审计分类；`provisional=B` 的插件在 trace 与 list 里标黄 |
| `scope` | str `line/function/file` | 决定 `verify` 的粒度与 trace 的 before/after 单位 |
| `apply` | callable | 实际改写；**必须无副作用**（不改 ctx/store，不写盘） |
| `verify` | callable `(ctx)->list[Assert]` | 插件自证：命中形态存在/不存在；失败即 fail-closed（见 §6） |
| `provenance` | dict | `{card, doc, evidence}`：哪张卡引入、审计 doc、反证读数；防重新考古 |
| `owner` | str | 后续维护人/卡；B 类迁移时找谁 |
| `conflicts` | list[str] | 显式声明与哪些插件互斥；启动期检测，不靠运行期撞车 |
| `tests` | list[str] | 命中/不命中两例的测试路径；`--check-plugins` 要求非空 |

## 4. 顺序、冲突与幂等

- 排序键：`(stage_order, priority, name)`；`stage_order = {stage3:0, stage4:1, stage5:2}`。
- 冲突检测：启动时建 `name→plugin` 与 `conflicts` 图；任一对同时 enabled ⇒ 硬错退出（不静默择一）。
- `requires`（可选）：声明「我必须在 X 之后」；与 `priority` 冲突时以 `requires` 为准并报错，避免靠数字猜依赖。
- 幂等：同一 `(code, ctx)` 跑两次结果必须一致；`--plugin-trace` 记录两次 sha，不一致标 `non_idempotent`。

## 5. 配置：`pipeline/gen/fixups.json`（完整示例，可直接实现）

```json
{
  "version": 1,
  "generated_from": "docs/audit/2026-12-09-fixup-audit.md",
  "plugins": {
    "_fix_c2440_ptr_to_ulong": {
      "enabled": true,
      "priority": 100,
      "layer": "B",
      "provisional": true,
      "provenance": {"card": "#486", "doc": "2026-12-04-pmf-cast-identifier-split.md", "evidence": "OFF/ON tree_sha 同 12b3888a…"}
    },
    "_declare_leaked_nval_locals": {
      "enabled": true,
      "priority": 110,
      "layer": "A",
      "provenance": {"card": "#528/#614", "doc": "2026-12-09-ccbsystem-ok.md", "evidence": "CCBSystem 7→0"}
    },
    "_fix_609_class_tu": {
      "enabled": false,
      "priority": 900,
      "layer": "C",
      "provenance": {"card": "#609", "doc": "2026-12-09-fail-units-triage.md", "evidence": "关开同读数 235/224/11，可删"}
    }
  },
  "env_aliases": {
    "PAL3_DISABLE_617_COMVAL": "_fix_617_com_value_locals",
    "PAL3_DISABLE_614_NVAL": "_declare_leaked_nval_locals"
  }
}
```

- 读取点唯一：`pipeline/gen/plugin_registry.py::load_config()`；缺文件 ⇒ 等价于全默认，但 `--list-plugins` 标 `CONFIG-MISSING`。
- 旧 env：`env_aliases` 把旧名映射到插件；`PAL3_DISABLE_X=1` ⇒ `enabled=false`（既有约定保留，迁移期不破脚本）。
- `PAL3_PLUGIN_TRACE=1` 打开逐插件留痕（见 §7）。

## 6. 失败语义（隔离）

| 情况 | 行为 |
|---|---|
| `apply` 抛异常 | 捕获、记 `error`、**跳过该插件继续**（fail-open）；trace 标 `apply_error`；不中断整树 |
| `verify` 返回失败 | 记 `verify_failed` 并 **fail-closed**：codegen 以非零退出（不让坏产物进树） |
| 命中 0 行 | 不算失败；trace `matches=0`；若插件声明 `min_matches` 且未达 ⇒ warn |
| 两个 enabled 插件冲突 | 启动期硬错，列出两条 provenance |
| 同一行被两个插件改 | 顺序确定（§4），trace 记 `touched_by` 列表；verify 各自复检 |

## 7. 留痕（隔离可审计）

`--plugin-trace` 或 `PAL3_PLUGIN_TRACE=1` 输出 jsonl（一次 codegen 一个文件，写 `data/status/plugin_trace_<ts>.jsonl`）：

```json
{"plugin":"_fix_c2440_ptr_to_ulong","stage":"stage5","priority":100,"enabled":true,"matches":37,"ms":12,"unit":"free_functions.cpp","sha_before":"…","sha_after":"…","touched_by":["_fix_c2440_ptr_to_ulong"]}
```

- 汇总 `--list-plugins` 打印：name/layer/default/enabled/matches(上次)/provenance。
- `--plugin-trace` 不改变树；只读运行，可对单文件跑（省时间）。

## 8. 迁移三步（与现有 env 的处置）

1. **骨架（#622）**：新增 `plugin_registry.py` + `fixups.json`；`--list-plugins`/`--plugin-trace`/`--check-plugins`；**不接线**，旧调用路径不动。
2. **搬 A 类 16 条**：逐条包成插件、接 `run_plugins('stage5', …)`；每条要求「命中/不命中两例」+ OFF/ON 树 sha 相同或按卡记录；旧 def 保留为 `apply` 实现，删 env 读取、改读 registry。
3. **B/C 处置**：B 类 43 条标 `provisional:true` 并在 provenance 挂「回注解」卡号；C 类 54 条 `enabled:false`；E3 等负结果（#609/#483/#572 实验件）直接删 def，`fixups.json` 留 `removed` 记录。

**env 兼容表**：迁移期 `env_aliases` 保留旧名；迁移完成后写 `docs/upgrade` 一行「旧 env 仍可用但等价于 registry」，二期再删。

## 9. 示例插件（2–3 个，标接线点）

```python
# pipeline/gen/stages/stage5_fixup.py（接线点：_run_inner 的 fixup 序列尾部）
@register(name="_declare_leaked_nval_locals", stage="stage5", priority=110,
          layer="A", default=True, scope="function",
          verify=lambda ctx: assert_no_undeclared("nVal"))
def _declare_leaked_nval_locals(ctx, code):
    """decomp 体引用 nValN 但 local_vars 无声明 ⇒ 函数体首补 int nValN;（#528/#614）"""
    return _declare_nvals(code, ctx.func_body)

@register(name="_fix_617_com_value_locals", stage="stage5", priority=120,
          layer="A", default=True, scope="function",
          verify=lambda ctx: assert_byte_view(ctx))
def _fix_617_com_value_locals(ctx, code):
    """IDirectInputDevice8 按值局部 ⇒ unsigned char + 位面取字节（#617）"""
    return _com_value_to_bytes(code)
```

接线点：`pipeline/gen/stages/stage5_fixup.py` 的 `_run_inner` 里现有 40+ 个直接调用，逐步替换为一次 `code = run_plugins("stage5", code, ctx)`；`pipeline/gen/codegen.py` 启动时 `load_config()` 并 `--list-plugins` 走同一 registry。

## 10. 测试契约

- 每个插件：命中样本改写形 + 不命中样本原样（`tests/test_plugin_<name>.py`）。
- registry：配置缺失/未知插件/冲突/旧 env 别名 4 例。
- trace：jsonl 字段齐全、`--plugin-trace` 不改树（前后 sha 同）。

## 11. 边界

本 doc 不接线、不新增模块；#622 实现时以 §3/§5/§6/§8 为准。审计全量清单与 B 类 20 条深判见 `docs/audit/2026-12-09-fixup-audit.md`。

## 3.1 与 #622 checklist 的字段对应（实现以这组为准）

| checklist 字段 | 本 doc 字段 | 说明 |
|---|---|---|
| `id` | `name` | 同一概念；实现用 `id` |
| `stage` | `stage` | stage3/4/5 |
| `applies_when` | `scope` + 可选 `verify` 前置 | 判定是否对该函数生效；缺省恒真 |
| `apply` | `apply` | `(ctx, code)->code` |
| `evidence` | `provenance` | 必填；缺 ⇒ 硬错 |
| `default_enabled` | `default` | 与 `enabled` 配置合并 |
| `on_error` | §6 表 | `skip`（fail-open）/ `fail_closed`（默认 A 类） |

## 3.2 骨架已落（#622）

- `pipeline/gen/fixups/registry.py`：`Plugin`、`register`、`load_config`、`run_plugins`、`fixup_hits.json` 写盘；未知 id/缺 evidence/未知 stage 硬错。
- `pipeline/gen/fixups/plugins.py`：`_skeleton_noop`（默认关）。
- `pipeline/gen/fixups/fixups.json`：唯一开关面（当前全关）。
- `tests/test_fixup_plugin.py`：6 passed（未知 id、缺 evidence、skip 继续、fail_closed 抛出、hits 落盘、默认关不跑）。
- 接线点：`stage5_fixup._run_inner` 末尾 `run_plugins('stage5', code, ctx)`；配置全关 ⇒ 生成树逐字节不变（两态 tree_sha 见 #622 提交证据）。

## 11. 最小实现（#628）

三条 stage5 特化已迁入插件，`hook_only=True`（只在原 pass 位置由 `run_one` 调用，不参与 `run_plugins` 的整 stage 遍历，避免二次执行）：

| 插件 id | 迁移内容 | 数据面 |
|---|---|---|
| `c2664_named_calls` | `stage5_fixup._C2664_RULES` 规则表 + `_fix_c2664_named_calls_impl` | `fixups.json` `plugins.c2664_named_calls.data.rules` |
| `dword_member_addr_561` | `stage5_fixup._fix_561_dword_member_addr_impl` | 无数据，纯 pass |
| `ptr_return_funcs` | `stage5_fixup._PTR_RETURN_FUNCS` 名单 | `plugins.ptr_return_funcs.data.names` |

加载器新增：`run_one(id, ctx, code)`（原位置执行 + `PAL3_FIXUP_DRY_RUN=1` 只统计不改写）、`plugin_data(id)`（配置唯一数据面）、`flush_hits()`（整单元一次写 `data/status/fixup_hits.json`，`PAL3_FIXUP_TRACE=1` 才记）。配置非法（未知 id/缺 evidence/非法 stage）仍硬错。

**等价性（冻结输入）**：OFF（`PAL3_DISABLE_628_PLUGINS=1` 走旧路径）与 ON 各一次全量 `codegen all`，`tree_sha` 均 **`f43c0c15bc55e9dcb52a0711cbe6b15369fe1c88fb721c5435543bb5b15bab9f`**（925 文件、排除 `_manifest.json`）。`probe`：`230 / ok 220 / fail_own 10 / sum 25`；`check`：`0 new errors, 8 warnings — PASS`。

`codegen rc=1` 归因：`compile_regression` 对 2026-11-27 旧基线（160/204）报 `UICursor.cpp` 1 个文件「回归」，`link_probe` 对旧基线报未解析增长；两者与本次迁移无关（OFF/ON 树逐字节相同），属既有陈旧基线噪声。

**单测**：`tests/test_fixup_migration.py` 5 条（严格 schema、3 插件注册/启用、wrapper==impl、561 wrapper、dry-run 不改写）+ 既有 19 条（c2664/561/骨架），共 24 passed。
