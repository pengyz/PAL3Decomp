# 2026-12-20 Codegen 结构性退让审计（占位 / 合成 / 降级路径）

## 0. 范围、方法、口径

- **只读审计**：未修改生产代码 / annotation / IDB，未运行 loop / apply / export / codegen。
- **排除项**（由其他任务负责）：
  - PMF 归零（`0 /* TODO: _PmfToInt(...) */`）：只在计数中列示；
  - `link_probe` 的 `/FORCE`（已修复，当前严格链接为 0 unresolved）；
  - `pipeline/gen/stages/stage5_fixup.py` 的修正规则（另一 agent 审计）。
- **当前计数来源**：主库 `/home/peng/workspace/PAL3Decomp/pal3/src`（不是本 worktree 的旧生成物），用 `grep` 验证；生成源码在 `.gitignore` 中，因此历史只能查 `docs/`、`data/status/`、test docstring 与日志。
- **当前状态基线**（主库本次实测）：
  - `pal3/src` 共 249 个 `.cpp`（与 `link_census.json` 的 `units_linked=249` 一致）；
  - `link_census.json`（2026-12-20 21:40:09）：`unresolved=0`，`units_linked=249`；
  - `link_emit_pending.json`：`unresolved=0, stub_count=0, pending_count=0`；
  - `data/status/synth_globals_freeze.json`：`count=0, rows=[]`；
  - `data/status/n33_reclassify_20261209.json`：280 行；含 `empty_stub / still_unresolved` 10 行；
  - `pal3/src/_virtual_stubs.cpp`：124 字节空 TU；
  - PMF TODO：`0 /* TODO: _PmfToInt(...) */` 共 **246** 处（只计数，不展开）。

> 说明：`data/status/vtable_transform_failures.md` 是**追加式累计台账**（同 key 幂等），不是当轮快照。当前 1618 行 / 1481 个唯一站点是历史累计，不能当作当轮失败数。

---

## 1. 汇总表（按风险排序）

