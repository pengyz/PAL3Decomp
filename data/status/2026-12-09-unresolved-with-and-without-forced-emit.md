# unresolved 含/不含强发射两组读数（只读）

## 1 结论

**差 = 位置搬移，不是链接修复。** `_link_emit*.cpp` 与 `force_emit_free.json` 把原本应在业务 TU / 自由函数区的定义搬到链接兜底文件；把它们视为“不在原位”后，unresolved 从 708 回到 957（+249）。这 249 条不是新修好的链接，只是定义所在文件变了。

## 2 两组数

| 口径 | unresolved | 依据 |
|---|---:|---|
| 含强发射（现值） | **708** | `data/status/link_census.json` `generated_at=2026-12-09T11:39:48`，`len(unresolved)=708` |
| 不含强发射（定义回原位） | **957** | 708 + 249 条强发射依赖；依赖清单见 §3 |
| 差集 | **249** | 146 个自由函数 `@@Y` + 103 个成员 `@@Q`（跨源重复 1 条已去重） |

> 读法：957 是“假设强发射文件里的定义都不存在、符号回到原单元”的反事实上限；真实链接若没有这些兜底定义，这 249 个符号会重新进入 unresolved。不能把 708→957 的差值当成“链接退化”，也不能把 957→708 当成“链接修复 249 条”。

## 3 差集符号组成与 fail 单元

### 3.1 前缀分组

| 前缀 | 条数 | 说明 |
|---|---:|---|
| `@@Y`（自由函数） | **146** | `_link_emit.cpp` 收录的 force/round2 自由函数；`force_emit_free.json` 28 + `emit_round2_free.json` 119 =147，1 条重复定义剔除 |
| `@@Q`（类成员） | **103** | `_link_emit2_*.cpp` 按失败单元补的成员定义；原始定义 104，跨源重复 1 条去重 |
| **合计** | **249** | 与 §2 差集一致 |

### 3.2 按 11 个 fail 单元

| fail 单元 | 强发射成员数 | 对应兜底文件 |
|---|---:|---|
| `CCBStage.cpp` | **65** | `pal3/src/_link_emit2_CCBStage.cpp` |
| `CCBStageCam.cpp` | **7** | `pal3/src/_link_emit2_CCBStageCam.cpp` |
| `MainPropUI.cpp` | **8** | `pal3/src/_link_emit2_MainPropUI.cpp` |
| `PalScriptMgr.cpp` | **24** | `pal3/src/_link_emit2_PalScriptMgr.cpp` |
| `CCBSystem.cpp` | 0 | 无 `_link_emit2_*` |
| `GRPinput.cpp` | 0 | 无 |
| `ScriptVM.cpp` | 0 | 无 |
| `UIBigMap.cpp` | 0 | 无 |
| `StateUI.cpp` | 0 | 无 |
| `UIManager.cpp` | 0 | 无 |
| `free_functions.cpp` | 0 | 自由函数在 `_link_emit.cpp`，不按单元计 |
| **小计** | **103** | 四文件原始定义 104，跨源重复 1 条去重 |

- 排序：`CCBStage` 65 > `PalScriptMgr` 24 > `MainPropUI` 8 > `CCBStageCam` 7；其余 7 个 fail 单元 0。
- 结论：强发射依赖集中在 4 个失败单元；`CCBStage` 一个单元占 63%（65/103），先修它的编译收益最大。
- 自由函数 146 条不归属 fail 单元（`_link_emit.cpp` 是链接兜底 TU，不是业务单元）。

## 4 口径与可复跑

1. 含强发射：直接读 `link_census.unresolved`，不做任何过滤。
2. 差集符号：
   - `force_emit_free.json` 的 `functions[].symbol`（28）；
   - `pipeline/gen/stages/emit_round2_free.json` 的 `functions[].symbol`（119）；
   - 两者并集 147，去重后进 `_link_emit.cpp` 的实际收录 146；
   - `_link_emit2_*.cpp` 中按 `Class::Method(` 行首定义计 104，跨源去重 1 条，得 103。
3. 不含强发射：708 + 146 + 103 = **957**。
4. 本卡只读：未跑 codegen、未改 `pal3/src`、未改注解或生成物；唯一写入本文件。

## 5 一句话

**708 与 957 的 249 条差，是 249 个定义从业务 TU/自由函数区搬进 `_link_emit*` 造成的读数位移；其中 103 个成员集中在 CCBStage(65)/PalScriptMgr(24)/MainPropUI(8)/CCBStageCam(7) 四个失败单元，146 个是自由函数兜底。**
