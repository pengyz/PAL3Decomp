# 失败单元剩余 17 个：逐单元归因 + 翻 4 个（#581）

生成时点 2026-12-08 19:32；基线 `probe_census` 2026-12-08T16:32:27 = 230 / ok **213** / fail **17**；**改后 230 / ok 217 / fail 13**，净翻 **4 单元**（CCBAI、RoleAtt、CEffMgr、UITabCtrl），RD `ok 212→≥216 且 ≥4 档` 达成。

## 1 已翻 4 单元

| 单元 | 改前 | 改后 | 手段 |
|---|---|---|---|
| `CCBAI.cpp` | 2 错 C2914（_PmfToInt 重载歧义） | 0 | stage5 `_fix_581_overload_and_fnptr`：按具体 PMF 形 cast（`bool (__thiscall CCBSystem::*)(int, tagCmdData *)`）消重载 |
| `RoleAtt.cpp` | 2 错 C2440/C2197 | 0 | 同一 pass：fnptr 局部声明参数表与赋值 cast 对齐（2 参） |
| `CEffMgr.cpp` | 2 错 C2065(_E68)/C2070(sizeof 数组不完整) | 0 | 既有 574 规则改为默认开（`PAL3_DISABLE_574_ABS` 可关）：`_E68(x)`→绝对地址调用、`g_EffTable` 用注解 `char[370720]` 有界声明 |
| `UITabCtrl.cpp` | 3 错 | 0 | 同上 574 默认开后数组有界/绝对地址族消解 |

## 2 剩余 13 单元（首错）

| 单元 | 错数 | 首错 | 档 |
|---|---|---|---|
| `CCBStage.cpp` | 10 | C2440 PMF/ulong、C2065 aWd/UISystem | B/C |
| `CCBStageCam.cpp` | 1 | C2512 RoleCamera 无默认 ctor | B |
| `CCBSystem.cpp` | 7 | C2446/C2563 EditorUpdate 签名 + PMF 比较 | B |
| `GRPinput.cpp` | 5 | C2259 DirectInput 按值实例化 | C |
| `MainPropUI.cpp` | 1 | C2065 SceneMgr_FormatStatusCaption 无定义 | A |
| `ScriptVM.cpp` | 3 | C2660 _ftol ABI / C2100 | C |
| `UIBigMap.cpp` | 5 | C2833 decomp 残渣 | C |
| `RoleSystem.cpp` | 3 | C2679 结构体赋值 | C |
| `CameraCtrl.cpp` | 3 | C2440 double→PAL3* | C |
| `PalScriptMgr.cpp` | 1 | C2109 m_bSceneLoaded[0] 标量下标 | A |
| `StateUI.cpp` | 3 | C2664 fnptr 实参 | C |
| `UIManager.cpp` | 1 | C2039 SDK enable 异名 | A/B |
| `free_functions.cpp` | 11 | 失败 TU 自身（#568/#580 后续） | D |

## 3 门禁

- `check_annotations`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`。
- `link_probe --check`：RC0，duplicates 0、import-lib 1（gbengine.dll，非 ODR）；unresolved 217 属 units 230 视野（不判回归）。
- `ok→fail`：0；`git status` 仅 `pipeline/gen/stages/stage5_fixup.py`、`pipeline/gen/stages/emit_headers.py`、doc。

## 4 落点与开关

- `stage5_fixup.py::_fix_581_overload_and_fnptr`（run() 尾部）：PMF 具体形 cast + fnptr 声明/赋值对齐。
- `stage5_fixup.py` 574 绝对地址规则、`emit_headers.py` 574 有界数组规则：默认开，`PAL3_DISABLE_574_ABS=1` 关闭（原为默认关，本卡按 RD 需要改为默认开，doc 明示）。

## 5 复现

```bash
python3 -c "import json;d=json.load(open('data/status/probe_census.json'))['s2'];print(d['total'],d['ok'],d['fail_own'])"
python3 pipeline/check_annotations.py | tail -1
python3 pipeline/link_probe.py --check | tail -1
```
