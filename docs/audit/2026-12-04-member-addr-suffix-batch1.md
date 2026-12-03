# 成员地址后缀名正名 第 1 批（20 条）

## 0. 范围与筛选
- 卡 #395：从结构体 `known_members` 的地址后缀名中，按 `asm/pal3/decomp/*.json` 的 `decompiled_c` 引用次数取前 20 条（实际候选池 305 条 `m_unk_0x*`）。
- 参考热度前 10（次数）：SaleUI `0xf574` 845、`0x19c86` 208、`0x10568` 200、`0x16d00` 152、CCBRoleState `0x48` 135、StateUI `0x48` 132、LineupUI `0x25ae4` 130、LineupUI/StateUI `0x11c0` 121、SaleUI/LineupUI `0x178`/`0x208` 113、LineupUI `0x1128` 113。
- `0xf574` 的访问经 `this[3]` 指针步进（`[esi+3*0xf574]`），当前注解没有直接 `[reg+0xf574]` 指令；未纳入本批，留后续按真实基址拆。

## 1. 20 条表

| # | 类 | 偏移 | 改前 | 改后 | 证据（VA + 指令原文） |
|---|---|---|---|---|---|
| 1 | SaleUI | 0x19c86 | m_unk_0x19c86 | m_combatInputConfig | 0x45ACE6 `8d 96 86 9c 01 00` lea edx,[esi+0x19c86]；ctor 0x45AC86 lstrcpyA 写入；[294] 标志、[298] 对象指针（+0x3284 状态字节） |
| 2 | SaleUI | 0x10568 | m_unk_0x10568 | m_aCombatSlotStates | 0x45AD61/0x4623DC `8d be 68 05 01 00` lea edi,[esi+0x10568]；48 字节步长，字段 0/1/2/5/6 标志 |
| 3 | SaleUI | 0x16d00 | m_unk_0x16d00 | m_inputSlotStates | 0x45AA3F `88 9e 00 6d 01 00` mov BYTE PTR [esi+0x16d00],bl；HandleInput 以 nInputID 索引 [24*n+36]/[4*n+36]，[32]/[156] 指针槽 |
| 4 | SaleUI | 0x178 | m_unk_0x178 | m_aRoleAttSlots | 0x45A868 `89 9e 78 01 00 00` mov [esi+0x178],ebx；HandleInput `4*nFlags+15504` 取 RoleAtt* 写入 g_RoleSlotBuf |
| 5 | SaleUI | 0x10474 | m_unk_0x10474 | m_aCombatSlotFlags | 0x45AD54/0x4623CF `8d be 74 04 01 00` lea edi,[esi+0x10474]；48 字节步长，字段 0/2/4/6 标志 |
| 6 | SaleUI | 0x1884c | m_unk_0x1884c | m_combatLayoutRects | 0x45AB44 `8d be 4c 88 01 00` lea edi,[esi+0x1884c]；InitCombatUI 写首 RECT=476/158/500/198，[32] 指针槽 |
| 7 | SaleUI | 0x17604 | m_unk_0x17604 | m_combatFrame | 0x45AAA2/0x45B0AC `8d 8e 04 76 01 00` lea ecx,[esi+0x17604]；ResetContainerState/UIFrameContainer dtor/UIScene::SetShow |
| 8 | LineupUI | 0x11c0 | m_unk_0x11c0 | m_aExitPageFrames | 0x47E704 `8d 8e c0 11 00 00` lea ecx,[esi+0x11c0]；UIFrameContainer[3] |
| 9 | LineupUI | 0x208 | m_unk_0x208 | m_characterListFrame | 0x47E614 `8d 8e 08 02 00 00` lea ecx,[esi+0x208]；UIFrameContainer，PopulateList 行列布局 |
| 10 | LineupUI | 0x1128 | m_unk_0x1128 | m_exitButton | 0x47E6F4 `8d 8e 28 11 00 00` lea ecx,[esi+0x1128]；UIPushButton::CreateFromTemplate 目标 |
| 11 | LineupUI | 0x25ae4 | m_unk_0x25ae4 | m_exitPageRect | 0x47E75E `8d 8e e4 5a 02 00` lea ecx,[esi+0x25ae4]；退出页布局 RECT |
| 12 | StateUI | 0x48 | m_unk_0x048 | m_aTabStates | 0x483670 `8d 7e 48` lea edi,[esi+0x48]；字节表，SelectSubTab 写 BYTE2/HIBYTE 索引 |
| 13 | StateUI | 0x27048 | m_unk_0x27048 | m_aRoleSceneFrames | 0x483175/0x483421 `8d 8e 48 70 02 00` lea ecx,[esi+0x27048]；UIFrameContainer[5] |
| 14 | StateUI | 0x29ce8 | m_unk_0x29ce8 | m_pMainEquipUI | 0x4831DC `89 9e e8 9c 02 00` mov [esi+0x29ce8],ebx；CreatePreviewScene 存 pOwner，OnMessage 调 MainEquipUI::HandleMessage |
| 15 | RoleStatePanel | 0x178 | m_unk_0x178 | m_roleListFrame | 0x4A1E65 `8d 8e 78 01 00 00` lea ecx,[esi+0x178]；UIFrameContainer |
| 16 | CCBRoleState | 0x48 | m_unk_0x48 | m_lineupPhaseFlags | 0x456B33 `89 7e 48` mov [esi+0x48],edi；0x4DC9BD `88 5e 48` mov byte；StartLineupPhase 按位清/置 |
| 17 | CCBRoleState | 0xa8 | m_unk_0xA8 | m_aSkillResultSlots | 0x5025E9 `8d b4 c8 b8 00 00 00` lea esi,[eax+ecx*8+0xb8]（this+0xa8 元素）；0x5025F0 `8a 84 c8 e1 00 00 00` mov al,[eax+ecx*8+0xe1]；FormatSkillResultText 以 0xa0/0xa4 计数索引 |
| 18 | CCBUI | 0xa40 | m_unk_0xa40 | m_nResultWindowCloseCounter | 0x518396 `89 96 40 0a 00 00` mov [esi+0xa40],edx；IsResultWindowClosed `++/--`、`>=19` |
| 19 | CCBUI | 0xa44 | m_unk_0xa44 | m_nActiveWindowIndex | 0x51839C `c7 86 44 0a 00 00 ff` mov [esi+0xa44],-1；ShowBattleFieldAttr/ShowControlWindow `18*index` 选窗 |
| 20 | ScreenEffectNode | 0x5c | m_unk_0x5c | m_fRotationAngle | 0x4B7EA2 `89 5e 5c` mov [esi+0x5c],ebx；0x4B7F64 `d8 41 5c` fadd [ecx+0x5c]；RenderTransformed `sin(angle*3)*8+25`、`*57.29578` |

