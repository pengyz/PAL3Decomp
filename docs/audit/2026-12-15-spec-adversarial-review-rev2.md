# Spec 级对抗复核（round 2）：`2026-12-15-loop-gate-and-link-closure-design.md` rev2

- 复核对象：`docs/superpowers/specs/2026-12-15-loop-gate-and-link-closure-design.md`（rev2，commit `b9045732a`）
- 复核基线：HEAD `b9045732a`（工作树含他人未提交改动，本次全程只读）
- 上一轮：`docs/audit/2026-12-15-spec-adversarial-review.md`（rev1，verdict=refuted，V1–V12）
- 复核纪律：只读核查 + 只读命令；**未跑** apply/export/codegen/probe/match 全链；**未刷新**任何基线
  （`data/status/s4_baseline.json`、`link_buckets_baseline.json`、`link_census.json`、
  `compile_baseline.json`、`baselines/latest.json`、`probe_census.json` 均保持原状）；
  仓库文件零改动（所有实验写在 `/tmp`）。

---

## 1. VERDICT：**refuted**

rev2 确实修掉了 rev1 的 V1–V3/V5/V6/V7/V8/V9/V10 的**方向性**错误，但仍有 **4 处可被
直接证伪的事实/可达性缺口**，其中最致命的一处是**播种理由与产物事实相反**：

> spec:181-184 声称「4 条 signature_mismatch 在 2026-12-03 时都在 unresolved 中，
> 因"ok 单元里出现定义"被重分类为 signature_mismatch（分类迁移，非新退化）」——
> 实测 2026-12-03T23:43:11 快照（831 条 unresolved，正是 `link_buckets_baseline.json` 的
> 来源 commit `fc2139120`）里 **4 条全不在其中**；它们是在 12-09 退役 `_link_emit`
> （249 条回落 unresolved）之后才进入 unresolved 集合的。
> ⇒ `sig_count=4` 的播种**理由为假**，等于把一个"12-03 时不存在"的 signature_mismatch
> 增量固化成棘轮上界。

另有 3 处：A5 的「preflight 报 0 条」在**首次** loop 运行不可达（R2）；A1 账本写入被
`PAL3_STRICT_DRIFT=1` 旁路（R3）；A5「mismatch=0」口径不明且按最可能口径现值为 1（R4）。
按 spec 自己的 §5 判据「verdict=refuted 则先改 spec，不进 plan」，**rev2 不得直接进 plan**。

---

## 2. 逐条核查表（rev2 的每个"已修订"点）

### A1 —— apply 收尾 / 阻塞账本

| rev2 声称 | 核查结论 | 证据 |
|---|---|---|
| 改成「fall through 收尾 + `exit_code` 变量 + 收尾日志二次落盘」能让 `ida_loader.save_database(None,0)` 执行 | **成立（设计层）** | 当前代码 `pipeline/ida/apply_annotations.py:4382-4387` 是 `if s_fail: … idc.qexit(4)`，`:4393-4394` 才 `import ida_loader; ida_loader.save_database(None,0)`；`:4397 idc.qexit(0)`。rev2 把 qexit 移出 s_fail 分支即可修复 |
| `qexit(exit_code)` 放在收尾段末 | 成立（设计层） | 同上；spec 明确「随后 save_database + log + 二次落盘 + `idc.qexit(exit_code)`」 |
| s_fail 分支与 epilogue 之间**无**仍会 return/exit 的路径 | **不成立** | `:3419-3430` strict-drift 分支：`PAL3_STRICT_DRIFT=1` 或 `--strict-drift` 且任一 drift 计数非 0 ⇒ 直接 `idc.qexit(3)`，**早于**账本写入与 save。当前 apply 日志 `:327` 实测 `incomplete_udt_retried=4`（4 个阻塞 struct 必然置 4）⇒ strict 模式下账本不落盘、lvar flush 不执行。见 **R3** |
| `classify_struct_failure(err)` + 「(struct, reason_code, err) 三元全等」能挡住"同名新 err" | **部分成立** | 挡**文本不同**的新 err 成立（err 由 `:1490` `TAUDT_FIXED incomplete for %s (%s; %s)` 生成，含 reason_code 与 detail）；但 err 文本是**通用症状**（`get_udt_details()==False (incomplete UDT shell)`），不含根因 token ⇒ **同症状不同根因**会被判为 known-blocked。见 **R9** |
| 账本缺失/损坏 → 全部 unexpected（fail-closed） | 成立（设计层） | spec 明确；账本路径 `LEDGER_REL=data/status/apply_blocked_structs.json` |
| 删除 `import_exception` 与代码事实一致 | 成立 | 唯一收集点 `apply_annotations.py:3371` `s_fail.append((sname, err))`；`create_fixed_struct` 无 try/except，异常走顶层 `:4401-4423` `qexit(1)`。rev1 的 V2 判断正确，rev2 已按事实修订 |
| 账本写入在所有退出路径上 | **不成立** | strict-drift `:3430` 与 `[5b]` fail-loud `:3557` 两处 `qexit` 都早于账本写入段。见 **R3** |

