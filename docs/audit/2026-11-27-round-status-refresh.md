# 轮次状态刷新：R6/R7 交付后的对外读数与状态表（2026-11-27）

> 卡号 `#53 / tsk_01M8CKXRVSSYKE1Y653G2Y`。只读项全部当场实跑（时点见§1），洞面只读最新 census、**未重跑**；除 `README.md` 与本报告外未改任何文件。取数期间有 QA 在跑 `cli.py loop`（§1 现场），引用的都是**已完成阶段**的产物。
>
> **返工修正（rev6，2026-11-27 03:2x，按白砚 Thread seq5 两条）**：
> ① **L1 口径与事实不符**（checklist③）：原写「基线 189、git 无变更、192 未写入基线」是错的——03:12 那次 match 结束时 `compare_pal3.py` 已默认把工作树 `s4_baseline.json` 的 `stats.match_L1` 写成 **192**（文件 M、mtime **03:16:12**；`stats` 为 192/1154/1265/826；`status` 也打印「棘轮=192」），只有 `rebaseline` 锚块仍停 R2 的 189。本版把 §0-2、§3 表（拆成锚定 / 工作树 stats / 最近实跑三档）、§6「改后」、§7-1、§8 全部改成三档写法，README L1 行同步。
> ② **§5 状态表缺交付物路径**（checklist④）：已在表后补「交付物路径（按行对应）」清单，R6-T1/T2、R7 底稿六类、R7 灰区、R7 落位（未开卡）逐行给路径。
>
> 上一版（rev5）另修过两处自查项：§0 未决条数由 5 改引用 §7 全 10 条；报告行数统一以 `wc -l` 为准。

## §0 五分钟结论

1. **S2 = 159/230 单元 ok**（fail 71），**总错误 622**；`probe_census` 生成时间 `2026-11-27T03:09:45`。
   分母 229→230 已查明：生成树新增 `pal3/src/Misc/ScreenEffectRingNode.cpp`（R4 拆分 `ac3799b43` 的产物），**不是普查漏算**。
2. **L1：锚定 189 / 工作树 stats 与最近干净 match 均 192**。锚定值（HEAD 的 `stats.match_L1` 与 `rebaseline` 记录）仍是 R2 的 189；工作树 `s4_baseline.json` 已被 03:12 那次 match 默认写入 `stats.match_L1=192`（文件 M、mtime 03:16:12），`status` 也据此打印「棘轮=192」，但 `rebaseline` 锚块未动。192 本身出自 03:12:24 那次 match（`matched 1154/1265`、partial 826、semantic 13、compile-skip 0）；工具自警「可比总体已变化（1259→1265 符号）⇒ 两次不可直接比较」，且**锚定记录仍是 189、未显式 rebaseline**。对外只能写「锚定 189 · 工作树 stats/最近实跑 192（总体 +6 符号，锚未更新）」。
3. **check：0 new errors + 37 frozen(advisory) + 110 warnings — PASS**（03:12:12）。
4. **洞面：200 类 / 1073 洞 / 820,536 B**（census mtime 02:50:45，sha256 前 16 `3dcb83141cf25802`）。比 R5 快照（200/1120/867,548）**−47,012 B / −47 洞**：UITitle_JDHY −19,388（#23）、UIGameFrm −27,660（#31）、ScreenEffect 族净 +36（`ac3799b43` 拆分：RingNode +64、Mgr/Node/CEff/UI3D −28）。前两笔**仍在工作树、未提交**。
5. **README 已刷新**：当前读数由 2026-11-26 口径（S2 158/229·630、L1 188、check 0+36+139、洞 875,232 B）改为本轮实测；旧值保留一行备追溯；轮次表由「R1–R5 完成 · R6 挂账」扩为「R1–R7」，R6 补两笔落位、R7 补四类 oracle 与执行清单状态。
6. **未决共 10 条，全文见 §7**。前七条为读数类：192 是否更新 `rebaseline` 锚（锚仍 189、工作树 stats 已被 match 写成 192，需 Human 批）、两份 S2 基线互相矛盾（`compile_baseline` 159/233 vs `baselines/latest` 900/995）、R6 两笔类改动未提交、#52 PropUI 落位被 #35（SaleUI 残留，in_progress）阻塞、SkillUI oracle 已出（#28）但未落位（#50 in_progress）、03:12 match 并发需干净复跑、census 缺 `generated_at`；第 8–10 条为 QA 清单点名项：僵尸卡 #3/#6、SwordUI 归属依赖 402,824 B 类身份、三项待 Human 批（L-VAR 引脚 / cls_43dfc0 建档 / 538 员批次）。

