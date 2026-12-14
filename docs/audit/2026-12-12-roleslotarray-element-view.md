# PalScript.m_RoleSlotArray 元素视图：证据、判定与生成器缺口（#698）

## 0. 结论

`PalScript` 的 `m_RoleSlotArray` 位于 **0x18C，size=896（0x380）**。当前该偏移已经是一个 **四视图 union**，不是“裸缓冲区”：

| union 视图 | 形态 | 说明 |
|---|---|---|
| `slot` | `tagRoleSlot` | 现有单成员视图，只证 `nRoleID` |
| `overlay` | 38 个字段 | `_todo_18D`、`m_bRoleAction`、`m_nLoadState` 等 |
| `script_state` | 9 个字段 | `m_pCurrentScript`、`m_nActiveRoleIndex`、`m_szSceneUIText` 等 |
| `role_slot_alias_view` | **126 个字段，offset 4..860** | 元素内已有的 unk 槽集合 |

因此本卡的“元素视图落地”不是从零建模，而是**尝试把 `role_slot_alias_view` 里的 unk 槽替换成有类型的字段**。这次替换触发生成器缺口，已由 lead 保存为 `stash@{0}`（`p698-broken-inline-union`）并恢复树；**最终工作树没有留下任何 `PalScript.json` 改动**，当前 `0x18C` 保持上述四视图。

本卡最终只交付：
- 元素步长 **0x380/896** 的指令证据；
- 4 条候选的归属判定，并区分“替换已有 unk 槽”与“新增槽”；
- 破坏态生成器缺口报告，交 #585/#589 的发射路径 owner。

判定摘要：
- `0x364` = 元素0 **+0x1D8**，四视图都没有该槽，属**新增**；
- `0x3E8` = 元素0 **+0x25C**，已有 `m_unk_0x25c` 等 12 个 dword，属**替换**；
- `0x420` = 元素0 **+0x294**，已有 `m_unk_0x294/0x298/0x29C`，属**替换**；
- `0x734` = 元素基址 +0x5A8，超出 896B 元素0；当前 `0x734` 另有 `m_fSceneTileSize`，**无法判定为数组元素**，不改。

## 1. 元素步长与基址证据

反汇编（`data/status/_disasm_cache.txt`，逐字）：

```text
421574  lea edx,[ecx+0x18c]     ; SetAction：元素基址 0x18C
421584  add edx,0x380           ; 元素步长 0x380
421cb4  lea esi,[edi+0x1d4]     ; BindRolesToStage：0x18C+0x48
421ceb  add esi,0x380           ; 同一 stride
```

`0x421cb4` 的 `0x1d4` 是元素内 +0x48 的视图（0x18C+0x48），不是第二个数组基址；它和 `SetAction` 的 0x18C 用同一个 0x380 步长，构成 3 条以上 `[i*S]` 访问证据。

`SetAction` 另有一处返回 `this+0xE0+index*896` 的指针，与 `known_members` 的 0x18C 相差 0xAC；这是**基址视图冲突**，本卡不据此改基址，也不把 0xE0 强写成数组起点。元素内偏移一律相对 0x18C 计算。

## 2. 4 条候选逐条判定

| 候选全局 | 相对 0x18C | 当前槽状态 | 施工性质 | 证据/判定 |
|---|---:|---|---|---|
| `dword_C10CCC` (0x364) | +0x1D8 | 四视图（slot/overlay/script_state/alias）都无此槽 | **新增** | `0x40908F mov ds:0xC10CCC,ebx`、`0x40F066 mov ds:0xC10CCC,eax` 写；`0x40C9F0 cmp ds:0xC10CCC,1` 读比较；元素0 [0x18C,0x50C) 内，判元素0 字段。stash 里在 alias 的 472（0x1D8）新增 `m_nFullInitState`。 |
| `dword_C10D50` (0x3E8) | +0x25C | alias 已有 `m_unk_0x25c`（unsigned int）及 +0x260..+0x288 共 12 个 dword | **替换** | `0x4145CE mov ds:0xC10D50,ecx`、`0x4145D4 mov ds:0xC10D54,edx` 起连写；`RoleSystem::UpdateMovement` 初始化 12 个 ±12.0 的插值/探测表，覆盖 +0x25C..+0x28B。stash 把 12 个 dword 合并为 `float[12] m_aMoveProbeOffsets`。 |
| `dword_C10D88` (0x420) | +0x294 | alias 已有 `m_unk_0x294`、`m_unk_0x298`、`m_unk_0x29C` 三个 dword | **替换** | `0x412429 mov ds:0xC10D88,0`、`0x412439 mov ds:0xC10D8C,0x3F800000`、`0x412443 mov ds:0xC10D90,0`，语义为 (0,1.0f,0) 的旋转重置向量。stash 合并为 `float[3] m_vRotationReset`。 |
| `dword_C1109C` (0x734) | +0x5A8 | 不在 alias 的 4..860 范围内；`0x734` 当前是 `m_fSceneTileSize`（float） | **不替换/无法判定** | 896B 元素末端 = 0x18C+0x380 = 0x50C，0x734 在元素0 外。若按 stride 推 element1 起点 0x50C，则 0x734=+0x228，但 element1 末端 0x88C 超过 PalScript size 0x880，不能构成完整元素；无 `m_nRoleCount>=2` 证据。现有 `m_fSceneTileSize` 保留。 |

