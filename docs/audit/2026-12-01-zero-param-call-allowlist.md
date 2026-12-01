# 零参调用收敛机制：覆盖面审计与加固（#258）

**结论：机制已存在（扫 VC6 头零参声明，不建名单文件）；审计查出 1 个真 bug——`std::` 前缀被捕获后丢弃，已修；生成树逐字节不变（`90065eb…`，改前=改后）。**

## 1. 机制（现状，未改设计）

`pipeline/gen/stages/stage5_fixup.py`
- `_zero_param_names()`：扫 `tools/compilers/msvc6.0/Include/*`，正则 `\b([A-Za-z_]\w*)\s*\(\s*\)\s*;` 收「零参声明」名集合。真源=头文件，不是代码内名单。
- `_fix_zero_param_calls(code)`：生成码里 `f(<实参>);` 且 `f` 在集合内 ⇒ 去实参。

## 2. 覆盖面表（逐形态）

| 形态 | 是否覆盖 | 证据 |
|---|---|---|
| 语句级 `_Xlen(v2);` | ✅ | 单测 `test_zero_param_drops_args` |
| `std::_Xlen(v2);` | ✅（**修后**；修前会丢 `std::`） | 单测 `test_zero_param_keeps_std_qualifier` |
| 成员/箭头 `x._Xlen(a)`、`p->_Xlen(a)` | ❌ 设计上不覆盖（只匹配语句级裸名/`std::` 前缀） | `grep -rnE '[.>]_Xlen\(\|[.>]_Xran\(' pal3/src` → 0 行，当前无漏网 |
| 名单外调用 `Foo(v2);` | ✅ 原样不动 | 单测 `test_zero_param_misses_member_and_unknown_calls` |

## 3. 查出的 bug 与修法

原正则 `^(\s*)(?:std::)?([A-Za-z_]\w*)\s*\(([^;()]*)\)\s*;$` 用非捕获组吃掉 `std::`，替换只回填 `indent+name`：

```
输入      '  std::_Xlen(v2);'
修前输出  '  _Xlen();'          ← 掉限定词；函数体在 namespace std 外会变未声明
修后输出  '  std::_Xlen();'
```

修法（`stage5_fixup.py::_fix_zero_param_calls`）：正则改 `((?:std::)?)` 捕获限定词，回填 `indent+qual+name`。
另：P-A24（`(((std *)x))->std::_Xlen();` → 注释）保留不动——它是另一形态，不是零参收敛路径。

## 4. 生成树对账

```
改前 tree_sha 90065ebeb2d8a7c682b4918c9448c30607887c1dabf2b6c112625106e57031ba
改后 tree_sha 90065ebeb2d8a7c682b4918c9448c30607887c1dabf2b6c112625106e57031ba
codegen all rc=0，cpp=229（同 #253 口径）
```

生成树里 `_Xlen`/`_Xran` 只剩无参形与注释行（`grep -rnE '_Xlen\([^)]|_Xran\([^)]' pal3/src` 除 `throw removed` 注释外 0 行）。

## 5. 单测（3 条，`pipeline/gen/test_pipeline.py`）

```
python3 -m pytest pipeline/gen/test_pipeline.py -k zero_param -q
3 passed, 59 deselected
```

## 6. 残余风险

1. 成员/箭头形态未覆盖：若 Hex-Rays 以后渲染出 `p->_Xlen(k)`，本机制不处理（需另开成员感知变换）；当前树 0 行。
2. 头文件误判：但凡 VC6 头里以 `name()` 声明的宏/内联函数都会进集合，若生成码同名变量调用会被误去实参——`std::` 修复后风险仅限裸名，建议后续在 `check_annotations` 侧加「名单内裸名调用必须 0 参」的 advisory（本卡不做）。

## 7. 复现命令

```bash
grep -n "_fix_zero_param_calls" -A24 pipeline/gen/stages/stage5_fixup.py
python3 -m pytest pipeline/gen/test_pipeline.py -k zero_param -q
grep -rnE '_Xlen\([^)]|_Xran\([^)]' pal3/src | grep -v 'throw removed' | wc -l   # 0
```

## 8. 边界

- 写域内改动：`pipeline/gen/stages/stage5_fixup.py`（正则+回填 1 处）、`pipeline/gen/test_pipeline.py`（+3 测）、本 doc。
- 未建 `data/annotations/ignore_call_names.json`（thread seq1 作废卡面该句）；`grep -rn 'ignore_call_names' pipeline data` = 0。
- 未改注解、未 rebaseline；`check_annotations` 尾行 `0 new errors + 22 frozen(advisory), 113 warnings — PASS`。
- **sha 口径**：本轮 `90065eb…` **仅与本轮改前比**；#252 那轮的 `5ff94348…` 不可与本轮互比（#252 删放行、#255 删 8 个 `declaration_only` 键在同一时段落盘，树已变）。
