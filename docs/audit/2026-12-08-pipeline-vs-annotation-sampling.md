# 管线特化项 vs annotation：20 条抽样反证（#577，只读）

**口径**：从 #576《管线全量审计》的 §1 重复实现（18 组）、§2 硬编码（26 组）、§3 生成端改写（15 处）三族中抽 20 条，逐条回答：annotation 到底能不能表达？结论只用四选一：**A 可迁注解 / P 可迁 plan / L 只能留管线 / N 无证据**。
**边界**：本卡只新增本文档；`pipeline/**`、`data/annotations/**`、`asm/**` 零持久改动。文中两条实测都在临时改动后还原，`git status` 复核见 §6。
**证据等级**：A=指令/数据直证；B=反编译文本/两态；C=仅代码路径。下表“二进制/Hex-Rays 证据”列给最短可复核指针，不把 #576 的二手结论当新证据。

## §1 抽样来源与覆盖族

| 族 | 抽样条数 | 来源 |
|---|---|---|
| 生成端改写（§3） | 10 | P-A9、sig fallback、幻影 ctor、stale lvar、stage3 lvar 去重、GLOB_ARRAY_FIX、C2440 cast、572 PMF、531 显式 this、561 位型桶 |
| 硬编码表/常量（§2） | 7 | `_KNOWN_DECL`、`CLASS_DIRS`、`_C2664_RULES`、`_CRT_ARG_TYPES`、`ROUTED_BATCH0_NAMES`、`_PTR_RETURN_FUNCS`、`_MACRO_CONFLICT_NAMES`、地址区间（合计 8 项，其中地址区间与 `_MACRO...` 同族合并计 7 行） |
| 重复实现（§1） | 3 | globals 双源合并、`_PmfToInt`/`_PMF_HELPER` 双文本、`_fix_typed_fnptr_calls`/`_C2664_RULES` 双规则（第 3 项与硬编码 `_C2664_RULES` 共用一行证据，按族各计一次覆盖） |

总计 **20 行**；A=3、P=2、L=15、N=0。没有把“查不到”写成 N：抽样项都能找到代码路径，只是其中 15 条的决策信息不在 annotation schema 内。

## §2 20 条四选一结论

