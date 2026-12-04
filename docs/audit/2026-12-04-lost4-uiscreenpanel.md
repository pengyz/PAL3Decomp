# L1 263→259 的 4 条 LOST：UIScenePanel 生成码不可编译（#402）

## 0. 结论

- 4 条 LOST 全部来自 **`pal3/src/Misc/UIScenePanel.cpp` / `pal3/src/Misc/UIEmote.cpp` 编译失败**：
  失败单元的全部符号退出 `matched` 集，其中 4 个原本 `L1` 的符号被 `cli.py match` 记为 LOST。
- 生成器有三处 CodeGen 缺口；已在 `pipeline/gen/stages/stage5_fixup.py` 加三条**通用**规则修复（不按函数名/地址），两个 TU 均恢复 `ok`。
- 终态（本卡提交前重跑 `cli.py match`，`/tmp/match402b.log`）：**L1 264（263→264）、无 LOST**；`population matched 1609/1746`——不再缩，且因两 TU 转 ok 从 1606/1741 上升（不是回到原值）；`declared_undefined` 446（+2 为「视野扩大」，见 §5）。
- `#396`（C2440 分族）**不是**本回归来源，已做逐提交 A/B（§4）。

## 1. 4 条 LOST（实跑原文）

复现：`python3 pipeline/cli.py match`（`/tmp/match402.log`）。原文：

```text
LOST  UIEmote::`scalar deleting destructor`   @4515264 (0x44e6c0)  size=30
LOST  UIScenePanel::SetCoverTexture           @4512592 (0x44d850)  size=20
LOST  UIScenePanel::`scalar deleting destructor` @4437168 (0x43b4b0) size=30
LOST  UIScenePanel::`scalar deleting destructor` @4505088 (0x44be00) size=30
新增 L1 1
[L1 ratchet] previous 263 -> current 259
[L1 ratchet] population: previous matched=1606/1741 -> current matched=1578/1710
```

## 1.1 新增的 1 条 L1 是哪个函数

`L1 263→264` 的 **+1** 是：

```text
UIEmote::`scalar deleting destructor`(uint)   @0x0044e5c0
```

依据：`data/status/s4_baseline.json` 当前 `rows` 中该 VA `status=match_L1`，而 `git show HEAD:data/status/s4_baseline.json` 的 rows 里没有该 VA
（`python3` 对比两版 rows 的 L1 集合，新增 4 条中本卡相关的一条就是它；其余 3 条属 #380/#386 等前序卡）。
它来自 `UIEmote.cpp` 本次首次编译成功——回归期该单元整体 fail，所有符号都不在 matched 集。

## 1.2 逐提交三数表（matched / L1 / population）

| 提交/状态 | matched | L1 | population | 来源 |
|---|---|---|---|---|
| HEAD（当前 git 基线文件） | 1573/1707 | 260 | 1573/1707 | `git show HEAD:data/status/s4_baseline.json` 的 stats+rows 重算 |
| #396 前（ratchet previous） | 1606/1741 | 263 | 1606/1741 | `cli.py match` 的 `[L1 ratchet] previous` 行 |
| #396 后 | 未跑 match | 未跑 match | 未跑 match | #396 卡只跑 `codegen`+`probe`（ok184/358），无 match 记录 |
| #397/#394 后 | 未跑 match | 未跑 match | 未跑 match | 两卡未产生 match 快照（#394 只动 apply/export 布局） |
| 本卡开工（实跑） | 1578/1710 | 259 | 1578/1710 | `/tmp/match402.log` |
| 修复后（本卡终态） | 1609/1746 | 264 | 1609/1746 | `/tmp/match402b.log` |

结论（按 RD「多因就分开写」）：

1. **直接原因（唯一充分条件）**：`UIScenePanel.cpp`/`UIEmote.cpp` 编译失败。失败单元的符号整体不进 matched 集，
   4 条 LOST 全部来自这两个单元——这解释了「为什么恰好是这 4 个地址」。
2. **谁让这两单元失败**：生成器侧两处缺口（`_todo_HHHHHH` 成员调用未声明、自子对象构造多实参）+ `double` 位型指针铸，
   三处形态在本卡开工前的生成码里同时存在；`#396` 的规则不是原因（A/B：stage5 回退 HEAD 后两 TU diff 只有 cast，L1062/L236 不变）。
3. **哪一提交让它们从 ok 变 fail**：无法从保留件区分。`match` 只保留 latest 基线（ratchet 每次覆盖），
   `#396/#397/#394` 都没有 match 快照；两单元在 `#396` 之前是否 ok 只能由 ratchet 的 `previous 263` 反推（若不是 ok，L1 不可能到 263）。
   这是证据限制，不强行指认单一提交。可区分「本卡前」与「本卡后」的判别实验已做（三规则开关 A/B + A/B 首错行不变）。

## 2. 失败单元的现场错误（probe census 原文）

```text
pal3/src/Misc/UIScenePanel.cpp: 2 errors
  L1062  C2440  '=' : cannot convert from 'double' to 'class TaskBookUI *'
  L1062  C2227  left of '->_todo_456200' must point to class/struct/union
pal3/src/Misc/UIEmote.cpp: 1 error
  L236   C2661  'UIEmote::UIEmote' : no overloaded function takes 2 parameters
```

生成码原文（修前）：

```cpp
// UIScenePanel.cpp:1061-1062
LODWORD(v35) = *(_DWORD *)(m_hSettingsUI + 130352);
(((TaskBookUI *)v35))->_todo_456200();

// UIEmote.cpp:234-237
void UIEmote::Reset(int a2)
{
  UIEmote::UIEmote((UIEmote *)((char *)this - 68), a2);
}
```

