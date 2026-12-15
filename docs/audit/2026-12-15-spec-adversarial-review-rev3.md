# rev3 spec 独立对抗复核（红队）— 报告

- 复核对象：`docs/superpowers/specs/2026-12-15-loop-gate-and-link-closure-design.md`（rev3，commit `3eb303623`，169 行）
- 复核人：独立红队 subagent（未参与该设计）
- 复核时间：2026-12-15 12:1x（Asia/Shanghai）
- 复核方式：只读 + `/tmp` 临时实验；**未修改任何 git 跟踪文件**（本报告为唯一新增文件）
- **VERDICT: refuted**

> 一句话：rev3 把 rev2 的 R1「播种基线」换成了「逐条账本」是正确的方向，但账本本身在 spec 里**不可实现**（`sig - known_blocker_keys` 类型错误）、**可被占位 evidence 满足**、**被 `_link_section` 早退绕过 fail-closed**、**pass 路径仍会把 `signature_mismatch=4` 写进基线**；A4 的「重锚即一致」在 spec 自身前提下不成立；A5 的 match `[metric]` 判据按字面不可达。因此「所有判据都能被复现且没有新 fail-open」不成立。

---

## 0. 复核环境与只读声明

- 未运行 `pipeline/cli.py loop/apply/export/codegen/probe/match`，未运行 `tools/run_apply_export_idalib.py`，未写 `data/status/`。
- 运行过的只读命令：`python3 pipeline/cli.py status --strict`、`python3 tools/compile_regression.py`（无 `--update-baseline`）、`regression_detector.RegressionDetector().compare_with_baseline()`（源码确认只读：`tools/regression_detector.py:215-221` 只 load + compare）、`python3 tools/unresolved_provenance.py`（在 `/tmp/b0root` 影子根下跑，输入为指向仓库的 symlink，输出写 `/tmp`）。
- **重要环境事实**：复核期间主线会话正在同步实现 A1/A3/A4，工作树被并发修改（`pipeline/preflight.py`、`tools/compile_regression.py`、`pipeline/ida/apply_annotations.py` + 新增 `pipeline/ida/blocked_ledger.py`、`data/status/baselines/latest.json`、`data/status/compile_baseline.json` 等）。本报告中的「当前状态」读数均带时间戳；凡涉及 spec 撰写时前提的，一律用 `git show HEAD:...` 的 HEAD 快照复现，不依赖工作树现状。
- 实验脚本：`/tmp/a2sim.py`（A2 设计仿真）、`/tmp/b0root`（B0 影子根）、`/tmp/head_latest.json`（HEAD 版 latest.json）。均已用于取证。

---

## 1. 逐条发现（本轮编号 R1–R15，独立于 rev2 的 R1–R9）

### R1（高）A2 改动#4 的公式 `sig - known_blocker_keys` 在真实数据上必然 TypeError

- **spec 行号**：81
- **复现命令**：
  ```bash
  python3 -c "
  import json
  d=json.load(open('data/status/link_unresolved_buckets.json'))
  sig=d['buckets']['signature_mismatch']
  known={('?PopMatrixStacks@@YIXPAX@Z','signature_mismatch'),('?sub_515C90@@YAHZZ','signature_mismatch'),('?FileSysInit@@YAHZZ','signature_mismatch'),('?Initialize_8190@@YA_NPADKZZ','signature_mismatch')}
  print(type(sig), type(sig[0]))
  print(sig - known)
  "
  ```
- **原始输出**：
  ```
  <class 'list'> <class 'dict'>
  Traceback (most recent call last):
    File "<string>", line 6, in <module>
  TypeError: unsupported operand type(s) for -: 'list' and 'set'
  ```
- **结论**：`link_unresolved_buckets.json` 的 `buckets.signature_mismatch` 是 **dict 列表**（每条含 `symbol/raw_symbol/bucket/reason/definition/ref_sites/...`），不是字符串集合；`list - set` 无论元素类型如何都是 TypeError。**按字面实现 A2 永远无法通过**——实现者必须偏离 spec（先提取 `raw_symbol`/`bucket`）。这说明 spec 的「改动」没有用真实 buckets 数据验证过（同 rev2 被证伪的 R1 类错误：只在纸面上推演）。

