# plan 层 declaration_only 147 条合法性审计

生成时间：2026-12-08T23:0x+08:00
性质：只读审计；未改 plan、注解、生成树。写域仅本文件、`data/status/declaration_only_audit.json`、`tools/audit_declaration_only.py`。

## 0. 人口口径（147 的来历）

仓库没有单一 `declaration_only=147` 文件，147 是两处 plan 记录之和：

| 来源 | 条数 |
|---|---:|
| `data/annotations/decompile_plan/entity_decisions.json`，`reason=declaration_only` | 109 |
| `data/annotations/decompile_plan/external_exclusions.json`，`reason=declaration_only` | 38 |
| **合计** | **147** |

复跑：`python3 tools/audit_declaration_only.py`。脚本按 `reason == "declaration_only"` 两处取并集，输出 `population=147`。

## 1. 结论总表

| 桶 | 条数 | 含义 |
|---|---:|---|
| A 正当排除 | 135 | 编译器产物 / thunk / IAT 跳板 / 空桩 / 槽声明，维持 declaration_only 正确 |
| B 可疑过度排除 | 4 | 有独立真实体，且对应符号仍在 `link_census.unresolved` |
| C 两难 | 8 | 有体但无对应 unresolved，或身份/产物属性两可 |
| **合计** | **147** | 100% |

A 的机器形分布（同一行可有多标签时以首形计）：

| 机器形 | 条数 | 判据 |
|---|---:|---|
| real_body + 产物证据 | 67 | 注解有 role/product_of/flags=deleting，或 source/name_note 明写“声明收编/declaration_only” |
| iat_jump | 28 | 首指令 `jmp ds:<IAT>`，导入跳板 |
| this_adjust | 22 | 首 `sub ecx,imm` 后 `jmp`，this 调整 thunk |
| tiny_accessor | 10 | ≤2 条指令即 ret 的访问器/转发桩 |
| thunk_jmp | 4 | 首指令直接 jmp |
| empty_stub | 2 | 首指令 ret |
| no_instructions | 2 | 地址不在 `.text` 指令流（仅声明/槽） |

B 与 C 的判据见下两节；A 的逐条 `instruction` 原文在 JSON `rows[].instruction`。

## 2. B 类：4 条，可支撑一次恢复发射实验

| # | VA | 类/方法 | 首指令（`_disasm_cache`） | 预期符号 | refs |
|---|---|---|---:|---|
| 1 | `0x004422e0` | `ResetContainerState`（自由函数） | `51 push ecx; 56 push esi; 8b f1 mov esi,ecx` | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | **33** |
| 2 | `0x0042c1c0` | `CheckUIVisible`（自由函数） | `8a 81 ad000000 mov al,[ecx+0xad]; 84 c0 test al,al` | `?CheckUIVisible@@YA_NH@Z` | 1 |
| 3 | `0x004530c0` | `SceneObj::_init_4530c0` | `51 push ecx; 53 push ebx; 55 push ebp; 56 push esi` | `?_init_4530c0@SceneObj@@QAEXPBD@Z` | 1 |
| 4 | `0x00456e20` | `PauseAllStreams`（自由函数） | `53 push ebx; 8b 5c2408 mov ebx,[esp+8]` | `?PauseAllStreams@@YAXPAXE@Z` | 1 |

- 4 个符号都在当前 `data/status/link_census.json`（generated_at `2026-12-08T22:26:42`）的 `unresolved` 中；按引用行合计 **36 行**（唯一符号 4 个）。
- 恢复实验建议先做 **`ResetContainerState`（33/36 行）**：它单独覆盖本次 B 的 92% 引用行；若恢复后 link 的 unresolved 下降 ≥33，再扩到其余 3 条。恢复方式只能是“从 plan 排除表移除该 VA / 让发射器保留该定义”，本卡只给清单，不改 plan。
- 预期符号是用 `provenance` 的类/方法名对 `unresolved` 的 mangled 键做 `?Method@Class@@` / `?Method@@` 匹配得到的，JSON 里 `unresolved_symbols` 保留完整符号，可逐条 grep。

## 3. C 类：8 条两难

| VA | 类/方法 | 首指令 | 两难点 |
|---|---|---|---|
| `0x0043b4d0` | `UIScenePanel::~UIScenePanel` | `56 push esi; 8b f1 mov esi,ecx; c7 06 90ac5600 mov [esi],0x56ac90` | 有真实 dtor 体（写 vptr），但注解未标 role/product_of，且当前无同名 unresolved；可能是已发射的 complete dtor，不能仅凭 plan 排除断定错 |
| `0x00446200` | `CCBUIPanel::~CCBUIPanel` | `6a ff push -1; 68 59025600 push 0x560259; 64 a1 ...` | SEH 形 dtor 体；同址无 unresolved，需先确认是否已由 `??1` 产物发射 |
| `0x0047e910` | `LineupUI::~LineupUI` | 同上 SEH 形 | 同上 |
| `0x004b7ba0` | `UI3DModelNode::ClearBoneMatrices` | `57 push edi; 8b 7c2408 mov edi,[esp+8]; b9 13000000 mov ecx,0x13` | 真实循环体（0x13 次），但当前链接无该符号引用；可能是死代码/内联后无外部引用 |
| `0x004cded0` | `CEffMgr::InitEffClass` | `56 push esi; 6a00 push 0; 6a00 push 0; 8b f1 mov esi,ecx` | 真实初始化体，但符号当前无人引用；需判断是否被同类其它入口替代 |
| `0x0052b9a0` | `SceneVisNode`（无名方法） | `8a 0d 8e598901 mov cl,[0x189598e]; b0 01 mov al,1` | 读全局+返回常量，可能是访问器；plan 无方法名，身份两可 |
| `0x0052ba00` | `SceneVisNode`（无名方法） | `d9 05 bc075700 fld [0x5707bc]; dc c0 fadd st0,st` | 单浮点计算，可能是内联后的残体；无 unresolved |
| `0x00551c66` | `MagicUI::InitComItem` | `0f 0e femms; ...` | 含 3DNow! `femms`，VC6 无此内置（历史 skip_reason 已记录），恢复会引入不可编译指令 |

C 的共同点：机器码像真实函数，但“是否应单独发射”缺少第二证据（当前无 unresolved 引用 / 产物身份未闭合），因此不并入 B 的恢复实验。

## 4. 只读与复跑

- `git status --porcelain -- data/annotations/decompile_plan data/annotations/structs data/annotations/functions.json` 为空。
- `git status --porcelain` 仅本卡 3 个写域文件；共享树其它脏文件为他人并行任务。
- JSON 字段：`population`、`counts`、`source_counts`、`by_kind`、`unresolved_total`、`rows[]`；每行含 `va/class/method/rule_fired/source/provenance/body_kind/instruction/unresolved_symbols/unresolved_refs/bucket/why`。
- 复跑命令：`python3 tools/audit_declaration_only.py`，应打印 `population 147, A135/B4/C8`。
