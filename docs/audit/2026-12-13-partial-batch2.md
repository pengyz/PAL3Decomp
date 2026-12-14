# partial 第二批 40 个函数差异分类与修层判定
> 只读。人口来自 `data/status/s4_diff_detail.json`（mtime **2026-12-13T22:00:54**，2712 个有 diff 的函数）；`s4_baseline.partial=2719`，7 条未进 detail。排序 `n_diff` 升序、同值按符号名；与 #728 前 40 条按 `(symbol,va)` 去重，重叠 **0**。
## 0. 结论

40 条 = **n_diff=2 剩余 10 条 + n_diff=3 全部 20 条 + n_diff=4 前 10 条**。修层：**annotation 5 / generator 33 / unfixable 2**；类型：结构差异 29、偏移 3、调用形 5、立即数 2、比较符 1、寄存器序 0、其它 0。
## 1. 判定规则

- 人口/排序：当前 `s4_diff_detail` units，`n_diff` 升序，符号同序；先排除 #728 已覆盖的 40 个 `(symbol,va)`。
- 指令列：capstone 从函数起点线性反汇编，按 diff offset 所在指令起点取「原指令 / 编译指令」；不用 4 字节猜。
- 字节列：`原` 来自 `original/PAL3.exe` PE 节映射；`编译` 来自 `/tmp/pal3_probe/*.obj` 的 COFF `.text` 原始字节；`<缺>` 表示编译体短于 `size`。
- 修层三值：`annotation`（json/字段）、`generator`（族名）、`unfixable`（机器判据）。
- 编译侧 `call/jmp`/直接地址位移在 COFF 中为 0 或未填重定位；capstone 显示的 `0x28`、`8` 等不是链接后目标，比较以原指令+原始字节为准。
- 跨批口径：本节「调用形」含调用/跳转形态与签名/栈参形状（含 RET 字节）。按此定义 #725 的 #3 已是调用形，#33/#36 应追认为调用形；本卡不改历史文件，只在本批按统一口径计数。
## 2. 40 条逐条表

