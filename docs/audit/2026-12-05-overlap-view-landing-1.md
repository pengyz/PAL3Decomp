# OVERLAP-VIEW 落地第一批（#466）

## 0. 口径

- 方案表来源：`docs/audit/2026-12-05-overlap-view-114-plan.md`（#464），`/tmp/overlap464d.json` 114 行。
- 目标：`check` 的 `OVERLAP-VIEW` WARN 114 → ≤80。
- 写域：`data/annotations/structs/`。只加 `known_members`，不改 `binary_size`，不改 `globals.json` / pipeline。
- 成员命名：无法从调用点推出语义的，按仓库既有未知占位规则 `m_unk_0x<off>`；能命中的用语义名（`m_fCombatTimer`、`m_fCombatHalfParam`、`m_ScriptMgrStringBuffer` 等）。

## 1. 落地 27 条（补成员）

| # | 类 | 偏移 | 成员 | 类型 | 原全局（alias） | 访问证据 |
|---|---|---|---|---|---|---|
| 1 | PalScript | 0xb4 | m_unk_0xB4 | unsigned int | dword_C10A1C | 0x0040bb2d |
| 2 | PalScript | 0xb8 | m_unk_0xB8 | unsigned int | dword_C10A20 | 0x0040bb39 |
| 3 | PalScript | 0xc0 | m_unk_0xC0 | unsigned int | dword_C10A28 | 0x0040bb4d |
| 4 | PalScript | 0xd0 | m_unk_0xD0 | unsigned int | dword_C10A38 | 0x0040bb63 |
| 5 | PalScript | 0xe0 | m_unk_0xE0 | unsigned int | dword_C10A48 | 0x0040bb81 |
| 6 | PalScript | 0xe4 | m_unk_0xE4 | unsigned int | dword_C10A4C | 0x0040bb77 |
| 7 | PalScript | 0xe8 | m_unk_0xE8 | unsigned int | dword_C10A50 | 0x0040bb87 |
| 8 | PalScript | 0x120 | m_unk_0x120 | unsigned int | dword_C10A88 | 0x0040bbdc |
| 9 | PalScript | 0x130 | m_unk_0x130 | unsigned int | dword_C10A98 | 0x0040bbfa |
| 10 | PalScript | 0x134 | m_unk_0x134 | unsigned int | dword_C10A9C | 0x0040bbf0 |
| 11 | PalScript | 0x140 | m_unk_0x140 | unsigned int | dword_C10AA8 | 0x0040bc20 |
| 12 | PalScript | 0x144 | m_unk_0x144 | unsigned int | dword_C10AAC | 0x0040bc1a |
| 13 | PalScript | 0x148 | m_unk_0x148 | unsigned int | dword_C10AB0 | 0x0040bc26 |
| 14 | PalScript | 0x150 | m_unk_0x150 | unsigned int | dword_C10AB8 | 0x0040bc36 |
| 15 | PalScript | 0x154 | m_unk_0x154 | unsigned int | dword_C10ABC | 0x0040bc30 |
| 16 | PalScript | 0x158 | m_unk_0x158 | unsigned int | dword_C10AC0 | 0x0040bc3c |
| 17 | PalScript | 0x164 | m_unk_0x164 | unsigned int | dword_C10ACC | 0x0040bc46 |
| 18 | PalScript | 0x168 | m_unk_0x168 | unsigned int | dword_C10AD0 | 0x0040bc56 |
| 19 | PalScript | 0x180 | m_unk_0x180 | unsigned int | dword_C10AE8 | 0x0040bc88 |
| 20 | PalScript | 0x184 | m_unk_0x184 | unsigned int | dword_C10AEC | 0x0040bc7e |
| 21 | PalScript | 0x188 | m_unk_0x188 | unsigned int | dword_C10AF0 | 0x0040bc8e |
| 22 | RoleSystem | 0x21f0 | m_fScriptTimeAccum | float | g_fScriptTimeAccum（0x196c union 变体 +0x884） | 0x0040e772 |
| 23 | tag17A7BData | 0x20 | m_unk_0x20 | int | g_EffTableEnd | 0x004ce021 |
| 24 | tagC10Data | 0x8 | m_unk_0x8 | int | g_nPtrArray_C04300 | 0x00408c78 |
| 25 | tagCombatTaskData | 0x8 | m_fCombatHalfParam | int | g_fCombatHalfParam | 0x00505aac |
| 26 | tagRoleSystemData | 0x12c | m_unk_0x12C | int | g_nRoleSystem_58B38C | 0x004128dd |
| 27 | tagStageRoleData | 0x7c | m_fCombatTimer | int | g_fCombatTimer | 0x0050d680 |

