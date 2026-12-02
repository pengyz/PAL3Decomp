# 遗留符号四问定谳（0x56ADF0 / flt_DE4A00 / 0x44C070 / CPK 0x53c2d0）

范围：只读取证。写域仅本文件。

## 0. 结论汇总

| # | 对象 | 判定 | 可落地动作 |
|---|---|---|---|
| 1 | `0x56ADF0` vtable | 属于一个 **156 字节、派生自 `UIFrameContainer` 的未命名类**；首槽是 `ShowClipped` 覆盖（`0x442d50`），不是删除式 dtor；删除式 dtor 在第 5 槽（`+0x14`，`0x442d20`）；7 槽，表尾 `0x41400000`（12.0f）不是槽。与 `0x56AD20`/`0x56AD40` 不同族。 | 新增该类注解（基类 `UIFrameContainer`，`binary_size=156`），把 `0x442d00` ctor、`0x442d20/0x442d40` dtor、`0x442d50` ShowClipped 从 `UIPushButton`/`UIFrameWnd` 移入；类名走单独命名取证，不得沿用现有错名。 |
| 2 | `flt_DE4A00` | 全 exe **只有 2 条写、0 条读**：`0x47C560` 把 `.rdata` 常量 `0x56B86C=12.0f` 原样拷到 `0xDE4A04`；`0x47C580` 把同一常量加倍后写 `0xDE4A00`（运行时 24.0f）。两者是 `ObjectCamera` 的初始化器写入的独立 .bss 浮点全局，不属 `0x17AB584` 邻域。 | 暂不改名；补 `0x00DE4A04` 全局登记（`float`，写点 `0x47C565`）。命名至少需要一条读点（本 exe / gbengine 或存档/调试 UI 的消费点）。 |
| 3 | `0x44C070` | **不是函数入口，也不是全局初始化器**：它落在 `UIScenePanel::~UIScenePanel`（`0x44BE80`，667B）内部 `+0x1F0`，是指令 `mov BYTE PTR [esp+0x18],0x6; call 0x442390` 的中间地址（销毁 `+0x2A30` 处内嵌 `UIFrameContainer` 子对象）。`g_CCBCamControlData+0x334`（`0x17AB298`）全库 **0 写点**；现有 `globals.json` 的「被 0x44C070 初始化 +0x334 段」是把代码地址误当数据初始化器。 | 删除/改写 `globals.json` 该句（本卡只读，建议另开 annotation 卡）；`+0x2C4..+0x32C` 段实际写点是 `0x503CF0` 函数（CCBStage 方法）内的 `0x503D95..0x503F93` 序列。 |
| 4 | `CPK::0x0053C2D0` | **不折叠**。体不是裸 `ret`/单跳：SEH 开场 + 写 vptr `0x570A04` + `call 0x53C420` + 释放 `+0xE01CC/+0x10` 子对象（`??1strstreambuf` 形态的清理）后 `ret`。全库无第二个同址语义符号（`0x404515: jmp 0x53C2D0` 是跳转别名，不是独立符号）。旧 IDB 名 `??1strstreambuf@std@@UAE@XZ` 与体不符（体写 CPK 的 vptr），已由 `data/status/sot_cutover_preview_20261202.json:1413` 记为「IDB名亦错」。 | 在 `CPK.json` 补 `0x0053c2d0` 为 `~CPK` 完整形（`flags=["dtor"]`，`role="complete_dtor"`，`product_of="0x0053c2b0"`）；删除旧 `??1strstreambuf` 同名绑定。 |

## 1. `0x56ADF0` 的归属与槽边界

### 1.1 表内容（`.rdata` 原始 dword，PE 文件偏移 = VA − 0x400000）

命令：

```bash
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
def dw(va,n=14):
    return [hex(x) for x in struct.unpack_from('<%dI'%n,b,va-0x400000)]
for va in (0x56ad20,0x56ad40,0x56adf0):
    print(hex(va),dw(va))
EOF
```