## §1 取数时点与现场

| 项 | 时点（2026-11-27） | 命令/产物 | 现场 |
|---|---|---|---|
| 管线状态预检 | 03:11:54 | `python3 pipeline/cli.py status` | 03:03:45 起的一轮 QA loop 已于 03:11:02 结束；03:11 又起一轮（含 match） |
| 门禁 | 03:12:12 | `python3 pipeline/cli.py check` | 同上 |
| L1 | 03:12:24（match 日志） | `pipeline/_logs/loop_match.log` | 03:04 启动的 `timeout 600 … cli.py match`（PID 1002478）在取数时仍在跑 ⇒ 并发，见§3 |
| 提交历史 | 03:04 左右 | `git log -5 --oneline` | HEAD = `aa894e694` |
| 工作树 | 03:12 左右 | `git status --short` | 100 行（23 M / 75 ??）+ 2 个 submodule `m` |
| 洞面 census | 产物 02:50:45 | `data/status/struct_holes_20261125.json` | 只读，未重跑；无 `generated_at` 字段，**以 mtime 为生成时间** |

`git log -5`：

```
aa894e694 docs(archive): R5/R6 交接与轮次归档
ac3799b43 annotations(r4): split ScreenEffectRingNode from ScreenEffectMgr chimera (#19)
2a2f9b419 fix(codegen): base_size 投影 + 数组衰减（#6/#8）
9f4436c2b annotations(r5): SaleUI 补 3 员（#22 复核后）
5b15fc482 docs(r5): SaleUI 首版交接与对抗复核简报
```

`status` 关键输出（原样摘录）：

```
当前普查（data/status/probe_census.json）：
  S2 159/230 · 总错误 622 · 2026-11-27T03:09:45
s4_baseline.json           L1 棘轮=189（pipeline/compare_pal3.py）
⇒ ❌ 两份 S2 基线互相矛盾（159/233 vs 900/995）
```

`check` 关键输出：

```
0 new errors + 37 frozen(advisory), 110 warnings — PASS
[MemberExtent] advisory：越界 1 个（scVARIANT_data: binary_size=4 但成员末端=5，as_float@1）
[D] FAIL（根因前置）：注解有 vtables 但生成头 +0x0 不是 vptr 的类 3 个
```

## §2 S2 / 总错误 / check 三分账

| 指标 | 本轮实测 | 上一份对外值（#19，22:46 口径） | 差 | 归因 |
|---|---|---|---|---|
| S2 ok/总单元 | **159/230** | 158/229 | +1 单元 ok，分母 +1 | 新增 `ScreenEffectRingNode.cpp`（ok）；UIGameFrm 仍 fail（9 错）、UITitle_JDHY 仍 fail（1 错），失败单元集合未变 |
| 总错误 | **622** | 630 | −8 | 逐单元对账（22:10 归档 census → 本轮）：UIGameFrm 12→9、UITitle_JDHY 6→1（合计 −8），RingNode 新单元 0；与 check「0 new」一致 |
| check | **0 new + 37 frozen + 110 warnings** | 0 new + 36 frozen + 139 warnings | frozen +1、warnings −29 | warnings 汇总口径随语料/注解变化；本卡只引汇总行，不逐族下结论 |
| 洞面 | **820,536 B / 1073 洞 / 200 类** | 875,232 B / 1123 洞 / 201 类 | −54,696 B / −50 洞 | 与 R5 快照差 −47,012（§4），其余为 22:13→23:36 已归因的 SaleUI 归零（−7,684） |

> 说明：`#19` 的 875,232 是 22:12 归档口径；本轮与「上一份可逐类对比的完整快照」是 R5 的 867,548（§4）。两个差口径不要混用。

## §3 L1 三段口径

| 口径 | 值 | 出处/时点 | 能不能对外当「当前 L1」 |
|---|---|---|---|
| **锚定记录（HEAD / `rebaseline`）** | **189** | `git show HEAD:data/status/s4_baseline.json` 的 `stats.match_L1=189`；`rebaseline` 记录仍是 R2 `2026-11-26T14:17:46`（cur 189） | 只能写「锚定 189」 |
| **工作树基线文件（stats）** | **192** | `data/status/s4_baseline.json` 工作树 **M**、mtime **2026-11-27 03:16:12**、`stats.match_L1=192` / matched 1154 / symbols 1265 / partial 826 —— 03:12 那次 match 结束时 `compare_pal3.py` 已默认把 stats 写为 192（只写 stats，没动 rebaseline 锚块）；`cli.py status` 当场打印「s4_baseline.json L1 棘轮=192」 | 写「s4_baseline stats 已被 match 写入 192；锚未更新」 |
| **最近干净 match 实跑** | **192** | `pipeline/_logs/loop_match.log` 03:12:24：`matched 1154/1265 symbols | L1 192 | partial 826 | compile-skip 0`；semantic 13、coverage 94 | 写「最近实跑 192」，并注明总体变化、锚未更新 |
| 上一轮不可比读数 | 38 / 34 | 22:20 / 23:07（可比总体蒸发，见 #33 对账） | **不可**当退化或改善 |

