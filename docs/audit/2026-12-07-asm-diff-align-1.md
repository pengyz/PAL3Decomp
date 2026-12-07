# #532 asm diff 对齐第一批（只读归因，不落注解）

日期：2026-12-07　任务：#532　口径：lead seq3/seq4 改为 doc+status，只读归因

## 0. 为什么重跑而不是复用旧归因

`data/status/asm_diff_l1_attrib/` 是 2026-12-05T06:43 的产物，其 baseline 记 `match_L1=277`；当前 `data/status/s4_baseline.json` 为 `symbols 2157 / matched 1995 / match_L1 328 / partial 1475`。两代不同，旧清单不能当本卡输入，故重跑。

## 1. 取数方法与命令

1. 单编三单元（MSVC6 项目优化参数 `/O2 /Ob2 /Oi /Ot /Oy`），`/FAc` 出清单：
   - `UIListBox.cpp` / `RenderTarget.cpp` / `CCBLineupWindow.cpp` 均编译 ok；
2. 用 `tools/asm_v5_diff.py --unit <U> --cod <U>.cod --json` 对齐真值（`data/status/asm_truth/<U>.json`）；
3. 结果落 `data/status/asm_diff_align_1/<U>.json`（本 doc 的全部四数/前 3 行由它复算）。

工具侧两个已记录问题（不在本卡写域，未改）：
- `tools/asm_diff.py:117` `obj_for_unit` 用了 `hashlib` 但文件未 `import hashlib` ⇒ `--obj` 缺省路径模式直接 `NameError`；本卡改用 `--cod` 绕过。
- `--obj`（objdump）与 `--cod`（CL /FAc）两条入口的归一结果不同：同一 obj 在 `--obj` 下 58 diff/0 reloc，在 `--cod` 下 44 diff/14 reloc；本 doc 统一用 `--cod`。

## 2. 三单元四数（同一命令）

| 单元 | same | reloc_only | diff | missing | truth函数 | 生成函数 |
|---|---|---|---|---|---|---|
| UIListBox | 0 | 14 | 44 | 2 | 60 | 65 |
| RenderTarget | 1 | 14 | 23 | 0 | 38 | 40 |
| CCBLineupWindow | 0 | 4 | 10 | 2 | 16 | 21 |

## 3. 每单元 diff 前 3 条逐条归因

> 三类：**A 注解类型/偏移错**、**G 生成器语法/形态差**、**U 不可对齐（真值函数↔指令错位/编译器产物）**。本轮只做初判，下一卡复核。

### UIListBox

| # | 函数 | VA + 原字节（前16） | 真值首3 / 生成首3 | 归因 | 处置 |
|---|---|---|---|---|---|
| 1 | `?RefreshSelection@UIListBox@@QAEXXZ` | `0x00431cd0` `6a ff 68 cb f9 55 00 64 a1 00 00 00 00 50 64 89` | T(19): `push @ADDR; push @ADDR; mov eax,0`；C(12): `push esi; mov esi,ecx; call @ADDR` | **G**：真值带 SEH 帧（`6a ff 68 …`），生成源码无异常框架 | 下一卡：查是否有 `try` 被 decomp 丢；否则记 U |
| 2 | `??0UIListBox@@QAE@XZ` | `0x0043dcd0` `56 8b f1 e8 c8 7d 00 00 c7 06 20 ad 56 00 c7 46` | T(8): `push esi; mov esi,ecx; call @ADDR`；C(14): `push esi; push edi; mov esi,ecx` | **A（待核）**：生成多 `push edi`+14 条，疑某成员数组长度/初始化多余 | 下一卡核 UIListBox 字段表与 ctor 初始化列表 |
| 3 | `??_GUIListBox@@UAEPAXI@Z` | 同族 delete 形（s4 行 `??_G`） | T(11): …`call @ADDR`；C(14): …`mov [esi],offset` | **G**：生成端 delete 形多写 vptr | 下一卡核 dtor intent（product_of/role） |

### RenderTarget

