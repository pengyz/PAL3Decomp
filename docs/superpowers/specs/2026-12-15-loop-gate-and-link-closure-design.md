# loop 门禁恢复与链接闭合 pilot 设计（2026-12-15，rev2）

> **修订记录**
> - rev1（`83c1efc88`）：初版。
> - **rev2**：`spec-redteam` 独立对抗复核结论 `refuted`
>   （报告 `docs/audit/2026-12-15-spec-adversarial-review.md`，V1–V11）。
>   本版逐条修订：
>   V1 → A1 改「fall through 收尾」并让 lvar flush 可被观测；
>   V2 → A1 改为单一收集点 + `classify_struct_failure` 纯函数 + **err 全串精确匹配**，
>        删除不存在的 `import_exception`；
>   V3 → A2 分类器失败/buckets 不可读一律 **fail-closed**；
>   V4 → A2 棘轮 `prev_sig` 取值来源唯一化（`sig_count` 缺失时读
>        `buckets.signature_mismatch`），并显式播种 `sig_count=4`；
>   V5 → A3 改为**手工删单键**并给出确切命令与 diff 复核（不引用不存在的入口）；
>   V6/V9 → A4 门禁诚实化：`known_red_gates` 去启发式改实测、`_s2_of_latest` 只算 s2、
>        **退役阶段级 TOLERATED**；
>   V7 → A4 阶段失败时不跑 `_link_section`；
>   V8 → A2 删除 `load_census` 的 999 魔法回退；
>   V10 → A3 明确 vanished 判据与前缀无关（当前仅 `s1:pal3/src/Misc/CPKTableU.h` 触发）；
>   V11 → Phase B 增加 B0「按当前 census(290) 重生成 provenance」。

## 1. 背景与问题

`python pipeline/cli.py loop` 是项目声明的**唯一验证读数通道**（CLAUDE.md 验证铁律），
但在 HEAD `63e5d05d5` 上它跑不完，原因是**三处相互独立的问题**叠在一起：

1. **apply 被 4 个 blocked UDT 的退出码挡死**：`apply_annotations.py:4382` 在 `s_fail` 非空时
   `qexit(4)`（`apply && export && codegen` 链断在第一环）。这 4 类是
   `CEffCamera / CEffTemplate / CEffTime / GameObject`（`binary_size=4`，基类 36/56），
   #761（`docs/audit/2026-12-14-ceff-gameobject-size.md`）只读取证已判 **C 级：无二进制证据**
   （PAL3 镜像内既无 ctor 入口，也无 `operator new(48/60)` 调用点；GameObject 注解的 ctor
   `0x0056A9C0` 实际是 `.rdata` 表）。**因此本轮不能用「认证 binary_size」解除**——
   那需要伪造证据，违反证据纪律。
2. **link 门禁的失败原因与文案不符**：`pipeline/link_check.py:evaluate` 的
   `ok=False` 来自 `reason='signature_mismatch:4'`，但 `pipeline/cli.py:_link_section`
   打印的是 `REGRESSION: 真缺口 444 → 274（增长，基线不刷新）`——引用的是
   `link_buckets_baseline.json` 的旧 `declared_undefined=444` 与当前 274，
   既不是真实原因，字面上还是“下降却报增长”。
   另有两条 fail-open：分类器崩溃/非零、buckets 不可读时 `evaluate` 返回 `ok=True`。
3. **probe 因“单元从 census 蒸发”退出 1**：`s1:pal3/src/Misc/CPKTableU.h` 在
   `data/status/baselines/latest.json` 中仍有条目，本次 census 中已不存在；
   `regression_detector` 把 vanished 单元视同回归。

**另有两处门禁诚实性问题（对抗复核新增）**：
- `preflight.known_red_gates` 用 `(cok,ctot)!=(lok,ltot)`（compile_baseline 160/229 vs
  latest 925/995）把 `codegen all → compile_regression` 判为“恒红”——实跑
  `tools/compile_regression.py` **RC=0**（`Net change: +71 files`，160 个基线 ok 文件全部仍 ok）。
  这是**文件口径启发式假阳性**，且 `preflight._s2_of_latest` 把 latest.json 的 s1+s2 混算。
