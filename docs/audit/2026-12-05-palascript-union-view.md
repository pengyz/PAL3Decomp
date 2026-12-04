# PalScript union 段 [396,1292) 具名视图

日期：2026-12-05　卡：#434

复跑：
```bash
python3 pipeline/cli.py check > /tmp/chk434.log 2>&1
grep -c "OVERLAP-VIEW" /tmp/chk434.log
grep -c "OVERLAP-VIEW.*g_palScript" /tmp/chk434.log
```
本卡收工读数：`OVERLAP-VIEW 305 → 178`（g_palScript 153→26），`check` 尾行 `0 new errors + 17 frozen(advisory), 298 warnings — PASS`。

## §1 载体与插入层

`PalScript.json` 的 `m_RoleSlotArray@0x18C`（396）是 inline union，extent `[396,1292)`，现有 4 个变体：`slot`（tagRoleSlot，896B）、`overlay`、`script_state`、`role_slot_alias_view`（本卡新增）。新视图与 `overlay`/`script_state` 平级，既有三个变体成员和顺序未动；`binary_size` 仍 **2176**。

## §2 127 个 alias offset 全表

绝对 offset = base+相对；alias 完整清单 153 条见 `data/status/palascript_union_view.json`（127 条 union 内、26 条 union 外）。

