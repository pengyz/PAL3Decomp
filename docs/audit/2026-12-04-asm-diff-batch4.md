# V5 asm-diff 第四批：Effect/Combat 四单元
复跑命令（doc 开头，可直接粘贴）：
```bash
cd /home/peng/workspace/PAL3Decomp
python3 /tmp/asm_v5_421.py   # 读 data/status/asm_diff_batch4/*.json + /tmp/asm421/*.cod
python3 tools/verify_asm_truth.py data/status/asm_diff_batch4/CCBSkillWindow.json data/status/asm_diff_batch4/CCBStageEffect.json data/status/asm_diff_batch4/CEffCylinder.json data/status/asm_diff_batch4/CEffShock.json
```
## 0 覆盖区间
- 本卡只新增 `data/status/asm_diff_batch4/` 与本文档；生成侧 COD 写 `/tmp/asm421/`（不落仓库）。- 未改 `pal3/`、`pipeline/`、注解；Scene/Script 目录当前无 ok 单元，故四单元从 Effect/Combat 取。
### 0.1 覆盖函数区间（防下批重复）

| 单元 | 函数数 | 首函数 VA | 末函数结束 VA | truth 区间 |
|---|---:|---|---|---|
| CCBSkillWindow | 7 | 0x0051B860 | 0x0051C87A | [0x0051B860,0x0051C87A) |
| CCBStageEffect | 4 | 0x00508E30 | 0x0050908F | [0x00508E30,0x0050908F) |
| CEffCylinder | 18 | 0x004C2620 | 0x004CA99A | [0x004C2620,0x004CA99A) |
| CEffShock | 12 | 0x004D3280 | 0x004D4C25 | [0x004D3280,0x004D4C25) |

本批只覆盖以上四个区间；Scene/Script 无 ok 单元，未覆盖，下批不得重复本四区间。

## 1 四单元四数与函数数
| 单元 | 路径 | truth 函数 | 生成函数 | same | reloc_only | diff | missing |
|---|---|---:|---:|---:|---:|---:|---:|
| CCBSkillWindow | `pal3/src/Combat/CCBSkillWindow.cpp` | 7 | 9 | 2 | 1 | 4 | 0 |
| CCBStageEffect | `pal3/src/Combat/CCBStageEffect.cpp` | 4 | 11 | 0 | 0 | 4 | 0 |
| CEffCylinder | `pal3/src/Effect/CEffCylinder.cpp` | 18 | 20 | 2 | 0 | 15 | 0 |
| CEffShock | `pal3/src/Effect/CEffShock.cpp` | 12 | 18 | 2 | 0 | 10 | 0 |

