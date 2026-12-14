# globals.h 缺口闭环：79 缺 extern + 2 重折叠 + stru_ 12 条 leaf

> doc-only。只读 `pal3/src/globals.h`、`data/annotations/globals.json`、`asm/pal3/ida_structs.json`、`pipeline/gen/stages/emit_headers.py`；未改注解、未跑 apply/export/codegen/probe。

## 0. 结论

- `globals.h` 的 `^extern` 行 **2,376**（唯一名 **2,374**），`globals.json` 非 `skip/exclude` 且有 name 的条目 **2,455**；差 **79**（逐条见 §1）。
- **79 = 78 条容器内部字段 + 1 条 KEEP 另有丢弃路径**：78 条由生成器 `emit_headers.py:5551-5567` 的 phantom 过滤按“实例内成员”跳过（不是漏发符号，也不是注解丢失；正确处理是保持容器成员语义、不单发 extern）；`KEEP_dword_0205C` 是 `skip:true / deleted:true / merged_into=g_ScriptCounters.nResourceID`，不是 phantom，需人判。
- 2 个重折叠是**同址双键**：`aFailToCreateWe`、`aNewFailedAtCre` 各有一条 8 位补零键和一条无补零键；生成器归一化后只留一条。对齐方案见 §2。
- `stru_` 12 条逐条判定见 §3：其中 7 条可直接保留现类型、2 条是对象/表而非标量 leaf、3 条 4B 占位缺长度证据。`stru_C10968` 是 `g_palScript` 的别名，不计入这 12 条。

## 1. 79 条“注解有、extern 无”逐条归因

口径：`^extern` 的 name 集合（2,374 个唯一名）与 `globals.json` 的 `name` 集合（2,455）做差；`type in {skip,exclude}` 不计。79 条按 VA 升序。

