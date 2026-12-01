# fail 单元可修桶第 1 名落地：R1 地址寄存器下标前向替换（#185）

## 0. 结论

- 卡面前提已过期：**自由函数单元的第 1 名（F3 `m_bScriptFlag[0]`，9 条）在 #155 已落地**（commit `0a8c73c59`，`data/annotations/structs/ScriptSystemData.json` 的 `0x100c` 已是 `unsigned char[4]`）。本卡按 lead 裁决改做 #146 第 2 名 **R1（RoleSystem，A 级）**。
- 落地：`pipeline/gen/stages/stage5_fixup.py` 的 `forward_addr_reg_uses` 增「地址寄存器作数组基址」一条规则（`reg_X = &EXPR; … reg_X[i]` ⇒ `(&EXPR)[i]`），**不再对只含 `[` 不写 `->` 的代码提前返回**；增补调用一次（F83 改名/铸形后）。
- 读数：RoleSystem **44→30**（C2109 11→2、C2106 9→0）；全量 **525→511**（−14）；ok/fail 不变（166/229、63）；L1 **207→207**、population 1273/1389、`rebaseline=null`、LOST 0。

**本规则泛化面** = 「寄存器作为数组基址」，**命中 9 处、全部在 RoleSystem 一个单元**。复核中发现我最初用 `grep '(&('` 把其它单元**既有的** `(&(...))[...]`（旧 I1/反射规则产物）误算进来，实际 R1 新增只有下面 9 处；其它 6 个受影响候选单元错误数在改前/改后**完全一致**（见 §3）。

## 1. 病灶与规则

Hex-Rays 对「地址存入寄存器、再按数组下标写」渲染为：

```c
reg_EAX = (unsigned long)&this->m_vTargetRotation.x;
reg_EAX[1] = _ET1;
```

`reg_EAX` 被 F83 提升为 `unsigned long` 标量，`reg_EAX[1]` ⇒ C2109（subscript requires array or pointer）+ C2106（left operand must be l-value）。

恒等式（可证明等价）：

```
p = &e  ⇒  p[i] ≡ (&e)[i]        （数组/标量均成立，位语义不变）
```

实现：

- `_RE_REG_ADDR_ASSIGN` 允许 `(unsigned long)` 与中间指针铸（`(float *)&...`）；
- `forward_addr_reg_uses` 原早退条件 `'->' not in code` 改为 `('->' not in code and '[' not in code)`；
- 窗口内同时替换 `reg_X->` ⇒ `(EXPR).` 与 `reg_X[` ⇒ `(&(EXPR))[`；
- 在 `cast_reg_ptr_rhs()` 之后再调一次（首调在 F83 改名之前，见 commit 内注释）。

## 2. 九处改写（文件:行 / 改前 / 改后 / 单元）

| # | 文件:行 | 改前 | 改后 |
|---|---|---|---|
| 1 | `pal3/src/Role/RoleSystem.cpp:782` | `reg_EAX[1] = _ET1;` | `(&(this->m_vTargetRotation.x))[1] = _ET1;` |
| 2 | `:789` | `reg_EAX[2] = _ET1;` | `(&(this->m_vTargetRotation.x))[2] = _ET1;` |
| 3 | `:1787` | `reg_EDI[1] = _ET1;` | `(&(this->m_nMovement))[1] = _ET1;` |
| 4 | `:1793` | `reg_EDI[2] = _ET1;` | `(&(this->m_nMovement))[2] = _ET1;` |
| 5 | `:2034` | `reg_EDI[2] = _ET1;` | `(&(this->m_FrameA.m_benable))[2] = _ET1;` |
| 6 | `:2084` | `reg_EAX[1] = _ET1;` | `(&(this->m_FrameA.m_fontcolor.Color))[1] = _ET1;` |
| 7 | `:2090` | `reg_EAX[2] = _ET1;` | `(&(this->m_FrameA.m_fontcolor.Color))[2] = _ET1;` |
| 8 | `:2105` | `reg_EAX[1] = _ET1;` | `(&(this->m_FrameA.m_fontcolor.Color))[1] = _ET1;` |
| 9 | `:2112` | `reg_EAX[2] = _ET1;` | `(&(this->m_FrameA.m_fontcolor.Color))[2] = _ET1;` |

全部 9 处均属 `pal3/src/Role/RoleSystem.cpp`。

## 3. 逐单元改前/改后（同一注解、同一 probe 口径）

| 单元 | 改前错误 | 改后错误 |
|---|---|---|
| `Role/RoleSystem.cpp` | **44** | **30** |
| `Misc/gbBinkVideo.cpp` | 12 | 12 |
| `Effect/CEffMgr.cpp` | 5 | 5 |
| `UI/StateUI.cpp` | 4 | 4 |
| `Effect/CEffShock.cpp` | 0 | 0 |
| `Effect/CEffQuad.cpp` | 0 | 0 |
| `Effect/C2DSpark.cpp` | 0 | 0 |
| **229 单元合计** | **525** | **511** |

改前 census：`/tmp/census_before.json`（12:24 全量 probe，ok166/229、总 525）；改后：`/tmp/census_after.json`（12:26，ok166/229、总 511）。除 RoleSystem 外**没有任何单元错误数变化**。

C2094×4（`label 'var_18/var_4/var_8/var_C' was undefined`）是 **pre-existing**：HEAD 版生成的 RoleSystem 也有，不是本规则引入。

## 4. 单测（R15）

`tests/test_forward_addr_reg_uses.py` 新增 5 条（原有 8 条保持）：

- 正例：`reg_EAX = (unsigned long)&g.m_bFlags; v = reg_EAX[0];` ⇒ `v = (&(g.m_bFlags))[0];`
- 正例：`reg_EDI = (unsigned long)(float *)&this->m_x; reg_EDI[1]=_ET1;` ⇒ `(&(this->m_x))[1]`
- 窗口：重新赋值后不得沿用旧 EXPR
- 只有下标、没有 `->` 也要进入替换
- 反例：`reg_EAX = 5; reg_EAX[0]` 原样不动；无地址赋值/注释/字符串原样

运行：`pytest tests/test_forward_addr_reg_uses.py -q` ⇒ **13 passed**。

## 5. 门禁与回滚

- `python3 pipeline/check_annotations.py` ⇒ `0 new errors + 22 frozen(advisory), 113 warnings — PASS`
- `python3 tools/gates/card_gate.py all --only RoleSystem.cpp` ⇒ `rc: check=0 probe=0 match=0`，`verdict: GREEN`
  - match：`L1 207→207`、`semantic 12→12`、`population 1273/1389→1273/1389`、`carrier.paired 105→105`、`rebaseline: null`、`LOST (0)`
- 回滚：`git checkout -- pipeline/gen/stages/stage5_fixup.py tests/test_forward_addr_reg_uses.py && python3 pipeline/cli.py codegen all`（只退本规则，不连带注解）。

## 6. 边界

- 未改任何注解；F1/F4/F2 按 lead 裁决不碰（F1 是 globals 墓碑+生成头回退、F4 是 decomp 二义、F2 在另一条生成码头）。
- 本卡写域扩到 `pipeline/gen/stages/stage5_fixup.py` + `tests/`（lead thread seq3 授权），diff 仅「新规则 + 其单测 + 本文档」。
- 剩余 RoleSystem 30 条：C2440 13、C2664 6、C2094 4（pre-existing）、C2679 2、C2660 2、C2109 2（`0x3[v2]` 字面量下标，属另一类，未动）、C2110 1。
