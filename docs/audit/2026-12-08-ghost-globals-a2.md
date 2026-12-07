# 幽灵全局 A 档第二批：h 中有 extern 的条目

生成时间：2026-12-08

## 0. 先同步 IDB，再数 h（本卡最重要的方法结论）

盘上 `globals.h` 是**旧 IDB 产物**：未跑 `apply→export` 前只有 16 条 A 档 extern；同步后 22 条全部出现（新增 g_anScriptHSPeriodTable、g_nArcSaveMoney/Add/Sub、g_nArcSaveStorePriceMod、g_nArcSaveReputation）。
因此本卡基线取**同步后**的头文件：`globals.h` 2934 行、`globals.cpp` 2862 行；后续批次必须先同步再数，否则会把“IDB 陈旧”误判成“条目不存在”。

## 1. 清单（22 条，h extern 原文）

| # | 全局名 | 地址 | 宿主类 | 宿主偏移 | h 原文 | 结果 |
|---|---|---|---|---|---|---|
| 1 | `g_apSceneScriptPtrs` | `0xd8c328` | ScriptSystemData | `0x1010` | `extern PtrArray g_apSceneScriptPtrs; // 0x00d8c328` | 保留（命中引用，回滚） |
| 2 | `g_pSceneTransitionEnd` | `0xdba0ac` | UIGameFrm | `0xdc` | `extern unsigned __int8 * g_pSceneTransitionEnd; // 0x00dba0ac` | 已删 |
| 3 | `g_fTileWidth` | `0xc1109c` | PalScript | `0x734` | `extern unsigned int g_fTileWidth; // 0x00c1109c` | 已删 |
| 4 | `g_nSceneLoadMode` | `0xd8bbec` | ScriptSystemData | `0x8d4` | `extern unsigned int g_nSceneLoadMode; // 0x00d8bbec` | 已删 |
| 5 | `g_vBigMapRoleAxisX` | `0xd8bbf0` | ScriptSystemData | `0x8d8` | `extern unsigned int g_vBigMapRoleAxisX; // 0x00d8bbf0` | 已删 |
| 6 | `g_vBigMapRoleAxisY` | `0xd8bbf4` | ScriptSystemData | `0x8dc` | `extern unsigned int g_vBigMapRoleAxisY; // 0x00d8bbf4` | 已删 |
| 7 | `g_vBigMapRoleAxisZ` | `0xd8bbf8` | ScriptSystemData | `0x8e0` | `extern unsigned int g_vBigMapRoleAxisZ; // 0x00d8bbf8` | 已删 |
| 8 | `g_vecBigMapRoleRotation` | `0xd8bc10` | ScriptSystemData | `0x8f8` | `extern unsigned int g_vecBigMapRoleRotation; // 0x00d8bc10` | 已删 |
| 9 | `g_uiBigMapRenderFlags` | `0xd8bc2c` | ScriptSystemData | `0x914` | `extern char g_uiBigMapRenderFlags[]; // 0x00d8bc2c` | 已删 |
| 10 | `g_nSceneTransitionParamA` | `0xd8bc30` | ScriptSystemData | `0x918` | `extern unsigned int g_nSceneTransitionParamA; // 0x00d8bc30` | 已删 |
| 11 | `g_nSceneTransitionParamB` | `0xd8bc34` | ScriptSystemData | `0x91c` | `extern unsigned int g_nSceneTransitionParamB; // 0x00d8bc34` | 已删 |
| 12 | `g_bScriptPauseState` | `0xd8bc38` | ScriptSystemData | `0x920` | `extern unsigned int g_bScriptPauseState; // 0x00d8bc38` | 已删 |
| 13 | `g_fTileHeight` | `0xd8bec4` | ScriptSystemData | `0xbac` | `extern unsigned int g_fTileHeight; // 0x00d8bec4` | 已删 |
| 14 | `g_fRoleRotationStepDivisor` | `0xd8c17c` | ScriptSystemData | `0xe64` | `extern unsigned int g_fRoleRotationStepDivisor; // 0x00d8c17c` | 已删 |
| 15 | `g_nScriptEventCount` | `0xd8c31c` | ScriptSystemData | `0x1004` | `extern unsigned int g_nScriptEventCount; // 0x00d8c31c` | 已删 |
| 16 | `g_pScriptEventArray` | `0xd8c320` | ScriptSystemData | `0x1008` | `extern unsigned int g_pScriptEventArray; // 0x00d8c320` | 已删 |
| 17 | `g_anScriptHSPeriodTable` | `0xdba014` | UIGameFrm | `0x44` | `extern unsigned int g_anScriptHSPeriodTable; // 0x00dba014` | 已删 |
| 18 | `g_nArcSaveMoney` | `0xdba240` | UIGameFrm | `0x270` | `extern unsigned int g_nArcSaveMoney; // 0x00dba240` | 已删 |
| 19 | `g_nArcSaveMoneyAdd` | `0xdba244` | UIGameFrm | `0x274` | `extern unsigned int g_nArcSaveMoneyAdd; // 0x00dba244` | 已删 |
| 20 | `g_nArcSaveMoneySub` | `0xdba248` | UIGameFrm | `0x278` | `extern unsigned int g_nArcSaveMoneySub; // 0x00dba248` | 已删 |
| 21 | `g_nArcSaveStorePriceMod` | `0xdba24c` | UIGameFrm | `0x27c` | `extern unsigned int g_nArcSaveStorePriceMod; // 0x00dba24c` | 已删 |
| 22 | `g_nArcSaveReputation` | `0xdba254` | UIGameFrm | `0x284` | `extern unsigned int g_nArcSaveReputation; // 0x00dba254` | 已删 |

