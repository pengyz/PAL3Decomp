# V5 真值全库覆盖：229 单元 asm-diff 大盘与 L1 上界重算

生成时间：2026-12-05 09:45 +08:00。只读：除本文件与 `data/status/asm_truth_all/` 外无改动（§7）。

## 0. 复跑命令
```bash
python3 /tmp/export454.py          # 真值导出（固定 extracted_at，确定性）
python3 /tmp/compile454.py         # 192 个 ok 单元现场编 COD；CCBCamControl 触发 C1001
python3 data/status/asm_truth_all/stats454.py   # 重算四数与 DIFF 单形态（输出 shape_stats.json）
```

编译 flags 与 `pipeline/compare.py` 一致：`/O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd`；include 顺序 `/tmp/inc414`→`tools/vc6/Include`→`tools/compilers/msvc6.0/Include`→`include`→`pal3/src`。

## 1. 229 单元真值导出完成度

- 写出 JSON：**229 / 229**（`data/status/asm_truth_all/`，21MB），导出失败 **0**。
- 有函数体的单元 **187**；空函数单元 **42 = 40 个无 s4 行（`coverage_note=no s4_baseline rows`）+ 2 个有 s4 行但函数全被尾调剔除（`NavFaceLayer.cpp` 2 行、`EffTargetPool.cpp` 1 行，函数体仅5B跳转）**；真值函数合计 **1664**（189 个 s4 文件、1763 行去重/剔尾调后）。
- 未覆盖原因：`s4_baseline.rows` 只覆盖 189 个单元，其余 40 个单元无 L1 行；另 2 个单元有行但函数尾调剔除后为空。均非脚本报错。
- `extracted_at` 固定为 `original/PAL3.exe` mtime；单文件 schema：`unit/source/source_sha256/extracted_at/l1_functions/functions[]/excluded_functions[]`。

## 2. 确定性：两次导出 sha 相同

同输入连续导出两次，**229/229 文件 sha256 完全一致**（全量比对，超过 ≥10 抽样要求）。10 个抽样：

| 文件 | sha256 |
|---|---|
| ARC_PlayerAtt.json | `21cf3971fb94c155a2ee03255c3dfbd86f6309f2bba79f56bebc0713fcf47e12` |
| AStarPathFinder.json | `ecc1ae8be9eca51ee8aa76adaf41d9afce31ad026400d17ccd9f2a5b6d516766` |
| Actor.json | `6708b364b41b1c209596a1d7c7fea7131837150e2c65e16711c256bd6f05c777` |
| ArcLocaleRole.json | `ce31a92dd1d0ea88e97af797bd22513ef33baf65d7909a616ce4e7e5988723ba` |
| ArcPastScene.json | `47f2087d39249f76da7da5eb0f4de50dc7374354045d804969abc86b4035002c` |
| ArcSceneMonster.json | `b76fa56a5847aa04a7d944336eb84f3efe7dabe68d9788333f3d7eaf7dcd5be3` |
| ArcSceneObject.json | `462221c20acb6458143f52672527bafd7d3a90d4d9d2f2b4428510e115bb99d9` |
| Array.json | `a5054ce59fe1b791ab3be344fbbcaa2e07e34933ab4f1cde02d26d5638fb6acb` |
| ArraySlots.json | `0d6d9ba1dbd90afc990ecfa2c0648bb3f39f241b6dbedd843149a126de53fd6d` |
| BINK.json | `ec4f2d7ee3a13edd2567b4ace61a04e090a87207c704879508af06166d637061` |

复跑：`cp -r data/status/asm_truth_all /tmp/all454_1; python3 /tmp/export454.py;` 后逐文件 sha256 比对，本次结果 same229/diff0。

## 3. 全库四数

| 口径 | 值 |
|---|---|
| 已比对单元 | **192** |
| 未比对单元 | **37** |
| 真值函数 | **1664** |
| 生成侧函数 | **2351** |
| 已比对函数 | **1664** |
| same | **182** |
| reloc_only | **110** |
| diff | **1372** |
| missing | **0** |

未比对 37 = 36 个 census fail_own + 1 个 CCBCamControl C1001；`missing=0` 是 truth∩COD 同名集合内的统计，生成侧多出的 687 个函数不计入四数。

## 3.1 按单元 Top20（diff 降序）

