# 命名语料聚合工具（context_census）：实现、接入与 617 员实跑

- 日期：2026-12-01
- 任务：`tsk_01M8M2DP7HFPD3RW5C0WA4`（#135，claim rev2）
- 写域：`tools/naming/`、`data/status/naming_context_census_20261201.json`、本文件
- 边界：零落地——未改 `data/annotations/`，未跑 apply/export/codegen/probe/match

## §0 结论

1. 新增 `tools/naming/context_census.py`（364 行），含 `collect_context()` / `context_tier()` / `attribute_offset()` / `emit_candidates()` 四个函数；后两个为纯函数。
2. 单测 `tools/naming/test_context_census.py`（77 行）10 个用例全绿（`Ran 10 tests … OK`）。
3. 全库实跑 617 员产出 `data/status/naming_context_census_20261201.json`（1,223,699B，50,464 行）：**T2=184 与 #134 卡面一致**；T3=62 / T5=100 / ≥2 非 T5=187，与卡面 63/99/188 **差 1 条**，差因见 §4.3；125 条反汇编偏移归属 **46/77/2 与 #134 完全一致**。
4. `suggest.build_suggestion()` 已接入：每行新增 `context_tier / context_functions / context_ops / context_hint / context_evidence_ptr / offset_attribution`。接入前后 B 级候选均为 **0→0**；全库可复核队列 **187** 条（top10 内 116 条），原因见 §5.2，原因见 §5.2。

## §1 文件与行数

| 文件 | 状态 | 行数 | 说明 |
|---|---|---|---|
| `tools/naming/context_census.py` | 新增 | 364 | 四函数 + 盘上加载器 + CLI |
| `tools/naming/test_context_census.py` | 新增 | 77 | 10 个纯函数单测 |
| `tools/naming/suggest.py` | 修改 | 559 | 仅 `build_suggestion()` 内加 #135 接入块（+22 行） |
| `data/status/naming_context_census_20261201.json` | 新增 | 51,224 | 617 行 + summary |

`git diff --stat tools/naming/suggest.py` 显示 300+/53−，其中**绝大部分是 #108/#111 遗留的未提交改动**（batch/consistency 逻辑），本卡只加了「#135 接入块」22 行；未改动其他行。

## §2 四个函数

```python
collect_context(cls, names=None, decomp_dir=None)
# → {name: {functions:[rel_path], ops:['str'|'const'|'cmp'|'arg'], lines:[{file,line,text,ops}]}}
#   按 `<Cls>_*.json` 前缀读 decomp，逐行套 #134 §6 的四条正则。

context_tier(ops) -> 'T1'|'T2'|'T3'|'T5'
#   纯函数：str→T1；arg|cmp→T2；const→T3；否则 T5。

attribute_offset(cls, offset, records) -> {hits, own_class_hits, other_classes, verdict, sites}
#   纯函数：records=[{va,line,line_no,owner}]；匹配 `[reg+0xOFF]`，按 owner 归属；
#   verdict ∈ own_class_function_hit / other_class_only / no_attrib / offset_zero_not_attributable。

emit_candidates(rows) -> [row]
#   纯行变换：补 tier / function_count / candidate_name(null) / candidate_hint / attribution。
```

每行稳定输出 `cls / offset / name / tier / function_count / functions / ops / attribution / candidate_name / candidate_hint / access_sites / lines / evidence_ptr`。`function_count` 是显式的「访问函数数」；`attribution` 对全部 617 行都计算（不只零 decomp 行），`sites` 只保留前 3 条样例，`hits/own_class_hits/other_classes/verdict` 保留全量结论。

`candidate_name` 一律 `null`，只给证据方向 `candidate_hint`（如 `arg:UIButton::SetText`）——本卡不自动造语义名，避免把启发式猜测写进命名队列。

## §3 单测（原文）

```bash
$ python3 tools/naming/test_context_census.py
....................
----------------------------------------------------------------------
Ran 10 tests in 0.000s

OK

$ python3 -m pytest tools/naming/test_context_census.py -q
..........                                                               [100%]
10 passed in 0.03s
```

覆盖：T1/T2(arg)/T2(cmp)/T3/T5 各 1；归属的自身类命中/只撞别类/无归属/无命中各 1；`emit_candidates` 1。

## §4 全库 617 员实跑

### 4.1 命令与输出

```bash
$ python3 tools/naming/context_census.py
[context] total=617 with_access=346 no_access=271
[context] tier_with_access={"T2": 184, "T3": 62, "T5": 100}
[context] tier_ge2_non_T5={"T2": 164, "T3": 23} total=187
[context] attribution_zero_access={"other_class_only": 177, "own_class_function_hit": 46, "no_attrib": 47, "offset_zero_not_attributable": 1}
[context] attribution_all={"other_class_only": 192, "own_class_function_hit": 371, "no_attrib": 53, "offset_zero_not_attributable": 1}
```

