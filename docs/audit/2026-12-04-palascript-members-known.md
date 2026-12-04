# PalScript 7 成员落点纠正（known_members）——机制阻断报告

日期：2026-12-04
卡：#427 `tsk_01M90SK4S8D5MYT0615295`
结论（三行）：
1. 7 个 alias 的偏移（0x354/0x358/0x35C/0x360/0x3E0/0x488，以及已有的 0x734）全部落在 `PalScript` 既有 union 视图 `[396,1292)` 内；
2. 因此正解是**给这段 union 补一个具名视图**，而不是在 union 外另加平铺成员（平铺会新增 overlap error）；
3. 本卡 **0 落地**（6 条已回滚），`known_members` 仍 45、`binary_size` 2176、check PASS。

## 1. 现场

- `data/annotations/structs/PalScript.json`：`known_members` 45 个、`binary_size 2176`、**无 `data_members` 键**（惰性键已回滚）。
- `0x734` 已有成员 `m_fSceneTileSize`（float，`evidence_level unverified`）；本次仅在其 `source` 追加 alias `g_fTileWidth@0x00c1109c` 同址证据，未新增条目。

## 2. 7 条 alias → 偏移（`g_palScript` 基址 0x00c10968）

| offset | alias | VA | 类型 | 证据等级/来源 |
|---|---|---|---|---|
| 0x354 | g_bParticleSlhtInitFlag | 0x00c10cbc | unsigned int | B（globals.json；`PalScript_InitParticleSlhtPalScript 0x410840` 写、`Actor_LoadActorModel 0x538500` 读） |
| 0x358 | g_bPartyFormationFlag | 0x00c10cc0 | char | B（`CameraCtrl_UpdateInternal 0x41d9a0` 读、`SetupPartyFormationWide 0x40e3c0` 写） |
| 0x35c | g_nPrevActiveRoleIndex | 0x00c10cc4 | unsigned int | B（`Actor_DoSceneTransition 0x537a90` 写回切前索引、`CCBRoleState_CalcCombatDamage 0x4eef20` 读） |
| 0x360 | g_nActiveRoleIndex | 0x00c10cc8 | unsigned int | B（`AnimUpdate 0x4232d0`、`Array_HandleItemPage 0x49cf80` 读） |
| 0x3e0 | g_fRoleMoveSpeedThreshold | 0x00c10d48 | float | globals.json（`RoleSystem_PathFind 0x414a30`、`UpdateMoveTimer 0x414a10` fcomp） |
| 0x488 | g_pathFinder | 0x00c10df0 | AStarPathFinder(24B) | A（ctor thunk 0x4117A0→0x408390+写 vtable 0x56A6D0；`PathFollowUpdate 0x413cd0`、`UpdateRole 0x413010` 以实例基址调用） |
| 0x734 | g_fTileWidth | 0x00c1109c | float | B（已存在 `m_fSceneTileSize`，本次补 alias 证据） |

## 3. 阻断一：6 条偏移落在既有联合体内

`PalScript.json` 现有成员 `m_RoleSlotArray@0x18C`（396），type 为 inline union，`size 896`，extent = `[396, 1292)` = `[0x18C, 0x50C)`；6 条 alias 的偏移 852/856/860/864/992/1160 全部落在此区间内。

实测（写入 6 条顶层 `known_members` 后）：

```
ERROR: structs[PalScript]: member overlap:
  m_RoleSlotArray({...union...})@396 ends@1292 > next m_bParticleSlhtInitFlag@852
1 new errors + 17 frozen (advisory), 501 warnings — FAIL
```

回退后：

```
0 new errors + 17 frozen (advisory), 501 warnings — PASS
```

含义：这 6 个字段是联合体内部的**位面视图**，只能作为 `m_RoleSlotArray` 的 union/struct 变体（相对偏移 0x1C8/0x1CC/0x1D0/0x1D4/0x254/0x2FC），不能作为 owner 顶层兄弟成员。

## 4. 阻断二：OVERLAP-VIEW 消费点没接 `known_members`

`pipeline/check_annotations.py`：

- `:570` `all_structs = ann.get('structs', {})` —— 注解 structs 原样。
- `:610` `_members = {m.get('offset'): m for m in (all_structs.get(rtype, {}) or {}).get('data_members', []) or []}` —— **owner 成员表只读 `data_members`**。