| 绝对 offset | 相对 offset | 视图成员 | 类型 | alias | alias VA | 证据 |
|---|---|---|---|---|---|---|
| 0x190 | 0x4 | `m_unk_0x04` | `unsigned int` | `dword_C10AF8` | 0x00c10af8 | C |
| 0x194 | 0x8 | `m_unk_0x08` | `unsigned int` | `dword_C10AFC` | 0x00c10afc | C |
| 0x198 | 0xc | `m_unk_0x0c` | `unsigned int` | `dword_C10B00` | 0x00c10b00 | C |
| 0x1a0 | 0x14 | `m_unk_0x14` | `unsigned int` | `dword_C10B08` | 0x00c10b08 | C |
| 0x1a4 | 0x18 | `m_unk_0x18` | `unsigned int` | `dword_C10B0C` | 0x00c10b0c | C |
| 0x1a8 | 0x1c | `m_unk_0x1c` | `unsigned int` | `dword_C10B10` | 0x00c10b10 | C |
| 0x1b0 | 0x24 | `m_unk_0x24` | `unsigned int` | `dword_C10B18` | 0x00c10b18 | C |
| 0x1b4 | 0x28 | `m_unk_0x28` | `unsigned int` | `dword_C10B1C` | 0x00c10b1c | C |
| 0x1b8 | 0x2c | `m_unk_0x2c` | `unsigned int` | `dword_C10B20` | 0x00c10b20 | C |
| 0x1c0 | 0x34 | `m_unk_0x34` | `unsigned int` | `dword_C10B28` | 0x00c10b28 | C |
| 0x1c4 | 0x38 | `m_unk_0x38` | `unsigned int` | `dword_C10B2C` | 0x00c10b2c | C |
| 0x1c8 | 0x3c | `m_unk_0x3c` | `unsigned int` | `dword_C10B30` | 0x00c10b30 | C |
| 0x1d0 | 0x44 | `m_unk_0x44` | `unsigned int` | `dword_C10B38` | 0x00c10b38 | C |
| 0x1d4 | 0x48 | `m_unk_0x48` | `unsigned int` | `dword_C10B3C` | 0x00c10b3c | C |
| 0x1d8 | 0x4c | `m_unk_0x4c` | `unsigned int` | `dword_C10B40` | 0x00c10b40 | C |
| 0x1e0 | 0x54 | `m_unk_0x54` | `unsigned int` | `dword_C10B48` | 0x00c10b48 | C |
| 0x1e4 | 0x58 | `m_unk_0x58` | `unsigned int` | `dword_C10B4C` | 0x00c10b4c | C |
| 0x1e8 | 0x5c | `m_unk_0x5c` | `unsigned int` | `dword_C10B50` | 0x00c10b50 | C |
| 0x1f0 | 0x64 | `m_unk_0x64` | `unsigned int` | `dword_C10B58` | 0x00c10b58 | C |
| 0x1f4 | 0x68 | `m_unk_0x68` | `unsigned int` | `dword_C10B5C` | 0x00c10b5c | C |
| 0x1f8 | 0x6c | `m_unk_0x6c` | `unsigned int` | `dword_C10B60` | 0x00c10b60 | C |
| 0x200 | 0x74 | `m_unk_0x74` | `unsigned int` | `dword_C10B68` | 0x00c10b68 | C |
| 0x204 | 0x78 | `m_unk_0x78` | `unsigned int` | `dword_C10B6C` | 0x00c10b6c | C |
| 0x208 | 0x7c | `m_unk_0x7c` | `unsigned int` | `dword_C10B70` | 0x00c10b70 | C |
| 0x210 | 0x84 | `m_unk_0x84` | `unsigned int` | `dword_C10B78` | 0x00c10b78 | C |
| 0x214 | 0x88 | `m_unk_0x88` | `unsigned int` | `dword_C10B7C` | 0x00c10b7c | C |
| 0x218 | 0x8c | `m_unk_0x8c` | `unsigned int` | `dword_C10B80` | 0x00c10b80 | C |
| 0x220 | 0x94 | `m_unk_0x94` | `unsigned int` | `dword_C10B88` | 0x00c10b88 | C |
| 0x224 | 0x98 | `m_unk_0x98` | `unsigned int` | `dword_C10B8C` | 0x00c10b8c | C |
| 0x228 | 0x9c | `m_unk_0x9c` | `unsigned int` | `dword_C10B90` | 0x00c10b90 | C |
| 0x230 | 0xa4 | `m_unk_0xa4` | `unsigned int` | `dword_C10B98` | 0x00c10b98 | C |
| 0x234 | 0xa8 | `m_unk_0xa8` | `unsigned int` | `dword_C10B9C` | 0x00c10b9c | C |
| 0x238 | 0xac | `m_unk_0xac` | `unsigned int` | `dword_C10BA0` | 0x00c10ba0 | C |
| 0x23c | 0xb0 | `m_unk_0xb0` | `unsigned int` | `dword_C10BA4` | 0x00c10ba4 | C |
| 0x240 | 0xb4 | `m_unk_0xb4` | `unsigned int` | `dword_C10BA8` | 0x00c10ba8 | C |
| 0x244 | 0xb8 | `m_unk_0xb8` | `unsigned int` | `dword_C10BAC` | 0x00c10bac | C |
| 0x248 | 0xbc | `m_unk_0xbc` | `unsigned int` | `dword_C10BB0` | 0x00c10bb0 | C |
| 0x24c | 0xc0 | `m_unk_0xc0` | `unsigned int` | `dword_C10BB4` | 0x00c10bb4 | C |
| 0x250 | 0xc4 | `m_unk_0xc4` | `unsigned int` | `dword_C10BB8` | 0x00c10bb8 | C |
| 0x254 | 0xc8 | `m_unk_0xc8` | `unsigned int` | `dword_C10BBC` | 0x00c10bbc | C |
| 0x258 | 0xcc | `m_unk_0xcc` | `unsigned int` | `dword_C10BC0` | 0x00c10bc0 | C |
| 0x25c | 0xd0 | `m_unk_0xd0` | `unsigned int` | `dword_C10BC4` | 0x00c10bc4 | C |
| 0x260 | 0xd4 | `m_unk_0xd4` | `unsigned int` | `dword_C10BC8` | 0x00c10bc8 | C |
| 0x264 | 0xd8 | `m_unk_0xd8` | `unsigned int` | `dword_C10BCC` | 0x00c10bcc | C |
| 0x268 | 0xdc | `m_unk_0xdc` | `unsigned int` | `dword_C10BD0` | 0x00c10bd0 | C |
| 0x26c | 0xe0 | `m_unk_0xe0` | `unsigned int` | `dword_C10BD4` | 0x00c10bd4 | C |
| 0x270 | 0xe4 | `m_unk_0xe4` | `unsigned int` | `dword_C10BD8` | 0x00c10bd8 | C |
| 0x274 | 0xe8 | `m_unk_0xe8` | `unsigned int` | `dword_C10BDC` | 0x00c10bdc | C |
| 0x278 | 0xec | `m_unk_0xec` | `unsigned int` | `dword_C10BE0` | 0x00c10be0 | C |
| 0x27c | 0xf0 | `m_unk_0xf0` | `unsigned int` | `dword_C10BE4` | 0x00c10be4 | C |
| 0x280 | 0xf4 | `m_unk_0xf4` | `unsigned int` | `dword_C10BE8` | 0x00c10be8 | C |
| 0x284 | 0xf8 | `m_unk_0xf8` | `unsigned int` | `dword_C10BEC` | 0x00c10bec | C |
| 0x288 | 0xfc | `m_unk_0xfc` | `unsigned int` | `dword_C10BF0` | 0x00c10bf0 | C |
| 0x28c | 0x100 | `m_unk_0x100` | `unsigned int` | `dword_C10BF4` | 0x00c10bf4 | C |
| 0x290 | 0x104 | `m_unk_0x104` | `unsigned int` | `dword_C10BF8` | 0x00c10bf8 | C |
| 0x294 | 0x108 | `m_unk_0x108` | `unsigned int` | `dword_C10BFC` | 0x00c10bfc | C |
| 0x298 | 0x10c | `m_unk_0x10c` | `unsigned int` | `dword_C10C00` | 0x00c10c00 | C |
| 0x29c | 0x110 | `m_unk_0x110` | `unsigned int` | `dword_C10C04` | 0x00c10c04 | C |
| 0x2a0 | 0x114 | `m_unk_0x114` | `unsigned int` | `dword_C10C08` | 0x00c10c08 | C |
| 0x2a4 | 0x118 | `m_unk_0x118` | `unsigned int` | `dword_C10C0C` | 0x00c10c0c | C |
| 0x2a8 | 0x11c | `m_unk_0x11c` | `unsigned int` | `dword_C10C10` | 0x00c10c10 | C |
| 0x2ac | 0x120 | `m_unk_0x120` | `unsigned int` | `dword_C10C14` | 0x00c10c14 | C |
| 0x2b0 | 0x124 | `m_unk_0x124` | `unsigned int` | `dword_C10C18` | 0x00c10c18 | C |
| 0x2b4 | 0x128 | `m_unk_0x128` | `unsigned int` | `dword_C10C1C` | 0x00c10c1c | C |
| 0x2b8 | 0x12c | `m_unk_0x12c` | `unsigned int` | `dword_C10C20` | 0x00c10c20 | C |
| 0x2bc | 0x130 | `m_unk_0x130` | `unsigned int` | `dword_C10C24` | 0x00c10c24 | C |
| 0x2c0 | 0x134 | `m_unk_0x134` | `unsigned int` | `dword_C10C28` | 0x00c10c28 | C |
| 0x2c4 | 0x138 | `m_unk_0x138` | `unsigned int` | `dword_C10C2C` | 0x00c10c2c | C |
| 0x2c8 | 0x13c | `m_unk_0x13c` | `unsigned int` | `dword_C10C30` | 0x00c10c30 | C |
| 0x2cc | 0x140 | `m_unk_0x140` | `unsigned int` | `dword_C10C34` | 0x00c10c34 | C |
| 0x2d0 | 0x144 | `m_unk_0x144` | `unsigned int` | `dword_C10C38` | 0x00c10c38 | C |
| 0x2d4 | 0x148 | `m_unk_0x148` | `unsigned int` | `dword_C10C3C` | 0x00c10c3c | C |
| 0x2d8 | 0x14c | `m_unk_0x14c` | `unsigned int` | `dword_C10C40` | 0x00c10c40 | C |
| 0x2dc | 0x150 | `m_unk_0x150` | `unsigned int` | `dword_C10C44` | 0x00c10c44 | C |
| 0x2e0 | 0x154 | `m_unk_0x154` | `unsigned int` | `dword_C10C48` | 0x00c10c48 | C |
| 0x2e4 | 0x158 | `m_unk_0x158` | `unsigned int` | `dword_C10C4C` | 0x00c10c4c | C |
| 0x2e8 | 0x15c | `m_unk_0x15c` | `unsigned int` | `dword_C10C50` | 0x00c10c50 | C |
| 0x2ec | 0x160 | `m_unk_0x160` | `unsigned int` | `dword_C10C54` | 0x00c10c54 | C |
| 0x2f0 | 0x164 | `m_unk_0x164` | `unsigned int` | `dword_C10C58` | 0x00c10c58 | C |
| 0x2f4 | 0x168 | `m_unk_0x168` | `unsigned int` | `dword_C10C5C` | 0x00c10c5c | C |
| 0x2f8 | 0x16c | `m_unk_0x16c` | `unsigned int` | `dword_C10C60` | 0x00c10c60 | C |
| 0x2fc | 0x170 | `m_unk_0x170` | `unsigned int` | `dword_C10C64` | 0x00c10c64 | C |
| 0x300 | 0x174 | `m_unk_0x174` | `unsigned int` | `dword_C10C68` | 0x00c10c68 | C |
| 0x304 | 0x178 | `m_unk_0x178` | `unsigned int` | `dword_C10C6C` | 0x00c10c6c | C |
| 0x308 | 0x17c | `m_unk_0x17c` | `unsigned int` | `dword_C10C70` | 0x00c10c70 | C |
| 0x30c | 0x180 | `m_unk_0x180` | `unsigned int` | `dword_C10C74` | 0x00c10c74 | C |
| 0x310 | 0x184 | `m_unk_0x184` | `unsigned int` | `dword_C10C78` | 0x00c10c78 | C |
| 0x314 | 0x188 | `m_unk_0x188` | `unsigned int` | `dword_C10C7C` | 0x00c10c7c | C |
| 0x318 | 0x18c | `m_unk_0x18c` | `unsigned int` | `dword_C10C80` | 0x00c10c80 | C |
| 0x31c | 0x190 | `m_unk_0x190` | `unsigned int` | `dword_C10C84` | 0x00c10c84 | C |
| 0x320 | 0x194 | `m_unk_0x194` | `unsigned int` | `dword_C10C88` | 0x00c10c88 | C |
| 0x324 | 0x198 | `m_unk_0x198` | `unsigned int` | `dword_C10C8C` | 0x00c10c8c | C |
| 0x354 | 0x1c8 | `m_bParticleSlhtInitFlag` | `unsigned int` | `g_bParticleSlhtInitFlag` | 0x00c10cbc | B |
| 0x358 | 0x1cc | `m_bPartyFormationFlag` | `unsigned char` | `g_bPartyFormationFlag` | 0x00c10cc0 | B |
| 0x359 | 0x1cd | `m_unk_0x1cd` | `unsigned char` | `byte_C10CC1` | 0x00c10cc1 | C |
| 0x35c | 0x1d0 | `m_nPrevActiveRoleIndex` | `unsigned int` | `g_nPrevActiveRoleIndex` | 0x00c10cc4 | B |
| 0x360 | 0x1d4 | `m_nActiveRoleIndex` | `unsigned int` | `g_nActiveRoleIndex` | 0x00c10cc8 | B |
| 0x368 | 0x1dc | `m_unk_0x1dc` | `unsigned int` | `dword_C10CD0` | 0x00c10cd0 | C |
| 0x36c | 0x1e0 | `m_unk_0x1e0` | `unsigned int` | `dword_C10CD4` | 0x00c10cd4 | C |
| 0x3d0 | 0x244 | `m_unk_0x244` | `int` | `unk_C10D38` | 0x00c10d38 | C |
| 0x3d8 | 0x24c | `m_unk_0x24c` | `unsigned int` | `dword_C10D40` | 0x00c10d40 | C |
| 0x3dc | 0x250 | `m_unk_0x250` | `float` | `flt_C10D44` | 0x00c10d44 | C |
| 0x3e0 | 0x254 | `m_fRoleMoveSpeedThreshold` | `float` | `g_fRoleMoveSpeedThreshold` | 0x00c10d48 | B |
| 0x3e8 | 0x25c | `m_unk_0x25c` | `unsigned int` | `dword_C10D50` | 0x00c10d50 | C |
| 0x3ec | 0x260 | `m_unk_0x260` | `unsigned int` | `dword_C10D54` | 0x00c10d54 | C |
| 0x3f0 | 0x264 | `m_unk_0x264` | `unsigned int` | `dword_C10D58` | 0x00c10d58 | C |
| 0x3f4 | 0x268 | `m_unk_0x268` | `unsigned int` | `dword_C10D5C` | 0x00c10d5c | C |
| 0x3f8 | 0x26c | `m_unk_0x26c` | `unsigned int` | `dword_C10D60` | 0x00c10d60 | C |
| 0x3fc | 0x270 | `m_unk_0x270` | `unsigned int` | `dword_C10D64` | 0x00c10d64 | C |
| 0x400 | 0x274 | `m_unk_0x274` | `unsigned int` | `dword_C10D68` | 0x00c10d68 | C |
| 0x404 | 0x278 | `m_unk_0x278` | `unsigned int` | `dword_C10D6C` | 0x00c10d6c | C |
| 0x408 | 0x27c | `m_unk_0x27c` | `unsigned int` | `dword_C10D70` | 0x00c10d70 | C |
| 0x40c | 0x280 | `m_unk_0x280` | `unsigned int` | `dword_C10D74` | 0x00c10d74 | C |
| 0x410 | 0x284 | `m_unk_0x284` | `unsigned int` | `dword_C10D78` | 0x00c10d78 | C |
| 0x414 | 0x288 | `m_unk_0x288` | `unsigned int` | `dword_C10D7C` | 0x00c10d7c | C |
| 0x418 | 0x28c | `m_unk_0x28c` | `unsigned char` | `byte_C10D80` | 0x00c10d80 | C |
| 0x420 | 0x294 | `m_unk_0x294` | `unsigned int` | `dword_C10D88` | 0x00c10d88 | C |
| 0x424 | 0x298 | `m_unk_0x298` | `unsigned int` | `dword_C10D8C` | 0x00c10d8c | C |
| 0x428 | 0x29c | `m_unk_0x29c` | `unsigned int` | `dword_C10D90` | 0x00c10d90 | C |
| 0x42c | 0x2a0 | `m_unk_0x2a0` | `unsigned char` | `byte_C10D94` | 0x00c10d94 | C |
| 0x430 | 0x2a4 | `m_unk_0x2a4` | `unsigned int` | `dword_C10D98` | 0x00c10d98 | C |
| 0x434 | 0x2a8 | `m_unk_0x2a8` | `unsigned int` | `dword_C10D9C` | 0x00c10d9c | C |
| 0x438 | 0x2ac | `m_unk_0x2ac` | `unsigned int` | `dword_C10DA0` | 0x00c10da0 | C |
| 0x43c | 0x2b0 | `m_unk_0x2b0` | `unsigned char` | `byte_C10DA4` | 0x00c10da4 | C |
| 0x488 | 0x2fc | `m_pathFinder` | `AStarPathFinder` | `g_pathFinder` | 0x00c10df0 | A |
| 0x4c4 | 0x338 | `m_unk_0x338` | `unsigned char` | `byte_C10E2C` | 0x00c10e2c | C |
| 0x4e8 | 0x35c | `m_unk_0x35c` | `unsigned int` | `dword_C10E50` | 0x00c10e50 | C |

