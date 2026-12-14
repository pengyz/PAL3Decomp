# #715 C 桶 5 条定谳：`COMPILER_PRODUCT` 是否正确 + 补体可行性

范围：`#712` C 桶 5 条（`0x00519310` / `0x00498820` / `0x005282E0` / `0x00442E10` / `0x004867F0`）。只读，写域仅本 doc；不跑管线、不改注解。

## 0 结论

| 项 | 结果 |
|---|---:|
| plan 现有条目 | 5/5 都是 `decision=exclude`、`reason=COMPILER_PRODUCT` |
| `asm/pal3/decomp` 命中 | **5/5 都是 0** |
| IDB/反汇编是否有体 | **5/5 有**，identity size 73/1104/474/76/1262 |
| 判 A（应补 decomp + 改 plan） | **3**：`0x519310`、`0x498820`、`0x5282E0` |
| 判 B（真无体、保持 exclude） | **0** |
| 判 C（体在别处/归属错，需重归属） | **2**：`0x442E10`、`0x4867F0` |

**`COMPILER_PRODUCT` 的 exclude 是否正确：5 条全部判错。** 没有一条符合“编译器生成最小体”（只调基类 ctor + 写 vptr，或空体）。这 5 条都有字段写入、常量初始化或函数调用，属于源码级 ctor/成员函数；把它们标成编译器产物是 plan 迁移时的误判。正确动作不是保持 exclude，而是补 canonical body 并把 plan 改成 `decompile`；其中 2 条还要先修 owner。

## 1 判据

**编译器生成 ctor 的最小形态**（本仓 MSVC6 实测）：
- 只 `call` 基类 ctor，然后 `mov [esi], offset vtable`，`ret`；无字段写、无分支、无额外 call。
- 或者完全空体（`ret` / 仅返回 this）。

**用户 ctor / 成员函数的形态**：
- 对 `this` 偏移写常量/零（成员初始化）；
- 调用本类 init/helper；
- 分支、循环、字符串/全局读写。

这 5 条逐条都不满足“最小形态”；见 §2 的指令片段。

## 2 逐条证据

### 2.1 `0x00519310`（plan: CCBUICtrl / COMPILER_PRODUCT）

- plan：`decision=exclude`、`reason=COMPILER_PRODUCT`、`provenance=structs.methods:CCBUICtrl#0x00519310`。
- decomp：0 命中。
- IDB：函数体存在，size **73**。
- PDB：无 `CCBUICtrl::CCBUICtrl` 同名符号（PAL3A 无此 ctor）。
- 反汇编（`data/status/_disasm_cache.txt`）：

```
519327: mov esi,ecx
51932d: call 0x43dcd0
51933c: mov DWORD PTR [esi],0x5704c8
519342: call 0x5193d0
519358: ret
```

- 判定：**A**。写 vptr 后又调用 `0x5193D0`；不是“只调基类+写 vptr”的最小编译器 ctor。补 canonical body + plan 改 `decompile`，预期消解 1 条（`??0CCBUICtrl`）。

### 2.2 `0x00498820`（plan: EquipUI / COMPILER_PRODUCT）

- plan：`exclude/COMPILER_PRODUCT`，provenance `structs.methods:EquipUI#0x00498820`。
- decomp：0。
- IDB：size **1104**。
- PDB：`??0EquipUI@@QAE@XZ` 在 PAL3A `0x00507824`（size1605），**不是本 VA**；本 VA 不能拿 PDB 同名符号证明是编译器产物。
- 反汇编：

```
49883e: call 0x43dcd0
49884f: mov DWORD PTR [esi+0x58],0x320
498845: lea ecx,[esi+0x294]
```

- 判定：**A**。有 `+0x58=0x320` 等成员初始化，size 1104；不是最小 ctor。补体 + plan 改 `decompile`，预期 1 条（`??0EquipUI`）。

### 2.3 `0x005282E0`（plan: JusticeBookUI / COMPILER_PRODUCT）

- plan：`exclude/COMPILER_PRODUCT`，provenance `structs.methods:JusticeBookUI#0x005282e0`。
- decomp：0。
- IDB：size **474**。
- PDB：`??0JusticeBookUI@@QAE@XZ` 在 PAL3A `0x005407B4`（size752），不是本 VA。
- 反汇编：

