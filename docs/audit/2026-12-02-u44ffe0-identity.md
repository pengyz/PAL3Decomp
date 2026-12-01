# 0x44FFE0 身份定谳：vtable 0x56B0B4、构造序列、尺寸双判据

- 日期：2026-11-30
- 卡：#174（零落地）
- 结论：**`0x44FFE0` 是 `UIGameOver` 的构造函数（232B），不是 `UISceneMap` 的构造者。** `vtable 0x56B0B4` 属于 `UIGameOver`，`UISceneMap.json` 把它记在自己名下是错的（与 #129 的 UIFrameWnd/UIListBox 换位同型）。`0x450DC0` 是另一个 1108B 类的构造函数（写 vtable `0x56B14C`）。

---

## 0. 已知 vs 未知（已核对 #128 原文）

| 已知 | 未知 |
|---|---|
| `docs/audit/2026-12-01-uiscenemap-ctor.md:8` 原文：**「UISceneMap 的真 ctor 是 `0x44FFE0`」**，理由是「工厂 `0x44F8D0` 的 case 15，`push 0xE8` 后 `call 0x44FFE0`」；同文 `:9` 的直证是 `0x450012 mov [esi],0x56B0B4`。**注意：该文给出的是「尺寸 232」，不是卡面所说的「约 1108B 的第三类」**——卡面措辞与原文不一致，以原文为准。 | ① `0x44FFE0` 到底属于哪个类（#128 称 UISceneMap，`2026-12-01-uiscenemap-design.md:45` 称 UIGameOver，两文冲突）；② `0x56B0B4` 的归属；③ 232 与 1108 谁是它。 |

---

## 1. 从「怎么被构造」入手

### 1.1 构造函数 `0x44FFE0` 前 40 条指令（原文）

```
44ffe0  push -1 / push 0x560998 / mov eax,fs:0 / push eax / mov fs:0,esp
44fff5  push ecx
44fff6  push esi
44fff7  mov esi,ecx
44fffd  call 0x43dcd0                     ; 基类 ctor
450002  lea ecx,[esi+0x4c]
45000d  call 0x4422e0                     ; +0x4c 子对象 ctor（UIStatic）
450012  mov DWORD PTR [esi],0x56b0b4      ; vptr
450018  mov DWORD PTR [esi+0x48],0         ; +0x48 指针清零
45001f  mov eax,ds:0x56a558
...
450042  mov DWORD PTR [esi+0x8],ecx
450054  ret
```

- 基类 `0x43dcd0` 即 UIFrameWnd 的 ctor（base_size 72 = 0x48）。
- 因此对象布局：`[0x00..0x47]` 基类、`+0x48` 指针（清零）、`+0x4C` 一个 UIStatic 子对象、其后到 0xE8。
- 体内最大写入偏移：`+0x4C`（`0x450002 lea ecx,[esi+0x4c]`）；另有 `+0x48` 清零、`+0x08` 存 SEH/临时值。

### 1.2 工厂 case 15 的完整序列

```
44f96d  push 0xe8                 ; 232
44f972  call 0x55353b             ; operator new
44f97e  test eax,eax
44f98c  call 0x44ffe0             ; ctor
44f991  mov esi,eax
44f99d  call 0x4500f0             ; 返回后立刻调用 0x4500F0
44f9a2  mov eax,esi
44f9b4  ret 4
```

`0x4500F0` 是 `UIGameOver::Create`（注解 `UIGameOver.json` methods：`0x004500f0 Create void`）。**分配 232B → 构造 → 立刻 `Create`** 是「构造 UIGameOver 并初始化」的完整序列。

---

## 2. vtable `0x56B0B4` 全槽与职责

从 PE `.rdata` 原样读出（`original/PAL3.exe`，7 槽，第 8 槽 `0x41400000` 是表尾哨兵）。每槽给函数体**首 8 条原文**（槽 3/6 函数体不足 8 条，全列并注明条数）：

**槽 0 `0x445E70`**（函数体首 8 条）
```
445e70: 8b 41 34              mov    eax,DWORD PTR [ecx+0x34]
445e73: 85 c0                 test   eax,eax
445e75: 74 1b                 je     0x445e92
445e77: 8b 44 24 04           mov    eax,DWORD PTR [esp+0x4]
445e7b: 8b 51 38              mov    edx,DWORD PTR [ecx+0x38]
445e7e: 3b d0                 cmp    edx,eax
445e80: 74 10                 je     0x445e92
445e82: 8b 11                 mov    edx,DWORD PTR [ecx]
445e84: 6a 00                 push   0x0
```
职责：删除/释放式入口（读基类 `+0x34/+0x38` 兄弟链）。

