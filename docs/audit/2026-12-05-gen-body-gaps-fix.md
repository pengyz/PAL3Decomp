# #447 生成体缺代码两处：机理定论（0 落地）

> 结论：**两处都修不了，原因是 export 缺 vtable 地址表与 .rdata 数据引用**。生成层没有键能确定「写哪个 vtable」「读哪个全局」。
> 读数锚：`data/status/s4_baseline.json` mtime `2026-12-05T07:37:35`，`match_L1=298`、`matched=1836`、`partial=1354`。

## 1. ① vptr 首写缺失（RenderTarget::ResetHorizontal，VA `0x004BE8D0`）

真值（`data/status/asm_truth/RenderTarget.json`，VA/字节/指令）：

```
0x004BE8D0  56              push esi
0x004BE8D1  8B F1           mov esi,ecx
0x004BE8D3  E8 38F6FFFF     call 0x004BDF10        ; ScreenEffect ctor
0x004BE8D8  C7 06 10F55600  mov [esi],0x56F510     ; ← vptr 首写
0x004BE8DE  C7 46 0C 00002040 mov [esi+0xC],0x40200000
0x004BE8E5  C7 46 18 01000000 mov [esi+0x18],1
0x004BE8EC  8B C6           mov eax,esi
0x004BE8EE  5E              pop esi
0x004BE8EF  C3              retn
```

改前生成（`pal3/src/Render/RenderTarget.cpp:2279`）：

```cpp
int RenderTarget::ResetHorizontal()
{
  ((ScreenEffect *)this)->ScreenEffect::ScreenEffect();
  this->m_nRenderY = 1075838976;
  this->m_nHalfWidth = 1;
  return (int)this;
}
```

decomp 原文（`asm/pal3/decomp/RenderTarget_ResetHorizontalvoid_004be8d0.json`）只有 ctor 调用 + 两个字段写 + `return this`，**没有 vptr 写**。

为什么生成层修不了：

- 目标地址 `0x56F510` 不在任何 `data/annotations/structs/*.json` 的 `vtables[].addr` 里（全库 grep 0）；
- `asm/pal3/ida_structs.json` 没有 vtable 表（`vtables` 键不存在）；
- `store.struct_vtables` 只提供 `slot→方法名`，无地址；
- 唯一能定位它的是 `original/PAL3.exe.asm:278943` 的 `mov dword ptr [esi], offset off_56F510` 与 `:538114` 的 `off_56F510 dd offset sub_4BE8F0`——但拿 exe 反汇编回灌 codegen 属循环取真，禁用。

## 2. ② 成员写常量折叠（UIListBox::AddColumn / SetSubItem）

真值 `0x0043DEA0`：

```
0x0043DEA0  A1 3C AD 56 00  mov eax,[0x56AD3C]     ; 读 .rdata 常量 12.0
0x0043DEA5  A3 F4 02 D9 00  mov [0xD902F4],eax     ; 写 g_fDefaultColumnWidth
```

0x0043DEC0（SetSubItem）同形：`fld [0x56AD3C]` / `fadd st,st` / `fstp [0xD902F0]`（12.0+12.0）。

改前生成：

```cpp
void UIListBox::AddColumn()      { g_fDefaultColumnWidth = 12.0; }
void UIListBox::SetSubItem()     { g_fSubItemOffset = 12.0 + 12.0; }
```

decomp 原文把 `.rdata` 常量读折成字面量；`0x56AD3C` 在 `globals.json` 与 `ida_structs._globals` 中都没有条目（`0x56AD20` 是 `.rdata:compiler_generated` 被 skip），decomp JSON 无数据引用字段，生成层无法知道「这里原本读了一个全局」。

## 3. 修法归属（交 export 侧）

需要 `pipeline/ida/export_full.py` 从 IDB 导出（不是读 exe）：

1. **vtable 地址表**：`off_56F510` 这类符号的地址、槽值、可定名的类；
2. **decomp 数据引用**：每条 `.rdata` 常量读的原始地址（IDA operand/xref 层已有）。

拿到这两张表后，生成层再做两处修复（vptr 写回、常量读还原），本卡不做。

## 4. 复现

```bash
python3 - <<'PY'
import json
d=json.load(open('data/status/asm_truth/RenderTarget.json'))
for f in d['functions']:
    if 'ResetHorizontal' in str(f.get('demangled')): print(f['instructions'][:10])
PY
grep -n "0x56F510\|56f510" data/annotations/structs/*.json asm/pal3/ida_structs.json
```

## 5. 边界

- 本卡 0 落地：`pipeline/gen/`、`data/annotations/`、`tests/` 均零改动；只新增本文档。
- `L1 ≥298` 为现状（`s4_baseline` `2026-12-05T07:37:35`），不是本卡贡献。