### R2（高）A2 的 fail-closed 被 `cli.py:_link_section` 早退绕过，loop 仍放行

- **spec 行号**：66（病灶已列出）、75-82（改动清单无修此项）；`pipeline/cli.py:945-947`
- **复现命令**：
  ```bash
  python3 -c "
  import sys; sys.path.insert(0,'pipeline')
  import cli, link_check
  def fake(project_dir, skip_link=False):
      return {'ok':False,'skipped':False,'reason':'classifier_exit_1','counts':{},'gaps':[],'sig':[],'prev_gaps':None,'baseline_written':False}
  link_check.evaluate=fake
  rc=cli._link_section()
  print('RESULT _link_section rc=%r (evaluate ok=False, reason=classifier_exit_1, counts={})' % rc)
  "
  ```
- **原始输出**：
  ```
  [Link] WARN: classifier_exit_1 —— 跳过五桶摘要
  RESULT _link_section rc=0 (evaluate ok=False, reason=classifier_exit_1, counts={})
  ```
- **源码依据**：`pipeline/cli.py:945-947`
  ```python
  if r['reason'] and not r['counts']:
      print('[Link] WARN: %s —— 跳过五桶摘要' % r['reason'])
      return 0
  ```
- **结论**：分类器失败时 `evaluate` 返回 `ok=False, reason='classifier_exit_1', counts={}`，`_link_section` 命中早退分支 **return 0** ⇒ loop 的 link 段通过。A2 改动清单 5 条里**没有一条修 `cli.py:945-947`**（病灶段列了它，改动段漏了）。这是**新 fail-open**（相对 A2 的 fail-closed 目标）。且 rev2 已有 V7 修复「阶段失败时不跑 `_link_section`」（`git show b9045732a:...spec.md` 第 256-267 行），rev3 全文 grep 无 `V7`/`SKIPPED` ⇒ 该修复在 rev3 丢失。

### R3（高）A2「不修改基线 / 基线仍是 12-03 的 2」与 pass 路径自动写基线矛盾（换皮播种）

- **spec 行号**：77、84；`pipeline/link_check.py:84-88`
- **复现命令**（`/tmp/a2sim.py`，按 spec 语义实现 evaluate，4 条账本全匹配）：
  ```bash
  python3 /tmp/a2sim.py
  ```
- **原始输出（S1 段）**：
  ```
  --- S1 four known + ledger(evidence=file:line) => expect ok ---
    ok=True reason='' counts={'crt_boundary': 2, 'unit_not_linked': 0, 'declared_undefined': 274, 'signature_mismatch': 4, 'engine_sdk_boundary': 10} baseline_written=True formula_typeerror="TypeError: unsupported operand type(s) for -: 'list' and 'set'"
    baseline after run: {"buckets": {"crt_boundary": 2, "unit_not_linked": 0, "declared_undefined": 274, "signature_mismatch": 4, "engine_sdk_boundary": 10}, "generated_at": "2026-12-15T12:17:54"}
  ```
- **结论**：只要本轮通过，`evaluate` 的既有 pass 路径（`link_check.py:84-88`）就把**当前 counts 写进 `link_buckets_baseline.json`**，其中 `signature_mismatch=4`、`declared_undefined` 从 12-03 的 444 变成 274。spec line 84 称「基线仍是 12-03 的 2」在**第一次通过之后即不成立**；「不修改基线」只在第一轮前成立。这正是 rev2 R1 想避免的「把 4 固化进基线」，只是从「显式播种 `sig_count=4`」变成了「pass 路径顺手写入」——换皮播种。且 `link_buckets_baseline.json` 是 git 跟踪文件，此写入是**静默的、无 review 的基线变更**。
  （注：实测 S1 也顺带复现了 R1 的 TypeError：`formula_typeerror=...`；只有偏离 spec、改用 `raw_symbol` 提取后才走到 pass 路径。）

### R4（中高）A2「evidence 必填」只查字段存在，空串/占位符可满足

- **spec 行号**：79、82；A1 同类问题见 39
- **复现命令**：`/tmp/a2sim.py` S3（账本条目 `evidence=""`）
- **原始输出**：
  ```
  --- S3 ledger evidence="" (empty string placeholder) => expect fail per intent ---
    ok=True reason='' counts={..., 'signature_mismatch': 4, ...} baseline_written=True
  ```
