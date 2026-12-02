# 两个未命名 vtable 的证名与建模结论（只读）

日期：2026-12-02
任务：#307（`tsk_01M8V2Y4YVHFV7QSHGFEN4`）
范围：只读。本文不改 `data/annotations/`、不改 `pipeline/`、不跑 codegen/probe/match。
对象：

- ① `0x00570A04`：ctor `0x0053C250`、完整 dtor `0x0053C2D0`、deleting dtor `0x0053C2B0`，内嵌两个 `CPK`。
- ② `0x0056ADF0`：156B 类（`push 0x9c`），7 槽，槽 0 `0x00442D50`、槽 5 `0x00442D20` deleting，结构上派生自 `UIFrameContainer`。

## 0. 结论先览

| 对象 | 有实例/调用点 | IDB UDT | PDB（PAL3A，仅参考） | RTTI | 证名结论 | 建模结论 |
|---|---|---|---|---|---|---|
| `0x00570A04` | **无活实例**：ctor 只被 `0x004044F5: jmp 0x53C250` 这个**自身无引用**的跳板指向；全二进制无其它引用 | 无同名/同尺寸（`0x1C0388`）UDT 对应该 vtable 的证据 | 仅 `CPK=0xE01BC`；无此匿名类 | 二进制内**没有任何 RTTI 类名字符串**（`grep -aob UIStaticCB/UIFrameContainer/UIStatic/UIStaticCB` 均 0 命中） | **不可命名** | **不登记为类**；登记为 free-standing vtable（1 槽），落本文 + 证据台账 |
| `0x0056ADF0` | 有：`CCBUI::Reset` 两次 `operator new(0x9C)` 后 `call 0x442D00`，存入 `m_pRoleStateGP[2]/[3]` | 156B 只有 `UIStaticCB`/`UIStaticFlip`；但二者基类为 `UIStatic`，与本表槽 1/2=`UIFrameContainer::Render/Update` **不一致** | `UIStaticCB=164`、`UIStaticFlip=164`（PAL3A 布局，差 8B，仅参考） | 无 RTTI | **不可命名**（现有 156B 名字槽位/基类对不上，禁止硬套） | **不登记为类**；登记为 free-standing vtable（7 槽），基类结构关系只写文档 |

> 一句话：两处都拿不到「IDB UDT / PDB / RTTI / 语义」四选一里的**可落地类名**；按命名铁律
> **不编类名、不挂到现有类**，改登记为 free-standing vtable，并给 `check_annotations` 一条防错挂规则草案。

## 1. `0x00570A04`：内嵌两个 CPK 的匿名本地类

### 1.1 vtable 原始内容（PE 文件偏移 = VA − 0x400000，直读 dword）

```
0x570A04: 0x0053C2B0 0x477FFF00 0x41400000 0x336C6150 ...
```

- 第 0 项 `0x0053C2B0` = deleting dtor（下文 §1.3）；第 1 项 `0x477FFF00` = float 65535.0，
  第 2 项 `0x41400000` = float 12.0，随后是 ASCII `Pal3Log.txt` 碎片 ⇒ **表长只有 1 槽**，
  后续不是槽位而是相邻只读数据。
- 表地址在二进制里只出现 2 次，都是**立即数写表**：
  - `0x53C28E`（ctor 内）`c7 06 04 0a 57 00  mov DWORD PTR [esi],0x570A04`
  - `0x53C2F0`（完整 dtor 内）同一条写表指令
  - 用 `struct.pack('<I',0x570A04)` 扫全文件只有 `0x53C28E`/`0x53C2F0`（即上面两条指令的立即数位置），
    **没有任何数据段指针引用**（无 COL/无二次表）。

### 1.2 ctor `0x0053C250`（现被 IDA 误名 `CPK::InitPackFiles`）