输出（节选）：

```
0x56ad20 ['0x445e70', '0x43ddf0', '0x445c60', '0x43de40', '0x445b90', '0x43dcf0', '0x445d10', '0x41400000', ...]
0x56ad40 ['0x445e70', '0x43e8a0', '0x43ebe0', '0x43e520', '0x445b90', '0x43e100', '0x43e480', '0x43e1c0', '0x41400000', ...]
0x56adf0 ['0x442d50', '0x442890', '0x442ad0', '0x442420', '0x445b90', '0x442d20', '0x445d10', '0x41400000', '0x445e70', '0x442e90', ...]
```

- `0x56ADF0` 表长 **7 槽**：槽 0..6 依次 `0x442d50 / 0x442890 / 0x442ad0 / 0x442420 / 0x445b90 / 0x442d20 / 0x445d10`。
- 第 8 个 dword 是 `0x41400000` = `12.0f`，属下一个数据区，不是槽（不是代码地址）。
- `0x56AD20` 7 槽；`0x56AD40` 8 槽；两者表尾同样是 `12.0f`。

### 1.2 写表指令

命令：

```bash
sed -n "$(grep -n '442cf0:' data/status/_disasm_cache.txt | cut -d: -f1),+45p" data/status/_disasm_cache.txt
```

输出（节选）：

```
442d00: 56                push esi
442d01: 8b f1             mov  esi,ecx
442d03: e8 d8 f5 ff ff    call 0x4422e0
442d08: c7 06 f0 ad 56 00 mov  DWORD PTR [esi],0x56adf0
442d0e: c7 86 98 00 00 00 01 00 00 00  mov DWORD PTR [esi+0x98],0x1
442d18: 8b c6             mov  eax,esi
442d1a: 5e                pop  esi
442d1b: c3                ret
...
442d20: 56                push esi
442d21: 8b f1             mov  esi,ecx
442d23: e8 18 00 00 00    call 0x442d40
442d28: f6 44 24 08 01    test BYTE PTR [esp+0x8],0x1
442d2d: 74 09             je   0x442d38
442d2f: 56                push esi
442d30: e8 db ef 0f 00    call 0x541d10
442d35: 83 c4 04          add  esp,0x4
442d38: 8b c6             mov  eax,esi
442d3a: 5e                pop  esi
442d3b: c2 04 00          ret  0x4
...
442d40: c7 01 f0 ad 56 00 mov  DWORD PTR [ecx],0x56adf0
442d46: e9 45 f6 ff ff    jmp  0x442390
```

- `0x442D00` 是 **ctor**：先调 `0x4422E0`（`UIFrameContainer` 的 ctor，见下），再写 vptr `0x56ADF0`、置 `[esi+0x98]=1`。
- `0x442D20` 是删除式 dtor（`call 0x442D40` + `operator delete 0x541D10` + `ret 4`）。
- `0x442D40` 是完整形 dtor（写 vptr 后 `jmp 0x442390`，即 `UIFrameContainer` 完整 dtor）。

### 1.3 基类与对象尺寸

`0x4422E0` 是 `UIFrameContainer` 的 ctor：

```
4422e0: 51                push ecx
4422e1: 56                push esi
4422e2: 8b f1             mov  esi,ecx
4422e4: e8 b7 37 00 00    call 0x445aa0
...
442332: c7 06 d0 ad 56 00 mov  DWORD PTR [esi],0x56add0   ; UIFrameContainer vtable
...
```

`0x442D00` 调它后再写 `0x56ADF0`，说明 `0x56ADF0` 属于 **`UIFrameContainer` 的派生类**。

对象尺寸来自分配点（`CCBUI::Reset`，`0x5177B0`）的 `operator new`：