- **结论**：spec 只要求「条目无 evidence 字段 → fail」，`evidence: ""`、`"TODO"`、`"docs/audit/x.md"`（不存在的文件）都能通过。A1 账本（`apply_blocked_structs.json`）的 `evidence` 字段同样没有任何校验。⇒ 「带证据指针」在门禁层是**可空声明**，不构成 fail-closed。

### R5（中高）A2「任一新增/消失 → fail」与改动#4 的公式自相矛盾：消失项通过

- **spec 行号**：80（「任一新增/消失 → fail」）vs 81（`sig_new = sig - known_blocker_keys`）
- **复现命令**：`/tmp/a2sim.py` S5（账本 4 条、buckets 只剩 3 条）
- **原始输出**：
  ```
  --- S5 one known disappeared (sig 3 vs ledger 4) => spec says 消失→fail ---
    ok=True reason='' counts={..., 'signature_mismatch': 3, ...} baseline_written=True
  ```
- **结论**：公式只判「当前 sig 里有不在账本中的项」（新增），不判「账本里有但当前 sig 中已消失的项」。spec line 80 的「消失 → fail」在改动#4 的实现下**不可达**。若按 line 80 实现，则需另写 `known - sig` 判据，spec 未给出。

### R6（中高）A4「重锚 compile_baseline ⇒ 两份 S2 基线一致」在 spec 自身前提下不成立

- **spec 行号**：108、113-114
- **复现命令**（用 spec 撰写时的 HEAD 前提：latest s2-only=182/229）：
  ```bash
  git show HEAD:data/status/baselines/latest.json > /tmp/head_latest.json
  python3 -c "
  import json
  d=json.load(open('/tmp/head_latest.json'))
  res=d.get('results',{}); s2=[v for k,v in res.items() if not k.startswith('s1:')]
  print('HEAD latest s2-only: %d/%d' % (sum(1 for v in s2 if v.get('status')=='ok'), len(s2)))
  c=json.load(open('data/status/compile_baseline.json'))
  print('compile_baseline after --update-baseline:', c['s2']['ok'], c['s2']['total'])
  "
  ```
- **原始输出**：
  ```
  HEAD latest s2-only: 182/229
  compile_baseline after --update-baseline: 231 231
  ```
- **结论**：`--update-baseline` 只把 `compile_baseline.json` 重锚成 231/231（`tools/compile_regression.py:60-71` 直接写 `data["s2"]`），**不会动 `baselines/latest.json`**。在 spec line 108 自己的前提（latest s2-only=182/229）下，重锚后 231/231 ≠ 182/229 ⇒ 一致性检查**仍触发**、`status --strict` **仍 exit 1**。spec line 113 的「⇒ 两份 S2 基线一致」是把两个独立动作（重锚 compile_baseline、刷新 latest.json）混为一谈。当前工作树里两者都是 231/231，是因为主线在 2026-12-15T12:18:57 另行跑了 `--save-baseline`/probe 刷新 latest（`latest.json` name=`20261215_121857`、`compile_baseline.json` ts=`2026-12-15T12:18:57.702171`），**不是 A4 重锚本身的效果**。
- **附带**：spec line 114 的行号「`preflight.py:124-129`」指向的是 `_loop_match` 的 docstring，不是一致性检查；一致性检查实际在 `preflight.py:262-268`（render）与 `cli.py:1166-1169`（cmd_status）。复核者按行号找不到对象。

### R7（中）A5 的 match `[metric]` 判据按字面不可达

- **spec 行号**：127
- **复现命令**：
  ```bash
  grep -n "metric\|matched " /tmp/chain1215.match.log | sed -n '1,6p'
  grep -c "reloc_mismatch=0" /tmp/chain1215.match.log
  ```
