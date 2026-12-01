# C11c 正名准备包（SwordUI 数据/标量留白 5 条）

- 卡：#165（只读，写面 `docs/ui-inventory/`）；本卡**不改** `data/annotations/`、不跑管线。
- 条目来源：`docs/ui-inventory/2026-11-27-rename-execution-plan.md:55`（#139 主表行）与 `:161`（卡定义行）：
  > | 19 | SwordUI | `0x0204`、`0x5548`、`0x5551`、`0x61AA8`、`0x62585` | m_unk_0x204 …（共 5） | 保留留白 + note | B/C（留白形） | … | 需补证据（见卡） | C11c |
  > | C11c | SwordUI 数据/标量留白 5 条 | 5 | `structs/SwordUI.json` | #91 严格口径 S 重取证 | 5 条给步长/循环上界/被调参数之一；否则留白+note |
- 宿主类：`SwordUI`（`binary_size` 402824、`base_size` 72、bases UIListBox、106 员 / 7 方法、vtable `0x56F29C`）。
- 生成器：本目录 `2026-11-28-r8-c11c-rename-pack-gen.py`；断言 17 条，未过即非零退出。

## §0 口径

- **扫描面**：本类 6 个方法体 `sub_4A6F10`(ctor) L244740–245139、`sub_4A7670`(~SwordUI) L245148–245165、`sub_4AAD90`(RenderSword) L249383–249868、`sub_4AD140`(Render) L252394–252706、`sub_4AD540`(Update) L252714–253240、`sub_4ADC30`(OnMessage) L253248–255327。
- **命中口径**：`[<寄存器>+<off>h]` 任意基址寄存器，按偏移区间 `[off, off+len)` 计；`lea` 单独标「取址」，既不算写也不算读。
- **证据等级**（不升级）：A=构造+消费双证；A-=构造/夹取+多处消费；B=单侧多处；B-=单侧一处；C=仅构造/写点或 0 命中；`inferred`=推断，不进 A/B/C。
- **回读**：每条把 `偏移+类型长度` 与 `structs/SwordUI.json` 的下一员起点、`census` 的洞区间逐条比对。
- **写面色**：本卡只产出报告与开卡草案，任何 JSON 改动留给定名卡。

## §1 批次与对象（行数=#139 该批条目数）

| # | 偏移 | 现长 | 现名 | 现类型 | 注解等级 | 本类写点 | 本类读点 | 本成员止点（span） | 其后 gap / 下一员 | 本成员落洞 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x000204` | 8 B | `m_unk_0x204` | `int[2]` | A- | 6 | 3 | 0x20C（span 8） | 下一员 0x20C（无 gap） | 否 |
| 2 | `0x005548` | 8 B | `m_unk_0x5548` | `unsigned char[8]` | C | 0 | 0 | 0x5550（span 8） | 下一员 0x5550（无 gap） | 否 |
| 3 | `0x005551` | 3 B | `m_unk_0x5551` | `unsigned char[3]` | A | 8 | 6 | 0x5554（span 3） | gap 5B → 0x5559 | 否 |
| 4 | `0x061AA8` | 40 B | `m_unk_0x61AA8` | `unsigned char[40]` | C | 0 | 0 | 0x61AD0（span 40） | 下一员 0x61AD0（无 gap） | 否 |
| 5 | `0x062585` | 3 B | `m_unk_0x62585` | `unsigned char[3]` | C | 0 | 0 | 0x62588（span 3） | 下一员 0x62588（无 gap） | 否 |

- `0x005551` 止于 `0x5554`，其后 `0x5554–0x5559` 的 **5B** 是既有 census 洞（`0x5554`–`0x5559`, 5B），**不属本成员**。

## §2 六列取证（写点/消费点原文）

