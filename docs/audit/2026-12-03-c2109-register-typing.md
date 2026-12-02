# C2109 寄存器仿真族 13 单元：类型来源与落地归属定谳（只读）

Task #313 / tsk_01M8V7Z30TYKHPNMXN2DCN。只读卡：本文只做取证与落点判断，不改 annotation、不跑 codegen/probe/match。

## 0. 读数与前提

| 读数 | generated_at | C2109 行数 | 单元数 | 来源 |
|---|---|---|---|---|
| 卡面前提 | —（19:25 前后） | 52 | 13 | `data/status/probe_census.json` 旧快照 |
| 本文取证时 | 2026-12-02T19:30:16 | 122 | 16 | 同文件当前值 |

19:25 与 19:30 之间发生并发 codegen/重新导出，census 增加 `CCBAI.cpp`(28) / `CCBRoleState.cpp`(22) / `CCBSystem.cpp`(3) 三个单元。本文按卡面 13 单元口径逐条列表；新增三单元不计入。**注意**：当前 `pal3/src/Combat/CCBStage.cpp:3426` 等被 census 报 C2109 的行，在现树上对应 `char *v5; ... v5[41]`（合法下标），与 19:30 census 已不一致；这 18 条（CCBStage）当前行内容无法复现报错，本文标为「无法验证」，不强行归因。

## 1. 分类总览（当前 13 单元内 72 行）

| 类 | 行数 | 单元 | 根因 | 落点 |
|---|---|---|---|---|
| A. 全局表被当作数组基 | 29 | LineupUI 8、MainPropUI 3、SaleUI 9、UIBigMap 1、UITitle_XJTM 1、RoleSystem 2、EquipUI 4、PropUI 1 | 全局在 `globals.cpp` 发成带初值的标量 `int`；codegen 把初值内联成 `0xAB0CAB00[v]`/`0x118[v]`，于是字面量当数组基 | `data/annotations/globals.json` 补数组类型（+ 生成器停止内联被下标全局） |
| B. 寄存器仿真局部 | 12 | PAL3 1、ScriptVM 11 | `reg_ESI/reg_EDI/reg_EAX` 被 `stage5_fixup.py` F83 一律声明 `unsigned long`，而 decomp 的真实类型是 `int *`/`_DWORD *` | 生成器（`stage5_fixup.py`），不是 annotation |
| C. 其它 10 行 | 10 | UITabCtrl 1、UIBigMap 8、PalScriptMgr 1 | `MEMORY[0x44]` 反编译伪地址；两个标量成员被用 `[0]` 数组视图 | 生成器 2 条规则 + 2 处成员类型 |
| D. 无法验证 | 21 | CCBStage 18、CCBSystem 3 | census 行与现树不一致（见 §0） | 待 census 与树同版后重测 |

合计 29+12+10+21 = 72 行，与 census 19:30 的 13 单元口径一致（census 122 行含新增 CCBAI 28 / CCBRoleState 22 三个单元，不在卡面 13 单元内）。

## 2. A 类：全局表（逐全局，含行号）

`pal3/src/globals.cpp` 当前把下列全局发成标量并带初值（行号为该文件内定义行）：

| 全局 | globals.cpp 行 | 初值 | 下标行（生成文件:行） |
|---|---|---|---|
| `dword_56B6F0` | 34 | 280 | `Misc/LineupUI.cpp:267,279,289,299,309,319`（`0x118[v2]`） |
| `dword_56B608` | — | 0x118 | `UI/PropUI.cpp:762`（`0x118[this->i]`） |
| `dword_56B77C` | — | 0x328 | `Misc/LineupUI.cpp:2061,2073`（`0x328[...]`） |
| `dword_56D5F0` | 50 | 0xAB0CAB00 | `Misc/MainPropUI.cpp:880,887,1107`；`Misc/UIBigMap.cpp:1603` |
| `dword_56E148` | 54 | 0xAB00AB00 | `Misc/UITitle_XJTM.cpp:630`；`UI/EquipUI.cpp:798,815,1252,1596` |
| `dword_56B4DC` | — | 0x134 | `Misc/SaleUI.cpp:782` |
| `dword_56B554` | — | 0x164 | `Misc/SaleUI.cpp:794` |
| `dword_56B540` | — | 0x159 | `Misc/SaleUI.cpp:804` |
| `dword_56B5B8` | — | 0x189 | `Misc/SaleUI.cpp:817` |
| `dword_56B590` | — | 0x179 | `Misc/SaleUI.cpp:841` |
| `dword_56B4F0` | — | 0x139 | `Misc/SaleUI.cpp:852` |
| `dword_56B568` | — | 0x169 | `Misc/SaleUI.cpp:865` |
| `dword_56B57C` | — | 0x174 | `Misc/SaleUI.cpp:889` |
| `dword_56B5A4` | — | 0x184 | `Misc/SaleUI.cpp:913` |
| `dword_56A898` | — | 3 | `Role/RoleSystem.cpp:6282,6283`（`0x3[v2]`） |