- **原始输出**：
  ```
  235:matched 3489/3865 symbols | L1 554 | partial 2701 | oob 1 (text_end 0 / file_end 1) | unmatched 631 | compile-skip 2 | unresolved-synth 233
  237:[metric] L1 字节 22127 | 重定位覆盖字节 4560 (20.6%) | 被跳过且双侧不同的隐藏差异字节 3208 (14.5% 的 L1 字节 / 70.4% 的重定位字节)
  238:[metric] 重定位站点值核对：total=38252 ok=6979 mismatch=0 unresolved=31273
  239:[metric] 重定位目标核对（符号法）：total=38252 ok=322 mismatch=1 unresolved=42 unaligned=37112
  243:L1 rate over matched: 554/3255 = 17.0%
  0
  ```
- **结论**：① 日志中**不存在**字面 `reloc_mismatch=0`——`pipeline/compare_pal3.py:839-841` 打印的是 `mismatch=%d`（字段名 `reloc_mismatch` 只在代码里，不在输出里）；② `L1 554` 出现在 `matched` 行（:235），**不在任何 `[metric]` 行**。spec 的「`[metric]` 行含 `L1 554` 与 `reloc_mismatch=0`」按字面永远不满足。意图（站点值 mismatch=0、L1=554）可用 `data/status/s4_baseline.json` 的 `stats.match_L1=554 / stats.reloc_mismatch=0` 表达（实测如此），但 spec 写死的是**不存在的日志字符串**。

### R8（中）A5 的 `report['tolerated'] == []` 是永真判据

- **spec 行号**：124
- **源码依据**：`pipeline/cli.py` `cmd_loop`：`tolerated` 只在 `name in red_gates` 时 append，`red_gates` 由 `preflight.known_red_gates()` 派生；A4 删掉文件口径启发式与「待测」分支后 `known_red_gates(collect_state()) == []` ⇒ `red_gates == set()` ⇒ **任何阶段都不可能被 tolerated** ⇒ `report['tolerated']` 恒为初始 `[]`。
- **复现**（静态推导，无需跑 loop）：
  ```bash
  python3 -c "
  import sys; sys.path.insert(0,'pipeline')
  import preflight
  st=preflight.collect_state()
  red=preflight.known_red_gates(st)
  print('known_red_gates =', red)
  print('red_gates =', {g['gate'].split(' → ')[0].replace(' all','') for g in red})
  "
  ```
  （注：此输出取自主线已实现 A4 后的工作树；spec 原文的改动意图即让 `known_red_gates == []`。）
- **结论**：该判据**不能发现任何回归**（即使某阶段失败，也只会进 `failed` 而非 `tolerated`，而 `tolerated==[]` 仍成立）。它与 rev2 R7 的「永真」警告同型，rev3 未修。

### R9（中）B0 工具硬编码 293：population 290 时产物元数据自相矛盾

- **spec 行号**：134；`tools/unresolved_provenance.py`（`generated_at` 与 `source` 均硬编码）
- **复现命令**（`/tmp/b0root` 影子根，输入 symlink 到仓库当前 census=290）：
  ```bash
  cd /tmp/b0root && python3 tools/unresolved_provenance.py
  python3 -c "import json;d=json.load(open('/tmp/b0root/data/status/unresolved_provenance.json'));print(d['source'],'|',d['generated_at'],'|pop',d['population'],'|obj_defined',d['obj_defined'])"
  head -1 /tmp/b0root/docs/audit/2026-12-15-unresolved-provenance.md
  grep -n "293" /tmp/b0root/docs/audit/2026-12-15-unresolved-provenance.md
  ```
- **原始输出**：
  ```
  {"population": 290, "counts": {...}, "blockers": {...}, "immediate_eliminable": 0, "obj_defined": 0, "obj_manifest": "/tmp/b0root/data/status/match_objs/64e9be3d0ccfc360/manifest.json", "top20": 20}
  data/status/link_census.json unresolved 293 | 2026-12-15T06:30:00+08:00 |pop 290 |obj_defined 0
  # 293 条未解析符号 VA 级四值溯源（#778，只读）
  1:# 293 条未解析符号 VA 级四值溯源（#778，只读）
  52:## §4 全量 293 条
  ```
- **结论**：`population == 290` **可达**（当前 census 就是 290），但工具的 `source` 字段硬编码 `unresolved 293`、markdown 标题与 §4 硬编码 293、`generated_at` 硬编码 `2026-12-15T06:30:00+08:00` ⇒ 重生成产物会说「来源 293」而人口 290，**provenance 元数据自相矛盾且时间戳不推进**。spec 只判 `population==290`，未判 `source`/`generated_at`，故这条缺陷会带着「绿判据」进入产物。

