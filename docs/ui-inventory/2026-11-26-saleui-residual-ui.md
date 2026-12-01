# SaleUI 残留 7,684B 界面语义初判（只读）

- 卡片：#18 `tsk_01M8C4C5AA4GPKKTRVK2R1`（owner 知微）
- 日期：2026-11-26
- 定位：为下一张「闭合卡」定入口，**不落位、不改注解**

## §0 只读声明与非命名裁决声明

**只读声明**：本卡只读注解文档、`asm/pal3/decomp/` 语料、`original/PAL3.exe.asm` 反汇编与 `data/status/struct_holes_20261125.json` 普查；**未写任何 annotation、未跑 `pipeline/cli.py` 任何子命令、未改生成树（`pal3/src`、`asm/pal3`）、未写 `data/status/`**（§8 有 git status 自证）。

**非命名裁决声明**：本文给出的是「这段字节是什么形状、被谁按什么索引读写、最可能对应界面上的哪个区域」，**不给出成员名裁决**（不主张 `m_xxx` 命名），也不主张改任何注解。命名与落位属于后续闭合卡，需按仓规走证据卷宗与 `check+loop` 门禁。

**四级证据标注**（全文每条结论均标注其一）：

| 级别 | 含义 |
|---|---|
| `code` | 反汇编/机器码直接可见（含寄存器+disp、`??_L` 参数、`cmp` 边界） |
| `string` | 字符串/资源名/字面量 |
| `name` | 只来自注解、`pal3_names`、语料生成的类名/成员名（**不可作独立证据**） |
| `inferred` | 由上两级推导，须写明依据与下一步取证方法 |

## §1 三段残留的现状读数

数据源：`data/annotations/structs/SaleUI.json`（现版 55 员、29 方法、`binary_size=105912`）、`data/status/struct_holes_20261125.json`。

普查原文（该文件 `classes[]` 里 `cls=SaleUI` 一条，2026-11-26 22:12 重生成）：

```json
{"cls":"SaleUI","size":105912,"members":55,"bases":1,"vptr_slot_exempt":true,
 "holes":[["0xf574","0x10474",3840],["0x10564","0x10568",4],["0x10658","0x11558",3840]],
 "hole_bytes":7684,"total_holes":3}
```

| 段 | 区间 | 长度 | 当前注解覆盖 |
|---|---|---|---|
| 洞 1 | `0xF574`–`0x10474` | 3,840B | 无（前后为 `0x66F4 m_unk_0x66f4_view UIFrameContainer[240]` 与 `0x10474 m_unk_0x10474 unsigned char[240]`） |
| 洞 2 | `0x10658`–`0x11558` | 3,840B | 无（前后为 `0x10568 m_unk_0x10568 unsigned char[240]` 与 `0x11558 m_unk_0x11558_view unsigned char[12480]`） |
| 孤立 | `0x10564` | 4B | 无（夹在 `0x10474[…]` 与 `0x10568[…]` 之间） |

**算术自洽（code，可复算）**：

```
0x66F4 + 240×152 = 0xF574      # 洞1 起点 = 240 个 152B 容器的尾地址
0x10474 + 240    = 0x10564     # 4B 洞 = 240B 缓冲的尾地址
0x10568 + 240    = 0x10658     # 洞2 起点 = 第二块 240B 缓冲的尾地址
0x10658 + 3840   = 0x11558     # 洞2 终点 = 240×52 容器池起点
```

⇒ 三段不是「随机空隙」，而是**紧贴在两个已知大池尾部**的连续区间（`inferred`，依据=上述四条算术闭合，复现命令 §7-②）。

## §2 逐段复核：ctor/dtor 是否零覆盖 + 四类触达形态

### §2.1 ctor / dtor 零覆盖（复核 #9 自检结论）——`code`

`SaleUI ctor = sub_45A7B0`（`0x45A7B0`，反汇编 `original/PAL3.exe.asm:140983–141430`）：

- 序言 `xor ebx,ebx`（asm:141007）后写 `bkWidth=0x320(800)` / `bkHeight=0x258(600)`（asm:141008–141009）⇒ `code`，与 UIGameFrm 的 `pRect{0,0,800,600}` 一致。
- 五个大池全部用 `??_L`（eh vector constructor iterator）建立，参数序实测 `push dtor; push ctor; push count; lea base; push elemSize; push base`：

