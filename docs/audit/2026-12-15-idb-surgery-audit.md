# #767 IDB 写操作审计：apply/export 的可逆性与最小回退

> 结论：`apply` 与 `export` 都会写 IDB；`export-only` 不是只读。最小的安全单元不是“整库回滚”，而是 **事前 IDB 备份 + 目标对象快照 + 按名字→methods→函数边界→类型 的顺序撤销**。`set_methods` 只能改 UDT 方法表，**不能**撤销函数隶属；回滚到 `old-ref`（11-25）会丢 11-25 之后新增的类型。

- 任务：`tsk_01M9TTWY6XW3JM1N7SE9RX`（#767 #770）
- 审计对象：`pipeline/ida/apply_annotations.py`、`pipeline/ida/export_full.py`
- 只读声明：未运行 `apply`/`export`，未改 IDB、annotations、`pal3/src`；本卡只新增本文与 `data/status/idb_surgery_manifest.json`
- 快照：HEAD `ba22e7da3`；IDB `original/PAL3.exe.i64` mtime `2026-12-15T01:37:55+08:00`
- 当前基线（#762 后）：S2 `231/231`、`unresolved=292`、L1 `552`
- 机器清单：`data/status/idb_surgery_manifest.json`（12 个写点、可逆等级、回退片段、pre-surgery checklist）

## §1 写面清单（源码逐行）

| id | 文件:函数:行 | 写入 API | 对象 | 可逆性 |
|---|---|---|---|---|
| W01 | `apply_annotations.py:2672,4250,4281` | `ida_name.set_name(ea,"",SN_NOWARN)` | 全表清陈旧函数名 | 目标快照 |
| W02 | `apply_annotations.py:2686,2694,2765` | `ida_funcs.add_func(ea[,end])` | 函数边界 | 仅新增可 `del_func` |
| W03 | `apply_annotations.py:2707,2728,2738,2766,3571,3991,4282` | `set_name(...,SN_FORCE)` | 函数/数据名 | 目标快照 |
| W04 | `apply_annotations.py:893,1219,1350,1407,2306,2852,2897,3246,3253,3287` | `tinfo.set_named_type(...,NTF_REPLACE)` | UDT/枚举定义 | 目标快照 |
| W05 | `apply_annotations.py:1415` | `tinfo.set_methods(method_udms)` | UDT 方法表 | 目标快照，**不撤成员名** |
| W06 | `apply_annotations.py:3441` | `idc.SetType(vt_addr,"vtbl_<addr> x;")` | vtable 数据类型 | 目标快照 + item |
| W07 | `apply_annotations.py:3578,3886,3889,3893,4039,4043` | `idc.SetType(addr,type_str)` | 全局数据 item 类型 | 目标快照 + item |
| W08 | `apply_annotations.py:2925,2932,3290,3401` | `add_enum`/`add_enum_member`/`create_enum` | 枚举成员 | 目标快照 |
| W09 | `apply_annotations.py:4140,4238,4365,4394` | `restore/save_user_lvar_settings` + `save_database` | Hex-Rays lvar 类型 | 目标快照（按函数 restore/save） |
| W10 | `apply_annotations.py:4341,4354,4358` | `apply_tinfo` + `create_strlit` + `clr_flags(FF_STRLIT)` | literal_pool 字符串/类型 | 目标快照 + raw bytes |
| W11 | `export_full.py:608-612` | `set_name(...,SN_FORCE)` mangler pre-pass | 函数名 | 目标快照 |
| W12 | `export_full.py:677,679,686` | `create_insn` + `add_func` | 函数边界 | 仅新增可 `del_func` |

补充：`export_full.py:549` 的注释明确写着这段“**写 IDB**（与文件头 `no modifications to IDB` 的自述不符）”。因此每次 `export` 都应有 IDB 备份；不能把 export 当作纯读取。

## §2 可逆性分级

按 manifest `summary.reversibility_counts` 的 12 个写点分四档（计数一致：9 + 2 + 1 + 0 = 12）：

- **A 级 / `targeted_with_snapshot`（9）**：W01/W03/W04/W06/W07/W08/W09/W10/W11。回退是逐对象还原；不要整库。W01 全表清名也要逐地址旧名快照；W04 要旧 `tinfo`；W09 要按函数 lvar 快照；W10 要旧 raw bytes + item flags；W11 要旧名快照。
- **B 级 / `targeted_if_new`（2）**：W02/W12，仅新增可 `del_func`；若函数已存在则只能改名、不能删。
- **C 级 / `targeted_with_composite_rollback`（1）**：W05，必须旧 `methods`，且还要配合 W03/W02 才能撤函数隶属。
- **D 级 / `irreversible_without_any_snapshot`（0）**：本审计没有完全无备份可退的写点。
- **无快照时不可单点退的**：W01/W11（名字）、W04/W10（类型/数据）。这不是当前级别，而是“跳过目标快照”的风险；有快照即走 A。
- **需要整库兜底的情况**：目标级快照不完整、或 `del_named_type` 后发现引用类型悬空。W09 已不属于此类：`restore_user_lvar_settings(lvinf, ea)` 可读出当前函数设置，`save_user_lvar_settings(ea, lvinf)` 可原样回写；`apply_annotations.py:4365` 与 `:4394` 的 `save_database` 只是持久化动作。

