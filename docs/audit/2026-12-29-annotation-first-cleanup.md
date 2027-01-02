# 2026-12-29 annotation-first 清理审计

依据用户 m65879/m65882：禁止“按函数名在 stage5 改生成源码”的脏实现；所有类似修复必须
回到 annotation / 通用类型机制，或者作为 A 类 schema 缺口明确登记。

## 已清理（本批）

### 删除的四张函数级表（stage5_fixup.py）

| 表 | 原函数 | 处理 |
|---|---|---|
| `_UNSIGNED_TRUTHY_BY_METHOD` | `_fix_unsigned_truthiness` | 删除；对应测试 `tests/test_unsigned_truthiness_fixup.py` 删除 |
| `_CONST_FOLDED_GLOBALS_BY_METHOD` | `_fix_const_folded_globals` | 删除；对应测试 `tests/test_const_folded_globals_fixup.py` 删除 |
| `_NEAR_MATCH_CONDITIONS_BY_METHOD` | `_fix_near_match_conditions` | 删除；对应测试 `tests/test_near_match_conditions.py` 删除 |
| `_BOOL_RETURN_FORMS_BY_METHOD` | `_fix_bool_return_forms` | 删除；对应测试 `tests/test_bool_return_forms.py` 删除 |

### 删除的 PMF 目标级表（stage5_fixup.py）

- `_PMF_UNSAFE_TARGETS`
- `_PMF_FREE_HELPER_TARGETS`
- `_PMF_MI_LOW4_TARGETS`

PMF 安全判定统一走 annotation catalog：唯一同名方法、非 ctor/dtor、非虚、无
`bases>1` 限制（MI 方法的低 4 字节 PMF 代码地址同样由 `_PmfToInt` union 读取）。
`_PASS_CMD_SITE_TABLE`/`_PASS_CMD_SIGNATURES` 保留：PMF 重载目标信息不在
`annotation_schema.json` 可表达范围内，属 A 类 schema 缺口（当前 14 处 PassCmdToThread）。

### 迁移到 annotation / 通用机制

- `data/annotations/globals.json`：26 个常量全局加 `volatile`（5 个 `const volatile float`，
  21 个 `volatile int`），避免 Hex-Rays 折叠；`pipeline/type_resolver.py` 支持 volatile
  前缀；`pipeline/gen/sig_resolve.py` 对数组起始成员返回 `.field[0]`。
- `pipeline/gen/stages/stage5_fixup.py`：新增通用 `_fix_et_assign`，删除 volatile 全局
  触发的 `_ETn = g_...;` 伪寄存器赋值（`_ETn` 为 `0` 宏；真实 x87 指令在 asm 块）。
- `data/annotations/structs/CCBControlWindow.json`：新增 `0xB0 m_bMainStateFlag`（bool），
  证据 A：`CCBUI::GetMainStateFlag` 0x00518b20 读 `m_pMain+0xB0`；ev_0652。
- `data/annotations/structs/UI3DModelNode.json`：`0x60 m_fRotationAccum` `int→float`，
  证据 A：`0x004b7b60` x87 `fld/fadd [ecx+0x60]/fst/fstp`；ev_0653。

## 验证

- worktree `/tmp/pal3_wt_effectpass`（HEAD `6f97bc010`；Python 3.10）完整 loop：
  S2 **249/249**、errors **0**、link 0；**L1 1492→1445（−47，0 新增）**、
  matched 4406/4726。47 个丢失函数恰为四张被删表处理的函数；match ratchet 保持旧基线，
  归档 detail `data/status/archive/s4_diff_detail_regressed_20261229T155119.json`。
- 通用 PMF 清理后的 `--skip-ida-if-fresh` loop：S2 249/249、errors 0、L1 仍 1445、
  0 新增；codegen 327.2s / probe 269.0s / match 164.9s。
- 相关测试：117 passed, 3 skipped；`python3 pipeline/cli.py check` PASS（0 new errors,
  7 warnings）。
- 主库权威 loop（`pipeline/_logs/cleanup_main_loop.log`）：apply 125.8s / export 509.6s /
  codegen 334.2s / probe 276.6s / codegen-post 8.4s / match 159.8s；S2 **249/249**、
  errors **0**、link 0；L1 **1445**、matched 4406/4726，47 lost / 0 new。match ratchet 保持旧基线
  并归档 `data/status/archive/s4_diff_detail_regressed_20261229T164551.json`；随后显式
  `match --rebaseline "remove per-function stage5 source hacks (4 tables + dead PMF target tables); L1 -47 expected; S2 249/249 errors 0; ev_0654"`
  接受 **L1 1445** 基线（`pipeline/_logs/cleanup_rebaseline.log`，`s4_baseline.json.rebaseline` 已记录），
  `AGENTS.md` 基线行同步为 `--expect-l1 1445`。`[metric]`：L1 bytes 43001 / reloc 12399（28.8%）/
  hidden 8862（20.6% of L1 / 71.5% of reloc）；L1 rate 1445/4155=34.8%。
- 证据：ev_0652（CCBControlWindow 字段）、ev_0653（UI3DModelNode 字段）、ev_0654（清理与 L1 代价）。

## 仍存在的函数级/硬编码债务（全量审计入口）

1. `_PASS_CMD_SITE_TABLE` / `_PASS_CMD_SIGNATURES`：已在 PassCmd 批次迁移为调用者
   annotation `pmf_call_sites`（12 站点，目标类型由 `sig_model` 派生），stage5 不再有
   逐函数表；`_fix_581_overload_and_fnptr` 改为 annotation 驱动 + fail-closed。见
   `data/annotations/CHANGE_LOG.md` 2026-12-29 `_PASS_CMD_*` 节与 ev_0655。
2. `pipeline/gen/fixups/fixups.json`：`c2664_named_calls` 20 条、`ptr_return_funcs` 4 条、
   `dword_member_addr_561` 1 条；均为既有 C 类/未知 proof_status，代码在
   `pipeline/gen/fixups/plugins.py`。
3. `docs/audit/2026-12-09-fixup-audit.md` 记录的 89 个 stage5 fix 函数：
   A 12+4、B 43（该回 annotation）、C 34+20；本批只删除了由上一批新增的四张表，
   其余 B/C 债务仍在，需逐条按 annotation 补齐或显式删除。
4. 注意：`_PASS_CMD_SITE_TABLE` 之外，`fixups.json` 的 C2664 规则会影响大量 partial 函数；
   删除前必须确认 annotation 已承载对应参数/返回类型，否则会引入编译错误。

## 第二批：`_PASS_CMD_*` 迁移（ev_0655）

- 删除 stage5 `_PASS_CMD_SITE_TABLE`/`_PASS_CMD_SIGNATURES`/`_PASS_CMD_QUALIFIED`；改为
  调用者方法 annotation `pmf_call_sites`（10 方法/12 站点）+ 目标 `sig_model` 派生 PMF 类型。
- `_pmf_target_safe` 改为调用者作用域（只有当前 ctx 的 `pmf_call_sites` 命中才允许重载目标）；
  `_pmf_signature_from_entry` fail-closed；`check_annotations` 拒绝未知键/重复 `site_va`。
- 主库权威 loop：apply 108.2s/export 501.9s/codegen 325.5s/probe 276.0s/codegen-post 8.5s/match 167.3s；S2 249/249、errors 0、match EXIT=0、L1 1445、matched 4406/4726；link 五桶全 0；生成源码与迁移前一致。
- 验证：39 tests passed；`cli.py check` PASS；codegen 后 `pal3/src` 无 diff；skip-loop
  S2 249/249、errors 0、L1 1445（与上批一致，0 new），match 仅已知 1492→1445 红。
- 对抗复核 `passcmd-review` 三轮：首轮 PASS + 3 项中风险；按风险硬化后第二轮发现 missing-`varargs` 键 fail-open；修正为 `varargs is not False` 并补测试，第三轮 PASS（缺 varargs/cc/params 均返回 None，合法 sig_model 正确）。已登记低风险遗留：`site_va/kind` 未被 codegen 消费、生产 `ctx.store` 与 `_fix_581` 全局 store 路径潜在不一致、`_fix_line_pmf_compare_bits` 依赖 ctx.store 的既有死路径。

### PMF 重载转换的不可消灭证据（ev_0656，2026-12-29 对抗复核补证）

- `CCBAI::HandlePlayerNormalAttack`（0x004d9130）的 `v4` 是同一寄存器局部变量，分支中分别赋值
  `IsRoleWaitForFlee`（`bool(int)`）、`GetThreadIndex`（`int(unsigned int)`）、`GetSameThreadNum`
  （`int(int)`）、`PassCmdToThread`（两个重载 `bool(int)` / `bool(int, tagCmdData*)`）、
  `PassCmdViaThread`（`bool(int, int)`），最后统一 `(int)v4` 传给 `CreateProtectedObj`。
  单一 PMF lvar 类型无法描述它；decomp 文本也不含每个调用点的目标地址。
- IDA 9.1 TIL probe（idalib，`original/PAL3.exe.i64`）：正确声明语法下
  `bool (*__lv_ann)(int);` 的 `parse_decl` 成功；而
  `bool (__thiscall CCBSystem::*__lv_ann)(int);` / `bool (CCBSystem::*__lv_ann)(int);`
  等 PMF 形态全部返回 `None`；把 `v4` 设为可解析的 `unsigned long` 后 Hex-Rays 仍输出裸
  `v4 = CCBSystem::PassCmdToThread;` 与 `(int)v4`，没有 cast/重载选择。
- 结论：PMF 重载选择 + PMF→int 转换必须在源码层存在；当前 IDA/Hex-Rays 的 TIL + 局部类型
  路径无法表达该 PMF 类型，故 `_fix_581` 的 cast 注入是不可消灭的 A 类工具限制。
  `pmf_call_sites` 是最小二进制站点证据（非按函数名硬编码表）；非重载目标的
  `_PmfToInt` 由模板推导，只有重载目标需要显式站点证据。

## 结论

本批完成了用户指出的“函数级源码改写表”清理：4 张最近新增表 + 3 张失效 PMF 目标表已删除，
迁移路径以 annotation 字段/类型 + 通用类型机制为主；S2 与编译错误已恢复全绿。
但 PassCmd 的 PMF 重载转换属于 ev_0656 证明的 A 类不可消灭工具限制，不能声称已由语义标注消灭；
L1 主动回退 47 是移除脏实现的直接代价，已在主库权威 loop 后通过 `match --rebaseline`
显式接受（L1 1492→1445，0 新增），后续继续按 A/B/C 清单处理既有债务。

## 第三批：全局 volatile 局部量清理（ev_0657；L1 1445→1453，+8）

- **病灶**：前批为阻止 Hex-Rays 折叠常量全局，给 26 个全局加了 `volatile`。Hex-Rays 将
  `volatile` 传播到 54 个局部临时（15 个函数：`compiler_init_*` 共 9 个、`CCBAI::Reset/DestroyValueAutomation`、
  `CCBSystem::InitCmdTable1-3`、`CCBStage::Proceed`），MSVC 因此把局部量溢出到栈（`sub esp,0xc` 等），
  破坏字节匹配。
- **修复**：`stage5_fixup.py` 新增 `_fix_volatile_locals`，经对抗复核收紧为只匹配实测到的
  Hex-Rays 标量临时形态 `  volatile int vN; // eax|ecx|edx`（15 函数/54 行），不触碰指针/数组/
  函数指针/局部 struct 成员/storage-class/多行声明/普通表达式；全局 `volatile` 仍是 load 真值来源。
  在 `run()` 中 `_fix_et_assign` 之后调用；新增 `tests/test_stage5_volatile_locals.py`（5 tests）。
  未保留任何 per-function 名字或表。
- **对抗复核**：独立 reviewer 首轮 FAIL（指原宽匹配会误删 `volatile int *p`、数组、函数指针、
  struct 成员和 `volatile static/extern/typedef` 顺序变体；测试不足）；按 must-fix 收紧为实测形态并补 5 项测试，
  二轮 PASS（15 个 decomp 文件 54/54 行均命中，0 未匹配）。
- **验证**（Python 3.10，`pipeline/_logs/loop_codegen.log` 等）：`loop --skip-ida-if-fresh --expect-s2 249/249 --expect-errors 0`：
  codegen 307.2s / probe 253.0s / codegen-post 8.4s / match 156.9s；**S2 249/249、errors 0、L1 1453**
  （1445→1453，+8，0 丢失）、matched 4406/4726、link 桶 0；`[metric]` L1 字节 43461 / reloc cover 12655 (29.1%) /
  hidden 9086（20.9% L1 / 71.8% reloc）。恢复 L1：`CCBAI::Reset`、`CCBStage::Proceed`、
  `compiler_init_004DB360/005090A0/00509140/00509190/005091E0/00509230`（8）。
- **仍 partial（同批线索）**：`CCBAI::DestroyValueAutomation`、`compiler_init_004DB2C0`（编译出 16-bit `66 a3` store，
  原码为 dword store）；`CCBSystem::InitCmdTable1/2/3`（编译出 `fild/fstp`，原码为 dword store）——
  怀疑 `Actor::m_nAnimFrame`（0x1f4，当前 `short`，audit 70/84 矛盾）与 `m_fAnimDelta`（0x218，当前 `float`，
  audit 2/8 矛盾）的类型/位面复用问题，下一批按二进制证据做 annotation 修复后复测。`AGENTS.md` 基线行同步为
  `--expect-s2 249/249 --expect-errors 0 --expect-l1 1453`。

## 第四批：Actor 0x1f4 类型修正 + volatile rdata float（ev_0658；L1 1453→1454，+1）

- **病灶**：`Actor::m_nAnimFrame`（0x1f4）标为 `short`，与 `0x004db324` 的 dword store
  （`a3 84 8e 7a 01`）矛盾；审计 84 站点中 70 个 contradiction（实际 `int`/`_DWORD`）。
  `flt_57007C`/`flt_56FFA8` 标成 `const volatile float` 后仍被 Hex-Rays 折成常量
  （`CCBSystem::DestroyObj` 的 1094713344、`CCBStage::TryRelease` 的 0.44）；二者在
  `asm/pal3/ida_structs.json` 因 `rdata:compiler_generated` 被 skip。
- **修改**：`data/annotations/structs/Actor.json` 0x1f4 `m_nAnimFrame` `short`→`int`（evidence A）；
  `data/annotations/globals.json` `flt_57007C`、`flt_56FFA8` 改 `volatile float`（去掉 const）。
  未新增 per-function 表或按函数名匹配。
- **验证**（主库权威完整 loop）：apply 103.8s / export 489.6s / codegen 307.8s / probe 256.6s /
  codegen-post 8.2s / match 155.7s；**S2 249/249、errors 0、match EXIT=0、L1 1454**、matched 4406/4726；
  link 五桶 0。`DestroyObj` 转 L1；`TryRelease` 现在读 `flt_56FFA8`；`DestroyValueAutomation` 现在用
  `m_nAnimFrame = v1 + 28`（直接 int 成员），但仍 n_diff=3（add 顺序：原 `add ecx; add edx; add eax`，
  编译 `add eax; add ecx; add edx`）。`InitCmdTable2/3` 同类 n_diff=3；`InitCmdTable1`/`compiler_init_004DB2C0`
  仍 partial（n_diff 31/33：`m_fAnimDelta`/`m_fBlendWeight` 是 float 字段，原始 dword store 的位面复用需要 union/overlay 建模）；
  `TryRelease` 仍 partial（n_diff 45：Hex-Rays 生成 `v2 = flt_56FFA8; ClearAniMsg(1, v2)`，引入 float 局部与 push ecx）。
- **结论**：本批用真实 annotation 回收 1 个 L1，并把剩余 5 的病灶定位到三类：
  ① add 顺序源形态（DestroyValueAutomation/InitCmdTable2/3）；
  ② float/int 位面复用字段（0x1e4 m_fBlendWeight、0x218 m_fAnimDelta）；
  ③ volatile 全局导致 float 单用局部（TryRelease）。后续按 annotation union/类型和通用局部内联处理，不恢复函数表。

## 第五批：raw_view 独立标量视图（ev_0659；L1 1454→1455，+1）

- **病灶**：`stage4_substitution.py` 与 `sig_resolve.try_struct_member_resolution` 在全局名映射前先把
  `dword_17A8E74/E78/E80/E84/E90/EA8/EAC` 折进 `g_RoleSystemCombat.m_partyActor`（Actor +0x1a8）的成员：
  `E74→0x1e4 m_fBlendWeight`（float）、`E78→0x1e8 m_obbox`（int）、`E80→0x1f0 m_pSelfAtt`（void*）、
  `E84→0x1f4 m_nAnimFrame`（int）、`E90→0x200 m_pParticleData`（void*）、`EA8→0x218 m_fAnimDelta`（float）、
  `EAC→0x21c m_dwMatMsg[0]`（unsigned int[11]）。其中只有 `E74`/`EA8` 的 float 成员视图导致
  `InitCmdTable1` 与 `compiler_init_004DB2C0` 的 dword store 变成 `fild/fstp`；其余 5 个是 int/void*/数组成员，
  但直接改字段类型会破坏 Actor 的真实 float/指针用法，因此统一保留原始 dword 标量视图。
