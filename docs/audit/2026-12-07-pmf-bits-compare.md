# `#519` PMF / `_this` 与整数比较：位面归一

## 0. 结论

- 新规则两条（同一开关组 `hardcode_policies.json → bitcast_rules`，默认开）：`pmf_compare_int`、`this_compare_int`。
- 站点：`CCBSystem.cpp:3008/3009/3010/3067/3068/3012/3944/3945/4730/4751/4752`、`PalScript.cpp:928/964`、`PAL3.cpp:2012`、`CCBUI.cpp:306`（同形）。
- 同树两态（OFF vs ON，各一次 `codegen all --skip-probe` + `probe all`）：
  - OFF `2026-12-07T11:05:53`：ok **197**/fail 32，sum **140**，C2446 **4**、C2040 **3**、C2914 2（既有、外部在途）；
  - ON `2026-12-07T11:13:47`：ok **197**/fail 32，sum **136**，C2446 **2**、C2040 **1**；唯一变化的单元 `PalScript.cpp 6→2`。
  - `ok→fail`：0；`ok` 不降。
- `check`：`0 new errors + 17 frozen(advisory), 45 warnings — PASS`（11:16）。
- 注：`CCBSystem.cpp` 两态都是 39 错，是本卡开工前已在盘上的外部在途树状态（`8→39` 的漂移非本规则引入；本规则只在当前树上命中 `PalScript/PAL3/CCBUI` 三处比较形）。

## 1. 规则级 before/after（代表站点）

1) `PalScript.cpp:928`

```
before: if ( *(_DWORD *)(*(_DWORD *)_this + 44) || (int **)v1[1][1] != (unsigned long)v1 )
after : if ( *(_DWORD *)(*(_DWORD *)_this + 44) || (unsigned long)v1[1][1] != (unsigned long)v1 )
```

2) `PalScript.cpp:964`

```
before: if ( *(int **)(*(_DWORD *)_this + 8) != (unsigned long)result )
after : if ( (unsigned long)(*(int **)(*(_DWORD *)_this + 8)) != (unsigned long)result )
```

3) `CCBSystem.cpp:3008/3009`（PMF 比较形）

```
before: if ( a2 == CCBSystem::CheckBattleEnd && (!CCBSystem::CheckBattleEnd || ...) )
after : if ( (unsigned long)(a2) == _PmfToInt(&CCBSystem::CheckBattleEnd)
          && (!_PmfToInt(&CCBSystem::CheckBattleEnd) || ...) )
```

## 2. 判定与实现

- `pmf_compare_int`：只在「`X ==/!= Cls::Method`」与「`!Cls::Method`」两种比较/真值形态触发；`Cls::Method` 必须存在于 `store.method_sigs`（工程内成员方法）。不碰赋值、不碰实参、不按函数名/地址白名单。
- `this_compare_int`：只认 `(int **)EXPR ==/!= (unsigned long)Y` 与 `*(int **)(EXPR) ==/!= (unsigned long)Y` 两种形。
- 位面转换复用既有 `_PmfToInt<T>`（`stage5_fixup.py:1679` 的 union 模板；`emit_headers.py:5695` 在下游 TU 实例化）——不是 C 风格 cast，MSVC6 对 PMF↔整数直接 cast 会走成员指针转换语义（C2440）。
- 开关：`pipeline/gen/hardcode_policies.json` → `bitcast_rules[].enabled`（默认 true），并各带 env 逃生口 `PAL3_DISABLE_519_PMFCMP=1` / `PAL3_DISABLE_519_THISCMP=1`；`hardcode_policies.bitcast_rule(name)` 为唯一读点。
- 代码落点：`pipeline/gen/stages/stage5_fixup.py`（`_fix_line_pmf_compare_bits` / `_fix_line_this_compare_bits`，由 `_fix_line_pmf_int_cast` 末尾调用）。

## 3. 单测

`tests/test_pmf_bits_compare.py` 5 passed：
- PMF 与整数比较；
- `!PMF` 真值；
- `_this` 两种指针比较形；
- 未登记方法（`gbBinkVideo::Init`）不触发；
- 赋值形态不触发。

## 4. 复现

```
python3 -m pytest tests/test_pmf_bits_compare.py -q
# OFF
python3 - <<'PY'
import json;p='pipeline/gen/hardcode_policies.json';d=json.load(open(p))
[e.update(enabled=False) for e in d['bitcast_rules']];open(p,'w').write(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
PY
python3 pipeline/cli.py codegen all --skip-probe && python3 pipeline/cli.py probe all
# ON：enabled=True 重跑
```

## 5. 边界

- 本卡只改比较表达式；PMF 赋值/实参不在触发面（出现 C2440 时走既有 `_PmfToInt` 改写与对应专卡）。
- 不解释虚/非虚、不按 adjustor 猜语义；只做「4 字节位串按 unsigned long 比较」这一层。
- `CCBSystem.cpp` 的 39 错是开工前树状态，本卡未修、未回退；需另一张卡归因（与 `#526` 的 C2440 族有交集）。
