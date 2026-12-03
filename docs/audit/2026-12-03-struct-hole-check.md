# check_annotations「结构空洞」检查段（[Holes]）

日期：2026-12-03　任务：#351　口径来源：Human 拍板 B + lead thread seq2 re-scope

## 1. 目的

在 `check_annotations.py` 输出中增加 advisory 的 `[Holes]` 段：给出注解层「结构空洞」的
全库汇总、Top20 与基线对比，让未覆盖字节/内部未覆盖不随批次悄悄恶化；默认不改变退出码，
`--strict-holes` 才升级为硬错。

## 2. 口径（只吃注解）

- 输入只有 `data/annotations/structs/*.json` 的 `known_members` + `binary_size`；
  `binary_size` 缺失时兜底 `asm/pal3/ida_structs.json` 的 `size`，输出标 `size_source=ida_structs`。
- **不读 `asm/pal3/decomp`**：check 在 codegen 之前运行，读语料等于拿上一轮 export 的产物
  给新注解打分（Human 2026-12-03 拍板 B）。
- 三个计数，不做语义分类：
  - `uncovered_bytes`：`binary_size` 内未被成员覆盖的总字节；
  - `tail_padding`：末成员之后、按类自然对齐（4/8）可解释的尾部填充；
  - `uncovered_interior`（原 interior_holes 改名，不暗示真洞）：成员之间的未覆盖区间（条数 + 字节）。
  「真洞 / 填充」的语义分类留给人工普查卡，不进 check。
- 复用 `tools/census_struct_holes.py` 的 `_member_list/member_end/type_size/type_align`
  （只 import 纯函数；不调用其 `census_class`/`main`，那里会读 decomp 做语义分类）。

## 3. 实现

- 新增 `pipeline/gen/struct_holes.py`：`scan(structs_dir, ida_path, only)` 纯函数；
  逐类合并成员覆盖区间，输出三计数与内部未覆盖区间；`top_n()` 供 Top20。
- `pipeline/check_annotations.py`：新增 `_holes_segment()`（`[Holes]` 段）+ `--strict-holes`、
  `--holes-baseline=PATH`、`--holes-json-out=PATH`、`--no-holes` 四个开关；段内只 `WARN`，
  strict 时把「新增/恶化」写成 errors（计 1 条）。
- 基线 `data/status/struct_holes_baseline.json`：`classes` 为 `类名→{uncovered_bytes,interior_holes,size,size_source}`，
  只存看得见的开销；对比输出「新增类 / 已修复 / 恶化」。

## 3.1 Top20 的读法（只写 doc，不进代码）

`uncovered/size > 0.9` 且成员 ≤3 的类是 **blob/arena 容器，不是漏标**：
`tagCpkAudioOvl`（size 917,504，仅 `0x0 _pad_tableprefix char[656]`、`0x290 m_pAudioMgr` 两个成员，
916KB 是 CPK 音频覆盖区本体）、`ParticleEffect`（3 个成员全在 `0x58954` 之后，size 362,860，粒子竞技场）。
`CCBStage`（size 672,040 / uncovered 671,952）才是真待查。**不新增字段、不做分类计算**。

## 4. 加之前 / 加之后（输出原文）

加之前（`--no-holes`）尾行：

```
0 new errors + 19 frozen(advisory), 110 warnings — PASS
```

加之后（默认）新增段（节选，Top20 前 8 行 + 基线行）：

```
[Holes] 结构洞（advisory；输入=注解 known_members+binary_size，不读 decomp）
  类数=872 未覆盖=2179786B 尾填充=247B 内部未覆盖=1336段/529459B size_unknown=0 size_source_ida=0
  Top20（按未覆盖字节）:
    tagCpkAudioOvl               size=917504    uncovered=916844   uncovered_interior=0/0B
    CCBStage                     size=672040    uncovered=671952   uncovered_interior=2/80B
    ParticleEffect               size=362860    uncovered=362836   uncovered_interior=1/362836B
    MagicUI                      size=267300    uncovered=44732    uncovered_interior=21/44732B
    PropUI                       size=29056     uncovered=18732    uncovered_interior=48/18636B
    CG_UI                        size=39240     uncovered=18377    uncovered_interior=32/1106B
    DealData                     size=833340    uncovered=17266    uncovered_interior=2/6B
    MainEquipUI                  size=209008    uncovered=10221    uncovered_interior=41/5281B
  基线对比（data/status/struct_holes_baseline.json）: 新增类=0 已修复=0 恶化=0 基线类数=872
0 new errors + 19 frozen(advisory), 110 warnings — PASS
```

两次退出码均 0（advisory 不改变退出码）。

## 5. 基线差异与 strict 证据

用 `/tmp/holes_base_worse.json`（把 CCBStage 旧值改小 64B、MagicUI 旧值改大 500B）验证：

```
基线对比（/tmp/holes_base_worse.json）: 新增类=0 已修复=1 恶化=1 基线类数=872
  WARN: N23[STRUCT-HOLE] CCBStage uncovered 671888→671952 interior 2→2
```

- 默认模式：上述仍 PASS（WARN 不阻断）；
- `--strict-holes`：`1 new errors + 19 frozen — FAIL`（RC=1），证明开关可升级为硬错。

## 6. 单测（5 passed）

`pipeline/gen/test_struct_hole_check.py`：

1. 全填充类：`int@0/int@4,size8` ⇒ uncovered=0/uncovered_interior=0/tail=0；
2. 中间洞类：`int@0/int@8,size16` ⇒ uncovered_interior=1/4B、uncovered=8；
3. 尾填充：`char[2]@0/char@2,size9` ⇒ uncovered=6、tail_padding=1；
4. `binary_size` 缺失：读 ida `size=8` ⇒ `size_source=ida_structs`、uncovered=4；
5. **反例**：临时目录伪造 `decomp/E_Useint_00400000.json` 访问站点，扫描 summary/classes
   必须逐字节相同；并断言模块不暴露 `_decomp_files` 入口（证明不依赖语料）。

## 7. 边界与已知偏差

- 类型不可估时（`type` 为空/未知结构体），`member_end` 返回 None ⇒ 该成员不计覆盖，
  `uncovered_bytes` 会**偏大**（Top20 里 `ParticleEffect` 362,836B 属此类）。这是 advisory
  的保守上界，不是真洞定论；语义分类请走人工普查卡。
- `tail_padding` 只按类自然对解读末成员之后的填充，不区分 `_gap_*` 显式声明（显式 gap
  会作为成员被覆盖，不计尾填充）。
- 默认基线首次生成=当前扫描（新增/修复/恶化为 0）；此后只有恶化会打 WARN。

## 8. 复现

```
python3 pipeline/check_annotations.py --no-holes            # 加之前
python3 pipeline/check_annotations.py --holes-json-out=/tmp/holes.json   # 加之后
python3 pipeline/check_annotations.py --holes-baseline=/tmp/holes_base_worse.json --strict-holes  # strict FAIL
python3 -m pytest pipeline/gen/test_struct_hole_check.py -q  # 5 passed
```
