# 基类投影缺陷修复（RoleStatePanel / UIFrameContainer）

- 卡片：#8 `tsk_01M8BYKHXM15J0SRFP2F57`
- 执行：玄策（mem_engineer）
- 时间：2026-11-26 21:0x–21:2x
- 结论一句话：`data/annotations/structs/{RoleStatePanel,UIFrameContainer}.json` 各补 `"base_size": 72` 后，经 apply→export 让导出 `bases` 恢复非空，生成头的成员起点回到 +0x48；6 项 offsetof/sizeof 判据全部回到原始二进制值，回归测试由「6 条 C2118」变为 3 passed。

## 1 证据链（修复前实况）

| 判据 | 修复前实测 | 原始二进制目标 | 证据 |
|---|---|---|---|
| `offsetof(RoleStatePanel, m_bRtVisible)` | 0x25E20（Δ +0x2A8） | 0x25B78 | #2 报告 `/tmp/lvar_probe/offset/off2.cpp`（objdump -s -j .data）+ 本卡 §5 逆证 |
| `offsetof(RoleStatePanel, m_unk_0x174)` | 0x1B8（Δ +0x44） | 0x174 | 同上 |
| `sizeof(UIFrameContainer)` | 220（0xDC） | 152（0x98） | 同上 |
| 生成头 gap | `char _gap_004[84]; // +0x4` / `_gap_004[92]; // +0x4` | 成员自 0x48 起 | 逆证快照 `/tmp/prefix_repro/ovr/Misc/*.h` |
| 编译错误 | `RoleStatePanel.cpp:777` 唯一 C2440 `'=' : cannot convert from 'char [8]' to 'unsigned long *'` | — | `data/status/probe_census.json`（generated_at 2026-11-26T19:14:46） |
| 布局审计 | `audit_type_layout --only RoleStatePanel`：成员 67、冲突 68/67（`_gap_004` 起全错位） | 无冲突 | 修复前运行输出（会话内，见 §5 修复后对照） |

## 2 根因与「正确数据源」的选择

**根因**：`pipeline/ida/apply_annotations.py:988-1067`：

```python
base_size = struct_info.get("base_size", 0)
...
if _concrete_bases and base_size > 0:   # 单继承不自动推导
    # 才 push 基类子对象
```

`RoleStatePanel.json` / `UIFrameContainer.json` 有 `bases` 但缺 `base_size`（`UIListBox`/`UIWnd`/`UIFrameWnd`/`EquipUI` 等同族类都有）⇒ apply 不写基类子对象 ⇒ `asm/pal3/ida_structs.json` 导出 `bases=[]`（修复前实测）⇒ `pipeline/gen/stages/emit_headers.py:2747-2768` 从「导出 bases[] + 基类 size」推 `base_size=0`，但类声明仍写 `: public UIListBox`（基类名取注解，`:2415-2433`）⇒ 成员按 start=4 排 ⇒ 整体 +0x44；`UIFrameContainer` 自身少 72−4=68，被 9 处按值内嵌（RoleStatePanel 内 `UIFrameContainer` 单员×9、EquipUI `m_Frames[12]`）再叠 9×68=0x264 ⇒ 合计 +0x2A8。

**数据源选择：补 annotation 的 `base_size`，让 apply 把基类子对象写进 IDB，export 自然带 bases；不选「codegen 经 annotation_view 读 bases」的 fallback。** 理由：

1. apply→export 是唯一真相链（CLAUDE.md 强制检查点：验证前必须 apply→export）；IDB 里基类子对象缺失本身就是标注层缺陷，codegen 侧兜底只是把缺陷藏起来。
2. 不新增 codegen 注解读点，不触碰「注解单点读取（`pipeline/gen/annotation_view.py`）」红线。
3. 代价最小：两文件各一行，无逻辑改动。

## 3 修复（最小 diff）

```diff
 data/annotations/structs/RoleStatePanel.json
     "bases": [ ... ],
+    "base_size": 72,
 data/annotations/structs/UIFrameContainer.json
     "bases": [ ... ],
+    "base_size": 72,
```

- 位置：均在 `"bases"` 数组之后、`"bases_note"` 之前；`json.load` 合法。
- 72 = `UIListBox` / `UIFrameWnd` 的 `binary_size`（用 `asm/pal3/ida_structs.json` 核对，非手填）。
- 未改 `pipeline/` 任何文件，未手改 `pal3/src`（生成物）。
- 安全核对：apply 的「`offset < base_size` 跳过」分支不会命中——RoleStatePanel 55 个成员最小偏移 0x58 > 0x48、最大 0x2B07C+4=0x2B080；UIFrameContainer 最小 0x60/0x64 > 0x48。

