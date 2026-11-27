# R8-T4 落位第三方核对 + #133/#134 双卡重复落位核查

- 卡号：`tsk_01M8E89H30DN2VYQK9KDBR`（#140）
- 对象：`MainEquipUI`（#113 首批第四位；#132 oracle 209,008 / 40 洞段 / 10,148B）
- 写面：`docs/audit/`（只读核查，未改 annotation、未跑管线）
- 时点：2026-11-27 18:2x（所有命令在本卡运行）

## §0 结论

| 问题 | 结论 | 关键证据 |
|---|---|---|
| #133 / #134 是否各自提交了 commit | **否**，两卡都没有在 `data/annotations/structs/MainEquipUI.json` 上产生 commit | `git log --all -- data/annotations/structs/MainEquipUI.json` 最近提交为 `4cf87a6af`（R8 之前），无 R8-T4 提交；`git log --all --grep='R8-T4|#133|#134|MainEquipUI'` 也无对应提交 |
| 工作树是否有落位改动 | **有，且只有一份**：`vtables[0].base` `UIWnd`→`UIListBox`；`bases[0].name` `UIFrameWnd`→`UIListBox`（offset 0 不变） | `git diff -- data/annotations/structs/MainEquipUI.json`：2 处 `-`/`+`，无新增成员 |
| 是否重复落位（成员/偏移层面） | **无重复**：76 员全部唯一偏移、0 段重叠；成员数 76 与 oracle 40 **洞段**不是同一计数（40 段是洞，76 是成员） | 脚本：`members_type dict count 76`、`overlaps 0`；census `holes` 40 段与 oracle 40 段一一对应 |
| `binary_size` 是否两次间再变 | **未变**：两卡提交与当前均为 209,008 | 当前 json 209,008；census 209,008；#132 oracle 209,008 |
| bases 台账是否重复条目 | **无重复**：`bases_adjudications.json` 工作树新增 6 类条目（PropUI/SwordUI/MainPropUI/UIScenePanel/CCBUIPanel/MainEquipUI），MainEquipUI 仅 1 条 | `git diff -- data/status/bases_adjudications.json`；`grep -c MainEquipUI` = 1 |
| 结论档位 | **无重复（可验收）**；但两卡对同一对象重复执行了整套落位流程（结果等价、幂等），建议 PMO 合并卡记录/避免再并行发同对象卡 | 见 §2、§6 |

## §1 双卡对账

### 1.1 提交层面（git）

```
$ git log --all --oneline -15 -- data/annotations/structs/MainEquipUI.json
4cf87a6af feat(N20b 载体恢复): ...（R8 之前）
ca5a47552 ...
（无 R8-T4 / #133 / #134 提交）

$ git log --all --oneline --grep='R8-T4\|#133\|#134\|MainEquipUI' -8
（无与本卡对象相关的 R8-T4 提交）
```

⇒ 两卡都**没有**对自己声称的落位产生 commit。按团队约定（成员不 commit、PMO 验收后统一提交），"提交"证据只能落在工作树与各自提交说明/报告上。

### 1.2 工作树文件层面

`git diff --stat`：

```
 data/annotations/structs/MainEquipUI.json |  6 ++--
 data/status/bases_adjudications.json      | 54 +++++++++++++++++++++++++++++++
```

`MainEquipUI.json` 的实质差异只有两处字段值（无成员增删）：

```diff
-   "base": "UIWnd",
+   "base": "UIListBox",
-   "name": "UIFrameWnd",
+   "name": "UIListBox",
```

`bases_adjudications.json` 新增 `MainEquipUI` 条目 1 条（`verdict_by` 写明 `#133`；`ctor_evidence` = `sub_479300` 首调 `asm:179531 call sub_43DCD0`，自表 `0x56B820` 槽 1/3 与 UIListBox 同槽）。

### 1.3 两卡提交说明摘要

- **#133（rev4，done）**：`#133 R8-T4 MainEquipUI 落位完成`。只落 1 处 A 级 = bases UIFrameWnd@0→UIListBox@0 + bases_adjudications 条目；40 段全 C 不落；记录 4×99×12B 表冲突（`asm:179532–179576`，`mov [eax],0FFFFh / [eax+4]=0 / [eax+8]=0 / add eax,0Ch` 写满 0x168–0x13F8），ev_0052 open。
- **#134（rev6，done）**：`R8-T4（修正前置）`，同一 MainEquipUI，独立重跑整条门禁；结论同：唯一实质落位仍是 bases UIListBox@0 + 同一台账条目；40 段全 C 不落；记录表冲突沿用 ev_0052。

