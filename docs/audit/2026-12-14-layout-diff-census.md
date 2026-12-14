# partial 120 条布局签名分类与修法落点

生成：2026-12-14；只读普查，仅新增本 doc 与 `data/status/layout_diff_census.json`，未改 annotations / pal3/src，未跑 codegen。

## §0 结论与统计

| 类 | 条数 | 占120 | 一句话 | 优先 |
|---|---:|---:|---|---|
| L1 整体位移 | 18 | 15.0% | 多 disp 同差、其余同构；含单点位移边缘 | P1 |
| L4 常量/rodata 位移 | 10 | 8.3% | 常量表/rodata/全局地址差 | P2 |
| L3 栈帧与参数 | 58 | 48.3% | ret N/esp 取值/栈帧差 | P3 |
| L5 非布局 | 34 | 28.3% | opcode/分支/寄存器/调用形 | P4 |

优先序按「条数 × 单条修复成本低」：**L1（18，含 L1b 5，偏移，annotation）→ L4（10，常量/表，globals）→ L3（58，sig/binary_size）→ L5（34，生成器）；L2=0（不拿容器内位移充数）**。L1 18 = 原 13 条（**可机检 strict 2**：#86(+0x40)、#116(+8)；non-strict 11）+ 5 条 L1b 容器内位移；owner 提到的“strict 6”另 4 条是单侧推断、当前 JSON 无 comp，已标不可机检；#29/#111 是寄存器/短体边缘，单点不满足严格“整体位移”。L1b 的基准是容器元素，不能靠单点改 size 解决，需整段成员表重建。

## §1 人口与抽样

- `data/status/s4_diff_detail.json`：**2712** 条；文件 mtime **2026-12-14T13:53:56**（该 JSON 无 `generated_at` 字段，时间以 mtime 为证）。
- 排序：`n_diff` 升序、symbol 升序、va 升序；取前 **120** 条（119 个唯一 symbol，1 个重复）。
- 抽样 n_diff 分布：`{'1': 23, '2': 27, '3': 20, '4': 35, '5': 15}`；全部为 n_diff 1–5。
- 双侧透明度：**81/120** 行所有 evidence 都有 `comp_ins`；**39 行至少一处 `comp_ins=null`**（如 #1–#9、#11 等）。代表实例 10 条均有双侧；未用原侧冒充双侧。

## §2 五类判定规则

| 类 | 判定规则（操作化） | 不算本类 |
|---|---|---|
| L1 | 改变落在 `[reg+disp]`/`[reg+reg+disp]` 的内存位移字节；其余指令同构；多 disp 差值相同记 `multi_site`，仅 1 处记 `single_site` 边缘；基准是容器元素的位移加子类 `L1b` | 分支/opcode/寄存器/立即数变化 |
| L3 | `ret N`、`[esp+N]`、`sub/add esp`、push/pop 或栈参数位置差 | 仅普通成员 disp |
| L4 | 指令使用常量表/rodata/全局地址（`[0x...]` 或非分支 imm32），且目标可回指 | 分支目标、浮点立即数位型、`0xffffffff` |
| L5 | opcode 极性/分支、调用/尾调、寄存器分配、立即数常量或结构非同构 | 上述 L1–L4 |

## §3 五类代表实例（每类 ≥1，L2=0 说明）

> comp 侧 `[0]`、`jmp N`/`call N` 可能是 COFF 重定位占位；原/编两侧均按原始字节反汇编列出，不补值。