说明：27 条均落在 owner 两个相邻成员之间或最后一个成员之后，`check` 的 MemberExtent 越界=0，无 overlap。

## 2. 为什么停在 27（≤80 不可达）

- #464 表 114 行：补成员 88、并进已有 22、不可建模 4。
- 88 个“补成员”中，按真实成员 span 判定只有 **29** 个落在顶层空位；2 个（PalScript+0x4、ARC_PlayerAtt+0x300）落在基类子对象区，补顶层成员会触发 `CANON:C10` 布局冲突，已剔除。
- 其余 5 个（Logger 0x80/0xadc、UIGameFrm 0x148/0x2e0、tagEffMgrData 0x48）落在既有 POD 数组成员内部，只能把该成员改成 inline union；实测生成头把 `m_callbacks[i]`/`_tail_000` 变成 union 类型，**55 个单元编译失败、ok 174/229**，已回退。
- 并进已有 22 条的目标偏移在 `Actor`、`PtrArray`、`SceneMapPlayer` 等非 POD 成员内部，不能再用 union 包装；不可建模 4 条无地址，无法建视图。
- 因此本版 27 条是“不改既有成员、可编译”的可行域上限；`OVERLAP-VIEW` 114→87。lead 已按 rev4 口径改判：**落地 ≥27 + 未落地 8 条逐条原因**，OVERLAP 保持 ≤80 的检查，未达到给差额原因。

### 2.1 未落地 8 条（下一批输入）

| 类 | 偏移 | 原全局 | 回退原因 | 下次要落地还缺什么 |
|---|---|---|---|---|
| PalScript | 0x4 | dword_C1096C | +0x4 落在 UIWnd 基类子对象区[0,68)，补顶层成员必报 `CANON:C10` | 基类子对象区内的视图建模能力（或基类成员表授权） |
| ARC_PlayerAtt | 0x300 | g_PlayerAttTemplate | 落在 ARC_RoleAtt 基类区[0,852)，同上 | 同上 |
| Logger | 0x80 | FileName | 包 `m_callbacks` 为 inline union 后，`m_callbacks[i]` 变成 union 类型，55 单元编译失败、ok 174 | 生成器支持“按元素偏移重解释数组”，或允许加独立 alias 成员 |
| Logger | 0xadc | g_nTargetSlot | 同上，与 0x80 同属 `m_callbacks` 数组 | 同上 |
| UIGameFrm | 0x148 | dword_DBA118 | 包 `m_CaptionBytes` 为 union 后数组索引/取址形失效 | 数组元素 union 投影支持 |
| UIGameFrm | 0x2e0 | dword_DBA2B0 | 包 `m_ListBoxDialogBytes` 为 union 后同上 | 同上 |
| tagEffMgrData | 0x48 | g_EffEditorState | 包 `_tail_000` 为 union 后全库 `_tail_000` 取址/取址形报 C2228 | “原始区 + 视图”双名生成支持 |

114 条逐条状态（27 landed / 8 not_landed / 79 not_in_batch）在 `data/status/overlap_view_landing.json`。

## 3. 读数

### check 尾部原文（两次时点）

第一次（34 条 union 实验后，已回退）：

```
0 new errors + 17 frozen(advisory), 109 warnings — PASS
```

