# tagStageSubTask.nEffLinker 位面函数指针：注解侧修正或证伪

- 结论：**注解侧单点类型修正被证伪**。`nEffLinker` 必须保留 4 字节整型槽位面；CCBStage 的 `C2440` 根因在生成器把 `FindFreeSlot` 的局部 `int (__thiscall *)(char *,int)` 改写成成员函数指针，不是字段类型。
- 本卡未改 `tagStageSubTask.json`（避免 11→58 的回归）。

## 1 A 级二进制证据

`asm/pal3/decomp/CCBStage_FindFreeSlotint_0050b430.json`（size 142）第 5 行：

```c
int (__thiscall *nEffLinker)(char *, int); // eax
```

第 25–27 行：

```c
nEffLinker = (int (__thiscall *)(char *, int))this->m_aTask[0].SubTask[2].nEffLinker;
if ( nEffLinker )
  LOBYTE(nEffLinker) = nEffLinker((char *)this + *(_DWORD *)&this->m_aTask[0].SubTask[2].bEff1Started, a2);
```

`data/status/_disasm_cache.txt` 0x50B430：

```
50b4a5: 8b 01                 mov eax,DWORD PTR [ecx]      ; 取 nEffLinker 槽（raw 4B）
50b4a7: 85 c0                 test eax,eax
50b4a9: 74 c3                 je 0x50b46e
50b4ab: 8b 4c 24 08           mov ecx,[esp+0x8]            ; a2
50b4af: 51                    push ecx
50b4b0: 8b 8e 94 01 00 00     mov ecx,[esi+0x194]         ; this 偏移
50b4b6: 03 ce                 add ecx,esi
50b4b8: ff d0                 call eax                    ; raw fnptr，ecx=this
50b4ba: 5e                    pop esi
50b4bb: c2 04 00              ret 4
```

⇒ 二进制是 **4 字节裸函数地址 + thiscall 传 this**，不是 MSVC 成员函数指针的完整语义对象。字段本身用 `int` 保存 4 字节位面是正确的。

## 2 只读实验（均未落盘）

| 头文件临时改法 | CCBStage 单编结果 | 8303 |
|---|---|---|
| `int nEffLinker`（现状） | 11 条 | C2440，local PMF 无法接 raw fnptr |
| `int (__thiscall *nEffLinker)(char *,int)` | **58 条**（大量 C2440/C2110/C2297/C2664） | 仍 C2440 |
| `union { int nEffLinker; int (__thiscall *nEffLinkerFn)(char *,int); }` | 11 条（无改善） | 仍 C2440 |

- 备份 `/tmp/tagStageSubTask.h.bak608`；每次编译后恢复，`git diff pal3/src/Misc/tagStageSubTask.h` 为空。
- 结论：直接改字段类型会把所有按 int 使用的点（9295/9493/9724/10069 等）一起破掉；位面 union 也不改变 `FindFreeSlot` 的局部声明。

## 3 根因与处方

- 生成器把 decomp 的局部 `int (__thiscall *)(char *,int)` 渲染成 `int (CCBStage::*nEffLinker)(int)`（成员函数指针），而 `FindFreeSlot` 里的 `nEffLinker` 是 **raw code address**。
- 规则入口：`pipeline/gen/stages/emit_cpp.py:626-637`（PMF 降级规则）+ `pipeline/gen/stages/stage5_fixup.py:1673-1680`（PMF helper/cast）；当前没有“局部 `__thiscall*` 保持 raw fnptr”的规则。
- 建议：开生成器卡，在 `FindFreeSlot`（0x50B430）把局部声明/赋值/call 统一为 raw `int (__cdecl *)(char*,int)` + 手动 this 传参，字段 `nEffLinker` 维持 int；不要改 `tagStageSubTask` 位面。

## 4 两态

| 项 | 值 |
|---|---|
| probe_census | `2026-12-09T10:29:52` S2 `231/220/11` |
| CCBStage.cpp | 11 条（8303 未消） |
| CCBStageCam.cpp | 1 条 |
| check | `0 new errors + 17 frozen(advisory), 58 warnings — PASS` |
| tagStageSubTask.json | 零改动 |
