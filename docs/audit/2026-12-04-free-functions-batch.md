# free_functions.cpp 50 错分族（#404）

## 0. 结论

- `pal3/src/free_functions.cpp` 当前 **50 错 / fail**（`probe_unit` 实跑，2026-12-04）。
- 按错误码分 5 族：**C2664×14、C2065×10、C2440×7、C2446×4、C2040×4**，其余 11 条为 C2653/C2059/C2556/C2371/C2166/C2297/C2113/C2373。
- 分族后判断：**0 条是「生成器规则可安全通用修」的族**；50 条全部落在以下两类：
  - **A 类（18 条）decomp 内部符号泄漏**：`VFileSystem`/`scAsmDecoder`/`UISystem`/`COERCE_UNSIGNED_INT64`/`nearby_5359B0`/`SingletonThunk_00539530`/`crt_sub_00541490`/`aWt`/`g_apSceneScriptPtrs`/`aPal3CombatSyst` ——这些不是注解/头文件里的名字，是 Hex-Rays 对未命名实体的占位，必须回 IDB/decomp 侧处理。
  - **B 类（32 条）调用点 ABI/semantic 错**：`SendWindowMessage(HWND)` 传 `CCBUICtrl*`、`BinkOpen(void*)` 传 `char*`/`unsigned int`、`BinkSetVolume(int)` 传 `BINK*`、`(DLGPROC)Class::Method` 缺 `&`/静态不匹配、`v2 < nIndex`（`nIndex` 是 `void*` 参数）等——修法都要求「知道该对象真实句柄/该参数真实类型」，属注解或 decomp 重导，不是生成器形规则。
- 因此本卡**只做分族归因**，不落生成器修；目标「≤10 或 ok」需要写域扩到 `asm/pal3/decomp/` 或 `data/annotations/` 的后续卡。
  这与 #356/#386 的处理一致：先钉死「不可通用修」的证据，避免后续继续误投。

## 1. 分族表

| 族 | 条数 | 代表 line | 原文/根因归属 |
|---|---|---|---|
| C2664 实参类型（char*） | 9 | 7544 | `'void (int,char *,int *,int)' : cannot convert parameter 2 from 'unsigned char *' to 'char *'`（调 decomp 合成名函数，第二参 `_BYTE*`） |
| C2664 实参类型（HWND） | 2 | 7078 | `SendWindowMessage : cannot convert parameter 1 from 'class CCBUICtrl *' to 'struct HWND__ *'` |
| C2664 实参类型（Bink） | 3 | 11157 | `BinkOpen : cannot convert parameter 1 from 'const char *' to 'void *'`；11184 `BinkSetVolume ... from 'class BINK *' to 'int'` |
| C2065 未声明标识符 | 10 | 2158/2226/2824/6818/8672/8674/8949/10366/10891/10957 | `VFileSystem`/`scAsmDecoder`/`g_apSceneScriptPtrs`/`aPal3CombatSyst`/`COERCE_UNSIGNED_INT64`/`nearby_5359B0`/`SingletonThunk_00539530`/`aWt`/`crt_sub_00541490`/`fn`（decomp 占位名） |
| C2440 函数指针转换 | 5 | 6644/6665/6688/6758/6775 | `'type cast' : cannot convert from '' to 'int (__stdcall *)(HWND,uint,uint,long)'`；表达式为 `(DLGPROC)CCBStageCam::StoreCurrentView`（成员函数名缺 `&`，且 ABI 不匹配） |
| C2440 double→对象指针 | 1 | 10999 | `v11 = (PAL3 *)g_CurrentTime;`（`g_CurrentTime` 是 double 槽存 4B 指针） |
| C2440 void*→int | 1 | 1702 | `v8 = nIndex;`（`nIndex` 为 `void*` 形参，赋给 int 局部） |
| C2446/C2040 指针与整数比较 | 4+4 | 1692/1699/1702/1724 | `if ( v2 >= 0 && v2 < nIndex )`（`nIndex` 是 `void*`） |
| C2653 未知类 | 3 | 2158/2226/5992 | `VFileSystem`/`scAsmDecoder`/`UISystem` 作类名使用，头里无声明 |
| C2059 语法 | 2 | 2158/2226 | 与 C2653 同行的 `::` 解析残留 |
| C2556/C2371 返回型冲突 | 1+1 | 2863 | `GetOpcodeParamTypes` 与已有声明返回型不同（`unsigned char*` vs `unsigned __intN`） |
| C2166 const 赋值 | 1 | 4609 | l-value 是 const 对象，生成码对 const 成员赋值 |
| C2297 `+=` 类型 | 1 | 9566 | `+=` 右操作数是 `char *` |
| C2113 指针减法 | 1 | 10240 | 非指针减指针 |
| C2373 修饰符冲突 | 1 | 10810 | `PAL3_LoadUICursor` 重定义类型修饰不同 |

## 2. 为什么生成器不能安全通用修

| 族 | 为什么不能形规则修 | 需要的证据/写域 |
|---|---|---|
| C2664 char*/HWND/Bink | 参数真实类型已由 SDK 头固定；改调用点必须知道「该对象哪个成员是句柄 / 哪个参数是字节缓冲」，乱 cast（`(char*)`、`(HWND)`）能过编译但语义错，违背 `gotcha_verify_the_layer_before_patching` | 注解（成员/形状）或 decomp 重导 |
| C2065/C2653/C2059 占位名 | 名字本身不在任何注解/头文件；生成器无法「猜」出正确类或全局 | `apply→export` 重生成 decomp（占位名来自 IDA 端）/ 注解补登 |
| C2440 WNDPROC 5 条 | `(DLGPROC)Class::Method` 是成员函数名当自由函数用的 decomp 形态；补 `&` 仍是成员指针，ABI 不匹配，必须回到源函数身份（static/thunk） | decomp/IDB 身份 |
| C2440 double/void*→int | 需要该变量的类型（局部 `double` 槽 / 形参 `void*`），生成器阶段已无此信息 | 注解/参数类型；#402 只处理了「赋值形态」，此处是形参与 cast 形态 |
| C2446/C2040 | 同上：`nIndex` 形参类型 | 注解 |

## 3. 读数与边界

```text
probe_unit pal3/src/free_functions.cpp → fail 50
error codes: C2664 14 / C2065 10 / C2440 7 / C2446 4 / C2040 4 / 其余 11
```

- 写域：本卡仅 `pipeline/gen/`、`tests/`、本 doc；**未改** `data/annotations/`、`asm/pal3/decomp/`。
- 未跑 `codegen all`（本卡无生成器改动）；`git status data/annotations` 为空（见提交 evidence）。
- 目标「≤10 或 ok」在现写域内不可达；需 lead 二选一：
  1. 把写域扩到 `asm/pal3/decomp/`（重导 free_functions 的 0x… 函数，消占位名）+ `data/annotations/`（补句柄/形参类型）；
  2. 按「SDK 边界判定」目的 re-scope 本卡为「分族归因完成、0 落地」，把修法拆成两张卡（decomp 重导 / 注解补齐）。
