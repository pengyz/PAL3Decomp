# 链接层 missing-def 三桶划分与 Top20 应落点（rev2 修订）

- 任务：#540（只读）；写域：本 doc 与 `data/status/link_missing_def.json`。未改注解、未跑 apply/export/codegen/probe/match。
- 数据源：`data/status/link_census.json`，`generated_at` = **2026-12-07T15:24:48**；`data/status/link_missing_def_buckets.json`（frozen 2026-12-07T11:16:03）提供逐符号 `kind/bucket/decl_text`。
- 口径：当前 unresolved 与 frozen 行 JOIN，取 `kind=method` 且 `bucket=no_definition`；`decl_text` 含 virtual 且槽地址=0x55434f → B，其余 virtual → A（其中槽指令是 `jmp DWORD PTR ds:` 的标 `A/iat_thunk`），非 virtual → C（有地址标 `C/entry_present`，无地址标 `C/no_decl_addr`）。

## 0. 人口对账（可复现）

| 项 | 值 |
|---|---|
| frozen 行 | 978 |
| 当前 unresolved unique | 917 |
| 交集 | 826 |
| frozen 掉出 current | 152 |
| 新增（current 不在 frozen） | 91，其中类方法 78；78 里 35 能 grep 到 `Class::Method(` 文本 |
| 本卡人口：frozen 里 `kind=method & bucket=no_definition` | **315** |
| 其中 current 仍有 | **299** |
| 其中掉出 current | **16** |

**308 的处置**：308 是 `2026-12-06-link-unresolved-buckets.md:24` 的旧 census 数；旧快照**没有随附 308 行清单**，当前只能按 frozen 文件重放。本文所有表以**当前可复现的 299** 为准；要严格复现 308，需重放 11:16 census（另开卡，不在本卡写域）。

## 1. 三桶与子型

| 桶 | 条数 | 判据 | 代表符号 |
|---|---|---|---|
| A 派生头重声明继承槽 | 284 | virtual，槽地址≠0x55434f；子型 code_slot 231/iat_thunk 53 | `UIFrameWnd::Create`(7)、`CEffObj::UpdateFrame`(5)、`PAL3VisNode::slot_1`(B) |
| B 纯虚/purecall 槽 | 6 | virtual，槽地址=0x0055434f | `CEffObj::AllocEffect`(5)、`PAL3VisNode::slot_1`(5) |
| C 非虚/无槽地址（混合） | 9 | 非 virtual；entry_present 6/no_decl_addr 3 | `UIFrameWnd::BBB0`(entry_present)、`CCBStage::PlaySoundA`(no_decl_addr) |
| **合计** | **299** | A+B+C | 与 JSON rows 一致 |

C 桶不再统一叫“生成器漏定义”：6 条已有注解 entry、3 条连声明地址都没有，处置路径不同（见 §3）。

复现命令：

```bash
python3 - <<'PY'
import json,re,collections
c=json.load(open('data/status/link_census.json'))['unresolved']
old={r['symbol']:r for r in json.load(open('data/status/link_missing_def_buckets.json'))['rows']}
xs=[]
for s,w in c.items():
    r=old.get(s)
    if not(r and r['kind']=='method' and r['bucket']=='no_definition'): continue
    m=re.search(r'0x([0-9a-fA-F]+)',r['decl_text'] or ''); a=(m.group(1).lower().lstrip('0') if m else '')
    b='B_pure_virtual' if 'virtual' in (r['decl_text'] or '') and a=='55434f' else ('A_inherited_slot_redecl' if 'virtual' in r['decl_text'] else 'C_generator_missing')
    xs.append((s,len(w),b))
print(len(xs),collections.Counter(x[2] for x in xs))
PY
```

## 2. 前 20 符号应落点

| # | mangled | 类 | 成员 | 桶/子型 | 应落注解/发射点 |
|---|---|---|---|---|---|
| 1 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIFrameWnd | Create | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445b90） |
| 2 | `?AllocEffect@CEffObj@@UAEPAXXZ` | CEffObj | AllocEffect | B/ | 纯虚/purecall 槽 0x55434f；不生成定义，vtable 保持 purecall |
| 3 | `?DestroyEffect@CEffObj@@UAEXXZ` | CEffObj | DestroyEffect | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x401800） |
| 4 | `?GetType@PalScriptWaitObj@@UAEXXZ` | PalScriptWaitObj | GetType | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x44ab00） |
| 5 | `?UpdateFrame@CEffObj@@UAEXM@Z` | CEffObj | UpdateFrame | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x4af760） |
| 6 | `?UpdateFrame@PalScriptWaitObj@@UAEXXZ` | PalScriptWaitObj | UpdateFrame | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x4af760） |
| 7 | `?slot_1@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_1 | B/ | 纯虚/purecall 槽 0x55434f；不生成定义，vtable 保持 purecall |
| 8 | `?BBB0@UIFrameWnd@@QAEXXZ` | UIFrameWnd | BBB0 | C/entry_present | 注解已有 entry 但未发射：查 decompile_plan/role 路径（见 §3） |
| 9 | `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIListBox | Create | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445b90） |
| 10 | `?HideAll@UIListBox@@UAEXXZ` | UIListBox | HideAll | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x43de40） |
| 11 | `?Create@UIProgressBar@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIProgressBar | Create | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445b90） |
| 12 | `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UITextArea | Create | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445b90） |
| 13 | `?OnMessage@UIProgressBar@@UAEHHIH@Z` | UIProgressBar | OnMessage | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445d10） |
| 14 | `?OnMessage@UITextArea@@UAEHHIH@Z` | UITextArea | OnMessage | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445d10） |
| 15 | `?ShowClipped@UIFrameWnd@@UAEXH@Z` | UIFrameWnd | ShowClipped | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445e70） |
| 16 | `?ShowClipped@UIProgressBar@@UAEXH@Z` | UIProgressBar | ShowClipped | A/code_slot | 派生头重声明继承槽；删/标 declaration_only，调用回退基类符号（slot 0x445e70） |
| 17 | `?slot_2@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_2 | A/iat_thunk | IAT thunk（`jmp DWORD PTR ds:0x56a…`），槽由 import 提供；**不适用**“回退基类函数体” |
| 18 | `?slot_5@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_5 | A/iat_thunk | IAT thunk（`jmp DWORD PTR ds:0x56a…`），槽由 import 提供；**不适用**“回退基类函数体” |
| 19 | `?slot_6@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_6 | A/iat_thunk | IAT thunk（`jmp DWORD PTR ds:0x56a…`），槽由 import 提供；**不适用**“回退基类函数体” |
| 20 | `?slot_7@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_7 | A/iat_thunk | IAT thunk（`jmp DWORD PTR ds:0x56a…`），槽由 import 提供；**不适用**“回退基类函数体” |