| # | 函数 | VA + 原字节（前16） | 真值首3 / 生成首3 | 归因 | 处置 |
|---|---|---|---|---|---|
| 1 | `?InitParticleRenders@RenderTarget@@QAEHXZ` | `0x0047a400` `83 ec 0c 53 55 8b e9 56 57 c7 44 24 10 3c 00 00` | T(123): `sub esp,12; push ebx; push ebp`；C(148): `sub esp,40; push ebx; mov ebx,ecx` | **G**：栈帧 0x0c→0x28、指令数 +25（局部未复用） | 下一卡：核对局部变量合并/`/Oy` 形态 |
| 2 | `?Init@RenderTarget@@QAEPAHXZ` | `0x00486ce0` `8b c1 8b d0 33 c9 89 0a 89 4a 04 89 4a 08 c7 00` | T(8): `mov eax,ecx; mov edx,eax; xor ecx,ecx`；C(6): `xor eax,eax; mov [ecx+4],eax; …` | **A（待核）**：返回形/成员偏移疑致生成侧清零顺序不同 | 下一卡核 RenderTarget 字段 `+4/+8/+0xc` |
| 3 | `?RenderWithEffects@RenderTarget@@UAEHXZ` | `0x0048eb40` `83 ec 0c 53 55 56 57 8b f9 e8 a2 f2 fa ff 33 c0` | T(211): `sub esp,12; push ebx; push ebp`；C(231): `sub esp,36; push ebx; push ebp` | **G**：栈帧 0x0c→0x24、+20 条 | 同 #1 |

### CCBLineupWindow

| # | 函数 | VA + 原字节（前16） | 真值首3 / 生成首3 | 归因 | 处置 |
|---|---|---|---|---|---|
| 1 | `??1CCBLineupWindow@@UAE@XZ` | `0x0051b180` `6a ff 68 78 73 56 00 64 a1 00 00 00 00 50 64 89` | T(20): `push @ADDR; push @ADDR; mov eax,0`；C(2): `mov [ecx],offset; jmp @ADDR` | **G**：complete dtor 只发 vptr+jmp，未发 20 条体（dtor intent/角色判定疑） | 下一卡核 `product_of`/`dtor` 角色与体发射 |
| 2 | `??_GCCBLineupWindow@@UAEPAXI@Z` | s4 行 `??_G` | T(11): `push esi; mov esi,ecx; call @ADDR`；C(12): 多 `mov [esi],offset` | **G**：delete 形多 vptr 写 | 同 #1 |
| 3 | `?HideAll@CCBLineupWindow@@UAEXXZ` | `0x0051b4b0` `53 56 57 8b f1 e8 86 29 f2 ff 8b 4e 48 33 db 3b` | T(78): `push ebx; push esi; push edi`；C(96): 同前 3 条，后续 +18 条 | **G**：循环/分支展开差（同前 3 条后分叉） | 下一卡：取首分歧处指令对 |

## 4. 下一张落地卡可直接执行的改法清单（按风险排序）

1. **零布局风险（先做）**：`UIListBox::??_G` / `CCBLineupWindow::??_G` / `??1` 的 dtor 角色核对——先确认 `role/product_of` 与 `dtor_intent` 选中体，再决定是否补 `declaration_only`；只改 `flags/role`，不动 offset。
2. **ctor 多余初始化**：`UIListBox` ctor 的 +6 条（`push edi` 起）——按成员表核对是否存在“数组长度被高估/多初始化”的字段；只改长度/类型，`binary_size` 不变。
3. **栈帧差**（RenderTarget 两函数）：先不落注解，属生成器局部合并问题，转生成器卡。
4. **不可对齐/需重导**：UIListBox RefreshSelection 的 SEH 帧若 decomp 确无 `try`，归 U；记 #410 truth 重建需求。

## 5. 边界

- 本卡未改 `data/annotations/structs/`、未改 `asm/**`、未改 `pal3/src/**`。
- `check` 尾部（本卡前后同）：`0 new errors + 17 frozen(advisory), 65 warnings — PASS`。
- `census generated_at`：`2026-12-07T16:20:08`（本卡未跑 codegen）。