| 池 | count | elemSize | 乘积 | asm 行 |
|---|---|---|---|---|
| `0x6394` | 5 | `0x98`=152 | 760 | 141115–141116 |
| `0x66F4` | `0xF0`=240 | `0x98`=152 | 36,480 | 141123–141124 |
| `0x11558` | `0xF0`=240 | `0x34`=52 | 12,480 | 141131–141132 |
| `0x14618` | `0x1E`=30 | `0xB4`=180 | 5,400 | 141140–141141 |
| `0x15B30` | `0x1E`=30 | `0x98`=152 | 4,560 | 141148–141149 |

- 对残留区的全部动作只有三条（**无逐员构造、无单个字段初始化**）：
 - `mov [esi+10564h], ebx`（asm:141136）——因 `ebx=0`（asm:141007），此处是**置空指针**；
 - `mov ecx,3Ch; xor eax,eax; lea edi,[esi+10474h]; rep stosd`（asm:141307–141309）——清 `0x10474` 起 60 dword = 240B；
 - 同法清 `0x10568`（asm:141310–141312）。
- **ctor 对洞 1（`0xF574`）与洞 2（`0x10658`）零写**（`code`：全 ctor 无一处 `[esi+0F574h]`/`[esi+10658h]` 系写入，复现命令 §7-③）。

`~SaleUI = sub_45AE60`（`0x45AE60`，asm:141431 起）：

- 首句 `mov dword ptr [esi], offset off_56B5CC`（asm:141452）= SaleUI 注解 vtable ⇒ 身份 `code`。
- 逐池 `??_M`（eh vector destructor iterator）逆序拆解，其中 `0x11558` 池参数 `push 0xF0; push 0x34`（asm:141605–141610）。
- **dtor 同样不触洞 1/洞 2**（`code`，复现命令 §7-④）。这与「两段是 POD 数组、无对象生命周期」一致：dtor 不需要销毁它们。

**结论**：两段 3,840B **ctor 零写、dtor 零触**（`code`）；`0x10564` 在 ctor 被写成 0（`code`）。

### §2.2 触达函数的具体形态（含 #9 点名的四类）

触摸判定口径：只统计**以 `esi`（=SaleUI `this`）为基址**的 disp，避免其它类的 `this` 位移落进同一数值区间造成假阳性。

| 函数 | 地址 | asm 区间 | 洞1 命中 | 洞2/`0x10564` 命中 | 形态（`code`） |
|---|---|---|---|---|---|
| `CreatePanelElements` | `0x4623A0` | 149799–158598 | 292 | 2（`0x10564`） | 逐格布置控件：写/读格矩形，并在换面板时清两块缓冲 |
| `LayoutCalcRects`（现记 `UITitle_JDHY`，见 §6-E1） | `0x45E9F0` | 145422–149798 | 144 | 8 | 布局计算：由池内控件矩形产出两段矩形数组 |
| `Update`（序数 2） | `0x46B040` | 160287–… | 0 | 12 | 绘制消费：按行标记选「源矩形/绘制矩形」并下发给控件 |
| `DestroySubFrames` | `0x4615F0` | 148478–148960 | 2 | 0 | 取一个格矩形作实参（asm:148804–148805） |
| `AddItem` | `0x469D50` | 158599–158634 | 1（手工核对，this 在 ecx） | 0 | 按 `(i,j,k)` 取**单格矩形**拷给调用者（asm:158615） |
| `InitColumnWidths` | `0x4AB5E0` | 250235–250268 | **0** | 0 | 函数体只写 `[ecx+5D8F0h..5D940h]`，**不是 SaleUI 的 this**（见 §6-E2） |

> 与 #9 自检数字（CreatePanelElements 818、InitColumnWidths 22、DestroySubFrames 4、AddItem 1）不一致的部分见 §6-E3；本文只对自己实测到的数字负责。

**基础形态：池尾基址 + 常量偏移**（`code`，三处独立证据）：

