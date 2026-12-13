# #729 按 #727 工单落地 annotation 字段修正

## 1. 39 行处置总表

| verdict | 行数 | 处置 |
|---|---|---|
| dtor_already_annotated | 17 | **no-op**（已有正确 ~Cls 条目；残差是 rsite 对匿名 sub_ 的期望，度量口径） |
| vtable_data_ok | 3 | **no-op**（owner 正确，rsite 应按 data_target） |
| global_data_target | 1 | **no-op**（`0xd8c328` 是 PtrArray::m_pData 目标内存，非函数） |
| dtor_field_fix | 6 | **已落**（见 §2） |
| vtable_export_fix | 8 | **盘上已是正确 owner**（见 §3，工单基于旧快照） |
| vtable_table_unknown | 2 | **blocked**（`0x56a9c0`/`0x56ae48` 不在 structs vtables，需 IDB/.rdata 定界） |
| dtor_ambiguous | 1 | **blocked**（`0x420290` 现注解是 RoleSystem ctor；??1 链矛盾需反汇编定谳） |
| free_alias | 1 | **blocked**（`0x43de40` decomp 路由为 `JusticeBookUI::HideAll_3DE40` 成员，free 名只有声明/调用；身份归属非字段可修） |
| **合计** | **39** | |

## 2. dtor_field_fix 6 条（已落，只改 name/role/flags）

| order | 类 | VA | 改动 |
|---|---|---|---|
| 11 | EffCallBackNode | 0x004c34d0 | name `DestroyEffCallBack`→`~EffCallBackNode`，flags `[dtor]` |
| 19 | UICoverFrm | 0x005279f0 | name `Destroy`→`~UICoverFrm`，flags `[dtor]` |
| 27 | UIScenePanel | 0x0044bda0 | name `DestroyAll`→`~UIScenePanel`，flags `[dtor]` |
| 31 | RoleSystem | 0x00420930 | name `InitInternal`→`~RoleSystem`，flags `[dtor]` |
| 20 | UIFrameWnd | 0x0043bbb0 | name `BBB0`→`~UIFrameWnd`，flags `[dtor]`（complete dtor 正主） |
| 21 | UIFrameWnd | 0x00442d40 | `declaration_only: true`（同源第二入口，不双命名） |

## 3. vtable_export_fix 8 条：盘上已正确（工单基于旧快照）

| order | VA | 现 vtables owner（`data/annotations/structs/`） |
|---|---|---|
| 3 | 0x0056ae84 | `CCBResultWindow.vtables[0]`（7 槽） |
| 4 | 0x00570570 | `CCBSkillWindow.vtables[0]`（7 槽） |
| 10 | 0x0056f62c | `CEffObj.vtables[0]`（15 槽，source=binary_dtor_epilogue） |
| 15 | 0x0056ab9c | `PtrArray.vtables[0]` |
| 17 | 0x0056acfc | `UI3DCtrl.vtables[0]` |
| 24 | 0x0056b100 | `UILoadingFrm.vtables[0]` |
| 25 | 0x0056ae10 | `UIPanel.vtables[0]`（7 槽定界注） |
| 37 | 0x0056ad20 | `UIListBox.vtables[0]` |

`grep -l` 证据：以上 8 个 VA 在 structs 中均以 `"addr"` 出现，owner 为各自类；#727 行里的「归到 CCBPanelSlot」来自旧导出快照（当时 CCBPanelSlot 表起点 0x56AE10/36 槽），现盘上已拆分为 `UIPanel@0x56AE10` + `CCBPanelSlot@0x56AE2C`。

## 4. 门禁与机制发现（同窗口）

### 4.1 apply 被外部结构阻断（先于本卡落地）

`python3 tools/run_apply_export_idalib.py`（`/tmp/ae729b.log`）报：

```
[FATAL] Struct import failed: RoleSystem → add member +3072 'm_teamSlotsB': _resolve_type_object failed
[FATAL] 1 struct(s) failed to import — exiting non-zero
```

