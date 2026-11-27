# UIGameFrm +0xF40 对象类身份裁决（0x56B140/0x56B14C 表族 vs UISceneMap）

任务卡：#87 `tsk_01M8D0XF1SXVVNEXSFJKVR`（accountable owner：观澜）
性质：只读取证；不改 annotation、不跑管线、不动 pal3/src。
时间：2026-11-27（基于工作树与 `original/PAL3.exe.asm` 当次读数）

---

## §0 结论（先给裁决）

**+0xF40 的对象是「第三类」，既不是 `UISceneMap`，也不是 `RoleAtt`。**

| 候选 | 判 | 一句话判据 |
|---|---|---|
| `UISceneMap`（注解 size1012，表 0x56B0B4，基 UIWnd） | **否** | 对象在本体 +0 写的是 `0x56B14C`（asm:125444），+0x48 写 `0x56B140`（asm:125445），没有一处写 `0x56B0B4`；基类也不同（见 §2） |
| `RoleAtt`（size852，注解把 0x56B140 记为"真表 10 槽"） | **否** | PDB `RoleAtt` 是无基类纯数据 struct（852B，字段 id/Remark/ModelID/name/lv…）；0x56B140 是**本对象 +0x48 次基类子对象的 3 槽表**，不是 RoleAtt 的表（见 §1） |
| 本对象自身（下文记 D） | **是** | 唯一构造点 `sub_450DC0`；UIGameFrm 在 +0xF40 构造/创建/析构它（`unknown_libname_89+231`、asm:122498、asm:122322-122324），成员跨度精确 0x454 = 1108 |

D 的结构骨架（全部有 asm 行号）：

* 基类 ① `UIFrameWnd` @0（0x48B）：`call sub_43BB70` 写 `[esi]=0x56ACB8`（UIFrameWnd 表）。
* 基类 ② `PalScriptWaitObj` @0x48（vptr@0x48 + int@0x4C）：ctor 先置 `[esi+48]=0x56A9C0`（PalScriptWaitObj 基表，3 槽），末态改写为 `0x56B140`；`[esi+4C]=0` 正是 `m_needscriptdel`（PDB `PalScriptWaitObj` 成员 `int@4`）。名字来自 PDB 布局同型推断（`ChoseCompose` = `UIFrameWnd@0`+`PalScriptWaitObj@72`，与 D 逐字节同型），**非二进制直证**，见 §2.5。
* 自身成员从 0x50 起，止于 0x448（末次写 4B），**对象尺寸 = 0x454 = 1108**（下一同层成员 `UITitle` 在 +0x1394 构造，asm:122552，故 0xF40+sizeof(D)=0x1394 ⇒ sizeof(D)=0x454）。

> 建议语义名（**未证类名，仅供后续定名卡使用**）：`UISceneMapDlg`——来自全局 `g_UISceneMapDlg@0xDBAF10` 与该对象 +0xF40 别名、以及 `ui\scene\page`/`ui\scene\timeclose.tga` 资产（见 §2.3）。本卡不主张改名已成立。

---

## §1 "两张表"读法：0x56B140 是次基类 3 槽表，0x56B14C 才是主表 7 槽

### 1.1 raw .rdata 直读（VA 0x56B0A0–0x56B1BC；.rdata VA=0x56A000 / file off=0x16A000）

```
0x56B140: 451800 450f80 4af760 | 451740 4512f0 4515e0 451320 445b90 450e90 4515a0 | 41400000
0x56B14C:               451740 4512f0 4515e0 451320 445b90 450e90 4515a0 | 41400000
```

* `0x56B140..0x56B148`（3 条）= 次基类 `PalScriptWaitObj` 的覆盖表：`dtor 调整 thunk` / `IsValid` / `UpdateFrame`。
* `0x56B14C..0x56B164`（7 条）= D 的主表（UIWnd 7 槽布局）：ShowWindow / Render / HandleInput / Destroy / Create(`0x445b90` 继承自 UIWnd) / 标量析构 / OnMessage。
* 两表在 .rdata 里**首尾相接**（3×4=0xC，0x56B140+0xC=0x56B14C），末尾同为 `0x41400000`（float 12.0 边界）。这正是"把 0x56B140 读成 10 槽一张表"的成因。

### 1.2 决定性证据：0x56B140 slot0 是 `-0x48` 的删除式析构调整 thunk

```
asm:126396–126398        sub     ecx, 48h ; 'H'      ; loc_451800，DATA XREF: .rdata:off_56B140
                         jmp     sub_450E90        ; = 完整对象标量析构（sub_450E90: call 450EB0 + operator delete）
```