```
5177d2: 68 9c 00 00 00  push 0x9c        ; 156 字节
5177db: e8 5b bd 03 00  call 0x55353b    ; operator new
5177f8: e8 03 b5 f2 ff  call 0x442d00    ; 本类 ctor
517801: 68 9c 00 00 00  push 0x9c
517830: e8 cb b4 f2 ff  call 0x442d00
517839: 68 98 00 00 00  push 0x98        ; 152 字节 = UIFrameContainer
517868: e8 73 aa f2 ff  call 0x4422e0
```

命令：

```bash
sed -n '362260,362300p' data/status/_disasm_cache.txt
python3 - <<'EOF'
import json
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
for t in (0x5177b0,0x442d00):
    for r in rows:
        a=int(r['va'],16); s=r.get('size') or 0
        if a<=t<a+s: print(hex(t),r); break
EOF
```

结果：`0x5177B0` = `CCBUI::Reset`（`ann_class=CCBUI`，671B）。它先 new 0x9C 两次（本类 ctor 0x442D00），再 new 0x98 一次（`UIFrameContainer` ctor 0x4422E0）。

结论：本类 = **0x98 的 `UIFrameContainer` 增 4 字节（`+0x98` int）⇒ `binary_size=0x9C=156`**。

### 1.4 槽 0 与槽 5 的体形

槽 0 `0x442D50`：

```
442d50: 8b 54 24 04          mov  edx,DWORD PTR [esp+0x4]
442d54: 33 c0                xor  eax,eax
442d56: 3b d0                cmp  edx,eax
442d58: 8b 91 98 00 00 00    mov  edx,DWORD PTR [ecx+0x98]
442d5e: 74 03                je   0x442d63
442d60: 42                   inc  edx
442d61: eb 01                jmp  0x442d64
442d63: 4a                   dec  edx
442d64: 3b d0                cmp  edx,eax
442d66: 89 91 98 00 00 00    mov  DWORD PTR [ecx+0x98],edx
442d6c: 7e 13                jle  0x442d81
442d6e: c7 41 38 01 00 00 00 mov  DWORD PTR [ecx+0x38],0x1
442d75: 8b 41 38             mov  eax,DWORD PTR [ecx+0x38]
442d78: 50                   push eax
442d79: e8 f2 30 00 00       call 0x445e70      ; 基类 ShowClipped
442d7e: c2 04 00             ret  0x4
```

- 入参是 **int**（`[esp+4]`），按引用计数 `+0x98` 增减，再转调基类 `ShowClipped 0x445E70`。
- 这是 **`ShowClipped` 覆盖**，不是 `SetVisible`（后者是 `UIPushButton` 的槽 4 语义，体形不同）。

槽 5 `0x442D20` 是删除式 dtor（见 1.2），槽 6 `0x445D10` 是基类 `OnMessage`。

### 1.5 与 `0x56AD20` / `0x56AD40` 的关系

- `0x56AD20`：7 槽，槽 0=`0x445E70`（基类 ShowClipped，未覆盖），槽 1=`0x43DDF0`，槽 2=`0x445C60`，槽 3=`0x43DE40`，槽 5=`0x43DCF0`；是 `UIListBox` 族的表（`UIListBox.json` ctor 0x43DCD0 写此表）。
- `0x56AD40`：8 槽，槽 1=`0x43E8A0`，槽 2=`0x43EBE0`，槽 3=`0x43E520`，槽 5=`0x43E100`，槽 6=`0x43E480`，槽 7=`0x43E1C0`；是 UIListBox 族的第二张/扩展表，与 `0x56ADF0` 槽值不同。
- `0x56ADF0` 的槽 1..4、6 与 `UIFrameContainer` 的 `0x56ADD0` **完全相同**（`0x442890 / 0x442AD0 / 0x442420 / 0x445B90 / 0x445D10`），仅槽 0（`0x442D50` vs `0x445E70`）与槽 5（`0x442D20` vs `0x442370`）不同。

判定：`0x56ADF0` 是 **`UIFrameContainer` 家族内的一个派生类表**，不是 `0x56AD20/0x56AD40` 的同族表（后者属 UIListBox 家族）；也不是 `UIPushButton`（其表是 `0x56AD88`，8 槽，槽 1=`0x440F30`）。

