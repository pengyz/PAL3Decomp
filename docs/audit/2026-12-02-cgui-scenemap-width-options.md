# CG_UI.m_SceneMap 跨度取舍：A（对齐 1108）/ B（维持 1012 记 B 级）

- 日期：2026-11-30
- 卡：#167（零落地）
- 前置：#164（UISceneMap = 1108 = 0x454，A 级三向闭合）、#166（单独改 1108 的干跑读数与三选项）
- 本卡只新增本文档；`data/annotations/` 下零改动（见 §6 还原证据）

---

## 1. 回读 #166 的因果链（3 行）

1. `UISceneMap.binary_size` 1012→1108 后，`UISceneFrm.m_map@0x48` 按值内联的 1012B 槽装不下 1108B，`m_map` 结束于 `0x49C`，越过下一成员 `m_face@0x43C` 96B，报 `member overlap` 与 `C10`。
2. `globals[0x00dbaf10] g_UISceneMapDlg` 的 `overlaps_with` 存的是字符串 `"g_gamefrm"`，而 `check_annotations.py:488` 用 `set(...)` 比对，字符串被逐字符拆开，永远匹配不上 ⇒ 报「add overlaps_with」；只有改成数组 `["g_gamefrm"]` 才通过（本卡 §4 实测）。
3. 因此「单改 UISceneMap」必然 3 条新错；要落地 1108，必须同时动 `UISceneFrm.m_map` 的槽宽表达与 `globals` 的 overlaps_with 形态。

**#166 实际改过的字段**：仅 `data/annotations/structs/UISceneMap.json` 的 `binary_size`（1012→1108），跑一次 check 后立即还原。
**还原证据**：`sha256sum data/annotations/structs/UISceneMap.json` = `a84ce09318a49565cc28b07761129cff253abc935ff1f27caacac1061a3f3291`（与 #166 提交时一致）；`git status --porcelain data/annotations/structs` 空。

---

## 2. 数值账（两处内联点）

| 内联点 | 当前槽宽 | 下一成员 | 1012 时结束偏移 | 1108 时结束偏移 | 差值 / 后果 |
|---|---|---|---|---|---|
| `CG_UI.m_SceneMap@0x4eb0` | 1208 | `m_Exit@0x5368` | `0x52A4`（差 196B） | `0x5304`（差 100B） | 都不越界；改 1108 会留 **100B 空洞**（当前代码里没有任何成员占用） |
| `UISceneFrm.m_map@0x48` | 1012 | `m_face@0x43C` | `0x43C`（正好贴边） | `0x49C` | **越过 m_face 96B** ⇒ `member overlap` + `CANON:C10` 两条硬错 |

补充：`UIGameFrm@0xf40` 已是 `unsigned char[1108]`，宽度写死，不随 `UISceneMap` 类型变，故不在冲突表内（但它的 `binary_size` 与类型宽度不一致的问题见 §4 残留）。

---

## 3. 方案 A：对齐 1108（3 处最小 diff，可粘贴）

**A-1 `data/annotations/structs/UISceneMap.json`**（1 行）：

```diff
-  "binary_size": 1012,
+  "binary_size": 1108,
```

**A-2 `data/annotations/structs/UISceneFrm.json`** 的 `known_members["0x48"]`（2 字段）：

```diff
   "0x48": {
     "name": "m_map",
-    "type": "UISceneMap",
-    "source": "annotation"
+    "type": "unsigned char[1012]",
+    "source": "B-level decouple: UISceneMap 真实宽度 1108(#164 ev_…), 但本内联槽仅 1012(下一成员 m_face@0x43c); 保留 uchar[1012] 待重排"
   },
```

**A-3 `data/annotations/globals.json`** 的 `"0x00dbaf10"`（1 字段，字符串→数组）：

```diff
-    "overlaps_with": "g_gamefrm"
+    "overlaps_with": ["g_gamefrm"]
```

**A 的影响面**：3 个文件、4 行；涉及类 `UISceneMap`、`UISceneFrm`、全局 `g_UISceneMapDlg`。`CG_UI` 不改（槽宽 1208 容纳 1108，留 100B 空洞）。

---

## 4. 方案 B：维持 1012，记 B 级（1 处 diff）

**B-1 `data/annotations/structs/CG_UI.json`** 的 `known_members["0x4eb0"]`（source 一行）：

```diff
   "0x4eb0": {
     "name": "m_SceneMap",
     "type": "UISceneMap",
-    "source": "annotation"
+    "source": "B-level: 槽宽 1208(@0x4eb0..m_Exit@0x5368) 与 UISceneMap 定谳 1108(#164) 不一致; 维持 1012 会与 1208 槽宽冲突, 跨构建/越界风险未解(#167)"
   },
```

