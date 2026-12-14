# #749 L1 strict 6 条：层级定性与行级补丁清单（只读）

生成时间：2026-12-14T16:09:02+08:00；人口：`data/status/layout_diff_census.json` strict 6 条。

## 0. 结论

6 条 strict 位移全部集中在**目标之前的类布局**：`class_members` 4 条、`class_size` 1 条、`归属/语义待查（不可单点）` 1 条（#48）。**没有一条可以直接靠单行 JSON 改动修复**；所有候选补丁都标为“危险/不可单点”，替代路径是重建对应成员表。

差值分布：`#34 +0x40`、`#37 +0x40`、`#46 +0x40`、`#48 +0x2CD`、`#86 +0x40`、`#116 +0x8`。

## 1. 人口与复现

判据：`main=L1`，且该函数所有 `class=L1` 的 evidence 的 `comp_disp−orig_disp` 为同一非零常数。按 #746 已定 strict 名单 + 本卡逐条原/编字节复核，实得 6 条（#34/#37/#46/#48/#86/#116），不是 18 条全部。注：`layout_diff_census` 的 `comp_ins` 对 #34/#37/#46/#48 为空，本条改用 `data/status/s4_diff_detail.json` 的 `orig_hex/comp_hex` 做 capstone 双侧解码；六条都有原/编成对指令，JSON `raw_ins` 可逐条复算。

```bash
python3 - <<'PY'
import json
d=json.load(open('data/status/l1_strict6_patch_plan.json'))
for r in d['rows']:
    print(r['i'], r['va'], r['symbol'], r['delta'], r['layer'])
PY
```

## 2. 逐条层级与证据

| # | 符号/VA | Δ | 目标 | 相邻成员/ gap | 层 | 置信 |
|---|---|---|---|---|---|---|
| 34 | `?GetMode@UIGameFrm@@QAEHXZ` 0x0044ff60 | +0x40 | `this->m_nSceneTransition` | 0x38c8 m_nPrevSceneState / 0x38d0 m_aItemData / 4/4 | **class_members** | high |
| 37 | `?GetScriptBufferAddr@PalScript@@QAEHXZ` 0x00523e70 | +0x40 | `this->m_szDialog2[184]` | 0x514 m_szDialog1 / 0x614 m_szDialog2 / 0xF4 | **class_members** | medium |
| 46 | `?SaveLoadState@PalScript@@QAEHXZ` 0x00431c00 | +0x40 | `this->m_RoleSlotArray.overlay.m_nLoadState / m_nNext` | 0x188 m_unk_0x188 / 0x18c m_RoleSlotArray / 4 | **class_members** | high |
| 48 | `?SetEquipSlotData@RoleStatePanel@@QAEHXZ` 0x004a4fc0 | +0x2cd | 目标0x4b2c的this归属未定（不是已证m_par成员） | 0x12f8 m_par / 0x136f8 m_par2 / 0x12400 | **归属/语义待查（不可单点）** | low |
| 86 | `?FreeLoadBuffer@PalScript@@QAEXXZ` 0x004319c0 | +0x40 | `m_RoleSlotArray.overlay.m_nLoadFromFile/m_nLoadState/m_nNext` | 0x188 m_unk_0x188 / 0x18c m_RoleSlotArray / 4 | **class_members** | high |
| 116 | `?LerpToTarget@CCBStageCam@@QAEDXZ` 0x004e7b50 | +0x8 | `this[1].m_Task[13].fp[1]/fp[2]` | 0x2d8 m_nTask / 0x2dc m_nCurTask / 0x2e0 m_Task / 0/4 | **class_size** | high |

### 2.1 逐条证据

六条原始/编译成对指令（capstone；完整数组见 JSON `raw_ins`）：

| # | 原指令 | 编译指令 |
|---|---|---|
| 34 | `mov eax,[ecx+0x38cc]` | `mov eax,[ecx+0x390c]` |
| 37 | `mov eax,[ecx+0x6cc]` | `mov eax,[ecx+0x70c]` |
| 46 | `mov eax,[ecx+0x204]` / `mov [ecx+0x208],eax` | `mov eax,[ecx+0x244]` / `mov [ecx+0x248],eax` |
| 48 | `mov byte [ecx+0x4b2c],0` | `mov byte [ecx+0x4df9],0` |
| 86 | `mov eax,[esi+0x200]` / `mov [esi+0x204],edi` / `mov [esi+0x208],edi` | `mov eax,[esi+0x240]` / `mov [esi+0x244],edi` / `mov [esi+0x248],edi` |
| 116 | `mov edx,[ecx+0x1f74]` / `cmp [ecx+0x1f78],eax` | `mov edx,[ecx+0x1f7c]` / `cmp [ecx+0x1f80],eax` |