### 1.6 当前注解归属（需纠正）

| 地址 | 现注解 | 现 owner | 实际 |
|---|---|---|---|
| `0x442D00` | `CtorWithFlag` | `UIPushButton` | 本类 ctor |
| `0x442D20` | `~UIFrameWnd`（deleting） | `UIFrameWnd` | 本类删除式 dtor |
| `0x442D40` | `_UIFrameWnd_ovl_00442d40` | `UIFrameWnd` | 本类完整形 dtor |
| `0x442D50` | `SetVisible` | `UIPushButton` | 本类 ShowClipped 覆盖 |

本类在 `UIPushButton`、`UIFrameWnd`、`UIFrameContainer`、`CCBPanelSlot` 的注解里被拆散；任何按注解名反推归属的做法都会得出错误结论。

### 1.7 可落地动作

1. 新增一个类注解（暂不命名，类名走命名取证）：`bases=[{"name":"UIFrameContainer","offset":0}]`，`binary_size=156`，`vtables=[{"addr":"0x56ADF0", ...7槽...}]`。
2. 将上表 4 个方法移入新类；`0x442D20` 标 `flags=["dtor","deleting"]`、`0x442D40` 标 `flags=["dtor"]`、`role` 分别为 `scalar_deleting_dtor`/`complete_dtor`，`product_of` 互相指向。
3. 类名证据缺口：IDB 无该 UDT（`ida_structs.json` 中 156B 类只有 `UIStaticCB/UIStaticFlip`，均派生 `UIStatic`）；PDB 无该记录；无 RTTI。语义线索仅 `CCBUI::Reset` 把它存入 `m_pRoleStateGP[2]/[3]`（`CCBUI.h:65` 当前标为 `UIProgressBar *`，与方法体不符，另卡处理）。

## 2. `flt_DE4A00` 语义

命令：

```bash
grep -in 'de4a00' data/status/_disasm_cache.txt
grep -in 'de4a04' data/status/_disasm_cache.txt
sed -n '158580,158610p' data/status/_disasm_cache.txt
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
print(hex(struct.unpack_from('<I',b,0x56b86c-0x400000)[0]),
      struct.unpack_from('<f',b,0x56b86c-0x400000)[0])
EOF
```

输出要点：

```
158606:  47c588:  d9 1d 00 4a de 00  fstp DWORD PTR ds:0xde4a00
158585:  47c565:  a3 04 4a de 00     mov  ds:0xde4a04,eax
0x41400000 12.0
```

初始化器体：

```
47c560: a1 6c b8 56 00  mov  eax,ds:0x56b86c   ; 12.0f
47c565: a3 04 4a de 00  mov  ds:0xde4a04,eax
47c56a: c3              ret
...
47c580: d9 05 6c b8 56 00  fld  DWORD PTR ds:0x56b86c
47c586: dc c0               fadd st,st
47c588: d9 1d 00 4a de 00  fstp DWORD PTR ds:0xde4a00
47c58e: c3                  ret
```

- `0xDE4A00`：**唯一写点** `0x47C588`，值 = `12.0f + 12.0f = 24.0f`（运行时）；**0 读点**。
- `0xDE4A04`：**唯一写点** `0x47C565`，值 = `12.0f`；**0 读点**。
- 两者在 `.bss`（VA 0xDE4A00 > 文件 raw 末），是运行时才有的全局。
- 与 `0x17AB584` 邻域无关：`0x17AB584` 是 `g_CCBCamControlData`（`0x17AAF64`，`0x620` 字节）的**下一个全局**，而 `0xDE4A00` 是独立 .bss 地址。

判定：`flt_DE4A00` 是 `ObjectCamera` 初始化器写入的**相机相关浮点全局（初值 12→24）**，本 exe 内无消费者，无法据现有证据给出唯一语义名。

