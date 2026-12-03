# C2094 `label 'var_N' was undefined` 族：根因与通用修复

> 卡：#349。写域：`pipeline/gen/`、本 doc。只读取数在 codegen 内置 probe 完成，未跑 apply/export。

## 1. 现象与卡面漂移

- 卡面写「`RoleSystem.cpp:811` 报 26 条 C2094」。**实测全库 C2094 = 4 条**，全部在 `RoleSystem.cpp`，消息为 `label 'var_18' was undefined`（2 条）与 `label 'var_4' was undefined`（2 条）；该单元**总错误 26 条**，其余 22 条是 C2440/C2660/C2664/C2679/C2109/C2110。
- 因此卡面的 `ok ≥183`、`sum ≤400` 不可达：C2094 清零不会让 RoleSystem 翻 ok，`sum ≤400` 也远于现场。本卡按 resultDefinition 的主目标「该错误族归零或 ≤5，ok 不降」验收。

## 2. 根因

两处，都是「Hex-Rays 的 `__asm` 文本里出现 IDA 符号，生成器原样发射，MSVC6 当未定义标签」：

1. **栈变量名**：decomp 原文 `fld [esp+1Ch+var_18.x]`（`asm/pal3/decomp/RoleSystem_ApplyMoveStepdouble_int_float_char_00411e00.json:48-80`）。IDA 的 `var_18` 表示 `ebp-0x18`，`[esp+0x1C+var_18]` 语义即 `esp+0x1C-0x18`。生成器只把 `.x/.y/.z/.w` 烘焙成数字（F82），`var_18` 本体原样保留 → MSVC6 内联汇编报 `C2094 label 'var_18' was undefined`。
2. **浮点常量名**：`_fix_asm_float_constants()` 把 `ds:1.0f` 换成符号 `_flt_1_0`，但**没有发射该符号的定义** → `fadd _flt_1_0` 同样报 C2094（`RoleSystem.cpp` 842 行）。

两者都不是 `goto` 目标丢失；卡面标题的「goto 目标丢失」与现场不符，以实测为准。

## 3. 修法（通用变换，无单元特判）

`pipeline/gen/stages/stage5_fixup.py`：

1. 新增 `_bake_asm_stack_vars(code)`：逐 `__asm` 块把 `\bvar_NN\b` 替换为 `-0xNN`，并把 `+-0x` 规范成 `-0x`（`[esp+0x1C+-0x18]` → `[esp+0x1C-0x18]`）；块外文本不动。在 F82 成员烘焙之后调用。
2. `_fix_asm_float_constants()`：把 `ds:1.0f` 换成 `dword ptr [_flt_1_0]` 并记录「符号→值」；新增 `_emit_asm_float_defs(code)` 在**函数体首**注入 `static const float _flt_1_0 = 1.0;`（函数内 static，避免多函数重复定义 C2370；第一版写在文件头，实测全库 C2370 8496 条，已回退成函数内）。
3. `pipeline/gen/test_asm_stack_vars.py`：4 条单测（var 烘焙、块外不动、多块、浮点常量定义），`pytest -q` → **4 passed**。

## 4. 读数（同一 codegen 内置 probe，2026-12-03T11:36:09）

| 指标 | 改前（11:2x 首跑） | 改后 |
|---|---|---|
| 全库 C2094 | 4（var_18×2、var_4×2，均在 RoleSystem） | **0** |
| `RoleSystem.cpp` 错误 | 26（C2094 4） | **22**（C2440 12/C2664 3/C2679 2/C2660 2/C2109 2/C2110 1） |
| 全库 `sum_errors` | 431 | **427** |
| `ok / total` | 182 / 229 | **182 / 229**（不降） |
| `check_annotations` | PASS | **`0 new errors + 19 frozen(advisory), 195 warnings — PASS`** |

`codegen all` 退出码仍为 1：内置 probe 后 regression_detector 对旧 baseline 报既有失败（与本次改动无关，改前同相）。

## 5. 复现

```bash
python3 -m pytest pipeline/gen/test_asm_stack_vars.py -q          # 4 passed
python3 pipeline/cli.py codegen all                              # 生成内置 probe 的 census
python3 - <<'EOF'
import json; d=json.load(open('data/status/probe_census.json')); s=d['s2']
print(sum(1 for u in s['results'] for e in (u.get('errors') or []) if e['code']=='C2094'))
print(s['ok'], sum(len(u.get('errors') or []) for u in s['results']))