| # | 路径 | 位置 | 触发条件 | 主库当前计数 | 历史规模 | 状态 / 定性 | 风险 |
|---|---|---|---|---|---|---|---|
| 1 | 未解析 vtable 调用 → 签名哈希空桩 `pal3_vtbl_unk_<hash>` / 变参空桩 `pal3_vtbl_unk_va` | `pipeline/gen/stages/stage3_cleanup.py:1133,1149,1165,1254-1311,1327-1341` | 能解析出 cast 签名（`ret/params != None`）或语句位置裸 `__vftable` 链，但 vtable 槽名解析失败 | **0** | 设计文档记录曾达 **616 处**（`docs/specs/2026-09-21-vtable-resolver-refactor-design.md:42`）；test docstring 记 51 文件、22 文件多块、CCBUI 16 块、22 文件同名异签名 C2084/C2371/C2556（`tests/test_vtbl_stub_dedup.py`） | **dormant but armed**；语义造假（stub 体不是原函数） | **P0 静默造假入口** |
| 2 | `_emit_virtual_stubs` / N33 `empty_stub` → `_virtual_stubs.cpp` 空体 `{ return 0; }` | `pipeline/gen/stages/emit_cpp.py:1932-2062`（N33 闸 :1978-2028，空 TU :2047-2052） | `link_census.unresolved` 或 N33 `category=empty_stub && still_unresolved`，且头中有本类 virtual 声明、cpp 无 `Cls::Method(` 文本 | **0**（空 TU 124B） | 本轮 `n33_reclassify` 仍有 10 条 empty_stub / still_unresolved；历史上曾按 link_census 生成空桩 | **dormant**，但 N33 数据为 2026-12-09 旧快照、判据有假阳性 | **P0 数据陈旧 + 静默召回空体** |
| 3 | `#722` nullsub 调用剥离 + nullsub 空桩 | `pipeline/gen/stages/emit_cpp.py:15-22,68-?,1226,1523,1547-1554` | 生成代码出现 `nullsub_N(` / `x->nullsub(` / `atexit(nullsub_N)` 按名匹配 | **0 调用 / 0 桩**；主库有 2 个名为 `nullsub` 的成员定义（`CEffectSystem.h:41/.cpp:341`、`CEffGroupNode.h:18/.cpp:35`），无调用点 | test docstring 记录旧 #722 行为（按名删符号） | **dormant but armed**；名判据不可靠，且剥离次数无落盘指标 | **P1 静默语义丢失** |
| 4 | 无参编译器桩 `void f(void)` + 调用点剥 `this` | `pipeline/gen/stages/emit_cpp.py:300-319,326-?,459-461` | 自由函数名匹配 `compiler_init_<hex>` / `compiler_global_init_*` / `_?todo_<hex>`，且不在 `store.free_func_sigs` | **0 条 no-arg compiler stub**；主库有 8 处 `compiler_init_*`（4 定义 + 4 头声明 + 调用），均为真实函数体 | 历史：`_todo_`/`compiler_init_` 混称、调用点带 `this` 导致尾调用字节回归（代码注释） | **dormant**；按名假设“不读 ecx”是语义猜测 | **P1 名判据 + 静默改调** |
| 5 | 外来 dtor 槽 → 头内联空析构 `virtual ~Cls() {}` | `pipeline/gen/stages/emit_headers.py:3883-3897` | 槽名以 `~` 开头且不是 `~Cls`，且 methods 条目名也不是 `~Cls`，且本类尚无 dtor 声明 | **2 处 active**：`pal3/src/Effect/ScreenEffect.h:16`、`pal3/src/Misc/PalScriptWaitObj.h:21` | `PalScriptWaitObj` 注解记录 slot0 实为 `~UICaption` 的 adjustor thunk（0x44AB40），宿主表错挂待裁定 | **active**；空 dtor 替换了真实外来 thunk，语义失真 | **P1 active 语义降级** |
| 6 | 槽名/签名回退占位：`_purevi_<i>` / `_import_<i>` / `_adjustor_<i>` / `_unnamed_<i>` / `void __thiscall()` | `pipeline/gen/stages/emit_headers.py:61-69,3913-3914,3978` | C 级 / 无 grade 槽（`crt_error_stub` / `iat_import_jump` / `this_adjust_entry` / 其他）、非法标识符、无任何签名来源 | `_purevi_` **1**（`Script/ScriptObj.h:10 _purevi_2` @0x55434f）；`_adjustor_` **2**（`Misc/EffMultiPassNode.h:14` 声明 + `.cpp:9` 定义）；`_unnamed_` **0**；`slot_[0-9]+` **0** | 规范禁止占位名（AGENTS「命名铁律」），槽名回退分支应视为数据缺陷 | **active（命名/建模占位）** | **P1/P2 违反命名铁律 + 纯虚/调整 thunk 建模错误** |
| 7 | 模板类简化桩 `// Auto-generated: X (template class, simplified)` | `pipeline/gen/stages/emit_headers.py:4836-4842,5094-5130` | `ida_structs` 类名含 `<`，basename 无 `::`、size>1、无同名头、members 非空；成员类型含 `<` 时降为 `void *` | **0**（主库 `ida_structs.json` 无任何含 `<` 的类名；日志 `Template stubs: 0`） | 历史代码路径保留 | **dormant**；一旦触发会丢模板类型信息、用 `void *` 伪造类 | **P2 静默类型降级** |
| 8 | `#494` phantom class 最小占位类 | `pipeline/gen/stages/emit_cpp.py:1423-1454` | 环境变量 `PAL3_ENABLE_494_PHANTOM=1`（默认关），自由函数单元出现无头 `X::M` 引用 | **0**（默认关闭；符号打印 0） | 注释记录因与 SDK 类重定义故默认关 | **dormant**；开关一开即伪造方法声明 | **P2 开关型造假** |
| 9 | forced globals / 合成全局变量 | `pipeline/gen/stages/emit_headers.py`（`_forced_global_entries` 已删除；残留 `_merge_forced_refs:5443`、`_extra_entries` 空循环 :5723-5724,:5784、:6483；`:5457` 仍写 freeze 文件） | 需强制合成入口（当前不存在） | **0** 合成；`globals.h` 2653 / `globals.cpp` 2644 均来自注解；`synth_globals_freeze.json count=0` | 历史 #689 已退役合成；`Phantom globals skipped: 69` 是过滤而非合成 | **已退役 / 仅剩死代码** | **P3 清理** |
| 10 | `__vftable` / offset0 vptr 占位与隐式 vptr 注入 | `pipeline/gen/stages/emit_headers.py:2083-2152,3189-3196,3324-3345,3664-3666,3696-3697` | `_vfptr_slot_marked` 或 `_offset0_is_vptr_member` 且（scalar dtor 类 或 offset0 是标准 `void* __vftable` 占位）且无 dtor；模板特化则 `static void * __vftable` | `static void * __vftable` **0**；`__vftable` 总出现 **0**；`virtual ~X() {}` 共 **2**（均为上面的外来 dtor 路径，不是本注入路径） | 历史：宽门注入曾 205 单元 S2 全崩（注释记录），随后收窄为证据门；SceneMgr 字节匹配 25.5%→80.6% | **正确建模（必须保留）+ 证据门**；但模板 `static __vftable` 是 0 命中的造假分支 | **保留主体；模板分支 P2** |
| 11 | fold-carrier 自由别名 `void __cdecl DestroyEffect(void) {}` | `pipeline/gen/stages/emit_cpp.py:146-153,194-263,1556-1579`；数据 `data/annotations/fold_carrier_aliases.json` | ICF 折叠载体名重建（数据层显式声明 + evidence 必填 + cc 校验） | **1 别名**（`pal3/src/free_functions.cpp:11912 DestroyEffect`；grep `folded empty`=2 含声明/日志计数） | 用户裁定 2026-11-17；旧 `UpdateDelta` 等条目已因机制不适格退役 | **正确建模（合法编译器产物）** | **保留**（P3 仅加证据/门禁） |
| 12 | `_tail_` / `_gap_` 布局填充 | `pipeline/gen/stages/emit_headers.py:3667` 等 | 注解 size > 已发射成员结尾 | `_tail_` **222**（`_tail_000` 88）；`_gap_` 存在（`_gap_000` 59 等） | 长期存在 | **正确布局填充**（非语义退化） | 保留；由 completeness 审计监控 |
| 13 | vtable transform 失败台账（保留原文） | `pipeline/gen/stages/stage3_cleanup.py:640-700,1055-1130,1246-1255` | vptr 派发无法解析 / self 实参不一致 / 非 class hint | 主库生成源 0 个 `__vftable`、0 个 stub；台账累计 **1618 行 / 1481 唯一站点**（原因：non_class_hint 669、self_arg_mismatch 593、no_vtables_declaration 211、slot_out_of_range 59、no_idb_vtbl_struct 54、name_not_declared_for_class 29、name_declared_at_other_address 3） | 累计历史 | **契约良好（原文保留 + 记账），优于 stub**；但台账非当轮计数、缺当轮失败指标 | 保留；**P2 增加当轮 metric** |
| 14 | `#603` 空 TU 保单元数 | `pipeline/gen/stages/emit_cpp.py:2047-2052` | 无桩可发时仍写 `_virtual_stubs.cpp` | **1 个空 TU**（124B），使总单元保持 249 | 注释明确：保持 ok 口径不因无桩掉 1 | **合法占位（仅编译单元计数）** | 保留或与基线同步（见建议） |

