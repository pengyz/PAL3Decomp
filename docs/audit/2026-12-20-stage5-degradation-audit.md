# Stage5 编译降级审计（2026-12-20）

范围：`pipeline/gen/stages/stage5_fixup.py` 中所有 `_fix_*` 规则，重点是“为了让 MSVC6 编译通过而改变行为/类型/布局语义”的规则。本文是 **审计与修复清单**，尚未修改生产代码、尚未跑完整 loop。

生成源快照来自主库 `/home/peng/workspace/PAL3Decomp`（HEAD `3b4cbf86c`，pal3/src 由上次权威 loop 生成；L1=643）。本 worktree 尚未 codegen，复现实验前须按 worktree bootstrap 跑 export/codegen；不要在主库 IDB 并发时在 worktree 跑 loop。证据级别：P0=生成源码可见的行为改变；P1=规则会改变语义/类型且当前触发依赖条件；P2=语法/类型修正，需编译+字节+行为验证，不能仅凭规则注释认定“字节中性”。

## 1. P0：当前生成源码可见的语义降级

### 1.1 `_ftol()` → `_ftol(0.0)`（8 处）

- 规则：`pipeline/gen/stages/stage5_fixup.py:3119 _fix_590_batch`，其中 `_re.sub(r'\b_ftol\(\s*\)', '_ftol(0.0)', code)`（约 :3125），为满足声明 `extern "C" long __cdecl _ftol(double);`（`include/pal3/ida_defs.h:259`）补显式参数。
- 生成源（主库快照）：
  - `pal3/src/Misc/ScriptVM.cpp:300,309`
  - `pal3/src/Misc/tagRoleSlot.cpp:649,657,738,746,1306,1314`
- 语义问题：这些位置前面有 x87 汇编计算结果（如 `ScriptVM.cpp:293-300` 的 `fld/fsub/fdiv`），原 `_ftol` 是隐式消费 ST0 的转换 helper；改成 `_ftol(0.0)` 会在 x87 栈顶再压入 0.0，转换结果恒为 0，丢弃计算值。这是编译降级，不是等价 cast。
- 修复方向（需反汇编/ABI 证据）：在源码层恢复一个不经 C 函数参数重压栈的调用方式（例如按原始栈/栈顶约定引入本地声明或受控内建），并对比原函数的 `call _ftol` 前后指令与栈状态；禁止把 0.0 当合法输入。`tests/test_590_batch.py:9` 当前明确断言 `_ftol(0.0)`，修复时应改为回归测试，覆盖真实调用序列。

### 1.2 `SetWindowsHookExA(13, fn, ...)` → `SetWindowsHookExA(13, 0, ...)`（1 处）

- 规则：`pipeline/gen/stages/stage5_fixup.py:3234 _fix_618_free_artifacts`（约 :3241）硬编码 `code.replace('SetWindowsHookExA(13, fn,', 'SetWindowsHookExA(13, 0,')`。
- 生成源：`pal3/src/free_functions.cpp:11719`：
  `hhk = SetWindowsHookExA(13, 0, hInstance, 0);`
- 语义问题：把键盘钩子回调写成 NULL，运行期 `SetWindowsHookExA` 必失败/无回调；不是为了类型正确，是删除了行为。
- 同函数其他硬编码替换（需一并审查）：
  - `(void *)(g_pScriptObjArray)` → `(void **)(g_pScriptObjArray)`（:3239；当前生成见 `free_functions.cpp:1895`）
  - `(PAL3 *)g_CurrentTime` → `(PAL3 *)(unsigned long)(g_CurrentTime)`（:3240；当前生成见 `free_functions.cpp:11762`）
  - `_auto_4221d0` 调用 → 固定 VA（:3270）
  - `nearby_`/`crt_sub_`/`_auto_` 名 → 固定地址变参函数指针调用（当前生成 7 处，见 §1.3）
  - `atexit(SingletonThunk_*)` → 地址模式
- 修复方向：用通过的注释/签名为每种调用建立真实原型（hook proc 必须传真实回调，恢复函数名或正确 cast 到 `HOOKPROC`），或把该地址/符号的数据来源纳入 annotation/IDA 取证；不得硬编码 0。

### 1.3 可命名地址被改为“通用变参函数指针”调用（7 处，5 个 VA）

- 规则：`_fix_618_free_artifacts` 对 `nearby_<hex>` / `crt_sub_<hex>` / `_auto_<hex>` 生成 `((void (__cdecl *)(...))0xVA)(args)`，丢掉调用约定、返回值、参数类型。
- 生成源（主库快照）：
  - `free_functions.cpp:2387` `0x004221D0(&g_RoleSystemInstance, pszSceneName, pszDesc)`
  - `free_functions.cpp:9319` `0x005359B0(fVal)`
  - `free_functions.cpp:11654` `0x00541490(&stru_1894D90, v0)`
  - `GameBase/PAL3.cpp:1180` `0x005415C0(v12)`
  - `Misc/MainPropUI.cpp:1468,1492,1741` `0x00493E40((int)this, this->m_gaugeIndex)`
- 问题：`...` 原型接受任意参数且默认提升，ABI（尤其 thiscall 的 ECX、返回值使用）不可验证；这是编译/链接占位。`nearby_4ec480()` 定义当前在 `free_functions.cpp:7919`，说明有可恢复的命名/原型路径。
- 修复方向：按每个 VA 查真实函数/调用点恢复签名（thiscall/cdecl、参数个数、返回值），对确实无符号的地址至少用已证原型的显式函数指针；禁止 `...` 作为默认兜底。

### 1.4 `JUMPOUT` 非 void 空体被补 `return 0`（1 处）

- 规则：`pipeline/gen/stages/stage5_fixup.py:5546 _fix_637_jumpout_return`（:5544-5553）见 `// C4716: JUMPOUT is empty macro` 时插入 `return 0;`。
- 生成源：`pal3/src/free_functions.cpp:5766`：`return 0; // C4716: JUMPOUT is empty macro`。
- 问题：`JUMPOUT` 是 Hex-Rays 对跳转出函数控制流的占位，不是“返回 0”；返回 0 是编造行为。当前生成源另有 5 处 `JUMPOUT(...)` 宏调用（`free_functions.cpp:4735,6771,7375...`）需要按真实跳转目标/尾调用处理。
- 修复方向：该地址的真实控制流（jmp/尾调/不可达）需单独反汇编取证；C4716 应通过恢复控制流/合法死代码处理，不能补 0 返回值。

## 2. P1：规则当前可能未命中，但本身会改变语义/类型

- `_fix_static_method_calls`（stage5_fixup.py:556）：无条件把 `((Cls*)0)->Method(` 改 `Cls::Method(`，未验证 static；会把空 this 调用变成静态调用，行为改变。当前生成源该模式未检出，但规则仍可被新输入触发。
- `_fix_line_self_ctor_extra_args`（:2166）：对同类 `C((C*)((char*)this-N), extra)` 丢弃尾实参并假定零参 ctor；实参可能有副作用且 ctor 参数可能真实存在。当前生成源未做可靠单统计，需在重生成前加测试。
- `_fix_line_todo_member_call`（:2178）：对 `_todo_HHHHHH` 成员调用生成函数指针调用（当前 0 处）；与命名铁律冲突，应改为取真实成员/函数原型。
- `_fix_572_overloaded_pmf`（:5261，默认关）：把 overloaded PMF 转成 `(void (__thiscall *)(void *))&Cls::M`，协议错误；禁止作为默认修复（PMF 另见 StageA）。
- `_fix_c2440_batch531`（:5198）：包含 `return p->Cls::Cls();` → `return p;`（丢弃构造调用），以及 `ClassValue = (Cls)ptrVar` → `*(Cls*)(&ptrVar)` 的位面重解释；语义改变，需逐例验证。**已修复（§16，ev_0480）**：通用丢弃构造分支已删除，唯一活跃的 `CEffModel::AllocEffect` 由 P-A16 保留构造；class_value 改为仅对已声明局部/参数且目标类头文件 4 字节者转换，数组/全局/函数/未知保持原 cast；BinkClose/`int**` 两个确认 0 输入 0 输出分支删除；DWORD/槽/数组与 union `m_pCurrentTask` 保留。
- `_fix_c2440_mfp_void_cast`（~:5964）：`(T)(unsigned long)(BinkClose(...))` → `(T)(BinkClose(...), 0)`（逗号表达式）需核对原 ABI/返回值；当前生成未见该具体模式，但规则会改变表达式求值结果。
- `_fix_singleton_byvalue_decls`（:1685）：`gbSingleton_T` 值型局部改指针声明，改变对象大小/生命周期/栈布局；需要确定原程序是按值还是按指针。
- `_fix_line_addr_of_member_call`（:1720）：剥离 `(INT)&Cls::Call()->member` 的 `&`，假设取的是成员值；若原表达式确实是成员地址则错误。
- `_fix_register_this_alias`（:723）：把 this 别名强制视为 this，保留 `+=`/`[` 形状；需覆盖别名重赋值/偏移用例。
- `_fix_614_nval_ptr`：按 usage 把 `int nValN` 改成 `void *` 等，可能改变局部变量位型；当前 `Combat/CCBSystem.cpp:1979` 的 `void * nVal3` 带 `#528` 注记，需检查是否为泄漏合成局部变量。
- `_fix_597_rules`：`Scene/CameraCtrl.cpp:200` 处把 x87 推导的 `float *` 改成 `float`（`#597` 标记）；需确认 st6 语义，不可仅按类型通过。
- `_fix_639_cleanup`（:5651）：对 skip plan 的符号改为变参函数指针/固定地址调用（当前该机制的影响需与 §1.3 合并统计）；`_fix_655` 硬编码 `gbColorQuad` cast，需查来源。
- `_fix_637_unknown_libname`：当前生成 0 处；路径是 variadic `unknown_libname_N(...)` 占位，一旦命中应 fail-closed 而不是编造原型。

## 3. P2：大多是等价/语法层修正，但必须验证而不是自动信任

以下规则主要做显式 cast、指针/整型中间转换、枚举 cast、参数类型修正、C2664/C2440/C494 级联修复；当前读取未发现像 §1 那样直接改变调用目标/常量/控制流的硬编码，但会改变重载/ABI/位型，必须用阶段 5 单测 + S2/L1 + 目标函数反汇编核对：

- `_fix_line_dword_slots`、`_fix_line_dword_store_ptr`、`_fix_line_implicit_conv_assign`、`_fix_line_deref_slot_ptr_assign`、`_fix_line_int_to_ptr_assign`、`_fix_line_obj_to_int_cast`、`_fix_line_plain_var_assign`、`_fix_line_assign_type_families`、`_fix_line_double_ptr_cast`、`_fix_line_hex_base_subscript`、`_fix_line_literal_subscript`、`_fix_ptr_misc_families`、`_fix_uchar_arg_to_char`、`_fix_typed_fnptr_args`、`_fix_typed_fnptr_calls`、`_fix_c2440_cast` 家族（多数只补 cast/位面转换）。
- `_fix_early_return_inversion`（:5152）：仅针对 `>0` 条件与 `else return 0` 重排，逻辑等价但改变代码布局；生成字节验收前不要假定 L1 不变。
- `_fix_c2059_noarg_call`（:5191）：仅当定义无参数时恢复 `();`，是等价调用修复。
- `_fix_561_dword_member_addr(_impl)`、`_fix_c2664_named_calls(_impl)`：签名驱动的地址/参数修正，需和 load annotation/真实成员布局交叉验证。
- `_fix_line_enum_const_assign`、`_fix_line_enum_rhs_cast`、`_fix_ulo`/`_fix_ulong_uint_cast`、`_fix_operator_new_cast` 等：类型显式化为主。
- 运行时/代码注释、字符串/换行清理、死变量清理（`_fix_637_asm_operand_decls` 等）不改变目标，但需确保没有吞掉副作用。

## 4. 修复优先级与验收建议

1. **先修 P0 生成源可见项**：`_fix_590_batch`（8 处 `_ftol(0.0)`）、`_fix_618_free_artifacts` 的 hook0 + 7 处 VA varargs + g_CurrentTime/g_pScriptObjArray 硬编码、`_fix_637_jumpout_return`（1 处 + 5 处 JUMPOUT）——这些都是运行时行为点。
2. 再修 P1 规则本身并加 fail-closed/测试（尤其 `#531` 丢 ctor、`#572` 错误 PMF cast、`#2166` 丢参数、`#556` 空 this→静态调用）。
3. P2 暂按阶段 5 单测+字节验收批次推进，不以“注释说字节中性”当证据。
4. 每个修复必须有：原版/反编译/调用点证据、生成源 diff、失败前/后测试、`apply→export→codegen→probe`（worktree），合并后主库权威 `loop --expect-s2 249/249 --expect-errors 0 --expect-l1 643`；禁止 `/FORCE`、禁止静默 0/编造归属。跨文件改动只提交语义文件，不提交 loop 自动产物。

## 5. 复现命令

在正确 bootstrap 的 worktree（`pipeline/worktree_setup.py <path>`）中：

```bash
python3 pipeline/cli.py export
python3 pipeline/cli.py codegen all --skip-probe --no-snapshot
python3 pipeline/cli.py probe s1
python3 pipeline/cli.py probe s2
# 或完整验证（IDB 独占，主库/其他 worktree 无 loop 时）：
python3 pipeline/cli.py loop --expect-s2 249/249 --expect-errors 0 --expect-l1 643
```

审计计数命令（对生成源快照）：

```bash
grep -rn "_ftol(0.0)\|SetWindowsHookExA(13, 0\|C4716: JUMPOUT is empty macro" pal3/src
python3 - <<'PY'
import pathlib,re
pat=re.compile(r'(\(\(void|\(void) \(__cdecl \*\)\(\.\.\.\)\)0x([0-9A-Fa-f]+)')
for f in pathlib.Path('pal3/src').rglob('*'):
    if f.suffix not in ('.cpp','.h'): continue
    for i,l in enumerate(f.read_text(errors='replace').splitlines(),1):
        if pat.search(l): print(f, i, l.strip())
PY
```

## 6. 局限

- 本审计未执行二进制反汇编逐点核对（除已引用的规则/生成源），P0/P1 数量是当前快照静态计数；生成源会在修复后变化。
- `stage5_fixup.py` 的规则按顺序运行且有重入/幂等依赖；修复一条规则可能改变后续规则输入。必须用阶段 5 规则级测试验证。
- 未审计 stage3_cleanup 的 vtable 空 stub、emit_cpp 的 N33/#587、phantom/nullsub/forced globals；它们由 `loss-codegen-auditor` 单独负责，两份报告汇总后再评估总降级面。

## 7. 修复后验证（2026-12-20 深夜；ev_0463）

- `loss-stage5` 修复提交 `f56dab997`（merge `0678d2ae7`）：`include/pal3/ida_defs.h` 改为 `long __cdecl _ftol(void)`；stage5 删除 `_ftol(0.0)` 注入；`SetWindowsHookExA(13, ...)` 恢复 `(HOOKPROC)0x005417C0`，不再写 0。
- 测试：`tests/test_590_batch.py`、新增 `tests/test_618_free_artifacts.py` 等 19 passed；主库 merge 后权威 loop（含 PMF 修复后 `f0e07a376`）：S2 249/249、errors 0、L1 643。
- 生成源快照验证：`_ftol(0.0)` 0 处、`_ftol()` 8 处；`pal3/src/free_functions.cpp:11770` 为 `SetWindowsHookExA(13, (HOOKPROC)0x005417C0, hInstance, 0)`。
- **仍未修**：`_fix_618_free_artifacts` 的变参函数指针化/hardcoded `_auto_4221d0`（5 个调用，7 处变参站点）、`#618` 其它硬编码地址；`_fix_637_jumpout_return`（1处补 return0）、`_fix_590_batch` 其余风险；`_fix_572`/`_fix_531`/`_fix_546` 等需逐类审计。它们仍按本报告 P0/P1/P2 清单跟踪，不得宣称全部清零。

## 8. 其余 varargs/callback 修复与主库验证（2026-12-21；ev_0465/ev_0466）

- `loss-varargs` 修复提交 `18feb051c`（合并 `d034e1869`）：
  - stage5 `_fix_618_free_artifacts` 改发符号 `KbdHookProc`；新增 `functions.json` 0x005417c0 `KbdHookProc`（`LRESULT __stdcall(int nCode, WPARAM wParam, LPARAM lParam)`，A：原函数 `ret 0xc`、`CallNextHookEx [0x56a16c]`、WinMain `push 0x5417c0; push 0xd`）并解除 `external_exclusions` 的 crt_runtime 排除。
  - `RoleSystem::LoadSceneData` 0x004221d0（`void __thiscall(char *pszSceneName, char *pszSceneDesc)`；调用点 ECX=0xC12B48 `g_RoleSystemInstance`），原 VFileSystem auto-name 排除移除。
  - `UIQuadManager::Destroy` 0x005415c0（`void __thiscall()`；释放 +0x10/+0x14/+0x18，经 `[0x56a58c]`），旧 cdecl `crt_sub_005415C0` 条目移除、旧排除解除。
  - `MainPropUI::FormatStatusCaption` 0x00493e40（`void __thiscall(int nGaugeIndex)`；原函数尾 `ret $4`，3 调用点 ECX=MainPropUI、push m_gaugeIndex），旧 SceneMgr 错名排除解除。
  - `globals.json` 新增 0x0058b7e0 `g_szSceneHeaderMagic` `char[4]`（原字节 `53 43 4e 00`="SCN"，0x4222b2 xref）。
  - 测试：`tests/test_618_free_artifacts.py` 2 passed。
- 隔离 `loss-varargs` 全 loop：apply 66.8s / export 296.9s / codegen 627.9s / probe 423.4s / match 96.6s；**S2 249/249、errors 0、L1 643→644、matched 3693/4182、link buckets 0**；严格 link 249 units、`errors_by_code {}`、`unresolved {}`、`duplicates {}`、`lib_overrides {}`。
- 合入后主库权威 loop（`/home/peng/workspace/main_loop_after_varargs.log`）：apply 63.6s / export 289.6s / codegen 608.5s / probe 429.7s / match 97.3s；**S2 249/249、errors 0、L1 644**；`AGENTS.md` 当前基线更新为 `--expect-l1 644`。
- 生成源验证：`pal3/src/free_functions.h:152` KbdHookProc decl、`free_functions.cpp:11708` def、`:11801` 调用符号（不再硬编码 VA）；`pal3/src/Role/RoleSystem.cpp:7299` LoadSceneData、`:7319` 使用 `g_szSceneHeaderMagic`；`pal3/src/UI/UIQuadManager.cpp:22` Destroy、`Pal3.cpp:1180` 调用；`pal3/src/Misc/MainPropUI.cpp:693` FormatStatusCaption 定义、`:1509/:1533/:1782` 调用；`globals.cpp:221` extern 定义。
- 仍未修（继续跟踪）：0x005359B0 的 thiscall(double) 归属（MiniGame3 m_pUnknownObject 内 UISceneFrm 相似体，待证据）、0x00541490 jmp alias/0x00541630 atexit 调用、`_fix_637_jumpout_return` 与其它 618 变参/伪地址路径；不影响本次已验证项。

## 9. 严格链接 249-objs exe 与启动 smoke（2026-12-21；ev_0467）

- 在 `9b3469544`（varargs 合并、主库基线 L1 644）后，用 S2 对象目录构造 249-objs 严格链接（`pipeline/link_probe.py` 方案，无 `/FORCE:MULTIPLE`）：
  - 链接 rc=0，`errors_by_code {}`、`unresolved 0`、`duplicates 0`、`lib_overrides 0`；仅原版/既有 2 条 LNK4049（`gbCamera::RenderPost`、`gbOBBox::GetBBox`）warning。
  - 可执行 `pal3_after_varargs.exe` 与带 `/MAP` 的 `pal3_after_varargs_map.exe`；后者 sha256 `53b0b9dbb134d6066241cbf2b3257e3fec4cea645026c0eba4dcbbed09eaf8b1`。
  - map 证明回调以符号链接：`?KbdHookProc@@YGJHIJ@Z` @0x4d61a2；另 `RoleSystem::LoadSceneData`、`MainPropUI::FormatStatusCaption`、`g_szSceneHeaderMagic` 均在 map 中（不是硬编码 VA）。
- wine/xvfb 启动 smoke：进程未崩溃，`startup_after_varargs.png`（sha256 `a12583ace4f808013d5154ab7d883eed8a7efe7cbc0d451fcc9577c81af2b2cc`）显示与原版相同的 “Please Insert Disc4 to Driver I: / OK / Cancel” 对话框——启动链进一步通过，仍仅验证到光盘检查对话框；键盘 hook 真实回调未触发验证。
- 生成 KbdHookProc 体与原版 0x5417c0 编译形态不同（编译器/代码形态差异，未纳入 L1 证据）；此项只证明符号与功能路径恢复，不宣称字节匹配。
- 仍未修：0x005359B0/0x00541490 等 above；另外 readability advisory 仍 FAIL（当前生成源相对旧基线真实增长，待归因后显式更新基线），completeness 仍 advisory。

## 10. 伪函数入口清理与 Scene 签名/reg 解引用修复（2026-12-21；ev_0468/ev_0469）

- **伪函数入口清理（ev_0468）**：5 个被误登记为函数入口的地址实际是对齐 NOP（`0x4a1a7c` size4、`0x4518fe` size2、`0x4c6831` size15、`0x4d589c` size4、`0x5137ef` size1），decomp 全是 `JUMPOUT(真函数)`，真函数另有正确 owner（`0x4a1a80` UIRoleDialog、`0x451900` UIListBox、`0x4c6840`、`0x4d58a0` CEffMgr、`0x5137f0` CCBSystem）。已删除 5 struct methods + 4 functions.json 条目；消除 `stage5 _fix_637_jumpout_return` 的 `return 0; // C4716` 占位，无 caller 丢失。孤立 loss-jumpout loop S2 249/249 errors0 L1 644。
- **Scene::UIUpdate 签名修正（ev_0469）**：0x420150 原尾 `ret 8`、无返回赋值、唯一形参 `fld QWORD PTR [esp+0x18]`；改为 `void __thiscall(double dFrameDelta)`。旧 `double(double,double)` 导致 0x5359bf call analysis failed，进而使 0x5359b0 decompile None。修正不改变程序语义（调用点均忽略返回值）。
- **stage5 reg 指针解引用修复（ev_0469）**：新增局部指针声明的类型推断与 `*reg_X`（含 cast 前缀）补铸，修复 `(Actor *)*reg_ESI` 等 C2100；隔离 loss-scene loop S2 249/249 errors0 L1 644；主库权威 loop 同绿。
- **归属教训**：0x535600/0x535650/0x5359b0 曾被尝试挂 UISceneFrm，但 UISceneFrm vptr@0 与 0x535650 将 [this] 清 0 冲突（对象 new(0xC94)，UISceneFrm size 0xCD8）；这些方法已从 worktree 回退，未合主库；真实类名待证。

## 11. 伪入口/Scene 修正后的严格链接与启动 smoke（2026-12-21；ev_0470）

- 在 `54f6dba68`（jumpout 假入口 + Scene 签名 + stage5 reg 修复合并后）用 249 S2 objs 重新严格 LINK（无 `/FORCE`）：rc0，`errors {}`、unresolved0、duplicates0、lib_overrides0；仅2条既有 LNK4049（`gbCamera::RenderPost`、`gbOBBox::GetBBox`）；exe `pal3_after_scene.exe` 2,269,184 B。
- wine/xvfb smoke：`startup_after_scene.png`（sha256 `0d3b8b0e830f7e00966ca637265bd114bd998cdf44a1ea94e22cdc2f0c97e2f3`）显示原版 Disc4 对话框；日志仅 X connection killed。仍未点击确认/未验证 hook 或后续界面。
- 生成源剩余降级扫描：C4716 JUMPOUT return0=0、TODO _PmfToInt=0、_ftol(0.0)=0、hook VA硬编码=0；仅剩 `0x005359B0`、`0x00541490` 两个 cdecl varargs 函数指针调用。0x535600/0x535650/0x5359b0 的 UISceneFrm 归属被 vptr/字段矛盾证伪并已回退（真实类待证）；0x541490 是 jmp UIQuadManager::Destroy 的 alias，待处理。

## 12. 0x00541490 jmp thunk alias 修复（2026-12-21；ev_0471）

- `0x00541490` 是 `e9 2b 01 00 00` → `0x005415c0` UIQuadManager::Destroy 的 5 字节 jmp thunk；`0x00541630 InitUIQuadManagerSingleton` 原为 `mov ecx,0x1894d90; jmp 0x541490`。旧 external_exclusions 按 crt_sub_00541490/compiler_thunk 排除，生成 `(*(void (__cdecl *)(...))0x00541490)(&stru_1894D90, v0)`（丢 this/ABI 错）。
- 修复：`functions.json` 申明 `j_UIQuadManager_Destroy`（thiscall void(UIQuadManager *this)）；external_exclusions 改 decompile/A；生成 wrapper `j_UIQuadManager_Destroy(UIQuadManager *_this){ _this->UIQuadManager::Destroy(); }`，atexit wrapper 调用符号。
- 隔离 loss-alias loop1（`pipeline/_logs/loss_alias_loop1.log`）S2 249/249 errors0 L1 644；新增回归测试 `tests/test_ui_quad_destroy_alias.py`。分支提交 960cc8e69，主库 merge 09ed92e92；主库权威 loop（`/home/peng/workspace/main_loop_after_alias.log`）S2 249/249 errors0 L1 644（apply60.4/export281.9/codegen593.9/probe425.4/match95.8s）。生成源剩余 varargs 仅 `0x005359B0`（真实类未识别）。

## 13. 虚函数空桩合成路径退役（2026-12-21；ev_0472）

- 生成源虽已无空桩（0 条），但 `pipeline/gen/stages/emit_cpp.py::_emit_virtual_stubs` 仍保留 #587/#599 的 N33 自动合成逻辑，属于 latent 降级路径。已改为只保留注释空 TU（稳定单元数），永不合成 unresolved 虚函数定义；未解析符号统一交给严格链接门禁 fail-closed。
- 新增 `tests/test_emit_virtual_stubs_retired.py`：即使 link_census 含 unresolved 虚函数符号且 N33 标 empty_stub，输出也只有注释、无 `Class::Method` 定义/无 include。
- 隔离 loss-emitstub loop（`pipeline/_logs/loss_emitstub_loop1.log`）与主库权威 loop（`/home/peng/workspace/main_loop_after_emitstub.log`）：S2 249/249、errors 0、L1 644、link buckets 0，`_virtual_stubs.cpp` 仅注释。

## 14. P-A5 泄漏 nValN 局部合成退役（2026-12-21；ev_0473/ev_0474）

发现 stage5 的 P-A5 规则会给 Hex-Rays 未声明的 `nValN` 标识符补一个 `int`/`void*` 栈局部；这些标识符实际是两个**缺失的全局**，补局部等于静默遮蔽真实绑定：

- `0x00d8e480` = `g_nScriptFogParamC`（int）：`ClearIntParams` 与 A/B 一起清零，`Op_Enable_SwordSkill` 从三条字符串取第 3 个值，`Op_FogH` 作为 `CEffMgr::Init` 第 4 个雾参数，`Op_Snow` 写 `SceneObject[42]`。A 级证据 ev_0473。
- `0x005dc3dc` = `g_nPendingCombatRoleIndex`（int）：`CCBSystem::CheckBattleEnd` 17 处直接读写；角色循环中保存当前索引、两处重置 `-1`，后续用于 `GetRoleField`/`qmemcpy`/玩家集分派。该状态必须跨 `CheckBattleEnd` 调用持久；P-A5 的局部声明会把全局行为改成栈局部语义（且 #614 曾改为 `void*`）。A 级证据 ev_0474。

两全局已补 `globals.json`；`_declare_leaked_nval_locals` 与 `_fix_614_nval_ptr` 改为 no-op（后续泄漏由编译/链接 fail-closed，必须补注解）。pytest 4 passed；隔离 loop S2 249/249 errors0 L1 644 link0；生成源确认使用两全局且无 P-A5 注释/局部。

**主库权威复核（2026-12-21 07:12）**：合并 `f129976b2` 后主库 loop（`/home/peng/workspace/main_loop_after_leaklocal.log`）apply62.7/export282.6/codegen593.1/probe432.7/match101.9s；**S2 249/249 · errors 0 · L1 644 · link buckets 0**，生成源使用 `g_nScriptFogParamC` / `g_nPendingCombatRoleIndex`，无 P-A5 局部注入。


## 15. latent stage5 语义改写规则退役（2026-12-21；ev_0477）

- 按 §2 P1 清单，对四条规则做当前生成源扫描：`((Cls*)0)->Method(`、`gbSingleton_<T> var;`、自对象构造带额外实参、`_todo_<hex>` 成员调用均为 **0 处**。
- 这四条规则没有二进制/ABI 证据，且都会在输入重现时静默改变语义：
  - `_fix_static_method_calls` 无条件把 `((Cls*)0)->Method()` 改成 `Cls::Method()`，将成员调用改为静态调用；
  - `_fix_singleton_byvalue_decls` 把 `gbSingleton_<T> v;` 的值类型/生命周期改为指针；
  - `_fix_line_self_ctor_extra_args` 丢弃构造实参 `extra`；
  - `_fix_line_todo_member_call` 把伪语义 `_todo_HHHHHH` 名称编码为未验证地址的函数指针调用。
- 四条函数均改为 no-op / fail-closed，保留原生成行以便编译暴露；`tests/test_stage5_lost4_rules.py` 增加/更新针对四条规则的“原样返回”测试（6 passed）。后续复现必须走 annotation/IDA 取证，不得在 codegen 层编造静默修复。


### 15.1 活跃输入：0x00456200 的真实自由函数恢复（ev_0478）

retirement 后的第一次隔离 loop 暴露 S2 248/249：`UIScenePanel.cpp` 中 `TaskBookUI::_todo_456200(v35)` 无成员定义（旧 `_fix_line_todo_member_call` 会改写为 `(*(void (__cdecl *)(...))0x456200)(v35)`，此前被生成源计数掩盖）。二进制核对 0x456200：
- 唯一 caller `0x44df32`（UIScenePanel::StopAllSounds）`push ecx; call 0x456200; add esp,4`，cdecl 1 个栈参数；参数来自 `m_hSettingsUI->+0x1fd30`（TaskBookUI 选择索引，+0x1fd38 为有效标志）；
- 函数体：`push 0; mov ecx,&g_gamefrm; call UIGameFrm::Load` → `mov eax,[esp+4]; push eax; call GetSaveDataManager(0x5394f0); mov ecx,eax; call Actor::DoSceneTransition(0x537a90); ret`，返回 `int`（EAX 来自 DoSceneTransition）。
- 已把 entity decision 0x00456200 从 skip/exclude 改为 `decompile`，functions.json 登记 `LoadTaskBookSaveGame`（cdecl int(int nSaveIndex)），新增 `tests/test_456200_load_task_book_save.py`（1 passed）与 ev_0478（A/resolved）。隔离 loop3（apply64.7/export298.3/codegen620.0/probe442.6/match100.4s）通过：S2 249/249、errors0、L1 644、link buckets 0；生成 `free_functions.h:163` 声明 `int LoadTaskBookSaveGame(int nSaveIndex)`，`UIScenePanel.cpp` 直接调用符号。


### 15.2 主库权威 loop 验证

合入 `2da851bae` 后主库权威 loop（`/home/peng/workspace/main_loop_after_latent_rules.log`）：apply66.4/export294.6/codegen608.4/probe439.3/match103.0s；S2 249/249、errors 0、L1 644、link buckets 0。生成源 `free_functions.h:163` 为 `int LoadTaskBookSaveGame(int nSaveIndex);`，`free_functions.cpp:4944` 定义，`UIScenePanel.cpp:1163` 直接调用该符号；旧 `_todo_456200` 名称不再出现。四条 latent 规则退役与 0x00456200 转正已由主库 loop 验证。

## 16. `_fix_597_rules` STRUCT0 子规则退役（2026-12-21；ev_0479）

