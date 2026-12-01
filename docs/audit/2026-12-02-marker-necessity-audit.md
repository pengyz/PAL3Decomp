# 两个标记的第一性审：`declaration_only` 与 `skip_functions`（#179）

> 零落地：只产本文与 `data/status/marker_necessity_20261202.json`；`data/annotations/` 未改（现场仅 #176 已验收的 8 个 struct 文件 M，属前卡）。

## 1. 口径定义

- **可由规则推导**：不依赖人工逐条判断，只读二进制或现有导出数据（函数体指令模式、体长度、导入表、`dtor_intent` 伴生关系、`collect` 的 code 是否为空）即可判定该条是否应存在；规则必须一句话可复检，且有明确漏网原因。
- **必须人工声明**：判据需要标注者意图（归属、槽位契约、待签名计划），二进制本身无法区分“该不该登记”。
- 分桶优先级（每条约只落一桶）：CRT/lib 与 thunk/空体按 `reason`，导入按 `source`/IAT，declaration_only 按名字与 source 文本；同一文件内先命中者优先。
- **理由字段不是桶**：`skip_reason=awaiting_signature` 共 1059 条，是**理由字段**、跨所有桶存在；它不是「待签名/边界 299」这个桶，不能拿 1059 当该桶的分母。桶成员资格按 `reason` 定，299 的两条轴实测如下（同一 299 集，两种字段各看一遍）：
  - 按 `reason`（决定桶归属）：`between_std_methods 164 + trivial_accessor 125 + non_real_function_auto_gen_name 4 + misattributed in struct 2 + no_decomp 2 + vc6_unsupported_intrinsic 1 + compiler-generated scalar deleting destructor 1`；
  - 按 `skip_reason`（理由字段）：`awaiting_signature 290 + compiler_regenerated 4 + linker_generated 1 + 空字段 3 + VC6 intrinsic 1`。
- **更正留痕**：lead seq6 曾要求按「between_std_methods 164 + trivial_accessor 125 + 4 + 6」凑 299 并称以 `skip_reason` 分布为准；该指令所据分解未落源。实测表明两轴都成立但字段不同，本文两轴并列，不把任一轴的数当另一轴的分母。
- **同址去重**：同一 VA 可以同时出现在 `skip_functions.json`、structs 的 methods、`functions.json` 里（实测 64 条已注册在 structs methods、23 条在 functions.json）。SoT 必须是**按实体 VA 去重后的单一视图**；本卡给出的 1909、128 是**条目数**，2037 是两者**条目并集**，都不是去重后的实体数。去重后的实体数**本卡未统计，必然 ≤2037**，不在此编造一个数。

## 2. `skip_functions`：1909 条全量分桶

| 桶 | 条数 | 能否规则推导 | 现在删的字节后果 | 裁决 |
|---|---|---|---|---|
| CRT/lib | 968 | 不能：IDA library 标记或所在段/命名空间属 CRT/STL；当前注解数据无 library 标记，判据=reason 字段（人工） | 无 decomp 体可发；删后仅头侧合成名抑制与 completeness 分母变化，预计无机器码字节变化 | B |
| thunk-adjthunk | 373 | 能：体只含 jmp rel32 或 sub ecx,N; jmp rel32（机器码模式可判） | 4 条 type=skip 的删后会发体（C2084 风险）→ 归 C；其余无 decomp，删后无字节变化 | A |
| 待签名/边界 | 299 | 不能：按 `skip_reason` 实测=awaiting_signature 290 + compiler_regenerated 4 + linker_generated 1 + 空字段 3 + VC6 无 3DNow/MMX intrinsic 1；要自动判定需 std 符号边界/体形态扫描与编译器版本知识 | 无 decomp 体；删后无字节变化，丢失签名/生成物登记 | B |
| 空体/纯ret | 268 | 能：函数体长度<=2 或仅 ret（机器码可判） | 无 decomp 体；删后无机器码字节变化，但丢失「空体」登记 | A |
| 导入 | 1 | 能：PE 导入表命中（IAT 槽/ __imp_ 转发） | 删后可能尝试定义 DLL 导入符号，链接期 LNK2001/重复定义 | C |

**合计 1909**（应=1909）。缺口：CRT/lib:缺 IDA library/段归属导出; thunk-adjthunk:需先对全量函数体做指令模式扫描（本次只抽样）; 待签名/边界:缺 std 函数边界/体形态扫描; 空体/纯ret:skip_functions 无 size 字段，需从反汇编补; 导入:需导入表导出（当前未接入）

代表条目（每桶至少 3 条；完整 samples（每桶最多 10 条）见 JSON）：

- `0x00401070` `sub_401070` reason=`crt_init` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)
- `0x004014b0` `sub_4014B0` reason=`crt_init` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)
- `0x004017d0` `unknown_libname_287` reason=`crt_runtime` skip_reason=`compiler_regenerated` 注册=None —— 依据原文：(无 source)

