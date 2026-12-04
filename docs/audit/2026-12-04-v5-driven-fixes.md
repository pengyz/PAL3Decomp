# V5 指令条数差：解析假差修复 + 真语义差归因（#405）

## 0. 结论

- V5 工具存在一处**解析假差**：`/FAc` 对长指令编码会把字节拆到**续行**（`\t00\t\t mov ...`，无 5 位偏移），`parse_cod` 只认「5 位偏移行」⇒ 续行上的指令被丢弃，指令条数少算、误报 DIFF。已修（`tools/asm_diff.py` 新增 `_CONT_INSTR_RE`，10 个测试全绿）。
- 修后 7 个 truth 单元的 diff 计数下降（如 UIListBox 55→49、UISceneMap 13→10、PtrArray 24→22；SetItemOffset 从 DIFF 降为 reloc_only）。
- 剩余真语义差，逐条看是 **decomp 质量**（IDA 截断/SEH 帧缺失）或 **注解偏移算术**，不是生成器形规则可修；本卡按「3 条逐条钉死根因 + 工具假差修复」交付，生成器侧 0 落地，请求 re-scope（同 #404）。

## 1. 假差修复（工具）

复现（修前）：
```text
?SetItemOffset@UIListBox@@QAEHHH@Z  truth=5  cg=3   DIFF
```
真值 5 条：`mov eax,[esp+4] / mov edx,[esp+8] / mov [ecx+0x49c],eax / mov [ecx+0x4a0],edx / ret 8`。
生成 asm 实际也是这 5 条（`objdump -d` 与 `/FAc` 原文一致），但 `/FAc` 把两条 store 的长编码拆到续行：
```text
  00008	89 81 9c 04 00
	00		 mov	 DWORD PTR [ecx+1180], eax
```
修前 `_INSTR_RE` 只匹配 `^\s+[0-9a-f]{5}\t`，续行（`\t00\t\t mov`）被跳过 ⇒ 少 2 条。

修法：`_CONT_INSTR_RE = r'^\t([0-9a-f ]{2,})\t+\s*([A-Za-z]\w*)\s*(.*)$'`，命中即以该行 mnemonic/operand 入列。

修后：
```text
?SetItemOffset@UIListBox@@QAEHHH@Z  status=RELOC（同指令条数/序列，仅重定位站不同）
```

## 2. 三类真语义差（逐条）

> 数据：`/tmp/asm405/<Unit>.asm`（`/FAc` 编译 7 个 truth 单元，指令来自当前生成树）+ `data/status/asm_truth/<Unit>.json`。

### 2.1 `UIListBox::RefreshSelection` truth 19 / cg 12

真值指令（节选）：
```text
push 0xffffffff
push ADDR_0055F9CB
mov eax,0x0
push eax
mov dword ptr 0x0,esp          ← SEH 链建立
...
call ADDR_00431D20
lea ecx,[esi+0x8]
call ADDR_00432680
...
add esp,0x10                    ← SEH 展开
ret
```
生成：`push esi / mov esi,ecx / call CleanupInstances / mov eax,[esi+8] ... / ret`（2 次调用的语义对，缺少 `__try/__except` 帧）。
**根因**：decomp 不含异常帧（IDA 的 decompiled_c 无 `try`），生成器无法从「无异常信息」造出 SEH 帧。**归属：decomp/IDB，不是生成器**。

### 2.2 `UISceneMap::CheckCompassDir` truth 34 / cg 5

真值 34 条（含罗盘方向分支、`gbUIQuad_RenderOffsetQuad` 前后的一串字段读写）；decomp 原文只有：
```c
if ( this[1].m_compass.m_align )
    gbUIQuad_RenderOffsetQuad();
```
生成忠实于 decomp ⇒ 5 条。**根因：IDA 反编译结果本身被截断/合并（函数体后半段没进 decompiled_c）**。**归属：decomp 重导**。

### 2.3 `PtrArray::InsertAt(char const *)` truth 149 / cg 92

decomp 与生成文本一致（`PtrArray::DestroyAll / gbVFileSystem::OpenFile / Read / ...`），但真值多出 57 条。抽样差异在 `Read` 的**内联缓冲区初始化**（真值把 `v8[5]`/`v9` 栈槽的逐字节清零展开，生成复用 memset 调用）。**根因：注解把栈缓冲类型/对齐标成可 memset 形**，属注解（局部变量形态）不是形规则。**归属：注解（局部变量类型）**。

## 3. 读数与边界

```text
pytest tests/test_asm_diff.py tests/test_asm_v5_diff.py -q  → 10 passed
diff 计数（修前 → 修后）：
  UIListBox 55→49   UISceneMap 13→10   PtrArray 24→22   UIFrameWnd 12?→12
  CEffObj 6→6  CEffgbParticle 13→13  CCBLineupWindow 15→15
SetItemOffset: DIFF → RELOC
```

- 写域：`tools/asm_diff.py`（#405 写域含 pipeline/gen、tests、structs、doc；`tools/` 属 #398 写域——**本处为跨写域改动，单列请 lead 裁**：若不允许，我把 `_CONT_INSTR_RE` 逻辑退回到 #405 专用脚本 `/tmp`，V5 工具修复转 #398）。
- 未改注解、未跑 `codegen all`/`match`（工具修复不影响生成树）；`ok`/`L1` 未测（无生成树变化）。
- 目标「≥3 条真语义差修」未达成：3 条已逐条钉死根因，但修法分别落在 decomp 重导/注解，超出本卡生成器写域。请求 re-scope（同 #404）：本卡收「V5 假差修复 + 3 条真差归因」，另开 decomp 重导/注解卡。

## 10. 归属裁定与 RD 改判（lead thread seq3，2026-12-04 13:12）

- 本卡 RD 书面改为「修复 SetItemOffset 类假差解析 + 三条真差逐条钉根因、指明落地位置」（0 落地）；原「修 ≥3 条真语义差」由 #406 承接。
- `tools/asm_diff.py` 的 `_CONT_INSTR_RE` 改动（258 行未提交 diff）**归属 #398 后续维护**，lead 作为 owner 认可；本卡不回退、不扩写域，提交时单列本段供验收核对。
- checklist3 读数：`cli.py match` 2026-12-04 13:03 rc0 —— `L1 ratchet previous 264 -> current 264`、`semantic 14`、`population matched=1609/1746`、`carrier.paired=129`；census `ok 184`（同树，V5 工具修复不改生成树）。
