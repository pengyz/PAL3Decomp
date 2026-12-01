# 7 条 FROZEN「真双注」定性（只读）

任务：#272（tsk_01M8S7BKW8WHKYTZ1KDCQH），写域仅本文件；未改 `data/annotations/**`、未跑 pipeline。

## 0. 口径

- 对象：当前 `check_annotations` 尾部 **FROZEN: skip_functions[...] … 真双注** 的 7 条（不是基线文件里的 16 条——基线 `data/status/check_baseline_errors.json` 里同文案有 16 条，其中 9 条因 structs 侧条目已被删/改名不再触发，现场只报 7 条）。
- 复现：`python3 pipeline/check_annotations.py 2>/dev/null | grep -c '真双注'` = **7**。
- 三处指：①skip 侧 = `data/annotations/decompile_plan/{entity_decisions,external_exclusions}.json` 中 `decision="exclude"` 的行（`skip_functions.json` 已退役，skip 视图由 plan 生成）；②structs 侧 = `data/annotations/structs/*.json` 的 `methods` 条目；③functions 侧 = `data/annotations/functions.json`（脚本按地址查，7 条全部没命中）。
- 「真双注」= 两侧都表达**定义意图**（struct 条目有体/有 A 级调用目标、或 plan 侧只是历史启发式排除）；「声明收编形」= skip 侧保留只是给结构体登记面收个名字、体是编译器产物（thunk/纯 vptr 写等），应在 plan 标 `reason="declaration_only"`。

## 1. 七条清单

| # | 地址 | 现名（struct 侧） | 出现在哪几处 | 性质判定 | 建议处置 |
|---|---|---|---|---|---|
| 1 | `0x00411ba0` | `~PalScriptBlendTimer`（`complete_dtor`） | structs `PalScriptBlendTimer.json`；plan `reason="empty_stub"` | **真双注**：体 `c7 01 c0 a9 56 00 c3` = 写 vptr `0x56a9c0` 后 `ret`，是完整 dtor 体，不是空 stub；plan 的 `empty_stub` 是旧 skip 名册启发式 | 删 plan 行（`0x00411ba0`） |
| 2 | `0x004431b0` | `~CCBPanelSlot`（slot5 删除式） | structs `CCBPanelSlot.json`；plan `reason="compiler_thunk"` | **真双注**：体 `56 8b f1 e8 18 00 00 00 f6 44 24 08 01` = deleting dtor（call 0x4431d0 + flag test + delete）；struct 侧 `flags=["dtor","deleting"]`、`params:[int flags]`、`verified` | 删 plan 行（`0x004431b0`） |
| 3 | `0x004506c0` | `~UICaption_450370`（adjustor） | structs `UICaption.json`；plan `reason="compiler_thunk"` | **声明收编形**：体 `83 e9 48 e9 a8 fc ff ff` = `sub ecx,0x48; jmp 0x450370`，纯 adjustor thunk，无自有定义 | plan `reason`/`skip_payload.reason` 改 `declaration_only`，`decision="exclude"` 不动 |
| 4 | `0x004c5d70` | `~CEffectSystem` | structs `CEffectSystem.json`；plan `reason="between_std_methods"` | **真双注**：体 `c7 01 24 f8 56 00 e9 65 00 00 00` = 写 vptr `0x56f824` + tail-jmp 0x4c5de0（删除式路径）；plan 的 between_std_methods 是旧 skip 名册启发式 | 删 plan 行（`0x004c5d70`） |
| 5 | `0x0053c2b0` | `~CPK`（deleting） | structs `CPK.json`；plan `reason="compiler_thunk"`（skip_payload 里带「S2回滚…CPK案整体错判」长注） | **真双注（归属相反，未决）**：体 `56 8b f1 e8 18 00 00 00 f6 44 24 08 01` 是 deleting 形；struct 侧五面闭合（vtable 0x570A04）称 ~CPK，plan 侧注称「本对 dtor=内嵌 CPK 成员的未知 PAL3 本地类」——两侧对「谁是类主」矛盾 | 保留 struct 条目、删 plan 行；**归属冲突单列给 lead/另案**，不在本卡裁 |
| 6 | `0x0053d3f0` | `~CScreenModeNode` | structs `CScreenModeNode.json`；plan `reason="between_std_methods"` | **真双注**：体 `6a ff 68 a9 8d 56 00 64 a1 …` = 带 SEH 的完整 dtor；plan 旧启发式排除 | 删 plan 行（`0x0053d3f0`） |
| 7 | `0x00541e40` | `~UICursor`（deleting） | structs `UICursor.json`；plan `reason="crt_runtime"`（payload 注「声明收编形」） | **真双注**：体 `56 8b f1 e8 bb ff ff ff f6 44 24 08 01` = deleting dtor（call 0x541e03 + flag test）；plan 旧分类 crt_runtime 是早期 `std_logic_error_vf0_logic_error` 误名遗留，struct 侧 28B 体已是 A 级 | 删 plan 行（`0x00541e40`）；struct 条目 `source` 里「本条=声明收编形」一句应同步更正（本卡不改，列 follow-up） |