> 行号已按 QA 实读修正：`0x56B140` slot0 的 thunk 本体在 **asm:126396–126398**（`loc_451800`，XREF `.rdata:off_56B140`）。`asm:124576` 是另一个同类 thunk——`loc_4506C0: sub ecx,48h; jmp sub_450370`，其 XREF 是 `.rdata:off_56B0D4`（UISceneMap 表族的次表），**勿与 0x56B140 混用**。

只有**次基类子对象**的删除式析构才会出现"减子对象偏移再跳完整析构"的调整 thunk；`+0x48` 正是 `PalScriptWaitObj` 的偏移（见 §2.1）。若这是 10 槽表 slot0，则它应指向自身删除式析构而不是减 0x48 的 thunk。

### 1.3 同型佐证：UICaption 的次基类表 + 主表（同一二进制、已有注解记录）

`UICaption`（注解：基 UIWnd@0 + PalScriptWaitObj@0x44，主表 0x56AFB0）的 raw 布局：

```
0x56AFA4: 44ab40 44ab00 4af760            ; 3 槽次基类表（thunk / IsValid / UpdateFrame）
0x56AFB0: 445e70 44a870 44a820 43d920 445b90 44a7d0 445d10   ; 7 槽主表
```

`UICaption.json` 的 vtables 已有一条 source 明确写"MI 次基类表（复核回滚 20261116）：ctor 双写 [+0xC]=本表；前导=this 调整 thunk"。本卡独立复核了该 thunk：`loc_44AB40`（asm:116232，.rdata:off_56AFA4 XREF）= `sub ecx, 44h; jmp sub_44A7D0`（asm:116233–116234），与 D 的 `0x451800`（`sub ecx,48h; jmp sub_450E90`）同一形态、偏移各等于自己的次基类位置（UICaption 0x44 / D 0x48）。**同一形态在 D 上重复**：3 槽次表紧邻 7 槽主表，表尾 float 边界相同。

⇒ 因此 `RoleAtt.json` 的 `vtables[0]=0x56B140`（source 写"真表起点 0x56B140；注解 0x56B14C=真表 slot3 错切；10 槽"）是**把两张相邻表读成一整张**：0x56B14C 不是"slot3 错切"，它是 D 主表的**表起点**（vptr 必须指向表起点，而 ctor 在 +0 写的正是 0x56B14C）。

---

## §2 D 的类身份证据（为什么不是 UISceneMap、不是 RoleAtt）

### 2.1 ctor / dtor 的写表与基类布局（`sub_450DC0` / `sub_450EB0`）

ctor `sub_450DC0`（asm:125403 起）：

| asm 行 | 原文 | 含义 |
|---|---|---|
| 125423 | `mov dword ptr [esi+4Ch], 0` | 次基类 `PalScriptWaitObj.m_needscriptdel=0` |
| 125424 | `mov dword ptr [esi+48h], offset off_56A9C0` | 次基类构造期先挂基表 0x56A9C0（3 槽：dtor / pure IsValid / UpdateFrame） |
| 125426–125440 | `lea ecx,[esi+50h/110h/1B4h/250h/2B8h/350h]` + 6 次 call | 自身 6 个内嵌 UI 子对象构造 |
| 125444 | `mov dword ptr [esi], offset off_56B14C` | **主 vptr=0x56B14C**（7 槽） |
| 125445 | `mov dword ptr [esi+48h], offset off_56B140` | **次基类 vptr=0x56B140**（3 槽） |
| 125447 | `mov dword ptr [esi+448h], 0` | 自身末字段（4B） |

dtor `sub_450EB0`（asm:125489 起）同样复写两表（`[esi]=0x56B14C`、`[esi+48]=0x56B140`，asm:125510/125511），随后依次析构 +0x350/+0x2B8/+0x250/+0x1B4/+0x110/+0x50，末尾调 `sub_43BBB0`（UIFrameWnd 析构）。

### 2.2 与 `UISceneMap` 的三处硬矛盾

| 维度 | `UISceneMap`（注解） | D（实测） |
|---|---|---|
| 主表 | 0x56B0B4（7 槽） | 0x56B14C（7 槽） |
| 基类 | UIWnd@0 | UIFrameWnd@0 + PalScriptWaitObj@0x48 |
| ctor/dtor | 0x44FFE0 / 0x450090·0x450070 | 0x450DC0 / 0x450EB0·0x450E90 |

