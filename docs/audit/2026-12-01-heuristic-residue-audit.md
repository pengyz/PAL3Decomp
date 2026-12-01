# 退役启发式残留审计（#240，只读）

> 判据：**按总数/魔数**写的断言 ⇒ 集合一变就要手改数（会漂）；**按集合/键**比对 ⇒ 不漂。以下每条均附 `file:line` + 原文 + `grep` 命令输出。
> 现场：`HEAD=7987cce4` 之后工作树（本卡全程只读，未跑 cli/codegen/apply/export）。

## 总表

| # | 字段/状态 | 现役消费点 | 今日是否命中 | 判断 | 建议 |
|---|---|---|---|---|---|
| 1 | `between_std_methods` | ①`pipeline/gen/stages/stage1_structural.py:214`（滤 `// between_std_methods` 注释行）②`pipeline/ida/export_full.py:454`（reason 枚举，派生 skip 地址）③`tools/sot/generate.py:53,221,249,279`（reason→`WITHIN_STD_METHODS`/exclude） | **是**（字段在 `entity_decisions.json` 里 **0 条**，只以 `reason` 值存在） | 集合/键比对，不漂 | 保留：它是 reason 枚举值，不是魔数；但注释过滤 `:214` 属字符串启发式（见 §2.1） |
| 2 | `needs_probe` | `tools/sot/generate.py:297`（把 `skip_reason=awaiting_signature` 判成 `NEEDS_PROBE` 并打 `needs_probe` 标签） | **今日 0 命中**（字段 0 条；832 行有 `skip_reason=awaiting_signature`，但 `decision` 全为 exclude，不满足 `:294` 的 decompile 条件） | 数据驱动条件，不漂 | 保留；建议改名 `awaiting_signature` 以免与旧字段同名混淆 |
| 3 | `skip_reason` | ①`tools/sot/generate.py:295`（读 `e.get('skip_reason')=='awaiting_signature'`）②`pipeline/ida/export_full.py:1348/1379/1381`（写 **globals** 的 skip_reason，与 plan 行无关）③`tools/thunk_scan.py:151`（读 libc 名表，另一数据源） | **是**（`entity_decisions.json` 943 条带该字段） | 枚举字符串比对，不漂 | 保留；但三处同名不同源，建议在 export 侧改名 `global_skip_reason` |
| 4 | `skip_payload` | ①`pipeline/gen/annotation_view.py:197`（构造 skip 视图，**唯一读点**）②`pipeline/ida/apply_annotations.py:2635`（给未反编译行写 IDB 名）③`pipeline/ida/export_full.py:1391`（导出 skip 名） | **是**（946 条） | 按 VA 键遍历，不漂 | 保留（已是单一真值） |
| 5 | `PAL3_EXCL_LEGACY` | `pipeline/gen/data.py:68`（读环境变量）→ `:191-192` `if name in self.by_class and not self.legacy:`（置 1 时**关闭类级规则**） | 默认不命中（env 未设）；设 `=1` 时改变判定 | 开关，不漂 | **保留但标注**：生产路径必须不设；删掉会失去「类级规则整体旁路」的应急口 |
| 6 | `migrated_declaration_only` / `declaration_only_addrs()` | `pipeline/gen/data.py:232`；调用方 `emit_cpp.py:908,1114`、`emit_headers.py:4114`、`collect.py:363`、`dtor_intent.py:48`、`tools/sot/generate.py:67`；检查侧 `check_annotations.py:60-74` | **是** | 集合/键（VA 集）比对，不漂 | 保留；**未发现第三处直读旧注解字段**（§3 证据） |
| 7 | 计数断言 1908 | `pipeline/gen/annotation_view.py:203` `assert len(d)==1908` | 是（现盘 1908） | **会漂**（#235 解排 1 条即 1909→1908，注释 §:202 已留证） | 改集合断言：与 plan 行数/派生源比对 |
| 8 | 计数断言 105 | `pipeline/gen/annotation_view.py:230` `assert len(_added)==105`（2014−1909） | 是 | **会漂**（skip 集或 exclude 集任一变动即变） | 改成 `len(_added) == len(ex - 既有键)` 自洽式 |
| 9 | 计数断言 117 | `tools/sot_exclusions/build_non_game_exclusions.py:281` `assert len(third)==117` | 是 | **会漂**（L3 集合增删即变；已出现过 117 vs 110/5/2 分桶） | 改为与 `L3 分桶之和` 自校验 |
| 10 | 计数断言 100572 | `tools/fix_ccbui_identity_contamination_20261121.py:43` `assert old_size==100572` | 一次性迁移脚本，**无任何调用**（见 §7 证据） | 会漂但已退役 | 保留原样（历史补丁），不纳入管线 |
| 11 | `n12_grandfathered.json` | 读：`check_annotations.py:1406`（CANON 环路，跳过 N12 键）、`:2237`（N12 自基线）；写：`:2242` **仅在文件不存在时自举**；`:1869` 是 `canonical_contract_baseline.json` 自举（非 N12） | 是（58 条冻结） | 基线**只加不减**：删违规不必改基线，但也永不自动收缩 ⇒ 不会导致误红，只会掩盖已修项 | 保留；建议加 `--prune-n12` 显式收缩，避免基线永久膨胀 |
| 12 | `skip_functions()`（旧名 API） | `pipeline/gen/annotation_view.py`（派生视图）→ `check_annotations.py:890`、`emit_cpp.py:1106,1290` | 是（派生自 plan `skip_payload`） | 按 VA 键，不漂 | 保留；旧 `skip_functions.json` 已退役，API 名historical only |
| 13 | `_JUNK_FF` | **全库 0 命中**（工作树与 `HEAD` 均无） | 否 | 已死代码（**无 commit，从未入库**；以 HEAD 全库 0 命中为第二证据） | 删除该名的一切文档引用；无代码可删 |
| 14a | `domain_exclude` | `emit_headers.py:422`（`types` 段：system_names/system_prefixes）、`:1073` | 是 | 集合/键，不漂 | 保留（已统一到 `data/annotations/domain_exclude.json`） |
| 14b | `imported_dll` | 主路径 `emit_headers.py:75,84`（`_imported_slot_addrs` 经 `store.plan` 汇总）；**遗留直读** `emit_headers.py:4119-4120`（声明分支，注释自标「#210 裁定接受」） | 是 | 主路径集合/键不漂；`4120` 直读单类文件属已知遗留 | 保留；建议把 `4120` 收口到 plan（另卡） |

