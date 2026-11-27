# R7-T6 SkillUI 洞区落位（101,940B / 25 分区）— 交付报告

> 卡：#84 `tsk_01M8CZGBX63Z03V7EV2JXX`；写面：`data/annotations/structs/SkillUI.json` + `data/annotations/functions/` + `data/status/` + `docs/specs/`。
> 本轮**不改任何其他类注解**；`Scene.json`/`RoleStatePanel.json`/`SwordUI.json` 未触碰。

## 0 结论（五条）

1. **尺寸定谳 101,940=0x18E34**：`push 18E34h`@`original/PAL3.exe.asm:445068` → `call ??2@YAPAXI@Z`:445069 → `call sub_525120`:445076 → 工厂 `sub_527A80` 存宿主 `[esi+6C0h]`:445087；ctor 内建链末段 `0x18384 UIRoleDialog×2`，末 `+0x558=0x18E34`。三证一致（分配/构造/写界）。
2. **成员表重建为 39 员**（旧 53 员是 PDB 顺序 + R1 退赔重挂的旧视图，语料里只有 `fp`/`m_Task`/`m_pRoleStateDefenceDec` 三个名字被引用 392 次，其余 50 名零访问）。39 员按 #56 的 25 分区**合并相邻段**（同一 `??_L` 数组落一个成员），逐段连续、求和 `0x18E34`。
3. **census：该类 99,428B / 4 段 → 0**（SkillUI 不在 v3 清单）；显式零洞快照见 §4。
4. **门禁**：`apply` rc=0 / `export` rc=0（最终串行窗口）；`check` = `0 new errors + 34 frozen(advisory), 111 warnings — PASS`；`loop` apply rc=0/23.4s · export rc=0/184.5s · codegen rc=1/200.3s（已知恒红）· probe rc=1/99.3s（S2 158/230，**下降 1 是外部单元 `ScreenEffectMgr.cpp` 新失败 C2273/C2274**，非本卡）；`match` rc=1，`L1 192`（**外部 LOST**，见 §5-L2）。
5. **独立对抗复核** `pass_with_fixes`：12 条发现中 8 条已修（0x60/0x1818/0x1835C/0x3ABC/0x3ABE/0x3AC0-3AC8/0x1B3C 命名与类型），4 条记为已知债（0x3AA0 归属冲突、0x3AA4 分组、`UIButton.json` 尺寸冲突、#56 文档滞后）。

## 1 尺寸三证

| 证据 | 值 | 位置 |
|---|---|---|
| 分配立即数 | `push 0x18E34`（全库唯一） | `original/PAL3.exe.asm:445068`；live `objdump -d --start-address=0x527b60 --stop-address=0x527b90 original/PAL3.exe`：`push 0x18e34`@0x527b68 |
| new | `call 0x55353b` | 同段 @0x527b6d |
| ctor | `call 0x525120` | @0x527b87；工厂 `sub_527A80` 内 |
| 建链闭合 | 0x18384 + 2×0x558 = 0x18E34 | ctor 末 `sub_4A12F0` ×2 |

## 2 成员表（39 员，逐段连续）

`known_members` 是 **dict**（key=`"0x48"` 等小写偏移串）；写成 list 会让 apply 在 `[2b] SDK types` 处崩（rc=1、无 ERROR 行），已在本卡实测并记录。

