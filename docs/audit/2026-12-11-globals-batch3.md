# globals 第三批：`.rdata` 62 条去 forced + never_emitted 21 条去向

生成时间：2026-12-12T04:39:53；只读核验 + 写域内 `globals.json`/`literal_pool.json`（本卡最终未改 `literal_pool.json`）。

## 0. 结论

- `.rdata` 62 条：**50 条池化保留**（literal_pool 已由 #676 收录同址字面量，本卡撤销 globals 注解以解 `POOL-GLOBAL-MUTEX`，字面量归池；forced 合成仍在）、**12 条 table_base_ref 保留下沉**（stride/limit 未证，改标量会破坏数组语义）。`pool_migrated_candidate` **50/62**；`forced_reduced` **0**（forced 仍 156/62），保留下沉 33（12 table +21 never_emitted）。
- `never_emitted_21`：21 条全部**保留下沉**，无一条可安全落地；blocked 层=entry 10 / signature 4 / plan 3 / icf 2 / export 1 / codegen 1。
- 门禁：`check_annotations --no-write` = **0 new errors, 8 warnings PASS**；同轮 `probe s2` = **231/231 ok, fail_own 0, error sum 0**（`data/status/probe_census.json` generated_at `2026-12-12T03:59:18`）。
- `globals.cpp` 定义数：before **2854**（2026-12-12T03:14:00 本卡开工首读）/ after **2854**（2026-12-12T05:33:00；文件 mtime 05:05:46 由共享树 codegen 重写，按同口径 grep）。本卡只撤销 50 条注解、未新增全局名，定义数不增。**本卡写域内无法去 forced**：forced 来自 `_decomp_derived_header_facts.json` + IDB `_globals`，`globals.json` 没有这个权限；本卡交付 62 条处置、21 条去向与池/全局互斥实测，彻底停合成由 #684 生成器卡负责。

## 1. 人口与判据

| 输入 | 读数 |
|---|---|
| `forced_globals_frozen.json` | 156 条；`.rdata` **62**（`.data` 94） |
| `never_emitted_21.json` | 21 条；landable 0，blocked 21 |
| #665 `rdata_pseudo_names.json` | 62 = `misc_const` 50 + `table_base_ref` 12 |
| `literal_pool.json` 同址 | **62/62** 有键（#676 后）；其中 12 条表基址的池条目是 `DWORD` 标量，不含数组 stride/limit |
| #670 `rdata_nonconst_triage.json` | 55 条与 62 名字 **0 交集**（口径不同，不混用） |

判据：池优先（`POOL-GLOBAL-MUTEX`）> table stride 未证不改标量 > never_emitted 无入口不补体。62 条逐条证据来自 `rdata_pseudo_names.json`；21 条来自 `never_emitted_21.json`。

## 2. `.rdata` 62 条逐条去向

