# `std::_Xlen` / `std::_Xran` 直调形态定谳方案（#230 ②，只写方案不落地）

时点：2026-12-01 13:46（树为 #228 验收树 234/165/772）
写域：本文件 + `data/annotations/functions.json`（#230）；不碰 `pipeline/gen/**`。

## 0. 现状（先核现场，不沿用卡面旧描述）

- `std::_Xlen(` 在 `pal3/src` 的直调形：**0 条**。`#228` 的 `_fix_zero_param_calls`
  （读 VC6 系统头零参声明名集合，把 `name(<残留实参>)` 收成 `name()`）已把
  `CCBResultWindow.cpp` 的 `std::_Xlen(v2);` 变成 `std::_Xlen();`，5 个单元转 ok。
- `std::_Xran()` 直调形仍有 10 处（Config/PAL3/SceneObj×5/PalScript×2/String），
  均已是无参形，编译通过，不产生 C2660。
- 因此：**当前树没有需要剥离的直调形**；本文件是「语料重新暴露直调形时」的机制定谳，
  不是本轮修复项。卡面「现状有 `_Xlen(v2)`」是 #228 之前的状态。

## 1. 两个候选方案

### 方案①（推荐，lead 已批）：annotation 忽略清单

新增 `data/annotations/ignore_call_names.json`：

```json
{
  "std::_Xlen": {
    "reason": "CRT 内部断言调用（_Xlen 只 abort，不是游戏逻辑）",
    "evidence": "VC6 xstring 声明 __crtimp void __cdecl _Xlen(); 且原二进制调用点无游戏侧可观察效果",
    "first_seen": "CCBResultWindow.cpp:131（#228 前）；PAL3A PDB 无该函数"
  },
  "std::_Xran": { "...": "同上（数组越界断言）" }
}
```

- 消费点：只许 **一处**，`pipeline/gen/stages/stage5_fixup.py` 读表后把
  `std::_Xlen(<expr>);` 整句替换为 `/* [ignore_call_names] std::_Xlen */`（或直接删行）。
- 校验：`pipeline/check_annotations.py` 加 advisory——表里的名字在源码中若已无
  直调，提示「死条目请清理」；**不许静默留死条目**。
- 对 `check_annotations` 影响：新增一条 advisory，不改变 PASS/FAIL 判据。
- 对 `codegen` 影响：仅 `stage5_fixup` 一处读表，无新增发射分支。

### 方案②：窄规则 codegen 剥离

在 `stage5_fixup.py` 里只认 `std::_Xlen`/`std::_Xran` 两个名字，正则剥离直调。
- 不新增注解文件，但仍是管线里按名字特化；下一个「CRT 断言名」出现时要再改代码。
- 对 `check_annotations`：无影响（管线侧行为不可见）。

## 2. 推荐与理由

推荐**方案①**：

1. 名字、理由、证据、首次出现都落在注解数据层，管线只执行数据——符合 Human
   「不要按 std 名硬特化」的本意（见 §3）。
2. 新增消费点只有一处、且有 advisory 防死条目；方案②的「只认两个名字」边界
   在下一次语料变化时会变成「再加一个」。
3. 失败可回退：删表项即恢复原发射（无代码分支）。

## 3. 与 Human「删掉 `_fix_std_xlen_call`」指示的关系（白砚必读）

Human 反对的是**按 std 名在管线里写死特化分支**——`_fix_std_xlen_call` 正是这种
（名字硬编码、无证据层）。方案①不是同类：它把「哪个名字要忽略、为什么、首次出现
在哪」移进 `data/annotations/ignore_call_names.json`，管线只是**数据驱动的执行器**；
新增名字=改数据，不需要改代码。若未来出现「忽略后行为不对」的情形，删表项即可
回退，且 check advisory 会把死条目报出来。

## 4. 不做什么

- 不改 `pal3/src/**`（生成物）。
- 不动 baseline、不跑 match。
- 本轮不新增 `ignore_call_names.json` 消费点（卡面「只写方案，不落地」）。
- 不把 `_Xlen` 归成 CEffectSystem/任何游戏类方法（它是 CRT 内部，归属不在本仓）。

## 5. 复现命令（写本文件时实跑）

```
grep -rn 'std::_Xlen(' pal3/src --include='*.cpp' | wc -l          # 0
grep -rn 'std::_Xran(' pal3/src --include='*.cpp' | wc -l          # 10
grep -n 'std::_Xlen' pal3/src/free_functions.h                     # 无输出
```

## 6. 失效条件

- 若 VC6 头里 `_Xlen`/`_Xran` 被改成有参原型（跨编译器升级），方案①的剥离
  会把真实调用删掉——届时先改 `ignore_call_names.json` 的 evidence 并重跑
  `check_annotations`，不直接删表项。
- 若 `stage5_fixup` 之后新增第二处读表（双副本分叉），按 `docs/knowledge`
  的双副本纪律收敛到一处。
