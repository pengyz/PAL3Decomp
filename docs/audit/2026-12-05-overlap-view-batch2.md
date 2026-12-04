# 空框视图批2：178 条 OVERLAP-VIEW 按 owner 收敛

日期：2026-12-05 · 卡 #437 · 只读之外仅改 `data/annotations/structs/RoleSystem.json` + 本 doc + `data/status/overlap_view_batch2.json`。

## 0. 复跑命令

```bash
python3 pipeline/check_annotations.py > /tmp/check437_before.txt 2>&1
grep -c "OVERLAP-VIEW" /tmp/check437_before.txt   # 178
# 落地后
python3 pipeline/check_annotations.py > /tmp/check437_after.txt 2>&1
grep -c "OVERLAP-VIEW" /tmp/check437_after.txt     # 113
```

判据实现：`pipeline/check_annotations.py:_member_offset_map` 递归 inline union/struct（lead #434 落地的 `cc840872d`）；`OVERLAP-VIEW` 只认“owner 成员表里存在该精确 offset”，不认范围覆盖。

## 1. 178 条分桶（开工）

| # | owner | 条数 | offset（十六进制） | 性质 |
|---:|---|---:|---|---|
| 1 | g_RoleSystemCombat | 101 | 0x380, 0x384, 0x38c, 0x390, 0x394, 0x398, 0x39c, 0x3a0, 0x3a4, 0x3a8, 0x3ac, 0x3b0, 0x3b4, 0x3b8, 0x3bc, 0x3c0, 0x3c4, 0x3c8, 0x3cc, 0x3d0, 0x3d4, 0x3d8, 0x3dc, 0x3e0, 0x3e4, 0x3e8, 0x3f0, 0x3f4, 0x3f8, 0x40c, 0x40d, 0x40e, 0x40f, 0x410, 0x698, 0x9f8, 0x9fc, 0xafc, 0xe24, 0xe28, 0xe2c, 0xe30, 0xe34, 0xe38, 0xe3c, 0xe3d, 0xe3e, 0xe3f, 0xe48, 0xe49, 0xe4a, 0xe4b, 0xe4c, 0xe4d, 0xe4e, 0xe4f, 0xe50, 0xe54, 0xe58, 0xe5c, 0xe5d, 0xe5e, 0xe5f, 0xe60, 0xe61, 0xe62, 0xe63, 0xe64, 0xe65, 0xe66, 0xe67, 0xe68, 0xf68, 0x1068, 0x1168, 0x1268, 0x1368, 0x1468, 0x1568, 0x1668, 0x1768, 0x1868, 0x1a68, 0x1d18, 0x1d20, 0x1d30, 0x1d40, 0x1d50, 0x1d60, 0x1d70, 0x1d88, 0x1d98, 0x1db8, 0x1e2c, 0x1e30, 0x1e34, 0x1e38, 0x1f38, 0x1f3c, 0x1f40, 0x1f44 | 类内空洞/子对象（视图未覆盖） |
| 2 | g_palScript | 26 | 0x4, 0x88, 0xa6, 0xb4, 0xb8, 0xc0, 0xd0, 0xe0, 0xe4, 0xe8, 0x108, 0x110, 0x120, 0x130, 0x134, 0x140, 0x144, 0x148, 0x150, 0x154, 0x158, 0x164, 0x168, 0x180, 0x184, 0x188 | union 外 offset |
| 3 | g_ScreenMode | 19 | 0x66328, 0x7142b, 0x7142c, 0x7171e, 0x7171f, 0x71720, 0x71721, 0x80331, 0x81828, 0x81829, 0x8182a, 0x81833, 0x81834, 0x81835, 0x81836, 0x82528, 0x82828, 0x83828, 0x83833 | 跨全局 owner 可疑（gbBinkVideo 1.8MB 范围） |
| 4 | g_BaseVFileSystem | 12 | 0x33e88, 0x3e9a1, 0x3e9a8, 0x3e9a9, 0x3ea89, 0x3ea8a, 0x3ea8b, 0x3ea8c, 0x3ea8d, 0x3ea8e, 0x3ea8f, 0xb7348 | 跨全局 owner 可疑 |
| 5 | g_ScriptSystemData | 5 | 0x188, 0x908, 0xe94, 0xfa0, 0x1014 | 类内空洞 |
| 6 | g_effectLogger | 2 | 0x80, 0xadc | 单条/零散 |
| 7 | g_RoleSystemMain | 2 | 0x278, 0x21f0 | 单条/零散 |
| 8 | g_RoleSlotBuf | 2 | 0x1bc0, 0x1e38 | 1 条落 union 外、1 条 Owner 视图 |
| 9 | g_gamefrm | 2 | 0x148, 0x2e0 | 单条/零散 |
| 10 | g_RoleSystemData | 1 | 0x12c | 单条/零散 |
| 11 | g_EffMgrData | 1 | 0x48 | 单条/零散 |
| 12 | g_PlayerAttBuffer2 | 1 | 0x300 | 单条/零散 |
| 13 | g_C10Data | 1 | 0x8 | 单条/零散 |
| 14 | g_17A7BData | 1 | 0x20 | 单条/零散 |
| 15 | g_CombatTaskData | 1 | 0x8 | 单条/零散 |
| 16 | g_StageRoleData | 1 | 0x7c | 单条/零散 |

