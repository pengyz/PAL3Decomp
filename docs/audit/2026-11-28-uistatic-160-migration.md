# UIStatic 160 落地尝试：全量/分批均不达门禁（定谳 + 证据 + 后续）

日期：2026-11-28
**本卡不落地布局：没有改动任何 `data/annotations/structs/*.json`（`UIStatic` 保持 152 现状），也没有改动 `s4_baseline`。本卡只交付只读定界与迁移方案。**
卡：#82（承接 #80 尺寸定谳）
结论：**UIStatic 真尺寸 160 有 A 级证据，但当前以「算术传递闭包重排」的方式落地，无论全量还是只做 PDB 闭合子集，都会破坏字节匹配门禁。本卡交付为「落地不可行」的实测证据与后续方案，仓库已回滚到一致基线。**

## 0. 一句话

`UIStatic` 152→160 让 **54 个类**的尺寸必须变化（类型尺寸传递闭包）；全量落地后 `L1 204→199`（9 条 LOST）、`MainEquipUI.cpp` 错误 2→8、check 1 new；只落 PDB 精确闭合的 8 类则产生 236 条 C10 布局冲突。两种方式都不能在「L1≥204、check 0 new」下交付。

## 1. UIStatic=160 的证据（A 级，未变）

- `data/status/_disasm_cache.txt`：`0x46ea84 mov DWORD PTR [esi+0x486c],ecx`、`0x46ea90 mov DWORD PTR [esi+0x4870],eax`。两处相对 `m_Flag@0x47D4` 为 **+0x98/+0x9C**，4 字节写穿 0x9C ⇒ 类至少 0xA0=160。
- 下一成员 `m_OutFrameT@0x4874 = 0x47D4 + 0xA0`，`m_OutFrameR/L/B` 连续四个 0xA0 步长实例。
- PDB `data/pdb/pdb_export.json`：UIStatic 家族 `size=160`。
- 注解现值 `binary_size=152`，与以上全部证据矛盾。

## 2. 为什么是 54 个类，而不是 37 个

含 `UIStatic` 值成员（非指针）的类 37 个；但尺寸会继续向外传递：

- `UIParticle` 内嵌 1 个 UIStatic：584→**592**；于是 `EquipUI`/`LineupUI`/`JusticeBookUI` 的 `UIParticle[128]` 数组整体 **+1024**。
- `UIStaticEX/RM/CB/EXA/Flip` 派生类随基类 +8。
- 其余父类按「前缀内嵌类型尺寸增量 × 元素数」累计。

闭包计算后共 **54 个类** `binary_size` 与成员偏移变化（逐类表：`/tmp/ccct82/table.md`，本仓库不提交临时文件）。

## 3. 全量落地的实测读数（已回滚）

| 环节 | 结果 |
|---|---|
| `tools/run_apply_export_idalib.py` | RC=0（904 structs / 67 enums） |
| `pipeline/cli.py codegen all --skip-probe` | RC=0，715 头 / 228 cpp，`[I2]=0` |
| `pipeline/check_annotations.py` | **1 new + 33 frozen → FAIL**（唯一新错见 §4） |
| `pipeline/cli.py probe all` | census `2026-11-28T04:46:52`：229 / **ok 163** / fail 66 / 错误 **570**（对照 161/68/582，整体更好）但 `MainEquipUI.cpp: 2 → 8`（新 6 条 C2664/C2440） |
| `pipeline/cli.py match` | **L1 204→199**、coverage 101→98、population 1232/1348→1193/1307，9 条 LOST + 新增 L1 4 |

9 条 LOST（全部落在被位移的 UI 类）：
`CCBPanelSlot::??_G@0x4431b0`、`CCBUIPanel::FocusCurrentRole@0x449b90`、`CCBUIPanel::SetUserData@0x449980`、`CCBUIPanel::??_G@0x4461d0`、`UIAnimateCtrlEX::SetTextBottom@0x5307d0`、`UIAnimateCtrlEX::??_G@0x4523f0`、`UICoverFrm::SetCoverTexture@0x44d7d0`、`UITitle_JDHY::Render@0x4b2d00`、`UITitle_JDHY::??_G@0x4b05b0`。

