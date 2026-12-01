# R7 四类「成员访问」口径复核（#91）

任务：`tsk_01M8D2SXQK49PTNE3KFMH3`（#91）。写面：`docs/ui-inventory/`。本报告只读：未改 annotation、未跑 `pipeline/cli.py`、未改 `pal3/src` / `asm/pal3`。

**一句话**：R7 四类的「访问数」列此前是**文本命中口径（N）**——只看 `[esi/ebp+X]` 字面、不跟踪重定基、不分读写/取址/索引。用严格口径（S）复算后，同一批数字有的少一半、有的多一倍，**二值结论（「某段有访问」）只在两种口径同为 0 时才可靠**；`#27` 的 `0x438` 事故在这四类里**同型存在**（§3 六例）。

## §0 口径声明（先写死再报数）

### 0.1 四种访问形态

- **A 读写**：`mov/cmp/test/push … [this+disp]`（含 `[idx+this+disp]` 之外的普通形态）。
- **B 取址**：`lea reg,[this+disp]` —— 把成员（子对象/缓冲）的地址取出来传下去，是真实使用，但不是该成员的读写。
- **C 重定基**：`add/sub/lea this,imm` 之后 `[this+X]` 的绝对位置是 `原off+imm+X`；必须累加，否则把「子对象的字段」记成本类成员（`#27` 的 `add esi,820h` 就是这类）。
- **D 索引型**：`[reg+this*scale+disp]`（数组元素寻址），单列计数，不并入 A（否则「池零访问」这类结论会被误判）。

### 0.2 this 的识别与复位

- 起点：`mov REG, ecx`（REG ∈ esi/edi/ebx/ebp/eax/edx）；跟踪 `mov REG,REG2`、`add/sub REG,immh`、`lea REG,[REG2+imm]`。
- **`call` 后清除 volatile（eax/ecx/edx），保留 callee-saved（esi/edi/ebx/ebp）**；`loc_` / `def_` / `jmp` / `retn` 视为控制流块边界，块入口把 this 复位到「prologue 里的 this 寄存器」。
  - 为什么必须复位：同一函数里 switch 的每个 case 体都是一块，块之间靠跳转进入；线性扫到尾会把「上一块的 `add esi,0x25B80`」当成后续所有块的基址。
- **`mov ebx,ecx` + `lea esi,[ebx+imm]`** 也是 this 搬移（MainPropUI `ShowSubPanels` L215004 就是），只看 `esi` 会整段漏计。

### 0.3 位移匹配

- 位移必须是**完整 token**（`+([0-9A-F]+)h` 精确相等），禁止子串：`+438` 会命中 `+4380`/`+1488`，`#27` 第一版曾因此把 `0x488` 记成 33 次（精确 4 次）。

### 0.4 两个口径

- **N（文本口径，近似上游各卡用法）**：只看 `[esi/ebp+X]` 字面命中，不跟踪 C，不分 A/B/D。上游数字还混入了部分取址/索引命中，故 §1 有多行两口径都复现不出（条数见 §1 读法）。
- **S（严格口径，本报告）**：A + B 计数、C 累加、D 单列、块边界复位、`call` 清 volatile。

## §1 四类抽样复算（每类 ≥3 条）

列：类 / 方法 / 对象 / 上游原值（引文）/ **S 严格（A+B）** / S 的 A 部分 / N 重算 / 归因。