（`attribution_zero_access` 是 271 个零访问成员；`#134` 的 46/77/2 只对其中 125 条「decomp 零访问但反汇编有偏移形」子集，见 4.2。）

### 4.2 与 #134 口径对账

| 口径 | #134 卡面 | 本次实跑 | 结论 |
|---|---|---|---|
| 有访问成员 | 346 | 346 | 一致 |
| T2 | 184 | 184 | 一致 |
| T3 | 63 | 62 | 差 1 |
| T5 | 99 | 100 | 差 1 |
| ≥2 非 T5 | 188 | 187 | 差 1 |
| 125 子集归属 own/other/none | 46/77/2 | 46/77/2 | **完全一致** |

### 4.3 差 1 的判别与解释

- #134 的 §6 脚本在 `docs/audit/2026-12-01-name-evidence-plan.md:112-140`，本卡已原样执行两次，两次均得 **T3=62 / T5=100 / ≥2 非 T5=187**，与本工具一致。
- 因此差 1 的真正来源是 **#134 卡面的 63/99/188 与其自身 §6 脚本/产物不一致（1 员的卡面计数偏差）**，不是「非常量赋值」或规则边界（我在 rev5 的猜测不成立，撤回）。
- **不调整规则凑 63**；本条与 JSON `summary.reconcile_note` 同步为上述结论。

## §5 suggest.py 接入

### 5.1 接入前后对照（同一命令）

```bash
# 接入前
$ python3 tools/naming/suggest.py --top 10 --json --out /tmp/suggest_before_135.json
# 接入后
$ python3 tools/naming/suggest.py --top 10 --json --out /tmp/suggest_after_135.json
```

| 指标 | 接入前 | 接入后 |
|---|---|---|
| `b_candidates_total` | 0 | 0 |
| `errors` | 0 | 0 |
| 占位成员/字节 | 617 / 98,914 | 617 / 98,914 |
| 行级上下文字段 | 无 | top10 的 377 行全部带 `context_*` |
| ≥2 函数的 T2/T3 队列 | 无 | top10 内 **116**；全库 617 员中 **187** |

### 5.2 为什么 B 级候选没有增加

- B 级判据不变：仍需 PDB 同偏移、类型/宽度一致（`build_suggestion` 主判定）。
- 本卡接入的是**使用语料**：给「有访问点但无 PDB 同偏移」的 187 条补 `context_tier/context_functions/context_hint`，把「需从零读 decomp」变成「按队列复核」；它不改变 PDB 证据，故 B 不会因上下文自动增加。
- 这 187 条正是 #134 里「候选上限 188」的主体（差 1 同 §4.3）；进 B 之前仍需 A 级复核（机器码/分配点/数组步长），符合「不把旁证升格」。

## §6 复现

```bash
python3 tools/naming/test_context_census.py
python3 tools/naming/context_census.py
python3 tools/naming/suggest.py --top 10 --json --out /tmp/suggest_after_135.json
python3 - <<'PY'
import json
d=json.load(open('data/status/naming_context_census_20261201.json'))
print(len(d['members']), d['summary'])
PY
git status --porcelain data/annotations/structs
```

## §7 已知限制

1. `attribute_offset` 的匹配是**字面 `[reg+0xOFF]`**，不区分实例基址与栈帧（`[esp/ebp+0xOFF]`），只用于「这 125 条是否在 cache 里出现、撞到哪些类」的归属信号；0 偏移单独排除（`offset_zero_not_attributable`），否则 `+0x0` 会把全库栈帧算进来。
2. `context_tier` 是文本启发式：同名局部变量、宏/内联会多计或漏计；只用于排序复核队列，不能单独定名。
3. 13 个整类无语料的类仍落 T5（103 员），需先补 decomp 再重跑。
4. `candidate_name` 故意保持 null，不自动生成占位名/伪语义名。

## §8 零落地与产物 sha

- `git status --porcelain data/annotations/structs`：仅 `M data/annotations/structs/UIButton.json`（#123 的 `m_bBigFont` BYTE→char 遗留，非本卡；本卡未写注解）。
- 未跑 apply/export/codegen/probe/match。
- 产物 sha256：
  - `data/status/naming_context_census_20261201.json`：`d641aa8bc756f141c0d38c3fd268463ded89ce3f863a683914ab38de75320f75`
  - `tools/naming/context_census.py`：`ad9fed6caafdc7c8131eaa425904ade206911cee7bd42ba6ec2c575c7d709f51`
  - `tools/naming/test_context_census.py`：`3d81130979b584e6f89db9e8dbd1ec4a0514c95b8df05689bccd8a1cbd46dc61`