- **方案**：在 `globals.json` 给这 7 个显式全局项加 `raw_view: true`，`DataStore` 载入
  `raw_view_globals`，`try_struct_member_resolution` 对其保留原始 IDA 名（独立标量视图），
  不再折进结构体成员。首批曾试用「globals_map 名字自映射即视为 raw」的宽规则，触发
  `PAL3.cpp`/`UIBigMap.cpp` 46 个 C2065（skip/deleted/forced 全局无 extern 声明），已撤回，
  改为显式 marker。未新增 per-function 表。
- **测试/复核**：新增 `tests/test_raw_view_global_override.py`（3 tests，pass）；独立 reviewer
  `review-raw-view` PASS（首轮 FAIL 补齐 CHANGE_LOG/证据/loader 测试/doc 映射后复审 PASS）。`pipeline/cli.py check` PASS（0 new errors）。
- **验证**（主库权威完整 loop，Python 3.10）：apply 102.0s / export 481.3s / codegen 340.0s /
  probe 256.2s / codegen-post 8.3s / match 160.0s；**S2 249/249、errors 0、L1 1455**（1454→1455，+1）、
  matched 4406/4726、link 五桶 0。恢复 L1：`compiler_init_004DB2C0`。`AGENTS.md` 基线行同步为
  `--expect-s2 249/249 --expect-errors 0 --expect-l1 1455`。
- **仍 partial**：`CCBAI::DestroyValueAutomation`、`CCBSystem::InitCmdTable1/2/3` 均 n_diff=3（add 顺序源形态）；
  `CCBStage::TryRelease` n_diff=45（Hex-Rays 引入 float 局部 `v2 = flt_56FFA8` 与 push ecx）。
  下一批继续按通用源形态/局部内联/annotation 处理，不恢复函数表。

## 第六批：PAL3::m_snaph 类型修正（ev_0660；L1 1455→1456，+1）

- **病灶**：`data/annotations/structs/PAL3.json` 0x0 `m_snaph` 原标 `float`（evidence unverified），
  PDB PAL3A 记录 `m_snaph` 为 `int`（PAL3 条目是 size=1 退化 union，仅作类型参考，不作布局证据）；
  二进制 `InvalidateSnapH 0x4bded0` 以 `c7 01 ff ff ff ff c3`（`mov dword [ecx],0xffffffff; ret`）写 -1，
  `0x4bda60` 同样写 -1 并返回 `&m_snaph`，`0x47c2d0` 以 `mov (%esi),%eax; call *0x18(%eax)` 把
  `m_snaph+24` 当 32-bit handle 使用，与 float 视图矛盾。
- **修改**：`m_snaph` `float`→`int`（evidence A），未改动任何函数级表或按函数名匹配。
- **验证**（主库权威完整 loop，Python 3.10）：apply 102.9s / export 503.3s / codegen 309.5s /
  probe 266.1s / codegen-post 8.4s / match 174.7s；**S2 249/249、errors 0、match EXIT=0、L1 1456**
  （1455→1456，+1）、matched 4406/4726、link 五桶 0。恢复 L1：`PAL3::InvalidateSnapH`。
  `AGENTS.md` 基线行同步为 `--expect-s2 249/249 --expect-errors 0 --expect-l1 1456`；ev_0660 已登记。
- **未采纳实验**：`PAL_GDB` 三个 Get* 返回 `FightItem*/FightSkill*` 的尝试使 `IsItemConsumable`
  掉 L1（1455→1454）且谓词仍 partial，已回退；mangle 真值为 int，不继续该方向。

## 第七批：x87 单精度局部 lvars（ev_0661；L1 1456 持平）

- **病灶**：`PalScriptFadeOutTimer::UpdateFadeOut`、`CEffectSystem::SetVisible`、
  `UI3DModelNode::AddRotationAngle` 的原生代码均以 `fld/fadd/fst DWORD` 单精度 x87 运算；
  Hex-Rays 将 st7 渲染成 `double v2`，导致生成源码使用 double 局部/常量。
- **修改**：三条方法 annotation 增 `lvars: {"v2": "float"}`（evidence A，x87 DWORD 指令证据），
  未改动函数级表或实现规则。
- **验证**（主库权威完整 loop，Python 3.10）：apply 104.8s / export 487.5s / codegen 312.3s /
  probe 268.9s / codegen-post 8.3s / match 156.5s；S2 249/249、errors 0、match EXIT=0、L1 1456
  （持平）、matched 4406/4726、link 五桶 0。生成源码三条均变为 `float v2` 与 float 常量；
  `UpdateFadeOut` n_diff 6→5，但三条均未进 L1。剩余差异：`UpdateFadeOut` 为 cos 参数求值顺序
  （`fld 0.2f; fmul m_fElapsed` vs 原 `fld m_fElapsed; fmul 0.2f`）及外层 `1.0f - (...)` 因 `cos`
  返回 double 被提升为 double 常量（偏移 67：原 `d8 2d` FSUBR m32 vs 编译 `dc 2d` FSUBR m64，无 float cast）；
  `SetVisible`/`AddRotationAngle` 为 x87 flags/c0 条件源形态。ev_0661 已登记。下一批继续处理可
  annotation 化的剩余项；纯源形态差异留待通用等价变换或记录。

## 第八批：注解优先 L1 回收状态与剩余源形态差异（2026-12-30）

- 四张函数级 stage5 表删除后 L1 由 1492 降至 1445（-47）。本日经真实 annotation / 通用机制回收 12 个（含后续 `RandLerpF` 返回 float + 单用 float 局部的通用内联）：
  - `volatile` 局部去除（ev_0657）：`CCBAI::Reset`、`CCBStage::Proceed`、
    `compiler_init_004DB360/005090A0/00509140/00509190/005091E0/00509230`（+8 → L1 1453）；
  - `Actor` 0x1F4 `m_nAnimFrame` `short`→`int` 与 `flt_57007C`/`flt_56FFA8` volatile 修正（ev_0658）：
    `CCBSystem::DestroyObj`（+1 → L1 1454）；
  - `raw_view` 独立标量视图（ev_0659）：`compiler_init_004DB2C0`（+1 → L1 1455）；
  - `PAL3::m_snaph` `float`→`int`（ev_0660）：`PAL3::InvalidateSnapH`（+1 → L1 1456）。
  - `lvars` float（ev_0661）未增 L1，但把三处 x87 局部从 double 纠正为 float（`UpdateFadeOut` n_diff 6→5）；
  - `RandLerpF` 返回 `float` + 通用 `_fix_single_use_float_local`（ev_0662）：`RandLerpF` 回收（+1 → L1 1457）。
- 仍有 35 个原表覆盖函数为 partial（`s4_diff_detail.json` 为真值），差异已逐类核为源形态/编译器选择，
  非偏移/类型可标注缺陷：
  1. 有符号/无符号真值形（`if (x)` 被直接生成，原为 `(unsigned)x > 0`/`<= 0`）：Actor StoreParam/SetVideoRegions/CopyIfValid、
     gbBinkVideo::AudioFadeOut、CCBSystem::HandleMagicCommand 等；
  2. bool 单返回 vs `if (...) return 1; return 0;`：CCBStage LoadAction/ProcessAction、PAL_GDB 谓词、
     GetItemID 有符号比较；MSVC6 实测 `return call()==1;` 生成 `dec/neg/sbb/inc`，if-return 生成 `cmp; sete`；
  3. 局部变量/条件顺序（Hex-Rays 变量选择）：PalScript Op_RoleCtrl 等 5 个 n_diff=1 `test edi` vs `test eax`、
     CEffect::Init 的 inc/add 调度、ShowEffect store 顺序、DestroyValueAutomation/InitCmdTable1-3 add 顺序；
  4. 其他：TryRelease 的 volatile float 临时（push ecx）、CEffectSystem/UI3DModelNode c0 x87 标志、
     `PAL_GDB::GetItemID`/谓词的 signedness 与字节视图。
- 未采纳实验（均带回退）：
  - `PAL_GDB` Get* 返回 `FightSkill*`/`FightItem*`：L1 1455→1454（IsItemConsumable 丢失）、谓词仍 partial，
    mangle 真值为 int，回退；
  - `GetItemID` 形参 `unsigned int`→`int`：check 过、loop L1 仍 1456（Hex-Rays 仍生成 `(unsigned int)index > 0x1F4`），回退；
  - 全局 globals_map 自映射宽规则：46 个 C2065，回退（后改 raw_view marker，ev_0659）。
- 决策：不恢复任何函数级表；剩余 35 项必须通过通用等价 codegen 机制（若证明全局安全）或显式记录 A 类接受成本，
  不允许按函数名硬编码。当前主库 L1=1457、S2=249/249、errors=0，基线已同步。

## 第九批：RandLerpF 返回 float + 单用 float 局部内联（ev_0662；worktree L1 1456→1457，+1）

- **病灶**：`RandLerpF` 0x004b8200 的原生代码是 x87 单精度链（`fild; fld; fsub DWORD; fmulp; fmul DWORD [0x56f494]; fadd DWORD`），
  调用方 0x4b91f4/0x4bac51 以 ST0 单精度消费返回值；`data/annotations/functions.json` 原标返回 `double`，
  Hex-Rays 又生成 `float v3 = g_fRandLerpScale;` 局部，导致多一次栈读写与 double 提升。
- **修改**：annotation 返回 `double`→`float`（evidence A，x87 单精度链 + 调用方 float 消费）；
  新增通用 stage5 机制 `_fix_single_use_float_local`（`pipeline/gen/stages/stage5_fixup.py`）：只对
  `float vN; // etN` 声明、单次 `vN = <裸全局 float 左值>;` 赋值、随后下一实义行恰好使用一次且无取址/赋值的
  形态，把右值内联进使用行并删除声明/赋值行；要求该局部在所属函数内总出现恰好 3 次（声明/赋值/单次使用）、
  同一词法作用域；RHS 必须是已标注 `const` 的 float 全局（含 `const volatile`），mutable/volatile-only、double/
  指针/数组/成员/下标/自引用 RHS 均跳过；替换只作用于代码 token，不触碰字符串/注释。不按函数名匹配。
- **测试**：`tests/test_stage5_single_use_float_local.py` 10 passed（const/const volatile 全局内联、多用途/取址/二次使用/跨函数跳过、
  非简单右值/非 float/mutable/非 const volatile/double/成员/下标/自引用/字符串字面量保护）；连同
  `test_stage5_volatile_locals.py` 共 15 passed。`cli.py check` PASS。
- **验证**（worktree 完整 loop，Python 3.10）：首轮 apply 103.2s / export 486.9s / codegen 309.9s /
  probe 253.6s / codegen-post 8.3s / match 158.1s，L1 1456→1457；复核后加固 helper 再跑完整 loop：
  apply 103.0s / export 485.6s / codegen 311.2s / probe 263.1s / codegen-post 8.5s / match 167.9s，
  **S2 249/249、errors 0、match EXIT=0、L1 1457（1457 持平）**，matched 4406/4726、link 五桶 0。
  `RandLerpF` 在当前 L1 identity 中（worktree 无上一轮 identity 快照，故只声称净 +1 与该函数在场，
  不声称唯一 delta）；生成源码不再有 `float v3` 局部，返回表达式直接使用 `g_fRandLerpScale`。
  主库权威 loop（合并后，Python 3.10）：apply 106.1s / export 503.6s / codegen 327.6s / probe 273.6s /
  codegen-post 8.6s / match 168.3s；**S2 249/249、errors 0、match EXIT=0、L1 1457**、matched 4406/4726、
  link 五桶 0；`AGENTS.md` 基线已同步 1457。
- **未采纳**：不恢复 `_CONST_FOLDED_GLOBALS_BY_METHOD` 等函数级表；不按函数名做 RandLerpF 特判。

## 第十批：c2664 函数级 cast 表清理（ev_0664；worktree L1 1457 持平）

- **病灶**：`pipeline/gen/fixups/fixups.json` 的 `c2664_named_calls` 有 20 条按函数名/API 名的
  强制 cast 规则。初始对照实验把 20 条全部禁用 ⇒ probe **S2 241/249、8 个失败单元、16 个新 C2664**；
  第一轮 annotation/generic 修复后仍禁用 c2664 ⇒ **S2 246/249、6 个 C2664**；说明规则中混有真实类型系统
  补丁与大量掩盖 annotation/局部类型缺失的噪声。
- **通用机制**：
  - `pipeline/gen/ref_params.py`：裸 gbengine 引用函数名增加 game-annotation 遮蔽判定（阻止
    `RoleSystem::GetPosition(float*, int)` 被 `gbSound3DNode::GetPosition(gbVec3D&)` 裸键误剥 `&`）；
    引用参数支持指针算术实参（`p+1` → `*(p+1)`）。
  - `pipeline/gen/stages/emit_cpp.py` + `transform.py`：`TransformContext` 携带函数地址；
    lvars override 支持已初始化声明，位置/指针局部可由 annotation 覆盖。
  - `pipeline/gen/stages/stage5_fixup.py`：F83 寄存器局部提升时读取 `lvars`（`reg_EBX/reg_EDI`
    等指针注解），并按注解指针类型为赋值行补显式 cast；`cast_reg_ptr_rhs` 跳过已由 lvars
    类型化的指针局部。
- **annotation 修改**：`SaleUI::InitCombatUI` v65 `_DWORD*`→`int`；`CCBUICtrl::InitUI_4E3D90`
  v3 `void*`→`HWND`；`ScriptVM::ExecuteBlock` reg_EBX→`float*`；`RoleSystem::AdvanceToTarget`
  reg_EBX→`gbVec3D*`、reg_EDI→`float*`；`ScriptSystemData` 0xfb0 区按 `globals.json` 拆分为
  `m_nFindScriptState/flags/list/count/.../m_nConditionalCleanupState` 字段；`PtrVec::m_bInitFlag`
  `unsigned char`→`char`。`include/pal3/ida_defs.h` BinkOpen 保持 `void*`（不改变外部原型）。
- **规则清理**：`c2664_named_calls` 由 20 条降到 3 条：2 条外部 Bink API cast（`BinkOpen` arg0 void*、
  `BinkCopyToBuffer` arg1 void*，`include/pal3/ida_defs.h` 原型保持 `void*`）+ 1 条游戏方法指针符号例外
  （`ComparePointers` arg2 int*，调用点 `gbBinkVideo.cpp:2324` 传 `&i->m_rect.top`，`tagRECT` 字段为
  Windows `LONG*`，不改 RECT 类型就无法用 annotation 消去）。其余 17 条删除；`ComparePointers` 明确
  记录为已接受的游戏方法指针符号例外，不再声称“全部是外部 API/ABI 边界”。同时移除
  `_fix_c2664_named_calls_impl` 中 env-gated 的硬编码游戏函数名分支（多行合并改为规则表驱动）。
- **测试**：新增 `tests/test_ref_params_game_shadow.py` 4 passed（bare-key 遮蔽、qualified 剥离、
  指针算术 ref 参数）；更新 `tests/test_c2664_batch.py`/`test_c2664_buckets.py`/`test_fixup_migration.py`
  以匹配 3 条剩余规则（合计含 shadow 22 passed）并补 3 条规则回归；`test_stage5_single_use_float_local.py`
  + `test_stage5_volatile_locals.py` 15 passed。既有 `tests/test_ref_params_tos.py` 为 **6 failed/7 passed
  （main 同源）**，既含空格期望差异，也含行为差异（如 `Translate(&vec)` 未改写、`RightMultiply(&m2)` 变 `*m2`），
  非本批引入，不冒充“仅空格”。其余既有测试见块内记录。
- **验证**（worktree 完整 loop，Python 3.10；输入变化因此实际跑 apply/export）：apply 109.3s /
  export 491.2s / codegen 308.6s / probe 246.2s / codegen-post 8.3s / match 149.1s；
  **S2 249/249、errors 0、match EXIT=0、L1 1457（持平）**、matched 4406/4726、link 五桶 0。
  禁用 c2664 的对照实验阶段见上（241/249→246/249→恢复 3 条后 249/249）。
- **独立复核**：`review-c2664-cleanup` 首轮 FAIL（8 个 c2664 旧测试失败、ComparePointers 误分类为外部 API、
  legacy env 分支仍硬编码游戏名、§10 测试/实验描述不实、PtrVec 证据等级过标）→ 全部修复：
  更新/新增测试（22 passed；含 float/volatile 等 50 passed）、移除 legacy 硬编码、按调用点证据重分类、
  修正文档与证据；复审 **PASS**，仅剩非阻塞措辞/未来类型检查建议。
