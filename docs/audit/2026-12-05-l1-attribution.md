# L1 停滞归因：partial 样本 asm-diff 差异归类与上界（只读）

生成时间：2026-12-05T06:43:19+08:00。基线：`data/status/s4_baseline.json`（mtime 2026-12-05 06:30:30）`match_L1=277`、`partial=1166`。

## 0. 复跑命令

八个单元的 COD 于 2026-12-05 06:42:21–06:42:24 现编（`tools/vc6/Bin/CL.EXE`，`/O2 /Ob2 /Oi /Ot /Oy /FAcs`，include 顺序 `/tmp/inc414`、`tools/vc6/Include`、`include`、`include/pal3`、`pal3/src`）：

```bash
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit UIListBox --cod /tmp/asm442/UIListBox.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit RenderTarget --cod /tmp/asm442/RenderTarget.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit CCBLineupWindow --cod /tmp/asm442/CCBLineupWindow.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit AStarPathFinder --cod /tmp/asm442/AStarPathFinder.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit CEffObj --cod /tmp/asm442/CEffObj.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit CEffgbParticle --cod /tmp/asm442/CEffgbParticle.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit UISceneMap --cod /tmp/asm442/UISceneMap.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit UIFrameWnd --cod /tmp/asm442/UIFrameWnd.cod --json
```

`asm_v5_diff_run.py` 是只读副本（原 `/tmp/asm_v5_442.py`），`TRUTH_DIR=data/status/asm_truth`；八个单元的原始输出已落 `data/status/asm_diff_l1_attrib/<Unit>.json`，汇总在 `summary.json`，hunk 级分类在 `classification.json`。

## 1. 八单元四数

| 单元 | truth 函数 | 生成函数 | same | reloc_only | diff | missing | 基线 partial |
|---|---:|---:|---:|---:|---:|---:|---:|
| UIListBox | 60 | 65 | 4 | 8 | 47 | 1 | 52 |
| RenderTarget | 38 | 40 | 7 | 4 | 27 | 0 | 27 |
| CCBLineupWindow | 16 | 21 | 2 | 2 | 10 | 2 | 12 |
| AStarPathFinder | 14 | 16 | 4 | 4 | 6 | 0 | 6 |
| CEffObj | 6 | 8 | 3 | 2 | 1 | 0 | 1 |
| CEffgbParticle | 14 | 17 | 3 | 0 | 11 | 0 | 12 |
| UISceneMap | 16 | 18 | 3 | 2 | 11 | 0 | 11 |
| UIFrameWnd | 15 | 18 | 2 | 1 | 11 | 1 | 12 |
| **合计** | **179** | **203** | **28** | **23** | **124** | **4** | **133** |

说明：`missing` 是生成侧函数被删/改名；`reloc_only` 是 canonic 指令相同、仅重定位/立即数不同。`diff` 行按下方分类。

## 2. 差异归类（按 hunk）

对 124 个 `diff` 函数做 `SequenceMatcher` 对齐，共 **1,647 个非 equal hunk**；类别按「指令大类 × 差异形态」：

| 形态 | hunk 数 | 涉及函数 | 该类为唯一形态的函数（可直达 L1） | 典型指令大类 |
|---|---:|---:|---:|---|
| operand_diff（同助记符、操作数不同） | 556 | 85 | 2 | integer→integer 452、control→control 83、float→float 53 |
| insert_delete（多/少指令） | 562 | 107 | 12 | integer→∅ 267、∅→integer 229、∅→control 18 |
| opcode_select（助记符不同） | 426 | 99 | 8 | integer→integer 238、control→control 62、float→integer 31 |
| stack_frame（push/pop/sub esp 差异） | 63 | 31 | 0 | integer→integer 63 |
| norm_gap（仅 V5 归一差异） | 40 | 21 | 1 | mov/mov 23、jcc 等 |
| **合计** | **1,647** | — | **23** | — |

高频助记符对：`mov/mov` 301、`mov/∅` 168、`∅/mov` 99、`mov/push` 49、`lea/lea` 44、`call/call` 43、`∅/push` 40、`push/push` 39、`fcomp/fcomp` 34、`cmp/cmp` 24。

## 3. Top3 系统性差异（原字节/我方字节）

### 3.1 insert_delete（562 hunk / 107 函数，最大类）

- `RenderTarget::ResetHorizontal`（partial）：真值首指令 `0x004BE8D8 C7 06 10 F5 56 00  mov DWORD PTR [esi],0x56F510`（写 vtable）；我方 COD 同函数从 `00000  56  push esi` 开始，整段 vtable 写入缺失。
- `UIListBox::SetDefaultSel`（partial）：真值 `0x0043EBA0 8B 41 1C  mov eax,[ecx+0x1C]`、`0x0043EBA3 8B 51 14 mov edx,[ecx+0x14]`、`0x0043EBA6 2B C2 sub eax,edx`；我方 COD 全函数只有 `00000  C3 ret`，三指令整段缺失。

**归因**：生成函数体缺少原程序的成员读取/初始化块；不是 V5 归一，属 decomp/注解或生成器遗漏。前两例的 L1 还夹杂其它形态，不能只靠“补一段”直接转 L1。

