# #737 返回物化族工单：return 类型/尾截断逐条定谳

生成时间：2026-12-14T03:30:00+08:00。只读工单，不写 annotations、不跑 codegen/probe。

## 0. 人口与口径

- 当前 `data/status/s4_diff_detail.json` mtime `2026-12-14T03:01:34`，2712 行；**`return_note` 字段不存在**（`sum('return_note' in r for r in rows)=0`，命令见 §4）。因此不能按“非空 return_note”直接筛。
- 本卡取 **5 条**已有逐条返回尾证据的记录（`data/status/signature_tail_orders.json`，即 #736 的 5 条）；其中 4 条为返回物化/清栈/重复物化差异（codegen），1 条为尾截断（generator）；**0 条可判 return 类型错**。
- `#733` doc 写“4 行”，源 JSON 实为 5；本卡沿用 #736 修订后的 5 条，不重开人口。
- 结论只取三类：`return 类型错`、`返回物化差异（属 codegen）`、`尾截断（属 generator）`；只写工单，不落库。
- `compiled_len` 是截断到 `size` 后的长度，不能直接当“编译体总长”：#1 实际 11B 被截到 9、#3 实际 48B 被截到 45。
- mangled 尾 `D`/`H` 表示返回 char/int；本卡 5 条均不建议改 return 类型，避免改完整符号名。

## 1. 逐条总表

| # | 符号 | VA | n_diff | 原尾（返回寄存器） | 编译尾（返回寄存器） | 现有 return | 结论 | 建议 | 优先级 |
|---:|---|---|---:|---|---|---|---|---|---|
| 1 | `?Op_RoleFaceRoleEx@PalScript@@QAEDXZ` | `0x004365c0` | 2 | `59 c3  (pop ecx; ret)`（eax 保留被调函数 char 返回值） | `83 c4 04 c3  (add esp,4; ret)`（eax 同样保留） | char | 返回物化差异（属 codegen） | 保持 char；清栈指令差异 | P2 codegen |
| 2 | `?Op_RoleTurnFaceAEx@PalScript@@QAEDXZ` | `0x004365d0` | 2 | `59 c3  (pop ecx; ret)`（eax 保留被调函数 char 返回值） | `83 c4 04 c3  (add esp,4; ret)`（eax 同样保留） | char | 返回物化差异（属 codegen） | 保持 char；清栈指令差异 | P2 codegen |
| 3 | `?ResetAllData@CCBStage@@QAEHXZ` | `0x00504e30` | 2 | `5f c3  (pop edi; ret)`（原体偏移 36–38 已有 `83 c8 ff`） | `83 c8 ff 5f c3  (or eax,-1; pop edi; ret)`（尾部重复一份 `83 c8 ff`） | int | 返回物化差异（属 codegen） | 保持 int；去重复物化 | P2 codegen |
| 4 | `?Update@CCBStageCam@@QAEHXZ` | `0x005054e0` | 2 | `b0 01 c3  (mov al,1; ret)`（al（mov al,1）） | `b8 01 00 00 00 c3  (mov eax,1; ret)`（eax（mov eax,1）） | BOOL | 返回物化差异（属 codegen） | 保持 BOOL（mangled H，int ABI） | P2 codegen |
| 40 | `?CheckCurRV@PlayerAtt@@QAEXXZ` | `0x0043a690` | 4 | `59 c3  (pop ecx; ret)`（none（ret 前未写 eax/al/ax）） | `59 c3（compiled_len=32 < size=44，尾 12B 缺失）`（none（编译体短，尾部未生成）） | void | 尾截断（属 generator） | 保持 void | P3 generator |

## 2. 逐条证据

### 1. `?Op_RoleFaceRoleEx@PalScript@@QAEDXZ` @ `0x004365c0`

- 原尾：`59 c3  (pop ecx; ret)`；`59` 只清 `push 1` 的栈，eax 保留 `call` 的 char 返回值。
- 编译尾：`83 c4 04 c3  (add esp,4; ret)`；eax 同样保留；差异是清栈指令。
- 现有 `sig_model.return`：`char`。
- 结论：**返回物化差异（属 codegen）**；建议：保持 char，不改 return。
- 证据：0x4365c0 尾 `59 c3`；decomp 原文即 `char ... { return SetupPartyFormation(1); }`；编译实际 11B 被截到 9。

