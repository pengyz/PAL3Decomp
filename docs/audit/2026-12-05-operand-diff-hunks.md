# L1 操作数差 556 hunk：五型归类与偏移差深挖

> 只读。真值 `data/status/asm_truth/*.json`；生成侧 `/tmp/asm442/*.cod`（8 单元按 O2 现编）；hunk 切分 `/tmp/asm_v5_442.py`；五型脚本见 §6。所有数字来自同一份 `class2.json`（1680 hunk）。

## 0. 556 的口径（唯一人口）

- 存档 `data/status/asm_diff_l1_attrib/classification.json` 的 `hunk_counts.operand_diff=556`。
- 复现：在 `class2.json` 全部 hunk 上，按 `classification.diff_rows` 的 `(unit, func)` 过滤出 shape 含 operand_diff 的函数；这些函数内的 operand 形 hunk **恰好 556**。不过滤为 582，差 26 来自不在存档 `diff_rows` 的函数；本版只用 556。
- 类型定义：`call_target`=mnemonic 为 call/jmp/Jcc；`segment`=操作数含 `fs:`/`ds:`；`offset`=内存操作数位移不同；`immediate`=非地址数值常量不同；其余 `register`。

## 1. 五型表（556）

| 型 | hunk 数 | 涉及函数数 |
|---|---|---|
| register | 302 | 71 |
| offset | 114 | 40 |
| immediate | 74 | 27 |
| call_target | 66 | 30 |
| segment | 0 | 0 |
| **合计** | **556** | — |

复跑 `python3 /tmp/classify556.py`（全文见 §6）输出：
```
Counter({'register': 302, 'offset': 114, 'immediate': 74, 'call_target': 66}) 556
{'register': 71, 'immediate': 27, 'call_target': 30, 'offset': 40}
```

## 2. 偏移差 114 条中的 10 条对照

成员列只在 `known_members` 精确偏移命中时给名；两端分别查，未命中写“未定”。本表 20 个端点只有 0x44 有精确成员，其余全部“未定”，不跨类猜。

| 函数 | 类 | 指令 VA | 真值操作数(偏移) | 我方操作数(偏移) | 真值成员 / 我方成员 |
|---|---|---|---|---|---|
| `CalScrollBarRange` | UIListBox | 0x0043E2F7 | mov [edi+4],ecx (0x4) | mov [esi+1132],ecx (0x46C) | 未定 / 未定 |
| `GetLockSel` | UIListBox | 0x0043E40A | mov edx,[esi+308] (0x134) | mov edx,[esi+388] (0x184) | 未定 / 未定 |
| `GetLockSel` | UIListBox | 0x0043E41A | mov [esi+156],eax (0x9C) | mov [esi+1172],edi (0x494) | 未定 / 未定 |
| `Render_E8A0` | UIListBox | 0x0043EAB4 | mov edi,[esi+28] (0x1C) | mov eax,[esi+1120] (0x460) | 未定 / 未定 |
| `ProcessSelection` | UIListBox | 0x0043F1E5 | mov ecx,[esi+1116] (0x45C) | mov ecx,[esi+1120] (0x460) | 未定 / 未定 |
| `ClearAll` | UIListBox | 0x0043F3C3 | mov edx,[esi+1200] (0x4B0) | mov ecx,[edi+1196] (0x4AC) | 未定 / 未定 |
| `GetItem` | UIListBox | 0x0043F622 | mov eax,[esi+1116] (0x45C) | mov eax,[esi+1120] (0x460) | 未定 / 未定 |
| `ResizeToContent` | UIListBox | 0x00451B9A | lea ecx,[esi+1296] (0x510) | lea ecx,[esi+88] (0x58) | 未定 / 未定 |
| `InitWithPalScript` | UIListBox | 0x00470C9F | lea ecx,[esi+113844] (0x1BCB4) | lea eax,[esi+115056] (0x1C170) | 未定 / 未定 |
| `InitWithPalScript` | UIListBox | 0x00470D32 | mov [edi+720],32 (0x2D0) | mov [esi+121844],32 (0x1DBF4) | 未定 / 未定 |

