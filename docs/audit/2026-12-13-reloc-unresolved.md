# `reloc_unresolved` 完整归因（#722）

- 任务：`tsk_01M9QM8VNPW1397GJA6M7D`；只读，交付本文件与 `data/status/reloc_unresolved_buckets.json`。
- 结论：旧口径 `reloc_unresolved` 为 **31,335**，其中 **30,966（98.8%）是 partial 布局位移的伴生读数**、**302（1.0%）是 `__except_list` 的 0 目标口径**、**67（0.2%）是快照/`compile_skip` 差**。**新 target-aware 口径另有 39 条真实目标残差**（`sub_*` 目标，annotation/IDB 可解）；不能把 31,335 全算成缺实体。

## 1. 人口与快照（先说清 31,468 与 31,335）

本次分析期间 `s4_baseline.json` 被并发刷新，claim 时（19:44）统计是 `reloc_total=38,414 / reloc_ok=6,946 / unresolved=31,468`；20:16 之后当前文件是 `38,270 / 6,935 / 31,335`。本报告使用**当前 31,335**，并把 31,468 保留为历史对账，避免把任务标题的数字冒充当前树读数。

为避免继续被并发写覆盖，分析固定了一份不可变快照，后续所有数字都从该快照/重编对象读出：

```bash
cp data/status/s4_baseline.json /tmp/s4_baseline_722.json
cp data/status/s4_diff_detail.json /tmp/s4_diff_detail_722.json
stat -c '%y %s' /tmp/s4_baseline_722.json
sha256sum /tmp/s4_baseline_722.json
```

快照：`/tmp/s4_baseline_722.json`，mtime **2026-12-13T20:32:52+08:00**，sha256 **`1e3e47192043f01aa247ce41a969b67ae5a0bb6ef0154066714576c8e3af05b0`**；`s4_baseline.json` **没有 generated_at 字段**，因此用文件 mtime + sha 固定，不伪造时间戳。

| 口径 | reloc_total | reloc_ok | reloc_mismatch | reloc_unresolved |
|---|---:|---:|---:|---:|
| 当前快照 | 38,270 | 6,935 | 0 | 31,335 |
| claim 时历史 | 38,414 | 6,946 | 0 | 31,468 |

**同一快照还有另一组 target-aware 字段**：`rsite_unaligned=37,163`、`rsite_unresolved=39`。本卡按任务指定的是旧口径 `reloc_unresolved`（31,335），不是 39；39 说明按目标符号重新解析后只剩极少数真 unresolved，不能把 31,335 当成 31,335 个缺实体。

重编 225 个源单元（216 个有 `s4_diff_detail` 的单元 + 9 个只出现在 baseline 的 L1-only 单元）后，能从对象 `.reloc` 逐站点复算 **31,268** 条；与当前基线差 **67** 条，单列为 `snapshot_orphan`（见 §3）。因此：

```text
31,268（逐站点复算）+ 67（快照差）= 31,335（当前基线）
31,335（当前基线）− 133（claim 后并发刷新）= 31,468（任务标题快照）
```

## 2. 类型分布（按 COFF relocation 的符号名，不按 target 猜类）

判据：从对象文件 `IMAGE_REL_I386_DIR32`/`REL32` 读 `r_sym`，按符号名分类；`function`=`@@Y/Q/U/S/I/A`，`global`=`@@3/@@2` 或 `?g_/_g_`，`string`=`??_C@`，`vtable`=`??_7/_8/_S`，`import_crt`=`__imp_`/CRT/编译器本地标号（如 `$L`）。这是**重定位引用名**，不是目标地址的类型。

| 类型 | 数量 | 占复算 | 说明 |
|---|---:|---:|---|
| `function` | 10,954 | 35.0% | drift 10,954 / seh0 0 |
| `global` | 10,438 | 33.4% | drift 10,438 / seh0 0 |
| `string` | 1,767 | 5.7% | drift 1,767 / seh0 0 |
| `vtable` | 197 | 0.6% | drift 197 / seh0 0 |
| `import_crt` | 7,912 | 25.3% | drift 7,610 / seh0 302 |
| **合计** | **31,268** | **100%** | 另有 snapshot_orphan 67 未逐站点 |

这五类加起来是 31,268；它们全部有逐站点行（JSON `sites`）。`snapshot_orphan` 67 条没有可重编站点，不伪造逐站点。

## 3. 根因三桶（互斥、可机器复算）

| 根因 | 数量 | 占比 | 定义/判据 | 应由哪一层修 |
|---|---:|---:|---|---|
| `layout_offset_drift` | 30,966 | 98.8% | site offset >= first_diff；原操作数字节已被布局变化覆盖 | codegen 布局/顺序 |
| `compiler_seh_zero` | 302 | 1.0% | match_L1 或 site<first_diff 且 target=0；全为 __except_list 的 SEH 0 目标 | 度量口径（非 L1 缺陷） |
| `snapshot_orphan` | 67 | 0.2% | 基线快照与当前 225 单元重编的差；2 个 compile_skip/树差 | 度量/快照 |
| **合计** | **31,335** | **100%** | 三桶相加=当前基线 | — |