---

## 2. 逐路径细节

### 2.1 stage3 未解析 vtable 签名哈希空桩（P0，dormant）

- **位置**：`pipeline/gen/stages/stage3_cleanup.py:1133`（`_sanitize_stub_sig`）、`:1149`（`_vtbl_stub_name`，md5(ret|params) → `pal3_vtbl_unk_<hash8>`）、`:1165`（`_vtbl_stub_names`：`void` → 空体；指针/标量 → `return 0;`；其他 → `return Ret();`）、`:1254-1311`（两条分支：有 cast 信息时发签名桩；裸 `__vftable` 链在语句位置发 `pal3_vtbl_unk_va(...)` 变参空桩）、`:1327-1341`（插入 `// ---- synthesized vtable stubs (unresolved slots) ----` 及定义）。
- **触发条件**：`_resolve_vftable_calls_ast` 识别到 `(*(cast)(*(_DWORD *)x + off))(...)` 形式（`ret/params != None`）且 `_resolve_vtbl_method` 返回 None；或裸链 `RECV->__vftable->NAME(args)` 在 expression_statement 位置且 `ret/params` 均 None。
- **当前主库实测**：`pal3_vtbl_unk_` 0、`pal3_vtbl_unk_va` 0、`[VFTABLE-STUB]` 0、`synthesized vtable stubs` 0。生成源无 `__vftable` 残留。
- **历史证据**：
  - `docs/specs/2026-09-21-vtable-resolver-refactor-design.md:42`：实测 `pal3/src` 中 `pal3_vtbl_unk_` **616 处**、`__vftable` 残留 **277**、C2065 100、C2227 226。
  - `tests/test_vtbl_stub_dedup.py` 文件头记录（2026-09-18）：**51 个文件**含 stub 块、**22 个文件**含多于一个块（`Combat/CCBUI.cpp` 16 块）、**22 个文件**同名异签名重复定义 → C2084/C2371/C2556。
- **定性**：**语义降级**。stub 的函数体是 `return 0;`/空体，与二进制目标函数毫不相干；它只保证调用点能编译/链接，静默把真实虚调用变成空操作。它不是编译器产物，也不对应任何原函数。
- **对照**：同一文件对 inline/vftable_local 失败走的是“原文逐字保留 + 记账”（`:1254-1255`），既编译（原文是合法 raw cast）又保持调用形态；stub 分支反而更差。
- **风险**：当前 0 命中，但分支仍然 armed；任何新增/回退的 vptr 派发在未命名槽上会再次静默造假，且没有计数输出（只有 grep 才能发现）。

### 2.2 `_emit_virtual_stubs` / N33（P0，dormant）

- **位置**：`pipeline/gen/stages/emit_cpp.py:1932-2062`。
  - `link_census.unresolved` 解析 `?method@Class@@`（:1951-1955）；
  - N33 数据 `data/status/n33_reclassify_20261209.json`，只放行 `category == 'empty_stub'`（:1978-2014）；
  - `#603` 把 N33 中 `empty_stub && still_unresolved` 补入 `_want`（:1990-1995）；
  - 生成体：`void`/空返回 → `{}`；指针或 `int/long/unsigned/char/short/float/double/BOOL` → `{ return 0; }`；其他返回类型静默 `continue`（:2015-2025）；
  - 标签 `// N33: empty body @0x...`（:2026）；
  - **空 TU**：无桩也写 `_virtual_stubs.cpp` 以稳住单元数（:2047-2052）。
- **当前主库实测**：`_virtual_stubs.cpp` 仅两行注释、124 字节；无 `N33: empty body`、无 `[587]` 生成桩；`link_emit_pending` 全 0。
- **为什么 N33 的 10 条 `empty_stub / still_unresolved` 没生成桩**：10 条全是 `?OnMessage@<Derived>@@...`（VA 0x445d10），而 10 个类（CCBResultWindow、SceneObj、UI3DCtrl、UIButton、UIFrameContainer、UIFrameWnd、UIProgressBar、UIPushButton、UISceneMap、UITextArea）头里均**没有**自己的 `virtual int OnMessage` 声明（`#717` 继承槽跳过，基类 `UIWnd.h:32` 已声明 `0x00445d10`）。`_emit_virtual_stubs` 在 `if not d: continue` 处跳过，因此 0 桩。**这 10 条是 N33 假阳性**（派生类继承基类实现，不应有派生符号）。
- **历史**：N33 判据文件本身是 2026-12-09 的旧快照；`_emit_virtual_stubs` 是 #587/#599 的产物。当前 link 0 unresolved，故该路径整体 dormant。
- **定性**：**语义降级**。以“二进制窗口为空/像空桩”为由生成空体/`return 0`，等于用新合成的函数顶替原虚函数；对 N33 判错的类（如真实现是基类继承、或窗口外有代码）会把真实行为抹成 0。
- **漏洞**：
  1. N33 数据陈旧（2026-12-09），未在每轮重新判定；一旦某真实实现被标为 empty_stub 且仍 unresolved，就会静默打桩。
  2. `_defs` 用文本正则 `\b(\w+)::(\w+)\s*\(` 扫所有 cpp，注释/字符串中出现 `Cls::Method(` 也会被当成已有定义，从而**漏报**未定义（fail-quiet 反向）。
  3. 有返回类型但不是上述列表时 `continue`，静默丢条目（link 会暴露，但 `link_emit_pending` 不会记录该 skip 原因）。
  4. 空 TU 让 `S2`/单元总数稳定，但也可能掩盖“原本有桩、现在 0 桩”的单元变化（本审计不反对保留空 TU，只要求指标可见）。