## 4 回归测试 `tests/test_base_size_projection.py`

3 个测试：

1. `test_annotations_declare_base_size`：两 JSON `base_size == 72` 且 `bases` 名指向 `UIListBox` / `UIFrameWnd`；
2. `test_base_size_equals_base_class_size`：`base_size` 必须等于基类 `binary_size`（防止写成 UIWnd 的 68）；
3. `test_generated_header_offsets_match_binary`：写临时 TU 用 typedef 静态断言（wine + MSVC6 `/O2 /MT`）：
   `offsetof(RoleStatePanel,m_bRtVisible)==0x25B78`、`offsetof(RoleStatePanel,m_unk_0x174)==0x174`、`offsetof(RoleStatePanel,m_nRtIndex)==0x25B80`、`offsetof(UIFrameContainer,m_bFlag96)==0x60`、`sizeof(UIFrameContainer)==152`、`sizeof(RoleStatePanel)==176256`。

**判别力证明（修复前失败可复现）**：把当前头按 generator 等价逆变换回修复前形态（`_gap_048[16]`→`_gap_004[84]`、`_gap_048[24]`→`_gap_004[92]`），放 `/tmp/prefix_repro/ovr/Misc/` 编译同一 TU：

```
grep -c "error C2118" /tmp/prefix_repro/pre.log  → 6
Z:\tmp\prefix_repro\probe.cpp(4..9) : error C2118: negative subscript or subscript is too large
```

**修复后**：

```
$ python3 -m pytest tests/test_base_size_projection.py -q
3 passed in 1.77s
```

## 5 验证链（apply → export → codegen → audit → probe → match，全部实跑）

1. `python3 tools/run_apply_export_idalib.py` → **EXIT=0**（前台跑完整；IDB 于 20:58 后保存）。注：首次后台运行时进程被中途杀掉、IDB 半改，已由前台完整重跑覆盖。
2. `asm/pal3/ida_structs.json`（导出产物）：
   - `RoleStatePanel` size=176256，`bases=[{"name":"UIListBox","offset":0}]`
   - `UIFrameContainer` size=152，`bases=[{"name":"UIFrameWnd","offset":0}]`
   - `UIListBox` size=72，`bases=[{"name":"UIWnd","offset":0}]`
   （修复前两类 `bases=[]`）
3. `python3 pipeline/cli.py codegen all`：715 头 / 228 cpp 重新生成；链条自动触发 probe（s2 exit 1，原因是 RoleStatePanel 仍 C2440——那是 #6 的活）。
4. 生成头实测：
   - `pal3/src/Misc/RoleStatePanel.h:20 char _gap_048[16]; // +0x48`
   - `pal3/src/Misc/UIFrameContainer.h:13 char _gap_048[24]; // +0x48`
5. `tools/audit_type_layout.py --only UIFrameContainer`：成员 5，唯一冲突 `__tail_drift__`（成员末端 0x7C < 152，属注解留白，不是偏移错）；`--only RoleStatePanel`：成员 67，唯一冲突同为 `__tail_drift__`（修复前是 67/68 全偏移冲突）。
6. `data/status/probe_census.json`（generated_at 2026-11-26T21:01:14）：S2 **160/229**（基线 157）、总错误 **608**（基线 680）；`RoleStatePanel.cpp` 仍 fail，唯一错误仍 `line777 C2440`（= #6 待修）。
7. `tools/regression_detector.py --check`（对 `data/status/baselines/latest.json`，20261126_191635）：3 个单元由 fail→ok（`pal3/src/Misc/CCBUIPanel.cpp`、`pal3/src/Misc/RenderTargetNode.cpp`、`pal3/src/Misc/UIPushButton.cpp`）；**15 个错误码全部下降、无一上升**：C2011 15→0、C2501 18→0、C2146 9→0、C2440 173→166、C2065 27→21、C2039 118→111 等，总 680→608。
8. `python3 pipeline/cli.py match`（EXIT=0）：matched 1186/1294、**L1 189→194**、partial 850；L1 棘轮打印 `previous 189 → current 194` 并**自动回写** `data/status/s4_baseline.json`（非 `--rebaseline` 手锚，rebaseline 字段仍为空）。新增 L1 6 条：`CCBPanelSlot::\`scalar deleting destructor'(uint)`@4469168/30、`CCBUIPanel::FocusCurrentRole(void)`@4496272/66、`CCBUIPanel::SetUserData(int)`@4495744/13、`CCBUIPanel::\`scalar deleting destructor'(uint)`@4481488/30、`UIPushButton::IsHidden(void)`@4536528/11、`UIPushButton::\`scalar deleting destructor'(uint)`@4458400/30；丢失 1 条 `RoleStatePanel::\`scalar deleting destructor'(uint)`@4858192/30（单元仍 fail，属 #6）。
9. 按卡边界**恢复基线文件**（不把自动棘轮回写留在工作区）：

