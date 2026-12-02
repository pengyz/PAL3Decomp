# [D] FAIL 三类 vptr 首槽缺失：槽位定谳与补登清单（#297，只读取证）

生成时间：2026-12-02
范围：`python3 tools/codegen_invariants.py --check D` 当前报的 3 个类——
`CPK` / `gbChain1DNode` / `gbLightObj`。
本卡只做取证与落地字段清单：**未运行 codegen/probe/match，未改 pipeline / annotations**。

## 0. 判定摘要

| 类 | [D] 报的原因 | .rdata 表 | 首槽值 | 表长/末槽 | 判定 |
|---|---|---|---|---|---|
| `CPK` | 手写头无 virtual | `0x570A04` | `0x53C2B0`（deleting dtor 真函数） | 1 / 第 1 槽 | **首槽是真产物；注解 slots 不缺**；缺的是类声明 `virtual`（头模型） |
| `gbChain1DNode` | 手写头 bad（实为误报） | `0x56F3B8` | `0x4B7090`（deleting dtor 真函数） | 1 / 第 1 槽 | **真表真首槽**；[D] 误报（同名 shim 头挡住了真声明） |
| `gbLightObj` | 手写头 bad（实为误报） | `0x56AB34`（本类）/ `0x56AB28`（MI 基类子对象） | `0x423860`（deleting dtor 真函数）/ `0x42C6A0` | 3 / 第 3 槽；6 / 第 6 槽 | **两张真表、首槽都是真函数**；[D] 误报（同上） |

一句话：**三个类的 vtable 首槽（槽 0 位）都有真实函数，不存在“注解缺 slots”**。
`gbChain1DNode`/`gbLightObj` 的 [D] FAIL 是检查器查找面缺陷造成的误报；
`CPK` 是真实的“二进制多态、类声明不是多态”缺口。

## 1. [D] 检查器为什么把两个有 virtual 的类判成 bad

复跑：

```bash
python3 tools/codegen_invariants.py --check D
# [D] FAIL（根因前置）：注解有 vtables 但生成头 +0x0 不是 vptr 的类 **3 个**
#     CPK                      size=917948   (未找到生成头; 手写头 bad: include/pal3/gen/CPK.h)
#     gbChain1DNode            size=8        (未找到生成头; 手写头 bad: include/pal3/gen/gbChain1DNode.h)
#     gbLightObj               size=216      (未找到生成头; 手写头 bad: include/pal3/gen/gbLightObj.h)
```

查找函数是 `tools/codegen_invariants.py:55-83 handwritten_vptr_verdict()`：
先 `glob(include/**/<Cls>.h)`，**只有这个 glob 为空**才去扫 `include/**/*.h` 里的
`class|struct <Cls>` 声明。

而这三个类都有同名 shim 头，内容只有一行 include：

```text
include/pal3/gen/gbChain1DNode.h:3:#include "../../../pal3/src/Misc/gbChain1DNode.h"
include/pal3/gen/gbLightObj.h:3:#include "../../../pal3/src/Misc/gbLightObj.h"
include/pal3/gen/CPK.h:3:#include "../../../pal3/src/Misc/CPK.h"
```

同名 glob 命中 shim 后不再扫声明点，于是真正带 `virtual` 的声明根本没被读到：

```text
include/gbengine/gbChain.h:22:    GBAPI virtual ~gbChain1DNode();
include/gbengine/gbSceneGraph.h:102:    virtual ~gbLightObj(void);
include/gbengine/gbVFileSystem.h:126:class CPK {   ← 这个类里确实一个 virtual 都没有
```

补充：`include/gbengine_api.h` 同时有这三个类的第二份声明（CPK@152、gbChain1DNode@约 600 区域、
gbLightObj@763 带 `virtual ~gbLightObj`）。函数注释声称“多声明全遍历”，但遍历只发生在
**没有同名头**的分支，因此这份兜底对这三个类不生效。

结论（工具侧，另开卡）：`handwritten_vptr_verdict` 应把“全 include 声明点扫描”改为始终执行，
或在读取同名头时跳过纯 include shim。本卡不改工具。

## 2. CPK —— 真多态类，注解 slots 不缺，缺类声明的 virtual

### 2.1 表定位证据