命名候选（均未定谳）：
- `g_fltObjectCameraParamX2`：依据写点属 `ObjectCamera` 全局初始化器；但 `12→24` 的用途无读点支撑。
- `g_fltCameraDefaultValue`：仅当找到读点确认用于相机默认参数才成立。

要命名至少需要：①一条本 exe 或 `gbengine.dll` 的读点（`mov/fld [0xDE4A00]` 或经基址+offset 的读）；②该读点所在函数/结构体的语义（相机距离/默认参数/存档字段）。

动作：暂不改名；补 `0x00DE4A04` 全局登记（`float`，写点 `0x47C565`）；`0xDE4A00` 全局保持 `flt_` 地址后缀并附本条证据。

## 3. `0x44C070` 归属

命令：

```bash
grep -n '44c07\|44c06\|44c08' data/status/_disasm_cache.txt | head
python3 - <<'EOF'
import json
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
for t in (0x44c070,):
    for r in rows:
        a=int(r['va'],16); s=r.get('size') or 0
        if a<=t<a+s: print(r); break
EOF
grep -in '17ab298\|17ab29' data/status/_disasm_cache.txt
```

输出：

```
100984:  44c064: 8d 8e 30 2a 00 00  lea ecx,[esi+0x2a30]
100985:  44c06a: c6 44 24 18 06     mov BYTE PTR [esp+0x18],0x6
100986:  44c06f: e8 1c 63 ff ff     call 0x442390
100987:  44c074: 8d 8e 98 29 00 00  lea ecx,[esi+0x2998]
100988:  44c07a: c6 44 24 18 05     mov BYTE PTR [esp+0x18],0x5
100989:  44c07f: e8 0c 63 ff ff     call 0x442390
100990:  44c084: 8d 8e 00 29 00 00  lea ecx,[esi+0x2900]
100991:  44c08a: c6 44 24 18 04     mov BYTE PTR [esp+0x18],0x4
100992:  44c08f: e8 fc 62 ff ff     call 0x442390
```

- `0x44C070` 是上述序列的**中间地址**（`0x44C06F` 的 `call` 后一字节），不是函数入口；反汇编缓存中该地址没有行首标签。
- 包含它的函数：`0x44BE80`，`size=667`，`ann_class=UIScenePanel`，`ann_kind=complete_dtor`，mangled `??1UIScenePanel@@QAE@XZ`/`UAE@XZ`。
- 体形：对 `this+0x2A30 / +0x2998 / +0x2900` 处的内嵌 `UIFrameContainer` 子对象逐个 `lea ecx` + `call 0x442390`（UIFrameContainer 完整 dtor）。
- `0x17AB298`（`g_CCBCamControlData+0x334`）全库 **0 命中**；`+0x2C4..+0x32C`（`0x17AB228..0x17AB290`）的实际写点在 `0x503D95..0x503F93`，所属函数 `0x503CF0`（`ann_class=CCBStage`，93B）。

判定：`0x44C070` **不是成员方法、不是自由函数、不是全局初始化器**，而是 `UIScenePanel` 析构器体内的指令地址。`globals.json` 中「`g_CCBCamControlData+0x334` 被 0x44C070 初始化」是把**代码地址**误记为**数据初始化器**，且 `+0x334` 本身无写点。

动作：删除该句（另开 annotation 卡，本卡只读）；`+0x2C4..+0x32C` 段的写入归属改为 `0x503CF0` 函数（CCBStage 方法），`+0x334` 段保持未初始化/待查。

## 4. `CPK::0x0053C2D0` 是否 ICF 折叠

命令：

```bash
sed -n "$(grep -n '53c2d0:' data/status/_disasm_cache.txt | cut -d: -f1),+18p" data/status/_disasm_cache.txt
grep -rn '0x0053c2d0\|53c2d0' data/status/sot_cutover_preview_20261202.json
python3 - <<'EOF'
import json
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
print([r for r in rows if r['va'] in ('0x0053c2d0',)])
EOF
```

输出：