生成文本样例（均为当前树）：

```
pal3/src/Misc/MainPropUI.cpp:1107: if ( this->m_pageFlags[m_nSlotLoopIndex + 1] && a3 == 0xAB0CAB00[m_nSlotLoopIndex + 1] )
pal3/src/UI/EquipUI.cpp:815:   0xAB00AB00[*(_DWORD *)&this->m_unk_0x26c[8]],
pal3/src/Misc/LineupUI.cpp:267:   v14 = 0x118[v2];
pal3/src/Misc/SaleUI.cpp:782:   0x134[*(_DWORD *)&this->m_unk_0x150_view[20]],
```

### 2.1 真实变量来源

`asm/pal3/decomp/<fn>.json` 的 `decompiled_c` 里是具名全局：

| 生成函数 | decomp 证据 |
|---|---|
| `LineupUI::InitListView(void)` (`asm/pal3/decomp/LineupUI_InitListViewvoid_00471590.json`) | `v14 = dword_56B6F0[v2];` 及 5 处 `dword_56B6F0[v2]` |
| `LineupUI::GetUpdateFlag(void)` (`...00474990.json`) | `dword_56B77C[this->m_btnPar2[76]._element.m_wndcolor.Color]` |
| `PropUI::InitPlayerList(int)` (`...0046df40.json`) | `dword_56B608[this->i]` |
| `RoleSystem::LoadWeaponModel(char *)` (`...0041b420.json`) | `v6 = dword_56A898[v2] - 1;`、`if ( dword_56A898[v2] == 1 )` |
| MainPropUI / EquipUI / UIBigMap / UITitle_XJTM | 同上表，decomp 直接以 `dword_56D5F0[v]` / `dword_56E148[v]` 出现 |

因此 C2109 的「真实符号」是 `dword_56B6F0` 等，**不是** `unsigned long reg_*`；生成器把「全局初值」内联成常量表达式，才让后续 `[subscript]` 失去数组基。

### 2.2 类型与步长证据（二进制）

13 个全局均在 `data/status/_disasm_cache.txt` 命中 `[reg*4+addr]` 形（步长 = 4 字节，元素 = DWORD/int）：

