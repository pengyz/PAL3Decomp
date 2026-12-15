# 2026-12-15 Spec 对抗复核：loop 门禁与链接闭环设计

> 复核对象：`docs/superpowers/specs/2026-12-15-loop-gate-and-link-closure-design.md`（commit 83c1efc88）
> 复核方式：只读代码核查 + 只读命令 + `/tmp` 构造数据实验。未修改仓库文件、未跑 apply/export/codegen/probe/match 全链、未刷新任何基线（s4_baseline / link_buckets_baseline / link_census / compile_baseline / baselines/latest）。
> 复核者：spec-redteam（独立对抗复核）。所有行号基于当前工作树 HEAD 83c1efc88（工作树另有既有脏文件，非本次产生）。

## 1. VERDICT: refuted

设计在四个关键点上不成立：

1. **A1 退出语义按字面实现会继续跳过 lvar flush**（`qexit(4)` 当前就跳过，改成同位置的 `qexit(0)` 不会修复，只是把退出码从 4 变 0，lvar 持久化丢失照旧）。
2. **A1 的“两个失败点 / `import_exception`”与代码不符**：实际只有一个 `s_fail.append` 收集点，reason_code 只能从自由文本反解（正是 spec 声称避免的做法）或重构 `create_fixed_struct` 返回契约；`import_exception` 无对应路径。
3. **A4 的“codegen 的 compile_regression 恒红”前提为假**（实跑 RC=0），而 loop 的 TOLERATED 按**阶段名**匹配，会把整个 codegen 阶段的任何失败（含 cmd_codegen 内部 probe s2 / snapshot / lint / 不变量 lint）一并吞掉——这是真实的 fail-open。
4. **A2/A3 的验收判据自相矛盾或依赖不存在的能力**：A2 首跑 reason 是 `0->4` 而非测试期望的 `2->4`；A3 引用的“重锚入口 / `--update-baseline`”不存在，`--save-baseline` 全量重建会删掉全部 vanished 键，与复核项②“只动这一条”直接冲突。

另有 link 门本身两条 fail-open（分类器崩溃/buckets 不可读 → `ok=True`）在 A2 中未被处理，且已被既有单测固化。

---

## 2. 逐条核查的事实

### 2.1 `apply_annotations.py`：`s_fail` 收集点、`qexit` 顺序与 lvar flush

| 事实 | 位置 | 证据 |
|---|---|---|
| `s_fail` 初始化 | `pipeline/ida/apply_annotations.py:3265` | `s_fail = []` |
| **唯一**失败收集点 | `pipeline/ida/apply_annotations.py:3371` | `s_fail.append((sname, err))`；`err` 是 `create_fixed_struct` 返回的自由文本 |
| INCOMPLETE 重试分支 | `pipeline/ida/apply_annotations.py:3352-3364` | `if not ok and 'incomplete' in str(err).lower(): del_named_type(...) + 重试`，仍失败才落到 3371；不是独立收集点 |
| `create_fixed_struct` 无 try/except | `pipeline/ida/apply_annotations.py:3349` 调用处无保护；异常走顶层 `:4401-4423` `idc.qexit(1)` | 无 `import_exception` 路径 |
| `ordered` 名字唯一 | `pipeline/ida/apply_annotations.py:3121-3135` | 由 `dict(structs)` 构建，`remaining.pop(sname)`；`ordered.extend(remaining.items())` 兜底环 |
| `[WARN] ... continuing` | `pipeline/ida/apply_annotations.py:3414-3418` | 先 WARN 再继续；`:3418` 打印 `[3] Structs: 883/887 imported successfully (fail=4)` |
| `idc.save_database` 早于 s_fail 分支 | `pipeline/ida/apply_annotations.py:4365` | `idc.save_database(idc.get_idb_path(), 0)` 在 `if s_fail` 之前 |
| `s_fail` 分支 | `pipeline/ida/apply_annotations.py:4382-4387` | `if s_fail: log("[FATAL] ... exiting non-zero ...") ... idc.qexit(4)` |
| lvar flush | `pipeline/ida/apply_annotations.py:4393-4394` | `ida_loader.save_database(None, 0)` + `log("[save] database flushed (user lvar settings 持久化)")` |
| `qexit(0)` 在 flush 之后 | `pipeline/ida/apply_annotations.py:4397` | 正常收尾才到 |
| lvar flush 为何必须显式做 | `pipeline/ida/apply_annotations.py:4389-4392` | 注释：`idc.save_database` 的路径与 lvar 存储节点不同，`qexit` 不保证 flush；实证“apply 进程内 set_lvar_type+save 成功，新进程 fresh decompile 仍是旧类型；SetType 函数签名持久化正常” |

