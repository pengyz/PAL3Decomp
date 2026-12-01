# #154 效果核对：19 条 L1 复失逐条回位判定（零落地）

## 0. 摘要

- **结论：19/19 全部回位**（`s4_baseline.json` rows 中 19 个 VA 均为 `match_L1`/100.0）；未回位 0、符号消失 0。
- 同时核对 #155 单列的 2 条 GAIN：`0x44BE00` 在 L1；`0x451D80` **不在**（折叠体换位未保留）——如实记，不当作 19 条的失败。
- probe 侧：8 个受影响单元中，原先 5 个 fail（25/8/15/9/7 错）现全部 `ok/0`；census 由 `159 ok / 70 fail` 变 `165 ok / 64 fail`。
- 读数时点与并发：`probe_census` `generated_at=2026-11-30T03:11:48`；`s4_baseline.json` mtime `2026-11-30 03:27:42`。03:15–03:17 有另一路 `codegen all` 重写 `pal3/src`（同一注解树），03:27 的 match 在该重写完成后运行；本卡不依赖 03:15 前生成物。
- 零落地：只新增本文件与 `data/status/l1_relost_verify_20261201.json`；未改注解、未改基线、未 `--rebaseline`、未跑 apply/export/codegen/probe/match。

## 1. 现场锁定（开工原文）

```
$ ps aux | grep -E 'cli.py|idat|compare_pal3|codegen' | grep -v grep
（空）
$ stat -c '%y %n' data/status/probe_census.json data/status/s4_baseline.json asm/pal3/ida_structs.json
2026-11-30 03:12:14 ... data/status/probe_census.json
2026-11-30 03:27:42 ... data/status/s4_baseline.json
2026-11-30 03:15:10 ... asm/pal3/ida_structs.json
$ git status --porcelain data/annotations/
 M data/annotations/structs/ScriptSystemData.json
 M data/annotations/structs/UIButton.json
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
```

上述注解 `M` 项都不是本卡产生的（`ScriptSystemData.json` 属 F3 落地、`UIButton.json` 属 #123/#157）；本卡未改任何注解。

## 2. 19 条逐条判定

行原文取自当前 `data/status/s4_baseline.json` 的 `rows`（`status`/`match_pct`/`va`/`size`）。`pre` 列取自 #155 表（census `2026-11-30T01:50:13`）。