**#34 `?GetMode@UIGameFrm@@QAEHXZ`**

- 目标：`this->m_nSceneTransition`；注解：`0x38cc m_nSceneTransition`；Δ=+0x40。
- 证据：同款 MSVC 标志探针实测 `sizeof(UIGameFrm)=28332=28268+0x40`；`m_aItemData=0x3910`、`m_aEmotesBytes=0x3914`，注解为 0x38d0/0x38d4，**整段 +0x40**；目标前 0x38c8/0x38cc 仅隔 4B，说明 0x38c4 前缺 0x40，不是 PDB 31364 的尾部差。`GetMode` 体只有 `return this->m_nSceneTransition`。

**#37 `?GetScriptBufferAddr@PalScript@@QAEHXZ`**

- 目标：`this->m_szDialog2[184]`；注解：`0x614 m_szDialog2 char[256]`；Δ=+0x40。
- 证据：decomp 展开 `m_szDialog2[184]`；原 0x6cc=0x614+0xb8，编 0x70c=0x654+0xb8。即 `m_szDialog2` 之前多/少 0x40；decomp 同时显示 PalScript 的 `m_szDialog2` 起点前是 0x514 m_szDialog1 与 0x5b8 gap。

**#46 `?SaveLoadState@PalScript@@QAEHXZ`**

- 目标：`this->m_RoleSlotArray.overlay.m_nLoadState / m_nNext`；注解：`0x18c m_RoleSlotArray union (overlay +0x78/+0x7c)`；Δ=+0x40。
- 证据：两条 L1b 都是 +0x40：`m_nLoadState` 原0x204→编0x244、`m_nNext` 原0x208→编0x248；decomp 明确是 `m_RoleSlotArray.overlay` 两字段；union 起点 0x18c 未变、union 内部字段整体 +0x40，说明 `m_RoleSlotArray` 之前的成员表少/多 0x40。

**#48 `?SetEquipSlotData@RoleStatePanel@@QAEHXZ`**

- 目标：0x4b2c 的 `this` 归属未定；原指令 `mov ecx,[eax+0x1c0]` 后再写 `[ecx+0x4b2c]`，不是已证的 RoleStatePanel 起点；注解 `m_par` 0x12f8、`m_par2` 0x136f8 与原/编指令均一致。
- 证据：成员表未移（m_par/m_par2 对齐）；0x4b2c−0x12f8=0x3834=24*0x248+0x174，刚好落在 UIParticle 数组内，但 decomp 是 `gfxMgr->pSceneGraph->pnodebuf[713]`，与 m_par 不一致。若归属 RoleStatePanel，只能是 UIListBox 基类/子对象边界；PDB UIListBox=1288 vs 注解72。**先证 this 归属** 才能判层；本行不填 base_size（无算术依据），标“归属/语义待查（不可单点）”。

**#86 `?FreeLoadBuffer@PalScript@@QAEXXZ`**

- 目标：`m_RoleSlotArray.overlay.m_nLoadFromFile/m_nLoadState/m_nNext`；注解：`0x18c m_RoleSlotArray union (overlay +0x74/+0x78/+0x7c)`；Δ=+0x40。
- 证据：三条 L1 全是 +0x40（0x200→0x240、0x200→0x240、0x204→0x244）；decomp 是同一个 `m_RoleSlotArray.overlay` 三字段；与 #46 同根，union 起点/内部布局前移。

**#116 `?LerpToTarget@CCBStageCam@@QAEDXZ`**

- 目标：`this[1].m_Task[13].fp[1]/fp[2]`；注解：`0x2e0 m_Task tagCamTask[50]; tagCamTask.fp char*[4] @0x0`；Δ=+0x8。
- 证据：decomp 是 `this[1].m_Task[13].fp[1] == -1`；同款探针 `sizeof(CCBStageCam)=0x1884`，注解 0x1880，**类尺寸 +4**；另 tagCamTask 内 `fp[1]` 再 +4，合计 +8。原0x1f74、编0x1f7c 的差不能全部算到 fp[1]。

## 3. 行级补丁清单（建议，不落盘）

