# free_functions.cpp 剩余 15 条归因与交接（#484 rev4，lead 口径）

## 0. 结论（本卡只做注解层，不追 ≤4）

- 开工 `probe_census` `2026-12-06T02:36:06`：229/ok193/fail_own36/imported0，`sum(errors)=148`；free_functions.cpp **15** 条。
- 注解层唯一可修：`globals.json 0x00bfdb84` 的 `skip` 墓碑（`orig_type=void *`）→ `int nIndex`（NPCAnimUpdate/UI 循环按 int 使用）。落地后 free_functions.cpp **15→14**。
- 最终读数 `2026-12-06T03:30:39`：229/**ok194**/fail_own35/imported0，**sum 144**；相对开工 ok +1、sum −4、ok→fail 无新增；`check`：`0 new errors + 17 frozen(advisory)`，PASS。
- 说明：03:18:25 外部并发修改 `pipeline/gen/stages/stage5_fixup.py`（+52 行，M 状态）后重跑，读数由本卡验证点 `03:14:10` 的 195/134 变为 194/144；free_functions 仍为 14 条，外部变化不计本卡，两个时点都如实列出。

## 1. 15 条逐条归因表

| # | 行 | code | 原文/表达式 | 层 | 交接 |
|---|---|---|---|---|---|
| 1 | 1523 | C2440 | `v8 = (unsigned long)(nIndex)` ← `void *nIndex` | 注解(globals) | **本卡已落** `0x00bfdb84 int nIndex` |
| 2 | 1558 | C2440 | `v15 = (void *)(g_pScriptObjArray)` → `void **` | 生成器强转 | 生成器线 (#486/#487) |
| 3-5 | 1774 | C2065/C2059/C2653 | `((VFileSystem *)&g_RoleSystemInstance)->VFileSystem::_auto_4221d0(...)` | 类名未声明 | 生成器前向声明 (emit_cpp) |
| 6-8 | 1842 | C2065/C2059/C2653 | `((scAsmDecoder *)v15)->scAsmDecoder::Execute(0,1)` | 类名未声明 | 生成器前向声明 (emit_cpp) |
| 9 | 5126 | C2653 | `int UISystem::Destroy(int nMode)` 定义 | 类名未声明 | 生成器前向声明 (emit_cpp；UISystem 在 class_exclusions，thunk 目标 CEffectSystem 重载不匹配) |
| 10 | 7068 | C2065 | `nearby_5359B0(fVal);` 无声明 | plan/函数声明缺 | plan 层 |
| 11 | 7343 | C2065 | `atexit(SingletonThunk_00539530);` 无声明 | plan/函数声明缺 | plan 层 |
| 12 | 9183 | C2373 | `void PAL3_LoadUICursor(int self)` 与旧原型冲突 | 原型重复 | plan/生成器线 |
| 13 | 9258 | C2065 | `crt_sub_00541490(&g_textureLibData + 134, v0);` 无声明 | plan/函数声明缺 | plan 层 |
| 14 | 9324 | C2065 | `SetWindowsHookExA(13, fn, ...)` `fn` 未声明 | 生成器伪变量 | 生成器线 |
| 15 | 9366 | C2440 | `v11 = (PAL3 *)g_CurrentTime;` ← double | 生成器伪码 | 生成器线 |

## 2. 三分类交接表

| 类 | 条数 | 条目 | 交给谁 | 判据 |
|---|---|---|---|---|
| 类型/类名未声明 | 7 | VFileSystem 3、scAsmDecoder 3、UISystem thunk 1 | 生成器（`emit_cpp` 的 forward-decl/类名前向声明） | 生成源码直接出现 `((类名*)...)->类名::方法`，当前不补类声明；删 `class_exclusions` 实测零收益（已回滚） |
| plan/函数声明缺 | 3 | nearby_5359B0、SingletonThunk_00539530、crt_sub_00541490 | plan 层 | plan 中为 exclude/无声明；本卡已证 `globals` 函数指针路不通（check PASS 但 probe 仍 14 条、ok 194，已回滚） |
| 其余不可修 | 5 | g_pScriptObjArray 强转、PAL3_LoadUICursor 原型重复、fn 伪变量、g_CurrentTime double→PAL3*、PAL3_LoadUICursor 连带 | 生成器/Hex-Rays 线 | 均为生成器伪码或原型重复，不在注解层 |

## 3. 落地 diff（唯一）

```diff
- "0x00bfdb84": { "type": "skip", "deleted": "...", "category": "object_interior", "orig_type": "void *" }
+ "0x00bfdb84": { "type": "int", "name": "nIndex", "category": "global", "source": "binary: NPCAnimUpdate/UI 循环按 int 读写" }
```

访问证据：`pal3/src/free_functions.cpp:1478/1513/1517/1520/1523/1542/1545` 均把 `nIndex` 当整数/循环上界；旧 `globals.h:2790 extern void * nIndex;` 导致 1523 的 `void*→int`。

## 4. 两态读数

| 时点 | generated_at | total | ok | fail_own | imported | sum | free_functions |
|---|---|---|---|---|---|---|---|
| 开工 | 2026-12-06T02:36:06 | 229 | 193 | 36 | 0 | 148 | 15 |
| 本卡验证点 | 2026-12-06T03:14:10 | 229 | 195 | 34 | 0 | 134 | 14 |
| 外部 stage5 修改后当前 | 2026-12-06T03:30:39 | 229 | 194 | 35 | 0 | 144 | 14 |

`ok→fail`：本卡只有 `free_functions` 由 fail→ok（15→14），无 ok→fail；外部 stage5 造成的 195→194 已在表中单列。

## 5. 门禁

- `python3 pipeline/cli.py check`：`0 new errors + 17 frozen(advisory)`，PASS；未改检查器、未 waive。
- `git status --porcelain` 本卡改动：`data/annotations/globals.json`（1 键）与本文档；`decompile_plan`、`structs/`、`functions.json` 的实验均已回滚。

## 6. 复跑

```bash
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py s2
python3 - <<'PY'
import json; c=json.load(open('data/status/probe_census.json')); s=c['s2']
print(c['generated_at'], s['ok'], sum(len(r['errors']) for r in s['results']))
PY
python3 pipeline/cli.py check 2>&1 | tail -1
```
