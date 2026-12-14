# partial 第三批 40 个函数差异分类与修层判定
> 只读。人口 `data/status/s4_diff_detail.json`（mtime **2026-12-13T23:19:49**，2712 条）；与 #728/#730 前 80 条按 `(symbol,va)` 去重，重叠 **0**。本批取 `n_diff=4` 剩余 25 条 + `n_diff=5` 前 15 条。
## 0. 结论

40 条 = **n4 剩25 + n5 前15**。修层 **annotation 3 / generator 32 / unfixable 5**；类型 结构差异 27、偏移 1、调用形 7、立即数 2、寄存器序 3、比较符 0、其它 0。
## 1. 判定规则

- 人口/排序：当前 `s4_diff_detail` units，`n_diff` 升序、符号名同序；先按 (symbol,va) 去掉前两批 80 个。
- 指令：capstone 从函数起点线性反汇编，按 diff offset 所在指令取原/编；不用 4 字节猜。
- 字节：原来自 `original/PAL3.exe` PE 段映射；编译来自 COFF `.text` 原始字节；`<缺>` 表示编译体短于 size。
- 编译侧 call/jmp/绝对地址位移在 COFF 中为 0/未填重定位，capstone 的 `0x..` 目标不作比较依据。
## 2. 可编码判据

- **寄存器序**：同一计算、寄存器选择不同；允许指令次序随寄存器变化（#12 inc/add 步进次序、#23 esi/edi、#40 shl/mov 次序）。判据是语义等价且仅寄存器分配/次序差，不是字段位移。
- **SIB 交换**：若机器码只改 SIB 字节且 capstone 的 base/index 地址相同，判寄存器序，不判偏移；本批无此形。
- **栈参/ret N**：比较原/编 `ret imm16` 与入口 `[esp+N]` 读取。原 `ret 0x10`、编 `ret 4` ⇒ 补 3 参（#2/#7）；原 `ret 4`、编读 `[esp+8]` 且无对应 ret ⇒ 不可注解（#22）。
## 3. 40 条逐条表

