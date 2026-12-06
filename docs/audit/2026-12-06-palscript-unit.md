# PalScript.cpp 8 条归因与 CopyFrom 签名落地（#489）

## 0. 结论

- 开工 `probe_census` `2026-12-06T04:10:01`：229/ok195/fail34/imported0；`PalScript.cpp` **8** 条。
- 唯一注解层真错：`CopyFrom 0x00430c10` 的 `sig_model` 多了一个参数（`thisa/a2/a3` 3 个栈参），而二进制只有 2 个。
- 落地后 `PalScript.cpp` **8→6**；收盘 `probe_census` `2026-12-06T04:41:22`：229/**ok195**/fail34/imported0；全库 `sum(errors)=132`。
- 剩余 6 条：929/965 的 cast 已烘进生成源码（改头/注解不生效，见 §5.2 负证据）；4531/5835 在 Hex-Rays/生成器层。按 lead 05:04 的 **A 口径**：本卡收成 8→6 + 6 条交接，不追 ≤3。

## 1. 8 条逐条表

| # | 行 | code | 生成源码/标识符 | 层 | 判据/去向 |
|---|---|---|---|---|---|
| 1 | 635 | C2664 | `CopyFrom((char *)(&a2[1]), a2, v16)` | 注解（签名多参） | **已落**：改 2 参 `void *pDst, void *pSrc` |
| 2 | 641 | C2664 | `CopyFrom((char *)(v15), &pszBuf, v16)` | 同上 | **已落**：同一条签名错误 |
| 3 | 929 | C2446 | `(int **)v1[1][1] != (unsigned long)v1` | 生成器（cast 已烘进源码） | 改头不生效，见 §5.2 |
| 4 | 929 | C2040 | 同上 | 生成器（cast 已烘进源码） | 同上（同一 hunk 两个错误码） |
| 5 | 965 | C2446 | `*(int **)(...) != (unsigned long)result` | 生成器（cast 已烘进源码） | 同上 |
| 6 | 965 | C2040 | 同上 | 生成器（cast 已烘进源码） | 同上 |
| 7 | 4531 | C2102 | `LOWORD(this) = *(_WORD *)(v21[0] + 4)` | Hex-Rays 伪码 | this 被当 16 位写作目标，注解不可达 |
| 8 | 5835 | C2440 | `v6.m_pCurrentTask = (int)this->m_pCurrentTask` | 生成器/union 视图 | union 三视图整体赋值，注解不可达 |

## 2. CopyFrom 签名证据

反汇编 `0x00430c10`：

```text
430c10: 8b c1                 mov    eax,ecx                     ; return this
430c12: 8b 4c 24 04           mov    ecx,DWORD PTR [esp+0x4]     ; pDst
430c16: 8b 11                 mov    edx,DWORD PTR [ecx]
430c18: 8b 4c 24 08           mov    ecx,DWORD PTR [esp+0x8]     ; pSrc
430c1c: 89 10                 mov    DWORD PTR [eax],edx
430c1e: 8a 11                 mov    dl,BYTE PTR [ecx]
430c20: 88 50 04              mov    BYTE PTR [eax+0x4],dl
430c23: c2 08 00              ret    0x8                         ; 2 个栈参数
```

- `ret 8` + 只读 `[esp+4]/[esp+8]` ⇒ 2 个栈参数，原 `sig_model` 3 参（`thisa/a2/a3`）不成立。
- 新 `sig_model`：`cc=thiscall, params=[{pDst,void*},{pSrc,void*}], return=PalScript*`；`void*` 同时接受两处 `char*`/`char**` 实参。
- 重新 apply/export 后调用点已变为两参：`CopyFrom((char *)(&a2[1]), a2)`、`CopyFrom((char *)(v15), &pszBuf)`。

## 3. 两态读数

| 时点 | total | ok | fail_own | PalScript.cpp | 备注 |
|---|---:|---:|---:|---:|---|
| 2026-12-06T04:10:01（开工） | 229 | 195 | 34 | 8 | 未改 |
| 2026-12-06T04:41:22（收盘） | 229 | 195 | 34 | 6 | CopyFrom 修复后 |

`ok` 不降、`sum` 不增、`ok→fail=0`。

## 4. check 前后原文

```text
BEFORE:
0 new errors + 17 frozen(advisory), 45 warnings — PASS

AFTER:
0 new errors + 17 frozen(advisory), 44 warnings — PASS
```

## 5. 剩余 6 条交接

- 929/965 指针与 `unsigned long` 比较：Hex-Rays lvar（`_this`/`v1` 类型），归生成器 lvar 类型规则。
- 4531 `LOWORD(this)`：Hex-Rays 伪码把 this 当 16 位写作目标，归生成器/反编译恢复，不属成员注解。
- 5835 union `_inline_PalScript_m_pCurrentTask`→int：注解 union 三视图 + 生成器整体赋值，归生成器 union 视图规则。

## 5.1 剩余 6 条交接

- 929/965：生成器把哨兵比较写成 `(int **)… != (unsigned long)…`，不能靠成员/全局注解修。
- 4531 `LOWORD(this)`：Hex-Rays 伪码把 this 当 16 位写作目标，归生成器/反编译恢复。
- 5835 union `_inline_PalScript_m_pCurrentTask`→int：注解 union 三视图 + 生成器整体赋值，归生成器 union 视图规则。

## 5.2 B1 负证据（防止重走）

临时把生成头 `pal3/src/globals.h:480` 的 `g_pScriptScopeSentinel` 改成 `void*`，用同一份生成 `PalScript.cpp` 编译，929/965 完全不变：

```text
Z:\tmp\t489\PalScript.cpp(929) : error C2446: '!=' : no conversion from 'unsigned long' to 'int ** '
Z:\tmp\t489\PalScript.cpp(929) : error C2040: '!=' : 'int ** ' differs in levels of indirection from 'unsigned long'
Z:\tmp\t489\PalScript.cpp(965) : error C2446: '!=' : no conversion from 'unsigned long' to 'int *'
Z:\tmp\t489\PalScript.cpp(965) : error C2040: '!=' : 'int *' differs in levels of indirection from 'unsigned long'
```

结论：`(unsigned long)` 强转已在生成源码里，单改 globals 注解/头不会消除；需生成器规则，故不落地该键。

## 6. 写入范围## 6. 写入范围

- `data/annotations/structs/PalScript.json`：仅 `0x00430c10.sig_model`（5 insertions/9 deletions）。
- 本 doc。
- 未改 `pipeline/gen/**`、未 waive、未改检查器。
