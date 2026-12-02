# A 类洞首批落库（#323）

只改 12 个 `data/annotations/structs/*.json` 与本文；共 15 个成员（12 类）。每条均为「类方法区间内、disasm 直接访问该偏移」的访问形证据，类型按访存宽度取。

## 1. 落地清单

| # | 类 | 偏移 | 成员 | 类型 | 证据（指令原文） |
|---|---|---|---|---|---|
| 1 | UITitle_JDHY | 0x160 | `m_nLayoutTop` | `int` | 0x45e9f9 mov DWORD PTR [esi+0x164],ebx；相邻 0x160 同属 LayoutCalcRects 布局块 |
| 2 | UITitle_JDHY | 0x164 | `m_nLayoutRowHeight` | `int` | 0x45e9f9 mov DWORD PTR [esi+0x164],ebx；0x45e9f1 起写 0x20 |
| 3 | RenderTarget | 0x60 | `m_bDeviceValid` | `int` | 0x48f042 mov DWORD PTR [esi+0x60],0x0（ValidateDevice） |
| 4 | RenderTarget3 | 0x8 | `m_nTargetDesc` | `int[4]` | 0x4b6646 mov eax,DWORD PTR [esi+0x10]（Begin）；0x4b6e20 Resolve 读 m_ptr_4 |
| 5 | ScriptVM | 0x18 | `m_nObjectCacheIndex` | `int[2]` | 0x4366dc mov eax,DWORD PTR [ecx+0x18]（GetObjectByID） |
| 6 | CCBRoleState | 0x58 | `m_nPanelUpdateState` | `int[2]` | 0x4dc30d mov ecx,DWORD PTR [ecx+0x58]（UpdatePanel） |
| 7 | PalScriptMgr | 0x368 | `m_nRoleMoveTarget` | `int` | 0x42e6d1 mov eax,DWORD PTR [esi+0x368]（CmdRoleMoveDirect） |
| 8 | PalScriptMgr | 0x50C | `m_nFrameScriptId` | `int[2]` | 0x42f5da mov DWORD PTR [esi+0x510],eax（ExecuteFrame） |
| 9 | TaskBookUI | 0x100 | `m_nEntryTimeBase` | `int[2]` | 0x454f47 fsub DWORD PTR [edi+0x104] |
| 10 | PalScript | 0xAC | `m_bEmoteFlags` | `unsigned char[4]` | 0x43783a mov BYTE PTR [esi+0xad],cl（Op_RoleEmote） |
| 11 | UICursor | 0x20 | `m_nCursorMode` | `int[3]` | 0x5352b2 mov DWORD PTR [esi+0x28],0x24；Update 读 0x2c pData |
| 12 | UIScenePanel | 0x3648 | `m_bSettingsUIFlags` | `unsigned char[4]` | 0x44c761 mov BYTE PTR [esi+0x3648],bl（CreateSettingsUI） |
| 13 | StateUI | 0x2699C | `m_aRoleDialogParams` | `int[21]` | 0x483953 lea ebp,[esi+0x2699c]；随后 21 个 dword 循环写 0x2699c..0x269ec（0x269f0 起为 UIRoleDialog 子对象） |
| 14 | StateUI | 0x25B88 | `m_aNavItemParams` | `int[32]` | 0x48494d mov DWORD PTR [esi+0x25b88],edx；RebuildNavPage 连续写 0x25b88..0x25c04（32 dword） |
| 15 | LineupUI | 0x25A58 | `m_aParScrollParams` | `int[32]` | 0x4827dd mov DWORD PTR [esi+0x25a58],edx；AutoScrollParticles 连续写 0x25a58..0x25ad4（32 dword） |

## 2. 生成物核对

`codegen all --skip-probe` RC=0、cpp=229；生成头出现全部 15 个成员，例：
- `pal3/src/UI/StateUI.h:28` → `int m_aNavItemParams[32]; // +0x25B88`；`:36` → `int m_aRoleDialogParams[21]; // +0x2699C`
- `pal3/src/Misc/LineupUI.h:48` → `int m_aParScrollParams[32]; // +0x25A58`
- `pal3/src/Render/RenderTarget3.h:14` → `int m_nTargetDesc[4]; // +0x8`；`pal3/src/Render/RenderTarget.h:42` → `int m_bDeviceValid; // +0x60`
- `pal3/src/Misc/ScriptVM.h:17` → `int m_nObjectCacheIndex[2]; // +0x18`；`pal3/src/UI/UICursor.h:19` → `int m_nCursorMode[3]; // +0x20`；`pal3/src/Misc/UIScenePanel.h:119` → `_BYTE m_bSettingsUIFlags[4]; // +0x3648`

