# #135 R8-T3 落位后命名准入抽检：CCBUIPanel

> 只读抽检。未改任何 annotation、未跑管线；写面仅本报告与生成器。版式对齐 `#121`（CCBRoleState）与
> `#129`（UIScenePanel），三类可横向对照。

## 0 口径

**对象来源**：`#128`（`tsk_01M8E0ZD3QYSMK0B5MC53C`）提交说明——目标类 `CCBUIPanel`，落位后
`data/annotations/structs/CCBUIPanel.json` 成员 58→11、`bases` 由 UIWnd 改为 **UIListBox@0（base_size 72）**、
`binary_size` 22,112 不变；删掉的 51 条全部落在元素数组 / 两个对话框 / 两个不透明块内部。

**形态码**（沿用 `#121` §0）：

| 码 | 含义 | 本类是否违规 |
|---|---|---|
| F1 | 语义名 | 否 |
| P1 | `m_unk_0x<off>` 合规留白（`#97` R-C） | 否（按有无 note 分档） |
| P2 | `m_gap_0x<off>` 间隙形 | 否（同上） |
| F3 | 数字后缀（词根不同族、纯序号） | **是** |
| F4 | 地址式伪名（`m_nTodo_*`/`m_Static_*`/`_<hex>`） | **是** |
| F5 | `slot_N` | **是** |
| F6 | `sub_XXXXXX` | **是** |
| F7 | `_todo_` | **是** |

**note 定义**：#121 同口径，成员条目带 `name_note`/`note`/`rename_evidence`/`repro_pointer` 任一；
`source` 只记来源，不算 note。

**两栏定义**（卡面要求两栏之和 = 成员数）：栏 A = 仍占位且无 note；栏 B 拆 B1（占位但有 note）与
B2（已具语义名）。本类 strict note 命中 **0/11**，故严格口径下「有 note 的过渡态」= 0、A = 11；两种口径都在 §3 列出。

**访问计数口径**：任意基址寄存器（esi/ebp/ebx/eax/ecx/edx/edi）+ 允许 `[reg+reg*n+off]` 索引形，只在本类自有
方法体内计（下表 10 个），并给全库命中数对照——全库命中多数来自别类。

| 函数 | 角色 | asm 行区间 |
|---|---|---|
| `sub_4460D0` | ctor | 111072–111127 |
| `sub_4461D0` | deleting dtor (vtable slot5) | 111155–111172 |
| `sub_446200` | dtor | 111194–111246 |
| `sub_4462C0` | InitPanel | 111254–114427 |
| `sub_449C20` | Render (slot1) | 114719–114740 |
| `sub_449E60` | EnsureSize | 114934–115000 |
| `sub_449F70` | FocusCurrentRole | 115047–115093 |
| `sub_44A1B0` | Update (slot2) | 115264–115384 |
| `sub_44A4F0` | ActivateSlot | 115576–115611 |
| `sub_44A540` | OnMessage (slot6) | 115619–115784 |

**不进统计的 8 条方法体**：`methods` 里地址落在本类构造链（`0x4460D0–0x44A540`）之外的 8 条（见 §6），本卡只点名、不据此统计成员访问。

## 1 被检对象

| 项 | 值 |
|---|---|
| 文件 | `data/annotations/structs/CCBUIPanel.json` |
| sha256[:16] | `8bd2365c88703ef4` |
| mtime | 2026-11-27 16:53:20 |
| binary_size | `0x5660` = 22112 |
| base_size | 72 |
| bases | UIListBox@0 |
| vtable | `0x0056af80`（7 槽，定义行 535851） |
| 成员数 | 11 |
| 方法数 | 24 |

**注解内部不一致（只登记）**：`_base_fix` 字段仍写「2026-09-25: base_class UIListBox→UIWnd」，
依据是「`0x56AF80` 仅 7 槽、slot[7]=0x41400000 非函数 ⇒ 非 UIListBox(8槽) 派生」；而 `#128` 依 ctor
首调 `sub_43DCD0`（写 `off_56AD20` = UIListBox 表）已把 `bases` 改回 UIListBox@0。两条并存，读注解的人会
看到相反结论。`0x56AF80` 实测确实是 7 槽（下一符号 `dword_56AF9C`），但「7 槽 ⇒ 非 UIListBox」这一步不成立——
UIListBox 自己的 `0x56AD20` 也是 7 槽（`#130` 已在同一处踩过）。建议 bases 卡顺手把 `_base_fix` 改成历史注记。

