# loop 门禁恢复与链接闭合 pilot 设计（2026-12-15）

## 1. 背景与问题

`python pipeline/cli.py loop` 是项目声明的**唯一验证读数通道**（CLAUDE.md 验证铁律），
但在 HEAD `63e5d05d5` 上它跑不完，原因是三处相互独立的问题叠在一起：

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
3. **probe 因“单元从 census 蒸发”退出 1**：`s1:pal3/src/Misc/CPKTableU.h` 在
   `data/status/baselines/latest.json` 中仍有条目，本次 census 中已不存在；
   `regression_detector` 把 vanished 单元视同回归。

## 2. 目标与非目标

**目标**
- G1 `cli.py loop` 一轮跑完（`apply→export→codegen→probe→match`），退出 0，
  `_loop_last.json` 落盘，读数可复算：S2 231/231、unresolved 290、L1 554。
- G2 三处问题各自被**真实语义**修复，而不是靠放宽门禁吞掉信号：
  已知阻塞有显式账本、link 门禁按真实原因判定与打印、vanished 单元经确认后显式重锚。
- G3 在此基础上完成链接层闭合 pilot 的第一批（四值工作单优先桶），
  每批 ≤5 条，逐条登记证据与读数。
- G4 **对抗复核**（每阶段）：独立 subagent 的任务是**反驳**而非确认——不得预先告知本设计的结论，
  只给 spec、命令与产物；必须给出攻击向量与证据；结论只能是 `refuted`（找到反例）或
  `survived`（攻击全部被既有门禁挡住），并落 `docs/audit/2026-12-15-<phase>-adversarial-review.md`。

**非目标（明确不做）**
- 不为 4 个 UDT 伪造 `binary_size`；不做 `operator new/ctor` 深考古（另卡，不在本轮）。
- 不碰 87 条 `between_std_methods` 与 43 条 `sub_skip`（历史实测整批回滚）。
- 不改 `pal3/src` 手写代码；不引入新的旁路脚本代替 CLI。
- 不放松 `regression_detector` 的 vanished 判据本身；只在确认合法消失后重锚基线。

## 3. 设计

### Phase A — 恢复唯一门禁

#### A1 apply 已知阻塞记账（退出码语义分层）

**新模块** `pipeline/ida/blocked_ledger.py`（纯 Python，不 import IDA 模块，可单测）：

```python
LEDGER_REL = os.path.join('data', 'status', 'apply_blocked_structs.json')

def load(path) -> dict:            # {struct_name: {reason_code, detail, evidence, ev_id}}
def classify(failures, ledger) -> (known: list, unexpected: list)
    # failures: list[(struct_name, reason_code)]；known = 名字在账本且 reason_code 相等
```

`reason_code` 在 `apply_annotations.py` 的两个失败点就地确定（**不从自由文本反解**）：
- `TAUDT_FIXED` 仍产出 INCOMPLETE UDT 的路径 → `incomplete_udt_shell`；
- `import_struct` 抛异常 → `import_exception`。

**账本** `data/status/apply_blocked_structs.json`（本轮 4 条；每条写入前先
`tools/evidence_ledger.py add` 登记，账本 `ev_id` 填该 id，不预填）：

```json
{
 "version": 1,
 "entries": [
  {"struct": "CEffCamera", "reason_code": "incomplete_udt_shell",
   "detail": "binary_size=4 < base 36；TAUDT_FIXED 两轮仍 INCOMPLETE",
   "evidence": ["docs/audit/2026-12-14-ceff-gameobject-size.md"],
   "ev_id": "ev-NNNN"}
 ]
}
```

**退出语义**（改 `apply_annotations.py:4382` 分支）：
- `known == 全部失败` → `[BLOCKED] 4 struct(s) 命中已知阻塞账本，放行（新失败仍会 FATAL）`，
  保存数据库后 `qexit(0)`；
- 存在 `unexpected`（新类 / reason 变化 / 数量变化）→ 维持原 `[FATAL]` + `qexit(4)`。