| # | 偏移 | 现长 | 现名 | 写点 asm 原文+行号 | 消费点 asm 原文+行号 | 等级 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x000204` | 8 B | `m_unk_0x204` | `SwordUI(ctor)` L245123 `mov     [esi+208h], ebx`<br>`SwordUI(ctor)` L245124 `mov     [esi+204h], ebx`<br>`Update` L253039 `mov     [esi+208h], ebp`<br>…共 6 处 | `RenderSword` L249681 `mov     ecx, [esi+208h]`<br>`RenderSword` L249734 `mov     eax, [esi+208h]`<br>`RenderSword` L249735 `mov     ecx, [esi+204h]` | A- |
| 2 | `0x005548` | 8 B | `m_unk_0x5548` | —（本类 0 处；扫描面见 §0） | —（本类 0 处；扫描面见 §0） | C |
| 3 | `0x005551` | 3 B | `m_unk_0x5551` | `SwordUI(ctor)` L244806 `mov     [esi+5551h], bl`<br>`SwordUI(ctor)` L244807 `mov     byte ptr [esi+5552h], 1`<br>`SwordUI(ctor)` L244808 `mov     byte ptr [esi+5553h], 1`<br>…共 8 处 | `RenderSword` L249792 `mov     al, [esi+5553h]`<br>`Render` L252486 `mov     al, [esi+5553h]`<br>`Update` L252988 `mov     al, [esi+5553h]`<br>…共 6 处 | A |
| 4 | `0x061AA8` | 40 B | `m_unk_0x61AA8` | `SwordUI(ctor)` L245090 `lea     ecx, [esi+61AA8h]`（取址） | —（本类 0 处；扫描面见 §0） | C |
| 5 | `0x062585` | 3 B | `m_unk_0x62585` | —（本类 0 处；扫描面见 §0） | —（本类 0 处；扫描面见 §0） | C |

## §3 拟名与结论（三档）

| # | 偏移 | 现名 | 拟定 | 档位 | 依据 | 下一步取证 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x000204` | `m_unk_0x204` | `m_unk_0x204（保留）` | **需补证** | 与 0x208 成对：ctor L245123/245124 同置 0；Update L253039/253040 同置 ebp（本帧计数）；OnMessage L253326/253328 同清 0；RenderSword L249681/249734/249735 读作除数/被乘数算出三组平均值的居中偏移（`idiv`/`imul`），随后 `dword_C047A0` 夹在 1..0x14。相邻 0x20C–0x220 六员已是 `m_purgeEquipNum/m_purgeWeaponNum/m_avgWeaponWU/m_avgAdornWU/m_avgAdornFANG/m_avgDefFANG` ⇒ 0x208 是这些平均值的**分母（总数）**，0x204 是**每格尺寸/单位**。名仍属推断，保留留白并出补证卡。 | 取0x204/0x208 的真实赋值源（Update 之前谁写、ebp 取值）；再看 RenderSword 里 `(0x208/2*0x204)/4` 与 `dword_C047A0` 的几何含义；证据落在 asm 行即可定名 `m_nSwordUnitW/m_nSwordTotal` 类。 |
| 2 | `0x005548` | `m_unk_0x5548` | `m_unk_0x5548（保留）` | **建议保留占位** | 0x5548–0x554F 全部 8B 在本类 6 个方法体内 **0 命中**（含 lea）；0x5550 才是活字段 `m_IsMsg`。census 在此无洞 ⇒ 不是对齐缝，是未被本类方法体触碰的数据区。 | 若要动，须先找到写它的人（全库 `[reg+5548h]` 命中并回溯 this 归属）；当前判据不足，保留占位。 |
| 3 | `0x005551` | `m_unk_0x5551` | `m_unk_0x5551（保留）` | **需补证** | 三字节开关组：ctor L244806/244807/244808 置 `5551=bl`(0)、`5552=1`、`5553=1`；OnMessage 反复写 `5553`（L253351/L254233 置 1，L254313 置 0）与 `5552`（L253694 置 1、L253847 置 0）；RenderSword L249792、Render L252486、Update L252988/L253011 读 `5553` 决定走哪支分支。有读写双证，但缺「这三位分别代表什么状态」的语义锚（无资产串、无消息号映射表直证）。 | 把读 `5553` 的两支分支各自走的绘制/逻辑函数列出来（L249792 之后、L252486 之后），若一支是「剑列表刷新」另一支是「技能列表刷新」，可定 `m_bSwordDirty/m_bSkillDirty`；否则保留。 |
| 4 | `0x061AA8` | `m_unk_0x61AA8` | `m_unk_0x61AA8（保留）` | **建议保留占位** | ctor L245090–L245093 `lea ecx,[esi+61AA8h]` + `call sub_40CC60`；该函数体（asm L18251 起）是**纯 POD 初始化**：写 `[eax]`(byte)、`[+4/+8/+0C]=0`、`[+10]=-1`、`[+14]=dl`、`[+18/+1C/+20/+24]=0`，**无任何 vtable 写入** ⇒ 不是 UI 控件类，是 40B 数据块；紧随其后 0x61AD0/0x62028 是两个 `UIRoleDialog`(1,368B)。 | 要起名需找 40B 的消费者（谁读 `[+10]=-1` 这个哨兵或 `[+14]` 的 byte）；无消费者前保留。 |
| 5 | `0x062585` | `m_unk_0x62585` | `m_unk_0x62585（保留）` | **建议保留占位** | 对象尾 3B：上一员 `0x62584 m_bHasWeapon`(byte) 是活字段（Render L252407、OnMessage 多处读），0x62585–0x62587 在 6 个方法体 **0 命中**，紧随其后的 0x62588 是 `#70` 判定的激活标志字节 ⇒ 这 3B 是 1B 标志后的对齐 pad。 | 无需取证；保持占位，若将来有人写这 3B 再改判。 |