| # | 函数 | VA | n_diff | diff（offset: 原 vs 编译） | 原指令 / 编译指令 | 类型 | 修层 |
|---:|---|---|---:|---|---|---|---|
| 1 | `?OnDeviceLost@RenderTarget@@QAEXH@Z` | `0x004bdc10` | 2 | `8`: `1c 8b 44 24 04 83` vs `1f 8b 44 24 04 83`; `35`: `89 01 c2 04 00 90` vs `a3 00 00 00 00 c2` | `je 0x4bdc35; mov dword ptr [ecx], eax` / `je 0x28; mov dword ptr [0], eax` | 结构差异 | generator |
| 2 | `?Op_RoleFaceRoleEx@PalScript@@QAEDXZ` | `0x004365c0` | 2 | `7`: `59 c3 90 90 90 90` vs `83 c4 04 c3 90 90`; `8`: `c3 90 90 90 90 90` vs `c4 04 c3 90 90 90` | `pop ecx; ret` / `add esp, 4; add esp, 4` | 结构差异 | generator |
| 3 | `?Op_RoleTurnFaceAEx@PalScript@@QAEDXZ` | `0x004365d0` | 2 | `7`: `59 c3 90 90 90 90` vs `83 c4 04 c3 90 90`; `8`: `c3 90 90 90 90 90` vs `c4 04 c3 90 90 90` | `pop ecx; ret` / `add esp, 4; add esp, 4` | 结构差异 | generator |
| 4 | `?ResetAllData@CCBStage@@QAEHXZ` | `0x00504e30` | 2 | `43`: `5f c3 90 90 90 e8` vs `83 c8 ff 5f c3`; `44`: `c3 90 90 90 e8 db` vs `c8 ff 5f c3` | `pop edi; ret` / `or eax, 0xffffffff; or eax, 0xffffffff` | 结构差异 | generator |
| 5 | `?RunValueAutomation@CCBAI@@QAEHXZ` | `0x004db350` | 2 | `0`: `e9 0b 00 00 00 90` vs `c7 05 00 00 00 00`; `1`: `0b 00 00 00 90 90` vs `05 00 00 00 00 80` | `jmp 0x4db360; jmp 0x4db360` / `mov dword ptr [0], 0x80; mov dword ptr [0], 0x80` | 结构差异 | unfixable |
| 6 | `?SaveLoadState@PalScript@@QAEHXZ` | `0x00431c00` | 2 | `2`: `04 02 00 00 89 81` vs `44 02 00 00 89 81`; `8`: `08 02 00 00 c3 90` vs `48 02 00 00 c3 90` | `mov eax, dword ptr [ecx + 0x204]; mov dword ptr [ecx + 0x208], eax` / `mov eax, dword ptr [ecx + 0x244]; mov dword ptr [ecx + 0x248], eax` | 偏移 | annotation |
| 7 | `?SetDefaultSpeedThunk@Actor@@QAEXXZ` | `0x004b72c0` | 2 | `0`: `e9 0b 00 00 00 90` vs `c7 05 00 00 00 00`; `1`: `0b 00 00 00 90 90` vs `05 00 00 00 00 00` | `jmp 0x4b72d0; jmp 0x4b72d0` / `mov dword ptr [0], 0x41c00000; mov dword ptr [0], 0x41c00000` | 结构差异 | unfixable |
| 8 | `?SetEquipSlotData@RoleStatePanel@@QAEHXZ` | `0x004a4fc0` | 2 | `28`: `2c 4b 00 00 00 8a` vs `f9 4d 00 00 00 8a`; `29`: `4b 00 00 00 8a 15` vs `4d 00 00 00 8a 15` | `mov byte ptr [ecx + 0x4b2c], 0; mov byte ptr [ecx + 0x4b2c], 0` / `mov byte ptr [ecx + 0x4df9], 0; mov byte ptr [ecx + 0x4df9], 0` | 偏移 | annotation |
| 9 | `?SetFOVIfValid@CameraCtrl@@QAEHH@Z` | `0x00534dc0` | 2 | `7`: `02 89 01 c2 04 00` vs `05 a3 00 00 00 00`; `8`: `89 01 c2 04 00 90` vs `a3 00 00 00 00 c2` | `je 0x534dca; mov dword ptr [ecx], eax` / `je 0xd; mov dword ptr [0], eax` | 结构差异 | generator |
| 10 | `?Update@CCBStageCam@@QAEHXZ` | `0x005054e0` | 2 | `5`: `b0 01 c3 90 90 90` vs `b8 01 00 00 00 c3`; `7`: `c3 90 90 90 90 90` vs `00 00 00 c3 90 90` | `mov al, 1; ret` / `mov eax, 1; mov eax, 1` | 结构差异 | generator |
| 11 | `??0CCBPanelSlot@@QAE@XZ` | `0x00443190` | 3 | `3`: `e8 78 fc ff ff c7` vs `c7 06 00 00 00 00`; `4`: `78 fc ff ff c7 06` vs `06 00 00 00 00 e8`; `9`: `06 2c ae 56 00 8b` vs `e8 00 00 00 00 8b` | `call 0x442e10; call 0x442e10; mov dword ptr [esi], 0x56ae2c` / `mov dword ptr [esi], 0; mov dword ptr [esi], 0; call 0xe` | 结构差异 | generator |
| 12 | `??1CEffCylinder@@UAE@XZ` | `0x004c3eb0` | 3 | `0`: `c7 01 2c f6 56 00` vs `6a ff 68 00 00 00`; `1`: `01 2c f6 56 00 c3` vs `ff 68 00 00 00 00`; `2`: `2c f6 56 00 c3 90` vs `68 00 00 00 00 64` | `mov dword ptr [ecx], 0x56f62c; mov dword ptr [ecx], 0x56f62c; mov dword ptr [ecx], 0x56f62c` / `push -1; push -1; push 0` | 结构差异 | generator |
| 13 | `?BeginMultiPassRender@EffMultiPassNode@@UAEXD@Z` | `0x004c3400` | 3 | `1`: `e9 0c e9 68 f4 ff` vs `c1 f4 e8 00 00 00`; `2`: `0c e9 68 f4 ff ff` vs `f4 e8 00 00 00 00`; `3`: `e9 68 f4 ff ff cc` vs `e8 00 00 00 00 c2` | `sub ecx, 0xc; sub ecx, 0xc; jmp 0x4c2870` / `add ecx, -0xc; add ecx, -0xc; call 8` | 立即数 | generator |
| 14 | `?Destroy@CCBStageEffect@@QAE_NXZ` | `0x00509060` | 3 | `5`: `a3 64 bc 7a 01 c3` vs `84 c0 a3 04 00 00`; `6`: `64 bc 7a 01 c3 90` vs `c0 a3 04 00 00 00`; `7`: `bc 7a 01 c3 90 90` vs `a3 04 00 00 00 0f` | `mov dword ptr [0x17abc64], eax; mov dword ptr [0x17abc64], eax; mov dword ptr [0x17abc64], eax` / `test al, al; test al, al; mov dword ptr [4], eax` | 结构差异 | generator |
| 15 | `?GetActiveAttackCount@CCBControl@@QAEHXZ` | `0x004dc240` | 3 | `6`: `05 e9 c4 03 00 00` vs `08 e8 00 00 00 00`; `7`: `e9 c4 03 00 00 c3` vs `e8 00 00 00 00 0f`; `12`: `c3 90 90 90 8a 44` vs `0f be c0 c3` | `je 0x4dc24c; jmp 0x4dc610; ret` / `je 0xf; call 0xc; movsx eax, al` | 调用形 | generator |
| 16 | `?GetDefaultDist2_thunk@Actor@@QAEHXZ` | `0x00536a60` | 3 | `0`: `e9 0b 00 00 00 90` vs `51 c7 05 00 00 00`; `1`: `0b 00 00 00 90 90` vs `c7 05 00 00 00 00`; `2`: `00 00 00 90 90 90` vs `05 00 00 00 00 00` | `jmp 0x536a70; jmp 0x536a70; jmp 0x536a70` / `push ecx; mov dword ptr [0], 0x41c00000; mov dword ptr [0], 0x41c00000` | 结构差异 | generator |
| 17 | `?GetDefaultDist_thunk@Actor@@QAEHXZ` | `0x00536240` | 3 | `0`: `e9 0b 00 00 00 90` vs `51 c7 05 00 00 00`; `1`: `0b 00 00 00 90 90` vs `c7 05 00 00 00 00`; `2`: `00 00 00 90 90 90` vs `05 00 00 00 00 00` | `jmp 0x536250; jmp 0x536250; jmp 0x536250` / `push ecx; mov dword ptr [0], 0x41c00000; mov dword ptr [0], 0x41c00000` | 结构差异 | generator |
| 18 | `?GetEffect@CEffectSystem@@QAEHXZ` | `0x004c6350` | 3 | `0`: `e9 0b 00 00 00 90` vs `51 c7 05 00 00 00`; `1`: `0b 00 00 00 90 90` vs `c7 05 00 00 00 00`; `2`: `00 00 00 90 90 90` vs `05 00 00 00 00 00` | `jmp 0x4c6360; jmp 0x4c6360; jmp 0x4c6360` / `push ecx; mov dword ptr [0], 0x41c00000; mov dword ptr [0], 0x41c00000` | 结构差异 | generator |
| 19 | `?GetGfxManager@gbLightObj@@QAEPAVgbGfxManager@@H@Z` | `0x0042c6e0` | 3 | `26`: `c2 04 00 90 90 90` vs `8b 44 24 04 c2 04`; `27`: `04 00 90 90 90 80` vs `44 24 04 c2 04 00`; `28`: `00 90 90 90 80 b9` vs `24 04 c2 04 00 90` | `ret 4; ret 4; ret 4` / `mov eax, dword ptr [esp + 4]; mov eax, dword ptr [esp + 4]; mov eax, dword ptr [esp + 4]` | 结构差异 | generator |
| 20 | `?GetRole@CCBRoleState@@QAEPAXH@Z` | `0x004f2c30` | 3 | `3`: `08 3c 01 8b 44 24` vs `04 3c 01 8b 44 24`; `34`: `08 00 2b d0 c1 e2` vs `04 00 2b d0 c1 e2`; `51`: `08 00 90 90 90 90` vs `04 00 90 90 90 90` | `mov al, byte ptr [esp + 8]; ret 8; ret 8` / `mov al, byte ptr [esp + 4]; ret 4; ret 4` | 调用形 | annotation |
| 21 | `?GetSceneInfo@UISceneMap@@QAEHXZ` | `0x00523e60` | 3 | `7`: `2c be 07 00 c3 90` vs `4c cc 0b 00 c3 90`; `8`: `be 07 00 c3 90 90` vs `cc 0b 00 c3 90 90`; `9`: `07 00 c3 90 90 90` vs `0b 00 c3 90 90 90` | `add eax, 0x7be2c; add eax, 0x7be2c; add eax, 0x7be2c` / `add eax, 0xbcc4c; add eax, 0xbcc4c; add eax, 0xbcc4c` | 立即数 | generator |
| 22 | `?InvalidateSnapH@PAL3@@QAEXXZ` | `0x004bded0` | 3 | `0`: `c7 01 ff ff ff ff` vs `a1 00 00 00 00 89`; `5`: `ff c3 90 90 90 90` vs `89 01 c3 90 90 90`; `6`: `c3 90 90 90 90 90` vs `01 c3 90 90 90 90` | `mov dword ptr [ecx], 0xffffffff; mov dword ptr [ecx], 0xffffffff; ret` / `mov eax, dword ptr [0]; mov dword ptr [ecx], eax; mov dword ptr [ecx], eax` | 结构差异 | generator |
| 23 | `?IsAddMode@CCBUICtrl@@QAEEXZ` | `0x00469d40` | 3 | `0`: `8a 81 d4 0c 00 00` vs `a0 00 00 00 00 c3`; `5`: `00 c3 90 90 90 90` vs `c3 90 90 90 90 90`; `6`: `c3 90 90 90 90 90` vs `90 90 90 90 90 90` | `mov al, byte ptr [ecx + 0xcd4]; mov al, byte ptr [ecx + 0xcd4]; ret` / `mov al, byte ptr [0]; ret; nop` | 结构差异 | generator |
| 24 | `?IsBusy@CCBSystem@@QAE_NH@Z` | `0x004db6a0` | 3 | `15`: `0f 9d c0 c2 04 00` vs `1b c0 40 c2 04 00`; `16`: `9d c0 c2 04 00 90` vs `c0 40 c2 04 00 90`; `17`: `c0 c2 04 00 90 90` vs `40 c2 04 00 90 90` | `setge al; setge al; setge al` / `sbb eax, eax; sbb eax, eax; inc eax` | 比较符 | generator |
| 25 | `?ProcessInstance@ScreenEffectRingNode@@QAEHXZ` | `0x0052f310` | 3 | `3`: `6a 01 e8 76 f2 f8` vs `e8 00 00 00 00 6a`; `8`: `f8 ff 8b c8 e8 7f` vs `6a 01 8b c8 e8 00`; `9`: `ff 8b c8 e8 7f ee` vs `01 8b c8 e8 00 00` | `push 1; call 0x4be590; call 0x4be590` / `call 8; push 1; push 1` | 调用形 | generator |
| 26 | `?Render@UICoverFrm@@UAEXXZ` | `0x0052c450` | 3 | `13`: `6a 02 e8 2c 21 f9` vs `e8 00 00 00 00 6a`; `18`: `f9 ff 8b c8 e8 35` vs `6a 02 8b c8 e8 00`; `19`: `ff 8b c8 e8 35 1d` vs `02 8b c8 e8 00 00` | `push 2; call 0x4be590; call 0x4be590` / `call 0x12; push 2; push 2` | 调用形 | generator |
| 27 | `?StopSound3D@PalScript@@QAEXXZ` | `0x0042c700` | 3 | `2`: `f4 00 00 00 2b 75` vs `34 01 00 00 2b 75`; `3`: `00 00 00 2b 75 19` vs `01 00 00 2b 75 19`; `11`: `6c 03 00 00 85 c9` vs `aa 03 00 00 85 c9` | `cmp byte ptr [ecx + 0xf4], 0x2b; cmp byte ptr [ecx + 0xf4], 0x2b; mov ecx, dword ptr [ecx + 0x36c]` / `cmp byte ptr [ecx + 0x134], 0x2b; cmp byte ptr [ecx + 0x134], 0x2b; mov ecx, dword ptr [ecx + 0x3aa]` | 偏移 | annotation |
| 28 | `?StoreParam@Actor@@QAEHHH@Z` | `0x00537510` | 3 | `6`: `76 1a 8b 54 24 0c` vs `74 1a 8b 54 24 08`; `11`: `0c 8b c8 8b 44 24` vs `08 8b c8 8b 44 24`; `35`: `0c 00 90 90 90 90` vs `08 00 90 90 90 90` | `jbe 0x537532; mov edx, dword ptr [esp + 0xc]; ret 0xc` / `je 0x22; mov edx, dword ptr [esp + 8]; ret 8` | 调用形 | annotation |
| 29 | `?Update@CCBStageShadow@@QAEHXZ` | `0x005122e0` | 3 | `0`: `e9 0b 00 00 00 90` vs `51 c7 05 00 00 00`; `1`: `0b 00 00 00 90 90` vs `c7 05 00 00 00 00`; `2`: `00 00 00 90 90 90` vs `05 00 00 00 00 00` | `jmp 0x5122f0; jmp 0x5122f0; jmp 0x5122f0` / `push ecx; mov dword ptr [0], 0x41400000; mov dword ptr [0], 0x41400000` | 结构差异 | generator |
| 30 | `?nullsub@CEffectSystem@@UAEHHH@Z` | `0x004c5e70` | 3 | `0`: `c2 08 00 90 90 90` vs `51 8b 44 24 00 59`; `1`: `08 00 90 90 90 90` vs `8b 44 24 00 59 c2`; `2`: `00 90 90 90 90 90` vs `44 24 00 59 c2 08` | `ret 8; ret 8; ret 8` / `push ecx; mov eax, dword ptr [esp]; mov eax, dword ptr [esp]` | 结构差异 | generator |
| 31 | `??0OpenNULLFile@@QAE@XZ` | `0x00401f90` | 4 | `1`: `01 8b 0d 98 a5 56` vs `c1 8b 08 89 0d 00`; `3`: `0d 98 a5 56 00 89` vs `08 89 0d 00 00 00`; `4`: `98 a5 56 00 89 01` vs `89 0d 00 00 00 00` | `mov eax, dword ptr [ecx]; mov ecx, dword ptr [0x56a598]; mov ecx, dword ptr [0x56a598]` / `mov eax, ecx; mov ecx, dword ptr [eax]; mov dword ptr [0], ecx` | 结构差异 | generator |
| 32 | `??0RenderTargetNode@@QAE@XZ` | `0x004bd830` | 4 | `3`: `e8 38 97 ff ff c7` vs `c7 06 00 00 00 00`; `4`: `38 97 ff ff c7 06` vs `06 00 00 00 00 e8`; `9`: `06 b0 f4 56 00 c7` vs `e8 00 00 00 00 c7` | `call 0x4b6f70; call 0x4b6f70; mov dword ptr [esi], 0x56f4b0` / `mov dword ptr [esi], 0; mov dword ptr [esi], 0; call 0xe` | 结构差异 | generator |
| 33 | `??1CCBStageShadow@@QAE@XZ` | `0x00511f90` | 4 | `44`: `b0 01 5e c3 83 ec` vs `5e c3 90 90`; `45`: `01 5e c3 83 ec 50` vs `c3 90 90`; `46`: `5e c3 83 ec 50 53` vs `90 90` | `mov al, 1; mov al, 1; pop esi` / `pop esi; ret; nop` | 结构差异 | generator |
| 34 | `??1CEffectSystem@@UAE@XZ` | `0x004c5d70` | 4 | `0`: `c7 01 24 f8 56 00` vs `51 c7 01 00 00 00`; `1`: `01 24 f8 56 00 e9` vs `c7 01 00 00 00 00`; `2`: `24 f8 56 00 e9 65` vs `01 00 00 00 00 e8` | `mov dword ptr [ecx], 0x56f824; mov dword ptr [ecx], 0x56f824; mov dword ptr [ecx], 0x56f824` / `push ecx; mov dword ptr [ecx], 0; mov dword ptr [ecx], 0` | 结构差异 | generator |
| 35 | `??1UITitle_YXXX@@UAE@XZ` | `0x0047e570` | 4 | `0`: `83 e9 48 e9 f8 f7` vs `6a ff 68 00 00 00`; `1`: `e9 48 e9 f8 f7 ff` vs `ff 68 00 00 00 00`; `2`: `48 e9 f8 f7 ff ff` vs `68 00 00 00 00 64` | `sub ecx, 0x48; sub ecx, 0x48; sub ecx, 0x48` / `push -1; push -1; push 0` | 结构差异 | generator |
| 36 | `??_GCEffCylinder@@UAEPAXI@Z` | `0x004c5810` | 4 | `0`: `83 e9 0c e9 98 e5` vs `56 8b f1 e8 00 00`; `1`: `e9 0c e9 98 e5 ff` vs `8b f1 e8 00 00 00`; `2`: `0c e9 98 e5 ff ff` vs `f1 e8 00 00 00 00` | `sub ecx, 0xc; sub ecx, 0xc; sub ecx, 0xc` / `push esi; mov esi, ecx; mov esi, ecx` | 结构差异 | generator |
| 37 | `??_GCEffModel@@UAEPAXI@Z` | `0x004d0ca0` | 4 | `0`: `83 e9 0c e9 78 f0` vs `56 8b f1 e8 00 00`; `1`: `e9 0c e9 78 f0 ff` vs `8b f1 e8 00 00 00`; `2`: `0c e9 78 f0 ff ff` vs `f1 e8 00 00 00 00` | `sub ecx, 0xc; sub ecx, 0xc; sub ecx, 0xc` / `push esi; mov esi, ecx; mov esi, ecx` | 结构差异 | generator |
| 38 | `??_GCEffModel@@UAEPAXI@Z` | `0x004d3220` | 4 | `0`: `83 e9 0c e9 a8 e5` vs `56 8b f1 e8 00 00`; `1`: `e9 0c e9 a8 e5 ff` vs `8b f1 e8 00 00 00`; `2`: `0c e9 a8 e5 ff ff` vs `f1 e8 00 00 00 00` | `sub ecx, 0xc; sub ecx, 0xc; sub ecx, 0xc` / `push esi; mov esi, ecx; mov esi, ecx` | 结构差异 | generator |
| 39 | `??_GCEffQuad@@UAEPAXI@Z` | `0x004d3230` | 4 | `0`: `83 e9 0c e9 58 db` vs `56 8b f1 e8 00 00`; `1`: `e9 0c e9 58 db ff` vs `8b f1 e8 00 00 00`; `2`: `0c e9 58 db ff ff` vs `f1 e8 00 00 00 00` | `sub ecx, 0xc; sub ecx, 0xc; sub ecx, 0xc` / `push esi; mov esi, ecx; mov esi, ecx` | 结构差异 | generator |
| 40 | `?CheckCurRV@PlayerAtt@@QAEXXZ` | `0x0043a690` | 4 | `20`: `e9 07 00 00 00 90` vs `68 00 00 00 00 e8`; `25`: `90 90 90 90 90 90` vs `e8 00 00 00 00 59`; `30`: `90 90 68 00 18 40` vs `59 c3` | `jmp 0x43a6b0; nop; nop` / `push 0; call 0x1e; pop ecx` | 结构差异 | generator |

