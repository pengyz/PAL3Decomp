# V5 汇编差分：真值第二批（5 个 ok 单元 + 覆盖统计）

- 任务：#400；只读原二进制，不改注解、不跑 codegen。
- 输入：`original/PAL3.exe`（sha256 `1f4612d0905a034a28d6728f5f1b81c62e0ff297ceb2fc633164417a63747f13`）、`data/status/_disasm_cache.txt` 同源反汇编（本次用 `objdump -d -M intel original/PAL3.exe` 完整落盘到 `/tmp/pal3_truth_disasm.txt`，与缓存同源）。
- 契约与归一化：完全沿用 #399 的 `docs/audit/2026-12-04-asm-truth-extraction.md`（`schema_version=1`；地址 `0x%08X`；长指令续行并回上一条；绝对目标 `ADDR_<VA>`；`retn→ret`；切片 `[VA,VA+size)`；尾调用不入 `functions`，单列 `excluded_functions`）。
- 产物目录：`data/status/asm_truth/`。

## 1. 五个单元与覆盖统计

| 单元 | 编译状态 | 函数数 | 指令数 | L1 函数数 | excluded |
|---|---|---:|---:|---:|---:|
| `pal3/src/Misc/CEffObj.cpp` | ok | 6 | 31 | 5 | 0 |
| `pal3/src/Effect/CEffgbParticle.cpp` | ok | 14 | 813 | 3 | 1 |
| `pal3/src/Misc/UISceneMap.cpp` | ok | 16 | 448 | 5 | 0 |
| `pal3/src/Misc/UIFrameWnd.cpp` | ok | 16 | 1,114 | 6 | 2 |
| `pal3/src/Combat/CCBLineupWindow.cpp` | ok | 16 | 544 | 7 | 3 |
| **合计** | — | **68** | **2,950** | **26** | **6** |

- 函数数=入 `functions[]` 的函数（末指令 `ret/ret N`）；excluded=尾调用 `jmp` 等特殊结尾，单列并给原因。
- L1 函数数=`s4_baseline.json` 中该单元 `match_pct==100.0` 的符号行数（同一地址的 complete/d eleting 两符号按行计）。
- 编译状态来自 `data/status/probe_census.json`（2026-12-04T07:49:08，total 229 / ok 182）；本批 5 个单元均在 ok 列表。

## 2. CEffObj 两条必含指令（原文）

```
0x004C0500  ?OnTest@CEffObj@@UAEDXZ
  0x004C0500  32C0  xor al,al
  0x004C0502  C3    ret

0x004C0510  ?GetEditorObjDescription@CEffObj@@UAEPBDH@Z
  0x004C0510  B83C4D5D00  mov eax,ADDR_005D4D3C
  0x004C0515  C20400      ret 0x4
```

`ADDR_005D4D3C` 是映像内绝对目标（原 `0x5D4D3C`），按契约归一化；原始 objdump 行为 `mov eax,0x5d4d3c`。

## 3. 被换掉的单元与原因

本批没有“5 个中的替换”：按 `probe_census` 的 ok 列表直接选 `CEffObj` + 4 个 ok 多函数单元。

需要说明的历史替换：上一批（#399）原计划的 `Misc/PtrArray.cpp` 当前编译失败（`PtrArray.cpp:527/533 C2440 '='：cannot convert from 'unsigned long [5]' to 'int *'`），CL 不产清单，V5 拿不到生成侧；lead 在 #399 thread seq4 要求换试点。`PtrArray.json`/`UIListBox.json` 仍保留在 `data/status/asm_truth/` 作为原二进制真值参考，但 #398 比对时不要选 `PtrArray.cpp`。

本批 5 个单元均避开该问题。

## 4. 校验输出

```
$ python3 tools/verify_asm_truth.py
data/status/asm_truth/CEffObj.json: functions=6 excluded=0 instructions=31
data/status/asm_truth/CEffgbParticle.json: functions=14 excluded=1 instructions=813
data/status/asm_truth/UISceneMap.json: functions=16 excluded=0 instructions=448
data/status/asm_truth/UIFrameWnd.json: functions=16 excluded=2 instructions=1114
data/status/asm_truth/CCBLineupWindow.json: functions=16 excluded=3 instructions=544
data/status/asm_truth/PtrArray.json: functions=27 excluded=1 instructions=2003
data/status/asm_truth/UIListBox.json: functions=61 excluded=4 instructions=3377
---
TOTAL functions=156 instructions=8330 errors=0
RESULT: PASS
```

（TOTAL 含 #399 的 PtrArray/UIListBox；本批新增 68 函数/2,950 指令/6 尾调用例外。）

## 5. 范围确认

```
$ git status --porcelain data/annotations
（空）
```

- 未改 `data/annotations/`、未跑 `codegen`/`probe`/`match`。
- 新增仅 `data/status/asm_truth/*.json` 与本 doc；`tools/verify_asm_truth.py` 是 #399 已交付的校验器，本批未改。
- `pipeline/gen/stages/stage5_fixup.py` 的 M 状态是他人并发改动，不是本卡产物。

## 6. 复跑命令

```bash
objdump -d -M intel original/PAL3.exe > /tmp/pal3_truth_disasm.txt
python3 /tmp/build_asm_truth_400.py
python3 tools/verify_asm_truth.py
```
