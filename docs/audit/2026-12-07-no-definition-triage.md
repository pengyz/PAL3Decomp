# 缺失定义 376 条三分桶（emit 漏发 / 注解缺条目 / 不可定义）

> 只读：不跑 codegen/probe/match，不改 annotations/pipeline/pal3/src；写域仅本 doc 与 JSON。

## 0. 出处与人口

- 来源：`#525` 的 `data/status/link_missing_def_buckets.json`（sha256 `f01b5d49e3b37190714447b93173fb1e875a9edd6f7d670987e72ac43f2a693f`），取 `bucket=="no_definition"` 且 `write_scope` 以 `.cpp` 结尾 = **376**。
- `link_census` `generated_at=2026-12-07T11:16:03`；`probe_census` `generated_at=2026-12-07T11:13:47`。本卡未重跑 `link_probe --check`。

## 1. 计数

| 桶 | 条数 | 含义 |
|---|---:|---|
| `emit_missing` | 87 | 注解已有条目（methods/functions），生成 cpp 未发射定义 |
| `annotation_missing` | 284 | 注解无该名字条目；含只查到 deleting 变体的析构 |
| `undefinable` | 4 | MSVC 生成 thunk/null 体，不是独立源码函数 |
| `definition_in_failed_unit` | 1 | 定义存在（单行空体）但单元编译失败，不计入三桶 |

三桶合计 **375**；加 contamination **1** = 总人口 **376**。

## 2. 每桶抽样（emit/annotation 各 10；undefinable 全量 4）

### `emit_missing`（87 条）
| 符号 | 期望定义 cpp:line | 注解现状 | 归因 |
|---|---|---|---|
| `?ResetContainerState@@YAXPAVUIWnd@@@Z` | pal3/src/free_functions.cpp:无 | key=0x004422e0; name=ResetContainerState; type=无 type；sig_model.return=void | 注解已有条目，生成 cpp 未发射函数体 |
| `??0UIWnd@@QAE@XZ` | pal3/src/UI/UIWnd.cpp:无 | key=0x00445aa0; name=UIWnd; type=无 type；sig_model.return=void | 注解已有条目，生成 cpp 未发射函数体 |
| `?sub_445E50@@YAHH@Z` | pal3/src/free_functions.cpp:无 | key=0x00445e50; name=sub_445E50; type=无 type；sig_model.return=int | 注解已有条目，生成 cpp 未发射函数体 |
| `?HideAll_3DE40@@YIXH@Z` | pal3/src/free_functions.cpp:无 | key=0x0043de40; name=HideAll_3DE40; type=无 type；sig_model.return=void | 注解已有条目，生成 cpp 未发射函数体 |
| `?sub_445FE0@@YAPAXPAX@Z` | pal3/src/free_functions.cpp:无 | key=0x00445fe0; name=sub_445FE0; type=无 type；sig_model.return=void * | 注解已有条目，生成 cpp 未发射函数体 |
| `?sub_43FEC0@@YAHPAX@Z` | pal3/src/free_functions.cpp:无 | key=0x0043fec0; name=sub_43FEC0; type=无 type；sig_model.return=int | 注解已有条目，生成 cpp 未发射函数体 |
| `??0PalScript@@QAE@XZ` | pal3/src/Script/PalScript.cpp:无 | key=0x0043a160; name=PalScript; type=无 type；sig_model.return=void | 注解已有条目，生成 cpp 未发射函数体 |
| `??0UIFrameContainer@@QAE@XZ` | pal3/src/Misc/UIFrameContainer.cpp:无 | key=0x0056add0; name=UIFrameContainer; type=无 type；sig_model.return=void | 注解已有条目，生成 cpp 未发射函数体 |
| `?DestroyEffect@CEffObj@@UAEXXZ` | pal3/src/Misc/CEffObj.cpp:无 | key=0x00401800; name=DestroyEffect; type=无 type；sig_model.return=void | 注解已有条目，生成 cpp 未发射函数体 |
| `?NullCallback@@YAXPAX@Z` | pal3/src/free_functions.cpp:无 | key=0x00408bd0; name=NullCallback; type=无 type；sig_model.return=void | 注解已有条目，生成 cpp 未发射函数体 |

### `annotation_missing`（284 条）
| 符号 | 期望定义 cpp:line | 注解现状 | 归因 |
|---|---|---|---|
| `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | pal3/src/Misc/UIFrameWnd.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z` | pal3/src/free_functions.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | pal3/src/UI/UIListBox.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?AllocEffect@CEffObj@@UAEPAXXZ` | pal3/src/Misc/CEffObj.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?UpdateFrame@CEffObj@@UAEXM@Z` | pal3/src/Misc/CEffObj.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `??1PalScriptWaitObj@@UAE@XZ` | pal3/src/Misc/PalScriptWaitObj.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?slot_1@PAL3VisNode@@UAEXXZ` | pal3/src/Misc/PAL3VisNode.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?OnMessage@UITextArea@@UAEHHIH@Z` | pal3/src/Misc/UITextArea.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | pal3/src/Misc/UITextArea.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |
| `?ShowClipped@UIFrameWnd@@UAEXH@Z` | pal3/src/Misc/UIFrameWnd.cpp:无 | 无 methods/functions 条目 | 注解 methods/functions 均无该名字条目 |