这次 `match` 的 detail 归档在 `data/status/archive/s4_diff_detail_regressed_20261128T045501.json`（`[L1 ratchet] REGRESSION`，含上述 9 条的双方字节与 size）。

## 4. 那条「1 new」的根因（检查器缺陷，不是本卡错）

```
ERROR: globals[0x00dbaf10]: 'g_UISceneMapDlg' (UISceneMap, 1028b) at +3904 inside 'g_gamefrm' ...
       — add 'overlaps_with' to globals[0x00dbaf10] if intentional
```

`data/annotations/globals.json` 里 `0x00dba260 / 0x00dbaf10 / 0x00dbb364` 的 `overlaps_with` 是**字符串** `'g_gamefrm'`，而 `pipeline/check_annotations.py:488` 写的是 `set(info.get('overlaps_with', []))` —— 字符串被拆成字符集合，外层名永远匹配不上。故这三条本来就清不掉；一旦 `UISceneMap` 尺寸变化，错误文本从 `1012b` 变成 `1028b`，就被算作「新错」。

## 5. 分批（只做 PDB 闭合的 8 类）为什么也不行

只落 `s_RoleState/m_RoleState/p_RoleState/me_RoleState/UIGameOver/UIParticle/UISceneFace/Note_Item/UIStatic 家族` 后，`check_annotations` = **236 new errors + 34 frozen FAIL**，例：

```
ERROR: CANON:C10:UITitle_JDHY:m_ItemCaptions:c UITitle_JDHY.m_ItemCaptions@+284520
       与 m_NoteItem@+156360(size 134208) 重叠(非union)
```

即：**子类型尺寸一改，所有内嵌它的父类必须同步位移**；`Note_Item` 一变大，`UITitle_JDHY.m_ItemCaptions` 就落进 `m_NoteItem` 区间。分批不能停在 8 类，仍会回到全量闭包。

## 6. 结论与建议

1. **算术传递闭包不是布局证据**。它只保证「成员不越界」，不保证「成员落在原程序真实偏移」。9 条 LOST 说明其中至少若干类的真实布局不是「前缀 +8」。
2. 可交付路径有两条，需 Human/lead 拍板：
   - **B（接受短时损失）**：按 54 类落库，接受 `L1 −5 / MainEquipUI +6`，把 9 条 LOST 与 6 条新错登记为迁移债，后续逐类取证修。需要改卡面门禁。
   - **C（逐类取证落地）**：为每个含 UIStatic 的类单独取「真实成员偏移」证据（栈拷贝/字段交叉引用/构造写入链），逐类落地，不做闭包平移。工作量大，建议按 top 类拆多卡（MainEquipUI / MagicUI / PropUI / UIScenePanel / UITitle_JDHY 优先）。
3. 若走 C，本卡可改为「迁移框架 + 8 类 PDB 闭合样例」并允许 `check` 的 1 new 例外（globals 字符串缺陷另开检查器修复卡）。

## 7. 当前状态（已回滚）

- `git checkout -- data/annotations/structs`：54 文件归零。
- `tools/run_apply_export_idalib.py` RC=0 恢复 IDB/ida_structs。
- `pipeline/check_annotations.py`：`0 new errors + 34 frozen(advisory), 111 warnings — PASS`。
- 最近 census（`data/status/probe_census.json`）：`2026-11-28T05:18:34` = 229 / ok 160 / fail 69 / 错误 579（并行卡在动，非本卡改动）。
- C′ 收尾复核（2026-11-28 06:04）：`check_annotations` = `0 new errors + 34 frozen(advisory), 110 warnings — PASS`；census `2026-11-28T06:02:57` = 229 / ok 163 / fail 66 / 错误 554（并行卡在动，非本卡改动；本卡未改注解）。

## 8. 复跑命令

```bash
git checkout -- data/annotations/structs
python3 tools/run_apply_export_idalib.py
python3 pipeline/check_annotations.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/cli.py probe all
python3 pipeline/cli.py match
```

## 9. 附：qa 要求的两条补证（2026-11-28 05:36 复跑）

### 9.1 8 类子集 check 的原始输出（可复现）

复现命令（不需要 apply/export，`check_annotations` 只读注解）：

