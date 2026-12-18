# 字节结构缺口候选识别（2026-12-19）

## 目标与工具

正式工具：`tools/byte_structural_gap_candidates.py`（测试 `tests/test_byte_structural_gap_candidates.py`）。
输入为 `data/status/s4_diff_detail.json`（match 的 partial 函数逐字节差异明细），解析
COFF `.obj`/新 detail 契约取得真实编译体长度、完整字节与重定位站点，用 capstone 双侧反汇编 +
指令对齐，把差异归因到可操作的结构类别，并输出 clean 候选批。

运行：

```bash
python3 tools/byte_structural_gap_candidates.py --out /tmp/byte_structural_gap_candidates.json
```

当前基线数据：loop42 `S2 242/242 · errors 0 · L1 588 · link 14 declared_undefined`。
工具主库运行结果：**2815 partial 全部分析（skipped 0）→ clean 结构候选 13 条，noisy 结构候选 1382 条**。

## 归因口径与 clean 门禁

- 数据契约：`pipeline/compare_pal3.py` 的 detail 行新增 `compiled_full_len`、`true_compiled_len`、
  `reloc_offsets`、`compiled_full_hex`（64KiB 上限）、`compiled_tail_hex`，并恢复完整 `symbol`。
  旧 detail 由工具离线解析 COFF `.obj` 补齐同一信息（`data_source=coff`）。
- reloc：只有编译端被重定位覆盖的 disp/imm 才屏蔽（原二进制不按编译端 reloc 掩码），避免
  `[ecx+disp]` 与未回填的 `[0]` 被误判。
- 尾部对齐：跳过末尾 `nop/int3`；`true_compiled_len > size` 记 `length_longer`（noisy），
  `true_compiled_len < size` 允许 clean（短编码/短 ret）。
- clean 条件：至少一个结构类别、无噪声类别、输入未被截断（原/编译窗口完整、diffs 未被 64 截断、
  完整编译字节契约满足）、未跳过超大函数、`n_diff <= 32`。
- primary 根因优先序：`param_count > field_offset > field_missing > field_width >
  branch_signedness > stack_frame > global_symbol`。一条候选可同时挂多个类别（如
  ShowEffect 的 param_count + stack_frame），故按类别统计之和可大于候选总数。

## 按类型归因结果

clean 候选 13 条（括号内为 primary）：

| primary | 数量 | 函数（VA） |
|---|---:|---|
| `param_count` | 3 | RoleSystem::GetFontColor 0x421f20；PalScriptWaitObj::UpdateFrame 0x4af760；CCBUICtrl::ShowEffect 0x441380 |
| `field_offset` | 4 | PalScript::StopSound3D 0x42c700；CEffectSystem::DestroyEffectByIndex 0x4c5b30；CCBSystem::ProcAI 0x513600；CEffectSystem::ResetEffectPool 0x4c5d80 |
| `field_missing` | 4 | RoleCameraCtrl::OnMessage 0x450c60；CCBUICtrl::IsAddMode 0x469d40；UIListBox::SetItemData 0x43f690；UIGameOver::ClearState 0x530570 |
| `field_width` | 1 | CCBStage::CreatePreview 0x4e05b0 |
| `branch_signedness` | 1 | CEffect::SetRenderParam 0x4bb190 |

首差异归因（`first_diff` / `first_diff_category`）：按「第一个差异点所在指令对」统计，
避免后续差异受前序差异影响。当前 2815 条的首差异归因（all analyzed）：
`extra_instr 943`、`missing_instr 526`、`constant_imm 485`、`instruction_flow 227`、
`register_choice 166`、`other 141`、`operand_shape 76`、`call_boundary 68`、
`branch_condition 57`、`field_offset 37`、`stack_frame 32`、`field_missing 27`、
`field_width 18`、`encoding_order 4`、`param_count 4`、`branch_signedness 3`、`global_symbol 1`。
clean 13 条的首差异分布：`field_missing 4`、`field_offset 4`、`param_count 2`、
`branch_signedness 1`、`field_width 1`、`stack_frame 1`（ShowEffect 首差异 offset 10 是
stack_frame，后续 offset 52/56 处的 ret 差才是 param_count；primary 仍按根因优先序取 param_count）。
工具 item 同时输出 `first_diff_offset`、`first_diff_category`、`first_diff_categories`、
`first_diff_evidence`（首差异指令对证据）、全量 `categories`/`evidence` 和 `diff_offsets`；
逐函数详情由 `--out` JSON 的 `items[]` 提供，源字节/全部差异在 `data/status/s4_diff_detail.json`。

