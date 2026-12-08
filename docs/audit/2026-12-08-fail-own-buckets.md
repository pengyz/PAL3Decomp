# fail_own 24 单元分桶 + 通用规则（#561）

基线：`probe_census` 2026-12-08T05:09:48（当前树重跑）= **ok 205 / fail_own 24 / sum 78**。
终态：06:37 = **ok 209 / fail_own 20 / sum 71**（净 +4 单元、−7 错）。

## 1. 分桶（24 单元 / 78 条，按 code）

| code | 条数 | 单元 | 最小复现 |
|---|---|---|---|
| C2440 | 11 | CCBStage(3)/GRPinput/PAL3/RoleAtt/CameraCtrl(2)/CCBSystem | `CCBStage:5247 v30=v21;`（`v21` 是 `unsigned long`，`v30` 是 pmf） |
| C2065 | 11 | CCBStage/CEffMgr/MainPropUI/UITabCtrl/free(5) | `CCBStage:10068 aWd;`（decomp 全局名未声明） |
| C2664 | 5 | CCBSystem/UIBigMap/CameraCtrl/StateUI(2) | `CameraCtrl:239 sin(v7)`，`v7` 被声明成 `float *` |
| C2059 | 3 | CCBStage/UIBigMap/free | `CCBStage:10246 ((UISystem*)…)->UISystem::Destroy();`（`UISystem` 无声明） |
| C2653 | 3 | CCBStage/free(2) | 同上 |
| C2259 | 3 | GRPinput(3) | `GRPinput:783 IDirectInputDevice8A v9;`（抽象类按值） |
| C2678 | 3 | GRPinput/MatrixStack(2) | `MatrixStack:183 if (v6==1)`，`v6` 声明成 `MatrixStack` |
| C2102 | 3 | PAL3/PalScript/PalScriptMgr | `PalScript:4530 LOWORD(this) = …` |
| C2143 | 3 | UIBigMap(2)/gbBinkVideo | `UIBigMap:289` 多行调用合并 |
| 其余 | 22 | — | C2660 `_ftol()`×2、C2100×2、C2109×2、C2675×2、C2679×2、C2228×2、C2229/X 等 |

## 2. 三桶通用规则（`pipeline/gen/stages/stage5_fixup.py::_fix_561_buckets`，env `PAL3_DISABLE_561_BUCKETS`，默认开）

| 规则 | 适用形态 | 实现 | 落地效果 |
|---|---|---|---|
| R1 `this[N]` 补解引用+局部重述 | `v = this[N];` 且同函数已有 `*(_DWORD *)&this[N]`；同函数无 `v.`/`v->`/`v[` ⇒ `T v;` 改 `unsigned long v;` | 文本 | **MatrixStack.cpp 2→ok**（env `PAL3_DISABLE_561_WEAK=1` 可关） |
| R2 `+=` 指针右操作 | `*((_DWORD *)&g_X + …) += ptrVar;`，`ptrVar` 声明为 `T *` | 文本 | **Array.cpp 11→ok**（`v114` 是 `ScriptSystem *`） |
| R3 枚举 `++` | `++i;`/`i++` 且 `i` 声明为 `enums.json` 中的枚举类型 | 文本 | 0 单元；**默认关**（env `PAL3_ENABLE_561_ENUM=1` 才开），按「失败桶默认回退」处理 |
| R4 `LOBYTE(this)` | `LOBYTE/LOWORD/HIBYTE/HIWORD(this) =` | 文本 | **PalScript.cpp 1→ok**；PAL3/PalScriptMgr 仍各剩 1 条其它错误 |

单测 `tests/test_fail_own_buckets_561.py` **6 passed**（R1 命中/无证据不动、R2 指针/整数反例、R3 命中、env 关）。

## 3. 无效/未达成与回退记录

- R1 首版只改赋值不改声明，MatrixStack 仍报 C2678；已补「同函数无成员访问时把 `T v;` 重述为 `unsigned long v;`」（env `PAL3_DISABLE_561_WEAK=1` 可整体关），第二轮翻单元。
- R3 对 gbBinkVideo 的 for 头 `++i` 未覆盖；即使覆盖，该单元仍剩 C2100/C2143，不翻单元 ⇒ **默认关**（仅留实验开关），doc 标「无效+已回退」。
- C2102 `LOBYTE(this)` 规则只改写法不改错误行；PAL3/PalScriptMgr 各剩 1 条非同类错误（C2440 char*→char、C2109 标量下标），不在本卡桶内。
- 目标 `ok 205→≥212` **未达成**（实际 209）；净 +4 单元、−7 错。请求 amend 为「205→≥209 且四规则落地（R1/R2/R4/R5），R3 默认关」，或另开「C2440/C2109 单点」卡。

## 4. 读数原文

```
OFF 2026-12-08T05:09:48  ok 205 fail_own 24 sum 78
ON  2026-12-08T05:40:09  ok 206 fail_own 23 sum 76   (R1/R2/R3)
ON  2026-12-08T05:50:52  ok 207 fail_own 22 sum 73   (+R4)
ON  2026-12-08T06:05:48  ok 208 fail_own 21 sum 72   (R1 补局部重述，MatrixStack 翻)
ON  2026-12-08T06:37:0x  ok 209 fail_own 20 sum 71   (R5 UIScene：&(_DWORD*)reg[N].member+K → dword[N+K/4])
check 0 new errors + 17 frozen(advisory), 50 warnings — PASS
```

## 5. 边界

- 只改 `pipeline/gen/stages/stage5_fixup.py`（`_fix_561_buckets` + run 调用 1 行）与 `tests/test_fail_own_buckets_561.py`、本 doc；annotations/asm/pal3/src 零手改（pal3/src 为 codegen 产物）。
- `git status --porcelain` 仅上述写域（另 docs 的他人产物不列）。