档位定义：**可立即开卡**=已有双证且命名不依赖推断；**需补证**=有读写但缺语义锚（写明缺哪条、去哪取）；**建议保留占位**=0 命中或纯数据/对齐，无命名价值。

## §4 回读校验（struct json × census）

| # | 偏移 | 类型长度 | 本成员止点 | span | offset+len==止点 | 下一员起点 | gap | 本成员落洞 | gap 洞 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x000204` | 8 | `0x20C` | 8 | ✅ | `0x20C` | 0 | 无 | 无 |
| 2 | `0x005548` | 8 | `0x5550` | 8 | ✅ | `0x5550` | 0 | 无 | 无 |
| 3 | `0x005551` | 3 | `0x5554` | 3 | ✅ | `0x5559` | 5 | 无 | 0x5554–0x5559（5B） |
| 4 | `0x061AA8` | 40 | `0x61AD0` | 40 | ✅ | `0x61AD0` | 0 | 无 | 无 |
| 5 | `0x062585` | 3 | `0x62588` | 3 | ✅ | `0x62588` | 0 | 无 | 无 |

- census `SwordUI`：size 402824、members 106、holes 8 段/536B。
- 本批 5 条**成员自身**均未落洞（它们已是注解成员，不是待填洞）；`0x5551` 之后 `0x5554–0x5559` 的 5B 是既有 census 洞，本批未处理，`0x5551` 的 span 只算到 `0x5554`。

## §5 影响面（改名成本）

- 计数口径（复跑命令见 §10）：`docs/**`、`data/annotations/structs/*.json`、`data/annotations/functions/*.json`、`pal3/src/**/*.h` 按**命中文件数**；`data/annotations/globals.json` 按 `str.count` 命中次数；全部排除本报告自身。
- 头文件一列预期为 **1**：成员声明只在其宿主类头文件 `pal3/src/Misc/SwordUI.h` 出现一次，改名随声明自动更新，不产生手改点。
- 实测（本卡跑）：`for n in 204 5548 5551 61AA8 62585; do grep -o "m_unk_0x$n" data/annotations/globals.json | wc -l; done` → 五条**全部 0**。旧稿里的「2」是把 `data/annotations/` 整目录命中文件数当成了 globals 命中，该口径已废弃。

