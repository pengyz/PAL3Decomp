# OVERLAP 视图待分解 45 条：生成器/检查器不一致取证

日期：2026-12-05；任务 #475；写域 `data/annotations/structs/`。

## 0. 现状

- `check`：`0 new errors + 17 frozen(advisory), 57 warnings — PASS`
- `OVERLAP-VIEW = 45`（卡面 42 为旧快照）
- probe `2026-12-05T22:44:54`：229 / ok193 / fail_own36 / imported0 / sum 167
- 分布：g_ScreenMode 19、g_BaseVFileSystem 13、g_RoleSystemCombat 5、g_palScript 2、g_effectLogger 2、g_EffMgrData 1、g_RoleSlotBuf 1、g_ScriptSystemData 1、g_gamefrm 1。

## 1. 路径1：CPK union inline 变体（check 到 14，但编译红）

给 `CPK.m_tableU` 的 union 加 31 个 inline struct 视图变体（每个在对应 table_rel 放一个字段），`apply→export` 后：

```
OVERLAP-VIEW: 45 -> 14
check: 0 new errors + 17 frozen(advisory), 26 warnings — PASS
```

但 `codegen all` 后生成的 `pal3/src/Misc/CPKTableU.h` 只有：

```cpp
union { // +0x0
    CPKTable m_CPKTable[32768];
    tagCpkAudioOvl m_audioOvl;
};
```

31 个 inline struct 变体没有发射。`global_overlap.build_overlap_table` 已按 IDA `data_members` 把访问改写成 `g_ScreenMode.m_Cpk2.m_view_g_nSaveDataSize` 等，编译报：

```
CEffMgr.cpp(997): C2039 'm_view_g_nSaveDataSize' : is not a member of 'CPKTableU'
gbBinkVideo.cpp(2654): C2039 'm_view_dword_800000' : is not a member of 'CPKTableU'
UICoverFrm.cpp / UIEmote.cpp / Camera.cpp 同
```

probe：229 / ok190 / fail_own39 / sum177（+10 错）。已整体回退 CPK.json。

## 2. 路径2：具名结构 tagCPKGlobalViews（check 无收益）

新建 `tagCPKGlobalViews`（24 个不重叠字段，覆盖 24/31 个别名），作为 `m_tableU` 的具名 union 变体 `m_globalViews`：

- apply/export 后 `ida_structs` 的 `_inline_CPK_m_tableU` 确实有 `m_globalViews` 和 `tagCPKGlobalViews`；
- 但 `OVERLAP-VIEW` 仍 45：`global_overlap.member_at_offset` 不把具名变体内部字段折算到 CPK 偏移（只对 inline struct 展开）。
- 已回退，并删除临时 `tagCPKGlobalViews.json`。

## 3. 根因

- 检查器/改写器认 IDA `data_members`（inline union 变体会被导出）；
- 生成器只发射 union 的普通成员，**不发射 inline struct 变体**；
- 两边对同一份注解的视图不同步，所以“check 降到14”必然换来编译红。

## 4. 需要

生成器补齐 union inline variant 发射（或在 global_overlap 改写前过滤“生成器不会发射的变体”）。这是 pipeline 修复，不在本卡写域。

## 5. 复跑

```
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py check 2>&1 | grep -c 'OVERLAP-VIEW'
python3 pipeline/cli.py codegen all --skip-probe
python3 probe_compile.py all
```

## 6. 本卡交付：doc-only（新增落地 0）

**本卡新增落地 = 0。** `ScriptSystemData` 两个成员是 #472 已落库并签收的收益，本卡只复核、不重复计入：

| owner | 偏移 | 成员 | 类型 | binary_size |
|---|---|---|---|---|
| ScriptSystemData | 0xe94 | m_iniReadBufHead | unsigned char[96] | 未变 |
| ScriptSystemData | 0xfa0 | m_scriptMgrStringBufferHead | unsigned char[4] | 未变 |

## 7. 当前 45 条的四类归因（check 23:1x，OVERLAP-VIEW=45）

