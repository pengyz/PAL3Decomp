# 项目共享知识库索引

规则见 [README.md](README.md)。每次写入新条目后在对应 type 段追加一行。

## Architecture

- [gbui 七槽 vtable 继承链](arch_gbui_seven_slot_vtables_inheritance_chain.md) — gbui 家族 vtable 的槽位与继承链关系

## Gotchas
- [pal3/src 手改三重灭失 → phase2/overlay 机制化](gotcha_pal3src_fix_threefold_eviction.md) — 手改 pal3/src 必然零留存（emit_cpp 逐文件覆盖 + codegen all rmtree + gitignore 不跟踪）；Phase 2 fix 必须 `adopt`→改 `phase2/overlay`→`apply`（base_sha256 漂移门 fail-loud，exit 2）；`codegen headers/cpp/all` 末尾自动套用；新增单元 `new_unit: true` 须同步刷新 S2 分母门禁 ✓
- [MSVC6 复制传播让"经 prev 寻址"双变量改写无效](gotcha_msvc6_copy_prop_defeats_prev_load.md) — `Y=i; i=Y->next` 必被前向传播成 `[eax+disp]`（9 种双变量形实测全无效，含字节偏移 cast）；唯有**单循环变量形**（`for(;Y->next;Y=Y->next){if(Y->next->f…)break;}`）编出 `[ecx+disp]` 与原 34 字节全同；已实现 `stage4_substitution._try_loop_carry_rewrite`（T44 只作遗留通路）；判据=受控实验字节比对，别靠推理 ✓
- [改生成产物不持久，改生成源才持久](gotcha_generated_artifacts_regenerated_not_persistent.md) — 手改 `asm/pal3/decomp/*.json` / `pal3/src/**` 生成头会在下一次 export/codegen **整体覆盖回潮**（T2/T3 实证）；要持久必须改 `data/annotations/**`（走 apply→IDB 流入）或 apply 层，禁直改 IDB；端到端验证必须跑**含 export 的完整 loop**（codegen 单步不够）✓
- [判归属时成员集合必须按基对象分离](gotcha_member_set_must_be_split_by_base_object.md) — naive `mov R,ecx ⇒ R≡this` 追踪会把**经其它指针/全局**访问的字段算成 this 的成员 ✗（实测 `SceneMgr::Create` 因访问 `CEffMgr` 的字段(0xA91C…≈0xA930) 被判"唯一相容 CEffMgr" ⇒ **问题问错了**）；判据可 TDD，但**提取器必须做寄存器级 provenance**，且工具须标注实验性 ✓
- [全局对象成员访问 = 绝对地址；IDA 用符号名渲染它](gotcha_global_object_member_access_abs_addr.md) — `g_X.member` 编译成 `[g_X_addr+off]` ⇒ 偏移不作为独立 disp32 出现 ⇒ **按偏移扫描必然看不见** ✗（实测 `m_nTodo_1428` 被 PAL3.cpp 赋值却被判"无证据"，编译器 +1 错误当场抓住）；且 IDA 渲染为 `dword_C057B4` 而非 `0xC057B4` ⇒ 文本匹配必须接受符号名形态 ✓；正确做法：枚举该类全局对象 + 搜 `G+off` 完整地址 + 以**编译错误为门** ✓
- [成员补白被 continue 绕过 + 记账口径不一致（两次修复失败史）](gotcha_member_gap_bookkeeping_bypassed_by_continue.md) — 补白在循环中部、且在三条 continue 之后 ⇒ inline union/_variants/自引用类型**全跳过补白** ⇒ 其后成员静默漂移；实测 RoleSystem −16（按值 UIWnd）、SceneMgr −40（+尾部 −24）；**F63/F65 两次分支局部修补均失败**（修掉 −26 又 +24，"按下葫芦浮起瓢"）⇒ 第 4 次必须**单一记账 + 补白提到循环顶部** ✓
- [生成头实际布局 ≠ 注解偏移](gotcha_emitted_layout_drifts_from_annotated_offsets.md) — 用编译器 `offsetof` 裁判：**SceneMgr 101/169(60%)**、Scene 7/21、RoleSystem 22/192 不匹配 （CGameData/UIWnd 为 0 ✓）；成因含注入 `virtual ~Cls(){}` 带来非预期 vptr（SceneMgr 注解 vtables:null）+ 成员被发小；**漂移点之后每个成员访问都是错误位移 ⇒ 该类的函数永不可能字节一致**，而现有门禁看不见 ⇒ 应建 `check_layout_invariants`
- [寄存器伪变量：先查来源指令，且"修一族 ≠ 有收益"](gotcha_register_pseudovar_provenance_first.md) — MCP 汇编校验：`mov esi,ecx` ⇒ `_ESI` **就是 `this`** ⇒ 应**替换为 `this`**（声明局部是**伪造**）；且修掉该族会**揭开**被遮蔽的 `C2094`（asm 栈帧名）⇒ "−150 错误"是假位移、**字节判定拿不到** ⇒ 判据是字节一致而非不报错
- [`__thiscall` 的自由函数 = 模型错误，且对错误指标不可见](gotcha_thiscall_free_function_is_model_error.md) — 自由函数不可能有 `this`（**归属错**：28 纯重复发射/11 类型=类名/38 类型丢失，或**签名错**）；codegen 发成 `__cdecl` 自由函数 ⇒ **ABI 错 ⇒ 字节永不匹配**，而**编译错误指标看不见**（合法代码）；**已用 IDA Pro MCP 二进制校验**（IDB 里确为 `__thiscall`；`0x00532E10` 名字就是自由名 ⇒ 非陈旧 JSON）；审核工具 `tools/audit_this_in_free_functions.py`
- [annotation authored names are claims not evidence](gotcha_annotation_authored_names_are_claims_not_evidence.md) — (无 description)
- [import slot prototype overrides hexrays signature](gotcha_import_slot_prototype_overrides_hexrays_signature.md) — 导入槽（IAT）上残留的"退化原型"会**盖掉** Hex-Rays 从修饰名解出的签名，导致调用点实参被整段吞掉（伪代码 `gbVFileSystem::Read(g_pVFileSys);`）。改槽只能用 ida_nalt.set_tinfo（idc.SetType 失败），且必须 clear_cached_cfuncs 才看得到效果。32 处 C2660 的根因
- [member name voting is confounded by transitive access](gotcha_member_name_voting_is_confounded_by_transitive_access.md) — (无 description)
- [C1003 截断让总错误指标失明](gotcha_c1003_truncation_blinds_metric.md) — 在截断单元里修掉早期错误会被隐藏的后续错误填满 ⇒ 总错误与 (code,msg) 多重集**都可能完全不变**（实测：消失 9 条 C2660 同时露出 9 条**无关族**错误）；换看 **"列表内最大错误行号"**（CCBUI 3389→3787）；`cli.py status` 已打印截断表
- [签名副本缺归一化（不是"两套模型"）](gotcha_decomp_sig_vs_annotation_decl.md) — **更正**：decomp 侧 `__thiscall` 签名 **99.2% 带显式 `this`**（元数虚高 1），且 `method_sigs` 裸名 key + first-overload-wins（`DelTask` 的 1/3 参重载相互覆盖）；**生成头已正确剥 `this`** ⇒ 差异只是归一化 ⇒ 不要新建平行表；起因： 以 `store.method_sigs`（decomp）为元数依据的改写会同时误伤调用点与**函数定义头**（真实两处：双解引用链致单文件 35→102；`C2199 found 'BOOL (' at global scope`）；**元数必须取编译器实际读的注解声明**；附"只看目标错误码会骗人"与 MSVC6 **接受** `p->Cls::M()` 的证伪
- [三份互相矛盾的基线 ⇒ 门禁恒红](gotcha_three_competing_baselines.md) — `compile_baseline.json`(76/206) · `baselines/latest.json`(75/205) · `s4_baseline.json`(L1 38) 互不同步 ⇒ 干净 HEAD 上 `codegen all` 与 `match` **恒 exit 1**（真实回归 0）⇒ 循环分不清信号与噪声；已加 `cli.py status`（只读预检）与 `cli.py loop`（一键循环 + `--expect-*` 断言，恒红显式标 TOLERATED）
- [C++ 的 `f(...)` 不是"1 参"而是"元数不限"](gotcha_variadic_prototype_is_not_one_param.md) — 把它当 1 参使 `codegen_invariants` 报出 **56 处假阳性**并曾被断言为 C2660 成因 ✗；真实 MSVC6 实测 `int sub_X(...)` + 任意实参 = **0 错误**；附**已实测证实的**真成因"名字遮蔽"（`CCBUI::DlgProcEditorMain` 里 `ShowWindow(hWnd,4)` 被继承的 `UIWnd::ShowWindow(int)` 遮蔽 = 14 条 C2660）
- [vtable 派发改写丢解引用](gotcha_vftable_rewrite_drops_deref.md) — `(*ptr)->__vftable->M(*ptr,…)` 被改成 `ptr->M(…)` 丢掉 `*`（76 站点/29 文件）；**只修这一行必被门禁拦下**：实测 C2227 −41 但 C2039 +22、S2 ok 75→74、L1 35→34，因为"接收者类型对"≠"方法确是该类成员"；完整批次与自门控验收测试见文
- [ida_defs.h 寄存器伪变量是字面量 0](gotcha_ida_defs_register_macros_are_zero.md) — `#define _EAX/_ESI/_ET1 0` 一个 hack = **167 条错误（7.8%）**，集中在 2 个单元共 150 条；且**无单一全局类型可修**（`void*` 会把 C2106 换成 C2036），根治在 IDB 签名/寄存器建模
- [中文注释行末 GBK 次字节为 0x5C 会吞掉下一行](gotcha_gbk_comment_trailing_backslash_eats_next_line.md) — MSVC6 按 GBK 读 UTF-8 中文注释 ⇒ 行拼接吞掉下一行（本次吞掉一个 __forceinline 定义）；四条死路与决定性验证手法见文