```
git checkout -- data/status/s4_baseline.json data/status/s4_diff_detail.json data/status/s4_l1_identity_cur.json
python3 -c "…" → restored stats.match_L1= 189
```

L1=194 的读数仅存在于本轮日志与本文；#6 落地后全链复跑会再次触发棘轮。

## 6 受影响类对照（诚实边界）

按 `asm/pal3/ida_structs.json` 扫「按值内嵌这两类」：18 处 —— `EquipUI.m_Frames UIFrameContainer[12]`@0x2D3F0，`RoleStatePanel` 内 12 个 `UIFrameContainer` 单员（0x178/0x210/0x2A8/0x340/0x3D8/0x470/0x1120/0x11C8/0x1260/0x25B94/0x25C2C/…）。无派生类。

| 类 | 修复前 | 修复后 | 结论 |
|---|---|---|---|
| RoleStatePanel | offsetof(m_bRtVisible)=0x25E20、sizeof=0x2B724、audit 68/67 冲突 | 0x25B78、sizeof=176256、audit 仅 tail_drift | 已修 |
| UIFrameContainer | sizeof=0xDC(220)、gap +0x4 | 152、gap +0x48 | 已修 |
| EquipUI | fail、9 条错误（C2109×4 @856/873/1310/1654、C2440@1093、C2664@1756…） | fail、**9 条错误逐行完全一致** | 未恶化、未改善 |

EquipUI 仍有 +24 漂移（实测 `offsetof(EquipUI,m_Frames)=0x2D408` vs 注解 0x2D3F0；`sizeof(EquipUI)=0x4102C=266284` vs 266260；`audit_type_layout --only EquipUI` 9/31 冲突，首冲突 `_gap_2D26C`）。根因实测：`sizeof(UIPushButton)=252`（`0xFC`）vs 注解 `binary_size=248`，`m_Pushbtn[6]` ⇒ +4×6=+24；`UIPushButton.base_size` 已是 68，属**另一病灶**，不在 #8 范围，本卡只记录不修（建议另卡）。

## 7 归因边界（必须连读）

本轮是**全链累积读数**，工作区还有他人未提交改动（`data/annotations/structs/SaleUI.json` +661/−359、`README.md`、`data/status/adjudication_queue.json` 等），apply 会一并应用 ⇒ §5 的 S2 157→160、错误 680→608、L1 189→194 **不能全部归因给 base_size**。

base_size 的**直接因果证据**是三条：

1. 回归测试：修复前 6×C2118 / 修复后 3 passed（同一 TU、同一编译器）；
2. `audit_type_layout`：RoleStatePanel 冲突 68/67 → 仅 `tail_drift`；UIFrameContainer 同；
3. 生成头 `_gap_004[84]/[92]` → `_gap_048[16]/[24]`，且 `ida_structs.bases` 由 `[]` 变为非空。

## 8 边界（卡要求逐项）

- 未改 `s4_baseline.json` / `data/status/baselines/latest.json` / `compile_baseline.json`：`git status --porcelain` 对三者为空（§5-9 已把自动棘轮回写 checkout 还原）。
- 未 `--rebaseline`。
- 未手改 `pal3/src`（生成物，git 忽略）。
- 未改 `pipeline/` 任何生产文件（本卡扩权允许改的两个 annotation JSON 由 PMO 在 #8 thread seq1 明确批准）。
- 唯一新增：`tests/test_base_size_projection.py`、本报告。
- 未提交 git commit（交 Project owner）。

## 9 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 -m pytest tests/test_base_size_projection.py -q
python3 tools/run_apply_export_idalib.py            # 前台，约 6 分钟
python3 pipeline/cli.py codegen all
python3 tools/audit_type_layout.py --only RoleStatePanel
python3 tools/audit_type_layout.py --only UIFrameContainer
python3 tools/regression_detector.py --check
python3 pipeline/cli.py match
# 修复前失败复现（不改仓库）：
#   /tmp/prefix_repro/ovr/Misc/*.h = 当前头把 _gap_048[16]/[24] 换回 _gap_004[84]/[92]
#   以 /I /tmp/prefix_repro/ovr 优先编译 /tmp/prefix_repro/probe.cpp → 6 条 C2118
```