### R10（中）B0「obj_defined 口径在文档里声明」不可达；工具与 manifest 均 untracked、不可复现

- **spec 行号**：134
- **复现命令**：
  ```bash
  grep -n "obj_defined\|obj_manifest\|口径" /tmp/b0root/docs/audit/2026-12-15-unresolved-provenance.md   # 无输出
  git ls-files tools/unresolved_provenance.py data/status/unresolved_provenance.json              # 无输出 = 未跟踪
  git status --porcelain data/status/ | grep match_objs                                          # ?? = 未跟踪目录
  ```
- **原始输出**：三条命令均无匹配行（生成 md 里没有 obj_defined/口径 声明；`tools/unresolved_provenance.py` 与 `data/status/unresolved_provenance.json` 均未被 git 跟踪；`data/status/match_objs/` 为 `??` 未跟踪目录）。另外 tracked 的 `data/status/unresolved_provenance.json` 指向 `data/status/match_objs/46314738432f79e4/manifest.json`，该文件**已不存在**（`manifest exists: False`），实跑时工具改选 `64e9be3d0ccfc360/manifest.json`（970 objs）且 `obj_defined=0`。
- **结论**：① spec 要求「obj_defined 口径在文档里声明」，但工具生成的文档**没有任何 obj_defined 口径文字** ⇒ 判据按字面不可达；② 「取最新合格 manifest」依赖**未跟踪的本地构建产物**，clean checkout 上 `obj_manifest=None`、`obj_defined=0`，不可复现；③ 同一个 census 在不同机器上会选出不同 manifest，B0 的产物不确定。

### R11（中）A1 的 `[5b]` fail-loud 出口绕过 flush 与账本（spec 未覆盖）

- **spec 行号**：41-52（收尾伪码只覆盖 `s_fail` 与 strict-drift）；`pipeline/ida/apply_annotations.py:3551-3557`
- **源码依据**：
  ```python
  log("[5b] FAIL-LOUD: %d 个方法类型应用失败 — 数据病信号, 终止 apply。" % _sm_fail)
  ...
  with open(LOG_FILE, 'w', encoding='utf-8') as _lf:
      _lf.write('\n'.join(log_lines))
  idc.qexit(1)
  ```
- **现状**：apply 日志 `:329 [5b] Struct-method types: ok=3487 skip=7(multi-claim/non_virtual) fail=0` ⇒ 当前潜伏，不触发。
- **结论**：`_sm_fail` 非空时脚本在 epilogue 之前 `qexit(1)`，**无 lvar flush、无账本写入、无 `[save] database flushed`**。A1 的「收尾顺序固定」与效果判据（日志同时出现 `[BLOCKED]` 与 `[save]`）在这个出口下不成立。spec 应显式声明 [5b] 的处置（要么同样 fall-through，要么明确它不属于 A1 范围并说明后果）。

### R12（中低）A1 的 `annotation_sha256` 记录但不参与匹配（R9 未闭环）；账本「谁写、能否自动写」未规定

- **spec 行号**：39、53
- **证据**：spec 匹配键 `(struct, reason_code, err)` **不含 `annotation_sha256`**；在途实现 `pipeline/ida/blocked_ledger.py`（untracked）的 `record_run()`/`write_ledger()` 每轮都重写账本（更新 `last_seen`/`last_run`/`generated_at`），虽然不自动新增 `entries`，但**账本文件每轮变化**且 spec 未规定「entries 只允许人工增删」。
- **结论**：① R9（同症状不同根因）未闭环：同一 struct+reason+err 但 annotation 已变 ⇒ 仍被判 known，账本不感知；② 账本的写入权限/生命周期在 spec 中是空白，实现者自行决定（在途实现选择每轮自动写），这正是「自动写入绕过 review」的风险面——至少 `generated_at`/`last_run` 每轮变，review 无法只看 diff 判断 entries 是否被改。

### R13（低）A3 的前提在实现时已失效（HEAD 成立，工作树已过时）

- **spec 行号**：88
- **复现命令**：
  ```bash
  # HEAD（spec 撰写时）前提
  python3 -c "..."  # 用 /tmp/head_latest.json 与当前 census 做 _compare
  ```