## 2 全成员逐条（11 条）

| # | 偏移 | 跨度 | 现名 | 类型 | 形态 | note | 等级 | 本类访问 | 全库命中 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x0048` | 16 | `m_rcPanel` | `int[4]` | F1 | — | A（source 前缀） | 2 | 471 |
| 2 | `0x0168` | 152 | `m_unk_0x168` | `UIStatic` | P1 | — | B（source 前缀） | 4 | 186 |
| 3 | `0x0200` | 18088 | `m_aSlots` | `CCBPanelSlot[38]` | F1 | — | A（source 前缀） | 3 | 70 |
| 4 | `0x48a8` | 4 | `m_unk_0x48a8` | `int` | P1 | — | A（source 前缀） | 1 | 4 |
| 5 | `0x48ac` | 4 | `m_nSlotBaseX` | `int` | F1 | — | A（source 前缀） | 3 | 6 |
| 6 | `0x48b0` | 4 | `m_nSlotStepX` | `int` | F1 | — | A（source 前缀） | 1 | 4 |
| 7 | `0x48b4` | 4 | `m_nSlotBaseY` | `int` | F1 | — | A（source 前缀） | 1 | 4 |
| 8 | `0x48b8` | 224 | `m_unk_0x48b8` | `unsigned char[224]` | P1 | — | B（source 前缀） | 6 | 9 |
| 9 | `0x4998` | 1368 | `m_SubRoleDialog` | `UIRoleDialog` | F1 | — | A（source 前缀） | 5 | 5 |
| 10 | `0x4ef0` | 1368 | `m_SubRoleDialog2` | `UIRoleDialog` | F1o | — | A（source 前缀） | 4 | 4 |
| 11 | `0x5448` | 524 | `m_unk_0x5448` | `unsigned char[524]` | P1 | — | B（source 前缀） | 4 | 4 |

## 3 两栏计数

| 栏 | 定义 | 条数 | 占比 |
|---|---|---|---|
| A | 仍占位且无 note | 4 | 36.4% |
| B1 | 占位形但有 note | 0 | 0.0% |
| B2 | 已具语义名（F1） | 7 | 63.6% |
| 合计 | A+B1+B2 | 11 | 100% |

按卡面严格口径：**有 note = 0 条，无 note = 11 条**；无 note 的 11 条里 7 条是语义名、4 条是占位。

硬违规（F3/F4/F5/F6/F7）**0 条**；占位（P1/P2）**4 条**；语义名 7 条。

## 4 命中项逐条：拟改方向与缺的证据

本类**没有** F3/F4/F5/F6/F7 硬违规；全部命中集中在 P1（`m_unk_0x`）4 条。

### 4.1 P1 四条：占位、无 note、本类访问情况逐条给通道

| 偏移 | 现名 | 类型 | 本类访问 | 全库命中 | 命中的本类行 | 拟改方向 | 缺的证据 |
|---|---|---|---|---|---|---|---|
| `0x0168` | `m_unk_0x168` | `UIStatic` | 4 | 186 | L111091、L111234、L111289、L111292 | 等 `0x56AE64` 注册后换真类型；名字对齐底图/容器角色 | 该表类身份 + InitPanel 里给它设的资产 |
| `0x48a8` | `m_unk_0x48a8` | `int` | 1 | 4 | L114306 | 按槽位基点/计数命名 | `[ebp+0]` 后续算术的落点（`fstp [esi+495Ch]` 用途） |
| `0x48b8` | `m_unk_0x48b8` | `unsigned char[224]` | 6 | 9 | L111102、L111224、L114308、L114965 | 维持留白 | `0x56AC4C` 类身份 + 内部字段读写点 |
| `0x5448` | `m_unk_0x5448` | `unsigned char[524]` | 4 | 4 | L111112、L111215、L114391、L115684 | 维持留白 | 524B 内部结构（512B 表 + 3 dword）语义 |