**AST 顺序实测**（只读）：

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import ast
src = open('pipeline/ida/apply_annotations.py', encoding='utf-8').read()
tree = ast.parse(src)
calls = []
for node in ast.walk(tree):
    if isinstance(node, ast.Call):
        fn = ast.unparse(node.func)
        if fn in ('idc.qexit', 'ida_loader.save_database', 'idc.save_database'):
            calls.append((node.lineno, fn, ast.unparse(node)))
for c in sorted(calls):
    print('line %4d  %s' % (c[0], c[2]))
PY
```

输出（关键行）：

```
line 4365  idc.save_database(idc.get_idb_path(), 0)
line 4387  idc.qexit(4)
line 4394  ida_loader.save_database(None, 0)
line 4397  idc.qexit(0)
```

结论：`qexit(4)` 位于 lvar flush **之前**，当前确实跳过 flush；把该分支内改成 `qexit(0)` 仍然跳过 flush，只是退出码不同。正确做法是**不要在 s_fail 分支提前 qexit**，记录 `[BLOCKED]` 后 fall through 到 `:4393-4397` 正常收尾。

**真实日志佐证**（`pipeline/ida/_logs/apply_annotations_log.txt`，mtime 2026-12-15 09:14）：

```bash
grep -n "Structs:\|FATAL\|incomplete\|Done. Database" pipeline/ida/_logs/apply_annotations_log.txt | tail
grep -n "database flushed" pipeline/ida/_logs/apply_annotations_log.txt || echo '(无 database flushed 行)'
tail -3 pipeline/ida/_logs/apply_annotations_log.txt
```

关键输出：

```
184:[FATAL] Struct import failed: CEffCamera → TAUDT_FIXED incomplete for CEffCamera (get_udt_details()==False (incomplete UDT shell); layout unreadable (get_udt_details() failed) — no geometric bounds available; this is the empty-shell form)
209:[FATAL] Struct import failed: CEffTemplate → ...
225:[FATAL] Struct import failed: CEffTime → ...
249:[FATAL] Struct import failed: GameObject → ...
321:[WARN] 4 struct imports FAILED — continuing. Fix annotation offsets or types for these:
326:[3] Structs: 883/887 imported successfully (fail=4)
385:[*] Done. Database saved.
386:[FATAL] 4 struct(s) failed to import — exiting non-zero so the `apply && export && codegen` chain stops here.
(无 database flushed 行)
```

日志末尾没有 `[save] database flushed` 行，实证 `qexit(4)` 跳过了 lvar flush。

### 2.2 `pipeline/cli.py`：`cmd_apply` / `LOOP_*` / `cmd_loop` / `_link_section`

| 事实 | 位置 | 证据 |
|---|---|---|
| `cmd_apply` 先跑 `cli.py check`（可用 `APPLY_GATE_OFF` 关） | `pipeline/cli.py:358-363` | `_rc = subprocess.run([sys.executable, ... 'check'])` |
| apply 失败后**仍跑** `fix_vtable_types.py` | `pipeline/cli.py:371-372` | `ok = _run_ida('apply_annotations.py', ...)` 后立即 `vtok = _run_ida('fix_vtable_types.py', ...)`，之后才 `if not ok: sys.exit(1)` |
| apply 非零 → 外部 rc=1（不是 4） | `pipeline/cli.py:373-384` | `_run_ida` 返回 `returncode == 0` 布尔，`cmd_apply` 统一 `sys.exit(1)` |
| `LOOP_STAGES` | `pipeline/cli.py:1181-1187` | `apply [] / export [] / codegen ['all'] / probe ['all'] / match []` |
| red_gates 由 gate 前缀归一为阶段名 | `pipeline/cli.py:1262` | `red_gates = {g['gate'].split(' → ')[0].replace(' all', '') for g in red}` |
| TOLERATED 按阶段名匹配 | `pipeline/cli.py:1296` | `tolerated = name in red_gates` |
| 非容错失败才 break | `pipeline/cli.py:1313-1315` | `if report['failed']: ... break` |
| **`_link_section()` 在 for 循环之后无条件执行** | `pipeline/cli.py:1320-1325` | 即使前面阶段失败/break 也执行 |
| `_link_section` 对“有 reason 且 counts 为空”返回 0 | `pipeline/cli.py:945-947` | `print('[Link] WARN: %s —— 跳过五桶摘要' % r['reason']); return 0` |
| 失败文案硬编码“真缺口 … 增长” | `pipeline/cli.py:966-968` | `print('[Link] REGRESSION: 真缺口 %s → %d（增长，基线不刷新）' % (r.get('prev_gaps'), len(gaps)))`，与真实 reason 无关 |
| `probe` 阶段内 link 门禁 | `pipeline/cli.py:997-1006` | `args[0] in ('all','link')` 时跑 `link_probe.py --check`，非零 `sys.exit` |
| `probe` 阶段内分类器 | `pipeline/cli.py:1014-1016` | 手动跑 `link_unresolved_classify.py`（重写 buckets JSON） |
| `probe` 阶段内回归门 | `pipeline/cli.py:1055-1058` | `regression_detector --check`；非零则 `sys.exit(check_rc)`，否则 `--save-baseline` |

### 2.3 `pipeline/preflight.py`：`known_red_gates` 与 `_s2_of_latest`

```bash
cd /home/peng/workspace/PAL3Decomp && sed -n '160,190p' pipeline/preflight.py
```

- `:167-176`：只要 `(cok, ctot) != (lok, ltot)`（compile_baseline 与 latest 的 S2 ok/total 不等）就判 `codegen all → compile_regression` 红——**这是文件口径启发式，不是实际门禁结果**。
- `:185-189`：`ratchet` 存在且 `live_l1 is None` 时判 `match → L1 棘轮（待测）` 红。
- `:108-112`：`_s2_of_latest` 统计 latest.json **全部** `results`（s1+s2 混算）。

实跑（只读）：

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 python3 pipeline/cli.py status
```