- **主库权威 loop**（合并后，Python 3.10）：apply 106.2s / export 497.8s / codegen 322.5s / probe 259.8s /
  codegen-post 8.3s / match 154.6s；**S2 249/249、errors 0、match EXIT=0、L1 1457**、matched 4406/4726、
  link 五桶 0。`[metric]` L1 字节 43602 / 重定位覆盖 12703 (29.1%) / 隐藏差异 9126 (20.9% of L1 / 71.8% reloc)；
  L1 rate 1457/4155 = 35.1%。
- **未采纳/边界**：`BinkOpen/BinkCopyToBuffer` 为外部 Bink API 原型 cast；`ComparePointers` 为游戏方法
  `LONG*→int*` 指针符号例外（见上，非外部 API）。`PtrVec::m_bInitFlag` 的 `char` 选择由调用形推断，
  evidence_level 已降为 B；`include/pal3/ida_defs.h` 未有净改动。`ptr_return_funcs` 4 个 CRT/Win32 名和
  `dword_member_addr_561` 通用模式仍未处理，下一批另议。

## 11. Dead hardcode cleanup (2026-12-30, ev_0665)
- 删除 `stage5_fixup.py` 中 P-A10 codecvt/CCBStage 源形态替换块与 `GetSys`→`UIScene::GetSys`
  硬编码正则。依据：当前 active `asm/pal3/decomp` 与生成 `pal3/src` 对
  `j_j_codecvt_base`/`std::codecvt_base`/`do_always_noconv`/裸 `GetSys(` 均为 0 命中，
  旧规则是死代码。若未来重现，须走 annotation/通用机制，禁止按类名硬编码。
- 验证：worktree `loop --stages codegen,probe,match --skip-ida-if-fresh`：
  codegen 309.1s / probe 245.4s / codegen-post 8.4s / match 153.4s；
  **S2 249/249、errors 0、match EXIT=0、L1 1457**（持平），link 五桶 0。
- 主库权威 loop（合并后，Python 3.10）：apply 108.7s / export 505.9s / codegen 341.5s / probe 279.4s /
  codegen-post 8.6s / match 175.1s；**S2 249/249、errors 0、match EXIT=0、L1 1457**、matched 4406/4726、
  link 五桶 0。`699b56902` → main `2e89b7cea`。

## 12. Generic PMF cleanup (2026-12-30, ev_0666)
- 删除 `pipeline/gen/stages/stage5_fixup.py` 中按类/按函数硬编码块：
  P-A23 `(CEffectSystem|ScreenEffectMgr|CEffMgr *)` cast、P-A15 `D3DXVec3Normalize` cast、
  P-A14 `m_Slots` 规则、P-A13 `gbGeomNode` placement ctor、两处 P-A13e `gbVec3D` 指针算术
  placement ctor、P-A12 `Object3D` static this-cast；旧 P-A15b `gbVFileSystem::Read/Init`
  硬编码与 P-A13c `CCBStage::Proc*` PMF 正则也移除。删除后当前 probe S2 249/249；注意
  P-A23/P-A15/P-A13 的模式文本仍在生成源码出现（复核实测约 24/1/26 处），但不再改写后仍可编译，
  说明旧规则并非都因“零命中”才删除（其中 P-A14/P-A13e narrow 0 命中，P-A12 为 regex 不命中）；
  删除依据是去除按类名/函数名的硬编码，而不是声称模式已消失。
- 通用替代：
  - `_fix_pmf_var_calls`：fail-closed——仅当函数体内所有对 `vN` 的引用都是同一
    `vN = Cls::Method` 裸赋值、可展开的直接 `vN(args)` 调用（含单参 object-only 调用）或
    `(((T *)(obj))->*vN)(args)` 成员指针调用（允许 `void (Cls::*vN)(...)` / `void (*vN)(...)`
    等函数指针声明行）时，删除赋值行并把调用展开为 `((Cls *)(obj))->Cls::Method(args)`；任何
    其它赋值形态、值使用、取址、`(*vN)`、零参/不可展开调用都整变量跳过。字符串/字符字面量与
    注释先被等长 mask，再参与安全性判据、调用发现与替换（不会改写非代码区）；每个变量处理前
    重算行/偏移。覆盖原 P-A15b 的 gbVFileSystem 形态，不按类名匹配；PtrArray 的 `->*v5`
    调用与 scoped declaration 是复核 P1 实证修复。
  - `_pmf_annotated_method_names`：从 annotation PMF catalog 派生，仅收 non-virtual、non-ctor/dtor、
    non-overloaded 方法；`_fix_pmf_annotated_assignments` 把 annotated 方法的 PMF 名称 cast 改为
    `_PmfToInt(&Cls::Method)`；`_fix_pmf_annotated_compares` 在 `_fix_c2440_casts` 之前输出
    `(unsigned long)&Cls::Method`，让既有 `_fix_c2440_casts` 统一转 `_PmfToInt` 并包 LHS；
    overloaded 方法仍交给 `_fix_614_pmf`。
  - 旧 P-A13c 的 `CCBStage::Proc*` 正则不再按类名硬编码；新逻辑由 annotation 方法集驱动，且
    通过 `_fix_614_pmf`/`_fix_c2440_casts` 的既有顺序保持生成形态一致。
- 备份：实验前 `stage5_fixup.py` 保存于 `/home/peng/workspace/stage5_before_removal.py`。
- 测试：新增 `tests/test_pmf_generic_cleanup.py`（16 passed：赋值展开、重复一致赋值、冲突赋值跳过、
  annotated compare/assign、overloaded 跳过、member-pointer call/scoped declaration、单参展开、
  零参跳过、字符串/注释不改写、多变量偏移、嵌套调用整变量跳过等）；连同
  `test_pmf_stage_a.py`、`test_572_overloaded_pmf.py`、`test_pmf_bits_compare.py`、
  `test_614_ccbsystem.py`、`test_ref_params_game_shadow.py`、`test_stage5_single_use_float_local.py`
  共 106 passed。`cli.py check` PASS（0 new errors，7 warnings；completeness advisory 仅 advisory 趋势变化：hole_segments 837→839、semantic 计数上升）。
- 验证（最终 main loop，Python 3.10）：apply 69.6s / export 303.5s / codegen 211.8s /
  probe 175.4s / codegen-post 5.3s / match 100.4s；**S2 249/249、errors 0、match EXIT=0、L1 1457**，
  matched 4406/4698，link 五桶 0。匹配分母 4726→4698 为 unmatched symbols 变化（matched 4406 与
  L1 1457 均未下降；`s4_baseline.json` 已记录新 stats）；未发现 matched/L1 回退。
- 第四轮复审 PASS；ev_0666 已 resolve。
- 独立复核 `review-pmf-cleanup` 首轮 FAIL：指出 `_fix_pmf_var_calls` 只看裸赋值导致 CCBStage
  混合赋值/值使用被误删（P0）、PtrArray `->*v5` 变量赋值被删（P1）、以及本节“零命中/未发现”
  表述不实（P1）。已改为 fail-closed 安全判据（所有引用须为同一裸赋值或直接调用），并补
  CCBStage/PtrArray 回归测试；文档已按实测更正。P-A23/P-A15/P-A13 仍有生成模式文本但无规则
  仍可编译。复核要求最终验证与复审；本节结论以复审为准。后续修复 PtrArray scoped-decl
  未识别后，第二轮复核再 FAIL：单参调用删除赋值但不展开、零参直接调用被误放行、字符串/注释内
  同形 token 被改写、多个变量处理时偏移未重算。已补 `_split_first_arg` 单参支持、对零参/不可展开
  调用判 unsafe、整段代码非代码区 mask、每变量重算偏移/重叠 span 拒绝，并加对应回归测试；最终
  loop 与 105 tests 通过，复审待结果。第三轮复核再 FAIL：嵌套同变量调用导致 span 重叠时，赋值已在
  校验前被删除（`v0(v0(x), y)` 变未初始化调用）。已把所有 span 重叠/可展开性校验前移到删除赋值
  之前，任何失败整变量跳过；新增嵌套调用回归测试，测试增至 16 passed。第四轮复审 PASS（无 P0/P1；2 个非阻塞 P2：测试文件提交时 git add、尾注释赋值删除 regex 后续小清理）。
- 后续待办（不在本批）：`stage5_fixup.py:3100` `gbvecptr`→`(gbVec3D *)`、P-A16 游戏名正则
  （`:3921-3950`）、`gbOBBox::GetCenter`/`gbVec3D::operator-`（`:7318-7336`）仍是待审计的
  按类名硬编码。

## 13. 2026-12-31 P-A16 dead 规则清理 + UICursor lvars 迁移

- 清理 `pipeline/gen/stages/stage5_fixup.py` 的 P-A16 死条目/硬编码：
  - 删除 P-A16 ②NavFaceLayer/BBTY、③PalScriptFadeInTimer `this[16]`、⑦RenderTarget
    `nVal`、⑧RoleCameraCtrl `m_time` 文本替换（生成物中均无 active 命中）；
  - 删除 P-A21 `__vftable` 与 P-A22 `pVolMod` 替换（0 active 命中）；
  - P-A16 ⑥UICursor `v11` 声明由 `UICursor.json` 0x00535120 的 `lvars={"v11":"int"}`
    承接（decomp 是 `v10 = (Iostream_init *)operator new(8u); ... v11 = Iostream_init::Iostream_init(v10);`，
    stage5 生成形态才是 `v10 = new Iostream_init(); v11 = (int)v10;`；旧规则正是把声明从 Iostream_init* 改成 int）；
  - 保留两项并记账：①CEffModel placement-ctor return 变体（删除后首次 loop 失败：`/tmp/main_loop_pa16.log`
    记有 probe EXIT=1、S2 248/249、未解析 `??0CEffModel@@QAE@XZ`/`?Reset@CEffModel@@QAEPAHXZ`（当次完整 probe 输出另见第三个符号 `?CreateInstance@CEffModel`，该完整输出未保留）；
    当次 probe 输出另观察到 `pal3/src/Effect/CEffModel.cpp:113 C2440: 'return': cannot convert from 'class CEffModel' to 'void *'`，
    该行原文日志随后被成功 loop 覆盖，未保留；恢复后 `/tmp/main_loop_pa16b.log` 绿；暂记 A 类 source-shape 例外）；
    ④MiniGame1 `this[2]` → 地址算术（decomp 用 v4 做 vtable 分发）——**尚未补到该偏移字段的二进制证据，
    属待补证 annotation 债，不是已证明的 A 类不可表达**；在补齐 MiniGame1 该偏移字段/annotation 前暂留
    单点规则，follow-up 需查 MiniGame1 `this + 2*sizeof(MiniGame1)` 的字段归属与类型。
- 验证（main loop，Python 3.10）：apply 68.2s / export 299.3s / codegen 209.7s /
  probe 171.0s / codegen-post 5.1s / match 100.1s；**S2 249/249、errors 0、match EXIT=0、
  L1 1457**，matched 4406/4698，link 五桶 0；`check` PASS（0 new errors，7 warnings）。
- 教训：判断“规则是否 active”不能只看规则执行后的生成物（被规则替换后当然 0 命中），
  也不能只看 decomp 原文（前序 generic transform 可能产生目标形态）；需以“删除后编译 +
  full loop”实测为准。本次即通过该实测发现 CEffModel 规则仍活跃并恢复。
- 后续待办（不在本批）：旧 P-A24 cast 规则已删，剩余直接 `std::_Xlen()` 调用 16 处 active、sret `gbOBBox::GetCenter`/
  `gbVec3D::operator-`、`_c2664_cast` 的 `gbvecptr`/`ccbuiptr`、`m_pData`/`m_btnPar`/`m_lpDI`
  字段特化净 JSON 透传、gbGfxManager 矩阵规则、`fixups.json` 的 `ptr_return_funcs`/`dword_member_addr_561` 分类。

### 13.1 P-A24 dead rule removal

- 删除 `pipeline/gen/stages/stage5_fixup.py` 的 P-A24 `((std *)vN)->std::_Xlen()` 规则：
  当前 decomp 已是 `std::_Xlen();`，无 `((std *)` 形态（全量 grep 0 命中）；旧规则为 dead。
- main loop：apply 68.7s / export 307.7s / codegen 215.7s / probe 177.2s / codegen-post 5.4s /
  match 104.6s；**S2 249/249、errors 0、match EXIT=0、L1 1457**（matched 4406/4698），link 0。

### 13.2 Generic `this[N]` int-store transform and dead cast-kind removal

- `pipeline/gen/stages/stage5_fixup.py`：P-A16 的 `v4 = this[2]` MiniGame1 专用替换改为通用
  `_fix_this_index_int(code, cls_name)`：当函数上下文有类名且函数内声明了 `int vN;` 时，
  `vN = this[N];` 统一改写为 `vN = *(int *)((char *)this + N * sizeof(<ctx class>));`；
  类名来自 `ctx.cls_name`，不再硬编码。新增 `tests/test_this_index_int.py`（7 tests：类名来源/无类名或非 int 不命中、注释与字符串不被改写、同名遮蔽含指针/数组/多维数组声明 fail-closed）。
- `_c2664_cast` 的 `gbvecptr` / `ccbuiptr` 两个无调用者的类专用 cast kind 已删除（dead code）。
- main loop（hardening 后）：apply 67.3s / export 306.3s / codegen 213.9s / probe 173.8s / codegen-post 5.3s /
  match 103.8s；**S2 249/249、errors 0、match EXIT=0、L1 1457**（matched 4406/4698），link 0。


### 13.3 Dead #655 gbColorQuad rule removal

- 删除 `pipeline/gen/stages/stage5_fixup.py` 的 `fix_gbcolorquad_member_arg_cast`（#655）及其调用：
  全量 decomp 无 `(int *)&this->m_btnPar[0].m_color` 输入，当前生成物也无该形态（0 命中）；
  `tests/test_fresh_653_655_fixes.py` 保留 #653/#654 测试，移除 #655 两条断言。
- main loop：apply 68.1s / export 301.7s / codegen 218.4s / probe 173.7s / codegen-post 5.3s /
  match 102.6s；**S2 249/249、errors 0、match EXIT=0、L1 1457**（matched 4406/4698），link 0；
  targeted tests 10 passed；`check` PASS（0 new errors，7 warnings）。

## 14. 2026-12-31 CUtil vptr gate + static vfptr dispatch address

- 问题：CUtil 注解带 `vtables`（vptr 在 +0），offset0 `m_bCanWarp` 实为 vptr 占位；
  `emit_headers.py` F59 只对 header 带 `// vtable (` 的类 static 化 +0x0，CUtil 未被命中，
  头文件把 `m_bCanWarp` 当数据成员并叠加隐式 vptr，字段偏移整体错位。修复：F59 门禁加
  `or ann_struct_fb.get('vtables')`，CUtil 头变为 `static unsigned char m_bCanWarp; // +0x0`，
  后续字段回到 +4/+6/+8…。
- 语义补洞：static 化后 Hex-Rays 的虚调用仍是 `*(_DWORD *)&this->m_bCanWarp + N`，取地址会指向
  静态成员而不是对象 vptr。新增通用 `_fix_static_vfptr_addr`（stage5_fixup.py）：仅对带 `vtables`
  且 offset0 成员非数组的类，将 `&this-><member>` 改为 `this`（注释/字符串 mask，数组/`_tail_`
  不命中）；新增 `tests/test_static_vfptr_addr.py` 3 tests（dispatch 改写、注释/字符串保留、
  数组成员跳过）。
- 验证（main 权威全量 loop，Python 3.10）：apply 78.7s / export 344.0s / codegen 246.8s /
  probe 199.1s / codegen-post 5.3s / match 111.1s；S2 249/249、errors 0、match EXIT=0、L1 1458（+1
  `CUtil::CountActiveFlags`）、matched 4406/4698、link 0。worktree 同结果（apply 72.5 / export 321.1 /
  codegen 235.3 / probe 190.4 / match 111.3s）。中间失败教训：把 F59 数组放宽误伤 `EffCallBackNode`
  （`&this->_tail_000[28]`→`this[28]`，C2440 ×7），已回退数组放宽并加数组跳过测试；数组放宽对
  SceneObjParam 无 L1 收益，已回退。另支持 `&(this->id)` 括号形（RoleAtt）；4 tests passed。
  `CUtil::Update` 剩余差异是虚调用 cdecl vs thiscall 调用约定，非本批范围。
- 证据：ev_0674（B/resolved）；独立复核 `review-cutil-gate` PASS（门禁正确/安全，L1 实得 1458 与预期
  1458 一致；指出旧 L1 1459 预期不成立、父括号 gap 已补；建议后续加 emit_headers/CUtil 布局测试）。


## 15. 虚调用 thiscall 派发通用化（2026-12-31，L1 1458→1459）

- 病灶：Hex-Rays 把虚调用渲染成 cdecl 函数指针调用，显式把 `this` 作为第一个实参压栈；原二进制是
  thiscall（`ecx=this`、`call *slot(%eax)`）。CUtil::Update 之前仅修了 vptr 地址仍未匹配（cdecl vs thiscall）。
