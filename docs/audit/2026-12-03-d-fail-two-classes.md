# [D] FAIL 两类定谳：gbChain1DNode / gbLightObj 是多态类，D 为 check 盲区

> 卡 #372。两类的二进制事实（vptr 写入）都证明**多态**；`[D]` 保留 2 类，原因不是注解伪表，而是
> `tools/codegen_invariants.py` 的 D 检查只认「生成头」或「文件名恰好是 `<Cls>.h` 的手写头」，
> 这两类的声明实际在 `include/gbengine/gbChain.h`/`gbSceneGraph.h`，而生成器为它们产出的
> `include/pal3/gen/<Cls>.h` 是坏垫片（指向不存在的 `pal3/src/Misc/<Cls>.h`），把真实声明遮住了。
> 本卡**不改** `data/annotations/structs/`：没有能表达「类在 gbengine 外部头」的注解字段，
> 强行删 vtable 或标非多态会伪造事实。建议另开 check/header 修复卡（§6）。

## 1. 定谳表

| 类 | binary_size | 是否多态 | vptr 写入（原文） | 证据级别 |
|---|---|---|---|---|
| `gbChain1DNode` | 8 | **是** | `0x4B70B0: c7 01 b8 f3 56 00` = `mov DWORD PTR [ecx],0x56F3B8`；`0x4B7082: c7 00 b8 f3 56 00` = `mov DWORD PTR [eax],0x56F3B8` | A（指令 + rdata） |
| `gbLightObj` | 216 | **是** | `0x42389F: c7 06 34 ab 56 00` = `mov DWORD PTR [esi],0x56AB34`；`0x4238A5: c7 46 08 28 ab 56 00` = `mov DWORD PTR [esi+0x8],0x56AB28` | A（指令 + rdata） |

两类的删除式析构都把 `this` 传给完整析构，再 `operator delete(0x541D10)`：

- `gbChain1DNode` 删除式 `0x4B7090`：`56` push esi / `8B F1` mov esi,ecx / `E8 18 00 00 00` call `0x4B70B0` / `F6 44 24 08 01` test byte[esp+8],1 / `74 09` je / `56` push esi / `E8 6B AC 08 00` call `0x541D10` / `83 C4 04` / `8B C6` mov eax,esi / `5E` pop / `C2 04 00` ret 4。共 30B。
- `gbLightObj` 删除式 `0x423860`：同一形（`56 8B F1 E8 18 00 00 00` call `0x423880`；`F6 44 24 08 01`；`E8 9B E4 11 00` call `0x541D10`；`C2 04 00`），30B；完整析构 `0x423880` 319B，SEH 头 + 双 vptr 写入。

## 2. `gbChain1DNode`：8B，单继承，完整析构 2B

`0x4B70B0` 反汇编（`data/status/_disasm_cache.txt`）：

```
4b70b0: c7 01 b8 f3 56 00   mov DWORD PTR [ecx],0x56f3b8
4b70b6: c3                  ret
```

`0x4B70B0` 未在 `asm/pal3/function_identity.json`（是 0x4B7090 的 call 目标，被并入删除式语义）；`0x4B7090` 有 identity 行：`complete_dtor ['dtor'] 30 ['gbChain1DNode']`。vtable `0x56F3B8` 的 slot0 是 `0x4B7090`（删除式），完整形只在删除式调用点出现，符合 MSVC 的「删除式 + 完整式」对偶。

注：`0x4B7082` 的 `mov [eax],0x56f3b8` 在 `0x4B7090` 之前、属另一个函数尾部（同一 vptr 写点），说明该 vptr 在对象初始化路径与析构路径都会写；不能据此把 `0x4B70B0` 以外的东西当成表主。

## 3. `gbLightObj`：216B，多继承（两 vptr）

`0x423880` 是**完整析构**（SEH `push -1`/`fs:0` 链、`sub esp,8`），开头就写两张表：

```
42389f: c7 06 34 ab 56 00      mov DWORD PTR [esi],0x56ab34        ; 主 vptr
4238a5: c7 46 08 28 ab 56 00   mov DWORD PTR [esi+0x8],0x56ab28    ; 次 vptr
```

`0x56AB34` 表 3 槽（`0x423860`/`0x42BEE0`/`0x4AF760`），`0x56AB28` 表 6 槽（`0x42C6A0`/`0x42C6E0`/`0x42C8D0`/`0x423860`/`0x42BEE0`/`0x4AF760`）。两表共享尾部 3 槽，`+0x8` 是 gbVolumeModifier 基类子对象指针（`include/gbengine/gbSceneGraph.h:97 class GBAPI gbLightObj : public gbVolumeModifier`）；这是 MI 的标准双 vptr 布局，与「非多态」不相容。

## 4. `[D]` 的真实判定链（为什么保留 2 类）

D 在 `tools/codegen_invariants.py:305`（`check_d`）要求：注解有 `vtables` 的类，其生成头 `+0x0` 必须是 vptr（`virtual`/`__vftable`）。头查找顺序：

1. `pal3/src/*/<Cls>.h`（生成头）；
2. 无生成头 → `handwritten_vptr_verdict(cls, INCLUDE)`：只找 `include/**/<Cls>.h`，或任意 `include/**/*.h` 里出现 `class <Cls>` 的声明。

