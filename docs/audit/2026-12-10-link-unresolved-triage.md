# 链接 unresolved 四桶归因（#658）

生成时间：2026-12-10 18:15 +08:00
任务：`tsk_01M9FDMX9736DT4JR8GZ16`（#658）
只读范围：本次未改 `pal3/src`、`data/annotations/`、`pipeline/`；未保留 `link_census.json` 刷新（见 §0）。

## 0. 三次读数：2460 / 735 / 678

| 读数 | 时间 | 单元 | unresolved | 来源 |
|---|---|---:|---:|---|
| 卡面 2,460 | 15:2x（他人 codegen 进行中） | 210/231 linked | 2,460 | 任务卡 #658 背景；洞渊书面说明：21 个单元没链上，数字偏大且不可复现 |
| 基线 735 | 2026-12-10T09:28:38 | — | 735 | `data/status/link_census.json`（本卡未刷新，已还原） |
| 本次 678 / 1,037 站点 | 2026-12-10T18:10:00+08:00 | 231/231 linked | 678 符号 / 1,037 站点 | 本次 `link_probe.py --check --keep-objs` |

关键对照：

- 卡面 2,460 是 **15:2x 在他人 codegen 进行中的树上**跑的 `link_probe --check`，当时 `units_linked 210/231`（21 个单元没链上），数字偏大且不可复现。
- 本次是 **231/231 单元、0 skipped、678 符号/1,037 站点**；基线 735 是 09:28 旧树、同样 231 单元。
- 735→678 是这之间合并的注解/生成器改动造成的真减少，不是少链接单元；678 不是“少链接了 21 个单元”的结果（本次单元更多）。
- **洞渊已书面改判：以本次 678 符号/1,037 站点为准，2,460 作废。**
- `link_probe --check` 在“无回归”时自动刷新了 `link_census.json`（735→678）；已立即 `git checkout -- data/status/link_census.json` 还原为 735，当前基线未改。
- **洞渊已书面确认**：以本次实测 678 符号/1,037 站点作为 #658 的归因口径，2,460 作废。

## 1. 四桶汇总

| 桶 | 符号数 | 引用站点 | 判据 |
|---|---:|---:|---|
| 失败单元 | 0 | 0 | 引用方 TU 在 `probe_census` 中 `status=ok`；231/231 |
| 从未发射 | 625 | 915 | PDB/注解/functions/globals 有声明或二进制有体，但生成端无定义 |
| CRT / 导入库 | 40 | 101 | CRT、Win32、gbengine、Bink、DX9、异常元数据、外部域 |
| 真幻影 | 13 | 21 | 无 PDB/注解/函数索引/外部库匹配，属 codegen 虚构引用 |

合计：**678 符号 / 1,037 站点**；`625+40+13=678`，`915+101+21=1,037`。

## 2. 从未发射（625 / 915）

VA 来源分账（仅本桶）：`annotation=88`、`identity=328`、`pdb_pal3a=67`、`annotation_invalid=2`、`none（多为数据符号无 VA）=140`；`UIFrameContainer`/`GameObject` 的 ctor 注解键落在 `.rdata` vtable，已标 `annotation_invalid`，不计入 annotation。`pdb_pal3a` 共 67 条，其中 **34 条**地址落在本镜像 `.text`（0x401000–0x5695D0）之外，已显式标为非本镜像，不能当本镜像函数入口；其余 PDB 地址虽在 `.text` 内，来源仍是 PDB，不应优先于注解 VA。

代表：

