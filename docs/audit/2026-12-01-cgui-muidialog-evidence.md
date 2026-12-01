# CG_UI `m_pHP` 与 MUIDialog 尺寸直证补齐：分配 / 拷贝 / 越界三形态扫描（零落地）

日期：2026-12-01　任务：`tsk_01M8M2K0DHHK7DDJGGMYCB`（#136）
写域：本文件 + `data/status/cgui_muidialog_sites_20261201.json`
边界：只读扫描；不改 `data/annotations/structs/`，不跑 apply/export/codegen/probe/match

## §1 CG_UI `m_pHP@0x218c`：三形态结果

### §1.1 三种形态总表

| 形态 | 问题 | 命中 | 结论 |
|---|---|---|---|
| ① 分配 | 是否有 `push 0x9C`(156) / `push 0x98`(152) 的 `operator new` 站点 | `0x9C`=2 条（均为 UIPushButton，`call 0x442D00`）；`0x98`=10 条紧接 `operator new(0x55353B)` 后 `call 0x4422E0`（UIFrameContainer，表 `0x56ADD0`）；**CG_UI / UIStatic 专属分配 = 0** | CG_UI 是静态对象、UIStatic 只按值内嵌，本形态**不能**给出 `m_pHP` 尺寸 |
| ② 拷贝 | 是否有对 `[obj+0x218C..+0x222B]`（160B）的 `rep movs`/memcpy | `rep movs`（`F3 A5`/`F3 A4`）其前置 `mov ecx,0x26/0x27/0x98/0x9C` = **0 条**；无 `memcpy` 以 0x98/0x9C 为目标区间尺寸 | **命中 0**（形态与覆盖见 §3） |
| ③ 越界访问 | 是否有指令访问 `[obj+0x2190]` 及以上（越过 4B 指针槽） | 字面 `+0x2190..+0x222B` 指令 **168 条**，但分布在 `0x40E6xx..0x44D7xx` 等 **多个其他类**的方法里（含 UIScenePanel 链 `0x44CD90/0x44D0B0`）；**CG_UI 类内 = 0**（`CG_UI.json` 的 `methods` 为空，见 §1.3） | 不能把 168 条外推为 CG_UI 值成员证据 |

### §1.2 `m_pHP` 是 4B 指针还是 156B 值成员

**判定：156B 值槽（`UIStatic` 152B 值 + 8B 尾部对齐），B 级；4B 指针不成立。**

| 证据 | 级别 | 内容 |
|---|---|---|
| 原指针证据被证伪 | A（否证） | `0x442E2A this->m_pHP = 0` 属 **CCBResultWindow**（`m_pHP@0x9C`），不是 CG_UI；见 `docs/audit/2026-12-01-cgui-218c-probe.md` §1、`2026-12-01-cgui-tail-design.md` §1 |
| PDB 成员声明 | B | PAL3A PDB 里 `CG_UI::m_pHP` 是 `UIStatic`（值），不是 `UIStatic*` |
| 槽位闭包 | B | `0x218C + 0xA0 = 0x222C`（下一成员 `m_pBossHP`），槽宽 160 = PAL3A `UIStatic` 160；PAL3 `UIStatic` 152 ⇒ 152+8B 尾空 |
| 类内访问 | 缺（A 级空） | CG_UI 无实例方法、全库无 `[CG_UI实例+0x218C]` 读/写/取址；`+0x2190..+0x222B` 的 168 条也不属 CG_UI |

**为什么“4B 指针”不能保留**：现有注解类型 `UIStatic *` 的唯一 A 级依据（`0x442E2A`）已被归到 CCBResultWindow；
4B 指针本身不产生任何越界（`+0x2190` 起就是隐式空洞），所以「指针型」与「值型」在机器码上**不可区分**，
只能按 PDB 声明 + 槽宽闭包判值型（B 级）。

### §1.3 168 条 `+0x2190..+0x222B` 的归属抽样（证明不是 CG_UI）

| VA | 原文 | 归属 |
|---|---|---|
| `0x411B19` | `mov DWORD PTR [esi+0x21f4],edi` | `0x411xxx` 其他类（该函数同时写 `+0x21f0/+0x21f8/+0x21fc`） |
| `0x412C33` | `fld DWORD PTR [ecx+0x21f0]` | 同上 |
| `0x44D105` | `mov DWORD PTR [esi+0x218c],eax` | UIScenePanel 链 `sub_44D0B0`（#132 已定） |
| `0x44D6D1` | `mov edx,DWORD PTR [esi+0x218c]` | 同上 |

`CG_UI.json`：`methods: []`、无 `vtables` 字段 ⇒ 「CG_UI 类内访问」按定义只能为 0，不能拿别类同偏移指令补。

