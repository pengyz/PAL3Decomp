# asm_diff 全量扫描 + 模式聚类（#613）

生成时间：2026-12-09 16:25 +08:00。只读：仅新增本文件与 `data/status/asm_diff_full/`，未跑 codegen、未改注解。

## 1. 结论摘要

| 口径 | 单元 | 真值函数 | same | operand_only | diff | missing |
|---|---:|---:|---:|---:|---:|---:|
| 全量（真值门槛后） | 185 | 1622 | 282 | 0 | 1332 | 8 |
| Top40 样本 | 40 | 974 | 142 | 0 | 828 | 4 |

- 真值门槛：187 个非空真值单元里，42 个函数首指令地址≠函数入口，剔除后 **185 单元 / 1622 函数**；另有 31 个可编译单元当前无真值、`CCBCamControl.cpp` C1001 无 obj（§5）。
- Top40 按 `s4_diff_detail[unit]` 行数降序，在 185 个有效单元内取；覆盖 **896/1962=45.7%**；828 个 DIFF 占全量 DIFF 的 **828/1332=62.2%**。
- 全量 same 282：旧 `raw2` 的 202 个 same 中 14 个经字节复核归 same，旧 102 个 reloc_only 中 66 个归 same（共 +80）；旧 reloc_only 另 36 个归 diff。`operand_only` 本轮不启用，计 0。

## 2. 方法与可复算

1. 真值门槛：`first_instruction.address == function.address` 且所有 instruction bytes 长度和 == `size`；不满足的 42 条列入 §5，不参与四桶。
2. 生成侧：按 probe/match 参数 `/O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd`、与 `probe_compile.py` 相同 include 顺序编译到 `/tmp/asm613`（不写仓库）。
3. 字节判据：编译字节截到真值 size；用 COFF `relocs` 集合按“每个 4 字节站点逐字节标掩码”（`i in mask`）比较，全同=same。白砚用“4 字节窗口整段”口径独立测得 same 287/diff 1337（差 5 条），方向一致；本文采用逐字节掩码口径。
4. 文本四桶：**本轮不启用 operand_only**（要求整条指令文本完全相等，故恒 0）；旧 reloc_only 102 条中，66 条经字节复核归 same、36 条（同助记符/同长度但操作数有差）归 diff；其余不等=`diff`；obj 无函数=`missing`。
5. 归一：去空格、`es:` 前缀、`[0]`/分支/reloc 占位→`@ADDR`、`+0]`→`]`，再看首个非等指令块。
6. 复跑：`python3 data/status/asm_diff_full/scan613.py && python3 data/status/asm_diff_full/analyze613c.py && python3 data/status/asm_diff_full/final613.py`。

## 3. Top8 模式（按影响函数数降序）

| # | 模式 | 影响函数 | 占 Top40 DIFF | 最可能根因层 | 同一根因？ |
|---|---|---:|---:|---|---|
| 1 | `frame_prologue` | 539 | 65.1% | 代码生成/栈帧分配（序言保存集、sub esp 帧大小） | 部分同族，局部变量/结构尺寸不同 |
| 2 | `address_imm` | 62 | 7.5% | 重定位/地址常量编码（@ADDR vs 0、绝对地址 load） | 是，地址/重定位编码族 |
| 3 | `instruction_select` | 44 | 5.3% | 代码生成指令选择/优化器 | 部分同层，未必同一规则 |
| 4 | `branch_target` | 43 | 5.2% | 分支目标/跳转表/间接调用 | 部分，含真控制流差与标签差 |
| 5 | `struct_displacement` | 40 | 4.8% | 栈参数位移/签名/结构布局 | 是，调用约定/布局族 |
| 6 | `regalloc_or_shape` | 39 | 4.7% | 寄存器分配/操作数形状 | 是，分配器差异 |
| 7 | `other_operand` | 31 | 3.7% | 立即数/寄存器常量 | 否，混合型 |
| 8 | `type_width_or_shape` | 30 | 3.6% | 注解/局部变量宽度与操作数形状（byte/word/dword、load 形式） | 部分同族，需逐成员回查 |

合计 **828**，与 Top40 DIFF `828` 一致。分类只取每个 DIFF 函数的**第一个非相等指令块**，一函数只进一个桶。

### 3.1 代表原文（每模式 3 条）

**1. `frame_prologue`（539）**

- `CCBAttackSequen::ProcessQueue`：T `sub esp,8` ↔ O `sub esp,16`
- `CCBAttackSequen::ResetTimers`：T `push esi` ↔ O `push ebx`
- `CCBAttackSequen::SetPause`：T `mov byte ptr [ecx+453],al` ↔ O `sub esp,8`

**2. `address_imm`（62）**

- `CCBLineupWindow::Update_51d590`：T `mov @ADDR,eax` ↔ O `mov dword ptr [908],eax`
- `CCBLineupWindow::Initialize`：T `fld dword ptr @ADDR` ↔ O `mov dword ptr [904],@ADDR`
- `CCBRoleState::HandleDlgMessage`：T `mov eax,@ADDR` ↔ O `mov eax,dword ptr @ADDR`

**3. `instruction_select`（44）**

- `CCBAttackSequen::ProcessAllCmds`：T `xor esi,esi` ↔ O `lea ebx,[ebp+36]`
- `CCBRoleState::IsRoleShelved`：T `shl eax,6` ↔ O `mov ecx,eax`
- `CCBRoleState::IsForce1`：T `dec eax` ↔ O `cmp eax,1`

**4. `branch_target`（43）**

- `CCBLineupWindow::SetFaceLineup`：T `jle @ADDR` ↔ O `jg @ADDR`
- `CCBRoleState::CombatDialogProc`：T `call edi` ↔ O `call @ADDR`
- `CCBRoleState::IsAlive`：T `jne @ADDR` ↔ O `je @ADDR`