- **病灶**：`_fix_597_rules` 的 STRUCT0 子规则把 `structObj = 0.0;` 改成 `memset(&obj,0,sizeof obj)`，把“看起来是浮点赋值”的 struct 行改成 `*(float *)&obj = (float)(...)`。该文本改写不是等价变换，且在强制 lvar 类型错误时静默掩盖问题。本次只退役 STRUCT0，FLOATPTR / PTRADD / PTRTRIPLE 保留。
- **UIBigMap 确定语义破坏**：`asm/pal3/decomp/UIBigMap_LoadSceneint_char_const_00423a70.json` 原文 `v44 = (OpenSceneFile)(element - (_DWORD)v4);`；`v44` 是 4 字节 `OpenSceneFile`，构造函数/偏移语义为 int，同函数后续 `*((gbVec3D *)((char *)v46 + *(_DWORD *)&v44))` 以它为字节偏移。旧生成 `pal3/src/Misc/UIBigMap.cpp:517` 为 `*(float *)&v44 = (float)((element - (_DWORD)v4));`，数值错误。退役后生成恢复为 `v44 = (OpenSceneFile)(element - (_DWORD)v4);`，line 521 的 `*(_DWORD *)&v44` 偏移语义恢复。
- **RoleSystem 逐行核对**：`asm/pal3/decomp/RoleSystem_MoveToTileint_int_00412a90.json` 的 IDA lvar `pTargetPos` 是 4 字节栈槽（esp+0xc），与 `v11`（+0x10）、`v12`（+0x14）三个相邻字共同构成传给 `SetMoveTarget(float*, int)` 的 12 字节 gbVec3D 缓冲；二进制 `0x412a90` 将三字清零，并写 x=v7、y=0、z=v8；decomp 原生为标量赋值 `pTargetPos=0.0 / v11=0 / v12=0.0`、`pTargetPos=v7 / v12=v13`，无 `.x/.y/.z` 字段访问。旧 annotation 把该 lvar 标成 `struct gbVec3D` 才是 STRUCT0 误触发的根因：`memset(&pTargetPos,0,sizeof)` 是越界猜测，`*(float *)&pTargetPos=(float)(v7)` 更是隐藏类型错误。已把 `data/annotations/structs/RoleSystem.json` 中 `0x00412a90` 的 lvars `pTargetPos` 改为 `float`（补 lvars_source 证据），decomp/生成源恢复 `float pTargetPos; pTargetPos=0.0f; ... pTargetPos=v7; ... SetMoveTarget((float *)(&pTargetPos), nMode)`。
- **零初始化原则**：树内全部 decomp JSON 扫描显示 struct-typed lvar 的 `= 0.0` 仅此一处；真正的 struct 零初始化 Hex-Rays 本身已输出 `memset(&obj,0,sizeof obj)`（如 `MovePartyFollowers_0040de10.json` 的 `v24`，随后有 `v24.x/.y/.z` 访问）。因此 STRUCT0 的零初始化文本改写也一并退役；当前树生成源除该 RoleSystem 行外无 STRUCT0 memset/位型写产物。fail-closed：未来若出现同类行，保留原样让编译/annotation 暴露类型问题，不再猜测。
- **回归**：新增 `tests/test_597_struct0.py`（7 passed）覆盖 OpenSceneFile cast 不改写、RoleSystem 标量赋值原样、STRUCT0 零初始化形状不改写、FLOATPTR/PTRADD/PTRTRIPLE 保留、kill switch；连同 `tests/test_641_cleanup.py` 共 14 passed。
- **隔离验证**：`PAL3_EVIDENCE_LEDGER=... PROBE_WORKERS=1 PROBE_TIMEOUT=180 python pipeline/cli.py loop --expect-s2 249/249 --expect-errors 0 --expect-l1 644`（日志 `pipeline/_logs/loss_597_loop1.log`）通过。apply 68.6s / export 320.9s / codegen 655.9s rc1（既有恒红 `compile_regression` 记录 232/232 vs 实况 249/249，TOLERATED）/ probe 470.6s / match 102.8s；**S2 249/249 · errors 0 · L1 644 · link buckets 0**；生成源无 `*(float *)&v44` 与 `*(float *)&pTargetPos` 残留。证据台账 ev_0479（A/resolved）。

## 17. batch531 class_value fail-closed 与 CEffModel 构造恢复（2026-12-21；ev_0480）

- **病灶层**：stage5 文本改写层 `pipeline/gen/stages/stage5_fixup.py::_fix_c2440_batch531` 的 `class_value` 规则无条件把 `x = (Cls)var;` 改为 `x = *(Cls *)(&var);`，未检查 `var` 声明/作用域/尺寸，误伤 `(LPARAM)Buffer`、`(LPARAM)aRole_*` 等数组/全局/函数 cast；消费者是 codegen 输出的 `pal3/src/**/*.cpp`。旧审计中的 `return p->Cls::Cls()`/BinkClose/`int**` 需要实测输入，不能只按 `decomp/src` 计数。
- **class_value 收紧**（stage5_fixup.py:5477 起）：新增 `_batch531_class_sizes()` 扫描已生成 `pal3/src/**/*.h` 的 class/struct 定义与 `// total size: 0xN`（缓存，异常/缺头返回 `{}`，fail-closed 不转换）；`_batch531_local_4byte_vars()` 只接受函数签名/体内显式声明的指针或 4 字节标量（`int/unsigned/long/DWORD/LONG...`），数组、函数/函数指针、类对象、未知声明、全局/成员名不进入集合。转换条件为 `type not in builtin and class_sizes.get(type)==4 and var != 'this' and var in local4`。不按变量名首字母/大小写猜类型。
- **死分支清理**：`return p->Cls::Cls()` 通用丢弃构造分支、BinkClose 括号 cast、`(int * *)` 去星分支删除（BinkClose/int** 按旧规则输入/输出均确认为 0）；DWORD 数组/槽/`_DWORD*` 子规则与 union `m_pCurrentTask` 分支保持。
- **并非死分支的 CEffModel**：旧审计称 decomp/src 0 命中，但 stage3 先产出 `return v1->CEffModel::CEffModel();`，bins 0x4cfd00 `CEffModel::AllocEffect` 是 `push 0x68; call operator new; test eax; je; mov ecx,eax; jmp 0x4cfc70; xor eax,eax; ret`，旧规则改成 `return v1;` 会丢构造调用（首轮 loop 暴露 `pal3/src/Effect/CEffModel.cpp:111 C2440`）。改为由 `_run_inner` P-A16 泛化输出 `return new ((void *)v1) CEffModel();`（stage5_fixup.py:3695），保留构造并与 `PAL3_DISABLE_531_BATCH` 解耦；通用 `return p->Cls::Cls()` 丢弃分支仍删除。
- **隔离 loop1**（`pipeline/_logs/loss_531_loop1.log`）：apply 70.2s / export 321.8s / codegen 642.8s（已知恒红 compile_regression 232/232 vs 实况 249/249，TOLERATED）/ probe 465.2s / match 104.8s；**S2 249/249、errors 0、L1 644→645、matched 3692/4179、link buckets 0**。命令 `--expect-l1 644` 退出 1 仅因精确断言 `实得 645`，是净改善，按 lead 指示不回退、不为此单独重跑完整 loop；主库合并后权威 loop 复核 645。
- **L1 +1 归属**：对比主库 625 项与 worktree 626 项 `s4_l1_identity_cur`，唯一新增为 `CEffModel::AllocEffect(void)` @0x4cfd00（24 字节），无函数丢失；objdump 原版与 `/tmp/pal3_probe_76bf4a9f/s4_0f84c27d.obj` 对比指令完全一致（仅重定位 don't-care），重定位分别指向 `operator new` 与 `??0CEffModel@@QAE@XZ`（ctor），为合法 byte-match，非 L1 重定位误报。
- **生成源复核**：精确 class_value 形态仅 5 处：`pal3/src/GameBase/SoundContext.cpp:39/42/46`（`v6/v8/nMode` 已声明局部指针/参数，SoundContext total size 0x4）与 `pal3/src/Misc/UIBigMap.cpp:570/719`（`v16/v33` 已声明局部指针，OpenSceneFile total size 0x4）；其余 35 处恢复原 cast，如 `pal3/src/Combat/CCBRoleState.cpp:2369-2380 (LPARAM)aRole_0/aV/aHp/aGp/aMp`、`:2530 (LPARAM)Buffer`，`pal3/src/Misc/CCBUICtrl.cpp:1298/1340/1754 (LPARAM)Buffer`，`pal3/src/GameBase/PAL3.cpp:1182 (WNDPROC)WinProc`。全树 grep `*(...*)(&Buffer|aRole_*|...)` 为 0 命中。
- **测试**：`tests/test_c2440_batch531.py` 19 项（数组/全局 cast 保留、声明局部安全转换、未知类尺寸/非 4 字节/函数指针保留、三个死分支原样、P-A16 placement new）；定向 pytest 命令（batch531 + assign_families + fixup_migration + early_return_inversion + c2664_families + p_a4_buffer_retired + stage5_lost4_rules）**45 passed in 2.39s**。
- **风险/边界**：`class_sizes` 依赖 codegen 时已生成头；缺头/解析失败时缓存 `{}`，class_value 不转换（保守）。`_batch531_class_sizes` 为进程内缓存，若同一进程先扫描到无头再生成头，会保持空直到下个进程（当前 codegen 顺序先发射头再跑 stage5，正常）。局部声明解析按行/正则，未识别形态进 bad 而不转换；union `m_pCurrentTask` 分支本次未动。

### 17.1 主库权威 loop 验证

- loss-597 合入主库 `25ee4580c` 后，主库权威 loop（`/home/peng/workspace/main_loop_after_597.log`）：apply68.0/export315.7/codegen649.4/probe443.4/match101.0s；S2 249/249、errors0、L1 644、link buckets0。
- loss-531 合入主库 `d35429717` 后，主库权威 loop（`/home/peng/workspace/main_loop_after_531.log`）：apply69.2/export310.6/codegen638.3/probe437.7/match105.8s；S2 249/249、errors0、**L1 645**、link buckets0。L1 +1 与隔离 worktree 一致（`CEffModel::AllocEffect` @0x4cfd00；身份 diff 无其它 perfect 丢失）。

## 18. stage5 `_fix_line_addr_of_member_call` 投机改写退役（2026-12-21；ev_0481）

- `pipeline/gen/stages/stage5_fixup.py::_fix_line_addr_of_member_call` 改为原样返回的 no-op，并从 `_fix_c2440_casts` 调用链移除。旧规则按正则删除 `(unsigned long)&` 或裸 `&` 并改写 `Cls::Call()->member`，把“取成员值/地址”的歧义表达式按形态猜测；没有二进制/ABI 证据。
- 当前生成源扫描旧规则形态 0 命中；和此前四条 latent 规则退役同理，保留规则只会让未来输入被静默改写。改为 fail-closed，让编译错误暴露真实问题。
- 测试：`pipeline/gen/test_pmf_cast.py` 四个旧改写断言改为“原样保留”不变量（4 cases）；`test_pmf_cast.py` 与 `test_c2440_assign_families.py` 合计 15 passed。
- 隔离 `loss-addr` loop1（`pipeline/_logs/loss_addr_loop1.log`）：S2 249/249、errors 0、L1 644、link buckets 0（base 当时 L1 644）；证据 ev_0481（B/resolved）。
- 主库合并 `bfc295ec8` 后，权威 loop（`/home/peng/workspace/main_loop_after_addr.log`）：apply68.0/export303.3/codegen619.9/probe438.8/match100.3s；S2 249/249、errors 0、**L1 645**、link buckets 0。合并无 L1 回退。

## 19. stage5 #546/#572/#637 latent 规则退役与 BinkClose 活跃实例（2026-12-21；ev_0482）

- 按 §2 P1 清单，三条 latent/known-wrong stage5 规则退役：
  - `_fix_572_overloaded_pmf`（`pipeline/gen/stages/stage5_fixup.py:5649`）改为 no-op 并从 `run()` 调用链移除；旧逻辑在 `PAL3_ENABLE_572_PMF=1` 时把 overloaded PMF 改写成 `_PmfToInt((void (__thiscall *)(void *))&Cls::M)`，协议/ABI 错误。环境变量不再能激活任何改写；其他 PMF 逻辑未动。
  - `_fix_637_unknown_libname`（`:5920`）改为 no-op 并从 `run()` 调用链移除，同时删除 `_RE_637_UNKLIB`；不再合成 `extern "C" void unknown_libname_<N>(...)` varargs 占位。当前生成源 0 处；未来未知地址保持原样，由编译/链接 fail-closed 暴露。
  - `_RE546_VOID_CAST` 及其 comma 子规则（旧 `:6350`）退役：`_fix_c2440_mfp_void_cast`（`:6339`）不再把 `(T)(unsigned long)(BinkClose(...))` 改写成 `(T)(BinkClose(...), 0)`；PMF `_PmfToInt`、数组 `psz`、`_DWORD` pmember 三个子规则保留。
- **活跃 BinkClose 实例（与审计 §2“当前 0 处”不符）**：退役前当前生成源有 1 处 comma：`pal3/src/Misc/gbBinkVideo.cpp:1414` `result = (int)(BinkClose(this->m_hBink), 0);`；对应 decomp `asm/pal3/decomp/gbBinkVideo_CloseBinkVideovoid_0053c420.json` 原文 `result = BinkClose(this->m_hBink);`。根因是 `stage5_fixup.py:5294 _fix_c2440_scalar_from_ptr` 的 pointerish 判定 `'->' in rhs` 被实参 `this->m_hBink` 触发，先产生 `(int)(unsigned long)(BinkClose(...))`，再由 546 comma 规则兜底。`include/pal3/ida_defs.h:278` 的 BinkClose 是 `__declspec(dllimport) void __stdcall BinkClose(void *)`，不能把 SDK 声明改为 int；二进制 `0x53c420` 在 `call [0x56a1d0]` 后直接 `mov [esi+0xc],0; pop esi; ret`，返回值即 EAX（CloseBinkVideo 调用者 PlayVideo/OpenBinkVideo 也不使用返回值）。只删 comma 规则会让该行触发 MSVC6 `C2440: 'type cast' : cannot convert from 'void' to 'unsigned long'`，S2 会掉到 248/249。因此在 441 中加入窄处理 `_VOID_CALL_RETURN_CASTS`（`stage5_fixup.py:5291`）：BinkClose 赋值调用生成 `((int (__stdcall *)(void *))BinkClose)(this->m_hBink)`，保持单次调用与 EAX 返回，不产生 comma 表达式，也不修改 SDK 声明。该函数指针 cast 已用 MSVC6 编译验证（含 dllimport），并将 CloseBinkVideo 调用行从 comma 语义中救出。
- **测试**：`tests/test_c2440_mfp_void_cast.py` 的 BinkClose 用例改为断言原样返回/无 `, 0)`（其余 PMF/array/DWORD 用例保留）；`tests/test_572_overloaded_pmf.py` 改为无论 `PAL3_ENABLE_572_PMF` 开关均原样返回；`tests/test_637_fail_units.py::test_unknown_libname_not_declared` 断言不合成 extern 且保留原文；`tests/test_c2440_bitcast.py` 新增活跃 BinkClose 的 `int (__stdcall *)(void *)` 函数指针调用回归。定向 pytest 4 文件共 **20 passed**。
- **隔离 loop1**（`pipeline/_logs/loss_latent2_loop1.log`）：apply 70.3s / export 328.1s / codegen 660.4s（rc1，既有恒红 compile_regression 232/232 vs 实况 249/249，TOLERATED）/ probe 483.6s / match 115.4s；match matched 3692/4179、L1 646（base 645，+1）。**S2 249/249 · errors 0 · L1 646 · link buckets 0**（`--expect-l1 645` 因实得 646 而 exit 1；唯一新增 L1 为 `gbBinkVideo::CloseBinkVideo(void)` @0x53c420（26 字节，编译 obj 指令序列与原件一致：push esi/mov esi,ecx/mov eax,[esi+0xc]/test/je 0x53c438/push eax/call BinkClose IAT/mov [esi+0xc],0/pop esi/ret），属净改善、未回退）。生成源 `pal3/src/Misc/gbBinkVideo.cpp:1414` 已为 `result = ((int (__stdcall *)(void *))BinkClose)(this->m_hBink);`，无 comma；全树 `unknown_libname_<N>(` 函数占位为 0 处。证据台账 ev_0482（B/resolved）。
- **残余风险**：BinkClose 的窄函数指针处理是 codegen 层对“SDK void 但 IDA 当作 int 返回”的补偿，真正根因仍在 IDA 导入原型/CloseBinkVideo 返回类型标注；若后续 annotation/export 产出正确的 void 调用形，可删除 `_VOID_CALL_RETURN_CASTS` 避免永久补丁。`_fix_637_unknown_libname` 退役后，若未来重跑出现带 `unknown_libname_<N>` 的输入，阶段 5 不再注入声明，这是预期的 fail-closed；应由 annotation/导出层命名真实地址。

## 20. `_fix_618_free_artifacts` 通用变参占位转换退役与两个暴露根修复（2026-12-21；ev_0483）

- **退役范围**：`pipeline/gen/stages/stage5_fixup.py::_fix_618_free_artifacts` 删除了第 4/5 段通用转换及其 `_addr_call`/`_repl_auto` 辅助：不再把 `nearby_XXXX(...)` / `crt_sub_XXXX(...)` 改写为 `(*(void (__cdecl *)(...))0xVA)(args);`，不再把 `atexit(SingletonThunk_XXXX)` 改写为 `atexit((void (__cdecl *)(void))0xVA)`，不再把 `_auto_XXXX` 伪方法（含硬编码 `VFileSystem::_auto_4221d0` → `0x004221D0`）改写为变参函数指针。此类转换丢弃调用约定/返回值/参数类型，是静默 ABI 降级；改为原样保留让编译/链接 fail-closed。删除死辅助后无残留 `_addr_call`/`_repl_auto`/`0x004221D0` 规则。**保留**有证据的具体修复：`SetWindowsHookExA(13, fn,` → `KbdHookProc`、`(void *)g_pScriptObjArray` cast、`(PAL3 *)g_CurrentTime` cast、`_load_618_fastcall_names` cc 修正（本项不是 §1.2 的 hook 修复，hook 修复继续保留）。
- **loop1 fail-closed 暴露**：`pipeline/_logs/loss_618_loop1.log` 在退役后首次隔离 loop 报 `pal3/src/free_functions.cpp:9355 C2065 'nearby_5359B0'` 与 `:9614 C2065 'SingletonThunk_00539530'`（S2 248/249、errors 2、link unresolved 208）；此前正是被已退役的通用转换掩盖。按 fail-closed 纪律不回退通用规则，改为补根：
  - `0x00539530`：二进制 `b9 50 15 7b 01`（`mov ecx,0x17b1550` `g_ActorSaveData`）`e9 b6 e0 ff ff`（`jmp 0x5375f0 Actor::ClearPathBuffer`）；`GetSaveDataManager` 0x5394f0 以 `atexit` 注册，回调 ABI 为 `cdecl void(void)`。在 `data/annotations/functions.json` 新增 `CleanupActorSaveData`（cdecl/void/0 参，A 级，name_note 说明固定 ECX 清理存档路径缓冲），并把 `data/annotations/decompile_plan/external_exclusions.json` 的原 `compiler_global_init_stub`/`exclude` 改为 `decompile`/A/`cdecl_global_cleanup_thunk`。生成 `void CleanupActorSaveData(){ (((Actor *)&g_ActorSaveData))->Actor::ClearPathBuffer(); }`，`atexit(CleanupActorSaveData)` 符号化。
  - `0x005359b0`：真实 thiscall(double) 上下文函数，ECX=对象（MiniGame3+4 字段对象），栈上两个 dword=double `fVal` 且 `ret 8`；体内 `Scene::UIUpdate([this], fVal)`（0x420150）、`EffectUpdate(fVal)`（0x422e40）、`if (byte[this+0xC0C]) InputSystem::ProcessFrame(this+0xC0D)`（0x410360）并清零该字节。真实类未知，不发明类：从 `entity_decisions.json` 移除 0x005359B0 的 `_nearby_5359B0` exclude 项，在 `functions.json` 新增自由助手 `free_helper_confirmed=true` 的 `UpdateSceneEffectInput`（thiscall，`void *a1, double fVal`，A 级）以保留 ECX 接收者与 double 参数；生成声明 `void UpdateSceneEffectInput(void *a1, double fVal)`（`free_sig_decl` 对自由函数丢 thiscall 的既有约定，见 `pipeline/gen/data.py:27`），调用点 `UpdateSceneEffectInput((void *)((_DWORD *)reg_ESI)[1], nVala)`。
- **测试**：`tests/test_618_free_artifacts.py` 新增 5 个“原样保留/禁止合成”断言（`nearby_4EC480`、`crt_sub_00540070`、`atexit(SingletonThunk_0054...)`、`_auto_4221d0`/VFileSystem、具体保留修复）；新增 `tests/test_loss_618_annotation_recovery.py` 锁定两个注解/排除决策。定向 `pytest tests/test_618_free_artifacts.py tests/test_stage5_path_resolution.py tests/test_loss_618_annotation_recovery.py -q` = **19 passed**。
- **隔离 loop2**（`pipeline/_logs/loss_618_loop2.log`）：apply rc=0/73.4s · export rc=0/309.5s · codegen rc=0/665.0s · probe rc=0/455.5s · match rc=0/101.4s；**S2 249/249 · errors 0 · L1 645 · match matched 3692/4181 · link buckets 0**；断言全部满足。生成源复查：`(.*void (__cdecl *)(...))0x` 0 命中、`0x004221D0` 0 命中、`atexit((void (__cdecl *)(void))0x` 0 命中；仅余 `pal3/src/free_functions.cpp:7929 int nearby_4ec480()` 定义名（无调用，未被旧规则匹配）；`KbdHookProc`、`(void **)(g_pScriptObjArray)`、`(PAL3 *)(unsigned long)(g_CurrentTime)` 均在。
- **残差/风险**：① `UpdateSceneEffectInput` 真实类仍未知，自由函数声明丢失 thiscall（codegen `free_sig_decl` 不发射自由函数 thiscall），属既有 `Method_4D70B0` 同型 ABI 近似，待后续类归属证据；② 生成体含未初始化 `InputSystem *v3`（原二进制调用 0x410360 未在调用前重设 ECX，目标体未读取该 ECX，但生成源码有未初始化局部读风险）；③ 未改 `AGENTS.md` 基线，未合并/推送，等待主库合并后权威 loop。

## 21. 主库合并 #546/#572/#637 与 #618 后的权威 loop（2026-12-21；ev_0482/ev_0483）

- 主库先 cherry-pick `3aa7ec457`（#546/#572/#637：ev_0482）再 cherry-pick `700843513`（#618 generic varargs 退役与 CleanupActorSaveData / UpdateSceneEffectInput 根修复：ev_0483）；两份文档条目合并时保留 §19/§20。
- 主库权威 loop `/home/peng/workspace/main_loop_after_latent2_618.log`：apply 70.7s · export 319.2s · codegen 678.3s rc0 · probe 476.9s · match 104.8s；**S2 249/249、errors 0、L1 646、link buckets 0**；match matched 3692/4181。`AGENTS.md` 当前基线更新为 `--expect-l1 646`。
- 独立 loop 证据：`loss_latent2_loop1.log` S2 249/249 errors0 L1 646（新 perfect `gbBinkVideo::CloseBinkVideo(void)` @0x53c420）；`loss_618_loop2.log` S2 249/249 errors0 L1 645（base 645；退役后两处真实根 CleanupActorSaveData/UpdateSceneEffectInput 修复，link buckets 0）。
- 已知残余：`UpdateSceneEffectInput` 真实类未知，自由函数声明目前经 `free_sig_decl` 丢失 `__thiscall`（既有 free-helper ABI 近似，后续需按 ABI 证据统一修复/核查）；生成体含未初始化 `InputSystem *v3`（目标 0x410360 不读该 ECX，但源码层面仍是风险）。这两项不得视为 ABI 完全等价；在本轮 loop 中已记录为残余风险。

## 22. 合并 latent2+618 后的严格链接验证（2026-12-21；ev_0484）

- 在 HEAD `c6617cdb1` 上运行 `pipeline/link_probe.py --census data/status/probe_census.json --keep-objs`（日志 `/home/peng/workspace/strict_link_after_latent2_618.log`）：249 objs、无 `/FORCE`，`linker errors by code: {}`、`unresolved external symbols: 0`、`duplicate definitions: 0`、`import-lib overrides: 0`；link-gate 无回归。证据台账 ev_0484（A/resolved）。
- 当前主库 HEAD `c6617cdb1`（L1 646）；主库工作区仅有 loop 生成产物与第三方子模块脏项，无运行中主库 loop。

## 23. `_fix_register_this_alias` 重赋值后误折叠修正（2026-12-21；ev_0486）

- **病灶层**：`pipeline/gen/stages/stage5_fixup.py::_fix_register_this_alias` 是无条件的文本别名删除+全量折叠：一见 `v = this;` 就删赋值并把全文 `v->` / `(T*)v` 改成 `this`，不检查 `v` 之后是否被重赋值。消费者是 stage5 生成源 `pal3/src/**/*.cpp`；decomp 中大量 `v2 = this; ... v2 = (T *)((char *)v2 + 100); ... v2->field` 的重赋值是子对象/偏移指针，折叠会丢位移。
- **活跃错误实证**：`asm/pal3/decomp/ScreenEffectRingNode_Destroyint_004bf1d0.json` 原文 `v2 = this; ... v2 = (ScreenEffectRingNode *)((char *)v2 + 100); ... pCullObj = (gbRenderEffect *)v2->pCullObj; v3->pTexArray = (gbTextureArray *)v2;`。二进制 `0x4bf1d0`：`mov ecx,[esi]`/`mov eax,[esi+0x64]`，随后 `add edi,0x64; mov ecx,[edi+0x44]` 即读取 `[this+0xA8]`（`gbRenderEffect` 成员），`mov [esi+0x10],edi` 即 `pTexArray = this+0x64`。旧输出为 `pCullObj = (gbRenderEffect *)this->pCullObj;`（读 `this+0x44`）与 `v3->pTexArray = (gbTextureArray *)this;`，两处均语义错误；修正后生成 `pal3/src/Misc/ScreenEffectRingNode.cpp:179-186` 为 `v2 = (ScreenEffectRingNode *)(this); ... v2 = (ScreenEffectRingNode *)((char *)v2 + 100); ... pCullObj = (gbRenderEffect *)v2->pCullObj; v3->pTexArray = (gbTextureArray *)v2;`。
- **修正规则**：只折叠首次值改变重赋值之前的 `alias->` / `(T*)alias`；重赋值及其后原样保留；复合赋值（`+=` 等）/ `++`/`--` 也作为边界；`alias = this;` 仅在折叠后剩余代码不再引用该别名时删除，否则保留（`_ESI` 由 F83 提升为 `reg_ESI`）。对全量 decomp 做旧/新规则函数级对比：**78 个函数**输出发生改变（均为重赋值边界修正，如 `ScriptVM::ExecuteBlock`、`ScreenEffectNode::UpdateRenderInfo`、`PalScript::HasNext` 等），无新增编译/链接错误。
- **其余 P1 规则当前生成源实测（post-loop）**：`_fix_c2440_mfp_void_cast` PMF=`0`、array `psz`=`0`、DWORD member=`0`；`_fix_639_cleanup` 的 LONG 参数=`0`、class cast=`0`、operator 形=`0`、FogParam.type=`0`、skip-call map 唯一键 `_sdtor_2`（0x00420430）调用=`0`；`_fix_655` 精确替换 `(int *)&this->m_btnPar[0].m_color`=`0`；`_fix_597_rules` FLOATPTR 活跃=`1`（`pal3/src/Scene/CameraCtrl.cpp:200` `float v7; // st6`，后续 245/246/248 为标量算术/`sin(v7)`，规则正确，保留）、PTRTRIPLE 两形=`0`/`0`。这些零命中的 latent 规则未在本轮继续改动，保留待后续单独取证退役。
- **测试**：`tests/test_stage5_this_alias_reassign.py` 新增 `test_compound_assignment_also_blocks_folding`、`test_reassigned_alias_before_reassign_still_folds`，共 7 项通过；定向 pytest（alias_reassign + stage5_lost4_rules + 597_struct0 + 641_cleanup + c2440_mfp_void_cast + stage5_path_resolution）**43 passed**。
- **隔离 loop**（`pipeline/_logs/loop_loss_p1_alias_20261221.log`）：命令 `PROBE_WORKERS=1 PROBE_TIMEOUT=180 python pipeline/cli.py loop --expect-s2 249/249 --expect-errors 0 --expect-l1 646`，exit0；apply 69.3s · export 316.7s · codegen 636.5s rc1（既有恒红 `compile_regression` 记录 232/232 / 实况 249/249，TOLERATED）· probe 436.5s · match 99.4s；**S2 249/249 · errors 0 · L1 646 · match matched 3692/4181 · link buckets 0**。L1 与 base 持平（646），无新 perfect、无回退，按活跃语义错误取证保留修正。证据台账 ev_0486（A/resolved）。

## 24. this-alias 重赋值修正后的主库权威 loop 与严格链接（2026-12-21；ev_0486/ev_0487）

- 主库合并 `de92be11d`（`_fix_register_this_alias` 只折叠首次值改变之前的别名；78 个 decomp 函数输出改变，证据 ev_0486）后运行 `/home/peng/workspace/main_loop_after_this_alias.log`：apply 67.5s · export 313.7s · codegen 639.3s rc0 · probe 443.1s · match 99.0s；**S2 249/249、errors 0、L1 646、link buckets 0**；match matched 3692/4181。
- 严格链接 `pipeline/link_probe.py --census data/status/probe_census.json --keep-objs`（日志 `/home/peng/workspace/strict_link_after_this_alias.log`）：249 objs、无 `/FORCE`；`linker errors by code: {}`、`unresolved 0`、`duplicates 0`、`lib_overrides 0`。证据台账 ev_0487（A/resolved）。
- 主库 HEAD `de92be11d`（后续仅文档/证据提交），当前 loop 基线 L1 646；无运行中主库 loop；loop 生成产物未提交。

## 25. latent P1 规则“零命中退役”复核与部分退役（2026-12-21；ev_0488）

- **病灶层**：`pipeline/gen/stages/stage5_fixup.py` 的 stage5 文本改写位于 codegen 后段，消费者是 `pal3/src/**/*.cpp`。ev_0486 记的“post-loop 生成源 0/0/0”是在**规则已经改写之后**的产物上扫原始模式，不能证明规则零命中；全退役首轮 `pipeline/_logs/loss_zero_loop1.log` 立刻暴露真活跃输入：S2 243/249、errors 7（C2440/C2664/C2110/C2039）、L1 None，17 个生成 cpp 相对基线变化（如 `Combat/CCBStage.cpp:7812`、`Combat/CCBStageScene.cpp:1699`、`Misc/UIBigMap.cpp:276`、`Role/RoleSystem.cpp:4051`、`UI/UIManager.cpp:108`、`UI/PropUI.cpp:1428`）。根因：把规则**输入**在带规则管道下的输出模式误当成了**输入**命中数。
- **本轮真正退役的子规则（生成源零命中/零调用，fail-closed 不再文本猜测）**：
  - `_fix_639_cleanup`：LONG 参数 / class cast / skip-call 绝对地址三条。skip map 动态实测唯一键 `_sdtor_2`（0x00420430），全生成源调用 **0**；旧 `_639_SKIP_CALLS`/`_639_LONG_PARAM_RX`/`_639_CLASS_CAST_RX` 及其调用与控制流删除。
  - `_fix_597_rules`：PTRTRIPLE 第二形 `(char *)A + (char *)B - (char *)C`（旧生成源原始形态 0 命中）；保留第一形。
- **经证据拒绝退役、必须保留的活跃子规则**：
  - `_fix_c2440_mfp_void_cast` 三支均活跃：PMF/cdecl 中转 **2**（`Combat/CCBStage.cpp:7812` `gbOBBox::GetCenter`、`Misc/UIBigMap.cpp:276` `gbVec3D::operator-`）、数组 `psz` **1**（`Combat/CCBStageScene.cpp:1699`）、`_DWORD` pmember **1**（`UI/PropUI.cpp:1428`）。函数与调用保留，`hardcode_policies.json` 的 `c2440_mfp_void_cast_546` 保持 `enabled: true`。
  - `_fix_639_cleanup`：operator PMF 形 **1**（`Misc/UIBigMap.cpp:276` `gbVec3D::operator-`，全退役时暴露为 `_PmfToInt(gbVec3D::operator)-`）、上下文 `(int *)&this->` 实参 cast **153**（如 `Misc/UIBigMap.cpp:1759` C2664）、`FogParam.type→mode` **1**（`UI/UIManager.cpp:108` C2039）。三支原样保留。
  - `_fix_655` 不是零命中：其输入由 639 的实参 cast 在 `Misc/LineupUI.cpp:7152` 链路产生 **1** 处（生成 `(gbColorQuad *)((gbColorQuad *)&this->m_btnPar[0].m_color)`），保留且必须在 639 之后。
  - `_fix_597_rules` FLOATPTR 活跃 **1**（`Scene/CameraCtrl.cpp:200`）和 PTRTRIPLE 第一形活跃 **1**（`Role/RoleSystem.cpp:4051`，修 C2110），原样保留；STRUCT0 已按 ev_0479 退役。
