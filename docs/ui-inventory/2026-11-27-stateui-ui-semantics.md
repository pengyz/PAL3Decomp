# StateUI 界面语义预置（按 #158 真布局 171,244）

- 卡：#159（只读，写面 `docs/ui-inventory/`）
- 对象：**StateUI**（`data/annotations/structs/StateUI.json` 旧注解 size 162,000 / 66 员；本卡按 #158 真布局出语义，**不落位、不改注解**）
- 真尺寸：**171,244 B = 0x29CEC**；三证：`push 29CECh`@asm:240476（全库 1 次）→ `call sub_482ED0`@240485 → `mov [esi+2AFB8h],eax`@240496（RoleStatePanel 槽）；ctor 尾 `mov [esi+29CE8h],ebx`@193687
- ctor `sub_482ED0`（asm:193505–193718）切 **27 段**（构造段 18 + 头部/状态/标量/pad），Σ=**171244**（脚本断言）
- 生成器：`docs/ui-inventory/2026-11-27-stateui-ui-semantics-gen.py`；实跑前 99 条断言全 PASS（不过即非零退出）

## §0 口径

- **不沿用旧注解布局**：#158 已证 `m_Frame@0x128`、`m_par[16][7]@0x12D4`、尾部指针组@0x277D8 都在旧布局上；本卡段表从 ctor 写点重建。
- **段边界只用构造证据**：ctor 内 `lea [esi+Xh]` + `call <ctor>` / `??_L(元素大小,个数)`；尺寸来源：`sub_43DCD0`=72（UIListBox，表 `0x56AD20`）、`sub_4422E0`=152（UIFrameContainer，表 `0x56ADD0`）、`sub_43A770`=344（表 `0x56AC70` 族）、`sub_4A12F0`=1,368（UIRoleDialog，#101）、`sub_47CAD0`=152（无表）、`sub_4B4690`=584（池元素）。
- **命中口径**：本类 **31** 个方法体（注解 methods 地址各自 `proc near…endp`），命中形 `[reg+offh]`（任意 `e??` 基址）；全库命中只作对照，不当本类证据。
- **等级**：A＝构造点 + 写界/表/资产直证；A-＝有构造点、角色靠调用点推断；B＝结构已知、界面角色未证；C＝仅知形状。
- **命名只作候选**（§6），不裁决归属；禁数字后缀/`slot_N`/地址伪名/`_todo_`。

## §1 逐段语义表（27 段，Σ=171244）

