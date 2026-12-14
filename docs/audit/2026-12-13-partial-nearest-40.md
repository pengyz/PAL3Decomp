# partial 最近 40 个函数差异分类与修层判定
> 只读。人口来自 `data/status/s4_diff_detail.json`（mtime **2026-12-13 21:26:07**，2708 个有 diff 的函数）；排序 `n_diff` 升序、同值按符号名。`data/status/s4_baseline.json` 的 `partial=2715`，差 7 条未进 detail，本文按 detail 2708 报，不混用。
## 0. 结论

40 条 = **n_diff=1 的全部 23 条 + n_diff=2 的前 17 条**，不是挑过的样本。修层汇总：**注解可修 5 / 生成器族修 29 / 不可修 6**；差异类型：结构差异 16、偏移 5、调用形 8、比较符 5、寄存器序 3、其它 2、立即数 1。
## 1. 判定规则

- 七类固定：立即数 / 偏移 / 寄存器序 / 比较符 / 调用形 / 结构差异 / 其它；“其它”在表内说明。
- 字节列：`原` 来自 `original/PAL3.exe` 的 PE 节映射；`编译` 来自 `/tmp/pal3_probe/*.obj` 的 `.text` 原始字节；`<缺>` 表示编译体短于 `size`。
- 指令列用 capstone 反汇编 diff 起点，原/编各一条；字节与指令都按当前 `s4_diff_detail` 的 diff offset 取，避免用 4 字节猜类型。
- 修层只写三值：`annotation`（具体 json/字段）、`generator`（族名）、`unfixable`（机器判据）。没有把“看起来像”写进字节列。
## 2. 40 条逐条表