```
528300: call 0x43dcd0
528307: lea ecx,[esi+0x160]
```

- 判定：**A**。有 `lea this+0x160` 的成员/子对象初始化，size 474；不是最小 ctor。补体 + plan 改 `decompile`，预期 1 条（`??0JusticeBookUI`）。

### 2.4 `0x00442E10`（plan: CCBResultWindow / COMPILER_PRODUCT）

- plan：`exclude/COMPILER_PRODUCT`，provenance `structs.methods:CCBResultWindow#0x00442e10`。
- decomp：0。
- IDB：size **76**。
- PDB：无 `UIPanel`/`CCBResultWindow` ctor 落在本 VA；`CCBResultWindow` 的同名 ctor 不在本地址。
- 反汇编：

```
442e13: call 0x4422e0
442e1a: mov DWORD PTR [esi+0xa4],0x3f000000
442e24: mov DWORD PTR [esi+0x98],eax
442e2a: mov DWORD PTR [esi+0x9c],eax
442e30: mov DWORD PTR [esi+0xa0],eax
442e48: mov DWORD PTR [esi],0x56ae10
```

- 判定：**C**。owner 不是 plan 写的 `CCBResultWindow`：`0x4422E0` 是 `UIFrameContainer` ctor，本函数写 `0x56AE10`，是 `UIPanel` 的 ctor（`#687` 同址结论）。先把 plan provenance/owner 重归到 `UIPanel`，再补体并改 `decompile`，预期 1 条（`??0UIPanel`）。

### 2.5 `0x004867F0`（plan: RenderTarget / COMPILER_PRODUCT）

- plan：`exclude/COMPILER_PRODUCT`，provenance `structs.methods:RenderTarget#0x004867f0`。
- decomp：0。
- IDB：size **1262**。
- PDB：`RenderTarget::RenderTarget` 在 PAL3A `0x005C39B4`（size105），不是本 VA；本 VA 不是 PDB 的 RenderTarget ctor。
- 反汇编：

```
486810: call 0x43dcd0
486817: mov DWORD PTR [esi+0x58],0x320
```

- 判定：**C**。plan 的 owner `RenderTarget` 错：`#640` 已证 `0x4867F0` 是 7 槽类的 ctor（写 vtable、`new 0x56630`、被 EquipUI 存到 `+0x2AFBC`），不是 PDB 的 200B `RenderTarget` union。先重归属，再补体/改 `decompile`，预期 1 条（该 ctor 的 mangled 名）。

## 3 补体可行性

| VA | 补哪条 | 预期解消 |
|---|---|---:|
| 0x519310 | plan 改 `decompile`；从 IDB 导 canonical body 到 `asm/pal3/decomp` | 1 |
| 0x498820 | 同上 | 1 |
| 0x5282E0 | 同上 | 1 |
| 0x442E10 | 先改 plan owner→UIPanel，再 `decompile`+补体 | 1 |
| 0x4867F0 | 先重归属（7 槽类），再 `decompile`+补体 | 1 |

**不动的部分**：不直接改 `export_full.py` 的 skip 判定；`exclude` 只是 export 的 `skip_addrs` 输入。补体是 IDB→decomp 的数据动作；plan 只是放行意图。C 两条必须先修 owner，否则补出的体仍会挂在错类上。

## 4 复跑

```
python3 - <<'PY'
import json
rows=json.load(open('data/annotations/decompile_plan/entity_decisions.json'))
for va in ['0x00519310','0x00498820','0x005282e0','0x00442e10','0x004867f0']:
 r=[x for x in rows if x['va'].lower()==va][0]
 print(va,r['decision'],r['reason'],r['provenance'])
PY
find asm/pal3/decomp -iname '*_00519310.json' -o -iname '*_00498820.json' -o -iname '*_005282e0.json' -o -iname '*_00442e10.json' -o -iname '*_004867f0.json' | wc -l
python3 - <<'PY'
import json
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
for va in ['0x00519310','0x00498820','0x005282e0','0x00442e10','0x004867f0']:
 print(va,[r['size'] for r in rows if r['va'].lower()==va])
PY
```