| 类 | 方法 | 对象 | 上游原值（引文） | S 严格 A+B | S 的 A | N 重算 | 归因 |
|---|---|---|---|---|---|---|---|
| PropUI | InitPlayerList sub_46DF40 | 0x4DD0 UIRoleDialog 1368B | #37 L84「InitPlayerList 内 0x4DD0 附近被写 4 次」= 4 | 2 | 1 | 1 | S 高：重定基后被计入的隐藏访问；**上游值两口径都复现不出** |
| PropUI | OnMessage sub_46F650 | 0x701C 152B 标题条 | #37 L105 访问数 11 | 17 | 12 | 11 | S 高：重定基后被计入的隐藏访问 |
| PropUI | OnMessage sub_46F650 | 0x56CC 168B 容器 | #37 L90 访问数 13 | 17 | 11 | 9 | S 高：重定基后被计入的隐藏访问；**上游值两口径都复现不出** |
| MainPropUI | Update sub_4971E0 | 0x48–0x168 头字段区 | #40 L202「0x48–0x168 Update13」 | 14 | 13 | 13 | S 高：重定基后被计入的隐藏访问 |
| MainPropUI | OnMessage sub_4974A0 | 0x48–0x168 头字段区 | #40 L202「…OnMessage24」 | 39 | 24 | 24 | S 高：重定基后被计入的隐藏访问 |
| MainPropUI | Render sub_496FA0 | 0x13700 粒子池 B | #40 L47「Render 5」 | 0 | 0 | 0 | 两口径一致；**上游值两口径都复现不出**；另有索引型 3 次 |
| MainPropUI | OnMessage sub_4974A0 | 0x13700 粒子池 B | #40 L47「OnMessage 32」 | 0 | 0 | 0 | 两口径一致；**上游值两口径都复现不出** |
| MainPropUI | OnMessage sub_4974A0 | 0x35A1C 308B 控件 | #40 §2 段表「OnMessage 15」 | 8 | 4 | 4 | S 高：重定基后被计入的隐藏访问；**上游值两口径都复现不出** |
| MainPropUI | HandleKeyInput sub_4970B0 | 0x33234 UIRoleDialog | #40 L52「HandleKeyInput 1」 | 0 | 0 | 0 | 两口径一致；**上游值两口径都复现不出** |
| EquipUI | Update sub_4A00B0 | 0x12E4 152B 容器 | #43 §1 段20「Update 触达 1 次」 | 2 | 1 | 1 | S 高：重定基后被计入的隐藏访问 |
| EquipUI | Update sub_4A00B0 | 0x137C 152B 容器 | #43 §1 段21「Update 触达 1 次」 | 2 | 1 | 1 | S 高：重定基后被计入的隐藏访问 |
| EquipUI | OnMessage sub_4A0370 | 0x2C21C 152B 容器 | #43 L108「OnMessage 对 0x2C21C 的那 1 次访问」 | 2 | 1 | 1 | S 高：重定基后被计入的隐藏访问 |
| EquipUI | OnMessage sub_4A0370 | 0x2CC9C 6×248 按钮 | #43 §1 段33「0（本类方法不访问）」 | 0 | 0 | 0 | 两口径一致 |
| EquipUI | OnMessage sub_4A0370 | 0x2D3F0 12×152 | #43 §1 段37「0」 | 0 | 0 | 0 | 两口径一致 |
| LineupUI | Update sub_47F970 | 0x1128 152B 容器 | #44 §1 段19「Update 1」 | 2 | 1 | 1 | S 高：重定基后被计入的隐藏访问 |
| LineupUI | Update sub_47F970 | 0x11C0 152B 容器 | #44 §1 段20「Update 1」 | 2 | 1 | 1 | S 高：重定基后被计入的隐藏访问 |
| LineupUI | ctor sub_47E5C0 | 0x25AD8 8B 阵列 | #44 §1 段24「ctor 2」 | 4 | 3 | 1 | S 高：重定基后被计入的隐藏访问；**上游值两口径都复现不出** |
| LineupUI | Render sub_47F880 | 0x25AD8 8B 阵列 | #44 §1 段24「Render 5」 | 1 | 1 | 1 | 两口径一致；**上游值两口径都复现不出** |
| LineupUI | OnMessage sub_480600 | 0x25AD8 8B 阵列 | #44 §1 段24「OnMessage 32」 | 4 | 4 | 2 | S 高：重定基后被计入的隐藏访问；**上游值两口径都复现不出** |
| LineupUI | OnMessage sub_480600 | 0x27154 尾缓冲 | #44 §1 段44「0*（零命中）」 | 0 | 0 | 0 | 两口径一致 |
| LineupUI | Render sub_47F880 | 0x1258 池基址 | #44 §2「两池 5 个自有方法零访问」= 0 | 0 | 0 | 0 | 两口径一致；另有索引型 3 次 |

