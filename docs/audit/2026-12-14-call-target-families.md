# #766 partial「call/jmp 目标不同」族普查：不可复算结论

> 任务：partial 里 call/jmp 目标不同的族普查。本文不是族清单，而是**度量可靠性结论**。
> 人口：`data/status/s4_diff_detail.json` partial **2704** / detail **2697**（7 条缺 detail），s4 `generated_at=2026-12-14T23:33:18+08:00`。
> 只读：仅本 doc 和 `data/status/call_target_families.json`。

## 0 前置事实：comp 侧当前不可复算

| 对象来源 | 与 `s4_diff_detail.comp_hex` 对齐 |
|---|---:|
| 旧 `/tmp/asm613`（任务开始用的 obj） | **2075 / 2697** |
| 当前 `build/`（148 个 obj） | **0 / 2697** |
| 当前 `/tmp/pal3_probe/link`（重编/链接后） | **0 / 2697** |

执行记录（2026-12-15T00:38–00:44）：

- `python3 pipeline/cli.py probe s2`：**RC=1**；
- `python3 pipeline/link_probe.py --check --keep-objs`：**23 / 231 单元可链**，unresolved `292 → 679`；只落 **23 个 obj**，覆盖不了 2697 条 partial；
- 旧 obj `/tmp/asm613` 虽匹配 2075/2697，但其符号表与当前 `pal3/src` 不同版：源码 `SetAtGrow(` **3 处**、`GetString(` **244 处**，旧 reloc 却给 65 个函数发 `?SetAtGrow@PtrArray`。

⇒ 当前树**无法产出与 `comp_hex` 同批的完整 obj**，任何 comp 侧「目标不同」族数都不可复算。

## 1 Top1 撤回：`SetAtGrow` 族是假阳性

原 rev8 的 Top1：

- 原目标：`PalScript::GetString` @ `0x00434c00`；
- 编译 reloc 符号：`?SetAtGrow@PtrArray@@SAPADGPAH@Z`；
- 旧统计：65 函数 / 76 对。

撤回依据：

- 当前源码 `pal3/src` 中 `SetAtGrow(` **3 处**、`PalScript::GetString(` **244 处**；
- `asm/pal3/decomp` 中 `PalScript::GetString(` **245 处**；
- 旧 obj 的 65 个 reloc 与当前源码调用点数不一致，且当前 build 对 `comp_hex` 命中 0/2697。

⇒ 该族是**旧 obj + 按位置配对的系统性假阳性**，不是「65 个函数把 `GetString` 写成 `SetAtGrow`」。从 `wrong_symbol` 中移除，不再计入可修族。

## 2 旧 obj 上的观测值：仅存档，不具证据资格

下表的全部数字来自 `/tmp/asm613` 旧 obj，**不得进入下一批工单**：

| 指标 | 旧 obj 观测值 | 证据资格 |
|---|---:|---|
| same_target（指令对） | 1703 | `stale_obj: true`, `admissible: false` |
| unresolved_symbol（指令对） | 650 | `stale_obj: true`, `admissible: false` |
| unparsed（指令对） | 1072 | `stale_obj: true`, `admissible: false` |
| wrong_symbol（指令对） | 997 | `stale_obj: true`, `admissible: false` |
| wrong_symbol（函数/族） | 441 函数 / 578 族 | `stale_obj: true`, `admissible: false` |
| top20 覆盖 | 145 函数 / 220 对 | `stale_obj: true`, `admissible: false` |

## 3 结论（一句话）

**partial 的 call 目标差异目前没有可复算的度量。** 要得到真值，必须先让全树重新可编可链（231/231、unresolved 回到 292），并让 `match`/`probe` 留下与 `comp_hex` 同批的 obj 或 reloc 表；在此之前，本卡不交任何「选错符号」族数。

## 4 后续

1. 修当前树链接回归后，另开「obj 留存 + call 目标四桶重算」卡；
2. `pipeline/cli.py match` / `probe` 产物应保留 obj 或 `(comp_hex, reloc 表)`，否则下次仍不可复算；
3. 复算时先做 **函数级多重集**（`same_multiset` / `missing_target` / `extra_target`），只在 missing/extra 内配对，禁止按第 N 条指令位置直接配；
4. 脚本 `/tmp/reloc766f.py`、`/tmp/coff_relocs.py` 未入 `tools/`（本卡写域只有 doc/JSON），随复算卡迁移。

## 5 复现命令

```bash
python3 pipeline/cli.py probe s2
python3 pipeline/link_probe.py --check --keep-objs
python3 - <<'PY'
import glob, json
objs = glob.glob('build/pal3/**/*.obj', recursive=True)
print('current objs:', len(objs))
PY
grep -R "SetAtGrow(" -n pal3/src | wc -l
grep -R "PalScript::GetString(" -n pal3/src | wc -l
grep -R "PalScript::GetString(" -n asm/pal3/decomp | wc -l
```