合计 truth 41 函数 / 3378 指令；生成 58 函数。
## 2 diff 逐条（首分歧）
| # | 单元 | 函数 | idx | truth 原文 | 生成原文 | 归因（三分类） | n(truth/cg) |
|---:|---|---|---:|---|---|---|---|
| 1 | CCBSkillWindow | OnMessage@CCBSkillWindow | 10 | `push 1` | `call @ADDR` | 生成器可修（寄存器/局部/归一） | 32/32 |
| 2 | CCBSkillWindow | 1CCBSkillWindow | 2 | `mov eax,0` | `mov eax,fs:__except_list` | 生成器可修（SEH/栈帧） | 20/24 |
| 3 | CCBSkillWindow | HideAll@CCBSkillWindow | 0 | `push esi` | `push ebx` | 生成器可修（寄存器/局部/归一） | 64/82 |
| 4 | CCBSkillWindow | Create@CCBSkillWindow | 12 | `mov [edi+168],ebx` | `mov ecx,[esp+@ADDR]` | 注解可修（成员布局） | 428/420 |
| 5 | CCBStageEffect | 0CCBStageEffect | 2 | `mov eax,0` | `mov eax,fs:__except_list` | 生成器可修（SEH/栈帧） | 61/90 |
| 6 | CCBStageEffect | 1CCBStageEffect | 2 | `mov eax,0` | `mov eax,fs:__except_list` | 生成器可修（SEH/栈帧） | 60/86 |
| 7 | CCBStageEffect | Destroy@CCBStageEffect | 0 | `mov eax,@ADDR` | `mov @ADDR,1094713344` | 注解可修（全局/成员类型） | 3/3 |
| 8 | CCBStageEffect | GetLinkerIndex@CCBStageEffect | 0 | `fld @ADDR` | `mov @ADDR,1103101952` | 注解可修（全局/成员类型） | 4/2 |
| 9 | CEffCylinder | ProcessData@CEffCylinder | 0 | `push ebx` | `push ecx` | 生成器可修（寄存器/局部/归一） | 77/73 |
| 10 | CEffCylinder | CheckState@CEffCylinder | 0 | `push esi` | `push ecx` | 生成器可修（寄存器/局部/归一） | 44/44 |
| 11 | CEffCylinder | Init@CEffCylinder | 4 | `mov [eax+8],cl` | `mov [eax+28],edx` | 生成器可修（寄存器/局部/归一） | 52/40 |
| 12 | CEffCylinder | 1CEffCylinder | 0 | `mov [ecx],@ADDR` | `push -1` | 生成器可修（寄存器/局部/归一） | 2/86 |
| 13 | CEffCylinder | ResetState@CEffCylinder | 32 | `mov ecx,@ADDR` | `mov ecx,offset flat:@ADDR` | 生成器可修（寄存器/局部/归一） | 104/100 |
| 14 | CEffCylinder | Create@CEffCylinder | 0 | `push ebp` | `sub esp,1028` | 生成器可修（寄存器/局部/归一） | 213/174 |
| 15 | CEffCylinder | Destroy@CEffCylinder | 0 | `sub esp,32` | `sub esp,8` | 生成器可修（寄存器/局部/归一） | 141/124 |
| 16 | CEffCylinder | UpdateFrame@CEffCylinder | 0 | `push ebp` | `sub esp,16` | 生成器可修（寄存器/局部/归一） | 257/254 |
| 17 | CEffCylinder | RenderEffectPass@CEffCylinder | 3 | `lea ebx,[ecx+12]` | `push esi` | 生成器可修（寄存器/局部/归一） | 188/195 |
| 18 | CEffCylinder | GetEditorTaskDescription@CEffCylinder | 3 | `jmp [eax*4+@ADDR]` | `jmp @ADDR[eax*4]` | 生成器可修（寄存器/局部/归一） | 54/78 |
| 19 | CEffCylinder | GetEditorObjDescription@CEffCylinder | 0 | `inc esp` | `mov eax,[esp+@ADDR]` | 生成器可修（寄存器/局部/归一） | 33/45 |
| 20 | CEffCylinder | InitDefaultUVSet@CEffCylinder | 0 | `sub esp,8` | `push ebp` | 生成器可修（寄存器/局部/归一） | 61/65 |
| 21 | CEffCylinder | LoadTexture@CEffCylinder | 0 | `sub esp,2048` | `sub esp,1028` | 生成器可修（寄存器/局部/归一） | 44/53 |
| 22 | CEffCylinder | ProcCommonTask@CEffCylinder | 1 | `push ebp` | `push ebx` | 生成器可修（寄存器/局部/归一） | 273/275 |
| 23 | CEffCylinder | UpdateGeometry@CEffCylinder | 1 | `push ebp` | `push ebx` | 生成器可修（寄存器/局部/归一） | 381/385 |
| 24 | CEffShock | GetEditorTaskDescription_3280@CEffShock | 13 | `mov [eax+12],@ADDR` | `ret 4` | 生成器可修（寄存器/局部/归一） | 17/14 |
| 25 | CEffShock | 0CEffShock | 1 | `xor eax,eax` | `push edi` | 生成器可修（寄存器/局部/归一） | 36/34 |
| 26 | CEffShock | AllocEffect@CEffShock | 0 | `push 4272` | `push ecx` | 生成器可修（寄存器/局部/归一） | 9/13 |
| 27 | CEffShock | RenderEffectPass@CEffShock | 3 | `lea ebx,[ecx+12]` | `push esi` | 生成器可修（寄存器/局部/归一） | 188/198 |
| 28 | CEffShock | UpdateSegment@CEffShock | 0 | `push esi` | `push ecx` | 生成器可修（寄存器/局部/归一） | 35/40 |
| 29 | CEffShock | StartShock@CEffShock | 9 | `push ebx` | `fstp -4+[esp+@ADDR]` | 生成器可修（浮点表达式/常量折叠） | 90/89 |
| 30 | CEffShock | GetEditorTaskDescription@CEffShock | 3 | `jmp [eax*4+@ADDR]` | `jmp @ADDR[eax*4]` | 生成器可修（寄存器/局部/归一） | 54/78 |
| 31 | CEffShock | GetEditorObjDescription@CEffShock | 0 | `inc esp` | `mov eax,[esp+@ADDR]` | 生成器可修（寄存器/局部/归一） | 21/27 |
| 32 | CEffShock | CreateGeom@CEffShock | 0 | `sub esp,20` | `sub esp,16` | 生成器可修（寄存器/局部/归一） | 62/63 |
| 33 | CEffShock | LoadTexture@CEffShock | 0 | `push ebx` | `push ebp` | 生成器可修（寄存器/局部/归一） | 77/71 |