合计 178。完整 alias 名与 VA 见 `data/status/overlap_view_batch2.json`（`owners_before`）。

## 2. 落地项（4 个 inline union 视图）

全部落 `RoleSystem.json` 的 `known_members`，`binary_size` 保持 **8704**；只新增成员/variant，不移动已有成员。

| 视图 | 基址 | 覆盖 alias 数 | 载体 | 代表 A 级指令（地址 + 字节 + 原文） |
|---|---:|---:|---|---|
| `combatRaw` | 0xc00 | 35 | `m_teamSlotsB` 的第二 union 变体（原 `combat` 保留） | `0x004e04d2 a0 24 99 7a 01 mov al,ds:0x17a9924`（`g_bCCBDisplayInitialized` +0xe3c） |
| `aliases` | 0x694 | 4 | `m_unk_0x694` = union{aliases; unsigned char[1276]} | `0x004dbf78 d9 1d 80 91 7a 01 fstp DWORD PTR ds:0x17a9180`（`g_fCBTimer` +0x698） |
| `aliases` | 0x1304 | 6 | `m_unk_0x1304` = union{aliases; unsigned char[1636]} | `0x004f6154 bb 50 9e 7a 01 mov ebx,0x17a9e50`（`g_AISelectHealItems` +0x1368） |
| `aliases` | 0x196c | 19 | `m_unk_0x196c` = union{aliases; unsigned char[2184]} | `0x005030bb c7 05 70 a8 7a 01 00 mov DWORD PTR ds:0x17aa870,0x0`（`g_CCBStageState` +0x1d88） |

四个视图的 alias 字段名沿用 globals 侧现有名字（`g_*`/`byte_*`/`dword_*`），类型按 globals 条目或前缀（byte→unsigned char、flt→float、其余→unsigned int）；`evidence_level=B`（地址映射有 A 级代表，逐字段类型为 B）。

## 3. 未落地清单（不计入 4 个落地视图）

- `g_palScript` 26 条：全部在 `m_RoleSlotArray` union 外（`overlap_view_batch2.json` 的 `owners_before` 保留 alias 名），需逐条对顶层成员与 `m_nTodo_04C` 等区间冲突；本卡不动。

- `g_ScreenMode` 19 条 / `g_BaseVFileSystem` 12 条：owner 自身是 1.8MB/无 size 的聚合全局，alias 分布跨多个独立全局；先修 owner 映射（另卡），不在其内部伪造成员。

