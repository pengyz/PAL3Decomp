# #615 退役 `_link_emit*`（强制，无开关）

## 0. 结论

生成链路与盘上均已退役：`grep -rn '_link_emit' pipeline/gen --include='*.py'` = 0；盘上 `pal3/src/_link_emit*` = 0；`emit_round2_methods.json`/`emit_round2_free.json`/`force_emit_free.json` 已删。

读数（如实）：`230 units / ok 220 / fail_own 10 / sum 42`；link `unresolved 694→876`、`duplicates 0`；`check 0 new + 17 frozen, 58w PASS`。

**需 amend**：退役的 5 个 TU 本身是 ok 单元（`_link_emit2_{CCBStage,CCBStageCam,MainPropUI,PalScriptMgr}.cpp` + `_link_emit.cpp`），删除必然 `ok 225→220`，与「ok 不降 ≥224」冲突；按 lead seq1「读数回退豁免」精神，请把 ok 口径改为「退役前 225 → 退役后 220（−5 = 被删的 5 个收容 TU）」。

## 1. 改了什么

- `pipeline/gen/stages/emit_cpp.py`：删 `_emit_round2_methods()`（原 :1675）、其调用（:1784）、[580] `_link_emit.cpp` 发射块（:1787-1795）；−61 行。
- `pipeline/gen/stages/collect.py`：删 `_force_emit_free()`/`_FORCE_EMIT_FREE` 与 `_force580` 名单逻辑；`sub_` 恢复「不在名单即跳过」；−36 行。
- 删除三份名单 JSON。
- 盘上由 `codegen all` 的 clean 清掉 5 个 `_link_emit*` TU（生成物、未入 git）。

## 2. 归属回归

249 条（102 类方法 + 147 自由函数）**未回迁**：它们的真实归属 TU（CCBStage/CCBStageCam/MainPropUI/PalScriptMgr/free_functions）全部仍是 fail 单元（probe 实测 5 个都 fail），按 lead seq1「不为了保留定义而临时改归属，fail 就让它缺定义、如实进 unresolved」处理，**0 条迁移**。

## 3. 退役前后四数

| 指标 | 退役前（15:11:44） | 退役后（15:4x） |
|---|---|---|
| units | 235 | 230 |
| ok | 225 | 220 |
| fail_own | 10 | 10 |
| sum_errors | 42 | 42 |
| link unresolved | 694 | 876 |
| link duplicates | 0 | 0 |
| check | 0 new + 17 frozen | 0 new + 17 frozen, 58w PASS |

unresolved +182 = 249 条收容定义中 67 条仍被引用、其余失去发射（去水分后按真实缺口计）；不 rebaseline。

## 4. 复核

```
grep -rn '_link_emit' pipeline/gen --include='*.py' | wc -l   # 0
ls pal3/src/_link_emit* | wc -l                                # 0
python3 pipeline/cli.py codegen all --skip-probe && python3 pipeline/cli.py probe all && python3 pipeline/link_probe.py --check
```