| # | 函数 | VA | diff | 原字节 vs 编译字节（offset） | 原指令 / 编译指令 | 类型 | 修层 |
|---:|---|---|---:|---|---|---|---|
| 1 | `?AudioFadeOut@gbBinkVideo@@QAEXXZ` | `0x0053ea60` | 1 | `5`: `76 16 8b 41` vs `74 16 8b 41` | `jbe 0x53ea7d` / `je 0x1d` | 比较符 | generator |
| 2 | `?Cleanup@CCBSystem@@QAEHPAXD@Z` | `0x00515df0` | 1 | `28`: `04 00 90 90` vs `<缺>` | `ret 4` / `(缺)` | 结构差异 | generator |
| 3 | `?Copy@Array@@SAPAXPAX@Z` | `0x00411240` | 1 | `11`: `08 8b 11 89` vs `04 8b 11 89` | `mov ecx, dword ptr [esp + 8]` / `mov ecx, dword ptr [esp + 4]` | 调用形 | annotation |
| 4 | `?CopyIfValid@Actor@@QAEPADPAD0PBX@Z` | `0x0053afe0` | 1 | `6`: `76 25 53 8b` vs `74 25 53 8b` | `jbe 0x53b00d` / `je 0x2d` | 比较符 | generator |
| 5 | `?CreatePreview@CCBStage@@SAXM@Z` | `0x004e05b0` | 1 | `70`: `d8 0d f8 95` vs `dc 0d` | `fmul dword ptr [0x17a95f8]` / `(未反汇编)` | 其它（FPU 操作码 fmul vs fsub） | generator |
| 6 | `?CreateTrack@C2DSpark@@QAEXHH@Z` | `0x004d5f20` | 1 | `21`: `04 00 90 90` vs `08 00` | `ret 4` / `ret 8` | 结构差异 | generator |
| 7 | `?FormatSectionPath@Config@@QAEXPAD0@Z` | `0x0042fdc0` | 1 | `25`: `04 00 90 90` vs `08 00` | `ret 4` / `ret 8` | 结构差异 | generator |
| 8 | `?GetActiveTaskCount@CCBStage@@QAEHXZ` | `0x004d1ef0` | 1 | `24`: `32 04 8b 71` vs `16 04 8b 71` | `mov byte ptr [edx + esi + 4], bl` / `mov byte ptr [esi + edx + 4], bl` | 立即数 | generator |
| 9 | `?GetFontColor@RoleSystem@@QAEIU_iobuf@@@Z` | `0x00421f20` | 1 | `65`: `04 00 90 90` vs `<缺>` | `ret 4` / `(缺)` | 结构差异 | generator |
| 10 | `?GetSelected@RoleStatePanel@@QAEHXZ` | `0x004a4890` | 1 | `11`: `0a 69 01 00` vs `11 69 01 00` | `mov bl, byte ptr [edx + ecx + 0x169]` / `mov bl, byte ptr [ecx + edx + 0x169]` | 寄存器序 | generator |
| 11 | `?Method_DB10@Actor@@QAEXH@Z` | `0x0053db10` | 1 | `5`: `e9 d6 f8 ff` vs `e8 00 00 00` | `jmp 0x53d3f0` / `call 0xa` | 调用形 | generator |
| 12 | `?OnMessage@RoleCameraCtrl@@UAEHHIH@Z` | `0x00450c60` | 1 | `12`: `81 08 01 00` vs `05 00 00 00` | `mov dword ptr [ecx + 0x108], 0` / `mov dword ptr [0], 0` | 结构差异 | generator |
| 13 | `?OpenSCE@PalScriptMgr@@QAEXXZ` | `0x00431eb0` | 1 | `5`: `e9 16 00 00` vs `68 00 00 00` | `jmp 0x431ed0` / `push 0` | 调用形 | generator |
| 14 | `?PassThrough@ScriptSystem@@QAEHGHH@Z` | `0x0040cbd0` | 1 | `35`: `c3 90 90 90` vs `c2` | `ret` / `(未反汇编)` | 结构差异 | generator |
| 15 | `?ProcAI@CCBSystem@@QAEXM@Z` | `0x00513600` | 1 | `20`: `4c 01 00 00` vs `50 01 00 00` | `mov dword ptr [ecx + 0x14c], edx` / `mov dword ptr [ecx + 0x150], edx` | 偏移 | unfixable |
| 16 | `?ProcCoAttack@CCBSystem@@QAEHPAXD@Z` | `0x00512d40` | 1 | `28`: `04 00 90 90` vs `<缺>` | `ret 4` / `(缺)` | 结构差异 | generator |
| 17 | `?ReadINIInt@Config@@QAEHPAD0@Z` | `0x0042fda0` | 1 | `17`: `c3 90 90 90` vs `c2` | `ret` / `(未反汇编)` | 结构差异 | generator |
| 18 | `?SaveRolePos@CCBStageScene@@QAE_NXZ` | `0x00511c90` | 1 | `0`: `e9 0b 00 00` vs `e8 00 00 00` | `jmp 0x511ca0` / `call 5` | 调用形 | generator |
| 19 | `?ScaleValue@RoleSystem@@QAEHHPAH0@Z` | `0x00532960` | 1 | `48`: `c3 90 90 90` vs `<缺>` | `ret` / `(缺)` | 结构差异 | generator |
| 20 | `?SetAlive@CCBStage@@QAEX_N@Z` | `0x00509130` | 1 | `0`: `e9 0b 00 00` vs `e8 00 00 00` | `jmp 0x509140` / `call 5` | 调用形 | generator |
| 21 | `?SetRenderParam@CEffect@@QAEHH@Z` | `0x004bb190` | 1 | `51`: `7c e7 8b 86` vs `72 e7 8b 86` | `jl 0x4bb1ac` / `jb 0x1c` | 比较符 | generator |
| 22 | `?SetVideoRegions@Actor@@QAEXHIH@Z` | `0x0053af70` | 1 | `7`: `76 1f 53 8b` vs `74 1f 53 8b` | `jbe 0x53af98` / `je 0x28` | 比较符 | generator |
| 23 | `?UpdateWait@PalScriptIdleObj@@QAEHPBXI@Z` | `0x00453c00` | 1 | `149`: `0b 00 5d 5b` vs `19 00 5d 5b` | `mov byte ptr [ebx + ecx], 0` / `mov byte ptr [ecx + ebx], 0` | 寄存器序 | generator |
| 24 | `??0Object3D@@QAE@XZ` | `0x0047cb70` | 2 | `15`: `5e c3 90 90` vs `8b c6`; `16`: `c3 90 90 90` vs `c6` | `pop esi; ret` / `mov eax, esi; mov eax, esi` | 结构差异 | unfixable |
| 25 | `??1UILBColumn@@QAE@XZ` | `0x0043dcb0` | 2 | `0`: `e9 0b 00 00` vs `c7 05 00 00`; `1`: `0b 00 00 00` vs `05 00 00 00` | `jmp 0x43dcc0; jmp 0x43dcc0` / `(未反汇编); (未反汇编)` | 结构差异 | unfixable |
| 26 | `?CleanupStatic@Actor@@QAEXH@Z` | `0x004b7260` | 2 | `0`: `b9 70 6f de` vs `68 00 00 00`; `5`: `e9 46 fe ff` vs `e8 00 00 00` | `mov ecx, 0xde6f70; jmp 0x4b70b0` / `push 0; call 0xa` | 结构差异 | generator |
| 27 | `?ClearFloatParams@PalScript@@QAEXXZ` | `0x004381b0` | 2 | `30`: `c7 01 c0 a9` vs `c3 90`; `31`: `01 c0 a9 56` vs `90` | `mov dword ptr [ecx], 0x56a9c0; mov dword ptr [ecx], 0x56a9c0` / `ret; nop` | 结构差异 | generator |
| 28 | `?CountActiveParticles@UIParticle@@QAEPAHPAH@Z` | `0x00529400` | 2 | `57`: `7c df 5f 5e` vs `<缺>`; `61`: `c3 90 90 8b` vs `<缺>` | `jl 0x52941a; ret` / `(缺); (缺)` | 结构差异 | unfixable |
| 29 | `?Create@CEffMgr@@QAEPAV1@HHH@Z` | `0x004cda10` | 2 | `134`: `16 89 46 14` vs `0e 89 46 14`; `145`: `8a c8 00 00` vs `89 c8 00 00` | `mov edx, dword ptr [esi]; mov ecx, dword ptr [edx + 0xc8]` / `mov ecx, dword ptr [esi]; mov ecx, dword ptr [ecx + 0xc8]` | 寄存器序 | generator |
| 30 | `?DestroyEffects@CEffectSystem@@QAEXXZ` | `0x004c5840` | 2 | `0`: `e9 cb 00 00` vs `51 e8 00 00`; `1`: `cb 00 00 00` vs `e8 00 00 00` | `jmp 0x4c5910; jmp 0x4c5910` / `push ecx; (未反汇编)` | 调用形 | generator |
| 31 | `?EndSceneGraph@RenderTarget3@@QAEXXZ` | `0x004b67b0` | 2 | `41`: `ff 25 88 a5` vs `e9 00 00 00`; `46`: `00 90 51 8b` vs `90` | `jmp dword ptr [0x56a588]; jmp dword ptr [0x56a588]` / `jmp 0x2e; nop` | 调用形 | generator |
| 32 | `?GDB_LoadFile@PAL_GDB@@QAE_NXZ` | `0x00479040` | 2 | `1`: `81 84 00 00` vs `91 84 00 00`; `6`: `c3 90 90 90` vs `33` | `mov eax, dword ptr [ecx + 0x84]; ret` / `mov edx, dword ptr [ecx + 0x84]; (未反汇编)` | 其它（操作码/返回都不同） | unfixable |
| 33 | `?GetActionByIndex@RoleSystem@@QAEHH@Z` | `0x00414e30` | 2 | `3`: `08 8b 54 24` vs `04 8b 54 24`; `23`: `08 00 90 90` vs `04 00` | `mov eax, dword ptr [esp + 8]; ret 8` / `mov eax, dword ptr [esp + 4]; ret 4` | 偏移 | annotation |
| 34 | `?GetMode@UIGameFrm@@QAEHXZ` | `0x0044ff60` | 2 | `2`: `cc 38 00 00` vs `0c 39 00 00`; `3`: `38 00 00 c3` vs `39 00 00 c3` | `mov eax, dword ptr [ecx + 0x38cc]; mov eax, dword ptr [ecx + 0x38cc]` / `mov eax, dword ptr [ecx + 0x390c]; mov eax, dword ptr [ecx + 0x390c]` | 偏移 | annotation |
| 35 | `?GetRoleExp@CCBRoleState@@QAEHH@Z` | `0x004f39f0` | 2 | `27`: `10 8d 0c b9` vs `<缺>`; `54`: `08 00 90 90` vs `<缺>` | `mov esi, dword ptr [esp + 0x10]; ret 8` / `(缺); (缺)` | 结构差异 | generator |
| 36 | `?GetRoleLevel@CCBRoleState@@QAEHH@Z` | `0x004f39a0` | 2 | `8`: `0c 57 8d 14` vs `08 57 8d 14`; `72`: `08 00 90 90` vs `<缺>` | `mov esi, dword ptr [esp + 0xc]; ret 8` / `mov esi, dword ptr [esp + 8]; (缺)` | 偏移 | annotation |
| 37 | `?GetScriptBufferAddr@PalScript@@QAEHXZ` | `0x00523e70` | 2 | `2`: `cc 06 00 00` vs `0c 07 00 00`; `3`: `06 00 00 05` vs `07 00 00 05` | `mov eax, dword ptr [ecx + 0x6cc]; mov eax, dword ptr [ecx + 0x6cc]` / `mov eax, dword ptr [ecx + 0x70c]; mov eax, dword ptr [ecx + 0x70c]` | 偏移 | annotation |
| 38 | `?GetVertexBuf@NavFaceLayer@@QAEPAUgbVec3D@@XZ` | `0x00452560` | 2 | `0`: `e9 0b 00 00` vs `51 e8 00 00`; `1`: `0b 00 00 00` vs `e8 00 00 00` | `jmp 0x452570; jmp 0x452570` / `push ecx; (未反汇编)` | 调用形 | generator |
| 39 | `?Get_result@PalScriptMgr@@QAEPAHXZ` | `0x0041bde0` | 2 | `10`: `48 08 89 48` vs `0d 00 00 00`; `15`: `c3 8a 0d 8e` vs `89` | `mov dword ptr [eax + 8], ecx; ret` / `mov dword ptr [0], ecx; (未反汇编)` | 结构差异 | unfixable |
| 40 | `?HandleControlCmd@Combat@@QAEEH@Z` | `0x004f4820` | 2 | `122`: `84 c0 75 17` vs `3a c3 75 17`; `123`: `c0 75 17 38` vs `c3 75 17 38` | `test al, al; test al, al` / `cmp al, bl; cmp al, bl` | 比较符 | generator |

