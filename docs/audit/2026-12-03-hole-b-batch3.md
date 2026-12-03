# B 类洞第 3 批（61–90 名）：三桶判定与零命中候选导出

## 0. 基线与工具口径

- 命令：`python3 tools/census_struct_holes.py`（VC6 对齐感知，v3 规则）。
- 聚类口径（同 #350 rev6 §0）：读 `asm/pal3/function_identity.json` **3513 行**（全部函数，含 ctor/dtor），建 `[va,va+size)->ann_class` 区间；逐行扫 `data/status/_disasm_cache.txt`，只计基址非 `esp`、正位移精确 `[reg+0xOFF]` 且命中行落在该类区间内的存取。复跑输出：`identity rows=3513`。
- 本窗口同一命令、只回退本卡 6 个 JSON 的增量：全库洞字节 **868,021B → 867,961B（−60B）**，本卡 6 类合计同样 −60B（见 §3）。
- 开工读 `pal3/src/**/*.h` 的 `_gap_/_tail_` 声明（≤128B、off>0、排除 `_ns_udts`/`_inline_`）共 1064 条/15,256B。
- 全库零命中：`tools/screen_hole_writes.py` 原始行 `hits==0` 且 `start>0`、排除 `_inline_*` → **242 条 / 5,818B**，已写 `data/status/b_holes_zero_hit.json`。

## 1. 61–90 名 30 行三桶表

| # | 类 | 偏移 | 字节 | kind | 类内访问 | 判定（三桶） |
|---:|---|---:|---:|---|---:|---|
| 61 | `ScreenEffectNode` | `0x64` | 64 | `_gap_` | 0 | real_padding |
| 62 | `UIGameFrm` | `0x9c` | 64 | `_gap_` | 0 | real_padding |
| 63 | `UI3DModelNode` | `0xa8` | 64 | `_gap_` | 2 | type_error |
| 64 | `NPC` | `0xe4` | 64 | `_gap_` | 0 | real_padding |
| 65 | `ArcSceneMonster` | `0xf0` | 64 | `_gap_` | 0 | real_padding |
| 66 | `tagRoleActionState` | `0x244` | 64 | `_gap_` | 0 | real_padding |
| 67 | `NPC` | `0x270` | 64 | `_gap_` | 0 | real_padding |
| 68 | `NPC` | `0x308` | 64 | `_gap_` | 0 | real_padding |
| 69 | `UIScenePanel` | `0x2b70` | 64 | `_gap_` | 0 | real_padding |
| 70 | `UIScenePanel` | `0x2c30` | 64 | `_gap_` | 0 | real_padding |
| 71 | `CCBRoleState` | `0x4d78` | 64 | `_gap_` | 0 | real_padding |
| 72 | `LineupUI` | `0x26764` | 64 | `_gap_` | 1 | type_error |
| 73 | `CameraCtrl` | `0x272` | 62 | `_gap_` | 3 | type_error |
| 74 | `ScriptSystem` | `0x2c` | 60 | `_gap_` | 0 | real_padding |
| 75 | `ScreenEffectRingNode` | `0x68` | 60 | `_gap_` | 0 | real_padding |
| 76 | `PAL3` | `0x160` | 60 | `_gap_` | 0 | real_padding |
| 77 | `PropUI` | `0x2e4` | 60 | `_gap_` | 0 | real_padding |
| 78 | `PalScriptMgr` | `0x380` | 60 | `_gap_` | 0 | real_padding |
| 79 | `CameraCtrl` | `0x4b4` | 60 | `_gap_` | 0 | real_padding |
| 80 | `RoleSystem` | `0x5e0` | 60 | `_gap_` | 0 | real_padding |
| 81 | `CCBMagicWindow` | `0x80` | 56 | `_gap_` | 0 | real_padding |
| 82 | `ScriptSystem` | `0xd4` | 56 | `_gap_` | 0 | real_padding |
| 83 | `tagRoleSystemData` | `0x11c` | 56 | `_gap_` | 0 | real_padding |
| 84 | `CCBUI` | `0xa10` | 56 | `_tail_` | 0 | real_padding |
| 85 | `SwordUI` | `0x2bcfc` | 56 | `_gap_` | 2 | type_error |
| 86 | `CCBTaskSlot208` | `0x1c` | 52 | `_gap_` | 0 | real_padding |
| 87 | `ArcSceneMonster` | `0xb8` | 52 | `_gap_` | 0 | real_padding |
| 88 | `PalScriptMgr` | `0xb44` | 52 | `_gap_` | 0 | real_padding |
| 89 | `tagRoleTaskData` | `0x18` | 48 | `_gap_` | 0 | real_padding |
| 90 | `Camera` | `0xac` | 48 | `_gap_` | 2 | type_error |

说明：`类内访问` 为精确起点访问数（`/tmp/b353_access.json`）；本轮仅 6 个类存在内部位移访问，其余 24 处为 0 访问真填充。`type_error`（本表已落地的 6 处）指原洞内部含分类型成员才能落地，本卡未逐段完成。

## 2. 落地 6 处/16 个成员（binary_size 不变）