| # | 族/位置 | 生成端行为 | 二进制/Hex-Rays 证据（最短指针） | 结论 | 落点/责任 |
|---|---|---|---|---|---|
| 1 | §3.1 `pipeline/gen/stages/emit_headers.py:5670` P-A9 | 所有 `char[N]` → `char[]` | `globals.json` `0x0174d330` 类型 `char[370720]`；`include/pal3/gen/globals.h:984` 当前 `extern char g_EffTable[370720]`；decomp `CCBCamControl_GetData_B720int_004eb720.json` 有 `g_EffTable[280*EffByID]` | **A**（非字面量数组；字面量例外见 §3.1） | `globals.json` 的数组类型；`sizeof_user` 目前无字段，需 schema 扩展 |
| 2 | §3.2 `emit_headers.py:3677` #571 sig fallback | `sig_inferred` 时改用 decomp 签名 | `CEffModel.json:394-405` 的 `0x004d0c90` 只有空 `sig_model`；`_disasm_cache.txt:266576` `4d0c90: 83 e9 0c sub ecx,0xc`；同址 `jmp 0x4cffb0` | **A** | `CEffModel.json` `methods["0x004d0c90"].sig_model`；真实签名可由 thunk 目标体给出 |
| 3 | §3.3 `emit_headers.py:1534` 幻影 ctor | 不发射“method==cls 且 addr 无真体”的 ctor | `??0UIWnd` 未解析 985→974（#566 两态）；`_phantom_ctor_should_skip` 只读 `bodies_norm`，不读 annotation | **L** | “无体”是 decomp/二进制事实；annotation 的 `declaration_only` 表达“角色”，不表达“无体” |
| 4 | §3.4 `stage5_fixup.py:2245` stale lvar | 指针局部被当整型用时改写 | SaleUI 35→3（#408）；改写对象是 Hex-Rays 局部声明 `int vN`，annotation 无局部变量层 | **L** | decomp 局部类型；annotation 不建模函数内 lvar |
| 5 | §3.5 `stage3_cleanup.py:1785 dedupe_lvar_decls` | 同名 lvar 保末条类型 | PAL3.cpp char 槽 C2440→翻（#571）；Hex-Rays 同栈槽多 lvar_t | **L** | 同上；属 decomp 矛盾消解 |
| 6 | §3.6 `emit_headers.py:5275` `_GLOB_ARRAY_FIX` | 用 annotation 尺寸覆盖 `char[]` | `globals.json` 同 #1；#574 已证 `g_EffTable[370720]` 修复 `sizeof` C2070 | **A**（已由 annotation 驱动） | 已在 `globals.json`；只需 P-A9 停止反向无界化 |
| 7 | §3.7 `stage5_fixup.py:2587` C2440 casts | 按目标类型补 `(T)` | RoleSystem/CCBStage 大量 C2440 被 cast 消；同规则曾误伤 `*(int)v2` C2100（#429） | **L** | 调用点/赋值点的“补 cast 意图”不在 Hex-Rays 输出，也不在 annotation（annotation 只给声明类型） |
| 8 | §3.8 `stage5_fixup.py:4758` #572 重载 PMF | 给 `_PmfToInt(&Cls::Name)` 先 cast | C2914→C2440（MSVC6 拒 thiscall cast）；默认关 | **L** | 重载选择是表达式层；annotation sig_model 无法指定“选哪个重载” |
| 9 | §3.9 `stage5_fixup.py:4790` #531 显式 this | `Cls::M(ptr,...)` → `ptr->Cls::M(...)` | 修 135 条中部分；AST 分支曾误伤 7 条（已回退） | **L** | 首参是否 this 是调用形；annotation 无调用点层 |
| 10 | §3.10 `stage5_fixup.py:5056` 561 位型桶 | 指针/int 比较补 cast | ok205→212 分族；`+4*i` 形态被 Human 否决（改 `array[i]`） | **L** | 位型中转是表达式层；成员真类型应由 annotation 修正，而不是批量 cast |
| 11 | §2.7 `pipeline/check_annotations.py:1735` `_KNOWN_DECL` | 白名单跳过“名字+地址”校验 | 8 条：AStarPathFinder 0x401030、PalScriptAnimTimer 0x438e90、PalScriptBlendTimer 0x434d50、UI3DModelNode 0x4b74f0、ScreenEffectNode 0x4b7cc0、CEffCylinder 0x4c3db0、ScreenEffectMgr 0x4be060、GRPinput 0x402bd0；T1 实测清空后 check 逐字不变 | **L**（应删，不是迁移） | 死规则；8 条 `declaration_only` 已在 methods 层，白名单无独立信息 |
| 12 | §2.1 `pipeline/gen/stages/collect.py:21` `CLASS_DIRS` | 类→目录（104 键） | 无二进制对应；目录是工程组织，不是二进制事实 | **P** | `domain_plan`/schema `dir` 字段；代码侧 `get_class_dir()` 单点消费 |
| 13 | §2.3 `stage5_fixup.py:2358` `_C2664_RULES` | 19 条实参类型表 | 调用点形如 `BinkSetVolume((int)(unsigned long)(...))`（`pal3/src/Misc/gbBinkVideo.cpp:2635`）；Hex-Rays 不输出“这里需要 cast” | **L** | 实参 cast 是调用点决策；annotation 的 `sig_model` 只能给形参类型，不能给调用点实参形 |
| 14 | §2.4 `stage4_substitution.py:2087` `_CRT_ARG_TYPES` | CRT 实参按表 cast（13 键，2 死） | `MessageBoxW`/`_mbschr` 死键；CRT 原型不在游戏 annotation | **L** | 平台/CRT 层；与游戏二进制无关 |
| 15 | §2.6 `pipeline/gen/reattrib.py:44` `ROUTED_BATCH0_NAMES` | 路由名单（28+2，5 死） | 名字路由是 plan 决策；二进制只给地址/调用关系 | **P** | `entity_decisions`/plan；不是 annotation 的 struct 字段 |
| 16 | §2.2 `stage5_fixup.py:813` `_PTR_RETURN_FUNCS` | 4 个返回指针的函数名 | `operator new`、`GetDlgItem`、`malloc`、`calloc` 的原型是签名/平台事实 | **L** | 与签名表同源；annotation 表达“签名”，不表达“补偿 pass 名单” |
| 17 | §2.5 `emit_headers.py:66` `_MACRO_CONFLICT_NAMES` | 10 个平台宏冲突名（1 在用） | 宏名是编译环境，不是 PAL3 二进制语义 | **L** | 平台层；不应写进游戏 annotation |
| 18 | §2.9/2.10 `export_full.py:132-136`、`data.py:989-992` 地址区间 | TEXT/RDATA 起止与 RDATA 区间 | PE section 常量；随 exe 变 | **L** | 平台/PE 层 |
| 19 | §1.1/1.12 `data.py:281 merge_globals` ↔ `emit_headers.py:6085 generate_globals_cpp` | 同一 globals 双源合并/初值解析 | 两边曾对 `[]`/字符串/别名分叉出 C2117（#574）；二进制只有一个初值 | **L** | 代码结构重复；应合并为一个读点，不是 annotation 字段 |
| 20 | §1.2 `emit_headers.py:5826` 内联 `_PmfToInt` ↔ `stage5_fixup.py:1680 _PMF_HELPER` | 同一 union 位型 helper 两份文本 | 两份模板签名漂移会 C2556；二进制只有一份 ABI | **L** | 代码文本层；应单点定义 |