- **原始输出（HEAD 前提）**：
  ```
  vanished count: 8
    ('s1:pal3/src/Misc/CEffTemplate.h', 'ok', 0)
    ('s1:pal3/src/Misc/CEffCamera.h', 'ok', 0)
    ('s1:pal3/src/Misc/UIButton_UIBUTTON_STATE.h', 'ok', 0)
    ('s1:pal3/src/Misc/UIStaticFlex_State.h', 'ok', 0)
    ('s1:pal3/src/Misc/GameObject.h', 'ok', 0)
    ('s1:pal3/src/Misc/gbOctree.h', 'ok', 0)
    ('s1:pal3/src/Misc/CPKTableU.h', 'fail', 1)
    ('s1:pal3/src/Misc/CEffTime.h', 'ok', 0)
  fail vanished: [('s1:pal3/src/Misc/CPKTableU.h', 'fail', 1)]
  ```
- **原始输出（当前工作树，12:18:57 已被 `--save-baseline` 刷新）**：
  ```
  key in latest: False
  vanished: 7 statuses: {'ok'}
  has_regression(per --check logic): False
  ```
- **结论**：spec line 88 的「8 条 vanished 中仅 CPKTableU.h（fail）」在 HEAD 上**成立**；但 `probe`/`--save-baseline` 刷新 latest 后该键自然消失，A3 的手工 `pop` 与 `--save-baseline` 效果等价。spec 未提示这一点，A3 在实现时已过时（且它修的是「基线没刷新」的症状，不是「vanished 判据过严」的根因）。

### R14（低）rev3 丢失 rev2 的 V7/V8/Phase C/ev_id；§2 声称 C1–C3 但全文无 Phase C

- **spec 行号**：22（「C1–C3（固化）」）、145-146（B3 仅写「登记 ev id」）；全文无 Phase C 章节
- **复现命令**：
  ```bash
  grep -n "V7\|SKIPPED\|999\|ev_id\|blocked_ledger" docs/superpowers/specs/2026-12-15-loop-gate-and-link-closure-design.md
  ```
  （无输出）
- **对比**：`git show b9045732a:docs/superpowers/specs/2026-12-15-loop-gate-and-link-closure-design.md` 含 V7（阶段失败不跑 `_link_section`）、V8（删 `load_census` 999 回退）、`pipeline/ida/blocked_ledger.py` 模块、ev_id/evidence_ledger 登记、§5 Phase C 正文。
- **结论**：rev3 不是 rev2 的增量修正，而是**大面积删减**：已成立的 V7/V8 修复与 Phase C 固化章节未继承，且 §2 仍声称「做 C1–C3」。文档自相矛盾，且丢失了 R2 类缺陷的既有修复。

### R15（低）spec 行号引用错误（A4 一致性检查）

- **spec 行号**：114
- **证据**：`preflight.py:124-129` 是 `_loop_match` 的 docstring（见 `nl -ba pipeline/preflight.py | sed -n '115,127p'`），一致性检查实际在 `preflight.py:262-268` 与 `pipeline/cli.py:1166-1169`。
- **结论**：不影响设计本身，但会误导复核者与实现者按行号定位。

---

## 2. 能失败的证伪用例（≥3，实跑；命令 + 期望 vs 实测）

