# #156 落位前基线快照（UICoverFrm）

- 卡：`tsk_01M8ESJWEWQSMMXZ3MRV7V`（写面 `docs/audit/`；只读）
- 快照时点：**2026-11-27 23:22:40 – 23:23:05（+0800）**
- 重要前提：快照时 #156 的管线**正在跑**（PID 190380/190469/190470，`codegen all` 已跑 2 分 46 秒）；UICoverFrm 注解文件已于 **23:01:40** 被改写（12,956/12 员），census 仍是 **21:40:30** 的落位前版本。因此本报告把「census 口径的落位前」与「注解工作树的当前态」**分列**，不把二者混为一个时点。

## §0 三份基线读数（各带命令与时点）

### 0.1 HEAD

```
$ git rev-parse --short HEAD
295248ca8
$ git log -1 --format='%H %ad' --date=iso
295248ca8531ef52e52c5ea55a6bcaad5bdb800d 2026-11-27 22:55:53 +0800
```

### 0.2 check（23:22:40 实跑）

```
$ python3 pipeline/cli.py check >/tmp/check162.log 2>&1; echo $?
0
$ grep -n "0 new errors" /tmp/check162.log
153:0 new errors + 34 frozen(advisory), 115 warnings — PASS
```

- **0 new / 34 frozen / 115 warnings / PASS / exit 0**。
- 与卡面写的「111 warnings」差 **+4**。这是本次实跑的原文，不按卡面改数；差异未归因（可能来自 20:00 后 UITitle/UICoverFrm 等改动或检查器规则变化），落位后对 check 只比「0 new 与 frozen 条数」，warnings 数作为独立读数记录。

### 0.3 probe_census（S2）

```
$ stat -c '%y' data/status/probe_census.json
2026-11-27 23:20:10.519589586 +0800
$ python3 -c "import json;d=json.load(open('data/status/probe_census.json'));print(d['generated_at']);print(d['s2'])"
2026-11-27T23:19:49
{'total': 229, 'ok': 0, 'fail_own': 66, 'fail_imported_only': 163, ...}
```

- **S2 = 0/229（ok 0，fail_own 66，fail_imported_only 163）**，`generated_at=2026-11-27T23:19:49`。
- ⚠️ 这是 **codegen 中途**的瞬时读数（codegen 23:20:18 才启动），**不是可用的 S2 基线**；落位后不能拿它比较。
- 落位前最后一次稳定 S2 读数：**158/229**（#133/#134 各自 loop 的 probe 结果，见 `data/status/r133_*`/`r134_*` 提交说明；本卡未重跑 probe 去制造新的稳定值——管线正被 #156 占用）。

### 0.4 L1（棘轮值与最近 match 实跑值分开）

```
$ stat -c '%y' data/status/s4_baseline.json
2026-11-27 23:16:44.040711691 +0800
$ python3 -c "import json;b=json.load(open('data/status/s4_baseline.json'));print(b['stats'])"
{'symbols': 1278, 'matched': 1161, 'unmatched': 256, 'match_L1': 196,
 'match_L1_semantic': 11, 'partial': 827, 'unresolved_synth': 138,
 'l1_bytes': 8438, 'l1_hidden_reloc_bytes': 1657,
 'l1_reloc_covered_bytes': 2328, 'reloc_total': 8767, ...}
```

- **s4_baseline 记录（23:16:44 写入）：match_L1=196**，matched 1161/1265，partial 827，l1_bytes 8438，重定位覆盖 2328B，隐藏差异 1657B。
- **落位前参考值：192**（#131/#136 的 match 实跑，matched 1140/1253，L1 字节 8338 / 重定位 2292 / 隐藏 1632）。
- 两者不可直接比较：population 已从 1140/1253 变为 1161/1265，且 23:16:44 的写入发生在 #156 开工之后（#156 的 annotation 23:01 已落）。**落位后归因请以「后值 vs 196」为同管线后值对照，以「后值 vs 192」只作方向参考，并写明 population 变化。**
- 三限定（引用 L1 必带）：①编译产物被截到原函数长度再比，尾部不可见；②截断后长度必须相等；③每处重定位 4 字节按 don't-care 计。s4 的 l1_bytes=8438 是 L1 函数的字节总量，隐藏差异 1657B≈19.6%。

