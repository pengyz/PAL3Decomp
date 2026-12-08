# CCBSkillWindow bases 裁决：vtable 归属 vs 尺寸反推

- 日期：2026-12-08
- 任务：#562 `tsk_01M9971ZW5JSKWBPZPXD45`（只读）
- 结论：**(a) 有据——`bases` 应为 `UIListBox`**；当前注解 `UIFrameWnd` 无 ctor/dtor 证据。

## 1. 结论先行

| 项 | 判定 | 证据 |
|---|---|---|
| `bases` | **UIListBox** | ctor `0x51BBAD call 0x43DCD0`（UIListBox ctor），随后 `0x51BBBC` 才写本类表 `0x570570` |
| 当前 `UIFrameWnd` | 不成立 | ctor 未调用 `0x43BB70`（UIFrameWnd ctor）；vtable 7 槽只有 0/4 与 UIFrameWnd 相同 |
| `binary_size 1208` | **本卡不裁，但原推算不成立** | `0x51B894` 是 `mov ecx,[eax+0x488]`，而 `eax=[esi+0x20]`——是“指针成员的 +0x488”，不是 `this+0x488`。`+0x488` 不能推出 CCBSkillWindow 自身 ≥1160B；建议另开尺寸卡复核 1208 |
| 派生类 | 0 个 | `grep '"name": "CCBSkillWindow"'` 只命中自类；无任何类在 `bases` 中列它 |

按任务要求二选一：**选 (a)**。本卡只读，不修改 `CCBSkillWindow.json`；落地由后续写卡执行。

## 2. 两张 vtable 的 7 槽逐项对照

两张表都在 `.rdata`，均以 7 个代码指针槽为界；第 8 个 DWORD 是 `0x41400000`（float 12.0，表尾标记），槽 7 起属邻表，不能算本表。

| 槽 | UIListBox `0x56AD20` | CCBSkillWindow `0x570570` | 关系 |
|---|---|---|---|
| 0 | `0x00445E70` | `0x00445E70` | 相同（删除式/标量 dtor 族） |
| 1 | `0x0043DDF0` | `0x0043DDF0` | 相同（Render） |
| 2 | `0x00445C60` | `0x0051C1B0` | **覆盖**（Update） |
| 3 | `0x0043DE40` | `0x0051C110` | **覆盖**（HideAll） |
| 4 | `0x00445B90` | `0x00445B90` | 相同（Create） |
| 5 | `0x0043DCF0` | `0x0051BBE0` | **覆盖**（标量/删除式 dtor） |
| 6 | `0x00445D10` | `0x0051B860` | **覆盖**（OnMessage 包装，尾部 `call 0x445D10`） |

- 7 槽中 3 槽原址相同、4 槽被派生类覆盖，符合“派生类覆盖基类虚函数”的形态；不是两张无关表。
- 作为对照，`UIFrameWnd` 表 `0x56ACB8` 的 7 槽只有 0/4 相同；但仅凭 vtable 无法区分“UIListBox 派生”与“UIFrameWnd 派生”（覆盖会使槽值全变），**决定证据是 ctor/dtor 调用链**。

原始 dump 命令（只读，直接读 PE）：

```python
import sys, struct
sys.path.insert(0, 'tools'); import pe_probe as p
data, secs, ib = p.load_text()
for va in (0x56AD20, 0x570570):
    b, sec = p.read_at(data, secs, va, 32, ib)
    print(hex(va), sec, [hex(struct.unpack_from('<I', b, i*4)[0]) for i in range(7)])
# 0x56ad20 .rdata ['0x445e70','0x43ddf0','0x445c60','0x43de40','0x445b90','0x43dcf0','0x445d10']
# 0x570570 .rdata ['0x445e70','0x43ddf0','0x51c1b0','0x51c110','0x445b90','0x51bbe0','0x51b860']
```

## 3. 写表 ctor/dtor 机器码原文