## 3. 三类修层

### 3.1 annotation（5）

- #6 `?SaveLoadState@PalScript@@QAEHXZ`：structs/PalScript.json known_members["0x204"/"0x208"]（当前缺失，需先建；原/编差 0x40，先查造成位移的前置成员）
- #8 `?SetEquipSlotData@RoleStatePanel@@QAEHXZ`：structs/RoleStatePanel.json known_members["0x4b2c"]（当前缺失，需先建；0x4b2c→0x4df9 差 0x2CD，先查前置成员布局）
- #20 `?GetRole@CCBRoleState@@QAEPAXH@Z`：structs/CCBRoleState.json methods["0x004f2c30"].sig_model.params（补第2个参数，让编译器读 [esp+8] 并 ret 8；原 ret 8，不是减参）
- #27 `?StopSound3D@PalScript@@QAEXXZ`：structs/PalScript.json known_members["0xf4"/"0x36c"]（0x36c 当前缺失，需先建；0xf4→0x134 差 0x40、0x36c→0x3aa 差 0x3E；先查前置成员布局）
- #28 `?StoreParam@Actor@@QAEHHH@Z`：structs/Actor.json methods["0x00537510"].sig_model.params（已有2参，二进制 ret 0xc 是3参 ⇒ 补第3个参数，让编译器读 [esp+0xc] 并 ret 0xc；不是减参）