## 逐条证据

### 1. `between_std_methods`
```
$ grep -rn "between_std_methods" pipeline tools --include=*.py | head -3
pipeline/gen/stages/stage1_structural.py:214: lines = [l for l in lines if not l.strip().startswith('// between_std_methods')]
pipeline/ida/export_full.py:454: ... in ('compiler_generated_init','compiler_thunk','between_std_methods',...) and not _r.get('skip_payload')
tools/sot/generate.py:53: "between_std_methods": ("exclude", "WITHIN_STD_METHODS"),
```
```
$ python3 -c "import json;rows=json.load(open('data/annotations/decompile_plan/entity_decisions.json'));print(sum(1 for r in rows if 'between_std_methods' in r))"
0
```
结论：字段本身已不在数据里；消费的是 `reason` 枚举值（键比对），**不会漂**。`stage1_structural.py:214` 是**字符串前缀过滤**，若哪天注释文案改了就不再生效——属「文案启发式」，建议改成结构化标记（见「需 Human 拍板」①）。

### 2. `needs_probe`
```
$ grep -rn "needs_probe" tools/sot/generate.py
297: hits = hits + [(1, "needs_probe")]
```
触发条件在 `:294-296`：`decision=="decompile" and va not in method_by_va and any(e.get("skip_reason")=="awaiting_signature")`。
```
$ python3 -c "import json;rows=json.load(open('data/annotations/decompile_plan/entity_decisions.json'));print('decompile+awaiting',sum(1 for r in rows if r.get('decision')=='decompile' and r.get('skip_reason')=='awaiting_signature'));print('awaiting',sum(1 for r in rows if r.get('skip_reason')=='awaiting_signature'))"
decompile+awaiting 0
awaiting 832
```
即 832 行 `awaiting_signature` 全部已被判 `exclude`，**该分支今日 0 命中**；它是数据驱动（键+值比对），不漂。

### 3. `skip_reason`
- plan 行：943 条带该字段（`python3 -c "...sum(1 for r in rows if 'skip_reason' in r)"` → 943）；唯一消费点 `tools/sot/generate.py:295-297`。
- `export_full.py:1348/1379/1381` 的三处是同名字段但写在 **globals 的 skip 行**，与 plan 无关（同名不同源，易误读）。
- `tools/thunk_scan.py:151` 读的是 thunk 扫描结果的 skip_reason（另一数据源）。

### 4. `skip_payload`
```
$ grep -rn "skip_payload" pipeline --include=*.py | head -4
pipeline/gen/annotation_view.py:197: _pay = _r.get('skip_payload') if isinstance(_r, dict) else None
pipeline/ida/apply_annotations.py:2635: _pl = _r.get("skip_payload") or {}
pipeline/ida/export_full.py:1391: _pl = _r.get('skip_payload') or {}
```
946 条；按 VA 键建字典 ⇒ 不漂。`annotation_view.py` 是 codegen 侧唯一读点（符合单一读点纪律）。

### 5. `PAL3_EXCL_LEGACY`
```
$ grep -rn "PAL3_EXCL_LEGACY\|self.legacy" pipeline/gen/data.py
68: self.legacy = _os.environ.get('PAL3_EXCL_LEGACY') == '1'
191: if name in self.by_class and not self.legacy:
```
默认（未设）走类级规则；设 `1` 则跳过类级规则。删除后果：失去整体旁路开关，但生产路径默认值不变 ⇒ 行为等价。**保留**（迁移/对照期仍可能需要），但应在文档标注「生产禁设」。

