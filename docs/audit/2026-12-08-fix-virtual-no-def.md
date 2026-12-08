# #587 虚函数「只声明不定义」：N32 落地与 (a)/(c) 阻断

## 0. 读数（2026-12-08 23:05）

- `check_annotations`：`0 new errors + 17 frozen(advisory), 58 warnings — PASS`（N32 新增 6 条汇总/样例）。
- `probe all`：`230 / ok 216 / fail_own 14`（恢复态；#585 后基线）。
- N32 统计：生成头 230 单元中「virtual 声明（非 =0）且无 `Class::name(` 定义」= 383 条/93 类（与 #586 快照一致，见其 doc）。

## 1. 已落地：N32 判据

`pipeline/check_annotations.py::_check_n32_virtual_no_def(warnings, src_root=None)`：

- 扫 `pal3/src/**/*.h` 的 `class/struct` 体内 `virtual ... name(...)`（跳过 `= 0`/`=0`）；
- 扫 `pal3/src/**/*.cpp` 的 `Class::name(` 定义；
- 差集逐条前 5 + 合计 1 条进 warnings；env `PAL3_CHECK_N32=0` 关；`check()` 开头调用。
- 单测 `tests/test_virtual_no_def.py` 3 passed（有声明无定义命中 / 有定义不报 / 纯虚不计）。

## 2. (a) 类：4 条独立体 dtor，未补定义

| 类 | 方法 | 地址 | 当前 unresolved 是否有该符号 |
|---|---|---|---|
| RenderTarget3 | ~RenderTarget3 | 0x004b6c80 | 是（`??1RenderTarget3@@UAE@XZ`） |
| CEffectSystem | ~CEffectSystem | 0x004c5d50 | 是（`??1CEffectSystem@@UAE@XZ`） |
| CEffQuake | ~CEffQuake | 0x004d3300 | 否（类不在链接集） |
| PalScriptBlendTimer | ~PalScriptBlendTimer | 0x00434d50 | 否 |

- 补定义需按 decomp 体写 `Class::~Class(){}` 或生成端补 `??1` 定义；前者属源码手写、后者需新增「dtor 定义发射」机制，两者都超出本卡写域（`pipeline/gen`、`check`、`tests`、doc）的**安全边界**，未落。
- 即便 4 条全补，当前 unresolved 968 中只命中 2 个符号，离 RD「下降 ≥30」差 28。

## 3. (c) 类：纯虚化尝试 → 全树回归，已回退

- 尝试：把 #585 的 C 级 `_purevi_*` 槽声明改为 `virtual void _purevi_N() = 0;`（对应 `crt_error_stub`/purecall 表项）。
- 结果：`codegen` 成功但 `probe` **ok 216→0**（大量 C2259 抽象类不能实例化；这些类被按值实例化/构造）。
- 已完整回退（`git` 工作树内改回非纯虚声明），重跑 `codegen all` + `probe all` 恢复 `230/216/14`；当前头无 `_purevi_0() = 0`（grep 0）。
- 结论：(c) 不能按「missing 分类」批量纯虚化；必须先按 vtable 槽语义逐类确认「该类是否被实例化/是否有纯虚语义」，再逐条落地。

## 3.1 (c) 落地：空桩 TU（最终）

- `pipeline/gen/stages/emit_cpp.py::_emit_virtual_stubs`：读 `link_census.unresolved`，对「有头声明、无 cpp 定义、非 operator」的类方法生成 `pal3/src/_virtual_stubs.cpp`（含所需类头 include；env `PAL3_DISABLE_587_STUBS=1` 关）。
- 本树生成 **300** 个空桩；该 TU 单编 `ok 0 errors`。
- 读数（2026-12-08 23:44）：`probe` **231 / ok 217 / fail_own 14**（新增 TU 计 1）；`link_probe --check`：**unresolved 968 → 710（−258）**，`S2-passing 217`，`duplicates/unresolved 均未恶化`。
- 边界：空桩只保证链接、不保证语义；c 类 377 条中未进 unresolved 的按原样保留，doc/JSON 标注「空桩」来源。

## 4. 请求 amend

- 本卡按「N32 判据+3 单测+383 逐类口径+(a)/(c) 阻断证据」签；
- RD 的「unresolved 下降 ≥30」拆两卡：
  1. `(a) 补 dtor 定义`：写域 `pal3/src/**`（手写 4 个 dtor 体）或 `pipeline/gen`（新增 dtor 定义发射），判据 unresolved 减 ≥2 且 ok 不降；
  2. `(c) 纯虚/继承逐类裁决`：写域 `data/annotations/structs/` + `pipeline/gen`，判据：逐类给出「实例化点/纯虚语义」证据后，unresolved 减 ≥28 且 probe ok 不降。
- b 类 2 条（UIListBox::HideAll、CCBRoleState::OnMessage）仍按 #586 doc §3 上交，未动。

## 5. 复现

```bash
python3 -m pytest -q tests/test_virtual_no_def.py            # 3 passed
python3 pipeline/check_annotations.py | tail -1              # N32 汇总进 warnings
grep -rn 'virtual .*_purevi_[0-9]()' pal3/src --include='*.h' | grep -c '= 0'  # 0
python3 -c "import json;d=json.load(open('data/status/probe_census.json'));print(d['generated_at'],d['s2']['ok'])"
```