- `g_RoleSystemCombat` 剩余 66 条：37 条落在 `m_partyActor`（Actor 0x1a8..0x4dc）等命名子对象内（check 只递归 inline union，不下钻命名 struct），29 条在 `tagTeamSlotsBOverlay` 已见字段外/尾部；需逐类把子对象展开为 inline 视图，不能在本类重叠插占位。

- 其余 13 个单/双条 owner：均给出 offset 表，但 alias 本身多为外部聚合内存的视图；证据不足以证明“本 owner 的成员”，按卡要求只列不落地。

## 4. 读数

```
开工 check:  1 new errors + 17 frozen(advisory), 297 warnings — FAIL (REF:UIPushButton 外部并发)
收工 check:  0 new errors + 17 frozen(advisory), 233 warnings — PASS
OVERLAP-VIEW: 178 -> 113 (<=120); g_RoleSystemCombat 101 -> 37; g_RoleSlotBuf 2 -> 1
```

warning 233 ≤ 开工 297。开工那条 `REF:UIPushButton:0x50:UIPUSHBUTTON_STATE 未resolve` 是并发树在时刻差异，收工复跑已消失；非本卡文件。`binary_size`：`RoleSystem.json` 8704 前后一致（diff 仅新增成员，未出现 binary_size 行改动）。

## 5. 文件

- `data/annotations/structs/RoleSystem.json`：+388/−1（新增 3 个 gap union + `m_teamSlotsB` 第二 union 变体）；sha256 `93e3e89f2bf6ce461c86f9c98c23ea7a61b9b8705f1155dd98f4a5ca63cafe9a`
- `data/status/overlap_view_batch2.json`：前/后 owner 计数、4 个落地视图与 A 级代表指令；sha256 `fd51e2fb420801f565bc0bd3675985e254c03e69e7bf317fb1192eee81b7975a`
- 本 doc

## 6. 附录A：178 条逐 offset 分类