| # | owner | alias | owner 偏移 | 归因 |
|---|---|---|---|---|
| 1 | g_EffMgrData | g_EffEditorState | +0x48 | 值未知的待分解占位 |
| 2 | g_effectLogger | FileName | +0x80 | 真可落但需生成器/类型确认 |
| 3 | g_effectLogger | g_nTargetSlot | +0xadc | 真可落但需生成器/类型确认 |
| 4 | g_BaseVFileSystem | g_nSaveDataSize | +0xb7348 | 16KB 键型重叠（CPK.m_tableU arena） |
| 5 | g_ScreenMode | g_PlayerAttBuffer | +0x66328 | 16KB 键型重叠（CPK.m_tableU arena） |
| 6 | g_ScreenMode | g_PalScriptTemplate | +0x7171e | 16KB 键型重叠（CPK.m_tableU arena） |
| 7 | g_ScreenMode | g_PlayerAttBuffer2 | +0x82528 | 16KB 键型重叠（CPK.m_tableU arena） |
| 8 | g_ScreenMode | g_PlayerAttTemplate | +0x82828 | 16KB 键型重叠（CPK.m_tableU arena） |
| 9 | g_PlayerAttBuffer2 | g_PlayerAttTemplate | +0x300 | 值未知的待分解占位 |
| 10 | g_RoleSlotBuf | g_pRoleSystems | +0x1bc0 | 值未知的待分解占位 |
| 11 | g_ScriptSystemData | g_vRotateAxis | +0x908 | 真可落但需生成器（同址全局归属） |
| 12 | g_RoleSystemCombat | g_AISelectItems | +0x1168 | 基类子对象区（RoleSystemCombat 内嵌对象） |
| 13 | g_RoleSystemCombat | g_AISelectSkills | +0x1268 | 基类子对象区（RoleSystemCombat 内嵌对象） |
| 14 | g_BaseVFileSystem | dword_800000 | +0x33e88 | 16KB 键型重叠（CPK.m_tableU arena） |
| 15 | g_ScreenMode | dword_AABC04 | +0x7142c | 16KB 键型重叠（CPK.m_tableU arena） |
| 16 | g_BaseVFileSystem | byte_80AB19 | +0x3e9a1 | 16KB 键型重叠（CPK.m_tableU arena） |
| 17 | g_BaseVFileSystem | byte_80AB20 | +0x3e9a8 | 16KB 键型重叠（CPK.m_tableU arena） |
| 18 | g_BaseVFileSystem | byte_80AB21 | +0x3e9a9 | 16KB 键型重叠（CPK.m_tableU arena） |
| 19 | g_BaseVFileSystem | byte_80AC01 | +0x3ea89 | 16KB 键型重叠（CPK.m_tableU arena） |
| 20 | g_BaseVFileSystem | byte_80AC02 | +0x3ea8a | 16KB 键型重叠（CPK.m_tableU arena） |
| 21 | g_BaseVFileSystem | byte_80AC03 | +0x3ea8b | 16KB 键型重叠（CPK.m_tableU arena） |
| 22 | g_BaseVFileSystem | byte_80AC04 | +0x3ea8c | 16KB 键型重叠（CPK.m_tableU arena） |
| 23 | g_BaseVFileSystem | byte_80AC05 | +0x3ea8d | 16KB 键型重叠（CPK.m_tableU arena） |
| 24 | g_BaseVFileSystem | byte_80AC06 | +0x3ea8e | 16KB 键型重叠（CPK.m_tableU arena） |
| 25 | g_BaseVFileSystem | byte_80AC07 | +0x3ea8f | 16KB 键型重叠（CPK.m_tableU arena） |
| 26 | g_ScreenMode | dword_AABC03 | +0x7142b | 16KB 键型重叠（CPK.m_tableU arena） |
| 27 | g_ScreenMode | dword_AABEF7 | +0x7171f | 16KB 键型重叠（CPK.m_tableU arena） |
| 28 | g_ScreenMode | byte_AABEF8 | +0x71720 | 16KB 键型重叠（CPK.m_tableU arena） |
| 29 | g_ScreenMode | byte_AABEF9 | +0x71721 | 16KB 键型重叠（CPK.m_tableU arena） |
| 30 | g_ScreenMode | byte_ABAB09 | +0x80331 | 16KB 键型重叠（CPK.m_tableU arena） |
| 31 | g_ScreenMode | byte_ABC000 | +0x81828 | 16KB 键型重叠（CPK.m_tableU arena） |
| 32 | g_ScreenMode | byte_ABC001 | +0x81829 | 16KB 键型重叠（CPK.m_tableU arena） |
| 33 | g_ScreenMode | word_ABC002 | +0x8182a | 16KB 键型重叠（CPK.m_tableU arena） |
| 34 | g_ScreenMode | dword_ABC00B | +0x81833 | 16KB 键型重叠（CPK.m_tableU arena） |
| 35 | g_ScreenMode | byte_ABC00C | +0x81834 | 16KB 键型重叠（CPK.m_tableU arena） |
| 36 | g_ScreenMode | byte_ABC00D | +0x81835 | 16KB 键型重叠（CPK.m_tableU arena） |
| 37 | g_ScreenMode | word_ABC00E | +0x81836 | 16KB 键型重叠（CPK.m_tableU arena） |
| 38 | g_ScreenMode | byte_ABE000 | +0x83828 | 16KB 键型重叠（CPK.m_tableU arena） |
| 39 | g_ScreenMode | byte_ABE00B | +0x83833 | 16KB 键型重叠（CPK.m_tableU arena） |
| 40 | g_palScript | dword_C109F0 | +0x88 | 值未知的待分解占位 |
| 41 | g_palScript | byte_C10A0E | +0xa6 | 值未知的待分解占位 |
| 42 | g_RoleSystemCombat | byte_17A8EF6 | +0x40e | 基类子对象区（RoleSystemCombat 内嵌对象） |
| 43 | g_RoleSystemCombat | byte_17A8EF7 | +0x40f | 基类子对象区（RoleSystemCombat 内嵌对象） |
| 44 | g_gamefrm | dword_DBA2B0 | +0x2e0 | 值未知的待分解占位 |
| 45 | g_RoleSystemCombat | dword_17A9B50 | +0x1068 | 基类子对象区（RoleSystemCombat 内嵌对象） |

计数：值未知的待分解占位 6；真可落但需生成器/类型确认 2；16KB 键型重叠（CPK.m_tableU arena） 31；真可落但需生成器（同址全局归属） 1；基类子对象区（RoleSystemCombat 内嵌对象） 5；合计45。

说明：`g_ScreenMode` 实际类型 `gbBinkVideo`，size 1,835,912=2×CPK(917,948)+0x10；32 条全部落在 `CPK.m_tableU`（CPK+0x88）内，属同一 arena 的键型重叠，需生成器 union 视图（见 §1–§3）。

## 8. 本卡改动边界

- 本卡只新增/修改本 doc；`data/annotations/structs/` 与 `globals.json` 无本卡新增改动（CPK/union 实验已全部回退）。
- `globals.json` 现存 90 行 `unk_*→dword_*` 改动不是本卡产生的，属其它卡/外部状态，本卡未触碰。
- 42→≤20 的落地路径交 #477（生成器 `CPKTableU` 与注解 `_inline_CPK_m_tableU` 双副本）；本卡按 doc-only 收口。
