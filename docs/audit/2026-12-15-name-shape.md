# 未解析「名形不一致」对账（#775，只读）
- 人口：`unresolved_nonsub_triage` 152 = `idb_named` **129** + `true_external` 23；`仅 PE 导出名` **0**。
- 名形结论：**真名形不一致 0 条**。4 条 cc 是假阳性（VC6 自由函数 mangling 不编码 cc；thiscall/cdecl 产同一 `YAX`，改 cc 只改 ABI）；3 条 varargs 丢在生成端；48 条无现符号/注解；74 条一致。

## §1 口径
- “现符号”取当前 `data/annotations`；`target` 为 `link_census` 原始 mangled。差异元素：`@@YA/@@QA/@@UA`、参数串、`@Z`/`ZZ`、`static`、`methods` 归属。
- 只读：未改注解、未跑管线；调用点取 `pal3/src` 源文件行，指令取 `/tmp/pal3_probe` obj 的 capstone；未定义 ≠ 无调用点。

## §2 七个候选的复核结论
|类|条数|结论|改法|预计消条|
|---|---:|---|---|---:|
|not_emitted|4|名形一致，但 `pal3/src/free_functions.cpp` 不存在/定义未发射；VC6 自由函数 mangling 不含 cc|补 `free_functions.cpp` 定义；不要改 `sig_model.cc`|0|
|codegen_gap|3|LogMessage/Initialize 的 `sig_model.varargs` 已是 true，生成头参数无 `...`；FileSysInit 无注解|改生成端 `free_functions.h` 发射，或新增 FileSysInit 注解|0|
|missing_annotation|48|无现符号/注解|按 target 补注解并发射|0|
|consistent|74|名形一致|—|0|

## §3 not_emitted 的 4 条（mangler 假阳性）
|target|现注解|target cc|真实原因|源调用点|
|---|---|---|---|---|
|`?ResetContainerState@@YAXPAVUIWnd@@@Z`|functions[0x004422e0]|cdecl|定义未发射；mangling 与 cc 无关|`438d8c: e8 4f 95 00 00 call 0x4422e0`|
|`?PauseAllStreams@@YAXPAXE@Z`|functions[0x00456e20]|cdecl|定义未发射；mangling 与 cc 无关|`457041: e8 da fd ff ff call 0x456e20`|
|`?j_Method_4D70B0@@YA_NPAX@Z`|functions[0x00504e20]|cdecl|定义未发射；mangling 与 cc 无关|`source pal3/src/Combat/CCBStage.cpp:1546（obj 无 call）`|
|`?CheckUIVisible@@YA_NH@Z`|functions[0x0042c1c0]|cdecl|定义未发射；mangling 与 cc 无关|`53d273: e8 48 ef ee ff call 0x42c1c0`|

