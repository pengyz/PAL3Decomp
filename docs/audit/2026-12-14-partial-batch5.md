# #743 L1 工单第四批 40 条 + 四批 annotation 合并表

- 只读。人口 `data/status/s4_diff_detail.json`（无 `generated_at` 字段，mtime **2026-12-14T13:17:28**）**2712** 条；`s4_baseline.partial=2719`，7 条未进 detail。
- 与 #728/#730/#732/#740 前 160 条按 `(symbol,va)` 去重，重叠 **0**，剩余 **2552**；按 `(n_diff,symbol)` 升序取 `n_diff=7 余12 + n_diff=8 全27 + n_diff=9 第1条 = 40`。
- capstone 指令取 `original/PAL3.exe` 与 `/tmp/pal3_probe` COFF 符号；每行最多列 4 处差异。

## 0. 结论

40 条：结构差异 21、全局/立即数 5、尾形 4、调用形 4、偏移 6；修层 **annotation 14 / generator 22 / unfixable 4**。

四批 annotation 合并 **32 条**：**ready 7**；blocked **25**（layout 9、globals 9、sig 7）。

## 1. 40 条逐条

| # | n | 文件 | symbol / VA | capstone 原指令 → 编指令（最多4处） | 类/修层 | 为什么这桶 |
|---:|---:|---|---|---|---|---|
| 1 | 7 | `pal3/src/Scene/CameraCtrl.cpp` | `?OnIdle@CameraCtrl@@QAEXXZ` / `0x004be910` | mov dword ptr [ecx], 0x56f510 → jmp 5<br>mov dword ptr [ecx], 0x56f510 → nop<br>jmp 0x41cbc0 → nop<br>jmp 0x41cbc0 → nop | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 2 | 7 | `pal3/src/Scene/CameraCtrl.cpp` | `?OnIdleB@CameraCtrl@@QAEXXZ` / `0x004beaa0` | mov dword ptr [ecx], 0x56f52c → jmp 5<br>mov dword ptr [ecx], 0x56f52c → nop<br>jmp 0x41cbc0 → nop<br>jmp 0x41cbc0 → nop | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 3 | 7 | `pal3/src/Combat/CCBStage.cpp` | `?ProcessAction@CCBStage@@QAE_NPAUHWND__@@@Z` / `0x004e0530` | cmp eax, dword ptr [0x17a9920] → mov edx, dword ptr [0]<br>cmp eax, dword ptr [0x17a9920] → mov edx, dword ptr [0]<br>sete al → xor ecx, ecx<br>sete al → xor ecx, ecx | 全局/立即数 / annotation/globals | 原 cmp eax,[0x17a9920] vs 编 [0]（重定位占位）；0x17a9920 无 globals 名，需补条目后重编 |
| 4 | 7 | `pal3/src/Scene/CameraCtrl.cpp` | `?RenderFadeEffect@CameraCtrl@@QAEXXZ` / `0x004bebf0` | mov dword ptr [ecx], 0x56f548 → jmp 5<br>mov dword ptr [ecx], 0x56f548 → nop<br>jmp 0x41cbc0 → nop<br>jmp 0x41cbc0 → nop | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 5 | 7 | `pal3/src/Scene/CameraCtrl.cpp` | `?RenderFadeEffectB@CameraCtrl@@QAEXXZ` / `0x004bed40` | mov dword ptr [ecx], 0x56f564 → jmp 5<br>mov dword ptr [ecx], 0x56f564 → nop<br>jmp 0x41cbc0 → nop<br>jmp 0x41cbc0 → nop | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 6 | 7 | `pal3/src/Combat/CCBMagicWindow.cpp` | `?Reset@CCBMagicWindow@@QAEXHH@Z` / `0x0051bb00` | or eax, 0xffffffff → pop ebx<br>or eax, 0xffffffff → ret 8<br>or eax, 0xffffffff → ret 8<br>pop ebx → ret 8 | 尾形 / generator | 原 or eax,-1/pop/ret vs 编 pop/ret；尾返回物/寄存器序差，归生成器 |
| 7 | 7 | `pal3/src/Combat/CCBStage.cpp` | `?ScanTurnSlots@CCBStage@@QAEDXZ` / `0x00504a80` | je 0x504a9d → je 0x1e<br>jl 0x504a88 → jge 0x24<br>jl 0x504a88 → jge 0x24<br>ret → jmp 8 | 尾形 / generator | 原/编尾形或返回物不同；非签名可解释部分归生成器 |
| 8 | 7 | `pal3/src/Misc/UISceneFrm.cpp` | `?ScreenToLocal@UISceneFrm@@QAEXPAM00@Z` / `0x004bb200` | fdiv dword ptr [0x5d41b4] → mov eax, dword ptr [esp + 8]<br>fdiv dword ptr [0x5d41b4] → mov eax, dword ptr [esp + 8]<br>fdiv dword ptr [0x5d41b4] → mov eax, dword ptr [esp + 8]<br>fdiv dword ptr [0x5d41b4] → mov eax, dword ptr [esp + 8] | 调用形 / annotation/signature | 原 fdiv [0x5d41b4] vs 编 mov eax,[esp+8]；栈参序/返回物化不同，核 sig_model |
| 9 | 7 | `pal3/src/UI/UIWnd.cpp` | `?SetRect@UIWnd@@QAEHPAX@Z` / `0x00445fa0` | je 0x445fd1 → je 0x38<br>call dword ptr [eax + 0x18] → push ecx<br>call dword ptr [eax + 0x18] → call dword ptr [eax + 0x18]<br>call dword ptr [eax + 0x18] → call dword ptr [eax + 0x18] | 偏移 / annotation/structs | 原/编位移不同；需查成员/数组布局 |
| 10 | 7 | `pal3/src/Scene/CameraCtrl.cpp` | `?SetViewport@CameraCtrl@@QAEXH@Z` / `0x0052ebe0` | lea edx, [esi + 4] → add esi, 4<br>lea edx, [esi + 4] → add esi, 4<br>mov ecx, dword ptr [esi] → mov ecx, dword ptr [0]<br>call dword ptr [0x56a2e0] → push esi | 全局/立即数 / annotation/globals | 原绝对全局/常量 vs 编重定位占位；无 globals 名，标 blocked |
| 11 | 7 | `pal3/src/UI/UICursor.cpp` | `?Update@UICursor@@QAEXXZ` / `0x00541cc0` | fld qword ptr [eax] → mov ecx, dword ptr [eax]<br>fld qword ptr [eax] → mov ecx, dword ptr [eax]<br>fstp qword ptr [0x1895070] → mov edx, dword ptr [eax + 4]<br>fstp qword ptr [0x1895070] → mov edx, dword ptr [eax + 4] | 全局/立即数 / annotation/globals | 原绝对全局/常量 vs 编重定位占位；无 globals 名，标 blocked |
| 12 | 7 | `pal3/src/Misc/gbBinkVideo.cpp` | `?WaitBinkFrame@gbBinkVideo@@QAEHXZ` / `0x0053c460` | jne 0x53c468 → je 0x11<br>jne 0x53c468 → je 0x11<br>ret → push eax<br>push eax → call 0xd | 调用形 / annotation/signature | 原 jne/ret vs 编 je/push/call；分支与尾调用形不同，核 sig_model/调用约定 |
| 13 | 8 | `pal3/src/Misc/PtrArray.cpp` | `??0PtrArray@@QAE@XZ` / `0x0044bd60` | mov dword ptr [eax], ecx → mov dword ptr [eax], 0<br>mov dword ptr [eax], ecx → mov dword ptr [eax], 0<br>mov dword ptr [eax + 8], ecx → mov dword ptr [0], ecx<br>mov dword ptr [eax + 8], ecx → mov dword ptr [0], ecx | 全局/立即数 / annotation/globals | 原绝对全局/常量 vs 编重定位占位；无 globals 名，标 blocked |
| 14 | 8 | `pal3/src/Combat/CCBLineupWindow.cpp` | `??1CCBLineupWindow@@UAE@XZ` / `0x0051b180` | push -1 → mov dword ptr [ecx], 0<br>push -1 → mov dword ptr [ecx], 0<br>push 0x567378 → jmp 0xb<br>mov eax, dword ptr fs:[0] → nop | 结构差异 / generator | 原 79B 完整 dtor，编 16B 短体（只比前16B）；生成器截断/空体 |
| 15 | 8 | `pal3/src/Combat/CCBParabolaWindow.cpp` | `??1CCBParabolaWindow@@UAE@XZ` / `0x0051c280` | push -1 → mov dword ptr [ecx], 0<br>push -1 → mov dword ptr [ecx], 0<br>push 0x567438 → jmp 0xb<br>mov eax, dword ptr fs:[0] → nop | 结构差异 / generator | 原 79B 完整 dtor，编 16B 短体；生成器截断/空体 |
| 16 | 8 | `pal3/src/Combat/CCBStageCam.cpp` | `??1CCBStageCam@@UAE@XZ` / `0x00504080` | push -1 → mov dword ptr [ecx], 0<br>push -1 → mov dword ptr [ecx], 0<br>push 0x566cf8 → jmp 0xb<br>mov eax, dword ptr fs:[0] → nop | 结构差异 / generator | 原 79B 完整 dtor，编 16B 短体；生成器截断/空体 |
| 17 | 8 | `pal3/src/Misc/EffTargetPool.cpp` | `??1EffTargetPool@@QAE@XZ` / `0x004c2040` | sub ecx, 0xc → ret<br>sub ecx, 0xc → nop<br>sub ecx, 0xc → nop<br>jmp 0x4c1640 → nop | 结构差异 / unfixable | 原 sub ecx,0xc; jmp 0x4c1640 是 adjustor thunk，编 ret/nop；C 源不产生此 thunk |
| 18 | 8 | `pal3/src/Misc/UIFrameWnd.cpp` | `??1UIFrameWnd@@UAE@XZ` / `0x00442d20` | push esi → mov dword ptr [ecx], 0<br>mov esi, ecx → mov dword ptr [ecx], 0<br>call 0x442d40 → jmp 0xb<br>test byte ptr [esp + 8], 1 → nop | 结构差异 / generator | 原 30B dtor，编 16B 短体；生成器截断/空体 |
| 19 | 8 | `pal3/src/Misc/UIGameFrm.cpp` | `??1UIGameFrm@@UAE@XZ` / `0x0044f050` | push -1 → mov dword ptr [ecx], 0<br>push -1 → mov dword ptr [ecx], 0<br>push 0x5608b4 → jmp 0xb<br>mov eax, dword ptr fs:[0] → nop | 结构差异 / generator | 原 217B dtor，编 16B 短体；生成器截断/空体 |
| 20 | 8 | `pal3/src/Misc/WeatherEffectNode.cpp` | `??1WeatherEffectNode@@UAE@XZ` / `0x00405310` | push esi → mov dword ptr [ecx], 0<br>mov esi, ecx → mov dword ptr [ecx], 0<br>call dword ptr [0x56a200] → jmp dword ptr [0]<br>call dword ptr [0x56a200] → jmp dword ptr [0] | 结构差异 / generator | 原 call [0x56a200] IAT、编 jmp [0]（重定位占位）；IAT thunk/尾调用不可由 C 源逐字节复现 |
| 21 | 8 | `pal3/src/Combat/CCBRoleState.cpp` | `?CalcComboDirect@CCBRoleState@@QAEHPBXI@Z` / `0x004f27e0` | mov edx, dword ptr [esp + 4] → push eax<br>mov edx, dword ptr [esp + 4] → call 0xa<br>call 0x4eef20 → movsx eax, al<br>call 0x4eef20 → movsx eax, al | 调用形 / annotation/signature | 原从 [esp+4] 取参、编 push/call；栈参/返回形不同，先核 sig_model.params 与 RET |
| 22 | 8 | `pal3/src/Script/PalScript.cpp` | `?ClearIntParams@PalScript@@QAEXXZ` / `0x00438910` | mov dword ptr [0xd8e478], 0 → xor eax, eax<br>mov dword ptr [0xd8e478], 0 → xor eax, eax<br>mov dword ptr [0xd8e478], 0 → mov dword ptr [0], eax<br>mov dword ptr [0xd8e478], 0 → mov dword ptr [0], eax | 全局/立即数 / annotation/globals | 原写 [0xd8e478] vs 编 [0]；0xd8e478 无 globals 注解，需补条目 |
| 23 | 8 | `pal3/src/Effect/CEffCylinder.cpp` | `?CreateTaskWrapper@CEffCylinder@@UAEXXZ` / `0x004c5800` | sub ecx, 0xc → push ecx<br>sub ecx, 0xc → mov eax, dword ptr [esp]<br>sub ecx, 0xc → mov eax, dword ptr [esp]<br>jmp 0x4c45a0 → mov eax, dword ptr [esp] | 结构差异 / unfixable | 原 sub ecx,0xc; jmp 0x4c45a0 是 adjustor thunk，编 push/ret；C 源不产生 |
| 24 | 8 | `pal3/src/Misc/UIPushButton.cpp` | `?DestroyChainToBase@UIPushButton@@QAEXXZ` / `0x0044be60` | push esi → push ecx<br>mov esi, ecx → call 6<br>call 0x4422e0 → pop ecx<br>call 0x4422e0 → ret | 尾形 / generator | 原/编尾形或返回物不同；非签名可解释部分归生成器 |
| 25 | 8 | `pal3/src/Misc/CCBUICtrl.cpp` | `?DestroyUIResources@CCBUICtrl@@QAEXXZ` / `0x0051b920` | mov ecx, dword ptr [esi + eax*4 + 0x60] → mov esi, dword ptr [esi + eax*4 + 0x60]<br>mov edx, dword ptr [ecx] → push esi<br>mov edx, dword ptr [ecx] → mov ecx, dword ptr [esi]<br>call dword ptr [edx + 4] → mov ecx, dword ptr [esi] | 偏移 / annotation/structs | 原/编位移不同；需查成员/数组布局 |
| 26 | 8 | `pal3/src/Role/Actor.cpp` | `?EnsureDirectory@Actor@@QAEHXZ` / `0x00538320` | jne 0x53833e → jne 0x22<br>ret → test eax, eax<br>mov eax, 1 → test eax, eax<br>mov eax, 1 → jne 0x22 | 尾形 / generator | 原/编尾形或返回物不同；非签名可解释部分归生成器 |
| 27 | 8 | `pal3/src/Role/Actor.cpp` | `?GetAnimDurationByIndex@Actor@@QAEIH@Z` / `0x0050acf0` | jle 0x50ad1e → jle 0x32<br>mov ecx, dword ptr [esi + 0x124] → mov eax, dword ptr [esi + 0x124]<br>push 0x17ab808 → mov ecx, dword ptr [eax + 0x10]<br>push 0x17ab808 → mov ecx, dword ptr [eax + 0x10] | 偏移 / annotation/structs | 原/编位移不同；需查成员/数组布局 |
| 28 | 8 | `pal3/src/Script/PalScriptMgr.cpp` | `?IfAnyScriptRunning@PalScriptMgr@@QAE_NH@Z` / `0x004322a0` | add ecx, 8 → push eax<br>add ecx, 8 → push edx<br>add ecx, 8 → add ecx, 8<br>push eax → add ecx, 8 | 偏移 / annotation/structs | 原/编位移不同；需查成员/数组布局 |
| 29 | 8 | `pal3/src/Script/PalScript.cpp` | `?Op_AddSkill@PalScript@@QAEXXZ` / `0x00437190` | push 1 → call 5<br>call 0x4be590 → push 1<br>call 0x4be590 → push 1<br>je 0x4371a9 → je 0x17 | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 30 | 8 | `pal3/src/Script/PalScript.cpp` | `?Op_GetFavorite@PalScript@@QAEXXZ` / `0x004371b0` | push 2 → call 5<br>call 0x4be590 → push 2<br>call 0x4be590 → push 2<br>je 0x4371c9 → je 0x17 | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 31 | 8 | `pal3/src/Script/PalScript.cpp` | `?Op_Note@PalScript@@QAEXXZ` / `0x004371d0` | push 3 → call 5<br>call 0x4be590 → push 3<br>call 0x4be590 → push 3<br>je 0x4371e9 → je 0x17 | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 32 | 8 | `pal3/src/Script/PalScript.cpp` | `?Op_PlaySound@PalScript@@QAEXXZ` / `0x004371f0` | push 4 → call 5<br>call 0x4be590 → push 4<br>call 0x4be590 → push 4<br>je 0x437209 → je 0x17 | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 33 | 8 | `pal3/src/Role/Actor.cpp` | `?PlayAction@Actor@@QAEHH@Z` / `0x00536fd0` | mov edx, dword ptr [ecx] → push ecx<br>mov edx, dword ptr [ecx] → mov edx, dword ptr [ecx]<br>call dword ptr [edx + 0x1c] → mov edx, dword ptr [ecx]<br>call dword ptr [edx + 0x1c] → call dword ptr [edx + 0x1c] | 偏移 / annotation/structs | 原/编位移不同；需查成员/数组布局 |
| 34 | 8 | `pal3/src/Combat/CCBRoleState.cpp` | `?ProcessState@CCBRoleState@@QAEHXZ` / `0x004ecb00` | mov ecx, esi → push esi<br>mov ecx, esi → call 0xe<br>call 0x4f7910 → push esi<br>mov ecx, esi → call 0x14 | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 35 | 8 | `pal3/src/Render/RenderTarget2.cpp` | `?Render@RenderTarget2@@QAEXXZ` / `0x004c3c70` | sub ecx, 0xc → push ecx<br>sub ecx, 0xc → mov eax, dword ptr [esp]<br>sub ecx, 0xc → mov eax, dword ptr [esp]<br>jmp 0x4c3570 → mov eax, dword ptr [esp] | 结构差异 / unfixable | 原 sub ecx,0xc; jmp 0x4c3570 是 adjustor thunk，编 push/ret；C 源不产生 |
| 36 | 8 | `pal3/src/Combat/CCBStageCam.cpp` | `?ResetViewport@CCBStageCam@@QAEPAVCCBStage@@XZ` / `0x00504dd0` | lea eax, [esi + 0x28] → lea eax, [esi + 0x2c]<br>mov ecx, esi → call 0x44<br>call 0x504e60 → mov eax, esi<br>call 0x504e60 → mov eax, esi | 偏移 / annotation/structs | 原 lea [esi+0x28] vs 编 [esi+0x2c]；成员偏移差 0x4，需查 CCBStageCam 0x28 前布局，不能直接改 |
| 37 | 8 | `pal3/src/Combat/CCBStageCam.cpp` | `?SetBlendWeight@CCBStageCam@@QAEJPAUHWND__@@@Z` / `0x004e9890` | xor esi, esi → xor edi, edi<br>mov edi, 0xec9e70 → mov esi, 0<br>push esi → push edi<br>mov dword ptr [esp + 0x20], esi → mov dword ptr [esp + 0x20], edi | 调用形 / generator | 原/编栈参访问/物化不同；先核签名，剩余归生成器 |
| 38 | 8 | `pal3/src/Combat/CCBAI.cpp` | `?Update@CCBAI@@QAEHXZ` / `0x004d7100` | push esi → push ecx<br>mov esi, ecx → push esi<br>mov esi, ecx → mov esi, ecx<br>call 0x4d94f0 → mov esi, ecx | 结构差异 / generator | 原/编控制流或体形不同；生成器/源形不可直接映射 |
| 39 | 8 | `pal3/src/Misc/EffMultiPassNode.cpp` | `?_adjustor_c@EffMultiPassNode@@UAEXPAX@Z` / `0x004c2030` | sub ecx, 0xc → mov eax, dword ptr [esp + 4]<br>sub ecx, 0xc → mov eax, dword ptr [esp + 4]<br>sub ecx, 0xc → mov eax, dword ptr [esp + 4]<br>jmp 0x4c29a0 → mov eax, dword ptr [esp + 4] | 结构差异 / unfixable | 原 sub ecx,0xc; jmp 0x4c29a0 是 adjustor thunk，编 push/ret；C 源不产生 |
| 40 | 9 | `pal3/src/Misc/OpenBaseFile.cpp` | `??0OpenBaseFile@@QAE@XZ` / `0x00401f50` | mov edx, dword ptr [ecx] → mov dword ptr [eax], ecx<br>mov edx, dword ptr [ecx] → mov dword ptr [eax], ecx<br>mov dword ptr [eax], edx → mov dword ptr [0], 0<br>mov dword ptr [eax], edx → mov dword ptr [0], 0 | 结构差异 / generator | 原 mov edx,[ecx]/mov [eax],edx vs 编 mov [eax],ecx/0；vptr/重定位/寄存器布局差 |