- `pipeline/cli.py:1296` `tolerated = name in red_gates` 是**阶段级**放行，
  `red_gates={'codegen','match'}` 时 codegen 内部 probe s2 失败（`cli.py:554-562`）、
  snapshot 失败（`:569-573`）、参数名 lint（`:582-587`）、不变量 lint 等真实失败**全部被吞**。
  这是 fail-open，不是“容忍已知红”。

## 2. 目标与非目标

**目标**
- G1 `cli.py loop` 一轮跑完（`apply→export→codegen→probe→match`），**五段 rc=0**，
  `_loop_last.json` 落盘，读数可复算：S2 231/231、unresolved 290、L1 554。
- G2 三处问题各自被**真实语义**修复，而不是靠放宽门禁吞掉信号：
  已知阻塞有显式账本、link 门禁按真实原因判定与打印、vanished 单元经确认后显式重锚。
- G3 门禁诚实化：已知红必须**实测**，阶段级 TOLERATED 退役（fail-closed）。
- G4 在此基础上完成链接层闭合 pilot 的第一批（四值工作单优先桶），
  每批 ≤5 条，逐条登记证据与读数。
- G5 **对抗复核**（每阶段）：独立 subagent 的任务是**反驳**而非确认——不得预先告知本设计的结论，
  只给 spec、命令与产物；必须给出攻击向量与证据；结论只能是 `refuted`（找到反例）或
  `survived`（攻击全部被既有门禁挡住），并落 `docs/audit/2026-12-15-<phase>-adversarial-review.md`。

**非目标（明确不做）**
- 不为 4 个 UDT 伪造 `binary_size`；不做 `operator new/ctor` 深考古（另卡，不在本轮）。
- 不碰 87 条 `between_std_methods` 与 43 条 `sub_skip`（历史实测整批回滚）。
- 不改 `pal3/src` 手写代码；不引入新的旁路脚本代替 CLI。
- 不放松 `regression_detector` 的 vanished 判据本身；只在确认合法消失后重锚基线。
- 不改动 `create_fixed_struct` 的返回契约（20+ return 点）；reason_code 走**归类函数**，
  并把匹配粒度收紧到 err 全串。

## 3. 设计

### Phase A — 恢复唯一门禁

#### A1 apply 已知阻塞记账（退出码语义分层 + 收尾可见）

**新模块** `pipeline/ida/blocked_ledger.py`（纯 Python，不 import IDA 模块，可单测）：

```python
LEDGER_REL = os.path.join('data', 'status', 'apply_blocked_structs.json')

def classify_struct_failure(err: str) -> str:
    """把 apply_annotations 收集到的 err（自由文本）归类为 reason_code。

    这是**归类函数**，不是“从自由文本反解签名”：reason_code 只用于把失败族分桶，
    真正的匹配键是 (struct, reason_code, err 全串精确相等)。
    """

def load(path) -> dict:      # {struct_name: {reason_code, err, evidence, ev_id}}
def classify(failures, ledger) -> (known: list, unexpected: list)
    # failures: list[(struct_name, err)]；known 需三者全等：struct + reason_code + err
```

**收集点只有一个**：`pipeline/ida/apply_annotations.py:3371`
`s_fail.append((sname, err))`。`create_fixed_struct` 无 try/except，异常走顶层
`qexit(1)`（`apply_annotations.py:4401-4423`）——**不存在 `import_exception` 路径**，
本设计不引入该 reason_code（rev1 的“两个失败点”表述作废）。
INCOMPLETE 重试分支（`:3352-3364`）不是收集点。

**账本** `data/status/apply_blocked_structs.json`（本轮 4 条；每条写入前先
`tools/evidence_ledger.py add` 登记，账本 `ev_id` 填该 id，不预填）：