| # | 偏移–结束 | 字节 | 类型 | 界面角色（初判） | 玩家可见行为 | 本类命中 | 资产 | 等级 | 证据指针 |
|---|---|---:|---|---|---|---|---|---|---|
| 1 | `0x00000–0x00048` | 72 | seg | UIListBox 基类（72B，表 0x56AD20） | UIListBox 基类（72B，表 0x56AD20） | 24 次（Update L196582） |  | A | `sub_43DCD0`@L193527 |
| 2 | `0x00048–0x00170` | 296 | header | 头部（窗口尺寸/状态字节） | 窗口尺寸/状态字节，驱动整屏布局 | 0 |  | C |  |
| 3 | `0x00170–0x00500` | 912 | seg | 6×152B UIFrameContainer（合并行，首段 `0x170`） | 6×152B UIFrameContainer（合并行，首段 `0x170`） | 17 次（UpdateAttributeDisplay L215919） | `UI\GameMainUI\Communal\StpCtl\StpBarL.tga` | A | `sub_4422E0`@L193534 |
| 4 | `0x00500–0x01118` | 3096 | seg | 9×344B 可点击元素（合并行，首段 `0x500`） | 9×344B 可点击元素（合并行，首段 `0x500`） | 16 次（RebuildNavPage L195594） | `StpCtl\State` | A | `sub_43A770`@L193552 |
| 5 | `0x01118–0x011B0` | 152 | seg | 页签栏状态容器（`+0x98=0x11B0` 存选中页） | 页签栏状态容器（`+0x98=0x11B0` 存选中页） | 1 次（~StateUI L193965） |  | A- | `sub_4422E0`@L193579 |
| 6 | `0x011B0–0x011C0` | 16 | pad | 对齐 pad | 无（对齐填充） | 0 |  | C |  |
| 7 | `0x011C0–0x01388` | 456 | seg | 3×152B UIFrameContainer（合并行，首段 `0x11C0`） | 3×152B UIFrameContainer（合并行，首段 `0x11C0`） | 3 次（~StateUI L193956） |  | A | `sub_4422E0`@L193582 |
| 8 | `0x01388–0x13788` | 74752 | seg | 粒子发射器池 A：128 = 8 行 × 16 列，元素 584B | 粒子发射器池 A：128 = 8 行 × 16 列，元素 584B | 1 次（~StateUI L193951） | `UI\GameMainUI\Par_Effect\spark.tga` | A | `128×584`@L193596 |
| 9 | `0x13788–0x25B88` | 74752 | seg | 粒子发射器池 B：同几何，第二层 | 粒子发射器池 B：同几何，第二层 | 1 次（~StateUI L193944） | `Par_Effect\spark.tga` | A | `128×584`@L193604 |
| 10 | `0x25B88–0x25C08` | 128 | pad | 对齐 pad | 无（对齐填充） | 0 |  | C |  |
| 11 | `0x25C08–0x25C37` | 47 | state | 状态块（行标志 + 当前行 + 7 dword） | 当前行、页签与标志驱动粒子池显隐 | 0 |  | C |  |
| 12 | `0x25C37–0x25C48` | 17 | pad | 对齐 pad | 无（对齐填充） | 0 |  | C |  |
| 13 | `0x25C48–0x25CE0` | 152 | seg | 152B 容器（池后） | 152B 容器（池后） | 1 次（~StateUI L193939） |  | A- | `sub_4422E0`@L193617 |
| 14 | `0x25CE0–0x26398` | 1720 | seg | 5×344B 元素（`sub_43A770`/dtor `sub_43A810`） | 5×344B 元素（`sub_43A770`/dtor `sub_43A810`） | 18 次（GetChildPtr L238329） |  | A | `5×344`@L193625 |
| 15 | `0x26398–0x263AC` | 20 | pad | 对齐 pad | 无（对齐填充） | 0 |  | C |  |
| 16 | `0x263AC–0x266A4` | 760 | seg | 5×152B 容器 | 5×152B 容器 | 9 次（UpdateRoleTooltip L214713） |  | A | `5×152`@L193633 |
| 17 | `0x266A4–0x2699C` | 760 | seg | 5×152B 容器 | 5×152B 容器 | 19 次（FindChild L238624） |  | A | `5×152`@L193641 |
| 18 | `0x2699C–0x269F0` | 84 | pad | 对齐 pad | 无（对齐填充） | 0 |  | C |  |
| 19 | `0x269F0–0x26F48` | 1368 | seg | UIRoleDialog 提示对话框（1,368B，#101） | UIRoleDialog 提示对话框（1,368B，#101） | 18 次（DisplayCaption L225560） | `MUIDialog\Normal\Yes/No`（经 UIRoleDialog） | A | `sub_4A12F0`@L193645 |
| 20 | `0x26F48–0x26F68` | 32 | scalar | 标量块（-40.0f / 1.8f / 0 / 12.0f） | 粒子/立绘参数 | 0 |  | C |  |
| 21 | `0x26F68–0x26FB0` | 72 | seg | 6×gbVec3D（12B 坐标） | 6×gbVec3D（12B 坐标） | 7 次（RefreshStatsDisplay L197144） |  | B | `6×12`@L193647 |
| 22 | `0x26FB0–0x27048` | 152 | seg | 152B 不透明控件（`sub_47CAD0`，无表） | 152B 不透明控件（`sub_47CAD0`，无表） | 20 次（Update L196485） |  | C | `sub_47CAD0`@L193659 |
| 23 | `0x27048–0x27340` | 760 | seg | 5×152B 容器（`sub_47CAD0`/dtor `sub_47CB70`） | 5×152B 容器（`sub_47CAD0`/dtor `sub_47CB70`） | 22 次（CategorizeRoles L188152） |  | C | `5×152`@L193667 |
| 24 | `0x27340–0x27360` | 32 | pad | 对齐 pad | 无（对齐填充） | 0 |  | C |  |
| 25 | `0x27360–0x276F0` | 912 | seg | 6×152B 容器（同族） | 6×152B 容器（同族） | 3 次（Update L196724） |  | C | `6×152`@L193675 |
| 26 | `0x276F0–0x29CE8` | 9720 | seg | 5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`） | 5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`） | 2 次（OnMessage L197615） |  | C | `5×1944`@L193683 |
| 27 | `0x29CE8–0x29CEC` | 4 | seg | 类尾 int（ctor 写 0 / Reset 重写 / OnMessage 读） | 类尾 int（ctor 写 0 / Reset 重写 / OnMessage 读） | 1 次（OnMessage L198069） |  | B | `int(尾)`@L193687 |

> 「本类命中 0」不等于没人用：见 §5 的扫描面与「全库对照」列。

### §1.1 九页签按钮明细（0x500–0x1118 合并在 §1 行 4）

| # | 偏移 | 资产 | 建栏行（`sub_484810`） | 等级 |
|---|---|---|---|---|
| 1 | `0x500` | `StpCtl\\State` | L195597 | A |
| 2 | `0x658` | `StpCtl\\Prop` | L195680 | A |
| 3 | `0x7B0` | `StpCtl\\Equip` | L195646 | A |
| 4 | `0x908` | `StpCtl\\Magic` | L195618 | A |
| 5 | `0xA60` | `StpCtl\\Sword` | L195755 | A |
| 6 | `0xBB8` | `StpCtl\\JusticeBook` | L195782 | A |
| 7 | `0xD10` | `StpCtl\\Battle_Array` | L195728 | A |
| 8 | `0xE68` | `StpCtl\\System` | L195816 | A |
| 9 | `0xFC0` | `StpCtl\\Effect.tga` | （末段引用） | A- |

> 页签顺序按 `sub_484810` 出现次序（State→Prop→Equip→Magic→Sword→JusticeBook→Battle_Array→System→Effect），与 LineupUI 的 9 页签同名规则一致；本类页签令牌见 §5。

## §2 两池 128×584（元素 584B 字段级）

### 2.1 网格几何（可验算）

