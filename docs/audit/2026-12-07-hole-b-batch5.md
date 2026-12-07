# B 类洞第 5 批（121–150 名）三桶判定 + 洞总量前后对照

## 0. 聚类口径

- 与 #353 一致：`asm/pal3/function_identity.json` 全函数（含 ctor/dtor）**3508 行**；`_disasm_cache.txt` 精确 `[reg+disp]`、reg≠esp；类内命中判据为访问 VA 落在 identity 的该类区间且 `disp∈[start,end)`。
- 排序：`data/status/struct_holes_20261125.json`（生成 2026-12-06T17:40:50）的 831 处洞按 `(-bytes, cls, start)` 排，取 **121–150 名**；本批 30 处共 2,660 B。
- 判定只有三桶：`real_padding`（0 类内访问）、`accessed_unidentified`（有访问、字段语义/类型待证）、`type_error`（现有成员类型与访问宽度矛盾）。

## 1. 30 处逐条

| # | 类 | 偏移 | 字节 | 类内访问数 | 判定 |
|---:|---|---:|---:|---:|---|
| 1 | `Logger` | 0x1298–0x12f8 | 96 | 0 | real_padding |
| 2 | `MagicUI` | 0xbe6c–0xbecc | 96 | 0 | real_padding |
| 3 | `MagicUI` | 0x2ca58–0x2cab8 | 96 | 0 | real_padding |
| 4 | `MagicUI` | 0x2cfc0–0x2d020 | 96 | 0 | real_padding |
| 5 | `MainEquipUI` | 0x1a6c–0x1acc | 96 | 0 | real_padding |
| 6 | `MainEquipUI` | 0x2fab8–0x2fb18 | 96 | 0 | real_padding |
| 7 | `PalScriptMgr` | 0x3c0–0x420 | 96 | 0 | real_padding |
| 8 | `PalScriptSlotStateOverlay` | 0x1e4–0x244 | 96 | 0 | real_padding |
| 9 | `PropUI` | 0x194–0x1f4 | 96 | 0 | real_padding |
| 10 | `PropUI` | 0x7120–0x7180 | 96 | 0 | real_padding |
| 11 | `TaskBookUI` | 0x14f4–0x1554 | 96 | 0 | real_padding |
| 12 | `tagFormationSceneState` | 0x1e4–0x244 | 96 | 0 | real_padding |
| 13 | `PalScript` | 0x5b8–0x614 | 92 | 0 | real_padding |
| 14 | `PalScriptMgr` | 0xc0c–0xc68 | 92 | 0 | real_padding |
| 15 | `tagRoleActionState` | 0x1e4–0x240 | 92 | 0 | real_padding |
| 16 | `NPC` | 0x88–0xe0 | 88 | 0 | real_padding |
| 17 | `PAL3` | 0xe8–0x140 | 88 | 1 | accessed_unidentified |
| 18 | `PalScriptMgr` | 0x424–0x47c | 88 | 0 | real_padding |
| 19 | `PalScriptMgr` | 0xc78–0xcd0 | 88 | 0 | real_padding |
| 20 | `CCBAIWindow` | 0x80–0xd0 | 80 | 0 | real_padding |
| 21 | `Comp_DonateUI` | 0x696c–0x69bc | 80 | 0 | real_padding |
| 22 | `Comp_DonateUI` | 0x74e8–0x7538 | 80 | 0 | real_padding |
| 23 | `FLOATING_SAVE_AREA` | 0x1c–0x6c | 80 | 0 | real_padding |
| 24 | `PalScriptMgr` | 0x784–0x7d4 | 80 | 0 | real_padding |
| 25 | `PropUI` | 0x3654–0x36a4 | 80 | 0 | real_padding |
| 26 | `PropUI` | 0x55a0–0x55f0 | 80 | 0 | real_padding |
| 27 | `RoleStatePanel` | 0x2ae00–0x2ae50 | 80 | 0 | real_padding |
| 28 | `RoleSystem` | 0xf6c–0xfbc | 80 | 2 | accessed_unidentified |
| 29 | `UIGameFrm` | 0x6e1c–0x6e6c | 80 | 0 | real_padding |
| 30 | `tagRoleActionState` | 0x28c–0x2dc | 80 | 0 | real_padding |

三桶合计：real_padding 28 / accessed_unidentified 2 / type_error 0。

## 2. 两个有访问洞的证据

| 类@洞 | 访问指令 | 函数 VA | 结论 |
|---|---|---:|---|
| `PAL3` | `0x4c58f9 mov BYTE PTR [esi+0x110],al` | `0x4c58c0` | accessed_unidentified：访问落在洞内、无字段语义，待证 |
| `RoleSystem` | `0x44cfce mov DWORD PTR [ecx+0xfac],0x200` | `0x44cec0` | accessed_unidentified：访问落在洞内、无字段语义，待证 |

## 3. 落地

- 落地 0：本批 30 处只有 2 处有访问，且都是“区间内偏移”访问（PAL3 +0x110、RoleSystem +0xfac/+0xfb0），没有字段边界/类型证据；其余 28 处零访问。
- 因此无法凑 ≥6；按“三桶判定 + 洞总量前后对照”交付，落地项为空。

## 4. 洞总量前后对照

```text
$ python3 tools/measure_gap_decls.py
_gap_  : 840826 B / 1181 条
_tail_ : 1178705 B / 228 条
合计   : 2019531 B / 1409 条（413 个文件）
$ python3 pipeline/cli.py check | sed -n '/\[Holes\]/,\+2p'
[Holes] 结构洞（advisory；输入=注解 known_members+binary_size，不读 decomp）
  类数=871 未覆盖=1425291B 尾填充=250B 内部未覆盖=1304段/474169B size_unknown=0 size_source_ida=0
```

- 开工与收工两次读数相同（本卡未改任何 JSON）：`_gap_` 840826/1181、内部未覆盖 1304 段/474169B、`[Holes]` 类数871。差额 0 可解释=本卡零落地。

## 5. check / census

```text
$ python3 pipeline/cli.py check | tail -1
0 new errors + 17 frozen(advisory), 45 warnings — PASS
census generated_at 2026-12-06T15:54:06: total229 ok197 fail_own32 imported0
```

## 6. 命令复跑

```bash
python3 tools/measure_gap_decls.py
python3 pipeline/cli.py check
python3 tools/census_struct_holes.py --out data/status/struct_holes_20261125.json
```

## 7. 边界

- 未改 `pipeline/**`、未 waive；注解零改动。
- 本批洞名不是成员，不给 `m_unk_*`/占位名；两个有访问洞只登记“待证”。
