# 可修桶前三名修复方案（零落地）

> 输入：`data/status/probe_census.json` 快照（2026-11-30 01:51:44 +08:00，sha256 `376412a72d6f3bea1b9889bad789125d22c1cd0ac6a6996944a9f326aa84a678`），ok159 / fail_own70。
> 排序：#145 可修桶（51 单元）内按错误数降序取前三：`free_functions.cpp 67`、`RoleSystem.cpp 44`、`SaleUI.cpp 33`。
> 边界：本卡只出方案，不改注解、不跑管线；所有「期望前后」都是按快照计数的算术预测，不是已获得的结果。

## §0 结论

1. 三个单元一共 144 条错误，可拆成 14 个错误族；其中 **5 族有明确改点且证据到 A/B 级**，另 9 族证据不足，停设计（§3–§5 标注 `design_stop`）。
2. 可立即落地收益（按族计数）：F3 −9、R1 −20、S2 −9、F1 −11、F2 −6；**合计可解释 −55／144**，但 F1 需先裁决全局命名、F2 需先核别名表，首批建议只做 F3/R1/S2（−38）。
3. 最高优先级不是错误最多的 F4（PtrArray，21 条），而是 **R1（20 条、改点已有同构实现）** 与 **F3（9 条、1 行标注）**：前者 mechanistic 可证等价，后者零风险。
4. 三个单元都小于 C1003 的 ~100 条截断阈值，因此「修掉一族」应直接体现在计数上；若没有，按 §8 二分。

## §1 口径

- 错误原文取自快照的 `s2.results[unit].errors`（`file/line/code/msg`），行号即源码行号。
- 「错误族」= 同根因、可共用改点的行集合；族的错误数=该行集合上的全部错误条数（含一带多的 C2040/C2440）。
- **现场漂移**：该 census 在 01:49:09 与 01:51:44 两次读数不同（73/50/39 → 67/44/33，ok 0→159），说明有并行 probe 在同一时段写 `data/status/probe_census.json`。本表固定 67/44/33 快照，交付前再取一次 sha 核对；**不要**用默认 `--out` 覆盖共享 census（见 §7）。
- 期望值=快照计数 − 族计数；同一单元多族叠加时按顺序给出（§6）。

## §2 三单总表

| 单元 | 快照错误 | 可落地族（A/B） | 预测降幅 | 设计停族（C） |
|---|---|---|---|---|
| free_functions.cpp | 67 | F3(9,A) F1(11,A) F2(6,B) | −26 | F4(21) F5(9) F6(11) |
| RoleSystem.cpp | 44 | R1(20,A) R2(8,B) R3(2,B) | −30 | R4(13) R5(1) |
| SaleUI.cpp | 33 | S2(9,A) | −9 | S1(23) S3(1) |

## §3 free_functions.cpp（67）

### F3 `m_bScriptFlag` 标量当数组用（9 条，A，fix）
- 行：2264/2266/2274/2276/2286/2288（C2109×6、C2106×3，共9条）。
- 根因层级：**注解层**。`data/annotations/structs/ScriptSystemData.json` 的 `0x100c m_bScriptFlag` 现为 `unsigned char`，源码以 `[0]` 数组形访问。
- 改动点：该成员类型改 `unsigned char[4]`（下一成员 `0x1010`，跨度 4B 正好锚定）。
- 预测：67−9=58（只做本条）。

### F1 `nIndex` 墓碑全局按 void* 回退（11 条，A，fix 前需裁决命名）
- 行：1511/1515/1518/1521/1540/1543（C2446/C2040/C2440 混生）。
- 根因层级：**注解层+生成码层**。decomp 引用名 `nIndex` 落在 `0x00bfdb84`（globals.json 为 `type=skip` 墓碑、`object_interior`），语义上的计数在 `0x0058b770 int nIndex_0`；生成侧对无 `orig_type` 的 skip 全局回退 `void *`。
- 改动点：①`data/annotations/globals.json:0x00bfdb84` 与 `:0x0058b770` 的命名/地址映射；②`pipeline/gen/stages/emit_headers.py:4801-4815`（`_ann_global_type`）与 `:5218-5235`（skip 复活）——无类型时不再无条件 `void*`。
- 预测：67−11=56（若与 F3 同批：47）。
- 风险：中；改名前必须确认 `0xbfdb84` 不被当作 int 对象另行发射（否则 C2372/C2040 换形）。