交卷时点（27 条可编译版）：

```
0 new errors + 17 frozen(advisory), 109 warnings — PASS
```

C10 / N11s 归零原文：

```
$ grep -c 'CANON:C10' /tmp/check466d.log
0
$ grep -c 'DATA:N11s' /tmp/check466d.log
0
```

### OVERLAP-VIEW

- 开工：114（`docs/audit/2026-12-05-overlap-view-114-plan.md` #464 记录）。
- 落地后：`grep -c 'OVERLAP-VIEW'` = 87。

### apply / codegen / probe

- `python3 tools/run_apply_export_idalib.py`：RC=0（922 structs / 67 enums）。
- `python3 pipeline/cli.py codegen all --skip-probe`：生成 RC=0；链尾 `compile_regression` rc1 是旧基线闸，与本卡生成无关。
- `python3 pipeline/probe_compile.py all`：RC=0；census `2026-12-05T20:31:05`，229 total / **ok 193** / fail_own 36 / imported 0 / sum(errors) **167**。
- `binary_size`：27 条所在类全部 cur==HEAD（无 size 字段变更）。
- L1（`match`，同窗口）：`[L1 ratchet] previous 314 -> current 312`，4 个 LOST 全是 `RenderTarget::ResetBase/ResetHorizontal/ResetVertical/ResetVertical2` 的 partial 化，新增 L1 2；`s4_baseline` 已备份并还原，未持久化。
- **同窗口回退对照**：把本卡 7 个注解文件回退到 HEAD 后整链重跑，`match` 仍 `314 -> 312`，四函数仍 `first_diff=9`、`compiled_len=size`（32/29/29/25）、`n_diff=23/20/20/16`，与本卡落地态完全相同 ⇒ 证明这4条 LOST 与27条成员无关，来自同一轮 export 刷新；lead 已书面允许按“相对不降 + 退化另立卡”交 rev6。

## 4. 复跑

```bash
python3 -c "import json;print(json.load(open('/tmp/overlap464d.json')) and 'ok')"
grep -c 'OVERLAP-VIEW' <(python3 pipeline/cli.py check 2>&1)
python3 pipeline/cli.py check | tail -3
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
```

## 5. 边界

- 本卡只改 `known_members`，不改 `binary_size`、不改 `globals.json`、不改 pipeline/tests。
- `m_unk_0x...` 是未知占位，不是语义名；后续拿到调用点语义再正名。
- `CANON:C10` 当前 0；lead 追加的 10 条在本树未复现，已贴 check 原文。

- 追加：`ScriptSystemData 0x908 g_vRotateAxis` 补成员后触发 `UIBigMap.cpp:898 C2065 g_vRotateAxis undeclared`（全局别名不再发射）；已删除该成员，改用 `RoleSystem m_unk_0x196c` 的 `m_fScriptTimeAccum` union 变体，27 条总数不变。
### 5.1 本轮未 rebaseline

`data/status/s4_baseline.json` 保持 `L1=314`，本轮 `match` 的 312 读数未持久化，未执行 rebaseline。

### 5.2 L1 312 归因

回退态（7 个注解文件全部回到 HEAD）与 27 条落地态的 L1 **同为 312**；4 个 LOST 全是 `RenderTarget::Reset*`，与本卡 7 个文件无关，归 export/`#450` 规则线。回退态 `[L1 ratchet]` 原文：

```
[L1 ratchet] previous 314 -> current 312
[L1 ratchet] 丢失函数 4 个(身份差分):
[L1 ratchet]   LOST RenderTarget::ResetBase(void) @4975872 size=25
[L1 ratchet]   LOST RenderTarget::ResetHorizontal(void) @4974800 size=32
[L1 ratchet]   LOST RenderTarget::ResetVertical(void) @4975200 size=29
[L1 ratchet]   LOST RenderTarget::ResetVertical2(void) @4975536 size=29
[L1 ratchet] 新增 L1 2 个
```