- 修复：`pipeline/gen/stages/stage5_fixup.py:_fix_virtual_pmf_dispatch` 通用改写精确形
  `(*(RET (**)(Cls *, ...))(EXPR))((Cls *)(this), ARGS)` → member-function-pointer 调用
  `(((Cls *)(this))->*(*(RET (Cls::**)(...))(EXPR)))(ARGS)`；限制 receiver 精确为 `(Cls *)(this)`，不碰
  非 this 调用；**完整继承守卫**：递归遍历注解 `bases`，只有整条继承链均为“无基类或单一 offset-0 非虚基类”时才改写
  （VC6 多继承/非零基偏移 PMF 为 8 字节，误用会从 vtable 下一槽读取 adjustor 字）；`ChoseCompose`（UIFrameWnd+
  PalScriptWaitObj）5 处保持原形；`EXPR` 必须是含 `this` 的 vtable 槽形态：`*(...) + 常量` 或
  `this-><offset0 vptr 成员> + 常量`（PAL3 `m_snaph`，需注解 0x0 成员名匹配；`bases: None` 视为无基类），
  拒绝 `*(pfn)+常量` 等任意 cdecl 回调。
  助手用 `_mask_noncode` 屏蔽注释/字符串后再匹配，实参拆分器处理字符串/字符/注释/模板逗号；
  tests/test_static_vfptr_addr.py 13 passed（传递多继承、非零基偏移、非 vtable 回调跳过、PAL3 offset0 成员表达式、注释/字符串保留、`"a,b"` 不拆）。
- 证据：VC6 SP0 最小实验：PMF 调用生成 `mov ecx,this; call [vtable+off]`，cdecl 函数指针会 push this；
  CUtil::Update 由 16.5%→18.7%（n_diff 1785→1754）但尚未 L1，说明还有其它差异。全量 worktree loop
  （codegen/probe/match，Python 3.10）：codegen 239.6s / probe 197.1s / codegen-post 5.4s / match 111.5s；
  S2 249/249、errors 0、match EXIT=0、L1 **1459**（+1，matched 4406/4698）、link 0；loop 断言 expected 1458
  报“L1 实得 1459”（改进方向，匹配成功）。evidence ev_0675（A/open，待独立复核）。
- 复核：`review-virtual-pmf` 三轮 FAIL 后已按意见加固（传递多继承/非零基偏移/虚基/非 vtable EXPR 守卫、masking、
  引号感知拆分、docs/evidence 校正、PAL3 offset0 vptr 成员表达式恢复）；最终 worktree loop（源码 commit cd951c07c）：
  codegen 314.7s / probe 339.8s / codegen-post 6.1s / match 139.8s，S2 249/249、errors 0、match EXIT=0、
  L1 1459、matched 4406/4698；`review-virtual-pmf` 最终 PASS；ev_0675 A/resolved。

- 多继承最小复现（VC6 SP0，记录于 `/tmp/thiscall_test/m.cpp`；非仓库 fixture）：
  `struct D : A, B { void f(); };` 的 PMF 调用生成 `mov ecx,[eax+4]; add ecx,edx; call [eax]`（8 字节 PMF）；
  无基类/单继承生成 `mov ecx,this; call [vtable+off]`（4 字节）。仓库内以 `tests/test_static_vfptr_addr.py` 的
  多继承用例固化跳过行为。

## 16. bool 尾 return 比较形式通用化（2026-12-31，L1 1458→1463）

- 病灶：Hex-Rays 把原源 `if (cond) return 1; return 0;` 折成 `return cond;`；VC6 对两种形态的 bool 返回采用不同的
  branch/setcc 指令序列。删除 stage5 的 `_BOOL_RETURN_FORMS_BY_METHOD` 表后，`PAL_GDB` 谓词与 `CCBStage`
  `LoadAction`/`ProcessAction` 等失配。
- 修复：新增通用 `_fix_bool_cmp_return`（`pipeline/gen/stages/stage5_fixup.py`），仅处理 `bool` 返回函数**最后一条
  顶层 return**，且表达式为比较（`== != <= >= < >`，排除 `&&/||`、`%`、`?`、移位、按位运算与注释/字符串；
  排除 `bool*`/`bool&` 返回；按位 `&`/`~` 也排除（`&` 依据前驱 token 区分取址——`&x`/`&obj.field` 允许，
  `x & 1`/`(x) & 1` 跳过；`return` 与表达式间有注释时整句不改写）；若 return 受无括号 if/循环控制（含多行条件）
  则跳过。将其改为 `if (expr) return 1; return 0;`；不针对具体函数名/类名。tests/test_bool_cmp_return.py 17 passed。
- 验证（最终加固后）：worktree loop codegen 282.2s / probe 401.1s / codegen-post 6.1s / match 116.8s；
  S2 249/249、errors 0、match EXIT=0、L1 **1463**（+5，前值 1458）、matched 4406/4698、link 0。新增匹配：
  `PAL_GDB::IsItemEquipment`, `PAL_GDB::IsRoleDead`, `PAL_GDB::IsItemConsumed`, `CCBStage::ProcessAction`,
  `CCBStage::LoadAction`；没有 L1 丢失（`RandBool` 因 `%` 排除保持原 L1；初版曾因 `%` 被改而丢失，已修正）。
  独立复核首轮指出该丢失与文档/守卫缺口，已按意见修复；二轮又指出按位 `&`/`~` 与 `return` 后注释缺口，
  已补 token 级守卫/整句注释检测与测试（17 passed）。中间失败教训：loop2 因 blanket `&` 排除丢失 4 条
  （L1 1459），恢复取址；loop4 因强转后 `&`（`(PAL_GDB *)&g_pGDB`）被误判二进制按位再次丢失 4 条
  （L1 1459），加 `_paren_is_cast` 区分后 loop5 恢复 1463。`review-bool-cmp` 最终 PASS；ev_0676 A/resolved。

## 17. 2026-12-31 组合主库权威 loop（L1 1458→1464）

- 合并 `3f9391529`（虚调用 PMF，+1）与 `abb08a22a`（bool if-return，+5）后，主库权威全量 loop：
  apply 70.2s / export 327.6s / codegen 258.9s / probe 500.1s / codegen-post 5.6s / match 115.8s；
  S2 **249/249**、errors **0**、match EXIT=0、L1 **1464**（+6）、matched 4406/4698、link 0；
  基线断言全部满足。两项独立复核均 PASS（虚拟 PMF 三轮加固后、bool 两轮加固后）；
  ev_0675/ev_0676 均 A/resolved；主库基线更新为 L1 1464。


## 18. 2026-12-31 虚调用 thiscall 派发扩展到局部/全局 receiver（L1 1464→1468）

- 病灶：上一批只改写精确 `(Cls *)(this)` receiver；Hex-Rays 对局部/全局/成员 receiver 仍生成 cdecl 函数指针调用（如
  `CUtil::Update` 的 `m_pScreenMode`），二进制是 thiscall（`ecx=receiver; call *slot(vtable)`）。
- 修复：`_fix_virtual_pmf_dispatch` 接受显式单指针 cast 的 `this` 或简单标识符 receiver（局部/全局/成员/参数；如
  `(CScreenMode *)(m_pScreenMode)`），receiver class 取函数指针首参类型；`_pmf_4byte(cls)` 按 receiver class 重新校验
  （递归 bases，拒绝多继承/非零基偏移/虚基）；EXPR 必须包含 receiver token 且为 vtable slot 形
  （`*(...)recv + N` 或 `recv-><offset0 member> + N`）；移除 `if not cls_name` 早退，使 free function 的
  `gbGfxManager` 调用（`gfxMgr` 全局，5 处）也可改写；仅匹配单星号 cast，双指针 receiver 不改写。
- 验证：worktree full loop（Python 3.10）：apply 68.6 / export 312.3 / codegen 236.3 / probe 304.0 / codegen-post 5.4 /
  match 110.2s；S2 249/249、errors 0、match EXIT=0、L1 **1468**（+4）、matched 4406/4698、link 0；新增匹配
  `CCBControlWindow::HideAll`、`CCBSkillWindow::HideAll`、`CCBUICtrl::HideAll`、`PalScriptWaitObj::ReleaseObject`；
  L1 identity diff 无丢失；`check` PASS（0 new errors/7 warnings）；`tests/test_static_vfptr_addr.py` 21 passed。
  扫描生成物 `->*(` 232 处（193 ident receiver / 26 this receiver；31 个 receiver class 全为 4-byte PMF），
  `CTaskTpl<...>` 13 处未改；未改写任意 cdecl callback。独立复核 `review-vcall-general` 两轮：首轮两条 must-fix
  （双星号 receiver 丢指针层级、`cls_name=None` 早退漏 free function）已修复并补测试，最终 PASS。
- 证据：ev_0677（A/resolved）。独立复核 `review-vcall-general` 最终 PASS。主库权威 full loop：apply 68.1s / export 310.6s /
  codegen 219.7s / probe 282.6s / codegen-post 5.3s / match 104.1s；S2 **249/249**、errors **0**、match EXIT=0、
  L1 **1468**（+4）、matched 4406/4698、link 0；基线更新为 1468。

## 19. 2026-12-31 CUtil::m_pBattleSystem 类型归正为 CCBStage*（L1 1468→1469）

- 病灶：`data/annotations/structs/CUtil.json` 0x6cc `m_pBattleSystem` 旧类型 `char *`（IDB 兼容占位），但
  `CUtil::InitGameSystems 0x5232b0` 明确 `operator new(0xA4128)` 后调用 `CCBStage::CCBStage` 并赋给该字段，
  随后以 `CCBStage::SetWeaponSlotB/SetWeaponSlotA/UpdateWeaponSlots` 使用；`CUtil::Update 0x523820` 对该对象做
  vtable +0x18（slot 索引 6 = `CCBStage::OnMessage`）虚派发。类型改为 `CCBStage *`（ev_0678）。
- 验证：worktree full loop：apply 75.9 / export 325.2 / codegen 219.5 / probe 280.7 / codegen-post 5.6 / match 109.0s；
  S2 249/249、errors 0、match EXIT=0、L1 **1469**（+1：`CUtil::DispatchCommand`）、matched 4406/4698、link 0；
  L1 identity 无丢失。生成 `CUtil::DispatchCommand` 出现 `CCBStage *m_pBattleSystem` 与
  `CCBStage::...` 直接调用；`CUtil::Update` 直接生成 `m_pBattleSystem->OnMessage(...)` 虚调用
  （`CUtil::~CUtil` 中的 `CCBStage::**` PMF 在 `CUtil.cpp:75`，非 Update）。
- 证据：ev_0678（A/resolved）。独立复核 `review-cutil-battletype` 首轮 FAIL（slot 24 误写、PMF 位置误述、
  check PASS 无依据），修正为 vtable +0x18（slot 索引 6 = OnMessage）、Update 直接虚调用/析构中 PMF、
  删除无依据 check 声明后复核 PASS。主库权威 full loop：apply 66.0s / export 303.9s / codegen 208.7s /
  probe 170.0s / codegen-post 5.7s / match 115.9s；S2 **249/249**、errors **0**、match EXIT=0、
  L1 **1469**（+1）、matched 4406/4698、link 0；基线更新为 1469。
## 20. 2026-12-31 volatile 标量全局源发射 + 单用 float 局部通用化（L1 1469→1476）

- 病灶：26 个全局的 annotation `volatile` 是 Hex-Rays 防常量折叠手段，但生成 C++ 也发 `volatile` 后
  VC6 对 volatile float 参数用 `fld/fstp`，与原程序不符。原始 `CCBStage::TryRelease 0x50a1b0`：
  `0x50a1c8 mov ecx, ds:[0x56ffa8]; push ecx` 是普通 float 读取（无 volatile 语义）。
- 修复：`pipeline/gen/stages/emit_headers.py` 新增 `_strip_source_volatile_scalar`，仅在生成
  `globals.h`/`globals.cpp` 时剥掉顶层标量 `volatile`（`volatile float`→`float`、`const volatile float`→
  `const float`；指针/数组不变；annotation/IDB 不变）。`pipeline/gen/stages/stage5_fixup.py`
  `_fix_single_use_float_local` 支持 register 注释声明（`// ecx`）、缩进赋值、depth≤、volatile 单次 float 全局
  （`CCBStage::TryRelease` 的 `float v2; v2 = flt_56FFA8; ClearAniMsg(1, v2)` 内联为直接实参）。
- 验证：worktree loop（Python 3.10，`--skip-ida-if-fresh --stages codegen,probe,match`）codegen 255.4s /
  probe 331.7s / codegen-post 6.0s / match 126.0s；S2 **249/249**、errors **0**、match EXIT=0、L1 **1476**
  （+7：`CCBStage::TryRelease` + 6 个 `compiler_init_*`）、L1 identity 0 丢失；matched 4412/4704
  （前 4406/4698；+6 为 6 个 `_$E` compiler-init 经 `_compiler_init_alias` 对齐后进入 symbols/matched，
  `unmatched` 566 不变）；link 0；L1 字节 44678 / 重定位覆盖 12923 (28.9%) / 隐藏差异 9294 (20.8%)；
  `match_L1_semantic` 38→34（L1+sem 1507→1510）。`check` PASS；`tests/test_emit_headers_p0.py` 6 passed、
  `tests/test_stage5_single_use_float_local.py` 12 passed。
- 证据：ev_0680（A/open，待独立复核）。独立复核 `review-volatile-strip` PASS（无 must-fix；核对 26 个
  scalar volatile、gen 头/源对称、binary 0x50a1c8、L1 +7/0 丢失、6 compiler_init 进入 symbols/matched）。
  主库权威 full loop：apply 67.0s / export 316.6s / codegen 223.8s / probe 171.1s / codegen-post 5.3s /
  match 102.0s；S2 **249/249**、errors **0**、match EXIT=0、L1 **1476**（+7）、matched 4412/4704、
  link 0；population 已变化，随后显式 `match --rebaseline` 记录 6 个 `_$E` 对齐函数进入 matched。
  基线更新为 1476。

## 21. 2027-01-01 PAL_GDB 容器布局 + getter 语义/签名归正（L1 1476→1477）

- 病灶：`PAL_GDB` annotation 的 `m_ItemData FightItem[512]` 与 `m_ComboData @0xc54e0` 与二进制冲突。二进制
  `PAL_GDB::PAL_GDB 0x478e00` 用 `800*ItemNum` 读取物品表，combo 用 `632*ComboNum` 写入
  `&m_ItemData[500]`（0xc2f60）；`ResetAllData 0x478c00` 循环 10 个 combo（stride 632）；查表计数在
  0xc4810（`mov [ecx+0xc4810]`）。`ComboAttack` 注解 636 且含未验证 `hj_EffectRate @0x278`，与 stride 632 冲突。
- 修复：`PAL_GDB.json` 改 `m_ItemData FightItem[500]`、`m_ComboData @0xc2f60`、新增 `m_nSearchIndex int @0xc4810`；
  `ComboAttack.json` binary_size 636→632，删除 `0x278 hj_EffectRate`（无证据字段）。按函数体/PDB 归正 8 个 getter：
  0x479050 `GDB_GetRoleID`(int ID, unsigned long)、0x479080 `GDB_GetSkill`(unsigned long, FightSkill*)、
  0x4790f0 `GDB_GetSkillNum`(int)、0x479130 `GDB_GetItem`(unsigned long, FightItem*)、0x4791a0 `GDB_GetItemNum`(int)、
  0x4791b0 `GDB_GetItemID`(int index, unsigned long)、0x4791e0 `GDB_GetCombo`(unsigned long, ComboAttack*)、
  0x479250 `GDB_GetComboNum`(int)。参数 signedness：0x479050/0x4791b0 的 int 由二进制有符号比较确认；0x479080/0x479130/0x4791e0 的 unsigned long 按 PDB 形归正。
- 关键发现：仅改布局（不标 noinline）时 L1 1476→1472（−4：`IsItemConsumable/IsItemConsumed/IsItemEquipment/IsRoleDead`
  被 MSVC 内联查表，PAL_GDB partial 总差异 7926→8396）；二进制调用点确实 `call 0x479080`（89 处）、`0x479130`（113 处）、`0x4791e0`（10 处），因此对
  0x479080/0x479130/0x4791e0 标 `flags:["noinline"]`（调用点证据）后 L1 回到 1476、partial 总差异不增，证明
  布局/noinline 等价；随后 getter 名称/返回类型修正带来净 +1。
