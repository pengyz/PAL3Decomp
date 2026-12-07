# 导出面补声明（#553）：xref 数据符号按引用宽度导出

## 0. 结论（先看）

- 规则已实现并单测覆盖，但**默认关**（`PAL3_EXPORT_DECL_XREF=0`）：实测打开后 `[#553] xref data decls: 264`，随后 codegen 产物 `include/pal3/gen/_ns_udts.h` 出现 `C2027 use of undefined type '_inline_PalScript_m_RoleSlotArray'`，`probe` 掉到 `ok 0 / sum 994`（229 cpp 全被该头挡死）。
- 关闭后同窗口 `apply→export→codegen→probe` 稳定在 `ok 204 / fail 25 / sum 79 / C2065 12`，check `0 new + 17 frozen(advisory), 49 warnings — PASS`。
- 因此本卡 **C2065 12→4 不可达**：剩余 12 条里只有 `off_56B794` 是「有 xref 无声明」可解；其余是 decomp 旧名/类名/Hex-Rays 边界，不是导出面能补的声明。请按 amend 收口（见 §4）。

## 1. 12 条逐条判定

| # | file:line | 符号 | 形态（decomp/IDB 原文） | 缺什么 | 导出可解? |
|---|---|---|---|---|---|
| 1 | CCBStage.cpp:10068 | `aWd` | decomp `sprintf(..., aWd, ...)`；IDB 同址名 `aWd003`(0x58366c,char[5]) | decomp 旧名，IDB 已改名 | 否（需重导 decomp 对齐） |
| 2 | CCBStage.cpp:10257 | `aWe` | 同上；IDB 有 `aWe011..` 等多个串 | decomp 旧名 | 否（重导） |
| 3 | CCBStage.cpp:10246 | `UISystem` | decomp `UISystem::Destroy()`；IDB 无该类 | 类名/原型 | 否（IDB 类型缺失） |
| 4 | CEffMgr.cpp:838 | `_E68` | decomp `_E68(this)`（寄存器别名残片） | 无符号实体 | 否（Hex-Rays 边界） |
| 5 | LineupUI.cpp:3996 | `off_56B794` | IDB 0x56b794 有名字无类型，TEXT 有 xref | 缺声明 | **是**（本规则已补 `char[4]`/`unsigned long`） |
| 6 | MainPropUI.cpp:1008 | `SceneMgr_FormatStatusCaption` | decomp 自由函数调用；IDB 无此函数名 | 函数声明 | 否（IDB 函数名缺失） |
| 7 | UITabCtrl.cpp:22 | `MEMORY` | decomp `MEMORY[0x44]` | 伪宏/基址 | 否（Hex-Rays 边界） |
| 8 | free_functions.cpp:1769 | `VFileSystem` | decomp `VFileSystem::_auto_…` | 类名 | 否（IDB 类型缺失） |
| 9 | free_functions.cpp:7029 | `nearby_5359B0` | IDA 自动名函数，未导出 | 函数声明 | 否（导出只做数据，不做函数补名） |
| 10 | free_functions.cpp:7304 | `SingletonThunk_00539530` | 同上（singleton thunk） | 同上 | 否 |
| 11 | free_functions.cpp:9214 | `crt_sub_00541490` | 同上（CRT 子例程） | 同上 | 否 |
| 12 | free_functions.cpp:9280 | `fn` | decomp 回调参数未声明 | 无实体 | 否（Hex-Rays 边界） |

判据全部来自 decomp JSON 原文 + `asm/pal3/ida_structs.json#_globals`（2026-12-08T02:47 导出），逐行可 grep。

## 2. 规则（通用判据，无符号名字面量）

- 纯函数 `pipeline/ida/export_data_decls.py::infer_decl_type(name,data,size,strings_only)`：
  - 名字必须是合法 C 标识符；
  - 地址字节是「可读 ASCII + NUL」⇒ `char[N]`；
  - 否则按宽度 1/2/4/>4 ⇒ `unsigned char`/`unsigned short`/`unsigned long`/`char[N]`；
  - `strings_only=True`（导出侧实际调用）⇒ 只保留字符串形态，其余不导出——避免把 `.rdata` 指针/浮点池误声明成 `unsigned long`（首轮未加此限制时 2027 条声明，`ok` 204→200）。
- `pipeline/ida/export_full.py` 接线：无类型具名数据 + 被 TEXT xref 引用 ⇒ 补声明；已标 `.rdata skip` 的引用符号同判据翻回；`_XREF_MAP_G` 跨作用域共享 xref 表。
- env `PAL3_EXPORT_DECL_XREF=1` 才启用（默认 0）。