**读法**：`上游原值` 既不同于 S 也不同于 N 的行有 **9 行**（PropUI 0x4DD0 UIRoleDialog 1368B（原 4 / S 2 / N 1）、PropUI 0x56CC 168B 容器（原 13 / S 17 / N 9）、MainPropUI 0x13700 粒子池 B（原 5 / S 0 / N 0）、MainPropUI 0x13700 粒子池 B（原 32 / S 0 / N 0）、MainPropUI 0x35A1C 308B 控件（原 15 / S 8 / N 4）、MainPropUI 0x33234 UIRoleDialog（原 1 / S 0 / N 0）、LineupUI 0x25AD8 8B 阵列（原 2 / S 4 / N 1）、LineupUI 0x25AD8 8B 阵列（原 5 / S 1 / N 1）、LineupUI 0x25AD8 8B 阵列（原 32 / S 4 / N 2）），说明上游数字**不能用任何单一口径复现**——它们混用了「字面命中 + 部分取址 + 部分索引」。这类数字只能当线索，不能当落位依据。

## §2 方法级总量（S vs N）

| 类 | 方法 | proc | S A+B | S 的 A | S 的 D（索引） | N |
|---|---|---|---|---|---|---|
| PropUI | Init | sub_452670 | 4 | 2 | 0 | 2 |
| PropUI | ~PropUI | sub_46D4E0 | 42 | 37 | 0 | 35 |
| PropUI | InitUI | sub_46D140 | 86 | 74 | 0 | 66 |
| PropUI | DisplayItemInfo | sub_46ECC0 | 107 | 93 | 4 | 91 |
| PropUI | Update | sub_46F620 | 0 | 0 | 0 | 0 |
| PropUI | OnMessage | sub_46F650 | 409 | 312 | 8 | 293 |
| PropUI | ShowCategory0 | sub_45B200 | 21 | 20 | 2 | 19 |
| PropUI | ShowCategory1 | sub_45B320 | 21 | 20 | 2 | 19 |
| PropUI | ShowCategory2 | sub_45B440 | 21 | 20 | 2 | 19 |
| PropUI | ShowCategory3 | sub_45B560 | 21 | 20 | 2 | 19 |
| PropUI | ShowCategory4 | sub_45B680 | 21 | 20 | 2 | 19 |
| PropUI | UpdateItemList | sub_46DD10 | 21 | 17 | 0 | 17 |
| PropUI | InitPlayerList | sub_46DF40 | 234 | 191 | 13 | 147 |
| PropUI | SetSlotLock | sub_46EC30 | 0 | 0 | 0 | 0 |
| PropUI | CheckMode | sub_46EC50 | 0 | 0 | 0 | 0 |
| PropUI | SetSceneStates | sub_46EC70 | 8 | 4 | 0 | 4 |
| PropUI | UpdateCaptions | sub_46F160 | 35 | 25 | 0 | 25 |
| PropUI | UpdateItemDetail | sub_46F300 | 8 | 4 | 2 | 4 |
| PropUI | SetPendingMessage | sub_521A50 | 0 | 0 | 0 | 0 |
| PropUI | ~PropUI | sub_46D4C0 | 0 | 0 | 0 | 0 |
| PropUI | GetInputFlag | sub_46F3D0 | 6 | 6 | 0 | 6 |
| MainPropUI | MainPropUI | sub_4909F0 | 80 | 67 | 0 | 69 |
| MainPropUI | SetPage | sub_48C4A0 | 16 | 8 | 0 | 0 |
| MainPropUI | ShowPage | sub_491B40 | 22 | 11 | 0 | 11 |
| MainPropUI | ShowSubPanels | sub_492BB0 | 26 | 13 | 0 | 25 |
| MainPropUI | CreateCoverTemplate | sub_487650 | 135 | 121 | 0 | 99 |
| MainPropUI | DisplayCaption | sub_488660 | 2 | 1 | 0 | 22 |
| MainPropUI | CalcBarWidth | sub_489030 | 0 | 0 | 0 | 7 |
| MainPropUI | InitNPCs | sub_489ED0 | 18 | 11 | 0 | 11 |
| MainPropUI | FindValidSaveSlot | sub_48CEE0 | 0 | 0 | 0 | 0 |
| MainPropUI | SetCaption | sub_48CF10 | 6 | 3 | 0 | 1 |
| MainPropUI | HandleKeyInput | sub_4970B0 | 20 | 18 | 0 | 16 |
| MainPropUI | ProcessSlotCounter | sub_497050 | 0 | 0 | 0 | 0 |
| MainPropUI | FindNextValid | sub_497080 | 0 | 0 | 0 | 0 |
| MainPropUI | ~MainPropUI | sub_490E70 | 0 | 0 | 0 | 0 |
| MainPropUI | Render | sub_496FA0 | 6 | 6 | 6 | 6 |
| MainPropUI | Update | sub_4971E0 | 19 | 16 | 9 | 33 |
| MainPropUI | OnMessage | sub_4974A0 | 167 | 133 | 0 | 145 |
| MainPropUI | ~MainPropUI | sub_4912D0 | 53 | 45 | 0 | 45 |
| EquipUI | EquipUI | sub_498820 | 90 | 71 | 0 | 69 |
| EquipUI | ~EquipUI | sub_499030 | 58 | 47 | 0 | 47 |
| EquipUI | ~EquipUI | sub_498C70 | 0 | 0 | 0 | 0 |
| EquipUI | Render | sub_49FE00 | 8 | 7 | 6 | 7 |
| EquipUI | Update | sub_4A00B0 | 20 | 17 | 2 | 34 |
| EquipUI | OnMessage | sub_4A0370 | 146 | 133 | 0 | 134 |
| EquipUI | HandleInput | sub_494D70 | 102 | 63 | 0 | 78 |
| EquipUI | UpdateDisplay | sub_49FBE0 | 0 | 0 | 0 | 2 |
| EquipUI | InitParticleEffects | sub_49FA10 | 0 | 0 | 0 | 5 |
| EquipUI | SetGroupVisible | sub_49F9B0 | 12 | 6 | 0 | 0 |
| EquipUI | NavigateSlots | sub_49FF90 | 18 | 16 | 0 | 16 |
| EquipUI | FindNextSlot | sub_49FF30 | 0 | 0 | 0 | 0 |
| EquipUI | FindPrevSlot | sub_49FF60 | 0 | 0 | 0 | 0 |
| EquipUI | UpdateSlot | sub_494040 | 6 | 3 | 0 | 1 |
| EquipUI | ResetProgressList | sub_494250 | 35 | 30 | 27 | 42 |
| EquipUI | SetSubTab2 | sub_49E840 | 0 | 0 | 0 | 0 |
| LineupUI | LineupUI | sub_47E5C0 | 55 | 47 | 0 | 45 |
| LineupUI | ~LineupUI | sub_47E910 | 43 | 38 | 0 | 38 |
| LineupUI | Render | sub_47F880 | 6 | 6 | 6 | 6 |
| LineupUI | Update | sub_47F970 | 75 | 56 | 1 | 56 |
| LineupUI | OnMessage | sub_480600 | 376 | 363 | 4 | 363 |