⇒ 两卡是**同一落位动作的两次执行/两次验证**，不是两次成员添加。

## §2 重复落位判据（逐条）

| 判据 | 结果 | 证据 |
|---|---|---|
| 同一 JSON 同偏移两条成员 | 否 | `known_members` 是 `dict`（键=偏移字符串），键唯一 ⇒ 同偏移不可能两条；`count 76` |
| 段重叠（成员区间相交） | 否，0 处 | 脚本按偏移排序、成员 end=offset+size，`overlaps 0`；首员 `0x48`、末员 `0x31bcc` |
| `binary_size` 两次间再变 | 否 | 209,008 三处一致（json / census / #132 oracle），`base_size` 72 |
| 成员总数与 oracle 段数不符（多出一份） | 否（口径误读） | oracle 40 是**洞段数**（census `holes` 40 段、10,148B），不是成员段数；76 员对 40 洞段是两个不同维度。按 #132 段表，40 洞段与 76 员可同时成立（#132 六列清单 40 行全 C） |

补充：`vtables[0].slots` 仍为 7 槽，未因两卡新增槽位；`methods` 29 条未变。

## §3 尺寸三证重算

1. **分配立即数全库唯一**：`grep -c "push    33070h" original/PAL3.exe.asm` = **1**。
2. **ctor 建链求和**：`MainEquipUI` ctor `sub_479300`（`asm:179511–179719`）按 #132 段表求和 = **209,008**；本次用 census 口径复核：`base 72 + 成员跨度 198,788 + 洞 10,148 = 209,008`（`209008−72−10148 = 198788`）。
3. **写界**：`asm:179972 mov [esi+3306Ch],eax`，+4 = `0x33070` = 209,008；全库无 `[esi+33070h]` 及以上的成员写点（`grep "33070h"` 仅分配点）。

⇒ 209,008 成立；注解与 oracle 一致。

## §4 census 前后逐笔归因

- 当前 `data/status/struct_holes_20261125.json`：`size 209008 / members 76 / holes 40 / hole_bytes 10148`。
- #134 归档 `data/status/archive/r8_t4_census_r134_20261127.json`：`size 209008 / base_size 72 / members 76 / holes 40 / 10,148B`，与当前逐段一致。
- 洞直方图：`8B×32 + 96B×2 + 112B + 896B×2 + 1,216B + 1,640B + 4,940B = 10,148B`（脚本可复算）。
- **变化量 = 0**：两卡都只改 `bases`/`vtables.base` 名称，不改成员偏移/类型/数量，census 洞面天然不变。
- 因此不存在"重复落位导致洞面变化"；#133/#134 的洞面读数（10,148/40）与 #130/#132 一致。

## §5 checker 与 L1

### 5.1 `check_class.py --all` 原样（本卡实跑）

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 12:08:13)
类                 oracle尺寸  注解sizeof  差额  成员数  oracle段数  census洞字节  判定
CCBRoleState       20568     20568     +0    69     21        6483       PASS (census陈旧(落位后未刷新)，洞面未核)
EquipUI            266260    266260    +0    55     39        -          待落位
LineupUI           162772    162772    +0    60     48        210        待落位
MainPropUI         219984    219984    +0    36     30        -          待落位
PropUI             28892     29056     +164  100    39        292        偏差需修 (尺寸差=+164)
SkillUI            101940    101940    +0    39     25        -          待落位
SwordUI            402824    402824    +0    106    39        536        待落位
UIScenePanel       14236     14236     +0    100    28        10418      PASS (census陈旧(落位后未刷新)，洞面未核)