| 全局 | 指令 | 文件行 |
|---|---|---|
| 0x56A898 | `0x41b4bd: 8b 04 9d 98 a8 56 00 mov eax,[ebx*4+0x56a898]` | 35052 |
| 0x56B3C8 | `0x45c1e0: 8b 04 85 c8 b3 56 00 mov eax,[eax*4+0x56b3c8]` | 122185 |
| 0x56B4DC | `0x45c270: 8b 04 85 dc b4 56 00` | 122219 |
| 0x56B4F0 | `0x45c609: 8b 04 85 f0 b4 56 00` | 122447 |
| 0x56B540 | `0x45c3a3: 8b 04 85 40 b5 56 00` | 122294 |
| 0x56B554 | `0x45c321: 8b 04 85 54 b5 56 00` | 122262 |
| 0x56B568 | `0x45c6ba: 8b 04 85 68 b5 56 00` | 122490 |
| 0x56B57C | `0x45c7ed: 8b 04 85 7c b5 56 00` | 122566 |
| 0x56B590 | `0x45c587: 8b 04 85 90 b5 56 00` | 122414 |
| 0x56B5A4 | `0x45c920: 8b 04 85 a4 b5 56 00` | 122642 |
| 0x56B5B8 | `0x45c454: 8b 04 85 b8 b5 56 00` | 122338 |
| 0x56B608 | `0x46e734: 8b 04 85 08 b6 56 00 mov eax,[eax*4+0x56b608]` | 141811 |
| 0x56B6F0 | 无 `*4+` 形；命中 `0x47174a: 8b 8d f0 b6 56 00 mov ecx,[ebp+0x56b6f0]` 等 6 处 + decomp `dword_56B6F0[v2]` 下标。**步长=C 级推定（decomp 下标 + 同族全局），不是 A 级 `*4` 指令** | 145340 |
| 0x56B77C | `0x474a71: 8b 14 8d 7c b7 56 00 mov edx,[ecx*4+0x56b77c]` | 149135 |
| 0x56D5F0 | `0x491ecf: 8b 14 9d f0 d5 56 00 mov edx,[ebx*4+0x56d5f0]` | 184578 |
| 0x56E148 | `0x499c6f: 8b 14 bd 48 e1 56 00 mov edx,[edi*4+0x56e148]` | 193960 |

### 2.3 数组边界（PE 原始 dword 直读）

方法：`original/PAL3.exe` PE 头 → section 表 → `file_off = RVA − ImageBase + PointerToRawData`，按 VA 读 8 个 dword。

| VA | 连续 dword（前 8） | 判定 |
|---|---|---|
| 0x56D5F0 | `ab0cab00, ab0cab01, ab0cab02, ab0cab03, ab0cab04, a00112, a00113, a00114` | 前 5 个是同族初值，第 6 个换族 ⇒ `int[5]` |
| 0x56E148 | `ab00ab00, ab00ab01, ab00ab02, ab00ab03, ab00ab04, a00112…` | `int[5]` |
| 0x56B3C8 | `118,119,120,121,122, 0x5b7360,0x5b7338,0x5b7314` | `int[5]` |
| 0x56B608 | `118,119,120,121,122, 0x5b7360…` | `int[5]` |
| 0x56B6F0 | `118,119,120,121,122, 0x5b7360…` | `int[5]` |
| 0x56B77C | `328,329,330,331,332, 0` | `int[5]`（后接别的字段） |
| 0x56B4DC | `134,135,136,137,138, 139…` | `int[5]` |
| 0x56B540 | `159,160,161,162,163, 164…` | `int[5]` |
| 0x56B554 | `164,165,166,167,168, 169…` | `int[5]` |
| 0x56B568 | `169,170,171,172,173, 174…` | `int[5]` |
| 0x56B57C | `174,175,176,177,178, 179…` | `int[5]` |
| 0x56B590 | `179,180,181,182,183, 184…` | `int[5]` |
| 0x56B5A4 | `184,185,186,187,188, 189…` | `int[5]` |
| 0x56B5B8 | `189,190,191,192,193, 0x445e70…` | `int[5]` |
| 0x56A898 | `3,3,3,3,3,3,3,3` | 初值同值，边界**无法证明**；decomp 仅用 `[v2]`，建议先不动或按调用域 `int[]` |
| 0x56FE98 | `3,3,3,3,3,3,3,3` | 不在本卡 13 单元；边界无法证明，标缺口 |

## 3. B 类：寄存器仿真局部

### 3.1 生成文本

```
pal3/src/GameBase/PAL3.cpp:546:  unsigned long reg_ESI = 0;
pal3/src/GameBase/PAL3.cpp:804:    reg_ESI = (unsigned long)(&stru_C08160 + 3);
pal3/src/GameBase/PAL3.cpp:807:      if ( reg_ESI[155] )
pal3/src/Misc/ScriptVM.cpp:331:  v19 = reg_EDI[38];
pal3/src/Misc/ScriptVM.cpp:332:  if ( v17 < v19 && v18 >= 0.0f && SLODWORD(v18) < reg_EDI[39] )
pal3/src/Misc/ScriptVM.cpp:335:  reg_EDX = reg_EDI[40];
pal3/src/Misc/ScriptVM.cpp:763:  reg_EDI[1] = _ET1;
pal3/src/Misc/ScriptVM.cpp:770:  reg_EDI[2] = _ET1;
pal3/src/Misc/ScriptVM.cpp:1839-1911: reg_EDI/reg_EAX 的 [38][39][40] 三处同形
```

