# L1 Top3「生成体缺失」两案例追层（只读）

日期：2026-12-05
卡片：#443
范围：`#442` 归因里的两个代表函数——`RenderTarget::ResetHorizontal`、`UIListBox::SetDefaultSel`。
结论：**两者都不是 codegen（生成器）丢行**，但层不同——A 是 decomp JSON 快照过期；B 是 IDA 原型/sig_model 返回类型写成 `void`，Hex-Rays 把纯计算 DCE 成空体。

## 0 口径与只读边界

- 数据时点：decomp JSON 生成于 `2026-12-05 06:03`，`asm/pal3/ida_structs.json` 为 `06:04:06`；真值反汇编来自 `data/status/_disasm_cache.txt`（objdump，地址为 VA）。
- 本卡只新增本文件；未改注解/pipeline/生成器，未跑 `codegen`/`probe`/`match`。`git status` 见 §5。
- “生成体”指 `pal3/src/**/*.cpp` 的 C++ 函数体；“生成码”指 `/tmp/asm442/*.cod` 的 MSVC6 `/FAcs` 输出。

## 1 案例 A：`RenderTarget::ResetHorizontal` `0x004BE8D0`（size 32）

### 1.1 二进制真值（`data/status/_disasm_cache.txt`）

```
4be8d0:	56                   	push   esi
4be8d1:	8b f1                	mov    esi,ecx
4be8d3:	e8 38 f6 ff ff       	call   0x4bdf10          ; ScreenEffect::ScreenEffect(void)
4be8d8:	c7 06 10 f5 56 00    	mov    DWORD PTR [esi],0x56f510
4be8de:	c7 46 0c 00 00 20 40 	mov    DWORD PTR [esi+0xc],0x40200000
4be8e5:	c7 46 18 01 00 00 00 	mov    DWORD PTR [esi+0x18],1
4be8ec:	8b c6                	mov    eax,esi
4be8ee:	5e                   	pop    esi
4be8ef:	c3                   	ret
```

关键缺失行是 `0x4BE8D8`：`mov DWORD PTR [esi],0x56F510`（写派生 vtable）。

### 1.2 decomp JSON：已经缺这一行

`asm/pal3/decomp/RenderTarget_ResetHorizontalvoid_004be8d0.json:6`：

```json
"decompiled_c": "int __thiscall RenderTarget::ResetHorizontal(RenderTarget *this)\n{\n  ScreenEffect::ScreenEffect((ScreenEffect *)this);\n  this->m_nRenderY = 1075838976;\n  this->m_nHalfWidth = 1;\n  return (int)this;\n}\n"
```

没有 `this->m_iMode = ...`（vtable 写）。

### 1.3 生成 C++ 与生成码：照抄 decomp，所以也缺

生成源码（`2026-12-05 06:50` 快照，`pal3/src/Render/RenderTarget.cpp:2279-2285`）：

```cpp
int RenderTarget::ResetHorizontal()
{
  ((ScreenEffect *)this)->ScreenEffect::ScreenEffect();
  this->m_nRenderY = 1075838976;
  this->m_nHalfWidth = 1;
  return (int)this;
}
```

`/tmp/asm442/RenderTarget.cod:11714` 起：

```
?ResetHorizontal@RenderTarget@@QAEHXZ PROC NEAR
  00000  56          push esi
  00001  8b f1       mov  esi, ecx
  00003  e8 00 00 00 00  call ??0ScreenEffect@@QAE@XZ
  00008  c7 46 0c 00 00 20 40  mov DWORD PTR [esi+12], 40200000H
  0000f  c7 46 18 01 00 00 00  mov DWORD PTR [esi+24], 1
  00016  8b c6       mov  eax, esi
  00018  5e          pop  esi
  00019  c3          ret  0
```

### 1.4 追层：当前 IDB 的 Hex-Rays 已经能恢复这一行

用 idalib 对 `original/PAL3.exe.i64`（只读）重新 `ida_hexrays.decompile(0x4BE8D0)`：

```c
int __thiscall RenderTarget::ResetHorizontal(RenderTarget *this)
{
  ScreenEffect::ScreenEffect((ScreenEffect *)this);
  this->m_iMode = (signed __int32)&off_56F510;
  this->m_nRenderY = 1075838976;
  this->m_nHalfWidth = 1;
  return (int)this;
}
```

这与 `asm/pal3/decomp/...json:6` 不一致，而 `data/annotations/structs/RenderTarget.json` 的 `0x0 m_iMode int` 自 `2026-12-04 01:06` 就存在 ⇒ **层 = decomp JSON 快照过期**（导出该函数时 IDB 还没有/未刷新到这条赋值），**不是 Hex-Rays 能力，也不是 codegen 删行**。`pipeline/gen/stages/collect.py:178` 只读 `d.get('decompiled_c')`，没有二次反编译。

### 1.5 修复提案

- 文件：`pipeline/ida/export_full.py`（已有 `FORCE_REFRESH` 的 `ida_hexrays.mark_cfunc_dirty(ea)` 分支，`700-704` 行）+ 重新导出。
- 要点：对 `0x004BE8D0` 强制 `mark_cfunc_dirty` 后重新 `decompile` 再写 JSON；或重跑一次完整 `apply→export` 让该 JSON 晚于注解写入。
- 预期：`asm/pal3/decomp/RenderTarget_ResetHorizontalvoid_004be8d0.json` 出现 `this->m_iMode = (signed __int32)&off_56F510;`；codegen 后生成码恢复 `mov DWORD PTR [esi],0x56F510`，L1 差距消失。本卡不改 pipeline，修复归 #429/生成器卡。