### §1.4 卡面写的 `[obj+0x4EB0]` 区间：按字面扫描（`m_SceneMap`，232B 槽）

卡面 checklist 的 `[obj+0x4EB0]` / `[obj+0x4EB0+0x90]` 指的是 `CG_UI::m_SceneMap@0x4EB0`（`UISceneMap`，真尺寸 232=0xE8，见 #133），
不是 `m_pHP@0x218C`。按字面把这三形态补扫如下（`m_pHP` 的扫描见 §1.1–§1.3）：

| 项 | 搜索 | 命中 | 归属（函数级，用 `asm/pal3/decomp/*.json` 的 `address+size_bytes` 定界） |
|---|---|---|---|
| `push 0xE8`（232，m_SceneMap 槽宽） | 字节 `68 E8 00 00 00` 全 `.text` | **2**：`0x44F96D`（UISceneMap 工厂 case15）、`0x51B252`（虚工厂调用，非本文对象） | `0x44F96D` → `0x44F98C call 0x44FFE0`（#133 已定 ctor）；**CG_UI 内构造点 0** |
| `[obj+0x4EB0..+0x4F37]` 访问 | 全量反汇编位移 | **9**：`0x446151 lea ecx,[esi+0x4EF0]`、`0x446240`、`0x44989D lea edi,[esi+0x4EF0]`、`0x44A1B4 mov al,[esi+0x4ED5]`、`0x44A650 lea ecx,[ebp+0x4EF0]`、`0x4EB5F7 add byte [esi+0x4EB3],bh`、`0x4EC757 lea edi,[ebp+0x4ED0]`、`0x4FA51E mov eax,[ecx+eax*4+0x4ECC]`、`0x4FA532` | 归属：`0x446151/0x446240/0x44989D/0x44A1B4/0x44A650`=**CCBUIPanel**（ctor/InitPanel/Update/OnMessage）；`0x4EC757`=CIniFile::LoadData；`0x4FA51E/0x4FA532`=CCBRoleState::GetRoleCount；**CG_UI 类内 0** |
| `[obj+0x4EB0+0x90]` 以上（≥`0x4F40`） | 同上 | **8**：`0x456B16 lea ecx,[esi+0x4FB8]`、`0x456BA3`、`0x456D7B mov edx,[esi+0x4FB8]`、`0x456D81`、`0x456E6E`、`0x456E74`、`0x4571E9 lea ecx,[edi+0x4FB8]`、`0x46FE0F lea ecx,[esi+0x4F98]` | 归属：`0x456B16`=CCBRoleState ctor、`0x456D7B`=`sub_456C20`、`0x46FE0F`=PropUI::OnMessage；**CG_UI 类内 0** |
| 拷贝循环：232B 整块 | `rep movs` 前 `mov ecx,0xE8` | **0 条** | 无 `m_SceneMap` 整块拷贝证据 |

结论：`m_SceneMap` 与 `m_pHP` 一样，**CG_UI 类内没有任何构造/访问/拷贝直证**（`CG_UI.json` 的 `methods` 为空，`vtable` 亦无）；
字面偏移的 9+8 条命中都落在 CCBUIPanel / CCBRoleState / PropUI / CIniFile，不能外推为 CG_UI 值成员证据。
其尺寸 232 来自 #133 的 ctor 直证（`0x44FFE0`）。注意：`CG_UI` 里 `m_SceneMap` 的**槽宽是 0x5368−0x4EB0 = 0x4B8 = 1208**（下一成员 `m_pBGM@0x5368`），而注解 `UISceneMap` 的 `binary_size` 仍是 1012 ⇒ 槽内还有 **96B 未被类型覆盖**；1208 恰好等于 `UIListBox` 的尺寸，提示该槽可能是「UISceneMap + 后续对象」的组合，需另开卡定界，本卡不改。


### §1.5 全库 `+0x218C` 位移只有 3 条，且都不属 CG_UI

| VA | 原文 | 函数 |
|---|---|---|
| `0x44CE00` | `8b 8c 1a 8c 21 00 00 mov ecx,DWORD PTR [edx+ebx*1+0x218c]` | `sub_44CC30`（UIScenePanel 链） |
| `0x44D105` | `89 86 8c 21 00 00 mov DWORD PTR [esi+0x218c],eax` | `sub_44D0B0`（UIScenePanel 链） |
| `0x44D6D1` | `8b 96 8c 21 00 00 mov edx,DWORD PTR [esi+0x218c]` | `sub_44D0B0`（UIScenePanel 链） |