```json
{
 "version": 1,
 "entries": [
  {"struct": "CEffCamera",
   "reason_code": "incomplete_udt_shell",
   "err": "<apply 日志里该类的完整 err 文本，逐字>",
   "evidence": ["docs/audit/2026-12-14-ceff-gameobject-size.md"],
   "ev_id": "ev-NNNN"}
 ]
}
```

**匹配键 = `(struct, reason_code, err)` 三元全等**。同 struct 换一条仍含 `incomplete`
字样的新 err ⇒ 不命中 ⇒ `unexpected` ⇒ FATAL（rev1 的粗粒度放行被堵死）。

**退出语义（改 `apply_annotations.py:4382-4397` 收尾段，顺序重排）**：

```python
    exit_code = 0
    if s_fail:
        known, unexpected = blocked_ledger.classify(s_fail, blocked_ledger.load(LEDGER_REL))
        if unexpected:
            log("[FATAL] %d struct(s) failed to import — exiting non-zero so the "
                "`apply && export && codegen` chain stops here." % len(unexpected))
            exit_code = 4
        else:
            log("[BLOCKED] %d struct(s) 命中已知阻塞账本，放行（新失败/新 err 仍会 FATAL）"
                % len(known))
        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            f.write('\n'.join(log_lines))

    # [L-VAR 修 2026-11-11] ... 显式保存（保留原注释）
    import ida_loader
    ida_loader.save_database(None, 0)
    log("[save] database flushed (user lvar settings 持久化)")
    with open(LOG_FILE, 'w', encoding='utf-8') as f:      # 新增：让收尾可被观测
        f.write('\n'.join(log_lines))
    idc.qexit(exit_code)
```

- **不得在 `s_fail` 分支内提前 `qexit`**：`qexit` 位于 `ida_loader.save_database` 之前，
  rev1 的“分支内改 qexit(0)”会**继续跳过 lvar flush**（对抗复核 V1 实证：
  `apply_annotations_log.txt` 无 `[save] database flushed` 行）。
- `qexit(0)`/`qexit(4)` 统一移到 flush 之后，退出码由 `exit_code` 决定。
- **验收新增**：apply 日志必须含 `[save] database flushed`（已知阻塞与正常路径都要有）。

**理由**：R4（`apply_annotations.py:4382` 注释）要求“导入失败必须反映到退出码”。
本设计保留该信号：账本只放行**逐条已记录**的失败（struct + reason + err 全等），
任何新增或变化仍然 FATAL。账本变化本身必须经独立复核。

**测试** `tests/test_apply_blocked_ledger.py`：
- 4 类全命中（struct+reason+err 全等）→ `unexpected == []`；
- 混入一个账本外类名 → 该名在 `unexpected`；
- 同名但 `reason_code` 不同 → `unexpected`；
- 同名同 reason 但 `err` 文本不同 → `unexpected`（rev1 缺失的关键用例）；
- 账本缺失/损坏 → 全部落入 `unexpected`（fail-closed）。

#### A2 link 门禁：fail-closed + sig 棘轮 + 按真实原因打印

**判定**（`pipeline/link_check.py:evaluate`）：
- **fail-closed**：分类器 OSError / 非零 / buckets 不可读 ⇒ `ok=False`，
  `reason='classifier_oserror:...' / 'classifier_exit_N' / 'buckets_unreadable'`，
  **不写基线**（rev1 保留 `ok=True` 的 fail-open 作废；`tests/test_link_check.py:59-62`
  `test_missing_classifier_is_advisory` 随之改为 fail-closed 断言）；
- 保留 `gap_growth` 判据（`declared_undefined` 相对基线增长 → 失败）；
- `sig` 改为**棘轮**：`prev_sig` 取值**唯一化**——
  `baseline['sig_count']` 存在则取之；否则取 `baseline['buckets']['signature_mismatch']`；
  两者都缺则视为 0（等价于“首次比较必失败”，不是静默通过）。
  `len(sig) > prev_sig` → `ok=False, reason='signature_mismatch:%d->%d'`；
  相等或下降 → 通过；
- 通过时基线同时写 `buckets` 与 `sig_count`。

