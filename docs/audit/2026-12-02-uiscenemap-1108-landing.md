# UISceneMap = 1108 落地记录（A 案·三步序列·card_gate 三段）

- 日期：2026-11-30
- 卡：#168（落地；承接 #166 评估、#167 A/B 取舍）
- 结论：**已落地**，`check` PASS、`card_gate` GREEN；`UISceneMap=1108`、`UISceneFrm.m_map` 解耦为 `unsigned char[1012]`、`globals[0x00dbaf10].overlaps_with` 改为数组。

---

## 1. 现场（开工）

| 项 | 读数 |
|---|---|
| `ps aux \| grep -E 'cli.py\|idat\|compare_pal3'` | 空（窗口独占） |
| `git status --porcelain data/annotations/structs data/annotations/globals.json` | 空 |
| 落地前 sha256 | `UISceneMap.json` `a84ce09318a49565cc28b07761129cff253abc935ff1f27caacac1061a3f3291`；`UISceneFrm.json` `80e4b7bf5c7407b8a404279ca3add19e32632b11bc1debe289566f6799383b39`；`globals.json` `e04061d3d4d9d0852727aa53a0117293acb50c9493cdeeb220d6a175b18d13c0` |

---

## 2. 三步序列（每步 check 原文）

### 第 1 步：只改 `UISceneMap.binary_size` 1012→1108

```
ERROR: globals[0x00dbaf10]: 'g_UISceneMapDlg' (UISceneMap, 1108b) at +3904 inside 'g_gamefrm' (UIGameFrm) range [0xDB9FD0-0xDC0E3C] (entirely within) — add 'overlaps_with' to globals[0x00dbaf10] if intentional
ERROR: structs[UISceneFrm]: member overlap: m_map(UISceneMap, size=1108)@72 ends@1180 > next m_face@1084
ERROR: CANON:C10:UISceneFrm:m_face:c UISceneFrm.m_face@+1084 与 m_map@+72(size 1108) 重叠(非union) — 布局冲突

3 new errors + 33 frozen (advisory), 111 warnings — FAIL
```

与 #167 §6 期望一致（3 条）。

### 第 2 步：`globals[0x00dbaf10].overlaps_with` 字符串→`["g_gamefrm"]`

```
before: 'g_gamefrm'（字符串）

ERROR: structs[UISceneFrm]: member overlap: m_map(UISceneMap, size=1108)@72 ends@1180 > next m_face@1084
ERROR: CANON:C10:UISceneFrm:m_face:c UISceneFrm.m_face@+1084 与 m_map@+72(size 1108) 重叠(非union) — 布局冲突

2 new errors + 33 frozen (advisory), 111 warnings — FAIL
```

与期望一致（只剩 UISceneFrm 两条）。

### 第 3 步：`UISceneFrm.known_members["0x48"].type` → `unsigned char[1012]`

```
0 new errors + 33 frozen(advisory), 111 warnings — PASS
```

与期望一致。

---

## 3. 34→33 frozen 的解释（不是塞白名单）

`data/status/check_baseline_errors.json:24` 里登记的冻结条目原文：

```
globals[0x00dbaf10]: 'g_UISceneMapDlg' (UISceneMap, 1012b) at +3904 inside 'g_gamefrm' (UIGameFrm) range [0xDB9FD0-0xDC0E3C] (entirely within) — add 'overlaps_with' to globals[0x00dbaf10] if intentional
```

- 该条目是「`overlaps_with` 字段存在但形态错误（字符串）」造成的告警；`check_annotations.py:488` 用 `set(str)` 比对，字符串被拆成字符，永远不匹配。
- 本卡把字段改成数组后告警**正确消失**：`python3 pipeline/check_annotations.py | grep -c "00dbaf10"` = **0**。
- 因此 frozen 从 34 降到 33 是「一条已修告警从冻结集退场」，不是新增错误被塞进白名单：`new_errors` 始终为 0，且 `data/status/check_baseline_errors.json` 未改动（`git status` 无此项）。

