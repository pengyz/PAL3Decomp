# Phase C 独立对抗复核（2026-12-15 收口 C1/C2/C3）

- 复核对象：`docs/superpowers/plans/2026-12-15-loop-gate-and-link-closure-plan.md` Phase C（C1 读数登记与文档 / C2 独立复核 / C3 最终汇报）
- 复核者：独立复核员（未参与任何实现）
- 复核时间：2026-12-16
- 被复核产物提交：`a5d2e484f docs: B3/C1 固化——knowledge 工作流 + 读数登记 + CLAUDE.md 基线刷新`（3 文件，+117/−1）
- 方法：只读复现 + 1 个文档篡改证伪用例（C-F1，实测并恢复）

---

## VERDICT：PASS_WITH_CAVEATS

**核心读数全部独立验证成立**：S2 231/231、总错误 0、L1 557、unresolved 279、四个目标符号消失、
`status --strict` exit 0、全链 `_loop_last.json` 五阶段 rc=0。

**但读数登记存在口径错误与覆盖缺口**：
1. `unmatched` 写 **654**，loop 日志实测 **655**（唯一数值错误）；
2. L1 对比口径混用：写"previous 557 → current 557（未降）"，但**父提交基线是 555**，真实变化是
   **555→557（+2）**，被中间 match 运行自动推进的基线掩盖；
3. L1 三限定引用的百分比（27.65%/19.24%）是 L1=182 时代的旧样本，当轮日志为 20.6%/14.5%；
4. C3「最终汇报」**无仓库产物**，无法复核。

---

## 1. 复现命令与原始输出

### 1.1 状态预检与秒级闸

```bash
$ python3 pipeline/cli.py status --strict
exit=0
# 关键行
当前普查（data/status/probe_census.json）：
  S2 231/231 · 总错误 0 · 2026-12-16T00:10:57
compile_baseline.json      S2 231/231  @ 2026-12-15T12:18:57
baselines/latest.json      S2 231/231  @ 2026-12-16T00:19:46
s4_baseline.json           L1 棘轮=557
⇒ 两份 S2 基线一致 ✓
已知恒红门禁（0 条）✓
```

```bash
$ python3 pipeline/cli.py check
exit=0
0 new errors, 8 warnings — PASS
```

### 1.2 链接层

```bash
$ python3 -c "import json;d=json.load(open('data/status/link_census.json'));print(len(d['unresolved']))"
279
$ python3 -c "...四个目标符号..."
?PopMatrixStacks@@YIXPAX@Z GONE
?PushMatrixStacks@@YIXPAX@Z GONE
?FileSysInit@@YAHZZ GONE
?Initialize_8190@@YA_NPADKZZ GONE
sub_515C90 PRESENT
```

### 1.3 loop 汇总（当轮唯一一次完整迭代）

```bash
$ python3 -c "import json;print(json.dumps(json.load(open('data/status/_loop_last.json')),indent=1))"
{"stages":{
  "apply":{"rc":0,"secs":62.0},
  "export":{"rc":0,"secs":140.8},
  "codegen":{"rc":0,"secs":412.9,"s2_ok":231,"s2_total":231},
  "probe":{"rc":0,"secs":612.6,"s2_ok":231,"s2_total":231},
  "match":{"rc":0,"secs":570.1,"matched":3492,"symbols":3887,"L1":557,"L1_prev":557,"L1_cur":557}},
 "expect":{"s2":[231,231],"errors":0},"tolerated":[],"failed":[]}
```

**注意**：`expect` 里只有 `s2` 与 `errors`，**没有 L1 断言**。本轮实际执行的命令是
`python3 pipeline/cli.py loop --expect-s2 231/231 --expect-errors 0`（与读数文档所记一致），
不是 CLAUDE.md 刷新后写的 `--expect-s2 231/231 --expect-errors 0 --expect-l1 557`。

### 1.4 match 日志（`pipeline/_logs/loop_match.log`）

```
matched 3492/3887 symbols | L1 557 | partial 2693 | oob 1 (text_end 0 / file_end 1) | unmatched 655 | compile-skip 2 | unresolved-synth 241
[metric] L1 字节 22291 | 重定位覆盖字节 4592 (20.6%) | 被跳过且双侧不同的隐藏差异字节 3223 (14.5% 的 L1 字节 / 70.2% 的重定位字节)
[metric] 重定位站点值核对：total=37955 ok=6975 mismatch=0 unresolved=30980
[metric] 重定位目标核对（符号法）：total=37955 ok=327 mismatch=1 unresolved=43 unaligned=36807
[L1 ratchet] previous 557 -> current 557
[L1 ratchet] semantic: previous 35 -> current 35 (L1+sem: 592 -> 592)
[L1 ratchet] population: previous matched=3492/3886 -> current matched=3492/3887
[L1 ratchet] coverage: previous carrier.paired=173 -> current 173
[L1 ratchet] ⚠️ 可比总体**已变化** ⇒ 两次 L1 不可直接比较；若确认可接受，用 `cli.py match --rebaseline "<理由>"` 显式重新对齐
```