| # | 单元 | truth | same | reloc | diff |
|---|---|---|---|---|---|
| 1 | `pal3/src/Combat/CCBRoleState.cpp` | 198 | 5 | 16 | 177 |
| 2 | `pal3/src/Role/Actor.cpp` | 71 | 1 | 8 | 62 |
| 3 | `pal3/src/UI/UIListBox.cpp` | 60 | 5 | 9 | 46 |
| 4 | `pal3/src/Render/RenderTarget.cpp` | 38 | 7 | 4 | 27 |
| 5 | `pal3/src/Misc/SaleUI.cpp` | 29 | 2 | 1 | 26 |
| 6 | `pal3/src/Scene/Scene.cpp` | 34 | 5 | 4 | 25 |
| 7 | `pal3/src/Misc/PtrArray.cpp` | 27 | 1 | 1 | 25 |
| 8 | `pal3/src/Combat/CCBUI.cpp` | 26 | 1 | 0 | 25 |
| 9 | `pal3/src/Role/Object3D.cpp` | 22 | 0 | 0 | 22 |
| 10 | `pal3/src/Misc/MainEquipUI.cpp` | 24 | 3 | 0 | 21 |
| 11 | `pal3/src/Render/RenderTarget2.cpp` | 23 | 0 | 2 | 21 |
| 12 | `pal3/src/Misc/UITitle_JDHY.cpp` | 22 | 1 | 1 | 20 |
| 13 | `pal3/src/Misc/UISceneFrm.cpp` | 22 | 1 | 1 | 20 |
| 14 | `pal3/src/Misc/CCBUIPanel.cpp` | 22 | 3 | 1 | 18 |
| 15 | `pal3/src/Role/NPC.cpp` | 20 | 2 | 0 | 18 |
| 16 | `pal3/src/Misc/UIPushButton.cpp` | 20 | 2 | 1 | 17 |
| 17 | `pal3/src/Effect/CEffectSystem.cpp` | 19 | 2 | 2 | 15 |
| 18 | `pal3/src/Misc/RoleStatePanel.cpp` | 18 | 1 | 2 | 15 |
| 19 | `pal3/src/Effect/CEffCylinder.cpp` | 17 | 2 | 0 | 15 |
| 20 | `pal3/src/Misc/UITitle_XJTM.cpp` | 14 | 0 | 0 | 14 |

全 229 行见 `v5_summary.json` 的 `units[]`（含 status/truth/generated/same/reloc/diff/missing/matched）。

## 4. L1 严格上界重算（对比 #442 的 22）

- #442：8 单元、124 个 DIFF 函数、严格单形态23（real L1 可直达22，剔 norm）。
- 可复跑：`python3 data/status/asm_truth_all/stats454.py`，输出 `shape_stats.json` 的 `diff_functions=1372`、`single_shape_functions={insert_delete:285,opcode:2}`、`single_shape_total=287`；脚本为本目录 `stats454.py`（复用 `asm_diff_454.py` 的解析/比较）。
- 本次：192 单元、1372 个 DIFF 函数、严格单形态 **287**（insert_delete 285、opcode 2、operand 0、stack 0），占 20.9%；#442 占 17.7%，比例接近，绝对数放大来自范围 8→192 与 insert_delete 占 285。
- 当前基线 L1=**319**（`s4_baseline.rows` match_pct==100）；严格全库上界 **319+287=606**。这是计数上界，不是修复承诺，也不改变重定位 don't-care 三限定。
- 差异原因：①范围 8→192；②本次把 insert_delete 的 285 计入（#442 的 22 集合中 insert 仅12）；③V5 COD 快照在长指令续行修复之后；④truth 剔尾调，上界不含尾调函数。

## 5. 编译失败与未比对

- `pal3/src/Combat/CCBCamControl.cpp(1206): fatal error C1001: INTERNAL COMPILER ERROR (compiler file 'E:\8168\vc98\p2\src\P2\main.c', line 494)`；census=ok，但 /FAcs 下 CL 崩溃，无 COD。
- 36 个 census fail_own 单元没有生成树；其 truth 已导出，生成树修复后可直接补比。

## 6. 产物

- `data/status/asm_truth_all/*.json` 229 个真值文件（`/tmp/export454.py`）。
- `data/status/asm_truth_all/v5_summary.json` 全库汇总+每单元四数。
- `data/status/asm_truth_all/stats454.py` + `asm_diff_454.py`：四数与单形态重算脚本；输出 `shape_stats.json`（287 的来源）。
- `/tmp/asm454/cod/*.cod` 192 个生成侧 COD（不入库）。

## 7. 只读声明

`git status --porcelain` 见下（本卡仅新增 `data/status/asm_truth_all/` 与本 doc）。另有 5 个 `M`（s4_baseline/s4_diff_detail/s4_l1_identity_cur/pal3_registry/adjudication_queue）mtime 09:21–09:26，早于本卡 09:35 开工，是他卡改动，本卡未写：

```text
?? data/status/asm_truth_all/
?? docs/audit/2026-12-05-asm-truth-full.md
```

## 8. 边界

- 真值只覆盖 s4 有记录的 189 单元；40 单元空 functions 不是完整二进制真值。
- `same` 是 V5 指令级（含归一化）而非字节级；L1 上界是计数上界，不是承诺。
- 192 COD 为现场编译快照；生成树变化后四数会变，复跑以当时 COD 为准。
