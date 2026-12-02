# C7 自有槽无 methods 条目 8 条：定谳与可落地 JSON

日期：2026-12-03
任务：#311（只读；写域仅本文件）
结论一句话：8 条全部是**继承槽被误判为自有槽**，根因是三张表的属主类 `bases` 为空，C7 无法上溯到祖先表；其中 7 条补 `bases` 即消，`gbBinkVideo:0x00524970` 是 5 字节尾跳 thunk，补 `bases` 后仍需一条 thunk 条目（或接受 C7 残留 1 条）。

## 0. WARN 原文与计数

`python3 pipeline/cli.py check` 尾部（2026-12-03 本卡开工时）：

```text
FROZEN: CANON:C7:CCBPanelSlot:0x00445b90:own CCBPanelSlot 自有槽 slot0 addr=0x00445b90 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
FROZEN: CANON:C7:CCBPanelSlot:0x00445d10:own CCBPanelSlot 自有槽 slot0 addr=0x00445d10 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
FROZEN: CANON:C7:RenderTarget:0x00445b90:own RenderTarget 自有槽 slot0 addr=0x00445b90 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
FROZEN: CANON:C7:RenderTarget:0x00445e70:own RenderTarget 自有槽 slot0 addr=0x00445e70 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
FROZEN: CANON:C7:gbBinkVideo:0x0043de40:own gbBinkVideo 自有槽 slot0 addr=0x0043de40 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
FROZEN: CANON:C7:gbBinkVideo:0x00445b90:own gbBinkVideo 自有槽 slot0 addr=0x00445b90 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
FROZEN: CANON:C7:gbBinkVideo:0x00445e70:own gbBinkVideo 自有槽 slot0 addr=0x00445e70 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
FROZEN: CANON:C7:gbBinkVideo:0x00524970:own gbBinkVideo 自有槽 slot0 addr=0x00524970 但本类 methods 无条目(定义路由断链→C2039; 地址∉祖先表=自有)
0 new errors + 19 frozen(advisory), 110 warnings — PASS
```

C7 共 8 条。注意 WARN 里的 `slot0` 是**检查器打印的 vtable 序号**，不是槽序号；实际槽位见下表（`pipeline/check_annotations.py:1632-1634` 用的是 `vi`）。

## 1. 槽位表与写表站点（二进制直读）

| 类（注解） | vtable | 原表 8 dword（VA） | 本卡涉及的槽 |
|---|---|---|---|
| CCBPanelSlot | 0x0056AE2C | 0x445E70, 0x443200, 0x442FF0, 0x442420, **0x445B90**, 0x4431B0, **0x445D10**, 0x445E70 | slot4=0x445B90、slot6=0x445D10 |
| RenderTarget | 0x0056C590 | **0x445E70**, 0x48EB40, 0x48EF80, 0x43DE40, **0x445B90**, 0x486D00, 0x48F3A0, 0x3D4CCCCD | slot0=0x445E70、slot4=0x445B90 |
| gbBinkVideo | 0x00570630 | **0x445E70**, **0x524970**, 0x524980, **0x43DE40**, **0x445B90**, 0x524110, 0x5249A0, 0x00000000 | slot0=0x445E70、slot1=0x524970、slot3=0x43DE40、slot4=0x445B90 |

写表站点（指令原文来自 `data/status/_disasm_cache.txt`，行号为该文件行号）：

```text
89708:  443198: c7 06 2c ae 56 00   mov DWORD PTR [esi],0x56ae2c    ; CCBPanelSlot ctor 写表
89739:  4431d0: c7 01 2c ae 56 00   mov DWORD PTR [ecx],0x56ae2c    ; CCBPanelSlot dtor 写表
171254: 486c6f: c7 06 90 c5 56 00   mov DWORD PTR [esi],0x56c590    ; RenderTarget ctor 写表
378352: 5240f3: c7 06 30 06 57 00   mov DWORD PTR [esi],0x570630    ; gbBinkVideo ctor 写表
378389: 52414d: c7 06 30 06 57 00   mov DWORD PTR [esi],0x570630    ; gbBinkVideo dtor 写表
```

真值表 7 槽（第 8 dword 是表尾哨兵，不是槽）：

```text
0x56AE2C  [0x445E70,0x443200,0x442FF0,0x442420,0x445B90,0x4431B0,0x445D10,0x445E70]
0x56C590  [0x445E70,0x48EB40,0x48EF80,0x43DE40,0x445B90,0x486D00,0x48F3A0,0x3D4CCCCD(=0.05f)]
0x570630  [0x445E70,0x524970,0x524980,0x43DE40,0x445B90,0x524110,0x5249A0,0x00000000]
```

