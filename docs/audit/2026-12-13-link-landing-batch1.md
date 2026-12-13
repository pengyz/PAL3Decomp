# #713 链接落点第一批：10 条可落性判定

- 任务：`tsk_01M9PRYGEV5BGBER7R4TJH`（#713）
- 结论：**0 已落 / 10 未落**。按本卡写域（`data/annotations/decompile_plan/` + 本文档）无法让这 10 条真正消解；lead seq4 裁定按 B 交本判定，A 拆 `#714`（别名发射器）/`#715`（C 5 条定谳）。
- 未改：`data/annotations/decompile_plan/`、`pipeline/gen/`、`asm/pal3/decomp/`、`pal3/src/`、任何全局/结构体。

## §0 人口与前后计数

| 时点 | 命令 | `len(unresolved)` |
|---|---|---:|
| claim 时 | `python3 -c "import json;print(len(json.load(open('data/status/link_census.json'))['unresolved']))"` | **665**（`generated_at=2026-12-12T02:26:09`） |
| 本卡交付时 | 同上 | **665**（本卡未跑 codegen，population 未变） |

差值原因：本卡 0 条真正落地，没有新增/移除链接符号；665 保持不变。

## §1 10 条逐条判定

| # | 目标 | VA | 现有 plan / decomp 事实 | 判定 | 预期消解 | 接续 |
|---:|---|---|---|---|---:|---|
| 1 | `ShowClipped` 组 | `0x0051CA50` | canonical 体 `CCBParabolaWindow_ShowClippedint_0051ca50.json`；plan 无该 VA 条目；该组 52 个别名共用此体 | **未落：无别名发射器** | 52 | #714 |
| 2 | `HideAll` 组 | `0x0051C880` | `CCBParabolaWindow_HideAllvoid_0051c880.json`；plan 无条目；31 别名 | **未落：无别名发射器** | 31 | #714 |
| 3 | `Create` 组 | `0x00523100` | `CUtil_Createvoid_00523100.json`；plan 无条目；16 别名 | **未落：无别名发射器** | 16 | #714 |
| 4 | `ForwardToCallee` 组 | `0x004C2850` | `CEffSParticle_ForwardToCalleevoid_004c2850.json`；plan 无条目；11 别名 | **未落：无别名发射器** | 11 | #714 |
| 5 | `UpdateParticles` 组 | `0x004BC7F0` | `ParticleEffect_UpdateParticlesfloat_int_int_int_004bc7f0.json`；plan 无条目；11 别名 | **未落：无别名发射器** | 11 | #714 |
| 6 | `??0CCBUICtrl@@QAE@XZ` | `0x00519310` | plan 条目：`decision=exclude`、`reason=COMPILER_PRODUCT`、`provenance=structs.methods:CCBUICtrl#0x00519310`；decomp 0 命中 | **未落：无 canonical body** | 1 | #715 |
| 7 | `??0EquipUI@@QAE@XZ` | `0x00498820` | plan：`exclude/COMPILER_PRODUCT`、`provenance=structs.methods:EquipUI#0x00498820`；decomp 0 命中 | **未落：无 canonical body** | 1 | #715 |
| 8 | `??0JusticeBookUI@@QAE@XZ` | `0x005282E0` | plan：`exclude/COMPILER_PRODUCT`、`provenance=structs.methods:JusticeBookUI#0x005282e0`；decomp 0 命中 | **未落：无 canonical body** | 1 | #715 |
| 9 | `??0UIPanel@@QAE@XZ` | `0x00442E10` | plan：`exclude/COMPILER_PRODUCT`、`provenance=structs.methods:CCBResultWindow#0x00442e10`（注意：与 #712 表写的 UIPanel 不一致，归属本身需 #715 复核）；decomp 0 命中 | **未落：无 canonical body** | 1 | #715 |
| 10 | `?InitChildPanels@RenderTarget@@QAEHXZ` | `0x004867F0` | plan：`exclude/COMPILER_PRODUCT`、`provenance=structs.methods:RenderTarget#0x004867f0`；decomp 0 命中 | **未落：无 canonical body** | 1 | #715 |
| | | | | **合计** | **126** | |