- 写表指令（imm32 `04 0a 57 00` 全 .text 扫描，仅 2 处）：
  - `0x53C28E`（函数 `0x53C250` 内；注解名 InitPackFiles，体=写 vptr+清零+构造子对象）：`c7 06 04 0a 57 00  mov DWORD PTR [esi],0x570A04`
  - `0x53C2F0`（dtor `0x53C2D0` 内）：`c7 06 04 0a 57 00  mov DWORD PTR [esi],0x570A04`
- 完整 dtor 体（`0x53C2D0`）开头：
  ```
  53c2e7: 8b f1                    mov    esi,ecx
  53c2ee: c7 06 04 0a 57 00        mov    DWORD PTR [esi],0x570a04
  53c2f4: c7 44 24 14 01 00 00     mov    DWORD PTR [esp+0x14],0x1
  53c2fc: e8 1f 01 00 00           call   0x53c420
  ```
- `.rdata 0x570A04` 前 12 dword：
  `53c2b0, 477fff00, 41400000, 336c6150, 2e676f4c, 747874, 41400000, 41400000, 53d3d0, 53d5d0, 542102, 5420fc`
  - 第 0 槽 `0x53C2B0` 是代码段内的 deleting dtor；
  - 第 1 dword `0x477FFF00` = float 65535.0 ⇒ 表在此结束，**表长 1**。
- 首槽 `0x53C2B0` 体（30 字节标准删除式，调用完整 dtor）：
  ```
  53c2b0: 56                    push   esi
  53c2b1: 8b f1                 mov    esi,ecx
  53c2b3: e8 18 00 00 00        call   0x53c2d0        ; 完整 dtor
  53c2b8: f6 44 24 08 01        test   BYTE PTR [esp+0x8],0x1
  53c2bd: 74 09                 je     0x53c2c8
  53c2bf: 56                    push   esi
  53c2c0: e8 4b 5a 00 00        call   0x541d10        ; operator delete
  53c2ca: 5e                    pop    esi
  53c2cb: c2 04 00              ret    0x4
  ```
- 符号地址说明：`data/pdb/pdb_export.json` 的 `classes` 记录只有 `data_members/bases/size`，**无 vtable 符号项**（`data/pdb/pdb_export.json` 内 `??_7` 字符串 0 命中）；因此本卡用“写表指令原文 + `.rdata` 表地址 + 槽值”作为定位证据，不再编造 `?AV...@@` 符号名。
- 虚函数身份旁证：`asm/pal3/function_identity.json` 行 `0x0053c2b0`
  `mangled: ["??_GCPK@@UAEPAXI@Z"]`，名字里 `U` = virtual 析构产物。

### 2.2 注解现状与 D 判定的关系

```json
// data/annotations/structs/CPK.json
"vtables": [{"addr": "0x00570a04", "base": null,
             "slots": [{"addr": "0x0053c2b0", "name": "~CPK"}]}]
```

槽 0 地址与表内真值一致、表长也是 1 ⇒ **注解 slots 没有缺项**。
[D] 判 fail 的唯一原因是 `include/gbengine/gbVFileSystem.h:126 class CPK` 内没有 virtual，
头里 +0x0 发射成 `m_dwAllocGranularity`（实体字段）而不是按 `virtual` 隐式生成的 vfptr。

### 2.3 补登/落地字段清单（A 类，头模型）

| 落地对象 | 字段 | 现值 | 建议值 | 依据 |
|---|---|---|---|---|
| `include/gbengine/gbVFileSystem.h` `class CPK` | 增加声明 | 无析构声明 | `virtual ~CPK();`（与已有 `GBAPI ~CPK();` 合并成 `GBAPI virtual ~CPK();`） | 0x53C2D0 写 vptr；`??_GCPK@@UAEPAXI@Z` 含 U |
| `data/annotations/structs/CPK.json` | `vtables[0].addr` / `slots` | 0x00570A04 / [0x0053C2B0] | 保持（已真值） | 本卡 §2.1 |

**附带风险（本卡不落地，需另开布局卡）**：`0x53C250` 写 vptr 后清零的是
`[esi+4]`/`[esi+8]`/`[esi+0xc]`，并在 `[esi+0x10]`、`[esi+0xE01CC]` 构造子对象；
而注解把 `m_dwAllocGranularity` 放在 +0x0、`m_eMode` +0x4、`m_CPKHeader` +0x8。
两者相差一个 vptr 位。若确认是同一个类，则 `CPK.known_members` 需要整体 +4；
若 `0x570A04` 属于 PAL3 本地包装类、CPK 只是其成员，则 `vtables[0]` 应从 CPK 移到包装类。
本卡给出的是“CPK 名下这份注解 + 这个头”的槽位结论，布局归属留给布局卡定谳。