关键输出：

```
当前普查（data/status/probe_census.json）：
  S2 231/231 · 总错误 0 · 2026-12-15T09:24:59.712946

⚠️ 基线"真相源"（**三方互不相干**，全部只读展示）：
  compile_baseline.json      S2 160/229  | tools/compile_regression.py（codegen all 内部）
                               @ 2026-11-27T21:43:18.569916
  baselines/latest.json      S2 925/995  | tools/regression_detector.py（probe 内部）
                               @ 2026-12-03T20:26:54.311840
  s4_baseline.json           L1 棘轮=554（pipeline/compare_pal3.py）
  ⇒ ❌ **两份 S2 基线互相矛盾**（160/229 vs 925/995）

已知恒红门禁（2 条）—— 自动化循环必须先知道它们，否则分不清信号与噪声：
  ❌ codegen all → compile_regression
       记录 160/229 / 实况 925/995 —— compile_baseline.json 陈旧（文件集变化被当成回归）
  ❌ match → L1 棘轮（待测）
       记录 554 / 实况 未知 —— 尚无本次 loop 的 L1 读数；status 只能显示记录值
```

⇒ `red_gates` 当前 = `{'codegen', 'match'}`；`apply`/`export` 不在其中（spec 疑点 (d) 的答案是“当前不会误容忍 apply/export，但机制按阶段名、不是按门”）。

### 2.4 `pipeline/link_check.py` 与基线

- `:48-53`：分类器 OSError → `ok=True, reason='classifier_oserror'`；非零 → `ok=True, reason='classifier_exit_%d'`（**fail-open**）。
- `:55-58`：buckets 非 dict → `ok=True, reason='buckets_unreadable'`（**fail-open**）。
- `:75-78`：gap 增长优先失败（`reason='gap_growth:%s->%d'`），早退不写基线。
- `:79-82`：`if sig: ok=False, reason='signature_mismatch:%d' % len(sig)`——**不与基线比较**，sig 非空即失败。
- `:84-89`：只有 gap 未增且 sig 为空才写基线。
- 现有单测固化 fail-open：`tests/test_link_check.py:59-62` `test_missing_classifier_is_advisory` 断言 `ok=True`；`tests/test_link_gate.py:35-36` `test_gate_passes_when_no_baseline` 断言无基线即通过。

`data/status/link_buckets_baseline.json` 实际内容（无 `sig_count` 键）：

```json
{"buckets": {"crt_boundary": 3, "unit_not_linked": 381, "declared_undefined": 444,
             "signature_mismatch": 2, "engine_sdk_boundary": 169},
 "generated_at": "2026-12-03T22:45:20"}
```

`data/status/link_unresolved_buckets.json`：`counts = {crt_boundary:2, unit_not_linked:0, declared_undefined:274, signature_mismatch:4, engine_sdk_boundary:10}`，`sum=290`；`meta.census_source` 指向 live `link_census.json`，`unique=290`。