`RoleSystem.json` 的 `known_members["0xc00"]` union 内联 struct 有 `"type":"BYTE"` 成员（35 条内联成员，2 个类型：`int`/`BYTE`），`_resolve_type_object('BYTE')` 失败。该 BYTE 在 **HEAD 已存在**（`git show HEAD:...RoleSystem.json | grep -c '"BYTE"'` = 23），不是本卡引入；但它使 apply 在导入 RoleSystem 时整体失败，**6 条 dtor 字段改动没有进入 IDB**。

### 4.2 目标残差没有随 annotation 名字移动

`data/status/s4_baseline.json` 的 `stats.rsite_unresolved_samples`（match 产物，mtime 2026-12-13 22:47）为 **40 条**，逐条比对 #727 的 39 条：

- 旧 39 条**一条未消**；
- 新增 1 条：`('??_7UIFrameWnd@@6B@', '0x0043bbb0', '0x0056acb8')` —— 由 `UIFrameWnd 0x43bbb0 → ~UIFrameWnd` 改名触发（该站点体写 vtable 0x56ACB8，rsite 按新函数名期望 vtable 符号）。

结论：**残差样本的 `exp` 字段是 `function_identity.json` 的 `sub_*` 期望名**，annotation 的 methods.name 不改它；#727 也把 17 条标为「已有注解/不新增」。也就是说「改 annotation 字段」这条路径对本指标基本无效，真正入口在 rsite/`function_identity` 的命名回退（不在本卡写域）。

### 4.3 处置调整与读数

- 保留：`EffCallBackNode 0x4c34d0`、`UICoverFrm 0x5279f0`、`UIScenePanel 0x44bda0`、`RoleSystem 0x420930` 4 条改 `~Cls`+`flags:[dtor]`（按工单；apply 阻断，未进 IDB，codegen 文本层生效）。
- 回退：`UIFrameWnd 0x43bbb0` 改名（改名窗口内新增 1 条残差），`0x442d40` 保持 HEAD 不动（N16 禁止新增 declaration_only）。**回退后该条仍在**（见 4.4），故不能归因于本卡改名。
- 同窗口（不跑 apply，用当前注解重建）：`codegen all` → `S2 cpp: 231/231 ok`（`/tmp/cg729d.log:334`）；`link_probe` unresolved externals **386**（`data/status/link_census.json` mtime 2026-12-13 23:17:24）；`check 0 new errors, 8 warnings — PASS`（`/tmp/check729d.log:91`）；`match` L1 **536**（previous 537→536；#727 窗口基线 536）、semantic 47、population 3485/3866 不变（`/tmp/match729d.log:268`）。
- 目标残差：39→**40**（净 +1）。新增样本 `('??_7UIFrameWnd@@6B@','0x0043bbb0','0x0056acb8')`；回退 0x43bbb0 改名后仍在，归因未定，交 #731。

### 4.4 回退后复核

`UIFrameWnd.json` 已恢复 HEAD（`git diff` 干净），重跑 codegen→match：`s4_baseline.rsite_unresolved_samples` 仍为 40，新增样本不变 ⇒ 该 +1 不是 0x43bbb0 改名造成，不能归到本卡字段改动；待 #731（RoleSystem apply FATAL 修复后）复测。

## 5. 未覆盖 / 退回不猜

- `vtable_table_unknown` 2 条（0x56a9c0/0x56ae48）：需 IDB/.rdata 定界，字段不可修。
- `dtor_ambiguous` 1 条（0x420290）：现注解 RoleSystem ctor，与 ??1 链矛盾，需反汇编定谳。
- `free_alias` 1 条（0x43de40）：decomp 路由为 `JusticeBookUI::HideAll_3DE40` 成员，free 名无定义，属身份归属。
- 机制阻断：rsite `exp` 来自 `function_identity.json`，annotation 改名不改它 ⇒ 需要「目标有注解名」回退或 export 写 identity 名（写域外）。

## 5. 未覆盖

- table_unknown 2 条、dtor_ambiguous 1 条、free_alias 1 条按卡面「失败写回工单、退回不猜」记 blocked，未改数据。