- [多重继承匿名成员渲染 bug](gotcha_codegen_multi_inheritance_anon_member.md) — 根因是 apply/export 两层自造限制（IDA 原生支持多基类），已修复并有单测+IDB 回归守卫；待重跑 codegen+compile 收口
- [annotation hook 从未生效](gotcha_annotation_hook_never_wired.md) — validate-annotations.py 路径过期 + 未接入 settings.json，双重失效
- [apply 静默失败（IDB 锁）](gotcha_apply_silent_fail_idb_lock.md) — 别的会话持有 IDB 锁时 cli.py apply 静默失败，cmd_apply 不以非零退出终止 && 链
- [计划代码片段必须在真实输入上验证](gotcha_plan_code_snippets_must_be_validated_on_real_input.md) — 只对着自造 fixture 写代码 ⇒ 真实 asm 上暴露 6 个 bug（2 致命：元组取反、16601 行尾注致锚点全失配）
- [测试必须断言契约而非现状](gotcha_tests_must_assert_contract_not_status_quo.md) — 断言『真实产物应含字符串 count』把缺陷固化成隐性规格 ⇒ 上游修好后测试反而失败；附翻转清单与变异自检法
- [asm funclet 需按 chunk 头归属宿主](gotcha_asm_funclets_without_proc_need_host_attribution.md) — SEH unwind funclet 无自身 `proc near` ⇒ 213/466 站点误挂最后一个 proc；且须在剥注释**之前**匹配、END 后失效安全
- [本机 pytest 崩，用自带 runner](gotcha_local_pytest_collect_crashes_use_self_runner.md) — collect 阶段 TypeError（sys.path 混入 aide 的 pytest dev 构建）⇒ 仓内测试一律自带 `__main__` runner，不依赖 pytest fixture
- [审计结论必须蒸馏进 knowledge](gotcha_audit_findings_must_be_distilled_into_knowledge.md) — 病灶不是"没落盘"而是"落错面"：`data/status/` 373 文件/293 tracked，而知识库只把它当"基线输入路径" ⇒ "审计 → status → 消失"；附 3 条可检查要求（落盘面/写入触发器/MEMORY 入链）
- [审查动作会写坏工作区](gotcha_review_actions_can_clobber_the_workspace.md) — 两起 `--help` 探测无 argparse 工具覆盖受跟踪产物（sig_evidence −6020 行 / ledger 197→3）；另一起 `ln -s` + 重定向**写穿符号链接**静默覆盖工作区文件；附护栏范式与"真实复制到 /tmp"规范
- [**init --force 后只跑一趟 apply 不够**](gotcha_apply_single_pass_leaves_globals_untyped.md) — 全局变量名字/类型不落地（`0xC10968` = `unk_C10968` size **1** 而非 `g_palScript` size 2176）⇒ S2 67/201 · L1 20 而非 70/201 · L1 21；**必须再 apply 一次**才算初始化完成
- [字节匹配判据被 mangler 单点把关](gotcha_byte_match_metric_is_mangler_gated.md) — matched/L1/partial 全经 mangled_map；base_idx 回退只对非 '?' 符号生效；**名字命中 ≠ 参与比对**
- [测量台复刻被测逻辑 + 比例须逐样本核验](gotcha_measurement_bench_replicating_subject_logic.md) — 复刻被测逻辑=测量另一个程序；"30% 边界错位"是我的 objdump 末行假象，实测 60/60 正常
  · 附二：**"改后读数"必须核验文件 mtime**（probe 遇退化拒绝刷新基线 ⇒ 读到的是改前值）
  · 附三：**基线不可复现时先 `init --force` 干净重建**再谈测量；`probe_census.json` 不被跟踪 ⇒ 须自行归档