## 2 案例 B：`UIListBox::SetDefaultSel` `0x0043EBA0`（size 16）

### 2.1 二进制真值

```
43eba0:	8b 41 1c             	mov    eax,DWORD PTR [ecx+0x1c]
43eba3:	8b 51 14             	mov    edx,DWORD PTR [ecx+0x14]
43eba6:	2b c2                	sub    eax,edx
43eba8:	99                   	cdq
43eba9:	f7 b9 54 04 00 00    	idiv   DWORD PTR [ecx+0x454]
43ebaf:	c3                   	ret
```

### 2.2 decomp JSON：空体

`asm/pal3/decomp/UIListBox_SetDefaultSelvoid_0043eba0.json:6`：

```json
"decompiled_c": "void __thiscall UIListBox::SetDefaultSel(UIListBox *this)\n{\n  ;\n}\n"
```

### 2.3 生成 C++ 与生成码：照抄空体

生成源码（`2026-12-05 06:50` 快照，`pal3/src/UI/UIListBox.cpp:626-629`）：

```cpp
void UIListBox::SetDefaultSel()
{
  ;
}
```

`/tmp/asm442/UIListBox.cod:4234` 起：

```
?SetDefaultSel@UIListBox@@QAEXXZ PROC NEAR
; 628  :   ;
; 629  : }
  00000  c3   ret 0
```

### 2.4 追层：IDA 原型返回 `void`，纯计算被 Hex-Rays DCE 成空体

- 对当前 IDB 现场 `ida_hexrays.decompile(0x43EBA0)` 仍是 `{ ; }`，排除了“JSON 过期”这一解释。
- 在 `/tmp` 复制的同一 IDB 上，把函数原型从 `void __thiscall` 改为 `int __thiscall`，**仅此一处**，立刻得到：

```c
int __thiscall UIListBox::SetDefaultSel(UIListBox *this)
{
  return (this->m_rect.bottom - this->m_rect.top) / this[15].m_rect.bottom;
}
```

- 根因：该函数的返回值 `eax` 在 14 个调用点都被使用，但注解 `data/annotations/structs/UIListBox.json:527` 的 `sig_model` 是 `return:"void"`（`source:"pdb_ret"`）。返回 `void` 时，函数体只剩下不产生副作用的纯计算，Hex-Rays 做死代码消除，输出空体；codegen 只是忠实照抄。
- 同 IDB 同类的邻居 `UIListBox::GetGridOffset 0x43EBB0` 正常反编译 ⇒ 不是 Hex-Rays 对该函数/类的普遍能力上限。

### 2.5 修复提案

- 文件：`data/annotations/structs/UIListBox.json` 的 `methods["0x0043eba0"].sig_model`。
- 要点：`return` 由 `"void"` 改 `"int"`（`cc:"thiscall"`、`params:[]` 不变）；`source` 保留但补 `name_note` 指向 14 个调用点用返回值这一证据。
- 预期：apply/export 后 decomp 出现 `return (this->m_rect.bottom - this->m_rect.top) / this[15].m_rect.bottom;`；生成码恢复 `8b 41 1c / 8b 51 14 / 2b c2 / 99 / f7 b9 54 04 00 00 / c3` 六条，L1 从仅 `ret` 变为完整匹配。本卡只读，落地归注解修正卡。

## 3 两案例对照

| 案例 | 真值缺失指令 | decomp JSON | 生成 C++/COD | 同 IDB 重解 | 层 | 修复落点 |
|---|---|---|---|---|---|---|
| RenderTarget::ResetHorizontal | `0x4BE8D8 mov [esi],0x56F510` | 缺 vtable 行 | 缺，COD 无 vtable 写 | **有** `this->m_iMode=&off_56F510` | decomp JSON 快照过期 | 重新 export（`export_full.py` 刷新反编译） |
| UIListBox::SetDefaultSel | 6 条计算+idiv | 空体 `;` | 空体，COD 只有 `ret` | 仍空；改返回型 `int` 后恢复完整 return | IDA 原型 / `sig_model.return=void` 致 DCE | `UIListBox.json` `0x0043eba0` return `int` |

## 4 复跑命令

```bash
# 两案例真值
grep -n -A8 '^ *4be8d0:' data/status/_disasm_cache.txt
grep -n -A6 '^ *43eba0:' data/status/_disasm_cache.txt
# decomp 原文
sed -n '6p' asm/pal3/decomp/RenderTarget_ResetHorizontalvoid_004be8d0.json
sed -n '6p' asm/pal3/decomp/UIListBox_SetDefaultSelvoid_0043eba0.json
# 生成码（/tmp/asm442 快照，来自 #442 的 COD 编译）
sed -n '11714,11735p' /tmp/asm442/RenderTarget.cod
sed -n '4234,4242p' /tmp/asm442/UIListBox.cod
# 现场重解（只读 IDB）
/home/peng/.local/ida-mcp-venv/bin/python /tmp/hr443.py
```

## 5 只读边界

本卡只新增本文件，未改注解/pipeline/生成器，未跑 `codegen`/`probe`/`match`。提交时 `git status --porcelain` 原文：

```text
 M data/status/adjudication_queue.json
 M data/status/pal3_registry.jsonl
 M data/status/s4_baseline.json
 M data/status/s4_diff_detail.json
 M pipeline/gen/stages/stage5_fixup.py
 M thirdparty/ghidra-mcp
 M thirdparty/pal3-redivivus
?? docs/audit/2026-12-05-l1-top3-mechanism.md
```
