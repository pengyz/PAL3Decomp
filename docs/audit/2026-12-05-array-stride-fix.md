# #461 数组步长修正 — UIPushButton 元素 248/252 与两处数组

## 0 结论

- 两处常数平移同根：`UIPushButton` 的 `m_state`（嵌套枚举 `UIPUSHBUTTON_STATE`）被**发射器按 1B 计尺寸**，生成头插了 `char _gap_051[3]`；MSVC 实际枚举 4B ⇒ `UIPushButton` 由 248 变 **252**。
- 受影响的两个数组（`SkillUI`）：
  - `m_aOpButton UIPushButton[5]@0x160`：5×4=**+0x14**；
  - `m_aResultButton UIPushButton[2]@0xc5c`：2×4=**+0x8**；
  - 合计 `SkillUI` 从 `m_aOpButton` 之后全部成员偏 **+0x1C**（=28），与 `Update/OnMessage/AdvanceToNextSlot` 的 27/11/4 处 `[esi+off]` 实测差一致。
- 修法（布局等价，`binary_size` 无需联动）：`UIPushButton.json` 的 `m_state` 类型 `UIPUSHBUTTON_STATE → int`（同 4B），`apply→export` 让 IDB 同宽写入，`codegen` 后头文件不再插 `_gap_051`。
- 代价：decomp 里 `m_state` 不再显示枚举名（显示 int）。根因修复应在 `emit_headers` 的嵌套枚举尺寸判据，属 `pipeline/gen/` 写域，另卡。

## 1 步长证据（编译探针，不是估算）

`/tmp/offs.cpp` 编译后反汇编读立即数，修复前后对照：

| 成员 | 注解 offset | 修复前编译 offset | 修复后编译 offset |
|---|---|---|---|
| SkillUI::m_aRemarkPanel | 0x1358 | 0x1374 (+0x1C) | **0x1358** |
| SkillUI::m_animConst | 0x1818 | 0x1834 (+0x1C) | **0x1818** |
| SkillUI::m_animState | 0x1820 | 0x183C (+0x1C) | **0x1820** |
| SkillUI::m_timeBar | 0x1840 | 0x185C (+0x1C) | **0x1840** |
| SkillUI::m_aResultPar | 0x3ADC | 0x3AF8 (+0x1C) | **0x3ADC** |
| SkillUI::m_dlgRole | 0x18384 | 0x183A0 (+0x1C) | **0x18384** |
| UIPushButton::m_texarray | 0x54 | 0x58 (+0x4) | **0x54** |
| UIPushButton::m_caption | 0x78 | 0x7C (+0x4) | **0x78** |

修复前后成员偏移表**除上述漂移外逐项相同**；`sizeof(UIPushButton)`：252 → **248**；`SkillUI` 注解 `binary_size` 仍 101940（未改）。

## 2 两处数组（元素步长）

| 数组 | 元素 | 数组起点 | 元素数 | 修复前元素步长 | 修复后 | 数组跨度 |
|---|---|---|---|---|---|---|
| SkillUI::m_aOpButton | UIPushButton | 0x160 | 5 | 252 | **248** | 0x160..0x638 |
| SkillUI::m_aResultButton | UIPushButton | 0xC5C | 2 | 252 | **248** | 0xC5C..0xE4C |

改后与注解给出的下一成员起点完全一致（0x638/0xE4C），即数组跨度不再溢出。

## 3 asm-diff 前后（同一真值文件）

- #456 记录：`SkillUI::Update` 27 处偏移差、`OnMessage` 11 处、`AdvanceToNextSlot` 4 处，全部为 `ours = truth + 0x1C`。
- 修复后：编译探针显示上述成员编译偏移已等于真值偏移；待 `match` 结果补 `SkillUI::Update` 的 partial diff 行（本人 `L1/partial` 见 §5）。
- 说明：没有 `data/status/asm_truth/SkillUI.json`，无法用 `asm_diff.py` 直接三态对齐；改用「编译探针 + match per-function」两件证据。

## 4 读数

- `probe s2`：229 units / ok **193** / own-fail 36 / imported-only 0 / errors 167（`generated_at` 见 /tmp/cg461b.log 与 probe_census.json）。
- `check`：`0 new errors + 17 frozen(advisory), 233 warnings — PASS`。
- `L1`：见 §5（match 运行后填）。
- `ok→fail`：无（36 个 fail 单元与改前同一集合）。
- `L1`：312（lead 裁定 A：按「相对不降」判；同窗口回退态 311，见 §5）。

## 5 match 与 A/B（同树同窗口）

lead thread seq4 裁 **A**：checklist4 由 `L1 ≥314` 改为 `L1 ≥ 同窗口回退态`；314 是老树态，不作本卡基线。

| 态 | match 读数 | ratchet |
|---|---|---|
| 回退（`m_state` 枚举，`12:12–12:21`） | `matched 1950/2108 \| L1 **311** \| partial 1451` | LOST `ResetBase/ResetHorizontal/ResetVertical/ResetVertical2` + 新增1 |
| 修正（`m_state int`，`11:58`） | `matched 1950/2108 \| L1 **312** \| partial 1450` | LOST `ResetVertical/ResetVertical2` |

结论：**同树同窗口 311→312（+1）**；`-2` 不是本字段造成，回退反而更低。两个 LOST（`ResetVertical/ResetVertical2`，各 29B）不引用 `UIPushButton`（grep 0），归因到 `apply→export` 整树刷新后的其它已验收标注，非本卡依赖。

checklist2/3 由 lead 改判：用「编译探针前后表（§1）+ match per-function（本表）」两件证据，`asm_truth/SkillUI.json` 不存在。

## 6 复现

```bash
# 1) 注解：UIPushButton.json 0x50 m_state 类型 UIPUSHBUTTON_STATE → int
python3 tools/run_apply_export_idalib.py        # APPLY_RC=0
python3 pipeline/cli.py codegen all             # 生成头不再有 _gap_051
# 2) 编译探针（任取一个成员）
#    /tmp/offs.cpp: #include "Misc/SkillUI.h"
#    extern "C" int off_animState(SkillUI* p){return (int)((char*)&p->m_animState-(char*)p);}
#    编译后 objdump -d 读 mov $0x...,%eax
# 3) 读数
python3 pipeline/check_annotations.py | tail -1
python3 pipeline/cli.py match
```

## 7 边界与后续

- 本卡只动 `data/annotations/structs/UIPushButton.json` 一个字段（m_state 类型），未改 `binary_size`、未改其它成员 offset。
- `m_state` 显示为 int 是临时口径；根因（`emit_headers` 嵌套枚举尺寸=1）需另开 `pipeline/gen/` 卡修。
- **给 Human 的结论**：`SkillUI`/`UITitle` 等 **7 处常数平移**的根因是**嵌套枚举被发射器按 1B 发射**，不是注解数组步长写错。
- 发射器隐患（下一卡追）：生成头写 `char _gap_051[3]`，说明它把枚举当「无成员类 + 3B 填充」，而不是「枚举 size=4」——`emit_headers` 的 `kind=enum` 分支需真枚举建模。修好后 `m_state` 可回退成 `UIPUSHBUTTON_STATE`（本卡临时 int）。
- `CCBRoleState` 的 +108/-12/-340 等族不是本根，未在本卡处理（lead 裁：本卡只结 1 个布局根因+全链验证）。
- 未改 `emit_headers`/`data.py`；`binary_size` 248/101940 未动。