- 工具自警原文：`⚠️ 可比总体已变化 ⇒ 两次 L1 不可直接比较；若确认可接受，用 cli.py match --rebaseline "<理由>" 显式重新对齐`。
- 按 #33 的判据：符号 1259→1265、matched 1152→1154、coverage 93→94 属**同量级**（+6 符号可归因到 R6 两笔落位的类进入对拍），因此**不是**「可比域塌缩」；但既然工具标了总体变化，对外就**不**把 192 直接写成「L1 已到 192」，也不自动重锚。
- 并发说明：03:12 那次 match 与 03:04 启动的另一条 `timeout 600 … match`（PID 1002478）重叠；该次 `compile-skip 0`、population 与上一次对齐，读数可用，但建议收口时用无并发的干净 run 复核一次。
- `data/status/s4_diff_detail.json`（02:57:08）尾部仍是 `l1 189`、823 partial rows /150 units ⇒ 它是 02:57 那次（189）的明细，**不是** 03:12 的 192 明细；引用时别混。

## §4 洞面 census 与差额归因

**最新 census**：`data/status/struct_holes_20261125.json`，mtime **2026-11-27 02:50:45**，84,671 B，sha256 前 16 `3dcb83141cf25802`，`_meta.rule=v3`（对齐感知+四修）：`classes_with_holes=200`、`total_holes=1073`、`total_hole_bytes=820,536`、`unresolved_type_members=6`、`vptr_exempt_classes=58`、`overlay_twin_bytes=919,151`。

**与上一份可逐类对比的快照**（`docs/handoff/r5-20261126/struct_holes_r5_20261126.json`，23:36，sha 前 16 `4da7a2be8321e976`，200/1120/867,548）：

| 类 | R5 快照 洞字节 | 本轮 洞字节 | Δ | 归因 |
|---|---|---|---|---|
| UITitle_JDHY | 19,396（14 洞） | **8**（1 洞） | −19,388 | #23 R6-T1 落位（size 377,700→290,488），**工作树未提交** |
| UIGameFrm | 27,916（37 洞） | **256**（5 洞） | −27,660 | #31 R6-T2 落位（子对象链落位），**工作树未提交** |
| ScreenEffectRingNode | 0（无此类） | **64**（2 洞） | +64 | `ac3799b43` 从 ScreenEffectMgr 拆出的新类（size 363,968） |
| ScreenEffectMgr | 20（3 洞） | **4**（1 洞） | −16 | 同提交（size→152） |
| CEffGroupNode | 4（1 洞） | **0** | −4 | 同提交 |
| ScreenEffectNode | 124 | **120** | −4 | 同提交 |
| UI3DModelNode | 68（2 洞） | **64**（1 洞） | −4 | 同提交 |
| **合计** | 867,548 | **820,536** | **−47,012 / −47 洞** | −19,388−27,660+64−16−4−4−4 = −47,012 ✓ |

**关于「上一份」的口径**：`git show HEAD:data/status/struct_holes_20261125.json` = **201/1142/1,275,908**，那是 #4 在 20:56 引用的 19:14 值，此后该文件**从未提交刷新**；把它当「上一份」会得出「−455,372 B」的错误结论。本报告用 R5 快照（23:36）作基线。

## §5 轮次状态表（R1–R7）

