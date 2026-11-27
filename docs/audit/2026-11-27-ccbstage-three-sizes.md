# CCBStage 三个尺寸取证：672,040 / 673,968 / 673,988

日期：2026-11-27　｜　只读取证：未改 annotation、未跑 pipeline

## 0. 结论（三行）

| 数字 | 身份 | 判据 | 处置 |
|---|---|---|---|
| **672,040 = 0xA4128** | **CCBStage 本体**（有 vtable 的真实对象） | `push 0A4128h` 全库唯一；ctor `sub_51D710` 写 `off_5705D0`；ctor 末构造 `lea ecx,[esi+0A3BD0h]; call sub_4A12F0`(UIRoleDialog 0x558) ⇒ 0xA3BD0+0x558=**0xA4128** 收口 | **建类**（CCBStage，size 672,040） |
| **673,968 = 0xA48B0** | **CCBStage 的任务组存储区（非虚数据块）** | `push 0A48B0h` 全库唯一，在 `CCBSystem` 里 new；初始化函数 `sub_4FB9A0`（decomp 名 `CCBStage_InitFromDescriptor`）整块零填 + 只写 `[0]=owner`、`[4]=owner->+0x10`，**不写任何 vtable** | **另建非虚数据类**（size 673,968），不当作 CCBStage 实例 |
| **673,988 = 0xA48C4** | **注解算术产物**（+20B 虚高） | 0xA8 + 256×0xA48 = 0xA48A8（TaskGroups 尾）→ `m_nTodo_A48A8` 4B 到 0xA48AC → 20B 空隙 → `m_dwAniFlagOver@0xA48C0` 4B 到 **0xA48C4** | **删数**：`m_dwAniFlagOver` 偏移应为 0xA48AC（改后 size=0xA48B0=673,968） |

一句话：**672,040 才是 CCBStage；673,968 是它配套的任务组存储块；673,988 是把前者的 vtable 身份与后者的布局混算出来的和**。

## 1. 复现命令与输出

```
$ grep -n "push    0A4128h" original/PAL3.exe.asm
438657:                push    0A4128h         ; Size
$ grep -c "0A4128h" original/PAL3.exe.asm
1

$ grep -n "push    0A48B0h" original/PAL3.exe.asm
413390:                push    0A48B0h         ; Size
$ grep -c "0A48B0h" original/PAL3.exe.asm
1
```

## 2. 672,040：CCBStage 本体

分配（asm 438657–438687，函数 `sub_5232B0` = `CUtil::InitGameSystems`）：

```
push    0A4128h         ; Size
mov     [esi+6C8h], eax      ; 上一个对象（0x1578）
call    ??2@YAPAXI@Z
mov     ecx, eax
call    sub_51D710           ; CCBStage ctor
...
mov     [esi+6CCh], eax      ; CUtil+0x6CC = A
push    1E56Ch               ; 下一个对象 124,268
call    ??2@YAPAXI@Z
call    sub_470A60
```

- ctor 写表：`mov dword ptr [esi], offset off_5705D0` @asm:431554；dtor `sub_51DDA0` 复写同表 @asm:431627。
- 表 `off_5705D0` 定义 @asm:539466，**7 槽**：`0x445E70 / 0x524970(Render) / 0x51F0A0(Update) / 0x43DE40(HideAll) / 0x445B90 / 0x51DD80(~CCBStage) / 0x51F1B0(OnMessage)`；与 `CCBStage.json` 的 `vtables[0]` 完全一致 ⇒ 该表持有者就是 CCBStage。
- ctor 建链闭合：ctor 最高 `lea ecx,[esi+0A3BD0h]` + `call sub_4A12F0`（UIRoleDialog，span 0x558）⇒ 0xA3BD0+0x558 = **0xA4128 = 672,040 = 分配常量**。ctor 其余访问最高 0xA3BD0；OnMessage(`sub_51F1B0`) 最高 0xA3D98（均 < 0xA4128）。
- 与 #29 的 402,824（SwordUI）**不同族**：402,824 表是 `0x56F29C`、ctor `0x4A6F10`；本对象表 `0x5705D0`、ctor `0x51D710`。
- 注解问题：`CUtil.json` 的 `+0x6CC` 现写 `char*`（`m_pBattleSystem`），**类型错**，应为 `CCBStage*`。

## 3. 673,968：零填 arena（非虚数据块）

分配（asm 413390–413412，函数 `sub_5125E0` = `CCBSystem::ProcNormalAttack`）：

```
push    0A48B0h         ; Size
call    ??2@YAPAXI@Z
push    esi
mov     ecx, eax
call    sub_4FB9A0           ; decomp 名 CCBStage::InitFromDescriptor
...
mov     [esi+14h], eax       ; CCBSystem+0x14 = B（注解 m_pStage 写 CCBStage*）
```

`sub_4FB9A0`（asm 379734–379759，31 行）逐行：