## 3. gbChain1DNode —— 真表真首槽；[D] 为 shim 误报

- 写表指令（imm32 `b8 f3 56 00` 仅 2 处）：
  ```
  4b7080: 8b c1                 mov    eax,ecx
  4b7082: c7 00 b8 f3 56 00     mov    DWORD PTR [eax],0x56f3b8   ; ctor
  4b7090: 56                    push   esi
  4b7091: 8b f1                 mov    esi,ecx
  4b7093: e8 18 00 00 00        call   0x4b70b0
  4b70b0: c7 01 b8 f3 56 00     mov    DWORD PTR [ecx],0x56f3b8   ; 完整 dtor
  4b70b6: c3                    ret
  ```
- `.rdata 0x56F3B8` 前 12 dword：
  `4b7090, 41400000, 4b7310, 4b7f70, 542102, 4b7f70, 4b73e0, 54211a, 542114, 54210e, 5420de, 5420d8`
  - 槽 0 = `0x4B7090` 真函数；槽 1 = float 12.0 ⇒ **表长 1**。
- 首槽体：`0x4B7090` = 30 字节删除式（`test [esp+8],1` → `call 0x541d10` → `ret 4`），
  调用的完整 dtor 是 `0x4B70B0`（写 vptr `0x56F3B8` 后 ret）。
- 注解现状：`vtables[0] = {"addr":"0x0056f3b8","slots":[{"addr":"0x004b7090","name":"Method"}]}`
  ——**地址和槽地址都是真值，没有缺 slots**；但名字/角色仍是占位：
  `methods["0x004b7090"].name = "Method"`、`name_note = "从 decomp 推断（_todo_4b7090）"`、
  `flags = null`、`role = null`（`_todo_` 形态违反命名铁律，属存量债）。
- [D] 误报原因见 §1：真声明 `include/gbengine/gbChain.h:22 virtual ~gbChain1DNode()` 被
  `include/pal3/gen/gbChain1DNode.h` shim 挡住。

补登字段清单（A 类，注解；**不是** [D] 的必要条件，是命名/角色债）：

| JSON 路径 | 字段 | 现值 | 建议值 |
|---|---|---|---|
| `gbChain1DNode.json` `methods["0x004b7090"]` | `name` | `Method` | `~gbChain1DNode`（删除式） |
| 同上 | `flags` | `null` | `["dtor","deleting"]` |
| 同上 | `role` | `null` | `scalar_deleting_dtor` |
| 同上 | `name_note` | `...（_todo_4b7090）` | 改为证据句：`0x4B70B0 写 vptr 0x56F3B8（完整 dtor），本体删式 30B` |
| `gbChain1DNode.json` `methods["0x004b70b0"]`（当前缺失） | 新增 | — | `name=~gbChain1DNode`、`flags=["dtor"]`、`role=complete_dtor`、`product_of=0x004b7090` |
| `gbChain1DNode.json` `vtables[0].slots[0].name` | `name` | `Method` | `~gbChain1DNode`（与 methods 槽名一致） |

## 4. gbLightObj —— 两张真表；[D] 为 shim 误报

- ctor 双写真值（`imm32 34 ab 56 00` / `28 ab 56 00` 各 2 处）：
  ```
  4237f3: c7 06 34 ab 56 00        mov DWORD PTR [esi],0x56ab34        ; 本类 vptr @+0
  4237fa: c7 46 08 28 ab 56 00     mov DWORD PTR [esi+0x8],0x56ab28    ; MI 基类子对象 vptr @+8
  4238a1: c7 06 34 ab 56 00        mov DWORD PTR [esi],0x56ab34
  4238a8: c7 46 08 28 ab 56 00     mov DWORD PTR [esi+0x8],0x56ab28
  ```
- `.rdata`：
  - `0x56AB34`: `423860, 42bee0, 4af760, 43480000, 42400000, ...`
    ⇒ 槽 0 `0x423860` 真函数，槽 3 起 float 200.0 ⇒ **表长 3**。
  - `0x56AB28`: `42c6a0, 42c6e0, 42c8d0, 423860, 42bee0, 4af760, 43480000, ...`
    ⇒ 槽 0 `0x42C6A0` 真函数，槽 6 起 float 200.0 ⇒ **表长 6**。
