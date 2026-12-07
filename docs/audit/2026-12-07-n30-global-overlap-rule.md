# N30 全局重叠检查：双定义硬错 / 无定义警告（实现与现网读数）

- 卡：`tsk_01M98C3594AVQ84G933CAP`（#549）
- 需求来源：Human 2026-12-07 主对话——「N30 全局重叠检查：双定义硬错 / 无定义警告」
- 落点：`pipeline/check_annotations.py`（`n30_global_overlap_checks` / `_run_n30_global_overlap_gate`，`check()` 尾部调用）
- 单测：`tests/test_n30_global_overlap.py`（7 条）
- 状态：规则与单测已落地；**现网 check 因 13 处真重叠报 13 new errors，清理待写域**（见 §4/§5）

## §0 判定顺序（先命中先落档）

1. 起址相同 ⇒ 合法 union / 同址 extern 视图，**不报**；
2. 任一侧 `declaration_only` 或尺寸不可证（type 缺省、类型未知、`char[]` 无界）⇒ **警告**（无定义重叠）；
3. 任一侧是 struct 容器（另一全局落在其 `binary_size` 块内）⇒ **警告**（成员欠建模视图）；
4. 地址式占位伪对象（`byte_xxxx` 名 + `int` 型等）⇒ **警告**（未正名 / 未定尺寸）；
5. 双方尺寸都可证且区间相交：任一侧是 `T[N]` 数组时，内层对象起址落在**元素边界**内 ⇒ **警告（元素视图）**；
   相对内层元素尺寸**错位**（如 `unsigned int` 落在 +1）⇒ **硬错（数组越界）**；无数组侧 ⇒ **硬错（双定义）**。

警告按类别聚合（每类至多 5 个样例 + 总对数），避免上百条刷屏。

**过渡开关（2026-12-07 22:35）**：存量 8 条硬错（7 双定义 + 1 数组越界）清理落地前，规则**默认关闭**
（`PAL3_CHECK_N30` 需显式=1 才启用）。理由：硬错一开全仓 `check` 恒红，会堵住其他卡的 checklist；
清理与开关同卡落地时把默认值改回 `'1'`，届时 `check` 尾部应回到 `0 new errors + 17 frozen`。

## §1 尺寸规则：为什么只用 `binary_size`，不用成员末端

- 标量走 `_N30_SCALAR_SIZES` 别名表（`int`/`DWORD`/`dword`=4、`char`/`byte`/`BYTE`=1、`float`=4、`double`=8 …；VC6 32 位指针=4）。
- 数组 `T[N]` = N × T 尺寸；`T[]` 无界 ⇒ 尺寸不可证（归「无定义警告」）。
- struct 名 ⇒ 用 `structs/<Cls>.json` 的 **`binary_size`**（编译器产物，整块尺寸），**不用成员末端**：
  成员不全时会低估末端（`known_members` 有大量 `_tail_`/`_gap_` 空洞，#534 实测 `_tail_` 只覆盖 228 条、237 处、1.17MB），
  用末端会把「实际越界」判成「不重叠」= **漏判**；`binary_size` 的代价是块内 padding 也算进声明区间，宁可多报不漏报。
- 该口径与 `pipeline/gen/global_overlap.py`（唯一读点）的成员判定互补：N30 判「块级重叠」，成员级分解仍由 `global_overlap` 负责。

## §2 现网读数（`python3 pipeline/cli.py check`，规则上线后）

```
8 new errors + 17 frozen (advisory), 52 warnings — FAIL (新增违规阻断; 存量冻结请修后从基线移除)
```

8 条硬错 = 7 条双定义 + 1 条数组越界（每条含两个 VA、两个名、双方类型/尺寸、重叠字节数）：