对应 `_gap_` 占位已被成员取代：`grep -c "_gap_0x2699c\|_gap_0x25b88\|_gap_0x25a58"` 在三个头文件为 0。反编译文本两态可查：`pal3/src/UI/StateUI.cpp` 用 `m_aNavItemParams`/`m_aRoleDialogParams` 共 80 处、旧名 `m_unk_0x25b88` 0 处；`pal3/src/Misc/LineupUI.cpp` 用 `m_aParScrollParams` 33 处。

## 3. 前 20 处 A 洞筛选

| # | 类/偏移 | 洞长(B) | 命中 | 访问站点原文 | 所属函数 | 推导类型×长度 | 结论 |
|---|---|---|---|---|---|---|---|
| 1 | CCBStage 0xa8 | 671872 | 2631 | `0x40d069 cmp BYTE PTR [ecx+0x264],0x1`（首命中，后续散点） | `CCBStage::CheckValid(int)@0x0040d010` | 证据不足 | B：散点，无连续成员 |
| 2 | CEffMgr 0x0 | 2332 | 620 | 本类方法多视图访问，无连续段 | `CEffMgr` 多方法 | 证据不足 | B：散点 |
| 3 | UIScene 0xd4 | 132 | 586 | `[esi+0xd4]` 多处独立读写 | `UIScene` 多方法 | 证据不足 | B：散点 |
| 4 | UITitle_JDHY 0x160 | 8 | 430 | `0x45e9f9 mov DWORD PTR [esi+0x164],ebx`；同块写 0x160 | `UITitle_JDHY::LayoutCalcRects` | int×2 | A→落 `m_nLayoutTop`/`m_nLayoutRowHeight` |
| 5 | ScriptVM 0x24 | 124 | 408 | 多个独立 dword 视图，无统一数组步长 | `ScriptVM::ExecuteOpcode` 等 | 证据不足 | B：内部多视图 |
| 6 | UIRoleSelectDialog 0x360 | 1216 | 372 | 独立偏移读写，无连续写满 | 多方法 | 证据不足 | B：散点 |
| 7 | PropUI 0x64bc | 1172 | 209 | 区间内含子对象基址，偏移不连续 | `PropUI` 多方法 | 证据不足 | B：子对象偏移混合 |
| 8 | CCBStage 0x48 | 16 | 166 | 回调指针/整型混用 | `CCBStage` 多方法 | 证据不足 | B：类型混用 |
| 9 | RoleSystem 0x196c | 2184 | 134 | 散点字段 | 多方法 | 证据不足 | B：散点 |
| 10 | CCBRoleState 0x68 | 28 | 118 | `0x4dc30d mov ecx,DWORD PTR [ecx+0x58]`（相邻洞 0x58） | `CCBRoleState::UpdatePanel` | int×2 | A→落 0x58（0x68 仍留 B） |
| 11 | UIScenePanel 0x58 | 256 | 117 | 基类子对象区，派生类不重复声明 | — | — | B：基类区 |
| 12 | CCBUIPanel 0x58 | 272 | 96 | 同上 | — | — | B：基类区 |
| 13 | LineupUI 0x1118 | 16 | 92 | 只有一次读，缺写点 | `LineupUI` 某方法 | 证据不足 | B：类型不足 |
| 14 | StateUI 0x2699c | 84 | 90 | `0x483953 lea ebp,[esi+0x2699c]` 后循环写 21 dword | `StateUI::ctor` | int×21 | A→落 `m_aRoleDialogParams[21]` |
| 15 | StateUI 0x11b0 | 16 | 86 | 仅 sizeof/单点 | — | 证据不足 | B：访问不足 |
| 16 | UISceneFrm 0xb30 | 424 | 82 | 散点 | 多方法 | 证据不足 | B：散点 |
| 17 | ScriptVM 0xac | 48 | 82 | int 视图与字节视图并存 | `ScriptVM` | 冲突 | B：类型冲突 |
| 18 | LineupUI 0x25a58 | 128 | 70 | `0x4827dd mov DWORD PTR [esi+0x25a58],edx` 连续写 32 dword | `LineupUI::AutoScrollParticles` | int×32 | A→落 `m_aParScrollParams[32]` |
| 19 | MainEquipUI 0x31d24 | 4940 | 68 | 散点 | 多方法 | 证据不足 | B：散点 |
| 20 | StateUI 0x25b88 | 128 | 64 | `0x48494d mov DWORD PTR [esi+0x25b88],edx` 连续写 32 dword | `StateUI::RebuildNavPage` | int×32 | A→落 `m_aNavItemParams[32]` |

