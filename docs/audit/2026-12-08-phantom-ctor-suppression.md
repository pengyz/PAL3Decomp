# #566 幻影 ctor 抑制：两判据收窄 + 三态验证 + 默认关

## 1. 机制与两判据（缺一不可）

`pipeline/gen/stages/emit_headers.py`：
- `_phantom_ctor_should_skip(method, cls, addr, bodies_norm)`（模块级，纯函数）
- 启用条件：env `PAL3_ENABLE_566_PHANTOM=1`（**默认关**）
- 判据①：`method == cls`（只处理 ctor，不碰普通方法/vdtor）；
- 判据②：该 `addr` 不在 `_decomp_real_body_addrs()`（无真体可发射）。
只留①会把同名的普通方法也压掉；只留②会把有真体的真 ctor（如 `CCBStage`）压掉。故缺一不可。
两处生效：`collect_methods()` 的 ida_structs 补充路径、annotation `known_methods` 补充路径。

## 2. 被抑制站点（20 个幻影 ctor，二判据全集）

AStarPathFinder 0x56a600 / CCBFiveNimbusWindow 0x5704e4 / CCBSkillWindow 0x570570 / CCBUICtrl 0x519310 / EquipUI 0x498820 / GameObject 0x56a9c0 / JusticeBookUI 0x5282e0 / PropUI 0x56b688 / RoleStatePanel 0x56f040 / SceneObj 0x56b200 / TaskBookUI 0x56b274 / UIButton 0x56ad64 / UICoverFrm 0x52ba10 / UIFrameContainer 0x56add0 / UILoadingFrm 0x450710 / UISceneFrm 0x4590d0 / UISceneMap 0x44ffe0 / UITitle_ArcSave 0x47bbf0 / UITitle_JDHY 0x56f33c / UITitle_YXXX 0x56b8a4。

实际被链接层消费的是其中少数：`??0UIWnd`（22 refs）等 4 个符号先消失，T2 再消 7 个（合计 −11）。

## 3. 三态读数（同机、同树基线；每态各一次完整 codegen+probe / link_probe）

| 态 | probe generated_at | units/ok/fail/own/sum | link unresolved / dup |
|---|---|---:|---:|
| T0 默认关（env 未设） | 2026-12-08T08:01:54 | 229/209/20/70 | **985 / 0** |
| T1 仅 ida 补充路径收窄 | 2026-12-08T08:10:50 | 229/209/20/70 | **981 / 0** |
| T2 两路径收窄（当前代码） | 2026-12-08T08:19:59 | 229/209/20/70 | **974 / 0** |

净效应：`unresolved 985→974`（−11），`ok 209` 不降，`dup 0` 不增。`??0UIWnd` 从 unresolved 完全消失（0 命中）。

## 4. ON 未压真 ctor 的证据（点名 3 个）

生成头中仍保留且有真体的 ctor：`CCBStage(); // 0x0051d710`（CCBStage.h:267）、`UIFrameWnd(); // 0x0043bb70`（UIFrameWnd.h:27）、`UIScenePanel(); // 0x0044ba60`（UIScenePanel.h:156）。三者 VA 都在 `_decomp_real_body_addrs()` 里，判据②拦住。

## 5. 开关与翻默认条件

- 默认：关。开启：`PAL3_ENABLE_566_PHANTOM=1`。
- 翻默认开条件（两条同时满足，另卡执行）：①默认开时 `ok` 不降且 `sum` 不增；②`unresolved` 降 ≥10 且真 ctor 抽样 10 个仍在。本卡只交机制与证据，不改默认值。

## 6. 单测

`tests/test_phantom_ctor_suppression.py` 4 passed：ctor 无体→压；有体→留；非 ctor 无体→留；坏地址→留。

## 7. 边界

- 只改 `emit_headers.py`（+helper/+两处 gate）与新增测试；未改 annotations/`stage5_fixup.py`/生成树源码。
- `check_annotations`：`0 new errors + 17 frozen(advisory), 51 warnings — PASS`。

## 8. 复现

```
PAL3_ENABLE_566_PHANTOM=1 python3 pipeline/cli.py codegen all   # ON
python3 pipeline/probe_compile.py s2
python3 pipeline/link_probe.py --check
# 默认关：不设 env 重跑同一组
```
