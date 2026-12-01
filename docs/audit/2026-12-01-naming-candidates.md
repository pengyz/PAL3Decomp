# 全库命名候选清单（617 员，零落地）

生成：2026-11-30T00:51:31+08:00　输入：`data/status/naming_context_census_20261201.json`（#135 产物）+ `data/status/placeholder_evidence_census_20261130.json`　产物：`data/status/naming_candidates_20261201.json`

## §0 结论

- 617 个占位成员全部有行；**候选上限 336**（=188 桶 187 + 46 桶 46 + 103 桶 103），**期望值折算 51.0**。
- 上限与期望分两列：上限=「按证据规则够格进复核队列」，期望=「按分档命中率先验折扣后预计能定名的条数」。
- Top20 按期望值排序（同分再按证据方向是否具体、访问函数数），每条附一条 A 级复核指向（具体 VA+指令或 decomp 实参行）。
- `candidate_name` 一律 `null`：本卡只排优先级和给方向，不生成伪语义名；定名仍需 A 级复核后人工确认。

## §1 口径

### 1.1 三个上限桶（可与 #134 对账）

| 桶 | 定义 | 本卡实跑 |
|---|---|---:|
| b188 | `access_sites>0` 且 `function_count>=2` 且分档∈T1/T2/T3（#134 §6 规则） | **187** |
| b46 | `offset_attribution==own_class_function_hit` 且 `reason_category==decomp_zero_but_disasm_offset_present`（125 子集内自身类命中） | **46** |
| b103 | `reason_category==no_class_decomp_corpus`（整类无 decomp 语料） | **103** |

三桶互斥；上限=三者之和。`b103` 进上限是因为「补语料后可能定名」，不是现在已有证据。

### 1.2 期望值折算口径（先验折扣，非实测）

`expected_value` 是单员 0–1 的期望，合计为全库期望条数：

- b188：`tier_base × width_factor`，tier_base：T1 `.60` / T2 `.45` / T3 `.28`；若证据方向只是泛化被调（`void`/`LOBYTE`/`memset` 等）再 ×`.80`。
- b46：`.35 × width_factor`。
- width_factor：`width_match=True` `1.0` / `None .85` / `False .40`（False=PDB 同名同偏移但宽度不符）。
- 其余（T5 且非 b46、无访问、纯无语料无自身命中）为 `0`。

这是**工程先验**，不是抽样实测；本卡不做「定名正确率」采样（那需要逐条 A 级复核，属试点卡）。T2 折扣高于 T3、有宽度证据高于无证据、泛化方向再降，是三条可解释的单调假设。折算合计：T2 35.9 + T3 4.3 + T5 10.8（T5 的 10.8 全部来自 b46 自身类命中）= **51.0**。

### 1.3 Top20 排序键

`expected_value` 降序 → `direction_specific`（被调不是 memset/void 等泛化函数）降序 → `function_count` 降序 → `cls/offset` 升序。同分时优先「方向更具体、访问函数更多」的，便于复核者先做有语义线索的那批。

## §2 产物与复现

`data/status/naming_candidates_20261201.json`：`meta`（口径）、`summary`（三桶/期望/Top20 排序键）、`classes`（逐类三桶计数）、`members`（617 行：cls/offset/name/tier/access_sites/function_count/candidate_name(null)/candidate_direction/evidence_level/width_match/reason_category/bucket_*/candidate_upper/expected_value/sites/lines）、`top20`（rank/cls/offset/name/tier/function_count/candidate_direction/expected_value/a_level_check）。

复现三桶与期望（逐类可加总）：

```bash
python3 - <<'PYX'
import json
d=json.load(open('data/status/naming_candidates_20261201.json'))
print(len(d['members']), d['summary']['upper'], d['summary']['expected_total'])
print(sum(v['b188'] for v in d['classes'].values()), sum(v['b46'] for v in d['classes'].values()), sum(v['b103'] for v in d['classes'].values()))
PYX
```

## §3 与 #134 对账

### 3.1 逐类计数