判定口径：`B` 组有唯一 canonical 体、但生成器每个 decomp 文件只发一个 mangled 名；`C` 组连 canonical 体都没有，且 plan 是 `exclude`。

## §2 机制证据：为什么只加 plan 不生效

1. **plan 整体是 codegen 输入，但这 5 条 C 的 `exclude` 行只作用于 export 的 skip_addrs**：codegen 在 `collect.py:498`（`store.plan.declaration_only_addrs()`）、`emit_cpp.py:930/1195`、`emit_headers.py:189/581/1412/1619/4508/4638`、`dtor_intent.py:48` 都读 plan；但 `exclude` 行本身只让 export 把这些 VA 放进 `skip_addrs`，`emit_headers.py:902` 是 `_decomp_real_body_addrs()` 的体存在性判定，不在发射循环。C5 的 `exclude` 不会提供 `decompiled_c`，所以只改它不能补体。
2. **B 5 组**：`pipeline/gen/stages/collect.py:271` 逐个 `asm/pal3/decomp/*.json` 只读一个 `name`；`by_class[...].append`（`:512`、`:568`）和 `free_funcs.append`（`:583`）每次只 append 一个名字。体发射在 `pipeline/gen/emit_cpp.py:916 generate_class_cpp` / `:1088 generate_free_funcs_cpp`，这里没有按 VA 展开 identity 别名的循环。要发多个 mangled 名，必须在这些 append/发射函数增加别名循环，这是 #714 的入口。
3. **C 5 条**：`entity_decisions.json` 的 5 行都是 `exclude/COMPILER_PRODUCT`，且 `asm/pal3/decomp/*_{519310,498820,5282e0,442e10,4867f0}.json` 均为 0；把 `exclude` 改成 `decompile` 只会让 export 少跳过，不会凭空产生 `decompiled_c`，反而可能让该单元无体可用。要落地，先补 canonical body 再改 plan，这是 #715 的入口。
4. **#712 的落点表**本身已写“需要对应发射器支持，不能只加 plan 条目就假定消解”；本卡不把它改写成已落地。

## §3 复现命令

```bash
# 1) 人口
python3 -c "import json;d=json.load(open('data/status/link_census.json'));print(d['generated_at'],len(d['unresolved']))"

# 2) B5 canonical 体
ls asm/pal3/decomp/*_{0051ca50,0051c880,00523100,004c2850,004bc7f0}.json

# 3) C5 plan 行
python3 - <<'PY'
import json
vas={'0x00519310','0x00498820','0x005282e0','0x00442e10','0x004867f0'}
for r in json.load(open('data/annotations/decompile_plan/entity_decisions.json')):
    if r.get('va','').lower() in vas:
        print(r['va'],r['decision'],r.get('reason'),r.get('provenance'))
PY

# 4) C5 decomp 命中数（应为0）
for va in 519310 498820 5282e0 442e10 4867f0; do
  printf '%s ' "$va"; ls asm/pal3/decomp/*_$va.json 2>/dev/null | wc -l
done
```

## §4 接续工单

- **#714**：在 `pipeline/gen/stages/collect.py:512/568/583` 的 append 或 `pipeline/gen/emit_cpp.py:916/1088` 的体发射处，按 VA 找出 identity 同 VA 的 mangled 名，发同一 canonical 体的多个定义；先做 ShowClipped 单组，link_probe 对账 52→0 再推广。预期 121。
- **#715**：对 C 5 条逐条核 `COMPILER_PRODUCT` 是否成立；若确需体，补 `asm/pal3/decomp` canonical 体（或用 export 新射程生成），再把 plan 的 `exclude` 改为可发射；同时复核 0x442E10 的类归属（`CCBResultWindow` vs `UIPanel`）。预期 5。
- 本卡 0 已落/10 待验证；没有“落地后 231/231”读数可声称，因为本卡没有任何落地改动。