逐条补充：
- `0x168`（152B）：`source` 记「ctor `lea [esi+168h]+call sub_4434C0`（152B，表 `0x56AE64` 未登记）」，
  即类型按 **尺寸 152 借 `UIStatic`** 落位。方向：等 `0x56AE64` 类注册后换真类型；名字等 `#114/#118` 的
  底图容器结论对齐（`#125` 已把同类 152B 容器命名为底图/容器角色）。缺的证据：该表类的身份 + 它在 `InitPanel` 里
  被设了什么资产（`InitPanel` 内对应写点行号见 §2 全库列）。
- `0x48a8`（int）：`source` 是 A 级（InitPanel `lea ebp,[esi+48A8h]`、写 0、`fild` 读转 float），但名字没落地。
  方向：按「槽位基点/计数」命名（`#128` 已用它做槽位计算）。缺的证据：`[ebp+0]` 后续算术的落点（`fstp [esi+495Ch]` 的用途）。
- `0x48b8`（224B，`0x56AC4C` 未登记）：A- 级只证「子对象在此、可析构」，内部 20 个成员一个未证。方向：维持留白。
  缺的证据：`0x56AC4C` 类身份 + 内部字段读写点（本类方法体只 1–2 次整体传递）。
- `0x5448`（524B，无 vtable）：`source` 记 `sub_431870` 清 512B + 3 dword。方向：维持留白。
  缺的证据：524B 内部结构（512B 表 + 3 dword 的语义），以及 `#125` 的「城点名表」判读能否平移到本类。

### 4.2 语义名但证据偏弱（只报，不判违规）

| 偏移 | 现名 | 类型 | source 自述 | 缺的证据 |
|---|---|---|---|---|
| `0x48ac` | `m_nSlotBaseX` | `int` | A:InitPanel 写点（沿用 R5 正名证据；位于 0x48A8–0x48B8 无构造空隙，语义待复核） | 本类方法体内的独立写点（当前只有 §2 两列计数），或 R5 正名证据的原始行号 |
| `0x48b0` | `m_nSlotStepX` | `int` | A:InitPanel =64 步进（沿用 R5 正名证据） | 本类方法体内的独立写点（当前只有 §2 两列计数），或 R5 正名证据的原始行号 |
| `0x48b4` | `m_nSlotBaseY` | `int` | A:InitPanel（沿用 R5 正名证据） | 本类方法体内的独立写点（当前只有 §2 两列计数），或 R5 正名证据的原始行号 |

`0x48AC/0x48B0/0x48B4` 三条的 `source` 分别写「沿用 R5 正名证据；位于 0x48A8–0x48B8 无构造空隙，语义待复核」
「=64 步进（沿用 R5 正名证据）」「（沿用 R5 正名证据）」。这是**引用式证据**，不是本卡重算的写点——
按 `#121` 的口径，引用式证据可以保留名字，但报告里要标出来。

### 4.3 名与类型形态不符（只报，不改）

| 偏移 | 现名 | 注解类型 | 实测形态 | 建议方向 |
|---|---|---|---|---|
| `0x0048` | `m_rcPanel` | `int[4]`（16B） | ctor 写 `[48h]=0/[4Ch]=0/[50h]=320h/[54h]=258h` = (0,0,800,600)，即 **tagRECT** | 与 `#121`/`#129` 同型：改 `tagRECT m_rcPanel` 或四分量分开命名 |
| `0x0200` | `m_aSlots` | `CCBPanelSlot[38]` | 元素 476B 由 `sub_4461B0` 构造：`byte[0]=0` + 在 `+0x60` 构造 **376B 的 `off_56AC90` 类对象** + `byte[0x1D8]=0`；而 `CCBPanelSlot` 的 ctor 是 `sub_443190`、写 `off_56AE2C`（另类同行） | **同尺寸不同类**：元素不是 `CCBPanelSlot`，是 476B 匿名包裹类（内嵌 376B 未注册类）。类型应待元素类注册后改，或退 `unsigned char[38][476]` |

### 4.4 证据等级写在 `source` 前缀而不是 `evidence_level` 字段（只报）