实际盘上：

```
$ ls pal3/src/Misc/gbChain1DNode.h pal3/src/Misc/gbLightObj.h
（均不存在）
$ cat include/pal3/gen/gbChain1DNode.h
#pragma once
// C2143 shim: canonical = pal3/src (single-definition guard)
#include "../../../pal3/src/Misc/gbChain1DNode.h"   # 目标不存在
```

- 生成器把 `gbChain1DNode`/`gbLightObj` 判为 gbengine 外部类（`pipeline/gen/data.py:181 is_excluded_class` 的 `r['gbengine']` 命中），**不产类头**；`include/pal3/gen/*.h` 是旧版垫片，指向已被 rmtree 的 `pal3/src/Misc/*.h`。
- D 先命中垫片（文件名恰好 `<Cls>.h`），垫片无 `virtual` ⇒ 判 `bad`；真正声明在 `include/gbengine/gbChain.h:16`、`include/gbengine/gbSceneGraph.h:97`，均有 `virtual ~`（`gbChain.h:22`、`gbSceneGraph.h:102`），但文件名不是 `<Cls>.h`，D 的 `handwritten_vptr_verdict` 不回退到「任意头里的 `class` 声明」。实测 `check` 尾：

```
[D] FAIL（根因前置）：注解有 vtables 但生成头 +0x0 不是 vptr 的类 2 个
    gbChain1DNode  size=8   (未找到生成头; 手写头 bad: include/pal3/gen/gbChain1DNode.h)
    gbLightObj     size=216 (未找到生成头; 手写头 bad: include/pal3/gen/gbLightObj.h)
```

## 5. 落地动作（逐类）

| 类 | 动作 | 说明 |
|---|---|---|
| `gbChain1DNode` | **不改 JSON**，保留 vtable | 多态事实由 `0x4B70B0` 的 vptr 写入 + `0x4B7090` 删除式证明。尝试补完整析构 `0x4B70B0` 到 `methods` 时：先 C8（`~gbChain1DNode@0x4B7090` vs `@0x4B70B0` 同名同签双地址），把删除式 `sig_model` 改为 `void* thiscall(int flags)` 后 C8 消失，但立刻报 `ERROR: skip_functions[0x004b70b0] 'sub_4B70B0' also exists in struct methods or functions.json — 真双注` ⇒ 需改 `decompile_plan`/`skip_functions`（本卡写域外）。已还原 `/tmp/gbchain_before372.json`，`git diff` 0 行。 |
| `gbLightObj` | **不改 JSON**，保留 vtable | 已有完整析构 `0x423880` + 删除式 `0x423860` + 双表；无缺槽（`0x56AB34` 3 槽、`0x56AB28` 6 槽均为 rdata 直读）。 |
| 两类共同 | 不标非多态 | 若把 `vtables` 删空让 D 归零，等于伪造「非多态」，且会丢失 vptr 槽供渲染/派发链消费。 |

`binary_size` 前后：`gbChain1DNode=8`、`gbLightObj=216`（JSON 未改，`git diff -- data/annotations/structs` 仅他卡条目）。`check` 当前：`0 new errors + 19 frozen(advisory), 492 warnings — PASS`。

## 6. 建议的 D 修复（另开卡，不在本卡落地）

1. **A（最小）**：`check_d` 在枚举类时先跳过 `store.plan.is_excluded_class(cls)` 命中的外部域类；这些类的 vptr 由手写 SDK 头负责，D 不应对生成头下结论。风险：D 覆盖面缩小，需要 `check` 输出「skipped N 外部类」防静默。
2. **B（更准）**：`handwritten_vptr_verdict` 在 `<Cls>.h` 垫片内容为空/目标不存在时，回退到「所有 `include/**/*.h` 中含 `class <Cls>` 的声明」，识别 `virtual` 后返回 ok；并顺带修生成器：外部类不再写坏垫片（或写 `#include "gbengine/...h"`）。
3. 验证：`check` 的 `[D]` 由 2→0；对真实非多态类（有 vtables 无 vptr）仍报错；新增 2 条单测（外部类跳过/垫片回退），引用本 doc 的 `gbChain1DNode`/`gbLightObj` 作 fixture。

## 7. 复跑与边界

```bash
python3 pipeline/cli.py check | grep -A3 '\[D\] FAIL'
python3 pipeline/cli.py check | tail -3
grep -n "virtual ~gbChain1DNode" include/gbengine/gbChain.h
grep -n "virtual ~gbLightObj" include/gbengine/gbSceneGraph.h
```

- 只读事实来自 `data/status/_disasm_cache.txt`、`asm/pal3/function_identity.json`、`data/annotations/structs/gbChain1DNode.json`/`gbLightObj.json`、`include/gbengine/*.h`。
- 本卡未改注解、未跑 apply/export/codegen/probe/match；`data/annotations/structs/` 的其它 M 条目为并发卡在途。
- 缺口：若 QA 要求 `[D]` 真归零，须先由 check/header 卡落地 §6-A/B，再回归本卡。