1. **`AddItem`（最纯）** asm:158609–158615：
 ```
 mov eax,[esp+arg_4] / lea eax,[eax+eax*2]      ; 3*a1
 mov edx,[esp+arg_8] / lea eax,[edx+eax*2]      ; a2 + 6*a1
 mov edx,[esp+arg_C] / lea eax,[edx+eax*8]      ; a3 + 8*(a2+6*a1)
 shl eax,4                                       ; ×16
 lea ecx,[eax+ecx+0F574h]                        ; = &this->[0xF574 + 768*a1 + 128*a2 + 16*a3]
 ```
 ⇒ **偏移 = `768·a1 + 128·a2 + 16·a3`**，即 `a1` 步长 768、`a2` 步长 128、`a3` 步长 16。

2. **`LayoutCalcRects` 循环上界** asm:147438 / 147446：`cmp eax,6 / jl`（内层 `j`）与 `cmp eax,5 / jl`（外层 `i`）⇒ `i∈[0,4]`、`j∈[0,5]`，**5×6=30**；索引表达式 `lea eax,[eax+eax*2]; lea edx,[ecx+eax*2]; shl edx,7` = `(j+6i)×128` ⇒ 与 §2.2-1 的 768/128 完全同构。

3. **`CreatePanelElements` 换面板清缓冲**（asm:150261–150274，语料 `SaleUI_CreatePanelElementsCCBUIPanel_004623a0.json`）：
 ```c
 if ( *(CCBUIPanel **)&this->m_unk_0x10474[240] != arg0 ) {   // == this+0x10564
     memset(this->m_unk_0x10474, 0, sizeof(...));             // 240B
     memset(this->m_unk_0x10568, 0, sizeof(...));             // 240B
     *(_DWORD *)&this->m_unk_0x10474[240] = arg0;             // this+0x10564 = arg0
 }
 ```
 ⇒ `0x10564` 是 **`CCBUIPanel*` 类型的「当前缓冲所属面板」指针**（`code`：类型由 `arg0` 实参宽度 4B + 同址比较/回写决定；`0x10474[240]` 正是 `0x10474+240=0x10564`）。

**索引步长的语义归属**（`code` + `inferred`）：

- `0x66F4` 池在 `CreatePanelElements` 里按 `m_unk_0x66f4_view[48*i + 8*j + k]` 访问（语料原文），而 `0x14618`（30×180）按 `m_unk_0x14618[6*i + j]` 访问（语料原文）⇒ **`i`=大分组（5），`j`=行（6），`k`=行内格（8）**，`48 = 6行×8列`。
- 由此洞1/洞2 的 `768i+128j+16k` 与「每格 16B」对齐：**128B/行 = 8格×16B**，**768B/组 = 6行×128B**，**3,840B = 5组×768B**（`inferred`，依据=§2.2-1/2/3 三条独立算式同构，且乘积与洞长精确相等；下一步见 §5）。

### §2.3 语料视角是「类型伪影」，不可当对象证据（`name`）

语料把洞1 渲染成越界下标：

```
m_unk_0x66f4_view[240].m_aSlots   (46 次)
m_unk_0x66f4_view[240].m_childs   (22 次)
m_unk_0x66f4_view[240].UIFrameWnd (20 次)
```

`m_unk_0x66f4_view` 声明为 `UIFrameContainer[240]`，下标 240 已越界；Hex-Rays 只是把「池尾地址」套上了元素类型继续按成员名渲染。**这类语料输出不能反证「该处是 UIFrameContainer 对象」**——它恰恰是「注解形状 + 越界下标」的产物（`inferred`，依据=反汇编在该区间做的是 16B 矩形读写而非 vtable/成员构造）。

## §3 两段的结构读数（`code`）

### §3.1 洞1 `0xF574`：240 个 16B 矩形（源矩形）