## 2. 逐条：体指令 + 槽归属 + 裁决

### 2.1 CCBPanelSlot:0x00445B90（slot4=UIWnd::Create）

体（`_disasm_cache.txt:93660`）前 12 条：

```text
445b90: 8b 44 24 04          mov eax,DWORD PTR [esp+0x4]
445b94: 56                   push esi
445b95: 8b f1                mov esi,ecx
445b97: 57                   push edi
445b98: 8b 4c 24 10          mov ecx,DWORD PTR [esp+0x10]
445b9c: 8d 7e 10             lea edi,[esi+0x10]
445b9f: 89 46 0c             mov DWORD PTR [esi+0xc],eax
445ba2: 8b 01                mov eax,DWORD PTR [ecx]
445ba4: 8b d7                mov edx,edi
445ba6: 89 02                mov DWORD PTR [edx],eax
445ba8: 8b 41 04             mov eax,DWORD PTR [ecx+0x4]
445bab: 89 42 04             mov DWORD PTR [edx+0x4],eax
...
445be4: c2 0c 00             ret 0xc      ; 3 个栈参
```

槽归属：`0x56AE2C` slot4；同一地址也是 `UIWnd` 表 `0x56AEC8` slot4（`UIWnd::Create`，IDA 名证据）和 `CCBResultWindow` 表 `0x56AE84` slot4。
裁决：**其实是祖先类的函数 → 错挂表**（不是 CCBPanelSlot 自有）。根因：`CCBPanelSlot.json` `bases=[]`，而 ctor `0x443190` 在 `0x443193` 调 `0x442E10`（CCBResultWindow ctor，IDA UDT 归属），再在 `0x443198` 写自己的表 ⇒ 真基类=CCBResultWindow。

### 2.2 CCBPanelSlot:0x00445D10（slot6=UIWnd::OnMessage）

体（`:93856`）：

```text
445d10: 33 c0    xor eax,eax
445d12: c2 0c 00 ret 0xc      ; 无操作，返回 0，3 个栈参
```

槽归属：`0x56AE2C` slot6；同一地址也是 `UIWnd` 表 `0x56AEC8` slot6、`CCBResultWindow` 表 `0x56AE84` slot6。
裁决：**祖先函数 → 错挂表**；同上，补 `bases` 即消。

### 2.3 RenderTarget:0x00445E70（slot0=UIWnd::ShowClipped）

体（`:94034`）前 12 条：

```text
445e70: 8b 41 34          mov eax,DWORD PTR [ecx+0x34]
445e73: 85 c0             test eax,eax
445e75: 74 1b             je 0x445e92
445e77: 8b 44 24 04       mov eax,DWORD PTR [esp+0x4]
445e7b: 8b 51 38          mov edx,DWORD PTR [ecx+0x38]
445e7e: 3b d0             cmp edx,eax
445e80: 74 10             je 0x445e92
445e82: 8b 11             mov edx,DWORD PTR [ecx]
445e84: 6a 00             push 0x0
445e86: 50                push eax
445e87: 68 e8 03 00 00    push 0x3e8
445e8c: 89 41 38          mov DWORD PTR [ecx+0x38],eax
445e8f: ff 52 18          call DWORD PTR [edx+0x18]
445e92: c2 04 00          ret 0x4      ; 1 个栈参
```

槽归属：`0x56C590` slot0；同一地址在 `UIListBox` 表 `0x56AD20` slot0 与 `UIWnd` 表 `0x56AEC8` slot0。
裁决：**祖先函数 → 错挂表**。根因：`RenderTarget.json` `bases=[]`（其 `vtables[0].base` 字段写的是 `UIWnd`，但结构检查只读 `bases`）。真基类证据：RenderTarget ctor 在 `0x486810` 调 `0x43DCD0`（UIListBox ctor），随后 `0x486C6F` 写本表 ⇒ 基类应为 UIListBox（间接继承 UIWnd）。

### 2.4 RenderTarget:0x00445B90（slot4=UIWnd::Create）

体同 2.1；槽=0x56C590 slot4；同一地址在 UIListBox/UIWnd 表 slot4。
裁决：**祖先函数 → 错挂表**；补 `bases: UIListBox` 后，UIListBox 表 slot4=0x445B90 命中祖先槽，C7 免检。

