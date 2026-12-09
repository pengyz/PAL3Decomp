# fail_own 10 单元收敛（#637）

日期：2026-12-10。目标：fail_own 10 单元逐单元根因，至少 4 个转 ok（ok 221→≥225）。

## 0. 结论

- **达标**：ON 态 census `2026-12-10T06:16:02` = **231 单元 / ok 225 / fail_own 6 / 错 20**；开工为 221/10/25（OFF 态复测 `06:23:55` 仍 221/10/25）。
- **4 个单元转 ok**：`ScriptVM.cpp`、`PalScriptMgr.cpp`、`UICursor.cpp`、`free_functions.cpp`。
- `check` 尾行：`0 new errors, 8 warnings — PASS`。
- 改动仅 `pipeline/gen/stages/stage5_fixup.py` 与 `tests/test_637_fail_units.py`；未改 `structs/`、`decompile_plan/`、`functions.json`、`globals.json`。

## 1. 10 个 fail 单元（开工清单，census 06:03 前为 221/10/25）

| 单元 | 错误数 | 首错原文（节选） |
|---|---|---|
| CCBStage.cpp | 8 | C2440 `type cast` cannot convert from `struct gbVec3D` to `float` (3174)；C2440 pmf 赋值 (5248/5250)；C2440 `int(__cdecl*)(char*,int)`→`int(__thiscall CCBStage::*)(int)` (8303)；C2227 `->ProcessKeyboard` (6561)；C2064 (8581)；C2065 `aWd`/`aWe` (10069/10258) |
| UIBigMap.cpp | 6 | C2833 `'operator )' is not a recognized operator or type` (282)；C2059/C2143 语法 (282/289)；C2440 `class OpenSceneFile`→`float` (523)；C2664 `long*`→`int*` (1763) |
| StateUI.cpp | 3 | C2664/C2440 三处 `void(__cdecl***)(...)` 函数指针形参不匹配 (2191/2209/2213) |
| CCBStageCam.cpp | 1 | C2512 `'RoleCamera' : no appropriate default constructor available` (2012) |
| MainPropUI.cpp | 1 | C2065 `'SceneMgr_FormatStatusCaption' : undeclared identifier` (1008) |
| UIManager.cpp | 1 | C2039 `'type' : is not a member of 'gbFogParam'` (108) |
| ScriptVM.cpp | 2 | C2094 `label 'arg_C' was undefined` / `label 'dword_D8BEC4' was undefined` (2068，`__asm` 操作数) |
| PalScriptMgr.cpp | 1 | C2109 `subscript requires array or pointer type` (3459，`g_gamefrm.m_bSceneLoaded[0]`，成员是 `char`) |
| UICursor.cpp | 1 | C2065 `'unknown_libname_525' : undeclared identifier` (119) |
| free_functions.cpp | 1 | C4716 `'GetGlobalUserVar' : must return a value` (4488，体仅 `JUMPOUT(0x4A1A80);`，宏为空) |

## 2. 四条通用修（stage5，env `PAL3_DISABLE_637_FAILUNITS=1` 关闭，默认开）

1. `_fix_637_asm_operand_decls`（C2094）：扫 `__asm {...}` 块内未声明的 `arg_X`/`dword_XXXXXX` 操作数，在 TU 顶部补 `static int` 声明。修 ScriptVM 2 条。
2. `_fix_637_jumpout_return`（C4716）：非 void 函数体仅 `JUMPOUT(0x...)`（`include/pal3/ida_defs.h:89` 为空宏）→ 体改为 `return 0; // C4716: JUMPOUT is empty macro`。修 free_functions 1 条。
3. `_fix_637_unknown_libname`（C2065）：TU 内出现 `unknown_libname_N(` 且无声明 → 顶部补 `extern "C" void unknown_libname_N(...);`。修 UICursor 1 条。
4. `_fix_637_member_zero_subscript`（C2109）：`g_glob.member[0]` 且 member 在生成头里是**标量**（非数组/指针）→ 去 `[0]`；全局类型取自 `pal3/src/globals.h`，成员声明取自生成头。修 PalScriptMgr 1 条。

单测：`tests/test_637_fail_units.py` 4 passed（含数组 `m_dwTrickID[0]` 不误伤、void 函数 JUMPOUT 不改）。

## 3. ON/OFF 两态读数（同口径，均 `codegen all` 内置 probe）

| 态 | census.generated_at | 单元 | ok | fail_own | 错误和 | tree_sha256 (pal3/src, 996 文件) |
|---|---|---|---|---|---|---|
| ON | 2026-12-10T06:16:02 | 231 | 225 | 6 | 20 | `3d46addd80c754544ad2d1b025ed4caa118ac27a93ccaa158b5966f6b34eda2a` |
| OFF | 2026-12-10T06:23:55 | 231 | 221 | 10 | 25 | `0dca2b79217b08d8bcfb541ca28206a3864e02b808487e4df873636f1d5cc6ca` |

`diff -rq` ON vs OFF：仅 `ScriptVM.cpp`、`PalScriptMgr.cpp`、`UICursor.cpp`、`free_functions.cpp` 与 `_manifest.json` 不同——没有其他单元漂移。

## 4. 剩余 6 单元根因（未修，供下一卡）

- **CCBStage 8**：多族混合，不是单机制：`gbVec3D` 转 `float` 的 cast（3174）、pmf 与整数/`void*` 互赋（5248/5250/8303）、`->ProcessKeyboard` 接收方类型丢失（6561）、调用式不成立（8581）、`aWd`/`aWe` 未声明（10069/10258）。
- **UIBigMap 6**：282/289 是 #519 pmf 正则把 `gbVec3D::operator-` 截成 `gbVec3D::operator` 后遗留的 `-`（本轮未改这一点）；另有 `OpenSceneFile`→`float`（523）与 `long*`→`int*`（1763）。
- **StateUI 3**：`void(__cdecl***)(...)` 三级函数指针形参与实参签名不一致（2191/2209/2213）。
- **CCBStageCam 1**：`RoleCamera` 只有带参 ctor，无默认 ctor，成员构造失败。
- **MainPropUI 1**：`SceneMgr_FormatStatusCaption`（VA 0x493e40）在 plan 里是 `exclude`（`misattributed in struct, removed`），生成端因此不发射声明。
- **UIManager 1**：`gbFogParam` 的 SDK 头只有 `mode`，decomp 用 `.type`（`include/gbengine/gbGfxManager.h:29-37`）。

## 5. 复现

```
python3 -m pytest tests/test_637_fail_units.py -q
PAL3_DISABLE_637_FAILUNITS=1 python3 pipeline/cli.py codegen all   # OFF
python3 pipeline/cli.py codegen all                                # ON
python3 -c "import json;d=json.load(open('data/status/probe_census.json'))['s2'];print(d['total'],d['ok'],d['fail_own'])"
python3 pipeline/cli.py check | grep 'new errors'
```

## 6. 边界

- 未改 `data/annotations/structs/`、`decompile_plan/`、`functions.json`、`globals.json`（`git status` 只有 stage5、tests、本 doc）。
- `codegen all` 外层 rc=1 来自 probe 对 2026-11-27 旧基线的既有漂移（OFF 同态同样 rc=1），不是本卡引入的退化；判定以 census 与 check 为准。
- 首个 ON 轮（06:03）我注入的中文行尾注释触发 check 的 `DBCS-SPLICE` 1 条新 error，已改 ASCII 注释并复跑，最终 check PASS。
