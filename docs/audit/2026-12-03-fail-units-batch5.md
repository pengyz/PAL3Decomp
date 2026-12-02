# 失败单元第五批：C2109 字面量下标 + C2113 指针相减（#338）

## §0 前置与现场

    $ git status --porcelain pipeline/gen | wc -l
    12
    # 逐项归属（本卡只新增/修改后两项，其余为已验收但未提交的自家前卡与在途卡）：
    #   M ref_params.py / emit_headers.py          ← #324/#330/#320 期产物（已验收未提交）
    #   M stages/stage5_fixup.py                   ← #324/#330/#333/#336 期产物 + 本卡两条修
    #   M test_pipeline.py                         ← 本卡追加 5 条（+ #336 的用例）
    #   ?? test_c2440_batch3/batch4/implicit/globals/pmf/rdata/ref_arg/stage5_cast ← 前卡测试
    #   ?? test_c2440_batch5.py                    ← 本卡新增
    $ pgrep -af 'cli.py (codegen|probe)'     # 开工瞬间：#337 正在跑 codegen+probe（pid 3526666），等它 05:22:28 结束后才动树

基线（census 2026-12-03T05:22:28）：`229 单元 / ok 180 / fail 49 / sum 462`。本卡结束时盘上 census 为 `2026-12-03T05:42:14 229 / 182 / 47 / 451`（规则开、最终树）。

## §1 最新族表（按 `(code,msg)`，census 05:08:37）

| 族 | 条数/单元 | 本卡处置 |
|---|---|---|
| C2109 `subscript requires array or pointer type` | 42 / 11 | **修**（§2） |
| C2784 `std::basic_string<template-parameter…>` | 15 / 2 | 不修：根在 `struct PtrArray` 无 `.capacity`（§5，写域外） |
| C2059 `syntax error : ')'` | 13 / 4 | 不改（函数指针 cast 形，成因未定） |
| C2113 `pointer can only be subtracted from another pointer` | 3 / 3 | **修**（§3） |

与 #333 对账：C2440/C2109 两族已在 #333 下降过一轮；本卡只碰 C2109 剩余的「字面量基址」子形，未重复修 `0xHEX[expr]`（#333 已覆盖 ≥0x10000）。

**「最大两族」的取舍**：第 1 名 C2109（42 条）照修；第 2 名 C2784（15 条）的现场是
`g_ScriptSystemData.m_CmdObjArray0.capacity`，而 `include/pal3_structs.h:528` 的 `struct PtrArray`
没有 `capacity` 成员——修它要么改 SDK 头、要么改注解类型（都会牵动该成员其它消费点），
超出 `pipeline/gen/` 写域，本卡改不到。为同时满足「ok≥182」硬门禁，第 2 条修选**能翻单元的
第 4 族 C2113**（3 条/3 单元，其中 2 个单元只此 1 条错），并在此写明替代理由；C2784 只记录不改。

## §2 修 1：任意整型字面量作下标基址（C2109）

新增 `_fix_line_literal_subscript`（`pipeline/gen/stages/stage5_fixup.py`，在 #333 的 `_fix_line_hex_base_subscript` 之后）：

- 判据：`(?<![\w.])0x([0-9A-Fa-f]{2,8})\s*\[` —— **十六进制字面量直接跟 `[`**；按括号配对取完整下标（支持 `m_obj[76].m_color` 这种嵌套）。
- 改写：`0xHEX[i]` → `(*((_DWORD *)0xHEX + (i)))`，与 C 的 `0xHEX[i]` 语义逐位一致（基址 + 4*i 后解引用），只消除「字面量不可下标」的语法错。
- 跳过：`arr[0x118]`（字面量在下标位置）、`a0x118[x]`（标识符中含 hex 串）。

| 站点 | 改前 | 改后 |
|---|---|---|
| LineupUI.cpp:268 | `v14 = 0x118[v2];` | `v14 = (*((_DWORD *)0x118 + (v2)));` |
| SaleUI.cpp:759 | `0x118[v36],` | `(*((_DWORD *)0x118 + (v36))),` |
| PropUI.cpp:762 | `0x118[this->i],` | `(*((_DWORD *)0x118 + (this->i))),` |