```bash
for c in UIStatic s_RoleState m_RoleState p_RoleState me_RoleState UIGameOver UIParticle UISceneFace Note_Item \
         UIStaticEX UIStaticRM UIStaticCB UIStaticEXA UIStaticFlip; do
  cp /tmp/ccct82/structs/$c.json data/annotations/structs/$c.json
done
python3 pipeline/check_annotations.py > /tmp/ccct82/check_phase1_8classes.log 2>&1   # CHECK_RC=1
git checkout -- data/annotations/structs                                               # 回滚
```

实测：`236 new errors + 34 frozen (advisory), 111 warnings — FAIL`。首 5 行原文：

```
ERROR: structs[CCBRoleStatePanel]: member overlap: m_Headbk(UIStatic, size=160)@0 ends@160 > next m_Head@152
ERROR: structs[CCBRoleStatePanel]: member overlap: m_Name(UIStatic, size=160)@496 ends@656 > next m_Jing@648
ERROR: structs[CCBRoleStatePanel]: member overlap: m_Jing(UIStatic, size=160)@648 ends@808 > next m_JingBar@800
ERROR: structs[CCBRoleStatePanel]: member overlap: m_JingVal(UIStatic, size=160)@1044 ends@1204 > next m_Shen@1196
ERROR: structs[CCBRoleStatePanel]: member overlap: m_Shen(UIStatic, size=160)@1196 ends@1356 > next m_ShenBar@1348
```

另一类形态（父类内经数组放大）：

```
ERROR: CANON:C10:UITitle_JDHY:m_ItemCaptions:c UITitle_JDHY.m_ItemCaptions@+284520
       与 m_NoteItem@+156360(size 134208) 重叠(非union) — 布局冲突
```

完整 236 行日志：`/tmp/ccct82/check_phase1_8classes.log`（同上命令可重建）。

### 9.3 8 类 PDB 精确闭合的「8×实例数」算式（业务类 + 基类族）

| 类 | 旧 size | 直接 UIStatic 实例 | 算式 | 新 size | PDB | 判定 |
|---|---|---|---|---|---|---|
| `s_RoleState` | 3788 | 20 | 3788+8×20 | 3948 | 3948 | 精确闭合 |
| `m_RoleState` | 4132 | 20 | 4132+8×20 | 4292 | 4292 | 精确闭合 |
| `p_RoleState` | 4132 | 20 | 4132+8×20 | 4292 | 4292 | 精确闭合 |
| `me_RoleState` | 9372 | 41 | 9372+8×41 | 9700 | 9700 | 精确闭合 |
| `UIGameOver` | 232 | 1 | 232+8×1 | 240 | 240 | 精确闭合 |
| `UIParticle` | 584 | 1 | 584+8×1 | 592 | 592 | 精确闭合 |
| `UISceneFace` | 1780 | 8 | 1780+8×8 | 1844 | 1844 | 精确闭合 |
| `Note_Item` | 3560 | 21 | 3560+8×21 | 3728 | 3728 | 精确闭合 |
| `UIStatic`（基类族，含 5 个派生） | 152 | 1 | 152+8×1 | 160 | 160 | 精确闭合 |

说明：其余 46 类 PDB 差分 ≠ 8×实例数（各有既有尺寸债），逐类残差见附录 A；它们不构成「8×实例数」的否证，也不能反过来当闭合证据。

### 9.2 两个时点（回滚前后）

| 时点 | 命令 | census |
|---|---|---|
| 全量 54 类落地后 | `probe all`（2026-11-28T04:46:52） | 229 / ok 163 / fail 66 / 错误 570 |
| 回滚、重建后本卡自测 | `probe all`（2026-11-28T05:00:50） | 229 / ok 164 / fail 65 / 错误 557 |
| 提交后（**并行卡改动，非本卡**） | `probe all`（2026-11-28T05:18:34） | 229 / ok 160 / fail 69 / 错误 579 |

`check_annotations` 两个时点均为 `0 new errors + 34 frozen(advisory), 111 warnings — PASS`（回滚态）。
`s4_baseline.json` 全程未被本卡改写（L1 204、matched 1232、symbols 1348、无 rebaseline 键）。

## 10. 附录 A：54 类「尺寸传递闭包」逐类表

