# CCBStage / CCBStageCam 两失败单元逐条归因（只读）

- 读数：`data/status/probe_census.json` `generated_at=2026-12-09T10:29:52`，S2 `231/220/11`。
- `CCBStage.cpp` 11 条，`CCBStageCam.cpp` 1 条，共 12 条。
- 方法：每条错误取 `probe_census` 的 `文件:行` + 生成源上下文，向上读最近的 `// 0x...` 函数头；再回 `asm/pal3/decomp/*.json` 对照 Hex-Rays 原文。
- 本卡只读，未改注解/源码/生成器。

## 1 汇总

| 归因 | 条数 | 含义 |
|---|---:|---|
| A 注解可表达 | 1 | 改成员类型即可消错 |
| B codegen 渲染 | 6 | Hex-Rays 原文正确，生成器把类型/调用写坏 |
| C 生成器缺发射/类型映射 | 3 | 退役类型未映射、基类 ctor 未发（3 条同一根因） |
| D Hex-Rays/无解 | 2 | Hex-Rays 原文本身引用未声明符号 |
| 合计 | 12 | |

**可落注解人口数：1**（`nEffLinker`）；其余 11 条不是注解能单独表达的。

## 2 逐条清单

| # | 文件:行 | 错误 | 函数 VA | 归因 | 可执行处方 |
|---:|---|---|---|---|---|
| 1 | CCBStage.cpp:3174 | C2440 gbVec3D→float | 0x004FDFC0 `ProcWait(int)` | B | 生成器在局部 `gbVec3D v20` 赋值处插入 `*(float*)&v20=(float)(*(gbVec3D*)...)`；应保留结构体整体赋值（decomp 第40行 `v20 = *(gbVec3D*)...`），修 stage4 局部类型传播。 |
| 2 | CCBStage.cpp:5248 | C2440 unsigned long→PMF | 0x005015C0 `SetupCombatAction(int)` | B | decomp 第21/30行：`v21` 是 `unsigned int`、`v30` 是 `unsigned int (__thiscall*)(CCBStage*,int)` 原始函数指针；生成器把 `v30=v21` 写成成员指针类型。应把 `__thiscall` 隐藏 this 指针降为 4 字节 raw fnptr，不生成 PMF。 |
| 3 | CCBStage.cpp:5250 | C2440 PMF→int | 0x005015C0 同上 | B | 同上；`(int)v30` 转换不应经过 PMF。修复 #2 后本条同消。 |
| 4 | CCBStage.cpp:6561 | C2227 `((int)this)->ProcessKeyboard` | 0x00504C50 `ProcessQueuedCommand(int)` | B | decomp 第51行是 `j_InputSystem::ProcessKeyboard((int)this,...)` 全局调用；生成器把全局函数识别成成员调用。应发 `j_InputSystem::ProcessKeyboard(v6,...,this)`，不改注解。 |
| 5 | CCBStage.cpp:8303 | C2440 cdecl fnptr→PMF | 0x0050B430 `FindFreeSlot(int)` | **A** | `tagStageSubTask.json:0x38 nEffLinker` 现为 `int`；decomp 第25行把它当 `int (__thiscall *)(char*,int)` 原始函数指针。把该成员注解为 raw `int (__thiscall *)(char *, int)`（或等价的 4 字节 fnptr 视图），赋值与调用可编译；这是本批唯一可落注解项。 |
| 6 | CCBStage.cpp:8581 | C2064 term not function | 0x0050B580 `ProcPursueRole(int,int,char)` | B | decomp 第201/202行：`v44` 是函数指针的指针，原文 `return (**v44)(v44,0)`；生成器输出 `(**v44)((v44)(v44),(0)(0))`，把参数也强制成函数类型。应按 raw cast 发 `(*(int (__thiscall***)(...))v44)` 一次调用。 |
| 7 | CCBStage.cpp:10069 | C2065 `aWd` | 0x0050E550 `ResolveActionEffect(int)` | D | decomp 第146行 `sprintf(..., aWd, v19)`，但 `aWd` 不在任何局部/全局声明中（Hex-Rays 字符串标签未落声明）。需从 IDB/PDB 取字符串符号并生成 `extern char aWd[]`，或手写源补声明；纯注解改不了。 |
| 8 | CCBStage.cpp:10247 | C2065 `UISystem` | 0x0050EB00 `ProcessSlotAction(int)` | C | `UISystem` 已按仓库定谳退役并入 `Scene`（`Scene.json` members_note），生成器仍按旧名发类型。应把 `UISystem` 类型映射到 `Scene`（或生成 forward alias），否则该行 3 个错误（C2065/C2059/C2653）都来自同一退役名。 |
| 9 | CCBStage.cpp:10247 | C2059 syntax `)` | 同上 | C | 同 #8，别名修复后同消。 |
| 10 | CCBStage.cpp:10247 | C2653 `UISystem` not class | 同上 | C | 同 #8。 |
| 11 | CCBStage.cpp:10258 | C2065 `aWe` | 0x0050EB00 同上 | D | decomp 第82行 `sprintf(..., aWe, ...)`，`aWe` 同样未声明；与 #7 同类，需字符串符号表/手写声明。 |
| 12 | CCBStageCam.cpp:2012 | C2512 RoleCamera no default ctor | 0x00504E70 `CCBStageCam::CCBStageCam()` | B | `CCBStageCam : public RoleCamera`，`RoleCamera` 只有 `gbCamera(gbGfxManager*)` 链、无默认 ctor；生成 ctor 未发基类初始化。应在生成 ctor 发 `: RoleCamera(...)`（或给 RoleCamera 增显式默认 ctor 并证明二进制无额外调用）。 |

## 3 结论与建议

1. 12 条里 **11 条是生成器/Hex-Rays 组合问题**，只有 `nEffLinker`（#5）是纯注解可表达；因此“注解能消多少”上界=1，不要按 12 条开注解批量卡。
2. 三个同根因簇优先：PMF/PMD 降级（#2/#3）、`j_` 全局调用（#4）、`UISystem` 退役映射（#8–#10）。修生成器一处可覆盖多行。
3. #7/#11 是 Hex-Rays 自身引用未声明字符串标签，归 D；要么补 IDB 字符串符号表，要么手写源，不应伪装成注解问题。
4. #12 是类层次/生成器问题；改 `RoleCamera` 默认 ctor 会引入二进制中不存在的基类调用，须先证明 0x504E70 是否真的无基类调用，再决定发空初始化还是发 `gbCamera` 默认构造。

## 4 复跑

```bash
python3 pipeline/probe_compile.py s2
python3 -c "import json;c=json.load(open('data/status/probe_census.json'));print(c['generated_at']);[print(r['unit'],e['line'],e['code'],e['msg']) for r in c['s2']['results'] if 'CCBStage' in r['unit'] for e in r.get('errors',[])]"
```