### A2 —— link 门禁 fail-closed + sig 棘轮

| rev2 声称 | 核查结论 | 证据 |
|---|---|---|
| 分类器失败/buckets 不可读 → `ok=False` 且不写基线 | 成立（设计层） | 当前 `pipeline/link_check.py:48-58` 三处仍 `ok=True`（V3 未修，rev2 设计修） |
| `prev_sig` 取值链 `sig_count`→`buckets.signature_mismatch`→0 | 成立（设计层） | 但**真实基线** `data/status/link_buckets_baseline.json`（未脏，@2026-12-03T22:45:20）为 `{"buckets":{…,"signature_mismatch":2,…},"generated_at":…}`，**无 `sig_count`** ⇒ 不播种则 prev_sig=2、cur=4 ⇒ `signature_mismatch:2->4` 失败 |
| 播种 `sig_count=4` | **不成立（理由为假 + 无命令）** | 理由「4 条在 2026-12-03 时都在 unresolved 中」与 12-03 快照事实相反（**R1**）；spec:181-184 只写"显式写入"，未给可执行命令（A3 给了完整命令），而播种是 A5 的硬前置（**R6**） |
| fixture `buckets.signature_mismatch=2` 无 `sig_count` → sig=4 失败 | 成立（但语义需澄清） | 该 fixture 对应"**未播种**的真实基线"，不是"播种后首跑"；播种后首跑是 4→4 通过。spec:200-203 两条用例并存，读者易混 |
| 删 `tools/link_unresolved_classify.py:66-97` 999 回退；census 缺失 → 非零退出 | 成立（设计层） | spec 明确"auto 一律用 live census；census 缺失/不可读 ⇒ 非零退出（由 evaluate 判 fail-closed）"，与 A2 的 `classifier_exit_N` fail-closed 一致 |
| `_link_section` `reason 非空且 counts 空 ⇒ return 1` | 成立（设计层） | 当前 `pipeline/cli.py:945-947` 仍 `return 0`（V3 未修，rev2 设计修） |

### A3 —— vanished 单元手工单键重锚

| rev2 声称 | 核查结论 | 证据 |
|---|---|---|
| 手工删单键命令可执行（键路径、JSON 形状） | **成立** | `d['results']` 存在（995 键）；键 `s1:pal3/src/Misc/CPKTableU.h` 存在且 `status='fail'`。实测：`/tmp` 副本 pop 后 `compare_with_baseline` → `has_regression=False`（原为 True），diff 只少这一条 |
| 判据未放宽（合成 `status='fail'` 的 vanished 仍判回归） | **成立** | 实测把一个当前 ok 的 vanished 单元（`s1:pal3/src/Misc/GameObject.h`）改成 fail → `has_regression=True` |
| `--save-baseline` 全量重建、无 `--update-baseline` | 成立 | `tools/regression_detector.py` CLI 仅 `--save-baseline/--baseline-name/--check/--report/--before/--after/--format/--output/--self-test` |
| （未发现但记录）命令用 `indent=1`，而 `save_baseline` 用 `indent=2` | 瑕疵 | 下次 `--save-baseline` 会产生纯格式 diff，需人确认"只少一条"时会被格式噪声干扰 |