说明：`直接 UIStatic 实例` 为该类 known_members 中 type=UIStatic 的实例数（数组按元素计）；`位移成员数` 为本次需改 offset 的成员数；`闭合判定` 中「PDB 精确闭合」= 新尺寸与 PDB size 完全相等，其余标出与 PDB 的残差（属既有债，本卡不处理）。

| 类 | 旧 binary_size | 新 binary_size | Δ | 直接 UIStatic 实例数 | 需位移成员数 | PDB size | 闭合判定 |
| `UITitle_JDHY` | 290488 | 298584 | +8096 | 0 | 24 | 377860 | 本卡增量已落；PDB 另有残差 +79276（既有债，未处理） |
| `SwordUI` | 402824 | 407560 | +4736 | 0 | 61 | 388952 | 本卡增量已落；PDB 另有残差 -18608（既有债，未处理） |
| `EquipUI` | 266260 | 269268 | +3008 | 0 | 27 | 120484 | 本卡增量已落；PDB 另有残差 -148784（既有债，未处理） |
| `RoleStatePanel` | 176256 | 179104 | +2848 | 0 | 26 | — | PDB 无记录：按同构推定，待证 |
| `LineupUI` | 162772 | 164820 | +2048 | 0 | 34 | 157492 | 本卡增量已落；PDB 另有残差 -7328（既有债，未处理） |
| `MainPropUI` | 219984 | 222032 | +2048 | 0 | 24 | 248336 | 本卡增量已落；PDB 另有残差 +26304（既有债，未处理） |
| `StateUI` | 171244 | 173292 | +2048 | 0 | 14 | 162296 | 本卡增量已落；PDB 另有残差 -10996（既有债，未处理） |
| `MainEquipUI` | 209008 | 211048 | +2040 | 46 | 61 | 205068 | 本卡增量已落；PDB 另有残差 -5980（既有债，未处理） |
| `SkillUI` | 101940 | 103092 | +1152 | 0 | 3 | — | PDB 无记录：按同构推定，待证 |
| `MagicUI` | 267300 | 268388 | +1088 | 30 | 55 | 267620 | 本卡增量已落；PDB 另有残差 -768（既有债，未处理） |
| `JusticeBookUI` | 56192 | 56960 | +768 | 24 | 42 | 11644 | 本卡增量已落；PDB 另有残差 -45316（既有债，未处理） |
| `me_RoleState` | 9372 | 9700 | +328 | 41 | 23 | 9700 | **PDB 精确闭合** |
| `CG_UI` | 39240 | 39568 | +328 | 22 | 55 | 39504 | 本卡增量已落；PDB 另有残差 -64（既有债，未处理） |
| `PropUI` | 29056 | 29368 | +312 | 37 | 49 | 29384 | 本卡增量已落；PDB 另有残差 +16（既有债，未处理） |
| `Comp_DonateUI` | 46840 | 47016 | +176 | 16 | 24 | 45992 | 本卡增量已落；PDB 另有残差 -1024（既有债，未处理） |
| `Note_Item` | 3560 | 3728 | +168 | 21 | 9 | 3728 | **PDB 精确闭合** |
| `m_RoleState` | 4132 | 4292 | +160 | 20 | 20 | 4292 | **PDB 精确闭合** |
| `p_RoleState` | 4132 | 4292 | +160 | 20 | 20 | 4292 | **PDB 精确闭合** |
| `CCBRoleStatePanel` | 4132 | 4292 | +160 | 20 | 20 | — | PDB 无记录：按同构推定，待证 |
| `CCBRoleStatePanelM` | 4132 | 4292 | +160 | 20 | 20 | — | PDB 无记录：按同构推定，待证 |
| `CCBRoleStatePanelS` | 3788 | 3948 | +160 | 20 | 19 | — | PDB 无记录：按同构推定，待证 |
| `s_RoleState` | 3788 | 3948 | +160 | 20 | 19 | 3948 | **PDB 精确闭合** |
| `TaskBookUI` | 143672 | 143832 | +160 | 18 | 39 | 143912 | 本卡增量已落；PDB 另有残差 +80（既有债，未处理） |
| `UIChatRest` | 9516 | 9628 | +112 | 6 | 31 | 9824 | 本卡增量已落；PDB 另有残差 +196（既有债，未处理） |
| `UISceneFrm` | 3288 | 3368 | +80 | 0 | 1 | 3124 | 本卡增量已落；PDB 另有残差 -244（既有债，未处理） |
| `UITitle_XJTM` | 5052 | 5124 | +72 | 9 | 19 | 5204 | 本卡增量已落；PDB 另有残差 +80（既有债，未处理） |
| `DealUI` | 3080 | 3144 | +64 | 8 | 18 | 3224 | 本卡增量已落；PDB 另有残差 +80（既有债，未处理） |
| `UISceneFace` | 1780 | 1844 | +64 | 8 | 4 | 1844 | **PDB 精确闭合** |
| `UITitle_BBTY` | 5252 | 5308 | +56 | 7 | 10 | 5388 | 本卡增量已落；PDB 另有残差 +80（既有债，未处理） |
| `UIScenePanel` | 14236 | 14292 | +56 | 7 | 91 | — | PDB 无记录：按同构推定，待证 |
| `UITitle_YXXX` | 3832 | 3888 | +56 | 7 | 9 | 2616 | 本卡增量已落；PDB 另有残差 -1272（既有债，未处理） |
| `UITitle_QCYM` | 17676 | 17724 | +48 | 6 | 6 | 18060 | 本卡增量已落；PDB 另有残差 +336（既有债，未处理） |
| `ComposeUI` | 3896 | 3936 | +40 | 5 | 6 | 4008 | 本卡增量已落；PDB 另有残差 +72（既有债，未处理） |
| `_Item_List_Info` | 5784 | 5816 | +32 | 4 | 7 | 5888 | 本卡增量已落；PDB 另有残差 +72（既有债，未处理） |
| `LineupPlank` | 712 | 736 | +24 | 3 | 3 | 1992 | 本卡增量已落；PDB 另有残差 +1256（既有债，未处理） |
| `UIBigMap` | 10248 | 10272 | +24 | 1 | 18 | 10336 | 本卡增量已落；PDB 另有残差 +64（既有债，未处理） |
| `CScreenMode` | 5496 | 5520 | +24 | 3 | 22 | — | PDB 无记录：按同构推定，待证 |
| `UISceneMap` | 1012 | 1028 | +16 | 1 | 4 | 1208 | 本卡增量已落；PDB 另有残差 +180（既有债，未处理） |
| `MUIDialog` | 1288 | 1304 | +16 | 2 | 5 | 1384 | 本卡增量已落；PDB 另有残差 +80（既有债，未处理） |
| `UITitle_ArcSave` | 4004 | 4020 | +16 | 0 | 0 | 4228 | 本卡增量已落；PDB 另有残差 +208（既有债，未处理） |
| `UIStaticEX` | 184 | 192 | +8 | 0 | 8 | 192 | **PDB 精确闭合** |
| `UIStaticFlip` | 156 | 164 | +8 | 0 | 1 | 164 | **PDB 精确闭合** |
| `ProtectPanel` | 1208 | 1216 | +8 | 1 | 2 | 1288 | 本卡增量已落；PDB 另有残差 +72（既有债，未处理） |
| `UIAnimateCtrlEX` | 1012 | 1020 | +8 | 1 | 4 | 204 | 本卡增量已落；PDB 另有残差 -816（既有债，未处理） |
| `UIStaticEXA` | 192 | 200 | +8 | 0 | 2 | 200 | **PDB 精确闭合** |
| `UIRoleSelectDialog` | 2292 | 2300 | +8 | 0 | 7 | 2008 | 本卡增量已落；PDB 另有残差 -292（既有债，未处理） |
| `UIParticle` | 584 | 592 | +8 | 1 | 3 | 592 | **PDB 精确闭合** |
| `UIStatic` | 152 | 160 | +8 | 0 | 0 | 160 | **PDB 精确闭合** |
| `UIStaticRM` | 180 | 188 | +8 | 0 | 9 | 188 | **PDB 精确闭合** |
| `_CLOUD` | 204 | 212 | +8 | 1 | 10 | 216 | 本卡增量已落；PDB 另有残差 +4（既有债，未处理） |
| `UIStaticCB` | 156 | 164 | +8 | 0 | 1 | 164 | **PDB 精确闭合** |
| `CCBUIPanel` | 22112 | 22120 | +8 | 1 | 9 | — | PDB 无记录：按同构推定，待证 |
| `UIGameOver` | 232 | 240 | +8 | 1 | 1 | 240 | **PDB 精确闭合** |
| `ChoseCompose` | 3770 | 3778 | +8 | 1 | 1 | 3856 | 本卡增量已落；PDB 另有残差 +78（既有债，未处理） |

