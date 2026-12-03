# 管线「按符号名匹配」技术债体检（#365，只读）

> 口径：只读扫描当前工作树（`pipeline/gen/`），命中数用 `grep -c/-rc` 实数并附命令；本卡只新增本文件，不改代码/注解，不跑 apply/export/codegen/probe/match。

## 0. 结论

7 类名字匹配债，判定（rev5 复核后）：**A 应删 1（#1）· B 应迁注解 1（#2）· C 应保留 5（#3/#4/#5/#6/#7）**。
删除顺序：`textutil._GLUE_NAMES`（零命中）→ `reattrib.ROUTED_BATCH0_NAMES`（迁 decompile_plan）；其余 5 类保留。

## 1. 逐条清单

| # | file:line | 表/规则 | 当前树命中 | 判定 | 依据（删掉会怎样 / 迁到哪） |
|---|---|---|---|---|---|
| 1 | `pipeline/gen/textutil.py:65` | `_GLUE_NAMES = ('00431D90','00431DB0','004B6D70','004BFD60')` 按地址串删 SingletonThunk 胶水声明（`:68` 正则） | 四个地址各自 `grep -rl "SingletonThunk_<id>" pal3/src \| wc -l` = **0/0/0/0**；一条覆盖四者 `grep -rlE "SingletonThunk_(00431D90|00431DB0|004B6D70|004BFD60)" pal3/src \| wc -l` = **0** | **A 应删** | 现树已无按该形命名的胶水声明；删正则只影响这 4 个 ID 串，零站点；若将来重现，应由 thunk 身份注解（`product_of/kind`）表达 |
| 2 | `pipeline/gen/reattrib.py:44` | `ROUTED_BATCH0_NAMES` 29 个名字（`:165` G5：batch0 scope 且 name 不在表内则跳过路由） | 表 29 项；路由入口 1 处（`grep -c ROUTED_BATCH0_NAMES pipeline/gen/reattrib.py`=2） | **B 迁注解** | 迁到 `data/annotations/decompile_plan/entity_decisions.json` 增加 `route_batch0: true`（或 plan 的 batch 字段），按 VA 而非名字路由；删表则 batch0 的 29 个 thunk 目标不再进入路由（`reattrib._route` 走不到 G5 分支），需 plan 里先补齐；影响 1 文件 |
| 3 | `pipeline/gen/stages/stage5_fixup.py:809` | `_PTR_RETURN_FUNCS = {'operator new','GetDlgItem','malloc','calloc'}`（`:961/:973` 按名判返回指针） | 当前树（2026-12-03 18:30 重取）：`operator new` **363**、`GetDlgItem` **512**、`malloc` **28**、`calloc` **3**；命令=`grep -rc "<name>" pal3/src --include=*.cpp --include=*.h \| awk -F: '{s+=$2} END{print s}'`。另：decomp 语料口径为 413/543/22/3（reviewer 引用的 326/510/23/3 是更早一轮树，本卡以本行为准） | **C 保留** | CRT/SDK 事实：`operator new`/`malloc`/`calloc` 返回 `void*`、`GetDlgItem` 返回 `HWND`，不是游戏实体；改注解表达需新增「外部函数原型表」字段（annotations 无 external_fn 维度）；误删会把返回指针当 int（C2440 族复发） |
| 4 | `pipeline/gen/stages/emit_cpp.py:754` | `_STRING_PRIVATE_HACK`：文件内容含 `_Tidy(` 时在文件头注入 `#define private public`（`:1072/:1214`） | **13 文件**（`grep -rl "_Tidy(" pal3/src --include=*.cpp --include=*.h \| wc -l`=13）、**41 处**（`grep -ro "_Tidy(" pal3/src --include=*.cpp --include=*.h \| wc -l`=41） | **C 保留（限期迁 include 层）** | VC6 `<string>` 把 `_Tidy` 设 private 是 CRT 事实；`#define private public` 是编译面 workaround，不是名字匹配游戏实体。建议后续迁到统一 `string_compat.h`（或 SDK 头 shim）里一次定义，但不在本卡删；误删则这 13 文件里 `_Tidy` 调用 C2248。**若改成注解表达**：注解层缺「CRT 访问控制/shim 定义」维度（现有类/成员/全局字段表达不了私有访问控制），只能保留 include 层 shim |
| 5 | `pipeline/gen/ast_transform.py:894` | `_WINQAPI_FN_NAMES = ('lstrcatA','lstrcpyA','lstrcmpA','lstrlenA','wsprintfA')`（fnptr cast 补 `__stdcall`） | 树命中 `lstrcatA 40 / lstrcpyA 135 / lstrcmpA 12 / lstrlenA 7 / wsprintfA 0`（`grep -rc` 求和，命令见 §3） | **C 保留** | Win32 导入名是外部 SDK 事实；删则这些 fnptr cast 变 cdecl、清栈错；改注解需「外部 API 调用约定」字段（同 #3） |
| 6 | `pipeline/gen/stages/emit_headers.py:38` | `_MACRO_CONFLICT_NAMES` 10 个 Win32 API 名（宏/成员冲突检测，`:3630/:4235`） | 10 项；使用点 2 处 | **C 保留** | 宏名单是 SDK 头事实（`CreateWindow` 等确为宏）；删则宏/成员冲突检测失明。**若改成注解表达**：缺 `builtin_api`/`external_macro` 这一类「外部符号表」维度（annotations 现在只有类/成员/全局，这 10 个名字不是任何游戏实体），只能保留 |
| 7 | `pipeline/gen/data.py:540-575` | 短名注册：`_short_candidates` 由 skip thunks 的 `target_name` 动态派生，只在「目标唯一」时建短名（`:554-575`）；`data.py:555` 注释里 `CCBAI` 只是举例，**没有 `MoveWindow` 特例写死** | 两特例 grep `'CCBAI'.*'MoveWindow'`=**0**；短名表无静态字面量（动态派生） | **C 保留（不是名字匹配债）** | 它是从注解 skip 数据派生的通用逻辑，不是硬编码名单；「若改成注解表达」无需新字段——现状已由数据驱动；删它会丢短名到目标的唯一映射 |