- [PDB 身份漂移与 vtable 仲裁](gotcha_pdb_identity_drift_vtable_arbitration.md) — PDB 来自 PAL3A，偏移可能与 PAL3 不同，不能单独作证据（**2026-09-17 补充：定量裁决** —— 内嵌成员 stride + `new` 实参两条 A 级手段，把"哪张表属于哪个类"升级为可证明；工具 `tools/vtable_class_reconcile.py --stride`）
- [**vtables 无法从二进制导出**](gotcha_vtables_not_derivable_from_bytes.md) — 表在 .rdata 连续排布且内容全是 .text 指针，字节层无"表结束"信号；IDA 也只给 8 张建符号且无 UDT；6 个判据已穷尽
- [**归属信号的真实覆盖**](gotcha_attribution_signal_limits.md) — mangled 名可靠但 F2 缺口只命中 3/57；**IDA/注解的函数名本身不可信**；operator new=0x55353b 但 size 不唯一；F2 缺口分 A/C/D 三组
- [**PE 节范围须用 max(VirtualSize,SizeOfRawData)**](gotcha_pe_section_extent_max_vsz_rsz.md) — 按 VirtualSize 读 `.rdata` 会截掉尾部，把 `0x5704A8` 等**真实存在的 vtable** 误判为"未映射"，产出"18 个注解 vtable 是伪造的"**假发现**
- [**/OPT:ICF 使函数地址共享**](gotcha_icf_function_address_sharing.md) — 相同的函数被折叠到一个地址 ⇒「同一函数出现在两张不相关的 vtable」**不是**矛盾，不能当归属证据；要用 `[this+off]` 的语义/数据流判定
- [**注解类型瞬态 churn→就地 extern 空型渲染**](gotcha_annotation_type_churn_empty_extern_render.md) — 并发编辑窗内型名瞬缺 ⇒ `globals.h` 渲出空型坏行 ⇒ 全单元同崩一行、S2 塌 0 的**总体幻影**；判据=同崩一行 + **崩/好双态同源**（stage 静态下稍后复渲即好 ⇒ 排除 stage 损坏）；修法=等编辑窗 + 渲染层遇空型 fail-loud（挂账）
- [**compile_regression 读的是缓存 census**](gotcha_compile_regression_reads_cached_census.md) — 它从不重新编译，只读 `data/status/probe_census.json` ⇒ `codegen all` 后直接跑它会用**上一轮**数据报「✅ No regressions」；正确顺序是 codegen → **probe all** → compile_regression → error_classifier → match
- [**错误 census 不是源码的纯函数**](gotcha_error_census_not_a_pure_function_of_the_tree.md) — C1003 截断 15 个文件（恰 102 条，逐码增减不可测）+ 修掉早期错误会让后期错误"浮现"（CCBStage C2440 5→7 但 L3536/3540 源码逐字未变）⇒ "总错误数/逐码增减"是带噪声的指示器，可信量是 ok 文件数与 L1 多重集；工具 `tools/regression_detector.py` 已剔除截断单元
- [**可选后缀写在捕获组外 ⇒ 解析分支成死代码**](gotcha_optional_group_suffix_kills_parse_branch.md) — `RET_RE` 的 `h?` 吃掉 h，所有 `retn` 多位立即数按十进制解析，静默污染"显式 this 证据门"的二进制真值（`B-ODDRET` 不发 slots ⇒ 门永久阻塞；`20h`→错 slots；`0Ch`→ValueError 被吞）；pack 的 `err` 字段一直记着现场却无人消费。修法须收窄到"可被证明错"的 29 条，"顺手重评整张 pack"会误伤 54 条 `A-V2`
- [**上下文无关的替换会破坏已被改写的调用**](gotcha_context_blind_text_substitution_corrupts_rewritten_calls.md) — `Name((int)this)` → `this->Name()` 命中 `obj->Cls::Name((int)this)` 的尾部，拼出`obj->Cls::this->Name()` 畸形代码；**既有 15 处**被 C1003 截断掩盖，只有内容 diff 能发现；修后错误 3497→3305，截断文件 15→11
- [**集合键的形态必须与消费方一致**](gotcha_set_key_shape_must_match_consumers.md) — 同一循环里 `method_sigs` split 了、`static_methods` 没 split，而消费方都用裸名 ⇒守卫**恒为假**（104 条里 96 条形态不符）；后果是静态成员首参被当 `this` 吞掉，**仍能编译**（静默语义错误）。找法：同一段代码里相邻两行归一化不一致
- [**错的算术可能在意外顶住**](gotcha_wrong_arithmetic_can_be_accidentally_load_bearing.md) — 证明了 `//4` 错（A 级：`__vftable + 2` ⇔ `call [edx+8]`）就改它，结果 2 个 ok 文件转 fail、S2 净 −1；根因是 **DLL 类 vtable 注解不完整**（gbTexture 只标 0–3 而引用到 5；gbGfxManager 只标 0–6 而引用到 28），`//4` 把未标注的高槽折叠进低区间、侥幸产出能过类型检查的名字。教训：**"证明了它是错的"≠"证明了改成对的是安全的"**
- [**裸字节扫描不能当证据源**](gotcha_bare_byte_scan_as_evidence_source.md) — 在字节里搜 `0xC2/0xC3` 找函数尾会把**指令操作数**当函数尾；与指令级真值**分歧 367/3178（11.6%）**，幅度可达 105 个假 slots（`LoadActorModel` 真 1）；改用 `PAL3.exe.asm` 指令级为主源、裸扫描降为回退并上报
- [**globals.cpp 行序不确定**](gotcha_globals_cpp_nondeterministic_order.md) — 同输入两次生成，2703 行多重集完全相同、顺序不同 ⇒ 它的 md5 永远在变，不能当 A-B-A 字节锚点，也不能用 md5 判「该文件是否被改动」
- [**codegen 输出路径未锚定 PROJECT_ROOT**](gotcha_codegen_output_path_not_anchored_to_project_root.md) — `emit_cpp` 用 `store.project_root`、`emit_headers` 用 `PIPELINE_ROOT.parent`，而 `pipeline.toml` 的输入路径是绝对的 ⇒ 在 `git worktree` 里跑 codegen 会**先 rmtree 再重建主仓库的 pal3/src**；不要用 worktree 做 A-B-A
- [**落后 checkout + init --force = 全线崩塌且增量全绿**](gotcha_stale_checkout_fresh_idb_regeneration_collapse.md) — Windows 侧 master 落后 3 天（ddb29a290），init --force 在**无修复代码**上全量重生成 ⇒ C2079 循环序 ×213（修复 2183b71bd 只在 origin 上）；增量 12 项 hash 不含 `include/pal3/gen` ⇒ 崩塌被掩盖；修=gen_headers 纳入 hash（R89）+ 跑重管线前必对齐 origin/master；S2=0/全 fail_imported_only 形态先读 census `root_blame` 找公共头单点