### 2.3 `#722` nullsub 剥离与空桩（P1，dormant）

- **位置**：`pipeline/gen/stages/emit_cpp.py:15-22`（注释与正则）、`:68-?`（`_strip_nullsub_calls`）、`:1226`/`:1523`（generate_class_cpp / 自由函数入口调用）、`:1547-1554`（未被跳过时生成 `void __cdecl nullsub_N(...) {}`）。
- **触发条件**：按**名字**匹配 `nullsub` / `nullsub_N`（可带 `->`/`.`/`::` 接收者）或 `atexit(nullsub_N)`；将调用替换成 `(void)(args)...` / `((void)0)`，保持实参求值但丢弃调用本身。若 `nullsub_N` 仍在 `skip_funcs` 中，则发空体桩。
- **当前主库实测**：`nullsub` 共 4 处：`CEffectSystem.h:41` + `.cpp:341`、`CEffGroupNode.h:18` + `.cpp:35`；**无任何调用点**；nullsub 桩 0。
- **历史/注释**：`tests/test_nullsub_strip.py` 覆盖 void 桩调用→实参求值、零参→`((void)0);`、成员保留 receiver、`atexit(nullsub_15)`→no-op、环境变量 `PAL3_DISABLE_NULLSUB_STRIP=1` 回退。
- **定性**：**脆弱名判据的语义改写**。若 IDA 把某函数命名为 `nullsub_N` 但其体非空（或当前有副作用），按名剥离会静默丢调用；当前 2 个 `nullsub` 成员本身也违反“禁止占位名”纪律，只是没有调用点。
- **指标缺口**：剥离次数没有落盘/日志；生成物只能看到“残留 0 调用”，无法区分“本来没有调用”与“全部被静默剥掉”。

### 2.4 无参编译器桩与剥 `this`（P1，dormant）

- **位置**：`pipeline/gen/stages/emit_cpp.py:300-319`（`_NOARG_STUB_RE`、`_is_noarg_stub`；仅当名字未出现在 `store.free_func_sigs` 才判桩）、`:326-?`（`strip_noarg_stub_this_args` 删首个 `this` 实参）、`:459-461`（前向声明 `void f(void); // no-arg compiler stub (does not read ecx)`）。
- **触发条件**：`compiler_init_<hex>` / `compiler_global_init_*` / `_?todo_<hex>` 被引用且未被注解/真实签名覆盖。
- **当前计数**：no-arg 桩 0；主库有 4 个 `compiler_init_*` 定义（`free_functions.cpp:8121,8130,8169,8182` 等）与 4 个头声明（`free_functions.h:276-279`）、若干调用。函数体都是真实初始化写内存，不是桩。名称 `compiler_init_<hex>` 本身属于无语义 hex 名（命名纪律的邻近债务，不在本审计主范围）。
- **定性**：**名判据 + 静默改调用**。判据依赖命名后缀推断“不读 ecx”，并删掉 this 实参；若某个真实函数命名为 `compiler_init_*` 且读 ecx，会改变 ABI/语义。
- **建议**：把分类迁到 annotation / 编译器产物证据表；命中时必须要求证据条目；无证据则 fail-closed，不要按名硬改。

### 2.5 外来 dtor 槽 → 内联空析构（P1，active，当前 2 处）

- **位置**：`pipeline/gen/stages/emit_headers.py:3883-3897`：槽名以 `~` 开头、但不是 `~Cls`，且 methods 条目名也不是 `~Cls`，且 `not has_dtor_decl` → 发射 `virtual ~Cls() {}` 并 continue。
- **当前主库实测**：`virtual ~X() {}` 形式共 2 处：
  1. `pal3/src/Effect/ScreenEffect.h:16` → `virtual ~ScreenEffect() {}`；
  2. `pal3/src/Misc/PalScriptWaitObj.h:21` → `virtual ~PalScriptWaitObj() {}`。
- **证据/背景**：`PalScriptWaitObj` 的注解 vtables 明确记录 slot0 是 `~UICaption` 的 adjustor thunk（0x0044AB40，地址 0x44AB40，体 `sub ecx,0x44; jmp 0x44A7D0`），并注明“宿主表错挂，属一址两名待裁定”；`ScreenEffect` 继承 `PalScriptWaitObj`，其 vtable 注解 slots 为空、由 ctor 写 vptr 0x56F4F0。
- **定性**：**语义降级**。用生成的空析构占据 slot0，既不是 0x44AB40 的真实 thunk，也没有把 slot 绑定到正确基类/外来对象；它只是保住 vtable 槽位和编译。属于 active 的合成占位。
- **建议**：优先归因到 annotation（修表/补 slot 所有权、必要时建模 inherit/adjustor），在数据修正前将此处改为 fail-closed（缺失 dtor 身份就报错并列入 ledger），不要再静默发空体。

### 2.6 槽名 / 签名回退占位（P1/P2，部分 active）

- **位置**：
  - `pipeline/gen/stages/emit_headers.py:61-69` `_mapped_slot_name`：C 级 / 缺失槽按 `crt_error_stub`→`_purevi_<i>`、`iat_import_jump`→`_import_<i>`、`this_adjust_entry`→`_adjustor_<i>`、其他→`_unnamed_<i>`；
  - `:3913-3914`：非法标识符 → `_mapped_slot_name(...) or ('_unnamed_%d' % _vi)`；
  - `:3978`：无任何签名来源时 `'void __thiscall()'` 兜底。