| 类 | 成员 | b188 | b46 | b103 | 上限 |
|---|---:|---:|---:|---:|---:|
| `ARC_RoleAtt` | 16 | 0 | 0 | 16 | 16 |
| `CCBRoleState` | 11 | 7 | 0 | 0 | 7 |
| `CCBStage` | 4 | 1 | 0 | 0 | 1 |
| `CCBUICtrl` | 2 | 2 | 0 | 0 | 2 |
| `CCBUIPanel` | 4 | 3 | 0 | 0 | 3 |
| `CEffGroupNode` | 6 | 1 | 0 | 0 | 1 |
| `CLoad3DS` | 3 | 0 | 0 | 3 | 3 |
| `CUtil` | 3 | 0 | 1 | 0 | 1 |
| `Camera` | 3 | 0 | 1 | 0 | 1 |
| `EquipUI` | 19 | 3 | 8 | 0 | 11 |
| `LineupUI` | 33 | 19 | 0 | 0 | 19 |
| `Logger` | 1 | 0 | 1 | 0 | 1 |
| `MainPropUI` | 21 | 11 | 1 | 0 | 12 |
| `NPC` | 3 | 1 | 1 | 0 | 2 |
| `PAL3` | 27 | 1 | 2 | 0 | 3 |
| `PalScriptIdleObj` | 1 | 1 | 0 | 0 | 1 |
| `PalScriptMgr` | 18 | 0 | 8 | 0 | 8 |
| `PalScriptSlotStateOverlay` | 4 | 0 | 0 | 4 | 4 |
| `PlayerAtts` | 3 | 0 | 0 | 3 | 3 |
| `PropUI` | 21 | 0 | 12 | 0 | 12 |
| `RenderTarget` | 5 | 5 | 0 | 0 | 5 |
| `RoleStatePanel` | 39 | 18 | 1 | 0 | 19 |
| `RoleSystem` | 13 | 2 | 2 | 0 | 4 |
| `SaleUI` | 54 | 38 | 0 | 0 | 38 |
| `Scene` | 5 | 3 | 0 | 0 | 3 |
| `SceneMgrCamBlock` | 1 | 0 | 0 | 1 | 1 |
| `ScriptSystem` | 17 | 0 | 3 | 0 | 3 |
| `ScriptSystemData` | 15 | 0 | 0 | 15 | 15 |
| `ScriptVM` | 8 | 3 | 2 | 0 | 5 |
| `SkillUI` | 12 | 3 | 0 | 0 | 3 |
| `StateUI` | 20 | 13 | 0 | 0 | 13 |
| `SwordUI` | 7 | 1 | 0 | 0 | 1 |
| `TaskMgr_SceneObjParam_SceneObj` | 1 | 0 | 0 | 1 | 1 |
| `UI3DModelNode` | 8 | 8 | 0 | 0 | 8 |
| `UICoverFrm` | 6 | 6 | 0 | 0 | 6 |
| `UIRoleDialog` | 10 | 7 | 0 | 0 | 7 |
| `UIScenePanel` | 56 | 6 | 2 | 0 | 8 |
| `UITitle` | 7 | 4 | 0 | 0 | 4 |
| `UITitle_ArcSave` | 12 | 4 | 1 | 0 | 5 |
| `UITitle_JDHY` | 21 | 13 | 0 | 0 | 13 |
| `UITitle_YXXX` | 3 | 3 | 0 | 0 | 3 |
| `tagCombatTaskData` | 26 | 0 | 0 | 26 | 26 |
| `tagCombatTimerState` | 7 | 0 | 0 | 7 | 7 |
| `tagFormationSceneState` | 4 | 0 | 0 | 4 | 4 |
| `tagRoleActionState` | 14 | 0 | 0 | 14 | 14 |
| `tagRoleSystemData` | 7 | 0 | 0 | 7 | 7 |
| `tagStageRoleData` | 2 | 0 | 0 | 2 | 2 |
| **合计** | **617** | **187** | **46** | **103** | **336** |

### 3.2 188 桶差 1 的来源

本卡 b188=**187**，#134 卡面写 188。差 1 已在 #135 定位并由对影复核确认：**#134 卡面的 63/99/188 与其自身 §6 脚本/产物不一致（1 员卡面计数偏差）**；本卡按同一 §6 规则实跑两次均得 T3=62/T5=100/≥2=187。46 与 103 与 #134 完全一致。

