# 未解析非 sub_ 152 条：三分类与归因（#765，只读）

- 人口：`data/status/link_census.json`（generated `2026-12-14T17:56:26`）unresolved **292**；剔除 `?sub_` **140**，余 **152**。
- 分类：**有 IDB 具名 129 / 仅 PE 导出名 0 / 真外部导入 23**（合计152）。

## §0 结论

- **129 条有 IDB 具名**，不是外部库缺失；按 root_cause 补 annotation/原型/发射。
- **0 条仅 PE 导出名**：原 `_unknown_libname_525` 已改判 **IDA 未解析库名/真外部**，不冒充 PE 导出。
- **23 条真外部导入**：Bink/D3DX/Reg/NtCurrentTeb/DirectInput/gbengine + `_unknown_libname`，只记账不补体。
- `_TI1_AV_Exception__` 是异常 ThrowInfo，**必须发射**，不能 ignore。
- 本卡只读：仅新增 doc + `data/status/unresolved_nonsub_triage.json`；5 个 structs M 文件（CCBCamControl/CCBItemWindow/CCBStageCam/CCBUICtrl/GRPinput，mtime 22:59）非本卡写入，未改动。

## §1 分类口径

| 桶 | 判据 | 条数 |
|---|---|---:|
| 有 IDB 具名 | 未解析名可在 IDB/annotations 具名（含 ctor/dtor/成员/全局名），排除纯导入修饰 | 129 |
| 仅 PE 导出名 | PE 导出表且无 IDB 名的符号；本快照为 0 | 0 |
| 真外部导入 | `__imp_`/Bink/D3DX/Reg/NtCurrentTeb/DirectInput/gbengine/IDA unknown libname | 23 |

## §2 有 IDB 具名

根因分布：`body_in_binary_not_annotated` 41, `definition_exists_not_annotated` 28, `body_exists_not_emitted` 22, `vtable_import_thunk` 17, `phantom_ctor_dtor` 7, `inherited_or_phantom_slot` 6, `external_lib_symbol` 3, `compiler_throw_info` 1, `declaration_only_stub` 1, `phantom_string_global` 1, `idb_name_not_in_family_snapshot` 1, `prototype_signature_mismatch` 1。

### §2.1 Top20（IDB 方法 VA 可对齐的行，按 refs 降序；原始符号 + 首 3 条指令）