**槽 1 `0x450230`**（函数体首 8 条）
```
450230: 56                    push   esi
450231: 8b f1                 mov    esi,ecx
450233: 57                    push   edi
450234: d9 86 e4 00 00 00     fld    DWORD PTR [esi+0xe4]
45023a: d8 0d 50 ab 56 00     fmul   DWORD PTR ds:0x56ab50
450240: d8 15 3c a6 56 00     fcom   DWORD PTR ds:0x56a63c
450246: df e0                 fnstsw ax
450248: f6 c4 01              test   ah,0x1
```
职责：**Render**——读 `+0xE4` 的 float 计时器做淡出判断。

**槽 2 `0x4501A0`**（函数体首 8 条）
```
4501a0: a1 f4 c5 bf 00        mov    eax,ds:0xbfc5f4
4501a5: 56                    push   esi
4501a6: 8b f1                 mov    esi,ecx
4501a8: 83 f8 01              cmp    eax,0x1
4501ab: 8b 0d e8 c5 bf 00     mov    ecx,DWORD PTR ds:0xbfc5e8
4501b1: 75 0a                 jne    0x4501bd
4501b3: 8b d1                 mov    edx,ecx
4501b5: 83 e2 0f              and    edx,0xf
```
职责：**Update**——读全局帧计数/时间，推进动画状态。

**槽 3 `0x408BD0`**（**函数体共 1 条，全列**）
```
408bd0: c3                    ret
```
职责：空实现（占位回调）。

**槽 4 `0x445B90`**（函数体首 8 条）
```
445b90: 8b 44 24 04           mov    eax,DWORD PTR [esp+0x4]
445b94: 56                    push   esi
445b95: 8b f1                 mov    esi,ecx
445b97: 57                    push   edi
445b98: 8b 4c 24 10           mov    ecx,DWORD PTR [esp+0x10]
445b9c: 8d 7e 10              lea    edi,[esi+0x10]
445b9f: 89 46 0c              mov    DWORD PTR [esi+0xc],eax
445ba2: 8b 01                 mov    eax,DWORD PTR [ecx]
```
职责：设置 `+0x0C` 并把 `+0x10` 起的块按源对象转发（消息/属性设置）。

**槽 5 `0x450070`**（函数体首 8 条）
```
450070: 56                    push   esi
450071: 8b f1                 mov    esi,ecx
450073: e8 18 00 00 00        call   0x450090
450078: f6 44 24 08 01        test   BYTE PTR [esp+0x8],0x1
45007d: 74 09                 je     0x450088
45007f: 56                    push   esi
450080: e8 8b 1c 0f 00        call   0x541d10
450085: 83 c4 04              add    esp,0x4
```
职责：标量删除析构（`??_G` 形，调 `0x450090` 后按标志 `operator delete`）。

**槽 6 `0x445D10`**（**函数体共 2 条，全列**）
```
445d10: 33 c0                 xor    eax,eax
445d12: c2 0c 00              ret    0xc
```
职责：返回 0 的 3 参数查询。

**关键**：槽 1 读 `[esi+0xE4]` 的 float（`fmul` 计时），槽 2 读全局计时——这正是 `UIGameOver` 的「游戏结束界面按时间淡出/动画」职责；`UISceneMap` 是地图控件，没有 `+0xE4` 的 float 计时器（它的成员到 `+0x3F0 m_state`）。

---

## 3. 尺寸双判据

| 判据 | 命令/证据 | 结果 |
|---|---|---|
| ① 体内写入上界 | ctor `0x44FFE0..0x45006E` 内所有 `[esi+0xNN]` 写：`+0x08`、`+0x48`、`+0x4C`（最大 `0x4C`）；`+0x4C` 是 UIStatic 子对象，其 ctor `0x4422E0` 初始化到 `+0x4C+0x98=0xE4`；`+0xE4` 是 `m_fTime float`（vtable 槽 1 直读） | 对象至少 `0xE8=232` |
| ② 该类实例访问上界 | 扫描命令与命中见下 | `0xE4`（末字 `0xE8`） |

**判据②的扫描（可复跑）**：

```bash
# 1) 该类代码区（ctor + Create + 7 个槽 + dtor）：0x44FF9D..0x4507F0
python3 - <<'EOF'
import re
lo,hi=0x44ff9d,0x4507f0
for ln in open('data/status/_disasm_cache.txt',errors='ignore'):
    m=re.match(r'^\s*([0-9a-f]+):',ln)
    if m and lo<=int(m.group(1),16)<hi and re.search(r'\+0xe[48]\]',ln):
        print(ln.rstrip())
EOF
```
命中（`+0xE4` 共 **5** 条，`+0xE8` 共 **0** 条）：
```
450180: c7 86 e4 00 00 00 00  mov  DWORD PTR [esi+0xe4],0x0
4501f0: d9 86 e4 00 00 00     fld  DWORD PTR [esi+0xe4]
450213: d8 86 e4 00 00 00     fadd DWORD PTR [esi+0xe4]
45021e: d9 9e e4 00 00 00     fstp DWORD PTR [esi+0xe4]
450234: d9 86 e4 00 00 00     fld  DWORD PTR [esi+0xe4]
```
最高就是 `+0xE4`（4 字节 float），对象末尾 `0xE8`；`+0xE8` 及以上在本类代码区 **0 命中**。

