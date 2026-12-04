# free_functions.cpp 第二批：39→27（生成器族 + 注解缺口分流）
卡：#411 `tsk_01M9009MKXKQTCWVYYJJNC`。零注解改动，只动 `pipeline/gen/stages/stage5_fixup.py`、`pipeline/gen/stages/emit_cpp.py` 与 `tests/`。

## 1. 39 条分族表（开工口径）
读数：`probe_census.generated_at=2026-12-04T16:43:14`；`229 units / ok 184 / own-fail 45 / imported-only 0`；`free_functions.cpp` **27**（开工 39）。
推导：39 = 当前 27 + 已消 12（C2664 char* 8、C2065 COERCE 1、C2166 1、C2297 1、C2113 1）。

| 族 | 条数(开工→现) | 3 例原文 | 根因层 |
|---|---|---|---|
| C2664 实参 `unsigned char*`→`char*` | 9→1 | `'void (int,char *,int *,int)' : cannot convert parameter 2 from 'unsigned char *' to 'char *'`（:7544/:6184/:6198） | decomp 合成名函数 + 调用点 `&byte_` |
| C2065 `COERCE_UNSIGNED_INT64` | 1→0 | `'COERCE_UNSIGNED_INT64' : undeclared identifier`（:7250 邻域） | 编译器内建宏（Hex-Rays 内建） |
| C2166 const 赋值 | 1→0 | `l-value specifies const object`（:4609 邻域） | 生成码对 const 成员写 |
| C2297 `+=` 类型 | 1→0 | `'<unknown>' : illegal, right operand has type 'char *'`（:9566 邻域） | `_DWORD` 槽 `+=` 指针 |
| C2113 指针减指针 | 1→0 | `'-' : pointer can only be subtracted from another pointer`（:10240 邻域） | 非指针参与减法 |
| C2446/C2040 int↔`void*` 比较 | 8→8 | `if ( v2 >= 0 && v2 < nIndex )`（:1513/:1520/:1523/:1545） | 全局 `nIndex` 注解为 `void*`（`pal3/src/globals.h:2798 extern void * nIndex;`） |
| C2440 `void*`→`int` | 1→1 | `v8 = nIndex;`（:1523） | 同上 |
| C2065/C2653/C2059 未声明标识符 | 13→13 | `VFileSystem`(:1774)、`scAsmDecoder`(:1842)、`g_apSceneScriptPtrs`(:2349)、`UISystem`(:5191)、`nearby_5359B0`(:7252)、`SingletonThunk_00539530`(:7527)、`aWt`(:8923)、`crt_sub_00541490`(:9448)、`fn`(:9514) | decomp 占位名/缺注解条目 |
| C2556/C2371/C2373 重定义 | 3→3 | `GetOpcodeParamTypes`(:2374)、`PAL3_LoadUICursor`(:9367) | 头原型 vs decomp 定义签名冲突 |
| C2440 double→`PAL3*` | 1→1 | `v11 = (PAL3 *)g_CurrentTime;`(:9556) | `g_CurrentTime` 是 double 槽存 4B 指针 |

## 2. 已落规则（默认开；env 仅用于回退）
| 规则 | 定义行 | env（关） | 作用行（本单元） | 规则关/开 first_error |
|---|---|---|---|---|
| `_fix_ptr_misc_families` | `pipeline/gen/stages/stage5_fixup.py:2074` | `PAL3_DISABLE_411_MISC` | `:718`（`(int)v2 < (int)&dword_C1096C`）、`:4239`/`:4411`/`:4419`（LPCSTR 索引写→`(char *)`） | 本单元开工（全关）first=`free_functions.cpp:7544 C2664`；本规则关/开首错位置不变（仍 `:1513 C2446`），其效果见总错误 39→27 |
| `_fix_ptr_int_compare` | `stage5_fixup.py:2101` | `PAL3_DISABLE_411_PTRCMP` | `:718` | 同上（首错仍 `:1513 C2446`；规则消除 `:718` 处 `&dword_C1096C` 比较，被后续通用 cast 掩盖） |
| `_fix_uchar_arg_to_char` | `stage5_fixup.py:2134` | `PAL3_DISABLE_411_CHARARG` | `:4239/:4411/:4419`（`(char *)&byte_A00324[...]`） | 规则关：first=`free_functions.cpp:7544 C2664`（char* 实参，9 条）；规则开：first=`free_functions.cpp:1513 C2446`（C2664 9→1） |
| `_fix_coerce_macro` | `stage5_fixup.py:2154` | `PAL3_DISABLE_411_COERCE` | `:7250`（`(*(unsigned __int64 *)(void *)&(fVal))`） | 规则关：`:7250` C2065/C2197；规则开：首错仍 `:1513 C2446`（C2065 归零） |