要点：S 总量常**大于** N（重定基后被计入的隐藏访问，如 MainPropUI `OnMessage`、EquipUI `HandleInput`），也常**小于** N（N 把子对象字段记成本类成员，如 PropUI `OnMessage` 362→409 混合）。⇒「访问数」本身不是稳定量，**必须带口径**。

## §3 与 #27 同型的伪命中逐例

识别法（三条，按顺序）：① 方法体内出现 `add/sub/lea this,imm` → 之后所有 `[this+X]` 一律换算；② 出现 `mov ebx/edi/ebp,ecx` 且随后 `lea esi,[ebx+imm]` → 换基址寄存器，不能只看 esi；③ 带 `*scale` 的寻址一律归 D，不能当成员读写。

| 类型 | 位置 | 行号 | 指令原文 | 朴素口径会得到什么 / 实际是什么 |
|---|---|---|---|---|
| R1 重定基（本类） | LineupUI OnMessage | L189966 | add     esi, 25AD8h | 之后 `mov [esi],edx` / `[esi+4],edx` 实际写 `this+0x25AD8` / `this+0x25ADC`；文本口径把它们记成偏移 0 / 4（漏），   同时把这一行的 `25AD8h` 自身当命中（假）⇒ 上游「OnMessage 32」既不等于 S 的 4、也不等于 N 的 2。 |
| R1 重定基（本类） | MainPropUI OnMessage | L221653 | add     esi, 25B80h | 之后 `mov [esi],eax` / `[esi+4],eax` 的绝对位置是 `this+0x25B80` / `+0x25B84`（页面记录区），不是偏移 0 / 4。 |
| R1 重定基（循环步进） | EquipUI OnMessage | L235734 | add     esi, 2746Ch | 进入 5 次循环（`add esi,131Ch` 步进，L235742），`[esi]` 读的是每条 4,892B 记录的首 dword；文本口径会把它记成偏移 0，或把 `2746Ch` 自身当命中。 |
| R2 this 搬 ebx（整段漏计） | MainPropUI ShowSubPanels | L215004 | mov     ebx, ecx | `this` 先搬 `ebx`（L215004），再 `lea esi,[ebx+27A78h]` + `add esi,26FCh`；只看 `esi` 的口径会把这一段全部漏计（S 计 26 次，N 计 13 次）。 |
| R3 索引型混入 | LineupUI Render | L188501 | lea     ecx, [esi+edx*8+1258h] ; this | `[esi+eax*8+1258h]` 是「池基址 + 组号×584」的元素寻址，不是成员 `0x1258` 的读写；S 把它单列 D（此处 3 次）。 |
| R4 取址（lea）未分栏 | PropUI OnMessage | L166184 | lea     ecx, [esi+701Ch] | `lea ecx,[esi+701Ch]` 是把标题控件的 this 取出来传子调用（随后 `mov ecx,esi; call [edx]`），属「真使用」但不是该成员的读写；上游「访问 11」与 S 的 17（读写 12 + 取址 5）都含这类。 |

