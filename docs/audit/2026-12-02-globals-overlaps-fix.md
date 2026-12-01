# globals overlaps_with 两处修正（#173）

## 0. 结论

`0x00dbb364 g_CCBEditorInst`、`0x00dba260 g_UIListBoxDlg` 的 `overlaps_with` 由字符串改为数组；
check 从 **0 new errors + 33 frozen** 降到 **0 new errors + 31 frozen**，减少的正是这两条 FROZEN；
probe 166/229、match L1 207 不变、population 不缩、无 rebaseline。

## 1. 开工现场

- `ps aux | grep -E 'cli.py|idat|compare_pal3'`：无输出（管线空闲）。
- `git status --porcelain data/annotations`：仅 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`（既存件）。
- `sha256sum data/annotations/globals.json`：`ae1260e00b049c5fbb59d2a150881e7ee5db4f2f144fe2020510ca183d3c5098`。
- 两条原值：
  - `0x00dbb364`：`"overlaps_with": "g_gamefrm"`（字符串）
  - `0x00dba260`：`"overlaps_with": "g_gamefrm"`（字符串；#171 记「无此字段」不准确，实际存在但形态是字符串）

## 2. 改动（只这两条，text 定点替换，无整文件重排）

```diff
@@ -2972,7 +2972,7 @@
-  "overlaps_with": "g_gamefrm"
+  "overlaps_with": ["g_gamefrm"]
@@ -2991,7 +2991,7 @@
-  "overlaps_with": "g_gamefrm"
+  "overlaps_with": ["g_gamefrm"]
```

`git diff --stat`：`1 file changed, 2 insertions(+), 2 deletions(-)`。未改 `binary_size`/`type`/`name`。

## 3. check 前后

前：`0 new errors + 33 frozen(advisory), 111 warnings — PASS`
后：`0 new errors + 31 frozen(advisory), 112 warnings — PASS`

少掉的两条 FROZEN 原文：

- `FROZEN: globals[0x00dba260]: 'g_UIListBoxDlg' (UIListBox, 72b) at +656 inside 'g_gamefrm' (UIGameFrm) range [0xDB9FD0-0xDC0E3C] (entirely within) — add 'overlaps_with' to globals[0x00dba260] if intentional`
- `FROZEN: globals[0x00dbb364]: 'g_CCBEditorInst' (CCBEditor, 9624b) at +5012 inside 'g_gamefrm' (UIGameFrm) range [0xDB9FD0-0xDC0E3C] (entirely within) — add 'overlaps_with' to globals[0x00dbb364] if intentional`

基线文件 grep：`grep -c 'g_UIListBoxDlg\|g_CCBEditorInst' data/status/check_baseline_errors.json` = **4**（基线未改，告警按语义正确消除，不是改基线）。

warnings +1 的唯一差异：`WARN: REF:gen 树(1796001550)早于最新注解(1796002435)——生成头陈旧, resolve 结果以陈旧声明域为准; codegen 后复跑`，因 globals.json mtime 变新，属预期提示。

## 4. card_gate 三段

- `check`：RC=0，`0 new errors + 31 frozen(advisory), 112 warnings — PASS`。
- `probe --only pal3/src/globals.cpp,pal3/src/Script/PalScript.cpp,pal3/src/UI/UIListBox.cpp --expect-units 3`：RC=0，`probe units=3 total_errors=30`（PalScript 27/ULB 1/globals 2，均为既存 fail）；共享 census `ok=166/229`。
- `match`：RC=0，`previous 207 -> current 207`、`semantic 12 -> 12`、`population matched=1273/1389 -> 1273/1389`、`coverage 105 -> 105`、`rebaseline=None`。

说明：先跑 scoped probe 后直接 match 会读到 3 单元的部分构建（L1 207→111、population 668），**不是本卡回归**；补跑全量 `probe_compile.py s2`（166/229）恢复构建树后 match 回到 207/207。这一段过程记录在此，供复核者排除误判。

## 5. 遗留与回滚

- 遗留：`g_UIListBoxDlg` 的 `binary_size=1208` vs `UIListBox=72` 身份矛盾仍未裁（#127 结论：72=0x43dcd0 A 级；0x43dfc0 另一类 ≥1208），本卡按卡面要求不碰。
- 回滚：两条原值均为 `"overlaps_with": "g_gamefrm"`，定点改回即可；`globals.json` 落地前 sha 见 §1。

## 6. 边界

只改 `data/annotations/globals.json`（2 行）并新增本文档；未跑 apply/export/codegen；`git status` 的 `?? archive/...` 是既存件。