| 符号 | 站点 | VA | va_source | 证据 |
|---|---:|---|---|---|
| `?ResetContainerState@@YAXPAVUIWnd@@@Z` | 37 | 0x004422e0 | annotation | functions.json 注解；UI 容器重置 helper |
| `?sub_445E50@@YAHH@Z` | 26 | 0x00445e50 | annotation | functions.json 注解；CCBUIPanel 可见性谓词 |
| `??0UIWnd@@QAE@XZ` | 25 | 0x00445aa0 | annotation | 本镜像 UIWnd ctor；不是 PDB 的 0x004D4A28 |
| `?HideAll_3DE40@@YIXH@Z` | 16 | 0x0043de40 | annotation | functions.json 注解 |
| `?DestroyEffect@CEffObj@@UAEXXZ` | 12 | 0x00401800 | annotation | methods 注解 |
| `?Create@UIFrameWnd@@...` | 8 | 0x004BFBBE | pdb_pal3a | PDB 名匹配；地址在 .text 内，来源仍是 PDB |
| `??0UIFrameContainer@@QAE@XZ` | 8 | — | annotation_invalid | 注解键 0x0056ADD0 是 `.rdata` vtable，不是 ctor；真 ctor 待证 |
| `?Render@CCBLineupWindow@@UAEXXZ` | 1 | 0x006D63A8 | pdb_pal3a | PDB 地址在镜像外，仅作名/形参考 |

根因方向：注解/声明在生成头里存在，但 `pal3/src` 对应 `.cpp` 没有定义，或定义被 `skip/exclude` 排除。数据符号（`?a...@@3`、`?dword_...@@3`）也在此桶：生成端只有 extern 引用，没有数据定义；这类没有可靠 VA，标 `none`。

动作：按“先补定义、再删虚构引用”的顺序处理；能用 annotation 表达的回到 annotation，不能用注释表达的才在生成端删引用。完整逐条见 JSON `buckets.never_emitted`。

## 3. CRT / 导入库（40 / 101）

每条均带 `library` / `lib_path` / `library_note`（JSON 同字段）。按库汇总：

| 库 | 条数 | 路径/开关 | 备注 |
|---|---:|---|---|
| `gbengine.lib` | 9 | `build/gbengine/gbengine.lib` 或 `thirdparty/pal3-redivivus/thirdparty/gbengine.lib` | gbLightObj/gbColorQuad/gbGfxManager/gbLoadLightFile/Push/PopMatrixStacks |
| `libcmt.lib` | 14 | `tools/vc6/Lib/libcmt.lib` | `/MT` 静态 CRT、异常元数据、crt_init 启动对象 |
| `advapi32.lib` | 5 | `tools/vc6/Lib/advapi32.lib` | Reg* 注册表 API |
| `binkw32.lib` | 10 | `original/binkw32.dll`（仓库无 .lib，需 `lib.exe /def` 生成） | Bink 导入库缺失 |
| `d3dx9.lib` | 1 | `tools/vc6/Lib/d3dx9.lib` | `_D3DXVec3Normalize@8` |
| `dinput8.lib` | 1 | `tools/vc6/Lib/dinput8.lib` | `DirectInput8Create` |
| `ntdll.lib` | 1 | `tools/vc6/Lib/ntdll.lib`（当前缺失；可用 `i686-w64-mingw32/lib/libntdll.a` 或从 ntdll.dll 生成） | `_NtCurrentTeb` |
| `non-game-domain` | 1 | `data/annotations/decompile_plan/class_exclusions.json#PalScript_Cleanup` | 不链库，应在生成端移除 |

逐条：