| # | name | VA | type | 注解来源 | 为什么没发 extern | 处置 |
|---:|---|---|---|---|---|---|
| 1 | `g_nRoleSystem_58B38C` | `0x0058B38C` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_RoleSystemData @0x58B260，偏移 +0x12C；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 2 | `KEEP_dword_0205C` | `0x00C0205C` | `int` | `data/annotations/globals.json`（const_data） | **非 phantom**：注解 `skip:true / deleted:true / merged_into=g_ScriptCounters.nResourceID`；`_annotation_global_map()` 先跳过 skip，`literal_pool` 无 `0x00C0205C`；`/tmp/cg709b.log:279` 的 `Phantom globals skipped: 78` 不含它（`grep -c KEEP_dword_0205C /tmp/cg709b.log` = 0），故未发 extern 走 deleted/merged 路径，需人判 | 需人判 |
| 3 | `g_nPtrArray_C04300` | `0x00C04300` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_C10Data @0xC042F8，偏移 +0x8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 4 | `g_pRoleTeam1_Capacity` | `0x00C0436C` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_RoleTeamArray @0xC04360，偏移 +0xC；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 5 | `g_nSceneMode` | `0x00C04374` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_nSceneFlags @0xC04370，偏移 +0x4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 6 | `g_nPAL3_C0437C` | `0x00C0437C` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_nSceneFlags @0xC04370，偏移 +0xC；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 7 | `g_nSceneState_0` | `0x00C04384` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_SceneArray @0xC04380，偏移 +0x4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 8 | `g_nSceneType` | `0x00C04388` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_SceneArray @0xC04380，偏移 +0x8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 9 | `g_pSceneArrayEnd` | `0x00C0438C` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_SceneArray @0xC04380，偏移 +0xC；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 10 | `g_pSceneArrayEnd2` | `0x00C0439C` | `int *` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_SceneArray2 @0xC04390，偏移 +0xC；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 11 | `g_nUICameraFindNearestTargeState` | `0x00C10A08` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xA0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 12 | `g_nPAL3FullInitBuffer` | `0x00C10A10` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xA8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 13 | `dword_C10A18` | `0x00C10A18` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xB0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 14 | `dword_C10A1C` | `0x00C10A1C` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xB4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 15 | `dword_C10A20` | `0x00C10A20` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xB8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 16 | `dword_C10A28` | `0x00C10A28` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xC0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 17 | `dword_C10A2C` | `0x00C10A2C` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xC4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 18 | `dword_C10A30` | `0x00C10A30` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xC8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 19 | `dword_C10A38` | `0x00C10A38` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xD0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 20 | `dword_C10A3C` | `0x00C10A3C` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xD4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 21 | `dword_C10A40` | `0x00C10A40` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xD8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 22 | `dword_C10A48` | `0x00C10A48` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xE0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 23 | `dword_C10A4C` | `0x00C10A4C` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xE4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 24 | `dword_C10A50` | `0x00C10A50` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xE8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 25 | `dword_C10A58` | `0x00C10A58` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xF0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 26 | `dword_C10A5C` | `0x00C10A5C` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xF4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 27 | `dword_C10A60` | `0x00C10A60` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0xF8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 28 | `dword_C10A68` | `0x00C10A68` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x100；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 29 | `dword_C10A6C` | `0x00C10A6C` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x104；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 30 | `dword_C10A7C` | `0x00C10A7C` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x114；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 31 | `dword_C10A80` | `0x00C10A80` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x118；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 32 | `dword_C10A88` | `0x00C10A88` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x120；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 33 | `dword_C10A8C` | `0x00C10A8C` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x124；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 34 | `dword_C10A90` | `0x00C10A90` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x128；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 35 | `dword_C10A98` | `0x00C10A98` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x130；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 36 | `dword_C10A9C` | `0x00C10A9C` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x134；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 37 | `dword_C10AA0` | `0x00C10AA0` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x138；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 38 | `dword_C10AA8` | `0x00C10AA8` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x140；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 39 | `dword_C10AAC` | `0x00C10AAC` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x144；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 40 | `dword_C10AB0` | `0x00C10AB0` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x148；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 41 | `dword_C10AB8` | `0x00C10AB8` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x150；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 42 | `dword_C10ABC` | `0x00C10ABC` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x154；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 43 | `dword_C10AC0` | `0x00C10AC0` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x158；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 44 | `dword_C10AC8` | `0x00C10AC8` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x160；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 45 | `dword_C10ACC` | `0x00C10ACC` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x164；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 46 | `dword_C10AD0` | `0x00C10AD0` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x168；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 47 | `dword_C10AD8` | `0x00C10AD8` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x170；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 48 | `dword_C10ADC` | `0x00C10ADC` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x174；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 49 | `dword_C10AE0` | `0x00C10AE0` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x178；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 50 | `dword_C10AE8` | `0x00C10AE8` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x180；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 51 | `dword_C10AEC` | `0x00C10AEC` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x184；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 52 | `dword_C10AF0` | `0x00C10AF0` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x188；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 53 | `g_nRoleRoleState` | `0x00C110CC` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x764；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 54 | `g_nRoleSystemPlayActionState` | `0x00C110D0` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_palScript @0xC10968，偏移 +0x768；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 55 | `g_nSceneDestroyState` | `0x00D8B938` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x620；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 56 | `g_fRoleAnimFrameTime` | `0x00D8BBC0` | `float` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x8A8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 57 | `dword_D8BC00` | `0x00D8BC00` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x8E8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 58 | `dword_D8BC04` | `0x00D8BC04` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x8EC；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 59 | `dword_D8BC08` | `0x00D8BC08` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x8F0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 60 | `dword_D8BC14` | `0x00D8BC14` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x8FC；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 61 | `dword_D8BC18` | `0x00D8BC18` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x900；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 62 | `byte_D8BC2C` | `0x00D8BC2C` | `unsigned char` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x914；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 63 | `dword_D8BEC4` | `0x00D8BEC4` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0xBAC；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 64 | `g_pBigMapRoleSystem` | `0x00D8BEEC` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0xBD4；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 65 | `g_fScriptTimerB` | `0x00D8BEF0` | `float` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0xBD8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 66 | `g_iniReadBuf` | `0x00D8C1AC` | `CHAR[260]` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0xE94；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 67 | `g_ScriptMgrStringBuffer` | `0x00D8C2B8` | `char[16]` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0xFA0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 68 | `g_nFindScriptState` | `0x00D8C2C8` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0xFB0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 69 | `g_nConditionalCleanupState` | `0x00D8C2E8` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0xFD0；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 70 | `g_pszFindScriptTable` | `0x00D8C324` | `char` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_ScriptSystemData @0xD8B318，偏移 +0x100C；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 71 | `g_nPalScriptOpCombatState` | `0x00DBA0D4` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_gamefrm @0xDB9FD0，偏移 +0x104；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 72 | `g_textBoxManager` | `0x00DBA134` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_gamefrm @0xDB9FD0，偏移 +0x164；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 73 | `g_pszPalScriptMgrIsWaitCompleTable` | `0x00DBA25C` | `char` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_gamefrm @0xDB9FD0，偏移 +0x28C；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 74 | `g_nPalScriptOpAddItemState` | `0x00DBA830` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_gamefrm @0xDB9FD0，偏移 +0x860；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 75 | `g_nPalScriptOpSKEEEntryState` | `0x00DC0DE8` | `unsigned int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_gamefrm @0xDB9FD0，偏移 +0x6E18；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 76 | `g_EffTableEnd` | `0x017A7B74` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_17A7BData @0x17A7B54，偏移 +0x20；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 77 | `g_nActorUpdateFrameLookup` | `0x017AA450` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_RoleSystemCombat @0x17A8AE8，偏移 +0x1968；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 78 | `g_fCombatHalfParam` | `0x017AAD54` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_CombatTaskData @0x17AAD4C，偏移 +0x8；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |
| 79 | `g_fCombatTimer` | `0x017ABCDC` | `int` | `data/annotations/globals.json`（game_state） | phantom：位于 容器 g_StageRoleData @0x17ABC60，偏移 +0x7C；gen `emit_headers.py:5551-5567` 的实例内过滤跳过（无 `_ann_evidence`） | 保持现状 |

其中 §1 第 1、3、4、5、6 行（`g_nRoleSystem_58B38C`、`g_nPtrArray_C04300`、`g_pRoleTeam1_Capacity`、`g_nSceneMode`、`g_nPAL3_C0437C`）是 **A 级**：容器起始地址、结构体尺寸、`VA - base` 偏移都直接来自 `ida_structs` 当前快照，生成器过滤行号 `emit_headers.py:5551-5567` 可直接对照；其余 phantom 行同一判据。KEEP 行另见上表说明。

## 2. 2 个重折叠：同址双键

| 名字 | 两条键 | 哪条留 | 对齐方式 | 处置 |
|---|---|---|---|---|
| `aFailToCreateWe` | `0x005d8e50`（#689 probe-missing migration）· `0x5d8e50`（L-VAR 字符串证据） | 留 `0x5d8e50` 的 L-VAR 条 | 统一写成 8 位键 `0x005d8e50`，把 #689 的迁移说明并入 `source`，删无补零键 | 保持现状（字面量，不单发 extern）；键清理另卡 |
| `aNewFailedAtCre` | `0x005db678`（#689 probe-missing migration）· `0x5db678`（L-VAR 字符串证据） | 留 `0x5db678` 的 L-VAR 条 | 统一写成 8 位键 `0x005db678`，合并 source，删无补零键 | 同上 |

两条都是 `char[29]`/`char[39]` 字符串常量，生成器 `emit_headers.py:5653-5660` 先按 name 去重，`5663-5666` 再按 literal-only 过滤，所以 header 里只有一条名字、没有独立全局。**不能靠删注解消除缺口**——删了会丢字符串证据；正确动作是合并双键，保持 literal-only 过滤。

## 3. `stru_` 12 条 leaf 判定

| # | name | VA / 类型 | leaf 判定 | `T[N]` 草案 / 为什么不 | 处置 |
|---:|---|---|---|---|---|
| 1 | `stru_56AC4C` | `0x56AC4C`，vtable 表起点（源码名，不在 globals.json name） | 非全局 leaf：PalScript ctor 安装的 vtable | 不建 `T[N]`；表槽由 vtable 机制消费 | 保持现状 |
| 2 | `stru_56AF80` | `0x56AF80`，`char[4]` | 4B 占位/短表片段，长度证据不足 | 不建 `T[N]`：无元素步长与上界 | 需人判（待长度证据） |
| 3 | `stru_5706CC` | `0x5706CC`，`char[4]` | 同上 | 同上 | 需人判 |
| 4 | `stru_60BDC8` | `0x60BDC8`，`DWORD` | 4B 指针/整数标量，非数组 | 不建 `T[N]`：消费点只按 `g_VFileSystem`/对象指针 | 保持现状 |
| 5 | `stru_C0A360` | `0xC0A360`，`RoleSystem` | 非 leaf：全局对象本体 | 不建 `T[N]`；按 `RoleSystem` 对象建模 | 保持现状 |
| 6 | `stru_D8C338` | `0xD8C338`，`Iostream_init` | CRT 初始化对象，4B 级 leaf | 保持 `Iostream_init`；无数组证据 | 保持现状 |
| 7 | `stru_17A7B90` | `0x17A7B90`，`gbVec3D` | 向量 leaf | 单个 `gbVec3D`；下一对象在 +0x10（有 4B 对齐空隙），不能拼 `gbVec3D[3]` | 保持现状 |
| 8 | `stru_17A7BA0` | `0x17A7BA0`，`gbVec3D` | 向量 leaf | 同上，单对象 | 保持现状 |
| 9 | `stru_17A7BB0` | `0x17A7BB0`，`gbVec3D` | 向量 leaf | 同上，单对象 | 保持现状 |
| 10 | `stru_17AB828` | `0x17AB828`，`gbMatrix4` | 矩阵 leaf | 单个 `gbMatrix4`；无数组步长 | 保持现状 |
| 11 | `stru_17B3EB0` | `0x17B3EB0`，`PtrArray` | 指针表对象（类），不是裸数组 | 不写 `void*[N]`：`PtrArray` 已有 m_pData/m_nSize 语义；保留类 | 保持现状 |
| 12 | `stru_17B3ED8` | `0x17B3ED8`，`CScreenModeNode` | 对象（88B，成员 0），非 leaf 数组 | 不建 `T[N]`；按 `CScreenModeNode` 对象 | 保持现状 |

说明：`stru_C10968` 是 `g_palScript` 的 IDA typed-struct 别名（同一地址 0xC10968），不是第 13 条 leaf；`stru_56AC4C` 是 ctor 安装的 vtable 名，不是 `.data` 全局。

## 4. 79 条的处置规则（逐条已列在 §1）

- 78 条 phantom `保持现状`：它们是 `g_palScript`、`g_RoleSystemData`、`g_ScriptSystemData`、`g_gamefrm`、`g_C10Data`、`g_RoleTeamArray`、`g_SceneArray`、`g_17A7BData`、`g_RoleSystemCombat`、`g_CombatTaskData`、`g_StageRoleData` 等对象的内部偏移；独立 `extern` 会与对象本体重复定义（C2371/C2040），正确做法是让容器 struct 承载。
- `KEEP_dword_0205C` 单列 `需人判`：其 tombstone 已并入 `g_ScriptCounters.nResourceID`，但 `skip:true` 仍留在 `globals.json`；删/留墓碑需人裁（本轮 doc-only 不动）。
- 只有 2 条需要键清理（§2），不需要改类型/名字；本轮不写 `globals.json`（doc-only）。
- 若后续要把某条升级成独立全局，必须先证明“不在容器生命周期内/地址不被容器整体访问”，并把它从容器 struct 中移出；本轮没有这种证据，故不列 `落地`。

## 5. 复核命令

```bash
# 79 条复算（与 §1 同口径）
python3 - <<'PY'
import json,re
h=open('pal3/src/globals.h').read().splitlines(); hn=set()
for l in h:
    if l.startswith('extern '):
        s=l.split('//')[0].strip(); m=re.search(r'([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*;$',s)
        if m: hn.add(m.group(1))
d=json.load(open('data/annotations/globals.json'))
miss=[v['name'] for k,v in d.items() if isinstance(v,dict) and v.get('type') not in ('skip','exclude') and v.get('name') and v['name'] not in hn]
print(len(hn),len(miss))
PY

# 生成器过滤位置
grep -n 'for _base, _end, _pname, _ptype, _dms\|_is_lit_only\|_seen_names' pipeline/gen/stages/emit_headers.py
```

## 6. 边界

本报告只解释“为什么不发 extern”和“该不该建模”，不改 `data/annotations/globals.json`、不改 `structs/`、不跑 apply/export/codegen/probe/match。79 条的容器归属来自 `asm/pal3/ida_structs.json` 当前快照；若共享树并发重导出导致容器尺寸漂移，以 VA 与容器起始地址重新核对为准。