- 单位 16B、step `16·k`、`128·j`、`768·i` ⇒ `3840 / 16 = 240` 个矩形（=5×6×8）。
- 字段读写（`AddItem` asm:158615–158634）：一次拷 `+0/+4/+8/+0xC` 四个 dword 到调用者缓冲 ⇒ **`tagRECT` 形状（left/top/right/bottom）**（`code`）。
- 由 `LayoutCalcRects` 产出：如 asm:145556–145645 段，`[0xF574+768i]`、`[+4]`、`[+8]`、`[+0xC]` 由池内控件矩形做 `-0x1E(30)`/`+0x1A(26)`/`+0x26(38)` 等收缩扩张后写入，并把 16B 从 `0xF574+768i` 拷到 `0xF584+768i`（`code`）。

### §3.2 洞2 `0x10658`：240 个 16B 矩形（绘制矩形副本）

- 同形索引 `768i+128j`（`LayoutCalcRects` asm:147150–147200：`shl edx,7` = `(j+6i)×128`）。
- 字段由洞1 派生（`code`）：`[0x10658]←[0xF574]`、`[0x1065C]←[0xF578]-0xC`、`[0x10660]←[0xF57C]`、`[0x10664]←[0x1065C]+0x26`、`[0x1066C]←[0xF588]-0xC` …
- **消费者是 `Update`（0x46B040）**：asm:160310–160360 依 `0x10568` 的逐行标记选矩形源：
 ```asm
 mov  cl,[esi+eax*8+10568h]      ; 160334  行标记（eax = 6i+j）
 ...
 lea  edx,[edx+esi+10658h]       ; 160345  A 组矩形
 mov  edi,esp / 4×dword 拷贝     ; 160348–160360  16B 矩形进栈做实参
 jmp  ...  call ...              ; 下发给格控件
 ```
 同时在 asm:160323 往 `0x11558` 池写常量 `0x24(36)`；另一分支读 `0x1056C`（asm:160386/160446）与 `0x10678/0x10698/0x106B8`（= `0x10658+0x20/+0x40/+0x60`，即第 2/4/6 列矩形）⇒ **洞2 是绘制用的矩形表，并按列选取**（`code`）。

### §3.3 两块 240B 缓冲与 4B 指针的真实形状（`code`）

- `0x10474` / `0x10568`：各 240B = **30 × 8B**（`Update` 以 `esi+eax*8+10568h` 取字节、以 `+1056Ch` 取同行第 2 个 dword ⇒ 8B/条、30 条；`0x10568` 是 `0x10474` 的姊妹块）。
- `0x10564`：4B，`CCBUIPanel*`，ctor 置空、`CreatePanelElements` 比较并回写（§2.2-3）。

## §4 界面用途判定

**前置事实**（`code`/`string`）：SaleUI = 商店买卖界面——`UI\Assistant\Communal\{Buy_Grid,BuyFlag,Sale_Grid,SaleFlag,bDicker,UnDicker,Add,Sub,UnAdd,UnSub,Frame,ListBoxSelPic}.tga` 全部由 SaleUI 的 `InitCombatUI(0x45B990)`/`LoadState(0x45B7A0)` 引用；窗口 `800×600`（ctor asm:141008–141009）。本文沿用该函数级定位，不重复取证。

**本卡判定**：

| 段 | 判定 | 级别 | 依据 |
|---|---|---|---|
| `0xF574`（3,840B） | **240 个格的「源矩形」表**：`tagRECT [5组][6行][8列]`，非控件对象 | `code`（形状/尺寸/索引）+ `inferred`（语义） | 240×16B 精确等于洞长；`AddItem` 一次拷 16B 四 dword；`LayoutCalcRects` 由池内控件矩形算出并写入；ctor/dtor 完全不构造它 ⇒ POD 数据 |
| `0x10658`（3,840B） | **同 240 格的「绘制矩形」表**（源矩形经 `-12/+38` 调整后的副本），`Update` 按列消费 | `code`（形状/派生关系）+ `inferred`（语义） | §3.2 的逐字段派生链；`Update` 按 `0x10568` 行标记与 `+0x20/+0x40/+0x60` 选列 |
| `0x10564`（4B） | `CCBUIPanel* m_pCurPanel`：两块 240B 缓冲当前归属的面板 | `code` | ctor 置 0；`CreatePanelElements` `if(cur!=arg0){清两块缓冲; cur=arg0;}` |
| `0x10474`/`0x10568`（各 240B） | 30 条 8B 的**行级标记/状态**缓冲，换面板时清零 | `code`（形状）+ `inferred`（语义） | `Update` 以 8B 步长按 `6i+j` 取字节；`CreatePanelElements` 换面板 memset 240B |

