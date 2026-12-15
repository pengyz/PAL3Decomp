# 恢复 loop 唯一门禁 + 链接层四值工作单推进 — 设计（rev4）

日期：2026-12-15　基线：master 63e5d05d5　前版：rev1（83c1efc88）→ rev2（b9045732a）→ rev3（3eb303623）
状态：rev4，按 round-3 对抗复核（R1–R15）+ 实施实测改写，与落地代码一致

## 1. 背景

`python pipeline/cli.py loop` 是项目唯一迭代门禁，当前**四段都跑不完**：

| 段 | 现状 | 证据 |
|---|---|---|
| apply | 883/887，4 个 struct UDT 导入失败 → `qexit(4)`，export 不再跑 | apply_annotations.py:4382-4392 |
| export | 被 apply 中止 | cli.py:1296-1299 |
| codegen | rc=1（compile_regression 陈旧基线假红） | cli.py:1296-1299；tools/compile_regression.py 实跑 rc=0 |
| probe | rc=1（vanished 单元，其中 CPKTableU.h 文件已删除） | tools/regression_detector.py:724-748 |
| match | 可达；L1 554 | /tmp/chain1215.match.log:271 |

目标：**让 loop 五段跑完并给出可信读数**，再按四值工作单推进链接层未解析符号闭环。

## 2. 范围

- 做：A1–A5（门禁恢复）、B0–B3（链接层四值工作单 + 4 条 signature_mismatch 取证）、C1–C3（固化）。
- 不做：不改 annotation 语义；不批量导出；不碰 `_link_emit` 强发射层（已于 12-09 退役，commit d4463f59e）。

## 3. Phase A：恢复唯一门禁

### A1 apply 已知阻塞账本 + fall-through 收尾

**病灶**（只读实测）：
- `apply_annotations.py:4382-4392`：`s_fail` 非空 → `log("[FATAL] ...")` → `idc.qexit(4)`。
- AST 顺序：`idc.save_database`(:4365) → `s_fail` 分支 `qexit(4)`(:4387) → `ida_loader.save_database(None,0)`(:4394) → `qexit(0)`(:4397)。
  `qexit(4)` 在 lvar flush 之前 ⇒ 日志无 `[save] database flushed`，lvar 修改未落库。
  **修法是 fall-through，不是把 4 改成 0**（round-1 V1）。
- 同型缺陷：[5b] struct-method fail-loud 出口（`:3551-3557`）也 `qexit(1)` 跳过 flush。
- `s_fail` 唯一收集点 `:3371`，`err` 是自由文本；4 类均为 `TAUDT_FIXED incomplete`。

**改动**（模块 `pipeline/ida/blocked_ledger.py`，无 IDA 依赖、可单测）：
1. 账本 `data/status/apply_blocked_structs.json`：
   `{"schema":1,"entries":[{"struct","reason","evidence","first_seen","last_seen","note"}]}`。
   匹配键 = `(struct, reason_class)`；`reason_class` 由自由文本映射到有限枚举
   （`incomplete` → `incomplete_udt`；`binary`/`out of bounds` → `binary_mismatch`；其余 `other`）。
   只有 `reason_class ∈ REASON_KINDS` 且键命中账本才算 known。
2. 收尾段顺序固定：
   ```
   idc.save_database(...)                      # 4365 原样
   exit_code = 0
   _bl = classify(s_fail, load_ledger(...))
   if s_fail:
       unexpected 非空 → exit_code = 4 + [FATAL] + 逐条 [FATAL-UNEXPECTED]
       否则            → [BLOCKED] N struct(s) ... all known-blocked
   ida_loader.save_database(None, 0)           # lvar flush，失败轮次也执行
   log("[save] database flushed (user lvar settings 持久化)")
   写 LOG_FILE（含 [save] 行）
   idc.qexit(exit_code)
   ```
3. **账本写权限**：只有出现 `unexpected` 时才回写账本（把证据落盘）；
   正常轮次不回写 ⇒ 账本字节不变，`git diff` 为空即证明 `entries` 未被改动。
   `unexpected` 永不并入 `entries`（否则下一轮被静默放行）。
   **账本缺失 = 无已知阻塞 = 任何失败都 exit 4**（fail-closed）。
4. **账本条目消失不判红**：某条已不再阻塞（修好了或不再出现），留在账本里是无害的
   陈旧条目；删除属人工清理，不自动判红（避免「修好了反而红」）。
5. [5b] fail-loud 出口同样先 `ida_loader.save_database(None, 0)` 再 `qexit(1)`。
6. 单测 `tests/test_blocked_ledger.py`（9 例）+ `tests/test_preflight_red_gates.py`。

**效果判据**：apply 日志同时出现 `[BLOCKED] 4 struct(s) ... all known-blocked` 与
`[save] database flushed`；`python3 pipeline/cli.py apply` rc=0。