- **当前主库实测**：
  - `_purevi_` 1：`pal3/src/Script/ScriptObj.h:10 virtual void _purevi_2(); // slot2 0x0055434f`（0x55434f = purecall 地址）；主库无定义（link 未报是因为该 vtable/符号未被需要，仍是潜在链接脆弱点）；
  - `_adjustor_` 2：`pal3/src/Misc/EffMultiPassNode.h:14 virtual void _adjustor_c(void *a2); // 0x004c2030` 与 `.cpp:9` 定义；
  - `_unnamed_` 0；`slot_[0-9]+` 0。
- **定性**：命名铁律明确禁止占位名；且 0x55434f 应是 purecall 建模（`= 0` 或显式纯虚语义），`_adjustor_c` 应是 adjustor thunk（按 2026-12-19 注释应跳过声明，因为目标是编译器产物），当前声明成了普通虚函数。属于 modeling/degradation 混合，不只是命名。
- **建议**：把 `_mapped_slot_name` 回退改为 fail-closed/报 annotation 缺陷；`_purevi_2` 改为语义 purecall（或 `= 0`）；`_adjustor_c` 按 adjustor thunk 角色处理（不得作为普通虚函数声明）。

### 2.7 模板类简化桩（P2，dormant）

- **位置**：`pipeline/gen/stages/emit_headers.py:4836-4842`（从 `ida_classes` 名字含 `<` 构建 `template_classes`）、`:5094-5130`（生成 `// Auto-generated: X (template class, simplified)`，成员类型含 `<` 替换为 `void *`，空成员名回退 `_unk_%04X`，size<=1 或无成员跳过）、`:5281` 打印 `Template stubs: N`。
- **触发条件**：ida_structs 出现带 `<` 的类名，basename 非空且不含 `::`、size>1、无已有同名头、members 非空。
- **当前计数**：主库 `asm/pal3/ida_structs.json` 中键含 `<` 的数量 **0**；日志 `Template stubs: 0`；主库无 `template class, simplified` 头。
- **定性**：**静默类型降级**（模板类型被 `void *` 顶替，丢失模板信息）。dormant，但一旦 IDA export 恢复模板实例名就会产出假类。
- **建议**：删除简化分支或改为读取显式模板实例注册表（如 `template_bases.json`/注解）并如实发射模板/特化；无注册则 fail-closed。

### 2.8 `#494` phantom class（P2，dormant）

- **位置**：`pipeline/gen/stages/emit_cpp.py:1423-1454`。
- **触发**：`PAL3_ENABLE_494_PHANTOM=1`（默认关）；对全库无头的 `X::M` 引用发 `class X { public: void M(...); };` 最小占位。
- **当前计数**：0（主库默认未启用；无 `phantom class placeholder` 输出）。
- **定性**：开关型语义造假（伪造类与方法声明）。注释已说明默认关闭原因是与 SDK 类重定义。
- **建议**：删除该环境变量路径（而非仅保持默认关），避免有人用调试试错重新启用；若需支持，应走 annotation 缺类登记/显式白名单并 fail-closed。

### 2.9 forced globals / synth freeze（P3，已退役）

- **位置**：`pipeline/gen/stages/emit_headers.py`：
  - `_forced_global_entries` **已不存在**（仅注释引用 `:477,:5427`；tests/test_globals_no_synthesis.py 断言其删除）；
  - `_annotation_global_map()` 唯一来源（`:5573` 等），filter skip/exclude；
  - `_merge_forced_refs()` `:5443` 定义但**无调用者**（死代码）；
  - `:5676` `_phantom_forced, _phantom_extra = set(), []`；
  - `:5723-5724` `_forced_names, _extra_entries = set(), []` + `_dump_synth_freeze(...)`；
  - `:5781-5813` 合并 `_extra_entries`（永远空）与 literal_pool 过滤；
  - `:6483` cpp 侧同样空集。
- **当前计数**：`synth_globals_freeze.json count=0, rows=[]`；主库无 forced/synthesized 标记；`globals.h` 2653 项、`globals.cpp` 2644 项。
- **定性**：合成退役干净；`Phantom globals skipped: 69` 是“全局落在更大结构体内”的**过滤**，不是合成，需保留。
- **建议**：清理 `_merge_forced_refs`、`_extra_entries`/`_phantom_*` 死分支；保留 `_dump_synth_freeze` 作为零指标（或改为 assert count==0）。不要误删 phantom 过滤。

### 2.10 offset0 vptr / 注入虚析构（正确建模，保留）

- **位置**：`pipeline/gen/stages/emit_headers.py:2083-2152`（判据）、`:3189-3196`（`_will_inject_vptr` 仅在 `_vfptr_slot_marked` 或（offset0 是 vptr 且（scalar dtor 类或 offset0 为 `void* __vftable` 占位））时开）、`:3324-3345`（static vptr 槽不改偏移）、`:3664-3666`（模板特化 `static void * __vftable`）、`:3696-3697`（补 `virtual ~Cls() {}` 让编译器生成 vptr）、`:3221-3231`（`_tail_000[4]` 在 vtable 类 size=4 时丢弃，避免隐式 vptr 重复）。
- **当前计数**：`static void * __vftable` 0；`__vftable` 0；注入路径的 `virtual ~X() {}` 当前 0（主库 2 条空析构来自 2.5 外来 dtor 路径，非本路径）。
- **定性**：**正确建模/必须保留**。这是让编译器生成隐式 vptr 与布局对齐的合法手段，且门控基于 annotation 的 vptr 证据；历史宽门曾灾难（205 单元 S2 0），当前窄门有实证（SceneMgr 25.5%→80.6%）。模板特化的 `static void * __vftable` 是引用兼容占位（无存储），当前 0 命中；若将来触发应视为语义降级（建议只允许注解 offset0 明确 vptr 的类，并加计数）。
- **建议**：保留主路径与证据门；为 `_will_inject_vptr` 加计数输出/门禁，确保 0 意外新增；模板特化分支加 explicit annotation 要求或 fail-closed。