| # | name | VA | #665 类 | 处置 | 证据/原因 |
|---:|---|---|---|---|---|
| 1 | `dword_56A898` | 0x0056A898 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=3 |
| 2 | `dword_56B294` | 0x0056B294 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; sub_456C20_00456c20.json:48 |
| 3 | `dword_56B3C8` | 0x0056B3C8 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; SaleUI_InitCombatUIint_0045b990.json:455 |
| 4 | `dword_56B4DC` | 0x0056B4DC | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 5 | `dword_56B4F0` | 0x0056B4F0 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 6 | `dword_56B540` | 0x0056B540 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 7 | `dword_56B554` | 0x0056B554 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 8 | `dword_56B568` | 0x0056B568 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 9 | `dword_56B57C` | 0x0056B57C | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 10 | `dword_56B590` | 0x0056B590 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 11 | `dword_56B5A4` | 0x0056B5A4 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 12 | `dword_56B5B8` | 0x0056B5B8 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=2 |
| 13 | `dword_56B608` | 0x0056B608 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; PropUI_InitPlayerListint_0046df40.json:344 |
| 14 | `dword_56B6F0` | 0x0056B6F0 | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=6 |
| 15 | `dword_56B77C` | 0x0056B77C | table_base_ref | 保留下沉 | table_base_ref；池内是 DWORD 标量、无 stride/limit 语义，改标量会破坏数组语义；保留 forced 待表长度证据 #665 kind=table_base_ref; table_note=stride_unproven; refs=3 |
| 16 | `dword_56D5F0` | 0x0056D5F0 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=4; MainPropUI_HandleKeyInputvoid_004970b0.json:20 |
| 17 | `dword_56E148` | 0x0056E148 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=6; EquipUI_NavigateSlotsvoid_0049ff90.json:23 |
| 18 | `dword_56FE98` | 0x0056FE98 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; CCBStage_RunActiveTaskgbMatrixStack_00509b90.json:105 |
| 19 | `flt_56A610` | 0x0056A610 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=17; CCBStage_ResetAllvoid_00503020.json:220 |
| 20 | `flt_56A63C` | 0x0056A63C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=6; RoleSystem_PathFollowUpdatevoid_00413cd0.json:43 |
| 21 | `flt_56A644` | 0x0056A644 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=7; RoleSystem_AdvanceToTargetdouble_00413850.json:231 |
| 22 | `flt_56A648` | 0x0056A648 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; RoleSystem_ApplyMoveStepdouble_int_float_char_00411e00.json:34 |
| 23 | `flt_56A64C` | 0x0056A64C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=5; CCBStage_ResetAllvoid_00503020.json:264 |
| 24 | `flt_56A658` | 0x0056A658 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptVM_ExecuteBlockvoid_00424c20.json:1602 |
| 25 | `flt_56A65C` | 0x0056A65C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; PAL3_Updatefloat_004055d0.json:286 |
| 26 | `flt_56A668` | 0x0056A668 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; PAL3_Updatefloat_004055d0.json:320 |
| 27 | `flt_56A6C0` | 0x0056A6C0 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; PAL3_Updatefloat_004055d0.json:237 |
| 28 | `flt_56A6C8` | 0x0056A6C8 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=2; ScriptVM_ExecuteBlockvoid_00424c20.json:452 |
| 29 | `flt_56A744` | 0x0056A744 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptVM_ExecuteBlockvoid_00424c20.json:1623 |
| 30 | `flt_56A768` | 0x0056A768 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=3; RoleSystem_AdvanceToTargetdouble_00413850.json:72 |
| 31 | `flt_56A774` | 0x0056A774 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptVM_ExecuteBlockvoid_00424c20.json:1492 |
| 32 | `flt_56A77C` | 0x0056A77C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=2; CCBStage_ResetAllvoid_00503020.json:137 |
| 33 | `flt_56A984` | 0x0056A984 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=4; RoleSystem_AdvanceToTargetdouble_00413850.json:56 |
| 34 | `flt_56A99C` | 0x0056A99C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=6; UIScene_RenderVertexPoolvoid_00419c20.json:39 |
| 35 | `flt_56A9D0` | 0x0056A9D0 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptSystem_UpdateTimersfloat_00411f60.json:138 |
| 36 | `flt_56A9D4` | 0x0056A9D4 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptSystem_UpdateTimersfloat_00411f60.json:99 |
| 37 | `flt_56A9F0` | 0x0056A9F0 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=2; ScriptVM_ExecuteBlockvoid_00424c20.json:199 |
| 38 | `flt_56A9F4` | 0x0056A9F4 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=3; RoleSystem_AdvanceToTargetdouble_00413850.json:243 |
| 39 | `flt_56A9F8` | 0x0056A9F8 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=3; RoleSystem_AdvanceToTargetdouble_00413850.json:222 |
| 40 | `flt_56A9FC` | 0x0056A9FC | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; RoleSystem_PathFollowUpdatevoid_00413cd0.json:170 |
| 41 | `flt_56AA00` | 0x0056AA00 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; RoleSystem_PathFollowUpdatevoid_00413cd0.json:127 |
| 42 | `flt_56AA04` | 0x0056AA04 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=3; RoleSystem_PathFollowUpdatevoid_00413cd0.json:42 |
| 43 | `flt_56AA08` | 0x0056AA08 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=3; RoleSystem_PathFollowUpdatevoid_00413cd0.json:35 |
| 44 | `flt_56AA24` | 0x0056AA24 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptVM_ExecuteBlockvoid_00424c20.json:489 |
| 45 | `flt_56AA3C` | 0x0056AA3C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=2; ScriptVM_ExecuteBlockvoid_00424c20.json:313 |
| 46 | `flt_56AA54` | 0x0056AA54 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptVM_ExecuteBlockvoid_00424c20.json:982 |
| 47 | `flt_56AA5C` | 0x0056AA5C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; UIScene_RenderVertexPoolvoid_00419c20.json:158 |
| 48 | `flt_56AB10` | 0x0056AB10 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=9; ScriptVM_ExecuteBlockvoid_00424c20.json:451 |
| 49 | `flt_56AB20` | 0x0056AB20 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=2; ScriptVM_ExecuteBlockvoid_00424c20.json:187 |
| 50 | `flt_56AB24` | 0x0056AB24 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=6; ScriptVM_ExecuteBlockvoid_00424c20.json:701 |
| 51 | `flt_56AB40` | 0x0056AB40 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=3; ScriptVM_ExecuteBlockvoid_00424c20.json:1267 |
| 52 | `flt_56AB44` | 0x0056AB44 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptVM_ExecuteBlockvoid_00424c20.json:2006 |
| 53 | `flt_56AB48` | 0x0056AB48 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; ScriptVM_ExecuteBlockvoid_00424c20.json:1560 |
| 54 | `flt_56AB4C` | 0x0056AB4C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=3; ScriptVM_ExecuteBlockvoid_00424c20.json:217 |
| 55 | `dword_56AEE8` | 0x0056AEE8 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; CCBUIPanel_OnMessageint_uint_int_0044a540.json:27 |
| 56 | `flt_56B5E8` | 0x0056B5E8 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; CCBStage_TaskResolveActionint_00500d50.json:78 |
| 57 | `dword_56B884` | 0x0056B884 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=2; UITitle_YXXX_Initvoid_0047de40.json:38 |
| 58 | `dword_570324` | 0x00570324 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; CCBSkillWindow_Createint_int_0051c330.json:65 |
| 59 | `dword_573800` | 0x00573800 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; GRPinput_CreateHINSTANCE_int_int_004020e0.json:31 |
| 60 | `dword_573810` | 0x00573810 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; GRPinput_CreateHINSTANCE_int_int_004020e0.json:12 |
| 61 | `dword_573A5C` | 0x00573A5C | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; GRPinput_CreateHINSTANCE_int_int_004020e0.json:37 |
| 62 | `dword_573C64` | 0x00573C64 | misc_const | 池接管（forced 未减） | literal_pool 已由 #676 收录同址字面量；POOL-GLOBAL-MUTEX 要求字面量归池，本卡撤销 globals 注解，避免同址双写 #665 kind=misc_const; refs=1; GRPinput_CreateHINSTANCE_int_int_004020e0.json:18 |