## §4 前 20 条工单
|#|refs|VA|target|现符号/注解|类型|改法|源调用点/obj|预计消条|
|---:|---:|---|---|---|---|---|---|---:|
|1|37|0x004422e0|`?ResetContainerState@@YAXPAVUIWnd@@@Z`|`functions[0x004422e0]`|not_emitted|补 `pal3/src/free_functions.cpp` 的 `ResetContainerState(UIWnd*)` 定义（IDB 有体 0x004422e0），不改 cc|`438d8c: e8 4f 95 00 00 call 0x4422e0`|0|
|2|1|0x00456e20|`?PauseAllStreams@@YAXPAXE@Z`|`functions[0x00456e20]`|not_emitted|补 `pal3/src/free_functions.cpp` 的 `PauseAllStreams(void*, unsigned char)` 定义，不改 cc|`457041: e8 da fd ff ff call 0x456e20`|0|
|3|1|0x00504e20|`?j_Method_4D70B0@@YA_NPAX@Z`|`functions[0x00504e20]`|not_emitted|补 `pal3/src/free_functions.cpp` 的同名定义，不改 cc|`source pal3/src/Combat/CCBStage.cpp:1546（obj 无 call）`|0|
|4|1|0x0042c1c0|`?CheckUIVisible@@YA_NH@Z`|`functions[0x0042c1c0]`|not_emitted|补 `pal3/src/free_functions.cpp` 的 `CheckUIVisible(int)` 定义，不改 cc|`53d273: e8 48 ef ee ff call 0x42c1c0`|0|
|5|2|0x0053d030|`?LogMessage@@YAPAU_iobuf@@PADZZ`|`functions[0x0053d030]`|codegen_gap|free_functions.h:145 的参数补 `...`；期望 `?LogMessage@@YAPAU_iobuf@@PADZZ`|`pal3/src/GameBase/Logger.cpp:242 LogMessage("_Exception: %s");`|0|
|6|1|IDB无VA待定|`?FileSysInit@@YAHZZ`|`FileSysInit`|codegen_gap|新增 functions.json 注解（int cdecl FileSysInit(...)）；期望 `?FileSysInit@@YAHZZ`|`pal3/src/GameBase/PAL3.cpp:202 FileSysInit();`|0|
|7|1|0x00528190|`?Initialize_8190@@YA_NPADKZZ`|`functions[0x00528190]`|codegen_gap|free_functions.h:128 的参数补 `...`；期望 `?Initialize_8190@@YA_NPADKZZ`|`pal3/src/Misc/gbBinkVideo.cpp:452 Initialize_8190("SOFTWARE\\SOFTSTAR\\PAL3_S_GAME",(DWORD)"S_GAME_B");`|0|
|8|32|IDB无VA待定|`?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A`|`_TI1_AV_Exception__`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`无直接调用点`|0|
|9|9|IDB无VA待定|`?PopMatrixStacks@@YIXPAX@Z`|`PopMatrixStacks`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`pal3/src/GameBase/Logger.cpp:42: PopMatrixStacks();`|0|
|10|9|IDB无VA待定|`?PushMatrixStacks@@YIXPAX@Z`|`PushMatrixStacks`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`pal3/src/GameBase/Logger.cpp:21: PushMatrixStacks(v5);`|0|
|11|5|IDB无VA待定|`??1PalScriptWaitObj@@UAE@XZ`|`PalScriptWaitObj`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`pal3/src/Misc/PalScriptWaitObj.h:21: virtual ~PalScriptWaitObj();`|0|
|12|2|IDB无VA待定|`?aUiCombatPointe@@3PADA`|`aUiCombatPointe`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`无直接调用点`|0|
|13|2|IDB无VA待定|`?gbLoadLightFile@@YAPAXPBD@Z`|`gbLoadLightFile`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`pal3/src/Script/PalScript.cpp:6697: this[1].m_RoleSlotArray.overlay.m_nDialogResult = (int)gbLoadLightFile(Buffer);`|0|
|14|2|IDB无VA待定|`??0MUIDialog@@QAE@XZ`|`MUIDialog`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`pal3/src/Misc/MUIDialog.h:14: MUIDialog();`|0|
|15|2|IDB无VA待定|`?PalScript_Cleanup@@YAHZZ`|`PalScript_Cleanup`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`pal3/src/Misc/UITitle_ArcSave.cpp:23: int PalScript_Cleanup(...);`|0|
|16|1|IDB无VA待定|`?dword_5D8C3C@@3HA`|`dword_5D8C3C`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`无直接调用点`|0|
|17|1|IDB无VA待定|`?aWa014@@3PADA`|`aWa014`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`无直接调用点`|0|
|18|1|IDB无VA待定|`?aWa015@@3PADA`|`aWa015`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`无直接调用点`|0|
|19|1|IDB无VA待定|`?aUiCombatResult@@3PADA`|`aUiCombatResult`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`无直接调用点`|0|
|20|1|IDB无VA待定|`?aWa012@@3PADA`|`aWa012`|missing_annotation|新增注解条目：name 用 target name；sig_model 按 target mangled 的 member/free、参数串、@Z/ZZ 填；expected 即 expected_mangled|`无直接调用点`|0|

## §5 与 #771 的 97 条无 decomp 的关系
- `#771` 的 97 条是 `link_census` 中 `sub_*` 且 `function_identity` 无析出体的条目；本卡 129 条是**具名未解析**（mangled 名，无 `sub_`），两者符号集合交集 **0**。
- 因此 `ResetContainerState` 等 4 条 not_emitted 不在 #771 的 97 内；`between_std_methods` 的无析出体问题与本卡“未发射”不是同一集合，不能拿 #771 的 97 当本卡分母。

## §6 风险与限制
- 4 条 not_emitted 不要直接改 `sig_model.cc`：自由函数 `YAX` 不编码约定，改 cc 只会改 ABI、不改 mangled/unresolved；应先补定义。
- `FileSysInit` target=`?FileSysInit@@YAHZZ`（varargs），当前 decomp `int __cdecl FileSysInit()`、functions.json 无注解；这是新增注解+发射，不是改现有 varargs。
- 48 条无现符号项里 13 条无 VA/无源调用点，只能作为“补注解/定义”工单；不声称它们能被名字修消。

## §7 复现
```bash
python3 /tmp/build775.py  # 读 triage + annotations + /tmp/pal3_probe objdump -t
rg -n "ResetContainerState|LogMessage|FileSysInit|Initialize_8190" pal3/src
```