| 类 | 实例 | VA | 原/编指令（≥2 行） |
|---|---|---|---|
| L1 整体位移 | `?FreeLoadBuffer@PalScript@@QAEXXZ` | `0x004319c0` | `mov eax, dword ptr [esi + 0x200]` → `mov eax, dword ptr [esi + 0x240]`<br>`mov dword ptr [esi + 0x200], edi` → `mov dword ptr [esi + 0x240], edi` |
| L1 整体位移 | `?LerpToTarget@CCBStageCam@@QAEDXZ` | `0x004e7b50` | `mov edx, dword ptr [ecx + 0x1f74]` → `mov edx, dword ptr [ecx + 0x1f7c]`<br>`cmp dword ptr [ecx + 0x1f78], eax` → `cmp dword ptr [ecx + 0x1f80], eax` |
| L3 栈帧与参数 | `?GetCmdData@CCBSystem@@QAEPADH@Z` | `0x004db750` | `mov edx, dword ptr [esp + 0xc]` → `mov edx, dword ptr [esp + 4]`<br>`mov ecx, dword ptr [esp + 8]` → `mov ecx, dword ptr [esp + 4]` |
| L3 栈帧与参数 | `?CheckRoleStatus@CCBRoleState@@QAEHH@Z` | `0x004fa540` | `mov ecx, dword ptr [esp + 8]` → `mov ecx, dword ptr [esp + 4]`<br>`mov edx, dword ptr [esp + 0xc]` → `mov edx, dword ptr [esp + 4]` |
| L4 常量/rodata 位移 | `??0OpenNULLFile@@QAE@XZ` | `0x00401f90` | 先核 comp 侧丢全局访问（[eax] vs orig [0x56a598]），再查 globals @0x56a598；若 comp 已丢则不需 globals 改点 |
| L4 常量/rodata 位移 | `?Destroy@CCBStageEffect@@QAE_NXZ` | `0x00509060` | 先核 comp 侧丢全局访问（test al/al vs orig [0x17abc64]），再查 globals @0x17abc64；若 comp 已丢则不需 globals 改点 |
| L5 非布局 | `??0CCBPanelSlot@@QAE@XZ` | `0x00443190` | `call 0x442e10` → `mov dword ptr [esi], 0`<br>`mov dword ptr [esi], 0x56ae2c` → `call 0xe` |
| L5 非布局 | `?BeginMultiPassRender@EffMultiPassNode@@UAEXD@Z` | `0x004c3400` | `sub ecx, 0xc` → `add ecx, -0xc`<br>`jmp 0x4c2870` → `call 8` |

> **L2=0**：120 条抽样内无 `lea reg,[reg*S]` 步长或上界/容量立即数差异。按 owner seq6，空类不凑代表实例；容器内位移已归 L1b 5 条。#10 GetSelected 的 SIB 交换归 L5。

## §4 120 条主表

