# V5 汇编差分（二）：原二进制侧指令真值提取（PtrArray + UIListBox）

- 任务：#399；只读原二进制，不改注解、不跑 codegen。
- 输入：`original/PAL3.exe`（sha256 `1f4612d0905a034a28d6728f5f1b81c62e0ff297ceb2fc633164417a63747f13`）。
- 产物：
  - `data/status/asm_truth/PtrArray.json`（27 函数 / 2,003 条指令 / 1 个尾调用例外）
  - `data/status/asm_truth/UIListBox.json`（61 函数 / 3,377 条指令 / 4 个尾调用例外）
  - `tools/verify_asm_truth.py`（区间/连续性/末指令/来源校验）

## 0. JSON 契约（schema_version=1）

```json
{
  "schema_version": 1,
  "unit": "pal3/src/Misc/PtrArray.cpp",
  "source": "original/PAL3.exe",
  "source_sha256": "1f4612d0…",
  "extracted_at": "2026-12-04T…",
  "normalization": "见 §3",
  "functions": [
    {
      "symbol": null,
      "demangled": "PtrArray::ClearBoth(void)",
      "address": "0x0053D0B0",
      "size": 68,
      "instructions": [
        {"address": "0x0053D0B0", "bytes": "6AFF", "mnemonic": "push", "operands": "0xffffffff"},
        {"address": "0x0053D0B2", "bytes": "68688D5600", "mnemonic": "push", "operands": "ADDR_00568D68"}
      ]
    }
  ],
  "excluded_functions": [
    {"symbol": null, "demangled": "PtrArray::ResizeOpcodeParams(void)", "address": "0x00432980", "size": 11, "reason": "tail_call_jmp"}
  ]
}
```

- `symbol`：修饰名。UIListBox 全部来自 `data/status/s4_baseline.json`（`?…@@…` 形式）；PtrArray 单元不在该基线（0 行），且仓库无该单元修饰名清单，故写 `null`，`demangled` 用于比对器匹配。
- `demangled`：反解名（decomp 的 `name` 字段或 baseline 的 `name`）。
- `size`：原函数长度（decomp 的 `size_bytes` 或 baseline 的 `size`）。
- `instructions[]`：见 §3 归一化后的逐条指令。

## 1. 两单元落盘与函数数

| 单元 | JSON | 函数数 | 指令数 | 排除 |
|---|---|---:|---:|---:|
| `pal3/src/Misc/PtrArray.cpp` | `data/status/asm_truth/PtrArray.json` | 27 | 2,003 | 1 |
| `pal3/src/UI/UIListBox.cpp` | `data/status/asm_truth/UIListBox.json` | 61 | 3,377 | 4 |

头部片段（PtrArray）：

```json
{"symbol": null, "demangled": "PtrArray::ClearBoth(void)", "address": "0x0053D0B0", "size": 68, "instructions": [
 {"address": "0x0053D0B0", "bytes": "6AFF", "mnemonic": "push", "operands": "0xffffffff"},
 {"address": "0x0053D0B2", "bytes": "68688D5600", "mnemonic": "push", "operands": "ADDR_00568D68"},
 {"address": "0x0053D0B7", "bytes": "64A100000000", "mnemonic": "mov", "operands": "eax,0x0"}]}
```

头部片段（UIListBox）：

```json
{"symbol": "?RefreshSelection@UIListBox@@QAEXXZ", "demangled": "UIListBox::RefreshSelection(void)", "address": "0x00431CD0", "size": 74, "instructions": [
 {"address": "0x00431CD0", "bytes": "6AFF", "mnemonic": "push", "operands": "0xffffffff"},
 {"address": "0x00431CD2", "bytes": "68CBF95500", "mnemonic": "push", "operands": "ADDR_0055F9CB"}]}
```

## 2. 每函数末指令 = ret/ret N

`python3 tools/verify_asm_truth.py --verbose` 的 3 个样例（原文）：

```
PtrArray::ClearBoth(void) 0x0053D0B0+68  last=0x0053D0F3 C3 ret
PtrArray::Clear(void) 0x00432660+20  last=0x00432673 C3 ret
PtrArray::CompareValues(int *,int *) 0x0040DCD0+22  last=0x0040DCE5 C3 ret
```

带立即数的 `ret N` 样例：`0x0043281B C20400 ret 0x4`（`PtrArray::FindFirst(void *)`）。