### 3.1 ctor `0x51BB90`：先调 UIListBox ctor，再写本类表

```
51bb90: 6a ff                 push   0xffffffff
...
51bba7: 8b f1                 mov    esi,ecx
51bba9: 89 74 24 04           mov    DWORD PTR [esp+0x4],esi
51bbad: e8 1e 21 f2 ff        call   0x43dcd0        ; UIListBox ctor
51bbb2: 8b ce                 mov    ecx,esi
51bbb4: c7 44 24 10 00 00 00  mov    DWORD PTR [esp+0x10],0x0
51bbbb: 00
51bbbc: c7 06 70 05 57 00     mov    DWORD PTR [esi],0x570570  ; 覆盖为本类 vtable
51bbc2: e8 89 00 00 00        call   0x51bc50
```

`0x43DCD0` 是 `UIListBox` ctor：其 `0x43DCD8` 写 `mov DWORD PTR [esi],0x56AD20`（UIListBox 表）。**基类构造先于派生表写入**，这是 `bases=[UIListBox]` 的直接机器码证据。

### 3.2 complete dtor `0x51BC00`：先写本类表，再调 UIListBox dtor

```
51bc00: 6a ff                 push   0xffffffff
...
51bc17: 8b f1                 mov    esi,ecx
51bc19: 89 74 24 04           mov    DWORD PTR [esp+0x4],esi
51bc1d: c7 06 70 05 57 00     mov    DWORD PTR [esi],0x570570
51bc23: c7 44 24 10 00 00 00  mov    DWORD PTR [esp+0x10],0x0
51bc2a: 00
51bc2b: e8 20 00 00 00        call   0x51bc50
51bc30: 8b ce                 mov    ecx,esi
51bc32: c7 44 24 10 ff ff ff  mov    DWORD PTR [esp+0x10],0xffffffff
51bc39: ff
51bc3a: e8 d1 20 f2 ff        call   0x43dd10        ; UIListBox dtor
```

`0x43DD10` 是 UIListBox dtor 链入口（既有裁决 `UIListBox: 0x43DD10 存表→0x43DE40→0x445B40`）。complete dtor 在清理完自身成员后调用它，符合基类 dtor 的尾调形态。

### 3.3 deleting dtor `0x51BBE0`：调 complete dtor 后按 flag 释放

```
51bbe0: 56                    push   esi
51bbe1: 8b f1                 mov    esi,ecx
51bbe3: e8 18 00 00 00        call   0x51bc00        ; complete dtor
51bbe8: f6 44 24 08 01        test   BYTE PTR [esp+0x8],0x1
51bbed: 74 09                 je     0x51bbf8
51bbef: 56                    push   esi
51bbf0: e8 1b 61 02 00        call   0x541d10        ; operator delete
```

## 4. 基类边界之外的 this 写入（≥3 条）

UIListBox 的 `binary_size=72`（0x48）。CCBSkillWindow ctor 在写完基类表后，调用 `0x51BC50` 初始化自身成员，写入偏移从 `+0x48` 开始：

```
51bc50: 33 c0                 xor    eax,eax
51bc52: 89 41 48              mov    DWORD PTR [ecx+0x48],eax   ; 0x48 = 基类末尾（派生首成员）
51bc55: 89 41 4c              mov    DWORD PTR [ecx+0x4c],eax   ; 越界 +4
51bc58: 89 41 50              mov    DWORD PTR [ecx+0x50],eax   ; 越界 +8
51bc5b: 89 41 54              mov    DWORD PTR [ecx+0x54],eax
51bc5e: 89 41 58              mov    DWORD PTR [ecx+0x58],eax   ; 越界 +0x10
51bc61: 89 41 5c              mov    DWORD PTR [ecx+0x5c],eax
51bc64: 89 41 60              mov    DWORD PTR [ecx+0x60],eax
51bc67: 89 41 64              mov    DWORD PTR [ecx+0x64],eax   ; 越界 +0x1c
```

