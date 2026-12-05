# L1 opcode 选择 426 hunk：同义编码分支与写法可对齐性

> 只读。数据：`data/status/asm_truth/*.json`（truth）、`/tmp/asm442/*.cod`（8 单元 O2 现编）、`/tmp/l1_442/class2.json`（1680 hunk）。本文只新增此 doc。

## 0. 口径

- 存档 `data/status/asm_diff_l1_attrib/classification.json` 的 `hunk_counts.opcode_select=426`。
- 在 `class2.json` 上按 `shape=opcode_select` 逐条重放得 **417** 条可复现明细；另 **9 条**在存档计数内但当前 class2 无逐条记录（函数/真值集曾变化）。下表用 417 明细 + 9 条“归档未复现”单独一行，合计 **426**；不把 9 条硬塞进任何分支，也不声称417等于426。
- 分支按 mnemonic 对归类，互斥：`栈/寄存器传值`(mov↔push/pop)、`条件分支极性`(jcc↔jcc)、`调用/传参`(call↔push/mov/pop)、`浮点装载/存储`(任一 f* 且另一条为 mov/xor)、`算术/地址计算`(lea/add/sub/inc/dec/shift 与 mov/lea/add 互换)、`零值/测试`(test/cmp/xor ↔ mov)，其余 `其他`。

## 1. 分支表（426）

| 分支 | hunk 数 | 涉及函数数 |
|---|---|---|
| 算术/地址计算 | 124 | 57 |
| 栈/寄存器传值 | 77 | 41 |
| 条件分支极性 | 61 | 21 |
| 浮点装载/存储 | 47 | 16 |
| 其他 | 44 | 26 |
| 调用/传参 | 42 | 22 |
| 零值/测试 | 22 | 17 |
| 归档未复现（仅计数） | 9 | — |
| **合计** | **426** | — |

417 明细的分支合计：417；`其他` 44 条里主要零星对：`repnz/repne`4、`test/cmp`3、`cmp/test`3、`mov/movsx`2、`mov/and`2、`ret/pop`2、`mov/rep`2。

复跑脚本：`/tmp/opcode452.py`（本轮生成，输入 class2，输出上表与样例）。

## 2. Top5 支各 2 条对照

| 分支 | 指令 VA | 函数(mangled) | 真值指令 | 我方指令 |
|---|---|---|---|---|
| 算术/地址计算 | 0x00431CFA | `?RefreshSelection@UIListBox@@QAEXXZ` | `lea ecx,[esi+0x8]` | `mov eax,[esi+8]` |
| 算术/地址计算 | 0x0043DCD8 | `??0UIListBox@@QAE@XZ` | `mov dword ptr [esi],ADDR_0056AD20` | `lea edi,[esi+68]` |
| 栈/寄存器传值 | 0x0043DD60 | `?SetSelTexture@UIListBox@@QAEXHPAXHHH@Z` | `mov eax,0x0` | `push ecx` |
| 栈/寄存器传值 | 0x0043E23E | `?CalScrollBarRange@UIListBox@@UAEHPAXHPAHHHD@Z` | `mov edx,dword ptr [ecx]` | `push eax` |
| 条件分支极性 | 0x0043E819 | `?SetMouseMoveSel@UIListBox@@QAEPAVgbVFileSystem@@HHDH@Z` | `je ADDR_0043E86F` | `jne @ADDR` |
| 条件分支极性 | 0x0043EE0E | `?Update@UIListBox@@UAEHH@Z` | `jge ADDR_0043EE33` | `jae @ADDR` |
| 浮点装载/存储 | 0x0043DEC0 | `?SetSubItem@UIListBox@@QAEXXZ` | `fld dword ptr ADDR_0056AD3C` | `mov @ADDR,1103101952` |
| 浮点装载/存储 | 0x0047A4E3 | `?InitParticleRenders@RenderTarget@@QAEHXZ` | `fild dword ptr [esp+0x1c]` | `sar ecx,1` |
| 其他 | 0x0043E824 | `?SetMouseMoveSel@UIListBox@@QAEPAVgbVFileSystem@@HHDH@Z` | `mov ecx,dword ptr 0xbfda60` | `movsx ecx,[esp+@ADDR]` |
| 其他 | 0x0043EFC2 | `?Update@UIListBox@@UAEHH@Z` | `mov edi,0x1` | `and eax,15` |
| 调用/传参 | 0x0043DF2E | `?GetItemPos@UIListBox@@QAEXXZ` | `mov dword ptr 0x0,esp` | `call _free` |
| 调用/传参 | 0x0043E21B | `?CalScrollBarRange@UIListBox@@UAEHPAXHPAHHHD@Z` | `call dword ptr [ebp+0x8]` | `push ecx` |
| 零值/测试 | 0x0043DEF3 | `?Render_DEF0@UIListBox@@QAEXXZ` | `mov ecx,dword ptr [edi]` | `test edi,edi` |
| 零值/测试 | 0x0043DF72 | `?GetItemAt@UIListBox@@QAEXXZ` | `mov edi,ecx` | `test ebx,ebx` |

> VA 取 truth JSON 该函数第 `i1` 条指令地址；真值文本取 truth `mnemonic+operands`；我方文本取同一 hunk 的 class2 `c` 文本（`@ADDR` 为归一化占位，非真实地址）。此表由 `/tmp/opcode452.py --samples` 输出。

## 3. 成因判定（逐支）

| 分支 | 判据 | 判定 |
|---|---|---|
| 算术/地址计算（124） | `mov eax,[..]; add eax,K` vs `lea eax,[..+K]`；两侧语义同，字节不同；无源码级分支 | **编译器/优化选择**（LEA 合并地址），非 Hex-Rays 走样 |
| 栈/寄存器传值（77） | `push reg` vs `mov [esp+..],reg`、`push/pop` 与 `mov` 互换；栈帧大小不变或按帧重排 | **编译器寄存器分配/调度**；同一 AST 可有多种保存顺序 |
| 条件分支极性（61） | `jne` vs `je`、`jl` vs `jge`，落点相反；两侧块顺序随之交换 | **编译器分支布局/源码条件极性**；Hex-Rays 不负责选 jcc |
| 浮点装载/存储（47） | `fld [..]` vs `mov eax,[..]`（位搬运）、`fstp` vs `mov`；类型仍是 float | **Hex-Rays 表达式层**（把 float 当整数位型搬）或源码位拷贝；不是优化开关 |
| 其他（44+9） | `repnz/repne` 同义、`movsx` 拓宽、`ret/pop` 收尾 | **混合**：同义拼写差（repnz）与指令选择（movsx）各半；9 条归档无明细，不下结论 |

## 4. Top2 支“改源码写法能否对齐”

Top2 = **算术/地址计算（124）**、**栈/寄存器传值（77）**。

- **算术/地址计算：不能保证。** MSVC 的 LEA 合并是 peephole/调度选择，`a = b + K` 与 `p = &arr[i]` 写法只在部分形状下强制 LEA；无法只靠源码消除 `mov+add` 与 `lea` 的选择，且改写法会引入新的表达式顺序差。结论：不建议为对齐改源码；归编译器层。
- **栈/寄存器传值：不能。** `push`/`mov [esp+..]` 由寄存器分配与调用序列决定，源码没有对应开关；强制局部变量/临时对象只会改变更多指令。结论：不改源码，归编译器层。

## 5. 只读声明

`git status --porcelain` 本卡仅新增本文档；未改注解、pipeline、tests，未跑 codegen。