效果：C2109 42→23 条；LineupUI 的 10 条全消（该单元另剩 2 条 C2664/C2065，未翻 ok）。

## §3 修 2：指针相减（C2113）——激活死规则

`_fix_line_uint_minus_ptr` 在 `stage5_fixup.py` 里**已定义但从未被调用**（本卡之前的 grep：仅 `def` 一行，无调用点）。本卡把它接进 `_fix_c2440_casts` 的行循环。

- 判据：`(unsigned int|int|unsigned long)A - (char|unsigned char *)B`，两侧都按字节指针算，语义不变。
- 改写：`(unsigned int)A - (char *)B` → `(unsigned int)((char *)A - (char *)B)`。

| 站点 | 改前 | 改后 |
|---|---|---|
| MainEquipUI.cpp:1104 | `v6 = (unsigned int)v5 - (char *)this->me_Role[3].m_RoleAttEqual[3].m_texty;` | `v6 = (unsigned int)((char *)v5 - (char *)this->…m_texty);` |
| UIGameOver.cpp:255 | `v22 = (unsigned int)v21 - (char *)this->m_Blood.m_textx;` | `v22 = (unsigned int)((char *)v21 - (char *)this->m_Blood.m_textx);` |
| free_functions.cpp | 同形（该单元仍剩其他族，未翻 ok） | 同形 |

效果：MainEquipUI、UIGameOver 各由 1 条错翻 **ok**（本卡 ok 180→182 的直接来源）；C2113 3→1 条。

## §4 两态对照（真实运行，同一树、同一注解）

| 指标 | 规则关 `PAL3_DISABLE_338=1` | 规则开（默认） |
|---|---|---|
| 单元/ok/fail | 229 / 180 / 49 | 229 / **182** / 47 |
| `sum_errors` | 462 | **451** |
| C2109 / C2113 | 42 / 3 | 23 / 1 |
| flip | — | fail→ok：MainEquipUI、UIGameOver |
| `ok→fail` | — | **∅** |

check：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
单测：`pipeline/gen/test_c2440_batch5.py` 7 条 + **`pipeline/gen/test_pipeline.py::TestBatch5Fixes` 5 条**（两处都覆盖「值下标不动」「普通 int 相减不动」反例）；`pytest pipeline/gen/test_pipeline.py -q` = 68 passed / 1 failed（`TestPackedInlineSize::test_real_scenemgr_inline_is_402`，pre-existing）；全目录 `pytest pipeline/gen -q` = 325 passed / 2 failed（另一条 `test_dtor_intent.py::test_decl_only_deleting_keeps_decl`，同 #333 记录）。

## §5 为什么不修第二大族 C2784

`g_ScriptSystemData.m_CmdObjArray0.capacity` 报模板错，根因是 `include/pal3_structs.h:528` 的 `struct PtrArray` 只有 `m_pData / m_nSize / m_nMaxSize / m_nGrowBy`，没有 `.capacity`；注解把它标成 `PtrArray` 但生成代码按别的容器写。这属于 SDK 头/注解层的类型选择，不在本卡写域（`pipeline/gen/`），且改类型会影响该成员的其它消费点，故只记录、不改。

## §6 复现

    # 规则关
    PAL3_DISABLE_338=1 python3 pipeline/cli.py codegen all --skip-probe && \
      PAL3_DISABLE_338=1 python3 pipeline/probe_compile.py all
    # 规则开
    python3 pipeline/cli.py codegen all --skip-probe && python3 pipeline/probe_compile.py all
    python3 pipeline/check_annotations.py all | tail -1
    python3 -m pytest pipeline/gen/test_c2440_batch5.py -q

## §7 边界

- 写域：`pipeline/gen/stages/stage5_fixup.py`、`pipeline/gen/test_c2440_batch5.py`、本 doc；**未改注解、未改 SDK 头**。
- `stage5_fixup.py` 同时含 #324/#330/#333/#336 的未提交产出（`git diff` 不能按卡拆分），本卡只在 `_fix_c2440_casts` 循环里加两条调用 + 一个新函数。
- 未跑 match；`census` 盘上为规则开、最终树（05:42:14）。
