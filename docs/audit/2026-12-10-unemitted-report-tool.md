# never_emitted 五桶可复跑工具（#631）

## 0. 结论

`tools/unemitted_report.py` 从四类输入复算五桶，与 #630 的定谳报告逐条对账：

```
[inputs] attribution=…/link_unresolved_attribution.json rows=48
[inputs] decomp=…/asm/pal3/decomp files=3594
[inputs] ida_structs=…/asm/pal3/ida_structs.json classes=964
[inputs] functions=…/data/annotations/functions.json entries=243
total=48 buckets={'A_relocate': 29, 'B_need_entry': 11, 'C_no_body': 6, 'D_icf': 2, 'unknown': 0}
[check] old=48 new=48 added=0 removed=0 bucket_changed=0
```

同输入两次输出字节相同：

```
e3aa29c13d064ecb8534d7cd63ca189428855eeacac9653b019d2fdaf5b5d225  /tmp/t631a.json
e3aa29c13d064ecb8534d7cd63ca189428855eeacac9653b019d2fdaf5b5d225  /tmp/t631b.json
```

## 1. 输入（运行时打印来源与条数）

| # | 输入 | 用途 |
|---|---|---|
| 1 | `data/status/link_unresolved_attribution.json` 的 `bucket=='never_emitted'` 行 | 48 条符号、`body_va`、`refs`、`insns` |
| 2 | `asm/pal3/decomp/*.json` | VA 是否有 PAL3 decomp 体（`address`/`name`/`decompiled_c`） |
| 3 | `asm/pal3/ida_structs.json` | 该 VA 是否已有 structs methods 条目 |
| 4 | `data/annotations/functions.json` | 该 VA 是否已有自由函数条目 |

## 2. 判据（与 #630 doc 同一套）

- `A_relocate`：VA 有 decomp 体（`len(decompiled_c)>20`）且该 VA 有方法/函数条目 ⇒ 可回迁。
- `B_need_entry`：有体但无条目；或无 decomp 但首指令是合法序言 ⇒ 需补条目/重导。
- `C_no_body`：无 decomp 且首字节落在指令中间（`pop ds`/`0000 add`/`and al,0x54`/`fstp` 等）⇒ VA 非函数起点。
- `D_icf`：同一 `body_va` 被 ≥2 个符号引用（重载/ICF 同址）。
- `unknown`：无 `body_va`。

## 3. 用法

```bash
# 1) 生成报告（默认 data/status/never_emitted_triage.json；本卡落到 *_tool.json 以免覆盖 #630 的证据件）
python3 tools/unemitted_report.py --out data/status/never_emitted_triage_tool.json

# 2) 与 #630 定谳逐条对账：无差异退出 0，有差异退出 2
python3 tools/unemitted_report.py --out /tmp/re.json --check data/status/never_emitted_triage.json

# 3) 只打印 JSON（供下游消费）
python3 tools/unemitted_report.py --json --out /tmp/re.json
```

`--check`（旧名 `--compare`）的差异分三类打印：`added` / `removed` / `bucket_changed`，每类最多列 20 条；退出码 0=完全一致，2=有差异。

## 4. 单测

`tests/test_unemitted_report.py` **8 passed**：A/B/C/D 判据各一、unknown、`diff_reports` 三类差异、幂等（两次输出字节相同）、`--check` 退出 0/2。

```bash
python3 -m pytest -q tests/test_unemitted_report.py
```

## 5. 边界

- 只读：不跑 `codegen/probe/apply/export`，不改 `asm/**` 与 `data/annotations/**`。
- 本卡只新增 `tools/unemitted_report.py`、`tests/test_unemitted_report.py`、`data/status/never_emitted_triage_tool.json` 与本 doc；#630 的 `never_emitted_triage.json` 原样保留（对账基线）。
- `A` 的「可回迁」只判「体在、条目在」，签名与 this 调整仍需按 vtable 槽复核（同 #630 doc §6）。
