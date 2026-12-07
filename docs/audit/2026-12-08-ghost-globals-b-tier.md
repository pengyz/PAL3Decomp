# 幽灵全局 B 档：补宿主成员 15 处判定（落地 11）

日期：2026-12-08｜任务：#554（`tsk_01M98TCXB4JJT9CNX7Q6Z0`，owner 洞渊，assignee 拆骨）

## 0. 口径

- 输入：`data/status/ghost_globals.json` 的 host_interior 380 条（宿主区间内的全局视图，A 档 72 条已由 #548/#552 处理）。
- 本轮选 15 条逐条判定：宿主内偏移、全局类型、disasm 访问宽度与至少 2 处访问原文；结论只取「补成员/改名/类型冲突保留」。
- 写域只有 `data/annotations/structs/` 与本文档；`globals.json`、`globals.h/.cpp` 未改。
- PalScript 行 5–10 的偏移是 `0x18c` union 内相对值；生成头 `_ns_udts.h:274-281` 的实际绝对偏移为 +0x358/+0x359/+0x35c/+0x360/+0x368/+0x36c。
- 改名/补成员均保持 `binary_size` 不变：`tag17A7BData=48`、`tagStageRoleData=160`、`tagEffMgrData=1500`、`ScriptSystemData=4128`、`PalScript=2176`、`RoleSystem=8704`。

## 1. 15 处判定表

| # | 宿主 | 宿主偏移 | 全局名 | 访问宽度 | 访问点原文（≥2） | 结论 |
|---:|---|---:|---|---:|---|---|
| 1 | tag17A7BData | 0x20 | g_EffTableEnd | 4 | `0x4ce021: 81 f9 74 7b 7a 01 cmp ecx,0x17a7b74`；`0x4ce78a` 同形 | 补名 `m_EffTableEnd`（int，表尾边界） |
| 2 | tagStageRoleData | 0x7c | g_fCombatTimer | 4 float | `0x50d680: d9 1d dc bc 7a 01 fstp DWORD PTR ds:0x17abcdc`；`0x50d69f: d8 25 ... fsub DWORD PTR ds:0x17abcdc` | 改名 `m_fCombatTimer`，int→float |
| 3 | tagEffMgrData | 0x48 | g_EffEditorState | 4 | `0x4c12cc: b8 f4 4d 5d 00 mov eax,0x5d4df4`；`0x4c1e28` 同形 | 拆 `_tail_000` 补 `m_EffEditorState`（int） |
| 4 | ScriptSystemData | 0xbd4 | g_pBigMapRoleSystem | 4 ptr | `0x42459b: 8b 0d ec be d8 00 mov ecx,DWORD PTR ds:0xd8beec`；`0x428e2a` 同形 | 改名 `m_pBigMapRoleSystem`（RoleSystem*） |
| 5 | PalScript | union内0x1cc（绝对+0x358） | g_bPartyFormationFlag | 1 | `0x40c591: 38 1d c0 0c c1 00 cmp BYTE PTR ds:0xc10cc0,bl`；`0x40c5de: 88 1d ... mov BYTE PTR ds:0xc10cc0,bl` | 改名 `m_bPartyFormationFlag`（uchar） |
| 6 | PalScript | union内0x1cd（绝对+0x359） | g_bNpcSceneEventFlag | 1 | `0x4075b1: a0 c1 0c c1 00 mov al,ds:0xc10cc1`；`0x409125: 88 1d ... mov BYTE PTR ds:0xc10cc1,bl` | 改名 `m_bNpcSceneEventFlag`（uchar） |
| 7 | PalScript | union内0x1d0（绝对+0x35c） | g_nPrevActiveRoleIndex | 4 | `0x4078d6: 89 1d c4 0c c1 00 mov DWORD PTR ds:0xc10cc4,ebx`；`0x4aaa22: a1 ... mov eax,ds:0xc10cc4` | 改名 `m_nPrevActiveRoleIndex` |
| 8 | PalScript | union内0x1d4（绝对+0x360） | g_nActiveRoleIndex | 4 | `0x4092ca: 89 1d c8 0c c1 00 mov DWORD PTR ds:0xc10cc8,ebx`；`0x40c33c: a1 ... mov eax,ds:0xc10cc8` | 改名 `m_nActiveRoleIndex` |
| 9 | PalScript | union内0x1dc（绝对+0x368） | g_fScriptTimeScale | 4 float | `0x409141: a3 d0 0c c1 00 mov ds:0xc10cd0,eax`；`0x40c541: d9 05 ... fld DWORD PTR ds:0xc10cd0` | 改名 `m_fScriptTimeScale`（float） |
| 10 | PalScript | union内0x1e0（绝对+0x36c） | g_nMagicWaitCounter | 4 | `0x409089: 89 1d d4 0c c1 00 mov DWORD PTR ds:0xc10cd4,ebx`；`0x512f78: a1 ... mov eax,ds:0xc10cd4` | 改名 `m_nMagicWaitCounter` |
| 11 | RoleSystem | 0x1bc0（union内596） | g_pRoleSystems | 4 | `0x40700c: 68 60 5f c0 00 push 0xc05f60`；`0x4079f2` 同形 | 在 +0x196c union 的 aliases 补 `m_pRoleSystems`（int） |
| 12 | UIGameFrm | 0x290 | g_UIListBoxDlg | 对象 | `0x428e5c: b9 60 a2 db 00 mov ecx,0xdba260`；`0x428e78` 同形；decomp `UIListBox::ReinitScrollbar(&g_UIListBoxDlg)` | 保留：该地址已有 `m_bAnimLoop int`，全局实为 UIListBox(1208B) 对象，类型冲突 |
| 13 | UIGameFrm | 0x1394 | g_CCBEditorInst | 对象 | `0x4369fd: b9 64 b3 db 00 mov ecx,0xdbb364`；decomp `g_CCBEditorInst.m_dwTrickID[361]`、`&g_CCBEditorInst` | 保留：已有 `m_pDialog char*`，全局实为 CCBEditor(9624B) 对象，类型冲突 |
| 14 | Logger | 0xadc | g_nTargetSlot | 4 | `0x4ddedf: 89 2d e8 5f 5d 00 mov DWORD PTR ds:0x5d5fe8,ebp`；`0x4de33e: 8b 15 ... mov edx,DWORD PTR ds:0x5d5fe8` | 保留：偏移落在 `m_callbacks tagLoggerCallback[34]` 数组内，不是独立标量成员 |
| 15 | PalScript | 0x1c8（+456） | g_bParticleSlhtInitFlag | 4 | `0x408fe7: 8b 0d bc 0c c1 00 mov ecx,DWORD PTR ds:0xc10cbc`；`0x408ffb: 89 1d ... mov DWORD PTR ds:0xc10cbc,ebx` | 保留：与 `m_pCurrentScript` 同址；试过 union 双视图，codegen 生成匿名嵌套 union 触发 `C2501/C2027`（229 单元全红），已撤回 |