## §4 Top20 试点提案

| # | 成员 | 分档 | 访问函数数 | 期望值 | 证据方向 | A 级复核要看什么 |
|---:|---|---|---:|---:|---|---|
| 1 | `UITitle_JDHY::m_unk_0x46408` | T2 | 8 | 0.383 | arg:UIRoleDialog::UIRoleDialog | 看 VA0x4b04b7 `4b04b7:	8d 8e 08 64 04 00    	lea    ecx,[esi+0x46408]`：确认 [reg+0x46408] 基址是该成员 |
| 2 | `CCBUIPanel::m_unk_0x168` | T2 | 7 | 0.383 | arg:ResetContainerState | 看 VA0x43b407 `43b407:	c7 86 68 01 00 00 01 	mov    DWORD PTR [esi+0x168],0x1`：确认 [reg+0x168] 基址是该成员 |
| 3 | `UITitle_JDHY::m_unk_0x45EB0` | T2 | 7 | 0.383 | arg:UIRoleDialog::UIRoleDialog | 看 VA0x4b047b `4b047b:	8d 8e b0 5e 04 00    	lea    ecx,[esi+0x45eb0]`：确认 [reg+0x45eb0] 基址是该成员 |
| 4 | `UITitle_JDHY::m_unk_0x46960` | T2 | 7 | 0.383 | arg:UIRoleDialog::UIRoleDialog | 看 VA0x4b04c7 `4b04c7:	8d 8e 60 69 04 00    	lea    ecx,[esi+0x46960]`：确认 [reg+0x46960] 基址是该成员 |
| 5 | `UI3DModelNode::m_nTodo_064` | T2 | 5 | 0.383 | arg:gbDynVertBuf::RenderGeomQuad | 看 VA0x402042 `402042:	89 42 64             	mov    DWORD PTR [edx+0x64],eax`：确认 [reg+0x64] 基址是该成员 |
| 6 | `RenderTarget::m_nTodo_0BC` | T2 | 4 | 0.383 | arg:UIFrameContainer | 看 VA0x4204f5 `4204f5:	8b af bc 00 00 00    	mov    ebp,DWORD PTR [edi+0xbc]`：确认 [reg+0xbc] 基址是该成员 |
| 7 | `UI3DModelNode::m_nTodo_0EC` | T2 | 4 | 0.383 | arg:gbRefObject::Release | 看 VA0x417aee `417aee:	8b 83 ec 00 00 00    	mov    eax,DWORD PTR [ebx+0xec]`：确认 [reg+0xec] 基址是该成员 |
| 8 | `RoleStatePanel::m_unk_0x2a8` | T2 | 3 | 0.383 | arg:ResetContainerState | 看 VA0x411a10 `411a10:	8d 8e a8 02 00 00    	lea    ecx,[esi+0x2a8]`：确认 [reg+0x2a8] 基址是该成员 |
| 9 | `RoleStatePanel::m_unk_0x11c8` | T2 | 3 | 0.383 | arg:ResetContainerState | 看 VA0x412f61 `412f61:	c7 86 c8 11 00 00 02 	mov    DWORD PTR [esi+0x11c8],0x2`：确认 [reg+0x11c8] 基址是该成员 |
| 10 | `RoleStatePanel::m_unk_0x1260` | T2 | 3 | 0.383 | arg:ResetContainerState | 看 VA0x4a1fa0 `4a1fa0:	8d 8e 60 12 00 00    	lea    ecx,[esi+0x1260]`：确认 [reg+0x1260] 基址是该成员 |
| 11 | `UITitle_JDHY::m_unk_0x45D60` | T2 | 3 | 0.383 | arg:ResetContainerState | 看 VA0x4b045b `4b045b:	8d 8e 60 5d 04 00    	lea    ecx,[esi+0x45d60]`：确认 [reg+0x45d60] 基址是该成员 |
| 12 | `UITitle_JDHY::m_unk_0x45DF8` | T2 | 3 | 0.383 | arg:ResetContainerState | 看 VA0x4b046b `4b046b:	8d 8e f8 5d 04 00    	lea    ecx,[esi+0x45df8]`：确认 [reg+0x45df8] 基址是该成员 |
| 13 | `CCBRoleState::m_unk_0x4FB8` | T2 | 2 | 0.383 | arg:ResetContainerState | 看 VA0x456b16 `456b16:	8d 8e b8 4f 00 00    	lea    ecx,[esi+0x4fb8]`：确认 [reg+0x4fb8] 基址是该成员 |
| 14 | `NPC::m_nTodo_024` | T2 | 2 | 0.383 | arg:fread | 看 asm/pal3/decomp/NPC_LoadFromStreamint_0040f9e0.json:81 `return fread(&this->m_nTodo_024, 4u, 1u, (FILE *)Stream._ptr);`：核对实参位序/常量域 |
| 15 | `PAL3::m_nTodo_F9C` | T2 | 2 | 0.383 | arg:ScreenEffectRingNode::ResetFadeState | 看 VA0x47c299 `47c299:	8b 91 9c 0f 00 00    	mov    edx,DWORD PTR [ecx+0xf9c]`：确认 [reg+0xf9c] 基址是该成员 |
| 16 | `RoleStatePanel::m_unk_0x178` | T2 | 2 | 0.383 | arg:ResetContainerState | 看 VA0x423790 `423790:	89 9f 78 01 00 00    	mov    DWORD PTR [edi+0x178],ebx`：确认 [reg+0x178] 基址是该成员 |
| 17 | `RoleStatePanel::m_unk_0x210` | T2 | 2 | 0.383 | arg:ResetContainerState | 看 VA0x41bf47 `41bf47:	89 be 10 02 00 00    	mov    DWORD PTR [esi+0x210],edi`：确认 [reg+0x210] 基址是该成员 |
| 18 | `RoleStatePanel::m_unk_0x340` | T2 | 2 | 0.383 | arg:ResetContainerState | 看 VA0x4237a8 `4237a8:	89 9e 40 03 00 00    	mov    DWORD PTR [esi+0x340],ebx`：确认 [reg+0x340] 基址是该成员 |
| 19 | `RoleStatePanel::m_unk_0x3d8` | T2 | 2 | 0.383 | arg:ResetContainerState | 看 VA0x447bd7 `447bd7:	88 9e d8 03 00 00    	mov    BYTE PTR [esi+0x3d8],bl`：确认 [reg+0x3d8] 基址是该成员 |
| 20 | `RoleStatePanel::m_unk_0x470` | T2 | 2 | 0.383 | arg:ResetContainerState | 看 VA0x4a1ee0 `4a1ee0:	8d 8e 70 04 00 00    	lea    ecx,[esi+0x470]`：确认 [reg+0x470] 基址是该成员 |

