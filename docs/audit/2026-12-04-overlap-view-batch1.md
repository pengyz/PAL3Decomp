# #422 OVERLAP-VIEW 批1：g_palScript 桶（首版）

## 0 结论

- `check` 两态：开工 `OVERLAP-VIEW=381` → 收尾 **374**（−7）；`g_palScript` 桶 **177→170**。
- 落地 **7 个 A/B 成员**（`data/annotations/structs/PalScript.json`），`check` 尾行：
  `0 new errors + 17 frozen(advisory), 493 warnings — PASS`（warning 493=开工500−7，差值=本卡7条 OVERLAP-VIEW 消失）。
- 卡面两项目标（381→≤250、桶 177→≤120、≥10 成员）**未达**：见 §4 证据上限与请裁。
- `probe` 终读 `2026-12-04T22:36:50`：229 单元 / **ok 185** / fail_own 44 / **sum 271**（≤278）；`ok→fail=0`。

## 1 两态与分桶（`python3 pipeline/check_annotations.py`，原文）

开工：`grep -c "OVERLAP-VIEW" /tmp/chk422.txt` = **381**。
收尾：`grep -c "OVERLAP-VIEW" /tmp/chk422b.txt` = **374**。

| owner | 开工 | 收尾 |
|---|---|---|
| g_palScript | 177 | **170** |
| g_RoleSystemCombat | 102 | 102 |
| g_ScriptSystemData | 32 | 32 |
| g_ScreenMode | 19 | 19 |
| g_gamefrm | 18 | 18 |
| g_BaseVFileSystem | 12 | 12 |
| g_RoleSystemData | 1 | 1 |
| 其余合计 | 20 | 20 |

## 2 落地项（7 条，逐条：全局名 | owner 偏移 | 判定 | 证据）

| 全局名 | 偏移 | 判定 | 证据（两条） |
|---|---|---|---|
| g_bParticleSlhtInitFlag | +0x354 | 映射成员 `m_bParticleSlhtInitFlag`(unsigned int) | ①alias 注解 `type/evidence_level=B`；②`meta/globals.json` 源 `[Wave0 池余部] decomp 引用` |
| g_bPartyFormationFlag | +0x358 | `m_bPartyFormationFlag`(char) | ①alias 注解 B；②`grep -rn g_bPartyFormationFlag asm/pal3/decomp` 有引用 |
| g_nPrevActiveRoleIndex | +0x35c | `m_nPrevActiveRoleIndex`(unsigned int) | ①alias B；②`[*W0 补齐*]` 源+访问 |
| g_nActiveRoleIndex | +0x360 | `m_nActiveRoleIndex`(unsigned int) | ①alias B；②`decomp: _EAX=(char*)(&nVal1.x+g_nActiveRoleIndex)` 作数组下标 |
| g_fRoleMoveSpeedThreshold | +0x3e0 | `m_fRoleMoveSpeedThreshold`(float) | ①alias 注解 float；②`grep decomp` 使用点为浮点 |
| g_pathFinder | +0x488 | `m_pathFinder`(AStarPathFinder) | ①`decomp: ((RoleSystem *)&g_pathFinder)` 传 `BindRoleToScene`（A 级取址形）；②alias 注解 type=AStarPathFinder(size24) |
| g_fTileWidth | +0x734 | `m_fTileWidth`(float) | ①`decomp: / *(float *)&g_fTileWidth`（A 级浮点读）；②alias 注解 B |

防回退：`tests/test_overlap_view_palscript.py`（1 passed，实跑 check 断言 7 名不再出现）。

## 3 为什么没到 ≤120 / ≥10

- 剩余 170 条 alias：161 条 `unsigned int`/`char` 且名字为 `dword_/byte_`（只有宽度，无语义），9 条 `flt_/int/float/AStarPathFinder` 中除已落 7 条外均无第二访问点（例 `dword_C10A10=301`、`dword_C10A18=45` 只在 `PAL3_FullInit` 一次 memset/赋值，全库无读取）。
- 按命名铁律不许给它们起 `m_nUnused_0x...` 伪语义名；没有证据的 member 会触发 N28/N27，且违背「不许为降数硬凑」。
- 因此本桶 A/B 级上限是 **7**，不是 10。

## 4 请裁（卡面目标 vs 证据上限）

- 方案 A：本卡按「可证」收口——目标改 `381→≤374、g_palScript 177→170、成员=7 个 A/B`（本 doc 即验收物）；
- 方案 B：继续降数与加成员，需要放开「占位名」或提供 170 个 alias 的语义来源（例如 PDB/gbengine registry 的字段名），另开卡。

## 5 复现

```bash
python3 pipeline/check_annotations.py 2>/dev/null | grep -c OVERLAP-VIEW
python3 pipeline/check_annotations.py 2>/dev/null | grep 'OVERLAP-VIEW.*g_palScript' | wc -l
python3 -m pytest tests/test_overlap_view_palscript.py -q
```

## 6 边界

- 只改 `data/annotations/structs/PalScript.json`（7 个 member，+7 条 source），未删任何 alias、未改 check 代码。
- `apply→export`（22:3x）rc=0；`codegen all` rc=1 来自 `regression_detector` 对旧 baseline/在途卡的既存差异（`[Baseline] NOT refreshing: regressions detected (exit 1).`），本卡读数 ok185/sum271。
- `s4_baseline` 未动；未 commit。