- 验证：P1 修正（getter 参数 signedness 按 PDB/二进制归正）后重跑 worktree full loop（Python 3.10）：
  apply 72.0 / export 322.5 / codegen 232.3 / probe 178.3 / codegen-post 5.6 / match 103.8s；
  S2 249/249、errors 0、match EXIT=0、L1 **1477**（+1），matched 4412/4704、link 0。
  L1 identity：4 个新名 `GDB_GetSkillNum`(0x4790f0)、`GDB_GetItemNum`(0x4791a0)、`GDB_GetComboNum`(0x479250)、
  `IsRoleAlive`(0x4f6a40)；3 个“丢失”为同址改名（GDB_GetRoleNum/GDB_GetSkillID/GDB_GetItemNum）。
  `check` PASS（0 new errors/7 warnings；仍含预存 `[D] FAIL` 2 个类、以及新暴露空洞导致的 completeness advisory
  `hole_bytes 114539→124175`）；P1 修正前 check 曾提示生成树早于最终注解，故最终以 P1 修正后的 full loop 读数为准。
- 独立复核 `review-palgdb-layout` 首轮 FAIL：P1「最终 loop 早于最终注解」「getter 参数 signedness 与 PDB/二进制矛盾」已修复（参数按 PDB/比较指令归正：0x479050/0x4791b0 int、0x479080/0x479130/0x4791e0 unsigned long；重跑 full loop），P2 文档错误已改（noinline 三址调用点、check 警告/空洞 advisory、移除不可复现的 partial delta 断言）；复核复审 PASS，仅余参数 signedness 措辞 nit 已改（int 由二进制有符号比较确认，unsigned long 按 PDB 形）。证据：ev_0681（A/resolved）。
- 主库权威 full loop：apply 70.2s / export 310.0s / codegen 228.4s / probe 168.9s / codegen-post 5.4s / match 102.2s；S2 **249/249**、errors **0**、match EXIT=0、L1 **1477**（+1）、matched 4412/4704、link 0；population 与 main 基线一致；基线更新 1476→1477。本批无新测试；diff 仅 2 个 annotation JSON + 文档。

## 22. 2027-01-01 SceneMap vtable 重定谳 + 虚拟方法迁回（L1 1477→1481）

- 病灶：`SceneMap.json` 只有 name_note 散文里的 vtable 0x56aad8，没有 `vtables` 字段；`0x4202f0`/`0x4202a0`
  被错挂在 `RoleSystem.json`。#311 当年把 0x56aad8 起连续 9 个 dword 当作一张表（slot0 ResetInternal、slot1/3/5/7 重复 0x4202a0）判“非真 vtable”；重新直读 raw .rdata：
  `0x56aad8..0x56aae4` 是 3 槽 `[0x4202f0,0x4202a0,0x420270]`，`0x56aae4` 起是相邻的 SceneMapPlayer 表
  （由 0x4203c0 ctor 写入 0x56aae4），不是同一张表的后续槽。
- 修复：`SceneMap.json` 增加 vtable 0x56aad8（3 槽：ResetInternal/AllocSlotData/`~SceneMap`），
  把 `0x4202f0` ResetInternal、`0x4202a0` AllocSlotData 从 RoleSystem 迁回 SceneMap；更新过时的
  `adjudication: rejected`/#311/#403 note，证据 A（raw .rdata + ctor 0x420250 写 vptr + complete dtor 0x420290 写同一 vptr）。
- 验证（worktree 复核后最终 full loop，Python 3.10）：apply 65.4 / export 297.6 / codegen 215.6 / probe 173.8 / codegen-post 5.3 / match 98.7s；
  S2 **249/249**、errors **0**、match EXIT=0、L1 **1481**（+4），matched 4416/4707，link 0；L1 identity 0 丢失。
  新增 4 个 L1：`SceneMap::SceneMap(void)`、`SceneMap::~SceneMap(void)`、`SceneMapPlayer::SceneMapPlayer(void)`、
  `RoleSystem::HideAll(void)`。最终 `check` PASS（0 new errors/7 warnings；预存 [D] FAIL 2 类）；N15 由 11 回 10
  （`data/status/ctor_evidence_registry.json` 登记 SceneMap ctor 0x00420250，来源 ctor_write_census+annotation_flags）。
- 独立复核 `review-scenemap-vtable` 首轮 FAIL：3 项必须修复已处理——(1) 0x4202f0 source 原写“zeros colors”改为
  “frees m_map and zeros m_width/m_height”；(2) check 曾早于最终 codegen/loop 且 N15 10→11，已重跑最终 check 并登记
  ctor 证据；(3) 修正 RoleSystem.json 中过时的表归属断言：0x4208a0 HideAll 的 override_of 由 UIWnd 0x00445c10
  改为 SceneMap slot0 0x004202f0，0x420910 的“写表 0x56AAF0→RoleSystem”与 0x420430 的 RoleSystem 表声明改为真实
  表主（0x56aaf0 为 0x4208f0 构造的 SceneMap 派生类；0x56aae4 为 SceneMapPlayer 表）。复审 PASS（确认 0x56aad8/0x56aae4 表、最终 loop/check、N15=10、债务清单）。
- 已知债务（明确登记，未在本批移动归属）：`AllocSlotData` 体读 `[esp+0x10]`（caller 0x4207d0 压入参数，最小为 int/指针），
  当前 sig_model 仍无参数；`0x420430/0x420450`（SceneMapPlayer dtor 对，表 0x56aae4）、`0x4208a0` HideAll、
  `0x420910/0x420930`（0x56aaf0 派生类 dtor 对）、`0x4207d0` LoadRoleImage、`0x4209e0` ResetState 仍挂在
  RoleSystem 名下（名称/签名亦未正名；生成器按名字解析到 SceneMap 并加 cast）；0x420930 的 sig_model 仍带 1 参（应为 0 参）。
  后续批次需建立 SceneMapPlayer/0x56aaf0 派生类 vtable 并迁回方法，避免继续在 RoleSystem 下堆错误身份。
- 主库权威 full loop：apply 66.3 / export 299.0 / codegen 204.2 / probe 167.2 / codegen-post 5.3 / match 100.0s；S2 **249/249**、errors **0**、match EXIT=0、L1 **1481**（+4），matched 4416/4707，link 0；基线更新 1477→1481；`check` PASS（0 new errors/7 warnings，N15 10）。复核 `review-scenemap-vtable` 复审 PASS；ev_0682 A/resolved。
- 证据：ev_0682（A/resolved）；参考 ev_0140（0x420270/0x420290 属 SceneMap）。

## 23. 2027-01-01 SceneMapObj / SceneMapPlayer 派生表与方法回迁（L1 1481→1482）

- 病灶：0x56aad8/0x56aae4/0x56aaf0 是连续三张独立 3 槽表。`SceneMapPlayer` 表 0x56aae4
  = `[0x4208a0, 0x4202a0, 0x420430]`（ctor 0x4203c0 写入；complete dtor 0x420450 写表并调用
  0x4208a0/0x420290）；`SceneMapObj` 表 0x56aaf0 = `[0x4209e0, 0x4202a0, 0x420910]`
  （ctor 0x4208f0 写入；complete dtor 0x420930 写表并 jmp 0x420290）。PDB 佐证：
  SceneMapObj size 20 base SceneMap，SceneMapPlayer size 392 base SceneMap。
  此前 0x420430/0x420450/0x4208a0/0x4207d0/0x420910/0x420930/0x4209e0 全部错挂 RoleSystem；
  0x420910/0x420930 在 plan 中都被 declaration_only，SceneMapObj dtor 产物族无定义源（C8）。
- 修复：`SceneMapObj.json` 新增 vtable 0x56aaf0 与 ctor 0x4208f0、0x4209e0 ResetInternal、
  0x420910/0x420930 dtor 对；`SceneMapPlayer.json` 新增 vtable 0x56aae4 与 0x420430/0x420450
  dtor 对、0x4208a0 ResetInternal、0x4207d0 LoadRoleImage；从 RoleSystem 删除这 7 条；
  `entity_decisions.json` 删除 0x420930 的 declaration_only 条目（保留 deleting dtor 0x420910
  declaration_only 为产物侧），并删除 0x4208f0 的 between_std_methods 排除，使 complete dtor 与 ctor 均有定义源。0x420430/0x420910 deleting dtor 恢复 1 参 ABI（params=[int] + void*，binary ret 4/PDB ??_G）；0x420930/0x420450 complete dtor params=[] 正确。派生 slot0 名称按 C9 链律与基类一致为
  `ResetInternal`（方法体语义仍为原 ResetState/HideAll，source 保留说明），sig 按基类
  `int __thiscall()` 归正；`SceneMapObj`/`SceneMapPlayer` ctor 登记 `data/status/ctor_evidence_registry.json`。
- 验证：`check` PASS（0 new errors / 7 warnings；N15 10；仅预存 [D] FAIL 2 类 Role/ScriptObj）。
  worktree full loop（review 修复后最终，Python 3.10）：apply 65.9 / export 299.0 / codegen 218.7 /
  probe 176.0 / codegen-post 5.5 / match 104.9s；S2 **250/250**（新增 `SceneMapObj.cpp` 单元）、
  errors 0、match EXIT=0、L1 **1482**（+1）、matched 4415/4708、link 0（无未解析符号）。
  L1 identity 0x4208f0 `SceneMapObj::SceneMapObj`、0x4209e0 `SceneMapObj::ResetInternal`、
  0x420930 `SceneMapObj::~SceneMapObj` 为 3 个新 L1；0x420430/0x4208a0/0x420910 为同址改名
  （RoleSystem→SceneMapPlayer/SceneMapObj，0 丢失）；另有 0x420430/0x420910 两条重复 L1 行收敛，
  故 net +1。
- 独立复核 `review-scenemapobj` 首轮 FAIL（8 项 must-fix）已修复：deleting dtor 0x420430/0x420910
  恢复 1 参 ABI（params=[int] + void*，binary ret 4 / PDB ??_G）；移除不实 PDB 引用（0x4209e0/0x4207d0）；
  ctor 0x4203c0 的 vptr 写表改 0x56AAE4；source 记录旧注名 ResetState/HideAll；plan provenance 与
  `data/status/declaration_only_audit.json` 改为 SceneMapObj/SceneMapPlayer（0x420270→SceneMap）；删除 ctor_evidence_registry 的过时 RoleSystem 条目；文档补充 0x4208f0
  between_std_methods 排除删除；`ctor_write_table_census_20261116.json` 删除过时 RoleSystem@0x56aad8 条目并补 SceneMap/SceneMapObj/
  SceneMapPlayer 三条 CONFIRMED 证据（stats CONFIRMED 61→63，registry 引用属实）；plan/declaration_only_audit
  中 0x420270 归属由 RoleSystem 改 SceneMap；CHANGE_LOG 同址改名
  数改 3；0x4207d0 sig_note 过期 pending 说明清除。复核已确认 raw 三张表、ctor/dtor 写表、ownership、
  C8/C9、循环与 L1 账均正确。
- 独立复核复审 PASS（无剩余 must-fix；复核确认元数据/计划归属修正不进 codegen，不改变上轮 loop 结果）；证据 ev_0683 A/resolved。
- 主库权威 loop：apply 65.8s / export 300.7s / codegen 211.5s / probe 167.7s / codegen-post 5.4s / match 100.0s；S2 **250/250**、errors 0、match EXIT=0、L1 **1482**（+1）、matched 4415/4708、link 0；基线 1481→1482；review-scenemapobj 复审 PASS。

## 24. 2027-01-01 CCBRoleState 缺参 + CCBStage::GetStatus 返型 + abs32 helper（L1 1482→1484）

- 病灶/证据：`CCBStage::GetStatus` 0x0050a520 原版返回 float（`fld [esi+0x170]; fmul [0x56a610]; cmp eax,1; jne; fsub [0x56aa3c]; ret`，调用点 0x5033ca/0x5033d7/0x5033ec/0x5033f9/0x50354e/0x50355e 后 `fstp/fadd`），注解 `sig_model.return` 原为 int，Hex-Rays 丢掉 x87 返回运算；改 float 后 n_diff 5→2、semantic_match true。
- CCBRoleState 缺参：按 ret N + 调用点 push 数 + decomp `local_vars` 栈槽三证补 16 个方法：AddCommand(+int)、CalcAttackPower/CalcDefensePower(+int,+char)、GetMaxHP/GetMaxMP(+2 int)、CalcMagicAttack/CalcMPRegen/CalcMagicDefense(+char；原版仅读 arg2 低字节)、ProcessSkillEffect/ProcessItemEffect(+char,+int)、CheckBuff/CanUseSkill(+int)、ProcessAttackResult/ProcessMagicResult/CalcPhysicalDamage/CalcMagicDamage(+char,+int)。`GetRole` 0x4f2c30、`GetRoleGPBak` 0x4f2bf0 加 `flags:["noinline"]`（原版 GetMaxHP/MP 直接 call）；`include/pal3/ida_defs.h` `abs32` 由三元式改 `abs(x)`（原版为 MSVC branchless abs `cdq/xor/sub`，三元式生成 test/jge/neg）。
- 验证（worktree `/tmp/pal3_wt_bool`，Python 3.10）：`check` PASS（0 new errors/7 warnings；仅预存 [D] FAIL 2 类）；最终 full loop（`loop_batch5.log`，char 修正后）apply 63.9/export 297.1/codegen 210.9/probe 169.0/codegen-post 5.4/match 100.7s；S2 **250/250**、errors 0、match EXIT=0、L1 **1484**（+2：`CCBRoleState::GetMaxHP(int,int,int)`、`GetMaxMP(int,int,int)`）、matched 4415/4708、link 0；L1 identity 0 丢失。其余 14 个缺参/返型修正无新增 L1（属语义/ABI 修复，零回归，如实报告）。
- 独立复核 `review-ccbrole-batch` 首轮 FAIL：`CalcMagicAttack/CalcMPRegen/CalcMagicDefense` 的 bIncludeDead 原为 BOOL 但原版仅读低字节，已改 char；ev_0684 ref 路径修正为 `CCBStage_GetStatusvoid_0050a520.json`。复审 PASS（仅剩非阻断旧日志时间引用）。ev_0684 A/resolved；主库权威 loop（`arity_main_loop.log`）：apply 65.9/export 305.7/codegen 213.6/probe 166.5/codegen-post 5.1/match 97.4s；S2 250/250、errors 0、L1 1484、matched 4415/4708、link 0；基线 1482→1484。



## 25. 2027-01-01 大批量 arity 修正 + 战斗字符串全局（worktree L1 1484，零新 L1）

- 病灶：planner 34-function arity 批次按 ret N + 调用点 push + decomp local_vars 逐条核对；采用 20 个可证方法（跳过 `UIItem::SetData`、`UI3DModelNode::RenderActorTransform2`、`Scene::CheckCollision`、`TextureLib::CreateFromFile`、`SetRoleHP`、`CCBUICtrl::Update` 以及三个删除式 dtor 形态）：`CCBStage::GetRole(index, nSkillId)`、`CCBStage::Init()`、`AnimCallback_Throw(nVal)`、`Actor::LoadSaveData(nSlotIndex, char *pOutBuf)`、`Object3D::SetupCamera(gbRay*, LONG *pScreenPos)`、`LoadActorModel(nParam, nLod)`、`CameraCtrl::CalcStatPower(nVal, nRoleIdx)`、`UIListBox::Update(deltatime, haveinput)`、`UIScene::GetChildAt/SetTextParam(char*, char)`、`SceneObj::UpdateAutoDelete(deltatime, char)`、`PalScript::FindSaveStateString(char*, char*, int)`、`RoleSystem::GetActorState(float fPosX, float fPosZ, int nVal)`、`RoleSystem::UpdateMoveSubMode(float)`、`PalScriptMgr::CmdRoleMoveSmooth(int)`、`UIBigMap::UpdateTransform(float*)`、`CCBAIWindow::OnMessage(int*)`、`CCBLineupWindow::Create(tagRECT*)`、`CCBRoleState::HandleInput(nRoleIdx, nAction)`、`UITitle_JDHY::SaveData(int)`。
- 关键修复：`Array::Insert/Erase` 3 参修复被**暂缓/回退**（PAL3::FullInit `pNewBuffer` 同槽 14 条同名声明 = 1 char* + 11 void* + 1 int + 1 signed __int32（12 指针型 + 2 整型）；stage3 dedupe 保留最后一个 int 声明导致 C2664；lvars 无法覆盖重复声明）；`UIScene::GetChildAt/SetTextParam` 签名暴露 9 个未标注战斗字符串全局 + `PathName_0`，已按 PE 字节/IDA 名补齐 globals（9 条 aUiCombat* char[26..39] + PathName_0 0x601528 char *[]（PE 0x601528..0x601554 11 项字符串指针表，0x60154c=index9→"SubGame\\Row\\ship_hp.tga"；IDA char[256] 为误判））；`Object3D::SetupCamera` 第二参用 `LONG *` 匹配 `&Point.x`；`stage5_fixup._fix_line_uint_minus_ptr` 加 `-(?!>)` 防 `->` 被当减法（加回归测试 `tests/test_stage5_uint_minus_ptr.py`，3 用例）。
- 验证：`check` PASS（0 new errors/7 warnings）；worktree full loop（`loop_arity5.log`，review 修复后）：apply 68.0/export 314.9/codegen 240.7/probe 170.2/codegen-post 6.1/match 101.0s；S2 **250/250**、errors 0、match EXIT=0、L1 **1484**（相对 main 1482 +2，均来自 §24 的 GetMaxHP/GetMaxMP；本批 20 arity + 字符串全局 + LONG* + minus guard 零新增 L1，零丢失）、matched 4415/4708、link 0；所有断言满足。L1 identity 0 丢失。
- 独立复核 `review-arity-batch` 首轮 FAIL（PathName_0 误判为 char[256]、minus 回归测试双括号空转、方法计数/笔记/文档不精确）；已修复：PathName_0 改 `char *[]` 指针表、测试改单括号 `->` 形态、计数改 20、pNewBuffer 计数纠正、3 个 CalcMagic* sig_note BOOL→char、FindSaveStateString/GetActorState 笔记与类型归正；复审 PASS；ev_0686 A/resolved；主库权威 loop（`arity_main_loop.log`）：apply 65.9/export 305.7/codegen 213.6/probe 166.5/codegen-post 5.1/match 97.4s；S2 250/250、errors 0、L1 1484、matched 4415/4708、link 0；基线 1482→1484。ev_0685 因 PathName_0 char[256] 误读标 contradicted，由 ev_0686 取代。债务：`Array::Insert/Erase` 3 参 + pNewBuffer 同名 lvar 分型（需通用 lvar 分型/改名）、`CCBUICtrl::Update` 0x51b8c0 与 CCBItemWindow/CCBMagicWindow 表归属、`CCBStage::GetData` 转发等。

