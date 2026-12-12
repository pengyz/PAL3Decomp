# 伪名第二批：`byte_` 293 元数据 + `dword_`/`off_` 40 条 const 化（#707）

- 执行：2026-12-13 06:2x–07:4x；写域：`data/annotations/globals.json`、本 doc
- 干净树：`find pal3/src -name '*.cpp' | wc -l` = **231**；census `generated_at` 见 §4；`check` 尾行见 §4

## 1. 口径与输入

- `byte_` 293：`data/status/byte_writer_evidence.json`（#702/#703）的「有直接写者、无取址」行；写者=绝对直址 `ds:0xVA`/`[0xVA]`。
- `dword_`/`off_` 40：25 条来自 `_disasm_cache`「直接内存读≥1、写=0」；15 条来自「仅取址引用、无直接内存读/写」。
- 正名未做：这些名字无可证语义来源，按卡面允许的 const 档交。

## 2. 两批改动

| 批次 | 条数 | 改动 |
|---|---|---|
| `byte_` 元数据 | **293** | 194 条改 `unsigned char`（char 168 / BYTE 21 / int 5），99 条已是 `unsigned char` 只补写者 source；每条 source 记 `[#707] <写指令> @<地址> (<函数>)` |
| `dword_`/`off_` const | **40** | 39 条生效：`const int` 9 / `const unsigned int` 5 / `const DWORD` 4 / `const UINT` 1 / `const LPCSTR` 4 / `void * const` 1 / 其它 15（仅取址组）；1 条回退（见 §3） |

## 3. 回退记录（1 条）

| 条目 | 回退原因 | 证据 |
|---|---|---|
| `dword_189555C` | §2 的 15 条「仅取址」中有 1 条实际被直接赋值；`_disasm_cache` 在本轮 apply 后已陈旧，未含该写指令 | `pal3/src/Effect/CEffectSystem.cpp:184 dword_189555C = (int)v7;` → 首轮 `C2166 l-value specifies const object`（`S2 230/231`），回退后 `S2 231/231` |

## 4. 门禁（第二轮，回退后）

- `codegen all`：`/tmp/cg707b.log:334` = `S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`；`probe_census.generated_at` = `2026-12-13T07:32:22`。
- `check --no-write`：`/tmp/check707b.log:92` = `0 new errors, 8 warnings — PASS`。
- `match`：`/tmp/match707b.log:268-271` = `L1 536→536`、`semantic 47→47`、`population 3485/3877` 不变、`carrier.paired 172` 不变。
- 首轮曾抓 `CEffectSystem::GetEffectIndex` L1 丢失（因该单元 1 条 C2166 编译失败），回退该条后恢复。

## 5. 复现

```bash
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py check --no-write
python3 pipeline/cli.py match
```

## 6. 边界

- 未动 structs、未动 `asc_/stru_`、未改名；回退点 = `/tmp` 与 git（globals.json 一文件）。
- 扫描口径盲区：间接写（`mov [reg],`）不计；本次由编译门禁兜底抓到 1 条。