11 条里 `evidence_level` 字段命中 **0**，等级全部写成 `source` 的前缀（`A:` 8 条、`B:` 3 条）。表 §2 的等级列因此标「（source 前缀）」。按 `#121` 的口径这不算违规（等级有记录），但下游脚本读`evidence_level` 会一律读成空/unverified——建议落位卡补齐该字段。

## 5 同族偏移整组扫描

### 5.1 38×476B 元素族（本类最大一块，18,088B）

| 项 | 值 | 依据 |
|---|---|---|
| 数组起点 | `0x200` | ctor `lea eax,[esi+200h]`（L111098） |
| 元素尺寸 × 个数 | `0x1dc` × `38` = `0x46a8` | ctor `??_L` 的 `push 1DCh ; unsigned int` / `push 26h ; int`（L111097） |
| 数组结束 | `0x48A8` | `0x200 + 0x46a8`，正好接下一成员 `m_unk_0x48a8` |
| 元素内部 | 前缀 `0x60`（96B，ctor 只写 `byte[0]=0`）+ 内嵌 `376B`（`off_56AC90`）+ `byte[0x1d8]` + 4B 尾填 | `sub_4461B0`（L111136–111146）、`sub_43B3E0`（L92678–92740） |
| 元素类登记状态 | 内层 `off_56AC90`、外层包裹类**均未在注解库登记** | `data/annotations/structs/` 无该表地址 |

同尺寸陷阱：`CCBPanelSlot.json` 的 `binary_size` 也是 **476**，但它的 ctor `sub_443190` 写 `off_56AE2C`、size/成员
（`m_nDimH/m_nEdgeR/m_nEdgeB/...`）与这里的元素完全不搭。两者只是**恰好同 476B**，不能互换。这就是
`#59 E7`（308B 同尺寸不同类）、`#101`（UIRoleDialog 子对象回读各表）踩过的同一类坑。

### 5.2 2×1,368B `UIRoleDialog` 族

| 偏移 | 现名 | 类型 | ctor | dtor | 本类访问 |
|---|---|---|---|---|---|
| `0x4998` | `m_SubRoleDialog` | `UIRoleDialog` | `sub_4A12F0` | `sub_4A1410` | 5 |
| `0x4ef0` | `m_SubRoleDialog2` | `UIRoleDialog` | `sub_4A12F0` | `sub_4A1410` | 4 |

与 `#101` 的 `UIRoleDialog` 身份核验一致（1,368B、表 `0x56E190` 七槽）；两条名 `m_SubRoleDialog/2` 都是
「子对话框」义，与 `#101` 判的「MUIDialog 风格两按钮提示框」兼容，**无需改名**（只登记序号式写法：`2` 是真实序数）。

### 5.3 16B 矩形四连（`0x48–0x57`）

| 偏移 | 现名 | ctor 写值 |
|---|---|---|
| `0x48` | `m_rcPanel` | 0 |
| `0x4C` | （无成员，落在 `m_rcPanel` 内） | 0 |
| `0x50` | （同上） | 800 |
| `0x54` | （同上） | 600 |

四笔是同一个 `tagRECT` 的四个分量（`#121` 的 `CCBRoleState 0x48–0x57`、`#129` 的 `UIScenePanel 0x48–0x57`
完全同型）。`m_rcPanel` 用 `int[4]` 承载能对上长度，但名字里的 `rc` 只有改成 `tagRECT` 才自洽。

### 5.4 `0x48A8–0x48B8` 五条混合名块

| 偏移 | 现名 | 形态 | 说明 |
|---|---|---|---|
| `0x48a8` | `m_unk_0x48a8` | P1 | A:InitPanel asm:114306 lea ebp,[esi+48A8h]；114310 mov [ebp+0]=0（写）；114326 fild d |
| `0x48ac` | `m_nSlotBaseX` | F1 | A:InitPanel 写点（沿用 R5 正名证据；位于 0x48A8–0x48B8 无构造空隙，语义待复核） |
| `0x48b0` | `m_nSlotStepX` | F1 | A:InitPanel =64 步进（沿用 R5 正名证据） |
| `0x48b4` | `m_nSlotBaseY` | F1 | A:InitPanel（沿用 R5 正名证据） |
| `0x48b8` | `m_unk_0x48b8` | P1 | B:ctor asm:111102 lea [esi+48B8h]+call sub_43A160（224B，表 0x56AC4C 未登记类名）；dtor as |