- `0x00401840` `thunk_00401840` reason=`compiler_thunk` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)
- `0x00401b70` `thunk_00401B70` reason=`compiler_thunk` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)
- `0x00401bb0` `thunk_00401BB0` reason=`compiler_thunk` skip_reason=`compiler_regenerated` 注册=None —— 依据原文：(无 source)

- `0x00401850` `accessor_00401850` reason=`trivial_accessor` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)
- `0x00401b80` `accessor_00401B80` reason=`trivial_accessor` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)
- `0x00404470` `accessor_00404470` reason=`trivial_accessor` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)

- `0x00404300` `nullsub_2` reason=`compiler_generated_nop` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)
- `0x004083b0` `scalar_dtor_4083B0` reason=`compiler_scalar_dtor` skip_reason=`awaiting_signature` 注册=struct:Actor::~Actor —— 依据原文： | 消双注 2026-10-17 verifier：同址已注册 Actor.~Actor（methods/functions 实证）⇒ 本条=声明收编形标 d
- `0x0040fda0` `ui_col_init_40FDA0` reason=`compiler_generated_init` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)

- `0x004221d0` `VFileSystem::_auto_4221d0` reason=`gbVFileSystem_external_class` skip_reason=`awaiting_signature` 注册=None —— 依据原文：(无 source)

## 3. `declaration_only`：128 条全量分桶

| 桶 | 条数 | 规则 | 取消后字节后果 | 裁决 |
|---|---|---|---|---|
| 只有签名无体/槽位补位 | 16 | collect 的 code 为空（体不存在）⇒ 不发定义，标记无字节作用 | 删后 code 为空仍不发体 → 无字节变化；但头声明仍由槽位契约发射 | A |
| dtor伴生产物 | 62 | ??_G/??1 伴生关系 + 一边已是 deleting 形（可由 dtor_intent 自动判定） | 删后 emit_cpp 会再发一份 dtor/??_G 定义 → C2084 或 LNK2005 重复符号 | C |
| 体借用垃圾 | 0 | source 含「体借用/垃圾/ICF/折叠/len全同」 | 若有：删后会发借用体→与真实定义重复（C2084/LNK2005） | C |
| 其它 | 11 | 槽位补齐/迁移遗留，无统一模式 | 待逐条核；当前 code 多为空，预计无字节变化 | B |
| thunk/adjthunk | 38 | sub ecx,N; jmp rel32 模式（机器码可判） | 删后会发 thunk 体，与真函数定义重复/目标不一致 → C2084/LNK2005 | C |
| 导入/转发 | 1 | __imp_/IAT 命中 | 删后会为 DLL 导入符号发定义 → LNK 错误 | C |

**合计 128**（应=128）。

代表条目：

- `UICursor` `0x00541dd9` `_todo_1DD9` —— | [vtable 合并批 2026-10-16 analyzer] 槽注册 A 级本体=other:8b 41 10 85；表 0x00570A78 认领（U
- `UICursor` `0x00541f13` `_todo_541F13` —— 修复 2026-10-17: 待 idapro decompile 定真名 + declaration_only
- `Object` `0x00411bb0` `slot_unk_1bb0` —— own_slot_backfill 20261115: 槽声明存在但实现条目缺(converge迁移/历史缺口); 名签=槽位契约/registry | dec

- `UICursor` `0x00541ffb` `~UICursor` —— | [vtable 合并批 2026-10-16 analyzer] 槽注册 A 级本体=real-method；表 0x00570AA8 认领（UICurso
- `AStarPathFinder` `0x00401030` `~AStarPathFinder` —— | 挂账③ F 案 2026-10-06：deleting-dtor 形（void* 回值+char 标志参+operator delete 体）→_scala
- `UIFrameWnd` `0x0043bb90` `~UIFrameWnd` —— | [删析构 133 正名 2026-10-17 analyzer 证据账目制] 五面卡正名：①调用者面=vtable 槽虚分派（vptr写表链）②被调用者面=


- `CEffSParticle` `0x004d5860` `CreateTask` —— (无 source)
- `CEffGroupNode` `0x004b7f70` `nullsub` —— | [vtable 合并批 2026-10-16 analyzer] 槽注册 A 级本体=nullsub-retN；表 0x0056F4B0 认领（ctor R
- `CEffgbParticle` `0x004c88c0` `Attach` —— (无 source)