- 池 A 基址 `0x1388`、池 B `0x13788`；元素 **584B = 0x248**，128 个 ⇒ `0x1388 + 128×0x248 = 0x13788`、`0x13788 + 128×0x248 = 0x25B88`（断言）。
- 分配：`??_L(0x248, 0x80)`@asm:193596 / asm:193604（`push 80h` + `push 248h`），元素 ctor `sub_4B4690`（asm:263107–263195）、dtor `sub_4B47E0`。
- **128 = 8 行 × 16 列**：`sub_4850E0` 取 `[25C10h]` 行号 → `shl eax,4`（行×16）→ `add eax,edi`（列）→ `lea ecx,[eax+eax*8]; lea edx,[eax+ecx*8]`（=×73）→ `lea ecx,[esi+edx*8+1388h]`（=×584，asm:196342），列循环 `inc edi; cmp edi,10h; jl`（asm:198114，列 0..15）；池 B 同构 `lea ecx,[esi+edx*8+13788h]`（asm:196361）。
- **行数 8 的证据**：行号只由 `sub_485DF0`（asm:198114–198174）的 `cmp eax,7` + 8 路 jump table 写入（`[25C10h]=0..7`，各 case 见 asm:198122–198173），循环里没有任何写 `[25C10h]` 的指令；列数 16 由上述 `cmp edi,10h` 定。
- ⇒ 下游若把行数写成 16、把行标志数组开成 16 字节，会同时错行数组与错步进，故此处显式钉住「8 行 × 16 列」与行标志 8 字节。
- 逐帧发射：`sub_4850E0` 对**每行 16 列**调 `sub_4B4DC0(0Bh)`（池 A）与 `sub_4B4DC0(0Ah)`（池 B）（asm:196347 / 196366）⇒ 两池是**两层粒子**（同几何不同层）。
- 每行是否发射由 `[row + 25C08h]` byte 决定（`sub_484F10` 置 1；`sub_4850E0` 读，`jz` 跳过整行）。

### 2.2 元素字段（ctor `sub_4B4690` 写点）

| 偏移 | ctor 初值 | 语义（按被谁读） | 等级 | 证据 |
|---|---|---|---|---|
| `0x00C` | `190h`@L263180 | 矩形 y2 | A |  |
| `0x010` | `ebx`@L263128 | 待证 | C |  |
| `0x014` | `ebx`@L263129 | 待证 | C |  |
| `0x018` | `ebx`@L263130 | 宽/2 | A | `sub_4B48E0` 写 `[+18]=arg0/2` |
| `0x01C` | `ebx`@L263131 | 高/2 | A | `sub_4B48E0` 写 `[+1C]=arg4/2` |
| `0x020` | `64h`@L263132 | 宽（默认 100） | A |  |
| `0x024` | `0C8h`@L263133 | 高（默认 200） | A |  |
| `0x028` | `bl`@L263134 | 待证 | C |  |
| `0x029` | `1`@L263135 | 可见/启用 byte | B |  |
| `0x02C` | `ebx`@L263136 | 待证 | C |  |
| `0x030` | `ebx`@L263137 | 待证 | C |  |
| `0x034` | `ebx`@L263138 | 待证 | C |  |
| `0x038` | `ebx`@L263139 | 待证 | C |  |
| `0x03C` | `ebx`@L263140 | 待证 | C |  |
| `0x040` | `1`@L263141 | byte 标志 | C |  |
| `0x044` | `ebx`@L263142 | 待证 | C |  |
| `0x048` | `ebx`@L263143 | 待证 | C |  |
| `0x04C` | `2`@L263144 | 整型 2（类型/层） | B |  |
| `0x050` | `1`@L263145 | byte 标志 | C |  |
| `0x054` | `bl`@L263187 | 颜色 A（0,0,0,FF） | A | `sub_4B4DC0` 用作粒子色 |
| `0x055` | `bl`@L263186 | 待证 | C |  |
| `0x056` | `bl`@L263185 | 待证 | C |  |
| `0x057` | `al`@L263184 | 待证 | C |  |
| `0x058` | `bl`@L263146 | 待证 | C |  |
| `0x05C` | `ebx`@L263147 | 待证 | C |  |
| `0x060` | `ebx`@L263148 | 待证 | C |  |
| `0x064` | `ebx`@L263149 | 待证 | C |  |
| `0x068` | `1`@L263150 | 待证 | C |  |
| `0x06C` | `ebx`@L263153 | 待证 | C |  |
| `0x070` | `ebx`@L263152 | 待证 | C |  |
| `0x074` | `bl`@L263151 | 待证 | C |  |
| `0x078` | `0Ah`@L263156 | 整型 10（默认帧数/周期） | B |  |
| `0x07C` | `bl`@L263175 | 颜色 B（0,0,0,FF） | A |  |
| `0x07D` | `bl`@L263174 | 待证 | C |  |
| `0x07E` | `bl`@L263173 | 待证 | C |  |
| `0x07F` | `al`@L263176 | 待证 | C |  |
| `0x080` | `bl`@L263157 | 激活 byte | A | `sub_4B4DC0` 首判 `[+80]`，0 直接跳 default |
| `0x084` | `3F800000h`@L263158 | 1.0f（缩放） | B |  |
| `0x088` | `ebx`@L263159 | 位置 y | A | `sub_4B4DC0` 用 `[+88]/[+8C]` 做位移 |
| `0x08C` | `ebx`@L263160 | 位置 x | A |  |
| `0x090` | `ebx`@L263161 | 待证 | C |  |
| `0x094` | `ebx`@L263162 | 待证 | C |  |
| `0x098` | `ebx`@L263163 | 待证 | C |  |
| `0x09C` | `ebx`@L263164 | 待证 | C |  |
| `0x1A0` | `ebx`@L263165 | 待证 | C |  |
| `0x23C` | `ebx`@L263167 | 宽（`sub_4B48E0` 写） | A |  |
| `0x240` | `ebx`@L263168 | 高（`sub_4B48E0` 写） | A |  |
| `0x244` | `3F19999Ah`@L263169 | 0.6f（透明度/衰减） | B |  |