| # | 用例 | 命令 | 期望（spec 判据） | 实测 | 结论 |
|---|---|---|---|---|---|
| F1 | A2 公式类型 | `python3 -c "...; print(sig - known)"`（R1） | 计算出 `sig_new` 并可判 ok/fail | `TypeError: unsupported operand type(s) for -: 'list' and 'set'` | 按字面不可实现 |
| F2 | A2 分类器失败（调用方） | monkeypatch `link_check.evaluate` → `cli._link_section()`（R2） | `_link_section` 返回 1（fail-closed） | `rc=0`，打印 `[Link] WARN ... 跳过五桶摘要` | fail-closed 被绕过，loop 放行 |
| F3 | A2 evidence 占位 | `/tmp/a2sim.py` S3（`evidence=""`） | 拒绝无证据豁免 → fail | `ok=True`，且基线被写 | 占位符可满足「必填」 |
| F4 | A2 已知项消失 | `/tmp/a2sim.py` S5（sig 3 vs 账本 4） | spec line 80「消失 → fail」 | `ok=True` | 判据与公式矛盾 |
| F5 | A4 重锚即一致 | HEAD latest(182/229) + 重锚 compile(231/231)（R6） | 两份 S2 基线一致 | `182/229` vs `231/231`，仍不一致 | 重锚不解决 spec 前提下的矛盾 |
| F6 | A5 match 字面判据 | `grep "reloc_mismatch=0" /tmp/chain1215.match.log`（R7） | 命中且 `L1 554` 在 `[metric]` 行 | `0` 命中；`L1 554` 在 `matched` 行 | 字面判据不可达 |
| F7 | B0 硬编码 293 | `/tmp/b0root` 影子根跑 provenance（R9） | `population==290` 且来源=290 | `population 290`，但 `source`=`unresolved 293`、md 标题 293、`generated_at` 硬编码 | 产物自相矛盾 |
| F8 | A3 前提 | HEAD latest `_compare`（R13） | 键存在、`has_regression=True` | HEAD 上成立；工作树上键已不存在、`has_regression=False` | A3 实现时已过时 |

---

## 3. 正面核对（哪些判据确实可达）

- **A1 happy path 可达**：主线在途跑出的 `pipeline/ida/_logs/apply_annotations_log.txt` 第 386-387 行已有：
  ```
  386:[BLOCKED] 4 struct(s) failed to import, all known-blocked — see data/status/apply_blocked_structs.json
  387:[save] database flushed (user lvar settings 持久化)
  ```
  ⇒ spec line 60 的「日志同时出现 `[BLOCKED] 4 known` 与 `[save] database flushed`；rc=0」在实现后可达（但 R4/R11/R12 的缺陷不影响这条 happy path 的可达性）。
- **A2 新增第 5 条会 fail**（在偏离 spec 的实现下）：`/tmp/a2sim.py` S2 → `ok=False reason='signature_mismatch_new:1'`。⇒ 「新增 fail」这条判据本身可达，但前提是实现者先把 spec 的 TypeError 公式改掉。
- **A2 账本删除 → fail-closed**（在实现者按 `sig_new` 推导的前提下）：S4 → `ok=False reason='known_blockers_ledger_missing'`。**但 spec 没有写「账本缺失」的判据**（A2 单测清单只有「无 evidence 字段」和「分类器失败」），故该行为依赖实现者自行选择，属未规定项。
- **A5 的 `--expect-s2 231/231`、`--expect-errors 0`、`unresolved 290`、`L1 554` 与当前数据一致**：`probe_census.json` s2 231/231、errors 0；`link_census.json` unresolved 290；`s4_baseline.json` match_L1 554。
- **A3 的 `indent=2` 与 `save_baseline` 一致**：`tools/regression_detector.py:152` 为 `json.dump(baseline.to_dict(), f, indent=2, ensure_ascii=False)`，与 spec line 96 的 dump 参数一致（此项正确）。

---

## 4. 剩余风险

1. **工作树在复核期间被主线并发修改**：`pipeline/preflight.py`、`tools/compile_regression.py`、`pipeline/ida/apply_annotations.py`、`data/status/baselines/latest.json`、`data/status/compile_baseline.json` 在 12:18 前后被改/刷新。本报告中「当前状态」类读数会随时间漂移；凡涉及 spec 撰写时前提的结论均以 `git show HEAD:...` 快照为准（R6、R13）。
2. **B0 工具未入 git**（`tools/unresolved_provenance.py` 为 `??`）：clean checkout 上无法执行 B0；`data/status/match_objs/` 也未跟踪，`obj_defined` 不可复现（R10）。
3. **A1/A2 的单测尚未落地**：spec §5 要求每阶段 ≥1 个能失败的证伪用例，但 `tests/test_apply_known_blockers.py`、`tests/test_link_check.py` 的改动在复核时未见（工作树只有 `pipeline/ida/blocked_ledger.py` 实现）。spec 的「同名不同 err → rc=4」单测若按在途实现（匹配键 `(struct, reason)` 而非 `(struct, reason_code, err)`）会**失败**——实现比 spec 弱。
4. **A1 strict-drift 后移改变中止时机**：原实现 strict-drift 在 struct import 后、vtable/globals 前 `qexit(3)`；移到 flush 后意味着 IDB 已被完整修改才退出 3，且 strict 与 `exit_code=4` 的优先级未规定（spec line 50-51 先 strict 后 exit_code，strict 会覆盖 4）。
5. **`tools/compile_regression.py:110` 硬编码 `/204`**（`Baseline S2: %d/204`）：与当前 229/231 单元数不符，属既有缺陷（主线在途已修，但 spec 未提）。
6. **A5 的 `report['tolerated']` 永真**导致 loop 的「容忍」通道实际失效：任何阶段失败都直接进 `failed` 并中断后续阶段，`tolerated` 永远空（R8）。
7. **B1/B2 无对应复核判据**：B1 只要求「每条产出 evidence 文件:行 + 判定」，未要求 evidence 可验证（如文件存在、行号在界内）；B2 的「失败即回滚」未定义回滚判据与命令。

