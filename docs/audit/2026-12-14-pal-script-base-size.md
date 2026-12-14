# PalScript 补 `base_size` + 「bases 被静默清空」守卫（#752）

## §1 根因

`pipeline/ida/apply_annotations.py` 的 `create_fixed_struct` 里，基类子对象只有在

```
if _concrete_bases and base_size > 0:
```

成立时才被压入 UDT；注解有 `bases` 但**没有 `base_size`** 的类，这个条件直接为假，基类子对象被**静默跳过**，`export_full` 读回的 `bases` 就是 `[]`，于是生成器把基类字段再算一遍，整段偏移 +0x40（`sizeof` 68→0x44 的差）。

本卡落地的两条：

- `PalScript`：`data/annotations/structs/PalScript.json` 加 `"base_size": 68`（= `UIWnd` IDB size，A 级）。
- 守卫：`pipeline/ida/apply_annotations.py` 新增 `_derive_base_size` / `_guard_base_class`，并修 `create_fixed_struct` 的静默分支：`base_size<=0` 时先从 IDB 基类 UDT 读 size，读不到才 WARN 降级（`[base-class] WARN`），不再静默；`PAL3_NO_BASE_SIZE_DERIVE=1` 回退旧行为。

## §2 单测

`tests/test_apply_base_class_guard.py` **6 passed**：有证据保留 / 无证据 WARN 降级 / env 回退 / 显式 base_size 不动 / 基类名映射 / 推导自注解。

## §3 门禁与三条 n_diff

- `codegen all`：`S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`（`/tmp/cg752b.log:326`）。
- `check --no-write`：`0 new errors, 8 warnings — PASS`（`/tmp/check752.log:91`）。
- `link_probe`：unresolved external symbols **292**（此前 294）。
- `match`（`/tmp/match752.log`）：`[L1 ratchet] previous 549 -> current 551`；semantic 36→37；population `matched=3490/3866 -> 3490/3862`（⚠️ 可比总体变化，打印了 rebaseline 提示，未执行）。
- 三条复测函数（`0x523e70` GetScriptBufferAddr / `0x431c00` SaveLoadState / `0x4319c0` FreeLoadBuffer）：本次全部在 `s4_l1_identity_cur.json`（L1 完美），不在 `s4_diff_detail` 的 partial 列表 ⇒ n_diff 均为 0；`PalScript.cpp:958` 生成形已变 `(unsigned long)(*(int **)(...)) != (unsigned long)result`，`C2446` 计数 −27（`/tmp/match752.log:348`）。

## §4 范围事实（lead seq1 口径）

- 有 `bases` 的注解类 **187**，IDB 侧正常 **180**，被清空 **7**：`PalScript`(UIWnd)、`scScriptInstance`(UIWnd)、`UICamera`(UIWnd)、`GameObject`(Object)、`CEffTime`/`CEffTemplate`/`CEffCamera`(各自 `CTaskTpl_tagEffTaskParam_*`)。
- 本卡只落 `PalScript`；其余 6 个只测量：它们的 apply 走「无变化差分路径」，不会触发 full create，因此 `ida_structs.json` 里仍为 `[]`（证据：本次 `apply→export` 后 `PalScript` 由 `[]` 变 `[{UIWnd}]`，非空 bases 类 180→181，其余 6 个不变）。**bases 恢复需要「强制 full create」**，另卡设计。

## §5 生成器伴随修复（#519 形2 括号嵌套）

`pal3/src/Script/PalScript.cpp:958` 由 `if ( *(int **)(*(_DWORD *)((UIWnd *)this) + 8) != (unsigned long)result )` 触发 C2446：`pipeline/gen/stages/stage5_fixup.py:1723` 的 `#519` 形2 正则 `\([^()]*(?:\([^()]*\)[^()]*)*\)` 只认两层括号，LHS 是三层。放宽为任意嵌套后输出

```
  if ( (unsigned long)(*(int **)(*(_DWORD *)((UIWnd *)this) + 8)) != (unsigned long)result )
```

单测 `tests/test_519_nested_paren.py` 2 passed（三层形状 + 两层等价）。