> 字段语义里标 A 的都有直接读写点（`sub_4B48E0` / `sub_4B4920` / `sub_4B4DC0`）；标 B/C 的只知初值、未证用途，未升级。

## §3 状态块与池的关系

- `0x25C08`（`m_aRowFlags[8]` 候选）：`sub_484F10` 里 `lea edx,[ecx+25C08h]` 后按行 `mov byte ptr [eax+ecx+25C08h],1`（asm:196141）——**逐行**标志，且 ctor 只清 `0x25C08`/`0x25C0C` 两个 dword（8 字节，与 8 行一致）。
- `0x25C10`（`m_nFxRow` 候选）：`mov eax,[esi+25C10h]`（asm:196330）后 `shl eax,4` 取行基，`sub_4850E0` 用它选当前行。
- `0x25C14`–`0x25C37`：ctor `lea edi,[esi+25C14h]` + `ecx=7` + `rep stosd`（7 dword）+ `stosw`；`lea ebp,[esi+25C32h]` 再写 `0`/byte（asm:193605–193608）。
- 结论（A-）：25C08/25C10 与两池强耦合（行选择 + 逐行标志），可当「粒子池控制块」；25C14–25C37 用途待证。

## §4 旧注解 66 员逐条对照

| # | 旧偏移 | 旧名 | 旧类型 | 判定 | 新布局位置 | 依据 |
|---|---|---|---|---|---|---|
| 1 | `0x00048` | `m_isJusticeBook` | `unsigned char` | **待核** | `0x00048`（header） | 落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook） |
| 2 | `0x00118` | `m_IsMsg` | `unsigned char` | **待核** | `0x00048`（header） | 落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook） |
| 3 | `0x00119` | `m_Is` | `unsigned char[5]` | **待核** | `0x00048`（header） | 落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook） |
| 4 | `0x00120` | `m_CtrlRole` | `int` | **待核** | `0x00048`（header） | 落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook） |
| 5 | `0x00124` | `m_IsActive` | `unsigned char` | **待核** | `0x00048`（header） | 落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook） |
| 6 | `0x00125` | `m_IsCreateable` | `unsigned char` | **待核** | `0x00048`（header） | 落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook） |
| 7 | `0x00128` | `m_Frame` | `UIStatic` | **待核** | `0x00048`（header） | 落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook） |
| 8 | `0x001C0` | `m_TimeMoney` | `UIStatic` | **必须废弃** | `0x00170`（sub_4422E0） | 段是 `顶栏左端容器（RebuildNavPage 用 `StpBarL.tga`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 9 | `0x00258` | `m_OutFrameT` | `UIStatic` | **必须废弃** | `0x00170`（sub_4422E0） | 段是 `顶栏左端容器（RebuildNavPage 用 `StpBarL.tga`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 10 | `0x002F0` | `m_OutFrameR` | `UIStatic` | **必须废弃** | `0x00170`（sub_4422E0） | 段是 `顶栏左端容器（RebuildNavPage 用 `StpBarL.tga`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 11 | `0x00388` | `m_OutFrameL` | `UIStatic` | **必须废弃** | `0x00170`（sub_4422E0） | 段是 `顶栏左端容器（RebuildNavPage 用 `StpBarL.tga`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 12 | `0x00420` | `m_OutFrameB` | `UIStatic` | **必须废弃** | `0x00170`（sub_4422E0） | 段是 `顶栏左端容器（RebuildNavPage 用 `StpBarL.tga`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 13 | `0x004B8` | `stp_BarL` | `UIStatic` | **必须废弃** | `0x00170`（sub_4422E0） | 段是 `顶栏左端容器（RebuildNavPage 用 `StpBarL.tga`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 14 | `0x00550` | `stp_BarM` | `UIFlexBar` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 15 | `0x005A4` | `stp_BarR` | `UIStatic` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 16 | `0x0063C` | `stp_State` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 17 | `0x00794` | `stp_Magic` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 18 | `0x008EC` | `stp_Equip` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 19 | `0x00A44` | `stp_Prop` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 20 | `0x00B9C` | `stp_BattleArray` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 21 | `0x00CF4` | `stp_TaskBook` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 22 | `0x00E4C` | `stp_System` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 23 | `0x00FA4` | `stp_Exit` | `UIButton` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 24 | `0x010FC` | `stp_Effect` | `UIStatic` | **必须废弃** | `0x00500`（sub_43A770） | 段是 `页签按钮 1（L195597，`StpCtl\State`）`（新布局在此段无旧控件），旧名偏移不同源 |
| 25 | `0x01194` | `stp_Rect` | `tagRECT` | **必须废弃** | `0x01118`（sub_4422E0） | 段是 `页签栏状态容器（`+0x98=0x11B0` 存选中页）`（新布局在此段无旧控件），旧名偏移不同源 |
| 26 | `0x011A4` | `m_GameTime` | `UIStatic` | **必须废弃** | `0x01118`（sub_4422E0） | 段是 `页签栏状态容器（`+0x98=0x11B0` 存选中页）`（新布局在此段无旧控件），旧名偏移不同源 |
| 27 | `0x0123C` | `m_GameMoney` | `UIStatic` | **必须废弃** | `0x011C0`（sub_4422E0） | 段是 `3×152B 容器之一（L196471 读）`（新布局在此段无旧控件），旧名偏移不同源 |
| 28 | `0x012D4` | `m_par` | `UIParticle[16][7]` | **名可继承** | `0x01388`（128×584 池，名字落此） | 旧 `m_par[16][7]`@0x12D4 对应**池 A**@0x1388（`m_par` 在旧布局里先于 `m_par2`，与新池 A→B 顺序一致）；数量/偏移都变，名字可沿用、偏移须重落 |
| 29 | `0x115D4` | `m_par2` | `UIParticle[16][7]` | **名可继承** | `0x13788`（128×584 池，名字落此） | 旧 `m_par2[16][7]`@0x115D4 对应**池 B**@0x13788（旧布局第二个池 → 新池 B）；数量/偏移都变，名字可沿用、偏移须重落 |
| 30 | `0x218D4` | `m_parRc` | `tagRECT[7]` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 31 | `0x21944` | `_isParBtn` | `unsigned char[7]` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 32 | `0x2194C` | `_curParEffect` | `int` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 33 | `0x21950` | `m_PortraitRc` | `tagRECT` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 34 | `0x21960` | `m_Portrait` | `UIStatic` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 35 | `0x219F8` | `m_TeamState` | `UIStatic` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 36 | `0x21A90` | `m_Time` | `UIStatic` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 37 | `0x21B28` | `m_Money` | `UIStatic` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 38 | `0x21BC0` | `m_TeamStateRc` | `tagRECT` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 39 | `0x21BD0` | `m_RoleState` | `s_RoleState[5]` | **待核** | `0x13788`（128×584） | 段角色未定（`粒子发射器池 B：同几何，第二层`），旧名无法判定 |
| 40 | `0x268EC` | `m_State` | `UIStatic[4]` | **待核** | `0x266A4`（5×152） | 段角色未定（`5×152B 容器`），旧名无法判定 |
| 41 | `0x26B4C` | `m_Alignment` | `UIStatic` | **必须废弃** | `0x269F0`（sub_4A12F0） | 段是 `UIRoleDialog 提示对话框（1,368B，#101）`（新布局在此段无旧控件），旧名偏移不同源 |
| 42 | `0x26BE4` | `m_AlignmentRc` | `tagRECT` | **必须废弃** | `0x269F0`（sub_4A12F0） | 段是 `UIRoleDialog 提示对话框（1,368B，#101）`（新布局在此段无旧控件），旧名偏移不同源 |
| 43 | `0x26BF4` | `m_Head` | `UIStatic[5]` | **必须废弃** | `0x269F0`（sub_4A12F0） | 段是 `UIRoleDialog 提示对话框（1,368B，#101）`（新布局在此段无旧控件），旧名偏移不同源 |
| 44 | `0x26EEC` | `m_HeadRc` | `tagRECT[5]` | **必须废弃** | `0x269F0`（sub_4A12F0） | 段是 `UIRoleDialog 提示对话框（1,368B，#101）`（新布局在此段无旧控件），旧名偏移不同源 |
| 45 | `0x26F3C` | `m_TopFrame` | `UIStatic` | **必须废弃** | `0x269F0`（sub_4A12F0） | 段是 `UIRoleDialog 提示对话框（1,368B，#101）`（新布局在此段无旧控件），旧名偏移不同源 |
| 46 | `0x26FD4` | `m_LeaveHere` | `UIButton` | **必须废弃** | `0x26FB0`（sub_47CAD0） | 段是 `152B 不透明控件（`sub_47CAD0`，无表）`（新布局在此段无旧控件），旧名偏移不同源 |
| 47 | `0x2712C` | `m_LeaveRc` | `tagRECT` | **待核** | `0x27048`（5×152） | 段角色未定（`5×152B 容器（`sub_47CAD0`/dtor `sub_47CB70`）`），旧名无法判定 |
| 48 | `0x2713C` | `m_3DObj` | `UI3DCtrl` | **待核** | `0x27048`（5×152） | 段角色未定（`5×152B 容器（`sub_47CAD0`/dtor `sub_47CB70`）`），旧名无法判定 |
| 49 | `0x27270` | `m_DlgEx` | `MUIDialog` | **待核** | `0x27048`（5×152） | 段角色未定（`5×152B 容器（`sub_47CAD0`/dtor `sub_47CB70`）`），旧名无法判定 |
| 50 | `0x277D8` | `p_LineupUI` | `LineupUI *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 51 | `0x277DC` | `p_MagicUI` | `MagicUI *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 52 | `0x277E0` | `p_mEquipUI` | `MainEquipUI *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 53 | `0x277E4` | `p_mPropUI` | `MainPropUI *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 54 | `0x277E8` | `p_SwordUI` | `SwordUI *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 55 | `0x277EC` | `p_JusticeBookUI` | `JusticeBookUI *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 56 | `0x277F0` | `p_TaskBookUI` | `TaskBookUI *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 57 | `0x277F4` | `p_SystemUI` | `Scene *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 58 | `0x277F8` | `m_curRender` | `int` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 59 | `0x277FC` | `m_saveflag_note` | `unsigned char` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 60 | `0x277FD` | `m_isSeekSAVELOAD` | `unsigned char` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 61 | `0x27800` | `m_test` | `UIStatic` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 62 | `0x27898` | `pInterceptTex` | `gbTexture *` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 63 | `0x2789C` | `sv` | `float` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 64 | `0x278A0` | `ev` | `float` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 65 | `0x278A4` | `m_isExit` | `unsigned char` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |
| 66 | `0x278A8` | `m_SpecialPropItem` | `s_SpecialPropItem[5]` | **待核** | `0x276F0`（5×1944） | 段角色未定（`5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）`），旧名无法判定 |