同一 16B 块里 1 条留白 + 3 条语义名 + 1 条留白，命名策略不统一：要么 4 条都按槽位几何命名，要么都退留白。

## 6 与 `#121` / `#129` / `#127` 的关系

- **与 `#127`**：本类 `methods` 24 条，地址前缀现算 `0x44xx`、`0x45xx`、`0x48xx`、`0x4Axx`；落进 `0x480000–0x48FFFF` 的有 **1 条**（`0x0048a170`（InitSlots））⇒ 需标「待 `#127` 定谳」。
- **方法级越界登记（只报）**：`methods` 里 8 条地址落在本类构造链 `0x4460D0–0x44A540` 之外，其中 6 条前缀 `0x45xxxx`
  （如 `Init 0x00453d10`、`~CCBUIPanel 0x00453e70`、`0x004544f0/0x00454550/0x00454560/0x00454590`）与 2 条 `0x48/0x4a` 前缀
  （`InitSlots 0x0048a170`、`InitScrollState 0x004a3ec0`）。`#125` 已实测 `0x453D10` 是 UIScenePanel 的「八比通幽」子页类 ctor、
  `0x454830` 是 `TaskBookUI` ctor——所以 `0x45xxxx` 这批很可能不是本类方法；本卡只点名，裁决交 `#127` 同型卡。
- **与 `#121`（CCBRoleState）**：两卡都从 72B 基类 + 16B 矩形 + 大元素数组起步；差别是本类元素 476B/38 个，
  CCBRoleState 是 376B/52 个（后者元素 ctor `sub_43B3E0` 直接写在元素起点，本类是 `+0x60` 内嵌包裹）。
- **与 `#129`（UIScenePanel）**：`#129` 的 38 条 `m_unk_0x` 里有一条 `m_gap_0x3799`；本类没有 gap 形。
  两类的 `0x48–0x57` 矩形四连、`m_SubRoleDialog` 命名口径一致。

## 7 断言（由本脚本现算）

| # | 断言 | 结果 |
|---|---|---|
| 1 | 成员行数 = json 成员数 = 11（实测 11） | PASS |
| 2 | A+B1+B2 = 11（4+0+7） | PASS |
| 3 | 逐条回读 json 键命中 | PASS |
| 4 | 全类 note 命中 0（实测 0） | PASS |
| 5 | binary_size = 22,112 = 0x5660（#128 落位后未变） | PASS |
| 6 | 末员（m_unk_0x5448）止于 0x5654，其后 12B 无构造尾（与 #128 残洞 0x5654–0x5660 一致） | PASS |
| 7 | 38×476 = 0x46a8 = 0x48A8−0x200（m_aSlots 数组恰好铺到下一个成员） | PASS |
| 8 | 元素结构：前缀 0x60 + 内嵌 376B + 尾 4B = stride 0x1dc | PASS |
| 9 | 元素尾部至少容纳 1B 标记（0x1d8 处 byte） | PASS |
| 10 | 各成员按类型尺寸求和不超过 binary_size | PASS |
| 11 | bases=UIListBox@0、base_size=72（#128 已改） | PASS |
| 12 | vtable 0x0056af80 七槽，下一符号 dword_56AF9C（0x56af80+7×4） | PASS |
| 13 | evidence_level 字段命中 0/11，等级只在 source 前缀（A=8、B=3） | PASS |

## 8 边界与只读自证

```
git status --porcelain pal3/src asm/pal3 data/annotations/structs/CCBUIPanel.json   # 空
git status --porcelain docs/ui-inventory                                            # 仅 ?? 未跟踪
python3 docs/ui-inventory/2026-11-27-r8-t3-name-admission-gen.py                    # 两遍 md5 相同
```

未做：不改任何 annotation（含 `m_rcPanel` 的 `int[4]`→`tagRECT`、`m_aSlots` 的 `CCBPanelSlot[38]`）；
不裁决元素类归属与 vtable 注册；不评价布局与尺寸（尺寸只作为边界断言与数组闭合用）。

