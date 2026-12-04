# free_functions 缺口 plan 层落地（#417）

## 0. 结论
- 13 行中本卡可做 6 条 plan 决策（不碰 globals/structs/functions）；其余 7 条属 globals/structs 层或非 plan 可解，留给后续卡。
- `check`：`0 new errors + 17 frozen(advisory), 493 warnings — PASS`（2026-12-04T17:55）。
- 两态 `codegen all`：改前/改后 free_functions 均 **27 errors / ok 184**（时间 17:48:16 / 17:52:57），本卡 plan 决策零退化、零收益（不改变生成文本）。
- 改动仅 3 个 plan 文件（`git diff --stat`）：class_exclusions +18、entity_decisions +21、external_exclusions +22/−11。

## 1. 6 条落地（plan 字段直写 + 证据≥2）
| # | 文件:行 | VA/键 | decision | reason | skip_reason | basis（全文） | 证据1 / 证据2 |
|---:|---|---|---|---|---|---|---|
| 1 | `external_exclusions.json:4377` | 0x00541490 | exclude | compiler_thunk | null（skip_payload.skip_reason=`jmp_alias_to_005415c0`） | `0x541490 e9 2b 01 00 00 jmp 0x5415c0（纯跳转别名，非CRT初始化）` | `0x541490 e9 2b 01 00 00 jmp 0x5415c0`；`0x541635 e9 56 fe ff ff jmp 0x541490` |
| 2 | `external_exclusions.json:4085` | 0x00539530 | exclude | compiler_global_init_stub | null（skip_payload.skip_reason=`global_object_init_thunk_to_005375f0`） | `0x539530 b9 50 15 7b 01 mov ecx,0x17b1550; e9 b6 e0 ff ff jmp 0x5375f0（全局对象构造/析构 thunk）` | `b9 50 15 7b 01; e9 b6 e0 ff ff jmp 0x5375f0`；`GetSaveDataManager_005394f0.json:7 atexit(SingletonThunk_00539530)` |
| 3 | `entity_decisions.json:18959` | 0x00432870 | exclude | compiler_global_init_stub | null | `0x432870 b9 58 c3 d8 00 mov ecx,0xd8c358; e9 d6 00 00 00 jmp 0x432950（全局对象 ctor thunk）` | `0x432870 b9 58 c3 d8 00; e9 d6 00 00 00 jmp 0x432950`；`0x432860 e8 0b 00 00 00 call 0x432870` + 目标 `432950 8b c1; c7 00 9c ab 56 00` |
| 4 | `entity_decisions.json:18970` | 0x005414a0 | decompile | game_logic | null | `0x5414a0 SEH prologue + PAL3_InitGame 0x404800 调用点；真实函数，按函数名参与生成` | `0x5414a0 6a ff 68 38 8f 56 00 …` SEH；`PAL3_InitGameint_00404800.json:98 PAL3_LoadUICursor(...)` |
| 5 | `class_exclusions.json:11` | UISystem | exclude | pal3a_only | null | `decomp 0 命中；IDB 无该类` | `grep -r UISystem asm/pal3/decomp`=0；`grep -c '"UISystem"' asm/pal3/ida_structs.json`=0 |
| 6 | `class_exclusions.json:2` | VFileSystem | exclude | pal3a_only | null | `60 decomp 文件提及，仅 LoadScene_00422950.json:48 一处实际调用；IDB 无该类` | `LoadScene_00422950.json:48 VFileSystem::_auto_4221d0(...)`；`grep -c '"VFileSystem"' asm/pal3/ida_structs.json`=0 |

## 2. 13 行逐条结论（类别码：LANDED / OUT-OF-SCOPE / ALREADY / NON-SYMBOL）
| 符号 | 结论 | 类别码 | 本卡可做/不可做 |
|---|---|---|---|
| nIndex | 真全局（0xbfdb84，dword 读 6+处） | OUT-OF-SCOPE | 属 globals，需另卡改类型 `int` |
| VFileSystem | PAL3A-only 假类（IDB 无类） | LANDED | class exclude |
| scAsmDecoder | 真函数（对象名被当类；IDB 无类） | OUT-OF-SCOPE | 导出器把实例名当类名，需重导 |
| g_apSceneScriptPtrs | 真全局（tagPtrArray 视图） | OUT-OF-SCOPE | globals 层 |
| UISystem | PAL3A-only 假类 | LANDED | class exclude |
| nearby_5359B0 | 真函数（0x5359B0） | ALREADY | 已有 plan 条目；改名需语义证据，本卡未动 |
| SingletonThunk_00539530 | 全局构造 thunk | LANDED | reason 修正 |
| aWt | 假符号（fopen 模式串 "wt"） | NON-SYMBOL | 生成器字符串规则 |
| crt_sub_00541490 | 纯跳转别名（非 CRT） | LANDED | reason 修正 |
| fn | decomp 参数（SetWindowsHookEx 回调） | NON-SYMBOL | 非符号 |
| GetOpcodeParamTypes | 真函数（重复定义） | OUT-OF-SCOPE | `grep -n GetOpcodeParamTypes data/annotations/decompile_plan/*.json`=0，plan 无键；需 IDB/plan 去重 |
| PAL3_LoadUICursor | 真函数 | LANDED | plan decompile 条目 |
| g_CurrentTime | 真全局（double/双 dword 视图） | OUT-OF-SCOPE | globals 层，需反汇编核宽度 |

## 3. 复跑
```bash
python3 pipeline/cli.py check
python3 pipeline/cli.py codegen all   # 末态 229 cpp；probe 17:52:57 ok184/fail45
git diff --stat data/annotations/decompile_plan
```

## 4. 只读边界
```text
 M data/annotations/decompile_plan/class_exclusions.json
 M data/annotations/decompile_plan/entity_decisions.json
 M data/annotations/decompile_plan/external_exclusions.json
```
其余 `M`（pipeline/gen、logs、thirdparty）与 `??`（历史卡产物）均为开工前既有，本卡未触碰。