```bash
# 2) 否定证据：全库 [reg+0xE8]（reg≠esp）命中 54 条，逐条属其它类（UISceneMap/UIListBox 等），
#    不在本类代码区；本类代码区内 0 条。
grep -cE '\[(eax|ebx|ecx|edx|esi|edi)\+0xe8\]' data/status/_disasm_cache.txt   # 54
```
说明：全库 54 条 `+0xE8` 访问是**不同类**的成员偏移，不能当作本类上界；本类「实例访问上界」按代码区扫描判定为 `0xE4`。

**两判据一致：232B。** 与 `UIGameOver.json binary_size=232`、成员 `0x48 m_pbktex`、`0x4c m_Blood UIStatic`、`0xe4 m_fTime float` **逐项吻合**（`0x4C+152=0xE4`，152 即当前 UIStatic 尺寸）。

---

## 4. 身份问题：它是不是 `UISceneMap` 的构造函数？

**不是。** 三条独立反证：

1. **布局**：`UISceneMap` 注解成员是 `m_probe UIButton@0x44`、`m_base UIStatic@0x19C`、`m_compass UIStaticEX@0x234`、`m_mapbk UIStaticFlex@0x2EC`、`m_icons UITextureArray@0x3AC`、`m_state int@0x3F0`——`0x44FFE0` 构造的对象在 `+0x4C` 之后就没有这些成员，且总长只有 `0xE8`。
2. **调用序列**：工厂 case 15 构造完立即调 `0x4500F0`，而 `0x4500F0` 在注解里是 `UIGameOver::Create`，不是 UISceneMap 的任何方法。
3. **vtable 槽**：槽 1 `0x450230` 读 `+0xE4` float，`UISceneMap` 无此成员；`UISceneMap` 的真实 vtable 是 `0x56B14C`（由 `0x450DC0` ctor 在 `0x450e59 mov [esi],0x56b14c` 写出）。

**它和 `0x450DC0` 的关系**：两个完全不同的类。`0x450DC0` 写 `0x56B14C`（1108B 那一类，`UIGameFrm` 的 `+0xF40` 槽），`0x44FFE0` 写 `0x56B0B4`（232B，`UIGameOver`）。**`UISceneMap.json` 的 `vtables[0].addr=0x56B0B4` 是错挂**，应归 `UIGameOver`；`UISceneMap` 的 vtable 应为 `0x56B14C`（或在身份未定时留空并记 B 级）。

---

## 5. 结论三态：可进注解（但需一张改名/换表小卡）

- 身份：`0x44FFE0 = UIGameOver::UIGameOver`（A 级：ctor 直证 + 工厂序列 + vtable 槽语义 + 尺寸闭合）。
- `0x56B0B4` 归 `UIGameOver`（A 级）。
- **零落地**：本卡只产文档与 JSON；最小下一步（建议新卡，写域 2 个 JSON）：
  1. `UIGameOver.json` 增加 `vtables:[{addr:"0x0056b0b4", base:"UIWnd", slots:[0x445e70,0x450230(Render),0x4501a0(Update),0x408bd0,0x445b90,0x450070(_scalar_dtor),0x445d10]}]`；
  2. `UISceneMap.json` 的 `vtables[0].addr` 由 `0x56B0B4` 改为 `0x56B14C`，并把槽按 `0x56B14C` 表重写（若身份仍未定，先置空+source 记 B 级，避免把 UIGameOver 的方法挂到 UISceneMap）。
- 门禁预期：纯换表不改尺寸/偏移，check 应保持 `0 new + 33 frozen`；`UIGameOver` 方法名已存在于 methods，不会新增符号。

---

## 6. 复跑命令

```bash
python3 - <<'EOF'
import re
lo,hi=0x44FFE0,0x4501A0
for ln in open('data/status/_disasm_cache.txt',errors='ignore'):
    m=re.match(r'^\s*([0-9a-f]+):',ln)
    if m and lo<=int(m.group(1),16)<hi: print(ln.rstrip())
EOF
grep -n "450012:\|450e59:" data/status/_disasm_cache.txt   # vptr 写入 0x56B0B4 / 0x56B14C
```

PE `.rdata` 读表：按 `0x56B0B4` 起连续读 8 个 dword，第 8 个为 `0x41400000` 哨兵（见 `data/status/u44ffe0_identity_20261202.json`）。
