# A 类洞批 8：20 处无成员区降为具名记录区

复跑命令（仓库根目录）：

```bash
python3 /tmp/top_a439.py                 # 按直接访问筛 A 类洞
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 tools/measure_gap_decls.py
python3 pipeline/cli.py check
python3 pipeline/probe_compile.py all
```

## 1. gap 指标

| 时点 | `_gap_` 字节/条 | `_tail_` 字节/条 |
|---|---|---|
| 开工 | 140600 / 1192 | 1039503 / 237 |
| 收工 | **96013 / 1180** | 1011665 / 231 |

开工原文（`python3 tools/measure_gap_decls.py`）：

```text
_gap_  : 140600 B / 1192 条
_tail_ : 1039503 B / 237 条
合计   : 1180103 B / 1429 条（416 个文件）
```

收工原文：

```text
_gap_  : 96013 B / 1180 条
_tail_ : 1011665 B / 231 条
合计   : 1107678 B / 1411 条（415 个文件）
```

`_gap_` 减少 **44587 B / 12 条**。`_tail_` 的变化来自并发生成树（无 `pal3/src` 写域），不记本卡。

## 2. 25 处候选（前 25 名 + 3 个替换）

命中数=类内 identity 函数中 `[ecx/esi/edi+off]` 落在该区间的次数；首站点为反汇编原文。

| # | 类 | 区间 | 字节 | 命中 | 首站点 | 判定 |
|---|---|---|---|---|---|---|
| 1 | MagicUI | 0x25d8-0xa544 | 32620 | 1 | `0x48C188 mov edx,[ecx+0x2908]` | 落地整段记录区 |
| 2 | DealData | 0xc73d0-0xcb73c | 17260 | 4 | `0x4577B3 lea ecx,[esi+0xc837c]` | 落地 3 段 |
| 3 | MainEquipUI | 0x31d24-0x33070 | 4940 | 9 | `0x493177 lea edx,[edi+0x31e78]` | 落地 |
| 4 | CCBRoleState | 0x1dfd-0x2870 | 2675 | 4 | `0x4F03DD mov al,[edi+0x2519]` | 落地 |
| 5 | CEffMgr | 0x0-0x91c | 2332 | 52 | `mov edx,[edi]`/`[esi+4]` | 不落：基类区，非本类洞 |
| 6 | ComposeUI | 0x77c-0xf38 | 1980 | 5 | `0x47CA03 lea ecx,[esi+0x998]` | 落地 |
| 7 | UIBigMap | 0x2080-0x2808 | 1928 | 11 | `0x49087B lea ecx,[esi+0x219c]` | 落地 |
| 8 | MainEquipUI | 0x2d854-0x2debc | 1640 | 2 | `0x49AFD5 mov edx,[esi+0x2db10]` | 落地 |
| 9 | ChoseCompose | 0x9a0-0xeba | 1306 | 9 | `0x454998 lea edx,[esi+0x9c0]` | 落地 |
| 10 | PAL3 | 0x1c8-0x6a0 | 1240 | 6 | `0x40935D mov [esi+0x1ca],ebx` | 落地 |
| 11 | UIRoleSelectDialog | 0x360-0x820 | 1216 | 39 | `0x52BDB5 lea ecx,[esi+0x3ec]` | 落地 |
| 12 | MagicUI | 0x34fdc-0x3549c | 1216 | 1 | `0x48A264 lea edi,[esi+0x350ec]` | 被 #1 大区覆盖，不重复落 |
| 13 | MagicUI | 0x345cc-0x34a8c | 1216 | 1 | `0x49440A mov [esi+0x3489c],eax` | 被 #1 覆盖，不重复落 |
| 14 | MagicUI | 0x33bbc-0x3407c | 1216 | 4 | `0x48AFF1 lea ecx,[esi+0x33c18]` | 被 #1 覆盖，不重复落 |
| 15 | PropUI | 0x64bc-0x6950 | 1172 | 25 | `0x45B4C8 mov edx,[esi+0x64c4]` | 落地 |
| 16 | UIRoleSelect | 0xa0-0x510 | 1136 | 6 | `0x4A17E5 mov eax,[esi+0x130]` | 落地 |
| 17 | UICoverFrm | 0x58-0x46c | 1044 | 11 | `0x52BB9F mov [esi+0x58],0x320` | 落地 |
| 18 | CameraCtrl | 0x4f4-0x7fc | 776 | 3 | `0x41E31C mov edx,[ecx+0x4f4]` | 落地 |
| 19 | CCBRoleState | 0x4ab4-0x4cd0 | 540 | 3 | `0x46D858 mov edx,[esi+0x4b08]` | 落地 |
| 20 | ScriptVM | 0x104-0x31c | 536 | 17 | `0x425A39 mov ecx,[esi+0x104]` | 不落：VM 指令流，语义未定 |
| 21 | UISceneFrm | 0xb30-0xcd8 | 424 | 10 | `0x5289B8 mov [esi+0xb4c],bl` | 落地（替换） |
| 22 | Scene | 0x784e4-0x78650 | 364 | 7 | `0x41F8A1 lea ecx,[esi+0x784e4]` | 不落：场景全局态，待语义 |
| 23 | PalScriptMgr | 0xe78-0xfc0 | 328 | 1 | `0x42EB14 lea edx,[ecx+0xfbc]` | 不落：单点、疑似越界 |
| 24 | MagicUI | 0x3b614-0x3b754 | 320 | 1 | `0x48A3D0 mov eax,[esi+0x3b6ec]` | 被 #1 覆盖 |
| 25 | CCBUIPanel | 0x58-0x168 | 272 | 6 | `0x44974F mov edx,[edi+0x58]` | 落地（替换） |
| 26 | CameraCtrl | 0x3a4-0x4a4 | 256 | 2 | `0x48DA30 mov [edi+0x48c],ebp` | 落地（替换） |
| 27 | PalScriptMgr | 0x2114-0x21f8 | 228 | 1 | `0x42F689 mov [esi+0x21f4],eax` | 不落：尾字段单点 |
| 28 | NPC | 0x3a0-0x478 | 216 | 4 | `0x517717 lea esi,[edi+0x45c]` | 不落：待语义 |