**理由**：R4（`apply_annotations.py:4382` 注释）要求“导入失败必须反映到退出码”，
本设计保留该信号：账本只放行**逐条已记录**的失败，任何新增或变化仍然 FATAL。
账本变化本身必须经独立复核。

**测试** `tests/test_apply_blocked_ledger.py`：
- 4 类全命中 → `classify` 返回 `unexpected == []`；
- 混入一个账本外类名 → 该名在 `unexpected`；
- 同名但 reason_code 不同 → 在 `unexpected`；
- 账本缺失/损坏 → 全部落入 `unexpected`（fail-closed）。

#### A2 link 门禁：按真实原因判定与打印 + sig 棘轮

**判定**（`pipeline/link_check.py:evaluate`）：
- 保留 `gap_growth` 判据（declared_undefined 相对基线增长 → 失败）；
- `sig` 改为**棘轮**：基线新增 `sig_count`（旧基线无该键时视为 0，即仍失败，直到显式重锚）；
  当前 `len(sig) > prev_sig` → `ok=False, reason='signature_mismatch:%d->%d'`；
  相等或下降 → 通过；
- 通过时基线同时写 `buckets` 与 `sig_count`。

**打印**（`pipeline/cli.py:_link_section`）：按 `r['reason']` 分派：
- `signature_mismatch` → `[Link] 门禁失败：签名不匹配 4 条（signature_mismatch 2→4），
  需对照 sig_model 修正；基线不刷新`；
- `gap_growth` → 保留现有“真缺口 444 → 274”口径（此时数字才是同一个桶）；
- 其它未知 reason → 原样打印 reason，不编造。

**显式重锚**（一次性，需 commit 说明理由）：当前 sig=4 vs 基线 2，
2→4 是**分类迁移**（4 条在 12-03 时都在 unresolved 中，因“ok 单元里出现定义”被重分类，
非新退化），故把 `link_buckets_baseline.json` 的 `sig_count` 重锚为 4；
Phase B 逐条修复后基线只降不升。

**测试** `tests/test_link_check_sig_ratchet.py`：
- sig 与基线相等 → 通过且基线被刷新；
- sig 增长 → 失败，reason 含 `signature_mismatch:2->4`；
- sig 下降 → 通过并写回新 sig_count；
- `gap_growth` 仍优先失败；
- `_link_section` 的格式化函数（抽成纯函数 `format_gate_reason(r)`）对三种 reason 输出正确文案。

#### A3 vanished 单元重锚

- 先核实 `s1:pal3/src/Misc/CPKTableU.h` 确实不在本次 census（文件已删除或不再进入编译单元），
  记录核实命令与输出；
- 用 `tools/regression_detector.py` 的重锚入口（或其 `--update-baseline`）显式重锚
  `data/status/baselines/latest.json`，commit 里写明理由；
- **不改** vanished 判据。

#### A4 全链跑通

```
python3 pipeline/cli.py loop --expect-s2 231/231 --expect-l1 554
```

期望：`apply/export/codegen/probe/match` 五段 rc=0（codegen 的 compile_regression 恒红
仍按 TOLERATED 记录，由已知恒红机制承担）；`_loop_last.json` 中
`s2_ok=231/s2_total=231`、`L1=554`；exit 0。

**注意**：`match` 阶段会刷新 `data/status/s4_baseline.json`（棘轮只显式前进）；
本轮不改 s4 棘轮。

### Phase B — 四值工作单第一批

**输入** `data/status/unresolved_provenance.json`（#778 产物）的两个桶：
`not_in_identity`（47）与 `data_symbol`（31）。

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
| loop 一轮跑完并 exit 0 | `python3 pipeline/cli.py loop --expect-s2 231/231 --expect-l1 554` |
| S2 无回退 | `_loop_last.json`：`s2_ok=231/s2_total=231` |
| 链接层读数未退化 | `data/status/link_census.json`：`unresolved ≤ 290`、`LNK2005` 不增 |
| 匹配层读数未退化 | `match` 输出：L1=554、matched 3489/3865、`mismatch=0` |
| 已知阻塞账本严格性 | 单测 + 复核：故意改一个类名应触发 FATAL |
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
  ② 单测覆盖“账本删掉/改名 → `classify` 全部 unexpected（fail-closed）”；
  ③ 代码里 `unexpected` 分支仍 `qexit(4)`（R4 语义未被绕过）；
  ④ 账本每条有 ev id 与 evidence。