## 3. 元素0 视图建议（本轮不落地）

证据支持的元素0 前缀（相对 0x18C）：

```text
+0x1D8  int       m_nFullInitState       ; 0x40908F/0x40F066 写 0xC10CCC，0x40C9F0 比较 1
+0x25C  float[12] m_aMoveProbeOffsets    ; 0x4145CE.. 连写 12 个 ±12.0
+0x294  float[3]  m_vRotationReset       ; 0x412429/439/443 写 0/1.0f/0
```

若后续生成器支持 union 内匿名成员类型命名，推荐把上述字段放进 `m_RoleSlotArray` 的 `role_slot_alias_view`；不要用 `gbVec3D`（带 ctor/dtor，union 成员非平凡，触发 C2620），也不要把 `tagRoleSlot` 直接数组化（会掩盖元素内已证的异形字段，且 PalScript size 0x880 容不下第二个完整 0x380 元素）。

## 4. 破坏态与生成器缺口（现场已回退）

本轮试替换时，`PalScript.json` 的 alias 内嵌匿名 `{ int; float[12]; float[3]; }` 被生成器发成 `_inline_PalScript_m_RoleSlotArray::$936C...::$3F2E... m_vRotationReset`；`$3F2E...` 类型没有 typedef，使用点报 C2027/C2146/C2501，整树 230 个单元被阻断。

现场指针（**当前树已恢复，以下行号仅指破坏态**）：
- `git stash show --stat stash@{0}`：`PalScript.json | 15 insertions(+), 69 deletions(-)`，stash 名 `p698-broken-inline-union`；
- 原文备份：`/tmp/PalScript.json.broken_0113`（98284B）；
- 破坏态生成头：`include/pal3/gen/_ns_udts.h:217` 的 union 体、`:413` 的 `$3F2E...` 未定义类型。

**当前树复核**：`grep -c '\$[0-9A-F]\{8\}' include/pal3/gen/_ns_udts.h` = **0**；217 行是正常的 `union _inline_PalScript_m_RoleSlotArray {`。说明该断点只存在于 stash 现场，不在当前工作树。

结论：这是 `pipeline/gen` 的 inline 类型命名/发射缺口，不是单个字段可修；应等 #585/#589 的“发射路径单点化”解决匿名 struct 的命名后再落。`gbVec3D` 的 C2620 是另一条独立限制（非平凡 union 成员），同样不在本卡硬修。

## 5. 验证与状态

```bash
python3 pipeline/cli.py check
# 0 new errors, 8 warnings — PASS（HEAD 的 PalScript.json）

git status --porcelain -- data/annotations/structs/PalScript.json
# 空：本卡未留下 annotations 改动

git stash list | head -1
# stash@{0}: On pal3: p698-broken-inline-union（破坏态，未恢复）

grep -c '\$[0-9A-F]\{8\}' include/pal3/gen/_ns_udts.h
# 0：当前树可复现的正常状态
```

树已于 2026-12-13T01:30:59 由 lead 恢复：`census` **231 单元 / ok 231 / sum_errors 0**；`find pal3/src -name '*.cpp'` = 231。`codegen all` 的 RC1 是回归检测器拿 12-03 旧基线比“破裂态重建”产生的噪声，普查本身干净（lead thread seq5）。

## 6. 未覆盖/边界

- `0x734` 不属元素0；若后续要建模元素1，需要先证明 `m_nRoleCount` 的上界与 `PalScript` 大小能容纳，当前证据不足，保持原字段。
- `SetAction` 返回 `+0xE0` 与已知成员 0x18C 的 0xAC 基址冲突已记录；本卡不据此改基址，避免把 896B 元素整体平移。
- 本卡不动 `tagRoleSlot.json`；`tagRoleSlot` 仍只证 `nRoleID`，元素内其余字段通过 doc 记录、等生成器支持后再落。