### 2.11 fold-carrier 别名（正确建模，保留）

- **位置**：`pipeline/gen/stages/emit_cpp.py:146-153`、`:194-263`（装载 `data/annotations/fold_carrier_aliases.json`，校验 name/qualifier/addr/evidence、重名、注解 cc==thiscall、addr 在 methods 键中、身份一致）、`:265`（`_atexit_member_ref_rewrite`）、`:1556-1579`（`void __cdecl X(void) {} // folded empty: Cls::X`；重名冲突 raise）。
- **当前主库**：1 个别名 `DestroyEffect`（`free_functions.cpp:11912`；`data/annotations/fold_carrier_aliases.json` 带 evidence：基表 0x56F62C 槽值、atexit 128 站、空体 ICF 折叠）。历史 `UpdateDelta`/`EffCallBackNode` 因机制不适格已退役（数据文件 `_retired_20261122`）。
- **定性**：**正确建模（合法的 ICF 折叠载体/编译器产物）**，且是数据层显式决策，不是静默合成。
- **建议**：保留；可加小门禁：别名数量/每条 addr 在二进制仍指向空体（如已有 N33 判据可复用）。

### 2.12 `_tail_`/`_gap_` 布局填充（正确布局，保留）

- **位置**：`pipeline/gen/stages/emit_headers.py:3667`（尾部 `char _tail_%03X[%d]`）、`_gap_` 同类（成员间空档）。
- **当前计数**：`_tail_` 222（`_tail_000` 88）、`_gap_` 若干（`_gap_000` 59、`_gap_004` 20 等）。
- **定性**：为与二进制 `size` 对齐的布局填充，不是语义表；但 `_gap_`/`_tail_` 过大可能掩盖未标注字段（completeness 审计职责）。
- **建议**：保留；依赖 `pipeline/cli.py completeness --check` 与 `audit_type_layout.py` 监控，不纳入本次删除清单。

### 2.13 vtable transform 失败台账（契约良好，指标需改造）

- **位置**：`pipeline/gen/stages/stage3_cleanup.py:640-700`（契约注释 `原文逐字保留（不降级为裸偏移形态）+ 记账`）、`:666`（默认路径 `data/status/vtable_transform_failures.md`）、`:1055-1130`（`_load_failure_keys` / `_record_vtable_failure`，追加 + 幂等；I/O 失败只报 stderr）、`:1246-1255`（失败点）。
- **当前台账**：累计 1618 行 / 1481 唯一站点；原因分布：non_class_hint 669、self_arg_mismatch 593、no_vtables_declaration 211、slot_out_of_range 59、no_idb_vtbl_struct 54、name_not_declared_for_class 29、name_declared_at_other_address 3（形态：inline 1426、vftable_local 191、vptr_read 1）。
- **定性**：这是**正确的降级策略**（保留原始、可编译且不造假），优于 stub。问题在可观测性：台账累计只增不减，不能反映当轮失败数；且没有把当前失败数做成门禁指标。
- **建议**：在保留累计台账的同时，每轮写 `current_run` 快照（覆盖写）或计数汇总；把当轮 unresolved 数（尤其 vptr_read 形态）纳入 loop 指标。

### 2.14 空 TU / 编译单元数（合法，保留或同步基线）

- **位置**：`pipeline/gen/stages/emit_cpp.py:2047-2052`。
- **当前**：`pal3/src/_virtual_stubs.cpp` 空 TU 124B；主库 `.cpp` 总数 249，与 `link_census` 的 249 一致；S2 基线为当前 249/249。
- **影响**：若删除该空 TU，单元数降为 248，`loop --expect-s2 249/249` 与 link census 单元计数需同步更新（不建议在本次审计中顺手删）；保留它本身不伪造语义。
- **建议**：保留空 TU；等 link 桩生成器真正删除后，统一决定是否删除并刷新基线/期望值。

---

## 3. 结论一：当前 0 命中但条件满足会静默造假的路径

1. **stage3 签名哈希空桩**（`pal3_vtbl_unk_*`、`pal3_vtbl_unk_va`）—— 最具代表性的静默造假入口（`return 0`/空体）。
2. **emit_cpp `_emit_virtual_stubs` N33 / #587** —— 会按旧 N33 快照发空体 `{ return 0; }`；当前 N33 10 条假阳性被“头无本类声明”意外挡住，不是机制保证。
3. **nullsub 名剥离 / nullsub 空桩**（#722）—— 只要生成中出现 `nullsub_N` / `nullsub` 调用就会无提示改写。
4. **无参编译器桩 + 剥 this**（`compiler_init_*` / `_?todo_*`）—— 按名假设不读 ecx。
5. **模板类简化桩**（members 类型含 `<` → `void *`）—— IDA export 一旦恢复模板实例名即生成。
6. **`#494` phantom class**（仅环境变量开启）。
7. **`_will_inject_vptr` 的模板特化 `static void * __vftable`** 占位分支（当前 0）。

## 4. 结论二：合法编译器产物/必须保留