### A4 —— preflight / 已知恒红 / TOLERATED 退役

| rev2 声称 | 核查结论 | 证据 |
|---|---|---|
| 删 `(cok,ctot)!=(lok,ltot)` 文件口径启发式，改实测 live rc | **部分成立** | `tools/compile_regression.py` 实跑 `EXIT=0`、`✅ No regressions detected`、`Baseline S2: 160/204 / Current S2: 231/231` ⇒ 红门会消失。但 live rc 的**输入仍是缓存** `probe_census.json`（CLAUDE.md `gotcha_compile_regression_reads_cached_census`），spec 未声明该前提 |
| `_s2_of_latest` 只算 s2 | 成立（设计层） | 当前 `pipeline/preflight.py:108-112` 统计全部 995 键 → 925/995；改后 latest s2-only = **182/229**（229 个无前缀键、182 ok） |
| 退役阶段级 TOLERATED | 成立（设计层） | 当前 `pipeline/cli.py:1262` `red_gates=…`、`:1296` `tolerated = name in red_gates`；rev2 设计删除 |
| 阶段失败不跑 `_link_section` | 成立（设计层） | 当前 `pipeline/cli.py:1320-1325` 无条件调用（V7 仍在代码里）；rev2 设计改为 `report['failed']` 非空则跳过并打印 `[Link] SKIPPED (stage failed: <name>)` |
| （未声明）`known_red_gates` 返回空列表对调用方语义 | **需补** | 三个调用方：`cmd_loop` 只打印（退役后无副作用）、`cmd_status --strict` 用它 exit 1（空列表 ⇒ 不再因红门退出，但 `inconsistency` 仍在）、`preflight.render` 不用它（用 `baseline_rows`）。spec 未列 `--strict` 的行为变化 |

### A5 —— 验收可达性

| 判据 | 核查结论 | 证据 |
|---|---|---|
| loop 五段 rc 全 0 | **未验证**（禁跑全链）；设计层 blocker 见 R2/R6 | 已知：`cmd_match` 只在 `cur_l1 < prev_l1` 时 `sys.exit(1)`（`pipeline/cli.py:846-911`），cur>=prev 时 exit 0 ⇒ L1 554==ratchet 554 不构成阻断 |
| 无阶段级 TOLERATED | **恒真** | A4 删除 tolerated 计算后 `report['tolerated']` 恒 `[]`（键仍在）⇒ 实现后永真，属代码检查非结果检查；字面读法"无 tolerated 条目"（键不存在）与实现不符（**R7**） |
| preflight 报"已知恒红门禁（0 条）" | **首次 loop 不可达** | `pipeline/cli.py:1261-1266` 在跑阶段**之前**调 `known_red_gates`；当前 `_loop_last.json` 无 match entry ⇒ `live_l1=None` ⇒ 仍打印 1 条「match → L1 棘轮（待测）」（**R2**） |
| match 输出 L1=554、matched 3489/3865 | 自洽 | `s4_baseline.json` stats：`match_L1=554`、`matched=3489`、`symbols=3865`；但 fresh match 必须逐字复现 population（population 变化会让判据误报） |
| match 输出 `mismatch=0` | **口径不明，按最可能口径不可达** | `s4_baseline.json` stats：`reloc_mismatch=0`、`rsite_mismatch=1`（样本 `0x004b6c80 off=4 orig=sub_4B6CA0 ours=RenderTarget3::~RenderTarget3`）⇒ 若"mismatch"指重定位站点值核对，现值为 1（**R4**） |
| apply 日志含 `[save] database flushed` | 成立（当前不存在） | 当前 `pipeline/ida/_logs/apply_annotations_log.txt` 无该行（`:386` 停在 `[FATAL] 4 struct(s) failed…`） |
| vanished 判据未放宽（单测） | 成立 | 见 A3 |

### Phase B0

