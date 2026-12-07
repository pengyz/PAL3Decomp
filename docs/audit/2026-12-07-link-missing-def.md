# 链接层 missing-def 归因（978 unresolved）

> 只读分析；不跑 codegen/probe/match，不改 annotations。

## 0. 基线

- 引用 `link_census`：`generated_at=2026-12-07T11:16:03`、`unresolved=978`、`units_linked=197`、`duplicates=0`；本卡未重跑 `link_probe --check`（会重写共享 census，留待独占窗口）。
- 分桶规则：解析 `Class::fn`/free fn；单遍扫 `pal3/src/**/*.cpp`，定义=类方法 `Class::fn(` 或顶格 free `fn(`，下一非空行 `{`、无 `->`、非 `;`；free 定义不得缩进/含 `::`。按真定义单元在 `probe_census` 的状态分；无定义时 `fn=="ctor"` 入 `ctor_unresolved`，其余 `no_definition`；`decl` 只取函数样声明（ctor 排除 `~X()` 子串）。
- 旧 308：12-06 `unresolved=974` 下 `declared_undefined=308`，旧树快照（§4）。

## 1. 桶计数与代表符号

| 桶 | 条数 | 定义 |
|---|---:|---|
| `def_in_fail_unit` | 476 | 真定义在 S2 fail 单元（obj 未产出） |
| `no_definition` | 498 | 声明可有，但全树无生成定义 |
| `ctor_unresolved` | 4 | `?ctor@` 伪符号，无生成定义 |
| `def_in_ok_unit` | 0 | 无（476 条 def_unit 均在 fail 单元） |
| `unit_not_linked` | 0 | census `units_linked=197` 覆盖全部生成单元；无 S2-pass 但 obj 未链的单元，由 `def_in_ok_unit` 承接 |

合计 **978**。

补充：978 条中 **114 条全树无函数样声明**（如 PopMatrixStacks/PushMatrixStacks/nullsub_2）；`?_TI1_AV_Exception__` 是编译器从 `throw` 点生成的 AV::Exception throw-info（`PAL_GDB.cpp:212`、`PAL3.cpp:232/243`），不是 CRT 数据。

### `def_in_fail_unit`（476 条，3 例）
- `?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ`（refs=34；定义 pal3/src/Misc/gbBinkVideo.cpp:1827；声明 pal3/src/Misc/gbBinkVideo.h:61）
- `?AudioSetPosition@gbBinkVideo@@QAEXPBXH@Z`（refs=27；定义 pal3/src/Misc/gbBinkVideo.cpp:1994；声明 pal3/src/Misc/gbBinkVideo.h:64）
- `?AllocObject@@YAPAXPAX@Z`（refs=21；定义 pal3/src/free_functions.cpp:3598；声明 pal3/src/free_functions.h:50）

### `no_definition`（498 条，3 例）
- `?ResetContainerState@@YAXPAVUIWnd@@@Z`（refs=27；定义 无；声明 pal3/src/free_functions.h:180）
- `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A`（refs=22；定义 无；声明 无）
- `??0UIWnd@@QAE@XZ`（refs=20；定义 无；声明 pal3/src/UI/UIWnd.h:34）

### `ctor_unresolved`（4 条，3 例）
- `?ctor@UIProgressBar@@QAEPAHXZ`（refs=5；定义 无；声明 pal3/src/Misc/UIProgressBar.h:68）
- `?ctor@CCBResultWindow@@QAEXXZ`（refs=2；定义 无；声明 pal3/src/Combat/CCBResultWindow.h:44）
- `?ctor@SceneObj@@QAEHXZ`（refs=1；定义 无；声明 pal3/src/Scene/SceneObj.h:88）

## 2. 前 20 符号落点

