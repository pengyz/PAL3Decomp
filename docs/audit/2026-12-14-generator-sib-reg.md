# #733 生成器族落地（#730 工单）：tail_return_mismatch 负结果 + 最小复现

时间：2026-12-14 01:53–02:05。写域：`pipeline/gen/stages/`、`tests/`、本 doc。**未改任何生成器代码、未跑整树**（结论是负结果，按卡面「不成立的族给负结果并回退」交）。

## 1. 工单与候选

`data/status/partial_batch2_orders.json`（40 行、`fix_layer=='generator'` 33 行）中 `tail_return_mismatch` 4 行：

| # | 符号 | VA | 原侧 | 编译侧 |
|---|------|----|------|--------|
| 1 | `?Op_RoleFaceRoleEx@PalScript@@QAEHXZ` | 0x004365c0 | `pop ecx; ret` | `add esp,4; ret` |
| 2 | `?Op_RoleTurnFaceAEx@PalScript@@QAEHXZ` | 0x004365d0 | `pop ecx; ret` | `add esp,4; ret` |
| 3 | `?ResetAllData@CCBStage@@QAEXXZ` | 0x00504e30 | `pop edi; ret` | `or eax,-1; ret` |
| 4 | `?Update@CCBStageCam@@QAEHXZ` | 0x005054e0 | `mov al,1; ret` | `mov eax,1; ret` |

## 2. 最小复现（MSVC6 实编，固定 `/O2 /Ob2 /Oi /Ot /Oy`）

`zz_tr_tmp.cpp`（临时文件，已删）：
```cpp
extern "C" int Setup(int);
int  __fastcall fA(int* self) { return Setup(1); }
char __fastcall fB(int* self) { return (char)Setup(1); }
void __fastcall fC(int* self) { Setup(1); }
```
`tools/wine_cl.sh /c /O2 /Ob2 /Oi /Ot /Oy /nologo zz_tr_tmp.cpp` 后 `objdump -d`：

```
fA: call ...; add esp,0x4; ret      ; 返回 int
fB: call ...; add esp,0x4; ret      ; 返回 char
fC: call ...; pop ecx; ret          ; void，丢弃返回值
```

**判据**：`pop ecx`（或 `pop edi`）出现在 `call` 之后，是 MSVC 对「**调用结果被丢弃的 void 函数**」的参数清理形；只要函数带非 void 返回（即使调用方不使用），就是 `add esp,4`。所以 #1/#2 的原侧是 `void` 语义，而我们的生成侧是 `char/int` 返回。

## 3. 判定：不是生成器族可修

- #1/#2：decomp 原文 `char __thiscall PalScript::Op_RoleFaceRoleEx(PalScript *this) { return SetupPartyFormation(1); }`——Hex-Rays 把「丢弃返回值的尾调用」推成了 `char` 返回。要改只能改 **sig/return 类型**（annotation 层），不在 `pipeline/gen/stages/`。
- #3：原侧 `pop edi; ret` 同样说明 `void`；生成侧 `or eax,-1` 是 decomp 推了 `return -1`。同属 sig 层。
- #4：`mov al,1` vs `mov eax,1` 是 bool/char 与 int 的返回宽度（annotation type），文本层无法区分。
- 结论：4 条都属「解码/签名层」而非 codegen 文本族；在 1–2 个 generator 族内无可编码判据，**不动寄存器分配器、不硬凑**。

## 4. 门禁

未跑整树（无代码改动）：树保持 #731 提交后状态 `S2 231/231`、`check 0 new PASS`、L1 536（`/tmp/cg731k.log:324`、`/tmp/check731l.log:91`、`/tmp/match731k.log:268`）。本卡无 L1 增量，如实交 0。

## 5. 建议（另卡）

按「原函数尾部指令形」批量判定返回语义：`pop reg; ret`（且无 `mov al/eax` 赋值）⇒ void；`mov al,imm; ret` ⇒ 返回宽度 = 1 字节。可作为 annotation/decomp 后处理卡的判据，逐条以二进制字节为准。
