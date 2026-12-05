# 常数平移修复：按 #456 清单补缺失成员 —— 复核结论（0 落地）

- 卡：#458 `tsk_01M9227DJ0CXZY2SG501HD`
- 日期：2026-12-05
- 结论：**#456 的 10 条 B 档候选里，8 条已被注解数组/尾占位覆盖，2 条不能安全落**；本卡 0 落地，`binary_size`、树、L1 全部未变。lead 已裁 **A（本卡按复核 0 落地结，checklist1/2/3 作废）**，步长修正另开卡。

## 1 十列六项复核

判定方法：对每条候选，先用 `data/annotations/structs/<Cls>.json` 求「包含它的成员 + 索引 + 余量」，再用同函数的 decomp 体找对应访问表达式。**IDB UDT 不展开数组/尾占位，所以 #456 的「IDB 无该偏移成员」不能推出「注解缺成员」。**

| # | 类 | 偏移 | #456 建议 | 实际包含成员 | 索引/余量 | decomp 同函数访问证据 |
|---:|---|---:|---|---|---|---|
| 1 | CCBUIPanel | 0x12C0 | uint | `m_aSlots CCBPanelSlot[38]@0x200` | [9]+0x4 | `CCBUIPanel::InitPanel`: `m_aSlots[9].m_nDimH = 204`（三连写 204） |
| 2 | CCBUIPanel | 0x3614 | uint | 同上 | [28]+0x4 | 同函数：`m_aSlots[28].m_nDimH = 406` |
| 3 | CCBUIPanel | 0x39D0 | void* | 同上 | [30]+0x8 | 同函数：`m_aSlots[30].m_nEdgeB/m_nEdgeB2/m_nMarginX2` 连续写 |
| 4 | SkillUI | 0x1780 | void* | `m_aRemarkPanel UIFrameContainer[8]@0x1358` | [7]+0x0 | `SkillUI::InitSkillUI`: `v8 = (int)this->m_aRemarkPanel[7].UIWnd;` / `&this->m_aRemarkPanel[7]` |
| 5 | SkillUI | 0x1914 | uint | `m_timeBar unsigned char[244]@0x1840` | +0xD4 | 同函数：`*(_DWORD *)&this->m_timeBar[212] = 1;` |
| 6 | SkillUI | 0x1930 | uint | 同上 | +0xF0 | 同函数：`*(_DWORD *)&this->m_timeBar[240] = 300;` |
| 7 | UITitle_JDHY | 0x463ED | uchar | **未覆盖**（前成员 0x46408 之前、无数组） | — | 三个函数都 `mov al,[esi+463EDh]; test al,al; jnz 跳过输入`；decomp 体**未包含**该读（Hex-Rays 把 gate 折叠/省略） |
| 8 | JusticeBookUI | 0xB54 | void* | `m_Wuling UIStatic[5]@0xa2c` | [1]+0x90 | `this->m_Wuling[1].m_mouseoff` 的读写 |
| 9 | RenderTarget2 | 0x718 | void* | `_tail_000`（尾占位） | 尾+0x? | `RenderTarget2::Resolve`: `*(_DWORD *)&this->_tail_000[8]`、`_tail_000[16]` 等 |
| 10 | CCBRoleState | 0x29A | uchar | `m_Role tagRoleState[11]@0x228` | [0]+0x72 | `LoadPartyData`: `*(&this->m_Role[0].bEnemyFriend + 892 * result) = 1;` |

⇒ **8/10 是数组元素内部偏移**（#1–#6、#8、#10），#9 是尾占位；只有 #7 是真正空缺，但 decomp 体里没有该读，加成员不会改变生成代码。

## 2 为什么不能「补成员」了事

- 对这 8 条加标量成员会与现有数组成员**重叠**：`check_annotations` 的 `member_offset`/overlap 判定会直接报错（同一偏移已有数组覆盖）。
- `binary_size` 不能变（卡面硬约束）：把 `m_aSlots/m_timeBar/m_Wuling/m_Role` 的数组尺寸改成真实步长会推移其后所有成员，`binary_size` 必须同步 +N，违反约束。
- 加 #7 的 `unsigned char` 不违反布局，但 decomp 体缺该 gate 读 ⇒ 生成代码不会出现它，L1 不会变；这属于「decomp 体缺代码」问题（#453/#447 同类），不是注解缺成员。