### 3.2 generator（33）

- `adjustor_thunk_body`：5 条
- `tail_return_mismatch`：4 条
- `thunk_body_mismatch`：4 条
- `ctor_vtable_sequence`：2 条
- `dtor_vtable_sequence`：2 条
- `arg_push_shape`：2 条
- `abs_addr_vs_reg_indirect`：1 条
- `branch_layout`：1 条
- `immediate_encoding`：1 条
- `global_store_vs_test`：1 条
- `tail_call_shape`：1 条
- `ret_arity`：1 条
- `immediate_operand`：1 条
- `global_init_sequence`：1 条
- `global_addr_materialization`：1 条
- `bool_materialization`：1 条
- `ret_vs_ctor`：1 条
- `ctor_global_init`：1 条
- `dtor_tail`：1 条
- `tail_return_mismatch：compiled_len 32 < size 44，尾部缺失；与 #725 #2 同形，统一归 generator`：1 条

### 3.3 unfixable（2）

- #7 与 #5、#725 #25 同形，统一判 unfixable；#40 与 #725 #2 同形（编译短），统一归 generator/tail_return_mismatch，两处互换后层计数仍 33/2。
- #5 `?RunValueAutomation@CCBAI@@QAEHXZ`：原 jmp 0x4db360；编译 mov [0],0x80；目标/体不匹配，非字段可修
- #7 `?SetDefaultSpeedThunk@Actor@@QAEXXZ`：原 jmp 0x4b72d0；编译 push ecx; mov [0],0x41c00000；与 #5、#725 #25 同形的错误 thunk 体，判 unfixable

## 4. 与 #728 的去重与下一批

- 前 40 条符号清单在 `partial_batch2_orders.json.previous_40`，本批 0 重叠。
- 下一批从 `n_diff=4` 剩余条目继续；本表不把「尾缺/输出短」当可注解修。