### 2.5 gbBinkVideo:0x00445E70（slot0=UIWnd::ShowClipped）

体同 2.3；槽=0x570630 slot0；同一地址在 UIListBox 表 slot0、UIWnd 表 slot0。
裁决：**祖先函数 → 错挂表**。根因：`gbBinkVideo.json` `bases` 为 null/空；真基类证据：ctor `0x523F30` 在 `0x523F50` 调 `0x43DCD0`（UIListBox ctor），随后 `0x5240F3` 写本表。

### 2.6 gbBinkVideo:0x00445B90（slot4=UIWnd::Create）

体同 2.1；槽=0x570630 slot4；UIListBox 表 slot4=0x445B90。
裁决：**祖先函数 → 错挂表**；补 `bases: UIListBox` 即消。

### 2.7 gbBinkVideo:0x0043DE40（slot3=UIListBox::HideAll）

体（`:82523`）前 12 条：

```text
43de40: 56                   push esi
43de41: 8b f1                mov esi,ecx
43de43: 8b 4e 44             mov ecx,DWORD PTR [esi+0x44]
43de46: 85 c9                test ecx,ecx
43de48: 74 0d                je 0x43de57
43de4a: ff 15 8c a5 56 00    call DWORD PTR ds:0x56a58c   ; 间接释放 +0x44
43de50: c7 46 44 00 00 00 00 mov DWORD PTR [esi+0x44],0x0
43de57: 8b ce                mov ecx,esi
43de59: e8 b2 7d 00 00       call 0x445c10                ; UIWnd::HideAll
43de5e: 5e                   pop esi
43de5f: c3                   ret
```

槽归属：`0x570630` slot3；同一地址是 `UIListBox` 表 `0x56AD20` slot3，IDA UDT 记为 `UIListBox::HideAll`（`override`）。
裁决：**祖先类覆写（UIListBox::HideAll） → 错挂表**；不是 gbBinkVideo 自有。补 `bases: UIListBox` 即消。

### 2.8 gbBinkVideo:0x00524970（slot1=Render 的尾跳 thunk）

体（`:378970`）：

```text
524970: e9 7b 94 f1 ff   jmp 0x43ddf0
524975: 90 ...（NOP 对齐）
```

目标 `0x43DDF0`（`:82489`）= UIListBox 表 slot1 的 Render，体尾 `43de39: c3 ret`（无栈参）。本地址自身没有 `ret`，只有一条 5 字节 `jmp`。
槽归属：`0x570630` slot1；IDA UDT 把它记成 `CCBRoleState::Render`（`override`），与体不符（目标仍是 UIListBox::Render），属于 IDA 侧错误归属，不作为槽依据。
裁决：**共享桩/thunk（不是独立 Render 实现） → 不该当自有算法条目**。但它也不在 UIListBox 祖先表（祖先表 slot1=0x43DDF0，不是 0x524970），所以只补 `bases` 时 C7 仍会保留这 1 条。二选一：
- 最小改动：只补 `bases`，接受 C7 残留 1 条（8→1）；
- 清零：补一条 **thunk 条目**（`methods["0x00524970"]`，name 沿用槽名 `Render`，`sig_model` 按目标 RET：`void __thiscall()`），C7 8→0；需在落地卡里跑一次 codegen 验证不会额外发射实体（thunk 条目只补定义路由）。

## 3. 可粘贴 JSON 片段（含落地前置；未重排成员前只能作 C7 诊断豁免）

### 3.0 三份片段共同的落地前置：`bases` 与 `known_members` 必须同步 rebase

以下是**不能跳过**的前置条件。三个属主类的第一个自有成员偏移都小于要加的基类尺寸：

| 类 | binary_size | 首个成员 | 拟加基类 | base_size | 落在基类区间内的成员数 |
|---|---|---|---|---|---|
| CCBPanelSlot | 476 | `m_nDimH@0x4` | CCBResultWindow（候选，见 3.1） | 180 | 20 / 20 |
| RenderTarget | 200 | `m_iMode@0x0` | UIListBox | 72 | 39 / 39 |
| gbBinkVideo | 1835912 | `m_pos@0x4` | UIListBox | 72 | 4 / 4 |

`pipeline/gen/stages/emit_headers.py:2805-2874` 以 `base_size` 作为成员起始偏移 `start_off`；成员 `off < start_off` 时只告警、不跳过（`:2996-2999`）——即成员仍按源码顺序落在基类之后，但注释仍写原偏移。**所以“只补 bases”会产出注释偏移与实际布局不一致的头文件，不能直接粘。**