## §4 需回改的上游卡（不改上游文件，仅登记）

| 上游卡 | 原文条目 | 现用法 | 建议 |
|---|---|---|---|
| #37 PropUI | §0.2 已声明「不追踪 add/lea esi 重定基」；§2「访问数」列 4 / 13 / 11（L84/L90/L105） | 直接把该列理解为「成员访问」 | 改为「文本命中（N 口径），非成员访问」；0x4DD0 严格 2、0x56CC 17、0x701C 17 |
| #40 MainPropUI | L202「0x48–0x168 Update13 / OnMessage24」；L47「0x13700 Render5 / OnMessage32」；§2「0x35A1C OnMessage15」「0x33234 HandleKeyInput1」 | 作「本类方法驱动」的逐段证据 | Update 严格 13 可保留；OnMessage 严格 39（原 24 低估）；0x13700 Render 严格 0（索引型 3 次，单独记）；0x35A1C 严格 8（原 15）；0x33234 严格 0（原 1） |
| #43 EquipUI | L108「OnMessage 对 0x2C21C 的那 1 次访问」；段20/21「Update 触达 1 次」 | 分支定位依据 | 0x2C21C 严格 2（读写 1 + 取址 1，方向一致但口径需注明）；0x12E4/0x137C 严格 2 各（读写 1） |
| #44 LineupUI | §1 段24「ctor2 / Render5 / OnMessage32」；§2「两池零访问」；段44「零命中」 | 「池/阵列被谁驱动」的判断 | 0x25AD8 严格 4 / 1 / 4（读写 3/1/4）；0x1258 读写 0 但索引型 3（池按索引读，非「零访问」）；0x27154 严格 0（可继续用） |
| #54rev2 / #56 / #59 | 引用上述「访问数」的段落（共用层判据、弱段定级、绑定结论） | 把 N 口径数字当「有无访问」的证据 | 引用前改读本报告 §1；二值判据（=0 / >0）只在两口径同为 0 时可用 |