三类归因计数：注解可修 3、生成器可修 30、Hex-Rays 边界 0。
## 3 可执行注解修复条目（3 条，证据各 2 条）

| # | 类 | 偏移 | 现类型 | 建议类型 | 证据1 | 证据2 |
|---:|---|---:|---|---|---|---|
| 1 | `global` | `0x0056FF84` | 未登记 | `float g_fEffectBaseValue=12.0f` | `0x00509060 A1 84 FF 56 00 mov eax,[0x56FF84]`；随后 `0x00509065 A3 64 BC 7A 01 mov [0x17abc64],eax` | `0x00509080 D9 05 84 FF 56 00 fld dword ptr [0x56FF84]`；RAW `0x16FF84`=`00 00 40 41`=12.0f |
| 2 | `CCBSkillWindow` | `0x50` | `UIListBox *[1]` | `UIListBox *` | `0x0051C13D 8B 4E 50 mov ecx,[esi+0x50]`，单次解引用作对象 this，随后 `mov [esi+0x50],edi` 清空 | 类 `binary_size=84(0x54)`，`0x50` 后仅 4B；`Create` 只传单指针给 `UIListBox` 方法，decomp `m_pSkillList[0]` 是假索引 |
| 3 | `tagStageRoleData` | `0x4` | `int` | `float`（或 union int/float） | `0x00509065 A3 64 BC 7A 01 mov [0x17abc64],eax`，eax 来自12.0f位型 `0x41400000` | 同族 `0x0` 已标 float（`0x00509088 D9 1D 60 BC 7A 01 fstp [0x17abc60]`），0x4 同为effect参数 float 槽 |

- 条目1 预期效果：`Destroy`/`GetLinkerIndex` 不再把12.0f常量折叠写死，生成侧发全局读取。
- 条目2 预期效果：去掉 `[0]` 假索引，`CCBSkillWindow` 的创建/销毁调用类型一致。
- 条目3 预期效果：`g_StageRoleData.m_nEffParamBase4` 类型与浮点写一致，消除 int/float 位型裂脑。

## 4 只读与工作树
```
M data/annotations/decompile_plan/entity_decisions.json
 M data/annotations/globals.json
 M data/annotations/structs/InputSystem.json
 M data/annotations/structs/ScriptSystemData.json
 M data/status/adjudication_queue.json
 M data/status/link_census.json
 M data/status/link_unresolved_buckets.json
 M data/status/vtable_transform_failures.md
 M pipeline/_logs/loop_apply.log
 M pipeline/_logs/loop_codegen.log
 M pipeline/_logs/loop_export.log
 M pipeline/_logs/loop_probe.log
 M pipeline/gen/stages/emit_cpp.py
 M pipeline/gen/stages/stage5_fixup.py
 M pipeline/ida/export_full.py
 M thirdparty/ghidra-mcp
 M thirdparty/pal3-redivivus
?? data/status/asm_diff_batch4/
?? data/status/hexrays_boundary/
?? docs/audit/2026-12-04-asm-diff-batch2.md
?? docs/audit/2026-12-04-c2065-c2039.md
?? docs/audit/2026-12-04-c2109-batch.md
?? docs/audit/2026-12-04-c2440-batch4.md
?? docs/audit/2026-12-04-free-functions-batch2.md
?? docs/audit/2026-12-04-hexrays-boundary-evidence.md
?? tests/test_free_functions_batch2.py
?? tests/test_qual_call_receiver.py
?? tests/test_reg_subscript_reads.py
```
本卡新增：`data/status/asm_diff_batch4/`、`docs/audit/2026-12-04-asm-diff-batch4.md`；无 `pal3/`/`pipeline/` 改动。
## 5 truth 校验
`python3 tools/verify_asm_truth.py ...` 四文件合计 `TOTAL functions=41 instructions=3378 errors=0 / RESULT: PASS`。