- [Windows GBK 编码三连崩（print/写盘/子进程解码）](gotcha_windows_gbk_stdio_unicode_crash.md) — stdio=locale=gbk ⇒ print ⚠/⇒ 崩、`ensure_ascii=False` 写盘崩、`text=True` 捕获 UTF-8 子进程解码崩（异常被吞成"内容读不出"）；单源修复 `pipeline/utf8_stdio.py`（11 入口接线）；registry 环境变量/pwsh profile/repo 级 sitecustomize 三条全局路**实测无效**
- [git rev:path 树内路径必须正斜杠](gotcha_git_rev_path_needs_posix_separators.md) — Windows 下 `git show HEAD:<WindowsPath>` rc=128 "exists on disk, but not in 'HEAD'"；`ls-tree` pathspec 容忍反斜杠 ⇒ 列表正常、逐文件读全灭，症状像"内容读不出"；修 `.as_posix()`（实测案例 annotation_diff 942 文件）

- [隐性撞名三联病灶：剥戳分叉/sig_key 末参泄漏/棘轮冻结](gotcha_hidden_collision_strip_machinery_divergence.md) — ①剥戳 3 副本语义不一（collect 无条件剥=定义名剥落真路径、emit_headers 撞则不剥、emit_cpp 只清调用形）⇒ 双定义 C2084 静默生成 ②cxx_sig_key 参名剥离不吃行尾 ⇒ 末参名泄进键 ⇒ 真撞名误判"合法重载" ③grandfather 冻结先于门禁存在的撞名（一条还是注解粒度假阳性）。多副本归一化必须单点+防回流锁
- [loop 是唯一权威读数；并发/陈旧产物会污染 census](gotcha_loop_reading_contamination.md) — 只认当轮完整 loop 的 S2/总错误/L1/[metric]；两个 loop 会互相覆盖 ida_structs、pal3/src（codegen 先 rmtree）、probe_census、基线与同名日志；21:24 中间态曾 0/229、4348；读数前验进程/时间戳/generated_at，L1 先看 population
- [类尺寸用分配 + ctor 写界闭合，注解末端算术会混装](gotcha_class_size_ctor_closure_vs_annotation_tail.md) — `CCBRoleState` 注解 22,224/89 员，但 `operator new` 只分配 `0x5058`、ctor 最远写 `[esi+0x5054]+4=0x5058`；尾部 23 员分属 20,644B 类/零访问/CCBUIPanel/PropUI；IDB 尺寸照抄注解，loop 回退是注解自洽拦截，不是二进制要求

