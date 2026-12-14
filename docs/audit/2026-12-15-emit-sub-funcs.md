# #767 `collect.py` 跳过 `sub_` 体是否导致 140 条未解析：两态验证

## 0. 结论

**C：不做（不默认开）**。`PAL3_EMIT_SUB_FUNCS=1` 保留为实验开关（默认关），不进入默认生成路径。

- ON 态比 OFF **全面更差**：`S2 230/231`、`unresolved 293→422`、`matched 3489/3861 → 3488/3677`。
- 人口上限本来只有 40 条（140 条 `?sub_` 里 40 条有非空 decomp 体），ON 只消掉 15 条却新增 145 条 ⇒ net +130，级联来自被消掉的 15 条体的调用。
- 结构性否证：命名铁律禁止 `sub_` 入源码（#722 已按此只做 `nullsub` 清理；`sub_` 定义即便发射也是临时实验名）。实测 `check` 在 ON 态报 `0 new errors, 8 warnings — PASS`（N12 未拦到这些自由函数），所以「N12 会拦」不能作为实测理由；真正的否证是命名政策 + 收益为负。
- 97 条「无 decomp 文件」是另一个问题（被引用却没进导出面），不在本卡，lead 另开卡。

**实验前后必须**备份并还原：`data/status/s4_baseline.json`、`data/status/s4_diff_detail.json`（ON 跑 `match` 会写坏它们）。本次 ON 快照为 `554 / 3488 / 2700`（mtime 03:05:53），已在本轮 OFF `match` 后回写为 `554 / 3489 / 2701`（symbols 3861 / matched 3489）。

## 1. 人口（`data/status/link_census.json` 292 条）

| 维度 | 数量 | 说明 |
|---|---|---|
| `?sub_` 未解析 | **140** | 符号 `?sub_XXXXXX@@...` |
| 有 `asm/pal3/decomp/*.json` | 43 | 3 条 `decompiled_c` 为空 |
| 有非空 `decompiled_c` 体 | **40** | ON 态最多能消 40 条的上限来源 |
| 无 decomp 文件 | 97 | 不在导出面（lead 另卡） |
| 零参 `YAHZZ` 型 | 100 | 其余带参 cdecl（`YAHH`/`YAHPAX`/`YAXPAX`…） |

明细：`data/status/sub_emit_population.json`（140 行，字段 symbol/va/cc/decomp/body/signature）。

## 2. 开关与两态读数

- 开关：`pipeline/gen/stages/collect.py` 的 `if name.startswith('sub_'):` 分支；`PAL3_EMIT_SUB_FUNCS=1` 时把该条按 decomp 体 append 到 `free_funcs`（不是声明），并打 `[#767] sub_ emit: N`；默认关时逐字旧行为。
- OFF = 当前 HEAD 行为（`/tmp/cg767off.log`、`/tmp/lp767off.log`、`/tmp/check767off.log`、`/tmp/match767off.log`）：

| 指标 | OFF（还原态） | ON（`/tmp/cg767on.log`、`/tmp/lp767on.log`、`/tmp/match767on.log`） |
|---|---|---|
| S2 | **231/231** | 230/231（−1） |
| units_linked | 231 | 230 |
| unresolved | **293** | **422**（+129） |
| L1 | 554 | 554 |
| matched/population | 3489/3861 | 3488/3677（population 缩 184） |
| check 尾行 | `0 new errors, 8 warnings — PASS` | 同 PASS |

## 3. 归因（差集）

- 对 HEAD 的 292 条：ON **消掉 15 条**（`?sub_420730`/`4B9E50`/`41FA90`/`4CD3A0`/`4C5FA0`/`53D460`/`4206F0`/`4CCDA0`/`495CA0`/`53DAD0`/`420200`…，全为 `YAHZZ` 零参；另有 `?dword_A01B08`/`?unk_A00320`/`__imp__RegQueryValueExA` 是树差异）。
- ON **新增 145 条**：`?ArraySort@@YGHHHHH@Z`、`?AddNPCToPartySlot@@YAPAHHH@Z`、`?GetTableEntry@@YAHH@Z`、`?CombatEnter@@YAPAVgbGfxManager@@XZ`、`?PtrVec_InsertN_0@@YAPADPAXIPBX@Z`…
- 结论：40 条体里有大量**对其它未发射函数的调用**；发射它们只是把这些调用从「未引用」变成「未解析」，net 恶化 ⇒ 不是「跳过导致 140 条」的单因果，140 条里 97 条根本无体、40 条体自身带级联。

## 4. A/B/C 判定

- **A 值得默认开**：否（收益 −129 条新增、S2 −1）。
- **B 仅 `--strict` 实验**：否（实验已证负收益，留开关供复现即可）。
- **C 不做**：是。开关默认关、代码路径分支化；清理 `sub_` 符号的正确方向是「补导出面（97 条无 decomp）」与「自由函数名归一/正名」，不是发射 `sub_` 体。

## 5. 复跑

```bash
# OFF（默认）
python3 pipeline/cli.py codegen all && python3 pipeline/link_probe.py && python3 pipeline/cli.py check --no-write
# ON（实验，需先备份 s4_baseline.json / s4_diff_detail.json）
PAL3_EMIT_SUB_FUNCS=1 python3 pipeline/cli.py codegen all
```

## 6. 未覆盖

- ON 态 40 条体里哪些编译失败/发桩：本轮 ON 态 `codegen` 未报单元失败（S2 仅 −1），但 `partial`/population 缩水说明有单元被降级；逐单元失败清单未做（C 已定，不再投入）。
- 97 条无 decomp：归 lead 另卡。