**5. `struct_displacement`（40）**

- `CCBRoleState::GetMaxHP`：T `mov eax,dword ptr [esp+12]` ↔ O `mov eax,dword ptr [esp+4]`
- `CCBRoleState::GetMaxMP`：T `mov eax,dword ptr [esp+12]` ↔ O `mov eax,dword ptr [esp+4]`
- `CCBRoleState::GetRoleMP`：T `mov edx,dword ptr [esp+8]` ↔ O `mov ecx,dword ptr [esp+4]`

**6. `regalloc_or_shape`（39）**

- `CCBControlWindow::HandleInput`：T `mov ecx,dword ptr [edi]` ↔ O `mov eax,dword ptr [edi]`
- `CCBControlWindow::HideAll`：T `mov ecx,dword ptr [esi+80]` ↔ O `mov eax,dword ptr [esi+80]`
- `CCBLineupWindow::HideAll`：T `mov ecx,dword ptr [esi+72]` ↔ O `mov eax,dword ptr [esi+72]`

**7. `other_operand`（31）**

- `CCBAttackSequen::GetCmdSlot`：T `push 0` ↔ O `push edi`
- `CCBAttackSequen::CheckComplete`：T `mov edi,76` ↔ O `mov esi,76`
- `CCBControlWindow::CreateWithTextures`：T `xor edi,edi` ↔ O `xor esi,esi`

**8. `type_width_or_shape`（30）**

- `CCBRoleState::UpdatePanel`：T `mov al,byte ptr [esp+4]` ↔ O `mov eax,dword ptr [esp+4]`
- `CCBUI::CreateSkillWindow`：T `mov al,byte ptr [esp+4]` ↔ O `mov eax,dword ptr [ecx+1116]`
- `CEffCylinder::Init`：T `mov byte ptr [eax+8],cl` ↔ O `mov dword ptr [eax+28],edx`

## 4. 结构性差异 vs 噪声估计

- 结构性族：frame + instruction_select + branch + struct + type = **696/828 = 84.1%**。
- 低置信噪声候选：address + regalloc + other = **132/828 = 15.9%**。
- 置信度：对 Top40 样本高（计数/代表原文可复算）；对全库 1962 partial **中低**——样本按 DIFF 量降序，`CCBRoleState/CCBAttackSequen` 占比高，不能把 84.1% 线性外推。
- 建议：先修“同一根因”三族（address_imm/regalloc/struct_displacement）的小批注解/布局，再全量跑本脚本看比例是否稳定。

## 5. 覆盖与真值门槛（附录）

- probe ok 224；非空真值单元 187；门槛后 **185 单元/1622 函数**；可编译单元 218（`CCBCamControl.cpp` C1001 无 obj）；31 个可编译单元无真值。
- 42 条真值首指令地址≠入口（首字节多为 `EC/6C`），已全部剔除，完整清单见 JSON `population.truth_bad_list`。示例：
- `pal3/src/Combat/CUtil.cpp` `?RenderFrameY@CUtil@@UAEHHH@Z`：entry `0x005236E0`，首指令 `0x005236E1`，size 287
- `pal3/src/Combat/CUtil.cpp` `?Update@CUtil@@QAEHM@Z`：entry `0x00523820`，首指令 `0x00523821`，size 849
- `pal3/src/Effect/CEffSParticle.cpp` `?Render@CEffSParticle@@QAEXHHHPAHHH@Z`：entry `0x004D56B0`，首指令 `0x004D56B3`，size 213
- `pal3/src/Misc/gbCamera.cpp` `?RenderPost@gbCamera@@QAEHPAX@Z`：entry `0x004BE460`，首指令 `0x004BE465`，size 57
- `pal3/src/Misc/SaleUI.cpp` `?GetValue@SaleUI@@QAEHE@Z`：entry `0x00462220`，首指令 `0x00462221`，size 93
- `pal3/src/Misc/SaleUI.cpp` `?HandleInput@SaleUI@@QAEHHHH@Z`：entry `0x00469EB0`，首指令 `0x00469EB2`，size 2524
- `pal3/src/Effect/CEffShock.cpp` `?GetEditorObjDescription@CEffShock@@UAEPBDH@Z`：entry `0x004D4840`，首指令 `0x004D4841`，size 80
- `pal3/src/Effect/CEffExplosive.cpp` `?GetEditorObjDescription@CEffExplosive@@UAEPBDH@Z`：entry `0x004C7B70`，首指令 `0x004C7B75`，size 104
- `pal3/src/Effect/CEffExplosive.cpp` `?InitDefaultUVSet@CEffExplosive@@QAEXHH@Z`：entry `0x004C7C00`，首指令 `0x004C7C05`，size 171
- `pal3/src/Misc/UIAnimateCtrlEX.cpp` `?StepAnimation@UIAnimateCtrlEX@@QAEHXZ`：entry `0x00441D50`，首指令 `0x00441D51`，size 109
- `pal3/src/Misc/MainEquipUI.cpp` `?SetupRoleList@MainEquipUI@@QAEXHD@Z`：entry `0x0049B2E0`，首指令 `0x0049B2E1`，size 4038
- `pal3/src/Misc/MainEquipUI.cpp` `?ResetControls@MainEquipUI@@QAEXXZ`：entry `0x0049E670`，首指令 `0x0049E672`，size 451
- 其余 30 条见 JSON。全量结果仅作附录，不宣称全库模式比例已定谳。

## 6. 产物

- `data/status/asm_diff_full/summary_20261209.json`（四桶/Top40/Top8/代表原文/42条坏真值全表）
- `data/status/asm_diff_full/scan613.py`、`analyze613c.py`、`final613.py`（按 §2 命令可复跑）