| 符号 | 站点 | 库 | 路径/开关 | 备注 |
|---|---:|---|---|---|
| `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | 32 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | VC6 CRT 异常元数据（/MT） |
| `?PopMatrixStacks@@YIXPAX@Z` | 9 | gbengine.lib | `build/gbengine/gbengine.lib（或 thirdparty/pal3-redivivus/thirdparty/gbengine.lib）` | gbengine 导出；external_exclusions 当前误判 crt_runtime 的两条需改判 |
| `?PushMatrixStacks@@YIXPAX@Z` | 9 | gbengine.lib | `build/gbengine/gbengine.lib（或 thirdparty/pal3-redivivus/thirdparty/gbengine.lib）` | gbengine 导出；external_exclusions 当前误判 crt_runtime 的两条需改判 |
| `_NtCurrentTeb` | 6 | ntdll.lib | `tools/vc6/Lib/ntdll.lib（当前缺失；可用 i686-w64-mingw32/lib/libntdll.a 或从 ntdll.dll 生成）` | Win32 ntdll 导入 |
| `__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z` | 4 | gbengine.lib | `build/gbengine/gbengine.lib（或 thirdparty/pal3-redivivus/thirdparty/gbengine.lib）` | gbengine 导出；external_exclusions 当前误判 crt_runtime 的两条需改判 |
| `?gbLoadLightFile@@YAPAXPBD@Z` | 2 | gbengine.lib | `build/gbengine/gbengine.lib（或 thirdparty/pal3-redivivus/thirdparty/gbengine.lib）` | gbengine 导出；external_exclusions 当前误判 crt_runtime 的两条需改判 |
| `__imp__RegSetValueExA@24` | 2 | advapi32.lib | `tools/vc6/Lib/advapi32.lib` | Win32 注册表 API |
| `__imp__RegOpenKeyExA@20` | 2 | advapi32.lib | `tools/vc6/Lib/advapi32.lib` | Win32 注册表 API |
| `__imp__RegCloseKey@4` | 2 | advapi32.lib | `tools/vc6/Lib/advapi32.lib` | Win32 注册表 API |
| `__imp__RegCreateKeyExA@36` | 2 | advapi32.lib | `tools/vc6/Lib/advapi32.lib` | Win32 注册表 API |
| `?PalScript_Cleanup@@YAHZZ` | 2 | non-game-domain | `data/annotations/decompile_plan/class_exclusions.json#PalScript_Cleanup` | 非游戏域，不链库；应在生成端移除 |
| `?compiler_init_005090A0@@YAXXZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?DirectInput8Create@@YAHZZ` | 1 | dinput8.lib | `tools/vc6/Lib/dinput8.lib` | DirectInput8 |
| `?sub_404380@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?sub_404350@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `__imp_??0gbColorQuad@@QAE@K@Z` | 1 | gbengine.lib | `build/gbengine/gbengine.lib（或 thirdparty/pal3-redivivus/thirdparty/gbengine.lib）` | gbengine 导出；external_exclusions 当前误判 crt_runtime 的两条需改判 |
| `_BinkOpenMiles` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkSetSoundSystem` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkOpenDirectSound` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkClose` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkWait` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkNextFrame` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkCopyToBuffer` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkDoFrame` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkSetVolume` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_BinkOpen` | 1 | binkw32.lib | `original/binkw32.dll（仓库无 .lib，需用 lib.exe /def 生成）` | Bink SDK 导入库缺失 |
| `_D3DXVec3Normalize@8` | 1 | d3dx9.lib | `tools/vc6/Lib/d3dx9.lib` | DX9 Summer 2003 |
| `?sub_5427A5@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?sub_543C42@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ` | 1 | gbengine.lib | `build/gbengine/gbengine.lib（或 thirdparty/pal3-redivivus/thirdparty/gbengine.lib）` | gbengine 导出；external_exclusions 当前误判 crt_runtime 的两条需改判 |
| `__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ` | 1 | gbengine.lib | `build/gbengine/gbengine.lib（或 thirdparty/pal3-redivivus/thirdparty/gbengine.lib）` | gbengine 导出；external_exclusions 当前误判 crt_runtime 的两条需改判 |
| `?sub_407790@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?sub_401070@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?sub_407EC0@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?SingletonThunk_00431E70@@YAPAVPtrArray@@XZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?SingletonThunk_00431EC0@@YAPAVPtrArray@@XZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `_unknown_libname_525` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?sub_541470@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `?sub_4019F0@@YAHZZ` | 1 | libcmt.lib | `tools/vc6/Lib/libcmt.lib` | CRT/启动对象（按 external_exclusions crt_init/crt_runtime） |
| `__imp__RegQueryValueExA@24` | 1 | advapi32.lib | `tools/vc6/Lib/advapi32.lib` | Win32 注册表 API |

`PushMatrixStacks` / `PopMatrixStacks` 当前在 `external_exclusions` 被判 `crt_runtime`，但名字与调用形属 gbengine 矩阵栈 API；若确认来自 gbengine，应把 reason 改为 `gbengine_import` 并补 `/LIBPATH`，否则会持续 unresolved。

## 4. 真幻影（13 / 21）

| 符号 | 站点 | 生成端位置 | 说明 |
|---|---:|---|---|
| `?_purevi_1@PAL3VisNode@@UAEXXZ` | 5 | `pal3/src/Role/Role.h:80` | 纯虚占位，无二进制体 |
| `?_import_6@PAL3VisNode@@UAEXXZ` | 3 | `pal3/src/Misc/ScreenEffectNode.h:30` | import 占位，无体 |
| `?_import_2@PAL3VisNode@@UAEXXZ` | 3 | `pal3/src/Misc/ScreenEffectNode.h:26` | 同上 |
| `?v2_slot_1@CEffSParticle@@UAEXXZ` | 1 | `pal3/src/Effect/CEffSParticle.h:46` | 纯虚槽（0x55434f）无体 |
| `?_import_2@RenderTargetNode@@UAEXXZ` | 1 | `pal3/src/Misc/ScreenEffectNode.h:26` | 同上 |
| `?_import_6@ScreenEffectNode@@UAEXXZ` | 1 | `pal3/src/Misc/ScreenEffectNode.h:30` | 同上 |
| `?_import_2@ScreenEffectNode@@UAEXXZ` | 1 | `pal3/src/Misc/ScreenEffectNode.h:26` | 同上 |
| `?_import_6@UI3DModelNode@@UAEXXZ` | 1 | `pal3/src/Misc/ScreenEffectNode.h:30` | 同上 |
| `?_import_2@UI3DModelNode@@UAEXXZ` | 1 | `pal3/src/Misc/ScreenEffectNode.h:26` | 同上 |
| `?HandleDllEntryUITitle@@YGHHHH@Z` | 1 | `pal3/src/free_functions.h:114` | 注解声明 VA 0x0047e536 不在函数索引 |
| `?_purevi_0@TextureLib@@UAEXXZ` | 1 | `pal3/src/Render/RenderTarget3.h:17` | 纯虚占位 |
| `?HandleDllEntryRoleSystem@@YGHHHH@Z` | 1 | `pal3/src/free_functions.h:113` | 注解声明 VA 0x005329be 不在函数索引 |
| `?_purevi_0@RenderTarget3@@UAEXXZ` | 1 | `pal3/src/Render/RenderTarget3.h:17` | 纯虚占位 |

这 13 条应走生成器/声明模型修正，不应靠链库解决；`_purevi_*`/`_import_*` 是生成端虚构的“有调用、无定义”占位。

## 5. 优先级建议

1. **先链库**（约 101 站点）：gbengine.lib、libcmt.lib、advapi32.lib、binkw32.lib、d3dx9.lib、dinput8.lib、ntdll.lib；`Push/PopMatrixStacks` 需先确认并在 external_exclusions 改判。
2. **再清真幻影 13 条**（21 站点）：`_purevi_*` / `_import_*` 应有声明模型（纯虚或 import 占位），不能让它们进入实调用；`HandleDllEntry*` 需确认是否 DLL 入口声明，不能当普通函数发射。
3. **最后补从未发射 625 条**：优先 Top15（约 170 站点），按“有体但无定义 → 补定义；只有声明无体 → 删引用/改注解”分流；数据符号单独做 globals 定义；`pdb_pal3a` 的 67 条先补本镜像 VA，不能直接把 PDB 地址写进定义。
4. 卡面 2,460 已由洞渊书面改判作废；本卡以实测 678 符号/1,037 站点为准。

## 6. 复现

```
python3 pipeline/link_probe.py --check --keep-objs
# 本次：231/231 objs, LNK2001 1037 sites / 678 symbols, LNK2005 1, LNK1120 1
# 明细：/tmp/link_census_658_current.json
python3 -m json.tool data/status/link_unresolved_triage_20261210.json >/dev/null
```

`data/status/link_census.json` 已还原为 735；本次不刷新基线。