判据的精确形式：

- `layout_offset_drift`：`site_off >= first_diff`（`s4_diff_detail` 的首个字节差），或该函数不是 `match_L1`；此时原函数目标 4 字节在 site 上已不是重定位操作数，重定位解析出的 target 是**错位后的字节**，不是真实目标。
- `compiler_seh_zero`：函数 `match_L1` 或 `site_off < first_diff`，且 target 的低 32 位为 0；302 条全部是 `__except_list`。这是编译器 SEH 的 0 目标（不是可解析的 C++ 目标），属于测量口径，不是 L1 缺陷。
- `snapshot_orphan`：当前 baseline 31,335 与 225 单元重编 31,268 的差额 67；来自基线快照的 `compile_skip=2` 与生成后树变化，逐站点不可从当前对象恢复，故单列，不摊派到类型。

## 4. 每类 3 条代表性站点（函数 + 行号）

行号来自 `data/status/_disasm_cache.txt` 的 **原函数指令地址**；site 是函数起始 + relocation offset。target 是**按原字节解析**的结果，用于展示“错位后读到的是指令字节”，不是声称的目标符号。

| 类型 | 函数 | site VA | reloc off | target（错位解析） | reloc 符号 | 原因 | disasm 行 |
|---|---|---|---:|---|---|---|---:|
| `function` | `CCBAI::Update(void)` | `0x4d7105` | 5 | `0x8b4d712c` | `?DemandThreadTracer@CCBAI@@QAEXXZ` | `layout_offset_drift` | 275168 |
| `function` | `CCBAI::Render(int)` | `0x4d712f` | 15 | `0x7b358181` | `?SetRoleField@CCBRoleState@@QAEHHH@Z` | `layout_offset_drift` | 275196 |
| `function` | `CCBAI::HandleEnemyAction(int)` | `0x4d72d4` | 244 | `0x4ed872d8` | `?IsRoleAlive@CCBRoleState@@QAEDH@Z` | `layout_offset_drift` | 275345 |
| `global` | `CCBAI::CCBAI(void)` | `0x4d6ff4` | 4 | `0x940d8b00` | `?dword_17A89C8@@3HA` | `layout_offset_drift` | 275053 |
| `global` | `CCBAI::Reset(void)` | `0x4d7046` | 6 | `0x56fba40d` | `?dword_17A89D8@@3HA` | `layout_offset_drift` | 275086 |
| `global` | `CCBAI::HandleEnemyAction(int)` | `0x4d7210` | 48 | `0x8d017ad3` | `?g_TempBuffer1024@@3PA_EA` | `layout_offset_drift` | 275289 |
| `string` | `CCBControlWindow::CreateControls(int *,int)` | `0x51af17` | 519 | `0x6a0e8b1c` | `??_C@_04EFNI@Name?$AA@` | `layout_offset_drift` | 367114 |
| `string` | `CCBControlWindow::OnMessage(int,uint,int)` | `0x51b076` | 70 | `0xff8315eb` | `??_C@_05MGDO@wa002?$AA@` | `layout_offset_drift` | 367236 |
| `string` | `CCBItemWindow::OnMessage(int,uint,int)` | `0x51a96a` | 58 | `0xc88b0002` | `??_C@_05DJIH@wa001?$AA@` | `layout_offset_drift` | 366622 |
| `vtable` | `CCBControlWindow::CCBControlWindow(void)` | `0x51a72d` | 45 | `0x28` | `??_7CCBControlWindow@@6B@` | `layout_offset_drift` | 366405 |
| `vtable` | `CCBControlWindow::~CCBControlWindow(void)` | `0x51acb4` | 4 | `0x64005672` | `??_7CCBControlWindow@@6B@` | `layout_offset_drift` | 366940 |
| `vtable` | `CCBLineupWindow::~CCBLineupWindow` | `0x51b182` | 2 | `0x56737868` | `??_7CCBLineupWindow@@6B@` | `layout_offset_drift` | 367345 |
| `import_crt` | `CCBAI::Render(int)` | `0x4d7185` | 101 | `0xe8ce8b57` | `$L82781` | `layout_offset_drift` | 275226 |
| `import_crt` | `CCBAI::ChooseRandomAction(int)` | `0x4d864a` | 202 | `0x83480579` | `$L82901` | `layout_offset_drift` | 276890 |
| `import_crt` | `CCBAI::HandleFriendAction(int)` | `0x4d87e6` | 134 | `0x8dfc4d8b` | `$L82911` | `layout_offset_drift` | 277069 |
| `compiler_seh_zero` | `CCBSkillWindow::~CCBSkillWindow(void)` | `0x51bc09` | — | `0x0` | `__except_list` | `compiler_seh_zero` | 368427 |
| `compiler_seh_zero` | `CCBSkillWindow::~CCBSkillWindow(void)` | `0x51bc11` | — | `0x0` | `__except_list` | `compiler_seh_zero` | 368429 |
| `compiler_seh_zero` | `CCBSkillWindow::~CCBSkillWindow(void)` | `0x51bc47` | — | `0x0` | `__except_list` | `compiler_seh_zero` | 368444 |