| # | 现名 | docs（文件数） | structs（文件数） | methods（functions 文件数） | globals（globals.json 命中） | 头文件（pal3/src 文件数） | 是否动签名/发射 |
|---|---|---|---|---|---|---|---|
| 1 | `m_unk_0x204` | 6 | 1 | 0 | 0 | 1 | 不动签名/发射（该名只出现在成员声明、宿主头文件与文档中，改名随声明自动更新） |
| 2 | `m_unk_0x5548` | 6 | 1 | 0 | 0 | 1 | 不动签名/发射（该名只出现在成员声明、宿主头文件与文档中，改名随声明自动更新） |
| 3 | `m_unk_0x5551` | 7 | 1 | 0 | 0 | 1 | 不动签名/发射（该名只出现在成员声明、宿主头文件与文档中，改名随声明自动更新） |
| 4 | `m_unk_0x61AA8` | 7 | 1 | 0 | 0 | 1 | 不动签名/发射（该名只出现在成员声明、宿主头文件与文档中，改名随声明自动更新） |
| 5 | `m_unk_0x62585` | 7 | 1 | 0 | 0 | 1 | 不动签名/发射（该名只出现在成员声明、宿主头文件与文档中，改名随声明自动更新） |
## §6 同族/相邻成组扫

- **组 A `0x204`/`0x208`（int[2]）**：同组 8 个 int 成对使用——`0x204/0x208`（本批）+ `0x20C m_purgeEquipNum`、`0x210 m_purgeWeaponNum`、`0x214 m_avgWeaponWU`、`0x218 m_avgAdornWU`、`0x21C m_avgAdornFANG`、`0x220 m_avgDefFANG`。ctor L245123–L245130 八条同置 0（本批两条 + 六条），Update L253039–L253046 八条同置 ebp，OnMessage L253326–L253333 八条同清 0 ⇒ **同族结论一致：整组是「清空/重置同一批计数」**，`0x208` 在 RenderSword 里当除数、被六条命名成员共用，与「总数」语义自洽。
- **组 B `0x5548`/`0x5551`（字节区）**：`0x5548`(8B) 0 命中；`0x5550 m_IsMsg` 是活字段；`0x5551`(3B) 三字节开关（5551 一次写、5552 置位/清除、5553 多处读写）；`0x5559 m_IsCreateable`、`0x555A m_IsLunar`、`0x555B m_is3dLunar` 是相邻布尔族 ⇒ **本组结论一致：都是布尔/状态字节，但只有 0x5551 组有读写双证**。
- **组 C `0x61AA8`（40B 数据块）**：前邻 `0x61AA4 m_bDlgState`(int)、后邻 `0x61AD0 m_Dlg` 与 `0x62028 m_Msg`（两个 `UIRoleDialog` 1,368B）⇒ 40B 夹在对话框之间，是对话框状态数据而非控件。
- **组 D `0x62585`（尾 3B）**：`0x62580 m_nTailState`(int) + `0x62584 m_bHasWeapon`(byte) 后接 3B，对象止于 0x62588（激活标志）⇒ 对齐 pad。

（同族扫描口径：同组内「有证据/无证据」的判定必须一致，不能一条判留白、邻条判可命名。）

## §7 asm 原文抽样回读（12 条）

| # | 用途 | 函数 | 行号 | 原文 |
|---|---|---|---|---|
| 1 | 组 A 初写 | SwordUI(ctor) | L245123 | `mov     [esi+208h], ebx` |
| 2 | 组 A 初写 | SwordUI(ctor) | L245124 | `mov     [esi+204h], ebx` |
| 3 | 组 A 消费 | RenderSword | L249735 | `mov     ecx, [esi+204h]` |
| 4 | 组 A 消费 | RenderSword | L249681 | `mov     ecx, [esi+208h]` |
| 5 | 组 B 写 | SwordUI(ctor) | L244806 | `mov     [esi+5551h], bl` |
| 6 | 组 B 写 | SwordUI(ctor) | L244808 | `mov     byte ptr [esi+5553h], 1` |
| 7 | 组 B 消费 | Update | L252988 | `mov     al, [esi+5553h]` |
| 8 | 组 B 消费 | OnMessage | L254313 | `mov     byte ptr [esi+5553h], 0` |
| 9 | 组 C 构造 | SwordUI(ctor) | L245090 | `lea     ecx, [esi+61AA8h]` |
| 10 | 组 C 构造 | SwordUI(ctor) | L245093 | `call    sub_40CC60` |
| 11 | 组 D 相邻活字段 | Render | L252407 | `mov     al, [esi+62584h]` |
| 12 | 组 D 边界 | OnMessage | L253370 | `mov     [esi+62584h], al` |