## 2. 删除与回滚

- 从 `data/annotations/globals.json` 删除 **21** 键（2427→2406，`git diff --numstat` = `0 149`），保留 `0x00d8c328 g_apSceneScriptPtrs`。
- 回滚原因：删 `g_apSceneScriptPtrs` 后 `PalScriptMgr.cpp:3213/3233/3363/3406/3409/3415`、`free_functions.cpp:2319/2328/2339/2342` 仍引用地址别名 `dword_D8C328`，probe 出现 `C2065: dword_D8C328 undeclared identifier`；按 checklist“命中即回滚”恢复该键。
- 其余 21 名在 `pal3/src` 全树逐名 `grep -rnw` **21/21 = 0**；宿主成员见上表。

## 3. before/after 四数

| 指标 | before | after | 变化 |
|---|---|---|---|
| `globals.h` 行数 | 2934 | 2913 | **−21** |
| `globals.cpp` 行数 | 2862 | 2862 | 0 |
| probe ok | 204 | 204 | 0（不降） |
| probe sum_errors | 79 | 79 | 0（不增） |

- before census：`2026-12-08T00:18:15`；after census：`2026-12-08T01:48:59`（s2 229 单元 / ok 204 / fail 25 / imported 0）。
- `globals.cpp` 行数不变的原因：生成器把这 21 个名字的定义改写成地址别名 `dword_<ADDR>`（21 行删、21 行加），所以 cpp 行数不降；本卡不主张 cpp 行数收益。
- h 的 21 行下降与 21 条删除严格对应；另 1 条因引用回滚，未计入。

## 4. 检查与边界

- `check`：`0 new errors + 17 frozen(advisory), 51 warnings — PASS`（EXIT=0）。
- `probe`：无 `dword_D8C328` 相关 C2065，21 个删除名在 `pal3/src` 0 命中。
- `git status`：`asm/**` 空、`data/annotations/structs/` 空；本卡只改 `globals.json` + 本文件。
- 未覆盖：`globals.cpp` 中 21 条地址别名定义仍在（生成器行为），若后续要连定义一起消除，需另卡改生成器/引用，不在本卡写域。

## 5. 复跑命令

```bash
cp data/annotations/globals.json /tmp/globals_552_before.json
python3 tools/run_apply_export_idalib.py   # 必须先同步 IDB
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py s2
python3 pipeline/check_annotations.py
```