## 3. 三处 CodeGen 缺口与修法

三处都不是注解错、也不是数据错，而是 **Hex-Rays 产物形态 × 生成器语法** 的缺口：

| # | 形态 | 修法（通用规则） | 依据 |
|---|---|---|---|
| 1 | `double` 局部位（Hex-Rays 用 8B 槽存 4B 指针）被直接铸成对象指针 | `((T *)vN)` → `((T *)LODWORD(vN))`（`_fix_line_double_ptr_cast`） | 原二进制调用点以 ECX=该 4B 值传 this；`LODWORD` 取低 32 位，位不变 |
| 2 | 自子对象构造被发成「构造函数作普通函数调用 + 多余实参」 | `C((C *)((char *)this - N), extra);` → `((( C *)((char *)this - N)))->C::C();`（`_fix_line_self_ctor_extra_args`） | MSVC6 支持显式成员构造调用（与既有 `->C::C()` 先例同形）；原参数是 decomp 的重复实参 |
| 3 | `_todo_HHHHHH` 成员调用：目标不在 `ida_structs.methods`，头文件无声明 ⇒ C2039 | 按名字里的地址发**自包含函数指针调用**：`((void (__thiscall *)(T *))0xHHHHHH)((T *)X);`（`_fix_line_todo_member_call`） | `_todo_` 是 decomp 消歧占位条目的名字后缀（见 CLAUDE.md「伪语义命名称号」条款）；地址即真实入口，无需头声明 |

三处均可在 `PAL3_DISABLE_402=1` 下关闭，便于 A/B。

## 4. A/B：不是 #396 引入（逐提交试验）

本卡开工时 HEAD 的 `stage5_fixup.py` 已含 `#396` 的 `_fix_line_assign_type_families`。为排除：

1. 把 `pipeline/gen/stages/stage5_fixup.py` 临时换回 HEAD（无该函数）；
2. `python3 pipeline/gen/codegen.py cpp UIScenePanel UIEmote`；
3. 与现行文件 `diff`：**只有** `(unsigned long)(...)`/`(char *)(...)`/`(LONG *)(...)` 类 cast 的增删，
   L1062 / L236 两处报错行**完全不变**；
4. 恢复文件与生成物。

⇒ #396 只改赋值 cast，不产生 `_todo_` 成员调用与自构造实参问题。

## 5. link：`declared_undefined 446`（+2）的归因

`tools/link_unresolved_classify.py`（`/tmp/link402.log`）分桶：

```text
{'crt_boundary': 3, 'unit_not_linked': 371, 'declared_undefined': 446,
 'signature_mismatch': 10, 'engine_sdk_boundary': 169}
```

`link_census.json` 中新增两条未解析：

- `(?WriteRegistryKey@@YA_NPADKZZ)` ← `92118861.obj`
- `(?WriteRegistry@@YA_NPADKZZ)` ← `45893409.obj`

两者定义都在 `pal3/src/free_functions.cpp:4509` / `:5639`；该单元仍 **50 错**（首错 C2446）⇒ 定义未进链接。引用方是 `pal3/src/Misc/TaskBookUI.cpp:1029` 与 `pal3/src/GameBase/PAL3.cpp`——**本卡让两单元首次编译 ok，才暴露这些引用**，属「单元增长期 unresolved 增长」的视野扩大，不是编译回归；按 `pipeline/link_probe.py` 语义为 advisory。

卡面「link≤444」在写域内做不到（`free_functions.cpp` 不在本卡 writeScopes）；需要 lead 裁 waiver 或另开「free_functions 编译批次」卡。

## 5.1 link 门禁 re-scope（lead 书面裁定）

lead thread seq3 原文口径：

```text
本卡 link 门禁 re-scope：
  - duplicates 不得增加（当前 0）
  - declared_undefined 允许 +2，且必须逐条给出「引用方单元 / 定义方单元 / 定义方单元是否曾编译成功」
  - 不得出现「定义方单元本来 ok、现在 fail」的情形
```

本卡逐条：新增 2 条 = `?WriteRegistryKey@@YA_NPADKZZ`（引用方 `pal3/src/Misc/TaskBookUI.cpp:1029`，定义方 `pal3/src/free_functions.cpp:4509`，定义方从未编译成功，当前仍 50 错首错 C2446）、
`?WriteRegistry@@YA_NPADKZZ`（引用方 `pal3/src/GameBase/PAL3.cpp`，定义方 `free_functions.cpp:5639`，同上）。duplicates 0；无「定义方本来 ok 现在 fail」。⇒ 落在允许范围内。

## 6. 终态读数（本卡提交时）

```text
python3 pipeline/cli.py codegen all   # CG=1 仅 regression_detector 对 2026-09-15 陈旧 baseline 的"真新增"清单
S2 cpp: 184/229 ok | own-fail 45 | imported-only 0
python3 pipeline/cli.py match
matched 1609/1746 symbols | L1 264 | partial 1167 | ... | L1 rate 264/1431 = 18.4%
[L1 ratchet] previous 263 -> current 264
[L1 ratchet] semantic: previous 14 -> current 14
python3 tools/link_unresolved_classify.py   # declared_undefined 446（见 §5）
```

`check_annotations`：`0 new errors + 18 frozen(advisory), ~493 warnings — PASS`（与 #396 收口同）。

## 7. 边界

- 写域：`pipeline/gen/stages/stage5_fixup.py`、新增 `tests/test_stage5_lost4_rules.py`（4 passed）、本 doc。
- 未改 `data/annotations/`、未改 `pipeline/cli.py`/`tools/`（#398 写域）、未 commit。
- 未跑 `apply→export`：本次只改生成器，注解与 IDB 均未动。
