# #462 嵌套枚举发射根因 — kind=enum 被当 class+填充

## 0 结论

`emit_headers._is_known_enum()` 只认 `data/annotations/enums.json` 与 `include/gbengine/*.h` 里的枚举名；`UIPushButton.nested_types.UIPUSHBUTTON_STATE` 这类**类属枚举**不在其中，于是 `_estimate_member_size()` 落到 `ida_structs['UIPUSHBUTTON_STATE'] = {size:1, kind:'struct'}`，按 **1B** 计并插 `char _gap_051[3]`（MSVC6 枚举恒 4B）。

修法两件：
1. **识别**：`_is_known_enum()` 并入所有 structs 的 `nested_types.kind=enum`（短名与 `Cls::Name` 两种键都能命中）。
2. **成对建模**：`<Cls>_<Enum>` 形式、binary_size=4、无成员的「壳类」不再单独发 class 头（枚举已随 owner 类一体发射）；同一短名被多类定义为**不同值**时，生成期抛 `nested-enum shell conflict`（不静默）。

## 1 修改前后生成头原文（UIPushButton）

`#461` 的临时口径（`m_state` int）：

```cpp
    gbFontType m_fonttype; // +0x4C
    int m_state; // +0x50
    gbTexture * m_texarray[2]; // +0x54
```

本卡修好发射器后回退成枚举名（`apply→export→codegen` 之后）：

```cpp
    gbFontType m_fonttype; // +0x4C
    UIPUSHBUTTON_STATE m_state; // +0x50
    gbTexture * m_texarray[2]; // +0x54
    ...
    // total size: 0xF8 (248)
```

`grep -c _gap_051 pal3/src/Misc/UIPushButton.h` = **0**（修改前 1）。

## 2 编译探针（objdump 直读立即数）

探针 TU：`int __stdcall off_x(){ return (int)&((C*)0)->member; }` / `sizeof` 同形，CL 编译后 objdump。

| 项 | 值 |
|---|---|
| `_off_m_state@0` | **0x50** = 80 |
| `_sizeof_UIPushButton@0` | **248** |
| `_off_m_animState@0`（SkillUI） | **0x1820** |
| `_sizeof_SkillUI@0` | 0x18E34（101940，注解 binary_size 未动） |

`tools/layout_probe.py UIPushButton` 报 `ann_size=248 drift=0 OK`（其 dumpbin 尺寸列因 wine 符号解析为 None，尺寸以本表 objdump 为准）。

## 3 枚举值可识别（编译 errors 0）

```cpp
#include "Misc/UIPushButton.h"
void setState(UIPushButton* p){ p->m_state = UIPushButton::PUSH_UP; }
int readState(UIPushButton* p){ return (int)p->m_state; }
```

CL 编译通过（errors 0，obj 生成）；同一 TU 也证明类内 `enum UIPUSHBUTTON_STATE { PUSH_UP, PUSH_DOWN, NUMSTATE }` 与成员类型同名可见。

## 4 壳类成对建模（tracked 壳类）

- 修改前：`pal3/src/Misc/UIButton_UIBUTTON_STATE.h` / `UIStaticFlex_State.h` 是 `class ... { char _tail_000[4]; }` 伪类（导出把嵌套枚举展平成 `<Cls>_<Enum>` 的 size=4 壳）。
- 修改后：codegen 日志 `[ENUM-SHELL] skipped 2 nested-enum shell classes: UIButton_UIBUTTON_STATE, UIStaticFlex_State`，两文件不再生成；枚举本体在 owner 头内（`UIButton.h:18 enum UIBUTTON_STATE {`、`UIStaticFlex.h:12 enum State {`）。
- 冲突检测：`_build_nested_enum_index()` 返回 `conflicts`，短名多类且值不同时 loader 抛 `RuntimeError('nested-enum shell conflict: ...')`；单测覆盖该分支。

## 5 代码落点

- `pipeline/gen/stages/emit_headers.py:1085-1140`：`_build_nested_enum_index()` / `_get_nested_enum_index()` / `_is_nested_enum_shell()`；`_is_known_enum()` 并入 nested enum 判定（:1082 区域）。
- `pipeline/gen/stages/emit_headers.py:4411-4413`：壳类跳过日志；`:4446`：`all_classes` 过滤壳类。
- `pipeline/gen/stages/collect.py`：**未改**（不需要；`collect.py` 不参与头布局）。
- `tests/test_nested_enum_emit.py`：4 passed（names/shells、值冲突、4B 尺寸、壳识别）。