同一个 +0xF40 槽位没有任何一条指令写 0x56B0B4；UISceneMap 的两个 dtor（0x450090/0x450070）也没有任何一处以 +0xF40 为 this 被调用（UIGameFrm dtor 在 122322–122324 明确调 `sub_450EB0`）。⇒ **不是 UISceneMap**。

### 2.3 与 `RoleAtt` 的硬矛盾

* PDB `RoleAtt`：`kind=struct`、`size=852`、无 bases、字段为 id/type/Remark/ModelID/ImageID/att/name/lv/rolevalue…——**纯数据**，没有 vptr 槽，也没有 IsValid/UpdateFrame 这类虚函数。
* D 的 +0x48 子对象是一个**带 vptr 的 3 虚函数对象**（vptr@+0x48、int@+0x4C），与 RoleAtt 数据布局不兼容（RoleAtt 首字段 id@0 会落在 vptr 位置）。
* 因此 `RoleAtt.json` 现有 `vtables[0]=0x56B140` 与挂在该表上的 `IsValid/UpdateFrame/dtor` 方法归属，应视为**把 D 的次基类表误挂到 RoleAtt**；`RoleAtt` 本体仍按 852B 纯数据保留。

### 2.4 D 是 UIGameFrm 的内嵌成员（不是独立全局对象）

* 构造：`sub_450DC0` 全库唯一调用点 = `unknown_libname_89+231`（IDA XREF 原文）；该函数与 UIGameFrm 的 Init `sub_44F130` 相邻。
* 创建：UIGameFrm Init `sub_44F130` 在 asm:122498 `lea edi,[esi+0F40h]` → asm:122506 `call sub_450F90`（D 的 Create，id=0x3E9）。
* 析构：UIGameFrm dtor `sub_44F050` 在 asm:122322–122324 `lea ecx,[esi+0F40h]` → `call sub_450EB0`。
* 下一同层成员：`lea ecx,[esi+1394h]` → `call sub_44ADE0`（asm:122552，交易/当铺面板标题类），给出 D 的**上界 0x454**。
* 结论：全局 `g_UISceneMapDlg@0xDBAF10` 是 `g_gamefrm` 内 +0xF40 的**切片别名**（g_gamefrm+0xF40=0xDBAF10），不是独立堆对象。

---

### 2.5 次基类身份的补强：PDB 布局同型 + 同一 MI 基表在别处复用

初稿只用「PDB `PalScriptWaitObj` size=8、成员 `int@4`」支撑次基类身份，证据偏薄（PDB 是 PAL3A 地址，不能直接对表）。补三条：

1. **同型布局**（PDB `classes` 的 bases 偏移，与地址无关）：
   - `ChoseCompose` size3856：`UIFrameWnd@0` + `PalScriptWaitObj@72`（=0x48）——与 D 的「UIFrameWnd@0（0x48B）+ 次基类@0x48」**逐字节同型**；
   - `UICaption` size132、`UIEmote` size2440：`UIWnd@0` + `PalScriptWaitObj@68`（=0x44），同类次基类在 UI 窗口族里反复出现；
   - `UIGameFrm`（PAL3A 版）size31364：`UIWnd@0` + `PalScriptWaitObj@68`——PAL3A 的 UIGameFrm 首基是 UIWnd(0x44)，本 exe 的 D 首基是 UIFrameWnd(0x48)，所以次基类偏移从 0x44 顺延到 0x48，与 `ChoseCompose` 的 0x48 一致。
2. **表本身是可复用 MI 基表**：`0x56A9C0` 的 ctor 是 `0x411BA0`（`mov [ecx], offset off_56A9C0; retn`，只写 vptr），其 3 槽为 `0x411BB0`（紧随 ctor 之后的删除式析构 thunk）/`0x55434F`（`_purecall`）/`0x4AF760`（`UpdateFrame`，与 UICaption 次表 `0x56AFA4` 的 slot2 同址）。`off_56A9C0` 在全库被写到**不同类的不同子对象偏移**：asm:27020 `[esi+38h]`、asm:27164 `[ecx]`、asm:27402 `[eax]`、asm:42775 `[ecx]`、asm:53910 `[esi]`、asm:54130 `[esi]`、asm:87277 `[ecx]`、asm:115844 `[esi+44h]`、asm:115898 `[eax]`——这正是「一个 MI 基类被多个宿主内嵌」的形态，而不是某个类独有的主表。
3. **D 的次基类子对象是 8B**（vptr@0x48 + int@0x4C），ctor 在 asm:125423 写 `[esi+4Ch]=0`（`m_needscriptdel=0`）、asm:125424 先挂 `0x56A9C0`、asm:125445 末态改挂 `0x56B140`，与 PDB 布局（vptr 4B + int 4B）一致。