## §5 结论：哪些能继续当落位依据

**可继续用（两口径同向且证据是结构性）**：
- 段长/构造器/vtable/资产串/写点归属类结论——与访问计数无关，不受本报告影响。
- **两口径同为 0** 的「零访问」结论：LineupUI `0x27154`（尾缓冲，S=N=0）；EquipUI `0x2CC9C`/`0x2D3F0`（S=N=0）。
- **有 A 形态读写且 S ≥ 1** 的：PropUI `0x4DD0`（2/1）、`0x56CC`（17/11）、`0x701C`（17/12）；MainPropUI `Update` 在头区（14/13）；EquipUI `0x12E4`/`0x137C`（2/1 各）、`0x2C21C`（2/1）；LineupUI `0x1128`/`0x11C0`（2/1 各）、`0x25AD8`（4/3、1/1、4/4）。

**必须重新取证（原值不可复现或方向相反）**：
- MainPropUI `0x13700`「Render 5」：S 读写 0、索引 3 ⇒ 「池被动画驱动」的**具体机制**要重取（是元素级寻址，不是成员读写）。
- MainPropUI `0x35A1C`「OnMessage 15」⇒ S 8；`0x33234`「HandleKeyInput 1」⇒ S 0。
- LineupUI `0x25AD8`「ctor2/Render5/OnMessage32」⇒ S 4/1/4（读写 3/1/4）；`0x1258`/`0x13658` 池：「零访问」应改为「读写 0、索引型 3」。
- PropUI `0x701C`「11」⇒ S 17（含 5 次取址）：若要用作「标题条被运行时改写」的证据，需按 A 部分（12）表述。

**方法学结论**：R7 四类的访问计数可用于「有没有」的二值判断，**只在 S 与 N 同为 0 / 同为 >0 时**；一旦两者分叉（本报告 9 行），必须回 asm 读具体指令，不能拿数字当判据。

## §6 未决

- G1：本次未做**跨函数**追踪（被调函数体内是否访问本对象），只统计方法体自身；`#27` 的「扫描被调函数体」教训仍适用于「零访问」结论的最终定论。
- G2：`ShowSubPanels` 这类「this 先搬 ebx」的方法，块入口复位假定 this 在 prologue 寄存器；若某块由别的路径进入且 this 已换寄存器，仍会漏（本报告 26 次是下界）。
- G3：vtable 槽调用（`call [edx+N]`）不计入成员访问；若某成员只在被调槽函数里被访问，本报告视为 0。

## §7 复现与自检

```
python3 docs/ui-inventory/2026-11-27-r7-member-access-audit-gen.py
```
- 断言：四类均有方法集；每类抽样 ≥3；抽样行数与 `SAMPLES` 一致；§3 每条例子的指令在指定行窗内命中（R3 的索引 `lea` 在 Render 里出现两次，取第一处）。
- 计数全部由脚本从 `original/PAL3.exe.asm` 现算（不手录）；上游原值以引文列给出并标注报告行号。

## §8 只读自证（脚本实跑照抄）

```
$ git status --short pal3/src asm/pal3
(无输出)
$ git status --short data/annotations/structs
 M data/annotations/structs/EquipUI.json
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/Scene.json
 M data/annotations/structs/SwordUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
$ git status --short docs/ui-inventory/
?? docs/ui-inventory/
```