## 3. 三类修层清单

### 3.1 annotation（5）

- #3 `?Copy@Array@@SAPAXPAX@Z`：structs/Array.json methods["0x00411240"].sig_model.params（补第二参，让编译器读 [esp+8]，不要改成 [esp+4]）
- #33 `?GetActionByIndex@RoleSystem@@QAEHH@Z`：structs/RoleSystem.json methods["0x00414e30"].sig_model.params（补第2个参数，让编译器读 [esp+8] 并 ret 8；不是把 1 参减成 0 参）
- #34 `?GetMode@UIGameFrm@@QAEHXZ`：structs/UIGameFrm.json 检查 0x38cc 之前的成员布局差 0x40；不要改 0x38cc，也不要改成 0x390c；若调整 binary_size/偏移，按四道门回归
- #36 `?GetRoleLevel@CCBRoleState@@QAEHH@Z`：structs/CCBRoleState.json methods["0x004f39a0"].sig_model.params（补第2个参数，让编译器读 [esp+0xc] 并 ret 8；不是把 1 参减成 0 参）
- #37 `?GetScriptBufferAddr@PalScript@@QAEHXZ`：structs/PalScript.json 检查 0x6cc 之前的成员布局差 0x40；0x706 不存在，删

### 3.2 generator（29）