| # | 类型 | VA | 全局 A | VA | 全局 B | 重叠 |
|---|---|---|---|---|---|---|
| 1 | 双定义 | 0x00bfda40 | `g_bRoleFadeInFlag` int | 0x00bfda41 | `g_bSwitch2MenuFlag` int | 3B |
| 2 | 双定义 | 0x00bfda41 | `g_bSwitch2MenuFlag` int | 0x00bfda44 | `g_nWolfIndex` int | 1B |
| 3 | 双定义 | 0x00d91780 | `g_fUIColorParam` int | 0x00d91781/82/83 | `g_DefaultColorR/G/B` char | 1B ×3 |
| 4 | 双定义 | 0x00d92785 | `g_bUICoverPending` int | 0x00d92788 | `g_SceneTransitionBuffer` int | 1B |
| 5 | 双定义 | 0x01895558 | `g_bStageParamInited` int | 0x01895559 | `g_bEffMgrShutdownRegistered` int | 3B |
| 6 | 数组越界 | 0x005dfdeb | `g_bDamageScaleTenthEnabled` char[25] | 0x005dfdec | `g_nCombatRandSeed` unsigned int | 4B |

（原 13 条里的 6 条数组越界在细化判据后有 5 条降为「元素视图警告」：`Format`/`aBasedataSystem`、`g_pfnUpdateFuncs`/3 个 `char*` 槽、`g_ScriptCounters`/`KEEP_dword_0205C` —— 它们的内层起址都落在元素边界内，属视图分解而非尺寸越界。）

警告 4 类：容器视图 333 对 / 占位伪对象 174 对 / 一侧无定义 65 对 / 元素视图 5 对（聚合后 4 条）。

## §3 单测（`tests/test_n30_global_overlap.py`，7 条）

1. 双定义重叠 → 硬错（断言含两 VA、两名、`2 字节`）；
2. 有定义 vs 无定义（`char[]`）→ 只警告；
3. 合法 union / 同址 extern（同址两名）→ 不报；
4. `[N]` 数组越界 → 硬错（含「数组越界」）；
5. 地址式占位伪对象互叠 → 只警告；
6. struct 容器内视图 → 只警告；
7. `declaration_only` → 只警告。

```
$ python3 -m pytest tests/test_n30_global_overlap.py -q
7 passed in 0.11s
```

## §4 清理计划（待写域放行后执行，逐条带证据）

- **位标志组**（`g_bRoleFadeInFlag`/`g_bSwitch2MenuFlag`/`g_bStageParamInited`/`g_bEffMgrShutdownRegistered`/`g_bUICoverPending`）：
  decomp 实证都是 `LOBYTE(x)=…` 写 / `x & 1` 位测试（`Actor_DoSceneTransition` 的 `LOBYTE(g_bRoleFadeInFlag) = v61[19]`、
  `CCBStage_SetParam` 的 `(g_bStageParamInited & 1) == 0`、`CCBUICtrl_DlgProcInput` 的 `(g_bEffMgrShutdownRegistered & 1) == 0`），
  `int`(4B) 是错的 ⇒ 改 `char`(1B)。改完 #1/#4/#5 与 #2 全部消解。
- **颜色视图组**（`g_DefaultColorR/G/B`）：decomp 0 引用 ⇒ 删三条（`g_fUIColorParam` 保留）。
- **`g_bDamageScaleTenthEnabled`（char[25]）**：证据冲突——Family B 曾按 IDA「下一符号间距 +0x19」定 char[25]，
  但 `g_nCombatRandSeed`(unsigned int) 就在 +1 且有 279 处 decomp 引用；decomp 只用到 `g_bDamageScaleTenthEnabled[0]`。
  需 IDA 复核二者谁是视图（改 `char[1]` 或把 `g_nCombatRandSeed` 标成该缓冲内的别名视图），**不猜**。

## §5 边界

- 本规则不判「谁该改」：硬错只陈述重叠事实，清理方向由 §4 的证据决定；
- `58/61/62` 步：`Format` 与 `g_pfnUpdateFuncs` 的数组尺寸若实际是视图分解（成员级），改 `struct`/`union` 建模后自然归入「容器视图警告」。

## §4.1 清理预演（只读副本，判据层预测）

把 `data/annotations/` 整树复制到 `/tmp/n30_fix`，只在副本上做下面 9 处改动，再用本卡 N30 规则重跑：

