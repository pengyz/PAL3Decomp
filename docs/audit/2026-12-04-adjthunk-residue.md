# adjthunk 残名清零与 0x512d40 同址归属（#243）

> 生成时间 2026-12-01 · 本卡写域：CScreenModeNode / CEffShock / CEffgbParticle / CEffSParticle / C3DSpark / CCBSystem + 本 doc

## 1. 口径

- `grep -rn adjthunk data/annotations/` = **192 行**（含 source/name_note 叙述与 archive/plan 文本）。
- 口径差：**200**=#242 doc 当时的 `grep` 行数（含未清的 source/name_note 文字提及）；本卡开工时同口径已降到 **192**（#242 已清 8 条）。**74** 是其中 name/slot 真残名（methods28+slots46），本卡改 **7 个条目（8 处 name/slot 键，CEffShock method+slot 同址两份）** 后余 **67**（methods27+slots40）。

## 2. 本卡定名（①，7 个条目 / 8 处 name·slot 键）

| 类 | VA | 旧名 | 新名 | 证据 |
|---|---|---|---|---|
| CScreenModeNode | 0x00542102 | `SceneVisNode_adjthunk_2102` | `RenderShadowVolume_542102` | `542102: ff 25 88a25600 jmp ds:0x56a288`；槽值 0x17d03e→`?RenderShadowVolume@gbVisNode@@…` |
| CScreenModeNode | 0x005420fc | `ParticleVisNode_adjthunk_20FC` | `AttachSelf_5420FC` | `5420fc: jmp ds:0x56a284`；槽值→`?AttachSelf@gbVisNode@@…` |
| CScreenModeNode | 0x00542120 | `CScreenModeNode_adjthunk_2120` | `Attach_542120` | `542120: jmp ds:0x56a480`；槽值→`?Attach@gbVisNode@@…` |
| CScreenModeNode | 0x00542114 | `SceneVisNode_adjthunk_2114` | `Reset_542114` | `542114: jmp ds:0x56a3a8`；槽值→`?Reset@gbVisNode@@…` |
| CScreenModeNode | 0x0054210e | `SceneVisNode_adjthunk_210E` | `GetBoundSphere_54210E` | `54210e: jmp ds:0x56a3a4`；槽值→`?GetBoundSphere@gbVisNode@@…` |
| CEffShock | 0x004d4de0 | `sub_4D3DC0_adjthunk` | `UpdateTasks_4D3DC0` | `4d4de0: 83 e9 0c; e9 … jmp 0x4d3dc0`；目标 decomp `m_fDeltaTime = nVal - m_fCurTime` |
| CEffShock | slot 0x4d4de0 | `sub_4D3DC0_adjthunk` | `UpdateTasks_4D3DC0` | 同上（同址 slot 副本） |
- `UIProgressBar`/`~UIProgressBar` 等 dtor 伴生已在 #242 落；本卡不重复。
- **后缀含义**：`_542102` 等是 **thunk 站址**（跳板自身地址），不是被调原函数地址；原函数经 IAT 槽/目标 jmp 解析。

## 3. ②机制说明保留（叙述面，不入 name/slot）

- `CEffgbParticle.json:126/417`、`CEffSParticle.json:315`：thunk 说明文字，名已是 `UpdateFrame_4c8bf0`/`UpdateFrame_4d4fc0`，机制词仅留 source/name_note。
- `archive/*`、`decompile_plan/entity_decisions.json`：历史归档/计划，非现役注解面，保留原文不改。

## 4. 0x512d40 同址归属定谳

- `C3DSpark 0x004d6960`（`~C3DSpark`，complete_dtor）`product_of=0x00512d40`；`0x512d40` 体=`call 0x4d6960; test BYTE[esp+8],1; call 0x541d10; ret 4` ⇒ **真身=C3DSpark 的 ??_G**。
- `CCBSystem::ProcCoAttack` 为同址错名：本卡只在其 `name_note` 记录「待更正」，name 不动；「一址一归属」待归属更正卡落地后成立。

## 5. 全库台账（每条一结论）