## 26. 2027-01-01 static/cdecl + 缺参 + 音乐指针全局大批量（worktree L1 1484→1486；主库权威 L1 1484→1485）

- 病灶/证据（17 个 static/cdecl 转换）：按 binary ret 0 + caller-clean（调用点 push 实参/add esp、不装载 ecx）+ decomp body 无 this 访问 + 不在已标注 vtable，将以下方法 cc thiscall→cdecl 并加 `flags:["static"]`：Actor::SortAnimData 0x41f2d0；CCBLineupWindow OnMessage 0x51d340 / Update 0x51d3f0 / SetFaceLineup 0x51d610；PalScript InitParticleSlht 0x410840 / ConstructStringObj 0x4314f0（2 参：+int *pSrc）；PtrArray CopyRange 0x433dc0 / InitFromStream 0x434130 / FindByName 0x4343f0；RenderTarget3::ResetAndRender 0x4b66b0；RoleCamera CheckCollision1 0x41e7d0 / CheckCollision2 0x41ea00；RoleSystem GetAnimOffset 0x4126d0 / AddVec3ToTarget 0x418970（3 参：+float *pAdd）；SceneObj StringCopyReplace 0x53ee60 / LoadFromConfig 0x53ef60；UIScene ProcessInput 0x4235b0。PalScriptMgr::CmdRoleMoveDirect 0x42e6c0 因 body 使用 this 跳过；Actor::CompareModelName 0x538d20 因调用点/体效应回退（最终零修改）。
- 缺参/返型 8 项（ret N + 调用点 push + body 栈槽三证，逐条 A）：CCBRoleState::SetRoleHP 0x4f2910 +int（body v11 [ebp+0Ch] 供 CheckBuff；ret 0xc）；CCBSystem::FindFreeThread 0x4dc650 +int（v16 [ebp+28h]；ret 0x28=10 参）；CameraCtrl::HandleCameraEvent 0x48c610 +int（v27 [ebp+0Ch]；ret 0xc）；GeomNode::DestroyChildren 0x4d0a80 +5 int（v10..v14 [ebp+8..18h]；ret 0x18=6 参）；Scene::CheckCollision 0x421020 +2 int（body pResult/nFlag/y；ret 0x10=4 参）；UIItem::SetData 0x4a14d0 +3 int（ABI-only，body 只 AllocObject、无参数用点；ret 0x10=4 参，证据仅 ret/调用点）；UIListBox::SetSelTexture 0x43dd60 +int（第 6 参 body 已使用：v7=a7; if(a7) OpenBaseFile/GetTexture/LoadTexture/OpenNULLFile；ret/调用点齐）；gbBinkVideo::PlayCPKStream 0x53ea80 +`char *pszPath` + `int nVal2`（body CPK::Open((const char*)a3) / PlaySoundStream((char*)a3,a4)，ret 0xc）。`SceneObj::StringCopyReplace` 返型 `signed __int32`→`int`（apply 接受，语义相同）；`Actor::BuildCollisionMesh` lvars `pVal: Array`→`char`（全新 decomp 暴露 `pVal=*(v20-129)` char 赋值，基线 Array 导致 Actor.cpp C2679）。
- 6 个音乐路径指针全局（PE 字节 + decomp 唯一使用点；`char *` 单指针，`mov eax,ds:addr` 载入；常量值指向字符串）：0x5e2c34 `g_pszCUtilMusicPI23`（CUtil::InitGameSystems 0x52352b；值 0x583654 "Music\PI23.mp3"）；0x598c0c `g_pszCCBUIPanelMusicPI01`（CCBUIPanel::InitPanel 0x4462c0；0x583644 "Music\PI01.mp3"）；0x5b20b4 `g_pszUISceneFrmMusicPI23`（UISceneFrm::InitGameUI 0x4593c0；0x583654）；0x59dd00 `g_pszUIScenePanelMusicPI01`（UIScenePanel::CreateSettingsUI 0x44c120；0x583644）；0x5e9310 `g_pszBinkSceneAudioPI23`（gbBinkVideo::InitSceneAudio 0x527f50；0x583654）；0x5f2718 `g_pszBinkEndScreenPI24`（gbBinkVideo::InitEndScreen 0x52ed30；PE 值 0x583634 "Music\PI24.mp3"）。PlayCPKStream 签名修复后由这些调用点暴露；此前 link_arity4 真缺口 6（declared_undefined 6）→ 本批 link 0。
- 独立复核 `review-static-arity` 首轮 FAIL 及修复（2027-01-01）：`RoleSystem::AddVec3ToTarget` 补第三参 `float *pAdd`（binary [esp+18h]）；`PalScript::ConstructStringObj` 补第二参 `int *pSrc`（binary [esp+28h]，caller 0x43114e push 2）；0x5f2718 值实为 0x00583634→`Music\PI24.mp3`，全局改名 `g_pszBinkEndScreenPI24`；`UIListBox::SetSelTexture` 第 6 参并非未使用（已用），修正 note；`Actor::BuildCollisionMesh` 过期 lvars_note 改为 pVal char；17 个 static 方法的 name_note/sig_note 旧 thiscall/mangle 描述加 supersede 修正；`Actor::SortAnimData`/`RenderTarget3::ResetAndRender` 去除 body 未用的误加参数（caller push 0）；`g_pszCUtilMusicPI23` source 修正（0x53df70=GetInstance，PlayCPKStream=0x53ea80）。must-fix 修复后 worktree full loop（`loop_static_arity7.log`，Python 3.10）：apply 65.6 / export 304.9 / codegen 237.7 / probe 185.6 / codegen-post 5.3 / match 100.9s；S2 250/250、errors 0、match EXIT=0、L1 1486、matched 4415/4708、link 0；check PASS。
- 验证：`check` PASS（0 new errors/7 warnings；预存 [D] FAIL 2 类）。worktree full loop（`loop_static_arity7.log`，Python 3.10，review must-fix 修复后）：apply 65.6 / export 304.9 / codegen 237.7 / probe 185.6 / codegen-post 5.3 / match 100.9s；S2 **250/250**、errors 0、match EXIT=0、**L1 1486**（+2）、matched 4415/4708、link 0；L1 identity 0 丢失。worktree 新增 L1：`RoleSystem::CheckWidgetReady(int)`（0x4180b0）、`gbBinkVideo::PlayCombatMusic(char *)`（0x53e680）；其余 static/arity 参数修正为零新 L1 的语义/ABI 修复。`PlayCPKStream` 生成的调用点已改为 `(char *)(g_psz...)`，不再出现 6 个 `off_` 未解析符号。
- 主库权威 full loop（合并 `3c4c912bb` 后）：apply 66.5 / export 301.0 / codegen 218.3 / probe 175.2 / codegen-post 5.2 / match 98.4s；S2 **250/250**、errors 0、match EXIT=0、**L1 1485**（+1，仅 `gbBinkVideo::PlayCombatMusic`）、matched 4415/4708、link 0；随后 `--skip-ida-if-fresh` 复跑（codegen 215.1 / probe 166.5 / codegen-post 5.3 / match 101.7s）断言满足 L1 1485。主库/worktree 唯一差异为 `RoleSystem::CheckWidgetReady(int)` 0x4180b0：worktree IDB 的本地变量是旧状态 `int actionId[19]`（显式 gbMatrix4 ctor 在 null 检查后）→ L1；主库 IDB 是 `gbOBBox v4`（声明处 ctor 被提到 null 检查前）→ partial n_diff 84。该差异来自 IDB 本地变量状态而非 annotation，**主库 1485 为权威基线**（AGENTS 已更新 1485）；worktree 1486 仅作候选记录。review-static-arity 复审 PASS；ev_0687 A/resolved（claim 记录 worktree 1486；主库权威 1485）。



## 27. 2027-01-01 RoleSystem UIListBox base + vtable 0x570890 + dtor/Update/OnMessage（worktree L1 1486；主库权威 L1 1486）

- 病灶/证据：`RoleSystem.json` 原 bases UIWnd、无 vtable、0x44 `m_pVTable`（与 UIListBox 0x44 `m_selcolor` 冲突）、0x531d20 名 `SetData` 无 ctor flag。binary：`0x531d20` 调用 `UIListBox::UIListBox 0x43dcd0`（@0x531d3e）并写 vtable `0x570890`（@0x531e27）；complete dtor `0x531e70` 写 `0x570890` 并调 `UIListBox::~UIListBox 0x43dd10`；deleting dtor `0x531e50` 调 `0x531e70` 后 `operator delete`。raw vtable `0x570890` slots = `[0x445e70,0x524970,0x532710,0x43de40,0x445b90,0x531e50,0x5329a0]`。`0x524970` 为共享 ICF Render thunk（jmp `UIListBox::Render 0x43ddf0`），owner=`CCBRoleState`（不新增 RoleSystem method entry，保留 vtable slot 并落 dossier）；`0x532710` = `Update` override 0x445c60；`0x5329a0` = `OnMessage` override 0x445d10（body: a2==1000 → HandleDllEntryRoleSystem，否则 UIWnd::OnMessage）。
- 修改：bases UIWnd→UIListBox、base_size 72、删除 0x44 `m_pVTable`；补 vtable 0x570890；ctor 0x531d20 改名 `RoleSystem` + flags ctor；补 deleting dtor 0x531e50（void* / params[int]）、complete dtor 0x531e70（void / params []，`role=complete_dtor`，无 product_of）；Update/OnMessage override；`data/status/bases_adjudications.json` 增加 RoleSystem 基类裁决条目（ctor call 0x531d3e）；`data/status/dossier_pending.json` 增加 RoleSystem 0x524970 shared-thunk 条目；`data/status/ctor_evidence_registry.json` + `data/status/ctor_write_table_census_20261116.json` 登记 RoleSystem ctor（CONFIRMED 63→64）。
- 验证：`check` PASS（0 new errors/7 warnings；N15 11→10；仅预存 [D] FAIL Role/ScriptObj）。worktree IDB 从主库 `ddf730482` 同步（移除旧 `int actionId[19]` local 导致的 CheckWidgetReady 假 L1）；full worktree loop（`loop_rolesystem2.log`，Python 3.10）：apply 64.9/export 300.1/codegen 212.4/probe 167.1/codegen-post 5.3/match 101.0s；S2 **250/250**、errors 0；match **EXIT=1**（ratchet 1487→1486，唯一丢失为旧 IDB 的 `CheckWidgetReady` 假 L1，新增 L1 0）；随后显式 `match --rebaseline` 接受 1486（reason: IDB reset to main ddf730482...; RoleSystem +1 scalar deleting dtor）。相对主库基线 1485：**+1 `RoleSystem::scalar deleting destructor`，0 丢失**；matched 4419/4707、link 0。
- 主库权威 full loop（合并 `6eb857567` 后）：apply 63.4 / export 292.6 / codegen 212.1 / probe 167.3 / codegen-post 5.1 / match 100.0s；S2 **250/250**、errors 0、match EXIT=0、**L1 1486**（+1）、matched 4419/4707、link 0；基线 1485→1486；AGENTS 基线同步 1486。ev_0688 A/resolved。
- 独立复核 `review-rolesystem` 首轮 FAIL（loop 结果误报 match EXIT=0/0 lost；ctor 调用点应为 0x531d3e；N15 11 未登记 ctor；RoleSystem note/vtable source 过期；complete dtor product_of 退休字段）已修复；复审 PASS。ev_0688 A/open。

## 28. 2027-01-01 complete-dtor noinline 批次（13 类；worktree L1 1486→1501）

- 病灶：14 个 call-form deleting dtor 的原始 `??_G` 直接 `call` complete `??1`（PE call target 验证），但当前生成把 `~Cls()` 定义与 `??_G` 放在同一 TU，`/Ob2` 将 complete dtor 内联进 deleting dtor（典型 SceneMap 0x420270 30B：原版 `call 0x420290`，编译后 `mov [ecx],vtable`）。
- 方案（planner 验证 VC6）：使用既有 `noinline` 注解 flag（transform.py 生成 `#pragma inline_depth(0)` + `#pragma auto_inline(off)` 包裹 complete dtor 定义），无需改 codegen；不采用 TU 拆分（会复制 COMDAT `??_G` 行并扩大 partial/L1）。
- 修改：13 类 complete dtor 加 `noinline` + `flags_evidence`（ev_0690）：AStarPathFinder 0x401050、CCBPanelSlot 0x4431d0、CEffect 0x4c5d70、OpcodeEntryState 0x432980、PalScriptAnimTimer 0x438eb0、PalScriptBlendTimer 0x411ba0、RoleAtt 0x450eb0、SceneMap 0x420290、SceneObjParam 0x533da0、TextureLibBase 0x53f4f0、gbChain1DNode 0x4b70b0、RenderTarget3 0x4b6ca0、UIWnd 0x445b40。RenderTarget 排除（0x4870c0 注解为 InitNPCPanel complete_dtor、0x4bdac0 为另一 complete dtor，归属/语义未定）；WeatherEffectNode 4 与 6 adjustor thunk 不在本机制。
- 验证：`check` PASS（0 new errors/7 warnings；仅预存 [D] FAIL Role/ScriptObj）。worktree full loop（`loop_dtor_noinline.log`，Python 3.10）：apply 59.3 / export 297.3 / codegen 211.7 / probe 164.5 / codegen-post 5.4 / match 100.1s；S2 **250/250**、errors 0、match EXIT=0、**L1 1501**（相对主库 1486 **+15**）、matched 4419/4707、link 0；L1 identity 0 丢失。+15 = 12 个唯一 deleting dtor VA + 2 个 complete dtor（AStarPathFinder 0x401050、CEffect 0x4c5d70）+ SceneObjParam deleting row 0x533d80：该 row 由 partial→L1，但同 VA 的重复 `??1SceneObjParam` row 仍 partial（complete 0x533da0 仍 partial），故 14 个唯一 partial VA 消失（12 deleting + AStar/CEffect complete），而 L1 计数为 +15。reviewer 纠正了“SceneObjParam deleting 未变 / 重复行计数”的旧表述。环断言因期望 L1 1486 实得 1501 报 exit 1（非回归）。
- noinline 的第二效应：transform.py 的 `inline_depth(0)/auto_inline(off)` 也会抑制 complete dtor **体内**的成员调用内联；本批生成体除 pragma 外与 baseline 字节一致，但 AStarPathFinder/CEffect complete dtor 由此成为 L1（RoleAtt n_diff 50→4、UIWnd 68→20），无其他非目标 partial 变化，本批收益为正；未来 noinline-dtor 候选须同时评估 callee-inlining 效应。现有 `tests/test_noinline_flag.py` 仅覆盖 wrapper/文本/无 flag 等价，无 deleting-specific/MSVC 行为回归测试（本批未改 transform 代码，属覆盖缺口）。
- 证据：ev_0690 A/open（主库台账；ev_0689 因旧计数表述被标 contradicted）；13 条 complete dtor 的 `flags_evidence` 均记录 ev_0690 与 deleting→complete 调用目标（PalScriptAnimTimer/gbChain1DNode 原有证据追加保留）。独立复核 review-dtor 首轮 FAIL 仅文档/证据项（缺 2 条 flags_evidence、SceneObjParam 计数错、ev refs 不全、未说明 noinline 体内效应/testing gap）；已修复，复审 PASS。主库权威 full loop（合并 `5722ed108` 后，`/tmp/main_dtor_noinline.log`）：apply 66.4 / export 302.7 / codegen 208.1 / probe 167.6 / codegen-post 5.3 / match 100.6s；S2 **250/250**、errors 0、match EXIT=0、**L1 1501**（+15）、matched 4419/4707、link 0；基线 1486→1501；ev_0690 A/resolved。