### `undefinable`（4 条）
| 符号 | 期望定义 cpp:line | 注解现状 | 归因 |
|---|---|---|---|
| `?dtor_thunk@CEffGrid@@UAEXXZ` | pal3/src/Effect/CEffGrid.cpp:无 | 无 methods/functions 条目 | MSVC 生成 thunk/null 体，不是独立源码函数 |
| `?dtor_thunk@CEffMeteor@@UAEXXZ` | pal3/src/Effect/CEffMeteor.cpp:无 | 无 methods/functions 条目 | MSVC 生成 thunk/null 体，不是独立源码函数 |
| `?dtor_thunk@CEffShock@@UAEXXZ` | pal3/src/Effect/CEffShock.cpp:无 | 无 methods/functions 条目 | MSVC 生成 thunk/null 体，不是独立源码函数 |
| `?nullsub@CEffGroupNode@@UAEHXZ` | pal3/src/Misc/CEffGroupNode.cpp:无 | 无 methods/functions 条目 | MSVC 生成 thunk/null 体，不是独立源码函数 |

（该桶仅 4 条，全量列出，不再凑第 5 条。）

### `definition_in_failed_unit`（1 条）
| 符号 | 期望定义 cpp:line | 注解现状 | 归因 |
|---|---|---|---|
| `?DestroyEffect@@YAXXZ` | pal3/src/free_functions.cpp:无 | 无 methods/functions 条目 | 定义存在但单元失败：free_functions.cpp:9484 单行空体，单元 status=fail |

## 3. 判据（可复核）

1. 名字归一：`??1X`→`~X`，`??0X`→`X`，`??_GX`/`??_EX`→deleting 形式；按归一后的 `Class::fn` 匹配。
2. 建索引：`functions.json` 取 value.name；`structs/*.json` 取 `methods[*].name`（带类名、地址键、type、flags、sig_model.return）。
3. `emit_missing`：类方法在同类 methods 命中，或自由函数在 functions.json 命中；dtor 优先取 flags 不含 deleting 的完整条目；命中但无生成定义 ⇒ emit 欠发射。若条目 flags/type 为 `exclude`，归因写“注解显式 exclude，不是 emit 欠发射”。
4. `annotation_missing`：索引完全未命中；或 dtor 只有 deleting 变体（写“缺完整析构条目”）。
5. `undefinable`：`nullsub`/`dtor_thunk` 等 MSVC 生成体。
6. 定义判据必须包含单行 `{}` 空体（不得只认下一行 `{`）；据此 `?DestroyEffect@@YAXXZ` 在 `free_functions.cpp:9484` 有定义，改列 `definition_in_failed_unit`，不再算不可定义。

## 4. 不可定义 4 例 + 1 条污染

| 符号 | 为什么 |
|---|---|
| `?nullsub@CEffGroupNode@@UAEHXZ` | MSVC 空函数体占位 |
| `?dtor_thunk@CEffGrid@@UAEXXZ` | MSVC 析构调整 thunk |
| `?dtor_thunk@CEffMeteor@@UAEXXZ` | 同上 |
| `?dtor_thunk@CEffShock@@UAEXXZ` | 同上 |
| `?DestroyEffect@@YAXXZ` | **不算不可定义**：`free_functions.cpp:9484 void __cdecl DestroyEffect(void) {}` 单行空体存在，但 `free_functions.cpp` status=fail；应归 `definition_in_failed_unit`。此条也说明 `#525` 同判据漏单行空体，建议另开小卡校正（本卡不动 #525 产物）。

## 5. 只读与状态

- `git status --porcelain | wc -l` = **141**（均为他卡/在途 M；本卡只新增本 doc 与 JSON）。
- 未跑 codegen/probe/match；`find data/annotations pipeline pal3/src -newermt 11:53:14` = 0。

## 6. JSON 契约与复跑

`data/status/link_no_definition_triage.json`：`generated_by/source/rows`；`rows` 376 行，含原 #525 字段 + `triage_bucket/annotation_key/annotation_name/annotation_type/expected_def/attribution`。

```bash
python3 - <<'PY'
import json
from collections import Counter
d=json.load(open("data/status/link_no_definition_triage.json"))
print(len(d["rows"]), Counter(r["triage_bucket"] for r in d["rows"]))
PY
```