`data/status/link_census.json`（工作树，mtime 2026-12-15 09:26:28）：`units_linked=231`、`units_skipped=0`、`unresolved=290`。

### 2.5 `tools/regression_detector.py`：vanished 判据与重锚入口

- `:95-134`：`extract_results` 对 s1 单元加 `"s1:"` 前缀，s2 不加。
- `:724-748`：`_vanished_fail = [u for u, st, _ in vanished_units if st != 'ok']`；`has_regression` 含 `bool(_vanished_fail)`；打印 `[vanished] N 个失败单元从 census 蒸发(回归门视同回归):`。
- CLI 参数只有 `--save-baseline / --baseline-name / --check / --report / --before / --after / --format / --output / --self-test`：**没有 `--update-baseline`，没有单条重锚入口**（`grep add_argument` 实证）。

vanished 枚举（自写只读脚本）：

```
latest.json 995 keys；census s1=760、s2=231
vanished s1 = 8: CEffCamera.h(ok)、CEffTemplate.h(ok)、CEffTime.h(ok)、CPKTableU.h(**fail**)、
                 GameObject.h(ok)、UIButton_UIBUTTON_STATE.h(ok)、UIStaticFlex_State.h(ok)、gbOctree.h(ok)
vanished s2 = 0
```

因只有 `status != 'ok'` 的蒸发计入回归（`tools/regression_detector.py:739`），**实际只有 `s1:pal3/src/Misc/CPKTableU.h` 一条触发门禁**。

`pal3/src/Misc/CPKTableU.h` 已不存在（`ls`: No such file or directory）；`pal3/src/Misc/tagCPKTable.h` 存在（398 字节）且在 census s1 中。⇒ A3 复核项①“文件已删除”成立。

### 2.6 `tools/compile_regression.py` 实跑结果（只读，不带 `--update-baseline`）

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 python3 tools/compile_regression.py | tail -6
echo "RC=${PIPESTATUS[0]}"
```

输出：

```
  + pal3/src/globals.cpp

Net change: +71 files
RC=0
```

⇒ **compile_regression 当前退出码为 0**：`compare()`（`tools/compile_regression.py:80-86`）只把“基线 ok 文件现在 fail”算回归，当前 160 个基线 ok 文件全部仍 ok，另有 +71 改善。`known_red_gates` 把它标红是文件口径启发式的假阳性。

### 2.7 `#761` / `#779` / `unresolved_provenance` 核对

- `docs/audit/2026-12-14-ceff-gameobject-size.md` §0：4 类均判 **C（证据不足）**，不落 `base_size`；缺 `operator new(N)` 立即数或 ctor 最大写偏移证据。与 spec A1“4 类判 C 级无证据、冻结几何”一致。
- `docs/audit/2026-12-15-not-exported-pilot.md`（#779）存在：unresolved 293→290、S2 231/231、L1 554、units_linked 231；与当前 status 一致。
- `data/status/unresolved_provenance.json`：`source = data/status/link_census.json unresolved 293`（generated 2026-12-15T06:30）；`blockers = {data_symbol:31, not_in_identity:47, ...}`。⇒ Phase B 引用的 47/31 是 **293 快照**；当前 census 已 290。

---

## 3. 漏洞清单

### V1（fail-open / 数据丢失）A1 的 `qexit(0)` 放在 s_fail 分支内，仍跳过 lvar flush

- **现象**：spec L80“保存数据库后 `qexit(0)`”；`pipeline/ida/apply_annotations.py:4382-4387` 的 `if s_fail` 分支内是 `idc.qexit(4)`，lvar flush 在 `:4393-4394`。
- **为什么是漏洞**：按 spec 字面在该分支内改 `qexit(0)`，lvar flush 仍被跳过。代码注释 `:4389-4392` 明确 lvar 存储节点与 `idc.save_database` 路径不同、`qexit` 不保证 flush；日志实证当前 `qexit(4)` 已跳过（无 `[save] database flushed` 行）。A1 复核项③只查 `unexpected` 分支仍 `qexit(4)`，查不到这条数据丢失。
- **可复现命令**：见 §2.1 的 AST 脚本与日志 grep。
- **建议改法**：不要在 s_fail 分支提前 `qexit`；记录 `[BLOCKED]` 后 fall through 到 `:4393-4397` 正常收尾，让 `ida_loader.save_database(None, 0)` 执行；A1 验收增加“apply 日志必须含 `[save] database flushed`”与新进程 lvar 读回检查。

### V2（事实错误 + fail-open）A1 的“两个失败点 / `import_exception`”与代码不符，reason_code 只能从自由文本反解