- 首槽体（本类表 `0x56AB34` 槽 0）`0x423860` = 30 字节删除式：
  `mov esi,ecx; call 0x423880; test [esp+8],1; call 0x541d10; ret 4`，
  完整 dtor `0x423880`；identity 行 `0x00423860` 为 `dtor,deleting` +
  `mangled ["??_GgbLightObj@@UAEPAXI@Z"]`，注解 methods 里已叫 `~gbLightObj`。
- 注解现状：`vtables[0]` external 占位（6 槽名表）、`vtables[1]` addr 0x0056AB28（6 槽）、
  `vtables[2]` addr 0x0056AB34（3 槽）——**两张真表的槽内容都已登记，不存在缺 slots**。
- [D] 误报原因同 §1：`include/gbengine/gbSceneGraph.h:102 virtual ~gbLightObj(void)` 被
  `include/pal3/gen/gbLightObj.h` shim 挡住。

观察（不属本卡结论，留给 base 表归属卡）：`0x56AB28` 是 ctor 写进 `[esi+8]` 的 **MI 基类子对象**
（`gbVolumeModifier`）vptr，而它当前挂在 gbLightObj 名下并复用 6 个 gbLightObj 槽名；
`0x56AB34` 才是 gbLightObj 自己的表（3 槽）。若要“补登”，应先确认基类表归属，
否则会把基类虚函数名继续套在本类槽上。

补登字段清单：**[D] 维度为空**（不需要为它补 slots/vptr）；唯一可做的是 §1 的工具修复，
以及上面的基类表归属另开卡。注解侧存量命名债：`methods["0x0042c6a0"].name = GetAABBox` 等
已与 SDK 头对齐，无需改；`0x004af760` 槽名空（`role` 无），但它是 `PalScriptWaitObj`/`Role`
共享地址，**不是 gbLightObj 缺失槽 0**，不能按 gbLightObj 补名。

## 5. 三类汇总（供后续落地卡引用）

| 类 | vtable 真址 | 表长 | slots 是否缺 | 首槽真函数 | 落地动作 |
|---|---|---|---|---|---|
| CPK | 0x00570A04 | 1 | 否 | 0x0053C2B0（deleting dtor） | 头加 `virtual ~CPK()`；布局另卡 |
| gbChain1DNode | 0x0056F3B8 | 1 | 否 | 0x004B7090（deleting dtor） | 清 `Method`/`_todo_`，补 name/flags/role + 完整 dtor 条目 |
| gbLightObj | 0x0056AB34（本类）+0x0056AB28（MI 基类） | 3 / 6 | 否 | 0x00423860 / 0x0042C6A0 | 无 slots 补登；修 [D] 查找面；基类表归属另卡 |

## 5.1 与已登记表的对照（回答“首槽 0 是产物还是注解缺 slots”）

- `CEffectSystem` 表 `0x56F824`：slot0=`0x4C5D50`（`_scalar_dtor_5D50`，8 槽）——删除式 dtor 占 slot0 是已登记常态。
- `CEffObj` 表 `0x56F62C`：slot0=`0x4C0620`（`slot_0`，delete-only dtor，15 槽）——同上。
- 本卡三类：`CPK` slot0=`0x53C2B0`、`gbChain1DNode` slot0=`0x4B7090`、`gbLightObj` 本类表 slot0=`0x423860`，与上述两张已登记表同形（30B 删除式、`test byte[esp+8],1` + `call 0x541D10`）。
- 三张表的 slot0 **都不是** `_purecall 0x55434F`、也**不是** 0；末槽同样不是 purecall：表长由紧随其后的首个非代码 dword（float 常量）判定，分别为 1 / 1 / 3 与 6。

## 6. 复跑命令

```bash
python3 tools/codegen_invariants.py --check D
python3 - <<'EOF'
import struct
d=open('original/PAL3.exe','rb').read()
for va in (0x570a04,0x56f3b8,0x56ab28,0x56ab34):
    print(hex(va), [hex(x) for x in struct.unpack_from('<8I', d, va-0x400000)])
EOF
head -5 include/pal3/gen/CPK.h include/pal3/gen/gbChain1DNode.h include/pal3/gen/gbLightObj.h
```