## Patterns
- [字段"类型与名字"的证据分级（disp32 全二进制扫描）](pattern_member_evidence_grading_by_disp32_scan.md) — 对每个偏移扫 disp32 小端模式：**0 命中 ⇒ 无直接访问 ⇒ 不得给类型/语义名**（应作 padding/未知）；命中须回 disasm 确认承载指令（假阳性常见：栈偏移/立即数）；类型可证到"宽度+int/float/指针+有/无符号"，名字仅在字符串/RTTI/API/PDB 等**语义把手**存在时可给 ✓
- [字节优先的 ROI 筛选（唯一能把修复变成 L1 的入口）](pattern_byte_first_roi_screening.md) — 候选须同时满足「S2 绿单元 + 编译/原始长度≈1.0 + n_diff 小」；当前 198 条 partial 里 **10 条 ≥80%**、**3 条只差 1 字节**（`FindInOpen`/`FindInClosed` 寄存器选择；`GetEntryPtr` 结构/归属）；其余 ~190 条匹配度<50% ⇒ 小修**不产生字节收益**；按 diffs 偏移 + MCP 原指令分类（偏移错/寄存器选择/结构）
- [annotation fix batching](pattern_annotation_fix_batching.md) — (无 description)
- [name and attribute from function logic](pattern_name_and_attribute_from_function_logic.md) — (无 description)