| 偏移 | 类型 | 名称 | 等级 | 证据 |
|---|---|---|---|---|
| 0x48 | tagRECT | m_rcWindow | A | ctor 0/0/800/600 |
| 0x58/0x5c | int | m_nWidth/m_nHeight | A | ctor 320h/258h |
| 0x60 | char[256] | m_szEntryNameBuf | A | `sub_5273D0` L444391–444398 `lea edi,[esi+60h]`+`_sprintf`；复核 P1 修正（原「零访问」断言作废） |
| 0x160 | UIPushButton[5] | m_aOpButton | A | `??_L(0x160,0xF8,5)` |
| 0x638 | uchar[32] | m_unk_0x638 | C | 未知 32B |
| 0x658 | UIFrameContainer[3] | m_aDoingPanel | A | ×3 sub_4422E0 |
| 0x820 | uchar[3][344] | m_aZoomButton | A | 3×0x158；344B 类（表0x56AC70）未登记，不造类 |
| 0xc28 | uchar[52] | m_aZoomRect | A- | 3×16B + 4 标志 |
| 0xc5c | UIPushButton[2] | m_aResultButton | A | sub_440740 ×2 |
| 0xe4c | uchar[344] | m_btnConfirm | A | 344B 图文按钮（Yes）；#59 E4 语义=确认当前条目 |
| 0xfa4 | uchar[3][308] | m_aGauge | B+ | 3×308（#59 E3：5×32B 子对象 + 3D 渲染，禁写 UIProgressBar） |
| 0x1340 | gbVec3D[2] | m_aEffectPos | B+ | Init 写 ±220/-80/0 |
| 0x1358 | UIFrameContainer[8] | m_aRemarkPanel | A | ×8 |
| 0x1818 | int[2] | m_animConst | A- | `mov dword [esi+1818h],2Dh`+读；复核修正 |
| 0x1820 | int[8] | m_animState | A- | Update 读写 |
| 0x1840 | uchar[244] | m_timeBar | A | sub_43F7F0，对象 0xF4=244；#99 修正 244+16 非 260B 类 |
| 0x1934 | tagRECT | m_rcCountdown | A | L116h/T78h/R216h/B1A4h |
| 0x1944 | UITextArea | m_remarkText | A | sub_444F60 |
| 0x1a04 | UIFrameContainer[2] | m_aRemarkFrame | B+ | ×2 |
| 0x1b34 | uchar[8] | m_unk_0x1b34 | C | 活数组（8B 步长 `[esi+ecx*8+1B34h]`）但形态未定，留白（复核 P2，未强断） |
| 0x1b3c | uchar[5][1608] | m_aEntrySlots | B+ | 5×（2×800B + 8B 尾部）；step 0x648 |
| 0x3aa4 | uchar[8] | m_aSlotStateBytes | A- | busy/done[5]/gate 首 8B（#59 E2） |
| 0x3aac | int | m_nSlotInitialMode | A- | ctor 写 3 |
| 0x3ab0 | uchar[5] | m_aSlotFlags | A- | 每槽标志 |
| 0x3ab5 | uchar[3] | m_unk_0x3ab5 | C | 未采 |
| 0x3ab8 | int | m_nSlotMode | A- | 比较/分支 |
| 0x3abc | uchar | m_bSlotFlag3ABC | A | `mov byte [esi+3ABCh],1`；复核修正 |
| 0x3abd | uchar | m_bSlotFlag3ABD | A- | `[esi+3ABDh]=1` |
| 0x3abe | uchar | m_bSlotFlag3ABE | A | 置/清 1；复核修正 |
| 0x3abf | uchar | m_unk_0x3abf | C | 未采 |
| 0x3ac0/3ac4/3ac8 | int | m_nCounter3AC0/3AC4/3AC8 | A | inc/add/写；复核修正 |
| 0x3acc | uchar[16] | m_unk_0x3acc | C | 未采 |
| 0x3adc | UIParticle[144] | m_aResultPar | B+ | 四段各 36×584，止 0x1835C |
| 0x1835c | tagRECT[2] | m_aResultRects | B+ | 两矩形逐字段写/读；复核修正 |
| 0x1837c | int[2] | m_unk_0x1837c | C | 两 dword 未覆盖 |
| 0x18384 | UIRoleDialog[2] | m_dlgRole | B+ | sub_4A12F0 ×2，步长 0x558 |

（完整表以 `data/status/archive/r7_t6_skillui_placement_20261127.py` 的 `SEG` 为准，脚本自带连续性断言与 `sum==SIZE` 断言。）

## 3 旧 53 员去向

53 员全部位于 ctor 子对象内或被真布局覆盖（`0x60` 区 7 员、`0x160` 的 UIPushButton[5] 内 45 员、`0x820` 的 344B[3] 内 1 员）⇒ 整表移出重建；语料引用保留 3 个名字的语义改由新成员承接（改名收口：`APPLY_GATE_OFF=1 apply` → `export` → `check` 归零，实测 `0 new`）。