## §8 结论与开卡草案

- **本批可立即开卡数：0**。5 条里没有一条同时满足「双证 + 语义锚 + 命名不依赖推断」：`0x5548`/`0x62585` 0 命中，`0x61AA8` 是 POD 数据块，`0x204`/`0x5551` 有读写但语义锚未落地。
- **建议开 2 张补证卡**（不直接改名），写面建议只碰 `docs/ui-inventory/`（取证）而非注解：

| 卡草案 | 标题 | 写面 | 验收口径 |
|---|---|---|---|
| S1 | `SwordUI 0x204/0x208` 双 int 语义补证（分母/单位） | `docs/ui-inventory/` | 找到 `0x204/0x208` 在 Update 之前的赋值源与 `ebp` 取值；给出「0x208 是六条 `m_avg*` 的分母」的直证行；仍无则明确「保留 `m_unk_0x204`」 |
| S2 | `SwordUI 0x5551` 三字节开关语义补证 | `docs/ui-inventory/` | 列 `5553` 两支分支各自调用的绘制/逻辑函数，给出「各自代表什么刷新状态」；给不出则保留 |
- **3 条建议保留占位**（无需开卡）：`0x5548`（0 命中）、`0x61AA8`（40B POD，无表无消费者）、`0x62585`（尾对齐 3B）。它们继续用 `m_unk_<offset>` + note，不进入正名批次。
- 若 PMO 要一次清掉占位，最小动作是给这 3 条在 `SwordUI.json` 的 source 里补一句「已按 §6 组扫判定为 0 命中/POD/对齐」，**不是改名**。

## §9 断言表（生成器实算）

| # | 断言 | 结果 |
|---|---|---|
| 1 | 方法边界可解析：SwordUI(ctor) (244740, 245139) | PASS |
| 2 | 方法边界可解析：RenderSword (249383, 249868) | PASS |
| 3 | 方法边界可解析：Render (252394, 252706) | PASS |
| 4 | 方法边界可解析：Update (252714, 253240) | PASS |
| 5 | 方法边界可解析：OnMessage (253248, 255327) | PASS |
| 6 | 方法边界可解析：~SwordUI (245148, 245165) | PASS |
| 7 | 条目数 = #139 C11c 的 5 条（实测 5） | PASS |
| 8 | 偏移集合与 #139 C11c 一致 | PASS |
| 9 | §1 数据行数 = 5 | PASS |
| 10 | 每条 offset + 类型长度 == 本成员止点 | PASS |
| 11 | 每条止点 ≤ 下一注解成员起点 | PASS |
| 12 | 凡有 gap 的条目，gap 必须已被 census 活登记为洞（否则失败） | PASS |
| 13 | methods 引用全 0（functions 目录无该名） | PASS |
| 14 | globals.json 命中全 0 | PASS |
| 15 | 头文件命中恰 1（仅宿主 SwordUI.h 的成员声明） | PASS |
| 16 | structs 命中恰 1（仅 SwordUI.json） | PASS |
| 17 | asm 原文抽样 ≥5 条（实测 12） | PASS |

## §10 边界与只读自证

- 本卡只读：写面仅 `docs/ui-inventory/`；未改 `data/annotations/`、未跑管线、未改 `pal3/src` / `asm/pal3`。
- 本卡不裁决归属与最终命名：拟名只是候选，采用与否由定名卡决定。
- 行号绑定本次扫描的 `original/PAL3.exe.asm` 版本；更新后重跑生成器即可。
- 复跑：`python3 docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-gen.py`。
- 输入快照：`SwordUI.json` sha256[:16] = `0bb8b312f6812545`，`census` mtime = 2026-11-29 13:14:33。