### 1.5 基线演进（L1 真实变化）

```bash
$ python3 -c "import json;d=json.load(open('data/status/s4_baseline.json'));print(d['stats'],d['rebaseline'])"
{'symbols': 3887, 'matched': 3492, 'unmatched': 655, 'match_L1': 557, 'match_L1_semantic': 35, 'partial': 2693} None

$ git show a21b2544d:data/status/s4_baseline.json | python3 -c "...stats..."
parent stats: {'symbols': 3886, 'matched': 3492, 'unmatched': 654, 'match_L1': 555, 'partial': 2695}
parent rebaseline: {'reason': '注解修复恢复4个静态成员L1身份(Actor::CopyConstruct族×3+ScriptSystem::GetMainRoleSystem)后population 3865→3886, L1 554→555, ...', 'at': '2026-12-15T21:51:10', ...}
```

| 指标 | 父提交 `a21b2544d` | 当前 HEAD | 真实变化 |
|---|---|---|---|
| match_L1 | **555** | **557** | **+2** |
| matched | 3492 | 3492 | 0 |
| symbols | 3886 | 3887 | +1 |
| partial | 2695 | 2693 | −2 |
| unmatched | 654 | 655 | +1 |

⇒ 读数文档写「previous 557 -> current 557（未降）」是**最后一次 loop 调用的读数**，
不是 Phase B 前后对比；真实基线变化是 **555→557（+2）**，与 B1 修复两条 MatrixStacks 函数直接相关。

### 1.6 文档篡改证伪（C-F1）

```bash
$ python3 - <<'EOF'
p='docs/audit/2026-12-15-pipeline-readings.md'
s=open(p).read(); s2=s.replace('| unmatched | 654 |','| unmatched | 999 |'); assert s2!=s
open(p,'w').write(s2); print('tampered: unmatched 654 -> 999')
EOF
tampered: unmatched 654 -> 999
$ python3 pipeline/cli.py status --strict >/tmp/c_tamper_status.log 2>&1; echo "exit=$?"
exit=0
$ grep -c "999" /tmp/c_tamper_status.log
0
$ cp /tmp/phase_review_backup/pipeline-readings.md docs/audit/2026-12-15-pipeline-readings.md
$ md5sum docs/audit/2026-12-15-pipeline-readings.md
b387566828411ca9293c09c2446904b2  （与篡改前一致）
$ git status --short docs/audit/2026-12-15-pipeline-readings.md
（无输出 = clean）
```

⇒ 读数文档**无任何机器门禁保护**：把关键数字改成 999，`status --strict` 仍 exit 0。
文档数字的唯一保障是人工重算（本次即靠人工重算发现 unmatched 错误）。

---

## 2. C1 复核（读数登记与文档）

| 计划项 | 实测 | 判定 |
|---|---|---|
| 写 `docs/audit/2026-12-15-pipeline-readings.md`（读数+命令+日志路径） | 存在，54 行，tracked（commit a5d2e484f），含三张表（读数/日志路径/耗时）+ L1 三限定 | ✅ 但有数值错误（C-1/C-2） |
| 更新 CLAUDE.md loop 基线（S2 231/231、errors 0、L1 554） | `git show a5d2e484f -- CLAUDE.md`：第 210 行 `135/209·1302·184` → `231/231·0·557` | ⚠️ 数字已刷新（557 而非计划写的 554，符合实况），但命令带 `--expect-l1 557`，**本轮未执行过该命令** |
| 提交（分 phase，commit message 带 ev id 与病灶层三问答案） | B1/B2 commit `72481b258` 含病灶层三问 + ev_0107–0110；C1 commit `a5d2e484f` **无 ev id、无病灶层三问** | ⚠️ C-4 |
| 三限定随 L1 数字走 | 读数文档第 2 节列三限定 | ✅ 但百分比为旧样本（C-3） |

### 2.1 读数表逐项重算（12 项，11 对 1 错）

