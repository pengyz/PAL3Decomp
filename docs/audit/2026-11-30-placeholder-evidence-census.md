# 占位成员证据可得性普查（2026-11-30）

## 0. 摘要

对 `data/annotations/structs/*.json` 中全部 **617 个占位成员 / 59 个类**做一次只读普查：统计每个占位成员在本类反编译语料中的访问点，并按 PDB 候选可得性给出 `可定名 / 需IDA / 无访问点` 三态。

- 可定名 **0**、需 IDA **574**、无访问点 **43**；有访问点 346 个、零访问 271 个（其中 125 个反汇编存在同偏移形、103 个成员（13 个类）无语料、43 个 decomp 与反汇编均无）。
- 有访问点但无候选的原因：**无同名 226 / PDB 不覆盖 113 / 类型不符 7**；有访问点成员的 suggest 等级全部是 `缺证`，**B=0**，与 #108「全库 B=0」一致。
- 结论：当前占位成员里**没有一条能直接定名**；「根本无法定名」的是 43 个零证据成员（详见 §5），其余都需要 IDA 取证。

## 1. 口径与三态定义

- **占位成员**：名称命中 `^(m_unk_|m_nTodo_|m_todo_|m_nPlaceholder|_unk_|unk_)|_todo_`（`suggest.PLACEHOLDER_RE`），共 617 个/59 类，与 #108 完全一致（无口径差）。
- **访问点**：占位名在 `asm/pal3/decomp/<Cls>_*.json` 的 `decompiled_c` 文本中出现次数（写+读+取址）；类名归属按**最长类名前缀**匹配（类名可能含下划线，不能按首个 `_` 切）。
  - 写：`name(...)[...] =`；读：其余出现；取址：`&name` / `&this->name`。
  - 这是文本级启发式：同名局部变量会多计，宏/内联会少计；量级判断足够，单条定名仍须指令级证据。
- **三态**：
  - `可定名`：有访问点且 suggest 等级为 `B/B(待核)`（类型+宽度均一致）；
  - `需IDA`：有访问点但缺确定性证据；**或** decomp 零访问但全库反汇编存在 `+0xOFFSET` 形（需要 xref 归到本类）；**或** 本类无 decomp 语料；
  - `无访问点`：decomp 零访问、且全库反汇编无该 `+offset` 形、且本类有语料。
- `reason_category`（只对「有访问点」分类）：`type_mismatch / no_same_offset_candidate / pdb_not_covered / width_or_type_unproven / other`。

## 2. 全库汇总

| 指标 | 数值 |
|---|---|
| 占位成员 / 类 | 617 / 59 |
| 可定名 | 0 |
| 需 IDA | 574 |
| 无访问点 | 43 |
| 有访问点 | 346 |
| 零访问（decomp） | 271 |
| 零访问但反汇编有偏移形 | 125 |
| 零访问且无语料（13 类） | 103 |
| 零访问且反汇编也无偏移形 | 43 |
| 占位族 | m_unk_ 292 / m_nTodo_ 237 / _todo_ 87 / m_todo_ 1 |

有访问点成员的每员访问次数中位数与长尾见 JSON；多数成员只有读引用，写引用集中在初始化函数（与 `memset`/ctor 形态一致）。

零访问三桶可复算：

```bash
python3 -c "import json,collections;d=json.load(open('data/status/placeholder_evidence_census_20261130.json'));print(collections.Counter(x['reason_category'] for x in d['members'] if x['access_sites']==0))"
```

实测输出：`Counter({'decomp_zero_but_disasm_offset_present': 125, 'no_class_decomp_corpus': 103, 'decomp_zero_and_disasm_offset_absent': 43})`（125+103+43=271）。

## 3. 三态分布（占位最多的类）

| 类 | 占位 | 有访问 | 零访问 | 可定名 | 需IDA | 无访问点 | decomp 文件数 |
|---|---|---|---|---|---|---|---|
| UIScenePanel | 56 | 18 | 38 | 0 | 37 | 19 | 14 |
| tagCombatTaskData | 26 | 0 | 26 | 0 | 26 | 0 | 0（无语料） |
| PalScriptMgr | 18 | 1 | 17 | 0 | 17 | 1 | 53 |
| PropUI | 21 | 4 | 17 | 0 | 21 | 0 | 20 |
| ARC_RoleAtt | 16 | 0 | 16 | 0 | 16 | 0 | 0（无语料） |
| PAL3 | 27 | 11 | 16 | 0 | 23 | 4 | 61 |
| SaleUI | 54 | 51 | 3 | 0 | 51 | 3 | 28 |
| LineupUI | 33 | 31 | 2 | 0 | 31 | 2 | 39 |