## 2. 修层计数

| 类 | 条数 | 修层 |
|---|---:|---|
| 结构差异 | 21 | generator |
| 全局/立即数 | 5 | annotation/globals |
| 尾形 | 4 | generator |
| 调用形 | 4 | annotation/signature |
| 偏移 | 6 | annotation/structs |
| 寄存器序 | 0 | — |
| 比较符 | 0 | — |
| 其它 | 0 | — |
| **合计** | **40** | annotation 14 / generator 22 / unfixable 4 |

## 3. 易错判据自检

1. **SIB base/index 交换**：40 条逐条比对有效地址，**0 例**把地址相同的 `[a+b]`/`[b+a]` 当偏移差；本批没有 #725 的 `0x169` 型 SIB 误判。
2. **ret N 与 sig_model.params**：含 `ret` 差异的 8 行逐条核 RET；未把 `ret N` 差异直接写成参数增减；`ret` 行见下。
   - #6 `?Reset@CCBMagicWindow@@QAEXHH@Z`：`or eax, 0xffffffff` → `ret 8`
   - #6 `?Reset@CCBMagicWindow@@QAEXHH@Z`：`or eax, 0xffffffff` → `ret 8`
   - #6 `?Reset@CCBMagicWindow@@QAEXHH@Z`：`pop ebx` → `ret 8`
   - #7 `?ScanTurnSlots@CCBStage@@QAEDXZ`：`ret` → `jmp 8`
   - #12 `?WaitBinkFrame@gbBinkVideo@@QAEHXZ`：`ret` → `push eax`
   - #17 `??1EffTargetPool@@QAE@XZ`：`sub ecx, 0xc` → `ret`
   - #24 `?DestroyChainToBase@UIPushButton@@QAEXXZ`：`call 0x4422e0` → `ret`
   - #26 `?EnsureDirectory@Actor@@QAEHXZ`：`ret` → `test eax, eax`