| 指标 | 文档 | 日志/JSON 实测 | 判定 |
|---|---|---|---|
| S2 | 231/231 | `_loop_last.json` codegen/probe 231/231；status 231/231 | ✅ |
| 总错误 | 0 | codegen log `S2 231/231, errors=0` | ✅（来源标注错：C-5） |
| L1 | 557 | `_loop_last.json` match.L1=557；log L1 557 | ✅ |
| L1+semantic | 592（557+35） | log `L1+sem: 592 -> 592` | ✅ |
| matched | 3492/3887 | log `3492/3887` | ✅ |
| partial | 2693 | log `partial 2693` | ✅ |
| oob | 1 | log `oob 1 (text_end 0 / file_end 1)` | ✅ |
| **unmatched** | **654** | log `unmatched 655` | ❌ **错 1** |
| compile-skip | 2 | log `compile-skip 2` | ✅ |
| unresolved-synth | 241 | log `unresolved-synth 241` | ✅ |
| carrier.paired | 173 | log `previous carrier.paired=173 -> current 173` | ✅ |
| link unresolved | 279 | `link_census.json` len=279；probe log `unresolved external symbols: 279` | ✅ |

耗时表（apply 62.0 / export 140.8 / codegen 412.9 / probe 612.6 / match 570.1）与 `_loop_last.json` 逐项一致 ✅。

### 2.2 C-2：L1 对比口径混用（关键）

文档写「`previous 557 -> current 557`（未降）。population `3886 -> 3887`（+1：PushMatrixStacks 导出后新符号）。
⚠️ 可比总体已变化，两次 L1 不可直接比较——L1 计数相同（557），分母+1，可接受。」

问题：
- population 对比用的是**父提交基线**（3886→3887），L1 对比用的是**最后一次 loop 调用的 previous**（557→557），
  两套口径不一致；
- 父提交 `s4_baseline.json` 的 match_L1=**555**，因此真实的 Phase B 前后变化是 **555→557（+2）**，
  且 `partial 2695→2693`、`unmatched 654→655` 也同步变化；
- 文档让读者以为 L1 原地不动（557→557），实际是 **+2 改善**；
- `compare_pal3.py` 无条件写 `s4_baseline.json`（`rebaseline: None`），中间 B1/B2 链路的 match 运行已把
  基线推进到 557，所以最后一次 loop 的 `previous` 不是 555。

⇒ 不是"读数错误"（557 是真值），而是**对比基准选择错误**：文档应写
「基线 555（Phase B 前）→ 557（+2），分母 3886→3887，可比总体已变化」。

### 2.3 C-3：L1 三限定百分比陈旧

文档写「重定位覆盖约 **27.65%** 字节，其中约 **19.24%** 有隐藏差异」。
这两个数出自 `docs/knowledge/gotcha_l1_reloc_dontcare_three_qualifications.md` 的 **L1=182 / 7089 字节**样本（2026-10-15 T146）。
当轮日志实测为：重定位覆盖 **20.6%**、隐藏差异 **14.5%**（L1=557 / 22291 字节）。
三限定的**性质**正确，但**数字不是本轮实测**，引用时应标注来源样本或改用本轮数字。

### 2.4 C-5：来源标注不精确

文档「总错误 | 0 | `_loop_last.json` expect.errors」——`expect.errors` 是**断言参数**（命令传入的 0），
不是实测值；实测错误数来自 `loop_codegen.log` 的 `errors=0`。

---

## 3. C2 复核（Phase C 独立复核）

本任务即 C2。产物为本文件 `docs/audit/2026-12-15-phaseC-review.md`（VERDICT + 逐条 + 复现命令 + 证伪用例）。
C2 的复核对象（C1/C3）见 §2/§4。

---

## 4. C3 复核（最终汇报）

计划 C3 要求「汇报三阶段完成度、当轮读数、剩余 blocker、下一步建议」。

**实测：无任何仓库产物。**

```bash
$ grep -rln "最终汇报" docs/ data/status/
（仅计划文件本身）
$ git log --oneline -5
a5d2e484f docs: B3/C1 固化——...
72481b258 fix(annotation): B1/B2 四值工作单——...
a21b2544d fix(annotation): 2个静态成员函数 cc 修正 thiscall→cdecl
04753fd39 chore: 审计分析报告 + 基线刷新（S2 231/231, L1 555）
bb219ad1e fix(pipeline): stage5 form2 组号修复 + L1 身份恢复
```

仓库中没有 `2026-12-15-phaseC-*.md` 之外的收口/汇报文档，也没有 C3 commit。
唯一可见的"汇报"是委派消息中的结果摘要（link unresolved 283→279、S2 231/231、L1 557 未降），
其中**没有剩余 blocker 清单与下一步建议**，且"L1 557 未降"沿用了 C-2 的口径问题。

