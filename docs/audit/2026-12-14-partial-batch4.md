# #740 L1 工单第三批 + 三批 annotation 可落地清单

- 只读。人口 `data/status/s4_diff_detail.json` mtime **2026-12-14T10:18:23**，**2,712** 条（`s4_baseline.partial=2,719`，7 条未进 detail）。
- 与 #728/#730/#732 前 120 条按 `(symbol,va)` 去重，重叠 **0**；剩余按 `(n_diff,symbol)` 升序取 **n_diff=5 余 5 + n_diff=6 全 23 + n_diff=7 前 12 = 40**。
- capstone 原/编指令取 `original/PAL3.exe` 与 `/tmp/pal3_probe` 的 COFF 符号；每行最多列 4 处差异。

## 0. 结论

40 条：全局/立即数 9、偏移 3、调用形 6、结构差异 8、尾形 2、寄存器序 11、比较符 1；修层 **annotation 19（globals9/structs3/signature7）/ generator 21**。

三批 annotation 合并 **13 条**：**ready 7**（sig_model.params 补参）、**blocked_layout 6**（成员布局差 0x40/0x2CD 等，需先查前置成员，不能直接改目标偏移）。

## 1. 40 条逐条

| # | n | group(按类) | symbol / VA | 原指令 → 编译指令 | 类/修层 | 处置 |
|---:|---:|---|---|---|---|---|
| 1 | 5 | pal3/src/Role/Actor.cpp | `?SetDefaultFOV2@Actor@@QAEHXZ` / `0x00536a50` | `mov eax, dword ptr [0x5709f0]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5709f0]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5709f0]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5709f0]` → `mov eax, 0x41400000` | 全局/立即数 / annotation/globals | 原 mov eax,[0x5709f0] vs 编 mov eax,0x41400000；0x5709f0 无 globals 注解，需补 const float(12.0) 并让源码按符号引用；当前无名字，标 blocked |
| 2 | 5 | pal3/src/Role/Actor.cpp | `?SetDefaultFOV@Actor@@QAEHXZ` / `0x00536230` | `mov eax, dword ptr [0x5708e4]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5708e4]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5708e4]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5708e4]` → `mov eax, 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x5708e4] vs 编立即数 0x41400000；同 #1，缺 globals 条目 |
| 3 | 5 | pal3/src/UI/UIListBox.cpp | `?SetItemData@UIListBox@@QAEHH@Z` / `0x0043f690` | `mov dword ptr [ecx + 0x4a4], eax` → `mov dword ptr [0], eax`<br>`mov dword ptr [ecx + 0x4a4], eax` → `ret 4`<br>`ret 4` → `ret 4`<br>`ret 4` → `ret 4` | 偏移 / annotation/structs | 原 [ecx+0x4a4] vs 编 [0]；UIListBox 成员偏移未渲染，需先查 0x4a4 之前父对象布局 |
| 4 | 5 | pal3/src/Combat/CCBLineupWindow.cpp | `?Update_51d590@CCBLineupWindow@@QAEHXZ` / `0x0051d590` | `mov eax, dword ptr [0x5705a8]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5705a8]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5705a8]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x5705a8]` → `mov eax, 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x5705a8] vs 编 0x41400000；缺 globals 注解 |
| 5 | 5 | pal3/src/Misc/Parent_Data.cpp | `?_CheckStr@Parent_Data@@QAEHXZ` / `0x0053fe90` | `mov eax, dword ptr [0x570a68]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x570a68]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x570a68]` → `mov eax, 0x41400000`<br>`mov eax, dword ptr [0x570a68]` → `mov eax, 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x570a68] vs 编 0x41400000；缺 globals 注解 |
| 6 | 6 | pal3/src/Misc/PalScriptBlendTimer.cpp | `?AccumulateTime@PalScriptBlendTimer@@UAEHHH@Z` / `0x00434d40` | `fstp dword ptr [ecx + 0xc]` → `mov eax, dword ptr [esp + 4]`<br>`fstp dword ptr [ecx + 0xc]` → `mov eax, dword ptr [esp + 4]`<br>`fstp dword ptr [ecx + 0xc]` → `mov eax, dword ptr [esp + 4]`<br>`ret 4` → `mov eax, dword ptr [esp + 4]` | 调用形 / annotation/signature | 原 fstp [ecx+0xc] vs 编 mov eax,[esp+4]；栈参/返回形不同，先核 AccumulateTime 的 sig_model 参数个数 |
| 7 | 6 | pal3/src/Script/PalScript.cpp | `?AddWaitObj@PalScript@@QAEXXZ` / `0x00431f00` | `call 0x431f10` → `shr ecx, 0x18`<br>`call 0x431f10` → `shr ecx, 0x18`<br>`call 0x431f10` → `shr ecx, 0x18`<br>`call 0x431f10` → `xor eax, eax` | 结构差异 / generator | 原 call 0x431f10 vs 编 shr ecx,0x18；体被换/内联，归类生成器 |
| 8 | 6 | pal3/src/Effect/CEffModel.cpp | `?AllocEffect@CEffModel@@UAEPAXXZ` / `0x004cfd00` | `test eax, eax` → `ret`<br>`test eax, eax` → `nop`<br>`je 0x4cfd15` → `nop`<br>`je 0x4cfd15` → `nop` | 尾形 / generator | 原 test/je 保留 24B，编 16B 提前 ret；生成器提前返回/空体 |
| 9 | 6 | pal3/src/Effect/CEffSParticle.cpp | `?AllocEffect@CEffSParticle@@UAEPAXXZ` / `0x004d4ee0` | `je 0x4d4ef5` → `je 0x18`<br>`mov ecx, eax` → `push eax`<br>`mov ecx, eax` → `call 0x14`<br>`jmp 0x4d4ea0` → `add esp, 4` | 结构差异 / generator | 原 24B 的控制流/调用 vs 编短体，生成器体差异 |
| 10 | 6 | pal3/src/Misc/UISceneMap.cpp | `?CheckCompassDir@UISceneMap@@QAEXXZ` / `0x00527cd0` | `sub esp, 0x48` → `test eax, eax`<br>`sub esp, 0x48` → `test eax, eax`<br>`sub esp, 0x48` → `je 0xf`<br>`test eax, eax` → `je 0xf` | 结构差异 / generator | 原 105B，编 16B（仅 test/je）；生成器丢体 |
| 11 | 6 | pal3/src/Misc/CScreenModeNode.cpp | `?EnableShadow@CScreenModeNode@@UAEXH@Z` / `0x005420d8` | `jmp dword ptr [0x56a26c]` → `mov eax, dword ptr [esp + 4]`<br>`jmp dword ptr [0x56a26c]` → `mov eax, dword ptr [esp + 4]`<br>`jmp dword ptr [0x56a26c]` → `mov eax, dword ptr [esp + 4]`<br>`jmp dword ptr [0x56a26c]` → `mov eax, dword ptr [esp + 4]` | 结构差异 / generator | 原 jmp IAT thunk，编 prologue；IAT thunk 体不可由 C 源匹配 |
| 12 | 6 | pal3/src/GameBase/PAL3.cpp | `?EndHideFight@PAL3@@QAEXXZ` / `0x00407300` | `mov edx, dword ptr [eax]` → `mov ecx, dword ptr [eax]`<br>`mov ecx, eax` → `push eax`<br>`mov ecx, eax` → `call dword ptr [ecx]`<br>`call dword ptr [edx]` → `call dword ptr [ecx]` | 寄存器序 / generator | 原 edx/ecx 选择 vs 编 ecx/eax；纯寄存器分配差 |
| 13 | 6 | pal3/src/Combat/CCBStage.cpp | `?ForceDelTaskByPFN@CCBStage@@QAE_NXZ` / `0x0050a6f0` | `mov eax, dword ptr [ecx + 0x188]` → `mov edx, dword ptr [ecx + 0x188]`<br>`test eax, eax` → `xor eax, eax`<br>`sete al` → `test edx, edx`<br>`sete al` → `test edx, edx` | 寄存器序 / generator | 原 eax/test/sete vs 编 edx/xor/test；布尔归约寄存器序 |
| 14 | 6 | pal3/src/Misc/CScreenModeNode.cpp | `?GetAABBox@CScreenModeNode@@UAEHID@Z` / `0x005420de` | `jmp dword ptr [0x56a270]` → `mov eax, dword ptr [esp + 4]`<br>`jmp dword ptr [0x56a270]` → `mov eax, dword ptr [esp + 4]`<br>`jmp dword ptr [0x56a270]` → `mov eax, dword ptr [esp + 4]`<br>`jmp dword ptr [0x56a270]` → `mov eax, dword ptr [esp + 4]` | 结构差异 / generator | 原 jmp IAT thunk，编 prologue；IAT thunk |
| 15 | 6 | pal3/src/Combat/CCBUI.cpp | `?GetMainStateFlag@CCBUI@@QAE_NXZ` / `0x00518b20` | `mov al, byte ptr [eax + 0xb0]` → `xor ecx, ecx`<br>`mov al, byte ptr [eax + 0xb0]` → `xor ecx, ecx`<br>`mov al, byte ptr [eax + 0xb0]` → `mov dl, byte ptr [eax + 0xb0]`<br>`mov al, byte ptr [eax + 0xb0]` → `mov dl, byte ptr [eax + 0xb0]` | 寄存器序 / generator | 原 al vs 编 dl/xor ecx；布尔返回寄存器序 |
| 16 | 6 | pal3/src/Misc/gbBinkVideo.cpp | `?GetWidth@gbBinkVideo@@QAEHXZ` / `0x0053c710` | `jne 0x53c718` → `je 0xa`<br>`jne 0x53c718` → `je 0xa`<br>`ret` → `mov eax, dword ptr [eax]`<br>`mov eax, dword ptr [eax]` → `mov eax, dword ptr [eax]` | 寄存器序 / generator | 原 jne/ret 位置 vs 编 je/短跳；分支布局/寄存器序 |
| 17 | 6 | pal3/src/Effect/ScreenEffectMgr.cpp | `?IsFadeWhiteHolding@ScreenEffectMgr@@QAE_NXZ` / `0x004be5e0` | `mov eax, dword ptr [ecx + 0x94]` → `mov edx, dword ptr [ecx + 0x94]`<br>`test eax, eax` → `xor eax, eax`<br>`setne al` → `test edx, edx`<br>`setne al` → `test edx, edx` | 寄存器序 / generator | 原 eax/test/setne vs 编 edx/xor/test；布尔归约寄存器序 |
| 18 | 6 | pal3/src/Combat/CCBStage.cpp | `?LoadAction@CCBStage@@QAE_NUgbRay@@@Z` / `0x0050a500` | `cmp eax, 1` → `dec eax`<br>`cmp eax, 1` → `neg eax`<br>`cmp eax, 1` → `neg eax`<br>`sete al` → `sbb eax, eax` | 寄存器序 / generator | 原 cmp/sete vs 编 dec/neg/sbb；布尔归约序列 |
| 19 | 6 | pal3/src/Combat/CCBStage.cpp | `?Procced@CCBStage@@QAEXH@Z` / `0x004fc8b0` | `mov al, 1` → `pop ebx`<br>`mov al, 1` → `ret 4`<br>`pop ebx` → `ret 4`<br>`ret 4` → `ret 4` | 尾形 / generator | 原 mov al,1/pop/ret vs 编 pop/ret；尾返回/寄存器序 |
| 20 | 6 | pal3/src/Combat/CCBStageShadow.cpp | `?Render@CCBStageShadow@@QAEXXZ` / `0x005122f0` | `mov eax, dword ptr [0x57004c]` → `mov dword ptr [0], 0x41400000`<br>`mov eax, dword ptr [0x57004c]` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0x17aca7c], eax` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0x17aca7c], eax` → `mov dword ptr [0], 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x57004c]→[0x17aca7c] vs 编 [0]←0x41400000；缺 globals 注解 |
| 21 | 6 | pal3/src/GameBase/PAL3.cpp | `?Render_47c260@PAL3@@QAEXXZ` / `0x0047c260` | `sub esp, 0x48` → `test eax, eax`<br>`sub esp, 0x48` → `test eax, eax`<br>`sub esp, 0x48` → `je 0xf`<br>`test eax, eax` → `je 0xf` | 结构差异 / generator | 原 105B，编 16B；生成器丢体 |
| 22 | 6 | pal3/src/Misc/UISceneMap.cpp | `?Render_529c80@UISceneMap@@QAEXXZ` / `0x00529c80` | `sub esp, 0x48` → `test eax, eax`<br>`sub esp, 0x48` → `test eax, eax`<br>`sub esp, 0x48` → `je 0xf`<br>`test eax, eax` → `je 0xf` | 结构差异 / generator | 原 103B，编 16B；生成器丢体 |
| 23 | 6 | pal3/src/Effect/CEffectSystem.cpp | `?ResetEffectPool@CEffectSystem@@UAEHXZ` / `0x004c5d80` | `lea edi, [edx + 0x1c]` → `lea edi, [edx + 0x20]`<br>`mov byte ptr [edx + 0xc], al` → `mov byte ptr [edx + 0x10], al`<br>`mov byte ptr [edx + 0xd], al` → `mov byte ptr [edx + 0x11], al`<br>`mov dword ptr [edx + 0x18], eax` → `mov dword ptr [edx + 0x1c], eax` | 偏移 / annotation/structs | 原元素 +0x1c/0xc/0x18 vs 编 +0x20/0x10/0x1c；CEffectSystem 元素布局差 4B |
| 24 | 6 | pal3/src/Role/RoleSystem.cpp | `?ResetState@RoleSystem@@QAEHHIH@Z` / `0x004209e0` | `mov dword ptr [ecx + 0x10], 0` → `push ecx`<br>`mov dword ptr [ecx + 0x10], 0` → `mov dword ptr [ecx + 0x10], 0`<br>`mov dword ptr [ecx + 0x10], 0` → `mov dword ptr [ecx + 0x10], 0`<br>`mov dword ptr [ecx + 0x10], 0` → `mov dword ptr [ecx + 0x10], 0` | 结构差异 / generator | 原直接 `[ecx+0x10]=0` vs 编 `push ecx` 后再写；prologue/体差异 |
| 25 | 6 | pal3/src/Misc/gbBinkVideo.cpp | `?Restore@gbBinkVideo@@QAEXXZ` / `0x0053def0` | `mov edi, ecx` → `mov esi, ecx`<br>`mov esi, dword ptr [edi + 0x328]` → `mov edi, dword ptr [esi + 0x328]`<br>`test esi, esi` → `test edi, edi`<br>`mov ecx, esi` → `mov ecx, edi` | 寄存器序 / generator | 原 edi/esi 选择 vs 编 esi/edi；纯寄存器分配 |
| 26 | 6 | pal3/src/Misc/UITabCtrl.cpp | `?SetItemParam@UITabCtrl@@QAEHH@Z` / `0x0046d0a0` | `mov edx, dword ptr [esp + 8]` → `mov edx, dword ptr [esp + 4]`<br>`ret 8` → `ret 4`<br>`mov ecx, dword ptr [esp + 8]` → `mov ecx, dword ptr [esp + 4]`<br>`mov dword ptr [eax + 0x44], ecx` → `mov dword ptr [0x44], ecx` | 调用形 / annotation/signature | 原 `[esp+8]`/ret8 vs 编 `[esp+4]`/ret4；少1参，查 SetItemParam 的 sig_model |
| 27 | 6 | pal3/src/Misc/CCBUICtrl.cpp | `?ShowEffect@CCBUICtrl@@QAEHHHH@Z` / `0x00441380` | `mov edx, dword ptr [esp + 0x18]` → `mov edx, dword ptr [esp + 0x1c]`<br>`mov eax, dword ptr [esp + 0x1c]` → `mov eax, dword ptr [esp + 0x18]`<br>`mov dword ptr [esp + 8], eax` → `mov dword ptr [esp], eax`<br>`mov dword ptr [esp], edx` → `mov dword ptr [esp + 8], edx` | 调用形 / annotation/signature | 原 [esp+0x18/0x1c] 顺序 vs 编交换；实参顺序/sig_model 需核 |
| 28 | 6 | pal3/src/GameBase/PAL3.cpp | `?StartHideFight@PAL3@@QAEXXZ` / `0x004072d0` | `mov edx, dword ptr [eax]` → `mov ecx, dword ptr [eax]`<br>`mov ecx, eax` → `push eax`<br>`mov ecx, eax` → `call dword ptr [ecx]`<br>`call dword ptr [edx]` → `call dword ptr [ecx]` | 寄存器序 / generator | 原 edx/ecx vs 编 ecx/eax；纯寄存器分配 |
| 29 | 7 | pal3/src/Combat/CCBAI.cpp | `?CastCureSpecStateSkill@CCBAI@@QAE_NXZ` / `0x004db280` | `mov eax, dword ptr [0x56fbb0]` → `mov dword ptr [0], 0x41400000`<br>`mov eax, dword ptr [0x56fbb0]` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0x17a8e6c], eax` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0x17a8e6c], eax` → `mov dword ptr [0], 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x56fbb0]→[0x17a8e6c] vs 编 [0]←0x41400000；缺 globals 注解 |
| 30 | 7 | pal3/src/Role/Object3D.cpp | `?CheckMousePressed@Object3D@@QAE_NXZ` / `0x0047dc70` | `mov eax, dword ptr [0x56b880]` → `mov dword ptr [0], 0x41400000`<br>`mov eax, dword ptr [0x56b880]` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0xde4c94], eax` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0xde4c94], eax` → `mov dword ptr [0], 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x56b880]→[0xde4c94] vs 编 [0]←0x41400000；缺 globals 注解 |
| 31 | 7 | pal3/src/Combat/CUtil.cpp | `?Create@CUtil@@QAE_NXZ` / `0x00523100` | `mov eax, dword ptr [0x5705f0]` → `mov dword ptr [0], 0x41400000`<br>`mov eax, dword ptr [0x5705f0]` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0x17adb04], eax` → `mov dword ptr [0], 0x41400000`<br>`mov dword ptr [0x17adb04], eax` → `mov dword ptr [0], 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x5705f0]→[0x17adb04] vs 编 [0]←0x41400000；缺 globals 注解 |
| 32 | 7 | pal3/src/Data/PAL_GDB.cpp | `?DlgProcCamera@PAL_GDB@@QAEHPAUHWND__@@IIJ@Z` / `0x004e5ff0` | `mov eax, dword ptr [esp + 0x10]` → `mov ecx, dword ptr [0]`<br>`mov ecx, dword ptr [esp + 0xc]` → `call 0xb`<br>`mov edx, dword ptr [esp + 8]` → `ret 0x10`<br>`push eax` → `ret 0x10` | 调用形 / annotation/signature | 原 [esp+0x10/0xc/8] vs 编 [0]/call/ret；栈参序/返回形差，需核 sig_model |
| 33 | 7 | pal3/src/Misc/gbBinkVideo.cpp | `?GetHeight@gbBinkVideo@@QAEHXZ` / `0x0053c720` | `jne 0x53c728` → `je 0xb`<br>`jne 0x53c728` → `je 0xb`<br>`ret` → `mov eax, dword ptr [eax + 4]`<br>`mov eax, dword ptr [eax + 4]` → `mov eax, dword ptr [eax + 4]` | 寄存器序 / generator | 原 jne/ret 位置 vs 编 je/短跳；分支布局 |
| 34 | 7 | pal3/src/Role/Actor.cpp | `?GetInnerAnimDuration@Actor@@QAEIH@Z` / `0x0041b9f0` | `add ecx, 0x2a8` → `mov ecx, dword ptr [ecx + 0x2b8]`<br>`add ecx, 0x2a8` → `mov ecx, dword ptr [ecx + 0x2b8]`<br>`add ecx, 0x2a8` → `mov ecx, dword ptr [ecx + 0x2b8]`<br>`call 0x536cc0` → `call dword ptr [0]` | 偏移 / annotation/structs | 原 `add ecx,0x2a8` vs 编 `[ecx+0x2b8]`；成员偏移差 0x10，查 Actor 前置布局 |
| 35 | 7 | pal3/src/Combat/CCBSystem.cpp | `?HandleMagicCommand@CCBSystem@@QAEDH@Z` / `0x004f70a0` | `jbe 0x4f711a` → `je 0x7a`<br>`jbe 0x4f711a` → `je 0x7a`<br>`jbe 0x4f711a` → `je 0x7a`<br>`jbe 0x4f711a` → `je 0x7a` | 比较符 / annotation/signature | 原 jbe（无符号）vs 编 je；比较符/类型 signedness |
| 36 | 7 | pal3/src/Misc/SaleUI.cpp | `?InitColumnWidths@SaleUI@@QAEHXZ` / `0x004ab5e0` | `mov edx, 0x46` → `mov eax, 0x46`<br>`mov eax, 0x5a` → `mov edx, 0x78`<br>`mov eax, 0x5a` → `mov edx, 0x78`<br>`mov dword ptr [ecx + 0x5d8f0], edx` → `mov dword ptr [ecx + 0x5d8f0], eax` | 寄存器序 / generator | 原 edx/eax 常量顺序 vs 编 eax/edx；寄存器/常量序 |
| 37 | 7 | pal3/src/Role/Actor.cpp | `?IsAlwaysVisible@Actor@@QAEXH@Z` / `0x004b73e0` | `mov eax, 1` → `ret 4`<br>`mov eax, 1` → `ret 4`<br>`mov eax, 1` → `nop`<br>`mov eax, 1` → `nop` | 调用形 / annotation/signature | 原 mov eax,1 后返 vs 编 ret4；返回类型/ABI 差，查 sig_model |
| 38 | 7 | pal3/src/Combat/CCBStageScene.cpp | `?IsFiveLineupUnderMouse@CCBStageScene@@QAE_NXZ` / `0x00511c10` | `mov eax, dword ptr [0x570028]` → `mov dword ptr [0x66c], 0x41400000`<br>`mov eax, dword ptr [0x570028]` → `mov dword ptr [0x66c], 0x41400000`<br>`mov dword ptr [0x17ac56c], eax` → `mov dword ptr [0x66c], 0x41400000`<br>`mov dword ptr [0x17ac56c], eax` → `mov dword ptr [0x66c], 0x41400000` | 全局/立即数 / annotation/globals | 原 [0x570028]→[0x17ac56c] vs 编 [0x66c]←0x41400000；缺 globals/成员归属 |
| 39 | 7 | pal3/src/Scene/CameraCtrl.cpp | `?LoadRoleParams@CameraCtrl@@QAEPAHXZ` / `0x00487610` | `lea esi, [ecx + 0x4b0]` → `lea edi, [ecx + 0x4b0]`<br>`mov ecx, esi` → `mov ecx, edi`<br>`mov edx, 5` → `mov esi, 5`<br>`mov edi, dword ptr [eax]` → `mov edx, dword ptr [eax]` | 寄存器序 / generator | 原 esi/edi/edx 选择 vs 编 edi/esi；纯寄存器分配 |
| 40 | 7 | pal3/src/Misc/gbBinkVideo.cpp | `?Method@gbBinkVideo@@QAEPAV1@PAK@Z` / `0x0053f4c0` | `mov dword ptr [eax], 0x570a58` → `ret 4`<br>`mov dword ptr [eax], 0x570a58` → `ret 4`<br>`mov dword ptr [eax], 0x570a58` → `ret 4`<br>`mov dword ptr [eax], 0x570a58` → `nop` | 调用形 / annotation/signature | 原写 [eax] 全局 0x570a58 后返 vs 编直接 ret4；返回/体差，查 sig_model |