| 轮次 | 内容 | 提交 | 结果（洞面，B） | 真 sizeof / 验收卡 |
|---|---|---|---|---|
| R1 | CCBCamControl 池区全域闭合（+SkillUI 退赔） | `ed73fd85e` | 357,092→**12** | 430,256 / #?（历史轮，卡号未在本轮看板内） |
| R2 | EquipUI 尾区九数组落位（+RoleStatePanel 七模块指针） | `cf70c0b48` | 168,244→**15,960** | 266,260 / #41 oracle |
| R3 | RoleStatePanel 40 员落位 | `ac9c67673` | 156,433→**556** | 176,256 / 历史轮 |
| R3.5 | `m_unk_<offset>` 统一形 42 员 | `22417d35d` | —（实迁 2 类：RSP 40 + EquipUI 2） | — |
| R4 | 0x4A2150 丢失归因 + ScreenEffectMgr 重建/拆分 | `e4378a1c4` + `ac3799b43` | Mgr 363,820→**4**；RingNode 新类 **64** | Mgr 152 / #19（拆分卡） |
| R5 | SaleUI 池证据落位（首版） | `7f9d6a636`/`b6f6b9385`/`e5cd8a187`/`9f4436c2b` | 44,560→**0**（7,684→0 由 9f4436c2b 清） | 105,912 / #9、#22 复核 |
| **R6-T1** | UITitle_JDHY 落位（Note_Item[36]@0x262C8、6×152 容器） | 工作树（未提交） | **19,396→8** | **290,488** / **#23 done** |
| **R6-T2** | UIGameFrm 子对象链落位（37 段） | 工作树（未提交） | **27,916→256** | 28,268（注解值；无分配点，下界 0x6E1C、尾 80B 估算）/ **#31 done** |
| R6 oracle 群 | SkillUI 99,428B 全洞裁定（未落位） | — | 99,428 保持 | 101,940 / #28 done（落位在 #50，in_progress） |
| **R7 底稿** | PropUI/MainPropUI/EquipUI/LineupUI 四类 oracle + 语义 + 共用层 + 命名 + 执行清单 | — | 四类洞未动：**18,652 / 16,896 / 15,960 / 13,928** | **28,892 / 219,984 / 266,260 / 162,772**；#36/#39/#41/#42、#37/#40/#43/#44、#38、#47、#48/#51 全 done |
| **R7 落位** | PropUI 落位 | — | 待开 | **#52 pending**，blockedBy **#35**（SaleUI 残留 7,684B，in_progress） |
| R7 灰区 | SwordUI 归属裁决：并入 SwordUI（402,824），不新建不删 | — | 12,700 保持（未落位） | **402,824** / #49 done |

**交付物路径（按上表逐行对应，卡号 ↔ 路径）**

- R1 → `data/annotations/structs/CCBCamControl.json`（实施产物；本轮未复核其提交态）
- R2 → `data/annotations/structs/EquipUI.json`、`data/annotations/structs/RoleStatePanel.json`
- R3 → `data/annotations/structs/RoleStatePanel.json`
- R3.5 → 同两文件（`RoleStatePanel.json` 40 员 + `EquipUI.json` 2 员改名）
- R4 → `data/annotations/structs/ScreenEffectMgr.json`、`data/annotations/structs/ScreenEffectRingNode.json`、`docs/handoff/2026-11-26-r4-attribution-0x4a2150-lost.md`
- R5 → `data/annotations/structs/SaleUI.json`、`data/annotations/structs/SaleUI_SortData.json`、`docs/handoff/r5-20261126/`（含 `SaleUI.final.json`、`selfcheck.md`、`struct_holes_r5_20261126.json`）
- R6-T1（#23）→ `data/annotations/structs/UITitle_JDHY.json` + `docs/specs/2026-11-27-r6-t1-uititle-jdhy-placement.md`
- R6-T2（#31）→ `data/annotations/structs/UIGameFrm.json` + `data/annotations/functions/` + `docs/specs/2026-11-27-r6-t2-uigamefrm-placement.md`
- R6 oracle 群（#25–#32）→ `docs/audit/2026-11-27-skillui-expectation-baseline.md`（#28）、`docs/audit/2026-11-27-r6-residual-census.md`（#29）、`docs/ui-inventory/2026-11-26-skillui-ui-inventory.md`（#20）、`docs/audit/2026-11-27-ccctdata-430k-hole-census.md`（#46）
- R7 底稿 → oracle 四份：`docs/audit/2026-11-27-propui-expectation-baseline.md`、`…-mainpropui-…`、`…-equipui-…`、`…-lineupui-…`；语义四份：`docs/ui-inventory/2026-11-27-{propui,mainpropui,equipui,lineupui}-span-ui-semantics.md`（#37/#40/#43/#44）；共用层 `docs/ui-inventory/2026-11-27-communal-build-ownership.md`（#38）；执行清单 `docs/audit/2026-11-27-propui-placement-exec-plan.md`（#48）与 `docs/audit/2026-11-27-r7-placement-exec-plans.md`（#51）
- R7 落位（#52）→ **未开卡，无交付物**（blockedBy #35）
- R7 灰区（#49）→ `docs/audit/2026-11-27-402824-identity.md`