**尾调用例外（5 个）**：函数体末指令是 `jmp <目标>`（MSVC 尾调用），不是 `ret`。为满足“每个入表函数末指令 ret”的硬约束，这些函数不放进 `functions`，单列 `excluded_functions` 并写明 `tail_call_jmp`：

| 地址 | 函数 | 末指令 |
|---|---|---|
| `0x00432980` | `PtrArray::ResizeOpcodeParams(void)` | `jmp 0x00434240`（SetSize） |
| `0x00451C70` | `UIListBox::~UIListBox`（调整 thunk） | `jmp 0x004518E0` |
| `0x0043DE90` | `UIListBox::Destroy_thunk_3de90(void)` | `jmp 0x0043DEA0` |
| `0x0043DEB0` | `UIListBox::AddRow(void)` | `jmp 0x0043DEC0` |
| `0x004AA320` | `UIListBox::InsertUIListBox(int)` | `jmp 0x004AA5BD` |

## 3. 归一化规则

| 项 | 规则 |
|---|---|
| 地址 | 统一 `"0x%08X"` 字符串；每条指令记录绝对 VA |
| 字节 | 大写、去空格、连续十六进制；objdump 的“多于 7 字节换行”续行合并回上一条指令，不另起指令 |
| 助记符 | 小写；`retn`→`ret`；尾部 NOP/INT3 对齐填充在切片后剔除 |
| 绝对目标 | 落在映像 `0x400000..0xA50000` 的十六进制操作数改成 `ADDR_<8位VA>`；其余立即数保持原值 |
| 段前缀 | 去掉 `ds:`/`cs:`/`es:`/`ss:`/`fs:`/`gs:` |
| 内存尺寸词 | `DWORD PTR`/`WORD PTR`/`BYTE PTR`/`QWORD PTR` → 小写 |
| 空白 | 操作数内连续空白压成一个；逗号后的空格删除 |
| 注释 | 去掉 objdump 的 `<符号>` 注解 |

切片边界：按 `[VA, VA+size)` 取指令起始地址；允许最后一条 `ret N` 的结束地址跨过 `VA+size`。

## 4. 区间/连续性校验输出

```
$ python3 tools/verify_asm_truth.py
data/status/asm_truth/PtrArray.json: functions=27 excluded=1 instructions=2003
data/status/asm_truth/UIListBox.json: functions=61 excluded=4 instructions=3377
--- last-instruction samples ---
PtrArray::ClearBoth(void) 0x0053D0B0+68  last=0x0053D0F3 C3 ret
PtrArray::Clear(void) 0x00432660+20  last=0x00432673 C3 ret
PtrArray::CompareValues(int *,int *) 0x0040DCD0+22  last=0x0040DCE5 C3 ret
TOTAL functions=88 instructions=5380 errors=0
RESULT: PASS
```

校验项：

1. `instructions[0].address == function.address`；
2. 指令起始地址严格递增，全部 `< VA+size`；
3. 每条 `address + len(bytes)/2 == 下一条 address`（连续性）；
4. 末指令助记符 `ret`/`ret N`；
5. `source_sha256` 与 `original/PAL3.exe` 当前哈希一致；
6. `excluded_functions[]` 必须有 `reason`。

## 5. 复跑命令

```bash
# 1) 原二进制反汇编（仅首次/换 exe 时）
objdump -d -M intel original/PAL3.exe > /tmp/pal3_truth_disasm.txt
# 2) 提取（脚本按本 doc 规则；仓库外临时脚本，产物在 data/status/asm_truth/）
python3 /tmp/build_asm_truth_399.py
# 3) 校验
python3 tools/verify_asm_truth.py --verbose
```

## 6. 边界与缺口

- 本卡未改 `data/annotations/`、未跑 `codegen`/`probe`/`match`；只新增 `data/status/asm_truth/`、`tools/verify_asm_truth.py` 和本 doc。
- PtrArray 的修饰名缺失：该单元不在 `s4_baseline`，仓库亦无其符号清单；比对器请按 `demangled` 匹配（lead seq1 已确认可接受双列）。
- `size` 来自 L1 identity/decomp，若后续尺寸修正卡改动，需按新 size 重切并重跑校验。
- 尾调用 5 函数不入 `functions`，避免伪造 `ret`；`excluded_functions` 给出地址/大小/原因，供 #398 决定是否纳入尾调用比对。