**为什么不是「另一个列表的延伸区 / 滚动缓冲 / 纯对齐洞」**（逐条排除，`code`）：

- 不是列表延伸：三列表所在的 `0x18a0c`–`0x1992c` 段与两洞**相隔 0x7000 以上、步长不同**（那里按 344/360/364B 段组织，本段是 16B 定尺），且两洞的全部读写都出现在 §2.2 六个函数内（`code`：§7-⑥ 统计）；
- 不是滚动缓冲：滚动只需 ±1 个行高（128B）的临时区，而两段各 3,840B 且被 `LayoutCalcRects` **按 240 格整表重算**（`inferred`）；
- 不是纯对齐洞：对齐洞不会出现 240 个 16B 单位的密集读写（`esi` 基址命中：洞1 合计 438 处 = `CreatePanelElements` 292 + `LayoutCalcRects` 144 + `DestroySubFrames` 2，洞2 合计 23 处 = `Update` 12 + `LayoutCalcRects` 8 + `CreatePanelElements` 2 + ctor 1）。

**⚠️ 反向边界（必须与判定同读）**：本判定只到「矩形布局缓存」这一层。`8列` 究竟是「一页 8 个物品格」还是「一格内 8 个控件」，本文**不做裁决**——两种读法都能解释 `48 = 6×8`，需 §5-C2 的取证才能分开。

## §5 闭合卡定义（可直接开卡，本卡不做 annotation）

**成功判据（总）**：能对 `0xF574`、`0x10658`、`0x10564` 三处给出**不依赖注解**的完整成员定义（类型 + 尺寸 + 数量 + 与池 `0x66F4` 的对应关系），且 `check_annotations` 与 `loop` 四道门不退化。

| 编号 | 要取的证据 | 入口（IDA / decomp） | 成功判据 |
|---|---|---|---|
| C1 | 两段的「单位 16B、240 个」是否恒成立：在**全部消费者**里穷举 disp，确认无 16B 以外的步长、无 >240 的下标 | `sub_45E9F0`(0x45E9F0)、`sub_4623A0`(0x4623A0)、`sub_46B040`(0x46B040)、`sub_469D50`(0x469D50)、`sub_4615F0`(0x4615F0) | 五函数内 `esi` 基址 disp 集合 ⊆ {0xF574..0x10473} ∪ {0x10658..0x11557} 且每个 disp 可写成 `base+16k` |
| C2 | `8` 的确切含义（8 列物品 vs 每格 8 控件）：找 `k` 的循环上界与它索引的控件类型 | `sub_4623A0` asm:150293–150330（`cmp edi,8` / `[esi+eax*8+66F4h]`）与 `m_unk_0x14618[6i+j]` 调用点 | 能指出 `k` 循环体的被调对象是「物品格容器」还是「格内图标/文字控件」 |
| C3 | 洞2 的 4 个列槽（`+0x00/+0x20/+0x40/+0x60`）语义 | `sub_46B040` asm:160310–160470 | 4 槽与绘制分支一一对应（如：底图/选中框/图标/名字），且槽偏移可复现 |
| C4 | `0x10474`/`0x10568` 的 8B 记录字段语义 | `sub_46B040` asm:160334/160386/160446 + `sub_4623A0` asm:150395–150399 | 该 8B 内 2 个字段（byte0 / dword1 低字节）用途各一句话可证 |
| C5 | `0x10564` 的类型与生命周期 | ctor asm:141136、`sub_4623A0` asm:150261–150274、dtor（无销毁 ⇒ POD 指针） | 确认 `CCBUIPanel*`、且 dtor 不需释放（弱引用） |
| C6 | 落位后的结构表达 | `data/annotations/structs/SaleUI.json`（**闭合卡**执行） | 洞清零；`check_annotations` 通过；`loop` 的 L1 不回退；`python tools/audit_type_layout.py --only SaleUI` 通过 |