> 仍然保留的边界：本卡**没有**在 PAL3 二进制里直接找到「PalScriptWaitObj 这个名字」的字符串/符号（PAL3.exe 无 PDB 名），名字来自 PAL3A PDB 的布局同型推断。因此 §0 的「基类②=PalScriptWaitObj」应读作**结构同型的强旁证**，不是二进制直证的名字；后续定名卡若要求二进制直证，应改走「该 8B MI 基在 UI 窗口族中的统一语义」路线，不能把 PDB 名当已证。

## §3 尺寸与成员布局（为什么 1108 是对的）

D 从 0x50 起的内嵌子对象，按"下一构造点 − 当前构造点"得尺寸（未标注者标"由边界推得"）：

| 偏移 | 尺寸 | 构造 ctor | 依据 | 备注 |
|---|---|---|---|---|
| 0x00 | 0x48 | `sub_43BB70` | UIFrameWnd ctor 写 `[esi]=0x56ACB8` | 基类① |
| 0x48 | 0x08 | （零填 + 表写） | ctor 写 `[+48]=0x56A9C0`、`[+4C]=0` | 基类② PalScriptWaitObj（vptr+int） |
| 0x50 | 0xC0 | `sub_444F60` | 0x110−0x50（由边界推得） | Init 内 `sub_4450A0("ui\flex\dlg")` |
| 0x110 | 0xA4 | `sub_43A160` | 0x1B4−0x110（由边界推得） | Init 内 UIScene 资源 `ui\scene\page` |
| 0x1B4 | 0x9C | `sub_443380` | 0x250−0x1B4（由边界推得） | Init 内 `ui\scene\timeclose.tga` |
| 0x250 | 0x68 | `sub_452FD0` | 0x2B8−0x250（由边界推得） | Destroy 走 `[+0x250] slot3` |
| 0x2B8 | 0x98 | `sub_4422E0` | 152=UIFrameContainer 注解尺寸，恰好到 0x350 | 双向闭合 ✓ |
| 0x350 | 0xF4 | `sub_43F7F0` | 244：`push 0F4h` → `operator new` → 同 ctor（asm:430004 `push 0F4h` → asm:430012 `call sub_43F7F0`）；另三处链式构造间隔均 0xF4（asm:198871、198880、237628） | vtable=0x56AD64 |
| 0x444 | 0x04 | — | 0x448−0x444（无写点） | 空隙/对齐 |
| 0x448 | 0x04 | ctor 写 0 | asm:125447 | 末字段（无读点） |
| 0x44C | 0x08 | — | 0x454−0x44C | 尾部填充 |
| **合计** | **0x454** | | UIGameFrm 下一成员 0x1394 | **=1108** |

⇒ 1108 不是"猜的跨度"，而是由 `0xF40 + sizeof(D) = 0x1394` 反推的**成员跨度**；D 自身可证写界到 0x448（0x44C 起 8B 无访问），尺寸按成员跨度取 1108 与之一致。

> 顺带发现（**不在本卡结论内，只记证据**）：`UIButton.json` 的 `binary_size=344` 与实测不符——`sub_43F7F0` 构造的类实例由 `push 0F4h`(244) 分配（asm:430004），且三处链式构造间隔 0xF4。344 这个值会把内嵌该类的对象布局撑大 100B。建议另开卡核对 UIButton 尺寸/0x140 成员归属。

---

## §4 1108 口径：不受影响，本卡不改什么

1. `UIGameFrm.json` 的 `0xF40` 保持字节跨度 **1108（0x454）**：它由下一成员 0x1394 决定，与 D 的类身份无关；把类型从 `unsigned char[1108]` 换成 D 时，D 的 sizeof 也必须取 1108，否则 0x1394 之后的全部成员偏移平移。
2. `UISceneMap.json` **不动**：0x56B0B4 是另一个类（基 UIWnd、ctor 0x44FFE0），与 +0xF40 无写表关系。
3. `RoleAtt` 的 852B 数据布局**不动**；只涉及"0x56B140 表与 3 个方法归属"要挪走（见 §5）。
4. 本卡不执行任何修改；上述改动全部属后续卡。

---

## §5 若后续定名/改归属：受影响文件与改动清单（**不执行**）