| # | symbol | VA | n_diff | 主类 | 次类/mode | 修法落点 |
|---:|---|---|---:|---|---|---|
| 1 | `?AudioFadeOut@gbBinkVideo@@QAEXXZ` | `0x0053ea60` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 2 | `?Cleanup@CCBSystem@@QAEHPAXD@Z` | `0x00515df0` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 3 | `?Copy@Array@@SAPAXPAX@Z` | `0x00411240` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 4 | `?CopyIfValid@Actor@@QAEPADPAD0PBX@Z` | `0x0053afe0` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 5 | `?CreatePreview@CCBStage@@SAXM@Z` | `0x004e05b0` | 1 | L4 |  | 查常量表/globals @0x17a95f8；无可写条目则归 UDT |
| 6 | `?CreateTrack@C2DSpark@@QAEXHH@Z` | `0x004d5f20` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 7 | `?FormatSectionPath@Config@@QAEXPAD0@Z` | `0x0042fdc0` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 8 | `?GetActiveTaskCount@CCBStage@@QAEHXZ` | `0x004d1ef0` | 1 | L1 | single_site | 查该函数 this 的成员偏移 |
| 9 | `?GetFontColor@RoleSystem@@QAEIU_iobuf@@@Z` | `0x00421f20` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 10 | `?GetSelected@RoleStatePanel@@QAEHXZ` | `0x004a4890` | 1 | L5 |  | SIB base/index 交换（`[edx+ecx+0x169]` vs `[ecx+edx+0x169]`），地址相同，非布局；删数组处方 |
| 11 | `?Method_DB10@Actor@@QAEXH@Z` | `0x0053db10` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 12 | `?OnMessage@RoleCameraCtrl@@UAEHHIH@Z` | `0x00450c60` | 1 | L1 | single_site | RoleCameraCtrl.0x108（以 ecx 为基址）；先核 known_members/UDT，再改偏移 |
| 13 | `?OpenSCE@PalScriptMgr@@QAEXXZ` | `0x00431eb0` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 14 | `?PassThrough@ScriptSystem@@QAEHGHH@Z` | `0x0040cbd0` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 15 | `?ProcAI@CCBSystem@@QAEXM@Z` | `0x00513600` | 1 | L1 | single_site | CCBSystem.0x14c（以 ecx 为基址）；先核 known_members/UDT，再改偏移 |
| 16 | `?ProcCoAttack@CCBSystem@@QAEHPAXD@Z` | `0x00512d40` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 17 | `?ReadINIInt@Config@@QAEHPAD0@Z` | `0x0042fda0` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 18 | `?SaveRolePos@CCBStageScene@@QAE_NXZ` | `0x00511c90` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 19 | `?ScaleValue@RoleSystem@@QAEHHPAH0@Z` | `0x00532960` | 1 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 20 | `?SetAlive@CCBStage@@QAEX_N@Z` | `0x00509130` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 21 | `?SetRenderParam@CEffect@@QAEHH@Z` | `0x004bb190` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 22 | `?SetVideoRegions@Actor@@QAEXHIH@Z` | `0x0053af70` | 1 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 23 | `?UpdateWait@PalScriptIdleObj@@QAEHPBXI@Z` | `0x00453c00` | 1 | L1 | single_site | 查该函数 this 的成员偏移 |
| 24 | `??0Object3D@@QAE@XZ` | `0x0047cb70` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 25 | `??1UILBColumn@@QAE@XZ` | `0x0043dcb0` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 26 | `?CleanupStatic@Actor@@QAEXH@Z` | `0x004b7260` | 2 | L4 |  | 查常量表/globals @0xde6f70；无可写条目则归 UDT |
| 27 | `?ClearFloatParams@PalScript@@QAEXXZ` | `0x004381b0` | 2 | L4 |  | 查常量表/globals @0x56a9c0；无可写条目则归 UDT |
| 28 | `?CountActiveParticles@UIParticle@@QAEPAHPAH@Z` | `0x00529400` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 29 | `?Create@CEffMgr@@QAEPAV1@HHH@Z` | `0x004cda10` | 2 | L1 | multi_site | CEffMgr.0xc8（以 edx 为基址）；先核 known_members/UDT，再改偏移 |
| 30 | `?DestroyEffects@CEffectSystem@@QAEXXZ` | `0x004c5840` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 31 | `?EndSceneGraph@RenderTarget3@@QAEXXZ` | `0x004b67b0` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 32 | `?GDB_LoadFile@PAL_GDB@@QAE_NXZ` | `0x00479040` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 33 | `?GetActionByIndex@RoleSystem@@QAEHH@Z` | `0x00414e30` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 34 | `?GetMode@UIGameFrm@@QAEHXZ` | `0x0044ff60` | 2 | L1 | L1b | compiled 0x390c 落 UIGameFrm.m_aEmotesBytes 容器；original 0x38cc 是 m_nSceneTransition；按 L1b 容器内位移记，查+0x40前置布局，不改成0x390c |
| 35 | `?GetRoleExp@CCBRoleState@@QAEHH@Z` | `0x004f39f0` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 36 | `?GetRoleLevel@CCBRoleState@@QAEHH@Z` | `0x004f39a0` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 37 | `?GetScriptBufferAddr@PalScript@@QAEHXZ` | `0x00523e70` | 2 | L1 | L1b | PalScript::m_szDialog2；0x6cc/0x70c在字符串数组内 |
| 38 | `?GetVertexBuf@NavFaceLayer@@QAEPAUgbVec3D@@XZ` | `0x00452560` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 39 | `?Get_result@PalScriptMgr@@QAEPAHXZ` | `0x0041bde0` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 40 | `?HandleControlCmd@Combat@@QAEEH@Z` | `0x004f4820` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 41 | `?OnDeviceLost@RenderTarget@@QAEXH@Z` | `0x004bdc10` | 2 | L1 | single_site | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 42 | `?Op_RoleFaceRoleEx@PalScript@@QAEDXZ` | `0x004365c0` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 43 | `?Op_RoleTurnFaceAEx@PalScript@@QAEDXZ` | `0x004365d0` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 44 | `?ResetAllData@CCBStage@@QAEHXZ` | `0x00504e30` | 2 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 45 | `?RunValueAutomation@CCBAI@@QAEHXZ` | `0x004db350` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 46 | `?SaveLoadState@PalScript@@QAEHXZ` | `0x00431c00` | 2 | L1 | L1b | PalScript::m_RoleSlotArray；0x204/0x208在role-slot union内 |
| 47 | `?SetDefaultSpeedThunk@Actor@@QAEXXZ` | `0x004b72c0` | 2 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 48 | `?SetEquipSlotData@RoleStatePanel@@QAEHXZ` | `0x004a4fc0` | 2 | L1 | L1b | RoleStatePanel::m_par；0x4b2c/0x4df9在m_par[128]内 |
| 49 | `?SetFOVIfValid@CameraCtrl@@QAEHH@Z` | `0x00534dc0` | 2 | L1 | single_site | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 50 | `?Update@CCBStageCam@@QAEHXZ` | `0x005054e0` | 2 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 51 | `??0CCBPanelSlot@@QAE@XZ` | `0x00443190` | 3 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 52 | `??1CEffCylinder@@UAE@XZ` | `0x004c3eb0` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 53 | `?BeginMultiPassRender@EffMultiPassNode@@UAEXD@Z` | `0x004c3400` | 3 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 54 | `?Destroy@CCBStageEffect@@QAE_NXZ` | `0x00509060` | 3 | L4 |  | L4 依据：orig `mov [0x17abc64],eax` 指向常量池/全局，且同函数有 L1 位移；comp 侧已丢（test al/al），先核 comp 丢全局访问，再查 globals @0x17abc64，否则记需 UDT |
| 55 | `?GetActiveAttackCount@CCBControl@@QAEHXZ` | `0x004dc240` | 3 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 56 | `?GetDefaultDist2_thunk@Actor@@QAEHXZ` | `0x00536a60` | 3 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 57 | `?GetDefaultDist_thunk@Actor@@QAEHXZ` | `0x00536240` | 3 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 58 | `?GetEffect@CEffectSystem@@QAEHXZ` | `0x004c6350` | 3 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 59 | `?GetGfxManager@gbLightObj@@QAEPAVgbGfxManager@@H@Z` | `0x0042c6e0` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 60 | `?GetRole@CCBRoleState@@QAEPAXH@Z` | `0x004f2c30` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 61 | `?GetSceneInfo@UISceneMap@@QAEHXZ` | `0x00523e60` | 3 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 62 | `?InvalidateSnapH@PAL3@@QAEXXZ` | `0x004bded0` | 3 | L1 | single_site | 查常量表/globals @0xffffffff；无可写条目则归 UDT |
| 63 | `?IsAddMode@CCBUICtrl@@QAEEXZ` | `0x00469d40` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 64 | `?IsBusy@CCBSystem@@QAE_NH@Z` | `0x004db6a0` | 3 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 65 | `?ProcessInstance@ScreenEffectRingNode@@QAEHXZ` | `0x0052f310` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 66 | `?Render@UICoverFrm@@UAEXXZ` | `0x0052c450` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 67 | `?StopSound3D@PalScript@@QAEXXZ` | `0x0042c700` | 3 | L1 | L1b | 0x36c 落 PalScript.m_RoleSlotArray 容器内（L1b）；0xf4 落 m_bSoundType +0x40（L1）；不是 m_bSlotFlags（#10 的 0x169） |
| 68 | `?StoreParam@Actor@@QAEHHH@Z` | `0x00537510` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 69 | `?Update@CCBStageShadow@@QAEHXZ` | `0x005122e0` | 3 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 70 | `?nullsub@CEffectSystem@@UAEHHH@Z` | `0x004c5e70` | 3 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 71 | `??0OpenNULLFile@@QAE@XZ` | `0x00401f90` | 4 | L4 |  | L4 依据：orig `mov ecx,[0x56a598]` 指向常量池/全局，且同函数有 L1 位移；comp 侧已丢（[eax]），先核 comp 丢全局访问，再查 globals @0x56a598，否则记需 UDT |
| 72 | `??0RenderTargetNode@@QAE@XZ` | `0x004bd830` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 73 | `??1CCBStageShadow@@QAE@XZ` | `0x00511f90` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 74 | `??1CEffectSystem@@UAE@XZ` | `0x004c5d70` | 4 | L4 |  | 查常量表/globals @0x56f824；无可写条目则归 UDT |
| 75 | `??1UITitle_YXXX@@UAE@XZ` | `0x0047e570` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 76 | `??_GCEffCylinder@@UAEPAXI@Z` | `0x004c5810` | 4 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 77 | `??_GCEffModel@@UAEPAXI@Z` | `0x004d0ca0` | 4 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 78 | `??_GCEffModel@@UAEPAXI@Z` | `0x004d3220` | 4 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 79 | `??_GCEffQuad@@UAEPAXI@Z` | `0x004d3230` | 4 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 80 | `?CheckCurRV@PlayerAtt@@QAEXXZ` | `0x0043a690` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 81 | `?CheckDeath@CCBRoleState@@QAEHH@Z` | `0x004fa6a0` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 82 | `?CheckRoleStatus@CCBRoleState@@QAEHH@Z` | `0x004fa540` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 83 | `?CreateEffBink@EffBinkNode@@QAEXPAX@Z` | `0x004c2090` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 84 | `?CreateEffCallBack@EffCallBackNode@@QAEXPAX@Z` | `0x004c3490` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 85 | `?DestroyObj@CCBSystem@@QAEHXZ` | `0x00515e50` | 4 | L4 |  | 查常量表/globals @0x57007c；无可写条目则归 UDT |
| 86 | `?FreeLoadBuffer@PalScript@@QAEXXZ` | `0x004319c0` | 4 | L1 | multi_site | PalScript.0x200（以 esi 为基址）；先核 known_members/UDT，再改偏移 |
| 87 | `?GetCmdData@CCBSystem@@QAEPADH@Z` | `0x004db750` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 88 | `?GetInstance@CPK@@QAEPAV1@XZ` | `0x004ce0d0` | 4 | L4 |  | 查常量表/globals @0xde9cb0；无可写条目则归 UDT |
| 89 | `?GetStageRoleByIdx@CCBStage@@QAEDH@Z` | `0x004fc940` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 90 | `?GetTaskID@CCBStage@@QAEDHH@Z` | `0x004fcbd0` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 91 | `?HasTurnChanged@CCBStage@@QAE_NPAM@Z` | `0x00504460` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 92 | `?Init@CEffgbParticle@@QAEHH@Z` | `0x004c8830` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 93 | `?InitPathState@CameraCtrl@@SAHXZ` | `0x0041ef30` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 94 | `?IsItemConsumable@PAL_GDB@@QAE_NH@Z` | `0x004f69f0` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 95 | `?IsMagicSlotMsg@CCBSystem@@QAE_NH@Z` | `0x004f7050` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 96 | `?KeyPressed@CCBControlWindow@@QAEXXZ` | `0x0051ac30` | 4 | L3 |  | CCBControlWindow.0x7c（以 ecx 为基址）；先核 known_members/UDT，再改偏移 |
| 97 | `?LayoutHandleNav@RoleStatePanel@@QAEHXZ` | `0x004a5a80` | 4 | L1 | single_site | 查常量表/globals @0x2afd4；无可写条目则归 UDT |
| 98 | `?NextRole@MagicUI@@QAEHPAH@Z` | `0x0055cce4` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 99 | `?OnEvent@UICaption@@QAEXH@Z` | `0x004503c0` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 100 | `?OnMessage@CCBSkillWindow@@UAEHHIH@Z` | `0x0051b860` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 101 | `?OpenSceneFile_00401f40@OpenSceneFile@@QAEXXZ` | `0x00401f40` | 4 | L4 |  | 查常量表/globals @0x56a598；无可写条目则归 UDT |
| 102 | `?ScriptPoolPage_Manage@ScriptPoolPage@@QAEHH@Z` | `0x0041d100` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 103 | `?SetNewRole@CCBAI@@QAEPAHXZ` | `0x004d9380` | 4 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 104 | `?ShowAIWindow@CCBUI@@QAEXH@Z` | `0x00519230` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 105 | `?UpdateCamera@CCBStage@@QAEXH@Z` | `0x005044f0` | 4 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 106 | `??0PalScriptMgr@@QAE@XZ` | `0x00431e60` | 5 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 107 | `??0ScreenEffect@@QAE@XZ` | `0x004bdf10` | 5 | L1 | single_site | 查该函数 this 的成员偏移 |
| 108 | `??1CCBPanelSlot@@UAE@XZ` | `0x004431d0` | 5 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 109 | `??1RoleSystem@@UAE@XZ` | `0x00420930` | 5 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 110 | `??1SceneObjParam@@UAE@XZ` | `0x00533da0` | 5 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 111 | `?ClearColors@RoleSystem@@QAEPAHPAD@Z` | `0x0041bd40` | 5 | L1 | multi_site | RoleSystem.0x24（以 eax 为基址）；先核 known_members/UDT，再改偏移 |
| 112 | `?CreateEffect@CEffectSystem@@QAEHXZ` | `0x004c6340` | 5 | L4 |  | L4 依据：orig `mov eax,[0x56f864]` 指向常量池/全局，且同函数有 L1 位移；comp 侧已丢（imm 0x41400000），先核 comp 丢全局访问，再查 globals @0x56f864，否则记需 UDT |
| 113 | `?GetSlotType@CCBRoleState@@QAEHH@Z` | `0x004fa700` | 5 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 114 | `?GetStatus@CCBStage@@QAEHH@Z` | `0x0050a520` | 5 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 115 | `?Init@CEffectSystem@@QAE_NXZ` | `0x004c6280` | 5 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 116 | `?LerpToTarget@CCBStageCam@@QAEDXZ` | `0x004e7b50` | 5 | L1 | multi_site | CCBStageCam.0x1f74（以 ecx 为基址）；先核 known_members/UDT，再改偏移 |
| 117 | `?LoadScene@CCBStageScene@@QAE_NXZ` | `0x00511c40` | 5 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 118 | `?Op_Get_Appr@PalScript@@QAEXXZ` | `0x00437c20` | 5 | L3 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |
| 119 | `?QueryState@Actor@@QAEHH@Z` | `0x00536fb0` | 5 | L3 |  | 对照 ret N 与 esp 参数位置，改 sig_model.params 或类 binary_size |
| 120 | `?SetColor@RenderTarget@@QAEXEEE@Z` | `0x004b4850` | 5 | L5 |  | 非布局：opcode/分支/寄存器分配，转生成器卡 |