| # | 函数 | VA | n_diff | diff（offset: 原 vs 编译） | 原指令 / 编译指令 | 类型 | 修层 |
|---:|---|---|---:|---|---|---|---|
| 1 | `?CheckDeath@CCBRoleState@@QAEHH@Z` | `0x004fa6a0` | 4 | `18`: `03 00 00 00 c2 04` vs `05 00 00 00 c2 04`; `26`: `05 00 00 00 c2 04` vs `01 00 00 00 c2 04`; `34`: `01 00 00 00 c2 04` vs `04 00 00 00 c2 04` | `mov eax, 3; mov eax, 5; mov eax, 1` / `mov eax, 5; mov eax, 1; mov eax, 4` | 立即数 | generator |
| 2 | `?CheckRoleStatus@CCBRoleState@@QAEHH@Z` | `0x004fa540` | 4 | `7`: `08 8b 54 24 0c 89` vs `04 8b 54 24 04 89`; `11`: `0c 89 08 8b 4c 24` vs `04 89 08 8b 4c 24`; `17`: `10 89 50 04 89 48` vs `04 89 50 04 89 48` | `mov ecx, dword ptr [esp + 8]; mov edx, dword ptr [esp + 0xc]; mov ecx, dword ptr [esp + 0x10]` / `mov ecx, dword ptr [esp + 4]; mov edx, dword ptr [esp + 4]; mov ecx, dword ptr [esp + 4]` | 调用形 | annotation |
| 3 | `?CreateEffBink@EffBinkNode@@QAEXPAX@Z` | `0x004c2090` | 4 | `19`: `e9 a8 ff ff ff 33` vs `e8 00 00 00 00 c2`; `24`: `33 c0 c3 90 90 90` vs `c2 04 00 90 90 90`; `25`: `c0 c3 90 90 90 90` vs `04 00 90 90 90 90` | `jmp 0x4c2050; xor eax, eax; xor eax, eax` / `call 0x18; ret 4; ret 4` | 调用形 | generator |
| 4 | `?CreateEffCallBack@EffCallBackNode@@QAEXPAX@Z` | `0x004c3490` | 4 | `16`: `e9 ab ff ff ff 33` vs `e8 00 00 00 00 c2`; `21`: `33 c0 c3 90 90 90` vs `c2 04 00 90 90 90`; `22`: `c0 c3 90 90 90 90` vs `04 00 90 90 90 90` | `jmp 0x4c3450; xor eax, eax; xor eax, eax` / `call 0x15; ret 4; ret 4` | 调用形 | generator |
| 5 | `?DestroyObj@CCBSystem@@QAEHXZ` | `0x00515e50` | 4 | `0`: `a1 7c 00 57 00 a3` vs `b8 00 00 40 41 a3`; `1`: `7c 00 57 00 a3 14` vs `00 00 40 41 a3 00`; `3`: `57 00 a3 14 ce 7a` vs `40 41 a3 00 00 00` | `mov eax, dword ptr [0x57007c]; mov eax, dword ptr [0x57007c]; mov eax, dword ptr [0x57007c]` / `mov eax, 0x41400000; mov eax, 0x41400000; mov eax, 0x41400000` | 结构差异 | generator |
| 6 | `?FreeLoadBuffer@PalScript@@QAEXXZ` | `0x004319c0` | 4 | `8`: `00 02 00 00 3b c7` vs `40 02 00 00 3b c7`; `27`: `00 02 00 00 89 be` vs `40 02 00 00 89 be`; `33`: `04 02 00 00 89 be` vs `44 02 00 00 89 be` | `mov eax, dword ptr [esi + 0x200]; mov dword ptr [esi + 0x200], edi; mov dword ptr [esi + 0x204], edi` / `mov eax, dword ptr [esi + 0x240]; mov dword ptr [esi + 0x240], edi; mov dword ptr [esi + 0x244], edi` | 结构差异 | generator |
| 7 | `?GetCmdData@CCBSystem@@QAEPADH@Z` | `0x004db750` | 4 | `7`: `0c 8d 04 80 8d 04` vs `04 8d 04 80 8d 04`; `17`: `08 89 48 20 8a 4c` vs `04 89 48 20 8a 4c`; `24`: `10 89 50 24 88 48` vs `04 89 50 24 88 48` | `mov edx, dword ptr [esp + 0xc]; mov ecx, dword ptr [esp + 8]; mov cl, byte ptr [esp + 0x10]` / `mov edx, dword ptr [esp + 4]; mov ecx, dword ptr [esp + 4]; mov cl, byte ptr [esp + 4]` | 调用形 | annotation |
| 8 | `?GetInstance@CPK@@QAEPAV1@XZ` | `0x004ce0d0` | 4 | `0`: `b9 b0 9c de 00 ff` vs `51 b9 00 00 00 00`; `1`: `b0 9c de 00 ff 25` vs `b9 00 00 00 00 ff`; `6`: `25 28 a4 56 00 90` vs `ff 15 00 00 00 00` | `mov ecx, 0xde9cb0; mov ecx, 0xde9cb0; jmp dword ptr [0x56a428]` / `push ecx; mov ecx, 0; call dword ptr [0]` | 结构差异 | generator |
| 9 | `?GetStageRoleByIdx@CCBStage@@QAEDH@Z` | `0x004fc940` | 4 | `35`: `d9 41 50 d9 98 d0` vs `8b 51 50 89 90 d0`; `36`: `41 50 d9 98 d0 00` vs `51 50 89 90 d0 00`; `38`: `d9 98 d0 00 00 00` vs `89 90 d0 00 00 00` | `fld dword ptr [ecx + 0x50]; fld dword ptr [ecx + 0x50]; fstp dword ptr [eax + 0xd0]` / `mov edx, dword ptr [ecx + 0x50]; mov edx, dword ptr [ecx + 0x50]; mov dword ptr [eax + 0xd0], edx` | 结构差异 | generator |
| 10 | `?GetTaskID@CCBStage@@QAEDHH@Z` | `0x004fcbd0` | 4 | `44`: `d9 41 50 d9 98 d0` vs `8b 51 50 89 90 d0`; `45`: `41 50 d9 98 d0 00` vs `51 50 89 90 d0 00`; `47`: `d9 98 d0 00 00 00` vs `89 90 d0 00 00 00` | `fld dword ptr [ecx + 0x50]; fld dword ptr [ecx + 0x50]; fstp dword ptr [eax + 0xd0]` / `mov edx, dword ptr [ecx + 0x50]; mov edx, dword ptr [ecx + 0x50]; mov dword ptr [eax + 0xd0], edx` | 结构差异 | generator |
| 11 | `?HasTurnChanged@CCBStage@@QAE_NPAM@Z` | `0x00504460` | 4 | `79`: `32 c0 c2 04 00 b0` vs `33 c0 c2 04 00 b8`; `84`: `b0 01 c2 04 00 90` vs `b8 01 00 00 00 c2`; `86`: `c2 04 00 90 90 90` vs `00 00 00 c2 04 00` | `xor al, al; mov al, 1; ret 4` / `xor eax, eax; mov eax, 1; mov eax, 1` | 结构差异 | generator |
| 12 | `?Init@CEffgbParticle@@QAEHH@Z` | `0x004c8830` | 4 | `42`: `42 83 c6 48 8b 3c` vs `83 c6 48 42 8b 3c`; `43`: `83 c6 48 8b 3c 07` vs `c6 48 42 8b 3c 07`; `44`: `c6 48 8b 3c 07 88` vs `48 42 8b 3c 07 88` | `inc edx; add esi, 0x48; add esi, 0x48` / `add esi, 0x48; add esi, 0x48; add esi, 0x48` | 寄存器序 | generator |
| 13 | `?InitPathState@CameraCtrl@@SAHXZ` | `0x0041ef30` | 4 | `60`: `f3 a4 5f a3 40 17` vs `a3 00 00 00 00 f3`; `65`: `17 c1 00 c7 05 4c` vs `f3 a4 5f c7 05 00`; `66`: `c1 00 c7 05 4c 17` vs `a4 5f c7 05 00 00` | `rep movsb byte ptr es:[edi], byte ptr [esi]; mov dword ptr [0xc11740], eax; mov dword ptr [0xc11740], eax` / `mov dword ptr [0], eax; rep movsb byte ptr es:[edi], byte ptr [esi]; rep movsb byte ptr es:[edi], byte ptr [esi]` | 结构差异 | generator |
| 14 | `?IsItemConsumable@PAL_GDB@@QAE_NH@Z` | `0x004f69f0` | 4 | `30`: `32 c0 c2 04 00 b0` vs `33 c0 c2 04 00 b8`; `35`: `b0 01 c2 04 00 90` vs `b8 01 00 00 00 c2`; `37`: `c2 04 00 90 90 90` vs `00 00 00 c2 04 00` | `xor al, al; mov al, 1; ret 4` / `xor eax, eax; mov eax, 1; mov eax, 1` | 结构差异 | generator |
| 15 | `?IsMagicSlotMsg@CCBSystem@@QAE_NH@Z` | `0x004f7050` | 4 | `56`: `32 c0 c2 04 00 b0` vs `33 c0 c2 04 00 b8`; `61`: `b0 01 c2 04 00 90` vs `b8 01 00 00 00 c2`; `63`: `c2 04 00 90 90 90` vs `00 00 00 c2 04 00` | `xor al, al; mov al, 1; ret 4` / `xor eax, eax; mov eax, 1; mov eax, 1` | 结构差异 | generator |
| 16 | `?KeyPressed@CCBControlWindow@@QAEXXZ` | `0x0051ac30` | 4 | `0`: `8b 41 7c c3 90 90` vs `c3 90 90 90 90 90`; `1`: `41 7c c3 90 90 90` vs `90 90 90 90 90 90`; `2`: `7c c3 90 90 90 90` vs `90 90 90 90 90 90` | `mov eax, dword ptr [ecx + 0x7c]; mov eax, dword ptr [ecx + 0x7c]; mov eax, dword ptr [ecx + 0x7c]` / `ret; nop; nop` | 结构差异 | unfixable |
| 17 | `?LayoutHandleNav@RoleStatePanel@@QAEHXZ` | `0x004a5a80` | 4 | `155`: `8e d4 af 02 00 51` vs `86 d4 af 02 00 8b`; `160`: `51 8b ce e8 e8 f4` vs `8b ce 50 e8 00 00`; `161`: `8b ce e8 e8 f4 ff` vs `ce 50 e8 00 00 00` | `mov ecx, dword ptr [esi + 0x2afd4]; push ecx; mov ecx, esi` / `mov eax, dword ptr [esi + 0x2afd4]; mov ecx, esi; mov ecx, esi` | 调用形 | generator |
| 18 | `?NextRole@MagicUI@@QAEHPAH@Z` | `0x0055cce4` | 4 | `0`: `58 c2 04 00 50 8b` vs `51 8b 44 24 00 59`; `1`: `c2 04 00 50 8b 44` vs `8b 44 24 00 59 c2`; `2`: `04 00 50 8b 44 24` vs `44 24 00 59 c2 04` | `pop eax; ret 4; ret 4` / `push ecx; mov eax, dword ptr [esp]; mov eax, dword ptr [esp]` | 结构差异 | generator |
| 19 | `?OnEvent@UICaption@@QAEXH@Z` | `0x004503c0` | 4 | `0`: `8b 41 f0 c3 90 90` vs `c2 04 00 90 90 90`; `1`: `41 f0 c3 90 90 90` vs `04 00 90 90 90 90`; `2`: `f0 c3 90 90 90 90` vs `00 90 90 90 90 90` | `mov eax, dword ptr [ecx - 0x10]; mov eax, dword ptr [ecx - 0x10]; mov eax, dword ptr [ecx - 0x10]` / `ret 4; ret 4; ret 4` | 结构差异 | generator |
| 20 | `?OnMessage@CCBSkillWindow@@UAEHHIH@Z` | `0x0051b860` | 4 | `26`: `6a 01 68 4c 37 58` vs `e8 00 00 00 00 6a`; `31`: `58 00 e8 ea 26 02` vs `6a 01 68 00 00 00`; `32`: `00 e8 ea 26 02 00` vs `01 68 00 00 00 00` | `push 1; push 0x58374c; push 0x58374c` / `call 0x1f; push 1; push 1` | 调用形 | generator |
| 21 | `?OpenSceneFile_00401f40@OpenSceneFile@@QAEXXZ` | `0x00401f40` | 4 | `0`: `a1 98 a5 56 00 c7` vs `c7 05 00 00 00 00`; `1`: `98 a5 56 00 c7 00` vs `05 00 00 00 00 00`; `10`: `00 c3 90 90 90 90` vs `c3 90 90 90 90 90` | `mov eax, dword ptr [0x56a598]; mov eax, dword ptr [0x56a598]; mov dword ptr [eax], 0x7cc178` / `mov dword ptr [0], 0; mov dword ptr [0], 0; ret` | 结构差异 | generator |
| 22 | `?ScriptPoolPage_Manage@ScriptPoolPage@@QAEHH@Z` | `0x0041d100` | 4 | `264`: `5e c2 04 00 19 d1` vs `8b 44 24 08 5e c2`; `265`: `c2 04 00 19 d1 41` vs `44 24 08 5e c2 04`; `266`: `04 00 19 d1 41 00` vs `24 08 5e c2 04 00` | `pop esi; ret 4; ret 4` / `mov eax, dword ptr [esp + 8]; mov eax, dword ptr [esp + 8]; mov eax, dword ptr [esp + 8]` | 结构差异 | unfixable |
| 23 | `?SetNewRole@CCBAI@@QAEPAHXZ` | `0x004d9380` | 4 | `0`: `56 8d 81 30 06 00` vs `57 8d 81 30 06 00`; `7`: `be 0b 00 00 00 ba` vs `bf 0b 00 00 00 ba`; `29`: `4e 75 ec 8d 81 b0` vs `4f 75 ec 8d 81 b0` | `push esi; mov esi, 0xb; dec esi` / `push edi; mov edi, 0xb; dec edi` | 寄存器序 | generator |
| 24 | `?ShowAIWindow@CCBUI@@QAEXH@Z` | `0x00519230` | 4 | `28`: `b0 01 c2 04 00 90` vs `c2 04 00 90`; `29`: `01 c2 04 00 90 90` vs `04 00 90`; `30`: `c2 04 00 90 90 90` vs `00 90` | `mov al, 1; mov al, 1; ret 4` / `ret 4; ret 4; ret 4` | 结构差异 | unfixable |
| 25 | `?UpdateCamera@CCBStage@@QAEXH@Z` | `0x005044f0` | 4 | `15`: `e8 bc ff ff ff c2` vs `51 e8 00 00 00 00`; `16`: `bc ff ff ff c2 04` vs `e8 00 00 00 00 83`; `21`: `04 00 90 90 90 90` vs `83 c4 08 c2 04 00` | `call 0x5044c0; call 0x5044c0; ret 4` / `push ecx; call 0x15; add esp, 8` | 调用形 | generator |
| 26 | `??0PalScriptMgr@@QAE@XZ` | `0x00431e60` | 5 | `0`: `e8 0b 00 00 00 e9` vs `6a ff 68 00 00 00`; `1`: `0b 00 00 00 e9 16` vs `ff 68 00 00 00 00`; `2`: `00 00 00 e9 16 00` vs `68 00 00 00 00 64` | `call 0x431e70; call 0x431e70; call 0x431e70` / `push -1; push -1; push 0` | 结构差异 | generator |
| 27 | `??0ScreenEffect@@QAE@XZ` | `0x004bdf10` | 5 | `4`: `89 48 04 c7 00 f0` vs `c7 00 00 00 00 00`; `5`: `48 04 c7 00 f0 f4` vs `00 00 00 00 00 89`; `10`: `f4 56 00 c7 40 08` vs `89 48 04 c7 40 08` | `mov dword ptr [eax + 4], ecx; mov dword ptr [eax + 4], ecx; mov dword ptr [eax], 0x56f4f0` / `mov dword ptr [eax], 0; mov dword ptr [eax], 0; mov dword ptr [eax + 4], ecx` | 结构差异 | generator |
| 28 | `??1CCBPanelSlot@@UAE@XZ` | `0x004431d0` | 5 | `6`: `e9 a5 fc ff ff 90` vs `c3 90 90 90 90 90`; `7`: `a5 fc ff ff 90 90` vs `90 90 90 90 90 90`; `8`: `fc ff ff 90 90 90` vs `90 90 90 90 90 90` | `jmp 0x442e80; jmp 0x442e80; jmp 0x442e80` / `ret; nop; nop` | 结构差异 | generator |
| 29 | `??1RoleSystem@@UAE@XZ` | `0x00420930` | 5 | `0`: `c7 01 f0 aa 56 00` vs `6a ff 68 00 00 00`; `1`: `01 f0 aa 56 00 e9` vs `ff 68 00 00 00 00`; `2`: `f0 aa 56 00 e9 55` vs `68 00 00 00 00 64` | `mov dword ptr [ecx], 0x56aaf0; mov dword ptr [ecx], 0x56aaf0; mov dword ptr [ecx], 0x56aaf0` / `push -1; push -1; push 0` | 结构差异 | generator |
| 30 | `??1SceneObjParam@@UAE@XZ` | `0x00533da0` | 5 | `6`: `e9 e5 82 ee ff 90` vs `c3 90 90 90 90 90`; `7`: `e5 82 ee ff 90 90` vs `90 90 90 90 90 90`; `8`: `82 ee ff 90 90 90` vs `90 90 90 90 90 90` | `jmp 0x41c090; jmp 0x41c090; jmp 0x41c090` / `ret; nop; nop` | 结构差异 | generator |
| 31 | `?ClearColors@RoleSystem@@QAEPAHPAD@Z` | `0x0041bd40` | 5 | `37`: `48 24 89 48 28 89` vs `0d 00 00 00 00 89`; `44`: `2c c2 04 00 53 55` vs `28 89 48 2c c2 04`; `45`: `c2 04 00 53 55 8b` vs `89 48 2c c2 04 00` | `mov dword ptr [eax + 0x24], ecx; mov dword ptr [eax + 0x2c], ecx; ret 4` / `mov dword ptr [0], ecx; mov dword ptr [eax + 0x28], ecx; mov dword ptr [eax + 0x2c], ecx` | 结构差异 | generator |
| 32 | `?CreateEffect@CEffectSystem@@QAEHXZ` | `0x004c6340` | 5 | `0`: `a1 64 f8 56 00 a3` vs `b8 00 00 40 41 a3`; `1`: `64 f8 56 00 a3 7c` vs `00 00 40 41 a3 00`; `2`: `f8 56 00 a3 7c 99` vs `00 40 41 a3 00 00` | `mov eax, dword ptr [0x56f864]; mov eax, dword ptr [0x56f864]; mov eax, dword ptr [0x56f864]` / `mov eax, 0x41400000; mov eax, 0x41400000; mov eax, 0x41400000` | 结构差异 | generator |
| 33 | `?GetSlotType@CCBRoleState@@QAEHH@Z` | `0x004fa700` | 5 | `18`: `05 00 00 00 c2 04` vs `02 00 00 00 c2 04`; `26`: `01 00 00 00 c2 04` vs `04 00 00 00 c2 04`; `34`: `02 00 00 00 c2 04` vs `05 00 00 00 c2 04` | `mov eax, 5; mov eax, 1; mov eax, 2` / `mov eax, 2; mov eax, 4; mov eax, 5` | 立即数 | generator |
| 34 | `?GetStatus@CCBStage@@QAEHH@Z` | `0x0050a520` | 5 | `27`: `d9 86 70 01 00 00` vs `5e c2 04 00 90`; `28`: `86 70 01 00 00 d8` vs `c2 04 00 90`; `29`: `70 01 00 00 d8 0d` vs `04 00 90` | `fld dword ptr [esi + 0x170]; fld dword ptr [esi + 0x170]; fld dword ptr [esi + 0x170]` / `pop esi; ret 4; ret 4` | 结构差异 | unfixable |
| 35 | `?Init@CEffectSystem@@QAE_NXZ` | `0x004c6280` | 5 | `0`: `e9 eb fa ff ff 90` vs `51 8b 01 6a 00 ff`; `1`: `eb fa ff ff 90 90` vs `8b 01 6a 00 ff 10`; `2`: `fa ff ff 90 90 90` vs `01 6a 00 ff 10 8a` | `jmp 0x4c5d70; jmp 0x4c5d70; jmp 0x4c5d70` / `push ecx; mov eax, dword ptr [ecx]; mov eax, dword ptr [ecx]` | 结构差异 | generator |
| 36 | `?LerpToTarget@CCBStageCam@@QAEDXZ` | `0x004e7b50` | 5 | `2`: `74 1f 00 00 83 c8` vs `7c 1f 00 00 83 c8`; `21`: `78 1f 00 00 0f 84` vs `80 1f 00 00 0f 84`; `464`: `84 c0 5f 5e 75 37` vs `85 c0 5f 5e 75 37` | `mov edx, dword ptr [ecx + 0x1f74]; cmp dword ptr [ecx + 0x1f78], eax; test al, al` / `mov edx, dword ptr [ecx + 0x1f7c]; cmp dword ptr [ecx + 0x1f80], eax; test eax, eax` | 偏移 | annotation |
| 37 | `?LoadScene@CCBStageScene@@QAE_NXZ` | `0x00511c40` | 5 | `0`: `e9 0b 00 00 00 90` vs `51 8a 44 24 03 c7`; `1`: `0b 00 00 00 90 90` vs `8a 44 24 03 c7 05`; `2`: `00 00 00 90 90 90` vs `44 24 03 c7 05 74` | `jmp 0x511c50; jmp 0x511c50; jmp 0x511c50` / `push ecx; mov al, byte ptr [esp + 3]; mov al, byte ptr [esp + 3]` | 结构差异 | unfixable |
| 38 | `?Op_Get_Appr@PalScript@@QAEXXZ` | `0x00437c20` | 5 | `0`: `6a 00 e8 c9 f3 fc` vs `e9 00 00 00 00 90`; `5`: `fc ff 59 c3 90 90` vs `90 90 90 90 90 90`; `6`: `ff 59 c3 90 90 90` vs `90 90 90 90 90 90` | `push 0; call 0x406ff0; call 0x406ff0` / `jmp 5; nop; nop` | 结构差异 | generator |
| 39 | `?QueryState@Actor@@QAEHH@Z` | `0x00536fb0` | 5 | `1`: `49 10 8b 01 ff 60` vs `41 10 8b 54 24 04`; `4`: `01 ff 60 14 90 90` vs `54 24 04 52 50 8b`; `5`: `ff 60 14 90 90 90` vs `24 04 52 50 8b 08` | `mov ecx, dword ptr [ecx + 0x10]; mov eax, dword ptr [ecx]; jmp dword ptr [eax + 0x14]` / `mov eax, dword ptr [ecx + 0x10]; mov edx, dword ptr [esp + 4]; mov edx, dword ptr [esp + 4]` | 结构差异 | generator |
| 40 | `?SetColor@RenderTarget@@QAEXEEE@Z` | `0x004b4850` | 5 | `38`: `c1 e2 04 8b fa d9` vs `8b fa c1 e7 04 d9`; `39`: `e2 04 8b fa d9 87` vs `fa c1 e7 04 d9 87`; `40`: `04 8b fa d9 87 68` vs `c1 e7 04 d9 87 00` | `shl edx, 4; shl edx, 4; shl edx, 4` / `mov edi, edx; mov edi, edx; shl edi, 4` | 寄存器序 | generator |

