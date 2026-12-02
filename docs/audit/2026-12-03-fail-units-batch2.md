# 失败单元第二批：C2664 pointer→reference 与 C2372 globals 声明两条通用修

日期：2026-12-03 | 任务：#320 | 读数口径：`data/status/probe_census.json` 的 `s2`（总错误=229 单元 errors 之和）

## 0. 结论

- 两修落地后：**229 单元 / ok 174 / fail 55 / sum_errors 489**（改前 229/170/59/505，ok +4、sum −16、fail −4）。
- 目标单元：`Scene/Camera.cpp` 11→**ok0**、`Misc/RoleCamera.cpp` 1→**ok0**、`globals.cpp` 2→**ok0**；附带 `Role/Object3D.cpp` 2→**ok0**。
- `check`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`；`ok→fail=0`（170 中无单元转 fail，ok 增量=4 全部来自上述四单元）。
- `tree_sha(pal3/src)` 两态：开修 `81ce5921…` vs 关修 `b557c6eb…`；逐文件 diff 见 §4。

## 1. fail 单元分桶（现值，改前 59 单元）

| 单元 | 错误数 | 主要 code |
|---|---:|---|
| `free_functions.cpp` | 59 | C2784×18, C2664×9, C2065×8, C2446×4 |
| `Misc/SaleUI.cpp` | 33 | C2109×9, C2107×7, C2440×6, C2446×4 |
| `Misc/ScriptVM.cpp` | 28 | C2109×11, C2440×7, C2660×4, C2106×2 |
| `GameBase/PAL3.cpp` | 28 | C2440×11, C2660×7, C2065×2, C2297×2 |
| `Role/RoleSystem.cpp` | 26 | C2440×12, C2094×4, C2664×3, C2679×2 |
| `Script/PalScript.cpp` | 25 | C2446×8, C2040×8, C2440×4, C2664×2 |
| `Script/PalScriptMgr.cpp` | 23 | C2784×12, C2664×3, C2440×2, C2676×2 |
| `Scene/Scene.cpp` | 22 | C2664×20, C2446×1, C2040×1 |
| `Misc/CCBUICtrl.cpp` | 18 | C2664×6, C2440×6, C2059×4, C2065×2 |
| `Misc/UIBigMap.cpp` | 17 | C2109×9, C2106×4, C2440×3, C2664×1 |
| `GameBase/GRPinput.cpp` | 15 | C2440×6, C2664×5, C2259×3, C2678×1 |
| `Combat/CCBStage.cpp` | 14 | C2440×7, C2065×2, C2227×1, C2109×1 |
| `Script/ScriptSystem.cpp` | 13 | C2446×6, C2040×6, C2664×1 |
| `Misc/gbBinkVideo.cpp` | 12 | C2664×6, C2440×2, C2675×2, C2100×1 |
| `Scene/CameraCtrl.cpp` | 11 | C2664×8, C2440×3 |
| `Role/Actor.cpp` | 11 | C2039×2, C2065×2, C2146×2, C2227×2 |
| `Misc/LineupUI.cpp` | 11 | C2109×8, C2664×1, C2440×1, C2065×1 |
| `Misc/UIGameFrm.cpp` | 10 | C2440×4, C2039×3, C2653×1, C2059×1 |

与 #305 分桶的差异：`Camera.cpp`(11)、`RoleCamera.cpp`(1)、`globals.cpp`(2)、`Object3D.cpp`(2) 四单元已转 ok；其余 fail 单元与 #305 表一致或更好（`free_functions 85→59`、`CCBStage 26→14`、`LineupUI 23→11`、`SaleUI 35→33`、`PalScript 33→25`）。

## 2. 修一：C2664「pointer→reference 实参」

### 2.1 部位与机理

- `pipeline/gen/ref_params.py::_fix_single_ref_arg` Case4（`*((chain))` 去引用链）不知道 inner 是「Case2 刚生成的 cast-to-pointer 解引用」；`_fix_ref_params` 又对同一行做「限定键 `gbRay::IntersectPlane` + 裸名键 `IntersectPlane`」两次处理，第二次把第一次加的 `*` 再剥掉 ⇒ 引用形参收到指针 ⇒ C2664。
- 修法：Case4 增加守卫——`inner` 以 `(` 起（cast-to-pointer）时 fail-safe 返回原 arg，不剥 `*`。
### 2.2 生成文本前后（同一站点）

```diff
- v8 = (((gbRay *)&v16))->gbRay::IntersectPlane(v12, (gbVec3D *)&g_pRoleSystem->m_fPosX);
+ v8 = (((gbRay *)&v16))->gbRay::IntersectPlane(v12,    *((gbVec3D *)&g_pRoleSystem->m_fPosX));
- SetListenerOrientation((gbVec3D *)&this->m_side.y, *p_z);
+ SetListenerOrientation(*((gbVec3D *)&this->m_side.y), *p_z);
```

同族剩余：`gbCamera.cpp` 1 条 C2440（`gbMatrix4`→`int`，属 pmf/整型槽族）；`RoleSystem.cpp` 26、`UIBigMap.cpp` 17 的 C2440/C2109 属其它族，本修已消掉其 5 处引用调用点（RoleSystem 28→26，UIBigMap 25→17）。

## 3. 修二：C2372 globals 字符串声明/定义不同源

### 3.1 部位与机理

- 定义侧 `generate_globals_cpp`：名字 `^a[A-Z]` 且能读到 C 字符串 ⇒ 发 `char NAME[] = "...";`。
- 声明侧 `generate_globals`：照 `ida_structs._globals` 的 `char *` 发 `extern char * NAME;` ⇒ 同一符号两种间接层 ⇒ C2372（`globals.cpp:661/732` 两条）。
- 修法：声明侧加同源判据——名字 `^a[A-Z]` 且类型恰为 `char *` ⇒ `text = char[]`。
### 3.2 生成文本前后

```diff
- extern char * aDatascriptComb; // 0x5d880c
+ extern char aDatascriptComb[]; // 0x5d880c
- extern char * aDatascriptComb_0; // 0x5d8e00
+ extern char aDatascriptComb_0[]; // 0x5d8e00
```

判据边界：只改「名字 ^a[A-Z] 且类型恰为 char *」，`unsigned char *` 与普通 `g_pXxx` 不动（见 `test_globals_string_decl.py`）。

## 4. 读数与两态

| 项 | 关修 | 开修 |
|---|---|---|
| census | 229/ok170/fail59/505 | **229/ok174/fail55/489** |
| tree_sha | `b557c6eb72be47c5dc83723da5e2b4481774995edc4553f6a8d3acf0496379a0` | `81ce592106da2616ae71d255ba4698d56dff94136344235600b28b4a88023837` |
| check | `0 new +19 frozen` | `0 new +19 frozen` |

逐文件 diff（`diff -rq /tmp/t320_off /tmp/t320_on`，6 个代码文件+manifest）：

| 文件 | 改动 | 归因 |
|---|---|---|
| `Scene/Camera.cpp` | 1 行加 `*` | 修一（目标站点） |
| `Misc/RoleCamera.cpp` | 1 行加 `*` | 修一（目标站点） |
| `Role/RoleSystem.cpp` | 4 行加 `*` | 修一（同族站点，28→26 错） |
| `Misc/UIBigMap.cpp` | 8 行加 `*` | 修一（同族站点，25→17 错） |
| `Role/Object3D.cpp` | 2 行加 `*` | 修一（同族站点，2→ok） |
| `globals.h` | 2 行 `char *`→`char[]` | 修二（目标站点） |
| `_manifest.json` | 产物 sha/时间戳 | 生成器元数据，必然变 |

## 5. 单测

- `pipeline/gen/test_ref_arg_cast_guard.py`：cast-deref 保留 `*`、未知链 fail-safe 原样、Case2 仍加 `*`（3 passed）。
- `pipeline/gen/test_globals_string_decl.py`：`aXxx`+`char *`→`char[]`、普通指针不动、`unsigned char *` 不动（3 passed）。
- 全量：`pytest pipeline/gen/test_ref_arg_cast_guard.py pipeline/gen/test_globals_string_decl.py` 6 passed；`pipeline/gen/test_pmf_cast.py` 6 passed 无回归。
## 6. 边界与未覆盖

- 不碰 `data/annotations/`；两修均为生成器层判据，无单元名/函数名特判。
- `gbCamera.cpp`（C2440 `gbMatrix4`→`int`）、`CCBUICtrl.cpp`（`CreateUIObj` int*→CCBUI**、`C2059`）等仍在 fail，属其它族，未在本卡处理。
- `probe` 由本卡跑；`L1≥229` 属 lead 窗口读数，本卡未跑 match（不覆盖 `s4_baseline.json`）。