## 3. never_emitted 21 条去向

| # | name | VA | blocked 层 | 处置 | 原因 |
|---:|---|---|---|---|---|
| 1 | `??0UIWnd@@QAE@XZ` | 0x004D4A28 | entry | 保留下沉 | function_identity：0x4D4A28 不是入口，是 CEffShock 0x4D49F0 +0x38（size 186）体内 |
| 2 | `?Update@UICursor@@QAEXXZ` | 0x00535120 | icf | 保留下沉 | 同址两个 link 符号；canonical Update 为 `?Update@UICursor@@QAEHN@Z`（double），decomp UICursor_Updatedouble_00535120 |
| 3 | `??1PalScriptWaitObj@@UAE@XZ` | 0x0044DEF0 | entry | 保留下沉 | 0x44DEF0 是 0x44DEEC `call ds:0x56A14C` 的第 4 个字节（0x56），非指令边界/非入口 |
| 4 | `?BBB0@UIFrameWnd@@QAEXXZ` | 0x0043BBB0 | export | 保留下沉 | 入口有体形 `mov [ecx],0x56ACB8; jmp 0x445B40`；当前无 decomp 文件（triage=relocate 但实际导出缺），methods 0x43BBB0 已存在 |
| 5 | `??0UIButton@@QAE@XZ` | 0x004B74C4 | entry | 保留下沉 | 位于 UI3DModelNode ctor 0x4B74A0 +0x24（size 67）体内 |
| 6 | `??0UISceneMap@@QAE@XZ` | 0x004ED894 | entry | 保留下沉 | 位于 CCBRoleState 0x4ED870 +0x24（size 77）体内 |
| 7 | `??0UICoverFrm@@QAE@XZ` | 0x004DD004 | entry | 保留下沉 | 位于 CCBRoleState 0x4DCF80 +0x84（size 889）体内 |
| 8 | `?Update@CEffModel@@UAEHH@Z` | 0x004D0BD0 | signature | 保留下沉 | 有 decomp `CEffModel_UpdateDurationint_004d0bd0`，但 methods name=`UpdateDuration`、sig=`void(int)`；link 期望 `Update(int)` 返回 int |
| 9 | `??0JusticeBookUI@@QAE@XZ` | 0x005407B4 | entry | 保留下沉 | 位于 TextureLibDataBase 0x5407A0 +0x14（size 311）体内 |
| 10 | `?Create@CCBUICtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 0x0051B670 | signature | 保留下沉 | 有 decomp `CCBUICtrl_CreateButtonsint_0051b670`，methods name=`CreateButtons` 仅 1 个 int 参数；link 期望 `Create(int,tagRECT*,UIWnd*)` |
| 11 | `?_nearby_452570@UITitle_BBTY@@QAEXXZ` | 0x00452570 | plan | 保留下沉 | 入口 0x452570 size 15：全局浮点初始化桩（fld 0x56B1B8/fadd/fstp 0xDC25B8/ret）；plan exclude/declaration_only/compiler_global_init_stub |
| 12 | `??0UILoadingFrm@@QAE@XZ` | 0x004E99D4 | entry | 保留下沉 | 位于 CCBStageCam 0x4E9950 +0x84（size 287）体内 |
| 13 | `?Update@UICursor@@QAEHN@Z` | 0x00535120 | icf | 保留下沉 | 同址两个 link 符号；canonical 已存在，decomp UICursor_Updatedouble_00535120 |
| 14 | `??0UITitle_ArcSave@@QAE@XZ` | 0x004F0644 | entry | 保留下沉 | 位于 CCBRoleState 0x4F0640 +0x4（size 116）体内 |
| 15 | `??0UISceneFrm@@QAE@XZ` | 0x004ED514 | entry | 保留下沉 | 位于 CCBRoleState 0x4ED250 +0x2C4（size 1069）体内 |
| 16 | `?Create@UIPushButton@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 0x004426B0 | signature | 保留下沉 | 有 decomp `UIPushButton_CreateFromTemplatevoid_int_004426b0`，methods name=`CreateFromTemplate` 2 参；link 期望 `Create(int,tagRECT*,UIWnd*)` |
| 17 | `?_init_4530c0@SceneObj@@QAEXPBD@Z` | 0x004530C0 | plan | 保留下沉 | 入口 0x4530C0 size 289；methods 已有 `_init_4530c0`；plan exclude/declaration_only/awaiting_signature |
| 18 | `?Create@gbBinkVideo@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 0x0053C440 | signature | 保留下沉 | 有 decomp `gbBinkVideo_CreateDeviceint_int_int_int_0053c440`，methods name=`CreateDevice` 4 个 int；link 期望 `Create(int,tagRECT*,UIWnd*)` |
| 19 | `??0EquipUI@@QAE@XZ` | 0x00507824 | entry | 保留下沉 | 0x507824 是 0x50781E `mov dword [esp+0x48],0` 的立即数字节（+6），非指令边界 |
| 20 | `?InitChildPanels@RenderTarget@@QAEHXZ` | 0x004867F0 | plan | 保留下沉 | 入口 0x4867F0 size 1262；体写 vtable 0x56C590、+0xC75C 子对象、+0xD1C 40×0x4A8 数组，远超 RenderTarget binary_size=200；plan exclude/COMPILER_PRODUCT |
| 21 | `??1RenderTarget3@@UAE@XZ` | 0x004B6C80 | codegen | 保留下沉 | 入口 0x4B6C80 有 methods `~RenderTarget3` 与头声明，但 pal3/src/Render/RenderTarget3.cpp 无定义（当前 grep 0） |

21 条不硬补定义：entry 层 10 条是函数中段/无独立入口，补定义只会制造假函数；signature/plan 层需先有真实签名或 plan 决策；icf/export/codegen 层是生成器产物，不是注解可改。

## 4. 验证与读数

| 项 | 结果 | 证据 |
|---|---|---|
| annotation check | **0 new errors, 8 warnings PASS** | `python3 pipeline/cli.py check` 最终行 |
| S2 | **231/231 ok，fail_own 0，sum 0** | `data/status/probe_census.json` `generated_at=2026-12-12T03:59:18` |
| globals.cpp 定义数 | before **2854**（03:14:00）/ after **2854**（05:33:00） | `grep -cE "^[A-Za-z_].* = " pal3/src/globals.cpp`（两时刻同口径） |
| codegen all | RC=1，原因是回归门 `CPKTableU.h` vanished + probe 子进程；不是编译错误 | `/tmp` 日志与回归输出 |

> `codegen all` 的 RC1 与 `S2 231/231` 不矛盾：回归门拿旧 baseline 对比，`CPKTableU.h` 从 census 蒸发被判回归；本卡没有新增编译失败。

## 5. 池/全局互斥（本卡实测，留给下一位）

lead seq10 实测：50 条 `.rdata` 注解与 `literal_pool.json` 同址，`check` 报 `POOL-GLOBAL-MUTEX` 50 条：

```text
ERROR: POOL-GLOBAL-MUTEX: 0x0056a610 同时存在于 literal_pool.json 和 globals.json——字面量不是全局变量, 互斥
```

处置：50 条从 `globals.json` 撤销，字面量归 `literal_pool.json`；12 条 table_base_ref 保留 globals 条目不动。撤销后 check 恢复 PASS。

## 6. 复跑命令

```bash
# 1) 检查互斥与新增错误（只读）
python3 pipeline/cli.py check

# 2) 读 S2 读数（只读；看 generated_at 与 sum）
python3 - <<'PY'
import json; d=json.load(open('data/status/probe_census.json')); s=d['s2']; print(d['generated_at'], s['total'], s['ok'], s['fail_own'], sum(len(r['errors']) for r in s['results']))
PY

# 3) 数 globals.cpp 定义
grep -cE '^[A-Za-z_].*[[:space:]]=[[:space:]]' pal3/src/globals.cpp
```

## 7. 剩余与风险

- 50 条池化条目的 **forced 合成**仍存在于 `forced_globals_frozen.json`/生成器路径；本卡 `forced_reduced=0`，只把 50 条记为 `pool_migrated_candidate` 并撤销 globals 注解以解互斥；彻底停合成需生成器/IDB 卡。
- 12 条 table_base_ref 仍缺 stride/limit，不能改标量；等 `#667` 式表证据。
- 21 条 never_emitted 全部 blocked；任何“补定义”必须先有入口/签名/plan 证据。