取 `+0x4c`、`+0x58`、`+0x64` 三条为越界证据：它们都在 UIListBox 的 0x48 字节之外，证明 CCBSkillWindow 确实在基类之后扩展了成员。这与“基类是 72B 的 UIListBox”一致，而不是把整个 1208B 都当基类。

## 5. 派生类 grep 原文

```text
$ grep -rn '"name": "CCBSkillWindow"' data/annotations/structs/*.json
data/annotations/structs/CCBSkillWindow.json:2:  "name": "CCBSkillWindow",
data/annotations/structs/CCBSkillWindow.json:179:   "name": "CCBSkillWindow",

$ grep -rn 'CCBSkillWindow' data/annotations/structs/*.json | grep -v 'structs/CCBSkillWindow.json'
data/annotations/structs/CCBParabolaWindow.json:244:   "base": "CCBSkillWindow",
data/annotations/structs/CCBUI.json:250:   "type": "CCBSkillWindow *"
```

- `bases` 中列 `CCBSkillWindow` 的类：**0 个**。
- `CCBParabolaWindow.json:244` 的 `"base": "CCBSkillWindow"` 位于 `vtables[]` 的 `base` 字段，是该表农场归属标注，不是类继承 `bases`；`CCBUI.json:250` 只是指针类型。
- 因此“有无派生类”不能作为反证；裁决只依据 ctor/dtor 与 vtable。

## 6. 尺寸反推为什么不成立（与本卡裁决的关系）

#560 的处方 5 用 `0x51B894` 的 `mov ecx,[eax+0x488]` 推“CCBSkillWindow 自身至少到 +0x488（1160B）”，进而落 `binary_size=1208`。但同一函数开头的取址是：

```
51b88d: 8b 46 20              mov    eax,DWORD PTR [esi+0x20]   ; eax = this->[+0x20] 指针成员
51b894: 8b 88 88 04 00 00     mov    ecx,DWORD PTR [eax+0x488]  ; 读的是 *eax + 0x488
51b89a: 8b 49 08              mov    ecx,DWORD PTR [ecx+0x8]
```

`0x488` 是 `[this+0x20]` 所指对象的成员偏移，**不是 CCBSkillWindow 自身偏移**。因此“size≥1160”的推导链断了；1208 这个数没有来自本类的直接证据。

本卡只裁 `bases`，不改 `binary_size`（写域也不允许）。建议后续尺寸卡：
1. 用 ctor `0x51BC50` 的写界（到 `+0x64`）先给下界 ≥0x68=104；
2. 查 `operator new` 调用点（若有）的实参尺寸；
3. 再决定 1208 是否保留。不要再用 `[this+0x20]+0x488` 当自身偏移证据。

## 7. 判据与命令清单

- vtable dump：`tools/pe_probe.py` 的 `load_text/read_at` 直接读 `original/PAL3.exe`，不占 IDB。
- ctor/dtor：`data/status/_disasm_cache.txt` 行 368397/368434（写表）与 51BBAD/51BC3A（调用）。
- 越界写：`_disasm_cache.txt` 51BC50–51BC67。
- 派生类：上方 grep 原文。
- 只读边界：本卡未跑 codegen/probe，未改任何 annotation；仅新增本 doc 与 `data/status/bases_adjudications.json` 一条。

## 8. 最终裁决

**（a）有据：`CCBSkillWindow.bases` 应为 `UIListBox`（当前 `UIFrameWnd` 无据）。**

- 支持：ctor 先调 `0x43DCD0`（UIListBox ctor）再写本类表；complete dtor 尾调 `0x43DD10`（UIListBox dtor）；7 槽 vtable 3 槽同址、4 槽覆盖；自身成员从基类末尾 `+0x48` 开始写。
- 限制：本卡不改注解；`binary_size=1208` 的原推导被本节第 6 条推翻，需另卡复核，不与 bases 裁决捆绑。
