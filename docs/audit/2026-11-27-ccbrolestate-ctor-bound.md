# CCBRoleState ctor 写界取证：20,568B vs 注解 22,224B（1,656B 缺口）

日期：2026-11-27
范围：只读取证。未改 annotation、未跑 pipeline。
结论一句话：**二进制真 sizeof = 20,568B（0x5058）；注解 22,224B（0x56D0）多算 1,656B，缺口区间 0x5058–0x56D0 内的 23 个成员不是本类的字段，而是来自 CCBUIPanel（尾部区）与 PropUI 的借用成员**。

## 0. 结论摘要

| 项 | 数值 | 依据 |
|---|---|---|
| 真 sizeof | **20,568 = 0x5058** | 全库唯一 `push 5058h` 分配 → ctor `sub_456AB0`；ctor 最高写 `[esi+5054h]` |
| 注解 sizeof | 22,224 = 0x56D0 | `CCBRoleState.json` binary_size；`asm/pal3/ida_structs.json` 同名 size=22224（同源） |
| 差 | **1,656B** | 0x5058–0x56D0 |
| 缺口内容 | 23 个注解成员（100B 声明）+ 1,556B 未声明空隙 | §3 |
| 缺口写点 | 本类 ctor/dtor/5 个虚函数**都不碰** ≥0x5058 | §2.2 |
| 归属证据 | 0x55C8–0x565C → CCBUIPanel（0x5660）；0x56CC → PropUI；0x5060–0x50A0 → 与 CCBUIPanel 尾部同段 | §4 |

**施工建议：改 20,568**，并把 0x5058–0x56D0 的 23 员与 9 个方法迁出（迁到 CCBUIPanel/PropUI 待裁）。详见 §7。

## 1. 复现命令与输出

```
$ grep -n "push    5058h" original/PAL3.exe.asm
118489:                push    5058h           ; Size
$ grep -n "push    56D0h" original/PAL3.exe.asm
（无输出）
$ grep -c "56D0h" original/PAL3.exe.asm
0
```

分配上下文（asm 118489–118510）：

```
push    5058h           ; Size
call    ??2@YAPAXI@Z    ; operator new(uint)
mov     ecx, eax
call    sub_456AB0      ; CCBRoleState ctor
mov     [esi+3620h], eax
call    sub_456C20
```

- 宿主 `sub_44C120` 的 decomp 文件名为 `UIScenePanel_CreateSettingsUIvoid_0044c120.json` ⇒ 持有者是 `UIScenePanel::CreateSettingsUI`，字段 `+0x3620`。
- `push 56D0h` / 任何 `56D0h` 在全 asm **0 命中**：22,224 没有分配点。

## 2. 两侧证据

### 2.1 推 22,224 的一侧（全部）

1. `CCBRoleState.json` binary_size=22224，`known_members` 89 员，末员 `m_BattleFlags @0x56CC`（+4=0x56D0）。
2. `asm/pal3/ida_structs.json` 同名结构 size=22224（注解与 IDA UDT 同源，不独立）。
3. 9 个方法体内确有 `[esi+5060h]`…`[esi+56CCh]` 访问（§4）。
4. **没有任何分配点、没有第二构造点、dtor 也没有覆盖到 0x5058 之后**。

### 2.2 推 20,568 的一侧

1. **分配唯一**：`push 5058h` 全库 1 处（asm:118489），紧跟 `call sub_456AB0`（写 `off_56B364` 的 ctor）。
2. **ctor 写界** `sub_456AB0`（asm:134615–134667）逐段：
   - `sub_43DCD0`（基类 UIListBox 72B）；
   - `lea ecx,[esi+168h]; call sub_4422E0`（152B）；
   - `??_L(0x200,0x178,0x34)`（52×376）；
   - `lea ecx,[esi+4E60h]; call sub_43A770`（344B）；
   - `lea ecx,[esi+4FB8h]; call sub_4422E0`（152B，末 0x5050）；
   - 末写 `[esi+5054h]=0`、`[esi+4Ch]/[48h]=0`、`[esi+50h]=0x320`、`[esi+54h]=0x258`、`[esi]=off_56B364`。
   - **最高写 0x5054（+4=0x5058=分配常量）**。