---

## 4.5 未验证项清单（本轮未实测，明确标注）

- A1「同名不同 err → rc=4」「账本缺失 → rc=4」：spec 只写了单测清单，复核时 `tests/test_apply_known_blockers.py` 不存在，未实跑。
- A1 `[5b]` fail-loud 绕过 flush（R11）：仅静态读代码与当前日志 `[5b] fail=0`，未构造 `_sm_fail>0` 的实测。
- A2 账本缺失 → fail-closed：`/tmp/a2sim.py` S4 是按 `sig_new` 推导的**仿真实现**，非仓库真实实现；仓库当前 `link_check.py` 尚无账本逻辑。
- A3「把任一 ok 的 vanished 单元改 fail → True」：未做合成测试（只读约束下不改基线）；仅验证 vanished 判据与 `--check` 逻辑。
- A5 全链 `loop` 实跑、`--expect-l1 554` 的 `_loop_last.json` 实际形状：只读约束禁止跑 loop，未实测。
- B0 在 clean checkout（无 `match_objs/`、无未跟踪工具）上的行为：仅静态推断，未做干净副本实验。
- 主线在途实现（`blocked_ledger.py`、`preflight.py`、`compile_regression.py`）与 spec 的偏差：已读 diff，但未运行其单测。

## 5. 结论与建议

**VERDICT: refuted。**

rev3 的核心方向（用逐条具名账本替代播种基线、把 strict-drift 移到 flush 后、删掉「待测」假红）是对的，但**当前 spec 文本**在以下方面不能直接落地或不能证明其判据成立：

1. **A2 必须重写公式与调用方**：`sig` 是 dict 列表，需先提取 `(raw_symbol, bucket)`；同时必须修 `cli.py:945-947` 的早退（否则 fail-closed 无效），并把「消失 → fail」写成可执行的 `known - sig` 判据。
2. **A2/A1 的 evidence 校验必须查值**：至少要求非空、含 `文件:行` 形式、文件存在；否则「证据必填」是可空声明。
3. **明确账本的写入权限**：entries 只允许人工增删；apply 只能写 `last_run`/`last_seen`（在途实现如此），并在 spec 里写明，否则「自动写入绕过 review」无法审计。
4. **A4 不能只重锚 compile_baseline**：要么同时刷新 latest（明确写成两步），要么把一致性检查改为「同总体比较」；spec line 113 的推断需改写。
5. **A5 判据改为结构化读数**：`s4_baseline.stats.match_L1 == 554`、`reloc_mismatch == 0`、`rsite_mismatch == 1`，不要在日志里 grep 不存在的 `reloc_mismatch=0` 字符串。
6. **B0 工具需入 git 并去掉硬编码**：`source`/`generated_at`/markdown 标题/§4 的 293 必须由 census 动态生成；`obj_defined` 口径要写进工具输出；`match_objs` 依赖要么纳入可复现产物，要么在 spec 里降级为「本机观测」。
7. **继承 rev2 的 V7/V8/Phase C/ev_id**，并修正 §2 的「C1–C3」声明。

在上述问题修掉并重跑独立复核（spec §5 的「第 3 轮不过回架构层」）之前，rev3 不应作为实现依据。