- `codegen_tail_or_ret`：12 条
- `tail_call_or_import`：7 条
- `signed_jcc`：5 条
- `sib_base_index_swap`：2 条
- `fpu_opcode`：1 条
- `immediate_operand`：1 条
- `reg_alloc_order`：1 条

### 3.3 unfixable（6）

- #15 `?ProcAI@CCBSystem@@QAEXM@Z`：0x14c 属 [CCBSystem+0x20] 所指对象，不在 CCBSystem；目标类未定，不能按 CCBSystem 字段修
- #24 `??0Object3D@@QAE@XZ`：原函数 pop esi; ret 返回 esi；编译体 mov eax,esi；返回值/调用方约定，非字段可修
- #25 `??1UILBColumn@@QAE@XZ`：原 jmp 0x43dcc0；编译体 mov ds:0,0x41c00000；目标/体不匹配，ICF/错误折叠
- #28 `?CountActiveParticles@UIParticle@@QAEPAHPAH@Z`：原 jl/ret 尾部；编译体缺尾（compiled_len<size）；输出短于原函数
- #32 `?GDB_LoadFile@PAL_GDB@@QAE_NXZ`：原 81 84…+ret；编译 91 84…+xor eax,eax；操作码/返回均不同
- #39 `?Get_result@PalScriptMgr@@QAEPAHXZ`：原 48 08…+ret；编译 0d 00…+mov [eax+0xc],ecx；目标/体不匹配

## 4. L1 / partial 联动

- 5 条 annotation：合法改动是字段布局/签名；#34/#37 的位移差 0x40 要先查前置成员布局，不能把目标成员改成编译侧偏移；#3 是补第二参，不是把栈参数改成 [esp+4]。
- 29 条 generator：改的是 codegen 族的发射选择（jcc 有符号性、尾调用/返回形、SIB base/index 顺序、寄存器分配、立即数/指令选择），需改生成器后重跑 `match`；不能靠 annotation 硬修。
- 6 条 unfixable：ICF/目标体不匹配/输出短于原函数/返回值约定/目标对象未定；不在本批 L1 主线强修。
- 本表只给「最近 40」首批工单，不代表 partial 全量 2715 的分布。