```
53c250: 6a ff              push 0xffffffff
53c252: 68 fc 8c 56 00     push 0x568cfc
53c257: 64 a1 00 00 00 00  mov eax,fs:0x0
53c25d: 50                 push eax
53c25e: 64 89 25 00 00 00 00 mov DWORD PTR fs:0x0,esp
53c265: 51                 push ecx
53c266: 53                 push ebx
53c267: 56                 push esi
53c268: 8b f1              mov esi,ecx
53c26a: 57                 push edi
53c26b: 8b 3d 28 a4 56 00  mov edi,DWORD PTR ds:0x56a428   ; IAT ??0CPK@
53c271: 89 74 24 0c        mov DWORD PTR [esp+0xc],esi
53c275: 8d 4e 10           lea ecx,[esi+0x10]
53c278: ff d7              call edi
53c27a: 33 db              xor ebx,ebx
53c27c: 8d 8e cc 01 0e 00  lea ecx,[esi+0xe01cc]
53c282: 89 5c 24 18        mov DWORD PTR [esp+0x18],ebx
53c286: ff d7              call edi
53c288: 8b 4c 24 10        mov ecx,DWORD PTR [esp+0x10]
53c28c: c7 06 04 0a 57 00  mov DWORD PTR [esi],0x570a04
53c292: 89 5e 0c           mov DWORD PTR [esi+0xc],ebx
53c295: 89 5e 04           mov DWORD PTR [esi+0x4],ebx
53c298: 89 5e 08           mov DWORD PTR [esi+0x8],ebx
53c29b: 8b c6              mov eax,esi
53c29d: 5f                 pop edi
53c29e: 5e                 pop esi
53c29f: 5b                 pop ebx
53c2a0: 64 89 0d 00 00 00 00 mov DWORD PTR fs:0x0,ecx
53c2a7: 83 c4 10           add esp,0x10
53c2aa: c3                 ret
```

判定：

- 两次 `call [0x56A428]`（IAT `??0CPK@`）作用在 `[esi+0x10]`、`[esi+0xE01CC]` ⇒ 类内**两个 CPK 成员**；
  `CPK` 的 DLL 侧尺寸为 `0xE01BC`（`data/annotations/structs/CPK.json` 的 `binary_size` 注释：
  `[W2 2026-11-25] sizeof(CPK)=0xE01BC DLL A 级确认`），且 `0x10 + 0xE01BC = 0xE01CC`，
  两个成员首尾相接，推出类尺寸 `0xE01CC + 0xE01BC = 0x1C0388`（1,835,912B）。
  （这与 `gbBinkVideo` 的 PDB 尺寸相同，但 `gbBinkVideo` 的 vtable 是 `0x570630`（ctor `0x5240F0`
  写表），ctor 里没有这两次 CPK 构造，**不能据此把本类叫 gbBinkVideo**。）
- `mov [esi],0x570A04` 是唯一 vptr 写入点，表只在本类 ctor/dtor 里出现。
- 全二进制对 `0x53C250` 的引用只有 `0x4044F5: jmp 0x53C250`；而 `0x4044F5` 本身
  （`struct.pack('<I',0x4044F5)` 全文件 0 命中）**没有任何指针引用**，也没有 call 进它 ⇒
  该 ctor 目前是**未被实例化的死代码**，不能凭「有 ctor」推断它在运行期有对象。

### 1.3 完整 dtor `0x0053C2D0` / deleting `0x0053C2B0`

```
53c2d0: 6a ff              push 0xffffffff
53c2d2: 68 2b 8d 56 00     push 0x568d2b
53c2d7: 64 a1 00 00 00 00  mov eax,fs:0x0
53c2de: 64 89 25 00 00 00 00 mov DWORD PTR fs:0x0,esp
53c2e6: 56                 push esi
53c2e7: 8b f1              mov esi,ecx
53c2ee: c7 06 04 0a 57 00  mov DWORD PTR [esi],0x570a04
53c2fc: e8 1f 01 00 00     call 0x53c420
53c301: 8b 3d 2c a4 56 00  mov edi,DWORD PTR ds:0x56a42c   ; IAT ??1CPK@
53c307: 8d 8e cc 01 0e 00  lea ecx,[esi+0xe01cc]
53c312: ff d7              call edi
53c314: 8d 4e 10           lea ecx,[esi+0x10]
53c317: ...                call edi（第二成员）
53c331: c3                 ret

53c2b0: 56                 push esi
53c2b1: 8b f1              mov esi,ecx
53c2b3: e8 18 00 00 00     call 0x53c2d0
53c2b8: f6 44 24 08 01     test BYTE PTR [esp+0x8],0x1
53c2bd: 74 09              je 0x53c2c8
53c2bf: 56                 push esi
53c2c0: e8 4b 5a 00 00     call 0x541d10            ; operator delete
53c2c8: 8b c6              mov eax,esi
53c2cb: c2 04 00           ret 0x4
```