## 2. binary_size 未变（grep 原文）
```
SaleUI 105912
LineupUI 162772
StateUI 171244
RoleStatePanel 176256
CCBRoleState 20568
CCBUI 2632
ScreenEffectNode 220
```
对应 JSON 行：`"binary_size": 105912/162772/171244/176256/20568/2632/220`，与开工前一致（仅 name/name_note 改动，diff 40 insertions/25 deletions）。

## 3. check
- 改名后、apply 前：20 条 `DATA:N13a ... 字段契约断`（语料旧名 vs 类链新名），预期时序。
- `python3 tools/run_apply_export_idalib.py`：RC=0，Exported 3589，910 structs/67 enums。
- 复核尾行：`0 new errors + 18 frozen(advisory), 494 warnings — PASS`。
- warning 数：494，与开工前上一轮（#393 记录 494）相同，增量 0；本卡只改 name/name_note，未触发新 warning 族。

## 4. 未触碰范围（git status 原文）
```
$ git status --porcelain | grep -E "globals.json|^.. pipeline/"
 M pipeline/gen/stages/collect.py
```
说明：`pipeline/gen/stages/collect.py` 的 M 是并发会话在 07:38 写入（mtime 07:38:43，本卡 claim 07:26 之后；本卡未编辑 pipeline/），`globals.json` 无 M。本卡实际写入仅上表 7 个 `data/annotations/structs/*.json` + 本 doc。

## 5. 复跑命令
```
python3 - <<'PY'
import json,glob,re
# 候选池与热度
...
PY
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py check 2>&1 | tail -3
git diff --stat -- data/annotations/structs/
```
（完整筛选脚本按 §0 口径可复现：结构性名字匹配 `m_unk_0x[0-9A-Fa-f]+$`，decomp 出现次数排序取前 20。）