3. **IAT thunk**：纯 `jmp dword ptr [IAT]` 原体 **0 条**；本批未把 IAT 体标成 annotation。`??1WeatherEffectNode` 的原体是 `call [0x56a200]`，编侧 `jmp [0]` 是 COFF 重定位占位，不是 IAT thunk，归 generator。

4. **COFF 重定位占位**：编侧指令中的 `jmp N`、`[0]` 是 OBJ 未应用重定位的占位（如 #1/#4/#5 的 `jmp 5`、#20 的 `jmp [0]`），不是真实目的地址；本表用它证明字节差位置，不据此推断 IAT/函数体。

## 4. 四批 annotation 合并表（ready/blocked）

| # | 类 | symbol / VA | json / 字段 | 现值 | 建议 | 证据 | 状态 |
|---:|---|---|---|---|---|---|---|
| 1 | Array | `?Copy@Array@@SAPAXPAX@Z` / `0x00411240` | `data/annotations/structs/Array.json` `sig_model.params` | 1 个参数（dst） | 补第2个 void* 参数（让编译器读 [esp+8]） | #728/#725 双侧 RET/栈读；原 cdecl int(void*,void*) | ready |
| 2 | RoleSystem | `?GetActionByIndex@RoleSystem@@QAEHH@Z` / `0x00414e30` | `data/annotations/structs/RoleSystem.json` `sig_model.params` | 1 个参数（nParam） | 补第2个 int 参数（ret 8） | #728；原 ret 8，编译 ret 4 | ready |
| 3 | UIGameFrm | `?GetMode@UIGameFrm@@QAEHXZ` / `0x0044ff60` | `data/annotations/structs/UIGameFrm.json` `known_members 布局` | 0x38cc 前置成员未定位 | 先查 0x38cc 前 0x40 位移来源，不直接改 0x38cc/0x390c | #728；0x390c 落在 m_aItemData 6×2272 内 | blocked_layout |
| 4 | CCBRoleState | `?GetRoleLevel@CCBRoleState@@QAEHH@Z` / `0x004f39a0` | `data/annotations/structs/CCBRoleState.json` `sig_model.params` | 1 个参数（roleIdx） | 补第2个 int 参数（ret 8） | #728；原 ret 8 | ready |
| 5 | PalScript | `?GetScriptBufferAddr@PalScript@@QAEHXZ` / `0x00523e70` | `data/annotations/structs/PalScript.json` `known_members 布局` | 0x6cc 前置成员未定位；0x706 键不存在 | 先查 0x6cc 前 0x40，不写 0x706 | #728；两侧差 0x40 | blocked_layout |
| 6 | PalScript | `?SaveLoadState@PalScript@@QAEHXZ` / `0x00431c00` | `data/annotations/structs/PalScript.json` `known_members["0x204"/"0x208"]` | 两键缺失 | 先查 0x204/0x208 前 0x40 的成员布局，再决定建键 | #730；原/编差 0x40：0x204→0x244、0x208→0x248 | blocked_layout |
| 7 | RoleStatePanel | `?SetEquipSlotData@RoleStatePanel@@QAEHXZ` / `0x004a4fc0` | `data/annotations/structs/RoleStatePanel.json` `known_members["0x4b2c"]` | 0x4b2c 键缺失 | 先查 0x4b2c→0x4df9 差 0x2CD 的前置布局，不直接改 | #730；原/编差 0x2CD | blocked_layout |
| 8 | CCBRoleState | `?GetRole@CCBRoleState@@QAEPAXH@Z` / `0x004f2c30` | `data/annotations/structs/CCBRoleState.json` `sig_model.params` | 1 个参数（index） | 补第2个 int 参数（ret 8） | #730；原 ret 8 | ready |
| 9 | PalScript | `?StopSound3D@PalScript@@QAEXXZ` / `0x0042c700` | `data/annotations/structs/PalScript.json` `known_members["0xf4"/"0x36c"]` | 0x36c 键缺失 | 先查 0xf4→0x134 与 0x36c→0x3aa 的前置布局 | #730；0x40/0x3E 两段差 | blocked_layout |
| 10 | Actor | `?StoreParam@Actor@@QAEHHH@Z` / `0x00537510` | `data/annotations/structs/Actor.json` `sig_model.params` | 2 个参数（nVal,nVal2） | 补第3个 int 参数（ret 0xc） | #730；原 ret 0xc | ready |
| 11 | CCBRoleState | `?CheckRoleStatus@CCBRoleState@@QAEHH@Z` / `0x004fa540` | `data/annotations/structs/CCBRoleState.json` `sig_model.params` | 1 个参数（roleIdx） | 补3个 int 参数（ret 0x10=4参） | #732；原 RET c2 10 00 | ready |
| 12 | CCBSystem | `?GetCmdData@CCBSystem@@QAEPADH@Z` / `0x004db750` | `data/annotations/structs/CCBSystem.json` `sig_model.params` | 1 个参数（idx） | 补3个 int 参数（ret 0x10=4参） | #732；原 RET c2 10 00 | ready |
| 13 | CCBStageCam | `?LerpToTarget@CCBStageCam@@QAEDXZ` / `0x004e7b50` | `data/annotations/structs/CCBStageCam.json` `m_Task[13].fp[1]/fp[2]` | 0x1f74 键不存在 | 用真实成员路径；编译整体 +8 | #732；无 0x1f74 键 | blocked_layout |
| 14 | Actor | `?SetDefaultFOV2@Actor@@QAEHXZ` / `0x00536a50` | `data/annotations/structs/Actor.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 1；原 mov eax,[0x5709f0] vs 编 mov eax,0x41400000；0x5709f0 无 globals 注解，需补 const float(12.0) 并让源码按符号引用；当前无名字，标 blocked | blocked_globals |
| 15 | Actor | `?SetDefaultFOV@Actor@@QAEHXZ` / `0x00536230` | `data/annotations/structs/Actor.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 2；原 [0x5708e4] vs 编立即数 0x41400000；同 #1，缺 globals 条目 | blocked_globals |
| 16 | UIListBox | `?SetItemData@UIListBox@@QAEHH@Z` / `0x0043f690` | `data/annotations/structs/UIListBox.json` `known_members` | 成员偏移/布局未定位 | 先查前置成员布局，不直接改目标偏移 | #740 batch4 row 3；原 [ecx+0x4a4] vs 编 [0]；UIListBox 成员偏移未渲染，需先查 0x4a4 之前父对象布局 | blocked_layout |
| 17 | CCBLineupWindow | `?Update_51d590@CCBLineupWindow@@QAEHXZ` / `0x0051d590` | `data/annotations/structs/CCBLineupWindow.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 4；原 [0x5705a8] vs 编 0x41400000；缺 globals 注解 | blocked_globals |
| 18 | Parent_Data | `?_CheckStr@Parent_Data@@QAEHXZ` / `0x0053fe90` | `data/annotations/structs/Parent_Data.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 5；原 [0x570a68] vs 编 0x41400000；缺 globals 注解 | blocked_globals |
| 19 | PalScriptBlendTimer | `?AccumulateTime@PalScriptBlendTimer@@UAEHHH@Z` / `0x00434d40` | `data/annotations/structs/PalScriptBlendTimer.json` `sig_model.params` | 参数/RET 未复核 | 按 RET/栈参核 params 后补 | #740 batch4 row 6；原 fstp [ecx+0xc] vs 编 mov eax,[esp+4]；栈参/返回形不同，先核 AccumulateTime 的 sig_model 参数个数 | blocked_sig |
| 20 | CCBStageShadow | `?Render@CCBStageShadow@@QAEXXZ` / `0x005122f0` | `data/annotations/structs/CCBStageShadow.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 20；原 [0x57004c]→[0x17aca7c] vs 编 [0]←0x41400000；缺 globals 注解 | blocked_globals |
| 21 | CEffectSystem | `?ResetEffectPool@CEffectSystem@@UAEHXZ` / `0x004c5d80` | `data/annotations/structs/CEffectSystem.json` `known_members` | 成员偏移/布局未定位 | 先查前置成员布局，不直接改目标偏移 | #740 batch4 row 23；原元素 +0x1c/0xc/0x18 vs 编 +0x20/0x10/0x1c；CEffectSystem 元素布局差 4B | blocked_layout |
| 22 | UITabCtrl | `?SetItemParam@UITabCtrl@@QAEHH@Z` / `0x0046d0a0` | `data/annotations/structs/UITabCtrl.json` `sig_model.params` | 参数/RET 未复核 | 按 RET/栈参核 params 后补 | #740 batch4 row 26；原 `[esp+8]`/ret8 vs 编 `[esp+4]`/ret4；少1参，查 SetItemParam 的 sig_model | blocked_sig |
| 23 | CCBUICtrl | `?ShowEffect@CCBUICtrl@@QAEHHHH@Z` / `0x00441380` | `data/annotations/structs/CCBUICtrl.json` `sig_model.params` | 参数/RET 未复核 | 按 RET/栈参核 params 后补 | #740 batch4 row 27；原 [esp+0x18/0x1c] 顺序 vs 编交换；实参顺序/sig_model 需核 | blocked_sig |
| 24 | CCBAI | `?CastCureSpecStateSkill@CCBAI@@QAE_NXZ` / `0x004db280` | `data/annotations/structs/CCBAI.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 29；原 [0x56fbb0]→[0x17a8e6c] vs 编 [0]←0x41400000；缺 globals 注解 | blocked_globals |
| 25 | Object3D | `?CheckMousePressed@Object3D@@QAE_NXZ` / `0x0047dc70` | `data/annotations/structs/Object3D.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 30；原 [0x56b880]→[0xde4c94] vs 编 [0]←0x41400000；缺 globals 注解 | blocked_globals |
| 26 | CUtil | `?Create@CUtil@@QAE_NXZ` / `0x00523100` | `data/annotations/structs/CUtil.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 31；原 [0x5705f0]→[0x17adb04] vs 编 [0]←0x41400000；缺 globals 注解 | blocked_globals |
| 27 | PAL_GDB | `?DlgProcCamera@PAL_GDB@@QAEHPAUHWND__@@IIJ@Z` / `0x004e5ff0` | `data/annotations/structs/PAL_GDB.json` `sig_model.params` | 参数/RET 未复核 | 按 RET/栈参核 params 后补 | #740 batch4 row 32；原 [esp+0x10/0xc/8] vs 编 [0]/call/ret；栈参序/返回形差，需核 sig_model | blocked_sig |
| 28 | Actor | `?GetInnerAnimDuration@Actor@@QAEIH@Z` / `0x0041b9f0` | `data/annotations/structs/Actor.json` `known_members` | 成员偏移/布局未定位 | 先查前置成员布局，不直接改目标偏移 | #740 batch4 row 34；原 `add ecx,0x2a8` vs 编 `[ecx+0x2b8]`；成员偏移差 0x10，查 Actor 前置布局 | blocked_layout |
| 29 | CCBSystem | `?HandleMagicCommand@CCBSystem@@QAEDH@Z` / `0x004f70a0` | `data/annotations/structs/CCBSystem.json` `sig_model.params` | 参数/RET 未复核 | 按 RET/栈参核 params 后补 | #740 batch4 row 35；原 jbe（无符号）vs 编 je；比较符/类型 signedness | blocked_sig |
| 30 | Actor | `?IsAlwaysVisible@Actor@@QAEXH@Z` / `0x004b73e0` | `data/annotations/structs/Actor.json` `sig_model.params` | 参数/RET 未复核 | 按 RET/栈参核 params 后补 | #740 batch4 row 37；原 mov eax,1 后返 vs 编 ret4；返回类型/ABI 差，查 sig_model | blocked_sig |
| 31 | CCBStageScene | `?IsFiveLineupUnderMouse@CCBStageScene@@QAE_NXZ` / `0x00511c10` | `data/annotations/structs/CCBStageScene.json` `globals.json` | 无 globals 条目/名称未定 | 补 globals 条目后再重编 | #740 batch4 row 38；原 [0x570028]→[0x17ac56c] vs 编 [0x66c]←0x41400000；缺 globals/成员归属 | blocked_globals |
| 32 | gbBinkVideo | `?Method@gbBinkVideo@@QAEPAV1@PAK@Z` / `0x0053f4c0` | `data/annotations/structs/gbBinkVideo.json` `sig_model.params` | 参数/RET 未复核 | 按 RET/栈参核 params 后补 | #740 batch4 row 40；原写 [eax] 全局 0x570a58 后返 vs 编直接 ret4；返回/体差，查 sig_model | blocked_sig |

## 5. 下一批工单建议

- 先落 7 条 ready（sig_model.params），每条按 `RET`/栈参重跑 40 行中对应函数。
- 9 条 blocked_layout 先查前置成员布局，不直接改目标偏移；9 条 blocked_globals 先建 `globals.json` 条目；7 条 blocked_sig 先用 `ret N`/`rdtsc` 栈差异复核。
- 本批不放宽人口；本批前剩余 2552，选后剩 2512；下一批从中按 `(n_diff,symbol)` 继续，不与四批重叠。