### 2.1 W09 的按函数回退（QA 修正）

```python
# 事前：按函数读出当前 lvar 设置（restore 是“从 DB 读出到 lvinf”）
lvinf = ida_hexrays.lvar_uservec_t()
if ida_hexrays.restore_user_lvar_settings(lvinf, func_ea):
    snapshots[func_ea] = lvinf

# 回退：按函数原样写回
ida_hexrays.save_user_lvar_settings(func_ea, snapshots[func_ea])
ida_loader.save_database(None, 0)   # 持久化 lvar 节点
```

注意 API 参数顺序：`restore(lvinf, func_ea)`、`save(func_ea, lvinf)`；`save_database` 只是持久化，不是撤销手段。- **不可单点回退**：W01/W11 在无快照/无备份时不可逆；W04 删除类型可能让引用它的函数类型悬空。

## §3 坑 A：`set_methods([])` 不会撤函数隶属

### 3.1 先看 IDB 里“成员隶属”实际落在哪几层

`apply` **没有**一个 `set_class_membership` 这样的独立写 API。成员隶属由三层共同呈现：

| 层 | 写入 API | 对“隶属”的作用 | 回退 |
|---|---|---|---|
| 函数名 | `ida_name.set_name(...,SN_FORCE)` (`:2728/:2738`) | 决定导出/生成器看到 `Class::Method` 还是自由名 | W03 旧名快照 |
| UDT 方法表 | `tinfo.set_methods` (`:1415`) | 只在 TIL 里列出方法条目；**不改函数名/边界** | W05 旧 methods 快照 |
| `func_t` 边界 | `ida_funcs.add_func` (`:2686/:2694`) | 让 Hex-Rays 能建立成员帧 | W02 仅删本次新增 |

因此“删成员”是复合动作，不是单点 API；`set_methods([])` 只清中间那层。

**实测**（#764，`docs/audit/2026-12-14-sub-landing.md:123-126`）：
- 将 `0x434760` 作为成员写入 20 条试点后，`set_methods(UDT 空)` + `set_named_type(NTF_REPLACE)` 完成；
- 重新导出后 `get_func_name(0x434760)` 仍返回 `Class::sub_434760`；
- 只有 `ida_name.set_name(ea, ..., SN_FORCE)` 后才变；必要时再 `del_func(ea)` + `add_func(ea,end)` 清 Hex-Rays 缓存。

**机制**：`apply_annotations.py:1415` 写的是 TIL UDT 的 method vector；函数名在 `:2728/:2738` 写；函数边界在 `:2686/:2694` 写。三者是不同持久层。`set_methods` 的签名/行为只覆盖 UDT 方法表，不覆盖 `ida_name` / `func_t`。所谓“成员隶属变更”不是一处写，而是这三层同时正确才成立。

**后果**：只删 UDT methods 会留下“注解已删、IDB 仍成员”的假回退；导出和 Hex-Rays 继续把该地址当成员，生成器也会按成员发射。

**正确的最小回退**：
```python
# 1) 函数名回旧名（old_names 为事前快照）
ida_name.set_name(ea, old_names[ea], ida_name.SN_NOWARN | ida_name.SN_FORCE)

# 2) UDT methods 回旧表
tif = ida_typeinf.tinfo_t()
if til.get_named_type(tif, cls_name):
    tif.set_methods(old_methods[cls_name])
    tif.set_named_type(til, cls_name, ida_typeinf.NTF_REPLACE)

# 3) 若 Hex-Rays 仍缓存成员帧
ida_funcs.del_func(ea)
ida_funcs.add_func(ea, old_end[ea])
ida_hexrays.clear_cached_cfuncs()
```
注意：第 3 步只对 **原本确实有** 的函数边界执行；若边界是本次新增的，`del_func` 即可，不要重建。

## §4 坑 B：整库回滚 `old-ref` 会丢 11-25 后新增的类型

**实测**（#764，`docs/audit/2026-12-14-sub-landing.md:133-136,140-141`）：
- 回滚 `original/PAL3.exe.i64.old-ref.i64`（mtime `2026-11-25T23:21:12+08:00`）后重跑 `apply→export`：
  - `CEffCamera`、`CEffMisc` 等报 **incomplete UDT shell**；
  - `S2 216/231`（当前 `231/231`）；
  - `unresolved 779`（当前 `292`）；
  - `L1 443`（当前 `552`）。