- [无证据批量重命名](pattern_annotation_batch_rename_no_evidence.md) — A:cascade_sync 标记的伪语义重命名事故，check_annotations 通过 ≠ 标注质量真实提升
- [**恢复多态基类的虚方法集合**](pattern_recover_polymorphic_base_virtual_methods.md) — 从二进制取证虚方法的完整方法链 + MSVC6 vtable 发射条件（定义本类虚函数才发射）+ ??_E/??_G 是同一函数
- [**用 ctor 做二进制挂钩前先验本体**](pattern_verify_ctor_body_before_binary_hooks.md) — 注解里的"ctor"可能是静态初始化 thunk（实测 `0x51D6E0`）；真 ctor 的判据是 `mov [this], offset <自己的vtable>`；配方=vtable 归属 → 表的 DATA XREF → 写表者
- [struct-hole-fill-campaign-20261126](struct_hole_fill_campaign_20261126.md) — R1-R3.5 结构洞填充战役的可复用方法：洞口径（4B 粒度扫注解尾到 binary_size，vptr/数组豁免）、三锚闭合（CCBCamControl 池区/EquipUI 尾区九数组/RoleStatePanel 40 员）、证据分级与 `m_unk_<offset>` 留白命名；含当前开放洞与 R4-R6 入口
- [**chimera 类按对象身份拆**](pattern_chimera_class_split_by_object_identity.md) — 一个注解类装多个对象时，先查 vptr 存表、ctor 基类调用链、分配立即数/ctor 写界，至少两锚一致再拆；R4 `ScreenEffectMgr` 363,968/16 员实为 RingNode 363,968 + Mgr 152 + ScreenEffect 24，拆后 census 洞 76→64B、严格布局洞 96→84B，Mgr 4B；不按成员偏移猜