- **生成源语义不变复核**：部分退役后 fresh 生成 `pal3/src` 与编辑前 seed 逐文件 diff 为空（仅 `_manifest.json` 时间戳差异）；fresh 扫描均验证退役旧形为 0（LONG/class/`_sdtor_2` skip call/PTRTRIPLE form2），保留形仍为活跃命中。
- **测试**：`tests/test_639_fail_units2.py`（class cast/LONG param/skip call/`_sdtor_2` 原样；operator/FogParam/arg cast 仍改写）、`tests/test_597_struct0.py`（第二形原样、第一形保留、FLOATPTR/PTRADD 保持）；`tests/test_annotation_read_guard.py` helper 配额 6→4（删除 `_639_skip_call_map` 两次直读调用）。定向 pytest `test_c2440_mfp_void_cast.py test_639_fail_units2.py test_fresh_653_655_fixes.py test_597_struct0.py test_annotation_read_guard.py test_stage5_this_alias_reassign.py` = **37 passed**。
- **隔离 loop**：`pipeline/_logs/loss_zero_loop2.log`，命令 `PROBE_WORKERS=1 PROBE_TIMEOUT=180 /home/peng/.pyenv/versions/3.10.14/bin/python pipeline/cli.py loop --expect-s2 249/249 --expect-errors 0 --expect-l1 646`，**EXIT=0**；apply 70.2s · export 315.2s · codegen 669.0s · probe 487.3s · match 112.2s；**S2 249/249 · errors 0 · L1 646 · match matched 3692/4181 · link buckets 0**；既有恒红 `compile_regression` 232/232 vs 实况 249/249 标 TOLERATED。L1 与 base 646 持平，无新 perfect、无回退；生成源语义不变。证据台账 **ev_0488（B/resolved）**。

## 26. 主库合并 zero-hit P1 子规则退役后的权威 loop（2026-12-21；ev_0488）

- 主库 cherry-pick `fbe03c974` → `939fb4c42`（`_fix_639_cleanup` 的 LONG 参/class cast/skip-call map、`_fix_597_rules` PTRTRIPLE 第二形态退役；活跃 PMF/array/DWORD/operator/FLOATPTR/PTRADD 保留）。
- 主库权威 loop `/home/peng/workspace/main_loop_after_zero.log`：apply 69.5s · export 304.9s · codegen 638.8s rc0 · probe 505.1s · match 117.6s；**S2 249/249、errors 0、L1 646、link buckets 0**；match matched 3692/4181。AGENTS 基线保持 646。
- 隔离 loop1 全退役对照：S2 243/249、errors7、link unresolved 268（证明规则有活跃命中，不能按 post-loop 生成源计数判零）；隔离 loop2 最终 S2 249/249 errors0 L1 646 link0。故最终只退役零命中子规则，保留活跃改写。
- 归类教训：规则命中数必须在“规则运行前/关闭规则”条件下测，post-loop 产物计数不能证明零命中。

## 27. gbFogParam/gbGfxManager 头布局修复与 639 `FogParam.type→mode` 退役（2026-12-21；ev_0489）

- **病灶层**：`pipeline/gen/stages/stage5_fixup.py::_fix_639_cleanup` 末尾一条正则 `re.sub(r'(FogParam\s*(?:\.|->)\s*)type\b', r'\1mode', code)` 在 codegen 后段把 Hex-Rays 的正确成员名 `FogParam.type` 改写成 `FogParam.mode`（消费者：`pal3/src/**/*.cpp`，命中 `UI/UIManager.cpp:108`）。同时 `include/gbengine/gbGfxManager.h` 是陈旧布局：`gbFogParam` 为 `enable,color,start,end,density,mode,reserved[7]`（mode 在 +0x10，缺 plane），且 `gbClearParam` 多一个 `flags`（20B vs 注解/PDB 16B）使 `gbGfxManager` 后续成员全部 +4 漂移；此前 #760 为补偿该 +4 删了 `_pad5EC[4]`。
- **二进制真值**：`original/PAL3.exe` 0x41f497 `cmp DWORD PTR [edx+0x598],0x1`（edx=`g_gfxMgr` @0xbfda60；FogParam 在 gbGfxManager+0x598）证明 +0x00 是 `type`；0x41f520–0x41f539 读 `[eax+0x5b0/+0x5b4/+0x5b8]`=FogParam+0x18/+0x1c/+0x20 为 start/end/density。`data/annotations/structs/gbFogParam.json` 与 `data/pdb/pdb_export.json` 一致：size 52，type@0, color@4, mode@0x14, start@0x18, end@0x1c, density@0x20, plane@0x24；`UIManager_Rendervoid_0041f370.json` 原文 `gfxMgr->FogParam.type == 1`。gbGfxManager 注解/PDB size 1520（0x5F0），D3D 派生 2288（0x8F0）。
- **修正**：header `gbFogParam` 改为 `type,color,_pad08[3],mode,start,end,density,plane[4]`（0x34）；`gbClearParam` 删除陈旧 `flags` 恢复 16B 并补回 `_pad5EC[4]`；engine 侧 `FogParam.enable`→`FogParam.type`（`gbGfxManager.cpp:100,325`、`gbGfxManager_D3D.cpp:752`、`gbGeomNode.cpp:922`），`ClearParam.flags`→`ClearParam.clearflag`（`gbGfxManager_D3D.cpp:877`）。`_fix_639_cleanup` 仅退役 `FogParam.type→mode` 一条正则，保留 operator PMF 与 `(int *)&this->` 实参 cast 两支。证据台账 ev_0489（A/resolved）。
- **编译器裁判**：新增 `tests/test_gb_fogparam_layout.py`（注解/PDB/头文本 + MSVC6/wine 静态断言 `sizeof/offsetof`：gbFogParam=52、type@0、color@4、mode@0x14、start@0x18、end@0x1c、density@0x20、plane@0x24、gbClearParam=16、gbGfxManager=0x5F0、FogParam@0x598、+0x18/+0x1c/+0x20=0x5b0/0x5b4/0x5b8、D3D=0x8F0），4 passed；`tests/test_639_fail_units2.py` 改为 `test_fogparam_type_left_alone`，共定向 10 passed。
- **隔离 loop**（`pipeline/_logs/fogparam_loop1.log`）：apply 70.4s · export 322.7s · codegen 670.5s rc1（既有恒红 compile_regression 232/232 vs 249/249，TOLERATED）· probe 502.5s · match 113.5s；**S2 249/249 · errors 0 · L1 646 · matched 3692/4181 · link buckets 0**，EXIT=0。生成 `pal3/src/UI/UIManager.cpp:108` 为 `if ( gfxMgr->FogParam.type == 1 )`，编译 obj（`data/status/match_objs/1078fdd2622e525a/s4_fb3ab5f6.obj`）反汇编为 `cmp DWORD PTR [edx+0x598],0x1`、`mov [eax+0x5b0/0x5b4/0x5b8]`，与原件 0x41f497/0x41f520–0x41f539 一致（UIManager::Render 仍 partial 17.4%，属其它差异）。L1 646 与主库当前基线持平；identity 集与主库 uncommitted 当前值 627 项完全一致（主库相对分支 HEAD 的 +4 来自 main 的 byte-render 合并，非本改动）。
- **注意**：首次 loop1 在 apply 阶段被 `check_annotations` 的 `DBCS-SPLICE` 毒行拦下（header 137/138 行中文注释行尾 lead 字节吞换行）；改为 ASCII 注释后通过。本 worktree 分支未改 AGENTS 基线行；loop 生成产物未提交。

## 28. CEffMgr::ReleaseAllEffects（0x4ceaf0）恢复与 `_E<hex>` 截断调用退役（2026-12-21；ev_0490）

- **病灶层**：`pipeline/gen/stages/stage5_fixup.py::_fix_574_absolute_memory` 在 codegen 后段把 decomp 的 `_E68(this)` 正则改写为 `((void (__cdecl *)(void *))0xE68)(this);`（消费者 `pal3/src/Effect/CEffMgr.cpp:839`）；错误地址（0x4ceaf0 → 0xE68 截断）与错误 ABI（cdecl 而非 thiscall）。根因是 `pipeline/ida/export_full.py` 依据 `data/annotations/decompile_plan/external_exclusions.json` 将 0x004ceaf0 按 `crt_init`/`$E68`/B 排除，未反编译、未注解。
- **二进制恢复（A）**：`original/PAL3.exe:0x4ceaf0-0x4ceb57`：`push ebx/esi/edi; mov ecx,edi; ebx=0x800; esi=edi+0x92c;` 循环槽：`m_bActive`(esi-4/槽+0xc) 与 `m_bInUse`(esi-3/槽+0xd) 为真时 `mov (%esi),ecx; mov (%ecx),eax; call *0xc(%eax)`（m_pEffect→vtable+0xc DestroyEffect），若 `slot+0xe` 借用标志==0 且 `m_pEffect` 非空则 `push 1; call *(edx)`（deleting dtor），随后 `dec dword [edi+0xa91c]`（m_nEff）并清零 20B 槽（`movl $0,(esi); mov 0,(ecx..ecx+0x10)`）；无栈参、plain ret、EAX=0。唯一直接调用点 `0x4cdd32 mov %edi,%ecx; 0x4cdd34 call 0x4ceaf0`（CreateEffect 全 2048 槽满回退，接着读 m_nEff 调 0x4cea80 ReleaseCompletedEffects）。PAL3A 0x4bda24 同构（memset 0x14 清槽）。定名 `CEffMgr::ReleaseAllEffects`（thiscall void(void)，与 ReleaseCompletedEffects/ReleaseAllRefs 家族一致；PDB PAL3A 的 DelAllCreatedObj 尺寸/地址不对应，仅参考）。
- **注解/plan 改动**：`data/annotations/structs/CEffMgr.json` methods 新增 `0x004ceaf0` ReleaseAllEffects，`sig_model {return:void, cc:thiscall, params:[], varargs:false, pending:false}`，evidence_level verified，name_note 记录上述 A 证据链；`data/annotations/decompile_plan/external_exclusions.json` 0x004ceaf0 由 `exclude`/B/`crt_init`/skip_payload `$E68` 改 `decompile`/A/`thiscall_method_recovered`（provenance manual_e68_recovery_20261221，rule_fired manual），无重复/残留条目。
- **stage5 退役**：`pipeline/gen/stages/stage5_fixup.py::_fix_574_absolute_memory` 删除 `_RE_574_ABS_CALL` 与绝对调用改写，保留已验证的 `MEMORY[addr]=v` → `*(_DWORD *)(addr)=v` 存储改写（`UITabCtrl::SetItemParam` 0x46d0c3 `mov [0x44],ecx`，生成 `Misc/UITabCtrl.cpp:21`）；docstring 修正为 `PAL3_DISABLE_574_ABS=1` 关闭、默认开启。未知 `_E<hex>` fail-closed 原样保留。
- **生成/编译验证**：隔离 loop `pipeline/_logs/e68_loop1.log`（命令 `PROBE_WORKERS=1 PROBE_TIMEOUT=180 ... loop --expect-s2 249/249 --expect-errors 0 --expect-l1 646`，EXIT=0）：apply 71.4s · export 324.9s · codegen 700.1s（既有恒红 compile_regression 232/232 vs 249/249 TOLERATED）· probe 489.8s · match 113.4s；**S2 249/249 · errors 0 · L1 646 · match matched 3693/4182 · link buckets 0**。`pal3/src/Effect/CEffMgr.cpp:839` = `this->CEffMgr::ReleaseAllEffects();`，无 `0xE68` cast；`asm/pal3/decomp/CEffMgr_CreateEffect...json` 现为 `CEffMgr::ReleaseAllEffects(this)`；`CEffMgr::CreateEffect` match 9.1 partial（base 7.2 partial），`CEffMgr::ReleaseAllEffects` partial 3.8（非 perfect，L1 646 持平无回退）。
- **测试**：`tests/test_574_absolute_memory.py`（memory store 默认改写、`_E68(this);` 原样、`PAL3_DISABLE_574_ABS=1` 恒等）+ `tests/test_unresolved_literal.py` + `tests/test_msvc6_mangle.py` = **21 passed**；`pipeline/check_annotations.py` PASS。证据台账 **ev_0490（A/resolved）**。

## 29. 主库合并 fogparam/e68 后的权威 loop（2026-12-21；ev_0489/ev_0490）

- 主库 cherry-pick fogparam `538785f7e`→`1d4562b11`、fix-e68 `d2bed8c09`→`2de432e06`（CHANGE_LOG/audit 手工保留 §27/§28；其余无冲突）。
- 主库权威 loop `/home/peng/workspace/main_loop_after_fogparam_e68.log`：apply 63.9s · export 307.0s · codegen 640.9s rc0 · probe 478.2s · match 110.1s；**S2 249/249、errors 0、L1 646（matched 3693/4182）、link buckets 0**，断言满足 EXIT=0。AGENTS 基线保持 646。
- 生成源确认：`pal3/src/UI/UIManager.cpp:108` `FogParam.type == 1`；`pal3/src/Effect/CEffMgr.cpp:839` `this->CEffMgr::ReleaseAllEffects();`（无 0xE68 cast）。证据台账 ev_0489（A，FogParam layout+639 退役）、ev_0490（A，ReleaseAllEffects+574 截断调用退役）已在 2de432e06 提交。


## 30. PMF sret-thiscall 成员调用还原（2026-12-21；ev_0491）

- **ABI 证据**：IAT 0x56a474=`?GetCenter@gbOBBox@@QBE?AUgbVec3D@@XZ`（gbengine.dll RVA 0x27c00）、0x56a2c8=`??GgbVec3D@@QBE?AU0@XZ`（RVA 0x2010）。两者反汇编均为 ECX=this、一个 sret 栈参、`ret 4`；原版调用点 0x50a9e5（`mov ecx,eax; call [0x56a474]`）与 0x4188d3（`mov ecx,ebx; call [0x56a2c8]`）均匹配。Hex-Rays 源形含 `__return_ptr __struct_ptr` + `__thiscall` fnptr；stage5 把 `_PmfToInt` 包装后按 cdecl 两栈参调用，ABI 错。
- **修复**：`pipeline/gen/stages/stage5_fixup.py::_fix_sret_this_pmf_calls` 只匹配上述两个已证调用形，还原为成员直调（`pal3/src/Combat/CCBStage.cpp:7812`、`pal3/src/Misc/UIBigMap.cpp:277`）；其他 `_PmfToInt` 原样 fail-closed。`_run_inner` 末尾在 639/641 后再调用一次，以匹配最终 `&gbVec3D::operator-` 形。
- **验证**：tests `pipeline/gen/test_pmf_cast.py` 11 passed；隔离 loop `pipeline/_logs/pmfabi_loop2.log` EXIT=0，S2 249/249 · errors 0 · L1 646 · link0（apply 64.5s/export 297.0s/codegen 619.7s/probe 489.0s/match 112.7s）。证据 **ev_0491（A/resolved）**。


## 31. 主库合并 PMF sret/thiscall ABI 修复后的权威 loop（2026-12-22；ev_0491）

- 主库 merge `d8ea15edc`（PMF sret/thiscall 修复，ev_0491）后权威 loop `/home/peng/workspace/main_loop_after_pmfabi.log`：apply 67.0s / export 321.4s / codegen 678.2s rc0 / probe 470.9s / match 108.5s；**S2 249/249 · errors 0 · L1 646 · link buckets 0**；生成源 `pal3/src/Combat/CCBStage.cpp:7812` 与 `pal3/src/Misc/UIBigMap.cpp:277` 为成员直调，库中两处 `_PmfToInt` cdecl 强转调用消失；ev_0491 已在共享台账提交。主库基线保持 646。
## 32. `_fix_531_explicit_this_calls` fail-closed 收紧与 SDK header fallback（2026-12-22；ev_0492）

- **病灶层**：`pipeline/gen/stages/stage5_fixup.py::_fix_531_explicit_this_calls` 的 pass2 `pat1` 分支对 `&x`/`*p`/`(T*)x` 首参不检查 `method_sigs`/`__thiscall`/arity；pass1 无 ctor/dtor 守卫，且 `(T*)` 正则 `[^,]*` 接受尾随表达式；消费者是 codegen 生成的 `pal3/src/**/*.cpp`（含 `__asm` 函数 tree-sitter 失败路径）。decomp 全量模拟旧规则可改写 **412 个 NOSIG 目标**（top：`gbVec3D::Normalize` 81、`gbVisNode::SetTimeScale` 33、`gbVec3D::Length` 27、`gbRefObject::Release` 21、`CIniFile::ReadLine` 20、`gbMatrix4::SetAxisAngle` 15、`LoadIdentity` 14）。
- **收紧规则**：两个 pass 统一为平衡括号扫描；要求 qualified 在 `method_sigs`（或 SDK fallback）、sig 含 `__thiscall`、首参为 `Cls *this`、参数总数 == rest 实参数 + 1；两 pass 均跳过 static / ctor / dtor；首参只允许 `&ident` / `ident` / `*ident` / `(T*)ident` / `(T*)ident[idx]...`（纯下标，无算术/箭头/成员/命名空间链）；无 sig / 命名空间限定类原样保留；输出以 `((` 开头，幂等、不二次改写。
- **SDK 窄补（仅本规则内只读）**：`_531_parse_sdk_thiscall_sigs` 解析 `include/gbengine_api.h` 中显式 `__thiscall Class::Method(params);` 声明（配平括号、记录参数表、注释屏蔽、重载歧义丢弃、缺 header/解析失败为空），只在 `method_sigs` 没有该 key 时 fallback，不改 `store.method_sigs`（stage2/3/4 不受影响）。`gbVec3D::Length`（`include/gbengine_api.h:454`，`0x24FE0`）与 `gbVec3D::Normalize`（`:456`，`0x250A0`）有显式 thiscall 头声明及 `gbengine.dll` 导出证据。
- **首轮严格 loop**（`pipeline/_logs/531hard_loop1.log`，无 SDK fallback / cast-subscript 形）：apply 73.6s · export 337.1s · codegen 639.5s rc1 · probe 485.1s；**S2 245/249、errors 4、L1 None**。4 处旧 fail-open 站点被拒绝后编译报 C2660：`pal3/src/Misc/PathObj.cpp:133`、`pal3/src/Role/RoleSystem.cpp:1982`、`pal3/src/UI/UIScene.cpp:150`（gbVec3D::Length/Normalize，需 SDK header 证据）与 `pal3/src/free_functions.cpp:9293`（`ArcSceneObject::UpdateOscillation((ArcSceneObject *)v1[3], ...)`，__thiscall/arity 已过、首参是纯下标 cast）。据此仅补上述两类有证据窄形，不放宽任意 NOSIG、不做站点白名单。
- **测试**：`tests/test_531_explicit_this_calls.py` + `tests/test_c2440_batch531.py` **31 passed**（thiscall+arity、cdecl/stdcall/varargs/static、ctor/dtor 含 multiline、NOSIG、Namespace/chained/offset、arity mismatch、idempotent、SDK header 路径/注释/重载歧义/缺 header、`(T*)arr[i]` 接受与 `(T*)arr[i]+off`/`(T*)arr[i]->x` 拒绝）。
- **隔离 loop2**（`pipeline/_logs/531hard_loop2.log`）：apply 66.1s · export 304.6s · codegen 638.0s rc0 · probe 479.6s · match 109.7s；**S2 249/249 · errors 0 · L1 646 · matched 3693/4182 · link buckets 0**，EXIT=0。生成源与改前快照 `/tmp/pal3_wt_531hard_src_before` 逐文件比较：**0 个 .cpp 行变化**（仅 `_manifest.json` 时间戳/根路径），即接受行相对改前 **0 行变化**；4 处首轮被拒站点均恢复为安全 thiscall 调用形，无新增 raw NOSIG 调用；严格规则本身对无 sig/非 thiscall/越界首参保持 fail-closed。证据台账 ev_0492（B/resolved）。


## 33. 主库合并 #531 fail-closed 收紧后的权威 loop（2026-12-22；ev_0492）

- 主库 cherry-pick `f21acd704` → `0a97e3ea9`（CHANGE_LOG/audit 冲突保留 §30 PMF 与 §32 531 两段；531 章节重编号为 §32）。主库权威 loop `/home/peng/workspace/main_loop_after_531hard.log`：apply 65.9s / export 299.3s / codegen 634.1s rc0 / probe 480.9s / match 111.3s；**S2 249/249 · errors 0 · L1 646（matched 3693/4182）· link buckets 0**，基线断言 EXIT=0。
- 生成源与 531 改前快照逐文件 0 个 `.cpp` 行变化（仅 manifest 时间戳/根路径）；4 处首轮严格 loop 暴露站点（PathObj.cpp:133、RoleSystem.cpp:1982、UIScene.cpp:150、free_functions.cpp:9293）在 SDK header fallback 与纯下标 cast 窄补后恢复安全 thiscall 调用形；无新增 NOSIG 改写。
- 定向测试 `tests/test_531_explicit_this_calls.py tests/test_c2440_batch531.py` 31 passed。证据台账 ev_0492（B/resolved）沿用 worktree 记录，已校对章节引用为 §32。
- 质量基线刷新（advisory，权威 loop 后）：readability 当前 8928/8068/114742/34/1/63819/34930/292/4999/0（placeholder_fields/auto_parameters/auto_locals/placeholder_functions/hex_additions/pointer_casts/scalar_casts/qmemcpy_calls/ida_auto_globals/cpp_casts）。相对上次基线 auto_parameters +1、auto_locals +9、pointer_casts +8、scalar_casts +1；逐文件归因：`Misc/UIBigMap.cpp` +1 param/+1 pointer、`Combat/CCBStage.cpp` −1 local（PMF 两处还原）；`Effect/CEffMgr.cpp` +10 locals/+7 pointer/+1 scalar（ev_0490 ReleaseAllEffects 注解后生成的函数体）。其余指标 flat。已显式 `--accept-regression` 写 `data/status/readability_baseline.json`；completeness 仅 `files_digest` 刷新（RoleSystem pTargetPos float 等），结构/语义计数不变（889/882/114539B/837/59520B/101/49/17/919151B/7；9453/9344/8498/845/82/266/1/109）。两项 `--check` PASS。


## 34. PMF/531 之后严格链接与 exe smoke（2026-12-22；ev_0493）

- 主库 HEAD `9e12a3c06`（PMF `d8ea15edc` + 531 `0a97e3ea9` + 基线刷新）；`pipeline/link_probe.py --census data/status/probe_census.json --keep-objs`（job `bash-329266e5135a4b33`）rc0：249 objs、linker errors `{}`、unresolved 0、duplicates 0、import-lib overrides 0（仍为2条既有 LNK4049 warnings）。
- 严格 exe `/tmp/pal3_probe_6f8c1077/link/pal3_link_probe.exe` 复制 `/home/peng/workspace/pal3_exe_smoke/pal3_after_pmf531.exe`（2,273,280B）；Xvfb :100 + wine smoke 截图 `startup_after_pmf531.png`（7600B，sha256 `0d3b8b0e830f7e00966ca637265bd114bd998cdf44a1ea94e22cdc2f0c97e2f3`）显示与原版相同的 Disc4 对话框；日志 `startup_after_pmf531.log` 仅 X connection killed（无崩溃）。
- 25 项 readability/completeness tests passed（pyenv 3.10.14）。

## 35. G2a fnptr-member value semantics fix（2026-12-22；ev_0495）

- Audit finding: `_fix_c2440_fnptr_member` rewrote `(fnptr)this->member` to `(unsigned long)&(this->member)` (address), while the original binary/decomp loads the member value: `CCBRoleState::LayoutSlotPanelA` 0x46d778 `mov edx,[esi+0x4a70]; call [edx]` (UIWnd first dword), `GRPinput::ProcessButtonHold` 0x46af89 `mov edx,[esi]; call [edx+0x18]` (`m_lpDI` byte offset 24 in IDA), `CCBStage::FindFreeSlot` 0x50b4a5 `mov eax,[ecx]` (`nEffLinker` value). `_fix_641_cleanup` also used `(void *)&(member)` for PMF locals.
- Fix: G2a now reads first dword by value (`*(unsigned long *)&(member)`) for scalar/struct members, and uses explicit byte offset for `this->m_lpDI[N]` (`*(unsigned long *)((char *)(this->m_lpDI) + N)`), preserving the original byte offset (IDA incomplete-type indexing was 1-byte step). 641 PMF-local rewrite preserves the value, not the address.
- Verification: unit tests 28 passed (`tests/test_c2440_bitcast.py` 9 incl. PMF value case, `tests/test_641_cleanup.py`, `pipeline/gen/test_pmf_cast.py`); isolated full loop `pipeline/_logs/fnptrmember_loop2.log` EXIT0: apply 66.7s / export 300.5s / codegen 638.7s / probe 481.9s / match 112.1s; S2 249/249 · errors 0 · L1 646 · link buckets 0. Generated source has zero `(unsigned long)&(`; checked sites at `pal3/src/Combat/CCBRoleState.cpp:416`, `pal3/src/Combat/CCBStage.cpp:8207`, `pal3/src/GameBase/GRPinput.cpp:1788/1803/1838/1853`. Evidence **ev_0495 (A/resolved)**.

## 36. 主库 G2a 取成员值修复与 UIBigMap nVal 类型修正后的权威 loop（2026-12-22；ev_0494/ev_0495）

- 主库合入 `89699d6c0`（UIBigMap::UpdateTransform nVal `__int64`→`gbVec3D`，ev_0494）与 `2779015cd`（G2a 取成员值/641 PMF 值语义，ev_0495）；权威 loop `/home/peng/workspace/main_loop_after_g2a.log` EXIT0：apply 65.7s / export 305.3s / codegen 636.5s / probe 477.6s / match 107.2s；S2 249/249 · errors 0 · L1 646 · matched 3693/4182 · link buckets 0。
- 生成源验证：`CCBRoleState.cpp:416`、`CCBStage.cpp:8207`、`GRPinput.cpp:1788/1803/1838/1853` 均为成员值读取（后者显式字节偏移+24）；`UIBigMap.cpp:209` 为 `gbVec3D nVal;`；全库 `(unsigned long)&(` 0 处。
- readability advisory 复测：pointer_casts 63819→64201（+382，其中 378 为 G2a 新增 `(unsigned long)(*(unsigned long *)&(member))` 值读取，4 为 GRPinput 显式字节偏移）、scalar_casts +1；其余指标 flat。此项为语义正确性所需的显式位型读取，非工具误计/格式噪声；按工具契约显式 `--update-baseline --accept-regression` 记录，completeness 仅刷新 source digest。两项 check PASS；`readability --check` 无回归。
- 单元测试：`tests/test_c2440_bitcast.py` 9、`tests/test_641_cleanup.py`、`pipeline/gen/test_pmf_cast.py` 合计 28 passed；`tests/test_uibigmap_nval` 无独立单测（annotation lvars + loop 生成源验证）。证据台账 ev_0494/ev_0495 已 resolved。

## 37. static cdecl helper calling convention fix（2026-12-22；ev_0496）

- `InputSystem::ProcessFrame` 0x00410360 and `ScreenEffectMgr::GetInstance` 0x004be590 were annotated thiscall despite never reading entry ECX. `0x410360` SEH prologue only saves/restores ECX and ends with `ret`; callers at `0x40fcf4` / `0x421edf` push one stack arg and clean 4 bytes. `0x4be590` reads no ECX and returns global `0xde7df8`; `ret`.
- Annotations now `cc:"cdecl"` + `flags:["static"]`, with name_note ev_0496 evidence. `tests/test_static_cdecl_helpers.py` 2 passed. Isolated loop `pipeline/_logs/static_helpers_loop1.log` EXIT0: apply 64.4 / export 301.8 / codegen 628.6 (known tolerated rc1) / probe 483.7 / match 110.2s; S2 249/249, errors 0, L1 646, link buckets 0.
- Generated code: `free_functions.cpp:9391 UpdateSceneEffectInput` has no uninitialized `InputSystem *v3` and calls `InputSystem::ProcessFrame((char *)a1 + 3085)`; `InputSystem.h:11 static void ProcessFrame(char*)`; `ScreenEffectMgr.h:46 static ScreenEffect * GetInstance()`. Evidence **ev_0496 A/resolved**.

## 38. 主库 static cdecl 修复后的权威 loop 与质量基线（2026-12-22；ev_0496）

- 主库 cherry-pick `85fe6a9a2` → `d747d561f`；权威 loop `/home/peng/workspace/main_loop_after_static_helpers.log` EXIT0：apply 65.5 / export 296.7 / codegen 624.9 / probe 477.6 / match 108.0s；S2 249/249、errors 0、L1 646、link buckets 0。
- 严格链接无 /FORCE：`pipeline/link_probe.py --census data/status/probe_census.json --keep-objs` rc0，249/249 objs，linker errors `{}`、unresolved 0、duplicates 0、import-lib overrides 0。
- 生成源 `UpdateSceneEffectInput` 未初始化 `InputSystem *v3` 消失，`InputSystem::ProcessFrame((char*)a1+3085)` 为 static 调用；`InputSystem::ProcessFrame` 定义/声明与 `ScreenEffectMgr::GetInstance` 均为 static cdecl。
- readability 复测：pointer_casts 64201→64172（−29）、scalar_casts 34931→34928（−3），四指标 improved，其余 flat；按契约 `readability --update-baseline` 记录当前基线并 PASS。completeness 仅 source digest 刷新（结构/语义计数不变），PASS。

## 39. stage5 `_fix_561_buckets` LOBYTE/LOWORD(this) 伪赋值语义修复（2026-12-22；ev_0498）

- **病灶层**：`pipeline/gen/stages/stage5_fixup.py::_fix_561_buckets`（约 :6669）把 Hex-Rays 的 `LOBYTE(this)=`/`LOWORD(this)=` 伪赋值改写成 `LOBYTE(*this)=`/`LOWORD(*this)=`；`include/pal3/ida_defs.h:51-54` 的 `LOBYTE`/`LOWORD` 是左值宏，展开后成为对 `*this` 首字节/首字的真实store，但二进制四处站点只有读取：`0x4059ee PAL3::Update` `mov cl,[0xbfda90]; test; je`（无 this store）、`0x406980 PAL3::GetCommandLineParam` `mov cl,[0xc05f58]`（仅读全局）、`0x437903 PalScript::Op_HaveItem` `mov eax,[esp+0x14]; mov cx,[eax+4]; push ecx`（无 this store）、`0x4321a0 PalScriptMgr::Destroy` `mov cl,[esp+0x1c]`（仅读栈）。旧规则另有一支 `LOBYTE(this);` → `LOBYTE(*this) =`，命中即产生悬空等号语法。
- **修复**：赋值匹配改为 `^(\s*)(LOBYTE|LOWORD|HIBYTE|HIWORD)\(this\)\s*=\s*(.*?);\s*(?://.*)?$`，仅保留 RHS 表达式（`rhs;`；RHS 为空则空白行），副作用不丢、纯读取由编译器消除；删除 standalone 分支（`LOBYTE(this);` 原样保留但不产生悬空 `=`）；非 `this` 宏及该函数其余规则（R1/复合赋值/枚举自增等）不变。decomp 当前四个站点全部为 LOBYTE/LOWORD 赋值，生成源无其它 `(LOBYTE|LOWORD|HIBYTE|HIWORD)(*this)`。
- **测试**：`tests/test_fail_own_buckets_561.py` 新增四项：四宏伪赋值只留 RHS、LOWORD 表达式形、standalone 无悬空赋值、非 this 原样；**10 passed**。既有 `tests/test_annotation_read_guard.py::test_stage5_path_helper_calls_quota` 在基线 `c12a11edd` 已为 2 vs 1 的坏配额，与本次改动无关，未改该共享期望。
- **隔离 loop**（`pipeline/_logs/loss_561_loop1.log`，`PROBE_WORKERS=1 PROBE_TIMEOUT=180`，共享台账）：apply 67.4s · export 313.1s · codegen 700.3s rc1（既有恒红，loop 显式 TOLERATED）· probe 501.5s · match 116.7s；**S2 249/249 · errors 0 · L1 646 · matched 3693/4182 · link buckets 0**，EXIT=0。生成源验证：全库 `grep -rE '\b(LOBYTE|LOWORD|HIBYTE|HIWORD)\(\*this\)' pal3/src` **0 命中**，无 `LOBYTE(*this) =` 悬空行；四站点现为 `pal3/src/GameBase/PAL3.cpp:643` `g_bTestCombat;`、`:1367` `g_RoleSlotBuf.m_unk_0x196c.raw[588];`、`pal3/src/Script/PalScript.cpp:4518` `*(_WORD *)(v21[0] + 4);`、`pal3/src/Script/PalScriptMgr.cpp:3137` `v6;`。证据台账 **ev_0498（A/resolved）**。