| 地址 | 名 | 旧型 | 新型 | 依据 |
|---|---|---|---|---|
| `0x00bfda40` | `g_bRoleFadeInFlag` | int | char | `Actor::DoSceneTransition` 的 `LOBYTE(g_bRoleFadeInFlag) = v61[19]` |
| `0x00bfda41` | `g_bSwitch2MenuFlag` | int | char | 同函数 `LOBYTE(g_bSwitch2MenuFlag) = v61[18]`；`(_BYTE)` 读 |
| `0x00d92785` | `g_bUICoverPending` | int | char | `LOBYTE(g_bUICoverPending) = v92`；`!(_BYTE)` 读 |
| `0x01895558` | `g_bStageParamInited` | int | char | `(g_bStageParamInited & 1) == 0` + `LOBYTE(...) |= 1` |
| `0x01895559` | `g_bEffMgrShutdownRegistered` | int | char | `(g_bEffMgrShutdownRegistered & 1) == 0` + `LOBYTE(...) |= 1`（两处调用点） |
| `0x005dfdeb` | `g_bDamageScaleTenthEnabled` | char[25] | char[1] | decomp 只用 `[0]`；`g_nCombatRandSeed`（+1 处真 4 字节 LCG `214013*x+2531011`，279 引用）证明 25 是 IDA 块边界不是对象尺寸；`char[1]` 仍保 `char*`，Family B 的 C2664 不回归 |
| `0x00d91781/82/83` | `g_DefaultColorR/G/B` | char | 删除条目 | decomp 0 引用；`pal3/src`、`include/` 除生成头 `globals.h:914-916` 外 0 引用 |

预演结果：**`N30 errors = 0`、`warnings = 4`（容器视图 332 / 占位伪对象 174 / 一侧无定义 65 / 元素视图 5）**。即 9 处改动足以让 N30 从 8 条硬错降到 0，警告仍按类聚合。

同时确认代码侧不受影响：5 个标志在 `pal3/src` 的写入全是 `LOBYTE(x) = …`，读取是 `(_BYTE)x` / `x & 1`（`PAL3.cpp:1023/1031`、`Actor.cpp:2022/2023/1940/2298/2299/2367`、`PalScript.cpp:5118/5382`、`CCBStage.cpp:8002/8004`、`CCBStageCam.cpp:1875/1877`、`CCBUICtrl.cpp:2620/2622`、`UIGameFrm.cpp:322`、`UICoverFrm.cpp:72`），`char` 声明下这些宏/强制转换仍合法。

## §4.2 可直接应用的补丁（2026-12-07 23:00 现网复核后重生成）

- 现网 `data/annotations/globals.json`（mtime 20:08，2440 条）在生成补丁时**未漂移**：12 个相关条目名/类型与 §4.1 表一致。
- 补丁文件：`/tmp/n30_stash/globals_after.json`（= 应用后全文），与现网的 `diff -u` 仅 **90 行**（6 处 `type`+`source` 追加、3 个条目整块删除），无重排、无格式化噪声。
- 应用方式（任选其一，写域放行后执行）：
  ```
  cp /tmp/n30_stash/globals_after.json data/annotations/globals.json
  PAL3_CHECK_N30=1 python3 pipeline/cli.py check   # 期望 0 new errors + 17 frozen
  ```
- 我已在临时树 `/tmp/n30_stash/tree`（globals 用应用后版本、`structs` 软链现网）上直接调用 `n30_global_overlap_checks(root)` 复跑：**errors=0、warnings=4**（与 §4.1 预演一致），现网同函数调用仍为 errors=8，说明 9 处改动确实是充分且最小的。
- 只改 `globals.json` 条目，不改任何 `structs/*.json` 的 `binary_size` 或成员 offset；`char` 声明与代码侧 `LOBYTE(...)`/`& 1` 用法兼容（§4.1 已列调用点）。

## §4.3 落地记录（2026-12-07 23:03–23:06，按 lead 三条条件）

**条件①：先规则、再数据，两次 check 分开**
```
# 阶段一（N30 规则在仓库、数据未动）
$ PAL3_CHECK_N30=1 python3 pipeline/check_annotations.py
8 new errors + 17 frozen (advisory), 51 warnings — FAIL（8 条全 N30）
EXIT=1

# 阶段二（补丁应用后）
$ PAL3_CHECK_N30=1 python3 pipeline/check_annotations.py
0 new errors + 17 frozen(advisory), 52 warnings — PASS
EXIT=0
```
随后把开关默认值从 `'0'` 改回 `'1'`，官方门禁复核：
```
$ python3 pipeline/cli.py check
0 new errors + 17 frozen(advisory), 51 warnings — PASS
EXIT=0
```