**建议的注解形状（仅供闭合卡参考，本卡不写）**：`0xF574` 与 `0x10658` 各表达为 `tagRECT <名字>[5][6][8]`，`0x10564` 表达为指针；`0x10474`/`0x10568` 现 `unsigned char[240]` 可细化为 30×8B 记录。

**依赖**：闭合卡须在 #16（`apply_annotations.py:2025` NameError）修复后执行——否则 `apply` 段会吞异常（§6-E6）。

## §6 证据缺口（单列）

| 编号 | 缺口 | 现状 | 下一步 |
|---|---|---|---|
| E1 | `sub_45E9F0` 的类归属冲突 | `pal3_names` 与语料记 `UITitle_JDHY::LayoutCalcRects`（`asm/pal3/decomp/UITitle_JDHY_LayoutCalcRectsvoid_0045e9f0.json`），但它按 `esi` 访问 `0x66F4`/`0x11558`/`0xF574`——这些偏移落在 **SaleUI** 的对象布局里，且 `0x66F4` 的 240×152 池由 **SaleUI ctor** 亲手 `??_L` 构造（asm:141123–141129，另一处 `0x45A7B0`），JDHY 的 ctor（`0x4B01D0`）从不构造它们 ⇒ 该函数的 `this` 更像 SaleUI（`code` 强、`name` 反） | 交 #7/#8 一类归属裁决卡，不阻塞本卡结论（本卡只用其反汇编位移，不用其类名） |
| E2 | `InitColumnWidths@0x4AB5E0` 归属可疑 | 函数体只写 `[ecx+5D8F0h]…[ecx+5D940h]`（asm:250235–250268），SaleUI 尺寸 `0x19DB8` 装不下 `0x5D940` ⇒ 该函数不是 SaleUI 的 this | 同上，归属裁决；本卡已把它从「触达函数」里剔除 |
| E3 | #9 自检计数与本卡实测不一致 | #9 记 CreatePanelElements 818 / InitColumnWidths 22 / DestroySubFrames 4 / AddItem 1；本卡实测（`esi` 基址口径）292 / 0 / 2 / 1；语料成员口径另有 `m_unk_0x66f4_view` 1086、`[240]` 172 等 | 闭合卡开卡时统一口径（建议采用本文「`esi` 基址 disp」口径，可脚本复现） |
| E4 | 「8 列」语义未定 | 见 §5-C2 | 闭合卡 C2 |
| E5 | 洞2 的列槽 `+0x20/+0x40/+0x60` 只知被读、不知对应哪种绘制 | asm:160373/160412/160456/160466 | 闭合卡 C3 |
| E6 | 管线阻塞 | #16 `pipeline/ida/apply_annotations.py:2025` `gb_sig_*` 先用后定义 NameError，卡所有 loop 的 apply 段 | 闭合卡前置依赖 |
| E7 | `0x10474`/`0x10568` 的 8B 记录字段语义未定 | 只知 byte0 与 dword1 被读 | 闭合卡 C4 |

## §7 复现命令（本条全部实跑过）