---

## 4. 链路与门禁（带时间戳）

1. `python3 tools/run_apply_export_idalib.py` → RC=0，`Exported: 3584`，耗时 123.2s（约 09:00）。
2. `python3 pipeline/cli.py codegen all` → 生成完成；链尾 probe s2 退出码 1（本仓已知的 probe 门禁行为），随后 `probe_census.json` 实况：
   - `generated_at=2026-11-30T09:03:03`
   - 229 单元 / ok **166** / fail_own 63 / fail_imported_only 0
   - `pal3/src/Misc/UISceneFrm.cpp`：`ok`、errors=0
3. `python3 tools/gates/card_gate.py all --only pal3/src/Misc/UISceneFrm.cpp` → **verdict: GREEN**（`data/status/card_gate_last.json`，at `2026-11-30T09:10:37`）：
   - check：`0 new errors + 33 frozen(advisory), 110 warnings — PASS`，RC=0
   - probe（scoped）：`probe units=1 total_errors=0`；`pal3/src/Misc/UISceneFrm.cpp ok errors=0`；shared census `before=after='2026-11-30T09:03:03'`（无并发改写）
   - match：`[L1 ratchet] previous 206 -> current 207`；`semantic 12 -> 12`；`population 1249/1364 -> 1273/1389`；`coverage 103 -> 105`；`rebaseline: null`；`LOST (0)`
   - summary：`rc: check=0 probe=0 match=0` / `verdict: GREEN`

> 注：单独再跑 `check_annotations.py` 时末行为 `0 new errors + 33 frozen(advisory), 111 warnings — PASS`（与 card_gate 的 110 差 1 条 warning，属告警集随并发改动波动；两次均 PASS，`new_errors=0` 不变）。

---

## 5. diff（仅三处，未动 CG_UI）

```
data/annotations/globals.json            | 4 +++-
data/annotations/structs/UISceneFrm.json | 4 ++--
data/annotations/structs/UISceneMap.json | 2 +-
3 files changed, 6 insertions(+), 4 deletions(-)
```

- `UISceneMap.json`：`binary_size` 1012 → 1108（1 行）
- `UISceneFrm.json` `0x48.m_map`：`type` `UISceneMap` → `unsigned char[1012]`，`source` 改为解耦说明（2 行）
- `globals.json` `0x00dbaf10.overlaps_with`：`"g_gamefrm"` → `["g_gamefrm"]`（1 行 + 1 行括号）

---

## 6. 三项残留与判断

1. **`g_UISceneMapDlg` globals `binary_size` 仍 1012，与类型宽度 1108 不一致。**
   判断：**另开卡**（globals 字段与类型的一致性清理），本卡不动（改它会牵连范围校验，且与 `g_gamefrm` 子对象窗口语义相关）。
2. **`CG_UI.m_SceneMap` 槽宽 1208 → 落 1108 后留 100B 空洞（`m_unk_0x5324..0x5368` 无访问证据）。**
   判断：**维持**。`CG_UI` 的 1208 跨度本身就是「`UISceneMap` + 100B 未建模尾巴」的旧形态；无访问证据前不造字段，也不缩槽（缩槽会与二进制内联偏移冲突）。
3. **`0x44FFE0`（vtable `0x56B0B4`）身份未定。**
   判断：**放弃在本系列处理**（#164 已排除其为本类；属另一条身份探针）。

---

## 7. 回滚方案（若后续需要）

```bash
cp /tmp/l168_usm.bak  data/annotations/structs/UISceneMap.json
cp /tmp/l168_usf.bak  data/annotations/structs/UISceneFrm.json
cp /tmp/l168_glob.bak data/annotations/globals.json
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
```

回滚后应回到：`UISceneMap=1012`、`m_map: UISceneMap`、`overlaps_with: "g_gamefrm"`，check `0 new + 34 frozen — PASS`，match L1 206。