## 3. 落地 20 个成员

仅新增 `known_members`，未改任何旧成员/偏移/`binary_size`；类型均按原字节宽度保留，字段细分待证据（`evidence_level=B`）。

| 类 | 偏移 | 名称 | 类型 |
|---|---|---|---|
| MagicUI | 0x25d8 | m_aRoleSkillPanelState | char[32620] |
| DealData | 0xc73d0 | m_dealHeaderState | char[172] |
| DealData | 0xc747c | m_aDealEntryRecords | char[17][256] |
| DealData | 0xc857c | m_dealTailState | char[12736] |
| MainEquipUI | 0x31d24 | m_aEquipSlotViewRecords | char[4940] |
| MainEquipUI | 0x2d854 | m_aEquipStatRecords | char[1640] |
| CCBRoleState | 0x1dfd | m_aSkillEffectResultRecords | char[2675] |
| CCBRoleState | 0x4ab4 | m_aCombatResultRecords | char[540] |
| ComposeUI | 0x77c | m_aComposeResourceEntries | char[1980] |
| UIBigMap | 0x2080 | m_aMapNodeRecords | char[1928] |
| ChoseCompose | 0x9a0 | m_aComposeChoiceRecords | char[1306] |
| PAL3 | 0x1c8 | m_gameRuntimeState | char[1240] |
| UIRoleSelectDialog | 0x360 | m_aRoleSelectSlotRecords | char[1216] |
| PropUI | 0x64bc | m_aPropListRecords | char[1172] |
| UIRoleSelect | 0xa0 | m_aRoleSelectRecords | char[1136] |
| UICoverFrm | 0x58 | m_coverLayoutState | char[1044] |
| CameraCtrl | 0x4f4 | m_aCameraPathRecords | char[776] |
| CameraCtrl | 0x3a4 | m_cameraTransitionState | char[256] |
| CCBUIPanel | 0x58 | m_aPanelSlotRecords | char[272] |
| UISceneFrm | 0xb30 | m_sceneFrameState | char[424] |

`binary_size` 未变：MagicUI 267300、DealData833340、MainEquipUI209008、CCBRoleState20568、ComposeUI3896、UIBigMap10248、ChoseCompose3770、PAL34936、UIRoleSelectDialog2292、PropUI29056、UIRoleSelect1488、UICoverFrm12956、CameraCtrl4088、CCBUIPanel22112、UISceneFrm3288（逐文件与 HEAD 比对，输出“CHANGED”为空）。

## 4. 读数

- `check`：`0 new errors + 17 frozen (advisory), 233 warnings — PASS`（开工233，warnings 不升）。
- check 尾部三行原文：

```text
FROZEN: CANON:C9:UIEmote:0x0044e980:name UIEmote slot5 名字与基类不一致: 本=OnVisible(0044e980) 基=~UIWnd(00445b20) → 折叠载体名≠链律名, 语义名需定谳
FROZEN: CANON:C9:UIEmote:0x0044eb40:name UIEmote slot0 名字与基类不一致: 本=Reset(0044eb40) 基=ShowClipped(00445e70) → 折叠载体名≠链律名, 语义名需定谳
0 new errors + 17 frozen(advisory), 233 warnings — PASS
```

- `probe_compile.py all`：`2026-12-05T06:08:51` 229 单元 / ok189 / fail_own40 / imported-only0（与开工189/40/0 持平）。
- union 按值成员未新增，UnionTriviality PASS。

## 5. 边界

- 20 个成员是“具名原始记录区”，不是字段级语义拆解；每个的访问首站点已列入 §2，后续拆字段时以内部偏移再立卡。
- `_gap_` 仅统计生成头里的 `_gap_[N]`；无成员区不在该计数内，故本卡以生成后实际 `_gap_` 下降为准（−44587B）。
- `codegen all --skip-probe` 退出码 1 是 `compile_regression.py` 旧基线闸（已知），生成本身完成；check/probe 已单独复跑。
