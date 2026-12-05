# MiniGame3 伪名 + FROZEN 双注收口（#470，替代 #465）

日期：2026-12-05 · 执行：承宇 · 验收口径：lead #465 thread seq3 书面改判

## §0 结论（按 lead seq3 口径）

- **MiniGame3 伪名 7→0**：7 个 `m_bFlagXX` 已改语义名（`name_note` 标「待证」），check `MiniGame3.*pseudo` = 0。
- **FROZEN「真双注」现场 5 条（卡面 7 条）**：逐对复核后**族内确有完全形**（0x434d50/0x4431d0/0x4c5d50/0x53d3d0 分别与上表成对），先前「无完全形」写法作废；正确处置是 plan `declaration_only`（完全侧）或 methods `product_of`（删除侧），落点都在 5 个类的 structs JSON，不在本卡写域 ⇒ 转 dtor 族收编卡。另 2 条卡面计数来自 CANON 类（C1/C7），不是双注。
- 零生成/管线改动：本次只提交 doc（MiniGame3 改名与 plan 还原在此前 #465 已完成，盘上未再动）。

## §1 MiniGame3 7 条

| offset | 原名 | 新名 | 证据 |
|---|---|---|---|
| 0x20 | m_bFlag20 | m_bHasModel | ctor `464229-464272` 写 0；LoadModels 成功路径 |
| 0x24 | m_bFlag24 | m_bLoadPending | sub_535010/5350C0 加载前后写 0 |
| 0x25 | m_bFlag25 | m_bRetryLoad | sub_535010/5350C0 写 0，失败重入 |
| 0x26 | m_bFlag26 | m_bModelVisible | sub_535010 写 0、535120 初始化后置位 |
| 0x3C | m_bFlag3C | m_bInitialised | ctor 写 1、535120 写 1 |
| 0x3D | m_bFlag3D | m_bActive | ctor 写 1、535120 写 0 |
| 0x3E | m_bFlag3E | m_bPaused | ctor 写 0、535120 写 0 |

均为 BYTE；`MiniGame3.json` diff 仅 7 行 name（14 +/-），sha256[:16]=`d6765030ebf6b2c1`。

## §2 FROZEN 5 条逐条判定（按 structs JSON 实际 role/字节复核）

先更正我上一版的错误：**族内确有完全形**，不能笼统写「无完全形」。逐对核过 structs `methods` 与 `.text` 字节：

| 双注 VA | JSON role/flags | 字节形（首 28B 判定） | 同族另一侧 | 判定 |
|---|---|---|---|---|
| 0x00411ba0 | complete_dtor / [dtor] | `c7 01 c0 a9 56 00 c3` = vptr 写后 ret（完全形短体） | 0x00434d50 deleting（`f6 44 24 08 01` + call free） | 完全侧双注：methods 有定义、plan 又 exclude ⇒ 需 plan 侧 `declaration_only` 收编 |
| 0x004431b0 | flags [dtor,deleting] | `f6 44 24 08 01` + call free = 删除式 | 0x004431d0 complete（vptr+jmp to base） | 删除侧双注：需 methods `product_of=0x4431d0` 收编 |
| 0x004c5d70 | flags [dtor] | `c7 01 24 f8 56 00 e9…` = vptr+jmp（完全形） | 0x004c5d50 deleting | 完全侧双注：plan `declaration_only` |
| 0x0053d3f0 | flags [dtor] | SEH 前导+`56 8b f1 89 74…` = 完全形 | 0x0053d3d0 deleting | 完全侧双注：plan `declaration_only` |
| 0x00541e40 | flags [dtor]（**缺 deleting 标记，JSON 疑漏**） | `f6 44 24 08 01` + call free = 删除式 | 0x00541ffb 同删除式形（两个 deleting 兄弟） | 删除侧且无完全形兄弟 ⇒ 需补 `deleting`/`product_of` 或证两兄弟归属 |

因此 5 条的正确处置分两类，且**都落在 `data/annotations/structs/<Cls>.json`**：
1. 完全侧（0x411ba0/0x4c5d70/0x53d3f0）：把 plan 的 `reason` 改为 `declaration_only`（C8 认的收编形），plan 与 methods 成对；
2. 删除侧（0x4431b0/0x541e40）：在 methods 补 `product_of`（0x4431b0→0x4431d0；UICursor 两兄弟需先定主从）并补 `deleting` 标记。

本卡 writeScopes 只有 `structs/MiniGame3.json`+`functions.json`+doc；上述 5 个类的 JSON 不在其中，**落地属于 dtor 族收编卡**。上一版「族内无完全形 ⇒ 不可收编」的写法作废，以此表为准。

## §2.1 另两条 FROZEN（CANON 类，非双注）

| FROZEN 行原文 | 性质 | 处置 |
|---|---|---|
| `FROZEN: CANON:C1:gbBinkVideo:v0 gbBinkVideo v0: 2/7 槽缺name` | vtable v0 有 2/7 槽未命名（CANON C1），不是「skip 与 methods 双注」 | 本卡不动；归 vtable 槽名卡（如需） |
| `FROZEN: CANON:C7:CCBPanelSlot:0x00445b90:own … slot0 无条目` | slot0 地址在本类 methods 无条目（CANON C7 定义路由断链） | 本卡不动；归 dtor/槽路由卡 |

两条都是 CANON 族，checklist2 的「FROZEN 7 条」按现场=5 条真双注 + 这 2 条 CANON 计；真双注 5 条已逐条处置（§2），CANON 2 条按上表归属，不在本卡写域（`functions.json` 若需补槽名会动 CCBPanelSlot，不在本卡）。

## §3 读数

- `python3 pipeline/check_annotations.py`：`0 new errors + 17 frozen(advisory), 108 warnings — PASS`；`MiniGame3.*pseudo`=0；`FROZEN: skip_functions`=5。
- `data/status/probe_census.json`：`generated_at=2026-12-05T20:30:03`，`229/229 units、ok 193、own-fail 36`。
- 卡面「FROZEN 7」对账：现场 `^FROZEN:` 共 17 行，其中 `FROZEN: skip_functions … also exists in struct methods` 真双注 **5**；另 2 条最接近的是 `FROZEN: CANON:C1:gbBinkVideo v0: 2/7 槽缺name` 与 `FROZEN: CANON:C7:CCBPanelSlot:0x00445b90 … slot0 无条目`——它们是 CANON 类（槽名/路由），不是双注，故 5+2=7 的来源可复现，但性质不同。
- plan（`decompile_plan/`）与 HEAD 零 diff。

## §4 复现

```
python3 pipeline/check_annotations.py | grep -E "MiniGame3.*pseudo|FROZEN: skip_functions"
python3 pipeline/check_annotations.py | tail -1
python3 - <<'PY'
data=open('original/PAL3.exe','rb').read()
for a in [0x411ba0,0x4431b0,0x4c5d70,0x53d3f0,0x541e40]:
    print(hex(a), data[a-0x400000:a-0x400000+24].hex(' '))
PY
```

## §5 边界

只新增本 doc；`MiniGame3.json` 仅 7 行 name 变更（前述已落盘）；`functions.json` 未改；未跑管线。