**播种（一次性，需 commit 说明理由）**：`link_buckets_baseline.json` 显式写入
`"sig_count": 4`（当前值），理由：4 条在 2026-12-03 时都在 unresolved 中，
因“ok 单元里出现定义”被重分类为 signature_mismatch（分类迁移，非新退化）。
播种后棘轮语义清晰：增长失败、下降通过、基线只降不升。
（rev1 “旧基线无键视为 0 + 测试期望 2->4”自相矛盾，作废。）

**打印**（`pipeline/cli.py:_link_section`）：按 `r['reason']` 分派：
- `signature_mismatch:prev->cur` → `[Link] 门禁失败：签名不匹配 cur 条（prev→cur），
  需对照 sig_model 修正；基线不刷新`；
- `gap_growth:prev->cur` → 保留“真缺口 prev → cur”口径（此时数字同属 `declared_undefined` 桶）；
- `classifier_*` / `buckets_unreadable` → `[Link] 门禁失败：%s（分类器未产出有效结果）`；
- 其它未知 reason → 原样打印 reason，不编造；
- `reason` 非空且 `counts` 为空 ⇒ **返回 1**（fail-closed），不再 `return 0`。

**顺带修 V8**：`tools/link_unresolved_classify.py:66-97` 的 999 魔法回退删除——
`auto` 一律用 live census；census 缺失/不可读 ⇒ 非零退出（由 evaluate 判 fail-closed）。
（该回退在当前数据下永不触发，一旦未来出现 999 会用陈旧 census 分类，是静默地雷。）

**测试** `tests/test_link_check_sig_ratchet.py`：
- fixture 显式含 `buckets.signature_mismatch=2`、无 `sig_count` → sig=4 时失败且
  reason 含 `signature_mismatch:2->4`；
- 播种 `sig_count=4` 后 sig=4 → 通过且基线被刷新（写回 `sig_count=4`）；
- sig 下降 → 通过并写回更小 `sig_count`；
- `gap_growth` 仍优先失败；
- 分类器非零 / buckets 损坏 → `ok=False` 且基线 mtime 不变；
- `_link_section` 的格式化函数（抽成纯函数 `format_gate_reason(r)`）对四种 reason 输出正确文案。

#### A3 vanished 单元重锚（手工单键 + 判据不变）

- 核实 `s1:pal3/src/Misc/CPKTableU.h` 确实已删除且不再进编译单元：
  `ls pal3/src/Misc/CPKTableU.h`（不存在）+ `pal3/src/Misc/tagCPKTable.h` 仍在；
  记录命令与输出。
- **手工删除** `data/status/baselines/latest.json` 中该**单键**（`tools/regression_detector.py`
  无 `--update-baseline`；`--save-baseline` 会全量重建并删掉全部 vanished 键，
  含 7 条 ok，故不可用）：

  ```bash
  cp data/status/baselines/latest.json /tmp/latest.before.json
  python3 - <<'PY'
  import json
  p='data/status/baselines/latest.json'
  d=json.load(open(p,encoding='utf-8'))
  d['results'].pop('s1:pal3/src/Misc/CPKTableU.h')
  json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
  PY
  diff <(python3 -c "import json;print('\n'.join(sorted(json.load(open('/tmp/latest.before.json'))['results'])))") \
       <(python3 -c "import json;print('\n'.join(sorted(json.load(open('data/status/baselines/latest.json'))['results'])))")
  ```

  diff 必须**只少这一条**；`git diff -- data/status/baselines/latest.json` 复核。
- 重跑 `python3 tools/regression_detector.py --check`（或经 probe）⇒ 0 vanished 失败。
- **不改** vanished 判据。注意判据与前缀无关：对 `status != 'ok'` 生效，
  s1/s2 任一单元都可能触发（当前只有该 s1 header 触发，是数据巧合，不是规则）。
- 回归测试：合成一个 `status='fail'` 的 vanished 单元 → 检测器仍判回归
  （证明判据未被放宽）。

#### A4 门禁诚实化（对抗复核新增，rev2）