| owner | offset | alias | 分类 |
|---|---:|---|---|
| g_RoleSystemCombat | 0x380 | flt_17A8E68 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x384 | dword_17A8E6C | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x38c | dword_17A8E74 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x390 | dword_17A8E78 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x394 | dword_17A8E7C | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x398 | dword_17A8E80 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x39c | dword_17A8E84 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3a0 | dword_17A8E88 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3a4 | dword_17A8E8C | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3a8 | dword_17A8E90 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3ac | dword_17A8E94 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3b0 | dword_17A8E98 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3b4 | dword_17A8E9C | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3b8 | dword_17A8EA0 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3bc | dword_17A8EA4 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3c0 | dword_17A8EA8 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3c4 | dword_17A8EAC | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3c8 | dword_17A8EB0 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3cc | dword_17A8EB4 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3d0 | dword_17A8EB8 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3d4 | dword_17A8EBC | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3d8 | dword_17A8EC0 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3dc | dword_17A8EC4 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3e0 | dword_17A8EC8 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3e4 | dword_17A8ECC | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3e8 | dword_17A8ED0 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3f0 | dword_17A8ED8 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3f4 | dword_17A8EDC | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x3f8 | g_MagicUseTimeByRole | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x40c | g_pCCBRoleStateArrayEnd | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x40d | byte_17A8EF5 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x40e | byte_17A8EF6 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x40f | byte_17A8EF7 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x410 | byte_17A8EF8 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x698 | g_fCBTimer | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x9f8 | pfVal | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x9fc | g_CCBStageCamBuffer | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xafc | unk_17A95E4 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe24 | g_nCombatViewMode | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe28 | dwInitParam | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe2c | g_hCombatDlg1 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe30 | g_hCombatDlg2 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe34 | g_nActorRenderCount | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe38 | g_hCBStageCamDlg | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe3c | g_bCCBDisplayInitialized | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe3d | byte_17A9925 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe3e | g_bWPARAM_17A9926 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe3f | byte_17A9927 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe48 | byte_17A9930 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe49 | byte_17A9931 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe4a | byte_17A9932 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe4b | byte_17A9933 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe4c | byte_17A9934 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe4d | byte_17A9935 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe4e | byte_17A9936 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe4f | byte_17A9937 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe50 | byte_17A9938 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe54 | g_nCCBUISelectedRole | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe58 | g_nCCBUI_17A9940 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe5c | byte_17A9944 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe5d | byte_17A9945 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe5e | g_bCommandEdited | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe5f | byte_17A9947 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe60 | byte_17A9948 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe61 | byte_17A9949 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe62 | byte_17A994A | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe63 | byte_17A994B | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe64 | byte_17A994C | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe65 | byte_17A994D | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe66 | byte_17A994E | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe67 | byte_17A994F | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xe68 | unk_17A9950 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0xf68 | unk_17A9A50 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1068 | unk_17A9B50 | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x1168 | g_AISelectItems | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x1268 | g_AISelectSkills | 未落地：Actor 命名子对象/Overlay 尾部/未建模 |
| g_RoleSystemCombat | 0x1368 | g_AISelectHealItems | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1468 | dword_17A9F50 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1568 | dword_17AA050 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1668 | dword_17AA150 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1768 | dword_17AA250 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1868 | dword_17AA350 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1a68 | g_afRoleDebuffTickFactor | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d18 | flt_17AA800 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d20 | dword_17AA808 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d30 | dword_17AA818 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d40 | dword_17AA828 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d50 | dword_17AA838 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d60 | dword_17AA848 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d70 | dword_17AA858 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d88 | g_CCBStageState | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1d98 | g_nCBStageFlags | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1db8 | g_nCBRoleAnimData | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1e2c | dword_17AA914 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1e30 | dword_17AA918 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1e34 | byte_17AA91C | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1e38 | byte_17AA920 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1f38 | dword_17AAA20 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1f3c | dword_17AAA24 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1f40 | dword_17AAA28 | 已落地：inline union 视图 |
| g_RoleSystemCombat | 0x1f44 | byte_17AAA2C | 已落地：inline union 视图 |
| g_palScript | 0x4 | dword_C1096C | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x88 | dword_C109F0 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xa6 | byte_C10A0E | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xb4 | dword_C10A1C | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xb8 | dword_C10A20 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xc0 | dword_C10A28 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xd0 | dword_C10A38 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xe0 | dword_C10A48 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xe4 | dword_C10A4C | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0xe8 | dword_C10A50 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x108 | dword_C10A70 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x110 | dword_C10A78 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x120 | dword_C10A88 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x130 | dword_C10A98 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x134 | dword_C10A9C | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x140 | dword_C10AA8 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x144 | dword_C10AAC | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x148 | dword_C10AB0 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x150 | dword_C10AB8 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x154 | dword_C10ABC | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x158 | dword_C10AC0 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x164 | dword_C10ACC | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x168 | dword_C10AD0 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x180 | dword_C10AE8 | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x184 | dword_C10AEC | 未落地：m_RoleSlotArray union 外 |
| g_palScript | 0x188 | dword_C10AF0 | 未落地：m_RoleSlotArray union 外 |
| g_ScreenMode | 0x66328 | g_PlayerAttBuffer | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x7142b | dword_AABC03 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x7142c | dword_AABC04 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x7171e | g_PalScriptTemplate | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x7171f | dword_AABEF7 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x71720 | byte_AABEF8 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x71721 | byte_AABEF9 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x80331 | byte_ABAB09 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x81828 | byte_ABC000 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x81829 | byte_ABC001 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x8182a | word_ABC002 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x81833 | dword_ABC00B | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x81834 | byte_ABC00C | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x81835 | byte_ABC00D | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x81836 | word_ABC00E | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x82528 | g_PlayerAttBuffer2 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x82828 | g_PlayerAttTemplate | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x83828 | byte_ABE000 | 未落地：跨全局 owner 映射可疑 |
| g_ScreenMode | 0x83833 | byte_ABE00B | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x33e88 | dword_800000 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3e9a1 | byte_80AB19 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3e9a8 | byte_80AB20 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3e9a9 | byte_80AB21 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3ea89 | byte_80AC01 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3ea8a | byte_80AC02 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3ea8b | byte_80AC03 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3ea8c | byte_80AC04 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3ea8d | byte_80AC05 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3ea8e | byte_80AC06 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0x3ea8f | byte_80AC07 | 未落地：跨全局 owner 映射可疑 |
| g_BaseVFileSystem | 0xb7348 | g_nSaveDataSize | 未落地：跨全局 owner 映射可疑 |
| g_ScriptSystemData | 0x188 | unk_D8B4A0 | 未落地：证据不足（本 owner 无成员证据） |
| g_ScriptSystemData | 0x908 | g_vRotateAxis | 未落地：证据不足（本 owner 无成员证据） |
| g_ScriptSystemData | 0xe94 | g_iniReadBuf | 未落地：证据不足（本 owner 无成员证据） |
| g_ScriptSystemData | 0xfa0 | g_ScriptMgrStringBuffer | 未落地：证据不足（本 owner 无成员证据） |
| g_ScriptSystemData | 0x1014 | g_nSceneScriptCount | 未落地：证据不足（本 owner 无成员证据） |
| g_effectLogger | 0x80 | FileName | 未落地：证据不足（本 owner 无成员证据） |
| g_effectLogger | 0xadc | g_nTargetSlot | 未落地：证据不足（本 owner 无成员证据） |
| g_RoleSystemMain | 0x278 | g_nRoleMoveParam | 未落地：证据不足（本 owner 无成员证据） |
| g_RoleSystemMain | 0x21f0 | g_fScriptTimeAccum | 未落地：证据不足（本 owner 无成员证据） |
| g_RoleSlotBuf | 0x1bc0 | g_pRoleSystems | 已落地：#434 union 视图覆盖 |
| g_RoleSlotBuf | 0x1e38 | g_nUnk61D8 | 未落地：证据不足（本 owner 无成员证据） |
| g_gamefrm | 0x148 | dword_DBA118 | 未落地：证据不足（本 owner 无成员证据） |
| g_gamefrm | 0x2e0 | dword_DBA2B0 | 未落地：证据不足（本 owner 无成员证据） |
| g_RoleSystemData | 0x12c | g_nRoleSystem_58B38C | 未落地：证据不足（本 owner 无成员证据） |
| g_EffMgrData | 0x48 | g_EffEditorState | 未落地：证据不足（本 owner 无成员证据） |
| g_PlayerAttBuffer2 | 0x300 | g_PlayerAttTemplate | 未落地：证据不足（本 owner 无成员证据） |
| g_C10Data | 0x8 | g_nPtrArray_C04300 | 未落地：证据不足（本 owner 无成员证据） |
| g_17A7BData | 0x20 | g_EffTableEnd | 未落地：证据不足（本 owner 无成员证据） |
| g_CombatTaskData | 0x8 | g_fCombatHalfParam | 未落地：证据不足（本 owner 无成员证据） |
| g_StageRoleData | 0x7c | g_fCombatTimer | 未落地：证据不足（本 owner 无成员证据） |