汇总：**真双注 6 条（#1/#2/#4/#5/#6/#7）+ 声明收编形 1 条（#3）= 7**。

## 2. plan 字段合法取值

`reason` 当前全库出现 23 种（`python3 - <<'EOF'` 统计 `decompile_plan/*.json`）：`crt_runtime` 884、`compiler_thunk` 223、`between_std_methods` 161、`declaration_only` 149、`thunk` 132、`trivial_accessor` 121、`NON_GAME_DOMAIN` 121、`compiler_generated_nop` 89、`compiler_generated_init` 62、`compiler_float_init_stub` 51、`compiler_global_init_stub` 51、`crt_init` 39、`COMPILER_PRODUCT` 34、`non_real_function_auto_gen_name` 4、`std_library` 4、`stl_internal` 2、`empty_stub` 2、`phantom_instruction_boundary` 1、`trivial_global_stub` 1、`gbVFileSystem_external_class` 1、`misattributed in struct, removed` 1、`thiscall_abi_verified` 1、`crt_builtin` 1。

处置用的两个值：
- 声明收编形：`reason="declaration_only"`（合法，全库 149 行在用），`skip_payload.reason` 同值；`decision` 保持 `"exclude"`。
- 真双注：**删除该 plan 行**（不是改 reason）——行不存在即不排除，函数按 struct 条目发射。

`skip_reason`（人话备注）不参与判定，本次不动。

## 3. 逐条机检命令

```bash
# 出现处（structs）
grep -n '"0x00411ba0"' data/annotations/structs/PalScriptBlendTimer.json
grep -n '"0x004431b0"' data/annotations/structs/CCBPanelSlot.json
grep -n '"0x004506c0"' data/annotations/structs/UICaption.json
grep -n '"0x004c5d70"' data/annotations/structs/CEffectSystem.json
grep -n '"0x0053c2b0"' data/annotations/structs/CPK.json
grep -n '"0x0053d3f0"' data/annotations/structs/CScreenModeNode.json
grep -n '"0x00541e40"' data/annotations/structs/UICursor.json

# 出现处（plan 侧）
grep -n '"0x00411ba0"\|"0x004431b0"\|"0x004506c0"\|"0x004c5d70"\|"0x0053c2b0"\|"0x0053d3f0"\|"0x00541e40"' data/annotations/decompile_plan/entity_decisions.json data/annotations/decompile_plan/external_exclusions.json

# functions 侧（应为 0）
grep -c '"0x00411ba0"\|"0x004431b0"\|"0x004506c0"\|"0x004c5d70"\|"0x0053c2b0"\|"0x0053d3f0"\|"0x00541e40"' data/annotations/functions.json

# 体形（前 12 字节）
for a in 411ba0 4431b0 4506c0 4c5d70 53c2b0 53d3f0 541e40; do echo "== $a"; objdump -d --start-address=0x$a --stop-address=0x$((0x$a+12)) original/PAL3.exe | sed -n '8,12p'; done
```

## 4. 边界

- 只读：未改 annotations、未跑 apply/export/codegen/probe/match。
- #5 的归属冲突（~CPK vs 未知内嵌 CPK 类）不裁，单列给 lead。
- #7 struct 条目 `source` 里「声明收编形」措辞与二进制体矛盾，列 follow-up（本卡不改）。