`snapshot_orphan` 没有当前可重编站点，不能给“代表性站点”；它在 JSON 只有计数，避免用假行凑表。

## 5. 为什么这不是“目标类型缺失”/annotation 主杠杆

- 302 个“对齐”站点全是 `__except_list` + target 0，**不是某个缺失类**；其余类型计数是 COFF relocation 符号名，不是 target 的类型。
- 1,767 个 string / 197 个 vtable / 7,912 个 import+CRT 的 target 同样是错位的字节；把这些当成“缺 vtable/缺 string”会造出 9,876 条假 annotation。
- 旧口径的“类型桶”不能直接生成 annotation；但同一快照的 **target-aware `rsite_unresolved=39`** 是另一回事：39 条样本的期望目标都是 `sub_*`（多为 dtor/vtable 目标），这是真残差，应进 P2 的 annotation/IDB 工单，不是 31,335 条。
- 因此：旧口径类型桶可落 0；新口径真目标 39；本卡不伪造 31,335 条 annotation。

## 6. Top10 布局函数（按 drift 站点数）

| # | 函数 | VA | size | drift 站点 |
|---:|---|---|---:|---:|
| 1 | `PAL3::FullInit` | `0x00408fd0` | 11878 | 888 |
| 2 | `ScriptVM::ExecuteBlock` | `0x00424c20` | 8619 | 283 |
| 3 | `SwordUI::OnMessage` | `0x004adc30` | 5548 | 260 |
| 4 | `Array::HandleItemPage` | `0x0049cf80` | 5845 | 219 |
| 5 | `MainPropUI::OnMessage` | `0x004974a0` | 4599 | 218 |
| 6 | `RenderTarget::OnRender` | `0x0048f3a0` | 5295 | 215 |
| 7 | `MainEquipUI::SetupRoleList` | `0x0049b2e0` | 4038 | 210 |
| 8 | `CameraCtrl::CreateCameraUI` | `0x0048d5d0` | 4135 | 209 |
| 9 | `EquipUI::HandleInput` | `0x00494d70` | 3859 | 198 |
| 10 | `SaleUI::InitCombatUI` | `0x0045b990` | 12384 | 187 |
| | **Top10 合计** | | | **2,887** |

这些函数的共同点：`first_diff` 之后仍有大量重定位，原字节被布局/顺序改写；优先修它们的布局，才能同时抬 L1、降 unresolved。

## 7. 下一步 3 个可执行子任务与优先顺序

| 顺序 | 子任务 | 站点 | 预期影响 | 说明 |
|---:|---|---:|---|---|
| 1 | **P1 top10 布局对齐** | 2,887 | L1 抬升 + 旧 reloc_unresolved 下降 | codegen 布局/首差 |
| 2 | **P2 target-aware 39 条目标残差** | 39 | L1 抬升（真 annotation/IDB 目标） | annotation/IDB |
| 3 | **P3 SEH zero 302 + 快照差 67** | 369 | 只降旧 unresolved，不抬 L1 | 度量口径/快照 |

三项合计 3,295，**不声称覆盖 31,335**：P1 只取 Top10（2,887），剩余 28,079 个布局站点是后续滚动；P2 的 39 是新 target-aware 口径的残差，与旧 31,335 不是同一集合，不能直接相加。P1 先做，P2 紧随，P3 仅做度量卫生。

**先做 P1**（旧口径下唯一能同时抬 L1、降 unresolved 的布局桶）：先取 Top10 的 `first_diff`，按函数做布局对齐，再以 site_off < first_diff 的站点数复算；不要先补 annotation。P2 是真目标残差，也可抬 L1，但不在旧 31,335 的布局桶；P3 是度量卫生，不应被当成 L1 进展。

## 8. 复现与核对命令

```bash
python3 - <<'PY'
import json; d=json.load(open('/tmp/s4_baseline_722.json')); print(d['stats'])
PY

# 当前基线 unresolved（不是 41,468）
python3 - <<'PY'
import json; d=json.load(open('data/status/reloc_unresolved_buckets.json'))
print(d['population']); print(d['by_reason']); print(d['by_target_type'])
print('sites',len(d['sites']))
PY

wc -l docs/audit/2026-12-13-reloc-unresolved.md
sha256sum docs/audit/2026-12-13-reloc-unresolved.md data/status/reloc_unresolved_buckets.json
```

## 9. 附件与边界

- `data/status/reloc_unresolved_buckets.json`：`sites` 31,268 行（function/global/string/vtable/import_crt），`by_reason` 三桶合计 31,335，`by_target_type` 合计 31,268；`snapshot_orphan` 67 单列。
- 只读边界：本卡只新增本文件与上述 JSON；未改 annotation、`pipeline/`、`pal3/src/`、`s4_baseline`。
- 已知限制：31,268 是当前树 225 单元重编能恢复的站点；`snapshot_orphan` 67 不具备逐站点证据，已如实单列；不把“答案凑到 31,335”当判据。