| # | 符号 | refs | root_cause | VA | 首 3 条指令 |
|---:|---|---:|---|---|---|
| 1 | `?DestroyEffect@CEffObj@@UAEXXZ` | 12 | body_in_binary_not_annotated | 0x00401800 | 401800:	c3                   	ret<br>401801:	90                   	nop<br>401802:	90                   	nop |
| 2 | `?ctor@UIProgressBar@@QAEPAHXZ` | 8 | body_in_binary_not_annotated | 0x00439030 | 439030:	6a ff                	push   0xffffffff<br>439032:	68 98 fa 55 00       	push   0x55fa98<br>439037:	64 a1 00 00 00 00    	mov    eax,fs:0x0 |
| 3 | `??0UIButton@@QAE@XZ` | 5 | body_in_binary_not_annotated | 0x0043f7f0 | 43f7f0:	51                   	push   ecx<br>43f7f1:	56                   	push   esi<br>43f7f2:	57                   	push   edi |
| 4 | `?GetType@PalScriptWaitObj@@UAEXXZ` | 5 | body_in_binary_not_annotated | 0x0044ab00 | 44ab00:	8b 41 f4             	mov    eax,DWORD PTR [ecx-0xc]<br>44ab03:	c3                   	ret<br>44ab04:	90                   	nop |
| 5 | `?SetTargetRotation@RoleSystem@@QAEXPAUgbVec3D@@@Z` | 5 | body_in_binary_not_annotated | 0x00416490 | 416490:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4]<br>416494:	6a 00                	push   0x0<br>416496:	6a 00                	push   0x0 |
| 6 | `?UpdateFrame@PalScriptWaitObj@@UAEXXZ` | 5 | body_in_binary_not_annotated | 0x004af760 | 4af760:	c2 04 00             	ret    0x4<br>4af763:	90                   	nop<br>4af764:	90                   	nop |
| 7 | `??1PalScript@@UAE@XZ` | 2 | body_in_binary_not_annotated | 0x0043a1f0 | 43a1f0:	6a ff                	push   0xffffffff<br>43a1f2:	68 73 fb 55 00       	push   0x55fb73<br>43a1f7:	64 a1 00 00 00 00    	mov    eax,fs:0x0 |
| 8 | `?ctor@UIScene@@QAEPAHXZ` | 2 | body_in_binary_not_annotated | 0x0043bce0 | 43bce0:	56                   	push   esi<br>43bce1:	8b f1                	mov    esi,ecx<br>43bce3:	e8 b8 9d 00 00       	call   0x445aa0 |
| 9 | `??1RenderTarget3@@UAE@XZ` | 1 | phantom_ctor_dtor | 0x004b6ca0 | 4b6ca0:	c7 01 6c f3 56 00    	mov    DWORD PTR [ecx],0x56f36c<br>4b6ca6:	c3                   	ret<br>4b6ca7:	90                   	nop |
| 10 | `?Attach@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x00542090 | 542090:	ff 25 e8 a2 56 00    	jmp    DWORD PTR ds:0x56a2e8<br>542096:	ff 25 e4 a2 56 00    	jmp    DWORD PTR ds:0x56a2e4<br>54209c:	ff 25 c8 a5 56 00    	jmp    DWORD PTR ds:0x56a5c8 |
| 11 | `?AttachSelf@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x00542096 | 542096:	ff 25 e4 a2 56 00    	jmp    DWORD PTR ds:0x56a2e4<br>54209c:	ff 25 c8 a5 56 00    	jmp    DWORD PTR ds:0x56a5c8<br>5420a2:	ff 25 08 a5 56 00    	jmp    DWORD PTR ds:0x56a508 |
| 12 | `?CloseCommandDialog@CCBUICtrl@@QAEHXZ` | 1 | body_in_binary_not_annotated | 0x004e4d50 | 4e4d50:	e8 7b 3e f2 ff       	call   0x408bd0<br>4e4d55:	a1 18 99 7a 01       	mov    eax,ds:0x17a9918<br>4e4d5a:	6a 00                	push   0x0 |
| 13 | `?Compute@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x005420a8 | 5420a8:	ff 25 b8 a5 56 00    	jmp    DWORD PTR ds:0x56a5b8<br>5420ae:	ff 25 b4 a5 56 00    	jmp    DWORD PTR ds:0x56a5b4<br>5420b4:	ff 25 b0 a5 56 00    	jmp    DWORD PTR ds:0x56a5b0 |
| 14 | `?CreateTask@CEffSParticle@@UAEPADD@Z` | 1 | body_in_binary_not_annotated | 0x004d5860 | 4d5860:	83 e9 0c             	sub    ecx,0xc<br>4d5863:	e9 98 f6 ff ff       	jmp    0x4d4f00<br>4d5868:	cc                   	int3 |
| 15 | `?Draw@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x005420cc | 5420cc:	ff 25 0c a2 56 00    	jmp    DWORD PTR ds:0x56a20c<br>5420d2:	ff 25 10 a2 56 00    	jmp    DWORD PTR ds:0x56a210<br>5420d8:	ff 25 6c a2 56 00    	jmp    DWORD PTR ds:0x56a26c |
| 16 | `?EnableShadow@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x00542072 | 542072:	ff 25 18 a5 56 00    	jmp    DWORD PTR ds:0x56a518<br>542078:	ff 25 14 a5 56 00    	jmp    DWORD PTR ds:0x56a514<br>54207e:	ff 25 10 a5 56 00    	jmp    DWORD PTR ds:0x56a510 |
| 17 | `?GetAABBox@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x00542078 | 542078:	ff 25 14 a5 56 00    	jmp    DWORD PTR ds:0x56a514<br>54207e:	ff 25 10 a5 56 00    	jmp    DWORD PTR ds:0x56a510<br>542084:	ff 25 0c a5 56 00    	jmp    DWORD PTR ds:0x56a50c |
| 18 | `?GetBoundSphere@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x0054207e | 54207e:	ff 25 10 a5 56 00    	jmp    DWORD PTR ds:0x56a510<br>542084:	ff 25 0c a5 56 00    	jmp    DWORD PTR ds:0x56a50c<br>54208a:	ff 25 1c a3 56 00    	jmp    DWORD PTR ds:0x56a31c |
| 19 | `?GetBoundSphere_5420b4@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x005420b4 | 5420b4:	ff 25 b0 a5 56 00    	jmp    DWORD PTR ds:0x56a5b0<br>5420ba:	ff 25 ac a5 56 00    	jmp    DWORD PTR ds:0x56a5ac<br>5420c0:	ff 25 04 a2 56 00    	jmp    DWORD PTR ds:0x56a204 |
| 20 | `?GetEffectOnPoint@WeatherEffectNode@@UAEXXZ` | 1 | vtable_import_thunk | 0x005420ae | 5420ae:	ff 25 b4 a5 56 00    	jmp    DWORD PTR ds:0x56a5b4<br>5420b4:	ff 25 b0 a5 56 00    	jmp    DWORD PTR ds:0x56a5b0<br>5420ba:	ff 25 ac a5 56 00    	jmp    DWORD PTR ds:0x56a5ac |