| 类别 | file:line | 处置 | 依据/下一步 | 原文摘要 |
|---|---|---|---|---|
| ② | `data/annotations/structs/CEffSParticle.json:315` | ② | 机制叙述（本条目的 thunk 说明，已改名；机制词仅留 source/name_note） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004D4FC0）⇒ 目标名 Create 继承+_adjt` |
| ② | `data/annotations/structs/CEffgbParticle.json:126` | ② | 机制叙述（本条目的 thunk 说明，已改名；机制词仅留 source/name_note） | `"name_note": " \| C2661根因定谳20261121: 8B体=sub ecx,0Ch; jmp 0x4c6960(~CEffExplosive删除式)——删除式dtor的adjust` |
| ② | `data/annotations/structs/CEffgbParticle.json:417` | ② | 机制叙述（本条目的 thunk 说明，已改名；机制词仅留 source/name_note） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004C8BF0）⇒ 目标名 ProcCommonTask ` |
| ③ | `data/annotations/structs/UICaption.json:306` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"flags_evidence": "IDA名字形态=~UICaption_adjthunk(??1/??_G析构族); decomp文件=无独立decomp 2026-11-17 机械迁移(P0-1` |
| ③ | `data/annotations/structs/UICaption.json:307` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "~UICaption_adjthunk",` |
| ③ | `data/annotations/structs/UICaption.json:315` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x00450370）⇒ 目标名 ~UICaption 继承+_` |
| ③ | `data/annotations/structs/RenderTargetNode.json:108` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "SceneVisNode_adjthunk_210E",` |
| ③ | `data/annotations/structs/RenderTargetNode.json:111` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name_note": "槽链传播: 同址语义名(SceneVisNode_adjthunk_210E)沿override链正名",` |
| ③ | `data/annotations/structs/RenderTargetNode.json:168` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "SceneVisNode_adjthunk_2114"` |
| ③ | `data/annotations/structs/RenderTargetNode.json:172` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "SceneVisNode_adjthunk_210E"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:98` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk1",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:99` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:110` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk2",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:111` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:122` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk3",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:123` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:134` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk4",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:135` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:146` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk5",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:147` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:158` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk6",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:159` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:170` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk7",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:171` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:182` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk8",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:183` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:194` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk9",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:195` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:206` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk10",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:207` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:218` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk11",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:219` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:230` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk12",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:231` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:242` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk13",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:243` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:254` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk14",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:255` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:266` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk15",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:267` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only（消双注）",` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:312` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk9"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:316` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk8"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:320` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk7"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:324` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk6"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:328` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk5"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:332` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk4"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:336` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk3"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:340` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk2"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:344` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk1"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:352` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk13"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:356` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk12"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:360` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk11"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:364` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk10"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:376` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk15"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:384` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk14"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:403` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk13"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:407` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk12"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:411` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk11"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:415` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk10"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:427` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk15"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:435` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk14"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:458` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk15"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:466` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk14"` |
| ③ | `data/annotations/structs/WeatherEffectNode.json:485` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "WeatherEffectNode_adjthunk14"` |
| ③ | `data/annotations/structs/PalScriptWaitObj.json:72` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "UICaption_dtor_adjthunk",` |
| ③ | `data/annotations/structs/SceneVisNode.json:106` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "CScreenModeNode_adjthunk_2120"` |
| ③ | `data/annotations/structs/CEffMeteor.json:442` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "CreateTask_adjthunk",` |
| ③ | `data/annotations/structs/CEffMeteor.json:443` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004CBFC0）⇒ 目标名 CreateTask 继承+_` |
| ③ | `data/annotations/structs/CEffMeteor.json:560` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "CreateTask_adjthunk"` |
| ③ | `data/annotations/structs/UIListBox.json:890` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"flags_evidence": "IDA名字形态=_sdtor_28_adjthunk(??1/??_G析构族); decomp文件=无独立decomp 2026-11-17 机械迁移(P0-1-` |
| ③ | `data/annotations/structs/UIListBox.json:899` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004518E0）⇒ 目标名 _sdtor_28 继承+_a` |
| ③ | `data/annotations/structs/CEffQuad.json:505` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "sub_4D17D0_adjthunk"` |
| ③ | `data/annotations/structs/CEffGrid.json:408` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "slot_5_adjthunk",` |
| ③ | `data/annotations/structs/CEffGrid.json:409` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004C9ED0）⇒ 目标名 slot_5 继承+_adjt` |
| ③ | `data/annotations/structs/ScreenEffectRingNode.json:336` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "SceneVisNode_adjthunk_2102",` |
| ③ | `data/annotations/structs/ScreenEffectRingNode.json:354` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "SceneVisNode_adjthunk_2114",` |
| ③ | `data/annotations/structs/ScreenEffectRingNode.json:359` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "SceneVisNode_adjthunk_210E",` |
| ③ | `data/annotations/structs/ScreenEffectRingNode.json:393` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "binary: ctor 0x4BEE60 写 0x56F580（15 槽，含 6 个 adjthunk 0x5420DE/0x542102/0x54210E/0x542114/` |
| ③ | `data/annotations/structs/CEffect.json:218` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "CreateOnePartical_adjthunk",` |
| ③ | `data/annotations/structs/CEffect.json:219` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004C7150）⇒ 目标名 CreateOnePartic` |
| ③ | `data/annotations/structs/ParticleVisNode.json:71` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_2108",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:72` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:83` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_20F6",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:84` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:95` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_20F0",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:96` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:107` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "TextureLib_adjthunk_20E4",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:108` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:137` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "TextureLib_adjthunk_20EA",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:138` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:160` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"sig_note": "2026-11-18 mangle硬真值全量定谳(TextureLib_adjthunk_20EA): int(int,int,int,int); 原注解无"` |
| ③ | `data/annotations/structs/ParticleVisNode.json:163` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_20FC",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:166` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name_note": "槽链传播: 同址语义名(ParticleVisNode_adjthunk_20FC)沿override链正名",` |
| ③ | `data/annotations/structs/ParticleVisNode.json:188` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_2108"` |
| ③ | `data/annotations/structs/ParticleVisNode.json:192` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "SceneVisNode_adjthunk_2102"` |
| ③ | `data/annotations/structs/ParticleVisNode.json:196` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_20FC"` |
| ③ | `data/annotations/structs/ParticleVisNode.json:200` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_20F6"` |
| ③ | `data/annotations/structs/ParticleVisNode.json:204` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "ParticleVisNode_adjthunk_20F0"` |
| ③ | `data/annotations/structs/ParticleVisNode.json:208` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "TextureLib_adjthunk_20EA"` |
| ③ | `data/annotations/structs/ParticleVisNode.json:212` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "TextureLib_adjthunk_20E4"` |
| ③ | `data/annotations/structs/Role.json:549` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"name": "_ScriptObj_adjthunk1",` |
| ③ | `data/annotations/structs/Role.json:550` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[thunk 命名落地 2026-10-16·裁决 A] adjustor thunk（sub ecx,0x38 ; jmp 0x411bd0）⇒ 目标名 ~ScriptObj ` |
| ③ | `data/annotations/structs/Role.json:552` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"alt_source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）—— Role 继承槽引用 + declaration_only",` |
| ③ | `data/annotations/structs/ArraySlots.json:77` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x0044A7D0）⇒ 目标名 _sdtor_14 继承+_a` |
| ③ | `data/annotations/structs/ArraySlots.json:95` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"flags_evidence": "IDA名字形态=_sdtor_14_adjthunk(??1/??_G析构族); decomp文件=ArraySlots_sdtor_14_adjthunkint` |
| ③ | `data/annotations/structs/UITitle_YXXX.json:210` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x0047DD70）⇒ 目标名 _scalar_dtor 继承` |
| ③ | `data/annotations/structs/UITitle_YXXX.json:222` | ③ | 现役 name/slot；同类 thunk 未逐一改：IAT 跳板可用 `jmp ds:<0x56a..>`→槽值→名字表解析，this 调整用 `sub ecx,imm8; jmp`；建议 #245 按类批量（本卡已解 5 条 IAT 样本证明方法可行） | `"flags_evidence": "IDA名字形态=_scalar_dtor_adjthunk(??1/??_G析构族); decomp文件=无独立decomp 2026-11-17 机械迁移(P0` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:1674` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "Object_adjthunk_1be20",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:1681` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "Object_adjthunk_1be20",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:1692` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "Object_adjthunk_1be30",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:1699` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "Object_adjthunk_1be30",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:7291` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_scalar_dtor_adjthunk",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:7298` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_scalar_dtor_adjthunk",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18843` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_20FC",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18850` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_20FC",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18861` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2102",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18868` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2102",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18879` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_210E",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18886` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_210E",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18897` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2114",` |
| ② | `data/annotations/decompile_plan/entity_decisions.json:18904` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2114",` |
| ② | `data/annotations/archive/functions_class_entries_20261117.json:179` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CEffShock::sub_4D3DC0_adjthunk",` |
| ② | `data/annotations/archive/functions_class_entries_20261117.json:595` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CEffGrid::slot_5_adjthunk",` |
| ② | `data/annotations/archive/functions_class_entries_20261117.json:611` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CEffgbParticle::ProcCommonTask_adjthunk",` |
| ② | `data/annotations/archive/functions_class_entries_20261117.json:1147` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CEffMeteor::CreateTask_adjthunk",` |
| ② | `data/annotations/archive/functions_class_entries_20261117.json:1259` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CEffSParticle::Create_adjthunk",` |
| ② | `data/annotations/archive/pending_adjudication_20261117.json:684` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_ScriptObj_adjthunk1",` |
| ② | `data/annotations/archive/pending_adjudication_20261117.json:685` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"alt_name": "Object_adjthunk_1be20",` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:730` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"sub_4D17D0_adjthunk"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:975` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"SceneVisNode_adjthunk_2102"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:982` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"ParticleVisNode_adjthunk_20FC"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:989` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"CScreenModeNode_adjthunk_2120"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:1003` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"SceneVisNode_adjthunk_2114"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:1010` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"SceneVisNode_adjthunk_210E"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:1276` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"SceneVisNode_adjthunk_2102"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:1374` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"SceneVisNode_adjthunk_2114"` |
| ② | `data/annotations/archive/vtbl_slot_type_audit_20261121.json:1535` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"CScreenModeNode_adjthunk_2120"` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:2564` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_nearby_4cffb0_adjthunk",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:2565` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004CFFB0）⇒ 目标名 _nearby_4cffb0 ` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:2583` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "sub_4D17D0_adjthunk",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:2584` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"source": "[97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004D17D0）⇒ 目标名 sub_4D17D0 继承+_` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:2715` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"flags_evidence": "IDA名字形态=_sdtor_adj(??1/??_G析构族); decomp文件=CEffShock_sub_4D3DC0_adjthunkvoid_004d4` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3054` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "ParticleVisNode_adjthunk_20FC",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3056` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3073` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2102",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3075` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3101` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_210E",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3103` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3137` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2114",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3139` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3197` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CScreenModeNode_adjthunk_2120",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3199` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"source": "修复 2026-10-17: thunk 地址注册（5c 制式 _adjthunk）+ declaration_only",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3493` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "ParticleVisNode_adjthunk_20FC",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3496` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name_note": "槽链传播: 同址语义名(ParticleVisNode_adjthunk_20FC)沿override链正名",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3513` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_210E",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3516` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name_note": "槽链传播: 同址语义名(SceneVisNode_adjthunk_210E)沿override链正名",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3553` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2114",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3556` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name_note": "槽链传播: 同址语义名(SceneVisNode_adjthunk_2114)沿override链正名",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3572` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2102",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3575` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name_note": "槽链传播: 同址语义名(SceneVisNode_adjthunk_2102)沿override链正名",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3591` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CScreenModeNode_adjthunk_2120",` |
| ② | `data/annotations/archive/multi_claim_deletions_2026-11-17.json:3594` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name_note": "槽链传播: 同址语义名(CScreenModeNode_adjthunk_2120)沿override链正名",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:229` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CScreenModeNode_adjthunk_2120",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:230` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "CScreenModeNode_adjthunk_2120",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:243` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "ParticleVisNode_adjthunk_20FC",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:244` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "ParticleVisNode_adjthunk_20FC",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:257` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2102",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:258` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "SceneVisNode_adjthunk_2102",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:264` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2114",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:265` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "SceneVisNode_adjthunk_2114",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:271` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_210E",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:272` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "SceneVisNode_adjthunk_210E",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:873` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2114",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:880` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_210E",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:1699` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "CScreenModeNode_adjthunk_2120",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2630` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "ParticleVisNode_adjthunk_2108",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2631` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "ParticleVisNode_adjthunk_2108",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2637` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "TextureLib_adjthunk_20E4",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2638` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "TextureLib_adjthunk_20E4",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2644` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "TextureLib_adjthunk_20EA",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2645` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "TextureLib_adjthunk_20EA",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2651` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "SceneVisNode_adjthunk_2102",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2658` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "ParticleVisNode_adjthunk_20FC",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2770` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_ScriptObj_adjthunk1",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2771` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "_ScriptObj_adjthunk1",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2917` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_sdtor_14_adjthunk",` |
| ② | `data/annotations/archive/semantic_name_20261117.json:2918` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"semantic_name": "_sdtor_14_adjthunk",` |
| ② | `data/annotations/archive/batch6_dtor_rename_20261121.json:7` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"0x4cb340 ~CEffgbParticle 退赔(IDB真名=slot_5_adjthunk@CEffGrid——错位条目, CEffGrid槽5 thunk地址; 0x4c8930 Allo` |
| ② | `data/annotations/archive/batch6_dtor_rename_20261121.json:9` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"authority": "IDB真名终审(idalib get_name直读): 0x4c8950=_CEffgbParticle_1/0x4c9540=_CEffgbParticle_0/0x4c` |
| ② | `data/annotations/archive/n18_migration_20261119.json:73` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_sdtor_14_adjthunk",` |
| ② | `data/annotations/archive/n18_migration_20261119.json:2453` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_sdtor_28_adjthunk",` |
| ② | `data/annotations/archive/n18_migration_20261119.json:2893` | ② | 档案/计划文本（非现役 name/slot；保留历史记录，不入 IDB） | `"name": "_scalar_dtor_adjthunk",` |

## 6. 门禁

```
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```
- `grep -rn adjthunk data/annotations/ | wc -l` = 192（其中 name/slot 67 条，其余为叙述/归档，已逐条入上表）
- apply/export：`tools/run_apply_export_idalib.py` RC=0；`asm/pal3/ida_structs.json` 读回 `0x004d4de0=UpdateTasks_4D3DC0`、slot `RenderShadowVolume_542102`。