## 4 census

- before（用 `git show HEAD:data/annotations/structs/SkillUI.json` 做 **v3 口径内存重算**，非历史副本）：`{"cls":"SkillUI","size":101940,"members":53,"holes":[["0x48","0x94",76],["0x4b4","0x4b8",4],["0xa10","0xa30",32],["0xa40","0x18e34",99316]],"hole_bytes":99428,"total_holes":4}` → `data/status/archive/struct_holes_before_skillui_20261127.json`
- after：SkillUI **不在** `data/status/struct_holes_20261125.json` 清单（`census_class` 对零洞类返回 None）⇒ 显式落档 `data/status/archive/struct_holes_after_skillui_explicit_20261127.json`（`holes:[] / hole_bytes:0 / total_holes:0`，并注明「不在清单≠零」）
- 全库（同一份文件）：`196` 类有洞 / `213,754B` / `938` 洞；文件 sha256 `edec8cef8c9e38a14d780693bba4bb11755dca6d9136e39bad739bab041ce732`（after 快照同名文件）
- ⚠️ 全库洞面受并发卡影响（多个类同时在改），本卡只对 **SkillUI 的 99,428→0** 负责。

## 5 门禁读数（最终串行窗口）

| 段 | rc | 耗时 | 备注 |
|---|---|---|---|
| apply | 0 | 23.4s | 首次并行窗口撞他人 `tools/run_apply_export_idalib.py`（IDB 锁）导致 rc=1 假失败，等其退出后重跑 rc=0 |
| export | 0 | 184.5s | 同上 |
| codegen | 1 | 200.3s | 已知恒红（TOLERATED） |
| probe | 1 | 99.3s | S2 **158/230**；新失败 1 = `pal3/src/Effect/ScreenEffectMgr.cpp`（L471/483/504 C2274/C2273），**外部卡在途**，非本卡 |
| check | 0 | — | `0 new errors + 34 frozen(advisory), 111 warnings — PASS`（`data/status/archive/r7_t6_skillui_check_final_20261127.log`） |
| match | 1 | — | `matched 1140/1253 | L1 192 | partial 812 | unresolved-synth 136`；`[metric] L1 字节 8338 / 重定位覆盖 2292 (27.5%) / 隐藏差异 1632 (19.6% L1 / 71.2% reloc)`；棘轮 `previous 198 → 192`，**6 个 LOST 全在外部失败单元**：CCBPanelSlot::`??_G`、CCBUIPanel::FocusCurrentRole/SetUserData/`??_G`、UIPushButton::IsHidden/`??_G`（对应 `CCBUIPanel.cpp fail 4`、`UIPushButton.cpp fail 4`）；population 1194/1309→1140/1253 亦由外部单元失败造成；**未 rebaseline**，基线由管线自动回滚到上一轮 |

回归归因（`data/status/archive/r7_t6_skillui_regression_final_20261127.log`）：新失败 1 = `ScreenEffectMgr.cpp`（外部）；真新增仅 `SaleUI.cpp` 6 条（C2107×4+C2102×2，既有 codegen 族）；本卡单元 `SkillUI.cpp` **not in failure list**，且 match 显示 `SkillUI.cpp funcs=15 matched=8 L1=1`。

## 6 独立对抗复核处置

