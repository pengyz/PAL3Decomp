# bases / base_size / binary_size 漂移检测与强制 full create 规则设计

> 只读设计卡（2026-12-14）：不改 `pipeline/**`、`data/annotations/**`。写域仅本 doc。
> 当前树：`data/annotations/structs/*.json` 887 个；`ida_structs.json` 由 export 生成。

## §0 结论（先看）

1. **本仓当前没有可执行的「无变化差分/快路径」**。`pipeline/ida/apply_annotations.py:3332-3333` 对全部 887 个 struct 逐个无条件调用 `create_fixed_struct`；`create_fixed_struct_diff:783` 是**死代码**（全仓 grep 仅定义行 + `:873` 注释自述“无调用者”）。因此 `#752` doc 里“其余 6 个走无变化差分路径、未触发 full create”的归因**与代码不符**。
2. 当前 IDB 的 bases 现状不是“差分跳过”，而是 **full create 遇到旧 incomplete UDT 后失败**：`pipeline/ida/_logs/apply_annotations_log.txt`（17:39:39）显示 `GameObject`、`CEffTime/CEffTemplate/CEffCamera` 均 `TAUDT_FIXED produced INCOMPLETE UDT`（`:169-217`），最终 `[3] Structs: 883/887 (fail=4)`（`:294`）。
3. 三类漂移当前只出现两类：**6 个 bases 非空但 annotation 缺 `base_size`**、**1 个 annotation 与 IDB 的 bases 不一致（UIEmote）**；`binary_size` 与 IDB size **0 不一致**（有 bases 的 187 类范围内）。
4. 建议先落 **检测 + WARN**，不要先落“无条件强制 full create”：7 个候选里 **当前实际可安全执行 full create 的是 0 个**。UIEmote 只是名义候选——其 `base_extent` 依赖的 GameObject 当前无 IDB 条目，必须先修 GameObject；4 个（GameObject/CEff 三件）的 `binary_size` 小于基类尺寸，强制重建只会再次失败；2 个（scScriptInstance/UICamera）已被 `#752` 自动派生覆盖，强建是冗余动作。

## §1 现象复核：7 个类的 bases 现状

命令：
```bash
python3 - <<'PY'
import json
ida=json.load(open('asm/pal3/ida_structs.json'))
for n in ['PalScript','scScriptInstance','UICamera','GameObject','CEffTime','CEffTemplate','CEffCamera']:
 a=json.load(open(f'data/annotations/structs/{n}.json'))
 i=ida.get(n)
 print(n,'ann bases',a.get('bases'),'ann base_size',a.get('base_size'),'ann bin',a.get('binary_size'),'| idb',None if i is None else (i.get('size'),i.get('bases'),i.get('base_size')))
PY
```

实测：

| 类 | annotation bases | annotation base_size | annotation binary_size | IDB size / bases / base_size（无此键） |
|---|---|---|---|---|
| PalScript | `[UIWnd@0]` | 68 | 2176 | 2176 / `[UIWnd@0]` / —（无键） |
| scScriptInstance | `[UIWnd@0]` | null | 68 | 68 / `[UIWnd@0]` / —（无键） |
| UICamera | `[UIWnd@0]` | null | 636 | 636 / `[UIWnd@0]` / —（无键） |
| GameObject | `[Object@0]` | null | 4 | **无条目** |
| CEffTime | `[CTaskTpl_tagEffTaskParam_CEffTime@0]` | null | 4 | **无条目** |
| CEffTemplate | `[CTaskTpl_tagEffTaskParam_CEffTemplate@0]` | null | 4 | **无条目** |
| CEffCamera | `[CTaskTpl_tagEffTaskParam_CEffCamera@0]` | null | 4 | **无条目** |