```
lea edx,[ebx+0AC0h]; esi=100h
loop: edi=edx; ecx=0Bh; eax=0; edx+=0A48h; dec esi; rep stosd; jnz loop
mov ecx,2922Ch; mov edi,ebx; rep stosd      ; 全对象 0x2922C×4 = 0xA48B0 清零
eax=[esp+0Ch+arg_0]; [ebx]=eax; eax=[eax+10h]; [ebx+4]=eax
```

- 全对象零填 0x2922C dwords = **0xA48B0 = 673,968**；另先按 256 次、步长 0xA48、从 +0xAC0 起每处清 11 dwords（44B），随后又被整块清零覆盖。
- 首两 dword 是 `owner` 与 `owner->+0x10`，**不是 vptr**；函数体内**没有任何 `mov [ebx], offset`**，也没有析构表 ⇒ 它不是多态对象，不能当 CCBStage 实例（若按 CCBStage 解释，`[0]` 会被当成 vptr，必错）。
- 用途：CCBStage 的任务组存储区（256 组×0xA48 的步长结构与注解 `m_TaskGroups` 的 256×0xA48 算术同源），由 CCBSystem 持有并传给 stage 初始化。
- 注解问题：`CCBSystem.json` 的 `+0x14 m_pStage` 现类型 `CCBStage*`，**应改为该非虚数据类**；且 B 与 A 不是同一对象（两处分配各自唯一）。

## 4. 673,988：注解算术拆式与错项

`CCBStage.json` 现在：

- `m_TaskGroups` @0xA8 = `CCBTaskGroup[256]`，元素 0xA48 ⇒ 0xA8 + 256×0xA48 = **0xA48A8**（尾）
- `m_nTodo_A48A8` @0xA48A8（int）⇒ 0xA48AC
- 空隙 0xA48AC–0xA48C0 = **20B**（无成员）
- `m_dwAniFlagOver` @0xA48C0（uint）⇒ **0xA48C4 = 673,988**

⇒ 673,988 = 0xA48C4，比 arena 的 0xA48B0 多 20B；多出的正是那段 20B 空隙。**错项是 `m_dwAniFlagOver` 的偏移**（+0x14）。若把它放到 0xA48AC（紧跟 `m_nTodo_A48A8`），类尾正好 0xA48B0 = 673,968 = arena 尺寸。

同时暴露一个更大的问题：**注解把 A 的身份（vtable/methods/名字 CCBStage）和 B 的布局（0xA8 起的 256 个任务组）拼在一个类里**。A 的 size 只有 0xA4128，`m_TaskGroups` 的尾 0xA48A8 超出 A 达 0x780（1,920B）⇒ 这些成员在 A 里不可能成立，应按 B 重组。

## 5. 三档处置

| 数字 | 处置 | 判据 | 对字节匹配的风险 |
|---|---|---|---|
| 672,040 | **建类**：CCBStage size=672,040；把 0xA4128 以外的成员从本类移出 | 分配唯一 + ctor 写表 + ctor 闭合 0xA4128 | 改 size 不动已有成员偏移；但移出超界成员会改动多处方法归属，需跑 loop |
| 673,968 | **另建非虚数据类**（建议语义名 `CCBStageTaskArena`，note 写明「CCBSystem 持有、InitFromDescriptor 零填、首部 owner/backptr」）：size=673,968，无 vtables，不写 dtor 槽 | 唯一分配 + 零填 + 无写表 + 首 dword 为 owner | 新类不参与 vtable 发射；风险主要在把 `CBSystem.m_pStage` 类型改指向它后，相关方法归属需复核 |
| 673,988 | **删数**：不存在这个尺寸；`m_dwAniFlagOver` 偏移 0xA48C0→0xA48AC | 拆式多出 20B 空隙；改后=arena 尺寸 | 纯注解修正，不影响指令 |

## 6. 还差什么（不给「待核」收尾，给步骤）

1. **B 的类名**：命名铁律禁止占位名；本卡给的是语义推导名 `CCBStageTaskArena`（依据：CCBSystem 持有、256×0xA48 任务组零填、owner 回指）。若命名战役判定它其实是任务组本身的容器，改名即可，不影响 size。
2. **B 的使用面**：需 grep `[+14h]` 读点，确认哪些方法以 B 为 this（下一步命令：`grep -n "\[e..+14h\]" original/PAL3.exe.asm`，再按函数域筛 CBSystem 方法）。
3. **A 的成员重构**：`m_TaskGroups` 等超出 0xA4128 的成员要迁到 B 或按 A 的真实布局重推；这是独立实施卡，不在本卡范围。

## 7. 只读自证

- 本卡唯一写入：`docs/audit/2026-11-27-ccbstage-three-sizes.md`。
- `git diff data/annotations/structs/CCBStage.json data/annotations/structs/CCBSystem.json data/annotations/structs/CUtil.json pal3/src` 为空；未运行任何 `pipeline/cli.py` 子命令、未改 data/status。