## 6 读数

- `probe s2`（`2026-12-05T12:52:36`）：229 units / ok **193** / own-fail 36 / imported-only 0 / errors **167**。
- `check_annotations`：`0 new errors + 17 frozen(advisory), 233 warnings — PASS`。
- `L1`（同窗口 match，2026-12-05 13:01）：`matched 1950/2108 | L1 **312** | partial 1450`，与回退态 312 相等（checklist5 达标）。

### 6.1 per-function：ratchet 的 `LOST 4` 不是 #462 引入（可证伪）

ratchet 报 `LOST RenderTarget::ResetBase/ResetHorizontal/ResetVertical/ResetVertical2`，按 lead 要求查 per-function：

| 函数 | VA | size | `first_diff` | 真值 @+9 | 我方 @+9 |
|---|---|---|---|---|---|
| `RenderTarget::ResetBase(void)` | 0x4BED00 | 25 | 9 | `c7 06 64 f5 56 00`（`movl $0x56F564,(%esi)`） | 缺（直接到 +0xF 的 `c7 46 0c…`） |
| `RenderTarget::ResetHorizontal(void)` | 0x4BE8D0 | 32 | 9 | `movl $vptr,(%esi)` | 缺 |
| `RenderTarget::ResetVertical(void)` | 0x4BEA60 | 29 | 9 | `c7 06 2c f5 56 00`（`$0x56F52C`） | 缺 |
| `RenderTarget::ResetVertical2(void)` | 0x4BEBB0 | 29 | 9 | `c7 06 48 f5 56 00`（`$0x56F548`） | 缺 |

三条独立归档的 per-unit 明细**完全相同**（`n_diff/first_diff`）：

| 归档 | ResetBase | ResetHorizontal | ResetVertical | ResetVertical2 |
|---|---|---|---|---|
| `s4_diff_detail_regressed_20261205T092641.json` | 16/9 | 23/9 | 20/9 | 20/9 |
| `…20261205T122105.json`（#461 回退态） | 16/9 | 23/9 | 20/9 | 20/9 |
| `…20261205T130137.json`（#462 当前树） | 16/9 | 23/9 | 20/9 | 20/9 |

⇒ 这 4 个函数在 **09:26（#450 之后、#461 之前）就已经是 partial**，且首差都在 +9 的 vptr 首写；#461 的回退态与 #462 当前树逐字节同签名。**#462 没有改变它们**；ratchet 的 `LOST` 是与更早的 per-function 基线比对的历史 churn（该基线含 vptr 注入，现丢失），不是本卡回归。

丢失的机制：`#450` 的 vptr 注入条件要求「函数体有 `x = this;` 别名行」（`collect.py:200-212`）；`RenderTarget::ResetBase` 的 decomp 体是 `ScreenEffect::ScreenEffect((ScreenEffect *)this); this->m_nRenderY=…; return this;`，**无别名行** ⇒ 注入不触发。该缺口在 #450 首版即存在（`S4` 归档 09:26 已见），应归 vptr 注入覆盖面卡，不归 #462。
- `ok→fail`：无（36 个 fail 单元与改前同集合）。
- match 日志：`/tmp/match462.log`；`L1 rate 312/1762 = 17.7%`。

## 7 写域说明与边界

- **写域外改动 1 处**：`data/annotations/structs/UIPushButton.json` 的 `m_state` 类型 `int → UIPUSHBUTTON_STATE`（1 行，`git diff --stat` = 1+/1−）。依据 lead thread seq4「修好后 enum→int 这步应该能回退成 UIPUSHBUTTON_STATE」；本卡 writeScopes 未含该文件，扩写域请求见 #462 thread seq1，未获正式答复，已在 submission 单列。
- `binary_size` 248/101940 未动；`collect.py` 未改；未跑 match。
- 剩余：`CCBRoleState +108` 等族不是本根；短名多类同值（当前 0 例）不报冲突。

## 8 复现

```bash
python3 tools/run_apply_export_idalib.py     # 让 IDB 与注解同宽（m_state 枚举）
python3 pipeline/cli.py codegen all
grep -n "UIPUSHBUTTON_STATE m_state\|_gap_051\|total size" pal3/src/Misc/UIPushButton.h
python3 tools/layout_probe.py UIPushButton  # 或编译探针 objdump 读 0x50/248
python3 -m pytest -q tests/test_nested_enum_emit.py
python3 pipeline/check_annotations.py | tail -1
```