- offset0 vptr 判据 + 窄门隐式 vptr 注入（`:2083-2152,3189-3196,3696-3697`）；
- fold-carrier 自由别名（数据层显式声明 + evidence，ICF 折叠载体）；
- `_tail_`/`_gap_` 布局填充、completion 槽位注释（旧 completion 占位机制已退役，代码注释 `:4066-4068`）；
- 编译单元数用空 TU 保持（`:2047-2052`，前提是明确其非语义理由）；
- vtable transform 失败时的“原文逐字保留 + 记账”（`:1254-1255`）——应推广为失败契约，而不是退回 stub；
- linker 侧已修复的严格导入库/无 `/FORCE`；stage5 的修正在另一审计范围。

## 5. 建议修复优先级与落点

### 第一刀（P0）：stage3 vtable stub 合成分支改为 fail-closed / 原文保留 + 记账

- **改法**：
  - 对 `d['ret']/d['params']` 已知的 vptr_read 未解析调用：删除 `pal3_vtbl_unk_<hash>` 生成，改为与 inline/vftable_local 相同的“原文逐字保留 + `_record_vtable_failure`”；
  - 对裸 `__vftable` 语句链（无 cast 信息）：不再生成 `pal3_vtbl_unk_va` 空桩；没有可编译原文时直接 raise / 报 `unresolved-vtable`，要求 annotation 补槽或显式 ledger 例外；
  - 删除 `_sanitize_stub_sig` / `_vtbl_stub_name` / `_vtbl_stub_names` 的桩体分支及 `synthesized vtable stubs` 块插入；
  - 加生成源门禁：`pal3_vtbl_unk_` / `[VFTABLE-STUB]` / `synthesized vtable stubs` 必须为 0（fail-closed）。
- **当前影响**：0 命中 ⇒ **对当前 S2/L1/link 和 byte-match 无即时变化**；若未来出现未解析调用，编译可能失败（预期 fail-closed，不再静默通过）。
- **测试影响**：`tests/test_vtbl_stub_dedup.py` 需改造成“不得生成签名桩/要么原文保留+ledger 要么 raise”的期望；可保留测试框架，但不再断言 `pal3_vtbl_unk_` 存在。

### 第二刀（P0/P1）：清掉 N33 桩生成器与旧数据依赖

- 删除 `_emit_virtual_stubs` 的合成体路径（或至少删除 `#603` 将 N33 旧数据加入 `_want` 的分支）；unresolved 只允许：a) 头有声明但无定义 → 报 pending/error（不写 `{ return 0; }`）；b) 继承槽（基类已有实现）→ 从 population 剔除。
- **修 N33 judge**：每轮用当前 IDB/decomp 重算（禁止依赖 2026-12-09 固定文件）；将“派生类继承基类槽（基类已有实现）”判为 shared/继承而非 empty_stub；修正 10 条 `OnMessage` 假阳性。
- 保留空 TU 或与基线一起调整（见 2.14）；`link_emit_pending` 继续记录待办，但不再自动补空体。
- **测试影响**：`tests/test_n33_empty_stub_judge.py` 需新增 inherited/shared 用例；`test_globals_no_synthesis.py` 不需改。

### 第三刀（P1）：active 2 处外来 dtor 占位

- 在 annotation 层修 `ScreenEffect` / `PalScriptWaitObj` 的 slot0 所有权与 adjustor thunk 建模（`PalScriptWaitObj` 注解已指出 slot0=0x44AB40 `~UICaption` thunk，宿主表错挂待裁定）；修复前将 `emit_headers.py:3883-3897` 改为 fail-closed（列出未归属 dtor 槽并报错/记账），不再发 `virtual ~Cls() {}`。
- **影响**：当前 2 个头文件改变；需重新生成并跑 S2/L1/link；可能暴露 slot 归属的 annotation 缺陷（这正是期望）。

### 第四刀（P1）：nullsub 与 no-arg 名判据迁到证据表

- nullsub：不再按名剥离；要求 N33/字节证据证明窗口为空且无其他实现；删除两个方法占位名（改名语义名）或标注归属；加“剥离调用数”指标，目标 0。
- no-arg：`compiler_init_*` / `_?todo_*` 不再按名假设无参；由 annotation 的 `sig_model`/证据决定；无证据 fail-closed。`compiler_init_<hex>` 的语义名债务单列命名战役（不在本审计范围，但应登记）。
- **影响**：当前 0 命中 ⇒ 无即时 S2 影响；如果未来命中，会由静默改名变为显式错误。

### 第五刀（P2/P3）：清理 dormant 造假分支与残留死代码

- 删除模板类 `void *` 简化桩或改为显式模板注册驱动；
- 删除 `#494` phantom class 环境变量分支；
- 清理 `_merge_forced_refs` 无调用定义、`_extra_entries`/`_phantom_*` 空分支；保留 `_dump_synth_freeze` 并加 `count==0` 断言；
- 占位槽名：`_mapped_slot_name` 回退改为 fail-closed/annotation 缺陷报告；修 `_purevi_2`（纯虚建模）与 `_adjustor_c`（adjustor thunk 不声明）；门禁禁止 `_purevi_`/`_import_`/`_adjustor_`/`_unnamed_`/`slot_\d+` 出现在生成头。
- `#722` 的 `nullsub` 成员名与 `m_unk_0x..` 命名债务（主库 34 个头文件 5819 处 `_unk_`）属于命名口径，建议单独战役，不在本次结构性代码生成改动中混改。

## 6. 需要新增的门禁 / 指标 / 测试