- `CEffSParticle` `0x004d5850` `Create_adjthunk` —— [97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004D4FC0）⇒ 目标名 Create
- `CEffgbParticle` `0x004c88b0` `_todo_88B0` —— | [vtable 合并批 2026-10-16 analyzer] 槽注册 A 级本体=adjustor；表 0x0056F86C 认领（ctor 域 CEf
- `CEffgbParticle` `0x004c9530` `ProcCommonTask_adjthunk` —— [97 族注册 2026-10-17·裁决 A] adjustor thunk（sub ecx,imm8;jmp 0x004C8BF0）⇒ 目标名 ProcCo

- `WeatherEffectNode` `0x005420c0` `SnowDraw` —— [vtable IMPOSSIBLE 族 2026-10-17 analyzer 证据账目制] A 级 IDA：`gbSnow::Draw` thunk（__i

## 4. A/B/C 裁决表（并集=1909+128=2037）

| 类 | 含义 | 条数 | 占比 |
|---|---|---|---|
| A | 可由规则替代（可删标记） | 653 | 32.1% |
| B | 必须保留但改形态/补判据 | 1278 | 62.7% |
| C | 现在删会坏 | 106 | 5.2% |

并集校验：653+1278+106=2037。

归属细节：A=skip 的 thunk 373 + 空体 268 − type=skip 4 + declaration_only 只有签名 16 = 653；B=skip CRT 968 + 待签名 299 + declaration_only 其它 11 = 1278；C=skip 导入 1 + type=skip 4 + declaration_only(dtor 62 + thunk 38 + 导入 1) = 106。

## 5. 结论（方向性）

- **A 类占比 32.1%**，且集中在 thunk/空体（需要机器码扫描）与“体为空”两类；占比最大的 CRT/lib 968 条（50.7% of skip）**当前无法自动推导**，因为注解数据里没有 IDA library 标记/段归属/导入表。
- 因此 SoT 的形态应是 **白名单式登记 + 少数规则自动生成**，不能指望“全自动推导把 1909 压到很小”；先把 thunk/空体（641）与 dtor 伴生（62）做成自动候选，人工只审 B 类 1278 条。

## 6. 机制裁决（三选一，逐机制）

- **skip_functions：A 保留机制+把 thunk/空体 改自动推导**。最小改动：tools/annotations/auto_skip.py：反汇编扫 jmp/ret 模式，生成 skip 候选；CRT 仍白名单+library 导出补判据；风险：模式扫描误判会解禁体发射（需 check FROZEN 拦截）
- **declaration_only：A 保留机制+伴生关系自动判定**。最小改动：dtor_intent.py 扩展输出 auto_decl_only 集合；emit_cpp/check 消费同一份；风险：??_G 伴生识别错会把定义源标声明→体丢失

均选“A 保留机制+部分自动推导”，不选 B（现状成本=1278 条人工登记，其中 968 条 CRT 需要一条新判据才能自动）也不选 C（删 dtor/thunk 会产生 C2084/LNK2005）。

## 7. 复现

```bash
python3 - <<'PY'
import json, glob, collections
s = json.load(open('data/annotations/skip_functions.json'))
def bucket(e):
    r = e.get('reason','')
    if r in ('crt_runtime','crt_init','crt_builtin','std_library','stl_internal'): return 'CRT/lib'
    if r in ('compiler_thunk','thunk'): return 'thunk-adjthunk'
    if r in ('empty_stub','compiler_generated_nop','compiler_generated_init',
             'compiler_global_init_stub','compiler_float_init_stub','compiler_generated',
             'compiler_scalar_dtor','trivial_global_stub','phantom_instruction_boundary',
             'compiler-generated scalar deleting destructor'): return '空体/纯ret'
    if 'DLL' in str(e.get('source','')) or r == 'gbVFileSystem_external_class': return '导入'
    return '待签名/边界'
print('skip', len(s), collections.Counter(bucket(e) for e in s.values()))
d = 0
for f in glob.glob('data/annotations/structs/*.json'):
    for a, e in (json.load(open(f)).get('methods') or {}).items():
        if isinstance(e, dict) and e.get('declaration_only'): d += 1
print('decl', d, 'sum', len(s) + d)
PY
python3 pipeline/check_annotations.py | tail -1
```

## 8. 边界

- 判定依据以注解里的 `reason`/`skip_reason`/`source` 原文为准；本次没有对 1909 条逐一反汇编复核 thunk/空体（规则给的是可执行判据，非已逐条验证的结论）。
- `体借用垃圾` 桶实测 0 条（关键词扫描），若无命中不代表不存在，只是当前标注里没有此形态。
- **零落地现场**：本卡只新增本文与 JSON 两份文件。`git status --porcelain data/annotations/` 的 8 个 `M structs/*.json` 属 #176（已验收，mtime 2026-11-30T10:47:41）、`M globals.json` 属 #173（已验收，mtime 2026-11-30T09:33:55）；`skip_functions.json` mtime 为 2026-11-27T21:17:49、未变。本卡没有写入任何 annotations 文件，这些 M 是前卡待 PMO 提交的历史差异。
