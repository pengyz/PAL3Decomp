# asm diff 处方落地（第二批）：UIListBox / RenderTarget

- 任务：#563 `tsk_01M998QEGNF92YKBAE4M50`
- 时点：2026-12-08 06:19–07:10（Asia/Shanghai）
- 写域：`data/annotations/structs/`、`data/annotations/globals.json`、本文件
- 结论：4 条处方均有机器码依据并已落 annotation；两个单元各 1 个函数从 `DIFF` 翻成 `SAME`，两单元 `diff` 各降 1。无处方回退。

## 1. 四条处方

| # | 文件 | 键 | 旧值 | 新值 | 机器码依据（>=2 条） | 对应 diff 条目 |
|---|---|---|---|---|---|---|
| 1 | `structs/UIListBox.json` | `known_members.0x44.type` | `gbColorQuad` | `gbTexture_D3D *` | `0x0043DDA0: 89 46 44 mov dword ptr [esi+0x44],eax`（SetSelTexture 存纹理句柄）；`0x0043DE04: 89 44 24 04 mov dword ptr [esp+0x4],eax`（Render 把该值当第 2 实参传，非颜色四元组） | `??0UIListBox` `n_cg 29→24`；`Render_E8A0` `n_cg 166→170` |
| 2 | `structs/UIListBox.json` | `methods.0x0043df10.sig_model.return` | `void` | `UIListBox *` | `0x0043DF1B: 8B C6 mov eax,esi`；`0x0043DF1E: C3 ret`（返回 this）；`0x0043DF16 call 0x00432660` 后仍保留 esi | `?CalHeightCount@UIListBox@@QAEXXZ` `DIFF→SAME` |
| 3 | `structs/RenderTarget.json` | `methods.0x004b48e0.sig_model.params` | `1`（nHeight） | `2`（nWidth,nHeight） | `0x004B48E0: 8B 44 24 04 mov eax,dword ptr [esp+0x4]`（第1参）；`0x004B48E5: 8B 74 24 0C mov esi,dword ptr [esp+0xc]`（第2参）；`0x004B4908: C2 08 00 ret 0x8`（stdcall 清理2参） | `?SetSize@RenderTarget@@QAEXH@Z` `DIFF→SAME` |
| 4 | `structs/RenderTarget.json` | `methods.0x0048f3a0.sig_model.params` | `1`（nVal1） | `3`（nVal1,nVal2,nVal3） | `0x0048F3A0: 81 EC 08 01 00 00 sub esp,0x108`；`0x0048F3AB: 8B 8C 24 18 01 00 00 mov ecx,dword ptr [esp+0x118]`（第1栈参）；`0x0049084C: C2 0C 00 ret 0xc`（stdcall 清理3参） | `?OnRender@RenderTarget@@UAEHH@Z` `n_cg 1552→1514`（truth 1492，超额 −38） |

说明：处方 1 的 `0x0043DE04` 是 `[esp+0x4]`，含义是把 +0x44 的值作为 Render 的实参传出，不要求它本身是指针写；类型仍由 `0x43DDA0` 的指针存储与 SetSelTexture 的 `PAX` 语义共同支撑。该条不改变函数级 `diff` 计数，但把 ctor 的指令超额从 29 降到 24；未回退。

## 2. 两单元两态（当前树，同一编译器参数）

| 单元 | before（same/reloc/diff/missing） | after | diff 变化 | 翻转函数 |
|---|---|---|---|---|
| UIListBox | 6 / 9 / 43 / 2 | 7 / 9 / 42 / 2 | −1 | `CalHeightCount` DIFF→SAME |
| RenderTarget | 7 / 8 / 23 / 0 | 8 / 8 / 22 / 0 | −1 | `SetSize` DIFF→SAME |

命令（同一脚本、同一 truth）：

```bash
python3 /tmp/compile563.py
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit UIListBox --cod /tmp/asm563/UIListBox.cod --json
python3 data/status/asm_diff_l1_attrib/asm_v5_diff_run.py --unit RenderTarget --cod /tmp/asm563/RenderTarget.cod --json
```

before/after JSON：`/tmp/asm563/{UIListBox,RenderTarget}.before|after.json`。

## 3. 全窗口读数

| 时点 | 命令 | rc | generated_at | total/ok/fail_own/imported | sum_errors |
|---|---|---|---|---|---|
| 开工前最近 | `probe s2`（#553 记录） | 0 | `2026-12-08T02:54:04` | 229/204/25/0 | 78 |
| 本卡后 | `codegen all` 内 `probe s2` | 1（全局回归，见下） | `2026-12-08T06:57:46` | 229/209/20/0 | 70 |

- `run_apply_export_idalib.py` RC=0，`asm/pal3/ida_structs.json` 时间戳 `2026-12-08 06:50:53`，960 structs/67 enums。
- `check_annotations.py`：`0 new errors + 17 frozen(advisory), 50 warnings — PASS`（RC=0）。
- `codegen all` RC=1 的归因：回归检测报全局 `s1:pal3/src/_ns_udts.h` 18→27、`pal3/src/Misc/CPKTableU.h` 蒸发；本卡两个单元 `UI/UIListBox.cpp`、`Render/RenderTarget.cpp` 均 `status=ok`、0 error。该 RC 不代表四条的编译结果，四条的编译与链接前检查均通过。

## 4. 回退与未测

- 回退：无。四条均有机器码依据；`m_selcolor` 虽不降函数级 diff 计数，但使 ctor 指令数更接近 truth，保留并如实记录。
- 未测：无；两个目标单元均完成 before/after asm diff。
- 已知边界：`OnRender` 仍差 38 条指令，属函数体调度/局部变量差异，不在本轮签名处方范围；`m_selcolor` 使 `Render_E8A0` 的指令数从 166 到 170（+4），两处相抵后该单元 diff 函数数仍净降 1。

## 5. 写域自检

本卡实际改：
- `data/annotations/structs/UIListBox.json`（3+/3−）
- `data/annotations/structs/RenderTarget.json`（12+/0−）
- 本文件

共享树 `git status` 还有他人卡的 `globals.json`、`CCBSkillWindow.json`、`CCBStageEffect.json`、`tagStageRoleData.json` 及工具/测试文件；未纳入本卡计数，也未回滚。`asm/` 无改动（`git status --porcelain -- asm/` 为空）。