判定：完整 dtor 写同一 vptr、释放两个 CPK 成员；deleting 形=完整形 + 条件 `operator delete` + `ret 4`。
表 0 槽放 deleting 形是 MSVC 单虚析构类的标准形态；**不是 CPK 的虚函数表**（`CPK` 在
`include/gbengine/gbVFileSystem.h:126` 无非虚析构之外的虚函数声明）。

### 1.4 与 CPK 的关系（#303 已落地的纠正）

`data/annotations/structs/CPK.json` 原先的 `vtables["0x570a04"]`、`methods["0x53c250"]`、
`methods["0x53c2b0"]` 均已按 #303 删除（`vtables=[]`）。理由：`0x53C250`/`0x53C2D0` 是
**这个匿名本地类**的 ctor/dtor，只是它们调用 IAT 的 CPK ctor/dtor 构造/释放两个成员；
`data/annotations/decompile_plan/entity_decisions.json:18434` 已有同一判断的 S2 回滚记录：
`0x53C2D0 体 call IAT ??1CPK = 跨 DLL 调成员类型析构非自身`。

## 2. `0x0056ADF0`：156B、7 槽、结构上派生自 `UIFrameContainer`

### 2.1 vtable 原始内容（直读 dword）

```
0x56ADF0: 0x00442D50 0x00442890 0x00442AD0 0x00442420 0x00445B90 0x00442D20 0x00445D10 0x41400000
```

7 槽 + 尾随 float 12.0（不是第 8 槽）。槽体（首两条指令）：

| 槽 | 地址 | 首指令 | 现有注解归属 |
|---|---|---|---|
| 0 | `0x00442D50` | `mov edx,[esp+4]; xor eax,eax`（`ShowClipped` 形：读写 `[ecx+0x98]` 计数、置 `[ecx+0x38]`、尾调 `0x445E70`、`ret 4`） | `UIPushButton::SetVisible`（A 级，67B，**与槽体不符，见 §2.4**） |
| 1 | `0x00442890` | `sub esp,0x74; push ebx` | `UIFrameContainer::Render`（568B） |
| 2 | `0x00442AD0` | `sub esp,8; push esi` | `UIFrameContainer::Update`（395B） |
| 3 | `0x00442420` | `push ebx; push esi` | `CCBPanelSlot::HideAll`（87B） |
| 4 | `0x00445B90` | `mov eax,[esp+4]; push esi` | `UIWnd::Create`（87B） |
| 5 | `0x00442D20` | `push esi; mov esi,ecx` | `UIFrameWnd::~UIFrameWnd` deleting（30B，**错归属**） |
| 6 | `0x00445D10` | `xor eax,eax; ret 0xc` | `UIWnd::OnMessage` |

### 2.2 ctor `0x00442D00` 与 dtor `0x00442D40`

```
442d00: 56                 push esi
442d01: 8b f1              mov esi,ecx
442d03: e8 d8 f5 ff ff     call 0x4422e0        ; UIFrameContainer ctor（写基表 0x56ADD0）
442d08: c7 06 f0 ad 56 00  mov DWORD PTR [esi],0x56ADF0
442d0e: c7 86 98 00 00 00 01 00 00 00 mov DWORD PTR [esi+0x98],1
442d18: 8b c6              mov eax,esi
442d1a: 5e                 pop esi
442d1b: c3                 ret

442d40: c7 01 f0 ad 56 00  mov DWORD PTR [ecx],0x56ADF0
442d46: e9 45 f6 ff ff     jmp 0x442390        ; UIFrameContainer 完整 dtor（136B）
```

- `0x442D20`（表槽 5）是 deleting 形：`call 0x442D40; test byte[esp+8],1; call 0x541D10; ret 4`，30B，无 adjustor。
- `0x442D40`（完整形）写同一 vptr 后**尾调**基类完整 dtor `0x442390` ⇒ 本类是 `UIFrameContainer`（152B）派生；
  自身只多 `[+0x98]` 一个 4B 字段（156B = 152 + 4），与 `UIStatic` 家族同尺寸。
- 表地址在二进制仅出现 2 次，都是上面的立即数写表；**无数据段指针**，无 RTTI。

### 2.3 使用点：`CCBUI::Reset` 两次 `new(0x9C)`