```
53c2d0: 6a ff                push 0xffffffff
53c2d2: 68 2b 8d 56 00       push 0x568d2b
53c2d7: 64 a1 00 00 00 00    mov  eax,fs:0x0
53c2dd: 50                   push eax
53c2de: 64 89 25 00 00 00 00 mov  DWORD PTR fs:0x0,esp
53c2e5: 51                   push ecx
53c2e6: 56                   push esi
53c2e7: 8b f1                mov  esi,ecx
53c2e9: 57                   push edi
53c2ea: 89 74 24 08          mov  DWORD PTR [esp+0x8],esi
53c2ee: c7 06 04 0a 57 00    mov  DWORD PTR [esi],0x570a04   ; CPK vtable
53c2f4: c7 44 24 14 01 00 00 00  mov DWORD PTR [esp+0x14],0x1
53c2fc: e8 1f 01 00 00       call 0x53c420
...
```

- 前 5 条不是 `ret`/单跳，而是 SEH 开场 + 写 CPK vptr 的实义析构体。
- 同址符号：`data/status/sot_cutover_preview_20261202.json:1413` 把该地址记为 `??1strstreambuf@std@@UAE@XZ` 且注明「IDB名亦错(strstreambuf亦非真身)」；`function_identity.json` **无该地址行**；`build/*.map` 无该地址符号；无第二个同址语义符号。
- `0x404515: e9 b6 7d 13 00  jmp 0x53c2d0` 是单跳别名（跳板），不是折叠的独立实现。

判定：**不折叠**。给前 5 条指令：`push -1 / push 0x568d2b / mov eax,fs:0 / push eax / mov fs:0,esp`。

动作：`CPK.json` 补 `0x0053c2d0` 为 `~CPK`（`flags=["dtor"]`，`role="complete_dtor"`，`product_of="0x0053c2b0"`）；同步删除 `??1strstreambuf` 的旧名绑定，并在 `0x0053c2b0` 的 `name_note` 保留「配对完整形 0x53c2d0」指针。

## 5. 复跑命令汇总

```bash
# 表内容
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
for va in (0x56ad20,0x56ad40,0x56adf0):
    print(hex(va),[hex(x) for x in struct.unpack_from('<14I',b,va-0x400000)])
EOF

# ctor/dtor 写表
sed -n "$(grep -n '442cf0:' data/status/_disasm_cache.txt | cut -d: -f1),+45p" data/status/_disasm_cache.txt

# 对象尺寸与调用者
sed -n '362260,362300p' data/status/_disasm_cache.txt

# 全局读写
grep -in 'de4a00\|de4a04' data/status/_disasm_cache.txt
sed -n '158580,158610p' data/status/_disasm_cache.txt

# 0x44C070 所在函数
python3 - <<'EOF'
import json
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
for r in rows:
    a=int(r['va'],16); s=r.get('size') or 0
    if a<=0x44c070<a+s: print(r)
EOF

# CPK dtor 体形与同址符号
sed -n "$(grep -n '53c2d0:' data/status/_disasm_cache.txt | cut -d: -f1),+18p" data/status/_disasm_cache.txt
grep -n '0x0053c2d0' data/status/sot_cutover_preview_20261202.json
```

## 6. 未覆盖/边界

- 本卡只读：没有改 `data/annotations/`、`pipeline/`、`include/`；上述「可落地动作」是给后续落地卡的清单。
- `0x56ADF0` 所属类的**类名**仍缺证据：IDB UDT / PDB / RTTI 三处都没有；只有 `CCBUI::Reset` 的使用上下文。命名需要另开取证卡，不建议按用途臆造。
- `flt_DE4A00` 的读点在本 exe 为 0；若在 `gbengine.dll` 或存档代码中无读点，则应视为写入后无人读取的初始化残留。
- `0x44C070` 的 `+0x334` 句已确认错误；`+0x2C4..+0x32C` 的字段级语义仍待 `0x503CF0` 函数的成员归属卡。
