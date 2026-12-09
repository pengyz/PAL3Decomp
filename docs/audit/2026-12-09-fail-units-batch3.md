# 失败单元第三批（#590）：三族生成器规则与读数

## 0. 读数（2026-12-09 02:15，tree 231）

- `probe`：**231 / ok 218 / fail_own 13 / sum 53**
- 开工基线（01:18 同树）：231 / ok 217 / fail_own 14 / sum 55
- `link_probe --check`：`unresolved 717`（218 units；开工 710@217 units）、`duplicates 0`、gate 无回归
- `check`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`

## 1. 翻转/改善单元

| 单元 | 开工 | 现在 | 机制 | 规则（file:func） |
|---|---|---|---|---|
| CEffMgr.cpp | 1 C2070 | **ok** | `sizeof(g_EffTable)` 对 `extern char g_EffTable[]` 非法；注解 `char[370720]` | `stage5_fixup._fix_590_batch` rule 5：`sizeof(Name)`→注解尺寸 |
| ScriptVM.cpp | 3（C2660×2、C2100） | 2（C2100） | `_ftol()` 声明为 `long _ftol(double)`；`*(reg_EDI - 2)` 对整型解引用 | rule 2 `_ftol()`→`_ftol(0.0)`；rule 4 `*(reg_X - N)`→`*((_DWORD *)reg_X - N)` |
| RoleSystem.cpp | 3（C2679×2、C2110） | 3（改善但未翻） | `struct gbVec3D pTargetPos; pTargetPos=0.0;`；`(char*)a + (char*)(b)` 双指针 | rule 4 struct 局部 0.0→ZeroMemory（未命中：类型不在 store.struct_members）、rule 3 去 `(char *)` cast |
| UIBigMap.cpp | 5 | 5 | decomp `gbVec3D::operator-` 被断成 `operator)-`；规则只认 `operator)-` 形态，实际源文本是 `operator-` | 未命中，记失败假设 |
| MainPropUI.cpp | 1 C2065 | 1 | `SceneMgr_FormatStatusCaption` 在 decomp/ida_structs/annotations 全无定义记录 | 需另卡（导出面） |
| UIManager.cpp | 1 C2039 | 1 | SDK `gbFogParam` 无 `type`（注解有）| 需 structs/include 写域 |
| CCBStageCam.cpp | 1 C2512 | 1 | `RoleCamera` 无默认 ctor | 需注解/发射 ctor 卡 |

## 2. 三条规则（`pipeline/gen/stages/stage5_fixup.py::_fix_590_batch`，env `PAL3_DISABLE_590_BATCH`）

1. `_ftol()\s*` → `_ftol(0.0)`（VC6 声明 `long __cdecl _ftol(double)`，ST0 为准，实参不参与）。
2. `\*(reg_X - N)` → `*((_DWORD *)reg_X - N)`（寄存器仿真为整型标量后的解引用）。
3. `+ (char *)(` → `+ (`（双指针加法 C2110）。
4. `struct T X;` + 后续 `X = 0.0;` → `ZeroMemory(&X, sizeof(X))`（本条在 RoleSystem 上未命中，见 §1）。
5. `sizeof(Name)` → `data/annotations/globals.json` 中 `char[N]` 的 N（修 CEffMgr C2070）。

单测：`tests/test_590_batch.py` 4 passed。

## 3. 与目标差距（如实）

- `ok ≥216`：**达成（218）**；`sum ≤62`：**达成（53）**。
- `翻 ≥3`：实际只翻 1 个（CEffMgr）＋ ScriptVM 3→2 未翻；其余三单元受注解/decomp/导出面写域限制（§1 后三行）。
- `link unresolved −20`：**未达成**（710→717，+7 来自 2 个新编译单元引入的引用，gate 判为视野扩大、非回归）。

## 4. 复现

```bash
python3 -m pytest -q tests/test_590_batch.py
grep -n "sizeof(g_EffTable)" pal3/src/Effect/CEffMgr.cpp
grep -n "_ftol(" pal3/src/Misc/ScriptVM.cpp
python3 -c "import json;d=json.load(open('data/status/probe_census.json'))['s2'];print(d['ok'],d['fail_own'])"
python3 pipeline/link_probe.py --check | grep unresolved
```
