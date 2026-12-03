# C2446/C2040 指针↔整数比较族：形态归类与分流结论

- 日期：2026-12-03
- 任务：#352（C2446/C2040 指针↔整数比较族 27+26 条：形态归类 + 通用归一，不逐行改）
- 结论：**53 条 = 27 个站点 × 两种诊断，全部是 decomp/注解类型错；本卡做 0 条生成器归一**。按 lead seq2 的分流口径交付分类表与注解修复清单。

## 1. 口径与现场

- 读数源：`data/status/probe_census.json`（`generated_at=2026-12-03T11:57:46`）。
- 计数：`grep -c C2446`=27、`grep -c C2040`=26（合计 53），与卡面一致。
- 站点：27 个 `unit:line`；其中 26 个站点两条诊断同时出现，`Scene/SceneObj.cpp:215` 只有 C2446（char*↔unsigned char* 同层不同符号）。

## 2. 按单元分类

| 单元 | 站点 | C2446/C2040 | 形态（错误原文摘要） | 归属 |
|---|---|---|---|---|
| `Combat/CCBSystem.cpp` | 2985, 3005 | 2/2 | `int (__thiscall CCBSystem::*)(...)` 与 `int (__cdecl *)(...)` 比 | 注解/签名错：`fp[]` 成员函数指针类型与调用形不一致 |
| `Misc/GeomNode.cpp` | 36 | 1/1 | `const int` ↔ `class gbChain1DNode *`（`== 43`） | decomp/注解类型错：该变量实为整数 |
| `Misc/SaleUI.cpp` | 8967 | 1/1 | `const int` ↔ `unsigned long *`（`>= 5`） | decomp 类型错：`v36` 实为循环计数 |
| `Misc/SaleUI.cpp` | 9285, 9289, 9293 | 3/3 | `const char **` ↔ `const char *` | decomp cast 错：`(const char*)a3 == (&off_56B504)[v65]` |
| `Scene/Scene.cpp` | 65 | 1/1 | `void *` ↔ `int`（`<`） | decomp/注解类型错：循环变量被标成 void* |
| `Scene/SceneObj.cpp` | 215 | 1/0 | `char *` ↔ `unsigned char *` | 注解类型错：符号性不一致（char vs unsigned char） |
| `Script/PalScript.cpp` | 773, 810, 834, 883, 914, 972 | 6/6 | `class PalScript *` ↔ `int/unsigned long` | decomp/注解类型错：一侧类型错（`m_pCurrentBlock` 或局部） |
| `Script/PalScript.cpp` | 930, 966 | 2/2 | `int **`/`int *` ↔ `unsigned long` | decomp 类型错：指针当整数 |
| `Script/ScriptSystem.cpp` | 1194, 1205, 1216, 1226, 1236 | 5/5 | `class ScriptSystem *` ↔ `int`（`(bool)x == (ScriptSystem*)y`） | decomp cast 错：两侧被 Hex-Rays 加 `(bool)`/指针 cast |
| `Script/ScriptSystem.cpp` | 101 | 1/1 | `void *` ↔ `int`（`<`） | decomp/注解类型错 |
| `free_functions.cpp` | 1511, 1518, 1521, 1543 | 4/4 | `void *` ↔ `int`（`<`） | decomp/注解类型错：循环变量被标成 void* |
| 合计 | **27** | **27/26** | — | — |

## 3. 三层取证：错在 decomp 就已是错

代表性的三条，decomp 原文本身已带错型：

- `Misc/GeomNode.cpp:36` ← `asm/pal3/decomp/GeomNode_InitFromFilegbGeomNode_const_int_00429af0.json:16`：`if ( pGeomNode->gbChain1DNode == 43 )`——成员被当作整数与 43 比；生成码把它落成 `(gbChain1DNode*)pGeomNode == 43`。
- `Misc/SaleUI.cpp:9285` ← `asm/pal3/decomp/SaleUI_sub_46B4B0_0046b4b0.json:812`：`else if ( (const char *)a3 == (&off_56B504)[v65] )`——decomp 自带 `(const char*)` cast，右侧是 `const char**`。
- `Combat/CCBSystem.cpp:2985` ← `asm/pal3/decomp/CCBSystem_CreateRoleStateObjCCBRoleState_00515ac0.json:9`：`(int (__thiscall *)(CCBSystem *__hidden, int, tagCmdData *))i->fp[0] != CCBSystem::PassCmdToThread_5200`——decomp 把成员指针 cast 成 cdecl 形后与成员函数名比。

⇒ 生成器只是把这些 decomp 表达式原样发出；在这三层里，**cast/类型错在 decomp 之前就存在**，生成期补 cast 只能让编译通过、掩盖错误。

## 4. 为什么不做生成器归一（0 条修复）

- `P == 43`、`P >= 5`、`void* < int`：`P` 在真实代码里是整数；补 `(int)` 会把「指针值」当整数比较，语义错。
- `const char*` vs `const char**`：两者差一级间接，补 cast 等于凭空选一边；真实语义要靠注解/decomp 重导。
- 成员函数指针 vs cdecl 函数指针：类型族不同，补 cast 不改变调用约定。
- 因此按 lead seq2 的分流第 3 条：**0 条生成器修复，交分类表 + 清单**；未加任何 cast 掩盖。

## 5. 读数（未改代码，读数不降）

- `census`：229 单元 / **ok 182** / fail_own 47 / sum_errors **427**（目标 ok≥182、sum≤427 均满足；C2446/C2040 未下降，符合「0 修复」交付方式）。
- `python3 pipeline/check_annotations.py` 尾行：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
- `git status` 本卡：只有本 doc（无代码/注解改动）。

## 6. 交新注解修复卡的清单（18 站点 / 36 诊断）

| 分类 | 站点 | 建议方向 |
|---|---|---|
| A 指针-非零常量/循环变量（16 诊断） | GeomNode:36、SaleUI:8967、Scene:65、ScriptSystem:101、free_functions:1511/1518/1521/1543 | 先查 decomp 该表达式两侧原声明：`pGeomNode`/`v36`/循环变量改整数类型（不是改生成器） |
| B 指针 vs int 变量（16） | PalScript:773/810/834/883/914/972/930/966 | 定 `m_pCurrentBlock` 与 `v*` 局部哪个是整数；`int**/int*` 与 `unsigned long` 侧按 decomp 重导 |
| C 成员函数指针（4） | CCBSystem:2985/3005 | `fp[]` 元素类型与 `PassCmdToThread_5200` 等真实签名对齐（thiscall 形） |
| D char\* vs char\*\*（6，生成期可归一但语义不确定） | SaleUI:9285/9289/9293 | 确认 `off_56B504` 元素类型后改 decomp/注解，不补 cast |
| E bool vs 指针（10，cast 是 decomp 产物） | ScriptSystem:1194/1205/1216/1226/1236 | 按 decomp 原文重导（`(bool)` 是 Hex-Rays 生成，不是源码） |
| F 符号性（1） | SceneObj:215 | `char*` 与 `unsigned char*` 选一侧（建议按被调侧注解） |

## 7. 边界与复现

- 只读：未改 `pipeline/gen/`、未改注解、未跑 codegen/probe/match。
- 复现：`python3 - <<'PY'`（见 §2 的提取脚本，按 `probe_census.json` 的 `s2.results[].errors[].code` 过滤 C2446/C2040）；`python3 pipeline/check_annotations.py | tail -1`。
- 限制：`s2.results[].errors[]` 的 `msg` 是 VC6 原文；行号对应 11:57:46 那棵树，后续 codegen 会让行号漂移，复核请以同代 census 为准。