| rev2 声称 | 核查结论 | 证据 |
|---|---|---|
| 先跑 `tools/unresolved_provenance.py` 按当前 census(290) 重生成 provenance | **成立（工具支持）** | 该脚本**无 argparse、无参数**，`main()` 直接读 `data/status/link_census.json`（当前 290 条 unresolved）、写 `data/status/unresolved_provenance.json` + `docs/audit/2026-12-15-unresolved-provenance.md`。现有 provenance `population=293`、`generated_at=2026-12-15T06:30:00+08:00` |
| （未声明）数据依赖 | **风险** | 侧表 `unresolved_294_orders.json`（294 行）、`sub_unresolved_triage.json`（140 行）早于当前 290 集合，缺覆盖的符号其 `group/root_cause` 为空；`obj_defined` 取最新合格 manifest（`64e9be3d0ccfc360` units=970 objs=970）而非当前 231 单元 S2 集，可能高报（**R8**） |

---

## 3. 新漏洞清单（R1…）

### R1（高）A2 播种理由与产物事实相反 ⇒ `sig_count=4` 无正当性

- **现象**：spec:181-184 声称 4 条 signature_mismatch「在 2026-12-03 时都在 unresolved 中」，据此播种 `sig_count=4`。实测 12-03 快照里 4 条**全不在** unresolved 集合。
- **代码/产物证据**：
  - `git show fc2139120:data/status/link_census.json`（`generated_at=2026-12-03T23:43:11`，`unresolved` dict **831** 键）中 `?PopMatrixStacks@@YIXPAX@Z`、`?sub_515C90@@YAHZZ`、`?FileSysInit@@YAHZZ`、`?Initialize_8190@@YA_NPADKZZ` **全部 ABSENT**；
  - `git show 05d94ea0e:…`（12-09T08:26:21，762 条）→ 4 条中 **3** 条在；
  - `git show d4463f59e:…`（12-09T15:11:44，694 条；该 commit 标题即「retire(_link_emit): 强制退役强发射收容层，**249 条回落 unresolved**」）→ **4 条全在**；
  - 当前 `data/status/link_census.json`（2026-12-15T09:26:28，290 条）→ 4 条全在（键格式与 12-03 一致，排除键名不同造成的假阴性）。
- **可复现命令**：
  ```bash
  git show fc2139120:data/status/link_census.json > /tmp/census_1204.json
  python3 -c "
  import json
  u=json.load(open('/tmp/census_1204.json'))['unresolved']
  t4=['?PopMatrixStacks@@YIXPAX@Z','?sub_515C90@@YAHZZ','?FileSysInit@@YAHZZ','?Initialize_8190@@YA_NPADKZZ']
  print({t:(t in u) for t in t4})"
  ```
- **影响**：棘轮的用途是抓 signature_mismatch 增长。按"12-03 时不存在"的证据，4 条是 12-09 之后**新浮现**的（可能是真退化），播种成上界会把它永久豁免。
- **建议改法**：① 重写理由为事实（"12-09 退役 `_link_emit` 后浮现，此前被收容层掩盖"）并给出判定依据（4 条 mangled 与各自 definition 的 diff 是否只是 ret-N/cc 差异）；② 若判定为真退化，**不得播种 4**，应播种 2（保持棘轮敏感）并把 4 条纳入修复；③ 若确需播种，必须附"4 条在 12-03 不可见"的证据链 + ev id。

### R2（高）A5「preflight 0 条」在首次 loop 运行不可达