| # | 文件:行 | 键 | 现值 | 建议值 | 单点? | 风险 |
|---|---|---|---|---|---|---|
| 34 | `data/annotations/structs/UIGameFrm.json:152` | `0x38c4..0x38cc` gap | `0x38c4 8B` | `先补 0x40 缺失槽` | 否 | 0x38c4 前缺 0x40，整段成员表前移；改 binary_size 不改变布局。 |
| 37 | `data/annotations/structs/PalScript.json:1213` | `m_szDialog2.offset` | `0x614` | `0x5d4（候选，危险）` | 否 | 影响 PalScript 全部 script-state/角色槽访问；会与 0x5b8 gap 冲突。 |
| 46 | `data/annotations/structs/PalScript.json:264` | `m_RoleSlotArray.offset` | `0x18c` | `0x14c（候选，危险）` | 否 | 牵动 PalScript 全部 overlay/script_state 访问。 |
| 48 | —（不改 JSON） | — | — | 先证 [eax+0x1c0] 子对象类型/尺寸 | 否 | 无算术依据，不填 base_size；目标来自子对象，不是已证 m_par。 |
| 86 | `data/annotations/structs/PalScript.json:264` | `m_RoleSlotArray.offset` | `0x18c` | `0x14c（候选，危险）` | 否 | 与 #46 相同，牵动所有 overlay 访问。 |
| 116 | `data/annotations/structs/CCBStageCam.json:3` | `binary_size` | `0x1880` | `0x1884（候选）` | 否 | 先修类尺寸+4，再修 tagCamTask.fp[1] +4，两条一起才对齐。 |

### 3.1 补丁说明

- **#34**：`sizeof` 只差 +0x40，且 0x38c4 前没有 gap；必须先补 0x40 缺失成员，不能改 binary_size。
  替代路径：按 PDB/探针重建 UIGameFrm 0x38c4 之前的成员表，再复测 GetMode。
- **#37**：直接减 0x40 会与 0x5b8 的 gap 重叠，说明并非单一 `m_szDialog2` 行错，而是 0x18c..0x614 间某个成员表尺寸错。不建议只改这一行。
  替代路径：先重建 PalScript 0x18c..0x614 成员表（重点 m_RoleSlotArray/m_szDialog1），再重跑本函数。
- **#46**：降低 union 起点会与0x188成员重叠；不能只改 union offset。
  替代路径：用 PDB/ctor 重建 0x44..0x18c 的成员表；本函数仅作为复测点。
- **#48**：不能改 m_par 单个字段；必须先确认 0x4b2c 是哪个对象，当前 decomp 不支持 `m_par` 语义。
  替代路径：补 IDB 对 0x4a4fc0 的 this 归属/decomp；确认是 UIParticle 元素还是 SceneGraph 全局。
- **#86**：与 #46 同一补丁点；不能单点。
  替代路径：与 #46 一起做 PalScript 0x44..0x18c 成员表重建。
- **#116**：只改 m_Task 起点会改所有任务；`tagCamTask.fp` 是 char*[4]，fp[1] 固定 +4，无法从单字段解释 +8；需核 tagCamTask 结构体。
  替代路径：补 IDB 对 tagCamTask 的 sizeof/对齐与 m_Task[13] 布局；确认 fp 数组是否被注释成 4 个指针但实际有 6 个。

## 4. 改后预期

**6 条没有一条可以单点改 `binary_size` 得到 `n_diff→0`**：`binary_size` 只是元数据，不改变 C++ 布局。#116 即使把 `binary_size` 从 0x1880 改为 0x1884（+4），还必须同时把 `tagCamTask.fp[1]` 的 +4 修掉，才可能对齐；#34 必须先补 0x38c4 前缺失的 0x40 成员；#37/#46/#86 需重建 PalScript 0x18c..0x614 成员表；#48 先证 this 归属。

## 5. 不可单点修与风险

本卡 6 条全部判为不可单点修：`#37/#46/#86` 同一 PalScript 0x44..0x18c 成员表；`#34` 需整段 UIGameFrm 0x3800..0x3910；`#48` 需先证 this/子对象与 UIParticle 元素；`#116` 需证 `tagCamTask.fp`/m_Task 的真实布局。禁止只改目标字段名或把偏移写成编译值。

## 6. 复跑命令

```bash
python3 - <<'PY'
import json
d=json.load(open('data/status/l1_strict6_patch_plan.json'))
print(d['meta'])
for r in d['rows']: print(r['i'],r['delta'],r['layer'],r['single'])
PY
```