> 「已落位」与「仅底稿」严格分开：本轮洞面下降只来自 R6-T1/T2；R7 四类全部**尚未落位**，#52 是第一个实施卡。

## §6 README 前后对照

**改前（2026-11-26 口径，保留一行备追溯）**：S2 158/229（630）· L1 棘轮 189/实跑 188 · check 0 new + 36 frozen + 139 warnings · 洞 201 类/1123 洞/875,232 B。

**改后（2026-11-27 本轮口径）**：S2 159/230（fail 71、622，03:09:45）· L1 锚定 189 / 工作树 stats 与最近实跑 192（工作树文件 M、mtime 03:16:12，锚未更新）· check 0 new + 37 frozen + 110 warnings（03:12:12）· 洞 200 类/1073 洞/820,536 B（02:50:45）。

**改后轮次表标题**：`## 轮次状态（R1–R7：R6-T1/T2 已落位未提交 · R7 四类底稿齐 · PropUI 落位待开）`；R6/R7 行按§5 写入，卡号与验收状态随行。

## §7 未决与建议

1. **L1 192 是否更新锚**：`rebaseline` 锚仍 189，工作树 `stats.match_L1` 已被 03:12 match 写成 192（文件 M、mtime 03:16:12）。把锚也更新到 192 需 Human 批准，并说明「+6 符号来自 R6 两笔落位」；本卡不自行 rebaseline。
2. **两份 S2 基线矛盾**（`compile_baseline` 159/233 vs `baselines/latest` 900/995）：README 与报告均避开这两个文件、只引本次 `probe_census`；建议单开工具改进卡统一口径。
3. **R6 两笔类改动未提交**（`UITitle_JDHY.json`、`UIGameFrm.json` 在工作树）：洞面下降对外可见但不可追溯到提交；建议尽快由实施卡收口提交。
4. **#52 被 #35 阻塞**：R7 第一个落位卡要等 SaleUI 残留（7,684B）收口；不是欠账，是排序。
5. **SkillUI 未落位**：oracle（#28）已定「53 员不可信、4 洞 99,428B」，移植方案 #50 in_progress。
6. **03:12 match 与另一条 match 并发**：建议收口时补一次无并发干净 run 复核 192。
7. 洞面 census 无 `generated_at` 字段：本报告以 mtime 为生成时间，建议普查工具补该字段（与 #33 的「日志带时间戳」同族）。
8. **僵尸卡**：`#3`（R5 三类旧卡）与 `#6`（SaleUI 旧卡，已被 #9 取代）长期 `pending`；看板工具没有「作废/关闭」动作，无法自行收口。建议 PMO 统一清理，否则「pending 数」指标不可信。
9. **SwordUI 归属依赖 402,824 B 类身份**：#49 的结论「并入 SwordUI、不新建不删」建立在「表 `0x56F29C` 唯一写者是 ctor `0x4A6F10`、对象存 `RoleStatePanel+0x2AFC8`、真 sizeof 402,824」三证之上；若后续该对象身份被推翻（例如表归属改判），SwordUI 的 bases/尺寸与 7 条下游动作需一并回退。实施卡开卡前应把这条作为前置假设写明。
10. **三项待 Human 批**（均已有决策包，未执行）：①**L-VAR 引脚**——数据卡 #2 已证「只改声明行」不可行（C2440 与两笔 dword 清零不可兼得），最小替代是赋值行 cast（字节中性），见 `docs/audit/2026-11-26-pending-decisions-packet.md`；②**cls_43dfc0 建档**——1208 B 类 35+3 个方法挂在 72 B 的 UIListBox 名下，建议首版只建结构体（1208/size+bases/字段图，0 方法迁移），见同报告；③**538 员 m_unk_ 批**——「538」无产物来源已作废，当前树真值 91 条/3 类（HEAD 42 条/2 类），分批与门禁见 `docs/audit/2026-11-26-munk-batch-decision-packet.md`。

## §8 约束自证

- 写面：仅 `README.md`（本轮读数+轮次表）与本报告；`git status --short` 中本卡新增只有这两个文件。其余 M/?? 为并发卡（`data/annotations/structs/*`、`data/status/*`、`pipeline/_logs/*` 等）。
- 未跑 `cli.py loop`、未重跑 census、未改 annotation/生成树；`status`/`check`/`git` 全部只读。**未主动改基线**，但所引用的 03:12 match 已把 `s4_baseline.json` 的 `stats` 写为 192（工作树 M、mtime 03:16:12；`rebaseline` 锚未动）。
- 洞面数字取自已落盘 census（02:50:45），未因本轮动作重算。