汇总: 8 类 · PASS 2，偏差需修 1，待落位 5
RC=1
```

- `MainEquipUI` **不在 ORACLE 表内**（本卡对象未入表），因此 checker 不覆盖它；这是覆盖缺口，不是尺寸失败。
- RC=1 唯一来源 = `PropUI 28,892 vs 29,056(+164)`，与本卡无关。

### 5.2 `[metric]` 与 L1（#134 归档日志，`data/status/archive/r8_t4_match_r134_20261127.log`）

```
[164] [metric] L1 字节 8338 | 重定位覆盖字节 2292 (27.5%) | 被跳过且双侧不同的隐藏差异字节 1632 (19.6% 的 L1 字节 / 71.2% 的重定位字节)
[165] [metric] 重定位站点值核对：total=8682 ok=1991 mismatch=0 unresolved=6691
[166] [metric] 重定位目标核对（符号法）：total=8682 ok=99 mismatch=10 unresolved=13 unaligned=8109
[195] [L1 ratchet] previous 192 -> current 192
[196] [L1 ratchet] semantic: previous 11 -> current 11 (L1+sem: 203 -> 203)
[197] [L1 ratchet] population: previous matched=1140/1253 -> current matched=1140/1253
[198] [L1 ratchet] coverage: previous carrier.paired=92 -> current 92
```

三限定（引用 L1=192 时必须同时带上）：

1. **截断**：编译产物先截到原函数长度 `size` 再比，编译多出的尾字节不可见；
2. **重定位 don't-care**：每处重定位覆盖 4 字节即使双侧不同也计 match（本次覆盖 2,292B = 27.5%）；
3. **只覆盖可比符号**：population `matched=1140/1253`，非全库函数。

本卡没有可归因的 "提交前后"（两卡均无 commit），故以 #134 归档日志的 ratchet 行作前后对照：`previous 192 -> current 192`，population/覆盖率均同 ⇒ 无 L1 变化。

### 5.3 门禁日志

- #133：check `0 new errors + 34 frozen(advisory), 111 warnings — PASS`；loop `apply0/export0/codegen1/probe1`，S2 158/229；match 未 rebaseline。
- #134：check `0 new + 34 frozen + 110 warnings — PASS`（`r8_t4_check_r134:148`）；loop apply0/23.5s·export0/160.9s·codegen1/206.2s·probe1/91.6s、S2 158/229；match rc0、L1 192、未 rebaseline。

## §6 结论三档

- **无重复（可验收）**：成员表 76 员唯一、0 重叠、尺寸 209,008 未变、census 洞面 10,148/40 未变；工作树只有一份 `bases` 改名。
- 两卡的"重复"是**流程重复**：同一对象、同一落位动作被两卡各执行一次（#133 首次落位 + #134 修正前置重跑）。两卡产物等价、幂等，未产生脏数据；台账条目只有一条。
- 建议（不执行）：PMO 将 #133/#134 合并为一条落位记录（保留 #134 的门禁日志作终版证据）；后续同一对象只发一张落位卡，另发只读核对卡。

## §7 检查点（供验收逐条对）

1. 双卡 commit 对账：已给 `git log --all`（无 R8-T4 commit）与工作树 diff（仅 bases 两字段）。
2. 重复判据四项：逐条给结果+证据（§2 表）；同偏移/段重叠为 0。
3. 尺寸三证：push 唯一=1、ctor 求和 209,008（base72+span198,788+holes10,148）、写界 0x3306C+4。
4. census 前后：当前与 r134 归档逐段一致，变化 0；直方图求和 10,148。
5. checker 原样+RC：已贴全表，RC=1 仅 PropUI+164；MainEquipUI 未入表=覆盖缺口。
6. L1/metric 三限定：已贴 metric 与 ratchet 行，明确截断/重定位/可比符号三条。
7. 只读自证：本卡仅新增本报告；未改 annotation、未跑管线。

## §8 只读自证

```
$ git status --short -- docs/audit/
?? docs/audit/2026-11-27-r8-t4-double-landing-check.md

$ git status --short -- data/annotations/structs/MainEquipUI.json data/status/bases_adjudications.json
 M data/annotations/structs/MainEquipUI.json
 M data/status/bases_adjudications.json
```

两个 `M` 是 #133/#134 的落位改动（本卡未写入）；本卡未改 `data/`、未运行 `pipeline/cli.py` 任何子命令。

## §9 未决

1. #133/#134 均无 commit：本报告只能核对工作树终态与两卡提交说明，无法做 commit-to-commit 的差异对账（需 PMO 补提交或在卡内声明"不 commit"惯例）。
2. `MainEquipUI` 未进 `check_class.py` ORACLE 表：checker 不覆盖本对象；建议与 #126 rev2 同批补入（另卡）。
3. 记录表冲突（ev_0052）仍未决：ctor 4×99×12B 写满 0x168–0x13F8 与 `UIStatic@0x168` 152B 不能同真；属 #132/#130 已登记事项，本卡不重复裁决。
