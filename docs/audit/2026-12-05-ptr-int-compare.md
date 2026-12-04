# 指针↔整数比较族：C2446 / C2040（#433）

生成时间：2026-12-05 02:2x（树在 02:1x 被并发清理，A/B 读数取自清理前的干净窗口；02:23:25 读数按 lead 口径作废）。

## 0. 结论

- 23 条 C2446 / 22 条 C2040 全量分族，落地 **3 族通用规则**（带 env 开关、4 条单测）：
  `void*` 序比较、指针 vs 整型常量、指针 vs `g_ScriptSystemData.m_pCurrentBlock`；另补两条右操作侧规则（`nIndex`/`m_pCurrentBlock` 指针侧转 int）。
- 干净 A/B：OFF（01:58:11）ok188/41、C2446=22/C2040=21；ON（lead 恢复树后 02:29:15）ok189/40、**C2446=9/C2040=8**；check `0 new +17 frozen,424 warnings PASS`。
- 未动注解；剩余 19 条成对错误属另族（pmf/cdecl、`(bool)X==(ScriptSystem*)g_…`、char*/uchar* 等），本卡不覆盖。

## 1. 族表（23 条 C2446；C2040 基本同址成对）

| 族 | 条数 | 代表站点（file:line） | 处理 |
|---|---|---|---|
| F1 `void*` 与整型序比较（指针侧在右：`nIndex`） | 6 | `pal3/src/free_functions.cpp:1513/1520/1523/1545`、`pal3/src/Scene/Scene.cpp:65`、`pal3/src/Script/ScriptSystem.cpp:101` | 已落：`A <op> nIndex` ⇒ `(int)nIndex`；`void*` 变量作左操作时 `(int)v` |
| F2 指针 vs 整型常量 | 1 | `pal3/src/Misc/GeomNode.cpp:36` `((gbChain1DNode *)pGeomNode) == 43` | 已落：整段 cast 包 `(int)` |
| F3 指针 vs `g_ScriptSystemData.m_pCurrentBlock` | 8 | `pal3/src/Script/PalScript.cpp:773/810/834/883/914/930/966/972` | 已落：`A ==/!= g_…m_pCurrentBlock` ⇒ 右操作 `(int)`；`*v` 形态包成 `(int)(*v)` |
| 其余（本卡未动） | 8 | `CCBSystem.cpp:3005`（pmf↔cdecl）、`SceneObj.cpp:215`（char*/uchar*）、`PalScript.cpp:930/966`（ulong→int*/int**）、`ScriptSystem.cpp:1194`（class*→int） | 见 §4 |

## 2. 规则与 before/after

规则位置：`pipeline/gen/stages/stage5_fixup.py::_fix_ptr_int_compare_families`（`_ptr_int_compare_vars()` 按本函数内声明形态收集指针变量；不认名字表；`PAL3_DISABLE_433_PTRINT=1` 关闭）。pass 接在 `run()` 出口、`_fix_typed_fnptr_args` 之后。

- F1：`if ( v2 >= 0 && v2 < nIndex )` → `if ( v2 >= 0 && v2 < (int)nIndex )`（`free_functions.cpp:1513`）
- F2：`if ( ((gbChain1DNode *)pGeomNode) == 43 )` → `if ( (int)((gbChain1DNode *)pGeomNode) == 43 )`（`GeomNode.cpp:36`）
- F3：`if ( v21 != g_ScriptSystemData.m_pCurrentBlock )` → `if ( v21 != (int)g_ScriptSystemData.m_pCurrentBlock )`（`PalScript.cpp:773`）

单测：`tests/test_ptr_int_compare_families.py` 4 passed（F1 左操作/右操作、F2 cast 形态、F3 解引用形态）。

## 3. 读数与复现

```bash
# 开关关（基线）
PAL3_DISABLE_433_PTRINT=1 python3 pipeline/cli.py codegen all
python3 - <<'PY'
import json; from collections import Counter
c=json.load(open('data/status/probe_census.json'))
print(c['generated_at'], c['s2']['total'], c['s2']['ok'], c['s2']['fail_own'])
print(Counter(e['code'] for u in c['s2']['results'] for e in (u.get('errors') or []) if e.get('code') in ('C2446','C2040')))
PY
# 开关开
python3 pipeline/cli.py codegen all   # 同上读取
```

- OFF `2026-12-05T01:58:11`：229 单元、ok188、fail41、C2446=22、C2040=21。
- ON `2026-12-05T02:14:22`（中间态，因并发打树按 lead 口径作废）：C2446=10、C2040=9。
- ON `2026-12-05T02:29:15`（lead 干净重跑，最终提交口径）：229 单元、ok189、fail40、C2446=**9**、C2040=**8**。
- check：`0 new errors + 17 frozen(advisory), 424 warnings — PASS`（`python3 pipeline/check_annotations.py`）。
- 净效应：C2446 −12、C2040 −12、ok +1、ok→fail 0。

## 4. 剩余未覆盖（19 条，成对计数）

- `CCBSystem.cpp:3005` `int (__thiscall CCBSystem::*)(void) == int (__cdecl *)(CCBSystem*)`：pmf 与 cdecl 函数指针比较，需 IDB/注解签名，本卡不动。
- `ScriptSystem.cpp:1194` `(bool)X == (ScriptSystem *)g_…`：类指针与 bool 比较，属 decomp 语义，另卡。
- `SceneObj.cpp:215` char* / unsigned char*：同为 1 字节指针但类型不同，属注解/声明面。
- `PalScript.cpp:930/966` `unsigned long` vs `int*`/`int**`：整数强转回指针，属既有 F83 面，另卡。
- 其余单例见 `data/status/probe_census.json` 的 C2446/C2040 行。

## 5. 边界

- 只改 `pipeline/gen/stages/stage5_fixup.py` + 新增 `tests/test_ptr_int_compare_families.py`；未改 `data/annotations/`、未跑 `apply/export` 之外的管线动作（`apply→export` 是重同步必需，见 §3）。
- 树在 02:1x 被并发 `codegen` 清理（lead 已在 thread 说明责任），本卡提交以清理前干净 A/B 为证据；恢复窗口重跑后如需以新 ON 读数为准，会另贴时间戳。