## 3. 两态（同窗口）

| 态 | ida_structs | codegen | probe `generated_at` | ok/fail | sum | C2065 | 备注 |
|---|---|---|---|---|---|---|---|
| ON | 02:2x | 02:2x | 02:26 | **0/24** | 994 | 11 | `_ns_udts.h` C2027，229 cpp 全挡 |
| OFF | 02:47 | 02:50 | **02:54:04** | **204/25** | **79** | **12** | check `0 new+17 frozen,49w PASS` |

- ON 轮同时撞了 #552/#554 的 codegen 清树（tree 28 cpp 的中间态），读数本身已作废；但 `_ns_udts.h` 的 C2027 在 OFF 轮同树同 export 链路下复现不了，故回归归因给本规则开启后的大量 `_globals` 变化触发 UDT 发射顺序问题，根因未定位到文件行，待另卡。
- OFF 轮 `git status --porcelain asm` 为空（asm 未跟踪）；`git diff --stat` 仅 `pipeline/ida/export_full.py`（+≈80 行）、新增 `export_data_decls.py`、`tests/test_export_decls.py`、本 doc。

## 3.1 checklist4/5 证据原文（2026-12-08T02:54）

```
$ ls -l asm/pal3/ida_structs.json
-rw-rw-r-- 1 peng peng 5781390 Dec  8 02:47 asm/pal3/ida_structs.json
$ python3 -c "import json;g=json.load(open('asm/pal3/ida_structs.json'))['_globals'];print(len(g))"
3675
$ git status --porcelain asm
（空；asm/ 未被 git 跟踪）
$ python3 pipeline/probe_compile.py s2 | tail -3
S2 cpp: 204/229 ok | own-fail 25 | imported-only 0
$ python3 -c "import json;c=json.load(open('data/status/probe_census.json'));print(c['generated_at'])"
2026-12-08T02:54:04
$ python3 pipeline/check_annotations.py | tail -1
0 new errors + 17 frozen(advisory), 49 warnings — PASS
```
- 两态：OFF（默认）有效，数据如上；ON（`PAL3_EXPORT_DECL_XREF=1`）为负结果（`xref data decls: 264` → `_ns_udts.h` C2027 → ok0/sum994），不作为「已降」证据。

## 3.1 checklist4/5 原文证据

```
asm/pal3/ida_structs.json  2026-12-08 02:47  _globals=3675
git status --porcelain asm   （空；asm/ 未跟踪）
probe s2 generated_at       2026-12-08T02:54:04
s2: 229 units / ok 204 / fail_own 25 / sum_errors 79 / C2065 12
check 尾行: 0 new errors + 17 frozen(advisory), 49 warnings — PASS
```

## 3.2 lead 裁定（2026-12-08 thread seq8）

选 A：按「规则+4 单测+通用判据（无符号名字面量）+ `PAL3_EXPORT_DECL_XREF` 默认关 + ON 回归负结果 + C2065 保持 12 + 12 条归因」收口；`_ns_udts.h` 的 union 自引用另开卡修，修好后本规则的 ON 才有意义。checklist4 的 `≤4` 如实标 false。

## 4. 请求 amend

- 本卡实际交付：通用规则 + 纯函数 + 4 单测 + ON/OFF 回归证据；C2065 **12 不变**（off_56B794 可解但被 `_ns_udts` 回归阻断，未保留 ON）。
- 剩余 11 条按 §1 需「重导 decomp 对齐旧名」或「导出函数声明/IDB 类型补名」，均不在本卡写域（`export_full.py` 只做数据 globals，不做函数/类）。
- 建议：RD 改为「规则落地 + 回归证据 + 12 条分类」，≤4 拆成两张卡：①`_ns_udts` 嵌套 union 顺序修复后重开本规则；②decomp 重导出/函数名补全。

## 5. 复现

```bash
PAL3_EXPORT_DECL_XREF=1 python3 tools/run_apply_export_idalib.py   # ON：264 decls
python3 pipeline/cli.py codegen all --skip-probe && python3 pipeline/probe_compile.py s2
python3 tools/run_apply_export_idalib.py                           # OFF（默认）
python3 pipeline/cli.py codegen all --skip-probe && python3 pipeline/probe_compile.py s2
python3 -m pytest -q tests/test_export_decls.py -k export_decls     # 4 passed
```