## §1 UICoverFrm 专属基线

### 1.1 两个口径（关键）

| 口径 | 来源与 mtime | size | 成员 | 基类 | 洞 |
|---|---|---|---|---|---|
| **落位前（census）** | `data/status/struct_holes_20261125.json`，**21:40:30** | 14,952 | 51 | UIFrameWnd | **20 段 / 2,932B** |
| **当前注解（工作树）** | `data/annotations/structs/UICoverFrm.json`，**23:01:40**（#156 已改写） | **12,956** | **12** | **UIListBox@0** | 本卡未重算 |

- 卡面要求「binary_size=14,952、成员数、census 20 段/2,932B」——这是 **21:40 的 census 口径**。该文件已在 **23:24 被 #156 重跑覆盖**（现为 12,956/12/4 段/1,072B），21:40 版本只存在于提交 **`d80ef40fe`** 的历史版本里；复现用 `git show d80ef40fe:data/status/struct_holes_20261125.json`（QA 已实读核对：14,952/51/2,932B/20 段）。**注解当前已是 12,956/12 员**，所以「落位前」只能以这个历史 census 快照为准，不能以当前 json 或当前 census 为准。
- 落位后的正确比较对象：census 的 14,952/51/20 段 → 新 census 的 12,956/12 与真布局 6 段 pad/297B（#155 报告）。

### 1.2 census 20 段逐段（偏移 / 长度）

取自 `git show d80ef40fe:data/status/struct_holes_20261125.json` 的 `classes[cls=UICoverFrm].holes`（[start,end,len]；当前工作树文件已被 #156 于 23:24 覆盖，不含此 20 段）：

| # | start | end | len |
|---|---|---|---|
| 1 | 0x1f0 | 0x1f8 | 8 |
| 2 | 0x1150 | 0x11c8 | 120 |
| 3 | 0x15c4 | 0x1600 | 60 |
| 4 | 0x19fc | 0x1a38 | 60 |
| 5 | 0x2164 | 0x21d0 | 108 |
| 6 | 0x2268 | 0x2270 | 8 |
| 7 | 0x2308 | 0x2310 | 8 |
| 8 | 0x23a8 | 0x23b0 | 8 |
| 9 | 0x2448 | 0x2450 | 8 |
| 10 | 0x2518 | 0x2520 | 8 |
| 11 | 0x25e0 | 0x25e8 | 8 |
| 12 | 0x300c | 0x3290 | 644 |
| 13 | 0x3298 | 0x3299 | 1 |
| 14 | 0x32a1 | 0x3648 | 935 |
| 15 | 0x3650 | 0x36e8 | 152 |
| 16 | 0x36f0 | 0x36f4 | 4 |
| 17 | 0x3744 | 0x3798 | 84 |
| 18 | 0x379c | 0x38d0 | 308 |
| 19 | 0x38d4 | 0x3908 | 52 |
| 20 | 0x390c | 0x3a68 | 348 |

- 求和：8+120+60+60+108+8+8+8+8+8+8+644+1+935+152+4+84+308+52+348 = **2,932**，与 census `hole_bytes` 一致。
- 其中 **1–13 段（1,049B）在真对象内**、**14–20 段（1,883B）越出 12,956B 真尺寸**（#155 §3/#4 已逐段定性；本报告只做基线，不重判）。

### 1.3 注解当前态（23:01:40，#156 已改）

```
size 12956  members 12  bases [{'name': 'UIListBox', 'offset': 0}]
```

- 该文件是 `M`（工作树），HEAD 里仍是旧值；census 仍是 21:40 的落位前值。落位后 census 需要重跑，才能把「2,932B→297B」这条下降钉住。

## §2 全库洞基线（与 #138 对账）

```
$ python3 - <<'EOF'
c=json.load(open('data/status/struct_holes_20261125.json'))
print(c['_meta']); print(len(c['classes']), sum(x['hole_bytes'] for x in c['classes']), sum(x['total_holes'] for x in c['classes']))
EOF
{'classes_with_holes': 196, 'total_hole_bytes': 205775, 'total_holes': 910, ...}
196 205775 910
```