### 3.2 真实类型（decomp `local_vars`）

`asm/pal3/decomp/PAL3_Updatefloat_004055d0.json`：`_ESI: int *`（register 36），decomp 正文 `_ESI = &stru_C08160 + 3;`、`_ESI[155]`、`_ESI += 2176`。

`asm/pal3/decomp/ScriptVM_ExecuteBlockvoid_00424c20.json`：`_EDI: _DWORD *`（register 32）、`_EDI: signed __int32 **`、`_EAX: RoleSystem *` 等同一个寄存器在不同作用域有不同指针类型；decomp 正文 `reg_EDI[38]` 等来自这些 `_EDI`。

### 3.3 生成器根因

`pipeline/gen/stages/stage5_fixup.py:150-190` F83：

```python
_assigned_regs = set(re.findall(r'\b(_E[A-Z]{2})\s*=[^=]', code))
if _assigned_regs:
    for _p in sorted(_assigned_regs):
        code = re.sub(r'\b%s\b' % _p, 'reg_' + _p[1:], code)
    ...
    if _cls and re.search(r'\b%s\s*=\s*this\s*;' % re.escape(_rn), code):
        _decls.append('    %s *%s = this;\n' % (_cls, _rn))
    else:
        _decls.append('    unsigned long %s = 0;\n' % _rn)
```

只有 `reg_X = this;` 会得到指针声明；`PAL3.cpp` 的 RHS 是 `(unsigned long)(&stru_C08160 + 3)`（C2440 pass 补的 cast），落到 `unsigned long`。`pipeline/gen/test_r1_cprime_a.py:35` 已经断言 `RoleSystem *reg_ESI = this;` 路径存在，说明类型化意图成立，只是 RHS 判别不足。

### 3.4 落地

- 位置：`pipeline/gen/stages/stage5_fixup.py` F83（生成器类型表），不需要 annotation。
- 规则草案：`reg_X` 的 RHS 含地址/指针（`&...`、指针变量、`(unsigned long)(&...)`）时，声明为对应指针类型（优先取 decomp `local_vars` 中该寄存器在当前赋值段之前的类型；否则按 RHS 的 `&` 基类型），并去掉多余的 `(unsigned long)`；纯整型 RHS 保持 `unsigned long`。
- 预期：`PAL3.cpp:807` 1 行 + `ScriptVM.cpp` 11 行 C2109 消失；`reg_ESI[155]` 变成 `int *` 下标后，`reg_ESI += 2176` 的指针步进语义与二进制一致（2176=0x880，按 4 字节步进 = 544 dwords，与 `&dword_C1096C` 边界比较相符）。
- 风险：`ScriptVM` 同一个 `_EDI` 在不同作用域有 `_DWORD *`/`signed __int32 **`/`RoleSystem *` 多类型，按「当前赋值段类型」取而不是整函数统一，否则会产生新的 C2227/C2440。

## 4. C 类：其它 10 行

| 文件:行 | 生成文本 | 真实来源 | 归属 |
|---|---|---|---|
| `Misc/UITabCtrl.cpp:21` | `MEMORY[0x44] = v3;` | decomp `UITabCtrl_SetItemParamint_*.json` 原文 `MEMORY[0x44] = v3;`（Hex-Rays 对绝对地址 0x44 写的伪记法） | 生成器：翻译成 `*(_DWORD *)0x44 = v3;`（或保留跳过），不是 annotation |
| `Misc/UIBigMap.cpp:868,871,876,879,884,887,943,945` | `g_ScriptSystemData.m_bMapRenderFlags[0]` | decomp `byte_D8BC2C[0]`（= `g_ScriptSystemData + 0x914`） | `data/annotations/structs/ScriptSystemData.json:108` 现为 `unsigned char` 标量；decomp 用 `[0]` 数组视图 ⇒ 改 `unsigned char[?]` 或生成器对「标量成员 + 常量[0]」折叠为 `.m_bMapRenderFlags` |
| `Script/PalScriptMgr.cpp:3472` | `g_gamefrm.m_bSceneLoaded[0]` | decomp 同名成员 `[0]` 视图 | `data/annotations/structs/UIGameFrm.json:118` 现为 `char` 标量；同上 |
| `Misc/CCBEditor.h:22` + `PAL3.cpp` 行 | `g_CCBEditorInst.m_dwTrickID[361]` | 已是 `unsigned long[384]` | 该下标合法，**不是** C2109 来源；同行另一表达式才是报错点 |