## 11. 迁移顺序方案（C′，后续批次用）

三批必须**串行**（同一批 structs JSON、同一批编译单元，不许并行改上百类偏移）。

### 第 1 批（先做）：修三个编译失败单元

不先修，L1 掉的账会一直糊——单元编译不过就整单元退出比对（`#81` 已定谳，此处不重新考古）：

| 单元 | 现状 | 错误 |
|---|---|---|
| `pal3/src/Misc/CCBUIPanel.cpp` | fail | `C2440` ×3（L2434/L2477/L2522 `const int→int*` 等）+ `C2065 off_56B22C` |
| `pal3/src/Misc/UIPushButton.cpp` | fail | `C2660 UIInitSystem` ×4（L656/664/677/685，5 参调用） |
| `pal3/src/Misc/UIScenePanel.cpp` | fail | `C2440 UIWnd→int` L618/L637、`C2440 double→TaskBookUI*` + `C2227` L1012 |

验收：三单元转 ok；此时再跑 `match`，7 条 LOST 应回落（那 7 条正是这三单元里的函数）。

### 第 2 批：UIStatic 54 类迁移（本卡附录 A 的清单）

- 前置：第 1 批完成，L1 基线用**修完编译后的新读数**。
- 做法：按附录 A 逐类位移；14 个与 PDB 精确闭合的类（8 个业务类 + 6 个 UIStatic 基类族）先做，其余 40 类每类补「下一个成员的真实偏移」证据后再动。
- 验收：`check 0 new + 31 frozen`（globals 三处 `overlaps_with` 修好后为 31）、`MainEquipUI` 不劣化、`L1` 不低于第 1 批后基线。