1. **`preflight.known_red_gates` 去启发式**：
   - 删除 `(cok,ctot)!=(lok,ltot)` 的 compile_baseline/latest 对比
     （两者是**不同工具的不同口径基线**，比较无意义，是假阳性根源）；
   - compile_regression 只有在**实测**非零时才算红：`collect_state` 增加
     `compile_regression_live`（跑 `PYTHONDONTWRITEBYTECODE=1 python3 tools/compile_regression.py`
     取 rc 与失败文件清单）；`known_red_gates(state)` 有 live 结果时据其判红，
     无 live 结果时不报红；
   - 删除 `match → L1 棘轮（待测）` 占位项：**测不出来 ≠ 红**；
     保留 `live_l1 < ratchet` 的真回归判红。
2. **`preflight._s2_of_latest` 只统计 s2 键**（latest.json 里 `s1:` 前缀 766 条、
   无前缀 s2 229 条；混算的 995 与 compile_baseline 的 229 不可比）。
   status 展示改为分别打印 s1/s2。
3. **退役 loop 阶段级 TOLERATED**（fail-closed）：
   `pipeline/cli.py:1296` `tolerated = name in red_gates` 删除；任何阶段非零一律
   `break` + exit 1。`red_gates` 仅用于**信息展示**与 `_loop_last.json` 记录。
   理由：阶段级放行会吞掉阶段内部任意真实失败（对抗复核 V6 实证），
   而“已知恒红”本身是启发式假阳性；真红必须修，不能容忍。
4. **阶段失败时不跑 `_link_section`**：`pipeline/cli.py:1320-1325` 无条件调用
   会拿陈旧 census 判过并刷新 link 基线（对抗复核 V7）。
   改为仅当 `report['failed']` 为空时执行；否则打印
   `[Link] SKIPPED (stage failed: <name>)`。

**测试** `tests/test_preflight_red_gates.py`：
- 注入 `compile_regression_live={'rc':0}` → 不报红；`{'rc':1,'failures':[...]}` → 报红；
- 无 live 结果 → 不报红；
- `live_l1 < ratchet` → 报红；`live_l1 is None` → **不报红**；
- `_s2_of_latest` 对 `{'results':{'s1:x':{'status':'ok'},'a.cpp':{'status':'ok'},'b.cpp':{'status':'fail'}}}`
  返回 `(1,2)`（只算 s2）；
- loop 失败后 `_link_section` 不被调用（用 monkeypatch 记录调用）。

#### A5 全链跑通

```
python3 pipeline/cli.py loop --expect-s2 231/231 --expect-l1 554
```

期望：五段 `apply/export/codegen/probe/match` **rc 全 0**，**无 TOLERATED 条目**；
`_loop_last.json` 中 `s2_ok=231/s2_total=231`、`L1=554`；exit 0。
`preflight` 打印“已知恒红门禁（0 条）”。

**注意**：`match` 阶段会刷新 `data/status/s4_baseline.json`（棘轮只显式前进）；
本轮不改 s4 棘轮。

### Phase B — 四值工作单第一批

**B0 重新生成工作单**：`data/status/unresolved_provenance.json` 基于 293 快照
（generated 06:30），当前 census 已 290。先用
`python3 tools/unresolved_provenance.py` 按当前 `data/status/link_census.json` 重生成，
再取桶（避免用陈旧清单工作）。

**输入**：B0 产物的两个桶：`not_in_identity`（47 量级）与 `data_symbol`（31 量级）。

**批次规则**
- 每批 ≤5 条；同一批内每条独立可回滚；
- 优先选证据链最短的（已有 IDB 名 / 已有导出 / 声明已可见），
  由 `docs/audit/2026-12-15-not-exported-pilot.md` 的 #779 判据执行：
  导出 → 名字 → 体 → 调用点；
- 每条验收（全链一次）：S2 231/231 不回退、unresolved 下降、L1 不降、
  `check --no-write` 0 新违规；
- 未达验收 → 回滚该条（含 export 残留清理，`ls asm/pal3/decomp | grep -c <VA>` 归零）。