## 2. 删除顺序与影响面

1. **`textutil._GLUE_NAMES`（A）**：零命中，删正则 2 行；影响 `textutil.py` 1 文件，0 站点。
2. **`reattrib.ROUTED_BATCH0_NAMES`（B）**：先给 29 个名字补 `decompile_plan` 的 `route_batch0` 标（按 VA），再把 G5 改成读 plan；影响 `reattrib.py` 1 文件 + plan 1 份（29 行）；删早了会让这 29 个 thunk 目标丢路由。
3. **`data.py` 短名（C）**：经复核不是硬编码名单（动态派生 + 唯一目标门），**不删**；删除顺序里取消此项。
4. **保留类（C）**：`_PTR_RETURN_FUNCS`、`_WINQAPI_FN_NAMES`、`_MACRO_CONFLICT_NAMES`、`_STRING_PRIVATE_HACK` 不动；若将来要做「外部函数原型/调用约定」注解维度，再统一迁。

## 3. 复现命令

```bash
# 表位置
grep -n "ROUTED_BATCH0_NAMES\|_GLUE_NAMES\|_PTR_RETURN_FUNCS\|_STRING_PRIVATE_HACK\|_WINQAPI_FN_NAMES\|_MACRO_CONFLICT_NAMES" -r pipeline/gen --include=*.py
# 树命中
grep -rlE "SingletonThunk_(00431D90|00431DB0|004B6D70|004BFD60)" pal3/src | wc -l  # 0
grep -rl "_Tidy(" pal3/src --include=*.cpp --include=*.h | wc -l  # 13
grep -ro "_Tidy(" pal3/src --include=*.cpp --include=*.h | wc -l  # 41
for n in lstrcatA lstrcpyA lstrcmpA lstrlenA wsprintfA; do grep -rc "$n" pal3/src --include=*.cpp --include=*.h | awk -F: '{s+=$2} END{print s}'; done
grep -rn "'CCBAI'.*'MoveWindow'" pipeline/gen/data.py  # 0 行；短名为动态派生
```

## 4. 边界

- 只读：仅新增本文件；`git status` 本卡仅 `?? docs/audit/2026-12-03-name-based-rules-audit.md`。
- 名字匹配债的「7 类」按当前 `pipeline/gen/` 现存的名字表/正则枚举；若与 lead 任务描述的分类有出入，以本表 `file:line` 逐条为准（每条可独立认领）。
- 未评估 `data/annotations` 侧的 `known_classes`/`prefix` 类名单（不属本卡「管线」范围）。