注意：卡面“其余 6 个仍 `[]`”也已过时——当前 IDB 的 `scScriptInstance/UICamera` 已经是 `[UIWnd@0]`，真正无条目的是 `GameObject/CEffTime/CEffTemplate/CEffCamera` 4 个；`PalScript` 也已恢复。`ida_structs.json` 里 **没有 `base_size` 这个键**（不是 null；`dict.get` 的 None 只是缺键的返回值，export 不输出该字段），所以检测规则**不能拿 IDB base_size 当比较对象**；只能：
- 用注解 `base_size` 与“基类 UDT size 之和”比较；
- 或把 `bases` 集合/偏移作为主判据。

## §2 代码路径：差分/快路径实际不存在

### 2.1 无条件 full create

`pipeline/ida/apply_annotations.py:3332-3333`：
```python
for sname, sinfo in ordered:
    ok, err = create_fixed_struct(sname, sinfo, structs, {}, til)
```
- 没有 `mtime`、hash、`changed`、`skip` 或“与现有 UDT 等价”前置判定。
- 没有任何路径在这里跳过 `create_fixed_struct`。

### 2.2 唯一叫 diff 的函数是死代码

`pipeline/ida/apply_annotations.py:783`：
```python
def create_fixed_struct_diff(name, struct_info, til):
    ...
```
- `grep -RIn --include='*.py' 'create_fixed_struct_diff' pipeline tools` 仅命中定义行与该函数外的一行注释（`:873`：“全仓无调用者，当前是死代码”）。
- 因此“无变化差分路径的条件”这一问的诚实答案：**没有条件，因为没有调用者/没有可执行路径**。
- 由此，**「注解 bases ≠ IDB bases」这一漂移不在任何比较键里——因为根本不存在比较键**。`create_fixed_struct` 只读注解，不读旧 IDB 的 bases。

### 2.3 真正导致 bases 消失的链路

`create_fixed_struct`（`:1057`）先按注解建 UDT，再 `create_udt` / `set_named_type`；当现有 UDT 是 incomplete shell 时，日志在完整性判据处失败：
```text
pipeline/ida/_logs/apply_annotations_log.txt:169-217
[FATAL] GameObject: TAUDT_FIXED produced INCOMPLETE UDT.
pipeline/ida/_logs/apply_annotations_log.txt:294
[3] Structs: 883/887 imported successfully (fail=4)
```
`#752` 的 guard（`_guard_base_class:527`，调用点 `:575`；`create_fixed_struct` 内 `:1091-1093`）只做“有 bases 无 base_size 时从注解/IDB 基类尺寸派生”，没有“删除旧 UDT 再重建”的动作。因此：
- 派生成功的 scScriptInstance/UICamera 能保留 bases；
- `GameObject/CEff*` 因 `base_size > binary_size` 或基类缺失，在 `create_udt` 完整性判据处失败，IDB 无条目；
- 这不是“差分跳过”，而是 **full create 失败 + 失败后无旧 UDT 可回退**。

## §3 三漂移检测规则（设计，不实现）

约定：
- `ann = structs/<Cls>.json`
- `idb = asm/pal3/ida_structs.json[Cls]`
- `base_extent(Cls) = Σ size(base.name)`（基类 UDT 当前 `size`；缺失基类则不可计算）
- `bases_norm(x) = [(name, offset)]` 排序后比较；不比较 `base_size` 字段（IDB 不导出）。