## 40. stage5 #637 inline-asm IDA stack symbol arg_C 修复（2026-12-22；ev_0497）

- **病灶层**：`pipeline/gen/stages/stage5_fixup.py::_fix_637_asm_operand_decls` 把 `__asm` 块里未声明的 `arg_C` 当作全局符号，生成 `static int arg_C;`；MSVC inline asm 将 `[esp+0x104+arg_C]` 解析为全局地址偏移，而原版 `ScriptVM::ExecuteBlock` 0x424c20（序言 `sub esp,0xf4` + 4 pushes）在 0x42673d 是 `fld DWORD PTR [esp+0x114]`。
- **修复**：新增 `_fix_637_asm_stack_symbols` 仅对 `__asm` 块内 `[esp+<disp>+arg_<hex>]` 做折叠（IDA `arg_N` 的 entry-esp 偏移 = 4+N；此处 0x104+0x10=0x114）；`_fix_637_asm_operand_decls` 不再为 `arg_*` 发 `static int`（剩余 arg_* fail-closed），保留 `dword_*` 的 globals.json extern 路径。
- **验证**：`tests/test_637_fail_units.py` + `pipeline/gen/tests/test_637_asm_global_fallback.py` 8 passed；隔离 full loop `pipeline/_logs/loss_637arg_loop1.log` EXIT0：apply 77.1 / export 335.2 / codegen 659.4 (known red) / probe 505.8 / match 114.9s；S2 249/249、errors 0、L1 646、link buckets 0；生成 `pal3/src/Misc/ScriptVM.cpp:1773` 为 `fld [esp+0x114]`，无 `static int arg_C`。主库 cherry-pick `c858a30a5`；权威 loop `/home/peng/workspace/main_loop_after_637arg.log` 通过（S2 249/249 errors0 L1 646），随后并入 561。证据 **ev_0497 A/resolved**。

## 41. free-helper `__thiscall` guarded `__fastcall` carrier（2026-12-22；ev_0499）

- 病灶：MSVC6 SP0 拒绝自由函数 `__thiscall`（C4234，pragma 抑制后静默改为 cdecl，ev_0485）。对 this 后无栈参数或仅 float/double、无 varargs/prototype 的 thiscall 子集，`__fastcall` 是 ABI 等价载体（ECX=this，浮点仍栈）；其余仍 cdecl。
- 实现：`pipeline/gen/data.py::free_thiscall_fastcall_compatible/free_sig_decl`；`stage1_structural.py` 首行/AST/`_regex_fallback` 保留 fastcall；`stage3_cleanup.py` 定义同步。3 个 thunk/fallback 站点（`InitUIListBox`、`j_Method_4D70B0`、`j_UIQuadManager_Destroy`）曾因属性注释使首行转换未生效，已改为保留/写入 `__fastcall`。
- 验证：`tests/test_free_func_sig_decl.py` 9 passed；隔离 `free_fastcall_loop4.log`：apply 69.2 / export 323.8 / codegen 716.0 / probe 532.8 / match 122.7s；S2 249/249 · errors 0 · L1 646 · link buckets 0；生成头/定义均为 `__fastcall`，无 C2373。

## 42. stage5 #617 COM 值局部字节指针算术（2026-12-22；ev_0500）

- 病灶：`_fix_617_com_value_locals` 只改值局部与单点 deref，仍把 `IDirectInputDevice8*` 做 `±1`/`[2]` 指针算术（按4B）并生成 `((int*)v2)[v11]=0` 4B 写；二进制 `GRPinput::PollInputState` 0x403000 全是字节运算：0x40303b `lea eax,[esi+2]`、0x4030b3 `lea ecx,[eax-1]`、0x4030b6 `mov al,[eax-1]`、0x4030da `inc eax`、0x4030f2 `mov byte ptr [ecx+esi],0`。
- 修复：规则在命中 COM 值局部时追加定点转换：`(size_t/int)&v2[2]`→`(char*)v2+2`、`m_lpDIDKeyboard - 1`→`(char*)m_lpDIDKeyboard - 1`、`[-1]` 读取→`*((unsigned char*)m_lpDIDKeyboard - 1)`、`keya + 1`→`(char*)keya + 1`、`((int*)v2)[v11]=0`→`*((unsigned char*)v2 + (unsigned int)v11)=0`。
- 验证：`tests/test_617_com_value.py` 3 passed；隔离 `loss_617_loop1.log`：apply 68.7 / export 326.2 / codegen 709.2 / probe 532.7 / match 120.8s；S2 249/249 · errors 0 · L1 646 · link buckets 0；生成源 `GRPinput.cpp:790+` 为字节算术/字节写。

## 43. 主库 fastcall/617 合并后的权威 loop 与质量基线（2026-12-22；ev_0499/ev_0500）

- 主库 cherry-pick `0dab9aae1`→`249fcdeab`（fastcall）与 `1b767c690`→`c06218502`（617），仅 CHANGE_LOG 合并冲突保留双条目；主库权威 loop `/home/peng/workspace/main_loop_after_fastcall_617.log` EXIT0：apply 71.9 / export 319.9 / codegen 658.8 / probe 525.0 / match 118.8s；S2 249/249 · errors 0 · L1 646 · link buckets 0。
- 定向 tests 26 passed；readability `--check` 显示 pointer_casts 64172→64174 (+2)、scalar_casts 34928→34921 (-7)，其余 flat，按显式归因 `--accept-regression` 更新基线；completeness PASS，结构/语义计数不变（仅 digest 刷新）。

## 44. #568 enum increment expression safety / latent ptr-store repair（2026-12-22；ev_0501）

- `_fix_568_enum_incr` 输出补外层括号（`(i = (ECPKMode)(i + 1))`），避免作为表达式实参时优先级错误；实际生成 `pal3/src/Misc/gbBinkVideo.cpp:1639/1649` 改变。
- `_fix_568_ptr_store_to_char`（仍由 `PAL3_ENABLE_568_PTRSTORE` 门控默认关闭）修正替换串为 `*((char **)(var - N)) = rhs;`（原缺左括号/错位）。
- 验证：`tests/test_568_rules.py` 6 passed；分支 `b2a4ac02a` → 主库 cherry-pick `2f11e84c1`；主库权威 loop `/home/peng/workspace/main_loop_after_fix568.log` EXIT0：apply 70.8 / export 324.6 / codegen 701.6 / probe 508.7 / match 116.0s；S2 249/249 · errors 0 · L1 646 · link buckets 0；readability 计数不变 PASS，completeness PASS。证据 ev_0501（B/resolved）。
## 45. 0x535930 LoadOverlayTexture parameter repair（2026-12-22；ev_0502）
- 病灶：`UISceneFrm::LoadOverlayTexture` sig_model 为 `void()`，但原版 0x535930 `ret 4`、读 `[esp+0xc]`；0x5351a3 把全局 0x5a3748（`g_nMiniGameParam`）压栈后以对象为 ECX 调 0x535930；0x535939 按 `index*0x200+this` 访问 +0xc/+0x10c 调 0x535710，并写 this+8。旧签名使生成调用无实参。
- 修复：`data/annotations/structs/UISceneFrm.json` 0x00535930 sig_model 增 `int nMiniGameParam` + A 级 sig_note；不改函数名/归属（类归属待留证）。
- 验证：隔离 loop `/home/peng/workspace/pal3_wt_uiscene/pipeline/_logs/uiscene_sig_loop1.log` EXIT0（S2 249/249·errors0·L1 646·link0）；主库 cherry-pick `7beea45e0`；权威 loop `/home/peng/workspace/main_loop_after_uiscene_sig.log` EXIT0（apply76.0/export332.4/codegen656.4/probe449.2/match100.4s；S2 249/249·errors0·L1 646·link0）；生成 `UICursor.cpp:57` 调用带 `g_nMiniGameParam`。readability PASS（1 improved，net flagged -4），completeness 仅 source digest 更新。
- 严格链接复核：`pipeline/link_probe.py --census data/status/probe_census.json --keep-objs` 249/249 objs 编译，无 /FORCE 链接 EXIT0，errors{}、unresolved0、duplicates0、lib_overrides0（日志 `/home/peng/workspace/strict_link_after_uiscene.log`）。
## 46. UICursor::Update 的 0xC94 对象与旧 UISceneFrm 归属审计（2026-12-22；ev_0502 后续）
- `UICursor::Update` 0x00535120 中 `new(0xC94)` 返回对象（`m_dwID[1]`）被旧注解当作 `PalScriptIdleObj`/`UISceneFrm`/`UISceneMap` 混用；`0x535600`（旧 `PalScriptIdleObj::ResetTimers`）清 `this+0xc` 起 6×0x200 并调 `0x535650`（写 `this+0/4/8`、`this+0x20c..0xb0c` 字符串）；`0x535930`（`LoadOverlayTexture`，ev_0502 已改有 `int` 参数）读 `[esp+0xc]`、按 `index*0x200+this` 调 `0x535710` 并写 `this+8`；`0x5359b0`（free helper `UpdateSceneEffectInput`）以 `[this]` 为 `Scene*` 调 `0x420150`、读 `this+0xC0C/0xC0D`。
- 与 UISceneFrm 矛盾：PDB/注解 `UISceneFrm` size3124（0xC34）/注解0xCD8、基类 UIFrameWnd/vptr@0；`new(0xC94)` 对象无 vptr，`0x535650` 把 offset0/4/8 当数据（若为 UISceneFrm 会清 vptr）；候选 DealUI(3224) 也有 vptr@0，排除。0xC94 对象真实 C++ 类名在 PDB 1251 类、RTTI、字符串中均未见（推测为文件内未命名结构体/局部结构）。
- `0x535960`（`UISceneMap::SetColorIfValid`）签名 `int(int)`/`thiscall` 与二进制 `ret4`、`mov eax,[esp+4]; test; mov [ecx+4],eax` 一致（返回 EAX=参数），但归属 UISceneMap 仍待证；`0x5359b0` ABI 现为 fastcall 载体（free helper，ev_0483/0478 系），调用点 0x53556b `ecx=[esi+4]` 与 ECX=this 一致。
- 结论：不凭旧名恢复 UISceneFrm/PalScriptIdleObj 归属；0xC94 对象暂按 free helper/现存注解保留，后续如要继续需以布局（`this+0xc` 6×0x200 entries、`+0x20c` 10×0x100 string、`+0xC90`、`+0xC0C/0x10D`、`+0xC94` size）定义匿名结构类型或继续查 PDB/未命名类证据；本次未改归属。
## 47. 2026-12-22 ShowAndRelease 返回类型收口（ev_0501）
- 0x00535630 空路径 `0x53563b je 0x53564d` 直接 plain ret、不设 EAX；非空路径 `0x535641 call [eax]` 后仅清 `[esi+0xc90]`；唯一调用 0x535053 忽略 EAX 后释放对象；原 `int` 返回生成 `result` 未初始化。
- 改 `UISceneFrm.json` 0x00535630 `sig_model.return` int→void（归属 UISceneFrm 仍未验证，§46 0xC94 cluster；不改归属/名/参数）。
- 隔离 worktree loop `showrelease_loop2.log` EXIT0：apply63.8/export308.2/codegen552.7/probe191.8/match110.4s；S2 249/249·errors0·L1 646·link0；生成 `pal3/src/Misc/UISceneFrm.cpp:1140` 为 `void` 且无 `result`。独立复核（subagent review-showrelease）PASS。主库 loop `main_loop_showrelease.log` EXIT0：apply68.5/export307.2/codegen563.1/probe189.6/match119.6s；同基线全绿。证据 ev_0501（A/resolved）。
## 48. 2026-12-22 RoleAtt::Destroy 返回类型收口（ev_0503）
- 0x00451320 体末 `0x45134c call 0x445c10`（UIWnd::HideAll）后 `0x451351 pop esi` / `0x451352 ret`，最后调用后无返回值 EAX 写入；唯一直接调用点 `0x450ee5`（RoleAtt::~RoleAtt 内）随后覆盖 ECX 继续析构、不读取返回值；虚表 slot6 仍指 0x451320，原 `int` 返回生成未初始化 `result`。
- 改 `RoleAtt.json` 0x00451320 `sig_model.return` int→void + sig_note；不改归属/名/参数/ordinal/cc；仅语义 diff（格式噪声已剔除）。
- 隔离 worktree loop `/home/peng/workspace/destroy_loop.log` EXIT0：apply72.6/export332.5/codegen586.3/probe173.4/match104.8s；S2 249/249·errors0·L1 646·link0；生成 `pal3/src/Misc/RoleAtt.cpp:59 void RoleAtt::Destroy()` 无 `result`。独立复核 PASS（含 amend 后重核）。主库 cherry-pick `72ee2c8da`→`07ca5e31e`；权威 loop `/home/peng/workspace/main_loop_roledestroy.log` EXIT0：apply70.1/export320.5/codegen579.5/probe174.3/match105.6s；同基线全绿。证据 ev_0503（A/resolved）。
## 49. 2026-12-22 PalScriptFadeOutTimer::UpdateFadeOut 返回类型收口（ev_0504）
- 0x00438540 体末 `0x43858c call 0x41aea0`（RoleSystem::SetBlendMode）后 `0x438591 ret 4`，无返回值 EAX 写入；原 BOOL 返回生成未初始化 `result`；vtable slot2 保持 0x00438540，源码无直接调用者。
- 改 `PalScriptFadeOutTimer.json` 0x00438540 `sig_model.return` BOOL→void + sig_note；不改参数(float)/名/归属/vtable。
- 隔离 loop `/home/peng/workspace/fadeout_loop.log` EXIT0：apply68.4/export334.4/codegen603.4/probe188.8/match108.8s；S2 249/249·errors0·L1 646·link0；生成 `pal3/src/Misc/PalScriptFadeOutTimer.cpp:8 void PalScriptFadeOutTimer::UpdateFadeOut(float)` 无 result，头 `:16 virtual void ...`；独立复核 PASS（含补登 ev_0504/CHANGE_LOG 后重核）。主库 `028b6d61b` 权威 loop `/home/peng/workspace/main_loop_fadeout.log` EXIT0：apply71.1/export321.9/codegen575.4/probe175.3/match103.8s；同基线全绿。证据 ev_0504（A/resolved）。
## 50. 2026-12-22 PalScriptFadeInTimer::UpdateFadeIn 返回类型收口（ev_0505）
- 0x00438640 两个返回路径 `0x43866c call 0x41aea0`（RoleSystem::SetBlendMode）→ `0x438671 ret 4`，及 `0x438695 call 0x41aea0` → `0x43869a ret 4`；最后调用后均无返回值 EAX 写入（`fnstsw ax` 早于调用，为 scratch）。无直接 C++ 调用者，仅 vtable 0x56abf8 slot2 挂 0x438640。
- 改 `PalScriptFadeInTimer.json` 0x00438640 `sig_model.return` BOOL→void + sig_note；保留 float 参数/名/归属/vtable。
- 隔离 loop `/home/peng/workspace/fadein_loop.log` EXIT0：apply76.5/export328.0/codegen591.0/probe183.5/match105.5s；S2 249/249·errors0·L1 646·link0；生成 `pal3/src/Misc/PalScriptFadeInTimer.cpp:14 void PalScriptFadeInTimer::UpdateFadeIn(float)` 无 result，头 `:17 virtual void UpdateFadeIn(float);`；独立复核 PASS（PASS commit 2c008149f 父 b7fc7965f）。主库 `ec1cd2bf7` 权威 loop `/home/peng/workspace/main_loop_fadein.log` EXIT0：apply70.7/export339.1/codegen605.7/probe187.2/match116.8s；同基线全绿。证据 ev_0505（A/resolved）。

## 51. 0x5359B0 / 0xC94 对象归属调查报告（2026-12-22；ev_0507）
- 只读调查（未改注释/IDB/文件）：0xC94（3220B）对象仅在 `0x535120` `push 0C94h; operator new; call 0x535600` 分配一次；`0x535650` 写 `[this]=0,[this+4]=0,[this+8]=1`，无 vptr 写入 ⇒ 非多态辅助对象，非 `UISceneFrm`（PDB 3124B/UIFrameWnd vptr）、非 DealUI(3224B/vptr)、非 UISceneMap(1208B)/PalScriptIdleObj(16B)。
- 布局（A 级）：+0x0 `Scene*`（0x535710 `0x422950 LoadScene`→`0x4226f0`）；+0x4 0xE4 ArcSceneObject*（`0x535960` 写入，0x535120 传 `[MiniGame3+0]`）；+0x8 int 槽位索引（默认1，0x535930 写入）；+0xc..0xc0c 6×0x200（场景名/编号串，0x535600 清零）；+0xc0c flag；+0xc0d char[0x80]（SceneName.txt/default）；+0xc90 `gbVisNode*`（0x535710 调 `??0gbVisNode`/`gbLoadLightFile` 后回填，分配0x58=PDB88）；总大小0xC94 闭合。`0x5359B0` 为 thiscall ecx=0xC94obj、栈上一个 double、ret 8，调 Scene::UIUpdate(0x420150)/EffectUpdate(0x422E40)/有 flag 时 InputSystem::ProcessFrame(0x410360)。
- MiniGame3 链：0x535120 new 0xE4+0x535a70 → new 0xC94+0x535600 → 0x535930(index=全局 0x5a3748=1) → 0x535960([MiniGame3+0]) → new 0x90+0x532a40，后续被 0x5353A0 更新（0x53556b ecx=[esi+4]）及 0x535320 渲染（`[edx+0xc90]` gbVisNode vtable +0x10）。PDB 两份来源均为 original/PAL3A.pdb（地址不对应）且无 MiniGame3/3220B 类，RTTI 只有6个CRT项，无法给出可证实类名。
- 结论：暂保持现有 free helper/归属（旧 `UISceneFrm` 归属未证实，不应猜新类名）；后续如需类型化，需证据卷宗或 IDB 查 UDT/未命名结构。遗留：0x422950 LoadScene 注解3参与调用点4参不符待核；0x535970 this 未用；0x533250 属0x90对象的精确关系待IDB。

## 52. stage5 降级/语义改写只读审计（2026-12-22；ev_0508）
- 当前生成树已无 `(...)` varargs 函数指针调用；`0x5359B0`/`0x541490` 为具名函数；`_fix_618_free_artifacts` 通用 varargs 合成已在 stage5_fixup.py:3523-3527 退役；`_fix_531_explicit_this_calls` 签名缺失/非 thiscall/arity 不符均 fail-closed，但首实参只做语法匹配不查声明类型（当前 7 个站点类型均正确）；AST 显式 this 规则（ast_transform.py:1886-1903）覆盖约13301行，风险更大，本轮不动。
- 仍在的 fail-open 规则：`_fix_zero_param_calls`（stage5_fixup.py:511/:537，按系统头零参名把 `Name(args);` 改为 `Name();`，不查游戏同名/副作用）；`emit_cpp._is_noarg_stub`/`strip_noarg_stub_this_args`（emit_cpp.py:302-328，未注解 compiler_init_/todo_ 名合成 void(void) 并剥首实参）；`_strip_nullsub_calls`（emit_cpp.py:68-132，按名字剥成员 nullsub）；`nullsub_` 残留声明仍变参（emit_cpp.py:576-577，链接期 fail-closed）。当前生成树无 nullsub 调用点，4 个 compiler_init 调用都有显式注解。
- 测试缺口：`tests/test_explicit_this_call.py:30` 导入已删除 `_fix_explicit_this_calls`（pytest 收集失败）；`tests/test_crt_sub_unskip.py:38-49` 过时（skip_functions.json 已不存在）；缺 zero-param 同名/副作用负形、noarg stub 直接单测和生成树旧 varargs 形态扫描门禁。建议仅在隔离 worktree 逐条收紧并验证，不批量改。

## 53. 2026-12-22 UICaption::Destroy 返回类型收口（ev_0509）
- 0x0043AB00 二进制 `push esi; mov esi,ecx; lea ecx,[esi+0x74]; call 0x445f20; mov ecx,esi; call 0x445c10; pop esi; ret`；末次调用 0x445c10（UIWnd::HideAll，void）后无 EAX 写、普通 ret、thiscall/无参；唯一直接调用 0x43a83b（0x43a810 析构体内）后 0x43a840 不读 EAX；vtable slot3 0x56ac7c/0x56ac9c/0x56b024 均指向 0x43ab00，基类 UIWnd slot3=0x445c10 HideAll(void)。
- 改 `UICaption.json` 0x0043ab00 `sig_model.return` int→void + sig_note；不改名/归属/参数/vtable。隔离 loop `pipeline/_logs/caption_loop.log`：apply71.1/export325.6/codegen676.8/probe492.8/match116.3s；S2 249/249·errors0·L1 647·link0；loop EXIT=1 仅因 expect-l1 646 vs 647（+1 改善）。生成 `pal3/src/Misc/UICaption.cpp:100 void UICaption::Destroy()`，头 `:22 virtual void Destroy(); // 0x0043ab00`。独立复核 `review-caption-void` PASS；修正 ev_0506 冲突为 ev_0509（CHANGE_LOG/提交信息），rebase 到 `b346cc7dd` 解决 CHANGE_LOG 冲突。主库 cherry-pick `a70fc9fbe`，证据提交 `01d17a9ed`。

## 54. 2026-12-22 CEffectSystem::nullsub 返回类型收口（ev_0510）
- 0x004C5E70 仅 3 字节 `c2 08 00`（`ret 8`），无 EAX 写；无直接调用者；vtable 0x56f824 与 0x56f844 的 slot4 均挂 0x004C5E70。原 int 返回生成未初始化 `result`。
- 改 `CEffectSystem.json` 0x004c5e70 `sig_model.return` int→void + sig_note；保留 int,int 参数/名/归属/vtable。旧 sig_note 的「mangle 硬真值 int(int,int,int)」是 apply 按旧 sig_model 回写生成（raw IDB 无原始修饰名），并非独立证据；已改为说明该循环证据被 ret 8 推翻，并补两张 vtable。隔离 loop `/home/peng/workspace/nullsub_loop.log`：apply76.4/export340.4/codegen726.7/probe494.3/match107.8s；S2 249/249·errors0·L1 647·link0；EXIT=1 仅因 expect-l1 646 vs 647。生成 `pal3/src/Effect/CEffectSystem.cpp:342 void CEffectSystem::nullsub(int a2,int a3)`，头 `:41 virtual void nullsub(int,int)`。独立复核 `review-nullsub-void` PASS；主库 cherry-pick `fe1de1ffc`，证据提交 `9754fa176`。

## 55. 2026-12-22 主库权威 loop：SetTexture + UICaption + nullsub 合并后
- 主库 `9754fa176` + 文档基线更新后运行 `PYENV_VERSION=3.10.14 PROBE_WORKERS=1 PROBE_TIMEOUT=180 python3 pipeline/cli.py loop --expect-s2 249/249 --expect-errors 0 --expect-l1 648`，日志 `/home/peng/workspace/main_loop_after_caption_nullsub.log` EXIT0：apply72.9/export348.1/codegen692.2/probe564.9/match111.3s；S2 249/249·errors0·L1 648·link0（matched 3693/4182）。

## 56. 2026-12-22 gbCamera/gbOBBox 成员级 GBAPI 消除 LNK4049（ev_0511）
- 根因：`include/gbengine/gbCamera.h:90` `class GBAPI gbCamera` 与 `include/gbengine/gbengine_types.h:222` `struct GBAPI gbOBBox` 把本地实现的 `gbCamera::RenderPost`（`pal3/src/Misc/gbCamera.cpp:7`）和 `gbOBBox::GetBBox`（`pal3/src/Misc/gbOBBox.cpp:9`）也标成 dllimport，链接产生 2 条 LNK4049。
- 修复：去掉类级 GBAPI，按 `include/gbengine_api.h` 导入清单给 gbCamera 42 个、gbOBBox 9 个成员逐个加 GBAPI；本地 RenderPost/GetBBox 保持普通声明。与 gbVec3D/gbColorQuad 的 F70 成员级先例一致。
- 独立复核 `review-lnk4049-gbapi` PASS：逐成员多重集合与 API 清单一致、无遗漏/多标；对象级确认 `__imp_?RenderPost`/`__imp_?GetBBox` 0 处，本地定义解析，其余 37 处导入成员仍走 IAT。
- 隔离 loop `/home/peng/workspace/lnk4049_loop.log` EXIT0（apply69.0/export318.1/codegen701.2/probe482.2/match116.9s）：S2 249/249·errors0·L1 647·link0；严格链接 249/249 objs rc0，LNK4049 0，unresolved 0，duplicates 0。主库 cherry-pick `9433b96b1`，权威 loop `/home/peng/workspace/main_loop_after_lnk4049.log` EXIT0（apply70.3/export322.5/codegen640.5/probe441.2/match100.8s）：S2 249/249·errors0·L1 648·link0；主库严格链接 `/home/peng/workspace/strict_link_main_after_lnk4049.log` 249/249 objs rc0，LNK4049 0，unresolved 0，duplicates 0。证据 ev_0511（A/resolved）。

## 57. 2026-12-22 退役 stage5 `_fix_zero_param_calls`（ev_0512）
- 审计根据 §52：`_fix_zero_param_calls` 按 MSVC6 头零参声明把 `name(<junk args>);` 无条件改为 `name();`，不查同名游戏函数/成员、不查实参副作用；644 个零参名与 20 个游戏方法名重叠（Clear/Close/Create/Destroy/Free/Init 等）。
- 当前生成树扫描命中 **0**（主库与 round8-zero-param 工作树各 1011 个源文件）；退役为 no-op（保留函数名供调用点，删除 `_zero_param_names`），3 个旧测试合并为 `test_zero_param_rule_retired`。残留输入改为编译期 C2660 显式失败，fail-closed。
- 隔离 loop `/home/peng/workspace/zero_param_loop.log` EXIT0：apply66.7/export298.3/codegen620.5/probe438.0/match102.6s；S2 249/249·errors0·L1 648·link0；生成 C++ 与主库逐字节一致（仅 `_manifest.json` 差异）。独立复核 `review-zero-param-retire` PASS。主库 cherry-pick `afb12bcef`，权威 loop `/home/peng/workspace/main_loop_after_zero_param.log` EXIT0：apply66.7/export297.3/codegen636.3/probe485.6/match109.5s；S2 249/249·errors0·L1 648·link0。证据 ev_0512（B/resolved）。

## 58. 2026-12-22 收窄 nullsub 调用剥除规则并恢复真实成员调用（ev_0513）
- §52 的 fail-open 项：`emit_cpp._strip_nullsub_calls` 原本用可选接收者 + `nullsub(?:_\d+)?` 匹配，会把真实成员 `CEffGroupNode::nullsub` / `CEffectSystem::nullsub` 调用当 stub 剥掉，留下实参求值后的死表达式。
- 修复（`pipeline/gen/stages/emit_cpp.py`）：`_NULLSUB_CALL_RE` 收窄为仅无限定、带数字后缀的 `nullsub_\d+`（前后禁止 `.`/`->`/`::`）；`_ATEXIT_NULLSUB_RE` 仅匹配 `atexit(nullsub_\d+)`；`_strip_nullsub_calls` 拒绝成员/作用域限定调用并删除 `_rewind_receiver`；保留声明/定义判断与实参求值。`tests/test_nullsub_strip.py` 更新为成员/限定调用保留，并补 atexit 负形测试；相关 pytest 15 passed。
- 隔离 loop `/home/peng/workspace/nullsub_narrow_loop.log` EXIT0：apply72.8/export439.1/codegen682.3/probe471.1/match115.1s；S2 249/249·errors0·**L1 648**·link0。与主库生成树唯一语义差异为 `pal3/src/Script/PalScript.cpp:3079` 恢复 `(((CEffGroupNode *)&g_UISceneMapDlg))->CEffGroupNode::nullsub(*((_DWORD *)String + 1));`。二进制 0x00436470（Op_FavorAdd）在 `0x436482 call 0x4b7f70`，ECX=0xdbaf10、push dword arg，证明真实成员调用；旧 LaTeX 形式死表达式不是原程序语义。独立复核 `review-nullsub-narrow` PASS（正则/测试/生成物核对；非阻断建议：补空白/`::` 单测、`std::atexit(nullsub_N)` 仍被 `\batexit` 误匹配，当前树 0 命中）。主库 cherry-pick `3f8afda88`。
- 证据 ev_0513（A/resolved，`original/PAL3.exe:0x00436470-0x00436487`、`0x004b7f70`、`pipeline/_logs/...` 与二进制日志）；主库 ledger 提交 `c4fcccaac`。

## 59. 2026-12-22 退役 `_is_noarg_stub` 名称回退规则（ev_0515）
- §52 审计的 fail-open 项：`pipeline/gen/stages/emit_cpp.py:302-328` 曾把未注解的 `compiler_init_<hex>`/`todo_<hex>` 调用按名字合成 `void name(void)` 并剥掉首个 this 实参。当前生成树未触发（12 处自由调用形全部指向 4 个已注解 compiler_init：0x5090A0/0x509230/0x511CA0/0x512420）。
- 退役：删除 `_NOARG_STUB_RE`，`_is_noarg_stub` 恒为 False，`strip_noarg_stub_this_args` 为 no-op；保留 `store.free_func_sigs` 的声明路径。新增 `tests/test_noarg_stub_retired.py`；相关 pytest 25 passed。生成源码与主库逐字节一致（排除 `_manifest.json`）。
- 隔离 loop `/home/peng/workspace/noarg_stub_loop.log` EXIT0：S2 249/249·errors0·L1 648·link0。独立复核 `review-noarg-stub-retire` PASS；非阻断建议：清理旧行号注释（`emit_cpp.py` 原指 :415-416 应为 :381-382）、删除死分支/`no-op` 调用、补 `compiler_init`/`compiler_global_init` 负形测试、更新旧审计/ledger 的 fail-open 描述。主库 cherry-pick `29c221032`，ledger 提交 `4fba7d113`；证据 ev_0515（B/resolved）。

## 60. 2026-12-22 Actor::GetDefaultDist_thunk / GetDefaultDist2_thunk 返回类型 void（ev_0514 / ev_0516）
- 0x00536240（`jmp 0x00536250`）与 0x00536A60（`jmp 0x00536A70`）目标体分别在 0x00536250/0x00536A70 用 x87 `fld/fadd/fstp` 设置默认距离后 `ret`，单一基本块、全部路径无 EAX 写；两者全 exe 唯一引用是 .data _initterm 表项 0x580960/0x58096c，0x556a9a 的 `call eax` 忽略返回值；无 vtable slot、无直接调用点。原 int 返回生成未初始化 `result`。
- 修复：`Actor.json` 0x00536240 / 0x00536a60 `sig_model.return` int→void + sig_note；不改名/归属/参数/cc/vtable。
- 0x00536240：隔离 loop `/home/peng/workspace/next_void_loop.log` EXIT1 仅因 expect-l1 648 实际 649（+1）；apply71.8/export323.3/codegen684.4/probe475.7/match133.4s；S2 249/249·errors0·L1 649·link0；生成 `Actor.cpp:1004 void Actor::GetDefaultDist_thunk() { this->Actor::SetDefaultDist(); }`。`review-next-void` PASS；主库 cherry-pick `43c5dd64a`；ev_0514（A/resolved）。
- 0x00536A60：隔离 loop `/home/peng/workspace/next_void2_loop.log` EXIT1 仅因 expect-l1 648 实际 649（+1）；apply82.9/export327.7/codegen663.9/probe446.8/match102.8s；S2 249/249·errors0·L1 649·link0；生成 `Actor.cpp:1235 void Actor::GetDefaultDist2_thunk() { this->Actor::SetDefaultDist2(); }`、`Actor.h:207` 声明。`review-next-void2` PASS；主库 cherry-pick `3ae6ba4b7`（CHANGE_LOG 追加冲突保留 0x536240 与 0x536A60 两节）；ledger 提交 `c2a82c3c7`；ev_0516（A/resolved）。
- 主库权威 loop `/home/peng/workspace/main_loop_after_actor_thunks.log` EXIT0：apply64.1/export303.3/codegen641.6/probe447.8/match103.9s；S2 249/249·errors0·L1 650·link0（matched 3693/4182，unresolved buckets 全 0）。L1 相对 648 +2（L1 判据的三项限定见 `docs/knowledge/gotcha_l1_reloc_dontcare_three_qualifications.md`）。