「零访问」口径：decomp 无名称引用；其中「无访问点」为 decomp 与反汇编偏移形均无，其余仍归「需IDA」（含 103 个成员/13 个类无语料）。

完整逐类/逐员数据在 JSON。

## 4. 与 #108 的 B 对账

- #108：928 类、617 占位、严格 B=0、占位线索 10 条（全部类型不符）。
- 本次：346 个「有访问点」成员里 **B 仍为 0**；`suggest_levels_with_access={"缺证":346}`。
- 「有访问点但仍无候选」按原因计数：**无同名 226、PDB 不覆盖 113、类型不符 7**。
- 与 #108 的 10 条线索对应：10 条全部 `type_mismatch`（本表 7 条在 346 有访问集内，另 3 条零访问/无语料，故未计入本分类），结论一致：类型不符是 B 的主要阻断，不是工具失败。

## 5. 无访问点：可复核（贴实际输出）

判定命令（任选一，输出 0 即无该成员的名称引用/偏移形）：

```bash
grep -rl "m_unk_0x2c34c" asm/pal3/decomp/ | wc -l
grep -c "+0x2c34c" data/status/_disasm_cache.txt
```

实测（2026-11-30）：

```text
2c34c decomp=0 disasm=0
2f8b4 decomp=0 disasm=0
2659c decomp=0 disasm=0
```

三个样本分别属于 `EquipUI m_unk_0x2c34c`、`EquipUI m_unk_0x2f8b4`、`LineupUI m_unk_0x2659c`。43 条无访问点的完整清单在 JSON 的 `members[verdict=无访问点]`。

对照：`需IDA` 的「decomp 零访问但反汇编有偏移形」样本——`CCBStageRole m_nTodo_19C`：

```text
grep -rl "m_nTodo_19C" asm/pal3/decomp/CCBStageRole_*.json | wc -l   # 0
grep -c "+0x19c" data/status/_disasm_cache.txt                      # 104
```

即名字未被引用，但偏移形在反汇编里存在，需 IDA xref 归到类后才能判定是否访问。

## 6. 复现

```bash
python3 tools/naming/census_evidence.py \
  --out data/status/placeholder_evidence_census_20261130.json
```

- 重生成除 `meta.generated_at` 外逐字节相同（实测 `json.dumps(sort_keys=True)` 相等）。
- 只读：只读 `data/annotations/structs/*.json`、`asm/pal3/decomp/*.json`、`data/status/_disasm_cache.txt`；不写注解、不跑 apply/export/codegen/probe/match。
- 派生数据会随注解/语料变化；本文件是 2026-11-30 快照，引用时以 JSON 的 `generated_at` 为准。

## 7. 边界与结论

- 「可定名 0」是数据事实：占位成员两侧类型普遍不符或 PDB 不覆盖，**不能**据此直接改名。
- 「无访问点 43」= 当前语料下连名称引用和 offset 形都没有；这是「根本无法定名」的主集合，但仍是**语料级否定**，不是「二进制里绝对无访问」——若后续补 decomp 重新导，须重跑。
- 125 个「decomp 零访问、反汇编有偏移形」优先做 IDA xref：可能一批是 raw-offset 访问，归属后可从「需IDA」降级到可定名候选；另有 103 个成员所在 13 个类完全没有 decomp 语料，补语料前无法判断。
- PDB 只作参考（PAL3A），任何落到 PAL3 注解的名称仍须 PAL3 侧二进制证据。

## 8. checklist 回执

1. JSON 覆盖 617/59，meta 含正则、总数、与 #108 一致的说明；每员含 cls/offset/name/kind/access_sites/access_kinds/verdict/evidence_ptr。✅
2. 无访问点可复核命令 + 3 个成员实测输出（§5）。✅
3. 与 #108 对账：有访问点成员 B 仍 0；原因分类 226/113/7。✅
4. 新脚本 `tools/naming/census_evidence.py` 一条命令重生成，除时间戳外逐字节相同（§6）。✅
5. annotations 零改动、未跑管线（见 thread 提交时的 `git status` 输出）。✅