clean 样本要点：

- `0x421f20 GetFontColor`：`ret 4` vs `ret 0x20`。
- `0x4af760 UpdateFrame`：原 3B `c2 04 00` vs 编译 1B `c3`（sig expected ret=0）。
- `0x441380 ShowEffect`：`ret 0x10` vs `ret 0x0c`（sig expected ret=12），另有 5 处级联 stack_frame。
- `0x4c5b30 DestroyEffectByIndex`：`[ecx+eax*4+0x118]` vs `[ecx+eax*4+0x11c]`（`m_nEffect` vs `m_pEffect`）。
- `0x4e05b0 CreatePreview`：`fmul dword [0x17a95f8]` vs `fmul qword [0]`（仅 field_width，重定位假象已排除）。
- `0x469d40 IsAddMode` / `0x43f690 SetItemData` / `0x530570 ClearState` / `0x450c60 OnMessage`：
  生成源码中经 `PtrArray` 子对象访问 `m_pData` 的字段被编译成绝对地址（重定位到
  `?m_pData@PtrArray@@2PADA`，即注解把 `PtrArray::m_pData` 标成 static 导致 base 丢失），属于
  `field_missing` 真实结构缺口。
- `0x4bb190 SetRenderParam`：JCC `jl` vs `jb`（signedness）。

noisy 结构候选按类别（同一条可多类）：`stack_frame 480`、`field_offset 270`、`field_width 215`、
`field_missing 213`、`param_count 167`、`branch_signedness 32`、`global_symbol 5`。
全体类别计数（含非结构噪声）保存于工具 JSON 的 `category_stats`，主要噪声为
`extra_instr 2433`、`missing_instr 2288`、`register_choice 1880`、`window_truncated 1823`、
`length_longer 1619`、`operand_shape 1357`、`instruction_flow 1307`、`constant_imm 774`、
`stack_frame 772`、`incomplete_orig 754`、`call_boundary 488`、`tail_flow 386`、
`branch_condition 384`、`field_width 305`、`field_offset 282`、`field_missing 257`、
`param_count 170`、`branch_signedness 45`、`encoding_order 36`、`global_symbol 21`、`incomplete_tail 6`。

## 对抗复核记录

reviewer-byteal 两轮复核：
1. 首轮**不通过**：指出 (B1) detail 的 `compiled_len` 恒为窗口长度、旧 3 条长函数被误判 clean；
   (B2) 编译端 reloc 未回填的 `[0]` 产生伪 global_symbol；(B3) 尾 NOP 触发假 tail_flow/extra_instr；
   以及 detail 契约长函数 `comp_hex + compiled_tail_hex` 缺 `[256,size)` 的阻断项。
2. 修复后复审**通过**：工具实测 21 tests passed；两次运行 `items` 完全一致；13 条 clean 与原
   PE/COFF 字节独立核对全部成立；长函数真实模拟 detail 路径与 COFF 路径字节/类别/primary 全等。

已知非阻断限制：`true_compiled_len` 用尾部 `0x90/0xcc` 剥离的启发式；`window_truncated`
仍保留 256B 窗口证据但不参与 clean；`_lookup_global` 高位地址边界与 COFF 真实对象单测可按后续计划加固。

## 下一步

按 primary 类型进入候选批修复：先处理 `param_count`（ret N/签名）与 `field_offset`/`field_missing`
（尤其 PtrArray static `m_pData` 注解问题可一次覆盖 4 条 field_missing 的同一根因），再处理
`field_width`、`branch_signedness`；每条改动仍须走 annotation 证据台账与完整 loop 验证。