| # | VA | 符号 | size | 单元 | pre | 当前 rows 原文 | 结论 |
|---|---|---|---|---|---|---|---|
| 1 | 0x4431B0 | CCBPanelSlot::\`scalar deleting destructor'(uint) | 30 | Misc/CCBPanelSlot.cpp | ok/0 | status=match_L1, match_pct=100.0 | 已回位 |
| 2 | 0x443CA0 | UISceneMap::ProcessSceneChange(float) | 54 | Misc/UISceneMap.cpp | fail/25 | status=match_L1, match_pct=100.0 | 已回位 |
| 3 | 0x444AA0 | CCBResultWindow::\`scalar deleting destructor'(uint) | 30 | Combat/CCBResultWindow.cpp | fail/8 | status=match_L1, match_pct=100.0 | 已回位 |
| 4 | 0x444AC0 | CCBResultWindow::~CCBResultWindow(void) | 11 | Combat/CCBResultWindow.cpp | fail/8 | status=match_L1, match_pct=100.0 | 已回位 |
| 5 | 0x444D20 | CCBResultWindow::SetDirty(void) | 8 | Combat/CCBResultWindow.cpp | fail/8 | status=match_L1, match_pct=100.0 | 已回位 |
| 6 | 0x4461D0 | CCBUIPanel::\`scalar deleting destructor'(uint) | 30 | Misc/CCBUIPanel.cpp | fail/15 | status=match_L1, match_pct=100.0 | 已回位 |
| 7 | 0x449980 | CCBUIPanel::SetUserData(int) | 13 | Misc/CCBUIPanel.cpp | fail/15 | status=match_L1, match_pct=100.0 | 已回位 |
| 8 | 0x449B90 | CCBUIPanel::FocusCurrentRole(void) | 66 | Misc/CCBUIPanel.cpp | fail/15 | status=match_L1, match_pct=100.0 | 已回位 |
| 9 | 0x44DB50 | UICoverFrm::SetCoverTexture(int) | 20 | Misc/UIScenePanel.cpp | ok/0 | status=match_L1, match_pct=100.0（#155 时是 partial diff=2） | 已回位 |
| 10 | 0x450070 | UISceneMap::\`scalar deleting destructor'(uint) | 30 | Misc/UISceneMap.cpp | fail/25 | status=match_L1, match_pct=100.0 | 已回位 |
| 11 | 0x452830 | UIAnimateCtrlEX::\`scalar deleting destructor'(uint) | 30 | Misc/UIAnimateCtrlEX.cpp | fail/7 | status=match_L1, match_pct=100.0 | 已回位 |
| 12 | 0x456220 | TaskBookUI::Reset(void) | 84 | Misc/TaskBookUI.cpp | ok/0 | status=match_L1, match_pct=100.0（#155 时 partial diff=13） | 已回位 |
| 13 | 0x4B0520 | UITitle_JDHY::\`scalar deleting destructor'(uint) | 30 | Misc/UITitle_JDHY.cpp | fail/9 | status=match_L1, match_pct=100.0 | 已回位 |
| 14 | 0x4B2C70 | UITitle_JDHY::Render(void) | 173 | Misc/UITitle_JDHY.cpp | fail/9 | status=match_L1, match_pct=100.0 | 已回位 |
| 15 | 0x523E60 | UISceneMap::GetSceneInfo(void) | 12 | Misc/UISceneMap.cpp | fail/25 | status=match_L1, match_pct=100.0 | 已回位 |
| 16 | 0x52FBA0 | UISceneMap::SetCurrentMapID(int) | 13 | Misc/UISceneMap.cpp | fail/25 | status=match_L1, match_pct=100.0 | 已回位 |
| 17 | 0x530990 | UIAnimateCtrlEX::SetTextBottom(int) | 13 | Misc/UIAnimateCtrlEX.cpp | fail/7 | status=match_L1, match_pct=100.0 | 已回位 |
| 18 | 0x535960 | UISceneMap::SetColorIfValid(int) | 14 | Misc/UISceneMap.cpp | fail/25 | status=match_L1, match_pct=100.0 | 已回位 |
| 19 | 0x535E50 | UISceneMap::SetFieldIfValid(int) | 17 | Misc/UISceneMap.cpp | fail/25 | status=match_L1, match_pct=100.0 | 已回位 |

计数：已回位 **19** / 未回位 0 / 符号消失 0。

机器可读版本：`data/status/l1_relost_verify_20261201.json` 的 `items[]`，每条带 `row`（原始 status/match_pct/va/size/file）与 `in_l1_identity`。

## 3. probe 侧同口径对照（前/后两列）

前=#155 表所读 census `2026-11-30T01:50:13`（229/159 ok/70 fail）；后=census `2026-11-30T03:11:48`（229/**165 ok**/64 fail/544 错）。

| 单元 | 前 | 后 | 变化对应 #154 的哪一处 |
|---|---|---|---|
| Misc/UISceneMap.cpp | fail/25（C2676×17 + C2227×4 + C2653×4） | ok/0 | 全树重生成后 `UIStaticEX::operator[]`/`SceneObj`/`UIWnd` 可见 |
| Combat/CCBResultWindow.cpp | fail/8（C2039 m_unk_0x98×8） | ok/0 | cpp 回到 152 布局，`m_unk_0x98` 引用消失 |
| Misc/CCBUIPanel.cpp | fail/15（C2440×2 + C2039×10 + C2228×2 + C2227×1） | ok/0 | 同上；#155 预期残留的 C2440×2 也随重生成消失 |
| Misc/UITitle_JDHY.cpp | fail/9（C2039×6 + C2227 + C2653 + C2664） | ok/0 | 同上 |
| Misc/UIAnimateCtrlEX.cpp | fail/7（C2039×2 + C2227 + C2653 + C2664×3） | ok/0 | 同上（含 C2664×3） |
| Misc/TaskBookUI.cpp | ok/0 | ok/0 | 无变化（#155 桶③，靠 match 字节恢复） |
| Misc/UIScenePanel.cpp | ok/0 | ok/0 | 无变化（#155 桶③） |
| Misc/CCBPanelSlot.cpp | ok/0 | ok/0 | 无变化（#155 桶③） |

**因果对应**：#154 的修复不是改生成器，而是「用当前注解整树重新生成」（`docs/audit/2026-12-01-codegen-headers-include-fix.md` §2：`git diff --stat pipeline/gen/` 为空；`codegen all --skip-probe` 打印 `Cleaned`、`Generated 715 header files`）。因此上述 5 个单元从 fail→ok 直接对应「陈旧 cpp（160 布局）+ 残留扁平枚举头」被整树重生成清掉，而不是某一处 include 单点恢复。

## 4. 2 条 GAIN 的现状（单列，不混入 19 条）

| VA | #155 判定 | 现状 | 说明 |
|---|---|---|---|
| 0x44BE00 | ④ 读数口径（折叠体换位） | **在 L1**（rows: match_L1/100.0，`UIScenePanel::\`scalar deleting destructor'(uint)`） | 与 #155 预期一致 |
| 0x451D80 | ④ 读数口径（折叠体换位） | **不在 L1**（rows 无此 VA） | 折叠体又换位/未保留；不影响 19 条判定 |