### 3.2 opcode_select（426 hunk / 99 函数）

- `RenderTarget::Init`（partial）：真值 `0x00486CE0 8B C1 mov eax,ecx`、`0x00486CE2 8B D0 mov edx,eax`、`0x00486CE4 33 C9 xor ecx,ecx`；我方 `00000 33 C0 xor eax,eax`、`00002 89 41 04 mov [ecx+4],eax`、`00005 89 41 08 mov [ecx+8],eax`。首指令选择与返回值来源不同。
- `UIListBox::SetSubItem`（partial）：真值 `0x0043DEC0 D9 05 3C AD 56 00 fld DWORD PTR [0x56AD3C]`、`0x0043DEC6 DC C0 fadd st,st`、`0x0043DEC8 D9 1D F0 02 D9 00 fstp DWORD PTR [0xD902F0]`；我方 `00000 C7 05 00 00 00 00 00 00 C0 41 mov DWORD PTR [0],0x41C00000`（常量 12.0 直接落盘）。

**归因**：前者是源函数实现不同（返回 this/ecx 被改成 xor），后者是常量折叠/全局读被折叠成立即数；属源码/生成器，不是单纯签名或归一。

### 3.3 operand_diff（556 hunk / 85 函数）

- `CEffObj::~CEffObj`（partial）：真值 `0x004C0620 8A 44 24 04 mov al,[esp+4]`、`0x004C0624 56 push esi`、`0x004C0625 8B F1 mov esi,ecx`；我方 `00000 C7 01 00 00 00 00 mov [ecx],0`、`00006 C3 ret`（清 vptr + ret，未读 flag、未析构成员）。
- `UIListBox::AddColumn`（partial）：真值 `0x0043DEA0 A1 3C AD 56 00 mov eax,[0x56AD3C]`、`0x0043DEA5 A3 F4 02 D9 00 mov [0xD902F4],eax`；我方 `00000 C7 05 00 00 00 00 00 00 40 41 mov DWORD PTR [0],0x41400000`（全局读被折叠为 12.0）。

**归因**：同一助记符下操作数来源不同——全局读常量折叠、成员/返回值缺失；多数与注解/类型或生成器常量传播有关，非 V5 归一。

> 附：`norm_gap` 5 类示例 `UIFrameWnd::UIFrameWnd`：真值 `0x0043BB78 C7 06 B8 AC 56 00 mov [esi],0x56ACB8`；我方 `00008 C7 06 00 00 00 00 mov [esi],offset flat:@ADDR` + `0000E E8 00 00 00 00 call @ADDR`，属 `offset flat:`/符号地址文本差异，改归一器可让 V5 记 SAME，但**不改变真实 L1**（L1 已对重定位 don't-care）。

## 4. L1 上界推导

记样本 `D=124` 个 diff 函数，严格定义“修掉某机制 → 函数转 L1”只能对**该类为唯一差异形态**的函数计数：

- 唯一 insert_delete：12
- 唯一 opcode_select：8
- 唯一 operand_diff：2
- 唯一 norm_gap：1（仅工具误报，不计真实 L1）

因此**样本内严格上界 = 22 个函数**（不含 norm_gap 的 1）；若把 norm_gap 也算进 V5 的 SAME 统计则为 23，但真实 L1 不变。

外推到全库：当前 `partial=1166`，样本差函数/partial 比 `124/133=0.932`，按同样形态比例粗估：

```
1166 × (22 / 124) ≈ 206.9 个函数
```

即“把所有单一形态机制都修到完美”的**乐观上界约 +207 L1**（从 277 到约 484）；这是上界不是承诺，前提是全库差异形态与 8 单元同分布。

**为什么停滞**：124 个 diff 中 **101 个函数含 ≥2 种形态**（81.5%），修任一类只减少差异、不把函数整体变 L1；只有 23 个单形态函数可直接贡献 L1（真实 22）。所以应按“同函数多形态合并修”立项，而不是只修最大 hunk 类。先修 insert_delete 的收益上界是 12 个函数/样本，但会顺带缩小 107 个函数的差异面。

## 5. 只读边界

本卡只新增 `data/status/asm_diff_l1_attrib/` 与本 doc；未改注解、tests，未跑 codegen/probe/match（COD 写在 `/tmp/asm442`，不落仓库）。

`git status --porcelain` 实读（含并发任务在途改动，全部不属于本卡）：

```text
 M data/status/adjudication_queue.json
 M data/status/pal3_registry.jsonl
 M data/status/s4_baseline.json
 M data/status/s4_diff_detail.json
 M pipeline/gen/stages/stage5_fixup.py
 M thirdparty/ghidra-mcp
 M thirdparty/pal3-redivivus
?? data/status/asm_diff_l1_attrib/
?? docs/audit/2026-12-05-l1-attribution.md
```

前 7 个 M 在本卡开工前即存在（并发 `#436/#437` 等写域），本卡未写入、未回退；本卡产物只有末尾两行未跟踪文件。