> 说明：Top20 全是 b188 的 T2 行（期望值最高）；b46 的期望 0.35×width_factor 低于 T2 的 0.383，故未进前 20，但仍在候选队列里。A 级复核指向里的 `[reg+off]` 若基址是 `edx/ebx` 等非 `esi` 寄存器，仍需先确认该寄存器确为该类实例（这是复核第一步）。

## §5 零落地

- 未改 `data/annotations/`、未跑 apply/export/codegen/probe/match。
- 本卡只新增 `data/status/naming_candidates_20261201.json` 与本 doc；`git status --porcelain data/annotations/structs` 仅 `M UIButton.json`（#123 遗留，非本卡）。

## §6 边界与未覆盖

1. 期望值是先验折扣，不是实测命中率；要校准需在试点卡里逐条 A 级复核后回填真实命中率。
2. `b103`（103 员、13 类无 decomp 语料）只是「补语料后的潜在上限」，本卡给 0 期望；补语料需另开卡。
3. Top20 的 A 级指向只到「指令/实参行」级，未替复核者判定寄存器基址与字段宽度；不能把本清单当已定名。
4. `candidate_direction` 来自 decomp 文本启发式，含 `LOBYTE/void` 等泛化标签；这类行已按 `.80` 折扣，但仍可能误导，复核时以机器码为准。
