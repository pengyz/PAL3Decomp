# 链接层未解析 917：三桶分类 + 前 20 落点（只读）

> 任务 #556｜只读：不跑 codegen/probe/match，不改 annotations/pal3/src；写域仅本 doc 与 `data/status/link_unresolved_buckets.json`。

## 0. 人口、来源与判定命令

- 来源：`data/status/link_census.json`，`generated_at=2026-12-07T15:24:48`，`unresolved` 唯一符号 **917**，引用行 1616。
- 状态对照：`data/status/probe_census.json`，`generated_at=2026-12-08T02:54:04`，ok=204 / fail=25。
- link_census sha256：`9402a7369ed9ca8b954409538c883b611dab6a676496ef33170e6721bc7d5d52`。
- 生成命令：`python3 /tmp/build_link556.py`（读上述两份 census + annotation 索引，输出本 JSON；脚本逻辑全文见附录 A）。
- 判定顺序 **C > B > A**：先认边界，再看定义单元是否 fail，否则归 A。

## 1. 三桶计数

| 桶 | 条数 | 含义 |
|---|---:|---|
| A `no_definition` | 438 | 非边界、定义单元不是 fail：注解/生成缺定义 |
| B `def_in_fail_unit` | 435 | 定义所在单元在 `probe_census` 中 status=fail |
| C `boundary` | 44 | CRT/导入 thunk/编译器产物/engine SDK 边界 |
| **合计** | **917** | 与 `link_census.unresolved` 917 逐符号对齐 |

## 2. 判定命令与原文切片（每桶样例）

### A 桶样例：`?CreateFromTemplate@UIPushButton@@QAEXPAXH@Z`（refs=30）
```
$ python3 -c "import json;d=json.load(open('data/status/link_unresolved_buckets.json'));r=[x for x in d['rows'] if x['symbol'].startswith('?CreateFromTemplate@UIPushButton')][0];print(r)"
{'symbol': '?CreateFromTemplate@UIPushButton@@QAEXPAXH@Z', 'refs': 30, 'bucket': 'A_no_definition', 'owner_unit': 'pal3/src/Misc/UIPushButton.cpp', 'unit_status': 'ok', 'annotation_file': 'data/annotations/structs/UIPushButton.json', 'annotation_field': 'methods[0x004426b0].name', 'missing_cause': '注解已有条目，生成定义缺失（emit_missing）'}
```
### B 桶样例：`?AllocObject@@YAPAXPAX@Z`（refs=20）
```
$ python3 -c "import json;d=json.load(open('data/status/link_unresolved_buckets.json'));r=[x for x in d['rows'] if x['symbol'].startswith('?AllocObject@')][0];print(r)"
{'symbol': '?AllocObject@@YAPAXPAX@Z', 'refs': 20, 'bucket': 'B_def_in_fail_unit', 'owner_unit': 'pal3/src/free_functions.cpp', 'unit_status': 'fail', 'annotation_file': 'data/annotations/functions.json', 'annotation_field': 'functions[0x00446010].name', 'missing_cause': '定义所在单元编译失败（probe status=fail）'}
$ python3 -c "import json;p=json.load(open('data/status/probe_census.json'));print([ (r['unit'],r['status']) for r in p['s2']['results'] if r['unit'].endswith('free_functions.cpp')])"
[('pal3/src/free_functions.cpp', 'fail')]
```
### C 桶样例：`?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ`（refs=31）
```
$ python3 -c "import json;d=json.load(open('data/status/link_unresolved_buckets.json'));r=[x for x in d['rows'] if x['symbol'].startswith('?GetInstance@gbBinkVideo')][0];print(r)"
{'symbol': '?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ', 'refs': 31, 'bucket': 'C_boundary', 'owner_unit': 'pal3/src/Misc/gbBinkVideo.cpp', 'unit_status': 'fail', 'annotation_file': '', 'annotation_field': '', 'missing_cause': '边界/编译器产物/导入库（engine_sdk_boundary）'}
```

## 3.A A 桶前 20（按 refs 降序）

