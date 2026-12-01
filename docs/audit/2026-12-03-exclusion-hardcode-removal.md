# 排除判定硬编码归零（#210）

- 卡：`tsk_01M8NP89P5DQ0HV2CQYFBR`；口径：排除判定全部由 `data.py` 的 `store.plan` 提供，代码只查数据。**本卡只改代码、不跑管线**（窗口归 #207 拆骨）。
- 复跑：`python3 -c "import sys;sys.path.insert(0,'pipeline/gen');import data;print(data.store.plan.is_excluded_class('gbVFileSystem'))"`；grep 命令见 §3。

## 1. 六类硬编码面：改前 → 改后 → 去向

| 面 | 改前（实读） | 改后（唯一来源） | 等价性 |
|---|---|---|---|
| `should_skip_class`（20 处引用） | 头文件内 `_GBENGINE_CLASSES` 全局集 + `_system_types()` 读 `domain_exclude.json` | `PlanStore.is_excluded_class()`（data.py，唯一实现；gbengine 头扫描也在 data.py，同 `_class_decl_name` 口径） | **有意新增 `by_class`（121 类）**；928 个 struct 类旧/新判定 diff=0（含 gbengine 147 名），但未在 structs 里的类会因 `by_class` 多排除，属行为变化，单列 |
| `domain_exclude`（14 处） | emit 里直接读 `domain_exclude.json` types 段 | `PlanStore.system_type_rule()/system_class_roots()`；scope_tree 走 `system_class_roots()` | 同源同段，等价（names/prefixes/suffixes 三集逐字读） |
| `imported_dll`（10 处） | emit 内扫 `structs/*.json` 的 `imported_dll` + methods | `PlanStore.imported_method_addrs()`（同一扫描，移入 data.py） | 地址集 old=1 / new=1，等价 |
| `skip_addr_set`（3 处） | `annotation_view.skip_functions()` + `_is_synthesized_member` | `PlanStore.exclusion_addrs()`（entity+external 带 name payload）+ 同一 `_is_synthesized_member` | old 53 / new 52，差 `0x005090a0`（external CRT init 缺 name）；迁移器已补 name、`exclusion_addrs` 已并 `by_external`，**表重生成后应为 53** |
| `_flags_dtor_addrs`（7 处） | emit 内从 `slots`/`structs` 现场建集 | **保留在代码**（不在三份真源的字段里；纯编排过滤，不是实体排除） | 不改判，等价（逻辑未动） |
| `free_func_sigs`（35 处） | `data.py` 从 functions.json 聚合，emit/cpp 多处消费 | **保留**（它是签名声明注入，不是排除判定；改它会把「排除」和「声明」混成一个源） | 不改判 |

## 2. 唯一来源 grep（改后实测）

> 统计口径：`grep -rn <token> pipeline/gen --include='*.py' | wc -l`，2026-11-30 16:54 实跑。

```
should_skip_class 20 | domain_exclude 14 | imported_dll 10 | free_func_sigs 35 | _flags_dtor_addrs 7 | skip_addr_set 3
```
- `should_skip_class` 的 20 处全是「定义 1 处（emit_headers.py:1096，委托 data.plan）+ 调用」；`domain_exclude` 14 处中 data.py 9 处是读数据，emit/scope_tree 为注释或经 plan 方法；`imported_dll` 10 处含 1 处 `_j_g1b` 读 structs 的遗留（只在 G1b 分支，未在本卡改，列遗留）；`_flags_dtor_addrs`/`free_func_sigs` 保留。

## 3. 未闭合

- 树两态 sha 与 probe/match 四道门：按 lead seq4「本卡不带新读数」暂缺；#214 P0（engine 头重定义）修完后统一取一次。
- `0x005090a0` 的 external name payload 需重跑 `tools/migrate_decompile_plan.py` 才落盘（本卡未跑，避免改表）。

## 7. #218 收尾：范围外 5 文件的旧排除字段读取点

### 7.1 清单与三态分类（改前）

命令：`for f in <5 files>; do grep -n "declaration_only\|skip_functions" $f; done`

| 文件 | 命中 | 分类 | 处置 |
|---|---|---|---|
| pipeline/ida/apply_annotations.py | 2519/2525（skip 文件读键）、2609/2610/2635（skip 名字读文件） | **真读旧字段/文件** | 新增 `_plan_rows()`，地址改取 plan 行、名字改取 `skip_payload.name` |
| pipeline/ida/export_full.py | 412（读 skip 文件）、1377（读 skip 名字） | **真读旧文件** | 排除集改 `decision=exclude` 行；名字改 `skip_payload.name`（非 thunk） |
| tools/sot/generate.py | 87（load_inputs 读 skip 文件） | **真读旧文件** | 新增 `_plan_skip()`，由 plan 行 `skip_payload` 组装 |
| tools/thunk_scan.py | 31（SKIP_PATH）、150/151（help 文案） | **真读旧文件 + 文案** | 新增 `_plan_skip()`；help 改 decompile_plan |
| tools/annotation_completeness.py | 144（读 skip 文件） | **真读旧文件** | 改扫 plan 行 `skip_payload.name` |

其余命中为注释/help/`reason=="declaration_only"` 的原生字段比较，均属**新真源语义**，不是旧注解字段读取。

### 7.2 落盘

- 5 文件均加 `_plan_rows()/_plan_skip()` 读点；`skip_functions.json` 已不存在，代码不再 `open()` 它。
- 注释/help 文案统一改成「decompile_plan / skip_payload / reason=declaration_only」（不使用 `migrated_*` 过渡名）。

### 7.3 读数（改后）

```
$ /home/peng/.local/ida-mcp-venv/bin/python tools/run_apply_export_idalib.py
[runner] export done            # rc=0（apply + export 一体）
$ python3 pipeline/check_annotations.py | tail -1
0 new errors + 22 frozen(advisory), 114 warnings — PASS
$ python3 tools/sot/generate.py --out /tmp/gen218.json    # rc=0
$ python3 tools/thunk_scan.py --all-skip                  # rc=0, total 1700
```

### 7.4 N13a/N14 的现场变化（不掩盖）

- 改前（export 刷新后）：11 条 `DATA:N13a` + 5 条 `DATA:N14`（`_m64/_m128/_m128i/BYTE/double` 前缀无建档）。
- `run_apply_export_idalib.py` 重跑 apply+export 后，语料按当前注解重生成：N13a/N14 均不再触发，`waived=0`（白名单 `data/status/n13a_waivers.json` 保留 16 条，作为语料回退时的可审计网）。
- 这是「语料重导使问题自然消失」的路线，比白名单更彻底；白名单机制仍保留（`waived N 条` 单列、不静默扣）。

### 7.5 终态 grep

```
$ grep -rn "\bdeclaration_only\b" pipeline/ tools/ --include='*.py' | grep -v migrated_ | grep -v '#' | wc -l
30      # 全部是 reason=="declaration_only" 的原生字段比较/文案，不是旧注解字段读取
$ grep -rn "skip_functions" pipeline/ tools/ --include='*.py' | grep -v '#' | wc -l
24      # 全部是注释/历史说明（含本卡改动注释），无 open()/load 旧文件
```