- census **21:40:30 历史版本**（`git show d80ef40fe:data/status/struct_holes_20261125.json`；当前文件 23:24 已被 #156 重跑覆盖）：**196 类 / 910 洞 / 205,775B**。
- 与 #138 残洞台账的差异：#138 给的「当前重算」是 **215,052B 残洞**（其口径为「已建模175,228 + 残洞215,052 + interim430,256 = 820,536」）。本快照比它少 **9,277B**；两次不是同一时点（#138 之后 UITitle 已落位、其他类也有改动），且 UICoverFrm 尚未落位。**不在本卡把差额硬归因**；落位后统一用同一份 census 复算，再按四类判据拆分。
- **interim 单列**：`CCCTData` 430,256B（#89 的 interim 视图）**不并入**上面的 205,775B；它是「已知未建模、用法已定性」的暂记面，不是已建模。
- overlay 孪生 919,151B（`overlay_twin_bytes`）单独记账，不属普通洞面。

## §3 工作树基线

```
$ git status --short | wc -l
344
$ git status --short | grep -c '^ M'
44
```

前 20 行：

```
 M README.md
 M data/annotations/structs/CCBCamControl.json
 M data/annotations/structs/CCBRoleState.json
 M data/annotations/structs/CCBStageCam.json
 M data/annotations/structs/CCBUIPanel.json
 M data/annotations/structs/EquipUI.json
 M data/annotations/structs/LineupUI.json
 M data/annotations/structs/MainEquipUI.json
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/Scene.json
 M data/annotations/structs/SkillUI.json
 M data/annotations/structs/StateUI.json
 M data/annotations/structs/SwordUI.json
 M data/annotations/structs/UICoverFrm.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UIScenePanel.json
 M data/annotations/structs/UITitle_JDHY.json
 M data/status/adjudication_queue.json
```

- **344 行状态，其中 44 个 `M`**（其余为 `??` 未跟踪，含 `tools/r7_check/`、多份 docs 报告）。
- 本快照的 UICoverFrm `M` 是 #156 在 23:01:40 所写；`probe_census.json`/`s4_baseline.json` 是 23:19/23:16 的管线产物，均在 #156 管线运行中刷新。

## §4 落位后四类归因判据（每条一个可执行动作）

| 类别 | 可执行判别动作 | 预期信号 |
|---|---|---|
| **真建模** | 对同一 census 文件，比较 UICoverFrm 条目：`size` 12,956、`members` 12、`hole_bytes` 297、`total_holes` 6；再跑 `census_struct_holes.py` 复算逐段=6 | 洞 2,932→297（−2,635B），且新成员有 A/B 级证据指针（#155 清单） |
| **改名搬家** | `git diff` UICoverFrm.json：只允许 `known_members` 名称/类型/偏移变化，`binary_size` 一致；census 洞字节不变 | 洞字节不变，仅成员名单变化 ⇒ 不算进展 |
| **错尺寸重算** | 若 census 报的 size 仍 14,952 或洞=2,932，说明 census 未重跑/视野未更新；先看 census mtime 是否晚于 UICoverFrm.json mtime | mtime 旧 ⇒ 全部下降/上升都不可信，必须重跑 |
| **删除成员** | `git diff` 中 `known_members` 减少，且新 size 变小；检查被删成员是否在 `pal3/src` 有访问点 | 有访问点 ⇒ 删错/视图假洞，不能算真建模 |

## §5 只读自证

- 本卡只新增 `?? docs/audit/2026-11-27-uicoverfrm-prebaseline.md`；未改 `data/annotations/`、`data/status/`、`pal3/src/`。
- 实跑只读命令：`git rev-parse/status/log`、`pipeline/cli.py check`（rc0）、读取 `probe_census.json`/`s4_baseline.json`/`struct_holes_20261125.json`；未跑 apply/export/codegen/probe/match/census 写盘项。
- 快照时 #156 的 `codegen all` 正在跑（PID 190380/190469/190470），`probe_census` 是中途值；本报告已显式标注，不把它当稳定 S2 基线。