**顺带收口** A2 的 4 条 `signature_mismatch`：按 sig_model 判据（CLAUDE.md 签名修正判据，
先读函数体再改）逐条修正；修一条验一条，使 sig 基线从 4 逐步下降。

### Phase C — 固化

- 把本轮新增/变化的判据写进 `docs/audit/2026-12-15-*.md`（过程与证据）与
  `docs/knowledge/`（可复用规律，若有）；
- 刷新 `CLAUDE.md` 的 `--expect-*` 基线数字与恒红说明（若有变化）；
- 更新证据台账 `tools/evidence_ledger.py`：A1 的 4 条阻塞、A2 的 4 条签名结论、
  B 批每条落地结论各登记 ev id，commit message 引用 ev id。

## 4. 成功判据（可验证）

| 判据 | 验证方式 |
|---|---|
| loop 一轮跑完并 exit 0，**五段 rc 全 0** | `python3 pipeline/cli.py loop --expect-s2 231/231 --expect-l1 554` |
| 无阶段级 TOLERATED | `_loop_last.json` 无 `tolerated` 条目；preflight 打印“已知恒红门禁（0 条）” |
| S2 无回退 | `_loop_last.json`：`s2_ok=231/s2_total=231` |
| 链接层读数未退化 | `data/status/link_census.json`：`unresolved ≤ 290`、`LNK2005` 不增 |
| 链接门 fail-closed | 分类器非零/buckets 损坏 → evaluate `ok=False`、基线 mtime 不变（单测） |
| 匹配层读数未退化 | `match` 输出：L1=554、matched 3489/3865、`mismatch=0` |
| 已知阻塞账本严格性 | 单测：改类名/改 err 文本 → `classify` 全部 unexpected（fail-closed） |
| apply 收尾可观测 | apply 日志含 `[save] database flushed` |
| vanished 判据未放宽 | 合成 fail-vanished 单元 → 检测器仍判回归（单测） |
| 每阶段对抗复核 verdict=survived | 独立 subagent 只做反驳，落 `docs/audit/2026-12-15-<phase>-adversarial-review.md` |

## 5. 对抗复核（Adversarial Review）与效果确认

复核的目的**不是确认实现者是对的**，而是**证伪**。每阶段完成后，由**未参与该阶段实现**的
独立 subagent 执行复核，复核不通过则该阶段**不得进入下一阶段**。

**复核者三条铁律**
1. **不给结论**：只给阶段目标、产物路径、可复跑命令与判据表；不得把实现者的
   “已验证/已通过”输出作为输入。复核者必须自己重跑。
2. **只认可复现输出**：每条结论必须附命令与原始输出（或文件行号），不接受“看起来对”。
3. **必须设计证伪用例**：每个阶段至少 1 个**能失败的用例**并记录结果；
   想不出证伪用例 = 复核不通过（判据本身不可证伪）。

**逐阶段复核清单**

- **A1**：① 4 类仍在失败集合（复核者 grep apply 日志 `[FATAL]/[BLOCKED]` 段）；
  ② 单测覆盖“账本删掉/改名/改 err 文本 → `classify` 全部 unexpected（fail-closed）”；
  ③ 代码里 `unexpected` 分支仍 `qexit(4)`（R4 语义未被绕过）；
  ④ apply 日志含 `[save] database flushed`（lvar flush 未被跳过）；
  ⑤ 账本每条有 ev id 与 evidence。
- **A2**：① 四种 reason（signature_mismatch / gap_growth / classifier_* / 未知）的打印与
  reason 字面一致；② 棘轮上升被拒（单测）；③ 基线只在通过时刷新（失败时不写盘，
  单测断言 mtime/内容不变）；④ 重锚播种动作与理由在 commit 里可查；
  ⑤ 分类器非零/buckets 损坏 → `ok=False`（fail-closed，不再 advisory）。
- **A3**：① 消失原因核实（`CPKTableU.h` 是否真的不再进编译单元，附 census 与文件证据）；
  ② 重锚只动这一条，其余基线条目逐条未变（diff 基线 JSON）；
  ③ `regression_detector` 的 vanished 判据未放宽（合成 fail-vanished 用例仍判回归）。
