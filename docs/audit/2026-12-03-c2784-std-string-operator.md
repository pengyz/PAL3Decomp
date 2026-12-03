# C2784「std::operator+ 模板推导失败」：判定与通用归一

- 日期：2026-12-03　任务：#354（C2784 30 条 / 2 单元）
- 结论：**这不是 std::string 代码，也不是模板实例化**。真实错误是生成码把 `PtrArray` 对象当整数/数组基址参与 `+ 4*i`；VC6 在报错时把候选重载 `std::operator+(basic_string, …)` 一并列出，C2784 是次生症状。
- 修法：`pipeline/gen/stages/stage5_fixup.py::_fix_ptrarray_member_arith()`——注解里类型为 `PtrArray` 的成员出现在 `<obj>.member + <offset>` 时，改写为**下标形态** `<obj>.member.m_pData[<idx>]`（PtrArray 首成员 `m_pData` 就是数组基址；`+4*i` 只是字节偏移，最终形态是 `array[i]`）。

## 1. 错误原文与根因链

直编两单元（绕过 census 的 200 字符截断）拿到的完整 msg：

```
PalScriptMgr.cpp(3419): error C2784: 'class std::basic_string<...> std::operator +(const class std::basic_string<...> &,const _E)'
  : could not deduce template argument for 'const class std::basic_string<...> &' from 'class PtrArray'
```

根因链（三层）：

1. decomp 原文：`*(UIListBox **)(g_apSceneScriptPtrs + 4 * v2)`（见 `asm/pal3/decomp/StopSceneScripts_004323c0.json:21/30`）。
2. stage4 `_try_global_name`（`pipeline/gen/stages/stage4_substitution.py:150-180`）：全局 `g_apSceneScriptPtrs`（注解 `globals.json` 类型 `unsigned int`，地址 `0x00d8c328`）落在 `g_ScriptSystemData` 的 struct_instance 区间内，按偏移解析成 `g_ScriptSystemData.m_CmdObjArray0`。
3. 生成码于是成为 `(void **)(g_ScriptSystemData.m_CmdObjArray0 + 4 * i)`——`PtrArray` 是类，`class + int` 触发重载/模板查找，VC6 打印 `std::operator+` 候选并全部推导失败（C2784×6/行）。

## 2. 两个单元 × 每条出错行（before → after）

| 单元 | 行 | 改前 | 改后 |
|---|---|---|---|
| `Script/PalScriptMgr.cpp` | 3419 | `(void **)(g_ScriptSystemData.m_CmdObjArray0 + 4 * i)` | `(void *)g_ScriptSystemData.m_CmdObjArray0.m_pData[i]` |
| `Script/PalScriptMgr.cpp` | 3422 | `(UIListBox **)(g_ScriptSystemData.m_CmdObjArray0 + 4 * i)` | `(UIListBox *)g_ScriptSystemData.m_CmdObjArray0.m_pData[i]` |
| `free_functions.cpp` | 2324 | `(UIListBox **)(g_ScriptSystemData.m_CmdObjArray0 + 4 * v2)` | `(UIListBox *)g_ScriptSystemData.m_CmdObjArray0.m_pData[v2]` |
| `free_functions.cpp` | 2333 | `*(_DWORD *)(g_ScriptSystemData.m_CmdObjArray0 + 4 * v2) = 0` | `*(_DWORD *)&g_ScriptSystemData.m_CmdObjArray0.m_pData[v2] = 0` |
| `free_functions.cpp` | 2344 | `*(_DWORD *)(g_ScriptSystemData.m_CmdObjArray0 + 4 * i)` | `*(_DWORD *)&g_ScriptSystemData.m_CmdObjArray0.m_pData[i]` |

（行号取 census `2026-12-03T12:31:55` 那棵树；行号会随后续 codegen 漂移，复核以同代 census 为准。）

## 3. 为什么不是「忽略 std::string」

- 两行里没有任何 `std::string` 变量或 `operator+` 调用；VC6 的 C2784 文本是「候选重载清单」，列出 `std::operator+` 是因为 `class + int` 触发 ADL/重载查找，它把标准库模板都试了一遍。
- 如果按「标准库代码不进 codegen」处理，改的是 `basic_string` 的声明/实例化，与本次错误无关；错误会保留。
- 实际修复是让 `PtrArray` 以数组基址出现（`.m_pData`），这是类型驱动的通用规则（注解中 11 个 `PtrArray` 成员都适用），不是对某个符号的特判。

## 4. 改动与验证

- 代码：`pipeline/gen/stages/stage5_fixup.py` 新增 `_ptrarray_member_names()`（读注解，进程内缓存）+ `_fix_ptrarray_member_arith()`，在 `_fix_c2440_casts` 之后调用；规则把 `*(T **)(B + 4*i)` 与 `*(T *)(B + 4*i)` 都收成 `B.m_pData[i]` 下标形（lvalue 保留取址 `&…[i]`），幂等。
- 反向测试 `/tmp/test_c2784_ptrarray.py`：7 passed（双星读/单星读/赋值/裸引用/下标/已带 m_pData 中间态）。
- 重生成后直编两单元：`PalScriptMgr.cpp` C2784 0、`free_functions.cpp` C2784 0（两单元仍有其它既存错误族：C2664/C2440/C2109/C2446 等，与本卡无关）。
- `probe all`：`229 units / ok 182 / fail_own 47 / sum 389`（ok 不降；sum 不高于改前 402）；`C2784=0`。
- `check_annotations`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
- `git status pal3/src`：生成物由 codegen 产出，未手改。

## 5. 边界

- 只改 `pipeline/gen/stages/stage5_fixup.py`；未改注解、未改 decomp、未动 `pal3/src`。
- 规则假设：`PtrArray` 的首成员是 `m_pData`（注解 `PtrArray.json` 现状）；若未来 PtrArray 布局变更，本规则需同步。
- 复现：`python3 -m pytest -q /tmp/test_c2784_ptrarray.py`；`python3 pipeline/cli.py probe all`（读 C2784=0）。