## 2. 计数

| 类 | 条数 | 修层 |
|---|---:|---|
| 全局/立即数 | 9 | annotation/globals |
| 偏移 | 3 | annotation/structs |
| 调用形 | 6 | annotation/signature |
| 结构差异 | 8 | generator |
| 尾形 | 2 | generator |
| 寄存器序 | 11 | generator |
| 比较符 | 1 | annotation/signature |

## 3. 三批 annotation 合并清单

| # | 类 | symbol / VA | json / 字段 | 现值 | 建议值 | 证据 | 状态 |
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

### 3.1 ready 7（补参，RET/栈读为真值）

`Array.Copy` 补第2个 void*；`RoleSystem.GetActionByIndex`、`CCBRoleState.GetRoleLevel/GetRole` 各补第2个 int；`Actor.StoreParam` 补第3个 int；`CCBRoleState.CheckRoleStatus` 补3个 int；`CCBSystem.GetCmdData` 补3个 int。全部按原 RET（4/8/c/10）与调用点栈读，不是减参。

### 3.2 blocked_layout 6（先查前置成员，不直接改目标偏移）

`UIGameFrm 0x38cc`、`PalScript 0x6cc`、`PalScript 0x204/0x208`、`RoleStatePanel 0x4b2c`、`PalScript 0xf4/0x36c`、`CCBStageCam m_Task[13]`：原/编差 0x40、0x2CD、0x3E、+8 等，均需先定位造成位移的前置成员；本卡不写这些键。

## 4. 机器清单与复跑

`data/status/partial_batch4_orders.json`：population2712、previous120、selected40、rows40、annotation_merge13、annotation_ready7、annotation_blocked_layout6。

```bash
python3 - <<'PY'
import json, collections
d=json.load(open('data/status/partial_batch4_orders.json'))
print(len(d['rows']), collections.Counter(r['diff_type'] for r in d['rows']))
print(len(d['annotation_merge']), d['annotation_ready'], d['annotation_blocked_layout'])
PY
```