### A2 link 门禁 fail-closed + 已知阻塞账本（**不播种基线**）

**病灶**：
- `pipeline/link_check.py:evaluate()`：分类器 OSError/非零、`buckets` 非 dict 都返回
  `ok=True`（fail-open）；`pipeline/cli.py:_link_section` 对「reason 非空且 counts 空」
  直接 `return 0`，把上面的 fail-closed 也绕过。
- `sig` 非空即判红，失败文案固定写「真缺口 N → M（增长）」——真实原因是签名不匹配时文案是错的。
- `link_buckets_baseline.json` 无 `sig_count` 字段，且它只在通过时刷新。

**改动**（`pipeline/link_check.py` + `pipeline/cli.py`）：
1. 新增 `data/status/link_known_blockers.json`：
   `{"schema":1,"entries":[{"symbol","definition","reason","evidence","first_seen","note"}]}`。
   匹配键 = `(mangled symbol, 定义文件路径)`（行号不参与，避免行位移假红）。
   `evidence` 必须非空；若形如相对路径，文件必须在项目根下存在。
2. `evaluate()` 流程：
   ```
   无 link_census.json        → ok=True, reason='no_link_census'（advisory，没有可判对象）
   分类器 OSError / 非零 / buckets 非 dict → ok=False（fail-closed，门禁跑不起来不算通过）
   sig_new = [e for e in sig if _sig_key(e) not in known_keys]
   sig_known = 其余
   gap_growth 判定不变（declared_undefined vs 基线）
   sig_new 非空 → ok=False, reason='signature_mismatch:%d(new:%d)'
   ```
3. **基线只记 `buckets` 计数，不记 `sig_count`**：签名不匹配的权威口径是账本
   （逐条具名 + evidence）；往基线塞数字会被误读成「允许 N 条」的棘轮。
4. **账本条目消失不判红**：条目陈旧（该符号已修好）无害；删除属人工清理。
5. `_link_section()`：`reason` 分派文案——`signature_mismatch` → 「新增签名不匹配 N 条（账本外）」
   并列出符号；`gap_growth` → 原「真缺口 N → M（增长）」；其它 → 「门禁跑不起来」返回 1。
   已知豁免单独打印「其中 N 条为已知阻塞（账本豁免）」。
6. 单测 `tests/test_link_check.py`（12 例，含 4 个 fail-closed、4 个账本语义）。

**效果判据**：`link_check.evaluate('.')` → `ok=True`、`sig_new=[]`、`sig_known=4`；
往 `signature_mismatch` 桶注入第 5 条 → `ok=False`、`sig_new` 非空。

### A3 probe vanished 单元单键重锚

**病灶**：`tools/regression_detector.py:724-748` vanished 判据与前缀无关，只对 `status!='ok'` 生效。当前 8 条 vanished 中仅 `s1:pal3/src/Misc/CPKTableU.h`（status=fail，文件已删除）触发；`pal3/src/Role/CPKTableU.cpp` 在 latest 中 ok ⇒ 删 s1 条目安全。
**改动**：手工删单键（无 CLI 入口，round-2 V5）：
```bash
python3 - <<'PY'
import json
p='data/status/baselines/latest.json'
d=json.load(open(p))
d['results'].pop('s1:pal3/src/Misc/CPKTableU.h', None)
json.dump(d, open(p,'w'), indent=2, ensure_ascii=False)
PY
```
（用 `indent=2` 与 `save_baseline` 一致，避免纯格式 diff。）
**判据**：`compare_with_baseline` → `has_regression=False`（原 True）；把任一 ok 的 vanished 单元改 fail → True（判据未放宽）。

### A4 preflight 实测化 + compile_baseline 重锚

**病灶（round-2 R2/R5）**：
- `preflight.py:167-176` 文件口径启发式（compile_baseline 160/229 vs latest 925/995）误判红。
- `preflight.py:180-189` `live_l1 is None` → 「match → L1 棘轮（待测）」分支；`cli.py:1261-1266` 在跑阶段前调用 ⇒ 首次 loop 必打印 1 条。
- `_s2_of_latest`(:108-112) 把 s1+s2 混算。
- `compile_baseline.json` 12-03 陈旧（160/229），latest s2-only=182/229 ⇒ `status --strict` 恒 exit 1。

**改动**：
1. 删除文件口径启发式与「待测」分支（无 live 读数不算红）。
2. `_s2_of_latest` 只统计无 `s1:` 前缀的 s2 键。
3. `compile_baseline.json` 重锚：跑 `python tools/compile_regression.py --update-baseline`（实测当前 231/231、无回归）⇒ 两份 S2 基线一致。
4. 保留一致性检查（`preflight.py:124-129` + `cli.py` 打印）作为**独立可见行**，重锚后应不再触发。
**判据**：`known_red_gates(collect_state()) == []`；`status --strict` 不再因红门 exit 1。