落地顺序（每条）：

1. 先确认基类关系（本 doc §2 已给 ctor 调用与同址槽证据；若与现存 `bases_note` 冲突，先解决冲突，见 3.1–3.3 的“冲突”段）。
2. **重排 `known_members`**：落在 `[0, base_size)` 的成员，若确属基类字段，从本类 `known_members` 删除（不得平移偏移）；若确属本类字段，则该 `bases` 判定不成立，回退到诊断豁免。
3. 重排后再粘 §3.1–3.3 的 `bases` 片段，然后跑一次 codegen，用 `tree_sha` 与二进制尺寸核对（§4）。

在这三步完成前，§3 的片段**只能作为 C7 诊断豁免**（证明“这是继承槽”），不是可直接上线的补丁。

### 3.1 CCBPanelSlot（`data/annotations/structs/CCBPanelSlot.json`）

**落地前置**：本类 20 个成员全部 < CCBResultWindow 的 180B，必须先按 3.0 第 2 步归位；否则不能粘下面片段。

**基类名证据强度**：`CCBPanelSlot.json` 的 `bases_note`（真链20261117）写的是「CCBPanelSlot:中间类(表0x56AE10, ctor 0x442E10, 身份未定谳):UIFrameContainer:UIWnd(ctor链0x443190→0x442E10→0x4422E0→0x445AA0全实证); bases重建待中间类建档」。即：
- 继承链本身是 A 级（ctor 链全实证）；
- 中间类的**名字未定谳**，本 doc 用 `CCBResultWindow` 只是 IDA UDT 对 `0x442E10` 的归属名（IDA 把该 ctor 记在 CCBResultWindow 名下），不是命名定谳。
- 若落地卡先给中间类建档命名，应把片段里的 `CCBResultWindow` 换成中间类名；C7 上溯只要求祖先类 JSON 的 vtables 含 slot4/slot6=0x445B90/0x445D10（CCBResultWindow 表 0x56AE84 满足）。

把现有 `"bases": []` 改为：

```json
"bases": [
  {
    "name": "CCBResultWindow",
    "offset": 0
  }
]
```

依据：ctor `0x443190` → `0x443193 call 0x442E10`（CCBResultWindow ctor），`0x443198` 写本类表；CCBResultWindow 表 `0x56AE84` slot4/slot6 已含 0x445B90/0x445D10。

### 3.2 RenderTarget（`data/annotations/structs/RenderTarget.json`）

**落地前置**：本类 39 个成员全部 < UIListBox 的 72B，必须先按 3.0 第 2 步归位；否则不能粘下面片段。

**与现存 `bases_note` 的冲突（必须先解决）**：`RenderTarget.json` 当前 `bases_note` 写「基声明摘除20261116(置信HIGH~92%): ①+0起=RenderTarget专属字段…③无ctor条目(Init模式)且~RenderTarget(0x4bdac0)直调无UIWnd dtor族…④vtable槽值共享=ICF折叠旁系」。但本卡复核到：
- ctor 在 `0x486810` 调 `0x43DCD0` 时 **ecx 就是对象 this**：前序 `486809: 8b f1 mov esi,ecx`、`48680c: 89 74 24 10 mov [esp+0x10],esi`，中间没有改写 ecx；`0x43DCD0` 是 UIListBox ctor（首条即写 `[esi]=0x56AD20`）。这是**基类构造**形态，不是 ICF 旁系、也不是内嵌成员（内嵌成员会 `lea ecx,[esi+off]`）。
- 因此 `bases_note` 与机器码冲突；本 doc 的 `bases: UIListBox` 是**按机器码的候选**，落地前必须先改/撤该 note，或给出 ecx 非 this 的反证。
- 若最终不承认基类关系，则 0x445E70/0x445B90 的裁决退回「共享槽/错挂表，诊断豁免」，C7 不通过 bases 消。

把 `"bases": []` 改为：

```json
"bases": [
  {
    "name": "UIListBox",
    "offset": 0
  }
]
```

依据：ctor `0x486810 call 0x43DCD0`（UIListBox ctor），`0x486C6F` 写本类表；UIListBox 表 `0x56AD20` slot0/slot4 已含 0x445E70/0x445B90。

### 3.3 gbBinkVideo（`data/annotations/structs/gbBinkVideo.json`）

