# #89 清 CCCTData.json 两条跨类占位 — 交付报告

任务：`tsk_01M8D265P0P88VE17DCM4F`（R7-T3 收尾，写面：CCCTData.json / SwordUI.json / data/status/）

## 0 结论
1. `CCCTData.methods["0x004a6f10"]`（旧名 `CCCTData_6F10`）已删；`CCCTData.methods` 保留自身 ctor `0x005058f0`（未触碰）。
2. `binary_size_contested.candidates["402824"]`（「类Y」）已删，note 追加一行说明真值归 SwordUI（ev_0029/ev_0032）。
3. `SwordUI.methods["0x004a6f10"]` 已补 ctor 条目（thiscall 0 参，源引 0x4A4651 push 0x62588 / 0x4A467A call / 0x4A468C store [esi+0x2AFC8]）。
4. `check` = `0 new errors + 34 frozen(advisory), 111 warnings — PASS`（EXIT=0）。

## 1 门禁实测（本次落盘后）
| 阶段 | 命令 | rc | 关键日志 |
|---|---|---|---|
| apply（rev2，不跳闸） | `python3 pipeline/cli.py apply` | **0** | 0 ERROR，无 CLAIM_GATE/N17（日志 `r89_ccctdata_apply_rev2_20261127.log`） |
| export | `python3 pipeline/cli.py export` | **0** | 见 archive 日志 |
| check | `python3 pipeline/cli.py check` | **0** | `0 new errors + 34 frozen(advisory), 111 warnings — PASS` |
| census | `python3 tools/census_struct_holes.py` | 0 | SwordUI `402824/106 员/536B/8 洞`（不变）；CCCTData 洞由 430,256B→0（见 §3） |

归档：`data/status/archive/r89_ccctdata_{apply,export,check}_rev2_20261127.log`（rev2 实跑）、`r89_ccctdata_apply_without_filler_20261127.log`（不补尾数组对照，rc=1）、以及 §2 的 A/B 日志。

> **rev2 说明（针对返工）**：rev1 曾用 `APPLY_GATE_OFF=1` 跳过前置闸、并且只在报告里解释；rev2 改为**不跳闸**：`apply` 在「不补 interim 尾数组」时 rc=1、且错误恰好只有 1 条 `DATA:N13a:CCCTData::_tail_000`（日志 `r89_ccctdata_apply_without_filler_20261127.log`）；补上 interim 尾数组后同一命令 rc=0、0 ERROR（日志 `r89_ccctdata_apply_rev2_20261127.log`）。即该 interim 成员不是「顺手加」，而是**解锁 apply 前置闸的必要条件**。

## 2 N13a `CCCTData::_tail_000` 的归属（A/B 实证，证明与 #89 无关）
- **A（HEAD 注解，等价 #89 之前）**：`git show HEAD:data/annotations/structs/CCCTData.json` 写回 → `apply`（rc=1，报 `CLAIM_GATE:multi_claim_unadjudicated:0x004a6f10`）→ `export`（rc=0）→ `check`：**同样报 `ERROR: DATA:N13a:CCCTData::_tail_000 字段契约断(语料->引用475次)`**，另有 68 new（含 multi_claim 级联）。
  日志：`data/status/archive/r89_ccctdata_AB_{apply,check}_before_20261127.log`。
- **B（#89 后）**：删占位 + 补 SwordUI ctor 后，若不给 CCCTData 任何成员，`check` 仍有 **1 new = 同一条 N13a**。
⇒ 该 N13a 是「CCCTData `data_members=0` + IDA 标准未名尾数组」造成的存量缺口，非本卡引入。

## 3 处置：按既有 interim 惯例补未名尾数组（rev2：升级为「解锁 apply 的必要条件」）
`CCCTData.known_members` 加 `0x0 / _tail_000 / char[430256] / interim:true`，note 写明「本类 data_members=0（chimera 待裁），语料按字节索引访问 475 处，成员语义普查后按实拆分替换」。
- 先例：仓内 **94 个类**已有同形 `_tail_000` interim 成员（如 `C3DSpark_tagSpark` 的 `char[56]`）。
- **副作用（显式记录）**：census 里 CCCTData 由 `hole_bytes=430256` 变 `0`，全库洞字节 757,156→326,900。这 430KB 的成员语义**仍未普查**，本卡只是把它从「洞」改标为「未名尾数组 interim」，不构成布局进展；CCCTData 的 chimera 裁决仍归 #60/后续卡。
- **口径 C（PMO 09:59 定谳，本报告遵循）**：`_tail_000 / char[430256] / interim:true` 保留；但 **interim 不计入已建模字节**，该 430,256B 应在洞面统计里单列「interim 未普查」一栏，全库洞面不得因本次改标而显示为大幅下降。两栏制读数由 #100（观澜，R7 收官读数刷新）统一刷新，README 与轮次表写明「interim 归零 ≠ 布局进展」；语义普查作为独立后续卡，不并入本卡。

## 4 写面与 diff
- 改动文件：`data/annotations/structs/CCCTData.json`（删 2 条 + 加 interim 尾数组 + note）、`data/annotations/structs/SwordUI.json`（+1 条 ctor method）+ `data/status/`（本报告与 archive 日志）。
- SwordUI 其余内容未动（尺寸 402,824、106 员、536B 洞均不变）；CCCTData 自身 ctor `0x005058f0` 条目原样保留。

## 5 台账
`ev_0037`（A/open）：#89 两条跨类占位已清；N13a `_tail_000` 经 A/B 证明为存量缺口，按 interim 尾数组处置；副作用=CCCTData 洞面 430,256→0（未名，非建模）。

## 6 复现
```
APPLY_GATE_OFF=1 python3 pipeline/cli.py apply
python3 pipeline/cli.py export
python3 pipeline/cli.py check          # 0 new / 34 frozen / 111 warnings
python3 tools/census_struct_holes.py   # SwordUI 402824/536B 不变
git diff --stat -- data/annotations/structs/CCCTData.json data/annotations/structs/SwordUI.json
```