### F2 `VFileSystem`/`scAsmDecoder` 类型名无法解析（6 条，B，fix 前核别名表）
- 行：1773/1839，各 C2065+C2059+C2653。
- 根因层级：**生成码层（类型名/包含推导）**。`VFileSystem` 不是类（真名 `gbVFileSystem`，见 `pal3/src/globals.h:239`），`scAsmDecoder.h` 存在但未补进该 TU。
- 改动点：`pipeline/gen/stages/emit_cpp.py:1059-1062`（扫描 `ClassName::`/(ClassName*) 补 include 的地段）加别名表与存在性校验。
- 预测：67−6=61（单做）；与 F3 同批 55。

### F4 PtrArray 值当基址做 `+`（21 条，C，design_stop）
- 行：2324/2333/2344，每条 7 错（1×C2676 + 6×C2784）。
- 根因层级：**注解层**，但证据不足：`ScriptSystemData.json:0x1010 m_CmdObjArray0 type=PtrArray evidence=unverified`；同一函数既用 `.capacity` 又用 `基址 + 4*n`，值与指针二义。
- 停：先取 IDB/机器码证据（0x1010 是对象还是指针；ctor 写不写 vtable/字段），本卡不编造类型。

### F5 函数指针实参 unsigned char* → char*（9 条，C，design_stop）
- 行：6162/6172/6186/6210/6243/6268/6293/6311/6327。
- 先查被调函数声明来源（decomp 函数指针类型 vs 注解 sig_model），再决定统一到 char* 还是 unsigned char*；ABI 等价但 VC6 严格失配。

### F6 其余单点（11 条，C，design_stop）
- 3834 C2166；7238/7240/7515/8911/9434/9500 C2065；8132 C2297；8785 C2113；9355 C2373；9542 C2440(double→PAL3*)。
- 每条按消息二分：C2065 先查发射头有没有符号；C2166 查 const 左值；C2440 属指针算术退化，单列。

## §4 RoleSystem.cpp（44）

### R1 寄存器地址转发只覆盖 `->` 不覆盖 `[idx]`（20 条，A，fix）
- 行：782/789/1787/1793/2034/2084/2090/2105/2112（各 C2109+C2106）、6278/6279（C2109）。
- 根因层级：**生成码层**。`reg_EAX` 由 F83 提升声明为 `unsigned long` 标量，但 asm 提升把它当地址用；现有前向替换只改写 `reg_X->M`。
- 改动点：`pipeline/gen/stages/stage5_fixup.py:2161-2170`（恒等式注释）、`:2182-2184`（`'->' not in code` 早退守卫）、`:2225`（`rn\s*->` 正则）。扩展到 `reg_X[i]` → `(&EXPR)[i]`（恒等式 p=&e ⇒ p[i]≡(&e)[i]），仍限制在「下一次赋值前」窗口。
- 预测：44−20=24。
- 风险：低-中；`(&EXPR)[i]` 要求 EXPR 是简单左值链（现有 `re.fullmatch` 已限制）。

### R2 引用参数被传成指针（8 条，B，fix 前定位发射点）
- 行：908/910/1157/1794/1860/9545（C2664）+2006/2119（C2660 元数不符）。
- 根因层级：**生成码层（引用仿真）/签名层**。
- 改动点：先在 emitted 代码搜 `(gbVec3D *)&` 找到调用实参产生处（`pipeline/gen/stages/stage4_substitution.py` 的 cast 处理段），再决定「引用形参处解引用」；C2660 两条先按 sig_model 证据卡另判。
- 预测：44−8=36（单做）。

### R3 结构体被赋 double（2 条，B，fix 前定位分支）
- 行：1140/1155（C2679）。
- 改动点：`stage4_substitution.py` 中对 `Obj = 0.0/0` 且 Obj 为结构体的赋值改 `memset(&Obj,0,sizeof)`；先搜现有 `= 0.0` 分支。
- 预测：44−2=42。

### R4 指针↔float/ulong 互撞（13 条，C，design_stop）
- 行：1181/1182/1282/1283/1433（float→UIWnd*/char*）、1686/1689/2168/2169/3337/3338（char*/UIWnd*↔unsigned long）、6971、7289。
- 三种形态（地址算术退化 / reg 赋值 / cast 冗余）改点不同，禁止合并一个正则；先逐形态打点。

### R5 C2110 两指针相加（1 条，C，design_stop）
- 行 4074，单点另查。