## 2. 落地方式与证据

- 11 处落地全部带 `source`（disasm 地址+指令原文）与语义名；新增成员名不含 `unk_`/`_0x`。
- `tagEffMgrData`：原 `_tail_000 char[1500]` 拆为 `m_EffMgrHeader char[72]` / `m_EffEditorState int` / `m_EffMgrTail char[1424]`，72+4+1424=1500。
- `RoleSystem`：`m_unk_0x196c` union 的 `aliases` 结构新增 `offset=596 m_pRoleSystems`；类型写 `int` 是 union 原始 4 字节视图（证据指针，但该视图不引入指针语义）；union 原有 `raw unsigned char[2184]` 不变，总长不变。
- PalScript 的 `union[3]` 原始视图保留 `m_unk_0x1cd/0x1dc/0x1e0`：若改成与 `union[2]` 同名，`this->m_xxx` 在并行 union 视图间会歧义；语义由 `union[2]` 同址成员承载，原始视图只作字节视图。
- `PalScript`：只改 `script_state` overlay 内的名字/型，未改 union 尺寸；`m_pCurrentScript` 保持 `PalScript *`。
- 类型订正仅 1 处：`m_fCombatTimer` int→float（`fstp/fsub DWORD` 两条浮点指令）。

尺寸证明命令与输出（HEAD 对比）：

```
$ python3 -c "import json; [print(c, json.load(open(f'data/annotations/structs/{c}.json'))['binary_size']) for c in ['tag17A7BData','tagStageRoleData','tagEffMgrData','ScriptSystemData','PalScript','RoleSystem']]"
tag17A7BData 48
tagStageRoleData 160
tagEffMgrData 1500
ScriptSystemData 4128
PalScript 2176
RoleSystem 8704
```

## 3. 两态读数（同窗口）

| 时点 | probe generated_at | ok | fail_own | sum_errors | globals.h | globals.cpp |
|---|---|---:|---:|---:|---:|---:|
| 开工前（#552 收尾） | 2026-12-08T00:18:15 | 204 | 25 | 79 | 2913 | 2862 |
| 本卡完成 | 2026-12-08T02:43:07 | **205** | 24 | **78** | 3152 | 3101 |

- `ok 204→205`、`sum 79→78`，不降/不增。
- h/cpp 行数变化来自同窗口 #553 的 `globals.json` 增加，不是本卡写域；本卡只改 `structs/*.json`。
- `check_annotations.py`：`0 new errors + 17 frozen(advisory), 49 warnings — PASS`（开工前 51 warnings）。
- `git status --porcelain asm/` = 0 条；`git diff --stat data/annotations/structs` 仅上述 6 文件（32+/21−）。
- apply/export：`tools/run_apply_export_idalib.py` RC=0（959 structs / 67 enums，export 时间 02:36:45）。

## 4. 回滚说明

- `g_bParticleSlhtInitFlag` 的 union 双视图尝试已撤回：`PalScript` 是 `UIWnd` 派生，codegen 对「union 内再套匿名 union 字段」生成 `_inline_PalScript_m_RoleSlotArray::$hash::$hash` 未定义类型，probe 直接 229 单元 C2027/C2146/C2501；撤回后同窗口 ok 回到 205。
- 其余 11 处无回滚。保留 4 处未改 JSON，避免把对象/数组伪装成标量。