## §3 A 级证据（3 条）

1. `0x004092CA 89 1D C8 0C C1 00 mov DWORD PTR ds:0xc10cc8,ebx` → `g_nActiveRoleIndex`；`0xc10cc8−0xc10968=0x360`。
2. `0x00408FE7 8B 0D BC 0C C1 00 mov ecx,DWORD PTR ds:0xc10cbc` / `0x00408FFB 89 1D BC 0C C1 00 mov DWORD PTR ds:0xc10cbc,ebx` → `g_bParticleSlhtInitFlag`；`0xc10cbc−base=0x354`。
3. `g_pathFinder@0xc10df0`：ctor thunk `0x4117A0→0x408390` 写 vtable `0x56A6D0`；`RoleSystem::PathFollowUpdate 0x413CD0` 以实例基址调用；`0xc10df0−base=0x488`。

## §4 读数与消费点

- `check`：`0 new errors + 17 frozen(advisory), 298 warnings — PASS`；`OVERLAP-VIEW` **305→178**，满足 ≤200。
- g_palScript 仍报 26 条，全部是 union 外 offset（如 0x4/0x88/0xa6/0x192/0x1a4…）；union 内 127 条已全部有具名路径。
- 本卡落地时 `check_annotations.py:325-376` 的 `_member_offset_map` 已被并发改为递归 inline union/struct（doc 该节此前记录的“不递归”已过时）；`_walk` 按 base+内层 offset 展开，因此本视图的字段可直接命中 alias offset。`pipeline/gen/data.py` 跳过 `_inline_*` 只影响生成器侧，不影响 check 的 WARN。

## §5 边界与后续

- 只改 `PalScript.json`（+642 行，新增视图127字段）、`data/status/palascript_union_view.json`、本 doc；未改 pipeline/tests。
- 既有 `slot`/`overlay`/`script_state` 未动；`binary_size` 2176 未变。
- union 外 26 条 alias 若要继续降 WARN，可在后续卡按顶层成员建模（需逐个核对与 `m_nTodo_04C` 等既有成员的区间冲突）；本卡不声称。
- 127 个字段中 A 级 1 条、B 级 4 条、C 级 122 条（C=仅有 alias 地址/类型，无语义访问证据，已在 JSON `gap_reason` 之外保留 alias 原名）。