## §5 SaleUI.cpp（33）

### S2 skip 全局在下标基址位置被替换成其 dword 值（9 条，A，fix）
- 行：774/786/796/809/833/844/857/881/905（C2109）。
- 根因：源码 `0x118[v36]` 里的 `0x118` 不是地址，是 `dword_56B3C8` 槽里的**值**（PAL3.exe .rdata 实测：0x56B3C8=0x118、0x56B4DC=0x134、0x56B4F0=0x139、0x56B540=0x159）；decomp 原文是 `dword_56B3C8[v36]`。
- 根因层级：**生成码层**。`pipeline/gen/stages/stage4_substitution.py:68-100 _try_literal_replacement` 对 skip 全局在**下标基址**位置也替换成取值，导致整数当数组基址。
- 改动点：替换前判父节点是否 `subscript_expression` 的 base；是则保留符号或改 `*(int *)0x56B3C8` 地址形（不取值）。
- 预测：33−9=24。
- 风险：低。

### S1 局部指针/整型二义与冗余 cast（23 条，B，design_stop 三分形态）
- 行：297/299/753（`*(int **)slot = (int)(int *)v`：冗余 (int) cast）、756/757/9276/9286/9290/9294/9444（`0x110[v]` 非法下标）、8966/8968/9275/9443（`v36` 声明成 unsigned long* 后当 int 用）。
- 三种形态改点不同；先分别打点，不并入首批。

### S3 CreateFromTemplate 参数 unsigned long* → int（1 条，C，design_stop）
- 行 1062，单点另查。

## §6 依赖与收益排序

1. **F3**（9，A，1 行注解）——先做。
2. **R1**（20，A，stage5 已有同构改写）——最大单笔。
3. **S2**（9，A，stage4 单点分支）。
4. **F1**（11，A，但要先裁决全局名）——第 4。
5. **F2**（6，B，别名表一次核全）——第 5。
6. **R2/R3**（8/2，B）——发射点定位后再做。
7. **F4/F5/F6/S1/R4/R5/S3**——设计停，不进首批。

首批若只做 F3+R1+S2：free 58、Role 24、Sale 24，合计 **−38**（144→106）；三族互不依赖，可同批（≤3 文件，符合 #140 规程首批≤5）。

## §7 scoped probe 验证命令

```bash
# 逐单元（--out 必须指向 /tmp，避免覆盖并行 probe 正在写的 data/status/probe_census.json）
PROBE_ONLY=free_functions.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_ff_0146.json
PROBE_ONLY=RoleSystem.cpp     python3 pipeline/probe_compile.py s2 --out /tmp/probe_role_0146.json
PROBE_ONLY=SaleUI.cpp         python3 pipeline/probe_compile.py s2 --out /tmp/probe_sale_0146.json
```

- 命令形态依据：`pipeline/probe_compile.py:157-178`（`PROBE_ONLY` 从环境变量读，按 basename 收窄单元）。
- 期望（做完对应族后）：F3 → free 58；R1 → Role 24；S2 → Sale 24；F1 → free（F3 后）47；F2 → free（F3 后，且仅 F3 已做时）52（若 F1 也已做则再 −6 → 41）；R2 → Role（R1 后）16。
- 门禁：单条修完先 scoped probe；同批再跑 `probe all` 与 `match`，L1 不得回退（当前基线 `s4_baseline.json match_L1=204`）；probe 回归对比用 `tools/regression_detector.py`，C10 用 `check_annotations`。

## §8 若改完错误数没变

1. 先确认改的是**发射后**文件而不是注解源：`grep` 生成的 `pal3/src/**` 目标行（注解改动需 `apply→export→codegen` 才生效，本卡不跑）。
2. 再确认 scoped probe 真的只跑了该单元：输出首行应有 `[S2] probe scoped: 229 -> 1 units`。
3. 若错误换形（如 C2109→C2065），按新消息二分，不要当成「没修好」直接回退。
4. 若计数不变但行号移动，视为部分进展（C1003 不适用于这三单，<100 条），查是否同族连锁。

## §9 零落地与产物

- `git status --porcelain data/annotations/structs`：仅 `M UIButton.json`（#123）、`M UI3DModelNode.json`（#141 并发落地），均非本卡。
- 未跑 apply/export/codegen/probe/match；未 commit。
- 产物：本文件、`data/status/fail_fix_plan_20261201.json`。