命令：`grep -n "+0x218c\]" data/status/_disasm_cache.txt` → 3 行。
结论：**CG_UI 实例对 `+0x218C` 的读/写/取址全库为 0**，与 `CG_UI.json` 的 `methods: []` 一致；
`m_pHP` 的类型只能靠 PDB + 槽宽闭包（§1.2），这使 P-CG-2 成为**不可绕过的**前置探针（没有实例访问就没有 A 级证据来源）。

## §2 MUIDialog：三形态结果与 1288 / 1384

### §2.1 三种形态总表

| 形态 | 问题 | 命中 | 结论 |
|---|---|---|---|
| ① 分配 | `push 0x508`(1288) 与 `push 0x568`(1384) 后接 ctor | **两者均 0 条**（PE `.text` 全节字节级 `68 imm32`） | MUIDialog 只按值内嵌（22 成员 / 8 类），不是堆对象 ⇒ 分配形态**无法**给出尺寸 |
| ② 越界访问 | 访问越过 `+0x508` | `MUIDialog::InvokeCallback(0x4A1620)` 有 4 条：`+0x554`、`+0x52C`×3、`+0x53C`、`+0x53D`；`+0x558..+0x567` **0 条** | `+0x554` 是 A 级下界 ⇒ **1288 不成立**；1368 与 1384 在机器码上不可区分 |
| ③ vtable / ctor 归属 | 有无 vptr 写与 ctor | 3 个 identity 函数（`0x49CEC0`/`0x4A1620`/`0x527130`）内 **无** `mov [reg],0x5xxxxx` vptr 写；未找到 ctor | 无 vtable 证据；`0x527130` 访问 `+0x3AB8/+0x1340`，identity 本身可疑 |

### §2.2 指令级清单（A 级，全部在 `MUIDialog::InvokeCallback 0x4A1620`）

| VA | 原文 | 落点 | 含义 |
|---|---|---|---|
| `0x4A1623` | `8a 86 54 05 00 00 mov al,BYTE PTR [esi+0x554]` | `+0x554` | 下界 0x555 → 对齐 **0x558 = 1368** |
| `0x4A1641` | `8b 86 2c 05 00 00 mov eax,DWORD PTR [esi+0x52c]` | `+0x52C` | 中段成员 |
| `0x4A16AA` | `c6 86 3d 05 00 00 00 mov BYTE PTR [esi+0x53d],0` | `+0x53D` | 中段成员 |
| `0x4A16B1` | `c6 86 3c 05 00 00 00 mov BYTE PTR [esi+0x53c],0` | `+0x53C` | 中段成员 |
| `0x4A16F3` | `mov eax,DWORD PTR [esi+0x52c]` | `+0x52C` | 同成员 |
| `0x4A17C0` | `mov eax,DWORD PTR [esi+0x52c]` | `+0x52C` | 同成员 |

**结论：1288 已被 `0x4A1623` 直接否证。** 目标值只能取 **1368（仅已见访问下界）** 或 **1384（PDB 尾段 `0x538..0x568` + 对齐）**；
`push 0x568`=0、`+0x558..+0x567` 访问=0 ⇒ 两者在机器码上**不可区分**，1384 只有 PDB + 内联间距（0x568）+ 尾序三类 B 级旁证。

### §2.3 vtable / ctor 归属

- `MUIDialog.json` 无 `vtables` 字段；三个 identity 函数体里**没有** `mov DWORD PTR [reg],0x56xxxx/0x57xxxx` 形态的 vptr 写。
- 全库 `call 0x49CEC0` / `call 0x4A1620` 的调用点未收敛到单一构造点；`push 0x568`=0 说明**没有堆构造**，按值内嵌由宿主类 ctor 的 `memset/lea` 完成。
- **vtable 扫描**：在 `.rdata`/`.data` 全段找 dword 等于 `0x4A1620`/`0x49CEC0`/`0x527130` 的表项，**0 命中** ⇒ 这三个函数没有被任何 vtable 引用，MUIDialog 的 vtable 归属**无法由函数地址反查**；
- **identity 风险**：`0x527130 SetSlotCaption` 访问 `[esi+0x3AB8]`/`[esi+0x1340]`/`[esi+0x134C]`，远超 1384；
  若它真是 MUIDialog，则 MUIDialog 远大于 1384；更可能是 identity 归属误判。**不能拿它作尺寸证据**（与 `2026-12-01-muidialog-design.md` §3 一致）。

## §3 搜索形态与覆盖范围