- 旧 IDB 与当前 annotations/export 层不兼容，**不能靠旧备份做目标级恢复**。

具体差异实例（2 个类型 + 3 个指标）：
1. `CEffCamera`：当前有 `data/annotations/structs/CEffCamera.json`（`binary_size=4`、0 成员、0 方法），旧 IDB 重跑 `apply` 报 **incomplete UDT shell**；当前 `asm/pal3/decomp` 无 `CEffCamera` 文件（它是类型而非函数），所以差异落在 UDT 导出层，不是 decomp 文本。
2. `CEffMisc`：当前没有 `data/annotations/structs/CEffMisc.json`，旧 IDB 里仍是 incomplete shell，导出侧无法与当前注解对齐。
3. `asm/pal3/decomp` 全量重导后 `S2 216/231`、`unresolved 779`、`L1 443`，对比当前 `231/231`、`292`、`552`；说明丢的是 11-25 之后的类型/命名，不是单个函数。

**机制**：11-25 之后新增/重命名的 UDT、globals、函数类型没有版本迁移；`set_named_type` 是覆盖写，没有历史版本。整库回滚只能恢复“文件级快照”，不能恢复“当前注解能重新 apply 的一致性”。

**结论**：整库回滚是最后手段，且必须同时把 annotations 回退到同一版本；不能单独把“旧 IDB + 新注解”混用。最小回退应优先目标级快照；目标级失败时才用 **本次手术前** 的 IDB 备份，而不是 `old-ref`。

## §5 手术前 checklist

1. `pgrep -af 'idat64|apply_annotations|export_full|codegen'` 确认无并发；IDB 只允许一个写者。
2. 备份完整 IDB 与 sidecar：
   ```bash
   cp original/PAL3.exe.i64 /tmp/pal3_presurgery_$(date +%Y%m%d_%H%M%S).i64
   sha256sum /tmp/pal3_presurgery_*.i64
   ```
   若使用未打包 `.idb`，同时备份 `.id0/.id1/.nam/.til`。
3. 用 IDAPython 记录快照（写到 `/tmp/idb_snapshot_<task>.json`）：
   - `ida_name.get_name(ea)` 逐地址；
   - `ida_funcs.get_func(ea).start_ea/end_ea`；
   - `ida_typeinf.tinfo_t().get_named_type(til, name)` + `get_methods()` + `get_size()`；
   - `idc.get_type(ea)`、`ida_bytes.get_bytes(ea,size)`；
   - `idc.get_enum(name)` 与全部成员；
   - Hex-Rays lvar 用 `restore_user_lvar_settings(lvinf,ea)` 读出、`save_user_lvar_settings(ea,lvinf)` 回写（注意参数顺序）。
4. 先改 annotations，再单次 `apply`；不要“先改 annotations，失败后 `git checkout`”当作 IDB 回退。
5. 每类写操作一次事务，逐次复核 `get_func_name` / `get_type` / `get_methods`；失败即停。
6. 回退顺序：**W03 名字 → W05 methods → W02 函数边界 → W04/W06/W07/W08/W09/W10 类型/item**；目标级失败才整库。
7. 回退后重新 `apply → export`，再跑 `check`、`probe s2`、`link_probe --check`、`match`，并核对 S2/unresolved/L1。

## §6 复现命令（审计本身，不改 IDB）

```bash
# 写面位置
grep -n "set_name\|add_func\|SetType\|set_named_type\|set_methods\|add_enum\|save_user_lvar_settings\|save_database\|create_strlit" \
  pipeline/ida/apply_annotations.py pipeline/ida/export_full.py

# 两坑证据
grep -n "set_methods\|回滚\|old-ref\|CEffCamera\|CEffMisc" \
  docs/audit/2026-12-14-sub-landing.md

# 当前基线
python pipeline/cli.py check
python pipeline/cli.py probe s2
python pipeline/link_probe.py --check
```

## §7 风险与未覆盖

- 本卡**未运行** apply/export，所有可逆性结论来自源码 API 语义 + #764 实测；实际回退动作需在 IDB 工作副本上再演练一次。
- W09 的 lvar 设置已改为按函数快照可退（`restore_user_lvar_settings(lvinf,ea)` 读出、`save_user_lvar_settings(ea,lvinf)` 回写）；这是 QA 核对 IDA 9.1 API 后的修正。
- W10 的 `create_strlit` 会改 item 形态；删除前必须保存原字节与 item flags，否则无法恢复原 item。
- W04 的 `del_named_type` 只删除 TIL 类型，不会修复已引用它的函数/数据类型；删除后必须重跑 `apply` 或恢复旧 IDB。
