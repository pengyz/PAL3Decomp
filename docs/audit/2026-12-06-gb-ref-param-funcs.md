# `_GB_REF_PARAM_FUNCS` 双副本分叉收口（#500）

## 0. 结论

真正的分叉不是「stage3/stage5 各自内联」，而是：

- **A（硬编码）**：`pipeline/gen/tables.py` 的 `_GB_REF_PARAM_FUNCS`（34 键，集合式 `{idx}`）；
- **B（registry 派生）**：`pipeline/gen/ref_params.py:19 _build_ref_tables()` 从 `data/gbengine_registry.jsonl` 按 demangle 的 AAU/ABU 引用拼写生成（127 键，`{arity: {idx: type}}`），`:112` 赋给模块级符号。

两表 **交集 28 / A−B 6 / B−A 99 / 交集值形差异 9**。运行期唯一消费者 `_fix_ref_params`（`ref_params.py:402`）迭代的是 **B**；stage3/stage5 从 `tables` 导入的 A **从未被使用**（两文件内除 import 外 0 引用）。⇒ **A 是死双副本，选择「单点真源 = B」并删除 A**。

## 1. 两处定义与消费关系

| 位置 | 键数 | 形态 | 消费点 |
|---|---|---|---|
| `pipeline/gen/tables.py:13`（HEAD） | 34 | `{name: {idx}}` / `{name: {arity:{idx}}}` | stage3_cleanup:2166、stage5_fixup:751 只 import、不读；`pipeline/gen/test_ref_param_table_b.py` 经 stage5 间接取 |
| `pipeline/gen/ref_params.py:19-112` | 127 | `{name: {arity:{idx:type}}}` / 裸名 `{idx:type}` | `ref_params.py:402 _fix_ref_params`（生产唯一消费） |

复现：

```bash
python3 - <<'EOF'
import sys; sys.path.insert(0,'.'); sys.path.insert(0,'pipeline/gen')
from pipeline.gen.tables import _GB_REF_PARAM_FUNCS as A   # 改动前
from pipeline.gen.ref_params import _GB_REF_PARAM_FUNCS as B
print(len(A),len(B),len(set(A)&set(B)),sorted(set(A)-set(B)))
EOF
```

## 2. 键集合与分叉键判据

- **A−B（6 个裸键）**：`Translate`、`Scale`、`LeftTranslate`、`RightTranslate`、`IsColSphere`、`IsColTriangle`。
- **判据**：B 的裸键三重门（`ref_params.py:96-104`）——①同名任一带**非 ref 参数**的行（anti 证据）即禁裸键；②跨元数 idx-集须一致；③逐 idx 类型跨类一致。逐条核 registry：
  - `Translate`/`Scale`/`LeftTranslate`/`RightTranslate`：每个名都有 `(gbVec3D &)` 与 `(float,float,float)` 两形，后者参数非 ref ⇒ anti 命中，裸键禁入；限定键 `gbMatrixStack::Translate` 等保留。
  - `IsColSphere`：`gbSphere(gbVec3D &,float)` 与 `gbRay(gbSphere &)` 跨类元数不同 ⇒ 裸键禁入；限定键保留。
  - `IsColTriangle`：`gbSphere` 3 参 vs `gbRay` 3/4 参，跨类元/型不一致 ⇒ 裸键禁入；限定键保留。
- **B−A（99）**：主要是「按类限定的键」替代了裸键（如 `gbMatrixStack::Rotate`、`gbActor::GetCollideOBB`）以及 registry 里的 ctor 名（`gbX::gbX`，来自 demangle 的构造/析构行）。这些是 B 的单源产出，不再回填 A。
- **交集值形差异 9**：A 的集合式写法在单载时省略 arity（`{0}`），B 保留 `arity→{idx:type}`；把 A 按 arity 归并后，6 个键的 ref 位完全一致，3 个键（`gbMatrixStack::Rotate`/`gbRay::IsColTriangle`/`gbSphere::IsColTriangle`）A 已是 arity 字典且位一致。⇒ 9 条均为**表示差异，不是引用位分叉**。