- **现象**：spec L59-61 称 reason_code 在“两个失败点”就地确定、`import_struct` 抛异常 → `import_exception`。实际只有一个 `s_fail.append((sname, err))`（`pipeline/ida/apply_annotations.py:3371`），`err` 是自由文本；`:3352-3364` 是 INCOMPLETE 重试分支（非收集点）；`create_fixed_struct` 无 try/except，异常走顶层 `:4401-4423` `qexit(1)`。
- **为什么是漏洞**：在 `:3371` 处确定 reason_code 只能写 `'incomplete' in err`——正是 spec 声称避免的“从自由文本反解”；要真正结构化需改 `create_fixed_struct` 返回契约（20+ `return (False, ...)` 点），spec 未涉及。且 `import_exception` 无对应代码路径，账本里若出现该 reason_code 永远匹配不到真实失败。更重要的是：reason_code 粒度粗，同一结构名换一个仍含 `incomplete` 字样的新失败会被判 known 放行（`detail` 字段不参与匹配）。
- **可复现命令**：`grep -n "s_fail" pipeline/ida/apply_annotations.py`；`sed -n '3345,3375p' pipeline/ida/apply_annotations.py`。
- **建议改法**：要么改 `create_fixed_struct` 返回 `(ok, err, reason_code)`，要么在 spec 明确 reason_code 是“err 归类函数”并给出函数；删除 `import_exception` 或补 try/except 路径；账本匹配增加规范化 `detail` 摘要（detail 变化至少 WARN，不静默放行）。

### V3（fail-open）link_check 在分类器崩溃 / buckets 不可读时返回 `ok=True`，链接门静默通过

- **现象**：`pipeline/link_check.py:48-58`；`_link_section` 对“reason 非空且 counts 为空”返回 0（`pipeline/cli.py:945-947`）；既有单测 `tests/test_link_check.py:59-62` 断言 `ok=True`。
- **为什么是漏洞**：A2 只改 sig 棘轮与打印，不改这两条 fail-open。分类器崩溃时链接门“跳过”而非失败；A4 的“unresolved≤290”只在分类器成功时才有意义，否则验收读数为空却仍 exit 0。
- **可复现命令**：见 §4 实验 E1 的 B/C 场景。
- **建议改法**：分类器非零 / buckets 不可读应 `ok=False`（有基线时 fail-closed）；若坚持 advisory，loop 的 `_link_section` 不得 return 0，应返回非 0 并计入 `report['failed']`；把 `test_missing_classifier_is_advisory` 改为 fail-closed 断言。

### V4（判据自相矛盾）A2 的 sig 棘轮首跑 `0->4`，与 spec 测试期望 `2->4` 不一致

- **现象**：`data/status/link_buckets_baseline.json` 无 `sig_count`；spec L97“旧基线无该键时视为 0”；spec L115 测试期望 reason 含 `signature_mismatch:2->4`。
- **为什么是漏洞**：`2` 来自 `buckets.signature_mismatch`（2026-12-03 计数），不是 `sig_count`；两字段被混用。真实基线下首次运行 reason 只能是 `signature_mismatch:0->4`，`2->4` 无法在真实状态上产生，只能靠合成 fixture——该验收项不可证伪于真实基线。
- **可复现命令**：见 §4 实验 E1 的 D 场景。
- **建议改法**：明确 prev_sig 来源（新 `sig_count`；兼容读取旧 `buckets.signature_mismatch` 需写明），测试断言真实基线下首跑 `0->4`；或把“重锚 sig_count=4”作为前置步骤后再测增长。

### V5（能力不存在）A3 引用的“重锚入口 / `--update-baseline`”不存在；`--save-baseline` 全量重建与复核项②冲突

- **现象**：spec L124-125；`tools/regression_detector.py` 无 `--update-baseline` / 单条重锚 CLI。
- **为什么是漏洞**：跑 `--save-baseline` 会全量重建 latest.json，删掉全部 vanished 键（含 7 条 ok）并改写全部条目，复核项②“只动这一条，其余基线条目逐条未变（diff 基线 JSON）”不可达；只有手工删单键能满足。
- **可复现命令**：见 §4 实验 E2。
- **建议改法**：spec 改为“手工删除 `latest.json` 中 `s1:pal3/src/Misc/CPKTableU.h` 单键”，给出确切命令（如 `python3 -c` 单键删除 + `git diff` 复核）；或新增真正的单键重锚入口并补测试。

### V6（A4 前提为假 + fail-open TOLERATED）“codegen 恒红”不成立；TOLERATED 按阶段名匹配会吞掉整个 codegen 阶段的任何失败