## §3 A 类落点与证据

### 3.1 P-A9（#1）
- 落点：`data/annotations/globals.json` `0x0174d330` 的 `type`（当前 `char[370720]`）。
- 当前效果：`include/pal3/gen/globals.h:984` 为 `extern char g_EffTable[370720]`，说明非字面量数组已由 annotation 尺寸驱动；#574 的 C2070 两态（有界修 `sizeof`、无界则 C2070）是同一落点的 A/B 证据。
- 仍需管线：字符串字面量（`byte_583A1C[]=" %s"`）不能加界，否则 C2117；这部分是“字面量 vs 数组”的判据，不应写进每个 global 条目。**结论边界**：非字面量 A，字面量 L。

### 3.2 sig_inferred（#2）
- 落点：`data/annotations/structs/CEffModel.json` `methods["0x004d0c90"]` 的 `sig_model`。
- 证据：`_disasm_cache.txt:266576` `4d0c90: 83 e9 0c sub ecx,0xc`，下一条 `jmp 0x4cffb0`；`asm/pal3/decomp/CEffModel_Method_0C90_004d0c90.json` 的 `signature` 是 `virtual void(int a1, CEffect *a2, float a3)`（thunk 体 `UpdateFrame((CEffModel *)(v3-12), *(float *)&a1)`，用首槽 float）。thunk 目标 `0x4cffb0` 的形参可由其体给出，annotation 能表达。
- 结论：可迁注解；`sig_inferred` fallback 是“注解缺信息时的兜底”，不是必须保留的独立数据源。

### 3.3 GLOB_ARRAY_FIX（#6）
- 落点同 3.1；已是 annotation 驱动，本文不重复迁移。它的存在反证了“P-A9 必须靠扫树”：扫树只能决定“是否无界化”，尺寸本身在 annotation。

## §4 两条迁移实测（前后读数）

### T1 `_KNOWN_DECL` 8 条清空
- 操作：临时把 `pipeline/check_annotations.py:1735` 的 `_KNOWN_DECL` 集合置空（备份 `/tmp/check577_before.py`），跑 `python3 pipeline/check_annotations.py`，再还原。
- 前：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`（EXIT=0）。
- 后：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`（EXIT=0）。
- 结论：8 条白名单是死规则，删除不改变门禁；它不是 annotation 信息，只是校验豁免。**不能**以此证明“可迁注解”。