3. **dtor/虚函数写界**：`sub_456B60`（dtor 槽5）无 ≥0x5058 访问；`sub_456C20` max 0x5054；`sub_457020`(Update) max 0x5050；`sub_457070`(OnMessage) max 0x5054；`sub_524970`(Render) 不在本类偏移域。
4. **无运行期扩展**：ctor 没有整对象 `rep stosd`；后续 Init 类函数也没有覆盖缺口段的 memset（§6）。

## 3. 1,656B 缺口定位（0x5058–0x56D0）

23 个注解成员：

| 偏移 | 名称 | 大小 | source 简写 |
|---|---|---|---|
| 0x5060 | m_nCurrentTaskID | 4 | decomp:CCBStage::EndTask_result |
| 0x5064 | m_nEffCurA | 4 | effect_param_pair_A |
| 0x5068 | m_nEffCurB | 4 | effect_param_pair_B |
| 0x5070 | m_nEffTarget1 | 4 | loaded_from_g_EffMgr |
| 0x5074 | m_nEffTarget2 | 4 | loaded_from_g_EffMgr |
| 0x5078 | m_nEffTransFrames | 4 | set_6 |
| 0x507c | m_nEffSwapA | 4 | swap_target_A |
| 0x5080 | m_nEffSwapB | 4 | swap_target_B |
| 0x5088 | m_nEffCurC | 4 | effect_param_C |
| 0x508c | m_nEffSwapC | 4 | swap_target_C |
| 0x5090 | m_nEffCurD | 4 | effect_param_D |
| 0x5094 | m_nEffTransFrames2 | 4 | set_6 (2nd group) |
| 0x5098 | m_nEffCurE | 4 | effect_param_E |
| 0x509c | m_nEffSwapE | 4 | swap_target_E |
| 0x50a0 | m_fTimeFund | 4 | decomp this->_todo_50A0 |
| 0x55c8 | m_bScrollEnableA | 1 | _method_44a2e0 |
| 0x55c9 | m_bScrollEnableB | 1 | _method_44a2e0 |
| 0x55cc | m_nScrollOffset | 4 | _method_44a2e0 |
| 0x55d0 | m_nScrollTarget | 4 | _method_44a2e0 |
| 0x5654 | m_nFadeFlags | 4 | _method_44a2e0 |
| 0x5658 | m_nFadeAlpha | 4 | _method_44a2e0 |
| 0x565c | m_nFadeTimer | 4 | _method_44a2e0 |
| 0x56cc | m_BattleFlags | 4 | decomp:24x_BYTE+20_check |

声明总量 100B；区间 1,656B 中其余 1,556B 无成员声明（0x50A4–0x55C8 的 1,316B、0x55D4–0x5654 的 128B、0x5660–0x56CC 的 108B，加 4B 对齐）。

## 4. 缺口写点归属（为什么这些成员不属本类）

全 asm 扫 `[reg+0x5058..0x56D0]`：204 处命中 / 43 个函数。按 `this` 域分组：

### 4.1 0x55C8–0x565C → CCBUIPanel（size 0x5660）

- 访问者 `sub_44A2E0`（decomp 名 `CCBRoleState_UpdateFadeAlphavoid_0044a2e0.json`）与 `sub_44A3D0`。
- **调用者 `sub_44A1B0` = `CCBUIPanel::Update`**（decomp 文件 `CCBUIPanel_Updateint_int_0044a1b0.json`）：asm:115306 `mov ecx,esi; call sub_44A2E0`，esi 即 CCBUIPanel 的 this。
- CCBUIPanel binary_size=22,112=**0x5660**，0x565C+4=0x5660 恰好收口；CCBUIPanel.json 尾部只建模到 0x5434，0x5434–0x5660 未建模。
- ⇒ 该段字段属 CCBUIPanel 尾部，不是 CCBRoleState。

### 4.2 0x56CC → PropUI（size 28,892）