注解契约键是 `known_members`（`load_annotations()` 不把 `known_members` 改名成 `data_members`，`:216-220` 原样入 `structs`）。#422 之前让 WARN 下降，是因为在注解里写了非契约键 `data_members`（`:610` 恰好读它）；改为 `known_members` 后该处取到空表，WARN 必为 381/桶 177。

**推论**：卡面「7 成员写 `known_members` 且 `OVERLAP-VIEW` 下降」在现有消费点下不可同时成立。

## 5. 为什么 A 不成立（会新增 overlap error）+ B 的产出

### 5.1 为什么 A（顶层 known_members 落成员）不成立

- 6 条偏移 852/856/860/864/992/1160 全在 union `[396,1292)` 内，顶层兄弟成员必然与 `m_RoleSlotArray` 重叠；实测 `1 new errors`（overlap），回退后 PASS。这不是「消费点没接线」能绕开的：先布局就非法。
- 即便改 check 读 `known_members`，也不应把位面视图写成顶层兄弟；正解仍是 union 内具名视图。


改 `pipeline/check_annotations.py` 的该处（+ 单测）：

1. `m_RoleSlotArray` 的 union 增加一个具名变体（建议 `named_script_state`），在变体内按相对偏移放 7 个字段：
   `0x1C8 m_bParticleSlhtInitFlag(byte/uint)`、`0x1CC m_bPartyFormationFlag(char)`、`0x1D0 m_nPrevActiveRoleIndex(uint)`、`0x1D4 m_nActiveRoleIndex(uint)`、`0x254 m_fRoleMoveSpeedThreshold(float)`、`0x2FC m_pathFinder(AStarPathFinder)`；`0x734` 已存在顶层 `m_fSceneTileSize`，无需入 union。
2. check 的 OVERLAP-VIEW 命中判定递归 union/struct 子成员（按相对 offset+父偏移），使「g_xxx ≡ owner.union_variant.field」可判定；owner 成员表键统一为 `known_members`（兼容旧 `data_members`）。
3. 下一卡开工所需证据（每个字段）：
   - 访问型：读/写指令原文（VA+指令），至少各 1 处（如 `0x410840` 写 flag、`0x413cd0` 以实例基址调用 pathFinder）；
   - 与现有 union 变体的兼容性：该相对 offset 在现有 `overlay` 变体里是否已有字段、类型/宽度是否冲突（冲突需写明裁决）；
   - 视图内成员的相对布局：成员 offset/width 与相邻成员间距（byte/uint/float/AStarPathFinder 24B 的自证）；
   - 每个 alias 的地址等式：`g_palScript(0x00c10968)+相对offset == alias VA`。

写域需扩到 `pipeline/check_annotations.py`、`tests/`；不动其它 structs。

### 5.2 B 的产出（本卡执行）

- 保留 `0x734` 的 alias 证据追加（已完成）；6 条以「union 内部视图，下一卡建模」记录；
- 本卡 0 落地；`check_annotations.py` 接线与 union 具名视图另开卡（§5.1 已给证据清单）。
- **归因更正**：#422 期间 OVERLAP-VIEW `381→374`（`g_palScript 177→170`）的实际来源待下一卡确认；本卡不认领该下降（本卡落 0、WARN 仍 381/177）。

## 6. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'EOF'
import json
d=json.load(open('data/annotations/structs/PalScript.json'))
print('has data_members:', 'data_members' in d, 'known_members:', len(d['known_members']), 'size:', d['binary_size'])
EOF
timeout 300 python3 pipeline/check_annotations.py >/tmp/chk427.txt 2>&1; echo CK=$?
grep -c "OVERLAP-VIEW" /tmp/chk427.txt
grep "OVERLAP-VIEW.*g_palScript" /tmp/chk427.txt | wc -l
sed -n '605,614p' pipeline/check_annotations.py
```

## 7. 边界

- 本卡未改 `pipeline/`、未改其它 structs；`PalScript.json` 只改了 `0x734` 的 `source` 文本；6 条顶层成员已回退。
- 未提交验收：resultDefinition 中的「OVERLAP-VIEW 下降」在当前写域内不可达，需 lead 在 A/B 间裁决后再落。