- **A4**：① `known_red_gates` 无 live 结果时不报红、live rc=0 时不报红；
  ② `_s2_of_latest` 只算 s2（fixture 验证）；③ `tolerated` 代码路径已删除
  （grep 无 `tolerated` 放行）；④ 阶段失败时 `_link_section` 不被调用。
- **A5**：① `_loop_last.json` 五段 rc 全 0；② S2 231/231、L1 554、unresolved 290 与
  `link_census.json` 三方一致；③ match `[metric]` 行的 L1 三限定读数仍在
  （字节/重定位覆盖/隐藏差异三分账）；④ `asm/pal3/ida_structs.json` 时间戳晚于最近
  annotation 改动（防陈旧读数）。
- **B 批**：① 每条落地有 ev id 与证据链；② 回滚路径**实测**一次（故意让一条不达验收，
  验证 decomp/identity 清理干净）；③ 逐条单独验证，避免批内相互掩盖；
  ④ B0 工作单与当前 census 一致（不是 293 快照）。

**效果确认（本轮结束的硬判据）**
从四值工作单选 **1 条**走完整闭环：`判定 → 导出 → 全链验证 → 登记 ev id → 独立复核`，
全流程读数可复算。若任一环做不到，判定本轮设计未生效，回炉而不是宣告完成。

**复核失败处理**：记录失败原因与证据 → 修复 → 重新复核。同一阶段复核最多 2 轮；
第 3 轮仍不通过则停止并回到架构层（与“3+ 次修不好就质疑架构”同构）。

**spec 级对抗复核（plan 之前，一次）**：写 plan 前，另起一个独立 subagent 对本文件做
证伪，专找三类漏洞：① fail-open 路径（账本/棘轮/重锚会不会静默放行）；② 判据不可证伪
（有没有“无论如何都通过”的验收）；③ 验收不可达（目标与判据是否自相矛盾）。
结论 `refuted` 则先改 spec，不进 plan。
（rev1 已跑过一次：`docs/audit/2026-12-15-spec-adversarial-review.md`，verdict=refuted，
V1–V11 已在 rev2 逐条修订。）

## 6. 风险与回滚

- **A1 账本被滥用** → 匹配键三元全等 + 条目带 evidence/ev_id；单测覆盖 fail-closed；
  复核阶段专门做“改类名/改 err 应 FATAL”的反例实验。
- **A2 sig 棘轮掩盖增长** → 棘轮只记上界，增长仍失败；播种是显式、带理由的一次性动作，
  且 Phase B 要求基线只降不升。
- **A2 fail-closed 引入新阻塞** → 分类器真的崩了才会红；这正是我们要的信号
  （静默通过更危险）。`--skip-link` 仍可显式跳过。
- **A3 重锚掩盖真实回归** → 重锚前必须核实消失原因并留下命令输出；判据本身不改，
  且用合成用例证明判据仍能触发。
- **A4 退役 TOLERATED 后 loop 变严** → 若真有红，loop 会红——这是设计意图
  （真红必须修）；`red_gates` 仍打印供诊断。
- **B 批回滚不彻底** → 沿用 #779 教训：回滚后必须验证 decomp 与 identity 无残留。

## 7. 交付物

- `docs/superpowers/specs/2026-12-15-loop-gate-and-link-closure-design.md`（本文件）
- `pipeline/ida/blocked_ledger.py` + `tests/test_apply_blocked_ledger.py`
- `pipeline/link_check.py` / `pipeline/cli.py` 的 A2/A4 改动 +
  `tests/test_link_check_sig_ratchet.py` + `tests/test_preflight_red_gates.py`
- `data/status/apply_blocked_structs.json`、播种后的 `link_buckets_baseline.json`、
  重锚后的 `data/status/baselines/latest.json`
- `docs/audit/2026-12-15-*.md`（过程/复核）与证据台账 ev id
- 每阶段的**独立对抗复核报告**（`docs/audit/2026-12-15-<阶段>-review.md`），
  含证伪用例、命令、原始输出与结论