## 7. 附录B：12 个零散 owner（15+5 行）的逐 offset「证据不足」

下表每个 offset 都只在该 owner 的字节范围内，但 alias 全局名的写入方/读点无法证明“属于该 owner 成员”；按卡要求只列不落地。

| owner | offset | alias | 缺什么证据 |
|---|---:|---|---|
| g_effectLogger | 0x80 | FileName | 该类成员表无此 offset，且无 `[reg+0x80]` 基址=该 owner 的指令；同址全局另有 owner |
| g_effectLogger | 0xadc | g_nTargetSlot | 该类成员表无此 offset，且无 `[reg+0xadc]` 基址=该 owner 的指令；同址全局另有 owner |
| g_RoleSystemMain | 0x278 | g_nRoleMoveParam | 该类成员表无此 offset，且无 `[reg+0x278]` 基址=该 owner 的指令；同址全局另有 owner |
| g_RoleSystemMain | 0x21f0 | g_fScriptTimeAccum | 该类成员表无此 offset，且无 `[reg+0x21f0]` 基址=该 owner 的指令；同址全局另有 owner |
| g_RoleSlotBuf | 0x1bc0 | g_pRoleSystems | 该类成员表无此 offset，且无 `[reg+0x1bc0]` 基址=该 owner 的指令；同址全局另有 owner |
| g_RoleSlotBuf | 0x1e38 | g_nUnk61D8 | 该类成员表无此 offset，且无 `[reg+0x1e38]` 基址=该 owner 的指令；同址全局另有 owner |
| g_gamefrm | 0x148 | dword_DBA118 | 该类成员表无此 offset，且无 `[reg+0x148]` 基址=该 owner 的指令；同址全局另有 owner |
| g_gamefrm | 0x2e0 | dword_DBA2B0 | 该类成员表无此 offset，且无 `[reg+0x2e0]` 基址=该 owner 的指令；同址全局另有 owner |
| g_RoleSystemData | 0x12c | g_nRoleSystem_58B38C | 该类成员表无此 offset，且无 `[reg+0x12c]` 基址=该 owner 的指令；同址全局另有 owner |
| g_EffMgrData | 0x48 | g_EffEditorState | 该类成员表无此 offset，且无 `[reg+0x48]` 基址=该 owner 的指令；同址全局另有 owner |
| g_PlayerAttBuffer2 | 0x300 | g_PlayerAttTemplate | 该类成员表无此 offset，且无 `[reg+0x300]` 基址=该 owner 的指令；同址全局另有 owner |
| g_C10Data | 0x8 | g_nPtrArray_C04300 | 该类成员表无此 offset，且无 `[reg+0x8]` 基址=该 owner 的指令；同址全局另有 owner |
| g_17A7BData | 0x20 | g_EffTableEnd | 该类成员表无此 offset，且无 `[reg+0x20]` 基址=该 owner 的指令；同址全局另有 owner |
| g_CombatTaskData | 0x8 | g_fCombatHalfParam | 该类成员表无此 offset，且无 `[reg+0x8]` 基址=该 owner 的指令；同址全局另有 owner |
| g_StageRoleData | 0x7c | g_fCombatTimer | 该类成员表无此 offset，且无 `[reg+0x7c]` 基址=该 owner 的指令；同址全局另有 owner |
| g_ScriptSystemData | 0x188 | unk_D8B4A0 | 该类成员表无此 offset，且无基址=该 owner 的 `[reg+0x188]` 指令；同址全局另有 owner |
| g_ScriptSystemData | 0x908 | g_vRotateAxis | 该类成员表无此 offset，且无基址=该 owner 的 `[reg+0x908]` 指令；同址全局另有 owner |
| g_ScriptSystemData | 0xe94 | g_iniReadBuf | 该类成员表无此 offset，且无基址=该 owner 的 `[reg+0xe94]` 指令；同址全局另有 owner |
| g_ScriptSystemData | 0xfa0 | g_ScriptMgrStringBuffer | 该类成员表无此 offset，且无基址=该 owner 的 `[reg+0xfa0]` 指令；同址全局另有 owner |
| g_ScriptSystemData | 0x1014 | g_nSceneScriptCount | 该类成员表无此 offset，且无基址=该 owner 的 `[reg+0x1014]` 指令；同址全局另有 owner |