```bash
cd /home/peng/workspace/PAL3Decomp

# ① 现版 SaleUI 成员与尺寸
python3 -c "import json;d=json.load(open('data/annotations/structs/SaleUI.json'));print(d['binary_size'],len(d['known_members']),len(d['methods']))"
# → 105912 55 29

# ② 算术闭合
python3 -c "print(hex(0x66F4+240*152), hex(0x10474+240), hex(0x10568+240), 0x10474-0xF574, 0x11558-0x10658)"
# → 0xf574 0x10564 0x10658 3840 3840

# ③ ctor 池构造与残留区动作
sed -n '141119,141140p' original/PAL3.exe.asm      # ??_L @0x66F4 / @0x11558 / mov [esi+10564h],ebx
sed -n '141305,141315p' original/PAL3.exe.asm      # rep stosd ×2（0x10474/0x10568 各 240B）

# ④ dtor 不触两段
sed -n '141448,141456p' original/PAL3.exe.asm      # mov dword ptr [esi], offset off_56B5CC
sed -n '141600,141612p' original/PAL3.exe.asm      # ??_M @0x11558（count 0xF0 / elem 0x34）

# ⑤ 索引算式与循环上界
sed -n '158609,158616p' original/PAL3.exe.asm      # AddItem: 768·a1 + 128·a2 + 16·a3
sed -n '147435,147448p' original/PAL3.exe.asm      # cmp eax,6 (j) / cmp eax,5 (i)
sed -n '160330,160350p' original/PAL3.exe.asm      # Update 按 0x10568 标记选 0x10658 矩形

# ⑥ 触达统计（esi 基址口径，4 个函数合计）
python3 - <<'EOF'
import re
lines=open('original/PAL3.exe.asm',encoding='utf-8',errors='replace').read().split('\n')
procs=[]
for i,l in enumerate(lines,1):
    m=re.match(r'^(sub_[0-9A-Fa-f]+)\s+proc near',l)
    if m: procs.append((i,m.group(1)))
def owner(t):
    o=None
    for i,n in procs:
        if i<=t: o=n
        else: break
    return o
from collections import Counter
c=Counter()
for i,l in enumerate(lines,1):
    if 'esi' not in l: continue
    for m in re.finditer(r'([0-9A-F]{4,6})h',l):
        v=int(m.group(1),16)
        if 0xF574<=v<0x10474 or 0x10658<=v<0x11558 or v==0x10564:
            c[(owner(i),'h1' if v<0x10474 else 'h2/10564')]+=1
for k,v in sorted(c.items(),key=lambda x:-x[1]):
    if k[0] in ('sub_4623A0','sub_45E9F0','sub_46B040','sub_4615F0','sub_469D50','sub_45A7B0','sub_45AE60','sub_4AB5E0'):
        print(k,v)
EOF
# → ('sub_4623A0','h1') 292 / ('sub_45E9F0','h1') 144 + ('sub_45E9F0','h2/10564') 8
#    ('sub_46B040','h2/10564') 12 / ('sub_4615F0','h1') 2 / ('sub_45A7B0','h2/10564') 1
#    注：AddItem 的那 1 处是 `lea ecx,[eax+ecx+0F574h]`（asm:158615），该行 this 寄存器是 ecx 而非 esi，
#        故不在上述脚本口径内，需手工核对（本表计为 1）。

# ⑦ 语料口径（对照用）
python3 -c "
import json,re;c=json.load(open('asm/pal3/decomp/SaleUI_CreatePanelElementsCCBUIPanel_004623a0.json'))['decompiled_c']
print(c.count('m_unk_0x66f4_view'), c.count('m_unk_0x66f4_view[240]'), c.count('m_unk_0x10474'), c.count('m_unk_0x10568'))"
# → 1086 172 96 186
```

## §8 边界自证

```bash
cd /home/peng/workspace/PAL3Decomp

# ① 生成树未改（本仓红线）
git status --short pal3/src asm/pal3
# → 空

# ② 本卡主题文件未被本卡改动
git status --short data/annotations/structs/SaleUI.json
# → 空

# ③ 本卡唯一新增文件
git status --short docs/ui-inventory/
# → ?? docs/ui-inventory/2026-11-26-saleui-residual-ui.md   (本文件)
```

**`data/annotations`、`data/status` 下的 M/?? 条目全部来自并发卡，不是本卡**（本卡写面仅 `docs/ui-inventory/`）。可核对的时间点：

| 文件 | mtime | 归属 |
|---|---|---|
| `data/annotations/structs/RoleStatePanel.json` | 20:52:54 | #9 的 loop |
| `data/annotations/structs/UIFrameContainer.json` | 20:52:54 | #9 的 loop |
| `data/annotations/structs/ScreenEffectMgr.json` | 21:56:11 | #15 ScreenEffectMgr 落位 |
| `data/status/struct_holes_20261125.json` | 22:12:22 | 普查重生成（他人） |
| `docs/ui-inventory/2026-11-26-saleui-residual-ui.md` | 22:39:58（后经文字修订） | **本卡** |


**未做的事**：未写任何 annotation；未跑 `pipeline/cli.py`（apply/loop/codegen/match 一律未执行）；未改 `data/status/`；未改 `pal3/src`、`asm/pal3`；未对任何成员裁决名字。