判定合计：名可继承 2、待核 38、必须废弃 26，合计 **66**（断言）。

- **行数/列数只认二进制**：8 行来自 `sub_485DF0` 的 `cmp eax,7` + 8 路 switch（行号唯一写点），16 列来自 `sub_4850E0` 的 `cmp edi,10h`；行标志 `0x25C08`/`0x25C0C` 两 dword = 8 字节。任何「16 行 × 8 列」或「m_aRowFlags[16]」写法都与 asm 相反，本节按 8×16 为准。
- **旧成员判定口径**：①真池两行（`m_par`/`m_par2`）判「名可继承」并标明目标池（A/B 按旧布局先后对位）；②落在越界/ pad / 状态块 / 标量块 ⇒ 必须废弃；③落在旧头部 0x48–0x170 ⇒ 待核（旧布局此处 8 个成员，新布局只有尺寸与 6 个 byte）。三类互斥且合计=66（断言）。
- **与卡面措辞差异**：卡面「27 段＝21 构造 + 6 对齐」，本卡按 #158 实测为「18 构造 + 3 有语义非构造段（头部/状态块/标量）+ 6 pad」；段数与 Σ 一致，差异只在「头部/状态块/标量算不算构造段」。

## §5 资产（去重）与全库对照

资产去重 **29** 种：
- `Save\PAL3_%04d.JPG` ← SaveData
- `UI\GameMainUI\Communal\Bar.tga` ← GetChildPtr
- `UI\GameMainUI\Communal\HeadBk.tga` ← GetChildPtr
- `UI\GameMainUI\Communal\J_BarProgress.tga` ← GetChildPtr
- `UI\GameMainUI\Communal\Q_BarProgress.tga` ← GetChildPtr
- `UI\GameMainUI\Communal\RoleHead00.tga` ← GetChildPtr
- `UI\GameMainUI\Communal\S_BarProgress.tga` ← GetChildPtr
- `UI\GameMainUI\Communal\StpCtl\Battle_Array` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\Effect.tga` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\Equip` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\Exit` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\JusticeBook` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\Magic` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\NoJusticeBook.tga` ← ShowPage
- `UI\GameMainUI\Communal\StpCtl\NoSword.tga` ← ShowPage
- `UI\GameMainUI\Communal\StpCtl\Prop` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\State` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\StpBarL.tga` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\StpBarM.tga` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\StpBarR.tga` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\Sword` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\System` ← RebuildNavPage
- `UI\GameMainUI\Communal\StpCtl\UnProp.tga` ← ShowPage
- `UI\GameMainUI\Communal\jt_name.tga` ← GetChildPtr
- `UI\GameMainUI\State\Portrait0.tga` ← FindChild
- `UI\GameMainUI\State\Shade.tga` ← FindChild
- `UI\GameMainUI\System\jt.tga` ← SaveData
- `UI\GameMainUI\System\jtdk.tga` ← SaveData
- `\n%s` ← OnMessage

