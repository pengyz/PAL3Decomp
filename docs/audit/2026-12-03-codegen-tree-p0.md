# codegen 生成树 P0 修复（#214）

卡：`tsk_01M8NSV6CWMV6MFX0T2WCW`；口径：只改生成器逻辑与单测，不改 `data/status/*baseline*`、不把新错塞 frozen。
（写域说明：卡面 writeScopes 为 `pipeline/gen/` 与 `tests/`，本文档按 resultDefinition 的 doc 交付要求新增在 `docs/audit/`，属自报越界。）

## 1. 两个病灶与「为什么现在才暴露」

### 1.1 嵌套枚举被改写成扁平名（C2146/C2501）
- 病灶：`pipeline/gen/stages/emit_headers.py:3121` 的 `_flat = '%s_%s' % (cls_name, _inner)`；旧实现只判断**同名扁平头文件是否存在**。
- 冲突规则：`0e0e68c55`（NORMAL 迁嵌套）与 `cf395fbb8`（类属枚举跟类走）之后，类内枚举不再单独出扁平头；但上一轮中断留下的 `pal3/src/Misc/UIButton_UIBUTTON_STATE.h`（`class UIButton_UIBUTTON_STATE{char _tail_000[4];}`）仍然存在，于是「存在」被判真，成员被写成不存在的扁平类型。
- 修法：改为读候选头内容，`^\\s*(?:typedef\\s+)?enum\\s+<inner>\\b` 命中才改写；新增 `PAL3_STRICT_FLAT_ENUM`（命中「头在但不是 enum」时抛错）。新增纯函数 `_is_enum_header` 与单测。

### 1.2 gbVFileSystem 重复 include + 重复定义（C2011）
- `pal3/src/Misc/gbVFileSystem.h` 前 7 行 `#include "gbengine/gbVFileSystem.h"` 两次、随后又 `class gbVFileSystem`。
- 两因：①同一真实头被多个类型名解析到（include 集合按类型名去重，不按真实路径）；②该头是中断轮的陈旧产物（`codegen all` 的 `cmd_clean` 已整目录 rmtree `pal3/src`，本卡未改 clean）。
- 修法：include 发射改成按**真实头路径**去重（`_dedupe_header_paths` / `_emitted_inc`），主 include 与 enum-forward 两处都去重。修后 `gbengine/gbVFileSystem.h` 在生成头里 0 次，且 `pal3/src/Misc/gbVFileSystem.h` 不再发射（类型由 `store.plan` 判排除，走 engine 头）。

### 1.3 顺带修的真 bug
- `pipeline/gen/data.py` 的 `PlanStore.exclusion_addrs()` 引用了不存在的 `self.by_external`，首轮 codegen 在此 AttributeError 崩；改为遍历 `self.external` 行。

## 2. 实测（2026-11-30 17:06–17:08）

- `python3 pipeline/gen/codegen.py all`：**rc=0，228 cpp**。
- `grep -c UIButton_UIBUTTON_STATE pal3/src/Misc/UIButton.h` = **0**（成员写成类内 `UIBUTTON_STATE`）。
- `grep -c gbengine/gbVFileSystem.h pal3/src/Misc/gbVFileSystem.h`：文件已不再生成（0）。
- `UIStaticFlex.h`：无 C2146/C2501（census 该单元 errors=[]）。
- `python3 pipeline/cli.py probe all`：`S1 743/766`、`S2 229 | ok 168 | own-fail 61 | imported-only 0`，**总错误 509**（修复前 2264）。
- `python3 pipeline/check_annotations.py` 末行：`0 new errors + 22 frozen(advisory), 113 warnings — PASS`。
- `data/status/s4_baseline.json`：`rebaseline=None`，未改基线。
- `pytest tests/test_emit_headers_p0.py`：**5 passed**。
- `probe all` 退出码为 1 的来源是 `regression_detector` 对陈旧 latest.json 的对照（新失败/净增码），`[Baseline] NOT refreshing`；本卡按 lead 口径不刷新基线。

## 3. 诚实边界

- `UIButton.cpp` 仍有 5 条 `C2440 long/__int64/unsigned int → enum UIButton::UIBUTTON_STATE`；这是「成员恢复成真枚举后，赋值缺 cast」的下一层问题（生成码层），不在本卡 P0 的两个病灶内，未处理。
- 本卡未跑 `match`（按 lead 窗口约定留给 #213 统一取）。