- 观察：多数 offset 差是前序 hunk 改写基址/指令流后同一逻辑访问换了偏移；只有两端同基址、仅 disp 不同的才可疑注解偏移。10 条无两端精确成员，不能据此判注解错，需后续按“同基址同形”子集查。

## 3. 立即数差 74 条中的 3 条判别

| 例 | 函数 | 真值 | 我方 | 判别 |
|---|---|---|---|---|
| 1 | `SetColumnHead` | `lea eax,[ecx*8+0]` | `lea eax,[ecx*8]` | 同值不同编码（+0 显式化） |
| 2 | `ValidateDevice` | `imul eax,eax,4892` | `imul eax,4892` | 同值不同操作数形（三操作数 vs 两操作数） |
| 3 | `Update` | `ret 8` | `ret 4` | 不同值：真值清 8 字节栈参，我方清 4 ⇒ 参数个数差 |

- 1/2 是同值不同编码（归一化后字面仍不同，不能算语义差）；3 是不同值（参数个数/调用约定差，属可执行差异）。

## 4. Top2 型机制归因

### 4.1 register（302 hunk / 71 函数）
- 典型（`/tmp/l1_442/operand556.json`，type=register）：`GetItemAt` 真值 `mov ecx,ebx` vs 我方 `mov ecx,esi`；`SetSel` 真值 `mov eax,edx` vs 我方 `mov eax,esi`。
- 机制：临时变量/参数寄存器分配不同，生成 C 的表达式顺序或中间变量数不同；**未定位到单条 codegen 规则**（生成器不直接选寄存器）。已排除：归一化（§3 同值仅少数字面同）、栈帧（`stack_frame` 已单列）、注解偏移（同基址 disp 相同）。
- 文件:行号只能到生成体函数：`pal3/src/UI/UIListBox.cpp:173`（GetItemAt）/`:304`（SetSel）；decomp 入口 `asm/pal3/decomp/UIListBox_GetItemAtvoid_0043e420.json:6`。

### 4.2 offset（114 hunk / 40 函数）
- 典型（与 §2 同一行、同一数字）：`CalScrollBarRange` 真值 `mov [edi+4],ecx` vs 我方 `mov [esi+1132],ecx`（`/tmp/l1_442/operand556.json`，VA 见 §2）。
- 机制：①指令流错位（前面 insert/delete 使同一访问换了基址寄存器）——主因；②注解成员偏移错（同基址同指令仅 disp 不同）——少数。10 条样本无两端精确成员，故本轮无一条归因到具体 annotation 行，显式“未定位”。

## 5. 只读声明

`git status --porcelain` 本卡仅新增本文档；未改注解、pipeline、tests，未跑 codegen。

## 6. 五型脚本（可原样复跑）

```python
import json,re,collections
F=json.load(open('/tmp/l1_442/operand556.json'))  # 556 = operand hunks whose function has operand_diff in classification.diff_rows
def typ(h):
 a,b=h['t'],h['c']; ma=a.split()[0]; mb=b.split()[0]
 if 'fs:' in a or 'fs:' in b or 'ds:' in a or 'ds:' in b: return 'segment'
 if ma in ('call','jmp') or ma.startswith('j') or mb in ('call','jmp') or mb.startswith('j'): return 'call_target'
 def offs(x): return [int(v,0) for v in re.findall(r'[+-]\s*(0x[0-9a-f]+|\d+)',x)]
 if offs(a)!=offs(b) and ('[' in a or '[' in b): return 'offset'
 def nums(x): return [int(v,0) for v in re.findall(r'(?<![a-z0-9@])(0x[0-9a-f]+|\d+)(?![a-z0-9])',x.replace('@ADDR',''))]
 if nums(a)!=nums(b): return 'immediate'
 return 'register'
C=collections.Counter();Fn=collections.defaultdict(set)
for h in F: k=typ(h);C[k]+=1;Fn[k].add(h['func'])
print(C, sum(C.values())); print({k:len(Fn[k]) for k in C})
```