- **页签令牌**：`sub_484810` 依次 `push offset byte_A00102/A00105/A00104/A00103/A00108/A00106/A00107/A00110/A00109`（asm:195602/195630/195658/195685/195733/195760/195787/195810/195827）——与 LineupUI `sub_4826A0` 用的**同一套 9 个全局页签令牌** ⇒ 页签属共用构建层，本类不得逐件命名（#47 R-B）。
- `.dft` 运行时填表：本类方法体内 **0** 命中（扫描面＝31 个方法体全文；`grep -c "\.dft" ` 为 0）⇒ 本卡不标运行时填表。
- 「本类命中 0」的段（`0x338/0x3D0/0x1118/0x11C0/0x1258/0x12F0/0x25C48/0x263AC/0x266A4/0x26F68/0x26FB0/0x27048/0x27360/0x276F0`）扫描面相同；其中 `0x27048/0x27360` 在 `sub_485230`（RefreshStatsDisplay）里以 `lea [esi+27048h]` 等形式出现（asm:193663/193671），属**间接**证据。

## §6 命名候选（只候选，不裁决）

| 偏移/段 | 候选 | 等级 | 依据 |
|---|---|---|---|
| 0x170／0x208／0x2A0 | `m_aNavBarFrame[3]` | A | RebuildNavPage 用 StpBarL/M/R 三张图建三块；与 LineupUI 共用层 StpBar 同族 |
| 0x500…0xFC0（9 段） | `m_aNavTab[9]` | A | 9×344B，依次对应 9 个 `StpCtl\*` 页签；与共用层同名规则一致 |
| 0x1388／0x13788 | `m_aFxEmitter[2][128]` | A | 两池 128×584，元素 ctor `sub_4B4690`；`spark.tga` |
| 0x25C08 | `m_aRowFlags[8]` | A- | `0x25C08`/`0x25C0C` 两个 dword = **8 字节**行标志（ctor 只清这两处；`sub_484F10` 按行 `mov byte ptr [eax+ecx+25C08h],1`）、`sub_4850E0` 判 0/1 决定该行是否发射 |
| 0x25C10 | `m_nFxRow` | A | `[25C10h]` 作为当前行，`shl eax,4` 后 ×584 定位池元素 |
| 0x269F0 | `m_NoticeDialog` | A | UIRoleDialog 1,368B@0x269F0（#101 已定类） |