## 3 常数平移的真正机理（供下一张卡）

> **对 #456 判据的更正**：`#456` 用「IDB 无该偏移成员 ⇒ 注解缺成员」分 B 档，这是错的——IDB UDT 不展开数组/尾占位，**正确判别是先看偏移是否落在某个数组的步长内**（再用同函数 decomp 访问验证）。本卡 §1 的 8 条都是这条判据的反例。

| 函数 | 常数差 | 可疑上游 | 证据 |
|---|---:|---|---|
| SkillUI::Update/InitSkillUI/OnMessage | +0x1C(28) | `m_timeBar unsigned char[244]@0x1840` 后就是 `m_rcCountdown@0x1934` | 算式：当前 `0x1840+244=0x1934`；若真实 272B，则 `0x1840+272=0x1950`，差 `0x1950-0x1934=0x1C`，与实测 +0x1C 完全一致，且 `SkillUI.binary_size` 应同步 +28 |
| CCBRoleState::LoadPartyData | +0x6C(108) | `m_Role tagRoleState[11]@0x228`（IDA size600） | 算式：若真实元素步长 892，`892×11=9,812`（0x2654） vs IDA `600×11=6,600`（0x19C8），数组尾差 **3,212B(0xC8C)**；但实测只 +0x6C，说明 892 更像是「跨 tagRoleState 的展平索引步长」，步长卡需先算清元素内布局再动 binary_size |
| CCBRoleState::UpdateRolePositions | −0xC | `m_Role` 步长/基类 | 同上，基址/元素步长两处不一致 |
| UITitle_JDHY::HandleNavigation | +0x8 | 0x463E5 附近成员 | 0x463ED 本身未覆盖，且与 0x46408 间仅 0x1B |
| JusticeBookUI::~JusticeBookUI | +0x30 | `m_Wuling UIStatic[5]` | 元素内部 0x90 访问，步长/成员尺寸错位 |
| RenderTarget2::Resolve | +0x8 | `_tail_000` 起点 | 尾占位起点若整体偏 8，则所有 tail 访问平移 |

这些都需要「改数组步长/成员尺寸 + 同步 binary_size」，与本卡「binary_size 不变」互斥。

## 4 读数（本卡零落地）

- `probe_census` `s2`：229 单元 / ok **193** / fail_own **36** / 错误 **167**（`generated_at 2026-12-05T10:52:05`）。
- `s4_baseline`：`match_L1 **314**`、semantic 24、matched 1950、symbols 2108（mtime 2026-12-05 09:26:41，#450 ratchet）。
- 本卡未改 `data/annotations/`、未跑 apply/export/codegen/match ⇒ 树与 L1 与基线一致。

## 5 复跑

```bash
python3 - <<'PY'
import json,os,re
# 与 §1 判定同逻辑：包含成员+索引/余量
PY
grep -o 'm_aSlots\[9\]\.m_nDimH = 204' asm/pal3/decomp/CCBUIPanel_InitPanel*.json
grep -o 'm_timeBar\[212\] = 1' asm/pal3/decomp/SkillUI_InitSkillUI*.json
grep -o 'm_Role\[0\]\.bEnemyFriend + 892' asm/pal3/decomp/CCBRoleState_LoadPartyData*.json
```

## 6 裁定（已选 A）

- lead thread seq4 裁 **A**：本卡按「复核 0 落地」结，`checklist1/2/3`（≥5 落地/asm-diff 前後/逐类 binary_size）**书面作废**；保留 10 条逐列复核表、§3 机理、`binary_size` 未变、`git status` structs 零改动。
- **步长修正另开卡**（因为要动 `binary_size`，与本卡硬约束互斥）。
- 落地无效样例（本卡第 2 条复核）：`UITitle_JDHY 0x463ED` 真空缺，但 `decomp` 体里没有该 gate 读（asm 三处 `test al,[esi+463EDh]`）⇒ **即使加成员也不改变生成代码**，L1 不会动。
