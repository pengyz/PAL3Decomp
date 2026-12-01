# 占位成员命名证据语料补全方案：574 需 IDA / 43 无访问点怎么补 + 工具链缺口

- 日期：2026-12-01
- 任务：`tsk_01M8M24Q4N9BDT6P5C6M7D`（#134，claim rev2）
- 写域：本文件 + `data/status/name_evidence_plan_20261201.json`
- 边界：零落地；只给手段、产出物、缺口与定量口径；不改工具/注解，不跑 apply/export/codegen/probe/match

## §0 结论

617 个占位成员里，574 个「需 IDA」不是一个桶，必须拆成 **346 有访问点 / 125 只有反汇编偏移形 / 103 无语料**；43 个「无访问点」是另一集合。四类各有可执行补法，**补完后按统一规则可产出候选名的上限是 337/617（54.6%）**，其中 188 来自现有 decomp 的上下文聚合、46 来自反汇编归属、103 靠补 13 个类的语料、43 只能做结构结论。

真正的工具链缺口是：`tools/naming/suggest.py` 只看 PDB 同名/类型，**没有任何「按偏移聚合 decomp 使用上下文」的步骤**；`tools/naming/census_evidence.py` 只数名称引用，**不把 `_disasm_cache` 的 raw offset 归到类**。补上这两步（不需要改管线）就能把 346+125 两类的大头转成「有候选名」，再交 A 级复核。

## §1 现状（引 #108/#111 与普查件）

来源：`docs/audit/2026-11-30-placeholder-evidence-census.md:5-7,29-30`，数据 `data/status/placeholder_evidence_census_20261130.json`。

| 指标 | 数值 |
|---|---|
| 占位成员 / 类 | **617 / 59**（与 #108 一致） |
| 可定名 | **0** |
| 需 IDA | **574** |
| 无访问点 | **43** |
| 有访问点 | 346 |
| decomp 零访问 | 271 |
| 零访问但反汇编有 `+offset` 形 | 125 |
| 零访问且无语料（13 类） | 103 |
| 零访问且反汇编也无 | 43 |
| 有访问点成员里 suggest B 级 | **0**（与 #108「全库 B=0」一致） |

有访问点但仍无候选的原因：`no_same_offset_candidate 226 / pdb_not_covered 113 / type_mismatch 7`。

## §2 三类证据缺口分类

| 类 | 数量 | 现状 | 能否靠现有语料直接定名 |
|---|---|---|---|
| A. 无访问点 | 43 | decomp 名称引用 0 且全库 `_disasm_cache` 的 `+0xOFF` 0 | 否（不能凭"没有访问"起语义名） |
| B. 有访问点、无症状 | 99（346 中的 T5：只有裸读/取址） | 名称出现但无写常量/字符串/调用实参/比较/算术 | 基本否；最多给"只读缓存"类结构结论 |
| C. 有症状、无同偏移形 | 247（346 中的 T1–T3；其中 226+7 无同偏移候选/类型不符） | 有调用实参/比较/常量/算术锚点，但 PDB 无同名同偏移可对 | **能生成候选名**（188 条满足 ≥2 函数） |
| D. 有反汇编偏移形、无语料 | 125 | decomp 0，反汇编存在 `[reg+0xOFF]` | 需先归到类：46 条自身类命中、77 条只撞别类、2 条无 |
| E. 整类无语料 | 103（13 类） | `asm/pal3/decomp/<Cls>_*.json` = 0 | 否，先补语料 |

## §3 每类的可执行补全手段与产出物

### 3.1 B/C：346 个有访问点成员（主战场）

**手段（现有语料即可跑，只读）**：对每个 `(类, 成员名)`：
1. 在 `asm/pal3/decomp/<Cls>_*.json` 收集含该名字的函数集合与行；
2. 按行分类：`字符串赋值 / 常量赋值 / 调用实参 / 比较 / 算术 / memset / 裸读`；
3. 用"≥2 个不同函数 + 有 T1/T2/T3 锚点"生成候选（如 `arg` 的被调函数名 → 语义方向）。