其余 7 个落地点来自同轮小洞扫描：RenderTarget 0x60、RenderTarget3 0x8、ScriptVM 0x18、CCBRoleState 0x58、PalScriptMgr 0x368/0x50c、TaskBookUI 0x100、PalScript 0xac、UICursor 0x20、UIScenePanel 0x3648。

## 4. 读数与「本卡中性」两态对照

- `check`：`0 new errors + 19 frozen(advisory), 111 warnings — PASS`（apply/export 前后均 PASS）。
- `apply/export`：RC=0，907 structs / 67 enums；`codegen all --skip-probe` RC=0，cpp 229。
- 带本卡填充：`probe s2` = 229 total / **ok 172** / own-fail 57 / imported 0；`sum(errors)=566`（/tmp/p323.json）。
- 临时移除 12 个 JSON 的 15 个成员、同树重生成后：`probe s2` 仍 = 229 / **172** / 57 / 0；`sum(errors)=566`；失败单元集合与带填充时**完全相同**（/tmp/p323b.json）⇒ 本卡对编译面零影响，172 与卡面 174 的差来自并发代码面退化，不是本卡。
- `match`：报 L1 229→111、matched 1382→644/686、coverage paired 109→47、LOST 122，baseline 被 ratchet 自动还原并写 `data/status/archive/s4_diff_detail_regressed_20261202T235502.json`；这是当前树整体编译退化（大量单元不可编译）造成的总体收缩，不是本卡 15 个成员造成（两态 probe 已证）。
- 结论（当时）：卡面门禁（ok≥174、sum≤489、L1≥229）在当时树**不可达**；本卡自身可证中性。

### 4.1 并发修复 #324 落地后的复测（2026-12-03 00:17，仍是带本卡填充的同一棵树）

| 指标 | 数值 | 卡面门禁 | 结论 |
|---|---|---|---|
| census | 229 / **ok 174** / fail 55 / imported 0 / **sum_errors 489** | ok≥174、sum≤489 | 达标 |
| match | **L1 241**（matched 1484/1611，partial 1082，unmatched 290；L1 rate 18.2%） | L1≥229 | 达标 |
| check | `0 new errors + 19 frozen(advisory), 111 warnings — PASS` | 0 new | 达标 |

两态中性仍成立：带 15 成员与临时移除成员两次 codegen 的失败单元集合完全相同；本节读数是在 `pal3/src` 已重新生成、带全部 15 成员的状态下取得，`data/status/s4_baseline.json` 未手工重锚（match 的自动 ratchet 值已还原为 229）。

## 5. 未覆盖/后续

- 大洞（CCBStage 671,872B、CEffMgr 2,332B、UIRoleSelectDialog 1,216B、PropUI 1,172B 等）仍留 B；要填必须先拿到连续成员证据（ctor 初始化循环或整段写点），当前只有散点访问。
- StateUI 0x2699c 的 21 dword 与 LineupUI 0x25a58 的 32 dword 依据「连续写满整段」判长；若后续发现循环是 20/31 项，应回退到实际长度。
- 卡面「449 处 / 514,832 B」与 `docs/audit/2026-12-03-hole-ab-census.md` 的 A 218 处 / 774,102 B 口径不同；本文按后者。

## 6. 复跑命令
```bash
python3 pipeline/cli.py check
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py s2 --out /tmp/p323.json
python3 pipeline/cli.py match
```
