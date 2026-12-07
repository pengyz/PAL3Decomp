# CCBSystem.cpp 39 条错误：逐行归因 + 8→39 引入定位 + 安全族修复（#528）

日期：2026-12-07　卡：tsk_01M97EEGQ6PG73ZQ0W4X4X
数据源：单单元真实编译 `probe_unit('pal3/src/Combat/CCBSystem.cpp')`（真 `cl.exe`），
census `data/status/probe_census.json`（2026-12-07T11:14:51）。

## 0. 结论

39 条 = **A 族 32 条（生成端安全修复，1 条通用规则，落到 7 条）**
+ **B 族 1 条（注解签名错，写域外，交接）**
+ **C 族 6 条（PMF 比较/赋值，decomp 形与注解 sig_model 不一致，另卡）**。
修复后单编 **39→7**，剩余 B1 + C6；全量 `ok→fail=0`。

## 1. 39 条逐行归因（族/行）

| 族 | 行（修前） | 错误 | 根因 |
|---|---|---|---|
| A | 723/740/784/797/840/852/890/1414 附近共 32 条 | C2440/C2109/C2111 等 | `CheckBattleEnd` 的合成局部 `nVal3` 在 decomp `local_vars` **无声明**，体 8 处引用 → C++ 解析到 `pal3/src/globals.h:192 extern void * nVal3; // 0x005dc3dc` |
| B | 1662 | C2664 | `EditorUpdate(v3)` 实参 `CCBStage*`，`CCBStage.json` 注解首参 `float` |
| C | 2985/3009/3023 | C2563/C2568/C2446/C2116/C2276/C2440 | `CheckBattleEnd` 注解 `int(void)`，decomp 形 `int(CCBSystem::*)(CCBSystem*)` |

A 族错误形（抽样）：

```
C2440 '=': cannot convert from 'int' to 'void *'
C2440 '=': cannot convert from 'unsigned long' to 'void *'
C2109: subscript requires array or pointer type
C2111: '=' : pointer addition requires integral operand
```

## 2. 8→39 引入定位

- 8 错状态：`docs/audit/2026-12-04-3unit-attribution.md:33` 记 CCBSystem 8 错（当时 `nVal3` 仍被当 `void*` 赋值/比较，但未出现数组下标形）。
- 39 错状态：对应 `asm/pal3/decomp/CCBSystem_CheckBattleEndvoid_00513840.json`（mtime 2026-12-06 15:49）——`local_vars` 里没有 `nVal3`，而 `decompiled_c` 有 8 处 `nVal3` 引用（行 72/81/90/135/140/142/153+）。
- 同批 `apply→export` 的最后注解提交是 `492cf1f1e`（2026-12-06 10:55）；`asm/pal3/decomp/` 不入 git，故无法用 diff 直接钉到“哪次导出丢了声明”，只能钉“导出批次 + 结果文件”。
- 机制：Hex-Rays 在局部无法复原时会把合成变量从 `local_vars` 里漏掉（IDA decomp 已知缺陷，同 P-A4 的 `Buffer`），生成端又未做未声明标识符兜底 ⇒ 落到同址的全局 `nVal3`。

## 3. 安全族修复（A 族，写入 `pipeline/gen/stages/stage5_fixup.py`）

新增 `_declare_leaked_nval_locals(code)`（P-A5）：

- 触发：函数体内引用 `nValN`，且本函数**没有任何** `T nValN;` / `T nValN[` / `T nValN =` 声明；
- 排除：`->nValN` / `.nValN` 成员访问、函数头形参名（否则 C2082）、任何已声明（含 `void *`）；
- 动作：在函数体首插入 `int nValN; /* P-A5 ... */`；
- 开关：`hardcode_policies.json` → `text_passes.leaked_nval_local`（默认 enabled），env `PAL3_DISABLE_528_NVAL_LOCAL=1` 关闭。

单测：`tests/test_leaked_nval_local.py` 5 passed（泄漏/形参/已声明 void*/成员访问/env 关闭）。

## 4. 两态读数（同一棵树，单编 + 全量）

| 态 | CCBSystem | A 族 | 备注 |
|---|---|---|---|
| OFF（`PAL3_DISABLE_528_NVAL_LOCAL=1`） | 39 | 32 | 修复前基线 |
| ON（默认） | **7** | **0** | 剩 B1 + C6 |

全量 `probe_census`：见 §5（ON 树）；`ok→fail=0`（逐单元对比，见 §5）。

## 5. 全量读数与门禁（ON 树，2026-12-07T13:41:03）

| 指标 | 值 |
|---|---|
| census `s2.total` | 229 |
| `s2.ok` | **197**（与本卡开工同值） |
| `s2.fail_own` | 32 |
| `s2.imported_only` | 0 |
| 总错误 | **118** |
| `CCBSystem.cpp` | fail, **7 条** |
| `check` 尾行 | `0 new errors + 17 frozen(advisory), 45 warnings — PASS` |
| ok→fail | **0**（逐单元对比 ok 集合） |

`probe all` 的 rc=1 来自 `regression_detector` 对旧 baseline 的既有漂移（`_ns_udts`/UIScene 等），与 §1 三族无关；`check` rc=0。

## 6. 复现

```
python3 -c "import sys;sys.path.insert(0,'pipeline');import probe_compile as pc;r=pc.probe_unit('pal3/src/Combat/CCBSystem.cpp',None,'x');print(r['status'],len(r['errors']))"
PAL3_DISABLE_528_NVAL_LOCAL=1 python3 pipeline/cli.py codegen all --skip-probe   # OFF 树
python3 pipeline/cli.py codegen all --skip-probe                                # ON 树
python3 -m pytest tests/test_leaked_nval_local.py -q
```

## 7. 边界

- 只修 A 族（生成端兜底），不改 decomp、不改 `CCBStage.json`、不改 `CheckBattleEnd` 的 `sig_model`；B/C 交接见 §1。
- 规则只对 `nValN` 合成名；若未来 Hex-Rays 泄漏其它合成名，需各自登记证据，不泛化。