- [**生成源码可读性审计与基线**](pattern_readability_audit.md) — schema v2 的 10 个 token 代理指标（含 `ida_auto_globals`/`cpp_casts`、掩蔽 `__asm`）+ scope/源码文件完整性 + baseline/check；**advisory，不阻断 loop**，必须与人读 diff、S2/L1、apply→export→codegen 同轮联用；禁止注释/宏/typedef/搬迁绕过；pilot 证明生成源码里名字确实传播
- [**结构/字段语义完整度审计**](pattern_completeness_audit.md) — 统一结构洞（复用 census v3 口径）与字段非语义名（规则配置+精确审计例外）的 advisory 审计；`completeness --check` 只警告，不重复旧 R6/N27/N28 成员与 N23[STRUCT-HOLE]；例外需逐条审计字段并 pre-commit 提醒

## Debugging

- [两层定位"是谁改写了我这行文本"](debug_two_layer_localization.md) — `sys.settrace` 行级追踪（钉死源码行）+ 代理该模块命名空间里的 `re`（打印真正生效的 pattern/repl/before/after）；配合"先禁用可疑解析器做二分"；本会话用它把上一轮的 12 次猜测换成 1 次定位

## Decisions
- [戳归一单点在 annotation 层，管线原样透传](decision_stamp_normalization_annotation_layer_only.md) — `__ovl_`/地址尾戳剥除只在数据层（2026-11-04 全量剥 17+6 处）；管线三处剥离已退役+防回流锁；**让隐性撞名变真撞名**（显形后按 name_adjudication_queue.md 逐对取证正名）；合成物族地址尾=身份不剥
- **decision_sceneobj_composition_not_inheritance.md**（v4 终裁）：gbUI 跨类调用是**行表注册制（非继承非组合）**；正文 :34 明文"不是 base_class（行表不是继承），不是成员组合"。现行 `[ROWTABLE]` 分支 + `_rowtable_family.json`（63 类）是该终裁的落地。
- [步长是二进制真相，尺寸表只是兜底](decision_stride_is_binary_truth_over_size_table.md) — 记账以**注解步长**为准、估计>步长时须改类型；
 **含两次自我纠正**：① `string` 曾被误判 12（实为 **16**，`pal3_stl.h` 仅 `#include <string>`）✗
 ② 教训：**孤立指令片段会误导**（把 int 归零读成"字符串后字段"）⇒ 裁定布局必须看**整条函数的完整字段图** ✓；
 且 **`verify_fix` 只证"发射==注解"**，注解本身错时会把错误认证为通过 ✗ ⇒ 必须补"注解 vs 二进制"门 ✓
- [布局是基座：进度必须双轴追踪](decision_layout_is_substrate_two_axis_progress.md) — 布局正确性是**字节匹配的硬上限**（91 冲突类覆盖 **1501/3598=42%** 函数，结构上不可能匹配 ✗）；双轴：**先行**（布局一致类数/被阻塞函数数）+ **滞后**（L1/partial）+ **转化率 P(单元绿)**；实测一次 5 类修复解锁 140 函数但转化率仅 ~1.4% ⇒ **冻结积压** ✓
- [以二进制为唯一 SoT 的闭环推断](decision_binary_as_sole_sot_closed_loop.md) — 六个关注点（偏移/宽度类型/**名字**/成员归属/尺寸/虚表）各自的可观测量与**能证明/不能证明**；纪律：未观测≠不存在 · **名字≠证据**（除 PDB/RTTI/字符串外无从证明）· 冲突**只报警不自动改**；关键：**二进制裁判与编译器裁判抓不同类别错误**（实测 SceneMgr：二进制与注解都是 0xE0E0，只有发射层编成 0xE0BC ⇒ 该 bug 只有编译器裁判能抓）
- [用目标指标规划，不用代理指标](decision_goal_metric_over_proxy_metric.md) — **会话复盘**：13 次提交/2 次真实修复，`match_L1` 全程 **35 不变**（两次修复都落在 C1003 截断单元 ⇒ 不可见），而"只差 1 字节"的 3 个函数**一次都没被碰过**；规则：唯一进度指标 = `match_L1`，候选只取「绿单元 + pct≥80% + 编译/原始≥0.95」的近失清单，仪表工作必须先绑定测量目标

## References