`0x5177D2`、`0x518001` 各一条 `push 0x9c`（156），随后 `call 0x442D00`，结果写入
`CCBUI::m_pRoleStateGP[2]/[3]`（`CCBUI.json` 的 `0x428: UIProgressBar *[4]`，[2]@+0x430、[3]@+0x434）。
⇒ 该匿名类在运行期**有 2 个实例**，且语义上是 CCBUI 的「角色状态 GP」容器窗。
> 注意：`m_pRoleStateGP` 现标注类型 `UIProgressBar *[4]` 与 `0x442D00` 的 156B 分配尺寸不符
> （`UIProgressBar` 是 244B，vtable `0x56AC20`），字段类型本身是另一个待修问题，本文只记录不越界改。

### 2.4 为什么不能叫 `UIStaticCB` / `UIStaticFlip` / 挂 `UIFrameWnd`

- IDB UDT 里 156B 只有 `UIStaticCB`、`UIStaticFlip`，但两者 bases=`UIStatic`（152B，vtable 空/无容器槽），
  本表槽 1/2 是 `UIFrameContainer::Render/Update`（568B/395B）——**基类实现与槽体对不上**。
- PDB（PAL3A）`UIStaticCB/UIStaticFlip` 都是 164B，比本类 156B 差 8B，且 PDB 只作参考，不能单独定名。
- `UIFrameContainer` 自己的表 `0x56ADD0` = `[0x445E70,0x442890,0x442AD0,0x442420,0x445B90,0x442370,0x445D10]`，
  与本表只差槽 0（`0x442D50` vs `0x445E70`）和槽 5（`0x442D20` vs `0x442370`）⇒ 是「派生类覆盖 ShowClipped + 自有 dtor」，
  不是 `UIFrameWnd`（`0x56ACB8`）也不是 `UIPushButton`（`0x56AD88`）。
- 二进制内**无任何 RTTI 类名字符串**，无法从 RTTI 得名。

### 2.5 当前标注面的错挂（只读记录，本卡不改）

`data/annotations/structs/UIFrameWnd.json` 现含：

```
"0x00442D20": { "name": "~UIFrameWnd", "flags": ["dtor","deleting"], ... }
"0x00442D40": { "name": "_UIFrameWnd_ovl_00442d40", "role": "complete_dtor", "product_of": "0x00442D20", ... }
```

`0x442D40` 的 `role=complete_dtor/product_of=0x442D20` 是 **#304 判定的 156B 未命名类**的析构对，
挂到 `UIFrameWnd` 就是 lead 反复禁止的「派生类表/方法挂基类」错归属（QA 在 #303 签收里也点名了）。
处置建议（需另开写卡）：

- 若本类最终登记为匿名/语义名类：把这两条迁到该类；
- 若不登记为类：删掉 `role/product_of` 与 `~UIFrameWnd` 名，只在本文/证据台账登记该 vtable 的 dtor 对；
- 不在本只读卡里动 `UIFrameWnd.json`。

## 3. 证名四选一核对表（逐通道给命令与结果）

| 通道 | 命令 | 结果 |
|---|---|---|
| IDB UDT | 遍历 `asm/pal3/ida_structs.json`，筛 `size==156` 或 `0x1C0388` | 156B：`UIStaticCB`、`UIStaticFlip`（基类不符）；`0x1C0388`：`gbBinkVideo`（表/ctor 不符）；**无匿名类条目** |
| PDB（参考） | `data/pdb/pdb_export.json` `classes` 筛 size | `UIStaticCB=164`、`UIStaticFlip=164`、`CPK=0xE01BC`、`gbBinkVideo=0x1C0388`；**无与两表对应的类** |
| RTTI | `grep -aob "UIStaticCB\|UIStaticFlip\|UIFrameContainer\|UIStatic" original/PAL3.exe` | **全 0 命中**（该二进制没有可用的 RTTI 类名字符串） |
| 语义推导 | `0x570A04`：ctor 两次 IAT CPK ctor + 两成员；`0x56ADF0`：CCBUI::Reset 存入 `m_pRoleStateGP[2]/[3]` | 只能推出「两个 CPK 的匿名持有类」「CCBUI 角色状态 GP 容器窗」这类**描述**，推不出唯一类名；按铁律**不命名** |

结论：两处都属于「四者皆无 ⇒ 不可命名」，处置按 §4。

## 4. 建模结论与防再错挂规则草案