## 4. 三修层

### 4.1 annotation（3）

- #2 `?CheckRoleStatus@CCBRoleState@@QAEHH@Z`：structs/CCBRoleState.json methods["0x004fa540"].sig_model.params（现1参 roleIdx；原 RET `c2 10 00`=4参 ⇒ 补3参，编译现 ret4）
- #7 `?GetCmdData@CCBSystem@@QAEPADH@Z`：structs/CCBSystem.json methods["0x004db750"].sig_model.params（现1参 idx；原 RET `c2 10 00`=4参 ⇒ 补3参，编译现 ret4）
- #36 `?LerpToTarget@CCBStageCam@@QAEDXZ`：structs/CCBStageCam.json m_Task[13].fp[1]/fp[2]（无 0x1f74 键；用真实成员路径；编译整体 +8）

### 4.2 generator（32）

- #6 未证：`PalScript.json` 无 0x200/0x240 键；decomp 实际走 `m_RoleSlotArray.role_slot_alias_view.m_unk_0x78/0x7c/0x80`，且 0x18C+0x78=0x204≠原 0x200，先解 0x18C 前布局。
- #31 为 codegen 丢基址（编译 `mov ds:0,ecx`），不是 annotation 偏移。
- `bool_return_width`：3 条；触发：原 xor al,al/mov al,1，编译 xor eax,eax/mov eax,1
- `switch_case_value_order`：2 条；触发：switch 各 case 的立即数/返回常量顺序错位
- `tail_call_vs_jmp`：2 条；触发：原 e9 rel32 尾调，编译为 call+ret 或 call+add esp
- `global_addr_vs_const`：2 条；触发：原 mov eax,ds:[VA] / mov [ecx],imm，编译替换为常量或 [0]
- `fpu_copy_elided`：2 条；触发：原 fld/fstp 浮点拷贝，编译为整数 mov
- `arg_eval_order`：2 条；触发：同一调用各实参的 push/mov 顺序交换
- `dtor_tail_shape`：2 条；触发：dtor 原 jmp 基类 dtor，编译改为 ret/nop
- `roleslot_union_base_shift`：1 条；触发：union role_slot_alias_view 相对偏移/基址整体 +0x40（0x18C 前布局偏），当前无 0x200 键
- `import_singleton_shape`：1 条；触发：原 mov ecx,imm; jmp ds:[IAT]，编译 push ecx; mov ecx,0; call
- `loop_reg_order`：1 条；触发：同一循环内两条独立步进（inc/add）顺序交换
- `memcpy_placement`：1 条；触发：rep movsb 与全局 store 的先后交换
- `stack_accessor_shape`：1 条；触发：原 pop eax/ret 4，编译 push ecx/mov eax,[esp]
- `this_offset_load_missing`：1 条；触发：原 mov eax,[ecx±disp]，编译无该 load
- `global_init_elided`：1 条；触发：原写全局 VA，编译退化为 0/立即数
- `reg_alloc_order`：1 条；触发：同 opcode 同操作数次序，仅寄存器分配不同
- `call_arg_shape`：1 条；触发：调用点 push/参数顺序或 ret 形变化
- `ctor_exception_frame`：1 条；触发：MSVC SEH prolog（push -1/push 0/fs:0）与 vtable 写序
- `ctor_vtable_order`：1 条；触发：ctor 内 vtable/字段写序交换
- `dtor_exception_frame`：1 条；触发：dtor 的 SEH/unwind 帧与 vtable 写序
- `lost_base_global_store`：1 条；触发：编译把 [eax+disp] store 退化为 mov ds:0,ecx（丢基址）
- `ctor_tail_shape`：1 条；触发：ctor 原 jmp 基类 ctor，编译改为 push/mov 体
- `placeholder_call`：1 条；触发：原 push/call/pop，编译 jmp/nop 占位
- `virtual_call_elided`：1 条；触发：原 jmp ds:[eax+off] 虚调用，编译只留参数装载
- `shl_reg_order`：1 条；触发：同 shl 指令，edx/edi 寄存器分配不同

### 4.3 unfixable（5）

- #16 `?KeyPressed@CCBControlWindow@@QAEXXZ`：原体 4B 读 [ecx+0x7c] 后 ret；编译体只有 ret/nop，体缺失
- #22 `?ScriptPoolPage_Manage@ScriptPoolPage@@QAEHH@Z`：原 RET `c2 04 00`=1参；编译尾部 `mov eax,[esp+8]` 后直接落到函数尾（无 ret），签名/控制流不匹配，不按注解加参
- #24 `?ShowAIWindow@CCBUI@@QAEXH@Z`：compiled_len 33 > size 32，多编出 ret4；输出更长，体不匹配
- #34 `?GetStatus@CCBStage@@QAEHH@Z`：compiled_len 52 > size 32，原体被截短；输出更长，体不匹配
- #37 `?LoadScene@CCBStageScene@@QAE_NXZ`：原 jmp 0x511c50 尾调；编译 push ecx/mov al,[esp+3]/... 错误体，不是 whitelist 形

## 5. 与下一批

- 前 80 条见 `previous_80`，本批 0 重叠。
- 下一批从 n_diff=5 剩余条目继续；本表不把“输出更长/体缺失”硬塞给 annotation。