| 文件 | 现状 | 建议改动（后续卡执行） |
|---|---|---|
| `data/annotations/structs/RoleAtt.json` | `vtables[0]=0x56B140`（"10 槽"），`IsValid/UpdateFrame/dtor` 挂在表上 | 删除该 vtables 条目与表上方法归属；RoleAtt 保留 852B 纯数据；在 note 记录"0x56B140 属 +0x48 次基类表" |
| `data/annotations/structs/UIGameFrm.json` | `0xF40` = `unsigned char[1108]`，note 写"1012/1108 二义未定" | 类型改为新类（sizeof=1108），note 改为"第三类：UIFrameWnd+PalScriptWaitObj，表 0x56B14C/0x56B140，非 UISceneMap" |
| `data/annotations/globals.json` | `g_UISceneMapDlg` 声明 `UISceneMap`、binary_size1012 | 类型改新类/或改 `UIGameFrm*` 切片（对齐 1108），去掉 UISceneMap 类型 |
| 新类注解（建议名 `UISceneMapDlg`，**待定名卡确认**） | 不存在 | 新建：bases=UIFrameWnd@0+PalScriptWaitObj@0x48；vtables=0x56B14C(7槽)/0x56B140(3槽)；6 个内嵌子对象 + 0x448 flag |
| `pal3/src/**` 对应头/源 | 无此类 | 仅在新类落位卡执行；本卡不碰 |

风险：①若新类 sizeof ≠ 1108，UIGameFrm 0x1394 后的成员全部错位（字节匹配风险高，必须锁 1108）；②改 RoleAtt 表归属会同时影响 `pal3/src/Role/RoleSystem.cpp` 中按 RoleAtt 类型生成的代码（结构体数据不变，影响面限于方法发射）。

---

## §6 未决与建议下一步

1. **类名**：本卡只给"第三类"与结构证据，不给已证类名。建议下一步取证：查 `ui\scene\page` / `timeclose.tga` 的其它消费点，以及 PalScript 的 Op_* 对该全局的操作名，再定名（可作为独立小卡）。
2. **`UIButton` 244 vs 注解 344**：影响所有内嵌 UIButton 的类（D 只是其一）。建议开卡核对（本卡只留证据，不改）。
3. **`PalScriptWaitObj` 注解**：现把 +0 记为 `void* m_nTodo_000`，实际是 vptr（见 §2.1 的 `[+48]=0x56A9C0`/`[+4C]=0`），需另卡修正为虚拟基类（禁止伪语义命名，留空待证）。

---

## §7 只读自证（区分「本卡写入」与「工作树既有修改」）

### 7.1 本卡新增/写入的文件

* 仅新增本报告：`docs/audit/2026-11-27-uigamefrm-0xf40-identity.md`（`git status --short` 中为 `??`）。
* 未修改 `data/annotations/**`、`pal3/src/**`、`data/status/**`、`include/**`、`pipeline/**`；未运行 `pipeline/cli.py`、`apply`、`export`、`codegen`、`match`、`probe`。

### 7.2 工作树既有修改（不是本卡产生）

`git status --short` 在本卡开工（06:51）前已有下列 `M`；关键文件的 mtime 均早于开工时间：

| 文件 | mtime | 说明 |
|---|---|---|
| `data/annotations/structs/UIGameFrm.json` | 02:18:13 | 本卡只读；其 0xF40 仍是 `unsigned char[1108]` |
| `data/annotations/structs/RoleAtt.json` | 21:20:36（前一日） | 本卡只读；vtables[0]=0x56B140 十槽为他人既有状态 |
| `data/annotations/structs/UISceneMap.json` | 21:20:36（前一日） | 本卡只读；size1012/表0x56B0B4 未动 |
| `README.md`、`MainPropUI/PropUI/RoleStatePanel/SaleUI/Scene/SwordUI/UITitle_JDHY.json`、`data/status/*`、`docs/*`、`pipeline/gen/stages/stage5_fixup.py` 等 | 均早于 06:51 | 他人并行任务产物 |

⇒ 本卡结论引用的是**工作树当前读数 + `original/PAL3.exe.asm` 行号**；asm 行号与 `.rdata` 原始字节可直接复跑核对，不依赖上述注解是否已被他人修改。

### 7.3 复现命令

* 反汇编：`sed -n '125403,125450p;125489,125530p;122315,122330p;122490,122510p' original/PAL3.exe.asm`
* `.rdata` 直读（VA 0x56B0A0–0x56B1BC / 0x56A9C0–0x56A9E0 / 0x56AFA0–0x56AFC0）：VA−0x56A000+0x16A000 = file offset。
* PDB 布局：`data/pdb/pdb_export.json` 的 `classes[]` 中 `ChoseCompose`/`UICaption`/`UIEmote`/`UIGameFrm`/`PalScriptWaitObj` 条目。