- **现象**：`tools/compile_regression.py` 实跑 RC=0（§2.6）；`preflight.known_red_gates` 用 `(cok,ctot)!=(lok,ltot)` 启发式判红（`pipeline/preflight.py:167-176`）；`pipeline/cli.py:1262` 把 gate 前缀归一为阶段名，`:1296` `tolerated = name in red_gates`。
- **为什么是漏洞**：`red_gates={'codegen','match'}`；任何 codegen 阶段非零都被标 TOLERATED，包括 `cmd_codegen` 内部的 probe s2 失败（`pipeline/cli.py:554-562`）、snapshot 失败（`:569-573`）、参数名 lint 失败（`:582-587`）、不变量 lint 失败。spec 说“由已知恒红机制承担”，但该机制不区分具体门，是**阶段级 fail-open**：codegen 真实失败时 loop 可 exit 0，A4 的“五段 rc=0”看似达成。
- **可复现命令**：`python3 tools/compile_regression.py`（RC=0）；`sed -n '167,176p' pipeline/preflight.py`；`sed -n '1262,1296p' pipeline/cli.py`。
- **建议改法**：`known_red_gates` 改为实测门禁结果（跑 compile_regression 或读其 rc），不要用文件口径启发式；TOLERATED 按具体 gate id（如 `codegen:compile_regression`）匹配，不按阶段名；cmd_codegen 内部子门失败不得被 compile_regression 的红标记覆盖。

### V7（fail-open）loop 在阶段失败后仍执行 `_link_section`，可能用陈旧 census 刷新 link 基线

- **现象**：`pipeline/cli.py:1313-1315` break 后，`:1320-1325` 无条件调 `_link_section()`；`link_probe --check` 失败时不刷新 `link_census.json`（`pipeline/link_probe.py:263-266`），但分类器读的是现有 census。
- **为什么是漏洞**：apply/export/probe 失败时 link 门仍可能判定“通过”并写 `link_buckets_baseline.json`，违背“失败时不写盘”；A2 的“基线只在通过时刷新”未覆盖“阶段失败”情形。
- **可复现命令**：代码级证据（未能端到端跑 loop，见 §5）。
- **建议改法**：仅当 `report['failed']` 为空（或至少 probe 成功）时才执行 `_link_section` / 写基线；阶段失败时打印 `[Link] SKIPPED (stage failed)`。

### V8（fail-open）`link_unresolved_classify.py` 的 999 fallback 已静默失效

