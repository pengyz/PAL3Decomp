# LOST4 归因：非 #293 引入（只读）

任务 #296。基准以 #294 的 `622e0fa4c` + #288 注解、L1 221 / population 1355/1466 为准。
本卡 match 读数为 L1 217 / matched 1315 / population 1358/1422：`s4_baseline/s4_diff_detail` 在试验中被覆盖过，population 与 #294 不同基，**两组绝对值不可比**；只用其相对结论（LOST4）。

## 1. 两态证据（同一批三单元）

| 单元 | base_census 14:57:08（#288 回退） | cur_census 15:02:44（#288 在盘） | probe_census 15:40:48 |
|---|---|---|---|
| gbLightObj.cpp | fail 74 | fail 74 | fail 74 |
| UITitle_JDHY.cpp | fail 12 | fail 12 | fail 12 |
| SkillUI.cpp | fail 10 | fail 10 | fail 10 |

两态 status/errors 逐字相同 ⇒ 三单元在 #293 生效前后都编译失败，从未产生 L1；221→217 的 4 条是其符号缺失，不是 #293 字节回归。D2 单文件回退（`data.py`→`622e0fa4c^`）再跑 codegen+probe 仍 `165/74/12/10`，进一步排除 D2。

## 2. 两条真实根因（另卡修复）

1. `gbLightObj::ProcessFrame`：`pal3/src/Misc/gbLightObj.cpp` 有定义/调用，但 SDK 头 `include/gbengine/gbSceneGraph.h:97` 的类无此声明 ⇒ 74×C2039。
2. `PUSH_UP/PUSH_DOWN`：注解 `data/annotations/structs/UIPushButton.json` `nested_types.UIPUSHBUTTON_STATE.kind=enum`，生成头却是 `class + char _tail_000[1]`、无枚举值 ⇒ 12+10×C2065。生成码裸用枚举值，需在 `pipeline/gen/` 做数据驱动限定；试验版（全库唯一值→`Enum::VALUE`）使错误 687→705，已完整回退。

## 3. 已做处置

- `data/status/s4_baseline.json`/`s4_diff_detail.json` 已 `git checkout` 还原（L1 221）；本轮未 `--save-baseline`。
- 有效 census 存档：`data/status/archive/probe_census_20261202T150244.json`（sha256[:16]=`a8837e923daa43b0`）。
- `pipeline/gen` 无改动（枚举试验已回退，工作区为空）。