## 61. 2026-12-22 Object3D::GetOrientedOBBox 返回类型 void（ev_0517）
- 0x0042B2F0–0x0042B34A 单一基本块（无分支）；末尾 `0x42B33F ff 15 54 a3 56 00` = `call [0x56a354]`（IAT 指向 `gbMatrix4::RightTranslate(gbVec3D&)`，void），随后 `pop edi; pop esi; add esp,0x40; ret 4`，无 EAX 写；前序调用返回值不进入出口。全 exe 仅直接调用点 `0x4271E4`/`0x4285EE`，均忽略 EAX（后续 call 0x418170 覆写）；无 vtable slot、无绝对地址/数据引用。原 `signed __int32` 生成未初始化 `result`。
- 修复：`Object3D.json` 0x0042b2f0 `sig_model.return` `signed __int32`→`void` + A 级 sig_note；不改名/归属/参数/cc/vtable。
- 隔离 loop `/home/peng/workspace/next_void3_loop.log` EXIT0：apply67.4/export313.3/codegen638.5/probe453.3/match102.4s；S2 249/249·errors0·L1 650·link0（matched 3693/4182；本改动 L1-neutral）。生成 `pal3/src/Role/Object3D.cpp:91 void Object3D::GetOrientedOBBox(void *a2)`、`Object3D.h:58` 声明；`pal3/src/Misc/tagRoleSlot.cpp:414/:1728` 调用不变。独立复核 `review-next-void2` PASS；主库 cherry-pick `276376133`。主库权威 loop `/home/peng/workspace/main_loop_after_object3d.log` EXIT0：apply66.9/export307.5/codegen633.1/probe450.3/match113.6s；S2 249/249·errors0·L1 650·link0。证据 **ev_0517（A/resolved）**。

## 62. 2026-12-22 stage5 `_fix_531_explicit_this_calls` 首实参类型 fail-closed 加固（ev_0518）
- §52 审计的规则病灶：`_fix_531_explicit_this_calls` 只校验签名存在、`__thiscall` 与 arity，首实参仅做 `_531_FIRST_ARG` 语法匹配，不查声明类型，可能把类型不符的调用强制成 `Cls *`。
- 加固（`pipeline/gen/stages/stage5_fixup.py`）：`_531_local_decl_type` 扫描声明前先 `_531_strip_comments` 去注释；新增 `_531_function_param_text`/`_531_name_in_function_params`，首实参名在函数参数表或 `ctx.sig` 出现即放弃；`_531_first_arg_type_ok` 只接受显式 `(Cls *)` cast、类内 `this`（`ctx.cls_name == Cls`）或调用前唯一局部声明（`Cls x`+`&x`、`Cls *x`、`Cls **x`+`*x`）；其余保守失败。更新过时注释（`:621/:3972` 关于已删 19 项单测）；`tests/test_explicit_this_call.py` 去掉已删除 `_fix_explicit_this_calls` 的坏导入，`test_531_explicit_this_calls.py` 补负例/7 站点回归，pytest 41 passed。
- 当前生成树 7 个合法站点（free_functions.cpp:9291、StateUI.cpp:1165、UIScene.cpp:150、RoleSystem.cpp:1982、ScriptVM.cpp:1014/:1617、PathObj.cpp:133）全部保留；旧逻辑对照输出差异 0。独立复核 `review-531-hardening` 两轮 PASS；非阻断局限：纯词法声明检查不跟踪块作用域/全局同名，参数表尾部 `throw()`/`__attribute__` 解析未覆盖（当前生成树无这些形态）；建议后续进一步收紧。
- 隔离 loop `/home/peng/workspace/hardening_531_loop.log` EXIT0：apply66.7/export308.7/codegen637.1/probe438.1/match101.6s；S2 249/249·errors0·L1 650·link0；生成树相对主库唯一差异是主库已含 Object3D 修复（本补丁自身 0 语义 diff）。主库 cherry-pick `ecbe42a91`；主库权威 loop 见 §64。证据 **ev_0518（B/resolved）**。

## 63. 2026-12-22 UITitle_XJTM::UpdateNPCAnims2 返回类型 void（ev_0519）
- 0x0048F360–0x0048F398 为单一线性路径（无分支/跳转）；两次 `call 0x446020`（`NPC::UpdateAnim`，void/thiscall/int），第二次调用后无 EAX 写入，末尾 `pop edi; pop esi; ret 8`，即 thiscall + 2 个栈参；唯一直接调用点 `0x4A60E7` 后 `0x4A60EC push ecx`/`0x4A60ED mov eax,esp` 覆写 EAX，不消费返回值；无 vtable slot、无绝对指针/数据引用。旧 `sig_note` 的 `int(int,int,int)` 3 参系 2026-11-18 批处理把返回型 H 误计为参数，旧 mangle 由 apply 从旧 sig_model 生成，非独立证据；当前 `params=[int,int]` 与 ret8 一致。
- 修复：`UITitle_XJTM.json` 0x0048f360 `sig_model.return` int→void + 精确 sig_note；不改名/cc/params/归属/vtable；CHANGE_LOG 追加。原 int 生成未初始化 `result`。
- 隔离 loop `/home/peng/workspace/uititle_void_loop.log` EXIT0：apply66.4/export303.7/codegen638.0/probe438.4/match97.5s；S2 249/249·errors0·L1 650·link0（L1-neutral：partial 51B→47B，仍非原 56B；剩余差异为参数/调用形态，另案）。生成 `pal3/src/Misc/UITitle_XJTM.h:58 void UpdateNPCAnims2(int nVal, int nVal2); // 0x0048f360`、`pal3/src/Misc/UITitle_XJTM.cpp:424 void UITitle_XJTM::UpdateNPCAnims2(int nVal, int nVal2)`，函数体无 `int result`/`return result`；`Comp_DonateUI.cpp:41` 仍语句调用。独立复核 `review-next-void3` PASS（阻断项预期 L1 651 已改为 650）；主库 cherry-pick `0156495b5`；主库权威 loop 见 §64。证据 **ev_0519（A/resolved）**。

## 64. 2026-12-22 主库权威 loop：531 加固 + UITitle 返回型合并后
- 主库 `69182a6a4`（含 531 加固 `ecbe42a91` 与 UITitle `0156495b5`）运行 `PYENV_VERSION=3.10.14 PROBE_WORKERS=1 PROBE_TIMEOUT=180 python3 pipeline/cli.py loop --expect-s2 249/249 --expect-errors 0 --expect-l1 650`，日志 `/home/peng/workspace/main_loop_after_531_uititle.log` EXIT0：apply rc=0/65.6s · export rc=0/298.1s · codegen rc=0/638.8s · probe rc=0/455.9s · match rc=0/102.4s；S2 249/249·errors0·**L1 650**·link0（matched 3693/4182；五桶摘要全 0）。

## 65. 2026-12-23 CCBAI::Update 与 CCBResultWindow::StartAnim 返回类型 void（ev_0520 / ev_0521）
- **CCBAI::Update 0x004D7100**：17B 单一线性路径 `push esi; mov esi,ecx; call 0x4D94F0(void); mov ecx,esi; call 0x4D93D0(void); pop esi; ret`，无 EAX 返回写；唯一直接调用 0x5130C2（CCBSystem::CombatUpdate，CCBSystem.cpp:1617）后 EAX 被覆写不消费；无 vtable/绝对数据引用，CCBAI 无 bases；旧 BOOL 系 `b487fef19` 链统一强加，PDB `?Update@CCBAI@@QAEXXZ` 为 void。改 `CCBAI.json` 0x004d7100 return BOOL→void + sig_note；`review-next-void3` PASS；隔离 loop `/home/peng/workspace/ccbai_update_loop.log` EXIT0：apply67.8/export316.3/codegen642.7/probe458.3/match105.3s；S2 249/249·errors0·L1 651·link0；生成 `pal3/src/Combat/CCBAI.h:44 void Update(); // 0x004d7100`、`CCBAI.cpp:84 void CCBAI::Update()`。主库 cherry-pick `b9decb7f4`；证据 **ev_0520（A/resolved）**。
- **CCBResultWindow::StartAnim 0x00444D10**：15B 单基本块 `mov byte[ecx+0xad],1; mov byte[ecx+0xae],0; ret`，无 call/EAX 写/vtable/数据引用；4 个调用点 0x4622F3/0x462311/0x46AC4A/0x529A5A 均不消费；int 版 21B→void 版 15B。改 `CCBResultWindow.json` 0x00444d10 return int→void + sig_note；`review-531-hardening` PASS（流程项已满足：ev_0521、loop 后按实测更新 CHANGE_LOG）；隔离 loop `/home/peng/workspace/startanim_loop.log` EXIT0：apply71.3/export313.7/codegen646.7/probe447.8/match102.8s；S2 249/249·errors0·L1 651·link0；生成 `pal3/src/Combat/CCBResultWindow.h:43 void StartAnim(); // 0x00444d10`、`CCBResultWindow.cpp:178 void CCBResultWindow::StartAnim()`。主库 cherry-pick `f755ed3d4`；证据 **ev_0521（A/resolved）**。
- 主库权威 loop `/home/peng/workspace/main_loop_after_ccbai_startanim.log` EXIT0：apply rc=0/72.5s · export rc=0/305.1s · codegen rc=0/641.6s · probe rc=0/451.7s · match rc=0/112.8s；S2 249/249·errors0·**L1 652**·link0（matched 3693/4182；五桶全 0）。

## 66. 2026-12-23 SyncUIRoleDialogMembers 返回类型 void（ev_0522）
- **free function 0x004A13E0**：11B 单一路径 `c7 05 e4 5c de 00 00 00 00 00 c3`（`mov dword ptr [0xDE5CE4],0`（`g_nUILayoutFlags`）`; ret`），无 EAX 返回写、无直接 call、无 vtable/4byte 数据引用；3 处 `_atexit` 注册（0x43F095/0x443FD0/0x4A5A8E）与 2 处 EH unwind jmp（0x564C0E/0x564C8A）均忽略返回值；cdecl 0 参。改 `functions.json` 0x004a13e0 return int→void + A 级 sig_note（引 ev_0522）；不改名/cc/params/归属。`review-next-void3` PASS；隔离 loop `/home/peng/workspace/sync_ui_loop.log` EXIT0：apply70.5/export311.9/codegen642.3/probe455.9/match103.9s；S2 249/249·errors0·**L1 652**（L1-neutral）·link0；生成 `pal3/src/free_functions.h:249 void SyncUIRoleDialogMembers(void);`、`pal3/src/free_functions.cpp:5782 void SyncUIRoleDialogMembers()`（体仅 `g_nUILayoutFlags = 0;`，无 result/return）。主库 cherry-pick `a210698ab`→`c47ae2c83`；证据 **ev_0522（A/resolved）**。

## 67. 2026-12-23 PalScriptBlendTimer::AccumulateTime 返回类型 void（ev_0523）
- **0x00434D40**：13B 单基本块 `d9442404 d8410c d9590c c20400`（`fld [esp+4]; fadd [ecx+0xc]; fstp [ecx+0xc]; ret 4`），无 EAX 返回写、`fstp` 弹 ST0；vtable 0x56ABC4 slot2；唯一间接调用 0x43236C `call [edx+8]` 不读 EAX；bases 空。当前 BOOL 生成 17B，仅在 `fadd`/`fstp` 间多 `8b442404`（`first_diff=7,n_diff=6`）；改 void 预期 13B 原字节。改 `PalScriptBlendTimer.json` 0x00434d40 return BOOL→void + sig_note。`review-531-hardening` PASS；隔离 loop `/home/peng/workspace/blendtimer_loop.log` EXIT0：apply66.4/export313.0/codegen644.3/probe453.3/match104.2s；S2 249/249·errors0·**L1 653（+1）**·link0；生成 `pal3/src/Misc/PalScriptBlendTimer.h:16 virtual void AccumulateTime(float); // slot2 0x00434d40`、`pal3/src/Misc/PalScriptBlendTimer.cpp:19 void PalScriptBlendTimer::AccumulateTime(float fDelta)`（无 result/return）。主库 cherry-pick `43f4d32b4`→`fd114a55a`（CHANGE_LOG 冲突保留 Sync 与 BlendTimer 两节）；证据 **ev_0523（A/resolved）**。主库权威 loop `/home/peng/workspace/main_loop_after_sync_blendtimer.log` EXIT0：apply66.6/export309.9/codegen634.4/probe444.6/match100.9s；S2 249/249·errors0·**L1 653**·link0。

## 68. 2026-12-23 CCBStage::ResetAllData 返回类型 void（ev_0524）
- **0x00504E30–0x00504E5C** 45B 单一基本块：`8bd157 b9708e0100 33c0 8bfa f3ab b9f4010000 8dba c0390600 f3ab b988130000 83c8ff 8dba90410600 f3ab 5fc3`；三个 `memset`，EAX 仅作 `rep stosd` 填充值（`xor eax,eax` / `or eax,-1`），末尾 `f3ab 5f c3` 无 EAX 返回写；中途 `83c8ff`（0x504E50）是末尾填充值 0xFFFFFFFF（`memset(...,0xFF,...)`），不是专用返回值；旧 int 生成 48B 尾部多 `83c8ff`，改 void 后精确 45B。唯一直接调用 0x504E0A（`CCBStageCam::ResetViewport` 0x504DD0）随后 `mov ecx,esi; call 0x504E60; mov eax,esi` 覆盖 EAX；无 vtable/4byte 数据引用。
- 改 `CCBStage.json:1977` `sig_model.return` int→void、`:1983` A 级 sig_note；不改名/cc/params/归属。`review-531-hardening` PASS；隔离 loop `/home/peng/workspace/resetall_loop.log` EXIT0：apply65.3/export310.9/codegen638.7/probe451.7/match102.2s；S2 249/249·errors0·**L1 653→654（+1）**·link0；生成 `pal3/src/Combat/CCBStage.h:183 void ResetAllData(); // 0x00504e30`、`pal3/src/Combat/CCBStage.cpp:6484 void CCBStage::ResetAllData()`（无 result/return）。主库 cherry-pick `8566712a9`→`b506bcda2`；证据 **ev_0524（A/resolved）**。

## 69. 2026-12-23 PAL3::UIPostProcess 返回类型 void（ev_0525）
- **0x0041EE40–0x0041EE5A** 27B `8b0df416c1000085c97410ff15f8a25600c705f416c10000000000c3` = `mov ecx,[0xc116f4] (g_pCurrentBGM); test ecx,ecx; je 0x41ee5a; call [0x56a2f8] (gbSound2DNode::Stop, void); mov [0xc116f4],0; ret`；两路径无 EAX 返回写；IAT 0x56A2F8 → `void gbSound2DNode::Stop()`；无 vtable/4byte 引用/sret/异常返回。5 个直接调用点 0x40734B/0x407766/0x41E74B/0x42997F/0x56913A；其中 0x40734B 在 `void StartCombat` 内、0x407628 的 `void StartCombatFromNPC` 会透传 EAX，但上层 0x417824（`void RoleSystem::UpdateTransform`）与 0x5330B7（后继 `mov eax,[0xc11754]` 覆盖）不消费；修复前 `free_functions.cpp:426` 的 `result = UIPostProcess()` 系旧 int 注解产物，loop 后已消除（`:425` 为语句调用）；StartCombat 直调点 0x437358/0x437404 后续 call 覆盖 EAX。改 `PAL3.json:1014` `sig_model.return` int→void、`:1020` A 级 sig_note（引 ev_0525）；不改名/cc/params/归属。`review-next-void3` PASS；隔离 loop `/home/peng/workspace/uipostprocess_loop.log` EXIT0：apply68.4/export312.5/codegen632.1/probe432.1/match97.0s；S2 249/249·errors0·**L1 653→654（+1）**·link0；生成 `pal3/src/GameBase/PAL3.h:106 void UIPostProcess(); // 0x0041ee40`、`pal3/src/GameBase/PAL3.cpp:3220 void PAL3::UIPostProcess()`（无 result/return）。主库 cherry-pick `f76c9fef2`→`e835b1730`（CHANGE_LOG 冲突保留 ResetAllData 与 UIPostProcess 两节）；证据 **ev_0525（A/resolved）**。
- 主库权威 loop `/home/peng/workspace/main_loop_after_resetall_uipostprocess.log` EXIT0：apply62.4/export295.1/codegen619.9/probe447.2/match100.9s；S2 249/249·errors0·**L1 655**·link0（matched 3693/4182；五桶全 0）。

## 70. 2026-12-23 TextureLib::ClearGlobalVars 返回类型 void（ev_0526）
- **0x0053F560** 10B `b9 78 4b 89 01 e9 26 00 00 00` = `mov ecx,0x1894B78; jmp 0x53F590`（wrapper 无 ret/ret N）。目标 0x53F590 是 41B `void __thiscall` ctor（调 0x53F4C0 基类 ctor、写 vptr 0x570A60、清零 +0x20C/+0x214/+0xC/+0x210、末尾 `mov eax,esi; pop esi; ret`，EAX=this 仅 ctor ABI 惯例）；唯一调用 0x53F550 `call 0x53F560; jmp 0x53F570`，0x53F580 atexit dtor thunk；0x53F550 仅由 `.data` C 初始化表项 0x5809C4 经 `_initterm` 0x556A9A 调用并按 void 忽略返回；无直接 jmp/4byte 引用/vtable slot。名称 `ClearGlobalVars` 与 ctor 初始化 thunk 名实不符，本次只改返回型不改名。
- 改 `TextureLib.json:310` `sig_model.return` int*→void、`:316` A 级 sig_note（引 ev_0526、review-next-void3 PASS）；不改名/cc/params/归属。隔离 loop `/home/peng/workspace/texturelib_clear_loop.log` EXIT0：apply64.6/export296.4/codegen613.4/probe440.8/match100.3s；S2 249/249·errors0·**L1 654→655（+1）**·link0；生成 `pal3/src/Render/TextureLib.h:78 void ClearGlobalVars(); // 0x0053f560`、`.cpp:427 void TextureLib::ClearGlobalVars()`（体仅 `((TextureLib *)&g_textureLibData)->TextureLib::TextureLib();`，无 result/return），0x53F560 baseline 10B match_L1 100%；`ClearAndJump` 0x53F550 保持 L1，0x53F590 ctor 仍 partial 41.5%。分支 commit `15e2fc2df`，主库 cherry-pick `875b6d12a`。

## 71. 2026-12-23 RenderTarget3::End 返回类型 void（ev_0527）
- **0x004B6DF0** 33B `80 39 00 74 1b a1 60dabf00 6a03 68a8000000 8b8018070000 50 8b08 ff91e4000000 c3`；空路径 `cmp byte [ecx],0; je 0x4B6E10 → ret`（无 EAX 写）；非空路径 `mov eax,ds:0xBFDA60; push 3; push 0xA8; mov eax,[eax+0x718]; push eax; mov ecx,[eax]; call [ecx+0xE4]; ret`，为 `IDirect3DDevice9::SetRenderState`（返回 HRESULT，EAX 残留）；唯一直接调用 0x405C5D（PAL3::Render）后 0x405C62 `call 0x4BFD20` 覆写 EAX；同文件 `Resolve` 0x4B6E20 同款调用不读 HRESULT；无 sret/异常/vtable slot/指向 0x4B6DF0 的 4byte 引用。当前 void* 生成 41B code + 7B 对齐 NOP=48B full（目标 mangle `?End@RenderTarget3@@QAEXXZ`，本次改 void），非空路径 EAX 残留为真实 HRESULT（不能写“无 EAX 写”）。
- 改 `RenderTarget3.json:37` `sig_model.return` void*→void、`:43` A 级 sig_note（引 ev_0527、review-531-hardening PASS）；不改名/cc/params/归属。隔离 loop `/home/peng/workspace/rendertarget3_loop.log` EXIT0：apply64.7/export296.6/codegen616.9/probe439.6/match98.8s；S2 249/249·errors0·**L1 654→655（+1）**·link0；生成 `pal3/src/Render/RenderTarget3.h:30 void End(); // 0x004b6df0`、`.cpp:424 void RenderTarget3::End()`（仅 `if (*(_BYTE *)this) SetRenderState(...,168,3);`，无 result/return），baseline 33B match_L1 100%（原 partial 27.3%）。分支 commit `a6fb345ea`，主库 cherry-pick `899f56548`。
- 主库权威 loop `/home/peng/workspace/main_loop_after_texturelib_rendertarget3.log` EXIT0：apply64.3/export302.5/codegen627.1/probe436.9/match97.7s；S2 249/249·errors0·**L1 657**·link0（matched 3693/4182；五桶全 0）。

## 72. 2026-12-23 CCBStageEffect::Create/Destroy 返回类型 void（ev_0528）
- **0x00509050 Create**：5B `e9 0b 00 00 00` = `jmp 0x509060`（纯 tail-jmp，当前已 match_L1）；**0x00509060 Destroy**：11B `a1 84 ff 56 00 a3 64 bc 7a 01 c3` = `mov eax,ds:0x56ff84 (g_fEffectLinkerScale); mov ds:0x17abc64 (g_StageRoleData.m_nEffParamBase4),eax; ret`；无 bool 归一化 `test al,al/setne al`，EAX 仅 store 临时值。当前 bool 生成 full 16B（多 `84c0/0f95c0`）、partial 72.7%；改 void 后精确 11B。
- 引用：Destroy 无直接 caller、无 4byte 绝对引用；Create 唯一 4byte 引用为 `_initterm` 表项（VA 0x580774 / 文件偏移 0x180774，表范围 0x580000–0x5809e8，index 477；读取者 0x5569D6→0x556A9A 循环 `mov eax,[esi]; test eax; je; call eax; add esi,4` 忽略 EAX；0x580754 的值是 0x005081B0，不是 Create）；无 vtable slot；PDB `?Create...QAE_NXZ`/`?Destroy...QAE_NXZ` 仅参考。CL 最小编译确认两版 void 分别精确 5B/11B。
- 改 `CCBStageEffect.json` Create `:128`/Destroy `:141` `sig_model.return` bool→void，补 A 级 sig_note（Create `:126`、Destroy `:139`）；`Destroy.source` 由 `pdb_ret` 改为 A 级证据 `A:0x00509060-0x0050906A_11B_mov_0x56ff84_to_0x17abc64_ret_no_bool_normalize`；名字/cc/params/归属/evidence_level 未改。`review-next-void3` PASS（唯一非阻断 source 已修）；证据 **ev_0528（A/resolved）**。
- 隔离 loop `/home/peng/workspace/ccbstageeffect_loop.log` EXIT0（apply65.1/export303.2/codegen627.1/probe439.9/match98.4s；S2 249/249·errors0·**L1 657→658（+1）**·link0）；生成 `pal3/src/Combat/CCBStageEffect.h:30 void Create(); // 0x00509050`、`:31 void Destroy(); // 0x00509060`；`.cpp:146-149 void CCBStageEffect::Create(){ this->CCBStageEffect::Destroy(); }`、`:154-157 void CCBStageEffect::Destroy(){ g_StageRoleData.m_nEffParamBase4 = g_fEffectLinkerScale; }`；s4 两者均 match_L1 100%（5B/11B）。分支 commit `a399b335e`→amend `73ed2c903`，主库 cherry-pick `841631724`。

## 73. 2026-12-23 stage5 atexit 全局限定名前向声明探测（无 ev 编号；代码/测试变更）
- 病灶：`pipeline/gen/stages/emit_cpp.py:335` 旧 `atexit_funcs` 正则 `atexit\(\s*(\w+)\s*\)` 不接受 `::` 限定名；它仅用于 `generate_forward_decls()` 的前向声明探测（subs/undef 分支发 `void __cdecl name(void);`），**不改写调用/函数体**。当前 152 处 `atexit(::DestroyEffect)` 来自 `_atexit_member_ref_rewrite()`（`:224`/`:109` `_ATEXIT_MFP_CAST_RE` 把 `atexit((void(*)())CEffObj::DestroyEffect)` 改写为 `atexit(::DestroyEffect)`）；能编译是因 `data/annotations/fold_carrier_aliases.json` 的 DestroyEffect→CEffObj 别名经 `_load_fold_carrier_aliases`（`:153`）写入 `store.free_func_sigs`（`:219`），生成 `pal3/src/free_functions.h:88 void __cdecl DestroyEffect(void);` 与 `free_functions.cpp:12035` 空体别名。
- 修复：`pipeline/gen/stages/emit_cpp.py:330` 新增 `_ATEXIT_HANDLER_RE = re.compile(r'\batexit\s*\(\s*(?:::\s*)?([A-Za-z_]\w*)\s*\)')`；`:333` 新增纯函数 `_collect_atexit_handlers(code)`（接受裸名/全局 `::` 单级名，不匹配 `Cls::Method`/`::ns::Foo`/多参/取址形）；`generate_forward_decls` 在 `:350` 改用该函数。未改 `_ATEXIT_NULLSUB_RE`（`:23` 仍只处理裸 `nullsub_N`；当前树 0 命中，留后续）。
- 测试：新增 `tests/test_atexit_qualified_handler.py`（裸名/`std::atexit(::Foo)`/`atexit(::nullsub_15)` 收集；`Cls::Method`/`::Cls::Method`/`::ns::Foo` 不收集；调用文本不被改写；generate_forward_decls 级断言）；连同 noarg/nullsub/618/singleton 测试 **29 passed**（review-531-hardening 独立复跑 2 passed/11 passed）。`review-531-hardening` PASS（非阻断：`foo::atexit`/对象 `.atexit` 也会匹配，当前树无此形；注释/字符串内也会扫描，属原有行为；未将 atexit 名加入候选集合，当前由 free_functions.h 兜底）。
- codegen 前后（B worktree）`diff -qr --exclude=_manifest.json` 无差异；168 条 atexit 行不变（152 `::DestroyEffect` + 16 裸名）；`_manifest.json` 仅 `generated_at`。隔离 loop `/home/peng/workspace/atexit_loop.log` EXIT0（apply65.7/export303.3/codegen628.3/probe436.1/match99.2s；S2 249/249·errors0·**L1 657（neutral）**·link0）；分支 commit `703b4b4d1`，主库 cherry-pick `04f68b78e`。



## 74. 2026-12-23 主库权威 loop 658（CCBStageEffect + stage5 atexit）
- 主库权威 loop `/home/peng/workspace/main_loop_after_ccbstageeffect_atexit.log` EXIT0：apply65.4/export303.7/codegen615.3/probe440.0/match97.8s；S2 249/249·errors0·**L1 658**·link0（matched 3693/4182；五桶全 0）。覆盖 CCBStageEffect Create/Destroy void（ev_0528）与 stage5 atexit `::` 前向声明探测（§73）。


## 75. 2026-12-23 CCBAttackSequen::SetPause 与 CCBAI::SetNewRole 返回类型 void（ev_0529/ev_0530；L1 659）
- **SetPause 0x004DB910**：13B `8a442404 88 81c5010000 c20400` = `mov al,[esp+4]; mov [ecx+0x1c5],al; ret 4`；EAX 仅参数装入副作用、无返回值语义；13 个直接调用点均不消费 EAX/ST0（0x4DB8FC/0x4DC46A/0x4DC535/0x4DF32B/0x4F7E42/0x500F92/0x512E94/0x513B06/0x513B37/0x513E4D/0x514268/0x5145A1/0x5145D5）；无 jmp/4byte/vtable。`CCBAttackSequen.json:92` return double→void + `:103` A 级 sig_note；`CCBAttackSequen.h:28 void SetPause(char bPause)`、`.cpp:126-129` 赋值体；`CCBSystem.cpp` 旧 `result=(double)(unsigned long)(SetPause(0))` 随 apply/export 变为 687 行纯语句调用（ResetConfig 自身 double 未初始化保留，未导致 C2440/S2 红）；review-next-void3 PASS；worktree loop `setpause_loop.log` EXIT0 L1 658→659；主库 commit `e06c7745f`，证据 **ev_0529（A/resolved）**。
- **SetNewRole 0x004D9380**：67B，无 call、含 3 个循环条件 jne（0x4D939B/0x4D939E/0x4D93C0）；第一段 11×10=110 次写 100，第二段 10×2=20 次；`pop esi` 在第二循环前（0x4D93AB）；EAX 残留 `this+0xE50` 循环指针、无返回值语义；唯一直接调用 0x4D70EF（CCBAI::Init）不消费；无 4byte/vtable；PDB `QAEXXZ` void 仅参考；`CCBAI.json:426` return int*→void + `:432` sig_note；`CCBAI.h:56 void SetNewRole()`、`.cpp:1334` 无 result/return（循环指针改名 m_FriendDemand）；仍 partial 94.0%、n_diff=4 为 ESI/EDI 寄存器分配；review-531-hardening PASS（要求措辞修正已落）；worktree loop `setnewrole_loop.log` EXIT0 **L1-neutral 658**；主库 commit `ddc1db069`，证据 **ev_0530（A/resolved）**。
- 主库权威 loop `/home/peng/workspace/main_loop_after_setpause_setnewrole.log` EXIT0：apply64.0/export294.8/codegen546.2/probe172.6/match97.0s；S2 249/249·errors0·**L1 659**·link0（matched 3693/4182；五桶全 0）。

## 76. 2026-12-23 PalScriptMgr::AddScript 正名与 void（ev_0531；L1 659 持平）
- 病灶 0x004322A0：20B `8b442404 8b510c 83c108 50 52 e8bf040000 c20400`（thiscall 1 参）：`this+8`=m_scriptMain（PtrArray，+4=m_nSize，this+0xC 即 size），唯一线性路径调用 0x00432770 `PtrArray::SetAt(index,newElement)`（ret 8）后 ret 4，即 `m_scriptMain.SetAt(m_scriptMain.m_nSize, nVal)` 追加；无比较/判断、无 EAX 返回值语义；唯一直接调用 0x434C5E（PalScriptMgr::NotifyEvent）后继 pop/ret 不消费；无 jmp/4byte 绝对引用/vtable slot。
- 原名 `IfAnyScriptRunning` 为误贴：PDB 的 `?IfAnyScriptRunning@PalScriptMgr@@SA_NXZ` 实际在 0x004A016C（static bool，无 this/无参）；`source=pdb_ret` 不适用。按命名铁律改为体语义名 **`AddScript`**（与 PopScript/ClearAllScript/RunScript 命名族一致，全域唯一、无 PDB/基类重名冲突；新 mangle `?AddScript@PalScriptMgr@@QAEXH@Z`）。`PalScriptMgr.json:1507` name、`:1508` source→A 级证据、`:1509` evidence_level→A、`:1511` return bool→void、`:1522` sig_note、`:1523` name_note；cc/params/归属/vtable 未动。
- 复核：`review-next-void3` PASS（20B 语义/SetAt append/调用点/命名唯一性/mangle 均确认；仅要求修 CHANGE_LOG 的 `vtables.json` 措辞，已改）。证据 **ev_0531（A/resolved）**。
- 隔离 loop `/home/peng/workspace/addscript_loop.log` EXIT0（apply64.6/export298.2/codegen613.6/probe440.1/match101.6s；S2 249/249·errors0·**L1-neutral 659**·link0）；生成 `pal3/src/Script/PalScriptMgr.h:331 void AddScript(int nVal);`、`PalScriptMgr.cpp:3193 void PalScriptMgr::AddScript(int nVal)`（体 `m_scriptMain.SetAt(m_scriptMain.m_nSize, nVal)`）；NotifyEvent 调用点变语句调用；旧 `?IfAnyScriptRunning...` partial 60%/n_diff=8 变为 `?AddScript...` partial 75.0%/n_diff=5（push/call 排序差异），未进 L1；分支 commit `b300ddfb8`。
- 主库 cherry-pick `24e7de788`；主库权威 loop `/home/peng/workspace/main_loop_after_addscript.log` EXIT0：apply64.1/export300.5/codegen600.5/probe432.6/match96.3s；S2 249/249·errors0·**L1 659**·link0。