| 扫描 | 形态 | 覆盖 | 命中 |
|---|---|---|---|
| `push imm32` | PE 节表定位 `.text`，在 raw 数据上找**精确字节** `68 <imm32 LE>`（不用反汇编文本，避免 `0x98` 与其他常量混淆） | `.text` VA `0x401000..0x569000`（1,482,240B） | `0x9C`=2、`0x98`=199（其中紧接 `call 0x55353B` 后接 `call 0x4422E0` =10）、`0x508`=0、`0x568`=0、`0x558`=0 |
| `rep movs` | 字节 `F3 A5` / `F3 A4`，回看 40B 内 `B9 imm32`（`mov ecx,count`）取 count | 同上全节 | count ∈ {0x26,0x27,0x98,0x9C,0x56} = **0** |
| 偏移访问 | `data/status/_disasm_cache.txt` 全量反汇编，正则 `\+0x([0-9a-f]+)\]` 取位移 | 全库（objdump 全量） | `+0x2190..+0x222B`=168；MUIDialog `+0x500..+0x567` 中属其 identity 函数=6（4 个不同偏移） |

**没排除的**：寄存器计算的分配尺寸（`push reg`，非 imm32）；间接调用 `call [reg]` 进入的 ctor；`.data` 里的函数指针表。
对本文两条线不构成缺口的原因：CG_UI/MUIDialog 均按值内嵌/静态，构造路径不经过堆分配点（§1.1①、§2.1① 已证）。

## §4 两条线能不能落地

| 线 | 结论 | 依据 | 缺的探针 |
|---|---|---|---|
| CG_UI `m_pHP` | **不可落地（类型可改但无直证）** | 4B 指针证据被证伪；值型只有 PDB+闭包（B 级）；改类型不改变 `binary_size`（160B 槽已在） | **P-CG-2**：找到 CG_UI 实例的初始化/使用函数，体内出现 `[reg+0x218C]`（写 0 或取址）或 `[reg+0x2190..]` 的 CG_UI 类内访问 |
| MUIDialog `binary_size` | **不可落地** | 1288 已被 `0x4A1623 +0x554` 否证；1368/1384 不可区分（`push 0x568`=0、`+0x558..+0x567`=0）；1384 只有三类 B 级旁证 | **P-MD-1**：找 `+0x558..+0x567`（`_m_timeMgr` 12B / `_haveSound`）的实例访问，或 `push 0x568` 后接 ctor 的站点 |

**若强行落地会怎样（不改，只说明）**：MUIDialog 1288→1384 会让 `CG_UI` 内 6 个按 0x568 排布的 MUIDialog 成员保持合法
（0x568 间距恰好容纳），但 `UIChatRest` 的 4 个成员间距是 0x544/0x52C/0x52C（<0x568），会立刻冲突；
且中段 `0x3D4..0x508` 空洞尚未逐项定界，改尺寸后 codegen 的成员越界访问会集中爆发。

## §5 零落地与复现

- 未改 `data/annotations/structs/` 任何文件；未跑 apply/export/codegen/probe/match。
- 复现：

```bash
# ① 分配站点（字节级）
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
e=struct.unpack_from('<I',b,0x3C)[0];n=struct.unpack_from('<H',b,e+6)[0];opt=struct.unpack_from('<H',b,e+20)[0]
sec=e+24+opt;base=0x400000
for i in range(n):
    o=sec+i*40;name=b[o:o+8].rstrip(b'\0').decode();vs,va,rs,ra=struct.unpack_from('<IIII',b,o+8)
    if name=='.text': tva,trs,tra=base+va,rs,ra
for imm in (0x9c,0x98,0x508,0x568,0x558):
    pat=b'\x68'+struct.pack('<I',imm); out=[];i=b.find(pat,tra)
    while i!=-1 and i<tra+trs: out.append(tva+(i-tra)); i=b.find(pat,i+1)
    print(hex(imm),len(out),[hex(x) for x in out[:5]])
EOF

# ② 越界访问
python3 - <<'EOF'
import re
for l in open('data/status/_disasm_cache.txt',encoding='utf-8',errors='replace'):
    m=re.match(r'\s*([0-9a-fA-F]{6,8}):',l)
    if not m: continue
    for x in re.findall(r'\+0x([0-9a-f]+)\]',l):
        v=int(x,16)
        if 0x2190<=v<=0x222b or (0x500<=v<=0x567): print(l.rstrip()[:110]); break
EOF
```

## §6 与他卡口径

- #132（`2026-12-01-cgui-218c-probe.md`）：CG_UI 类内 `+0x218C` 访问=0；本文三形态复核一致。
- #126（`2026-12-01-cgui-tail-design.md`）：`m_pHP` 改值不改尺寸；本文补「三形态无分配/无拷贝/CG_UI 无越界访问」。
- #133：`UISceneMap` 真尺寸 232；本文不重复，仅澄清卡面 `0x4EB0` 的所指。
- #132/`2026-12-01-muidialog-design.md`：1288 否证、1384 缺 `+0x558..+0x567` 直证；本文三形态复核一致，并补 vtable/ctor 形态（无 vptr 写、无 ctor）。