**B 的影响面**：1 个文件、1 行；不动 `UISceneMap`/`UISceneFrm`/`globals`。代价：`UISceneMap` 自身 `+0x448/+0x450` 访问仍落在 `binary_size=1012` 之外（#164 已实证），类型与证据长期不一致。

---

## 5. 门禁影响预判（**区分预测 / 实测**）

| 方案 | check_annotations | probe / match | 标注 |
|---|---|---|---|
| A（含 A-2、A-3） | **实测**：`0 new errors + 33 frozen(advisory), 111 warnings — PASS`（本卡干跑，见 §6） | **预测**：注解层语义不变（仅类型/字符串形态），probe/probably 不变；1208 空洞不会新生成成员访问 | check 段为实测；probe/match 段未跑，标「预测」 |
| B | **实测**：`0 new + 34 frozen, 111 warnings — PASS`（当前树即此状态，未改动） | **预测**：无变化 | probe/match 未跑，标「预测」 |

⚠️ A 的 `0 new + **33** frozen` 与 B 的 `**34** frozen` 差 1 条：A 的 globals `overlaps_with` 改数组后，`g_UISceneMapDlg` 那条 frozen 告警消失（从基线冻结集移出）。这属「告警被正确消除」，不是把新错塞白名单；但落地卡需在提交说明里写明这条差异，避免 QA 认为基线被动过。

---

## 6. 干跑与还原证据（本卡实测）

1. 备份：`/tmp/usm167.bak`、`/tmp/usf167.bak`、`/tmp/glob167.bak`。
2. 干跑序列（全部在 `UISceneMap=1108` 前提下）：
   - 仅改 UISceneMap → `3 new errors + 33 frozen — FAIL`（`member overlap`、`C10`、`globals[0x00dbaf10] add overlaps_with`）。
   - 再改 globals `overlaps_with` 为数组（`binary_size` 保持 1012）→ `2 new errors + 33 frozen — FAIL`（globals 那条消失，只剩 UISceneFrm 两条）。
   - 再改 `UISceneFrm.m_map` 为 `unsigned char[1012]` → `0 new errors + 33 frozen(advisory), 111 warnings — PASS`。
3. 还原：三个文件从备份拷回，`sha256sum` 为
   - `UISceneMap.json` `a84ce09318a49565cc28b07761129cff253abc935ff1f27caacac1061a3f3291`
   - `UISceneFrm.json` `80e4b7bf5c7407b8a404279ca3add19e32632b11bc1debe289566f6799383b39`
   - `globals.json` `e04061d3d4d9d0852727aa53a0117293acb50c9493cdeeb220d6a175b18d13c0`
   `git status --porcelain data/annotations` 仅剩他人遗留的 `?? archive/gbBinkVideo_retired_20261125.json`，structs 干净。
4. 未跑 apply/export/codegen/probe/match；未 `--rebaseline`。

---

## 7. 需要裁决的一个问题（可直接贴）

**问句（一句话）**：`UISceneMap` 按 #164 落 1108 时，`UISceneFrm.m_map`（1012 槽）是**解耦成 `unsigned char[1012]` 并给 globals 改数组**（方案 A），还是**维持 1012、只记 B 级**（方案 B）？

- **选项 A（对齐 1108）**：代价=多改 2 个文件（`UISceneFrm.json` 槽类型、`globals.json` overlaps_with 形态），并留下 `CG_UI` 100B 空洞与 globals 尺寸 1012↔1108 的文本不一致；收益=类型宽度与 #164 A 级证据一致，`UISceneFrm` 那条 96B 重叠被显式消解，check 实测 PASS。
- **选项 B（维持 1012）**：代价=`UISceneMap` 自身 `+0x448/+0x450` 访问长期越界，类型与证据不一致；收益=只动 1 行 source，零结构风险，check 现状 PASS。

**推荐：A**。理由：1108 已有 A 级三向闭合证据，B 只是把矛盾写成注释；A 的额外改动仅 2 个字段且干跑已 PASS，能一次性消除内联重叠与 globals 形态隐患。

---

## 8. 残留（无论选哪个都需另卡处理）

- `g_UISceneMapDlg` globals `binary_size` 仍 1012，与类型宽度 1108 不一致（check 不拦，但文本失真）。
- `CG_UI.m_SceneMap` 槽宽 1208 → 落 1108 后留 100B 空洞，未建模（`m_unk_0x5324..0x5368` 区域无访问证据）。
- `0x44FFE0`（vtable `0x56B0B4`）身份未定，不属本卡。