**跑动范围**：全库 59 类 / 346 员；只读 `asm/pal3/decomp/*.json`。

**实测命中（本卡已算，命令见 §6）**：
- T2（调用实参/比较）**184**、T3（常量/算术）**63**、T5（裸读）**99**；
- 满足「T1/T2/T3 且 ≥2 个不同函数」**188/346 = 54.3%** → 这是可生成候选名的分母内上限。

**产出物**：每员一张 `(cls,off,name,tier,functions[],ops[],candidate_name,evidence_level)` 行，交人工/IDA 复核。

### 3.2 D：125 个「反汇编有偏移形」

**手段**：`data/status/_disasm_cache.txt` 里 grep `+0xOFF]`，把命中行 VA 用 `asm/pal3/function_identity.json` 归到函数类；要求**同一成员 ≥2 个函数命中自身类**，或 ctor+method 双现，才升 B。

**实测（本卡已算）**：125 员中 `own_class_function_hit 46 / other_class_only 77 / no_attrib 2`。
- 46 条可在现有 identity 地图内直接归属 → 进 3.1 的复核队列；
- 77 条是跨类同偏移碰撞（如 `EquipUI 0x64` 同时出现在 Actor/ARC_PlayerAtt），必须先用基址/成员类型证明是哪一个实例，不能按同偏移直接认领；
- 2 条在 cache 里无命中，回到 3.4。

**产出物**：每员 `(cls,off,hits[],function_owners[],verdict)`；verdict ∈ `attributable / collision / none`。

### 3.3 E：103 个成员 / 13 个类（整类无语料）

13 类清单：`tagCombatTaskData 26 / ARC_RoleAtt 16 / ScriptSystemData 15 / tagRoleActionState 14 / tagCombatTimerState 7 / tagRoleSystemData 7 / PalScriptSlotStateOverlay 4 / tagFormationSceneState 4 / CLoad3DS 3 / PlayerAtts 3 / tagStageRoleData 2 / SceneMgrCamBlock 1 / TaskMgr_SceneObjParam_SceneObj 1`。

**手段**：为这 13 类导出 Hex-Rays decomp 语料（按类/按单元），导出后自动进入 3.1；**导出前不做命名判定**——现在的「需IDA」是语料级结论，不是二进制结论。

**产出物**：13 类 decomp 文件 + 重跑普查后的新分桶。

### 3.4 A：43 个「无访问点」

**手段**：
1. 全库 raw 偏移扫描（不限类）确认 `+0xOFF` 真的 0 命中；
2. 若 ctor 对该区间做 `memset`/整段零填充且无读写 → 只做**结构结论**（未使用/对齐/保留），不造语义名；
3. 补 decomp 后重跑普查；有新增命中就回 3.1。

**产出物**：43 条 `(cls,off,disasm_hits,memset_cover,conclusion)`，conclusion ∈ `recheck_after_corpus / structural_padding / unresolved`。

## §4 优先级与定量估计

| 优先级 | 集合 | 可产出候选名（规则） | 依据 |
|---|---|---|---|
| P1 | 346 有访问 | **188** | T1/T2/T3 且 ≥2 函数（本卡实测） |
| P2 | 125 偏移形 | **46** | 现有 identity 能归到自身类 |
| P3 | 103 无语料 | **103** | 补语料后按 P1 同一规则（尚未发生，按上限计） |
| P4 | 43 无访问 | **0** 语义名 | 只能结构结论 |
| 合计 | 617 | **337（54.6%）** | 上限，非已验证数 |

**口径（必须随数字走）**：
- 分母来源：617 = 普查 JSON 全量；574 = 346+125+103；43 单列；
- 「可定名候选」规则：**≥2 个不同 decomp 函数** + 至少一个 **T1/T2/T3 锚点**（字符串/调用实参/比较/常量/算术）+ 类型宽度已知；
- A 级另需机器码/分配点/数组步长之一；本表的 337 只是"候选名上限"，A 级复核会再打折，本卡**不拍折减率**；
- 禁止把 337 当"已可定名"：其中 103 依赖尚未生成的语料，46 依赖归属复核，188 依赖上下文工具。