### T2 `g_EffTable` 尺寸注解直改
- 操作：临时把 `globals.json` `0x0174d330` 的 `char[370720]` 改为 `char[370721]`，只跑 `python3 pipeline/gen/codegen.py headers`；随后还原 JSON 并重跑 headers。
- 前：`include/pal3/gen/globals.h:984` `extern char g_EffTable[370720]; // 0x174d330`
- 后：同一行仍为 `[370720]`，未变成 `[370721]`。
- 解释：`codegen headers` 的 globals 头消费链是 **IDB export**（`asm/pal3/ida_structs.json`），不是 `globals.json` 直读；annotation 改名/改型必须 `apply→export` 后才进生成树。该读数不是“annotation 不能表达”，而是“迁移必须带 IDB 同步”；#574 在 apply/export 后得到 `g_EffTable[370720]` 并修复 C2070，就是迁移生效的 A/B 对照。临时改动已还原，`git status` 对 `globals.json` 为空。

## §5 反证：Hex-Rays 到底缺哪层信息

| 缺失层 | 涉及抽样 | 为什么 annotation 补不了 | 处理 |
|---|---|---|---|
| 调用点实参形 | #7、#8、#9、#10、#13 | Hex-Rays 输出是表达式树，没有“此处本应 cast/本应 C++ 重载解析”的意图；annotation 只有声明（形参/返回/成员类型） | 留管线规则，或迁 plan 时只存“函数名→形参类型”，不能存调用点 |
| 函数内局部变量 | #4、#5 | annotation 不建模 lvar；同栈槽多类型是 Hex-Rays 的产物 | 留 stage3/stage5 |
| “无函数体” | #3 | annotation methods 条目只有地址/名字/shape，没有 body 存在性；body 在 decomp | 留发射器，名单可用 `declaration_only` 辅助但不替代判据 |
| 工程目录/路由 | #12、#15 | 二进制没有“目录”字段；plan 是工程决策 | 迁 plan/schema，不迁 struct annotation |
| 平台原型/宏/PE 区间 | #14、#17、#18 | 不属于游戏二进制语义；换 exe/CRT 即变 | 留管线常量 |
| 代码文本/双实现 | #19、#20 | 不是数据，是同一职责的两份代码 | 合并代码，不迁数据 |

**分层结论**：annotation 能表达的是“实体的事实”（类型、尺寸、签名、归属、初值）；**不能**表达“表达式层意图”（cast、重载、this 调用）和“工程层组织”（目录、路由名单）。因此本抽样 A=3 都落在实体事实；L=15 都落在表达式/平台/代码层，不是 annotation 设计缺陷。

## §6 门禁与写域

- `python3 pipeline/check_annotations.py` 尾行：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`（EXIT=0；本次临时改动已还原后复跑）。
- 本卡持久写入仅 `docs/audit/2026-12-08-pipeline-vs-annotation-sampling.md`（`??`）；`globals.json`、`check_annotations.py`、`include/pal3/gen/globals.h` 的临时改动均已还原，`git status` 对三者无本卡改动。
- 复核命令：`git status --porcelain`；`python3 pipeline/check_annotations.py 2>&1 | tail -2`；`grep -n 'g_EffTable\[' include/pal3/gen/globals.h`；`sed -n '1735,1745p' pipeline/check_annotations.py`。

## §7 边界与未覆盖

- 只回答“annotation 能不能表达”，不落任何迁移代码；A 类落点只给 schema/JSON 位置，不代替迁移卡。
- 20 条是按 #576 三族分层抽样，不是 59 项全量；`_fix_typed_fnptr_calls` 与 `_C2664_RULES` 共用 #13 行证据，按覆盖族计两次，按独立项只算一次。
- P-A9 的字面量例外、`sizeof_user` 字段设计仍需 lead/Human 拍板；本文只给反证与最小落点。