第 17–20 行（`PAL3VisNode::slot_2/5/6/7`）实测是 IAT thunk：

```text
542102: ff 25 88 a2 56 00   jmp DWORD PTR ds:0x56a288
54210e: ff 25 a4 a3 56 00   jmp DWORD PTR ds:0x56a3a4
542114: ff 25 a8 a3 56 00   jmp DWORD PTR ds:0x56a3a8
54211a: ff 25 ac a3 56 00   jmp DWORD PTR ds:0x56a3ac
```

它们不是基类函数体，“调用回退基类符号”不成立；应归 A/iat_thunk，由 import 提供。全 A 桶 284 条里 iat_thunk 共 53 条，其余 231 条才是可回退的 code_slot。

## 3. 两条只读推演（真实改点）

### 3.1 `UIFrameWnd::BBB0` 0x0043bbb0（entry 存在、被发射路径排除）

- `data/annotations/structs/UIFrameWnd.json` **已有** `methods["0x0043bbb0"]`：`name=BBB0`、`role=complete_dtor`；所以“缺注解条目”是错的。
- 真实机制：`pipeline/gen/stages/collect.py:405-411` 的 `_is_synthetic_product()` 把 `role in (adjustor_thunk, complete_dtor, deleting_dtor)` 且名不以 `~` 开头的体判为编译器伴生体，`continue` 跳过 ⇒ 不发射 `UIFrameWnd::BBB0` 定义。二进制体 `mov [ecx],0x56acb8; jmp 0x445b40`（vptr+尾调基类 ctor）也支持它是 ctor 产物，不是普通成员。
- 只读推演：正确改点不是补条目，而是删 `pal3/src/Misc/UIFrameWnd.h:28` 的声明（或把 role 改为非伴生角色并核实调用语义）；前者会让该 mangled 符号不再被引用，后者才会让 collect 生成定义。两者本卡都不执行。

### 3.2 `UIScenePanel::OnMessage` 0x0044dfc0（注解/decomp 有，走错发射路径）

- `data/annotations/structs/UIScenePanel.json` 有 `methods["0x0044dfc0"]`（flags `override`），`asm/pal3/decomp/sub_44DFC0_0044dfc0.json` 也有完整体。
- **真实机制（不是“缺 plan”）**：decomp JSON 的 `name` 是裸 `sub_44DFC0`（无 `::`），`pipeline/gen/stages/collect.py:571` 的 `else: free_funcs.append(...)` 把它送进自由函数路径；生成树里因此是 `pal3/src/free_functions.h:263` 的 `int sub_44DFC0(UIScenePanel *_this, ...)` 声明，而 `free_functions.cpp` 没有对应定义、`UIScenePanel.cpp` 也没有 `OnMessage` 定义。`PlanStore` 只有排除/declaration_only/import 面，无条目=默认发射，所以补 plan 不会生效。
- 只读推演（二选一）：①把 decomp `name` 归一成 `UIScenePanel::OnMessage`，让 collect 走成员路径（`collect.py:465+` P-A5）；②改 `collect.py:571` 的自由路径，使其在该地址有注解 method 时优先走成员路径。两者都需后续卡实施；本卡只指到行，不改文件。

## 4. 边界

- C 桶 6 条 entry_present 中，BBB0 属 `_is_synthetic_product` 伴生体跳过；UIScenePanel OnMessage 是 decomp 裸名走 `collect.py:571` 自由函数路径，不是缺 plan；其余逐条查 role/发射路径，不能统一称“生成器漏定义”。
- A 桶 53 条 IAT thunk 不能按继承槽处置；需要 import 侧或接受其 unresolved（由 SDK DLL 提供）。
- 本卡只读；JSON 与 doc 同源。

## 5. 复跑/自检

```bash
python3 -m json.tool data/status/link_missing_def.json >/dev/null
python3 - <<'PY'
import json; d=json.load(open('data/status/link_missing_def.json')); print(len(d['rows']), d['counts'])
PY
git status --porcelain | grep -E 'link-missing-def|link_missing_def'
```

## 6. 只读边界与并发说明

本卡只新建两个写域文件；`git status` 另外的改动来自 lead/并发窗口（`probe_census.json` mtime 18:49、生成树 18:54/18:55 均在 claim 18:28 之后，`pipeline/` 不属本卡写域）。本卡没有对它们执行写操作，也没有跑 `apply/export/codegen/probe/match`。

## 7. 数据源时间

- `link_census.json` `generated_at` = 2026-12-07T15:24:48。
- `link_missing_def_buckets.json` frozen `generated_at` = 2026-12-07T11:16:03。