## 77. 2026-12-23 stage5 C2440 误判指针修复（ev_0412；L1 661）
- 病灶：`pipeline/gen/stages/stage5_fixup.py:5296 _fix_c2440_scalar_from_ptr` 将任何含 `'->'` 的 RHS 或匹配 `\(\s*\*` 的 RHS 视为 pointerish，导致 `UI3DModelNode.cpp:341` 的 `v5 + *(float *)&this->m_fRotationAccum`、`CEffSParticle.cpp:22` 的 `fDelta - *(float *)&this->m_pEM` 被误包成 `(double)(unsigned long)(...)` / `(float)(unsigned long)(...)`；decomp JSON 均无该 cast，属 stage5 文本规则误改写（非 annotation/Hex-Rays 问题）。
- 修复：新增 `_c2440_rhs_without_comments`（剥 `/*...*/` 与 `//`，保留字符串/字符字面量）与 `_c2440_rhs_has_top_level_arith`（识别顶层二元 `+ - * / %`，忽略 `->`、`::`、括号内运算、前导一元 `*`/`-`，外层多余括号先剥）；`pointerish` 的 `'->' in rhs` 与 `re.search(r'\(\s*\*', rhs)` 分支要求 `not top_arith`；保留 `&`、裸指针、`ptr-N`、显式 cast、`BinkClose` 特殊形与 `PAL3_DISABLE_441_BITCAST` 开关。测试 `tests/test_c2440_bitcast.py` 补 helper 正负例、两目标表达式、注释边界（`/* [ROWTABLE] */` 仍须包 cast）、真指针算术边界（`p->next + 1`/`(*pp) + 1` 记为已知类型信息不足边界）；连同相关套件 64 passed。
- 复核：`review-531-hardening` PASS（要求修注释中 `/` 被误判 + 补测试，已修；确认 122 files/1707 行均为精确去掉 `(scalar)(unsigned long)` 包装，other_changed=0；当前树无真正指针算术被误去包装，保留完整范围不收窄）。B 完整 codegen 对照：1707 行（int704/double601/float335/uint70/char3/uchar4），其中含 `->` 1670、不含 47，全部是目标规则变化；4 条非 C2440 变化来自 fresh apply/export（SetPause void、CCBStage/CCBSystem inline asm、globals typed 2572→2571），非本 patch。
- 隔离 loop：`/home/peng/workspace/c2440_loop.log`（`--expect-l1 660`）实测 **L1 661** 导致命令 EXIT1（断言外全部成功：apply63.8/export289.9/codegen588.9/probe442.5/match100.3s；S2 249/249·errors0·link0）。收益：0x4c2600 `CEffSParticle::UpdateDelta(float)` 20B partial 20%→**match_L1 100%**；额外 0x4c8e10 `CEffgbParticle::Destroy(void)` 102B partial 13.7%→**100%**（三处 float 加法误 cast 去除）；0x4b7b60 AddRotationAngle 14.5%→23.6%（仍受 ev_0411 缺 float 参数影响）。B commit `ce86f2fbc`（`stage5_fixup.py` + `test_c2440_bitcast.py`，192+/2-），主库 cherry-pick `c036aa386`。
- 主库权威 loop `/home/peng/workspace/main_loop_after_c2440fp.log` EXIT0：apply67.5/export307.2/codegen647.5/probe462.2/match102.7s；S2 249/249·errors0·**L1 661**·link0（matched 3693/4182；五桶全 0）。AGENTS 基线 659→661，证据 **ev_0412（A/resolved）**。

## 78. 2026-12-23 UI3DModelNode::AddRotationAngle 参数补齐与 x87 flags 不修留档（ev_0411；L1 661 持平）
- 二进制 0x004B7B60（55B）：`d9442404` fld [esp+4]；`d86160` fadd [ecx+0x60]；`d81524a65600` fcom [0x56a624]；`d95160` fst [ecx+0x60]；`dfe0` fnstsw ax；`f6c441` test ah,0x41；`750e` jne；`d82524a65600` fsub [0x56a624]；`ff415c` inc [ecx+0x5c]；`d95960` fstp [ecx+0x60]；`eb02` jmp；`ddd8` fstp st(0)；`83795c10` cmp [ecx+0x5c],0x10；`7c07` jl；`c7415c00000000` mov [ecx+0x5c],0；`c20400` ret 4。签名 `void __thiscall AddRotationAngle(float fAngle)`；`+0x60` 为 m_fRotationAccum（float 累加），`+0x5c` 为 m_nTransformRingIndex（inc/16 回绕）。
- 证据：vtable 0x0056F404 slot12 @0x56F434 唯一 4byte 引用；无 direct call/jmp/vtable slot 其他；PDB 两导出无该函数；`UINote::CallVtableMethod` 0x52B030 压 1 个 float 调 slot12 为旁证（具体类身份未唯一证明）；`UI3DModelNode.json:140-145` params 空→`[{"type":"float","name":"fAngle"}]`，`:149` name_note 修正 +0x5c/+0x60，`:150` A 级 sig_note；name/source/owner/vtable/return/cc/varargs 未动。
- 复核 `review-next-void3` PASS（要求 fadd/fst 精确措辞已修；`m_fRotationAccum` 仍 int 与 float 语义的 schema 冲突列为独立字段校正项）。隔离 loop `/home/peng/workspace/addrotationangle_loop.log` EXIT0（apply67.3/export303.4/codegen635.1/probe443.7/match103.8s；S2 249/249·0·**L1-neutral 661**）；生成 `UI3DModelNode.h:34 virtual void AddRotationAngle(float); // slot12`、`UI3DModelNode.cpp:334 void UI3DModelNode::AddRotationAngle(float fAngle)`；s4 partial 14.5%→**27.3%**（compiled_len55/true54/n_diff 47→40/first_diff7），仍非 L1。分支 commit `7c0378461`，主库 cherry-pick `de15d7ce3`；主库权威 loop `/home/peng/workspace/main_loop_after_addrotationangle.log` EXIT0（apply68.6/export303.8/codegen620.2/probe464.0/match104.7s；S2 249/249·errors0·L1 661·link0）。证据 ev_0411（A/resolved；evidence_refs 已更新为新 decomp 文件名 `asm/pal3/decomp/UI3DModelNode_AddRotationAnglefloat_004b7b60.json`）。
- **x87 flags 限制（不修并留档）**：decomp JSON 已把 `fcom/fnstsw/test ah` 丢成 `unsigned __int8 v3/v4//c0,c3` 占位且无赋值，`export_full.py:894` 直接写 `str(cfunc)`，stage3/stage5 无 fcom/fnstsw 变换；全 decomp 26 个 JSON 出现 c0/c3 flags 注释、均无 fcom/fnstsw 文本（19 个 flags 变量无赋值），属 Hex-Rays 对 x87 flags 的普遍表达限制。`0x4b7b60` 不因此进 L1；安全动作是 annotation/codegen 不猜写比较控制流，记录为 Hex-Rays 能力限制。

## 79. 2026-12-23 结构退役核查：N33 已退役、nullsub 按名剥离仍 armed（调查留档）
- **N33/`_emit_virtual_stubs`**：主库 `aa24ba47b` 的 `pipeline/gen/stages/emit_cpp.py:1869` 已是退役态——仅写空 `_virtual_stubs.cpp`（115B 两行注释）并打印 unresolved 计数，无 `#603`/`_want`/N33 JSON 读取、无 `{ return 0; }` 合成体；`git log -S 'N33: empty body'` 显示 9b6089317（2026-12-21）退役，已有 `tests/test_emit_virtual_stubs_retired.py`。旧审计 §2.2 的 active 描述已过时；N33 empty_stub 10 条 OnMessage 为继承槽假阳性，当前生成树 0 命中。**不改代码、不新增重复测试。**
- **nullsub 按名剥离仍 armed**：`emit_cpp.py:21-50` 的 `_NULLSUB_CALL_RE`/`_ATEXIT_NULLSUB_RE`/`_strip_nullsub_calls` 仍会把裸 `nullsub_N(...)` 改成 `(void)(args)...`、`atexit(nullsub_N)` 改成 `((void)0)`（调用点 `:1169`/`:1466`，当前行号随后变 `:1100`/`:1397`）；当前生成树 0 命中只是被剥离。B 试验性退役后的 codegen 对照（before/after 各 1011 文件）暴露 **26 文件/123 条真实引用**（36 裸调用 + 87 atexit；96 声明，0 定义），会使 link unresolved 从 0 变红；因此**不能直接删规则**。安全退役需先在二进制/IDB 确认这些 nullsub_N 是真实空体还是可映射语义函数、为 96 目标提供定义/归属/语义名，再解除剥离；B 的未提交试验已丢弃（保留 `/home/peng/workspace/nullsub_codegen_*` 证据目录），本项转入独立战役。

## 80. 2026-12-23 match 自由函数映射覆盖（ev_0533；L1 661→697/+36）
- 病灶：`pipeline/compare_pal3.py:236 build_mangled_map` 只映射含 `::` 的类方法；`match_symbols` 对 `?` 开头但没有 `::` 映射的 obj 符号直接跳过。基线 `253` 个 free obj 符号只有 `_WinMain@16` 经 base_idx 命中；`308` 个无 `::`、非 `?` 的 free 条目（名字唯一 308、无重复）虽可用 `vm.mangle_global(name, signature)` 生成 MSVC6 key，却从未进入匹配表，导致 `free_functions.cpp` 仅 `funcs=253 matched=1 L1=0 partial=1`。
- 修复：`pipeline/compare_pal3.py:333-366` 在 `build_mangled_map` 末尾新增 free 函数分支——跳过含 `::`、以 `?` 或 `@` 开头的名字，对其余条目调用 `vm.mangle_global(name, signature)` 并 `m2e.setdefault(key, []).append(entry)`；异常计入 `failed`，不按 calling convention 过滤，重复 name/key 用 list 保留并打印 stderr 报告；class 分支、`match_symbols`、byte compare、L1 截断/reloc 判定和 s4 输出均未改。新增 `tests/test_free_function_match_map.py`（8 用例：free cdecl 0 参/有参、`compiler_init_00511CA0` key、class 共存、`??`/`_WinMain@16` 排除、重复 name/key、异常 failed、跳过未映射 `?`、保留 va/size/signature）。
- 复核：`review-531-hardening` PASS（无阻断）。映射层只补覆盖、不改 perfect 判据；真实 entry 仍带 `va/size/signature` 走 `gc.compare_bytes`；`compiler_init_00511CA0` key 正确；未改 codegen/S2/截断/reloc/生成物。已知既有局限：6 个 varargs free 因 `vc6_mangler.py:356-376` 把 `...` 当普通参数而漏匹配；24 个 calling convention 差异（decomp `__thiscall` vs obj fastcall）不在本补丁范围。
- 隔离 loop（B worktree `/home/peng/workspace/pal3_wt_caption`，含 `4fb28536a` + `fe7184570`）：`/home/peng/workspace/free_match_loop.log`；S2 249/249、errors 0、**L1 698**、matched 3858/4182、partial 2909、unmatched 598、oob 1、compile-skip 2、link 五桶全 0；`free_functions.cpp` 变为 `funcs=254 matched=167 L1=31 partial=136`，0x511C90 `match_L1=100%` size 5B，0x511CA0 仍 partial（57B/32B，14 diffs）。命令带 `--expect-l1 692` 时仅 L1 断言 EXIT1（实际 698），无 stage 失败；原离线审计的 165 个 free 命中中 **30 个直接 L1 + 135 partial**；这 135 个 partial 中有 6 个既有 `tail_jump_downgrades` 因 free 目标符号可解析而升级 L1（不计入 30），0x511C90 再 +1，合计 661+37=698。
- 六个 tail-jump 升级：`0x00452540 NavFaceLayer::GetVertexNum(void)`→`InitGlobal_DC25BC`、`0x004792C0 PAL_GDB::GDB_GetComboID(void)`→`InitGlobal_DE44A4`、`0x00509090 CCBStageEffect::PreLoadEffGroup(void)`→`compiler_init_005090A0`、`0x00509220 CCBStage::OnPlayAction(void)`→`compiler_init_00509230`、`0x00512410 CCBSystem::GetFreeID(void)`→`compiler_init_00512420`、`0x0051D6D0 CCBLineupWindow::RefreshFacePos(void)`→`UpdateFacePosCache`；均验证 `mangle_global` key 在 map 中。
- 主库合并 `c08187e7f fix(match): cover free functions in build_mangled_map`；权威 loop `main_loop_after_free_match.log` EXIT0：apply 75.3s / export 340.2s / codegen 692.7s / probe 472.6s / match 122.5s；S2 249/249、errors 0、L1 698、link 五桶 0；matched 3858/4182（+165）、partial 2909、L1 rate 19.4%、oob 1、compile-skip 2、unresolved-synth 250。`[metric]`：L1 字节 28011、重定位覆盖 5748（20.5%）、隐藏差异 4069（14.5% L1 / 70.8% reloc）；站点值 total 42248 ok 8320 mismatch 0 unresolved 33928；符号目标 total 42248 ok 413 mismatch 0 unresolved 45 unaligned 40811。ratchet 因可比总体变化（matched 3693→3858）标记 `population_changed`；语义 L1（L1+sem）689→727，carrier paired 175 不变。
- 证据 `ev_0533`（A/resolved）：`compare_pal3.py:236/417`、`vc6_mangler.py:mangle_global`、`/tmp/freefunc_audit.py`、`/tmp/freefunc_detail.out`、`data/status/s4_baseline.json`。

## 81. 2026-12-23 0x00511C90 归属纠正为自由函数 compiler_init_00511C90（ev_0532；L1 698，含 +1）
- 初版候选误把 0x00511C90 当作 `CCBStageScene::SaveRolePos`（bool→int 以 get 5B `jmp`）：复核发现 PDB 的 `?SaveRolePos@CCBStageScene@@QAE_NXZ` 实际在 **0x006B6885、290B、bool**（PAL3A），与本函数 5B thunk 严重冲突；且 `void`/`int` 在 5B tail-jmp 字节上不可区分，`int` 非唯一证据。遂改为归属纠正，旧 patch 留 `/home/peng/workspace/save_rolepos_bool_to_int_attempt.patch`。
- 二进制：0x00511C90–0x00511C94 共 5B `e9 0b 00 00 00` = `jmp 0x00511CA0`；目标 `compiler_init_00511CA0` 57B `int __cdecl()`（`[0x57003C]+0x1C=0x207=519`，并对 0x570040/44/48 计算写 0x17AC584/588/58C/590）；唯一 4-byte 引用 `.data` `0x5807D0`=`0x00511C90`，位于 `_initterm` 表 `0x580000–0x5809E8`；`_initterm` 0x556A9A 的 `mov eax,[esi]; test eax,eax; je; call eax` 无参调用且忽略 EAX；无 direct call/vtable/PDB 条目。
- 修复：`data/annotations/structs/CCBStageScene.json` 删除 0x00511c90 methods 条目；`data/annotations/functions.json:2923-2936` 新增 free `0x00511c90`，name `compiler_init_00511C90`（与 `compiler_init_00511CA0` 同族）、`sig_model` `void __cdecl()` 0 参、`evidence_level=A`、source/source_note/name_note 写明 5B tail-jmp、initterm/忽略 EAX、无 direct/vtable、PDB 0x6B6885/290B 错配；`:2940` 将 0x511ca0 的 source 调用面文字改为 `compiler_init_00511C90`。生成 `CCBStageScene.h/cpp` 移除 `SaveRolePos`；`free_functions.h:280`、`free_functions.cpp:8168` 出现 `compiler_init_00511C90`（`#pragma auto_inline(off)/inline_depth(0)` + `void __cdecl compiler_init_00511C90(void)` thunk），obj 符号 `e9 00 00 00 00` 5B。
- 复核：`review-next-void3` 第二轮 PASS（归属纠正成立、类 vtable 无引用依赖、目标 source 同步、`match` 后 thunk pragma 机制适用；提交前唯一门禁为更新 ev_0532 claim/refs，已更新）。初版独立 loop（free-match 前）`compilerinit_loop.log` L1 661（neutral，free 符号尚未进入 matcher）；free-match 合并后 `free_match_loop.log` 与主库 `main_loop_after_free_match.log` 实测 L1 698，其中本函数 5B `match_L1=100%`（+1）。主库 commit `f95fd6234 fix(annotations): correct 0x00511C90 as compiler init thunk (ev_0532)`（cherry-pick 自 `fe7184570`）。
- 证据 `ev_0532`（A/resolved；claim/refs 已按新归属更新）：`function 0x511C90`、initterm 0x556A9A、`.data 0x5807D0`、PDB 0x6B6885、`functions.json:2923-2936/:2940`、`CCBStageScene.json` 删除条目、CHANGE_LOG:6754-6762。主库 f95fd6234 上 AGENTS 基线更新为 698；权威 loop 见 §80。


## 82. 2026-12-23 Batch1 initterm compiler_init 归属纠正（ev_0534/ev_0535；L1 700，+2）
- 对象：`0x00509130 CCBStage::SetAlive`→`0x00509140 CCBStage::SetMaxBlend`、`0x004DB350 CCBAI::RunValueAutomation`→`0x004DB360 CCBAI::SpecAI`。两对 thunk 均 5B `e9 0b 00 00 00`，唯一 4-byte ref `.data 0x580784`/`0x580660` 位于 `_initterm` 表 `0x580000–0x5809E8`；`_initterm` 0x556A9A 无参 `call eax` 忽略 EAX；无 direct call/jmp（除 thunk 自身 jmp）、无 vtable slot、无 this/bool 归一化；target 0x509140/0x4DB360 二进制为 59B（rdata load+add），当前 decomp 常量折叠 48B。PDB 同名记录：CCBStageRole::SetAlive 0x6A1CAB/25B、SetMaxBlend 0x6A1CC4/76B、CCBAI::RunValueAutomation 0x625A99/883B、SpecAI 0x625E0C/326B（PAL3A 异址，仅参考）。
- 修复：`CCBStage.json`/`CCBAI.json` 删除 4 个旧 methods；`functions.json` 新增 4 个 `compiler_init_00509130/00509140/004DB350/004DB360`（void cdecl 0参，A 级 source/source_note/name_note）；`tagStageRoleData.json:32` 旧方法名改新 free 名；CHANGE_LOG Batch1。复核 `review-next-void3` PASS（要求下修 L1 预期为 thunk +2、target 可能仍 partial；改“无 this（ECX 可作临时寄存器）”；补 target 常量折叠说明，已改）。
- 实测：A 隔离 loop `/home/peng/workspace/batch1_loop.log` EXIT0（apply68.2/export309.8/codegen621.8/probe429.1/match97.4s；S2 249/249·errors0·L1 698→**700**·matched 3858/4182·link0）；`free_functions.h:278-282` 出现 4 个声明，`.cpp:7384/7392/8149/8157`；0x509130/0x4DB350 `match_L1=100%` size5（共 +2）；0x509140 partial 30.5%、0x4DB360 partial 28.8%（size59，生成仍 48B 常量折叠，未进 L1）；旧 SetAlive/SetMaxBlend/RunValueAutomation/SpecAI 生成消失（仅字段 `g_StageRoleData.m_nSetAliveParams` 保留）。主库 cherry-pick `b358407d1`→`dc604765a`；证据 **ev_0534/ev_0535（A/resolved）**。

## 83. 2026-12-23 Batch2 initterm compiler_init 归属纠正（ev_0536/0537/0538；L1-neutral）
- 对象：`0x00509070/0x00509080`（CCBStageEffect::Init/GetLinkerIndex）、`0x00509090→0x005090A0`（CCBStageEffect::PreLoadEffGroup，target 已是 free）、`0x004DB270/0x004DB280`（CCBAI::CastCureSpecStateMagic/Skill）。三对 thunk 5B jmp，initterm 表项 0x580778/0x58077C/0x580650；0x509080 15B `fld/fadd/fstp`，0x4DB280 11B `mov eax,ds:0x56FBB0; mov ds:0x17A8E6C,eax`，均无 this/bool、无 direct/vtable/target 4-byte ref；PDB 同名异址（0x69DB19/480B、0x69DCF9/233B、0x69DDE2/154B、0x624FB5/701B、0x625272/635B，仅参考）。
- 修复：`CCBStageEffect.json`/`CCBAI.json` 删除 5 个旧 methods；`functions.json` 新增 5 个 `compiler_init_00509070/00509080/00509090/004DB270/004DB280`（void cdecl 0参，A 级）；CHANGE_LOG Batch2。复核 `review-531-hardening` PASS（要求写明 unverified/pdb_ret 混合旧归属、预期 0~+1，已改）。
- 实测：B 隔离 loop `/home/peng/workspace/batch2_loop.log` EXIT0（apply66.1/export310.9/codegen629.9/probe429.1/match96.8s；S2 249/249·errors0·**L1 698 neutral**·matched 3858/4182·link0）；0x509070/0x509090/0x4DB270 `match_L1`，0x509080 partial 33.3%、0x4DB280 partial 45.5%、0x5090A0 partial 29.8%；旧 Init/GetLinkerIndex/PreLoadEffGroup/CastCureSpecStateMagic/Skill 生成消失；`free_functions.cpp:7380-7395/8132-8159`；预期 0~+1 实测 0（全为归属纠正、无 L1 增益）。主库 cherry-pick `70c126a6a`→`374bf108c`；证据 **ev_0536/ev_0537/ev_0538（A/resolved）**。
- 主库权威 loop `/home/peng/workspace/main_loop_after_batch1_batch2.log` EXIT0：apply61.6/export291.4/codegen605.3/probe429.3/match97.6s；S2 249/249·errors0·**L1 700**·link0（matched 3858/4182；五桶全 0）。AGENTS 基线 698→700；待 docs/CHANGE_LOG/ledger 提交。

## 84. 2026-12-23 Batch3 initterm compiler_init 归属纠正（ev_0539/ev_0540；L1-neutral 700）
- 对象：`CCBStage` 0x00509270/0x00509280（原 IsUnderMouse/IsCollideRay）、0x00509290/0x005092A0（原 GetRoleRadius/GetRoleHeight）。两对 thunk 5B `e9 0b 00 00 00`，唯一 4byte ref `.data` 0x580794/0x580798（initterm 表 `0x580000–0x5809E8`）；`_initterm` 0x556A9A 无参 `call eax` 忽略 EAX；除自身 tail-jmp 外无其他 direct call/jmp、无 vtable slot、无 this/bool；target 0x509280 14B 写 `0x17AB9DC`、0x5092A0 14B 写 `0x17AB9D8`（rdata 0x56FFC0/C4 +0x1C），无 call。PDB 同名异址：IsUnderMouse 0x6A2080、IsCollideRay 0x6A2130、GetRoleRadius 0x6A21BF、GetRoleHeight 0x6A22BB（仅参考）。
- 修复：`CCBStage.json` 移除 4 旧 methods；`functions.json` 新增 4 free `compiler_init_00509270/00509280/00509290/005092A0`（void cdecl0，A 级 source/source_note/name_note）；`globals.json` 两处 name_note 改“写入点”；CHANGE_LOG Batch3。复核 `review-next-void3` PASS（要求 ev 登记、globals“消费点”改“写入点”、source 写“除自身 tail-jmp 外无其他 direct call/jmp”，已改；实际 0x5092A0 partial 28.6% 与预期 35.7% 出入已记录）。
- 实测：A 隔离 loop `/home/peng/workspace/batch3_loop.log` EXIT0（apply64.0/export299.6/codegen614.0/probe441.3/match100.6s；S2 249/249·errors0·**L1 700 neutral**·matched 3858/4182·link0）；生成 `free_functions.h:289-292` 四个声明、`free_functions.cpp:8223-8254`（0x509270/0x509290 带 thunk pragma 5B 转发；0x509280/0x5092A0 为 `g_nCCBStageIsCollideRayState=12;`、`g_nCCBStageGetRoleHeightState=508;`）；`CCBStage.h/cpp` 旧 IsUnderMouse/IsCollideRay/GetRoleRadius/GetRoleHeight 消失；0x509270/0x509290 `match_L1` 5B，0x509280/0x5092A0 partial 28.6% size14（target 常量折叠，未进入 L1）。commit `dff872c49`（4 files +65/-49）；主库 cherry-pick `131ed9fba`。
- 主库权威 loop `/home/peng/workspace/main_loop_after_batch3.log` EXIT0：apply68.7/export305.5/codegen656.0/probe444.8/match101.2s；S2 249/249·errors0·**L1 700**·link0（matched 3858/4182；五桶全 0）；AGENTS 维持 700。证据 **ev_0539/ev_0540（A/resolved）**。

## 85. 2026-12-23 Batch4 initterm compiler_init 归属纠正（ev_0541/ev_0542；L1-neutral 700）
- 对象：`CCBAI` 0x004DB290/0x004DB2A0（原 CastCureSpecStateItem/HasVeryPunyFiveMagicRole）、0x004DB2B0/0x004DB2C0（原 CreateValueAutomation/AddValueFunction）。两对 thunk 5B `e9 0b 00 00 00`；initterm 表项 `.data 0x580654/0x580658` 唯一 4byte 引用；`_initterm` 0x556A9A 无参调用忽略 EAX；除 thunk 自身 tail-jmp 外无其他 direct call/jmp、target 无 4byte 引用、vtable 0 命中、无 this/bool（EAX 为最后 mov 残留）。target 0x4DB2A0 15B `fld ds:0x56FBB0(12.0); fadd st,st; fstp ds:0x17A8E68`；0x4DB2C0 57B 读 0x56FBB8/BC/C0/C4 各 +0x77/0x6B/0x6B/0x6B 写 0x17A8E74/78/7C/80。PDB 同名异址：0x6254ED/621B、0x62575A/196B、0x62581E/109B、0x6258BB/318B（PAL3A 仅参考）。
- 修复：`CCBAI.json` 移除 4 旧 methods；`functions.json` 新增 4 个 free `compiler_init_004DB290/004DB2A0/004DB2B0/004DB2C0`（void cdecl0，A 级 source/source_note/name_note/ev_0541/0542）；CHANGE_LOG Batch4。`review-next-void3` PASS（措辞：0x4DB2C0 旧 method decomp 为 bool、thunk 除自身 tail-jmp 外无其他 direct call/jmp；已改）。
- 实测：B 隔离 loop `/home/peng/workspace/batch4_loop.log` EXIT0（apply65.7/export309.5/codegen652.0/probe443.9/match98.4s；S2 249/249·errors0·**L1 700 neutral**·matched 3858/4182·link0）；生成 `free_functions.h:280-283` 4 声明、`.cpp:7401/7409/7418/7426`；旧 4 methods grep 0；0x4DB290/0x4DB2B0 `match_L1` 5B，0x4DB2A0 partial 33.3%、0x4DB2C0 partial 29.8%。commit `6b30c3118`；主库 cherry-pick `6cdb3391b`（CHANGE_LOG 冲突保留 Batch3 节 + Batch4 节）。
- 主库权威 loop `/home/peng/workspace/main_loop_after_batch4.log` EXIT0：apply65.5/export309.3/codegen699.5/probe469.4/match101.6s；S2 249/249·errors0·**L1 700**·link0（matched 3858/4182；五桶全 0）；证据 **ev_0541/ev_0542（A/resolved）**。

## 86. 2026-12-23 compiler_init 迁移为源级全局初始化 pilot（ev_0547；L1 700→701，+1）
- 命名/归属前提：`compiler_init_XXXXXX` 不是手写逻辑函数，而是 VC6 为**源级全局变量动态初始化**生成的编译器产物：源级 `T g = expr;` 编译为 `_$E1`（body）与 `_$E2`（5B jmp thunk）一对。VC6 实验（`/O2 /Ob2`）：默认 /Ob2 会把 thunk 内联掉（只剩 `_$E2` 直接 body）；`#pragma inline_depth(0)` + `#pragma auto_inline(off)`（或 `/Ob1`）下恢复 `_$E1`/`_$E2` 成对，与 PAL3 `0x00509270` 5B `e9 0b 00 00 00`+11 NOP / `0x00509280` 14B body 同形；snail PR #87 同类先例。⇒ 应改回 C++ 源级全局定义+初始化式让编译器自然生成，不再当手写 free function 反编译。证据 **ev_0547（A/resolved）**。
- pilot 对象：`0x017ab9dc g_nCCBStageIsCollideRayState`（原写点 `0x00509280` = `g_nStatePanelL[0]+12`；thunk `0x00509270`）。
- 实现（commit `53a86c01e`）：`data/annotations/globals.json` `0x017ab9dc` 增 `"init": "g_nStatePanelL[0] + 12"` 与 `init_functions`（body 0x00509280 size14 / thunk 0x00509270 size5）；`pipeline/gen/annotation_view.py` 新增 `compiler_init_entries()` 单一读点；`pipeline/gen/stages/emit_headers.py` `generate_globals_cpp` 发 `#pragma inline_depth(0)/auto_inline(off)` 包裹的 `extern int g_nCCBStageIsCollideRayState = g_nStatePanelL[0] + 12;`（`pal3/src/globals.cpp:2530-2534`）；`collect.py` 按 init body/thunk VA 跳过旧函数发射；`emit_cpp.py` header 跳过旧函数声明；`tools/gbengine_compare.py parse_coff_obj(include_static=True)` 纳入 static `_$E*` 代码符号；`pipeline/compare_pal3.py` 新增 `_compiler_init_alias()` 按原 VA 字节形态（reloc don't-care）把 `_$E174/_$E175` 别名回 0x00509280/0x00509270，只在 globals.cpp 单元生效，尾跳/rsite 名字核对使用单元局部映射 `_unit_map`。新增 `tests/test_compiler_init_global.py`（2 passed）。
- 主库权威 loop `/home/peng/workspace/pilot_init_loop2.log` EXIT0：apply 69.0s / export 321.7s / codegen 659.8s / probe 441.1s / match 97.0s；S2 249/249、errors 0、**L1 701（+1，700→701）**、matched 3858/4182、partial 2906、unmatched 598、link 五桶均 0（unresolved 0）。`pal3_registry.jsonl`：0x00509270 与 0x00509280 均 `match_L1` 100%（size 5/14，file=pal3/src/globals.cpp）；生成 `globals.cpp` pragma 包裹 `extern int g_nCCBStageIsCollideRayState = g_nStatePanelL[0] + 12;`；`compiler_init_00509270/00509280` 从生成源消失。前一轮 loop（`/home/peng/workspace/pilot_init_loop.log`）L1 700 且 0x509270 partial 100% 的原因：尾跳 reloc 目标 `_$E174` 不在全局 mangled_map，改用 `_unit_map` 后转 L1。
- 验证：`PYENV_VERSION=3.10.14 python3 -m pytest tests/test_compiler_init_global.py -q` = 2 passed；相关既有单测 25 passed（4 个失败为既有环境/数据 drift：缺 `data/annotations/skip_functions.json`、test_plan_store 基线、test_annotation_read_guard stage5 `_project_root` quota 2≠1）。单编 `pal3/src/globals.cpp`：obj 中 `_$E174`(body)/`_$E175`(thunk) 被 `_compiler_init_alias` 正确映射到 0x509280/0x509270。