- **现象**：`tools/link_unresolved_classify.py:66-97`：`auto` 模式若 live unique != 999 且 HEAD/历史无恰好 999 的 census，静默回退 live。实测：

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import sys; sys.path.insert(0, 'tools')
import link_unresolved_classify as luc
census, meta = luc.load_census('auto')
print('load_census(auto) meta =', meta)
print('unique =', len(census.get('unresolved') or {}))
PY
```

输出：`load_census(auto) meta = {'census_source': '/home/peng/workspace/PAL3Decomp/data/status/link_census.json', 'generated_at': '2026-12-15T09:26:28', 'unique': 290}`（无 `fallback_head_999` 键）。

git 历史最近 8 次提交 `link_census.json` 的 unresolved = 292, 672, 735, 694, 708, 762, 1014, 917，无 999。
- **为什么是漏洞**：设计意图是并发 re-link 时回退稳定卡片；现在 fallback 永远不触发（静默），且一旦未来历史出现 999，会用陈旧 census 分类，link 门读数与本次 probe 脱钩。
- **建议改法**：删除 999 魔法数，改用本次 probe census 的时间戳/生成时间校验；或 fallback 时显式 WARN 并 fail-closed。

### V9（根因）`preflight._s2_of_latest` 混算 s1+s2，latest 与 compile_baseline 不可比

- **现象**：`pipeline/preflight.py:108-112` 统计 latest.json 全部 `results`（s1+s2）；status 显示 925/995 vs 160/229。
- **为什么是漏洞**：这是 V6 启发式假阳性的根源；两份基线口径不同却拿来判红，把“文件集变化”当“门禁恒红”。
- **可复现命令**：`python3 pipeline/cli.py status`（§2.3）。
- **建议改法**：`_s2_of_latest` 只取 s2 键（或 status 分别展示 s1/s2），并把 compile_baseline 的 ok_files 口径与 latest 对齐后再比较。

### V10（判据数据依赖）A3“vanished 只在 `s1:` 前缀触发”是当前数据的巧合，不是结构规则

- **现象**：vanished 共 8 条（全为 s1），其中 7 条 ok 不触发；s2 当前 0 蒸发；`extract_results` 对 s1 加 `s1:` 前缀、s2 不加（`tools/regression_detector.py:99-134`）。
- **为什么是漏洞**：若某个 s2 `.cpp` 的 fail 单元蒸发，同样触发；spec 把当前数据的巧合当规则，验收时可能误判“只有 header 会触发”。
- **可复现命令**：§2.5 的 vanished 枚举。
- **建议改法**：spec 改为“vanished 判据与前缀无关，只对 `status != 'ok'` 生效；当前仅 `s1:pal3/src/Misc/CPKTableU.h` 触发”。

### V11（输入陈旧）`unresolved_provenance.json` 基于 293 生成，当前 census 290

- **现象**：provenance `source = ... unresolved 293`（generated 2026-12-15T06:30），`blockers` 中 `not_in_identity=47`、`data_symbol=31`；当前 `link_census.json` unresolved=290。
- **为什么是漏洞**：Phase B 工作单人口数字（47/31）来自 293 人口，与当前 290 不一致；spec 未标注快照时点，按 47/31 开工会与实况错位。
- **可复现命令**：`python3 -c "import json;d=json.load(open('data/status/unresolved_provenance.json'));print(d['source'], d['blockers'])"`。
- **建议改法**：标注“293 快照（2026-12-15T06:30）”，Phase B 前重新生成或按当前 census 重算两桶人口。

### V12（A4 内部矛盾）“五段 rc=0”与“codegen 恒红仍 TOLERATED”互斥，复核项 A4① 不可达

- **现象**：spec L134-135“期望：apply/export/codegen/probe/match 五段 rc=0（codegen 的 compile_regression 恒红仍按 TOLERATED 记录）”；spec L201 复核项“`_loop_last.json` 五段 rc 全 0”。
- **为什么是漏洞**：TOLERATED 的定义是该阶段 rc≠0（否则不需要容忍）；两者不能同时成立。即使 compile_regression 实际 RC=0（V6），spec 的措辞仍自相矛盾——复核项①在 spec 自己的语义下恒假。
- **建议改法**：删掉“恒红 TOLERATED”或把 A4① 改为“四段 rc=0 + codegen TOLERATED 且有据（列出被容忍的具体 gate）”。

---

## 4. 证伪实验记录

### E1：link_check fail-open + sig 棘轮首跑 reason（`/tmp` 临时工程，不碰仓库）

构造 `/tmp/redteam_link_*`：`tools/link_unresolved_classify.py` 伪分类器 + `data/status/link_buckets_baseline.json`（真实基线内容，无 `sig_count`）。

命令（节选）：

```bash
cd /home/peng/workspace/PAL3Decomp && python3 /tmp/exp_link_failopen.py
```

输出：

```
[A] 现行为 evaluate: {"ok": false, "reason": "signature_mismatch:4", "baseline_written": false, "prev_gaps": 444}
    baseline 仍存在 sig_count 键? False
[B] classifier exit 7: {"ok": true, "reason": "classifier_exit_7", "baseline_written": false}
[C] buckets 不可读: {"ok": true, "reason": "buckets_unreadable", "baseline_written": false}
[D] A2 语义: baseline 缺 sig_count → prev_sig=0, cur=4 ⇒ reason 应为 signature_mismatch:0->4
    spec 测试期望 signature_mismatch:2->4 —— 与 0->4 矛盾
```

证伪结论：
- A：现行为 sig 非空即失败且不写基线（`pipeline/link_check.py:79-82`），A2 必须重构写盘条件（spec“下降→通过并写回”与现行实现矛盾）。
- B/C：分类器崩溃 / buckets 不可读 → `ok=True`，**链接门 fail-open**（V3）。
- D：A2 首跑 reason 为 `0->4`，与 spec 测试期望 `2->4` 矛盾（V4）。

### E2：A3 单条重锚 vs `--save-baseline` 全量重建（`/tmp` 临时基线，不碰仓库）

构造 `/tmp/redteam_reg_*`：census 仅 1 个单元；latest.json 含 3 键（`s1:CPKTableU.h` fail、`s1:OKGone.h` ok、`pal3/src/Stay.cpp` ok）。

命令（节选）：

```bash
cd /home/peng/workspace/PAL3Decomp && python3 /tmp/exp_reg_reanchor.py
```

输出：

```
[1] 原基线: vanished = [('pal3/src/Stay.cpp', 'ok', 0), ('s1:pal3/src/Misc/OKGone.h', 'ok', 0), ('s1:pal3/src/Misc/CPKTableU.h', 'fail', 1)]
    _vanished_fail = ['s1:pal3/src/Misc/CPKTableU.h'] ⇒ has_regression = True