- **A2**：① 三种 reason（signature_mismatch / gap_growth / 未知）的打印与 reason 字面一致；
  ② 棘轮上升被拒（单测）；③ 基线只在通过时刷新（失败时不写盘，单测断言 mtime/内容不变）；
  ④ 重锚动作与理由在 commit 里可查。
- **A3**：① 消失原因核实（`CPKTableU.h` 是否真的不再进编译单元，附 census 与文件证据）；
  ② 重锚只动这一条，其余基线条目逐条未变（diff 基线 JSON）；
  ③ `regression_detector` 的 vanished 判据未放宽（grep 判据仍在）。
- **A4**：① `_loop_last.json` 五段 rc 全 0；② S2 231/231、L1 554、unresolved 290 与
  `link_census.json` 三方一致；③ match `[metric]` 行的 L1 三限定读数仍在（字节/重定位覆盖/
  隐藏差异三分账）；④ `asm/pal3/ida_structs.json` 时间戳晚于最近 annotation 改动
  （防陈旧读数）。
- **B 批**：① 每条落地有 ev id 与证据链；② 回滚路径**实测**一次（故意让一条不达验收，
  验证 decomp/identity 清理干净）；③ 逐条单独验证，避免批内相互掩盖。

**效果确认（本轮结束的硬判据）**
从四值工作单选 **1 条**走完整闭环：`判定 → 导出 → 全链验证 → 登记 ev id → 独立复核`，
全流程读数可复算。若任一环做不到，判定本轮设计未生效，回炉而不是宣告完成。

**复核失败处理**：记录失败原因与证据 → 修复 → 重新复核。同一阶段复核最多 2 轮；
第 3 轮仍不通过则停止并回到架构层（与“3+ 次修不好就质疑架构”同构）。

**spec 级对抗复核（plan 之前，一次）**：写 plan 前，另起一个独立 subagent 对本文件做
证伪，专找三类漏洞：① fail-open 路径（账本/棘轮/重锚会不会静默放行）；② 判据不可证伪
（有没有“无论如何都通过”的验收）；③ 验收不可达（目标与判据是否自相矛盾）。
结论 `refuted` 则先改 spec，不进 plan。

## 6. 风险与回滚

- **A1 账本被滥用** → 账本条目须带 evidence/ev_id；单测覆盖 fail-closed；
  复核阶段专门做“改类名应 FATAL”的反例实验。
- **A2 sig 棘轮掩盖增长** → 棘轮只记上界，增长仍失败；重锚是显式、带理由的一次性动作，
  且 Phase B 要求基线只降不升。
- **A3 重锚掩盖真实回归** → 重锚前必须核实消失原因并留下命令输出；判据本身不改。
- **B 批回滚不彻底** → 沿用 #779 教训：回滚后必须验证 decomp 与 identity 无残留。

## 7. 交付物

- `docs/superpowers/specs/2026-12-15-loop-gate-and-link-closure-design.md`（本文件）
- `pipeline/ida/blocked_ledger.py` + `tests/test_apply_blocked_ledger.py`
- `pipeline/link_check.py` / `pipeline/cli.py` 的 A2 改动 + `tests/test_link_check_sig_ratchet.py`
- `data/status/apply_blocked_structs.json`、重锚后的 `link_buckets_baseline.json`、
  `data/status/baselines/latest.json`
- `docs/audit/2026-12-15-*.md`（过程/复核）与证据台账 ev id
- 每阶段的**独立对抗复核报告**（`docs/audit/2026-12-15-<阶段>-review.md`），
  含证伪用例、命令、原始输出与结论