| 规则 | 漂移 | 比较字段 | 触发条件 | 动作 | 观测指标 | 误报风险 / 约束 |
|---|---|---|---|---|---|---|
| **D1** | bases 集合/偏移漂移 | `ann.bases` vs `idb.bases`（name+offset） | 两者都存在且 normalized 不等 | **WARN**；若 `base_extent` 可算且 `ann.binary_size >= base_extent`，允许 `FORCE_FULL_CREATE` | `drift_bases_count`；`idb.bases` 是否空 | 模板名 `CTaskTpl_*` 不在 TIL、同一基类不同 offset、多继承顺序；必须 name+offset 双比 |
| **D2** | base_size 缺失/不一致 | `ann.base_size` vs `base_extent` | `ann.bases` 非空且 `ann.base_size` 缺失/0 | `AUTO_DERIVE`（仅当 `base_extent > 0`），不强制重建；若 `binary_size < base_extent` → **BLOCKED** | `base_size_missing_count`；`binary_size<base_extent` 数 | 不能比较 IDB `base_size`（键不存在）；`#752` 已自动派生，重复强建冗余 |
| **D3** | binary_size 不一致 | `ann.binary_size` vs `idb.size` | `idb` 存在且 `size` 不等 | `FORCE_FULL_CREATE`（前提 D1 安全）或 **BLOCKED_BY_SIZE** | `size_diff`；0 命中 | 当前 187 个有 bases 类中 0 命中；不能把 UDT incomplete 的 `size` 当真实尺寸 |
| **D4** | 目标 UDT 缺失 | `idb is None` 且 `ann` 存在 | `idb` 无条目 | `FORCE_FULL_CREATE`，但先做 **D2 尺寸校验** | `ida_missing`；create 成功/失败计数 | 当前 4 个（GameObject/CEff 三件）都属于 D4+D2，强建会再次 incomplete；必须 BLOCKED 而非盲目删除旧壳 |

**动作实现前提**：当前 `create_fixed_struct` **不会**先删现有 UDT；若要真正“强制”，必须在调用前：
```python
ida_typeinf.del_named_type(til, name, ida_typeinf.NTF_TYPE)
```
并对原 UDT 做内存快照/回滚；否则 incomplete shell 会继续让 `create_udt` 失败。建议先只做 **WARN**，把 `del_named_type` 放在单独的写卡并加事务回滚。

## §4 影响面计数

命令：
```bash
python3 - <<'PY'
import json,glob,os
ida=json.load(open('asm/pal3/ida_structs.json'))
stats={'annotations':0,'bases_nonempty':0,'bases_no_base_size':0,'bases_with_base_size':0,'binary_mismatch':0,'bases_mismatch':0,'ida_missing':0}
for p in glob.glob('data/annotations/structs/*.json'):
 d=json.load(open(p)); n=os.path.basename(p)[:-5]; stats['annotations']+=1
 b=d.get('bases') or []
 if not b: continue
 stats['bases_nonempty']+=1
 if not d.get('base_size'): stats['bases_no_base_size']+=1
 else: stats['bases_with_base_size']+=1
 i=ida.get(n)
 if not i: stats['ida_missing']+=1; continue
 if i.get('size')!=d.get('binary_size'): stats['binary_mismatch']+=1
 if [(x.get('name'),x.get('offset')) for x in b] != [(x.get('name'),x.get('offset')) for x in (i.get('bases') or [])]: stats['bases_mismatch']+=1
print(stats)
PY
```

实测：
```text
{'annotations': 887, 'bases_nonempty': 187, 'bases_no_base_size': 6,
 'bases_with_base_size': 181, 'binary_mismatch': 0,
 'bases_mismatch': 1, 'ida_missing': 4}
```

- **漂移候选并集 = 7 个类**：6 个 `bases_no_base_size` + 1 个 `bases_mismatch`（UIEmote）+ 0 个 `binary_mismatch`；其中 4 个 `ida_missing` 与 6 个 base_size 缺失重叠。
- **若三类漂移全部强制 full create：按注解字段的并集是 7 个类**；但**当前实际可安全执行的 0 个**：
  - 唯一名义候选 UIEmote，其 `base_extent` 依赖 `GameObject`，而 GameObject 当前本身就是 D4 失败类，必须先修 GameObject；
  - 4 个 D4+D2 类（GameObject/CEffTime/Template/Camera）的 `binary_size=4` 小于基类尺寸，强制重建会重复 `TAUDT_FIXED incomplete`；
  - 2 个 AUTO_DERIVE 类（scScriptInstance/UICamera）已由 `#752` 自动派生覆盖，强建冗余。