## 3. 处置与实现

选择「单点真源 = registry 派生表（B）」，删除死副本：

- `pipeline/gen/tables.py`：删 `_GB_REF_PARAM_FUNCS` 整表（HEAD 62 行），保留 `_SYNTH_PAT`/`is_synthesized_member`；模块 docstring 改述为「引用表单点真源在 ref_params」。
- `pipeline/gen/stages/stage3_cleanup.py:2166`、`pipeline/gen/stages/stage5_fixup.py:751`：删两处死 import。
- `pipeline/gen/test_ref_param_table_b.py`：取表从 `ref_params`，断言改为 B 的值形（`{1: 'struct gbVec3D'}` 等）。
- 新增 `tests/test_gb_ref_param_funcs.py` 4 条：单源（tables/stage3/stage5 均无该符号）、分叉键（6 裸键不在 B、限定键在 B 且位正确）、行为（限定 `gbMatrixStack::Translate(&v)`→`(v)`；裸 `Translate(&v)` 不动）、双载选位（`Rotate` 2 元 ref@1）。

## 4. 两态

基线（改动前，07:1x codegen 完整树）：`tree_sha = dc8a946fb1b58cef7da91c92f415960f340b0d524549f524e876da61acfe985d`（993 文件）。

改动后：另一 agent 的 `codegen all --skip-probe`（pid 2307155，07:32–07:47）在**同一工作树**完成（即已含本卡改动），生成树 `pal3/src` 逐文件 sha 汇总（排除 `_manifest.json`）：

```
files 993 tree_sha dc8a946fb1b58cef7da91c92f415960f340b0d524549f524e876da61acfe985d
```

⇒ **与基线逐字节相同**（删死代码不动输出）。同树 census `data/status/probe_census.json` `generated_at 2026-12-06T07:47:52`：`229 单元 / ok 195 / fail_own 34 / imported_only 0 / 总错 114`；`python3 -m pipeline.check_annotations` 尾行 `0 new errors + 17 frozen(advisory), 44 warnings — PASS`。门禁 `sum ≤114`、`ok ≥195`、`ok→fail=0`（ok 集未变）、`check 0 new+17` 全满足。

（本卡第一次 `codegen all` 与上述 foreign 进程撞车、树被清（`FileNotFoundError UISceneMap.cpp`），该次读数作废；上面的两态取自 foreign 完整树，逐文件 sha 与基线相同，无需重跑。）

## 5. 现场漂移（记录，不在本卡修）

`data/status/gen_ref_funcs_golden_20261125.json` 记录的是 2026-11-25 的派生快照 **FUNCS 157 键 / TYPES 197**；当前同一 builder 从 registry 产出 **127 / 159**——registry 在 11-25 之后被后续卡修改过，而 golden 无代码强制（`grep gen_ref_funcs_golden --include=*.py` 仅命中注释）。本卡不重建 golden；若要锁版本，应另开卡把 golden 变成单测断言。

## 6. 边界

- 本卡只改 `pipeline/gen/{tables,stages/stage3_cleanup,stages/stage5_fixup}.py`、`pipeline/gen/test_ref_param_table_b.py`、新增 `tests/test_gb_ref_param_funcs.py`；未动 `data/annotations/**`、未重建 golden、未改 B 的派生规则。
- `git diff --stat` 里 `stage5_fixup.py +114` 是 **#494 未提交改动**（`_fix_c494_addr_of_ptr_cast` 等，已验收未 commit）；本卡在该文件只有 **1 行删除**（死 import）。`&& tests/{test_free_functions_family,test_grpinput_argforms,test_pal3_unit}.py` 亦非本卡。
- 本卡文件 sha256：`pipeline/gen/tables.py`、`stage3_cleanup.py`、`test_ref_param_table_b.py`、`tests/test_gb_ref_param_funcs.py` 见提交证据；doc 本文件 sha `f40f2b45a6ff2cf9…`。
- 两态树逐字节相同，故不存在「逐文件归因」问题；census 由 foreign 同树进程产出，时间戳 07:47:52 已注明。