### 2. `?Op_RoleTurnFaceAEx@PalScript@@QAEDXZ` @ `0x004365d0`

- 原尾：`59 c3  (pop ecx; ret)`；`59` 只清 `push 1` 的栈，eax 保留 `call` 的 char 返回值。
- 编译尾：`83 c4 04 c3  (add esp,4; ret)`；eax 同样保留；差异是清栈指令。
- 现有 `sig_model.return`：`char`。
- 结论：**返回物化差异（属 codegen）**；建议：保持 char，不改 return。
- 证据：0x4365d0 尾 `59 c3`；decomp 与 #1 同形；编译实际 11B 被截到 9。

### 3. `?ResetAllData@CCBStage@@QAEHXZ` @ `0x00504e30`

- 原尾：`5f c3  (pop edi; ret)`；原体偏移 36–38 已有 `83 c8 ff (or eax,-1)`，不是无 eax 写。
- 编译尾：`83 c8 ff 5f c3`；在原体之后又追加一份 `83 c8 ff`，是重复返回物化。
- 现有 `sig_model.return`：`int`。
- 结论：**返回物化差异（属 codegen）**；建议：保持 int，去重复物化。
- 证据：0x504e30 原体 45B，编译实际 48B 被截到 45；尾部重复 `83 c8 ff`。

### 4. `?Update@CCBStageCam@@QAEHXZ` @ `0x005054e0`

- 原尾：`b0 01 c3  (mov al,1; ret)`；返回寄存器：al（mov al,1）。
- 编译尾：`b8 01 00 00 00 c3  (mov eax,1; ret)`；返回寄存器：eax（mov eax,1）。
- 现有 `sig_model.return`：`BOOL`。
- 结论：**返回物化差异（属 codegen）**；建议：保持 BOOL（mangled H，int ABI）。
- 证据：0x5054e0 原 `b0 01 c3`、编 `b8 01 00 00 00 c3`；1 字节写入 vs 4 字节写入；mangled `...QAEH...` 的返回是 int，只写 al 仍满足返回寄存器约定，不改签名。

### 40. `?CheckCurRV@PlayerAtt@@QAEXXZ` @ `0x0043a690`

- 原尾：`59 c3  (pop ecx; ret)`；返回寄存器：none（ret 前未写 eax/al/ax）。
- 编译尾：`59 c3（compiled_len=32 < size=44，尾 12B 缺失）`；返回寄存器：none（编译体短，尾部未生成）。
- 现有 `sig_model.return`：`void`。
- 结论：**尾截断（属 generator）**；建议：保持 void。
- 证据：0x43a690 size44/compiled_len32；PE 尾 `59 c3`；原尾前 `push 0x401800; call 0x553041; pop ecx; ret` 未生成；PlayerAtt.json 0x0043a690 return=void。

## 3. 按结论聚合与落地顺序

- `return 类型错`：**0** 条。
- `返回物化差异（属 codegen）`：**4** 条（#1/#2 清栈指令差异、#3 重复返回物化、#4 al/eax 宽度）。
- `尾截断（属 generator）`：**1** 条（#5）。`compiled_len=32 < size=44`，原尾 `push 0x401800; call 0x553041; pop ecx; ret` 未生成；需生成器/尾调用卡。
- 优先级：**P1 annotation 0 / P2 codegen 4 / P3 generator 1**。

## 4. 复跑与只读核验

```bash
python3 - <<'PY'
import json
d=json.load(open("data/status/s4_diff_detail.json"))
rows=[r for rs in d["units"].values() for r in rs]
print(len(rows), sum("return_note" in r for r in rows))
print(__import__("os").path.getmtime("data/status/s4_diff_detail.json"))
PY
```

- 预期：`2712 0`，mtime 对应 `2026-12-14T03:01:34`；`return_note` 字段确实不存在，人口取 #736 的 5 条。

```bash
git status --porcelain -- docs/audit/2026-12-14-return-family.md data/status/return_family_orders.json
```

- 本卡只新增这两个文件；不修改 annotations/pal3/src/pipeline，不跑 codegen/probe。