Top20 仅取 VA 可按 IDB 方法键对齐的 20 行（保证每条有指令原文）；其余 129 行中无 VA 的见 JSON `va=null, va_reason`。完整 152 行的 refs/root/action/va/insn 见 JSON。

## §3 仅 PE 导出名（0 条）

当前 152 条中没有「仅在 PE 导出表、无 IDB 名」的符号。`_unknown_libname_525` 是 IDA 未解析库名，已归 §4 真外部，桶名不再写 PE 导出。检索命令：`grep -n "_unknown_libname_525" data/status/link_census.json`。

## §4 真外部导入

| 符号 | refs | 库/来源 | evidence | action |
|---|---:|---|---|---|
| `unresolved external symbol _NtCurrentTeb` | 6 | MSVC CRT/ntdll | `导入修饰名 unresolved external symbol _NtCurrentTeb; link_census refs=6; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)` | 4 | gbengine.lib / gbengine.dll | `导入修饰名 (__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z); link_census refs=4; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol __imp__RegSetValueExA@24` | 2 | advapi32.lib / advapi32.dll | `导入修饰名 unresolved external symbol __imp__RegSetValueExA@24; link_census refs=2; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol __imp__RegOpenKeyExA@20` | 2 | advapi32.lib / advapi32.dll | `导入修饰名 unresolved external symbol __imp__RegOpenKeyExA@20; link_census refs=2; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol __imp__RegCloseKey@4` | 2 | advapi32.lib / advapi32.dll | `导入修饰名 unresolved external symbol __imp__RegCloseKey@4; link_census refs=2; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol __imp__RegCreateKeyExA@36` | 2 | advapi32.lib / advapi32.dll | `导入修饰名 unresolved external symbol __imp__RegCreateKeyExA@36; link_census refs=2; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `?DirectInput8Create@@YAHZZ` | 1 | unknown import | `导入修饰名 ?DirectInput8Create@@YAHZZ; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `(__imp_??0gbColorQuad@@QAE@K@Z)` | 1 | gbengine.lib / gbengine.dll | `导入修饰名 (__imp_??0gbColorQuad@@QAE@K@Z); link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkOpenMiles` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkOpenMiles; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkSetSoundSystem` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkSetSoundSystem; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkOpenDirectSound` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkOpenDirectSound; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkClose` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkClose; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkWait` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkWait; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkNextFrame` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkNextFrame; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkCopyToBuffer` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkCopyToBuffer; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkDoFrame` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkDoFrame; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkSetVolume` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkSetVolume; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _BinkOpen` | 1 | binkw32.lib / binkw32.dll | `导入修饰名 unresolved external symbol _BinkOpen; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _D3DXVec3Normalize@8` | 1 | d3dx9.lib / d3dx9_*.dll | `导入修饰名 unresolved external symbol _D3DXVec3Normalize@8; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 1 | gbengine.lib / gbengine.dll | `导入修饰名 (__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ); link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 1 | gbengine.lib / gbengine.dll | `导入修饰名 (__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ); link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |
| `unresolved external symbol _unknown_libname_525` | 1 | MSVC CRT / IDA unknown_libname | `导入修饰名 unresolved external symbol _unknown_libname_525; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | 先查 MSVC 默认库/CRT；确认链接器残留后记 external_exclusions，不写伪体 |
| `unresolved external symbol __imp__RegQueryValueExA@24` | 1 | advapi32.lib / advapi32.dll | `导入修饰名 unresolved external symbol __imp__RegQueryValueExA@24; link_census refs=1; lib_overrides 未为该符号提供本地库（当前仅 ??1gbLightObj 有 override）` | external_exclusions/ignore_call_names 记账；不补游戏体 |

## §5 处理建议

1. **IDB 具名 129**：`body_in_binary_not_annotated`/`definition_exists_not_annotated` 补注解；`body_exists_not_emitted` 修发射；`vtable_import_thunk` 只做 alias/记账；`FileSysInit`/`PalScript_Cleanup` 先修原型；`_TI1` 必须发射。
2. **真外部 23**：`external_exclusions`/`ignore_call_names`；`lib_overrides` 当前仅 `??1gbLightObj`，其余 Bink/D3DX/Reg 需外部库。

## §6 复现

```bash
python - <<'PY'
import json
u=json.load(open("data/status/link_census.json"))["unresolved"]
print(len(u),len([k for k in u if not k.startswith("?sub_")]))
PY
```