- **必须 BLOCKED 的 4 个**：`GameObject binary_size=4 < Object=56`；`CEffTime/Template/Camera binary_size=4 < CTaskTpl_* =36`。
- **binary_size 漂移当前 0**：第三类规则先落“检测/WARN”，不落“强制”。

## §5 若全部强制 full create，谁会改布局（举例）

> 这里指“强制重建并成功”后的布局影响，不是本卡落地；本卡不执行。
> 注意：UICamera/scScriptInstance 已由 `#752` 修复，若再强建应**保持 0x44/无 tail**，它们属于“不应再强建”而非待修；列在此处只说明**若被错误强建时的可观测形态**。

1. **UICamera**：旧头有 `_gap_000[68]`，首个自有成员在 0x88；`#752` 后 17:48 codegen 已删 `_gap_000`，首成员回 **0x44**（layout_probe drift=0）。若强制重建，预期仍是 0x44；若出现 0x88/`_gap_000` 即重建失败，必须回滚。
2. **scScriptInstance**：旧头有 `_tail_000[68]`，`#752` 后 17:47 codegen 已删；若强制重建，预期仍是 68B、无 `_tail_000`；若重新出现 tail 即失败，必须回滚。
3. **UIEmote**：annotation `bases=[scScriptInstance@0, GameObject@68]`，IDB 只有 `[scScriptInstance]`；若 GameObject 先修好并强制重建，UIEmote 的第二基类子对象回到 +68，派生成员偏移会按 68 基区重新计算（当前 IDB 少了一个基类）。**当前因 GameObject 无 IDB 条目，不能执行这一重建**。

### 已修复、不应再强建

- **PalScript**：`#752` 已加 `base_size=68`，`_gap_004[64]` 已消失，`GetScriptBufferAddr/SaveLoadState/FreeLoadBuffer` 的 +0x40 已归零；不属于本卡 7 个漂移候选，强制重建无收益、且先删旧壳有风险。
- **UIGameFrm**：`#751` 加 `base_size=68` 后 `_gap_004` 消失、`GetMode` 完美；同样不属于本卡 7 个漂移候选。
- **UICamera/scScriptInstance**：`#752` 自动派生已覆盖，属于“自动派生/无需人工”，不属于待强建对象。

## §6 建议顺序

| 优先级 | 动作 | 理由 |
|---|---|---|
| **P0** | 落 D4+D2 的 **WARN/BLOCKED 报告**（4 个类） | 现在有 4 个 full create 失败但只在 `apply` 日志里可见；先让 CI/卡面可见，不删除旧 UDT |
| **P1** | 落 D1 的 **WARN**（UIEmote） | bases 集合差异是真实漂移；但 GameObject 未修好前不能安全 full create |
| **P2** | 落 D3（binary_size）检测 | 当前 0 命中，先只观测 |
| **P3** | 在独立写卡实现 `del_named_type + 事务回滚 + FORCE` | 必须先在 /tmp 证：删旧壳后 create 成功且同结构体其它函数不回退；本卡只设计 |

**一句话**：先修“base_size 自动派生后的失败可见性”（D4+D2），再谈强制 full create；不要用“全量强制重建 887 类”作为第一步，它会把当前 4 个结构性失败放大成更多空壳。

## §7 证据与边界

- 只读：本卡唯一新增本 doc；未改 `data/annotations/**`、`pipeline/**`、`pal3/src/**`；未跑 apply/export/codegen；未改基线。
- apply 日志 `pipeline/ida/_logs/apply_annotations_log.txt` mtime `2026-12-14 17:39:39`，非本卡生成。
- 当前 IDB 读数为 `asm/pal3/ida_structs.json` 现场；`base_size` **键不存在**（不是 null），不能作为 D2 的比较源。
- 规则是设计，不是实现；落地前需要在 /tmp 做 `del_named_type` + create 的可行性试验，并加回滚。