## 29. 2027-01-02 UI 类族归属重裁（UIButton/UIButtonEX/UIButtonEXA/UIProgressBar/UI3DCtrl/UIFlexBar/UIScenePanel/UICaption/NameSys）

- 病灶：UI 类族 vtable/ctor/方法/字段归属大面积错位（旧注解把 UI3DCtrl/UIFlexBar/UIButton/UIButtonEXA/UIButtonEX/UIProgressBar 的 vtable/ctor/方法互相错挂；UIButton/UIProgressBar 字段布局与 PDB 不一致；UIScenePanel vtable 0x56B018 实为 UIButtonEX；UICaption 的 0x56AFA4/0x56AFB0 实为 ArraySlots 第二基表/主表）。binary/PDB 证据：ctor 0x439030→vtable 0x56AC20(UI3DCtrl,308B)；0x43D830→0x56ACFC(UIFlexBar,84B)；0x43A770→0x56AC70(UIButton,344B)；0x43B3E0→0x56AC90(UIButtonEXA,376B)；0x43F7F0→0x56AD64(UIProgressBar,244B)；UIScenePanel ctor 0x44BA60 写 0x56AFFC；UIButtonEX 嵌入 UIScenePanel，vtable 0x56B018；ArraySlots ctor 0x44A790 写主表 0x56AFB0 与第二表 0x56AFA4（均属 ArraySlots 建模，当前挂账；非 PalScriptWaitObj 注解）。
- 修改：按类重挂 vtable/ctor/dtor/override（UI3DCtrl/UIFlexBar/UIButton/UIButtonEX/UIButtonEXA/UIProgressBar/UIScenePanel/UICaption/NameSys），UIButton/UIProgressBar 字段按 PDB 重建；删除 `entity_decisions.json` 中 0x44BDA0/0x43B4D0 declaration_only 两条（complete dtor 成为定义源）；`UICaption.json`/`UIScenePanel.json` 删除误挂 vtable（0x56AFA4/0x56AFB0/0x56B018），`NameSys.json` 移出 ctor。ArraySlots vtable 0x56AFB0（主表）/0x56AFA4（第二表）均未建模，作为债务挂账（此前仅误挂在 UICaption/PalScriptWaitObj 空表，未新增代码影响）。
- 验证：`check` PASS（0 new errors/7 warnings；仅预存 [D] FAIL 2 类 Role/ScriptObj）。worktree full loop（`loop_ui_family5.log`，Python 3.10）：codegen 210.7 / probe 170.1 / codegen-post 5.3 / match 101.5s（apply/export 经 freshness stamp 跳过）；S2 **252/252**（+2：新增 UIButtonEX.cpp/UIButtonEXA.cpp/UIFlexBar.cpp，NameSys.cpp 删除）、errors 0、match EXIT=0、**L1 1490**、matched 4414/4682、link 0。
- L1 账目：相对主库 1501，**唯一 L1 VA 1482→1483（+1，新 0x44BE40 UIScenePanel deleting dtor），唯一地址零丢失**；行数 1501→1490 是因为旧注解把 0x439110（5 行→1，UI3DCtrl）与 0x43F950（9 行→1，UIProgressBar）的共享 ICF 别名重复计为 L1（共 12 行重复），本批纠正归属后去重；不是真实 L1 退化。matched 4414/4682（population 变）需主库显式 rebaseline 说明。
- 复核 `review-ui-family` 首轮 FAIL 的 must-fix 已修复：UIButtonEX/UIButtonEXA 补 slot8（0x43B060 CreateTextureWidget、0x43B570 CreateLabelWidget）；UIScenePanel 补 vtable 0x56AFFC（7 slots）；UIScenePanel 0x44C910 Destroy→HideAll（slot3 UIWnd::HideAll 契约）、0x44DAC0 PostRender→Render（void）、0x44DB70 StopAllSounds→Update（BOOL, int, int）；UIButton/UIButtonEX/UIButtonEXA/UIFlexBar 旧归属/旧基类注记与 source/name_note 更新；UICaption 0x4461F0 保留为 **compiler-thunk carrier**（实为 UIButtonEXA dtor adjustor thunk：add ecx,0x60; jmp 0x43B4D0；移除会让 0x4461F0 失去 L1，故保留于 UICaption methods 并注明非业务方法）；UICaption 旧 `_phantom_tables_removed`/`_purge_reverted`/`table_addr_authority` 元数据与 size_evidence 清理；PalScriptWaitObj 0x56AFA4 归 ArraySlots 第二基表，ArraySlots 0x56AFB0/0x56AFA4 挂账；UIGameFrm 0x56AFB0 成员注记改为 ArraySlots；ev_0691 refs 增补 entity_decisions。NameSys 说明明确：0x43A770 InitUIWidget 实为 UIButton ctor，NameSys 无 vtable；population 对账：symbols 4707→4682（−25）、matched 4419→4414（−5）、unmatched 563→544（−19）、partial 2664→2666（+2）；N15 13 类无 ctor 证据为既有/新增 advisory（含 UIButtonEX/EXA/UIFlexBar）；completeness advisory filler 101→102、hole bytes 114539→124131 已记录；UICaption 96B vs PDB 132B 为既有结构债务。
- 验证修正：尝试把 UIWnd+54 个 Update override 的 param0 int→float 以解决 C9（ev_0692），实测 loop8 L1 1490→1489（9 个 Update 丢 L1、9 个同址新 L1），确认不能全局改基类签名；已全部回退 int，ev_0692 contradicted。随后 loop9 只丢 `UICaption::DestroyPanel` 0x4461F0（移除 carrier 所致）；恢复 carrier 后 loop10（Python 3.10，`loop_ui_family10.log`）：apply 65.6 / export 300.0 / codegen 213.4 / probe 169.5 / codegen-post 5.3 / match 100.6s；**S2 252/252、errors 0、match EXIT=0、L1 1490、matched 4414/4682、link 0**，断言全部满足；`check` PASS（0 new errors/7 warnings；仅预存 [D] FAIL 2 类 Role/ScriptObj）。证据 ev_0693 A/open（ev_0692 contradicted）。独立复核 `review-ui-family` 复审最终 **PASS**（5 项文档/证据 must-fix 全部关闭；仅剩非阻塞历史文本建议已同步）。最终树（元数据与 UI3DCtrl vtable slot5 名称修正后）再跑完整 worktree loop（`loop_ui_family11.log`）：apply 67.5 / export 308.0 / codegen 216.1 / probe 173.8 / codegen-post 5.4 / match 103.5s；**S2 252/252、errors 0、match EXIT=0、L1 1490、matched 4416/4682、link 0**，断言全部满足；主库合并 `0b243af45` 后权威 loop（`/tmp/main_ui_family.log`）：apply 66.8 / export 307.9 / codegen 215.4 / probe 182.4 / codegen-post 5.4 / match 106.2s；**S2 252/252、errors 0、match 读数 L1 1490、matched 4416/4682、link 0**。match ratchet 1501→1490 首次 exit1（8 个同址改名行 + 12 重复 ICF 行合并），已用 `pipeline/cli.py match --rebaseline` 显式推进基线到 1490（理由：唯一 L1 VA +1=0x44BE40，12 重复别名行去重，非退化）；AGENTS 基线改为 250?→ 252/252、L1 1490。codegen-post 的 compile_regression 旧基线 249/249 为已知恒红（现 S2 252/252），未阻断。
- 复审剩余文档/证据修正（2027-01-02）：UIButtonEXA vtable source 改 9 slots（含 slot8 0x43B570）；UIScenePanel 0x44DAC0/0x44DB70 清除旧 adjudication=rejected，name_note 更正 Render void 契约与 Update param0 float-bits/int-sig（ev_0692 已证伪全局 float）；PalScriptWaitObj 0x56AFA4 slot0 name_note/source 与 vtable source 改归 ArraySlots（0x44AB40 adjustor thunk→0x44A7D0）；UIButtonEX 0x43B060 补 A 级 provenance/source/name_note（自 UIScene 迁入，vtable slot8，body 读 UIWnd 字段+UITextureArray）；本文件 §29 第 708-709 行旧“PalScriptWaitObj 第二表/ArraySlots 债务仅 0x56AFB0”措辞已同步更正。

## 30. 2027-01-02 complete-dtor noinline 批次二（14 类生效，4 类无操作已回退；worktree L1 1490→1499，+9）

- 机制（ev_0690）：原版 complete dtor 调用同 TU helper（`HideAll`/`ReleaseTexture` 等），`/Ob2` 将 helper 内联，导致 deleting/complete dtor 形状与 original 不同；给 complete dtor 标 `flags:["noinline"]` 后 `#pragma inline_depth(0)/auto_inline(off)` 恢复原 call/EH 形状，无 codegen 代码变更。本批最终 14 个 complete dtor 生效，每个 `flags_evidence` 记录 orig size/n_diff + 实际 helper VA/名称；另 4 个（UIRoleDialog 0x4a1410、UISceneMap 0x450090、RoleCameraCtrl 0x450ad0、UIEmote 0x44e5e0）经复核为无操作（helper 已在别处 noinline / 跨 TU / CRT 数组析构），已恢复 main 原条目（移除本批新增 noinline；原有 flags_evidence 若存在则保留），不纳入生效计数。
- 变更（14 生效）：UIListBox 0x43dd10、UIScene 0x43be30、UIPushButton 0x4407c0、UIProgressBar 0x43f970、CCBControlWindow 0x51acb0、CCBItemWindow 0x51a3b0、CCBMagicWindow 0x51b690、CCBUICtrl 0x519380、CCBFiveNimbusWindow 0x519b60、UIButton 0x43a810、UIMap 0x4411d0、UI3DCtrl 0x439130、CCBStageScene 0x5100d0、SceneMapPlayer 0x420450（annotation-only；14 个 struct JSON）。
- 验证：首次 loop 在 codegen-post 因 `data/status/compile_baseline.json` 仍为 UI 批前的 249/249 而失败（当前 probe 252/252；249→252 差为 +SceneMapObj.cpp、+UIButtonEX/EXA/UIFlexBar、−NameSys.cpp），确认无真实编译回归后按 `--update-baseline` 刷新为 252/252；重跑 `loop --skip-ida-if-fresh`（`loop_dtor_noinline2b.log`）：codegen 229.9s、probe 182.5s、codegen-post 5.8s、match 108.9s；S2 252/252、errors 0、match EXIT=0、L1 **1499**（+9，0 lost）、matched 4416/4682、link 0。该 loop 的 `--expect-l1 1490` 断言按预期失败（实得 1499）；复核修复后再次完整 worktree loop（`loop_dtor_noinline2c.log`）：apply 83.6 / export 348.2 / codegen 225.3 / probe 186.7 / codegen-post 5.4 / match 115.4s；S2 252/252、errors 0、match EXIT=0、L1 1499、matched 4416/4682、link 0；`--expect-l1 1490` 断言同样按预期失败（实得 1499），记录在此。最终证据恢复改动后的全量 worktree loop（`loop_dtor_noinline2d.log`）：apply 70.1 / export 331.8 / codegen 250.1 / probe 203.0 / codegen-post 5.9 / match 103.4s；S2 252/252、errors 0、match EXIT=0、L1 1499、matched 4416/4682、link 0；`--expect-l1 1490` 断言按预期失败（实得 1499），作为最终树验证记录。main 权威 loop（cherry-pick `427577d7e` 后）：apply 71.2 / export 386.3 / codegen 260.5 / probe 201.1 / codegen-post 6.0 / match 113.6s；S2 252/252、errors 0、match EXIT=0、L1 1499、matched 4416/4682、link 0；codegen-post 的 compile_regression 已知恒红（249/249 陈旧，确认无真实回归后刷新为 252/252）按 TOLERATED 记录；L1/S2 断言全部满足。
- 新增 L1（9）：`UIScene::~UIScene` 0x43be30、`UIListBox::~UIListBox` 0x43dd10、`UIProgressBar::~UIProgressBar` 0x43f970、`UIPushButton::~UIPushButton` 0x4407c0、`CCBUICtrl::~CCBUICtrl` 0x519380、`CCBFiveNimbusWindow::~CCBFiveNimbusWindow` 0x519b60、`CCBItemWindow::~CCBItemWindow` 0x51a3b0、`CCBControlWindow::~CCBControlWindow` 0x51acb0、`CCBMagicWindow::~CCBMagicWindow` 0x51b690。剩余 5 个 partial 因 noinline 改善（byte diff 缩小）：UIButton(44→30)、UIMap(54→31)、UI3DCtrl(63→25)、CCBStageScene(128→95)、SceneMapPlayer(47→16)；4 个无操作项保持原 diff（UIRoleDialog 61、UISceneMap 36、RoleCameraCtrl 31、UIEmote 47）。成员 dtor 调用仍可能被 stage1 剥除（Batch 2 方向）。
- 证据：ev_0696 A/resolved（ev_0694 经复核 contradicted，ev_0695 refs 由 ev_0696 补全；main loop ev_0697 A/resolved；refs 见主台账：本批 18 个 struct JSON + 审计文档 + CHANGE_LOG + s4_diff_detail + loop2b/2c/2d 日志 + test 日志）；`tests/test_noinline_flag.py` 3 passed（/tmp/test_noinline_flag.log）；check PASS（0 new errors/7 warnings；D fail only pre-existing Role/ScriptObj）。

## 31. 2027-01-02 返型/调用约定/缺参批量（Batch 3；worktree L1 1499→1501，+2）

- 病灶：Batch 3 候选为 annotation 层的 ret-N/调用约定/缺参/类型错误（非 per-function codegen hack）。以 `data/status/s4_diff_detail.json` + disasm/调用点/体证据逐条裁决；planner 的 27 行报告作为候选清单，实际只落有硬证据且无冲突的条目。
- 修改（最终 12 struct JSON + globals.json）：
  - `Actor::CompareModelName 0x538d20` 改为 static cdecl `(char *, char *)`（callers 0x538de8/0x53905a/0x5395fb push 2 args/add esp,8，无 ECX；binary ret c3；body `strcmp`）。
  - `ScriptSystem::UpdateTimers 0x411f60`、`InputSystem::ProcessMouse 0x41c540` 改 thiscall（call sites set ECX），`Scene::UIUpdate` 因此恢复 L1。
  - `CCBStage::IsTaskValidButNotFinish 0x4fcd50` thiscall + 1 个 `unsigned char *result` 参数；`CCBStage::IsSubTaskValid 0x4fd1a0` 保留 1 个 int 参数（body 只读 this；ret 4）。
  - `BINK::SetVideoRect 0x4517a0` `(tagRECT *pRect, char bFlag)`；`LineupUI::DispatchCmd 0x480450` `(BOOL bFlag, unsigned char)`；`SceneMap::AllocSlotData 0x4202a0` `(NavTileLayer *)`（body 读 offset 0x98/0x9c）；`SceneMapPlayer::LoadRoleImage 0x4207d0` 同步 `NavTileLayer *pLayer`。
  - `UIScene::GetChildCount 0x43fa00` `(const char *lpString, char bFlag)`；`NPC::HandleAIMessage 0x517ac0` 空参数；`ArcLocaleRole::GetScreenLeft 0x5350c0` 空参数；`ScreenEffectNode::RenderActorTransform 0x4b80c0` 1 个指针参数。
  - 回退：`Array::Insert/Erase` 新增 void* 参数导致 PAL3.cpp 多处 C2664（decomp 调用方为 int 表达式），整批回退；`CCBUICtrl::Update` 因与 0x519660 重复候选签名冲突回退。
  - globals：`0x005a665c g_szTimeBackgroundPath char[20]`（PE .data `ui\scene\timebk.tga`，CJ_FindFile `String` 碰撞）；4 个 combat 字符串 `aUiCombatStateP` 0x5deec0 char[28]、`aUiCombatStateS_2` 0x5deedc char[32]、`aUiCombatResult_4` 0x5df474 char[32]、`aUiCombatContro_29` 0x5df608 char[48]（PE 字符串 + pointer table 0x570414/410/348/2fc 引用；修复 link unresolved 4）；loading 路径指针表 0x5a6234..0x5a6244 共 5 项 `g_pszLoadingScreen1..5 const char*`（0x5a6234/38/3c 被 UILoadingFrm::InitFullScreen 引用，删除会 C2065；4/5 项补全表；与 0x5a665c `String` 是不同全局）。
