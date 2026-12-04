# OVERLAP-VIEW 检查器读错键：data_members → known_members（#431）

## 0. 结论

`pipeline/check_annotations.py` 的 OVERLAP-VIEW 判据原先只读导出形状 `data_members`（IDB 投影），而注解契约的成员表是 `known_members`（dict，键为 `"0x354"` 字符串）。导出投影看不到 union/内联展开后的「可分解视图」，于是把已有成员建模的别名误报成「视图待分解」。

修法：新增 `_member_offset_map(sd)`，**优先 `known_members`、`data_members` 仅兜底**，offset 键做 int 归一（`"0x354"` / `852` / `"0x0_1"`，`_N`=同址第 N 视图）；`check()` 的 OVERLAP-VIEW 分支改用它。

## 1. 修前/修后实测（同一工作树、只跑 check）

| 指标 | 修前 `2026-12-04T23:0x` | 修后 `2026-12-05T01:2x` |
|---|---:|---:|
| OVERLAP-VIEW 总数 | **381** | **305** |
| `g_palScript` 桶 | **177** | **153** |
| warning 总数 | 501 | 426 |
| errors | `0 new + 17 frozen(advisory)` | `0 new + 17 frozen(advisory)` |

修后尾行原文：

```
0 new errors + 17 frozen(advisory), 426 warnings — PASS
```

warning 总数 501→426（−75）：正好等于 OVERLAP-VIEW 的 −76 加一条其它类别的 +1（`REF` 类随 #430 提交回落），逐条可由上表复核；errors 未变。

## 2. 「谎报→消警」实例（≥3，实测行）

owner 均为 `Array`（`data/annotations/structs/Array.json` 的 `known_members`：`0x4 m_nSize`、`0x8 m_pData`、`0xc m_nCapacity`）。

| # | global 别名 | owner | offset | 命中成员 | 修前（原文） | 修后 |
|---:|---|---|---|---|---|---|
| 1 | `g_pRoleTeam1_Capacity` | Array | +0xc | `m_nCapacity` | `WARN: OVERLAP-VIEW: g_pRoleTeam1_Capacity 落在 g_RoleTeamArray 范围内 +0xc，但 owner 该偏移无成员建模` | 消警 |
| 2 | `g_nSceneMode` | Array | +0x4 | `m_nSize` | 同上格式（`g_nSceneFlags +0x4`） | 消警 |
| 3 | `g_nSceneState_0` | Array | +0x4 | `m_nSize` | 同上格式（`g_SceneArray +0x4`） | 消警 |
| 4 | `g_nSceneType` | Array | +0x8 | `m_pData` | 同上格式（`g_SceneArray +0x8`） | 消警 |
| 5 | `g_nPAL3_C0437C` | Array | +0xc | `m_nCapacity` | 同上格式（`g_nSceneFlags +0xc`） | 消警 |

复核命令：`grep -c 'OVERLAP-VIEW' /tmp/chk431.txt`（305）；修前文件 `/tmp/chk427c.txt`（381）。

## 3. 单测

`tests/test_overlap_view_known_members.py` 4 passed：
- `known_members` 命中（含 `0x0_1` 同址视图归一）；
- `data_members` 兜底；
- `known_members` 优先于 `data_members`；
- 非法 offset 忽略、合法 `0x1c` 保留。

## 4. 边界

- 只改检查器 + 新增单测；**未改任何注解数据**（`git status data/annotations/` 为空）。
- `g_palScript` 桶 177→153 仍在（153 条是真·待分解，属 #427 结论：需给 PalScript 建 union 视图），检查器不能解决。
- 本卡未跑 codegen/match，树未被本卡修改。