⇒ C3 **无法从仓库复核**；若已口头/会话汇报，其内容与本次独立读数一致的部分（279 / 231/231 / 557）成立，
但「剩余 blocker」与「下一步建议」无留痕。记为 C-7。

---

## 5. 证伪用例汇总（Phase C）

| # | 扰动 | 预期 | 实测输出 | 判定 |
|---|---|---|---|---|
| **C-F1** | 把读数文档 `unmatched 654` 改成 `999` | `status --strict` 应报红（文档与实测不符） | `exit=0`；日志中 `999` 出现 0 次 | ❌ **文档无门禁保护**（读数登记只能靠人工重算） |
| C-F2（引用 Phase B F1/F2） | 注入伪造符号 / 注入已修复符号 | 门禁应报红 | 新符号报红（gap_growth）；已修复符号被陈旧账本静默豁免（ok:true） | ❌ 门禁对已修复符号回归 fail-open（详见 Phase B 报告） |

---

## 6. 问题清单

| 编号 | 严重度 | 问题 | 证据 | 建议 |
|---|---|---|---|---|
| C-1 | 中 | 读数文档 `unmatched=654`，loop 日志实测 655 | `loop_match.log: unmatched 655` vs 文档表 | 改为 655 |
| C-2 | 中 | L1 对比口径混用：文档「557→557 未降」，真实基线 555→557（+2）；population 却按 3886→3887 | 父提交 s4_baseline 555 / 当前 557；`_loop_last` L1_prev=557 | 文档改为「555→557（+2）」，并说明中间 match 运行已自动推进基线 |
| C-3 | 低 | L1 三限定百分比为 L1=182 旧样本（27.65%/19.24%），本轮实测 20.6%/14.5% | knowledge doc 来源说明 vs loop_match.log [metric] | 标注样本来源或改用本轮数字 |
| C-4 | 低 | C1 commit `a5d2e484f` 无 ev id / 病灶层三问（计划 C1 step 3 要求） | `git log -1 --format=%B a5d2e484f` | 补 amend/后续提交记录，或在文档中挂 ev id |
| C-5 | 低 | 「总错误 0」来源标 `expect.errors`（断言值），应为 codegen 实测 `errors=0` | `_loop_last.json` expect vs loop_codegen.log | 改来源标注 |
| C-6 | 低 | sub_515C90「挂账归 B2」与事实不符：B2 已完成且未选它；provenance 仅表格行，无 B1 step 4 要求的"待证"文字 | 计划 B2 exit criteria；provenance doc:152；grep 待证 无命中 | 明确 sub_515C90 的归属（留在账本=待证）并写进审计文档 |
| C-7 | 低 | C3「最终汇报」无仓库产物，剩余 blocker/下一步建议无留痕 | 全仓 grep「最终汇报」仅计划命中 | 补一份 `docs/audit/2026-12-15-final-report.md` 或会话汇报留档 |
| C-8 | 低 | 读数文档无机器门禁保护（篡改后 `status --strict` 仍 exit 0） | C-F1 | 可选：为关键读数表加一个轻量校验脚本，或在流程中要求人工重算复核 |

---

## 7. 恢复验证

- 读数文档：C-F1 篡改后已从 `/tmp/phase_review_backup/pipeline-readings.md` 恢复，
  md5 `b387566828411ca9293c09c2446904b2` 与篡改前一致，`git status --short` 无输出。
- 链接/注解数据文件：Phase B 复核的 F1–F6 扰动均已恢复并 md5 校验（见
  `docs/audit/2026-12-15-phaseB-review.md` §9）。
- `git status --short` 仅余复核前即存在的管线残留（match_objs manifest、`pipeline/_logs/loop_*.log`、
  untracked `_loop_last.json`），复核对象文件全部 clean。

---

## 8. 结论

Phase C 的**收口读数本体可信**：S2 231/231、总错误 0、L1 557、unresolved 279、四符号消失、
`status --strict` exit 0、全链五阶段 rc=0 均被独立复现。

但**读数登记的质量低于收口应有的精度**：unmatched 错 1、L1 对比基准选错（掩盖真实 +2）、
三限定百分比用旧样本、C1 commit 缺 ev id、C3 无留痕。这些问题不影响代码与产物，
但会让后续会话按错误基准判断回归/进展。**建议先修 C-1/C-2/C-6，再宣布 Phase C 收口。**