- **现象**：`cmd_loop` 在跑阶段**之前**打印已知恒红门禁；A4 只删了"文件口径启发式"那一段，`live_l1 is None` 的"待测"段未动 ⇒ 首次 loop 必打印 1 条。
- **代码证据**：`pipeline/preflight.py:180-189` `elif ratchet is not None and live_l1 is None: out.append({'gate': 'match → L1 棘轮（待测）', …})`；`pipeline/cli.py:1261-1266` `red = preflight.known_red_gates(preflight.collect_state())`（位于 `for name in stages:` 之前）；`_loop_last.json` 当前 `{"stages":{"apply":{…}},"failed":["apply","link"]}` ⇒ `_loop_match(state)={}` ⇒ `live_l1=None`。
- **可复现命令**：
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 -c "
  import sys; sys.path.insert(0,'.')
  from pipeline import preflight
  print(preflight.known_red_gates(preflight.collect_state()))"
  ```
  实测返回 **2** 条（`codegen all → compile_regression` + `match → L1 棘轮（待测）`），A4 删掉前者后仍剩后者。
- **缓和因素**：`pipeline/cli.py:1288` `entry.update(_loop_parse(name, text))`，`_loop_parse` 用正则 `matched\s+(\d+)/(\d+)\s+symbols\s*\|\s*L1\s+(\d+)` 解析 match 输出（`pipeline/_logs/loop_match.log:163` 实证该行存在）⇒ 成功跑过一轮后 `_loop_last.json` 的 match entry 带 `L1`，**第二轮** loop 的 preflight 才可能 0 条。
- **建议改法**：A4 同时退役"待测"分支（无 live 读数不算红，与"实测 live rc"口径一致）；或 A5 判据改为"loop 后单独跑 `cli.py status` 报 0 条"。

### R3（中高）A1 账本写入被 `PAL3_STRICT_DRIFT=1` 旁路

- **现象**：strict 模式下 apply 在 `:3430` `qexit(3)`，账本未落盘、`ida_loader.save_database` 未执行 ⇒ A1 的 lvar flush 与"已知阻塞"机制双双失效。
- **代码证据**：`pipeline/ida/apply_annotations.py:3419-3420` `_strict_drift = (os.environ.get('PAL3_STRICT_DRIFT') == '1' or '--strict-drift' in sys.argv)`；`:3427-3430` 写 LOG_FILE 后 `idc.qexit(3)`；账本写入段在 `:4382` 之后（s_fail 分支）。apply 日志 `:327` `incomplete_udt_retried=4` ⇒ 4 个阻塞 struct 必然触发 strict 退出。该模式是文档化用法（`docs/audit/2026-12-14-apply-udt-retry.md:54`）。
- **建议改法**：把"账本写入 + save_database + 二次落盘"提到 strict-drift 判断**之前**（strict 分支先落账本再 qexit(3)），或在 strict 分支显式写账本。

### R4（中）A5「mismatch=0」口径不明，按最可能口径现为 1

- **现象**：`s4_baseline.json` stats `reloc_mismatch=0` 但 `rsite_mismatch=1`（样本 `0x004b6c80 off=4 orig=sub_4B6CA0 ours=RenderTarget3::~RenderTarget3`）。若判据指 `[metric] 重定位站点值核对 … mismatch=`，现为 1 ⇒ 判据不可达。
- **可复现命令**：
  ```bash
  python3 -c "
  import json; st=json.load(open('data/status/s4_baseline.json'))['stats']
  print({k:st[k] for k in ('reloc_mismatch','rsite_mismatch','match_L1','matched','symbols')})"
  ```
- **建议改法**：判据写死字段名与期望值（`reloc_mismatch==0` 或 `rsite_mismatch==0` 二选一，并说明是站点值核对还是符号目标核对）。

### R5（中）A4 只消除"假红"，两份 S2 基线矛盾仍在

- **现象**：现状 `status` 打印 `compile_baseline.json S2 160/229` vs `baselines/latest.json S2 925/995` ⇒ "两份 S2 基线互相矛盾"。A4 的 `_s2_of_latest` 只算 s2 后 latest = **182/229**（229 个无前缀键、182 ok），仍 `≠(160,229)` ⇒ 矛盾提示仍在，`status --strict` 仍 exit 1。G3"门禁诚实化"只完成一半。
- **另注**：`compile_baseline.json` 内部也不自洽——`s2` 字段 total=229，但 `ok_files` 只有 160 条，`tools/compile_regression.py:110` 打印 `Baseline S2: 160/204`（204≠229）。
- **可复现命令**：
  ```bash
  python3 -c "
  import json
  d=json.load(open('data/status/baselines/latest.json'))['results']
  s2={k:v for k,v in d.items() if not k.startswith('s1:')}
  print('s2-only:', sum(1 for v in s2.values() if v.get('status')=='ok'), '/', len(s2))"
  ```
- **建议改法**：G3 的判据补一条"`status` 不再打印两份 S2 基线互相矛盾"（需同时处理 compile_baseline 陈旧问题，或显式声明"矛盾提示保留是已知项"）。

### R6（中）A2 播种无命令，且是 A5 硬前置

- **现象**：spec:181-184 只说"显式写入 `sig_count:4`"，无命令（A3 给了完整可复制命令）。漏播种 ⇒ 真实基线 prev_sig=2、cur=4 ⇒ `signature_mismatch:2->4` 失败 ⇒ `_link_section` return 1 ⇒ loop rc=1 ⇒ A5 不可达。
- **建议改法**：补一条与 A3 同级的可复制播种命令 + commit 模板（含 R1 修正后的理由）。

### R7（低）判据表两项"无论如何都通过/口径含糊"

- 「无阶段级 TOLERATED」：A4 删除 tolerated 计算后 `report['tolerated']` 恒 `[]`（键仍在）⇒ 实现后永真；字面读法"无 tolerated 条目"（键不存在）与实现不符。
- 「loop 五段 rc 全 0」：A1 后 apply rc=0 只表示"无 unexpected"，不再等价于"4 个阻塞已解决"，需与 A1 验收联合读。
- **建议改法**：判据改为"`_loop_last.json['tolerated']` 为 `[]` **且** `known_red_gates` 返回 `[]`"；"五段 rc 全 0"旁加注"apply 段语义 = 无 unexpected 失败（4 个已知阻塞仍在账本中）"。

### R8（低）Phase B0 工具可执行但有数据依赖风险

- `python3 tools/unresolved_provenance.py` 无参数、可跑，但**写仓库文件**（`data/status/unresolved_provenance.json`、`docs/audit/2026-12-15-unresolved-provenance.md`），本次按只读铁律未执行。
- 依赖 `unresolved_294_orders.json`（294 行）、`sub_unresolved_triage.json`（140 行）等侧表；`obj_defined` 取最新合格 manifest（`64e9be3d0ccfc360` units=970 objs=970）而非当前 231 单元 S2 集 ⇒ 可能高报。
- **建议改法**：B0 增加"重生成后检查 `population==290` 且 `blockers` 无空值"的验收，并声明 obj_defined 的口径。

### R9（低）A1 三元全等挡不住"同症状不同根因"

- err 文本是通用症状（`TAUDT_FIXED incomplete for <Name> (get_udt_details()==False (incomplete UDT shell); layout unreadable (get_udt_details() failed) — no geometric bounds available; this is the empty-shell form)`），不含根因 token ⇒ 同一 struct 因**不同根因**产生**同文本**时会被判 known-blocked（假通过）。
- **建议改法**：账本除 err 外再记录一个可复核的根因指针（如 annotation 文件 hash / IDB 版本），或至少在文档里声明这是已知残留风险。

---

## 4. 证伪实验（≥3，命令 + 原始输出）

### E1 —— 当前 `--check` 的唯一回归源是 fail-vanished（A3 前提）

```bash
cd /home/peng/workspace/PAL3Decomp && timeout 300 python3 tools/regression_detector.py --check; echo "EXIT=$?"
```
原始输出（节选）：
```
📊 摘要:  总文件数: 999   新失败: 0   新错误(真新增 (code,msg)): 0   已修复: 48   持续失败: 21
[vanished] 1 个失败单元从 census 蒸发(回归门视同回归):
  s1:pal3/src/Misc/CPKTableU.h