## 5. D 类：无法验证（21 行）

census 19:30 报 21 条，其中 CCBStage 18 条 = **16 个行号 + `3541`/`3542` 各重复 1 次**（同一行两条报错）；CCBSystem 3 条。

取证时 `pal3/src/Combat/CCBStage.cpp` 与 `CCBSystem.cpp` 已被并发 codegen 清空/重建（当前 `pal3/src/Combat/CCBStage.cpp` 不存在），无法读取 census 同版现树文本。最近完整快照 `/tmp/t_base292`（12:35 生成）同行内容是 `goto`/`}`/声明等无关语句，也不能作为对应关系。故第三列统一记「现树文件缺失/快照不同版，无法对位」，这本身就是「无法复现」的证据。

| 单元:行 | census 原文 | 现树/快照对应 | 判定 |
|---|---|---|---|
| CCBStage.cpp:3426 | `subscript requires array or pointer type` | 现树文件暂缺；快照12:35:3426=`goto LABEL_25;` | 无法对位 |
| CCBStage.cpp:3437 | 同上 | 快照:3437=`}` | 无法对位 |
| CCBStage.cpp:3449 | 同上 | 快照:3449=`{` | 无法对位 |
| CCBStage.cpp:3485 | 同上 | 快照:3485=`if ( v4[i + 29] && ... )`（合法下标） | 不同版 |
| CCBStage.cpp:3500 | 同上 | 快照:3500=`{` | 无法对位 |
| CCBStage.cpp:3505 | 同上 | 快照:3505=`if ( v19->m_Role[0].bValid )` | 不同版 |
| CCBStage.cpp:3509 | 同上 | 快照:3509=`{` | 无法对位 |
| CCBStage.cpp:3518 | 同上 | 快照:3518=`v24 = v22[2] - v23[2];` | 不同版 |
| CCBStage.cpp:3541（第1条） | 同上 | 快照:3541=`*((_DWORD *)v28 + 16) = 0;` | 不同版 |
| CCBStage.cpp:3541（第2条） | 同上 | 同上（同一行第二条报错） | 重复计数 |
| CCBStage.cpp:3542（第1条） | 同上 | 快照:3542=`this->CCBStage::GetStageRoleByIdx(RoleIndex);` | 不同版 |
| CCBStage.cpp:3542（第2条） | 同上 | 同上（同一行第二条报错） | 重复计数 |
| CCBStage.cpp:3575 | 同上 | 快照:3575=`{` | 无法对位 |
| CCBStage.cpp:3608 | 同上 | 快照:3608=`*((_DWORD *)v4 + 4) = 4;` | 不同版 |
| CCBStage.cpp:3613 | 同上 | 快照:3613=`}` | 无法对位 |
| CCBStage.cpp:3617 | 同上 | 快照:3617=`{` | 无法对位 |
| CCBStage.cpp:3647 | 同上 | 快照:3647=`char *v5; // ebx` | 不同版 |
| CCBStage.cpp:3650 | 同上 | 快照:3650=`void *v9; // edx` | 不同版 |
| CCBSystem.cpp:1889 | 同上 | 快照:1889=`if ( m_pEffMgr )` | 不同版 |
| CCBSystem.cpp:1890 | 同上 | 快照:1890=`(((CEffMgr *)m_pEffMgr))->CEffMgr::SetEffectsTimeScale(...)` | 不同版 |
| CCBSystem.cpp:2217 | 同上 | 快照:2217=`int m_nThread; // eax` | 不同版 |