- [IDA MCP 本机搭建](reference_ida_mcp_setup.md) — headless ida-pro-mcp 独立 venv，启动/打开 IDB 命令
- [SceneObj/UI 家族跨类调用是行表注册制（非继承非组合）](decision_sceneobj_composition_not_inheritance.md) — base_size 钉死终裁；修复方向=transform 识别行表注册的跨类调用
- [IDA 立即数是十六进制字面量](gotcha_ida_disasm_immediates_are_hex.md) — `push 424h` 被 `%s` 原样打印成 424 ⇒ 我据此"推翻"了正确的 1060 并写进台账；规则：一律 `int(x,16)` 且同时打印两形态，结论前回 asm 核对
- [漏一个 global ⇒ "两阶段全或无"不存在](gotcha_missing_global_silently_disables_buffering.md) — `_BUFFER` 没写 `global` ⇒ 只建局部名 ⇒ 逐条直写；而"成对测试"因拒绝发生在校验阶段而变绿；规则：安全守卫必须落在唯一出口，测试必须让拒绝发生在被保护的那段
- [先确认你量的是哪个状态](gotcha_measure_state_before_not_after_change.md) — 用"求变更"的工具诊断"变更前后"，在已应用状态下必得 Δ=0 ⇒ 本会话三次错误结论；规则：写结论前先声明数据是哪一刻的
- [互锁不变式让局部修复净亏](gotcha_interlocking_invariants_block_local_fixes.md) — vtable 解析里 owner 文本同时是 `_drop_self_arg` 的输入、又与 stub 签名约定耦合 ⇒ 只修"owner 前缀截断"两轮各净增 17 条 C2660（两层各测一次）；规则：改被别处当输入的字符串前先找全部消费者；局部净亏 ⇒ 回退并立为独立项目
- [动手前先验证'病灶在哪一层'](gotcha_verify_the_layer_before_patching.md) — 跨层缺陷的病灶常在消费者侧；本会话 12 次假设驱动修补全部零效果，而每次只读验证（#include 链 + -I 顺序 + 临时 #error）都能一步定位；规则：先答'哪一层/消费者实际读哪个文件/报错还缺什么信息'再动手
- [`does not take N parameters` 不含类型信息](gotcha_does_not_take_n_says_nothing_about_types.md) — 该报错只说实参数目 ⇒ 据此推断重载必然失败（本会话两次）；必须 grep 出调用点所在函数的签名取真实类型；多站点类型不一致 ⇒ 属发射侧统一
- [R6 六项决策简报（#35 收口）](../audit/2026-11-26-r6-decision-brief.md) — 589 行；六项终态数字与 A/B 等级、矛盾、2–3 方案、影响与推荐，含 3 个 Human 拍板问题与 R4 边界；已验收，工作树未提交
- [管线架构债执行路线图（#36）](../specs/2026-11-27-architecture-debt-roadmap.md) — 230 行；D1–D14 的 6 批执行计划（B1–B6）、写域/blockedBy/验收命令/风险回退；推荐先做 B2（注解直读 38→0 + lint）；已验收，工作树未提交
- [R6 注解落地施工图（#37）](../specs/2026-11-27-r6-annotation-landing-plan.md) — ①UITitle_JDHY 290,488、③CCBStage 672,040、⑤CCBRoleState 20,568 的 before→after JSON 改动、验收门槛、风险回退与顺序；含 PMO 对 census 重算的裁定；已验收，工作树未提交
- [R6 证据台账缺口（#38）](../audit/2026-11-27-r6-evidence-ledger-gap.md) — 255 行；六项 ev id 现状：①已有 ev_0013/ev_0014，②–⑥ 缺；含补登记指针、P0/P1/P2 分级与 add 草案；已验收，工作树未提交
- [R4 fade 落地施工图（#39）](../specs/2026-11-27-r4-screenfade-landing-plan.md) — 四个 fade 类各多 4B 的根因（PalScriptWaitObj 非多态致 vfptr 抢 offset 0）与 1+1 JSON 改动；模型探针 Mgr 152；三槽命名、Role PSWO 两处阻断；已验收，工作树未提交
- [R6 六项证据台账补登记（#40）](../../data/status/evidence_ledger.json) — 2026-11-27 按 #38 新增 ev_0016–ev_0021 六条（全 open，A16/B5），①沿用 ev_0013/14；条目详情见台账，不在索引复制；已验收，工作树未提交