### 4.1 建模结论

- **`0x00570A04`：不登记为类**。1 槽（deleting dtor）、无活实例、无类名证据；
  在本文登记 `{vtable:0x570A04, slots:[0x53C2B0], owner:"free-standing(anonymous CPK-pair holder)", ctor:0x53C250, dtor_complete:0x53C2D0}`，
  并在证据台账 `add` 一条（subject=`vtable_0x570A04`，authority=A，status=open）。
- **`0x0056ADF0`：不登记为类**。7 槽、结构上 `UIFrameContainer` 派生、有 2 个活实例但类名不可得；
  同样在本文件登记 `{vtable:0x56ADF0, slots:[…7], owner:"free-standing(anonymous UIFrameContainer-derived)", ctor:0x442D00, dtor_complete:0x442D40, dtor_deleting:0x442D20}`。
- 两处都**不写** `data/annotations/structs/*.json`，避免制造假类或把派生表挂到基类。

### 4.2 `check_annotations` 防错挂规则草案（只写规则，不实现）

1. **vtable 唯一归属 + 写表证据**：对每个 `vtables[].addr`，全仓只能有一个类 claim；
   claim 必须附「该类某个 ctor/dtor 的 `mov [reg], imm32` 立即数 = 表地址」的站点（VA + 字节），
   否则报 `new error: vtable 0x… 无 ctor/dtor 写表站点`。
2. **dtor 对同 vptr 校验**：`methods[X].role=="complete_dtor"` 时，`product_of=Y` 的 Y 必须是
   **同一类**的 deleting dtor，且 X、Y 的写表集合（vptr 立即数）必须有交集；无交集 ⇒
   `new error: complete_dtor/product_of 跨类（疑似把派生类析构对挂到基类）`。
3. **free-standing vtable 白名单**：无类 claim 的 vtable 必须出现在
   `data/status/free_standing_vtables.json`（VA/槽数/槽归属/证据），
   `check_annotations` 对未登记的孤立 vtable 只告警不阻断；已登记的禁止再被任何类 claim（重复即 error）。
4. **派生表挂基类检测**：若表 T 的槽 1..n−1 与基类表 B 的槽位大量相同、但槽 0/槽 dtor 不同，
   且 claim 类 = B 的类名，则报 `error: 疑似派生类表挂基类`（本卡 `0x56ADF0` 挂 `UIFrameWnd` 就是实例）。

## 5. 复跑命令（只读）

```bash
# 1) 两表原始 dword（PE 偏移 = VA - 0x400000）
python3 - <<'PY'
import struct
h=open('original/PAL3.exe','rb').read()
for va,n in [(0x570a04,4),(0x56adf0,8)]:
    print(hex(va),[hex(x) for x in struct.unpack_from('<%dI'%n,h,va-0x400000)])
PY

# 2) 表地址全文件引用（只应有 ctor/dtor 立即数）
python3 - <<'PY'
import struct
h=open('original/PAL3.exe','rb').read()
for va in (0x570a04,0x56adf0):
    pat=struct.pack('<I',va); print(hex(va),[hex(i+0x400000) for i in range(len(h)) if h.startswith(pat,i)])
PY

# 3) RTTI/字符串通道
grep -aob "UIStaticCB\|UIStaticFlip\|UIFrameContainer\|UIStatic" original/PAL3.exe | head

# 4) 当前 check 尾行（只读）
python3 pipeline/check_annotations.py 2>&1 | tail -3
```

本次实测尾行：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`；
另含 `[vtable] 改进: 168 → 142`（vtable 基线变动提示，非本卡写入）。

## 6. 缺口与后续

- `0x56ADF0`：还缺「谁 new 它、对象语义」的 IDA xref/工厂点（本卡只读，未开 IDB）；若后续拿到
  RTTI/PDB 新证据或工厂函数名，可按 §4.1 升格为类，届时再把 `UIFrameWnd.json` 的错挂迁走。
- `0x570A04`：ctor 是死代码这一结论基于「全文件无指针引用 + 唯一 jmp 跳板自身无引用」；
  若后续发现间接调用（函数指针表）需重开。
- PDB 数据来自 PAL3A，与 PAL3 有 8B 布局差，只能作「候选名」参考，不能单独定名。
- 本卡只读：未改 `data/annotations/`、`pipeline/`，未跑 codegen/probe/match。