**条件②：只删/改类型，不新增全局**
- 类型收窄 6 条：`0x00bfda40 g_bRoleFadeInFlag int→char`、`0x00bfda41 g_bSwitch2MenuFlag int→char`、`0x00d92785 g_bUICoverPending int→char`、`0x01895558 g_bStageParamInited int→char`、`0x01895559 g_bEffMgrShutdownRegistered int→char`、`0x005dfdeb g_bDamageScaleTenthEnabled char[25]→char[1]`。
- 删除 3 条：见 §5.1。
- 未新增任何全局；条目数 2440 → 2437。

**条件③：备份 + 差分行数对账**
```
$ cp data/annotations/globals.json /tmp/globals.before.json   # 应用前备份
$ cp /tmp/n30_stash/globals_after.json data/annotations/globals.json
$ git diff --numstat data/annotations/globals.json
53	50	data/annotations/globals.json      # = HEAD→工作树；其中本卡相对「应用前文件」13+/31−
```
对账：对 HEAD 是 53+/50−，因为工作树在应用前已含其他已验收卡（#541/#538 等）的未提交改动（41+/20−）；本卡自身只动 13+/31−（6 个条目各改 `type`+`source` 两行、3 个条目各删 5 行）。

**条件④（附加）：hook 实测拦截**
```
$ # 临时往 globals.json 塞一对重叠全局 0x0000f000(int) / 0x0000f002(int)
$ git add data/annotations/globals.json && git commit -m "probe"
ERROR: N30全局双定义重叠：0x0000f000 的 g_tempOverlapA(int,4 字节) 与 0x0000f002 的 g_tempOverlapB(int,4 字节) 重叠 2 字节（同一存储被声明成两个完整对象）
1 new errors + 17 frozen (advisory), 52 warnings — FAIL (新增违规阻断)
COMMIT_EXIT=1     # 提交被拦，HEAD 未变；探针已用补丁版文件还原，grep 0x0000f000 = 0、条目数回到 2437
```

**单测**：`pytest -q -k n30` ⇒ `8 passed`（默认开启后未回归）。

## §5.1 删除的三条（lead 条件②）

| 名称 | 地址 | 与谁重叠 | 删除后由谁承接 |
|---|---|---|---|
| `g_DefaultColorR` | `0x00d91781` | `g_fUIColorParam`(`0x00d91780`, int 4B) 重叠 1 字节 | `g_fUIColorParam` 的第 0 字节 |
| `g_DefaultColorG` | `0x00d91782` | 同上，重叠 1 字节 | `g_fUIColorParam` 的第 1 字节 |
| `g_DefaultColorB` | `0x00d91783` | 同上，重叠 1 字节 | `g_fUIColorParam` 的第 2 字节 |

证据（decomp 原文，抽 5 条）：
1. `UIGameFrm_SetDefaultColorsvoid_00445a60.json:8` — `*(_WORD *)((char *)&g_fUIColorParam + 1) = 15424;`（一次写第 1、2 字节 = G/B）
2. 同文件 `:9` — `LOBYTE(g_fUIColorParam) = 64;`（写第 0 字节 = R）
3. 同文件 `:16` — `HIBYTE(g_fUIColorParam) = -56;`（第 3 字节 alpha）
4. `UIScenePanel_Rendervoid_0043ad40.json:69` — `m_nStateTextureColor = (int)&g_fUIColorParam;`（整块当 D3D 颜色用，取址不是别名）
5. `sub_43B660_0043b660.json:58` — `m_nGrowBy = (unsigned int)&g_fUIColorParam;`（同形态第二处）
补充：`g_DefaultColorR/G/B` 在 `asm/pal3/decomp/` 全量 grep **0 命中**，`pal3/src`、`include/` 除生成头 `globals.h:914-916` 外 0 引用。