| 类 | 偏移 | 成员 | 类型 | 证据 |
|---|---:|---|---|---|
| `Camera` | `0xac` | `m_unk_0xac` | `unsigned char` | B：指令宽度/FPU |
| `Camera` | `0xb0` | `m_unk_0xb0` | `void *` | B：指令宽度/FPU |
| `Camera` | `0xb4` | `m_unk_0xb4` | `float` | B：指令宽度/FPU |
| `CameraCtrl` | `0x272` | `m_unk_0x272` | `short` | B：指令宽度/FPU |
| `CameraCtrl` | `0x274` | `m_unk_0x274` | `int` | B：指令宽度/FPU |
| `ScreenEffectNode` | `0xa0` | `m_unk_0xa0` | `int` | B：指令宽度/FPU |
| `CCBUI` | `0xa40` | `m_unk_0xa40` | `int` | B：指令宽度/FPU |
| `CCBUI` | `0xa44` | `m_unk_0xa44` | `int` | B：指令宽度/FPU |
| `UI3DModelNode` | `0xc4` | `m_unk_0xc4` | `int` | B：指令宽度/FPU |
| `UI3DModelNode` | `0xc8` | `m_unk_0xc8` | `int` | B：指令宽度/FPU |
| `UI3DModelNode` | `0xd8` | `m_unk_0xd8` | `int` | B：指令宽度/FPU |
| `SwordUI` | `0x2bd0c` | `m_unk_0x2bd0c` | `int` | B：指令宽度/FPU |
| `SwordUI` | `0x2bd10` | `m_unk_0x2bd10` | `int` | B：指令宽度/FPU |
| `SwordUI` | `0x2bd14` | `m_unk_0x2bd14` | `int` | B：指令宽度/FPU |
| `SwordUI` | `0x2bd2c` | `m_unk_0x2bd2c` | `short` | B：指令宽度/FPU |
| `SwordUI` | `0x2bd2e` | `m_unk_0x2bd2e` | `short` | B：指令宽度/FPU |
| `SwordUI` | `0x2bd30` | `m_unk_0x2bd30` | `int` | B：指令宽度/FPU |

### 代表访问原文

```
# Camera (0x0052beb0 内)
0x52c2a5  mov BYTE PTR [edi+0xac],cl
0x52c070  lea eax,[ecx+0xb0]
0x52c2b3  fstp DWORD PTR [edi+0xb4]
# CameraCtrl
0x48c5d8  cmp WORD PTR [ebx+0x272],0x0
0x48c748  mov si,WORD PTR [eax+0x272]
0x41de8b  cmp edx,DWORD PTR [ecx+0x274]
# ScreenEffectNode
0x4b7c60  mov DWORD PTR [edi+0xa0],eax
0x4b7d7b  mov DWORD PTR [esi+0xa0],0x1
0x4b7f53  mov DWORD PTR [esi+0xa0],edi
# CCBUI
0x518396  mov DWORD PTR [esi+0xa40],edx
0x51923f  mov eax,DWORD PTR [ecx+0xa40]
0x51839c  mov DWORD PTR [esi+0xa44],0xffffffff
# UI3DModelNode
0x4b7811  mov ecx,DWORD PTR [eax+0xc4]
0x4b79a6  mov ecx,DWORD PTR [eax+0xc8]
0x4b765f  mov edi,DWORD PTR [eax+0xd8]
# SwordUI
0x4adb31  mov eax,DWORD PTR [esi+0x2bd0c]
0x4adb43  mov bx,WORD PTR [esi+0x2bd2c]
0x4adb29  cmp DWORD PTR [esi+0x2bd30],ebp
```

## 3. 六类洞字节前后（同工具同口径）

| 类 | before holes/bytes | after holes/bytes | ΔB |
|---|---:|---:|---:|
| `Camera` | 14/348 | 14/336 | -12 |
| `CameraCtrl` | 20/3467 | 20/3463 | -4 |
| `ScreenEffectNode` | 2/112 | 2/108 | -4 |
| `CCBUI` | 3/68 | 3/60 | -8 |
| `UI3DModelNode` | 1/64 | 3/52 | -12 |
| `SwordUI` | 6/519 | 7/499 | -20 |

## 4. 读数

- `check_annotations`：`0 new errors + 19 frozen(advisory), 111 warnings — PASS`。
- `run_apply_export_idalib.py`：RC=0。
- `codegen all --skip-probe`：生成 229 个 cpp；RC=1 仅来自链尾 `compile_regression` 旧基线（已知假失败）。新成员在生成头：`Camera.h:55 float m_unk_0xb4`、`SwordUI.h:95 int m_unk_0x2bd30` 等。
- 窗口 census（本卡落地后实跑，未写 `data/status/s4_baseline.json`）：`generated_at=2026-12-03T12:48:45`，`229 total / ok182 / fail_own47 / imported0`，`sum errors=426`；lead 可在同窗口复跑，读数以 `data/status/probe_census.json` 为准。
- warning 数：开工前 110，落地后曾 111；多出的 1 条是 `WARN: REF:gen 树(...)早于最新注解(...)` 的生成树时间戳提示，重跑 `codegen all` 后消失，现为 `110 warnings`，与开工前相同（非 name_drift）。

## 5. 零命中导出

- `data/status/b_holes_zero_hit.json`：242 行、5,818B，字段 `count/rows[{class,kind,start,bytes,header}]`；判据 hits==0、start>0、排除 `_inline_*`。

## 6. 未覆盖

- 24 个 0 访问洞仍为 `real_padding` 未落地；`type_error?` 未细分内部布局。
- 成员语义未证，用 `m_unk_*`（类型由指令宽度证明）。