| # | 符号 | refs | 桶 | 定义位置 | 声明位置 | 缺因 | 写域（补定义落点） | 建议 |
|---:|---|---:|---|---|---|---|---|---|
| 1 | `?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ` | 34 | `def_in_fail_unit` | pal3/src/Misc/gbBinkVideo.cpp:1827 | pal3/src/Misc/gbBinkVideo.h:61 | 缺定义（单元编译失败） | pal3/src/Misc/gbBinkVideo.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 2 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | 27 | `no_definition` | 无 | pal3/src/free_functions.h:180 | 缺定义（声明在，定义全树无） | pal3/src/free_functions.cpp | 补定义到 pal3/src/free_functions.cpp；声明已有 |
| 3 | `?AudioSetPosition@gbBinkVideo@@QAEXPBXH@Z` | 27 | `def_in_fail_unit` | pal3/src/Misc/gbBinkVideo.cpp:1994 | pal3/src/Misc/gbBinkVideo.h:64 | 缺定义（单元编译失败） | pal3/src/Misc/gbBinkVideo.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 4 | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | 22 | `no_definition` | 无 | 无 | 缺声明且缺定义 | 待定（无对应 cpp） | 先补声明（头）再补定义 |
| 5 | `?AllocObject@@YAPAXPAX@Z` | 21 | `def_in_fail_unit` | pal3/src/free_functions.cpp:3598 | pal3/src/free_functions.h:50 | 缺定义（单元编译失败） | pal3/src/free_functions.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 6 | `??0UIWnd@@QAE@XZ` | 20 | `no_definition` | 无 | pal3/src/UI/UIWnd.h:34 | 缺定义（声明在，定义全树无） | pal3/src/UI/UIWnd.cpp | 补定义到 pal3/src/UI/UIWnd.cpp；声明已有 |
| 7 | `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | 19 | `def_in_fail_unit` | pal3/src/GameBase/GRPinput.cpp:130 | pal3/src/GameBase/GRPinput.h:62 | 缺定义（单元编译失败） | pal3/src/GameBase/GRPinput.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 8 | `?sub_445E50@@YAHH@Z` | 16 | `no_definition` | 无 | pal3/src/free_functions.h:252 | 缺定义（声明在，定义全树无） | pal3/src/free_functions.cpp | 补定义到 pal3/src/free_functions.cpp；声明已有 |
| 9 | `?SetShow@UIScene@@QAEHH@Z` | 16 | `def_in_fail_unit` | pal3/src/UI/UIScene.cpp:1777 | pal3/src/UI/UIScene.h:102 | 缺定义（单元编译失败） | pal3/src/UI/UIScene.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 10 | `?DestroyEffect@@YAXXZ` | 15 | `no_definition` | 无 | pal3/src/free_functions.h:81 | 缺定义（声明在，定义全树无） | pal3/src/free_functions.cpp | 补定义到 pal3/src/free_functions.cpp；声明已有 |
| 11 | `?HideAll_3DE40@@YIXH@Z` | 14 | `no_definition` | 无 | pal3/src/free_functions.h:114 | 缺定义（声明在，定义全树无） | pal3/src/free_functions.cpp | 补定义到 pal3/src/free_functions.cpp；声明已有 |
| 12 | `?Reset@CEffMgr@@QAEPAHXZ` | 14 | `def_in_fail_unit` | pal3/src/Effect/CEffMgr.cpp:1975 | pal3/src/Effect/CEffMgr.h:52 | 缺定义（单元编译失败） | pal3/src/Effect/CEffMgr.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 13 | `?ClearSubArraySlot@@YAHXZ` | 13 | `def_in_fail_unit` | pal3/src/free_functions.cpp:3519 | pal3/src/free_functions.h:71 | 缺定义（单元编译失败） | pal3/src/free_functions.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 14 | `?Load@UIGameFrm@@QAEHPAVCUtil@@@Z` | 12 | `def_in_fail_unit` | pal3/src/Misc/UIGameFrm.cpp:305 | pal3/src/Misc/UIGameFrm.h:79 | 缺定义（单元编译失败） | pal3/src/Misc/UIGameFrm.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 15 | `?GDB_GetSkillNum@PAL_GDB@@QAEHH@Z` | 11 | `def_in_fail_unit` | pal3/src/Data/PAL_GDB.cpp:301 | pal3/src/Data/PAL_GDB.h:34 | 缺定义（单元编译失败） | pal3/src/Data/PAL_GDB.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 16 | `?GetAudioManager@gbBinkVideo@@QAEHXZ` | 11 | `def_in_fail_unit` | pal3/src/Misc/gbBinkVideo.cpp:2030 | pal3/src/Misc/gbBinkVideo.h:67 | 缺定义（单元编译失败） | pal3/src/Misc/gbBinkVideo.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 17 | `?GetChildAt@UIScene@@QAEHXZ` | 9 | `def_in_fail_unit` | pal3/src/UI/UIScene.cpp:1661 | pal3/src/UI/UIScene.h:97 | 缺定义（单元编译失败） | pal3/src/UI/UIScene.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 18 | `?OpenScript@PalScript@@QAEPAVgbVFileSystem@@PBDD@Z` | 9 | `def_in_fail_unit` | pal3/src/Script/PalScript.cpp:5858 | pal3/src/Script/PalScript.h:326 | 缺定义（单元编译失败） | pal3/src/Script/PalScript.cpp | 先修该单元编译错误，obj 链接后自动消 |
| 19 | `?sub_445FE0@@YAPAXPAX@Z` | 8 | `no_definition` | 无 | pal3/src/free_functions.h:253 | 缺定义（声明在，定义全树无） | pal3/src/free_functions.cpp | 补定义到 pal3/src/free_functions.cpp；声明已有 |
| 20 | `?GetChildCount@UIScene@@QAEHXZ` | 8 | `def_in_fail_unit` | pal3/src/UI/UIScene.cpp:1620 | pal3/src/UI/UIScene.h:96 | 缺定义（单元编译失败） | pal3/src/UI/UIScene.cpp | 先修该单元编译错误，obj 链接后自动消 |

## 3. 前 20 可注解落地（只读建议，不实际改）

| 符号 | 建议文件:行 | 动作 |
|---|---|---|
| `?ResetContainerState@@YAXPAVUIWnd@@@Z` | `pal3/src/free_functions.cpp` | 补 free 定义（声明 `free_functions.h:180`） |
| `??0UIWnd@@QAE@XZ` | `pal3/src/UI/UIWnd.cpp` | 补 `UIWnd::UIWnd()` 定义（声明 `UIWnd.h:34`） |
| `?sub_445E50@@YAHH@Z` | `pal3/src/free_functions.cpp` | 补定义（声明 `free_functions.h:252`） |
| `?sub_445FE0@@YAPAXPAX@Z` | `pal3/src/free_functions.cpp` | 补定义（声明 `free_functions.h:253`） |
| `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | `pal3/src`（编译器 throw-info） | 不补；标编译器生成边界 |

## 4. 与 308 的差额

12-06：`unresolved=974`、`declared_undefined=308`；本次：`unresolved=978`，按真定义单元重算为 476/498/4。差异来自树与 S2 状态变化，不是同一批符号逐条缩小。

## 5. JSON 契约与复跑

`data/status/link_missing_def_buckets.json`：`generated_by/command/generated_at/baseline_unresolved/rows`；`rows` 978 行，每行 `symbol/refs/class/fn/kind/def_unit/def_line/def_status/bucket/decl_file/decl_line/decl_text/missing_cause/write_scope`。

```bash
python3 - <<'PY'
import json
d=json.load(open("data/status/link_missing_def_buckets.json"))
print(len(d["rows"]))
from collections import Counter
print(Counter(r["bucket"] for r in d["rows"]))
PY
```