### A5 loop 全链跑通

```bash
python3 pipeline/cli.py loop --expect-s2 231/231 --expect-errors 0 --expect-l1 554
```
**判据（rev3 定稿）**：
- `_loop_last.json` 五段全执行（apply/export/codegen/probe/match 都有 entry）；
- `report['tolerated'] == []` 且 `known_red_gates(collect_state()) == []`；
- S2 231/231、unresolved 290、L1 554；
- link 段：`signature_mismatch` 4 条被账本精确豁免，**无新增**；
- `match` 段：`matched` 行含 `matched 3489/3865 symbols | L1 554`；`[metric]` 行含 `mismatch=0`
  （**字段名以实测日志为准**：`reloc_mismatch=0` 与 `rsite_mismatch=1` 是两个不同字段，
  前者是重定位目标核对、后者是站点值核对，round-2 R4）；
- apply 段 rc=0 只表示「无 unexpected known-blocker」，不代表 4 个 UDT 已解决（round-2 R7 加注）。

## 4. Phase B：链接层四值工作单

### B0 重生成 provenance
`python3 tools/unresolved_provenance.py`（无 argparse，直读 `data/status/link_census.json`）。
**判据**：`population == 290`（当前 census）；每条 `blockers` 非空；`obj_defined` 口径在文档里声明（取最新合格 manifest，非 231 单元 S2 集，round-2 R8）。

### B1 4 条 signature_mismatch 取证（P1）
逐条给「我方定义 vs 调用点 mangled 差异」的二进制证据，判断是**签名标注错**还是**调用点约定错**：
`?PopMatrixStacks@@YIXPAX@Z`、`?sub_515C90@@YAHZZ`、`?FileSysInit@@YAHZZ`、`?Initialize_8190@@YA_NPADKZZ`。
**判据**：每条产出 `evidence` 文件:行 + 判定；无法判定则明确写「无证据，挂账」，**不得改签名**。

### B2 四值工作单首批
从 `not_in_identity` 47 + `data_symbol` 31 中按证据完备度取 ≤5 条，走 #779 判据：IDB 有体、签名一致、非 `sub_`、调用点无 this 约定冲突。
**判据**：每批 S2 231/231、unresolved 下降、L1 554 不降；失败即回滚并写负结果。

### B3 固化
`docs/audit/2026-12-15-*.md` 登记每步读数；证据台账 `tools/evidence_ledger.py add`；CLAUDE.md 基线刷新；`data/status/` 产物提交。

## 5. Phase C：固化

### C1 判据入账
把「四值判据」「账本 schema」「fail-closed 原则」「回滚必须清 export 残留」
写入 `docs/knowledge/`（跨会话共享），单字段证据仍归 `data/annotations/CHANGE_LOG.md`。

### C2 基线与文档刷新
- CLAUDE.md 的检查点表基线数字刷新到实测值（S2 / 总错误 / L1）；
- `docs/audit/2026-12-15-*.md` 登记每步读数；
- `tools/evidence_ledger.py add` 登记所有被后续引用的结论（ev id 进 commit message）。

### C3 产物提交
`data/status/` 下的账本、基线、provenance 产物入库；未跟踪的审计文档与工具脚本一并提交，
避免「复核不可复现」（round-3 R10：工具与 manifest 未跟踪 ⇒ 读数不可复现）。

## 6. 对抗复核（Adversarial Review）

每阶段完成后，由**未参与实现的独立 subagent** 复核：
1. 只给任务描述与产物路径，**不给结论**；
2. 必须跑命令复现，不得只读代码推断；
3. 每阶段至少 1 个**能失败的证伪用例**（如把账本条目删掉、把 census 改回旧值）；
4. 报告落 `docs/audit/2026-12-15-<阶段>-review.md`，含 VERDICT 与原始输出。

**轮次纪律**：同阶段复核最多 2 轮；第 3 轮不过 ⇒ 停止执行，回到架构层重新审视设计（而不是继续打补丁）。

## 7. 效果确认硬判据

从四值工作单选 1 条，完整走完：判定 → 导出 → 全链验证 → 登记 ev id → 独立复核确认「可复现、无伪造读数」。

## 8. 风险与回滚

| 风险 | 缓解 |
|---|---|
| A1 放宽 apply 门禁 | 账本三元全等 + 无账本即 fail；新增失败仍 exit 4 |
| A2 账本变成豁免后门 | 逐条具名 + evidence 必填 + 新增项 fail；账本变更走 review |
| A3 误删键 | 只删 `s1:` 前缀且 status=fail 的已删文件键；改完跑 compare 验证 |
| A4 重锚掩盖真退化 | 重锚前先跑 compile_regression 确认 rc=0（无回归） |