## §5 风险

1. decomp 文本级启发式：同名局部变量多计、宏/内联少计；单条定名仍须指令级证据。
2. PDB 只作参考（PAL3A）；落到 PAL3 注解的名称必须另有 PAL3 侧证据。
3. 偏移碰撞：77/125 只撞到别类，不能按"同偏移"直接归属。
4. 13 类无语料：补语料前所有"无访问"结论都可能翻转。
5. 43 无访问不能反推"字段不存在/可删"；只能做未使用/对齐的结构结论。

## §6 复现（提交前已原样执行）

```bash
# 1) 总量
python3 -c "import json,collections;d=json.load(open('data/status/placeholder_evidence_census_20261130.json'));print(len(d['members']),collections.Counter(x['verdict'] for x in d['members']))"

# 2) 346 的 T1/T2/T3 与 ≥2 函数（片段，结果见 JSON）
python3 - <<'PY'
import json,re,glob
d=json.load(open('data/status/placeholder_evidence_census_20261130.json'))
for m in d['members']:
    if m['access_sites']==0: continue
    cls,name=m['cls'],m['name']; fns=[]; ops=set()
    for p in glob.glob(f'asm/pal3/decomp/{cls}_*.json'):
        c=json.load(open(p)).get('decompiled_c') or ''
        if name in c:
            fns.append(p)
            for line in c.splitlines():
                if name not in line: continue
                if re.search(name+r'\s*=\s*"',line): ops.add('str')
                elif re.search(name+r'\s*=\s*(0x[0-9A-Fa-f]+|\d+)',line): ops.add('const')
                elif re.search(r'\b(if|while|switch)\s*\([^)]*\b'+name,line): ops.add('cmp')
                elif re.search(r'\([^)]*\b'+name+r'\b',line): ops.add('arg')
    t='T1' if 'str' in ops else ('T2' if ({'arg','cmp'}&ops) else ('T3' if 'const' in ops else 'T5'))
    if t in ('T1','T2','T3') and len(fns)>=2: print(cls,name,t)
PY

# 3) 43 无访问点样本
grep -rl "m_unk_0x2c34c" asm/pal3/decomp/ | wc -l   # 0
grep -c "+0x2c34c" data/status/_disasm_cache.txt    # 0
```

## §7 工具链缺口（文件 + 函数级，最小增量，不在本卡实现）

| 文件 | 函数/位置 | 已做到 | 缺的那一步（最小增量） |
|---|---|---|---|
| `tools/naming/suggest.py` | `build_suggestion(cls)` L224 | PDB 同名/类型匹配、A/B/缺证分级、batch 全库排名 | 读 decomp 使用上下文；新增 `collect_context(cls)` → `{offset: {functions,ops}}`，再拼候选名 |
| `tools/naming/suggest.py` | 无 | — | 无 `--context`/`--candidates` 入口；候选名无法从使用形态产生 |
| `tools/naming/census_evidence.py` | `classify(row, cls, pdb_names)` L118 | 统计名称引用次数、零访问分桶（125/103/43） | 不读 `_disasm_cache` 的 `+0xOFF`、不查 `function_identity`；零访问只分类不产出归属 |
| （缺文件） | `tools/naming/context_census.py` | — | 需新增：`collect_context()`、`context_tier()`、`attribute_offset(cls,off)`、`emit_candidates()` |

最小可行路径：先把 3.1 的聚合做成 `tools/naming/context_census.py`（只读、输出 JSONL），再接 `suggest.py` 的候选名阶段；3.2 归属复用 `function_identity.json`，不需要新数据。

## §8 边界

- 零落地：未改 `tools/naming/*`、`data/annotations/structs`；未跑 apply/export/codegen/probe/match。
- 写域外 `git status` 见提交回复；普查件是 2026-11-30 快照，引用时以 `generated_at` 为准，补语料后必须重跑。