| # | 复核发现 | 处置 |
|---|---|---|
| P1 | 0x60 是 sprintf 文本缓冲，原「七方法零访问」为假 | 已改 `char[256] m_szEntryNameBuf`，A 级 + 行号 |
| P1 | 0x3ABC 活标志 | 已命名 `m_bSlotFlag3ABC`，A |
| P1 | 0x3AC0/3AC4/3AC8 活计数器 | 已拆 3 个 int（inc/add/写） |
| P1 | 0x3AA0 槽索引无成员承载、状态块真实起点 | **未修**：0x3AA0 落在 `m_aEntrySlots` 末槽 8B 尾部（ctor 分别清零），与 #59 E2「类级槽索引」冲突；两解均需更多证据，`name_note` 已记（ev_0039） |
| P2 | 0x3ABE 活标志 | 已命名 `m_bSlotFlag3ABE` |
| P2 | 0x1B34 是活数组 | 保留 `uchar[8]`（形态未定：dword 读+8B 步长），source 记用法 |
| P2 | 0x1835C 是两个 tagRECT | 已改 `tagRECT[2] m_aResultRects` + `0x1837c int[2]` 留白 |
| P2 | 0x1818 是 dword | 已改 `int[2] m_animConst` |
| P2 | 0x1B3C 把步长当元素 | 名称改 `m_aEntrySlots`，source 写「2×800B + 8B 尾部」 |
| P2 | 0x3AA4 8B blob 未逐字段 | 保留分组（busy/done[5]/gate），source 列字段偏移；后续可拆 |
| P2 | `UIButton.json` 344 vs 0x43F7F0 244 冲突 | 属外部注解债（UIButton.json 不在本卡写面）；本卡按 244 字节落 |
| P2 | #56 第17行仍写 260B 类 | 文档滞后，本卡按二进制 244+16（#99）落；建议文档维护卡修正 |

## 7 台账

- `ev_0039`（A/open）：SkillUI 尺寸三证 + 39 员落位 + census 99,428→0 + 复核 8 项修正
- `ev_0040`（A/open）：0x3AA0 归属冲突（末槽尾部 vs #59 E2 类级索引）与外部门禁读数（S2 158 由 ScreenEffectMgr 新失败、match 6 LOST 全在 CCBUIPanel/UIPushButton 失败单元）

## 8 复现命令

```bash
# 落位
python3 data/status/archive/r7_t6_skillui_placement_20261127.py           # 干跑
python3 data/status/archive/r7_t6_skillui_placement_20261127.py --apply   # 写盘
# 门禁（改名收口需 gate off）
APPLY_GATE_OFF=1 python3 pipeline/cli.py apply
python3 pipeline/cli.py export
python3 pipeline/cli.py check
python3 pipeline/cli.py loop      # apply/export/codegen/probe
python3 pipeline/cli.py match
# census
python3 tools/census_struct_holes.py
# 关键反汇编
objdump -d --start-address=0x525120 --stop-address=0x525540 original/PAL3.exe
objdump -d --start-address=0x527b60 --stop-address=0x527b90 original/PAL3.exe
objdump -d --start-address=0x5273D0 --stop-address=0x5274A0 original/PAL3.exe
objdump -d --start-address=0x526300 --stop-address=0x5277C0 original/PAL3.exe
```

## 9 边界自证

- 只改 `data/annotations/structs/SkillUI.json`（+ 本轮脚本与日志、报告、台账）；`git status` 中无其它 annotation 被我触碰（Scene/RoleStatePanel/SwordUI 的改动均来自其它卡）。
- 未改基线：`data/status/s4_baseline.json` 未手动写入；match 棘轮在外部 LOST 情形下自动恢复上一轮基线（日志原文「baseline+detail pair restored to previous run」，regressed detail → `data/status/archive/s4_diff_detail_regressed_20261127T120725.json`）。
- 未改 `UIButton.json`/`CCBUIPanel.json`/`ScreenEffectMgr.json` 等外部类（复核指出的外部债只记不修）。

## 10 命名修订（rev6，QA seq12 口径）

`m_bSlotFlag3ABC/3ABD/3ABE`、`m_nCounter3AC0/3AC4/3AC8` 六个名字带「自身偏移十六进制后缀」，属地址当名的伪语义形，违反命名铁律与卡面第 4 条。语义证据只有「某处置 1/自增/写入」，无稳定用途可命名 ⇒ 统一改为 `m_unk_0x3ABC/3ABD/3ABE/3AC0/3AC4/3AC8` 留白形，`source` 追加命名修订说明，类型/偏移/证据不变。

复核：全部 39 员中已无地址后缀式名（脚本扫描 0 命中）。改名后语料仍引用旧名，先 `APPLY_GATE_OFF=1 apply` → `export` 重渲，再 `check` = **0 new errors + 34 frozen(advisory), 112 warnings — PASS**（`data/status/archive/r7_t6_skillui_check_rev6_20261127.log`）。布局未动，无需重跑 loop/match。