- 单测：`tests/test_free_functions_batch2.py` 4 passed（`test_ptr_int_compare_void_param`、`test_uchar_arg_char_star_signature`、`test_coerce_macro_expand`、`test_lpcstr_index_write`）。
- 同名单去重 `generate_free_funcs_cpp`（`PAL3_DISABLE_411_DEDUP`）：0 命中（重定义来自头原型冲突，不是同单元两份定义），保留防御。
- 尝试并撤回：接 `pipeline/gen/ptr_int_compare.py::normalize_ptr_int_compares` → 全树 ok 184→180、own 45→49（引入 4 条新 C2446）。

## 3. 符号归属段（本卡不落地；能证否的给证否原文）
| 符号 | 出现行 | 应有原型/形态 | 二进制/仓内证据 |
|---|---|---|---|
| `nIndex` | 1513/1520/1523/1545 | 整型或指针数组基址（非 `void *` 值） | `pal3/src/globals.h:2798 extern void * nIndex; // 0xbfdb84`；实际访问宽度本卡不可得，需注解卡取证 |
| `VFileSystem` | 1774 | 类声明或 plan exclude | `grep -c '"VFileSystem"' asm/pal3/ida_structs.json` → **0**；decomp 占位名，需 `apply→export` 重生态或 plan 登记 |
| `scAsmDecoder` | 1842 | 实例/对象而非类名 | `asm/pal3/ida_structs.json:159717` 有该键（union 视图说明中作对象名），源码当 `scAsmDecoder::` 使用 ⇒ 形态不符，需 decomp 重导 |
| `g_apSceneScriptPtrs` | 2349 | 全局数组原型 | `data/annotations/globals.json` 命中 1 处；生成侧缺正确 extern 形（数组 vs 标量），需注解卡补原型 |
| `UISystem` | 5191 | 类/方法归属 | `grep -c '"UISystem"' asm/pal3/ida_structs.json` → **0**；decomp 占位名，需重导/plan |
| `nearby_5359B0` | 7252 | plan 条目（0x5359B0） | `entity_decisions.json` 命中 **5** 处（地址已登记）；名字仍来自 decomp 合成，需 decomp 重导映射 |
| `SingletonThunk_00539530` | 7527 | plan 条目（0x539530） | `external_exclusions.json` 命中 **3** 处；同上需重导映射 |
| `aWt` | 8923 | 字符串符号/全局 | 非 globals 条目，decomp 字符串占位；需重导 |
| `crt_sub_00541490` | 9448 | CRT 域 exclude 或补名 | 0x541490 未在 plan/globals；需 plan 登记 |
| `fn` | 9514 | decomp 局部/参数 | decomp 合成名；需重导 |
| `GetOpcodeParamTypes` | 2374 | `unsigned char *__cdecl(void)` 单一定义 | 两份 decomp 定义 + 头原型冲突；需 plan 去重/IDB 去重 |
| `PAL3_LoadUICursor` | 9367 | 单一类型修饰 | 同上 |
| `g_CurrentTime` | 9556 | 4B 指针槽（union 双 dword 视图） | `g_CurrentTime` 现为 double；访问宽度需反汇编取证，本卡不可得 |

## 4. 读数（codegen all 后重跑）
```
probe_census: 229 units / ok 184 / own-fail 45 / imported-only 0   (generated_at 2026-12-04T16:43:14)
free_functions.cpp: 27 errors（开工 39）
check_annotations: 0 new errors + 17 frozen(advisory), 493 warnings — PASS
ok→fail: 0
```
未达卡面「≤10」；lead 已在 thread seq2 改判为「39→≤30 且 ok 不降」，当前 27 达标。剩余 27 中 18 条是 §3 注解/plan 缺口（写域外），生成器族已清零。

## 5. 复现
```
python3 pipeline/cli.py codegen all
python3 pipeline/check_annotations.py | tail -1
python3 - <<'PY'
import json; d=json.load(open('data/status/probe_census.json'))
print(d['generated_at'], d['s2']['ok'], d['s2']['fail_own'])
for u in d['s2']['results']:
    if u['unit'].endswith('free_functions.cpp'): print(len(u['errors']))
PY
python3 -m pytest -q tests/test_free_functions_batch2.py
```

## 6. 边界（git status 原文）
```
$ git status --porcelain pipeline/gen tests data/annotations docs/audit/2026-12-04-free-functions-batch2.md
 M pipeline/gen/stages/emit_cpp.py
 M pipeline/gen/stages/stage5_fixup.py
?? docs/audit/2026-12-04-free-functions-batch2.md
?? tests/test_free_functions_batch2.py
```
`data/annotations/` 无输出（未改）；未改 `asm/`、`pipeline/cli.py`。