EXIT=1
```

### E2 —— A3 修复可用 + 判据未放宽（`/tmp` 副本，不写仓库）

```bash
cat > /tmp/redteam_a3.py <<'EOF'
import sys, json, shutil
from pathlib import Path
REPO = Path('/home/peng/workspace/PAL3Decomp')
sys.path.insert(0, str(REPO/'tools'))
import regression_detector as rd
src = REPO/'data/status/baselines/latest.json'
tmp = Path('/tmp/redteam_a3'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
rd.BASELINES_DIR = tmp
det = rd.RegressionDetector()
def run(name):
    s = det.compare_with_baseline(name)['summary']
    vf = [u for u, st, _ in s.get('vanished_units', []) if st != 'ok']
    return (s['new_failures'] > 0 or s['new_errors'] > 0
            or bool(s.get('increased_codes')) or bool(vf)), s
shutil.copy(src, tmp/'pristine.json')
c0 = det.compare_with_baseline('pristine'); van = c0['summary'].get('vanished_units', [])
print('real vanished:', van)
d = json.loads(src.read_text()); d['results'].pop('s1:pal3/src/Misc/CPKTableU.h')
(tmp/'deleted.json').write_text(json.dumps(d, ensure_ascii=False))
ok_van = [u for u, st, _ in van if st == 'ok']
d2 = json.loads(src.read_text()); d2['results'][ok_van[0]]['status'] = 'fail'
(tmp/'synthetic.json').write_text(json.dumps(d2, ensure_ascii=False))
for n in ('pristine', 'deleted', 'synthetic'):
    has, s = run(n)
    print('%-10s has_regression=%s new_failures=%s new_errors=%s increased=%s'
          % (n, has, s['new_failures'], s['new_errors'], bool(s.get('increased_codes'))))
EOF
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 python3 /tmp/redteam_a3.py
```
原始输出：
```
real vanished: [('s1:pal3/src/Misc/GameObject.h', 'ok', 0), ('s1:pal3/src/Misc/gbOctree.h', 'ok', 0),
  ('s1:pal3/src/Misc/CEffTemplate.h', 'ok', 0), ('s1:pal3/src/Misc/CEffTime.h', 'ok', 0),
  ('s1:pal3/src/Misc/CEffCamera.h', 'ok', 0), ('s1:pal3/src/Misc/UIButton_UIBUTTON_STATE.h', 'ok', 0),
  ('s1:pal3/src/Misc/UIStaticFlex_State.h', 'ok', 0), ('s1:pal3/src/Misc/CPKTableU.h', 'fail', 1)]
pristine   has_regression=True  new_failures=0 new_errors=0 increased=False
deleted    has_regression=False new_failures=0 new_errors=0 increased=False
synthetic  has_regression=True  new_failures=0 new_errors=0 increased=False
```
⇒ ①单键删除后 `--check` 确实通过（A3 命令可用）；②合成 fail-vanished 仍判回归（判据未放宽）；
③顺带暴露 7 个 ok 单元蒸发不触发（设计如此）。

### E3 —— A5「preflight 0 条」首次不可达（R2）

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 python3 -c "
import sys; sys.path.insert(0,'.')
from pipeline import preflight
st = preflight.collect_state()
red = preflight.known_red_gates(st)
print('count =', len(red))
for g in red: print('  ', g['gate'], '|', g['recorded'], '|', g['live_baseline'])
print('_loop_match =', preflight._loop_match(st))"
```
原始输出：
```
count = 2
   codegen all → compile_regression | 160/229 | 925/995
   match → L1 棘轮（待测） | 554 | 未知
_loop_match = {}
```
（对应 `data/status/_loop_last.json` 当前内容：`{"stages":{"apply":{"rc":1,…}},"failed":["apply","link"]}`）

### E4 —— A2 播种理由为假（R1）

```bash
cd /home/peng/workspace/PAL3Decomp && git show fc2139120:data/status/link_census.json > /tmp/census_1204.json && python3 -c "
import json
u=json.load(open('/tmp/census_1204.json'))['unresolved']
t4=['?PopMatrixStacks@@YIXPAX@Z','?sub_515C90@@YAHZZ','?FileSysInit@@YAHZZ','?Initialize_8190@@YA_NPADKZZ']
print('generated_at:', json.load(open('/tmp/census_1204.json'))['generated_at'], '| unresolved:', len(u))
print({t:(t in u) for t in t4})"
```
原始输出：
```
generated_at: 2026-12-03T23:43:11 | unresolved: 831
{'?PopMatrixStacks@@YIXPAX@Z': False, '?sub_515C90@@YAHZZ': False,
 '?FileSysInit@@YAHZZ': False, '?Initialize_8190@@YA_NPADKZZ': False}
```
对照当前 census（同键格式）：4 条全 `True`；`git show d4463f59e`（12-09T15:11:44）4 条全在；`git show 05d94ea0e`（12-09T08:26:21）3 条在。

### E5 —— compile_regression 实测 rc=0（A4 的 live rc 前提成立）

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 tools/compile_regression.py; echo "EXIT=$?"
```
原始输出（节选）：
```
Baseline: 2026-11-27T21:43:18.569916
Baseline S2: 160/204
Current S2: 231/231
✅ No regressions detected
🎉 IMPROVEMENTS (71 files): …
Net change: +71 files
EXIT=0
```

### E6 —— strict-drift 旁路存在（R3）

```bash
cd /home/peng/workspace/PAL3Decomp && sed -n '3419,3430p' pipeline/ida/apply_annotations.py
```
原始输出：
```
    _strict_drift = (os.environ.get('PAL3_STRICT_DRIFT') == '1'
                     or '--strict-drift' in sys.argv)
    log("[drifts] base_size_missing=%d bases_dropped=%d binary_mismatch=%d "
        "incomplete_udt_retried=%d strict=%s" % (…, 'on' if _strict_drift else 'off'))
    if _strict_drift and any(_DRIFT_COUNTS.values()):
        log("[drifts][STRICT] drift counters non-zero → abort (PAL3_STRICT_DRIFT/--strict-drift)")
        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            f.write('\n'.join(log_lines))
        idc.qexit(3)
```
（该段位于 s_fail 收集循环之后、A1 账本写入段之前；apply 日志 `:327` 实测 `incomplete_udt_retried=4`）

---

## 5. 未能验证项

1. **A5 的 loop 五段 rc 全 0**：需跑 `apply→export→codegen→probe→match` 全链，属本次铁律禁止项 ⇒ 未执行。
   静态可判定的部分：match 段在 L1 不下降时 `exit 0`（`pipeline/cli.py:846-911`），apply 段在
   A1 账本正确落盘时 `exit 0`；export/codegen/probe 的内部子门（如 codegen 内的 probe s2、
   probe 内的 `regression_detector --check` / `link_probe --check`）是否全绿**未知**。
2. **A1 账本的真实运行效果**（4 类是否仍能产出**逐字节相同**的 err 文本）：需跑 apply ⇒ 未执行。
   静态推断：4 类 err 均来自 `create_fixed_struct:1490` 的同一模板，detail 部分
   `get_udt_details()==False (incomplete UDT shell); layout unreadable …` 不含运行期随机量，
   但**未实测**两次运行的 err 文本是否逐字符一致。
3. **A2 播种后的首跑 reason**：需实际播种（写基线）⇒ 未执行。静态推断：`sig_count=4` 后
   prev_sig=4、cur=4 ⇒ 通过并写回；未播种则 `signature_mismatch:2->4` 失败。
4. **Phase B0 重生成的实际产物**：`tools/unresolved_provenance.py` 写仓库文件 ⇒ 未执行。
   其 `population` 是否恰好 290、`blockers` 是否完整（侧表 294/140 行覆盖度）**未验证**。
5. **export 阶段是否受 A1 影响**：未执行（export 依赖 apply 产物）。

---

## 6. 结论

rev2 在**方向**上修对了 rev1 的大部分问题，但仍有 4 处可被直接证伪：
R1（播种理由与事实相反）、R2（A5 preflight 判据首次不可达）、R3（A1 账本被 strict-drift 旁路）、
R4（mismatch 口径不明且按最可能口径不可达）。
按 spec 自己的 §5 规则「verdict=refuted 则先改 spec，不进 plan」，**rev2 不得直接进 plan**；
建议修订后跑 round 3 复核（重点复核 R1 的新理由链与 R2 的判据改写）。