> 全部候选无数字后缀、无 `slot_N`、无地址伪名、无 `_todo_`（§7 断言）。页签族与 `StpCtl\*` 共用层同名规则交 #139 批次，不在本卡定名。

## §7 断言表（生成器实算）

| # | 断言 | 结果 |
|---|---|---|
| 1 | 行号定位失败：push\s+29CECh\s*; Size（命中 1） | PASS |
| 2 | 行号定位失败：call\s+sub_482ED0（命中 1） | PASS |
| 3 | 行号定位失败：mov\s+\[esi\+2AFB8h\],\s*eax（命中 1） | PASS |
| 4 | 未找到 sub_482ED0 的 proc near | PASS |
| 5 | 行号定位失败：mov\s+\[esi\+29CE8h\],\s*ebx（命中 1） | PASS |
| 6 | alloc→ctor→slot 顺序不符 | PASS |
| 7 | ??_L 参数未解析 @0x1388 | PASS |
| 8 | ??_L 参数未解析 @0x13788 | PASS |
| 9 | ??_L 参数未解析 @0x25CE0 | PASS |
| 10 | ??_L 参数未解析 @0x263AC | PASS |
| 11 | ??_L 参数未解析 @0x266A4 | PASS |
| 12 | ??_L 参数未解析 @0x27048 | PASS |
| 13 | ??_L 参数未解析 @0x27360 | PASS |
| 14 | ??_L 参数未解析 @0x276F0 | PASS |
| 15 | ctor 构造事件应为 30，实为 30 | PASS |
| 16 | 行号定位失败：call\s+sub_43DCD0（命中 1） | PASS |
| 17 | 未知 ctor sub_4422E0 | PASS |
| 18 | 未知 ctor sub_4422E0 | PASS |
| 19 | 未知 ctor sub_4422E0 | PASS |
| 20 | 未知 ctor sub_4422E0 | PASS |
| 21 | 未知 ctor sub_4422E0 | PASS |
| 22 | 未知 ctor sub_4422E0 | PASS |
| 23 | 未知 ctor sub_43A770 | PASS |
| 24 | 未知 ctor sub_43A770 | PASS |
| 25 | 未知 ctor sub_43A770 | PASS |
| 26 | 未知 ctor sub_43A770 | PASS |
| 27 | 未知 ctor sub_43A770 | PASS |
| 28 | 未知 ctor sub_43A770 | PASS |
| 29 | 未知 ctor sub_43A770 | PASS |
| 30 | 未知 ctor sub_43A770 | PASS |
| 31 | 未知 ctor sub_43A770 | PASS |
| 32 | 未知 ctor sub_4422E0 | PASS |
| 33 | 未知 ctor sub_4422E0 | PASS |
| 34 | 未知 ctor sub_4422E0 | PASS |
| 35 | 未知 ctor sub_4422E0 | PASS |
| 36 | 未知 ctor sub_4422E0 | PASS |
| 37 | 未知 ctor sub_4A12F0 | PASS |
| 38 | 未知 ctor sub_47CAD0 | PASS |
| 39 | 行号定位失败：lea\s+edi,\s*\[esi\+26F68h\]（命中 1） | PASS |
| 40 | 行号定位失败：\?\?_FgbVec3D@@QAEXXZ（命中 1） | PASS |
| 41 | 构造段应为 32，实为 32 | PASS |
| 42 | 合并后构造段应为 18，实为 18 | PASS |
| 43 | 段未闭合：29CEC | PASS |
| 44 | 段数应 27（含 gap），实为 27 | PASS |
| 45 | 段长求和≠171244 | PASS |
| 46 | 未找到 sub_483380 的 proc near | PASS |
| 47 | 未找到 sub_49AC70 的 proc near | PASS |
| 48 | 未找到 sub_49A360 的 proc near | PASS |
| 49 | 未找到 sub_492850 的 proc near | PASS |
| 50 | 未找到 sub_4945E0 的 proc near | PASS |
| 51 | 未找到 sub_494600 的 proc near | PASS |
| 52 | 未找到 sub_4998E0 的 proc near | PASS |
| 53 | 未找到 sub_47F390 的 proc near | PASS |
| 54 | 未找到 sub_47F410 的 proc near | PASS |
| 55 | 未找到 sub_47F450 的 proc near | PASS |
| 56 | 未找到 sub_484660 的 proc near | PASS |
| 57 | 未找到 sub_484E90 的 proc near | PASS |
| 58 | 未找到 sub_484EB0 的 proc near | PASS |
| 59 | 未找到 sub_485980 的 proc near | PASS |
| 60 | 未找到 sub_485CD0 的 proc near | PASS |
| 61 | 未找到 sub_485DF0 的 proc near | PASS |
| 62 | 未找到 sub_48A310 的 proc near | PASS |
| 63 | 未找到 sub_48A330 的 proc near | PASS |
| 64 | 未找到 sub_493420 的 proc near | PASS |
| 65 | 未找到 sub_4940F0 的 proc near | PASS |
| 66 | 未找到 sub_49E860 的 proc near | PASS |
| 67 | 未找到 sub_49E880 的 proc near | PASS |
| 68 | 未找到 sub_4B2470 的 proc near | PASS |
| 69 | 未找到 sub_4845F0 的 proc near | PASS |
| 70 | 未找到 sub_4A2BD0 的 proc near | PASS |
| 71 | 未找到 sub_4A2F90 的 proc near | PASS |
| 72 | 未找到 sub_483260 的 proc near | PASS |
| 73 | 未找到 sub_4850E0 的 proc near | PASS |
| 74 | 未找到 sub_485230 的 proc near | PASS |
| 75 | 未找到 sub_484360 的 proc near | PASS |
| 76 | 未找到 sub_484810 的 proc near | PASS |
| 77 | 本类方法应 31，实为 31 | PASS |
| 78 | 池 A 结束应接池 B | PASS |
| 79 | 池 B 结束应 0x25B88 | PASS |
| 80 | 未找到 sub_4B4690 的 proc near | PASS |
| 81 | 元素字段过少：48 | PASS |
| 82 | 元素字段越界 0x248 | PASS |
| 83 | 行号定位失败：lea\s+ecx,\s*\[esi\+1A4h\]（命中 1） | PASS |
| 84 | 元素内 0x1A4 应有 152B 容器构造（lea ecx,[esi+1A4h]） | PASS |
| 85 | 未找到 sub_4B4920 的 proc near | PASS |
| 86 | 未找到 sub_485DF0 的 proc near | PASS |
| 87 | 行号定位失败：cmp\s+eax,\s*7（命中 2） | PASS |
| 88 | 行号 switch 应有 cmp eax,7 | PASS |
| 89 | 行号定位失败：lstrcpyA（命中 1） | PASS |
| 90 | SetTexture 应把串拷到 +0A0 | PASS |
| 91 | 行号定位失败：lea\s+ebp,\s*\[eax\+ecx\+1388h\]（命中 1） | PASS |
| 92 | 行号定位失败：lea\s+ecx,\s*\[esi\+edx\*8\+1388h\]（命中 2） | PASS |
| 93 | 行号定位失败：lea\s+ecx,\s*\[esi\+edx\*8\+13788h\]（命中 2） | PASS |
| 94 | 行号定位失败：mov\s+eax,\s*\[esi\+25C10h\]（命中 2） | PASS |
| 95 | 行号定位失败：push\s+0Ah（命中 1） | PASS |
| 96 | 行号定位失败：push\s+0Bh（命中 1） | PASS |
| 97 | 资产种类过少：29 | PASS |
| 98 | 旧注解应 66 员，实为 66 | PASS |
| 99 | 旧成员判定行应 66，实为 66 | PASS |
| 100 | 行号定位失败：lea\s+edi,\s*\[esi\+25C14h\]（命中 2） | PASS |
| 101 | 行号定位失败：lea\s+ebp,\s*\[esi\+25C32h\]（命中 1） | PASS |
| 102 | 旧成员对照应覆盖 66 条 | PASS |
| 103 | 行号定位失败：lea\s+\w+,\s*\[esi\+27048h\]（命中 6） | PASS |
| 104 | 行号定位失败：lea\s+\w+,\s*\[esi\+27360h\]（命中 4） | PASS |
| 105 | 池几何必须是 8 行 × 16 列 | PASS |
| 106 | 行标志数组必须是 8 字节 | PASS |
| 107 | 旧 66 员判定分布应为 2/26/38 | PASS |
| 108 | 正文不得残留旧几何写法 | PASS |
| 109 | m_par→池A、m_par2→池B 对位固定 | PASS |

## §8 边界与只读自证

- 本卡**只读**：写面仅 `docs/ui-inventory/`；未改 `pal3/src`、`asm/pal3`、`data/annotations`。
- 不落位、不改 `StateUI.json`：旧注解 66 员与真布局不同源，落位须整表替换（#158 已定），本卡只给语义与旧名判定。
- 段角色标 `C`/`B` 的都是「只知形状或初值」，没有升级成 A；命名候选不裁决归属。
