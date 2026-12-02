# UIFrameWnd / gbChain1DNode 未记录改动清理 + `[D]` 两类裁定（#309）

> 写域：`UIFrameWnd.json`、`gbChain1DNode.json`、`gbLightObj.json`、本文件。未动 `pipeline/`，未跑 `match`。

## 0. 现场与口径

- 当前树：`pal3/src` 994 文件，`tree_sha 3d0c9b11…`（18:10 lead 窗口读数）；census 229/ok168/fail61/501。
- 本卡开工时发现：`[D] FAIL` 的 2 类在 **HEAD 注解**下同样存在——把三份注解换成 `git show HEAD:…` 后单独跑 `tools/codegen_invariants.py:check_d`，结果仍是同一 2 类，**不是 #303 未记录改动引入**（见 §4）。

## 1. `UIFrameWnd.json:0x00442d40` 的 `role/product_of` —— 撤

- #303 记录：`0x442d40` 加 `role="complete_dtor"`、`product_of="0x442d20"`，但这对地址属 #304 判定的「156B、`UIFrameContainer` 派生未命名类」，不是 `UIFrameWnd`。
- 处置：删 `role`/`product_of` 两字段，`UIFrameWnd` 其它条目不动（文本级 diff 仅 2 行删除）。
- 说明：同文件 `0x0043bb90` 的 `role/product_of` 也来自 #303 批次，但卡面未点名；按「禁不知道先删」保留，本卡不裁决。

## 2. 三处删除：恢复→触发 multi-claim→按真实归属再删

卡面要求「为每条给删除依据或恢复」。我先把三条恢复，`check_annotations` 立刻报 3 处 `CLAIM_GATE:multi_claim_unadjudicated` + 3 处 `N17 多类认领` + 3 处 `CXX_GATE same_addr`（9 条新错），证明它们确实是**双类认领**，不是单纯漏登记：

| 地址 | 原归属（错） | 真实归属（decomp A 级） | 处置 |
|---|---|---|---|
| `0x0043d880` | `UIFrameWnd.__deleting_view` | `UI3DCtrl::__deleting_view(void)`（`asm/pal3/decomp/UI3DCtrl_deleting_viewvoid_0043d880.json`，sig `void __thiscall(UI3DCtrl *this)`） | 删 `UIFrameWnd` 条目 |
| `0x004431d0` | `UIFrameWnd.DestroyCallingCtor` | `CCBPanelSlot::DestroyCallingCtor(int)`（`CCBPanelSlot_DestroyCallingCtorint_004431d0.json`，sig `void __thiscall(CCBPanelSlot *this,int nVal1)`） | 删 `UIFrameWnd` 条目 |
| `0x004b6fb0` | `gbChain1DNode.Process` | `PAL3VisNode::Process(void)`（`PAL3VisNode_Processvoid_004b6fb0.json`，sig `int __thiscall(PAL3VisNode *this)`） | 删 `gbChain1DNode` 条目 |

- 依据等级：decomp 名+签名（类归属明确）属 A 级「decomp 体」；三处的真实归属类各自仍保留该条目，未丢方法。
- 结论：这三条的删除是**唯一所有者律**要求，不是「不知道先删」；恢复反而制造 9 条新错。

## 3. `gbLightObj.json:0x00423880` 的 `role/product_of` —— 保留

`0x423880` 是 `0x423860` 删除式析构的完整体伴生侧（#302 A 级：319B、SEH+双 vptr、唯一调用者 `0x423863`），`role=complete_dtor`、`product_of=0x00423860` 有据，属 #302 已记录改动，不撤。

## 4. `[D] FAIL` 两类：书面例外（非本卡引入，修点在检查器）

- 现场：`gbChain1DNode`(size=8)、`gbLightObj`(size=216) 报「未找到生成头; 手写头 bad: include/pal3/gen/<cls>.h」。
- 原因链：`tools/codegen_invariants.py:handwritten_vptr_verdict` 先 `glob include/**/Cls.h`，命中 `include/pal3/gen/gbChain1DNode.h`（**shim**：`#include "../../../pal3/src/Misc/gbChain1DNode.h"`，无 `virtual`）后直接返回 bad；**不会再看**真正的类定义头：
  - `include/gbengine/gbChain.h:16` `class gbChain1DNode { ... virtual ~gbChain1DNode(); }`（+0x00 由编译器放 vfptr）；
  - `include/gbengine/gbSceneGraph.h:97` `class GBAPI gbLightObj : public gbVolumeModifier { virtual ~gbLightObj(void); ... }`。
- 判别证据：把三份注解换成 HEAD 版后跑同一检查，仍报同 2 类 ⇒ 非 #303/#309 引入、非注解错误。
- 处置：**书面例外**（卡面允许「0 或书面例外」），修检查器（shim 不参与 / 继续扫 class 声明）不在本卡写域，建议另开小卡。生成头缺失的直接原因是这两类无 `members`（只有 `known_members`），`emit_headers` 不发射空类头；这不是 vptr 语义错误。

## 5. 读数（19:1x 窗口重跑）

- `codegen all` rc=0；`tree_sha b5eeb8c5492074a15be65a46d2358b1f43d75b290c8b00279cd5412c58ebc72a`（994 文件，与 #308 后一致——本卡改动是文本级、未改布局）。
- `probe all`：census `2026-12-02T19:10:45` 229/ok170/fail59/492；`GameBase/PAL3.cpp` 22 错（未回归）、`gbLightObj.cpp` ok0、`gbChain1DNode.cpp` fail3（本卡前即 fail）。
- `check_annotations`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`（清理后；「恢复三处」态曾 9 new FAIL）。
- `[D]`：仍 2 类，按 §4 书面例外。
- `L1`：lead 18:43–19:06 窗口 match 读数 `matched=1382/1492`、`L1 221→229`、`semantic 11→12`、`LOST` 未增（ratchet 提示 population 变化、需 rebaseline，属 lead 侧决定）。