- `sub_46D140`（PropUI ctor）asm:163289 `lea ecx,[esi+56CCh]`，后续 163524/164858/165290/165535/165796/166217/166237 读写；`sub_46F650`(OnMessage) 及 `sub_46F390` 也访问。
- 与 #71 结论一致：0x56CC 是 PropUI 的字段。

### 4.3 0x5060–0x50A0（效果参数 / 时间基金）

- 访问者：`sub_4EC830`(DestroyAndReinit)、`sub_4EFD70`、`sub_4EFE90`、`sub_4F7910`、`sub_4F8480`、`sub_4FA760`(SwapEffectParams)，其中 4FA760 被 4EC830 以 `ecx=esi` 调用；4EC830 由 `CCBSystem::ProcWeaponSkill` 以 `ecx=[CCBSystem+0x10]` 调用。
- 这组偏移 0x5060–0x50A0 全部 <0x5660，与 CCBUIPanel 尾部同段；本类 ctor/dtor/虚函数不碰。
- 归属：**待裁**（候选 CCBUIPanel；CCBSystem+0x10 的注解类型 `CCBRoleState*` 本身也需复核，因为该指针若指向 0x5058 对象则 `[+50A0]` 越界）。

## 5. 三档口径取舍

| 口径 | 成立条件 | 现状判定 |
|---|---|---|
| 注解多算（本报告结论） | 真 sizeof 由分配点+ctor 写界定；尾部成员另有主人 | **成立**：分配唯一 0x5058；ctor 末写 0x5054；23 员的访问者分别落在 CCBUIPanel/PropUI |
| 二进制确实少构造一段 | 存在第二分配点/运行期扩容/memset | **不成立**：`56D0h` 全库 0；无扩容 memset（§6） |
| 元素尺寸或计数错 | 某个数组元素计数少算 | **不成立**：缺口内无数组构造，ctor 的 `??_L` 都在 <0x5058 |

## 6. 运行期填充检查

- ctor `sub_456AB0` 无整对象 `rep stosd`（只有子对象构造 + 5 个标量写）。
- 后续初始化（`sub_456C20` 等）对 0x5058–0x56D0 段无 memset/rep stos。
- ⇒ 缺口区间在二进制里既未构造也未清零，进一步说明它不是本类字段。

## 7. 施工建议（一句可判定）

**改 20,568**：`CCBRoleState.json` binary_size 改 20,568；把 0x5058–0x56D0 的 23 个成员移除，9 个方法（0x44A2E0/44A3D0/4EC830/4EFD70/4EFE90/4F7910/4F8480/4FA760/46F390）从本类 methods 迁出待裁（候选 CCBUIPanel/PropUI）；`m_BattleFlags@0x56CC` 若能证为 PropUI 字段则迁 PropUI。

对字节匹配的风险：
- 改 sizeof 不改已有成员偏移，**不直接改生成指令**；主要风险是「删成员后，若某处代码确实按本类访问这些偏移，会缺少合法成员」——本报告已证明本类自身不访问，故风险低。
- 9 个方法迁出后 functions.json 仍保留函数条目，不会丢符号；但它们的 owner 需在下一张卡定谳，否则 header/归属继续错。
- 建议实施卡：改 size → 删 23 员 → 迁 9 方法 → 跑 `loop`（关注 S2/L1 不降）。

## 8. 未决

1. CCBSystem+0x10 的字段类型：注解写 `CCBRoleState*`，但 `sub_4EC830` 经它访问 0x50A0；若该指针指向 0x5058 对象则越界，需复核该字段真实类型/指向。
2. 0x5060–0x50A0 段的确切主人（CCBUIPanel 尾部未建模，需 UDT/构造取证）。
3. `m_BattleFlags` 是否确为 PropUI 的 24 个 byte 标志之一（#71 已给出 PropUI 侧读写点，逐字节语义未做）。
4. CCBRoleState 的 213 个 methods 中是否还有其他越界方法（本卡只判 0x5058–0x56D0 区间）。

## 9. 只读自证

- 本卡唯一写入：`docs/audit/2026-11-27-ccbrolestate-ctor-bound.md`。
- `git diff data/annotations/structs/CCBRoleState.json pal3/src` 为空；未运行任何 `pipeline/cli.py` 子命令、未改 data/status。