**落地前置**：本类 4 个成员（`m_pos@0x4`、`m_hBink@0xc`、`m_Cpk@0x10`、`m_Cpk2@0xe01cc`）中有 3 个 < UIListBox 的 72B，必须先按 3.0 第 2 步归位；否则不能粘下面片段。

**基类关系证据**：ctor `0x523F30` 在 `0x523F50` 调 `0x43DCD0` 时 ecx=this（前序 `523F49: 8b f1 mov esi,ecx`、`523F4c: 89 74 24 10 mov [esp+0x10],esi`，无改 ecx）⇒ UIListBox 基类构造；随后 `0x5240F3` 写本类表。现有 `known_members` 的 `m_pos@0x4` 等与 72B 基类冲突，属于待归位成员，不是否定基类关系的证据。

`bases` 改为：

```json
"bases": [
  {
    "name": "UIListBox",
    "offset": 0
  }
]
```

依据：ctor `0x523F30` → `0x523F50 call 0x43DCD0`（UIListBox ctor），`0x5240F3` 写本类表；UIListBox 表 slot0/slot3/slot4 已含 0x445E70/0x43DE40/0x445B90。

若选择“C7 清零”，再在 `methods` 增加：

```json
"0x00524970": {
  "name": "Render",
  "source": "尾跳 thunk 证据：524970: e9 7b 94 f1 ff jmp 0x43DDF0（UIListBox 表 slot1 Render；目标体 43de39: c3 ret）；槽位=gbBinkVideo 表 0x570630 slot1。IDA UDT 记 CCBRoleState::Render 与体不符，不作为归属依据。",
  "evidence_level": "A",
  "sig_model": {
    "return": "void",
    "cc": "thiscall",
    "params": [],
    "varargs": false,
    "pending": false
  },
  "name_note": "thunk 条目只为 C7 定义路由；不是独立算法实现"
}
```

## 4. 预期 check 变化（必须先完成 §3.0 的 bases+成员重排）

只补 `bases` **不算落地**：`emit_headers.py:2805-2874` / `:2996-2999` 会让成员偏移与注释错位，所以“bases 只影响 C7、其余 WARN 不变”不成立。正确口径：

| 阶段 | C7 | 其余 WARN / 代码面 |
|---|---|---|
| 只补 3 个 `bases`（未重排成员） | 8→1（gbBinkVideo:0x00524970 残留） | **不可当落地读数**：成员落在基类之后但注释保留原偏移，tree_sha 会变；需按 §3.0 重排后才能评 |
| 3 个 `bases` + `known_members` 归位 | 8→1 | 需 codegen 实测：`tree_sha`、各头文件成员偏移与二进制读点、C10/layout 错误数；WARN 总数以实测为准 |
| 再加 gbBinkVideo:0x00524970 thunk 条目 | 8→0 | 同上，并需确认不会多发射一个 `gbBinkVideo::Render` 实体（重复符号/字节变化） |

因此本卡（只读）只能给「判定层预期」：**C7 8→1（重排成员后）/ 8→0（再补 thunk 条目）**；tree_sha、尺寸、其余 WARN 的变化必须由落地卡跑 codegen+probe 实测，本卡不写“不变”。

## 5. 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 pipeline/cli.py check 2>&1 | grep 'CANON:C7'
python3 - <<'EOF'
import json
for c in ['CCBPanelSlot','RenderTarget','gbBinkVideo']:
    d=json.load(open(f'data/annotations/structs/{c}.json'))
    print(c, 'bases=', d.get('bases'))
EOF
# 表 dword 直读（VA-0x400000=文件偏移）
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
for va in (0x56AE2C,0x56C590,0x570630):
    print(hex(va),[hex(x) for x in struct.unpack_from('<8I',b,va-0x400000)])
EOF
```

## 6. 已知缺口

1. `check_annotations.py:1632` 的 WARN 文案用 `vi`（vtable 序号）当“slot%d”，所以 8 条全打 `slot0`；真实槽位以 §1 表为准，这是检查器文案缺陷，本卡只读不改。
2. `RenderTarget.json` 的 `vtables[0].base` 写 `UIWnd`，但 ctor 实际调 UIListBox ctor；`base` 字段与 `bases` 不一致是本次误判的另一半根因，落地时建议同时把 `vtables[0].base` 改为 `UIListBox`（或删掉该冗余字段）。
3. `gbBinkVideo` 表 slot1 的 IDA 名 `CCBRoleState::Render` 是错误归属（体是 jmp 到 UIListBox::Render），需另开 IDA 名清理卡，不在本卡写域。