1. **生成源结构门禁**（loop 后、S2 前，fail-closed）：
   - 禁止正则：`pal3_vtbl_unk_`、`\[VFTABLE-STUB\]`、`synthesized vtable stubs`、`N33: empty body`、`template class, simplified`、`no-arg compiler stub`、`Nullsub stubs`、`#494.*phantom class placeholder`、`_unnamed_\d+`、`_purevi_\d+`、`_import_\d+`、`_adjustor_\d+`、`slot_\d+`；
   - 白名单：`_virtual_stubs.cpp` 空 TU（仅允许注释两行）、`folded empty`（受 `fold_carrier_aliases.json` 条目数约束）。
2. **当轮指标 JSON**（每轮覆盖写，不依赖累计台账）：
   - stage3 stub 生成数（必须 0）、vtable transform 当轮失败数/原因分布、vptr_read 残留数；
   - `_emit_virtual_stubs` 生成数（必须 0）、N33 数据生成时间戳与 population 数量、inherited-slot 排除数；
   - nullsub 剥离调用数（必须 0）、no-arg 桩数、phantom 数、template stubs 数、`synth_globals_freeze count`（必须 0）、`link_emit_pending` stub_count（必须 0）。
3. **N33 judge 重算**：loop 自动重跑 classify，校验数据时间戳/输入 hash；新增派生继承槽测试（OnMessage 族 10 条不应入 empty_stub）。
4. **测试改造**：
   - `tests/test_vtbl_stub_dedup.py` → fail-closed/原文保留断言，不再期待 `pal3_vtbl_unk_` 定义；
   - `tests/test_nullsub_strip.py` → 至少补一条“同名但体非空必须不剥离”的负例（或整体迁到字节证据门测试）；
   - `tests/test_n33_empty_stub_judge.py` → 增 inherited/shared 用例；
   - 新增 `tests/test_codegen_no_degradation.py`：扫描生成输出禁词 + 验证 `_virtual_stubs.cpp` 仅注释/空 TU 或不存在；
   - `tests/test_globals_no_synthesis.py` 保持并补 `_merge_forced_refs` 死代码清理后的基于调用图检查（可选）。
5. **字节匹配/链接联检**：每次结构性改动后跑 `probe s1+s2`、`link_probe --check`、`match` 三限定指标；当前基线（S2 249/249、L1 643、unresolved 0）不得回退。

## 7. 影响评估汇总

| 动作 | byte-match/L1 | S2 | 链接 | 现有测试 |
|---|---|---|---|---|
| 删除 stage3 桩分支（当前 0） | 无即时变化；未来未解析调用改为原文/报错，避免引入假函数 | 若未来触发，可能从“编译通过”变为失败（预期 fail-closed） | 无即时变化 | 需改 `test_vtbl_stub_dedup.py` |
| 删除 N33 桩（当前 0） | 未来不再产生 `{ return 0; }` 假函数 | 无即时变化；若未来缺定义则暴露 pending/error | 无即时变化 | 改/增 N33 测试；空 TU 保留则单元数不变 |
| active 2 处外来 dtor 改 fail-closed/annotation | 若修好 slot0 归属，可能改善这两类的字节匹配；fail-closed 期间可能暂不能编译该类，需先补 annotation | 需重生成后验证 | 需确认 `_virtual_stubs`/符号不变 | 新增 2 类回归用例 |
| nullsub/无参按名剥离改证据门（当前 0 调用） | 无即时变化；防止将来非空函数被剥 | 未来命中时受限更严 | 无即时变化 | 改 `test_nullsub_strip.py`、新增负例 |
| 清死代码/模板/phantom | 无即时变化（当前 0） | 无即时变化 | 无即时变化 | 更新针对性测试 |

---

### 附：附近但不在本审计裁决范围的计数（防止误读为本次发现）

- PMF `0 /* TODO: _PmfToInt(...) */`：246（另案）；
- `m_unk_0x..` 命名占位：34 个头文件 / 5819 处、394 个唯一名（命名战役，非结构性代码生成退让）；
- `sub_[0-9A-Fa-f]{6}` 头声明 34；`_?todo_[0-9A-Fa-f]+` 头声明 59（命名战役）；
- phantom globals 被过滤 69 条（合法过滤）；
- `vtable_transform_failures.md` 累计 1618 行 / 1481 唯一站点（历史累计，不是当轮）；
- `compiler_init_` 函数/声明/调用 8 处（真实函数体，命名债务另记）。

---

## 修复后验证（2026-12-20 深夜；ev_0464）

- 第一刀 `9b5847334`（merge `28e6fa8dc`）：stage3 不再生成 `pal3_vtbl_unk_*` / `pal3_vtbl_unk_va` 空桩或变参空桩；offset-0 可证 vfptr 调用保留并折叠为 `*(void **)(X)`，命名链/非零槽/无签名等无法安全保留时 raise `UnresolvedVtableCallError`。`tests/test_vtbl_stub_dedup.py` 等定向测试 39 passed。
- 主库权威 loop（PMF+stage5 全部合入后 `f0e07a376`）：S2 249/249、errors 0、L1 643、link buckets 0；生成源 `pal3_vtbl_unk_` 计数 0。
- **仍未清**：#587/#599 `_emit_virtual_stubs.cpp`（当前空 TU，但代码仍会按旧 `link_census.unresolved`/旧 N33 JSON 召回空体）；nullsub/phatom/template/forced globals 代码路径仍 armed（当前计数 0）；`vtable_transform_failures.md` 为累计历史，不能当本轮失败数。
- 测试注记：`tests/test_vtable_call_transform.py::test_form3_existing_tail_000_fold_is_preserved` 是 **pre-existing stale test**（其期望是 2026-11-11 已退役的 `_tail_000` fold；实际输出 `((char *)obj)`），与 9b5847334 无关，待在独立 cleanup 中改为当前行为；不得把该失败当作本次回归。