## 87. 2026-12-23 compiler_init 源级全局初始化 batch2（ev_0548/ev_0549 A/resolved；L1 701→706，+5）
- 对象（3 个全局、4 对 thunk/body，均为 `__xc` 初始化表内编译器产物）：`0x017ab9d8 g_nCCBStageGetRoleHeightState` init `g_nStatePanelT[0] + 17`（body 0x005092a0 14B `a1 98 ff 56 00 83 c0 11 a3 d8 b9 7a 01 c3`；thunk 0x00509290 5B；表项 0x580798）；`0x017acb88 g_nAIWindowBase` init `g_nStatePanelT_dup[0] + 17`（body 0x00516090 14B `a1 88 ff 57 00 83 c0 11 a3 88 cb 7a 01 c3`；thunk 0x00516080 5B；表项 0x580830）；`0x017acb8c g_nCCBAIWindow_17ACB8C` init `g_nStatePanelL_dup[0] + 12`（body 0x00516070 14B `a1 78 ff 57 00 83 c0 0c a3 8c cb 7a 01 c3`；thunk 0x00516060 5B；表项 0x58082c）。
- 修复：`data/annotations/globals.json` 3 条增 `init`/`init_functions`（0x509290/0x5092A0 旧 Batch3 自由函数条目经 `collect.py` `_init_addrs` 跳过发射）；`pipeline/compare_pal3.py` 新增 `_resolve_tail_jump_target(va_idx, unit_map, sn, tgt)`（我方 reloc 目标 `_$E*` 经 `_compiler_init_alias` 映射的 VA == 原 rel32 目标 VA 即同目标，不经 decomp 名），修掉 0x00516060/0x00516080 只因子目标无 decomp 名而 partial(100%) 的盲区；`tests/test_compiler_init_global.py` 追加该纯函数回归测试。
- 验证：JSON OK；`git diff --check` OK；`tests/test_compiler_init_global.py tests/test_tail_jump_l1.py tests/test_gbengine_reloc_sites.py` = 19 passed；`readability --check` 仅旧基线 drift（auto_locals 114685→114691 +6，基线为 a3f64c0d1 旧快照，code_lines 220082→219984，advisory 不阻断）；`completeness --check` WARN struct source changed（advisory PASS）。
- 主库权威 loop `/home/peng/workspace/batch2_init_loop2.log` EXIT=0：apply 68.9s / export 332.7s / codegen 625.5s / probe 177.6s / match 105.8s；S2 249/249、errors 0、**L1 706（701→706，+5；首轮 batch2 loop 704，尾跳别名修复再 +2）**、matched 3862/4186、partial 2905、link 五桶 0。`[metric]`：L1 字节 28087，重定位覆盖字节 5796（20.6%），隐藏差异 4101（14.6% 的 L1 / 70.8% 的重定位字节）；站点值核对 total=42257 ok=8329 mismatch=0 unresolved=33928；目标核对 total=42257 ok=415 mismatch=0 unresolved=45 unaligned=40808。生成 `globals.cpp:2531/2571/2576` 三条 init 语句；`compiler_init_00509290/005092A0/00516060/00516070/00516080/00516090` 从 `free_functions.h/cpp` 消失；0x509290/0x5092A0/0x516060/0x516070/0x516080/0x516090 全部 `match_L1` 100%（file=pal3/src/globals.cpp）。
- 提交：`globals.json` 3 条 init + `compare_pal3.py` 尾跳别名 + 单测 + 证据 ev_0548/ev_0549。

## 88. 2026-12-24 compiler_init 源级全局初始化 batch3：6 个全局（ev_0550/ev_0551；L1 706→716，+10）
- 对象/语义（6 个全局、12 个编译器初始化入口，均为 `_initterm` 0x556A9A 的 `__xc` 回调产物）：`0x44ef10/0x44ef20` → `g_nMiniGameParamBackup`@0x00d92780 = `g_nMiniGameParam`（0x5a3748）；`0x416760/0x416770` → `g_fRoleMoveSubModeThreshold`@0x00c10d44 = `flt_56A984 * flt_56A744`；`0x4c6350/0x4c6360` → `g_fCEffectSystemDestroyEffeState`@0x00de9978 = `g_fCEffectSystemStateInitValue + g_fCEffectSystemStateInitValue`；`0x452540/0x452550` → `flt_DC25BC`@0x00dc25bc = `flt_56B1B8`；`0x452560/0x452570` → `flt_DC25B8`@0x00dc25b8 = `flt_56B1B8 + flt_56B1B8`；`0x4792c0/0x4792d0` → `flt_DE44A4`@0x00de44a4 = `flt_56B7D4`。字节：0x44ef20 `a1 48 37 5a 00 a3 80 27 d9 00 c3`（11B）；0x416770 `d9 05 84 a9 56 00 d8 0d 44 a7 56 00 d9 1d 44 0d c1 00 c3`（15B）；0x4c6360 `d9 05 64 f8 56 00 dc c0 d9 1d 78 99 de 00 c3`（15B）；0x452550 `a1 b8 b1 56 00 a3 bc 25 dc 00 c3`（11B）；0x452570 `d9 05 b8 b1 56 00 dc c0 d9 1d b8 25 dc 00 c3`（15B）；0x4792d0 `a1 d4 b7 56 00 a3 a4 44 de 00 c3`（11B）；6 个 thunk 均 5B `e9 0b 00 00 00`。
- 修复：`data/annotations/globals.json` 上述 6 条增 `init`/`init_functions`；删 3 个已证实误归属 methods：`CEffectSystem.json` 0x4c6350 GetEffect/0x4c6360 DestroyEffect、`NavFaceLayer.json` 0x452540 GetVertexNum/0x452560 GetVertexBuf、`PAL_GDB.json` 0x4792c0 GDB_GetComboID。原 0x452550/0x452570/0x4792d0 的 `InitGlobal_*` free 条目保留，收集侧按 init VA 跳过。
- 尾跳别名修复（ev_0551）：apply 移除旧方法后 decomp 以 `sub_4C6350/sub_4C6360` 回来，首轮 0x4c6350 因原侧 auto 名与我方 `compiler_init_004C6360` 不同而 partial(100%)。`pipeline/compare_pal3.py:587` `_resolve_tail_jump_target` 改为 alias 映射 VA == 原 rel32 目标 VA 时无条件视同目标（即使原侧已有 auto 名）；`tests/test_compiler_init_global.py` 增同址 auto 名用例；match-only retry L1 715→716。
- 头声明残留修复：`data.py` 增 `free_func_addrs`（decomp/注解 free 名→VA），`emit_cpp.py` `_emit_free_functions_header` 以 init body/thunk VA 跳过 `free_func_sigs` 声明，消除 `pal3/src/free_functions.h:316-317` 的 `sub_4C6350/sub_4C6360` 无定义声明；`tests/codegen/test_free_functions_header_location.py` 增按 VA 跳过回归测试；readability placeholder_functions 36→34 恢复。
- 实测（`/home/peng/workspace/batch3_init_loop3.log` EXIT=0）：apply 64.2s / export 295.5s / codegen 526.1s / probe 158.3s / match 96.5s；S2 249/249、errors 0、**L1 716（706→716，+10）**、matched 3866/4190、partial 2899、unmatched 598、link 五桶全 0。`[metric]`：L1 字节 28185、重定位覆盖 5861（20.8%）、隐藏差异 4142；站点值 total=42267 ok=8340 mismatch=0 unresolved=33927。12 个 init 入口全部 `match_L1`；其中 `0x452540`/`0x4792c0` 原已因 free-match (ev_0533) L1，故净增 +10（非预测 +12）。
- 验证：`json.tool` globals/3 structs OK；pytest `test_compiler_init_global + test_tail_jump_l1 + test_gbengine_reloc_sites` 19 passed；`test_free_functions_header_location` 6 passed；readability --check 仅旧基线 `auto_locals +6`、`ida_auto_globals +2`（advisory；后者来自 init 表达式引用 auto-named `flt_*` global，非新架构问题）；completeness CHECK PASS（advisory）。

## 89. 2026-12-24 compiler_init 源级全局初始化 batch4：27 个 float 全局（ev_0552/ev_0553；L1 716→758，+42；S2 249→248）
- 对象：27 个 `float` 目标全局，全部由 `_initterm`（0x556A9A，表 0x580000–0x5809E8）内的 5B thunk → body 动态初始化；thunk 均 `e9 0b 00 00 00`，body 为 11B copy11 或 15B double15/f_mul15。目标/表达式（按形态）：
  - copy11（8）：`g_fPAL3Timer`@0x008ACBEC←`flt_56A650`；`g_fRoleGridScale`@0x00BFDAAC←`flt_56A6CC`；`g_fTileSize`@0x00C116C4←`flt_56AAA0`；`g_fTileScale`@0x00C12B14←`flt_56AAC8`；`g_fDonateValue`@0x00D8F624←`flt_56AC6C`；`g_fSceneScale`@0x017B02EC←`flt_5708AC`；`formal`@0x017A95F8←`flt_56FC90`(1.0f)；`g_fDefaultColumnWidth`@0x00D902F4←`flt_56AD3C`。
  - f_mul15（2）：`g_fRoleMoveSpeedThreshold`@0x00C10D48←`flt_56A984`(12.0f)*`flt_56AA10`(14.0f)；`g_fScriptTimerB`@0x00D8BEF0←`flt_56AB78`*`flt_56AB84`(9.0f)。
  - double15（17）：`g_fRoleAnimFrameTime`@0x00D8BBC0←`flt_56AB08`*2；`g_fUILBFrameTime`@0x00D90060←`flt_56AD1C`*2；`g_fSubItemOffset`@0x00D902F0←`flt_56AD3C`*2；`g_fObjectCameraInitGlobalDEState`@0x00DE4A00←`flt_56B86C`*2；`g_fActorSetDefaultSpeedState`@0x00DE71F8←`flt_56F3BC`*2；`g_fActorSetDefaultRangeState`@0x00DE7480←`flt_56F400`*2；`flt_17A8E68`@0x017A8E68←`flt_56FBB0`*2；`g_fMethodC490State`@0x017AA800←`flt_56FCBC`*2；`flt_17AC568`@0x017AC568←`flt_570028`*2；`g_fCBTimeScale`@0x017ACA78←`flt_57004C`*2；`g_fCBCamParam`@0x017ACE10←`flt_57007C`*2；`flt_17AD598`@0x017AD598←`flt_5705B0`*2；`g_fCUtilInitState`@0x017ADB00←`flt_5705F0`*2；`g_fActorSetDefaultDistState`@0x017B1298←`flt_5708E4`*2；`g_fActorSetDefaultDist2State`@0x017B1548←`flt_5709F0`*2；`g_fActorMethodD390State`@0x017B41E0←`flt_570A20`*2；`g_fParentDataSpstrState`@0x01895038←`flt_570A68`*2。
- 源常量：27 个 `.rdata` const float 新注解（`flt_56A650` 等 27 个；`0x56AA10=14.0f`、`0x56AB84=9.0f`、`0x56FC90=1.0f`，其余 24 个=12.0f）；已有 `flt_56A984=12.0f` 复用。VC6 实验：直接写字面量 `12.0f+12.0f` 会常量折叠进 `.data`、无 `_$E` init；只有读取具名 `extern const float` 才生成同样的 `_$E` 读取序列。
- 归属/证据：74 个 init 入口（batch4 37 个全局 + batch3 6 个）中，37 个 thunk 的 4 字节指针只出现在 `.data` 初始化表 0x580000–0x5809E8（文件偏移 0x180xxx），`.rdata` 0 次、body 地址 0 次、vtable JSON 0 命中。0x43A740 `Comp_Donate::Reset` 实证为 `g_fDonateValue` init body（`a1 6c ac 56 00 a3 24 f6 d8 00 c3` 11B），thunk 0x43A730 仅被 0x580208 表项引用 —— 旧 method 属误归属，不是 vtable 方法。
- 修复：`globals.json` 27 条增 `init`/`init_functions` 并新增 27 条 const float；batch4 从 12 个 struct JSON 删 29 个旧 methods（均 init body/thunk 的误归属；`Comp_Donate.json` 删后 methods 为空，`Comp_Donate.cpp` 不再发射，S2 249→248，仅 `Comp_Donate` 结构体保留 8B，无函数丢失——0x43A740 改由 globals.cpp 发射）。`init_functions.body.size` 由旧方法边界 60 修正为实际 11/15B。
- 代码修复（ev_0553）：`pipeline/compare_pal3.py:451` `_compiler_init_alias` 改为按 thunk reloc 目标 body 成对分配（37 个同形 thunk、27 个同形 body，独立贪心曾使 `_$E166` 指向 `_$E165` 的别名 VA 而 L1 降 partial）；`tests/test_compiler_init_global.py:63` 新增乱序同形对测试。继承 batch3 的 `_resolve_tail_jump_target` 同址别名修复（ev_0551）。
- 实测（主库权威 loop `/home/peng/workspace/batch4_init_loop2.log` EXIT=0）：apply 68.6s / export 293.8s / codegen 576.7s / probe 221.7s / match 114.3s；S2 **248/248**、errors **0**、**L1 758（716→758，+42）**、matched 3888/4212、partial 2881、link 五桶 0；globals.cpp 93 函数 / 80 L1。`[metric]`：L1 字节 28621、重定位覆盖 6131（21.4%）、隐藏差异 4316（15.1%）；站点 total=42317 ok=8390 mismatch=0 unresolved=33927；目标核对 total=42317 ok=406 mismatch=20 unresolved=45 unaligned=40785。20 个 target mismatch 全是符号名差异（原 `sub_403150` vs 我方 `compiler_init_00403150`，同 VA），不是目标地址错。
- 验证：`json.tool` globals/12 structs OK；pytest `test_compiler_init_global + test_tail_jump_l1 + test_gbengine_reloc_sites` = 20 passed；readability --check advisory FAIL：scope change（baseline 的 `Misc/Comp_Donate.cpp` 已不存在）、auto_locals 114691 vs 114685 +6（旧 drift）、ida_auto_globals 5073 vs 4999 +74（27 个新源常量用 IDA auto 名，每名在头声明/定义/init 表达式出现，命名债务待后续正名）、placeholder_functions 32 vs 34（改善）；completeness CHECK PASS（advisory，struct source changed）。只提交语义文件，不提交 data/status 与 pipeline/_logs 缓存。

## 90. 2026-12-24 compiler_init 源级全局初始化 batch5：25 个全局（ev_0554；L1 758→798，+40）
- 对象：25 个 `float` 目标全局、50 个 `_initterm`（0x556A9A，表 0x580000–0x5809E8）回调入口，thunk 均 5B `e9 0b 00 00 00`，body 为 copy11 或 double15。16 个既有标量目标 type→float 并补 init：`g_nGameTime`@0x00bfda04←`flt_56A65C`；`g_fSceneTileSize`@0x00c1109c←`flt_56A984`；`g_fScriptTileSize`@0x00d8bec4←`flt_56AB10`；`g_fScriptTileSize2`@0x00d8c17c←`flt_56AB78`；`g_fMagicConstant`@0x00d90064←`flt_56AD1C`；`g_fMagicAnimSpeed`@0x00de4c94←`flt_56B880`；`g_nCEffectSystemCreateEffecState`@0x00de997c←`g_fCEffectSystemStateInitValue`；`g_fCBTimer`@0x017a9180←`flt_56FBE8`；`dword_17A8E6C`@0x17a8e6c←`flt_56FBB0`；`dword_17AC56C`@0x017ac56c←`flt_570028`；`g_nCCBStageShadowRenderState`@0x017aca7c←`flt_57004C`；`dword_17AD59C`@0x017ad59c←`flt_5705B0`；`g_nCUtilCreateState`@0x017adb04←`flt_5705F0`；`g_nActorSetDefaultFOVState`@0x017b129c←`flt_5708E4`；`g_nActorSetDefaultFOV2State`@0x017b154c←`flt_5709F0`；`g_nParentDataCheckStrState`@0x0189503c←`flt_570A68`。新增 9 个目标（`flt_*` 自动名，命名债务）：`flt_60BDC0`@0x0060bdc0←`flt_56A60C`、`flt_60BDC4`@0x0060bdc4←2×`flt_56A60C`、`flt_8AC5D0`@0x008ac5d0←`flt_56A614`、`flt_8AC5D4`@0x008ac5d4←2×`flt_56A614`、`flt_8AC960`@0x008ac960←`flt_56A61C`、`flt_8AC964`@0x008ac964←2×`flt_56A61C`、`flt_8ACBE8`@0x008acbe8←`flt_56A650`、`flt_C11358`@0x00c11358←`flt_56AA80`、`flt_C1135C`@0x00c1135c←2×`flt_56AA80`。
- 4 个 int/unsigned→float 目标的类型证据：`g_nGameTime` 2 文件/4 处 `*(float *)&`（2 处注释说明 ScriptVM 内 `i / g_nGameTime` 的时间除数）；`dword_C1109C` 15 文件/69 处全 float cast，另 `PalScript.json:1245` 成员 `m_fSceneTileSize@0x734` source 记 `alias g_fTileWidth@0x00c1109c`；`dword_D8BEC4` 7 文件/51 处（35 cast + 16 内联 asm fdiv/fmul 全 float）；`dword_D8C17C` 2 文件/5 处全 cast。另 12 个标量目标无 float cast，仅有 init body/无消费者。2 个非标量目标（`g_StageRoleData` tag struct、`g_nCBCamState` int[24]）已剔除（仅首 4 字节 init，不硬改）。
- 源常量：6 个新 const float（`flt_56A60C`/`flt_56A614`/`flt_56A61C`/`flt_56AA80`/`flt_56B880`/`flt_56FBE8`）均 12.0f；`flt_56A650` 等既有常量复用。VC6 同型实验（batch4 已验）：必须读具名 const float 才生成 `_$E` 读取序列。
- 归属/证据：PE 扫描 batch5 50 个入口，`.rdata` 4 字节指针 0、直接 call/jmp xref 0；37+ 所有 init thunk 只被 `.data` 初始化表 0x580000–0x5809E8 引用（沿用 batch4 实证）；vtable JSON 0 命中。删除 22 个旧误归属 methods：Actor/CCBLineupWindow/CCBStageScene/CCBStageShadow/CEffectSystem/CUtil/GRPinput/Object3D/Parent_Data 共 9 个 struct 文件（名单见 globals/struct diff 与 ev_0554）。GRPinput 5 个（0x402b60–0x402b90 等）也为 init body/thunk 误名。
- 病灶：改 `dword_C1109C`/`dword_D8BEC4`/`dword_D8C17C` type=float 后，IDA 认为 `dword_` 是与地址匹配的自动名，SetType 自动重命名为 `flt_C1109C`/`flt_D8BEC4`/`flt_D8C17C`，decomp/asm 跟随新名；而 globals.json name 仍旧名 ⇒ `globals.cpp` 定义 dword_*、inline asm 引用 flt_D8BEC4 → C2094（ScriptVM.cpp/tagRoleSlot.cpp 两 TU 失败、link 9 符号）。修复：最小改动恢复语义名（`g_fSceneTileSize`/`g_fScriptTileSize`/`g_fScriptTileSize2`，附 name_note 历史证据），并在 `g_fScriptTileSize` 补 `evidence_level:"B-export"`——使其在 merge_globals 带 `_ann_evidence`，绕过 `emit_headers.py` 的 phantom 过滤（0xd8bec4 位于 g_ScriptSystemData 内 0xBAC 成员区），`globals.h:2611` 正常声明 `extern float g_fScriptTileSize`。修后 asm 标签可解析。
- 实测（主库权威 loop `/home/peng/workspace/batch5_init_loop3.log` EXIT=0；前两轮 `batch5_init_loop.log`/`loop2` 因名称漂移 C2094 失败）：apply 69.9s / export 328.5s / codegen 607.9s / probe 158.8s / match 102.9s；S2 **248/248**、errors **0**、**L1 798（758→798，+40）**、matched 3918/4241、link 五桶 0；50 个 batch5 入口全部 `match_L1`；globals.cpp 118 函数/105 L1。`[metric]`：L1 字节 28989、重定位覆盖 6387（22.0%）、隐藏差异 4482（15.5% / 70.2%）；站点 total=42382 ok=8452 mismatch=0 unresolved=33930；目标核对 total=42382 ok=400 mismatch=31 unresolved=45 unaligned=40786（mismatch 为符号名差异待逐条核，非本次 init 失配）。
- 验证：globals/9 structs JSON 合法；`git diff -w --stat` 与非 -w 一致（globals 414 行、9 structs 删除）；pytest `test_compiler_init_global + test_tail_jump_l1 + test_gbengine_reloc_sites` 20 passed；readability --check advisory FAIL：scope change（baseline 的 `Misc/Comp_Donate.cpp` 已无）、auto_locals 114694 vs 114685 +9、ida_auto_globals 5117 vs 4999 +118（batch5 新增 9 目标 + 6 const 的 flt_* 名，命名债务）、placeholder_functions 32/34、pointer_casts −125/scalar_casts −3419（改善）；completeness CHECK PASS（advisory，struct source changed）。证据 **ev_0554（A/resolved）**。

## 91. 2026-12-24 compiler_init 源级全局初始化 batch6：45 个全局（ev_0555；L1 798→888，+90）
- 范围/筛选：全量 catalog 402 对（719 目标）中，未注解且 pattern 为 copy11/double15/f_mul15 的 4 字节目标 227 个；其中 44 个落在已验证尺寸的既有全局结构体内（`g_palScript`、`g_ScriptSystemData`、`g_GameData`、`g_PAL3`、`g_RoleSystemCombat`、`g_SParticleSys`、`g_StageRoleData` 等）被排除，剩余 183 个自由目标；再排除源常量落入既有全局/literal_pool 的 11 个（得 172 个），取 45 个（22 个相邻 double+copy 目标簇 ×2 + 1 个单目标），地址 0x00c12888–0x00dc1b58。
- 目标形态：45 个 `float` 目标，23 个 `.rdata` const float 源（全部 `0x41400000=12.0f`）；copy11 → `init="flt_<src>"`（body 11B），double15 → `init="flt_<src> + flt_<src>"`（body 15B）；thunk 均 5B `e9 0b 00 00 00`。目标命名暂用 `flt_<addr>`（均为 unreferenced、无消费者证据，命名债务记此处）；源常量 naming `flt_<src>`。
- 归属/证据：45 个 thunk 的 4 字节指针仅出现于 `.data` 初始化表（扫描 PE：thunks 45 个命中全在 .data，body 0 个指针，`.rdata`/vtable 0 命中）；45 个目标在 decomp 中 0 引用、无既有 methods/functions 注解、无 globals/literal_pool 键，且未被任何已知尺寸全局/结构体覆盖。新增 `globals.json` 45 目标 + 23 const（68 条），无旧 methods 删除。证据 **ev_0555（A/resolved）**。
- 实测（主库权威 loop `/home/peng/workspace/batch6_init_loop.log` EXIT=0）：apply 65.5s / export 288.9s / codegen 528.1s / probe 164.0s / match 104.4s；S2 **248/248**、errors **0**、**L1 888（798→888，+90）**、matched 4008/4331、link 五桶 0；90 个 init 入口全部 `match_L1`；codegen rc=1 仅旧 compile_regression 232 基线（TOLERATED）。`[metric]`：L1 字节 29801、重定位覆盖 6927（23.2%）、隐藏差异 4797（16.1% / 69.3%）；站点 total=42517 ok=8587 mismatch=0 unresolved=33930；目标核对 total=42517 ok=400 mismatch=31 unresolved=45 unaligned=40786。
- 验证：globals JSON 合法（68 条新增）；`git diff --stat` 与 `git diff -w --stat` 均为 926 插入（无空白噪声）；readability --check advisory FAIL：scope change（baseline `Misc/Comp_Donate.cpp` 缺）、auto_locals 114694 vs 114685 +9、ida_auto_globals 5298 vs 4999 +299（45 目标 + 23 const 的 `flt_*` 名）、placeholder_functions 32/34、pointer_casts −125/scalar_casts −3419；completeness CHECK PASS（advisory，struct source changed）。

## 92. 2026-12-24 compiler_init 源级全局初始化 batch7：45 个全局（ev_0556；L1 888→978，+90）
- 范围/筛选：catalog 剩余自由目标 139 个（已排除已知尺寸全局/结构体覆盖、globals/literal_pool 键、已有 init body/thunk、非 12.0f 源、以及 decomp 中 0 引用的限制）；取按地址排序的前 45 个（0x00bfda00–0x00de577c），27 个 `.rdata` const float 源（其中 18 个新 const，全部 0x41400000=12.0f；9 个复用既有 const）。
- 目标形态：45 个 `float` 目标，copy11 → `flt_<src>`（body 11B），double15 → `flt_<src> + flt_<src>`（body 15B）；thunk 均 5B `e9 0b 00 00 00`；目标/常量暂用 `flt_*` 自动名（decomp 0 引用，命名债务）。`globals.json` 增 45 目标 + 18 const = 63 条（891 行插入，`git diff -w` 同），无旧 methods 删除。
- 归属/证据：每个目标检查无既有 globals/literal_pool 键、不落入任何已知尺寸全局/struct（coverage scan）、无既有全局名/init functions；源常量直接读 PE 验证 12.0f，body 首/尾字节匹配 copy11/double15；45 个 thunk 只被 `.data` 初始化表引用、body 0 指针、`.rdata`/vtable 0 命中，目标在 decomp 0 引用。**ev_0556（A/resolved）**。
- 实测（主库权威 loop `/home/peng/workspace/batch7_init_loop.log` EXIT=0）：apply 70.0s / export 383.5s / codegen 649.3s / probe 185.8s / match 116.4s；S2 **248/248**、errors **0**、**L1 978（888→978，+90）**、matched 4098/4421、link 五桶 0；90 个 init 入口全 `match_L1`；codegen rc1 仅旧 compile_regression 232 基线（TOLERATED）。`[metric]`：L1 字节 30621、重定位覆盖 7467（24.4%）、隐藏差异 5110（16.7% / 68.4%）；站点 total=42652 ok=8722 mismatch=0 unresolved=33930；目标核对 total=42652 ok=400 mismatch=31 unresolved=45 unaligned=40786。
- 验证：globals JSON 合法（63 条新增）；readability --check advisory FAIL：scope change、auto_locals +9、ida_auto_globals 5476 vs 4999 +477（累计 flt_* 命名债务，本轮 +178）；placeholder_functions 32/34、pointer_casts −125/scalar_casts −3419；completeness CHECK PASS（advisory）。

## 93. 2026-12-24 compiler_init 源级全局初始化 batch8：45 个全局（ev_0557；L1 978→1068，+90）
- 范围/筛选：batch7 后剩余 94 个自由 `float` 目标（copy11 48 / double15 46，源值均 12.0f、decomp 0 引用、无既有 globals/literal_pool/已知尺寸全局覆盖）；按地址排序取前 45 个（0x00de5a28–0x017ad878，copy11 23 / double15 22），24 个 `.rdata` 源常量（22 个新 const float，2 个复用，全部 12.0f）。`globals.json` 增 45 目标 + 22 const = 67 条（919 行插入，`git diff -w` 同），无旧 methods 删除。
- 目标形态：45 个 `float` 目标，copy11 → `flt_<src>`（body 11B），double15 → `flt_<src> + flt_<src>`（body 15B）；thunk 均 5B `e9 0b 00 00 00`；目标/常量暂用 `flt_*` 自动名（decomp 0 引用，命名债务）。
- 归属/证据：逐目标检查无既有 globals/literal_pool 键、不落入已知尺寸全局/struct、无既有 methods/functions、无名称冲突；PE 直读 body 首/尾与源值验证 12.0f；45 个 thunk 的 4 字节指针只落在 `.data` 初始化表 0x580000–0x5809E8，body 0 指针、`.rdata`/vtable 0 命中。**ev_0557（A/resolved）**。
- 实测（主库权威 loop `/home/peng/workspace/batch8_init_loop2.log` EXIT=0）：apply 66.9s / export 290.3s / codegen 523.0s / probe 157.2s / match 97.5s；S2 **248/248**、errors **0**、**L1 1068（978→1068，+90）**、matched 4188/4511、link 五桶 0；90 个 init 入口全 `match_L1`；codegen rc1 仅旧 compile_regression 232 基线（TOLERATED）。`[metric]`：L1 字节 31429、重定位覆盖 8007（25.5%）、隐藏差异 5439（17.3% / 67.9%）；站点 total=42787 ok=8857 mismatch=0 unresolved=33930；目标核对 total=42787 ok=400 mismatch=33 unresolved=45 unaligned=40786。
- 验证：globals JSON 合法（67 条新增）；readability --check advisory FAIL：scope change（baseline `Misc/Comp_Donate.cpp` 缺）、auto_locals 114694 vs 114685 +9、ida_auto_globals 5655 vs 4999 +656（batch8 新增 45 目标 + 22 const 的 `flt_*` 名，命名债务 +179）、placeholder_functions 28 vs 34（改善）、pointer_casts −125/scalar_casts −3419；completeness CHECK PASS（advisory，struct source changed）。

## 94. 2026-12-24 compiler_init 源级全局初始化 batch9：49 个全局（ev_0558；L1 1068→1166，+98）
- 范围/筛选：batch8 后剩余 49 个自由 `float` 目标（0x17ad87c–0x18952fc；copy11 25 / double15 24），26 个 `.rdata` const float 源（23 个新 const float，3 个复用，全部 12.0f）；`globals.json` 增 49 目标 + 23 const = 72 条（994 行插入，`git diff -w` 同），无旧 methods 删除。
- 目标形态：49 个 `float` 目标，copy11 → `flt_<src>`（body 11B），double15 → `flt_<src> + flt_<src>`（body 15B）；thunk 均 5B `e9 0b 00 00 00`；目标/常量暂用 `flt_*` 自动名（49 目标 decomp 0 引用，命名债务）。
- 归属/证据：逐目标检查无既有 globals/literal_pool 键、不落入已知尺寸全局/struct（327 个大于 4 字节的全局范围扫描覆盖 0）、无既有 methods/functions、无名称冲突；PE 直读 body 首/尾与源值验证 12.0f；49 个 thunk 的 4 字节指针只落在 `.data` 初始化表 0x580000–0x5809E8，body 0 指针、`.rdata`/vtable 0 命中；98 个入口此前无 match_L1。**ev_0558（A/resolved）**。
- 实测（主库权威 loop `/home/peng/workspace/batch9_init_loop.log` EXIT=0）：apply 65.2s / export 311.8s / codegen 530.0s / probe 156.9s / match 95.9s；S2 **248/248**、errors **0**、**L1 1166（1068→1166，+98）**、matched 4286/4609、link 五桶 0；98 个 init 入口全 `match_L1`；codegen rc1 仅旧 compile_regression 232 基线（TOLERATED）。`[metric]`：L1 字节 32309、重定位覆盖 8595（26.6%）、隐藏差异 5827（18.0% / 67.8%）；站点 total=42934 ok=9004 mismatch=0 unresolved=33930；目标核对 total=42934 ok=400 mismatch=33 unresolved=45 unaligned=40786。
- 验证：globals JSON 合法（72 条新增）；readability --check advisory FAIL：scope change（baseline `Misc/Comp_Donate.cpp` 缺）、auto_locals 114694 vs 114685 +9、ida_auto_globals 5849 vs 4999 +850（batch9 新增 49 目标 + 23 const 的 `flt_*` 名，命名债务 +194）、placeholder_functions 27 vs 34（改善）、pointer_casts −125/scalar_casts −3419；completeness CHECK PASS（advisory，struct source changed）。