因此按 rows 计数：`match_L1=206`、`l1_identity` 唯一 VA=205（差 1 来自 `0x43BE10` 同一折叠体在 rows 中出现两次——`UIAnimateCtrlEX.cpp` 与 `UIScenePanel.cpp` 各一行）。引用 206 时必须带这个重复说明。

## 5. 是否还有「未回位」需要判「codegen 修得不够 / 另一族根因」

没有。19 条全部回位；受影响单元全部 ok/0。剩余 64 个 fail 单元与这 19 条无交集（#155 已按单元逐条归因，本卡不重复）。

## 6. 读数时点与并发

- `probe_census.json` `generated_at=2026-11-30T03:11:48`（229 单元 / 165 ok / 64 fail / 544 错，`sum(len(errors))` 实测）。
- `s4_baseline.json` mtime `2026-11-30 03:27:42`，由 `pipeline/compare_pal3.py` 写出（`generated_by` 字段），stats：`match_L1=206`、`population matched=1249/1364`、`coverage=103`。
- 03:15–03:17 另一路 `codegen all` 重写了 `pal3/src`（229 个 cpp 新于 03:10）；03:27 的 match 发生在其后，读的是重写后的树；**03:15 之前的 match 读数（若有）不可与本卡数字并列**。
- 本卡未亲自跑 match/probe：判定使用 03:11:48 的 census 与 03:27 的 baseline（均已在盘），符合「零落地、只读核对」。

## 7. 复现

```bash
python3 - <<'PY'
import json
b=json.load(open('data/status/s4_baseline.json'))
rowby={int(r['va'],16):r for r in b['rows']}
ids={int(r[1]) for r in b['l1_identity']}
vas=[0x4431B0,0x443CA0,0x444AA0,0x444AC0,0x444D20,0x4461D0,0x449980,0x449B90,0x44DB50,
     0x450070,0x452830,0x456220,0x4B0520,0x4B2C70,0x523E60,0x52FBA0,0x530990,0x535960,0x535E50]
print(sum(1 for v in vas if rowby.get(v,{}).get('status')=='match_L1'),'/',len(vas))
print(len(b['l1_identity']), b['stats']['match_L1'])
PY
python3 - <<'PY'
import json
c=json.load(open('data/status/probe_census.json')); s=c['s2']
print(c['generated_at'],s['ok'],s['fail_own'],sum(len(u.get('errors') or []) for u in s['results']))
PY
```

## 8. 零落地与 sha

- 新增：本文件、`data/status/l1_relost_verify_20261201.json`（731 行，sha256 `486e1a329728cadfcc279d19b787edde6b9b7f02251b3f8ac08f29c4db9f1cff`）。
- 未改注解、未改 `data/status/s4_baseline.json`/`probe_census.json`/`compile_baseline.json`、未 `--rebaseline`、未 commit。