### 6. `declaration_only` 两套入口是否存在第三处直读
```
$ grep -rnE "\bdeclaration_only\b" --include=*.py pipeline tools | grep -v "migrated_declaration_only" | grep -v venv | grep -vE "check_annotations|emit_cpp.py:9(06|12|16)" | head
（无输出：除 check_annotations 的迁移说明与 emit_cpp 的注释外，无第二处读注解字段）
```
现役读取全走 `store.plan.declaration_only_addrs()`（`emit_cpp.py:908,1114`、`emit_headers.py:4114`、`collect.py:363`、`dtor_intent.py:48`、`tools/sot/generate.py:67`）。结论：**无第三处直读旧字段**。

### 7. 计数断言全表
```
$ grep -rnE "assert .*== *[0-9]{2,}" --include=*.py pipeline tools | grep -v "tools/ghidra/venv"
pipeline/gen/annotation_view.py:203: assert len(d) == 1908, ...
pipeline/gen/annotation_view.py:230: assert len(_added) == 105, ...
tools/sot_exclusions/build_non_game_exclusions.py:281: assert len(third) == 117, ...
tools/fix_ccbui_identity_contamination_20261121.py:43: assert old_size == 100572, ...
```
- `:203` 的漂移实证在 `:202` 注释：「0x004c5850 已由 skip 名册解排为 decompile（#238 定名 Reset），payload 随行删除 ⇒ 期望 1908」——即一次解排就要手改魔数。
- `:230` 的 105 是 `2014−1909` 的差；skip/exclude 任一变动即漂。
- `build_non_game_exclusions.py:281` 的 117 是 L3 类数；前面已出现 117 vs（110+5+2）分桶口径差（#184 战役）。
- `fix_ccbui_identity_contamination_20261121.py` 无调用证据：
```
$ grep -rn "fix_ccbui_identity_contamination" --include=*.py pipeline tools | grep -v venv
（仅脚本自身 :26 的用法说明，无调用）
```
  脚本头 `:2` 自述「[CCBUI 身份污染清偿 2026-11-21] …一次性迁移」，与 0 调用一致。
- 而且它**已不可运行**（只读验证，未产生写操作）：
```
$ python3 tools/fix_ccbui_identity_contamination_20261121.py --help
Traceback ... line 43, in <module>
    assert old_size == 100572, ('binary_size 非预期态: %r' % old_size)
AssertionError: binary_size 非预期态: 2632
```
  说明硬编码 100572 与现盘（2632）早已不符，脚本是**历史补丁**，不属现役管线。

### 8. `n12_grandfathered.json` 放行路径
```
$ grep -rn "n12_grandfathered\|grandfathered" pipeline/check_annotations.py
1406: base = set(json.load(open(base_path...)).get('grandfathered', []))   # canonical 基线
2237: _n12_old = set(json.load(open(_n12_base...)).get('grandfathered', []))
2242: json.dump({'grandfathered': sorted(_n12_viol.keys()), ...})          # 仅 when not exists
```
判定：N12 的放行 = `if k12 not in _n12_old: errors.append(...)`（`:2238-2240`）；基线**只在缺失时自举**，之后只能人工编辑 ⇒ 实际是「只加不减」的冻结名单。删掉一条违规不需要改基线（多余键无害），但**已修项永远不会被自动移除**，掩盖已清零项。

### 9. 另两项（#237 也引用，这里只做消费点）
- `_JUNK_FF`：**全库 0 命中**（工作树 + `HEAD`）——`grep -rn "_JUNK_FF" --include=*.py . | grep -v venv | wc -l` → 0；`git grep -n "_JUNK_FF" HEAD -- '*.py'` → 无输出。属已死代码，无可删代码，只剩本审计里的文档引用。最后引用 commit：`git log -S "_JUNK_FF" --all --oneline` **无输出**（该名从未进入 git 历史，只在本轮审计前的未提交工作树里出现过）。
- `domain_exclude`：`emit_headers.py:422`（`types` 段）与 `:1073`；统一在 `data/annotations/domain_exclude.json`，按集合消费。
- `imported_dll`：主路径 `emit_headers.py:75,84` 由 `store.plan` 汇总；**遗留直读**在 `emit_headers.py:4119-4120`：
```
4119: # 遗留（#210 裁定接受）：声明分支直读 imported_dll，非排除判定；排除判定已走 store.plan
4120: _is_dll = _j_g1b.loads(open(_g1b_path, encoding='utf-8').read()).get('imported_dll')
```
  即 item14 要拆两行：`domain_exclude` 已统一；`imported_dll` 仍有一处已裁定接受的直读（收口建议另卡）。

## 需 Human 拍板

1. **`stage1_structural.py:214` 的注释前缀过滤**：保留字符串匹配，还是改成「reason 结构化标记」？（前者是文案启发式，改文案即失效）
2. **计数断言 1908/105/117 的改造顺序**：是本期改成自洽式，还是等下一次必然变动时顺手改？（每次解排/批删都要手改数，属已知摩擦点）
3. **N12 基线是否加 `--prune-n12`**：不加则基线永久冻结、已修项继续占位；加则要防误删未修项。
4. **`PAL3_EXCL_LEGACY` 是否退役**：保留（应急旁路）还是删除（减少隐式行为）？