## §5 修法落点汇总

- **L2（0）**：120 条无步长/上界/容量差异；不得拿“容器内位移”充数（归 L1b）。
- **L1（18）**：原 13 条可机检 strict 2（#86/#116）/ non-strict 11；`FreeLoadBuffer`/`LerpToTarget` 等严格 multi 先核 `PalScript`/`CCBStageCam` known_members；9 条 single 先按目标 disp 查 UDT；`#29/#111` 是寄存器/短体边缘。另 5 条 L1b（#34/#37/#46/#48/#67）是容器元素基准的位移，需整段成员表重建。
- **L4（10）**：orig `mov reg,imm32` 指向常量池/全局且同函数有 L1 位移；#54/#71/#112 的 comp 侧已丢全局访问（test/[eax]/0x41400000），fix 已先核此再查 globals/table，否则记需 UDT。
- **L3（58）**：`ret N`/`esp` 差先对 `sig_model.params` 与类 `binary_size`；调用点实参只作辅助，不能靠函数名猜。
- **L5（34）**：opcode/分支/寄存器/尾调/地址相同 SIB 交换（#10），转生成器或 control-flow 卡，不占布局工单。

## §6 限制

- 前批 orders 只覆盖 81/120 条（所有 evidence 均有 comp）；其余 39 条至少一处 comp 为 null，主类按原指令 + diff 字节判定，已在 JSON 标出；10 条代表实例均有双侧。
- 120 行有 1 个重复 symbol（119 唯一），保留重复以保持“按 n_diff 取前120条”的抽样口径；按 symbol 去重会变 119 行。
- 本卡只读，未跑 codegen；L1/L2 的最终 struct 偏移与数组长度仍需落到对应卡后用 `check`/probe 复验。

## §7 复跑

```bash
python3 - <<'PY'
import json; d=json.load(open('data/status/s4_diff_detail.json'))
r=sorted([x for u,rs in d['units'].items() for x in rs], key=lambda x:(x['n_diff'],x['symbol'],x['va']))[:120]
print(len(r), len({x['symbol'] for x in r}))
PY
```