## 95. 2026-12-24 compiler_init 源级全局初始化 batch10：60 个 int[4] 数组（ev_0559/ev_0560；L1 1166→1286，+120）
- 范围/筛选：`arr4_57` 96 对初筛后 67 对（4 个连续 int 目标，无既有 globals/decomp 引用，thunk 指针均在 `.data` 初始化表 0x580000–0x5809E8）；4 个目标建为一个 `int[4]` 全局，源为 96 个 `.rdata` const int 中的 88 个（最终），以 `define_after_init` 使 globals.cpp 的目标 init 排在 const 定义之前（VC6 forward extern 顺序实验证实可复现 57/59B 交错 load/add/store 序列）。
- **成员/vtable 审计与排除（ev_0560）**：67 对逐一扫描后，5 对与已知结构体成员区间重叠：4 对精确落在 `tagStageRoleData` 的 `m_nLoadLinkerParams`(0x1c)、`m_nSetAliveParams`(0x2c)、`m_nSetVisibleParams`(0x3c)、`m_nOnChangeActionParams`(0x4c) 四个 int[4] 成员；`arr_17AACD8` 跨 `RoleSystem::m_vTargetRotation`@0x21f4。另 2 对 `arr_17ABC6C`(0x0c)/`arr_17ABCBC`(0x5c) 位于 `tagStageRoleData` 内、与上述四个数组同型且无已知成员定义，按未注解成员候选保守剔除。共排除 7 对及 8 个随之孤立的源 const（0x56FF88–0x56FFA4），保留 60 对/120 入口、88 const。67 对全部 thunk 指针只出现在 `.data` 初始化表、`.rdata` 0、vtable JSON 0 命中；无真实方法误标。
- 实现：`globals.json` 增 60 个 `int[4]` 目标（51 个 57B body + 9 个 59B body，均含 init_functions body/thunk）+ 88 个 `const int` 源（`define_after_init:true`），共 148 条/1784 行插入，`git diff -w` 同；`pipeline/gen/stages/emit_headers.py` 的 `generate_globals_cpp` 按 `define_after_init` 分区排序，`tests/test_emit_globals_late_defs.py` 验证目标 init 早于源 const 定义。
- 实测（主库权威 loop `/home/peng/workspace/batch10_init_loop2.log` EXIT=0）：apply 71.6s / export 335.4s / codegen 611.8s / probe 189.5s / match 117.5s；S2 **248/248**、errors **0**、**L1 1286（1166→1286，+120）**、matched 4404/4727、link 五桶 0；120 个 init 入口全部 `match_L1`；codegen rc1 仅旧 compile_regression 232 基线（TOLERATED）。`[metric]`：L1 字节 36047、重定位覆盖 10755（29.8%）、隐藏差异 7483（20.8%/69.6%）；站点 total=43466 ok=9541 mismatch=0 unresolved=33925；目标核对 total=43466 ok=402 mismatch=37 unresolved=45 unaligned=40778。
- 验证：globals JSON 合法；`pytest tests/test_emit_globals_late_defs.py tests/test_compiler_init_global.py tests/test_tail_jump_l1.py tests/test_gbengine_reloc_sites.py` = 21 passed；readability --check advisory FAIL：scope change（baseline 缺 `Misc/Comp_Donate.cpp`）、auto_locals 114694 vs 114685 +9、hex_additions 241 vs 1 +240（60 个数组 init 的 4 个 imm）、ida_auto_globals 6265 vs 4999 +1266（batch10 +416 命名债务）、placeholder_functions 27 vs 34（改善）、pointer_casts −149/scalar_casts −3419；completeness CHECK PASS（advisory，struct source changed）。
- 证据：**ev_0559（A/resolved）** 修正为最终 60 对/120 入口、L1 +120；**ev_0560（A/resolved）** 记录 67→60 的成员重叠审计与排除。

## 96. 2026-12-24 nullsub 调用剥离 fail-closed 收紧（ev_0561；L1 1286 不变；nullsub_allowlist_loop.log）
- 病灶：`pipeline/gen/stages/emit_cpp.py` 的 `_strip_nullsub_calls` 此前按正则剥离所有未限定 `nullsub_<数字>` 调用与 `atexit(nullsub_N)`，无法证明被剥离的名字确实是空折叠体；生成树此前无残留是剥离规则本身造成的循环论证。直接退役剥离规则（2026-12-24 `nullsub_retire_loop.log`）导致 probe 链接 88 个未解析 `?nullsub_N@@YAXZZ`（96 站点）——这些名字在原始二进制中实存，不能静默空定义。
- 证据（ev_0561，A）：IDB（idalib 只读查询 2026-12-24）中 95 个 `nullsub_*` 函数均为纯 ret 桩：93 个单字节 `c3`，`nullsub_2` 为 `c2 08 00`（ret 8），`nullsub_99` 为 `c2 00 00`（ret 0），无其他指令；生成树引用的 88 个名字全部属于该集合。`nullsub_11` 已被语义命名为 `CEffGroupNode::nullsub`（ret 4 真方法），不在白名单内。
- 修复（fail-closed）：`emit_cpp.py` 增加 `_VERIFIED_NULLSUB_NAMES`（95 名）白名单；仅白名单内名字按原逻辑剥离（保留实参求值），未知数字名与未知 `atexit(nullsub_N)` 原样保留，交由编译/链接显式暴露；`_NULLSUB_CALL_RE`/`_ATEXIT_NULLSUB_RE` 改为捕获数字名并由回调/分支检查白名单；未验证名字 skip 时继续扫描其参数中的嵌套调用。`tests/test_nullsub_strip.py` 增 `test_unverified_numeric_nullsub_kept`（`nullsub_124` 调用/atexit、`nullsub_1` 保留）；相关 8 个测试文件 40 passed。
- 独立复核（review-nullsub-allowlist）PASS：白名单恰 95、无重复；与 func_bounds 的 96 个 `nullsub_\d+` 差集仅 `nullsub_11`（真方法）；生成树 88 个引用名 ⊆ 白名单；未验证名字保留且无其他按名剥离/空体合成路径；3 个测试文件 15 passed。非阻塞残余（既有行为、当前生成树未命中）：`std::atexit(nullsub_N)` 正则可误改写、嵌套已验证 nullsub 参数不递归剥离、行首 decl 启发式对 `return/else/case` 前缀保守保留调用（均安全方向/走链接或编译报错）。
- 实测（主库权威 loop `/home/peng/workspace/nullsub_allowlist_loop.log` EXIT=0）：apply 84.3s / export 354.8s / codegen 576.7s / probe 183.8s / match 106.7s；S2 **248/248**、errors **0**、**L1 1286（不变）**、matched 4404/4727、link 五桶 0；codegen rc1 仅旧 compile_regression 232 基线（TOLERATED）。证据 ev_0561 已 resolve。

## 97. 2026-12-24 compiler_init 剩余 10 个 partial body 根因审计（只读；ev_0562 A/resolved）
- 对象（均为 `free_functions.cpp` 内剩余 init body，thunk 为 5B 且已 `match_L1`）：`0x4db2c0`/`0x4db360`（目标 0x17a8e74–0x17a8ea0，4×int）、`0x509080`（0x17abc60 float）、`0x5090a0`/`0x509140`/`0x509190`/`0x5091e0`/`0x509230`（`tagStageRoleData` 成员 int[4] 区）、`0x511ca0`/`0x512420`（0x17ac584 或 g_nCBRolePos[12..15]）。10 个 body 原长度 15/57/59B，当前 partial 29.8–33.3%。
- 共同根因：Hex-Rays 把 `.rdata` 常量表读取折叠成立即数，`decompiled_c` 只含结果常量（如 0x4db2c0 写 119/314/510/707，0x509080 写 `12.0 + 12.0`），而 `data_refs` 仍记录原常量地址（0x56fbb8..c4、0x56ff84、0x57003c..48 等）；原始指令为运行时 `mov reg,[const]; add reg,delta; mov [target],reg`（0x509080 为 `fld [0x56ff84]; fadd st,st; fstp [0x17abc60]`）。生成源码无表 load/add，字节必然不匹配。
- 归属/边界：目标落在 `tagStageRoleData` 等已知结构体成员或其他数组内；即便重建表达式也不能作为独立全局 init（run-time 写结构成员），且 `annotation` 不能改写 `decompiled_c`，需 codegen 新的 init-expression rewrite 机制才能修。10 个 thunk 与目标存储指令本身均 L1。结论：非 annotation 层可低风险修复，暂保留 partial，不投入；后续若重建 codegen 源级初始化重写再处理。

## 98. 2026-12-24 gbTexture 头布局修正与 UISceneMap::GetSceneInfo 单字节修复（ev_0563 A/resolved）
- 病灶：`include/gbengine/gbTexture.h` 的 `gbTexture` 类比 `data/annotations/structs/gbTexture.json`（binary_size 84=0x54）大 44 字节：派生类重复声明了 `unsigned int NameCrc32`（基类 `gbResource` 已有 +0x0c 的同名字段），并多出 `char _todo_28[40]`（与 `InFmt@0x24..0x50` 重叠，编译器实际排在其后）；生成 sizeof(gbTexture)=128（0x80）。
- 二进制证据：`UISceneMap::GetSceneInfo` 0x523e60 原始 `mov eax,[ecx+0x6cc]; add eax,0x7be2c; ret`，其中 0x7be2c=6040*84+0x4c；生成 `add eax,0xbcc4c`（=6040*128+0x4c）。`gbTexture_D3D` 的 pTex/pDS/m_ImgFormat 也随基类尺寸落在 0x80/0x84/0x88，而非注解 0x54/0x58/0x5c。
- 修复：删除 `include/gbengine/gbTexture.h` 的 `_todo_28[40]` 与派生重复 `NameCrc32`，注释改为 ASCII（中文行尾曾触发 apply 的 DBCS-SPLICE 毒行检查）。语义 diff 仅此头文件；生成源码 `pal3/src/Misc/UISceneMap.cpp:222` 文本不变，但编译后的偏移恢复 0x7be2c。
- 实测（主库权威 loop `/home/peng/workspace/gbtexture_layout_loop.log`）：apply 63.7s / export 299.0s / codegen 540.0s / probe 187.0s / match 114.7s；S2 248/248、errors 0、L1 1286→1287（+1）、matched 4404/4727、partial 2868、unmatched 595、link 五桶 0；codegen rc1 仅旧 compile_regression 232/248（TOLERATED）；loop 退出 1 仅因期望 L1 仍为 1286。`[metric]` L1 字节 36059 / reloc covered 10755(29.8%) / hidden 7483(20.8%)；站点 ok 9536 mismatch 0 unresolved 33931；目标 ok 402 mismatch 37 unresolved 45 unaligned 40779。readability advisory FAIL 与 batch10 同源（scope change、auto_locals +9、hex_additions +240、ida_auto_globals +1266），completeness PASS。

## 99. 2026-12-24 gbActorMgr 头补齐（ev_0564 A/resolved；L1 1287 不变；gbactormgr_layout_loop.log）
- 病灶：`include/gbengine/gbActorMgr.h` 只有方法、无数据成员，header sizeof=1；`data/annotations/structs/gbActorMgr.json` binary_size=12（0x0C）、成员 `0x0 AllActorDef gbResManager`。`PAL3::InitGFX`（0x404ff0）decomp 明确 `operator new(0xCu)` 后调用 `gbActorMgr::gbActorMgr(v1, gfxMgr)`，12B 为直接二进制证据；`include/gbengine/gbResManager.h` 布局为 array(0)/capacity(4)/count(8)=12。
- 修复：`include/gbengine/gbActorMgr.h` 引入 `gbengine/gbResManager.h` 并补 `gbResManager AllActorDef; // +0x0: actor resource manager, sizeof(gbActorMgr)=12 (PAL3::InitGFX operator new(0xCu))`；不修改 annotation JSON。头布局扫描差异类 16→15（`gbActorMgr` 已消失）。
- 实测（主库权威 loop `/home/peng/workspace/gbactormgr_layout_loop.log` EXIT=0）：apply 62.5s / export 298.1s / codegen 556.2s / probe 177.6s / match 97.2s；S2 **248/248**、errors **0**、**L1 1287（不变）**、matched 4404/4727、link 五桶 0；codegen rc1 仅旧 compile_regression 232 基线（TOLERATED）。`[metric]` L1 字节 36059 / reloc covered 10755(29.8%) / hidden 7483(20.8%)；站点 ok 9543 mismatch 0 unresolved 33924；目标 ok 402 mismatch 37 unresolved 45 unaligned 40779。readability advisory FAIL 与 gbTexture 前同源（scope change、auto_locals +9、hex_additions +240、ida_auto_globals +1266，无新回归），completeness PASS。证据 **ev_0564（A/resolved）**。

## 100. 2026-12-24 CCBStageCam::Update 返回型 BOOL→bool（ev_0565 A/resolved；L1 1287→1288；ccbstagecam_update_loop.log）
- 病灶：`data/annotations/structs/CCBStageCam.json` 的 `0x005054e0 Update` 的 `sig_model.return` 为 `BOOL`（int），生成 `mov eax,1`；原始体 8B `e8 2b ff ff ff b0 01 c3` 为 `call Create; mov al,1; ret`（call 内部目标 0x505410，rel32=-0xd5），返回寄存器为 al。`s4_diff_detail` 记 size 8、compiled_len 8（true 10）、n_diff 2（byte5 与 byte7）。
- 依据：VC6 实证 `return 1` 在 `bool/char/unsigned char` 返回型生成 `b0 01 c3`，在 `BOOL/int` 生成 `b8 01 00 00 00 c3`；本函数非虚（CCBStageCam vtable 0x56fd78 仅 dtor），bases=RoleCamera（无 Update；RoleCamera 基 gbCamera），旧 `UIWnd::Update` 链统一属跨族误挂；唯一调用 `pal3/src/Combat/CCBStage.cpp:1631` 仅 truthiness；改 `bool` 对所有消费点 ABI 兼容。
- 修复：`CCBStageCam.json` 0x005054e0 `sig_model.return` BOOL→bool，`name_note` 追加 20261224 证据与跨族修正说明；未增删参数/归属/vtable。生成 `CCBStageCam.cpp:2188`、`CCBStageCam.h:57` 为 `bool Update()`；该函数由 partial 75% 变为 match_L1。
- 实测（主库权威 loop `/home/peng/workspace/ccbstagecam_update_loop.log`）：apply 63.5s / export 298.5s / codegen 535.9s / probe 163.7s / match 99.6s；S2 248/248、errors 0、L1 1287→1288（+1）、matched 4404/4727、link 五桶 0；codegen rc1 仅旧 compile_regression 232/248（TOLERATED）；loop 退出 1 仅因期望 L1 仍为 1287。`[metric]` L1 字节 36067 / reloc covered 10759(29.8%) / hidden 7487(20.8%)；站点 ok 9543 mismatch 0 unresolved 33924；目标 ok 403 mismatch 37 unresolved 45 unaligned 40778。readability advisory 无新回归（scope change、auto_locals +9、hex_additions +240、ida_auto_globals +1266），completeness PASS。证据 **ev_0565（A/resolved）**。

## 101. 2026-12-24 PAL_GDB::GDB_LoadFile 返回型 bool→int（ev_0566 A/resolved；L1 1288→1289；gdb_loadfile_loop.log）
- 病灶：`data/annotations/structs/PAL_GDB.json` 0x00479040 `GDB_LoadFile` 的 `sig_model.return=bool`（source=pdb_ret，unverified），生成 bool 归一化/短返回；原始体 0x479040 7B `8b 81 84 00 00 00 c3` = `mov eax,[ecx+0x84]; ret`，直接返回 `m_head.RoleNum` 完整 int；唯一调用 `PAL_GDB::RefreshPartyDialog` 0x4e5b20 原先以 `LOBYTE(v4)` 接收后作计数（修复后生成 `File = (int)(unsigned long)(...GDB_LoadFile())`）。
- 修复：`PAL_GDB.json` 0x00479040 `sig_model.return` bool→int，新增 name_note 记原体/调用点证据；未改参数/归属/vtable。生成 `PAL_GDB.cpp:253` / `PAL_GDB.h:30` 为 `int GDB_LoadFile()`；函数由 partial 100% 变为 match_L1。
- 实测（主库权威 loop `/home/peng/workspace/gdb_loadfile_loop.log`）：apply 74.4s / export 363.5s / codegen 541.1s / probe 172.5s / match 102.3s；S2 248/248、errors 0、L1 1288→1289（+1）、matched 4404/4727、link 五桶 0；codegen rc1 仅旧 compile_regression 232/248（TOLERATED）；loop 退出 1 仅因期望 L1 仍为 1288。`[metric]` L1 字节 36074 / reloc covered 10759(29.8%) / hidden 7487(20.8%)；站点 ok 9546 mismatch 0 unresolved 33922；目标 ok 403 mismatch 37 unresolved 45 unaligned 40779。readability advisory 同前，completeness PASS。证据 **ev_0566（A/resolved）**。

## 102. 2026-12-24 CCBControlWindow::KeyPressed 返回型 void→int（ev_0567 A/resolved；L1 1289→1290；keypressed_loop.log）
- 病灶：`data/annotations/structs/CCBControlWindow.json` 0x0051ac30 `KeyPressed` sig_model.return=void（source=pdb_ret, unverified），Hex-Rays 因返回 void 输出空体，生成仅 `ret`（compiled_hex c3）；原始 0x0051ac30 4B `8b 41 7c c3` = `mov eax,[ecx+0x7c]; ret`，返回 `m_nCurCtrlIndex`（CCBControlWindow known_members +0x7c, A 级证据 0x51ac02 写/m_CurCtrl 索引）。唯一调用 `CCBRoleState::HandleMagicMenu` 使用返回 v6 作 `*(v5+44)`；非虚 QAE（无 vtable 槽）。
- 修复：0x0051ac30 sig_model.return void→int + name_note 追加 ev_0567 字节/调用点/VC6 返回型实验证据；未改参数/归属/vtable。生成 `CCBControlWindow.cpp:166` `int CCBControlWindow::KeyPressed()` / `.h:47`；函数由 partial 变为 match_L1。
- 实测（主库权威 loop `/home/peng/workspace/keypressed_loop.log`）：apply 65.2s / export 311.6s / codegen 533.6s / probe 160.5s / match 115.0s；S2 248/248、errors 0、L1 1289→1290（+1）、matched 4404/4727、link 五桶 0；codegen rc1 仅旧 compile_regression 232（TOLERATED）；loop 退出1仅因期望 L1 仍为1289。`[metric]` L1 字节 36078 / reloc covered 10759(29.8%) / hidden 7487(20.8%)；站点 ok 9545 mismatch 0 unresolved 33923；目标 ok 403 mismatch 37 unresolved 45 unaligned 40779。readability/completeness 同前（advisory scope/auto/hex/ida_auto 旧 drift；completeness PASS）。证据 **ev_0567（A/resolved）**。

## 103. 2026-12-24 CEffGroupNode::nullsub 返回型 int→void（ev_0568 A/resolved；L1 1290→1291；ceffgroup_nullsub_loop.log）
- 病灶：`data/annotations/structs/CEffGroupNode.json` 0x004b7f70 `nullsub(int)` sig_model.return=int（name_note 按 PDB/IDIOM 保留 int），原始 0x4b7f70 3B `c2 04 00`=ret 4（eax 未设）；生成 `push ecx; mov eax,[esp+4]; pop ecx; ret 4`（comp_hex 518b44…）。CEffGroupNode vtable 0x56f3c0 slot1=nullsub，bases PAL3VisNode（无 nullsub），无派生类；0x56f4b0 等表也共享该地址。
- 修复：sig_model.return int→void，更新 name_note 记录原 3B/空体/eax 未设证据（ev_0568）；未改参数/归属。生成 `CEffGroupNode.cpp:35` `void CEffGroupNode::nullsub(int nVal)` / `.h:18` `virtual void nullsub(int); // slot1 0x004b7f70`；函数由 partial 变 match_L1。
- 实测（`/home/peng/workspace/ceffgroup_nullsub_loop.log`）：apply 69.5s / export 329.0s / codegen 585.9s / probe 184.3s / match 101.3s；S2 248/248、errors 0、L1 1290→1291（+1）、matched 4404/4727、link 五桶 0；codegen rc1 仅旧 compile_regression 232（TOLERATED）；loop 退出1仅因期望 L1 仍为1290。`[metric]` L1 字节 36081 / reloc covered 10759(29.8%) / hidden 7487(20.8%)；站点 ok 9545 mismatch 0 unresolved 33923；目标 ok 403 mismatch 37 unresolved 45 unaligned 40779。readability/completeness 同前，completeness PASS。证据 **ev_0568（A/resolved）**。

## 104. 2026-12-24 PalScriptWaitObj::GetType / UICaption::OnEvent 返回型 void→int（ev_0569 A/resolved；L1 1291→1293；gettype_onevent_loop.log）
- 病灶：`PalScriptWaitObj.json` 0x0044ab00 `GetType` 与 `UICaption.json` 0x004503c0 `OnEvent` 的 `sig_model.return` 为 `void`，Hex-Rays 输出空体、生成仅 `ret`；原始分别为 4B `8b 41 f4 c3`（mov eax,[ecx-0xc]; ret）与 `8b 41 f0 c3`（mov eax,[ecx-0x10]; ret）。
- 依据：`GetType` 为 PSWO vtable 0x56afa4 slot1 共享函数（UIEmote 副表 0x56b044 同址）、`OnEvent` 无虚槽/无直调；两者无派生重写，原体返回 `eax` 负偏移值，改 `return int` 恢复生成体 `return (int)this[-2].m_needscriptdel;` / `return this[-1].m_numline;`。未改参数/归属/vtable。
- 实测（主库权威 loop `/home/peng/workspace/gettype_onevent_loop.log`）：apply 70.4s / export 326.7s / codegen 872.9s / probe 184.7s / match 108.6s；S2 248/248、errors 0、L1 1291→1293（+2）、matched 4404/4727、link 五桶 0；codegen rc1 仅旧 compile_regression 232/248（TOLERATED）；loop 退出 1 仅因期望 L1 仍为 1291。`[metric]` L1 字节 36089 / reloc covered 10759(29.8%) / hidden 7487(20.7%)；站点 total=43468 ok=9545 mismatch=0 unresolved=33923；目标 ok=403 mismatch=37 unresolved=45 unaligned=40779。生成 `PalScriptWaitObj.cpp:9` / `.h:22`、`UICaption.cpp:301` / `.h:27`。readability/completeness 同前（completeness PASS）。证据 **ev_0569（A/resolved）**。

## 105. 2026-12-24 RenderTargetNode 补 PAL3VisNode 基类（ev_0570 A/resolved；L1 1293→1294；rendertargetnode_base_loop2.log）
- 病灶：`RenderTargetNode` 原注解 `bases=None`、`binary_size=96`、以 `_tail_000 char[88]@0` 占位并把 `0x58` 误名 `m_nParticleGroupIndex`；原始 ctor 0x4bd830 调用 `PAL3VisNode` ctor 0x4b6f70、写自身 vptr 0x56f4b0、清零 `this+0x5c`，dtor 0x4bd870 尾跳 `PAL3VisNode` complete dtor 0x4b6fb0；vtable 0x56f4b0 与 PAL3VisNode vtable 0x56f37c 共享多槽；`Stop`/`SetPathMode`/`UpdateParticleEffect` 原始访问 `[this+0x58]`，即基类 `PAL3VisNode::m_nState@0x58`（证据 ev_0570）。96 = 基类 92 + own `m_pParticleEffect@0x5c`。
- 修复：`data/annotations/structs/RenderTargetNode.json` 增加 `base_size:92`、`bases:[{name:"PAL3VisNode",offset:0}]`；删除 `0x0 _tail_000` 与 `0x58 m_nParticleGroupIndex`，保留 `0x5c m_pParticleEffect`；`members_note` 记录继承证据。C11 基类裁决写入 `data/status/bases_adjudications.json`（RenderTargetNode→PAL3VisNode，ctor/dtor/vtable 证据+ev_0570）；N13a 旧语料 4 处 `m_nParticleGroupIndex` 引用以临时 `data/status/n13a_waivers.json` 条目过渡，loop2 apply/export 重建语料后删除该 waiver，`pipeline/cli.py check` EXIT0；waiver 不进入提交。
- 实测（主库权威 loop `/home/peng/workspace/rendertargetnode_base_loop2.log` EXIT1，仅期望 L1 1293）：apply rc0 70.4s / export rc0 312.7s / codegen rc1 627.1s（仅旧 compile_regression 232/248，TOLERATED）/ probe rc0 181.8s / match rc0 104.9s；S2 **248/248**、errors **0**、**L1 1293→1294（+1）**、matched 4404/4727、link 五桶 0；`[metric]` L1 字节 36100 / 重定位覆盖 10767(29.8%) / 隐藏差异 7494(20.8%)；站点 total=43470 ok=9545 mismatch=0 unresolved=33925；目标 ok=404 mismatch=37 unresolved=46 unaligned=40779。新增 L1 为 dtor `RenderTargetNode::~RenderTargetNode` 0x4bd870；ctor 及其余方法仍 partial（ctor 仍有额外 `mov eax,esi` 等差异）。`audit_type_layout --only RenderTargetNode` 0 冲突。证据 **ev_0570（A/resolved）**。

## 106. 2026-12-24 ctor 冗余显式基构造调用清理（ev_0571 A/resolved；L1 1294→1301；base_ctor_loop.log）
- 病灶：`pipeline/gen/stages/stage3_cleanup.py:2078` 曾假设 Hex-Rays 的 `this->Base::Base();` 在 MSVC6 只是方法调用；实测不成立——当生成头已声明 `class D : public B` 时，MSVC 仍隐式调用 B::B()，代码中的显式调用再产生第二次基构造（`/tmp/vc6_basecall` 的 `D::D(){ this->B::B(); y=2; }` 生成两次 `call ??0B` 并多 SEH 帧）。此前的 `RenderTargetNode` ctor 即因显式 `this->PAL3VisNode::PAL3VisNode();` 多出一次构造而不匹配。
- 修复：`pipeline/gen/stages/transform.py` 的 `TransformContext` 新增 `base_names`，`make_context` 经 `annotation_view.base_names(struct_by_class(...))` 取直接基类（单读点）；`stage3_cleanup.py` 新增 `_remove_redundant_base_ctor_calls`，仅在 ctor（`ctx.is_ctor`）删除独立整行、零参、直接基类的 `this->Base::Base();`；有参调用、非直接基类、非 ctor 保留。`pipeline/gen/test_pipeline.py` 新增两用例（删除 + 有参/非 ctor 保留）。
- 验证：`pytest pipeline/gen/test_pipeline.py::TestStage3Cleanup` 11 passed；相关套件另有 2 个既有快照失败（VftableFallback、PackedInlineSize）和 annotation guard 的既有 stage5 `_project_root` 配额失败（本次未改 stage5）。`/tmp/test_rtn.cpp` 手动编译 25B 与原始 `RenderTargetNode` ctor 形状一致（call/vptr 仅 reloc）。
- 实测（主库权威 loop `/home/peng/workspace/base_ctor_loop.log` EXIT1 仅期望 L1 1294）：apply 65.8s / export 305.3s / codegen 543.1s（rc1 仅旧 compile_regression 232/248 TOLERATED）/ probe 167.9s / match 99.2s；S2 **248/248**、errors **0**、**L1 1294→1301（+7）**、matched 4404/4727、link 五桶0；`[metric]` L1 字节 36364 / 重定位覆盖 10843(29.8%) / 隐藏差异 7540(20.7%)；站点 total=43431 ok=9546 mismatch=0 unresolved=33885；目标 ok=414 mismatch=37 unresolved=53 unaligned=40721。新增 7 个 L1 ctor：`CCBUI::CCBUI(int)`、`PAL3VisNode::PAL3VisNode`、`RenderTargetNode::RenderTargetNode`、`UI3DCtrl::UI3DCtrl`、`UIFrameWnd::UIFrameWnd`、`TextureLib::TextureLib`、`UIListBox::UIListBox`；其余 27 个同类 ctor 仍有其它差异。证据 **ev_0571（A/resolved）**。

## 107. 2026-12-24 CScreenModeNode 尺寸 0x80 与 skybox 字段补全（ev_0572 A/resolved；L1 1301 不变；cscreenmode_layout_loop.log）
- 病灶：`CScreenModeNode.json` 原 `binary_size=88(0x58)`、`base_size=88`、`known_members={}`；原 ctor 0x53d3a0 写 +0x58..+0x7c（`rep stosd` 清 6 dword @+0x58、+0x70/74/78/+0x7c 清零），`InitSkyBox` 0x53d460 访问 +0x58..+0x7c，decomp 因尺寸 88 误生成 `this[1]` 访问；`RenderActorGeometry` 同样走 `this[1]`，编译长度仅 960 vs 原 1270。
- 证据：`GetSkyBoxNode` 0x53dad0 构造全局 `stru_17B3ED8`@0x017B3ED8，下一全局 `g_bSkyBoxNodeInitialized`@0x017B3F58，间距 **0x80** ⇒ 对象真实尺寸 128。`InitSkyBox` A 级 name_note：+0x58..0x6c 六张 skybox `gbTexture*`、+0x70/+0x74/+0x78 写 0x450ca000(2250.0f)、+0x7c `gbRenderEffect*`（NewRenderEffect 0x56a590）；ctor 清零这些字段。
- 修复：`CScreenModeNode.json` `binary_size` 88→128；known_members 加 `0x58 m_pSkyBoxTexture gbTexture *[6]`、`0x70 m_fSkyBoxSize float[3]`、`0x7c m_pSkyBoxEffect gbRenderEffect *`（source 记边界+InitSkyBox+ctor 证据）；bases/base_size 88 保留。`pipeline/cli.py check` EXIT0；`audit_type_layout` 无冲突。
- 实测（主库权威 loop `/home/peng/workspace/cscreenmode_layout_loop.log` EXIT0）：apply 63.3s / export 298.5s / codegen 534.8s（rc1 仅旧 compile_regression 232/248 TOLERATED）/ probe 167.0s / match 100.9s；S2 **248/248**、errors **0**、**L1 1301（不变）**、matched 4404/4727、link 五桶0；`[metric]` L1 字节 36364 / reloc covered 10843(29.8%) / hidden 7540(20.7%)；站点 total=43452 ok=9546 mismatch=0 unresolved=33906；目标 ok=414 mismatch=37 unresolved=53 unaligned=40742。语义改善：ctor n_diff 29→14；`RenderActorGeometry` compiled_len 960→1270（全长匹配，生成字段访问，n_diff 因代码补齐变大 867→1077）；`InitSkyBox` n_diff 168→177（语义化但寄存器调度变化，L1 未增）。证据 **ev_0572（A/resolved）**。

## 108. 2026-12-25 Actor::IsAlwaysVisible 返回型 void→int（ev_0573 A/resolved；L1 1301→1302；actor_isalwaysvisible_loop.log）
- 病灶：`data/annotations/structs/Actor.json` 0x4b73e0 `IsAlwaysVisible(int)` 的 `sig_model.return=void`，Hex-Rays 输出空体，生成仅 `ret 4`；原始 8B `b8 01 00 00 00 c2 04 00` = `mov eax,1; ret 4`，明确返回 int/BOOL 常量 1。VC6 `int` 返回常量 1 生成同形（`bool` 会生成 `mov al,1`，不匹配）。
- 修复：`Actor.json` 0x4b73e0 `sig_model.return` void→int，补 name_note 记原体/VC6/无派生覆盖（Actor 仅此一处 IsAlwaysVisible 名称，vtables 已 retired）；生成 `Actor.cpp` 返回 1。未改参数/cc/归属。
- 实测（主库权威 loop `/home/peng/workspace/actor_isalwaysvisible_loop.log` EXIT1 仅期望 L1 1301）：apply 66.4s / export 301.5s / codegen 540.5s（rc1 仅旧 compile_regression 232/248 TOLERATED）/ probe 165.4s / match 98.2s；S2 **248/248**、errors **0**、**L1 1301→1302（+1）**、matched 4404/4727、link 五桶0；`[metric]` L1 字节 36372 / reloc covered 10843(29.8%) / hidden 7540(20.7%)；站点 total=43452 ok=9546 mismatch=0 unresolved=33906；目标 ok=414 mismatch=37 unresolved=53 unaligned=40742。证据 **ev_0573（A/resolved）**。

## 109. 2026-12-25 CCBStageScene::LoadScene 返回型 bool→void（ev_0574 A/resolved；L1 1302→1303；loadscene_main_loop.log）
- 病灶：`data/annotations/structs/CCBStageScene.json` 0x00511c40 `LoadScene` 的 `sig_model.return=bool`；原始 5B `e9 0b 00 00 00` 是尾跳 `CCBStageScene::DestroyScene` 0x00511c50（EAX 由被调函数决定，自身无显式返回），bool 返回型使 Hex-Rays 生成 `result` 并在调用后写 `51 8a 44 24 03` 非尾跳。
- 修复：`sig_model.return` bool→void，name_note 记原 5B 尾跳/无自身返回证据（ev_0574）；不改参数、cc、归属。生成 `void CCBStageScene::LoadScene()`（`pal3/src/Combat/CCBStageScene.cpp:1455`，仅 `this->CCBStageScene::DestroyScene();`），0x511c40 由 partial 变 match_L1。
- 工作树验证（`/tmp/pal3_wt_loadscene` branch loadscene-void，分支提交 `2488016f2`）：S2 248/248、errors0、L1 1302→1303（+1）。
- 主库权威 loop（`/home/peng/workspace/loadscene_main_loop.log` EXIT0）：apply 63.5s / export 292.4s / codegen 532.7s（rc1 仅旧 compile_regression 232/248 TOLERATED）/ probe 169.0s / match 96.6s；S2 **248/248**、errors **0**、**L1 1302→1303（+1）**、matched 4404/4727、link 五桶 0；`[metric]` L1 字节 36377 / 重定位覆盖 10847(29.8%) / 隐藏差异 7541(20.7%)；站点 total=43453 ok=9547 mismatch=0 unresolved=33906；目标 total=43453 ok=415 mismatch=37 unresolved=53 unaligned=40742。证据 **ev_0574（A/resolved）**。