[2] 手工只删 1 键后: vanished = [('pal3/src/Stay.cpp', 'ok', 0), ('s1:pal3/src/Misc/OKGone.h', 'ok', 0)]
    _vanished_fail = [] ⇒ has_regression = False （ok 态蒸发不计）
[3] save_baseline 后 latest.json keys = ['s1:pal3/src/Stay.cpp']
    原 3 键中被保留: []
```

证伪结论：
- [1]：fail 态蒸发触发回归，ok 态不触发——与 `--check` 判据一致。
- [2]：**手工删 1 键即可消除回归**，证明“单条重锚”可行但只能手工做。
- [3]：`save_baseline` 全量重建后原 3 键一个不剩，**复核项②“只动这一条”与 `--save-baseline` 不可兼得**（V5）。

### E3：compile_regression 实跑证伪“codegen 恒红”

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 python3 tools/compile_regression.py | tail -6
echo "RC=${PIPESTATUS[0]}"
```

输出：`Net change: +71 files` / `RC=0`。

证伪结论：spec 的前提“codegen 的 compile_regression 恒红”在当前 HEAD 不成立（V6）；`known_red_gates` 把它标红是启发式假阳性。

### E4：AST 顺序 + 真实日志证伪“qexit(0) 能救 lvar flush”

见 §2.1 的 AST 输出与日志 grep。证伪结论：`qexit(4)` 位于 `ida_loader.save_database(None, 0)` 之前；日志无 flush 行。把该分支改成 `qexit(0)` 不会改变顺序（V1）。

### E5：既有单测实跑（只读，`-p no:cacheprovider` 避免写缓存）

```bash
cd /home/peng/workspace/PAL3Decomp && PYTHONDONTWRITEBYTECODE=1 timeout 180 \
  python3 -m pytest -p no:cacheprovider \
  tests/test_apply_udt_retry.py tests/test_link_check.py tests/test_link_gate.py -q
```

输出：`17 passed in 0.18s`。

证伪结论：`test_missing_classifier_is_advisory`（`tests/test_link_check.py:59`）与 `test_gate_passes_when_no_baseline`（`tests/test_link_gate.py:35`）把 fail-open 固化成“正确行为”；A2 若不改这两条语义，新测试与既有测试会互相冲突。

---

## 5. 未能验证的项

1. **未跑 apply/export/codegen/probe/match 全链**（任务硬性禁止）。因此：
   - A1 改后 `qexit(0)` 对 S2/L1 的实际影响未实测（lvar flush 丢失是否改变 Hex-Rays 输出、是否影响 231/231 或 554，未验证）。
   - V7（阶段失败后 `_link_section` 仍写 link 基线）只有代码级证据，未端到端复现。
   - A4 的“五段 rc=0 / exit 0”是否可达未实跑。
2. **未跑 `pipeline/link_probe.py --check`**：它会编译/链接 S2 单元并在通过时写 `link_census.json`（相当于刷新链接基线），超出只读边界。
3. **未验证 `ida_loader.save_database(None, 0)` 在 IDA 9.1 中是否真的持久化 lvar**：仅有代码注释（`pipeline/ida/apply_annotations.py:4389-4392`）与日志缺失 flush 行的间接证据，未做新进程 lvar 读回实验。
4. **未逐条核对 A2 声称的“4 条 sig 在 12-03 时都在 unresolved 中”**：需要 2026-12-03 的 `link_unresolved_buckets.json` 历史版本；当前文件已被 2026-12-15 的 290 结果覆盖，未做 git 历史回放。
5. **未验证 `cmd_match` 在 L1=554 时的退出码细节**：只读了 ratchet 分支与 `known_red_gates`，未实跑 match。
6. **未核对 spec 的“Phase B 四值工作单”逐条可行性**：`unresolved_provenance.json` 存在但人口基于 293 快照（V11）；未逐条映射到 290 现状。

---

## 附：本次复核未修改仓库文件的说明

所有实验均使用 `/tmp/redteam_*` 临时目录；仓库内仅执行只读命令（`status`、`--check`、`compile_regression` 不带 `--update-baseline`、pytest 带 `-p no:cacheprovider`）。`git status` 中出现的 `data/status/*` 与 `pipeline/_logs/loop_apply.log` 改动为本次复核开始前既有脏文件（HEAD 83c1efc88 工作树状态），非本次产生。