- 验证：`check` PASS（0 new errors/7 warnings；D fail only pre-existing Role/ScriptObj 2 类）。worktree full loop `loop_batch3g.log`（Python 3.10；apply 66.7 / export 305.0 / codegen 213.0 / probe 166.1 / codegen-post 5.1 / match 101.1s）：S2 **252/252**、errors 0、match EXIT=0、L1 **1501**（相对主库 1499 **+2**，0 丢失）、matched 4416/4682、link 0；基线断言全部满足。新增 L1：`Scene::UIUpdate(double)` 0x420150、`Actor::CompareModelName(char *,char *)` 0x538d20；其余本批 annotation 改善语义/ABI 但未额外新增 L1（如 CCBStage/BINK/LineupUI/SceneMap/UIScene/NPC/ArcLocaleRole/ScreenEffectNode）。
  - 过程备注：曾试删 0x5a6234/38/3c loading 指针（reviewer 误判为错加），`loop_batch3f` 因此 S2 251/252、3 个 C2065（UILoadingFrm 引用 g_pszLoadingScreen1/2/3）、link unresolved 4；随后按 PE 表 0x5a6234..0x5a6244 恢复 5 项 `g_pszLoadingScreen1..5`，`loop_batch3g` 全绿。review 的 must-fix（loading 表）以保留 5 项表为正确结论（0x5a665c `String` 与 0x5a6234 指针表是两个不同全局）。
- 主库权威 loop（合并 `92a5c9cb0` 后）：apply 67.2 / export 303.6 / codegen 212.1 / probe 176.1 / codegen-post 5.7 / match 104.2s；S2 **252/252**、errors 0、match EXIT=0、L1 **1501**（+2，0 丢失）、matched 4416/4682、link 0；基线断言全部满足（`/tmp/main_loop_batch3.log`）。
- 证据：ev_0698 A/resolved（worktree/review 结论）+ ev_0699 A/resolved（主库权威 loop）；本批 12 struct JSON + globals.json（5 loading + 1 timebk + 4 combat 字符串/指针宏）+ s4/diff detail + loop_batch3g.log（失败对照 loop_batch3f.log）+ check_batch3g.log；合并 `92a5c9cb0`。

## 32. 2027-01-03 Batch A sig_model arity/cc 修正（10 struct JSON；L1 1501 持平）

- 病灶：planner Batch A 的 ret-N/调用约定/参数列表问题属 annotation 层；逐条用 binary ret N + 调用点 push 数 + decomp 体内用点复核。`CCBSystem::PassCmdToThread 0x515200` 改为 `(int)` 时与现有 0x514fe0 `PassCmdToThread(int)` 同名同签名冲突（CXX_GATE + C8 duplicate），整条回退，保留原 `(int nThreadIndex, tagCmdData *pCmdData)` 签名。
- 生效的 12 项（10 个 struct JSON）：
  - `RoleSystem::ApplyMoveStep 0x411e00`：ret 8 = 一个 double 栈参（删 nVal/fVal/bCollide）；`lvars reg_EAX="gbVec3D *"` 恢复 `_EAX = &_ESI->m_vTargetRotation` 的真指针类型，修 stage5 F83 降为 unsigned long 导致的 C2664（调用 `UpdateMovement(_ESI,_EAX)`）。
  - `RoleSystem::AdvanceToTarget 0x413850`：ret 0，5 个出口均设整数 eax（mov eax,1 / xor eax,eax），调用点 test eax → 返回 `int`，参数 `[]`。
  - `RoleSystem::UpdateMovement 0x414350`：ret 4 = 一个 `gbVec3D *` 栈参，3 个出口 eax=1/1/0，调用点 test eax → 返回 `int`。
  - `ParticleEffect::LoadSceneFile 0x4ba510` → thiscall `(const char *pszName)`（第二参未用）。
  - `CEffSParticle::SetTimeScale 0x4d5790` / `EffBinkNode::DestroyEffAudio 0x4c1f70` / `EffMultiPassNode::BeginNextPass 0x4c2700`：三者 body 为 scalar-deleting-destructor 形状（vptr 写 0x56fb70/0x56f6b0/0x56f704、释放 task array、test BYTE PTR [esp+8],1、条件 operator delete(this)、mov eax,esi、ret 4），参数是 delete-flags 而非指针 → 参数改 `unsigned int`；因原名称/返回语义未重新证明，`evidence_level` 降至 prior 值（CEffSParticle=unverified，EffBinkNode/EffMultiPassNode=binary_vtable_slot），旧名/返回债务写入 sig_note。
  - `PalScriptMgr::CmdRoleMoveDirect 0x42e6c0` → thiscall `()`（pData 未用，调用点不 push）；`EffObjectPool::ReleaseObjects152 0x4c1490` → thiscall `(int)`（body 读 `[ebp+4]` flag）；`UI3DModelNode::RenderActorTransform2 0x4b7590` → thiscall `(int)`（virtual，无直接调用）；`TextureLib::CreateFromFile 0x4a6960` → 9 个 int 参数（ret 0x24）；`UICamera::FindVisible 0x420e50` → thiscall `(float *pMat)`（caller 0x41dd94 设置 ecx）。
  - `TextureLib::CreateFromFile` 清理过期 source 中 2026-10-06 回滚说明。
- 验证：`check` PASS（0 new errors/7 warnings；仅预存 [D] FAIL Role/ScriptObj 2 类）。worktree `/tmp/pal3_wt_dtor2` 分支 `batch-arity2` full loop（`loop_arity2b.log`，Python 3.10）：S2 **252/252**、errors 0、match EXIT=0、**L1 1501**（与主库 1501 持平，0 gained/0 lost）、matched 4416/4682、link 0；`review-batch-arity2` 首轮 FAIL 的 4 项（AdvanceToTarget/UpdateMovement 返型、dtor-shaped trio A 证据、TextureLib 过期 source、验证记录）修复后复审 **PASS**。
- 主库权威 loop（cherry-pick `cd531bece` → `fbeee2c70` 后，`/tmp/main_loop_batchA2.log`）：apply 68.1 / export 317.5 / codegen 226.6 / probe 175.6 / codegen-post 5.3 / match 105.7s；S2 **252/252**、errors 0、match EXIT=0、L1 **1501**（0 gained/0 lost）、matched 4416/4682、link 0；断言全部满足。首次主库 loop 因 Python 3.12 启动失败后遗留的并发 export 导致 apply 失败，确认无残留进程后重跑；不是语义失败。
- 证据：ev_0700 A/resolved；`data/annotations/structs/{RoleSystem,TextureLib,CEffSParticle,EffBinkNode,EffMultiPassNode,EffObjectPool,PalScriptMgr,ParticleEffect,UI3DModelNode,UICamera}.json`；worktree 日志 `loop_arity2b.log`；主库日志 `/tmp/main_loop_batchA2.log`；commit `fbeee2c70`。残留 advisory：`EffObjectPool 0x4c1490` 同属 deleting-destructor 形状但名称/返回语义仍为 A/confirmed，登记后续债务。

## 33. 2027-01-03 Batch B RenderTarget2 布局提案被证伪（不合并）

- 提案：把 `RenderTarget2._tail_000` 从 +0 移到 +4（长度 4292→4288），以让布局审计无冲突（commit `cfcadc225`，worktree `/tmp/pal3_wt_bool`）。
- 对抗复核 FAIL（ev_0701 A/resolved）：RenderTarget2 单例 0xde8b40 由 0x4bf760 构造时**不写 vptr**（`mov [eax+0x10],-1; mov BYTE PTR [eax],cl; mov [eax+0xc],0; mov [eax+8],0; ...`），Update/Resolve/Begin 使用 `cmp BYTE PTR [esi],0` → +0 是 byte flag，不是 vfptr；4 个 virtual/ordinal 方法为既有 misattribution；0x56f768 是另一 48 字节对象的 vtable（+0xC 由 0x4c3450 写入），非 RenderTarget2 表。移动 tail 只是掩盖布局审计，无二进制证据、无 L1 收益；复核还发现其 worktree loop 证据为主库根运行（L1 642/matched 3692/4178），不是隔离 worktree loop。
- 处置：不合并 `cfcadc225`；worktree `/tmp/pal3_wt_bool` 已 reset 到 main `f806d8c54`；证据 ev_0701 入主台账。后续若重审 RenderTarget2，应先处理 4 个虚拟方法归属/表 0x56f768 所有权，再谈字段偏移；+0 保持 byte flag。

## 34. 2027-01-03 Batch C FILE*/thiscall 签名与方法归属（worktree L1 1501→1503，+2）

- 病灶/证据（annotation-only，无 codegen 改动）：
  - **FILE 按值→FILE***（5 处，IDA listing + binary ret 证据）：`NPC.json` 0x40f6f0 ReadBufferData / 0x40f950 SaveToStream / 0x40f9e0 LoadFromStream（原版 ret 4，当前 comp ret 32；IDA `int __stdcall sub_...(FILE *Stream)`）；`Actor.json` 0x537770 LoadActions（仅 FILE→FILE *；第二参保持 `int *pnVal`：binary 0x53777e 载入 arg2，体解引用 [arg2+0xa0]/[arg2+0xa4]/[arg2+0xb8]（decomp `fseek(Stream, *(...)(pnVal+...))`），call site 0x537bab 传 `lea ecx,[esp+0x20c]`；IDA `(FILE *Stream, int)` 的第二参 int 为不精确）；`UIBigMap.json` 0x539810 SetElementVisible（IDA `void __thiscall sub_539810(void *Buffer, FILE *Stream)` 实为 thiscall 单栈参，binary ret 4；decomp 把唯一 FILE* 误显示为 by-value `FILE Buffer._ptr`，已改 params 为单个 `FILE *Stream`）。这些条目 `evidence_level` 保持 `unverified` 系 ownership/attribution 层未重裁；签名证据本身为 A 级（sig_note 已注明）。
  - **自由 thiscall + 显式 `void *this`**（6 处，orig ret 4/0 + caller `mov ecx,this; call` + body ECX 作为对象）：CalcWeightedOffset 0x442000（callers 0x441240/0x441730/0x442060）、SyncState 0x442100（caller 0x4412c0+0x72）、SafeDeletePtr 0x44bd80（IDB `void (__thiscall *)(void *)` 回调，非直接 call）、CEffectSystem_DestroyEffect 0x4c6370（caller 0x4c6410，偏移 +0x33C/+0x340）、CCBStageScene_Update 0x511690（唯一 caller 0x4e0690，call 0x4e06ad）、ZeroInitPair 0x530270（caller gbBinkVideo::InitEndScreen）。生成 `__fastcall f(void *_this)`，caller 的 ECX 传参恢复；类归属未定，故保留 functions.json 名字（CalcWeightedOffset/SyncState 仍为自由函数）。
  - **方法归属/去重**（4 处）：`UIQuadManager` 0x541590 的 SetCurrentIndex 迁移**已回退**（见下）；`CCBParabolaWindow.json` 0x51b9a0 迁入 methods 命名 `FindMessageTarget`（5 个 UIWnd* 命中测试，thiscall 2 栈参）；`CCBRoleState.json` 0x4f2750 迁入 methods 命名 `CheckBossCommand`（thiscall [int *arg0,int roleIdx]）；`UITextArea.json` 0x445010 迁入 complete dtor `~UITextArea` + `flags:["dtor","noinline"]`（保护 L1 的 deleting dtor 0x444ff0 不被同 TU `/Ob2` 内联；9 个 call 站点：0x444ff3、0x450afe、0x450f42、0x45193b、0x452891、0x47de08、0x4a148a、0x525625、0x5297d4，均 partial，无 L1 丢失）；`functions.json` 删除 0x450670 `UICaption_Destroy` cdecl 重复条目，让 `UICaption.json` 已有 `ReleaseCaptionResource` 方法发射。
- 首轮 probe 失败与回退（review must-fix）：首次提交 `3c9b1fe0c` 后 full loop probe 出现 3 errors：`gbLightObj.cpp:59 C2660 GetActorMgr`（thunk 0x429da0 在 IDB 无签名，decomp `j_GetActorMgr()`，codegen 映射为 `GetActorMgr()` 无参）、`free_functions.cpp:2819 C2440`（GetActorMgr 体局部 `int (__thiscall ***v3)(_DWORD,int)` 与 cast `__fastcall` 不一致，stage3 `_fp_saves` 只保护声明）、`free_functions.cpp:11573 C2110`（`PAL3_LoadUICursor` 0x5414a0 decomp 因 UIQuadManager::SetCurrentIndex 方法迁移产生 `(char*)v7 + (char*)v11 - (char*)v1` 两指针相加）。按 annotation-first 最小回退：`functions.json` GetActorMgr 0x429ca0 恢复 cdecl/0 参并保持 deferred，**thunk 0x429da0 未注解**（本 commit 不含 0x429da0 条目）；`UIQuadManager.json` 恢复 pre-batch（`git checkout HEAD~1`），`functions.json` 0x541590 恢复 `gbUIObject_SetCurrentIndex` cdecl。GetActorMgr 未来若恢复 thiscall 需给 thunk 0x429da0 同签名注解或 codegen 继承目标签名，并修局部 fnptr cast 类型；UIQuadManager 需 codegen 指针算术合法化，本批 defer。
- 复审剩余 must-fix 处理：UIBigMap 0x539810 已改为 thiscall(UIBigMap*, FILE* Stream) 单栈参（ret 4）；Actor::LoadActions 第二参保持 `int *pnVal`（binary 0x53777e 载入 arg2、体解引用 [arg2+0xa0]/[arg2+0xa4]/[arg2+0xb8]、call site 0x537bab `lea ecx,[esp+0x20c]`；非 int）；CEffectSystem 偏移 +0x33C/+0x340 修正；CCBStageScene_Update 唯一 caller 0x4e0690（call 0x4e06ad）修正；SafeDeletePtr 回调/无直接 call 修正；CalcWeightedOffset source_note 修正为 ECX=对象 this（callers 0x441240/0x441730/0x442060，类归属未定）；UITextArea 9 callers/noinline 效应补全；NPC/Actor/UIBigMap `evidence_level` 澄清为 ownership-level（签名 A 级）。GetActorMgr、UIQuadManager 两项按上条 defer。
- 验证：`check` PASS（0 new errors，7 warnings；预存 [D] FAIL Role/ScriptObj；`check_batchc_fix3.log`）。worktree full loop（`loop_batchc_fix3.log`，Python 3.10，PROBE_WORKERS=1）：apply 78.1 / export 323.6 / codegen 213.6 / probe 460.5 / codegen-post 5.9 / match 114.0s；**S2 252/252、errors 0、match EXIT=0、L1 1503（相对主库 1501 +2，0 丢失）、matched 4410/4681、link 0**；L1 identity 唯一新增：`CEffectSystem::DestroyAllEffect` 0x4c6410、`CCBUICtrl::ResetAllSlots` 0x4e0690（均为 thiscall 修正的 caller 侧效应）。
- **重要口径/权衡**：6 个自由 thiscall 目标（0x442000/0x442100/0x44bd80/0x4c6370/0x511690/0x530270）已从 partial 消失但**不在 L1**：生成符号由原 cdecl mangling（`?CalcWeightedOffset@@YAHXZ` 等）变为 fastcall mangling（`?CalcWeightedOffset@@YGHPAX@Z` 等），matcher 无法配对 → 变为 unmatched。故相对主库 matched 4416/4682→4410/4681（−6 matched），L1 净 +2 全部来自 caller（DestroyAllEffect/ResetAllSlots）；unique partial VA 消失 8 = 6 个目标 + 2 个 caller。若后续要求保持 matched population，需为自由 thiscall 提供保符号的 codegen 路径（或 defer 该 6 项）；本批按 L1 指标保留并在 ev_0702 记录。
- 证据：ev_0702 A/resolved（worktree loop）+ ev_0703 A/resolved（review must-fix 关闭/defer 记录），**已加入主库 `data/status/evidence_ledger.json`（未提交，留待 lead 与 docs 一并提交）**；worktree 的 `data/status/evidence_ledger.json` 已回退至 base `3fd951007` 且不进入本 commit（避免分支台账与主库同号冲突）；refs 见主库台账 ev_0702/ev_0703；本批 annotation 文件 7 个：`functions.json`、`structs/NPC.json`、`structs/Actor.json`、`structs/UIBigMap.json`、`structs/CCBParabolaWindow.json`、`structs/CCBRoleState.json`、`structs/UITextArea.json`（原 8 文件含 UIQuadManager，按 review defer 后净 7）；commit 另含 `data/annotations/CHANGE_LOG.md` 与本 audit §34；s4/diff detail 对比 + `loop_batchc_fix3.log` + `check_batchc_fix3.log`。
- 主库权威 loop（合并 `8dd855d8b` 后，`/tmp/main_loop_batchC.log`）：apply 67.1 / export 307.0 / codegen 207.1 / probe 169.8 / codegen-post 5.3 / match 101.3s；S2 252/252、errors 0、match EXIT=0、L1 1503（+2，0 丢失）、matched 4410/4681、link 0；断言全部满足（ev_0704 A/resolved）。