| # | refs | 符号 | owner 单元 | status | 注解落点/边界类型 |
|---:|---:|---|---|---|---|
| 1 | 30 | `?CreateFromTemplate@UIPushButton@@QAEXPAXH@Z` | `pal3/src/Misc/UIPushButton.cpp` | ok | data/annotations/structs/UIPushButton.json methods[0x004426… |
| 2 | 17 | `??0UIWnd@@QAE@XZ` | `pal3/src/UI/UIWnd.cpp` | ok | data/annotations/structs/UIWnd.json methods[0x00445aa0].name |
| 3 | 11 | `?Load@UIGameFrm@@QAEHPAVCUtil@@@Z` | `pal3/src/Misc/UIGameFrm.cpp` | ok | data/annotations/structs/UIGameFrm.json methods[0x0044f610]… |
| 4 | 9 | `?GDB_GetSkillNum@PAL_GDB@@QAEHH@Z` | `pal3/src/Data/PAL_GDB.cpp` | ok | data/annotations/structs/PAL_GDB.json methods[0x00479130].n… |
| 5 | 7 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | `pal3/src/Misc/UIFrameWnd.cpp` | ok | data/annotations/structs/UIFrameWnd.json methods（需新增条目） |
| 6 | 7 | `?InitAfterClear@UITextArea@@QAEHXZ` | `pal3/src/Misc/UITextArea.cpp` | ok | data/annotations/structs/UITextArea.json methods[0x00444f60… |
| 7 | 5 | `??1PalScriptWaitObj@@UAE@XZ` | `pal3/src/Misc/PalScriptWaitObj.cpp` | ok | data/annotations/structs/PalScriptWaitObj.json methods（需新增条… |
| 8 | 5 | `?AllocEffect@CEffObj@@UAEPAXXZ` | `pal3/src/Misc/CEffObj.cpp` | ok | data/annotations/structs/CEffObj.json methods（需新增条目） |
| 9 | 5 | `?DestroyEffect@CEffObj@@UAEXXZ` | `pal3/src/Misc/CEffObj.cpp` | ok | data/annotations/structs/CEffObj.json methods[0x00401800].n… |
| 10 | 5 | `?GetType@PalScriptWaitObj@@UAEXXZ` | `pal3/src/Misc/PalScriptWaitObj.cpp` | ok | data/annotations/structs/PalScriptWaitObj.json methods[0x00… |
| 11 | 5 | `?SetLibFolder@TextureLibDataBase@@QAEXPBDH@Z` | `pal3/src/Misc/TextureLibDataBase.cpp` | ok | data/annotations/structs/TextureLibDataBase.json methods[0x… |
| 12 | 5 | `?UpdateFrame@CEffObj@@UAEXM@Z` | `pal3/src/Misc/CEffObj.cpp` | ok | data/annotations/structs/CEffObj.json methods（需新增条目） |
| 13 | 5 | `?UpdateFrame@PalScriptWaitObj@@UAEXXZ` | `pal3/src/Misc/PalScriptWaitObj.cpp` | ok | data/annotations/structs/PalScriptWaitObj.json methods[0x00… |
| 14 | 5 | `?ctor@UIProgressBar@@QAEPAHXZ` | `pal3/src/Misc/UIProgressBar.cpp` | ok | data/annotations/structs/UIProgressBar.json methods[0x00439… |
| 15 | 5 | `?slot_1@PAL3VisNode@@UAEXXZ` | `pal3/src/Misc/PAL3VisNode.cpp` | ok | data/annotations/structs/PAL3VisNode.json methods（需新增条目） |
| 16 | 4 | `??0UIFrameContainer@@QAE@XZ` | `pal3/src/Misc/UIFrameContainer.cpp` | ok | data/annotations/structs/UIFrameContainer.json methods[0x00… |
| 17 | 4 | `??1UIPushButton@@UAE@XZ` | `pal3/src/Misc/UIPushButton.cpp` | ok | data/annotations/structs/UIPushButton.json methods[0x004407… |
| 18 | 4 | `??1UITextArea@@UAE@XZ` | `pal3/src/Misc/UITextArea.cpp` | ok | data/annotations/structs/UITextArea.json methods[0x00444ff0… |
| 19 | 4 | `?BBB0@UIFrameWnd@@QAEXXZ` | `pal3/src/Misc/UIFrameWnd.cpp` | ok | data/annotations/structs/UIFrameWnd.json methods[0x0043bbb0… |
| 20 | 4 | `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | `pal3/src/UI/UIListBox.cpp` | ok | data/annotations/structs/UIListBox.json methods[0x0043f560]… |

## 3.B B 桶前 20（每条带 owner 单元与 probe status）

| # | refs | 符号 | owner 单元 | status | 注解落点/边界类型 |
|---:|---:|---|---|---|---|
| 1 | 24 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x004422e0].name |
| 2 | 20 | `?AllocObject@@YAPAXPAX@Z` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x00446010].name |
| 3 | 17 | `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | `pal3/src/GameBase/GRPinput.cpp` | fail | data/annotations/structs/GRPinput.json methods[0x004022e0].… |
| 4 | 15 | `?SetShow@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` | fail | data/annotations/structs/UIScene.json methods[0x004427a0].n… |
| 5 | 15 | `?sub_445E50@@YAHH@Z` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x00445e50].name |
| 6 | 14 | `?DestroyEffect@@YAXXZ` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions（需新增条目） |
| 7 | 13 | `?HideAll_3DE40@@YIXH@Z` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x0043de40].name |
| 8 | 13 | `?Reset@CEffMgr@@QAEPAHXZ` | `pal3/src/Effect/CEffMgr.cpp` | fail | data/annotations/structs/CEffMgr.json methods[0x004d58a0].n… |
| 9 | 10 | `?ClearSubArraySlot@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x00445aa0].name |
| 10 | 9 | `?OpenScript@PalScript@@QAEPAVgbVFileSystem@@PBDD@Z` | `pal3/src/Script/PalScript.cpp` | fail | data/annotations/structs/PalScript.json methods[0x0043aa00]… |
| 11 | 8 | `?GetChildAt@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` | fail | data/annotations/structs/UIScene.json methods[0x0043fae0].n… |
| 12 | 7 | `?GetChildCount@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` | fail | data/annotations/structs/UIScene.json methods[0x0043fa00].n… |
| 13 | 7 | `?SetTooltipText@UIScene@@QAEXH@Z` | `pal3/src/UI/UIScene.cpp` | fail | data/annotations/structs/UIScene.json methods[0x0043afa0].n… |
| 14 | 7 | `?gbUIQuad_RenderTextured@@YAHXZ` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x00540070].name |
| 15 | 6 | `??0PalScript@@QAE@XZ` | `pal3/src/Script/PalScript.cpp` | fail | data/annotations/structs/PalScript.json methods[0x0043a160]… |
| 16 | 6 | `?GetTaskParam@CCBStage@@QAEHHH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | data/annotations/structs/CCBStage.json methods[0x004d4d30].… |
| 17 | 6 | `?PollInputState@GRPinput@@QAEPADI@Z` | `pal3/src/GameBase/GRPinput.cpp` | fail | data/annotations/structs/GRPinput.json methods[0x00403000].… |
| 18 | 6 | `?SetTaskState@CCBStage@@QAEDH@Z` | `pal3/src/Combat/CCBStage.cpp` | fail | data/annotations/structs/CCBStage.json methods[0x004d4d70].… |
| 19 | 6 | `?sub_43FEC0@@YAHPAX@Z` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x0043fec0].name |
| 20 | 6 | `?sub_445FE0@@YAPAXPAX@Z` | `pal3/src/free_functions.cpp` | fail | data/annotations/functions.json functions[0x00445fe0].name |

## 3.C C 桶前 20（边界类型）

| # | refs | 符号 | owner 单元 | status | 注解落点/边界类型 |
|---:|---:|---|---|---|---|
| 1 | 31 | `?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 2 | 24 | `?AudioSetPosition@gbBinkVideo@@QAEXPBXH@Z` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 3 | 21 | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | `pal3/src/free_functions.cpp` | fail | 边界：engine/CRT/thunk |
| 4 | 10 | `?GetAudioManager@gbBinkVideo@@QAEHXZ` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 5 | 4 | `?PlayCPKStream@gbBinkVideo@@QAEHH@Z` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 6 | 3 | `?AudioFadeOut@gbBinkVideo@@QAEXXZ` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 7 | 3 | `?AudioStopAll@gbBinkVideo@@QAEXXZ` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 8 | 3 | `?InitSceneAudio@gbBinkVideo@@QAEHH@Z` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 9 | 2 | `?nullsub_2@@YAXZZ` | `pal3/src/free_functions.cpp` | fail | 边界：engine/CRT/thunk |
| 10 | 2 | `unresolved external symbol _NtCurrentTeb` | `pal3/src/free_functions.cpp` | fail | 边界：engine/CRT/thunk |
| 11 | 1 | `(__imp_??0gbColorQuad@@QAE@K@Z)` | `pal3/src/free_functions.cpp` | fail | 边界：engine/CRT/thunk |
| 12 | 1 | `(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | `pal3/src/free_functions.cpp` | fail | 边界：engine/CRT/thunk |
| 13 | 1 | `(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@X…` | `pal3/src/free_functions.cpp` | fail | 边界：engine/CRT/thunk |
| 14 | 1 | `(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)` | `pal3/src/free_functions.cpp` | fail | 边界：engine/CRT/thunk |
| 15 | 1 | `?InitPlayerData@gbBinkVideo@@QAEDXZ` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 16 | 1 | `?PlaySoundStream@gbBinkVideo@@QAEHPBX@Z` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 17 | 1 | `?UpdateRenderState@gbBinkVideo@@QAEDPAH@Z` | `pal3/src/Misc/gbBinkVideo.cpp` | fail | 边界：engine/CRT/thunk |
| 18 | 1 | `?dtor_thunk@CEffGrid@@UAEXXZ` | `pal3/src/Effect/CEffGrid.cpp` | ok | 边界：engine/CRT/thunk |
| 19 | 1 | `?dtor_thunk@CEffMeteor@@UAEXXZ` | `pal3/src/Effect/CEffMeteor.cpp` | ok | 边界：engine/CRT/thunk |
| 20 | 1 | `?dtor_thunk@CEffShock@@UAEXXZ` | `pal3/src/Effect/CEffShock.cpp` | ok | 边界：engine/CRT/thunk |

## 4. 前 20 落点（三列：owner 单元 / 应落 annotation 文件与字段 / 缺失原因）

| # | refs | 符号 | owner 单元 | 应落 annotation 文件与字段 | 缺失原因 |
|---:|---:|---|---|---|---|
| 1 | 31 | `?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ` | `pal3/src/Misc/gbBinkVideo.cpp` (fail) | （边界，不改 annotation） | 边界/编译器产物/导入库（engine_sdk_boundary） |
| 2 | 30 | `?CreateFromTemplate@UIPushButton@@QAEXPAXH@Z` | `pal3/src/Misc/UIPushButton.cpp` (ok) | data/annotations/structs/UIPushButton.json methods[0x004426b0… | 注解已有条目，生成定义缺失（emit_missing） |
| 3 | 24 | `?AudioSetPosition@gbBinkVideo@@QAEXPBXH@Z` | `pal3/src/Misc/gbBinkVideo.cpp` (fail) | （边界，不改 annotation） | 边界/编译器产物/导入库（engine_sdk_boundary） |
| 4 | 24 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | `pal3/src/free_functions.cpp` (fail) | data/annotations/functions.json functions[0x004422e0].name | 定义所在单元编译失败（probe status=fail） |
| 5 | 21 | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | `pal3/src/free_functions.cpp` (fail) | （边界，不改 annotation） | 边界/编译器产物/导入库（compiler_or_crt） |
| 6 | 20 | `?AllocObject@@YAPAXPAX@Z` | `pal3/src/free_functions.cpp` (fail) | data/annotations/functions.json functions[0x00446010].name | 定义所在单元编译失败（probe status=fail） |
| 7 | 17 | `??0UIWnd@@QAE@XZ` | `pal3/src/UI/UIWnd.cpp` (ok) | data/annotations/structs/UIWnd.json methods[0x00445aa0].name | 注解已有条目，生成定义缺失（emit_missing） |
| 8 | 17 | `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | `pal3/src/GameBase/GRPinput.cpp` (fail) | data/annotations/structs/GRPinput.json methods[0x004022e0].na… | 定义所在单元编译失败（probe status=fail） |
| 9 | 15 | `?SetShow@UIScene@@QAEHH@Z` | `pal3/src/UI/UIScene.cpp` (fail) | data/annotations/structs/UIScene.json methods[0x004427a0].name | 定义所在单元编译失败（probe status=fail） |
| 10 | 15 | `?sub_445E50@@YAHH@Z` | `pal3/src/free_functions.cpp` (fail) | data/annotations/functions.json functions[0x00445e50].name | 定义所在单元编译失败（probe status=fail） |
| 11 | 14 | `?DestroyEffect@@YAXXZ` | `pal3/src/free_functions.cpp` (fail) | data/annotations/functions.json functions（需新增条目） | 定义所在单元编译失败（probe status=fail） |
| 12 | 13 | `?HideAll_3DE40@@YIXH@Z` | `pal3/src/free_functions.cpp` (fail) | data/annotations/functions.json functions[0x0043de40].name | 定义所在单元编译失败（probe status=fail） |
| 13 | 13 | `?Reset@CEffMgr@@QAEPAHXZ` | `pal3/src/Effect/CEffMgr.cpp` (fail) | data/annotations/structs/CEffMgr.json methods[0x004d58a0].name | 定义所在单元编译失败（probe status=fail） |
| 14 | 11 | `?Load@UIGameFrm@@QAEHPAVCUtil@@@Z` | `pal3/src/Misc/UIGameFrm.cpp` (ok) | data/annotations/structs/UIGameFrm.json methods[0x0044f610].n… | 注解已有条目，生成定义缺失（emit_missing） |
| 15 | 10 | `?ClearSubArraySlot@@YAHXZ` | `pal3/src/free_functions.cpp` (fail) | data/annotations/functions.json functions[0x00445aa0].name | 定义所在单元编译失败（probe status=fail） |
| 16 | 10 | `?GetAudioManager@gbBinkVideo@@QAEHXZ` | `pal3/src/Misc/gbBinkVideo.cpp` (fail) | （边界，不改 annotation） | 边界/编译器产物/导入库（engine_sdk_boundary） |
| 17 | 9 | `?GDB_GetSkillNum@PAL_GDB@@QAEHH@Z` | `pal3/src/Data/PAL_GDB.cpp` (ok) | data/annotations/structs/PAL_GDB.json methods[0x00479130].name | 注解已有条目，生成定义缺失（emit_missing） |
| 18 | 9 | `?OpenScript@PalScript@@QAEPAVgbVFileSystem@@PBDD@Z` | `pal3/src/Script/PalScript.cpp` (fail) | data/annotations/structs/PalScript.json methods[0x0043aa00].n… | 定义所在单元编译失败（probe status=fail） |
| 19 | 8 | `?GetChildAt@UIScene@@QAEHXZ` | `pal3/src/UI/UIScene.cpp` (fail) | data/annotations/structs/UIScene.json methods[0x0043fae0].name | 定义所在单元编译失败（probe status=fail） |
| 20 | 7 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | `pal3/src/Misc/UIFrameWnd.cpp` (ok) | data/annotations/structs/UIFrameWnd.json methods（需新增条目） | 注解无该名字条目（annotation_missing） |

## 5. 读法与边界

- A 桶 438 条里，有注解条目但生成无定义（emit_missing）与注解完全无条目（annotation_missing）混排；逐条落点已在 JSON `rows[].annotation_field` 标明是「已有条目」还是「需新增条目」。
- B 桶 435 条全部通过 `owner_unit` 对 `probe_census` 的 status=fail 校验（脚本输出 `B fail mismatch 0`）；单元名与 status 见 §3.B。
- C 桶 44 条只认边界：`engine_sdk_boundary`、`__imp_` 导入 thunk、`_NtCurrentTeb/_WinMain/_TI/??_C@`、`dtor_thunk/nullsub`；不把 engine/CRT 符号当业务定义缺口。
- `owner_unit` 是「按定义单元/类名推出的应落 cpp」；类无 cpp 时给期望路径（如 `Misc/UIPushButton.cpp`），不代表文件当前存在。status 取 probe 快照，不随后续 codegen 树漂移。
- 本卡零副作用：未跑 apply/export/codegen/probe/match，未改 annotations、pipeline、pal3/src。

## 6. 自校验

- JSON `rows` = 917；三桶计数 438+435+44 = 917。
- 每桶 `top20` 长度均为 20（C 桶 44 条足够）。
- 文档计数与 JSON `counts` 逐一相同；B 桶 owner 对 probe fail 的 mismatch=0。
- **共享树基线不干净**：开工时 `git status --porcelain` 已带 #554 及其它卡未提交的 `globals.json`/`structs/*.json`/`pipeline/*` 改动；本卡只写本 doc 与 `link_unresolved_buckets.json` 两个写域文件，未 touch 其余。checklist6 的「只出现两文件」在共享树上字面不可满足，按实记为本条 false，不用提交动作掩盖。

## 附录 A：生成脚本逻辑

1. 读 `link_census.unresolved` 的 917 个符号与引用列表；读 `probe_census` 建 `unit -> status`。
2. 读 `link_missing_def_buckets.rows` 取 `def_unit/def_status`；缺失时按类名匹配 `pal3/src/**/<Class>.cpp`，无 cpp 用头文件目录推期望路径；自由函数落 `free_functions.cpp`。
3. 边界优先：engine triage 集合、`__imp_`、CRT/native、thunk/nullsub/字符串/异常类型；其次 owner status=fail 归 B；其余归 A。
4. 注解索引：`structs/*.json` 的 `methods[addr].name`、`functions.json` 的 `functions[addr].name`、`globals.json`；命中写已有条目，未命中写「需新增条目」。
5. 按 refs 降序取各桶 top20 与全局 top20，输出 JSON（`generated_by/command/rows` 齐备）。