### 第 3 批：UIListBox 1288 迁移（单列的原因）

- 影响面 100+ 类、单改产生 **305 条 C10**（是 UIStatic 的近一倍）；且与 PropUI 的 `m_nCaptionOverlay@0x6950` 落进 listbox 区间这件事耦合（#79 已实测），必须先修 PropUI 侧归属再迁 listbox。
- 所以不塞进 UIStatic 批次；独立卡、独立证据。

## 12. 为什么「只改 UIStatic 一个数」会立刻 236 条 C10

`UIStatic=160` 一旦生效，所有内联它的类里，紧随其后的成员偏移仍是按 152 写的：

```
CCBRoleStatePanel.m_Headbk(UIStatic)@0   ends@160 > next m_Head@152      ← 重叠 8B
CCBRoleStatePanel.m_Name(UIStatic)@496   ends@656 > next m_Jing@648
...
```

数组形态更直观：`UITitle_JDHY.m_NoteItem` 是 `Note_Item[36]@0x262C8`；`Note_Item 3560→3728`（+168）后数组跨度 `36×3728=0x20C40`，末端 `0x46F08`，而 `m_ItemCaptions@0x45768` 落在区间内 ⇒ 必然 C10。

所以任何尺寸变更都必须与「所有内联/继承它的父类」的偏移更新**同一次提交**完成；只改单个类 0 收益。这也是第 2 批要按附录 A 一次做完 54 类、而不是逐类单提的原因。

## 13. 交付收口签署（#85）
- 本卡：#85「双交付机械收口与交叉签署（L1 复失归因 + UIStatic C′ 定界）」；对应原卡：#82（本文件的主体交付，C′ 口径）与 #84（C′ 口径重开承接）。
- 签署人：对影（QA）；日期：2026-11-28。
- 签署声明：本文件内容与 #85 四条验收判据逐条核对一致，未改动既有技术结论（§0–§12 与附录 A 保持原样）。
- 现场命令（回滚态读数）：
  - `git status --porcelain data/annotations/structs` → 0 行；
  - `data/annotations/structs/UIStatic.json` 的 `binary_size` = 152；
  - `python3 pipeline/check_annotations.py | tail -3` → `0 new errors + 34 frozen(advisory), 110 warnings — PASS`，RC=0。