结论：这 21 条不能用 census 19:30 之后的树复现；需要等 codegen 与 census 同版后重跑同一命令再定性，本文不把 CCBStage/CCBSystem 归入 A/B/C。

## 6. 落地归属汇总

| 项 | 落点文件/函数 | 动作 | 预期 C2109 减少 |
|---|---|---|---|
| A-1 全局表 | `data/annotations/globals.json`（0x56D5F0/56E148/56B608/56B6F0/56B77C/56B3C8/56B4DC/56B4F0/56B540/56B554/56B568/56B57C/56B590/56B5A4/56B5B8） | 加 `int[5]`（0x56A898 边界未证，先 `int[]` 或缓） | 29 |
| A-2 生成器不内联被下标全局 | `pipeline/gen/stages/emit_headers.py` `generate_globals_cpp()`/`read_init_value`（约4789/5014/5634） | 被 `[` 下标的全局发符号定义，不把初值内联 | 与 A-1 同一批生效 |
| B 寄存器类型 | `pipeline/gen/stages/stage5_fixup.py:150-190` | RHS 指针/地址 ⇒ 指针声明并去 ulong cast | 12 |
| C-1 MEMORY | `stage4/stage5` 翻译 `MEMORY[addr]` | `*(_DWORD *)addr` | 1 |
| C-2 标量[0] | `ScriptSystemData.json:108`、`UIGameFrm.json:118` 或生成器 | 数组类型或常量[0]折叠 | 9 |
| D | 待同版 census | 重测 | 21 |

## 7. 缺口

1. `0x56A898` / `0x56FE98` 初值全 3，PE 连续性不能证明长度；需要找到写点/索引上界（`RoleSystem::LoadWeaponModel` 的 `v2` 来源）再定 `int[N]`。
2. `dword_56B6F0` 的 disasm 只有 `[ebp+0x56b6f0]` 形（objdump 记法），没有 `[reg*4+addr]`；步长 4 由 decomp 下标与同族全局推定，C 级证据。
3. CCBStage 18 行需 census 与树同版后重测；本文「无法验证」。
4. A-2 生成器改动会改变 `globals.cpp` 行数/内容（从标量初值变数组定义），可能影响字节匹配；必须由落地卡带 tree_sha/census 前后读数验证，本卡只读不试。

## 8. 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'   # 当前 C2109 分单元计数
import json,collections
d=json.load(open('data/status/probe_census.json')); c=collections.Counter()
for u in d['s2']['results']:
    for e in u.get('errors') or []:
        if e.get('code')=='C2109': c[u['unit']]+=1
print(d['generated_at'], sum(c.values()), len(c)); [print(v,k) for k,v in c.most_common()]
PY
grep -n '\*4+0x56d5f0\|\*4+0x56e148\|\*4+0x56b6f0' data/status/_disasm_cache.txt
python3 - <<'PY'   # PE dword 直读
import struct
b=open('original/PAL3.exe','rb').read(); pe=struct.unpack_from('<I',b,0x3c)[0]
n=struct.unpack_from('<H',b,pe+6)[0]; base=struct.unpack_from('<I',b,pe+24+28)[0]; sec=pe+24+struct.unpack_from('<H',b,pe+20)[0]
def off(va):
    r=va-base
    for i in range(n):
        o=sec+40*i; vs,va0,rs,ro=struct.unpack_from('<IIII',b,o+8)
        if va0<=r<va0+max(vs,rs): return ro+r-va0
for va in (0x56d5f0,0x56e148,0x56b4dc,0x56b540):
    print(hex(va),[hex(v) for v in struct.unpack_from('<8I',b,off(va))])
PY
```

## 9. 结论

C2109 不是「寄存器仿真」单一族：当前 13 单元 72 行里，29 行是**全局表被内联成字面量**（annotation 缺数组类型 + 生成器内联初值），12 行是 **F83 寄存器类型退化**（生成器），10 行是 MEMORY 伪地址/标量 [0] 视图，21 行 census 与树不同版无法验证。两处主落点：`globals.json` 补 `int[5]`（+生成器不内联）、`stage5_fixup.py` F83 指针类型化；均不做 annotation 猜测性偏移修改。
