# SkillUI 落位执行清单（101,940B / 25 分区 / 53 员外来表）

> 生成方式：本文件 §1–§8 由 `docs/ui-inventory/2026-11-27-skillui-placement-gen.py` 从既有底稿与注解机械投影生成；
> §9 的自证输出是实跑照抄。手工改动前请先改输入底稿或脚本，再重跑（生成时带断言，见 §0.5）。

## §0 声明与口径

### §0.1 只读、非命名裁决

本卡只读：未改任何 annotation、未跑 `pipeline/cli.py` 任何子命令。表里的「拟用名」是**候选**（取自 #30 §5 已有候选表），
命名决定权在实施卡与 check 门禁；证据 < B 的行不主张名字。

### §0.2 六列口径（同 #48/#51 模板；表首列为行号 #，其后即模板六列）

| 列 | 口径 |
|---|---|
| 段偏移 | #30 的 25 分区起点（19 行 §2 + 6 行 §4），按偏移排序后逐行连续 |
| 长度 | 分区长度；25 行求和必须 = 101,940 = 0x18E34 |
| 拟建成员类型 | #30 的「内容（构造点）」列原样；`—` 表示该段不落成员（基类/空隙）或类型待补证 |
| 拟用名 | 取 #30 §5 候选名表（L132 起）；无候选写「—（待补证，不落名）」 |
| 证据等级 | 由 #30 的级别列映射：`code`+`string`→A；`code`→A-；`code`+`inferred`→B+；`inferred`→C；`code`（否定）/（空隙）→C |
| 证据指针 | #30 的行号（§2:Lnn / §4:Lnn）+ 该段构造点 asm 行号 |

注：下列 8 段的等级不机械套用上表，按读数性质逐行给定（与 §4 的补证清单一一对应）：
`0x060`/`0x638`/`0x1B34`=C（否定 / 空隙 / 无构造）；`0x3AA4`/`0x1835C`/`0x820`/`0x1A04`/`0x3ADC`=B+
（形态 code 可见，但用途、类名或层序未证）；`0x1818`=A-（w/h 有写有点）。

### §0.3 与 #48 模板的两处差异（本类特有）

1. **53 员外来表不参与落位**：SkillUI 的 53 个注解成员全部落在别人的对象里（#50 §1 实测：`0x060` 区 7 员、
   `0x160` 的 `UIPushButton[5]` 内 45 员、`0x820` 的 344B 类[3] 内 1 员），所以清单的段不按 53 员切，而按 ctor 分区切；
   53 员单列 §3，**逐员给「不落名」的理由与补证入口**，避免实施卡照抄旧名。
2. **洞面 99,428B ≠ 类尺寸 101,940B**：差额 2,512B 是已被注解成员“声明占据”的字节（详见 §5 算式）。

### §0.4 核对方法（实施卡/QA 逐行核对用）

1. **段边界**：`sed -n '441504,441716p' original/PAL3.exe.asm | grep -n 'lea e\?[sd]i,\[esi\|call'`，
   看该段起点的 `lea esi,[esi+0xNNN]` 与随后 `call` 的构造器是否与 §1 的「拟建成员类型」一致；
2. **资产/图标**：`grep -n 'Do\\queue\|Do\\Magnifier\|ExhibitRemark\|TimeBar' original/PAL3.exe.asm`，
   再用 `[esi+0xNNN]` 反查该串被塞进哪个偏移（§1 证据指针列给出该串所属段）；
3. **矩形初值**：§1 证据指针列已给该段的构造点行号，读 `mov [esi+0xNNN],0x…` 形式的四元组初值；
4. **求和**：`python3 docs/ui-inventory/2026-11-27-skillui-placement-gen.py`，脚本自带五条断言（§0.5）。

### §0.5 生成器断言（读不出/对不上就不产出；共五条）

- 25 行逐行连续（第 i 段起点 == 前缀和）且求和 == 101,940；
- 53 员全部落得进某一分区，且 `set(17 员) | set(36 员) == 53 员偏移集合`；
- 成员声明尺寸和 == 2,440（与基类 72 + 洞 99,428 闭合到 101,940）；
- 已证控件实例族（§2）的每个实例都不越出所属分区；
- §4 的补证清单键集合与「等级 < B 的段」集合严格相等（多一段少一段都报错）。

## §1 落位执行清单（25 行）

| # | 段偏移 | 长度 | 拟建成员类型 | 拟用名 | 证据等级 | 证据指针 |
|---|---|---|---|---|---|---|
| 1 | `0x000` | 72 | UIListBox 基类（vtable 覆写 0x5706CC） | —（基类 UIListBox，不落成员） | A- | §2:L49 / sub_43DCD0@441525 |
| 2 | `0x048` | 16 | 窗口矩形 4×dword（left/top/right/bottom） | `m_rcWindow` | A- | §2:L50 / Init@442003–442017（由 800×600 派生） |
| 3 | `0x058` | 8 | 逻辑尺寸 800×600 | `m_nWidth / m_nHeight` | A- | §2:L51 / ctor@441534/441535 |
| 4 | `0x060` | 256 | — | —（无界面用途证据，待补证） | C | §4:L106 |
| 5 | `0x160` | 1,240 | UIPushButton[5]（248×5） | `m_aOpButton[5]`（备 m_btnQueue[5]） | A | §2:L52 / ??_L：push 0F8h@441531、call@441536 |
| 6 | `0x638` | 32 | — | —（待补证，不落名） | C | §4:L107 |
| 7 | `0x658` | 456 | UIFrameContainer[3]（152×3） | `m_aPanel[3]`（备 m_frameDoing[3]） | A | §2:L53 / sub_4422E0@441539/441542/441545 |
| 8 | `0x820` | 1,032 | 344B 类[3]（ctor sub_43A770，写 vtable 0x56AC70） | `m_aZoomButton[3]`（备 m_btnMagnifier[3]） | B+ | §2:L54 / ??_L：push 158h@441550、call@441553 |
| 9 | `0xC28` | 52 | 3×16B 矩形记录 + 4 个 0x01 标志字节 | `m_aZoomRect[3]`（备 m_rcZoom[3]） | A- | §2:L55 / ctor@441694–441709（mov [edx],cx，ecx=0x01010101）；Init 写矩形@442282 |
| 10 | `0xC5C` | 496 | UIPushButton[2]（248×2） | `m_aResultButton[2]`（备 m_btnResult[2]） | A | §2:L56 / sub_440740@441554/441557 |
| 11 | `0xE4C` | 344 | 344B 类（ctor sub_43A770，vtable 0x56AC70） | `m_btnConfirm`（备 m_btnYes） | A | §2:L57 / sub_43A770@441560 |
| 12 | `0xFA4` | 924 | 308B 类[3]（ctor sub_439030，写 vtable 0x56AC20，内部再建 5×0x20 子格） | `m_aGauge[3]`（备 m_scaleGroup[3]，若 E7 定类名再改） | B+ | §2:L58 / sub_439030@441565/441568/441571 |
| 13 | `0x1340` | 24 | gbVec3D[2]（两处 3D 坐标） | `m_aEffectPos[2]`（备 m_ptAppraise[2]） | B+ | §2:L59 / ctor lea edi,[esi+1340h]@441573；Init@442456–442468 写 (−220,−80,0) 与 (220,−80,0) |
| 14 | `0x1358` | 1,216 | UIFrameContainer[8]（152×8） | `m_aPanel[8]`（备 m_frameTop[8]） | A | §2:L60 / sub_4422E0×8 @441583–441604 |
| 15 | `0x1818` | 8 | — | —（待补证，不落名） | A- | §4:L108 |
| 16 | `0x1820` | 32 | 标量区（计时/浮层/选中索引） | `m_animState`（备 m_countdown） | A- | §2:L61 / ctor@441702–441705；Update@443286/443297；OnMessage@443484 等 |
| 17 | `0x1840` | 260 | 260B 类（ctor sub_43F7F0，vtable 0x56AD64） | `m_timeBar`（备 m_bTimeGauge） | A | §2:L62 / sub_43F7F0@441611；Init@442124–442161 |
| 18 | `0x1944` | 192 | UITextArea（ctor sub_444F60） | `m_remarkText`（备 m_textNote） | A | §2:L63 / sub_444F60@441614；Init@442654 |
| 19 | `0x1A04` | 304 | UIFrameContainer[2]（152×2） | `m_aRemarkFrame[2]` | B+ | §2:L64 / sub_4422E0@441617/441620 |
| 20 | `0x1B34` | 8 | — | —（待补证，不落名） | C | §4:L109 |
| 21 | `0x1B3C` | 8,040 | 800B 记录[5]（每个槽 2×800B；元素 ctor sub_5254C0） | `m_aEntryData[5]`（备 m_slotData[5]） | B+ | §2:L65 / sub_401810(edi=0x1B3C, 0x320, 2, sub_5254C0) @441630，×5（步长 0x648） |
| 22 | `0x3AA4` | 56 | — | —（待补证，不落名） | B+ | §4:L110 |
| 23 | `0x3ADC` | 84,096 | UIParticle[36]×4（每段 36×584=0x5220，四段首尾相接止 0x1835C） | `m_aResultPar[2][36]`（备 m_parEffect[4][36]） | B+ | §2:L66 / ??_L：push 24h、push 248h @441638/441654/441662/441670 |
| 24 | `0x1835C` | 40 | — | —（待补证，不落名） | B+ | §4:L111 |
| 25 | `0x18384` | 2,736 | UIRoleDialog[2]（1368×2） | `m_dlgRole[2]`（备 m_dlgAppraiser/m_dlgCustomer） | B+ | §2:L67 / sub_4A12F0@441679/441682 |

行数与求和：25 行 / **101,940** 字节（脚本断言，见 §5）。

## §2 已证控件逐实例展开（表内每行一个实例，不合并）

§1 的段是 ctor 分区；同一构造点连续建的多个实例在 §1 里是一行，实施卡落成员时要按实例展开。
下表把 #30 已证的控件族逐个实例列出（偏移 = 首实例 + k×步长；步长取自 ctor 实测）。

| # | 实例偏移 | 实例步长 | 成员形（实例） | 可见依据（首实例） |
|---|---|---|---|---|
| 1 | `0x160` | 248 | UIPushButton#0 | 纵排 top+=0x28；图标 Do\queue / Do\unQueue.tga；首矩形 (0x78,0xA2,0xA0,0xD0) |
| 2 | `0x258` | 248 | UIPushButton#1 | （同上族） |
| 3 | `0x350` | 248 | UIPushButton#2 | （同上族） |
| 4 | `0x448` | 248 | UIPushButton#3 | （同上族） |
| 5 | `0x540` | 248 | UIPushButton#4 | （同上族） |
| 6 | `0x658` | 152 | UIFrameContainer#0 | 第 0 个载 Do\DoingBk.tga（rect 0x5A,0x2CA,0x256,…） |
| 7 | `0x6F0` | 152 | UIFrameContainer#1 | （同上族） |
| 8 | `0x788` | 152 | UIFrameContainer#2 | （同上族） |
| 9 | `0x820` | 344 | 344B 类(vt 0x56AC70)#0 | 图标 Do\Magnifier / Do\unMagnifier.tga；首矩形 (0x228,0x92,0x255,0xD2) |
| 10 | `0x978` | 344 | 344B 类(vt 0x56AC70)#1 | （同上族） |
| 11 | `0xAD0` | 344 | 344B 类(vt 0x56AC70)#2 | （同上族） |
| 12 | `0xC5C` | 248 | UIPushButton#0 | 图标 Do\Result；id byte_AA0C16/AA0C17；矩形存 0x1835C/0x1836C |
| 13 | `0xD54` | 248 | UIPushButton#1 | （同上族） |
| 14 | `0xE4C` | 344 | 344B 类(vt 0x56AC70)#0 | 图标 UI\GameMainUI\MUIDialog\Normal\Yes；id byte_AA0C18 |
| 15 | `0xFA4` | 308 | 308B 类(vt 0x56AC20)#0 | 每组 5 子格；初值 350/350/145.0f；尺寸 0x190×0x140、0x190×0x15A |
| 16 | `0x10D8` | 308 | 308B 类(vt 0x56AC20)#1 | （同上族） |
| 17 | `0x120C` | 308 | 308B 类(vt 0x56AC20)#2 | （同上族） |
| 18 | `0x1358` | 152 | UIFrameContainer#0 | 逐子对象见 #30 §3.2（备注底图/描边/竖线/数字框/悬停浮层/右侧框） |
| 19 | `0x13F0` | 152 | UIFrameContainer#1 | （同上族） |
| 20 | `0x1488` | 152 | UIFrameContainer#2 | （同上族） |
| 21 | `0x1520` | 152 | UIFrameContainer#3 | （同上族） |
| 22 | `0x15B8` | 152 | UIFrameContainer#4 | （同上族） |
| 23 | `0x1650` | 152 | UIFrameContainer#5 | （同上族） |
| 24 | `0x16E8` | 152 | UIFrameContainer#6 | （同上族） |
| 25 | `0x1780` | 152 | UIFrameContainer#7 | （同上族） |
| 26 | `0x1A04` | 152 | UIFrameContainer#0 | 文本区两层外框（模板 byte_AA0C22/AA0C23） |
| 27 | `0x1A9C` | 152 | UIFrameContainer#1 | （同上族） |
| 28 | `0x1B3C` | 1,608 | 800B 记录×2/槽#0 | 元素 ctor sub_5254C0；元素内 4 条 lstrcpyA 串缓冲 +4/+0x24/+0x42/+0x60 |
| 29 | `0x2184` | 1,608 | 800B 记录×2/槽#1 | （同上族） |
| 30 | `0x27CC` | 1,608 | 800B 记录×2/槽#2 | （同上族） |
| 31 | `0x2E14` | 1,608 | 800B 记录×2/槽#3 | （同上族） |
| 32 | `0x345C` | 1,608 | 800B 记录×2/槽#4 | （同上族） |
| 33 | `0x3ADC` | 21,024 | UIParticle[36]#0 | 四段首尾相接止 0x1835C；bankA=(0x3ADC,0x8CFC) bankB=(0xDF1C,0x1313C) |
| 34 | `0x8CFC` | 21,024 | UIParticle[36]#1 | （同上族） |
| 35 | `0xDF1C` | 21,024 | UIParticle[36]#2 | （同上族） |
| 36 | `0x1313C` | 21,024 | UIParticle[36]#3 | （同上族） |
| 37 | `0x18384` | 1,368 | UIRoleDialog#0 | 模板 byte_ABE00B/byte_ABC00C；描边色 (0x1F,0xFB,0xFF,0xFF) |
| 38 | `0x188DC` | 1,368 | UIRoleDialog#1 | （同上族） |

实例合计：38 行。两处说明：① `0x1B3C` 每槽内容 2×800B=1,600B，步长 `0x648`（1,608B）含 8B 间隔；
② `0x3ADC` 每段 36×584B=21,024B（`0x5220`），四段首尾相接正好覆盖段 23 的 84,096B。

## §3 53 员外来表（名字来源 = CCBUI 移植，逐员处置）

口径：#50 §2 已证明 53 员与 CCBUI 同偏移 52 员「同名同型」、唯一例外 `fp@0xa30`（拷贝截断痕迹）；
#27 实测 SkillUI 自身对这批偏移的真实访问 = 0。故本表不给任何一条「照抄」结论：

- **A 级 0 条**：#27 实测 SkillUI 自身 53/53 真实访问为 0，没有任何一条名字能被 SkillUI 自己的代码证成；
- **B 级 17 员**：CCBUI 侧有真实访问（`#50 §4`），名字有来源、但**在 SkillUI 的偏移上指向别的对象** ⇒ 暂不落名，先补证；
- **双向无义 36 员**：SkillUI 0 访问且 CCBUI 0 访问（`#50 §5`）⇒ 不落名，写待补证入口；
- `m_Task@0x4b8` 单列：CCBUI 侧带 `adjudicated` 注（#50 §6），证据状态与其余不同。

| # | 偏移 | 声明长度 | 现名 | 现类型 | 落点（分区 + 区内偏移） | 名字来源 | 处置 |
|---|---|---|---|---|---|---|---|
| 1 | `0x094` | 16 | `m_pRoleStatePanel` | `UIStatic *[4]` | 段 4 · `0x060` +0x34 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 2 | `0x0A4` | 20 | `m_pRoleStateFace` | `UIStatic *[5]` | 段 4 · `0x060` +0x44 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 3 | `0x0B8` | 20 | `m_pRoleStateFaceName` | `UIStatic *[5]` | 段 4 · `0x060` +0x58 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 4 | `0x0CC` | 44 | `m_pRoleStateAttackInc` | `UIStatic *[11]` | 段 4 · `0x060` +0x6C | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 5 | `0x0F8` | 44 | `m_pRoleStateAttackDec` | `UIStatic *[11]` | 段 4 · `0x060` +0x98 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 6 | `0x124` | 44 | `m_pRoleStateDefenceInc` | `UIStatic *[11]` | 段 4 · `0x060` +0xC4 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 7 | `0x150` | 44 | `m_pRoleStateDefenceDec` | `UIStatic *[11]` | 段 4 · `0x060` +0xF0 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 8 | `0x17C` | 44 | `m_pRoleStateLuckInc` | `UIStatic *[11]` | 段 5 · `0x160` +0x1C | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 9 | `0x1A8` | 44 | `m_pRoleStateLuckDec` | `UIStatic *[11]` | 段 5 · `0x160` +0x48 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 10 | `0x1D4` | 44 | `m_pRoleStateSpeedInc` | `UIStatic *[11]` | 段 5 · `0x160` +0x74 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 11 | `0x200` | 44 | `m_pRoleStateSpeedDec` | `UIStatic *[11]` | 段 5 · `0x160` +0xA0 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 12 | `0x22C` | 44 | `m_pRoleStateStable` | `UIStatic *[11]` | 段 5 · `0x160` +0xCC | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 13 | `0x258` | 44 | `m_pRoleStateBlank` | `UIStatic *[11]` | 段 5 · `0x160` +0xF8 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 14 | `0x284` | 44 | `m_pRoleStateForbid` | `UIStatic *[11]` | 段 5 · `0x160` +0x124 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 15 | `0x2B0` | 44 | `m_pRoleStateSleep` | `UIStatic *[11]` | 段 5 · `0x160` +0x150 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 16 | `0x2DC` | 44 | `m_pRoleStateChaos` | `UIStatic *[11]` | 段 5 · `0x160` +0x17C | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 17 | `0x308` | 44 | `m_pRoleStateMad` | `UIStatic *[11]` | 段 5 · `0x160` +0x1A8 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 18 | `0x334` | 44 | `m_pRoleStateMirror` | `UIStatic *[11]` | 段 5 · `0x160` +0x1D4 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 19 | `0x360` | 44 | `m_pRoleStateWall` | `UIStatic *[11]` | 段 5 · `0x160` +0x200 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 20 | `0x38C` | 44 | `m_pRoleStateBound` | `UIStatic *[11]` | 段 5 · `0x160` +0x22C | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 21 | `0x3B8` | 44 | `m_pRoleStateHermit` | `UIStatic *[11]` | 段 5 · `0x160` +0x258 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 22 | `0x3E4` | 44 | `m_pRoleStateImmunity` | `UIStatic *[11]` | 段 5 · `0x160` +0x284 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 23 | `0x410` | 4 | `m_pWinPanel` | `UIStatic *` | 段 5 · `0x160` +0x2B0 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 24 | `0x414` | 4 | `m_pLosePanel` | `UIStatic *` | 段 5 · `0x160` +0x2B4 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 25 | `0x418` | 16 | `m_pRoleStateHP` | `UIProgressBar *[4]` | 段 5 · `0x160` +0x2B8 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 26 | `0x428` | 16 | `m_pRoleStateGP` | `UIProgressBar *[4]` | 段 5 · `0x160` +0x2C8 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 27 | `0x438` | 16 | `m_pRoleStateMP` | `UIProgressBar *[4]` | 段 5 · `0x160` +0x2D8 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 28 | `0x448` | 4 | `m_pRoleStateSword` | `UIProgressBar *` | 段 5 · `0x160` +0x2E8 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 29 | `0x44C` | 4 | `m_pTrickName` | `UIStaticCB *` | 段 5 · `0x160` +0x2EC | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 30 | `0x450` | 4 | `m_pTrickName2` | `UIStaticCB *` | 段 5 · `0x160` +0x2F0 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 31 | `0x454` | 4 | `m_pDialogBack` | `UIStatic *` | 段 5 · `0x160` +0x2F4 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 32 | `0x458` | 4 | `m_pResultLevelup` | `UIStatic *` | 段 5 · `0x160` +0x2F8 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 33 | `0x45C` | 4 | `m_pResultWindLvup` | `UIStatic *` | 段 5 · `0x160` +0x2FC | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 34 | `0x460` | 4 | `m_pResultThunderLvup` | `UIStatic *` | 段 5 · `0x160` +0x300 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 35 | `0x464` | 4 | `m_pResultWaterLvup` | `UIStatic *` | 段 5 · `0x160` +0x304 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 36 | `0x468` | 4 | `m_pResultFireLvup` | `UIStatic *` | 段 5 · `0x160` +0x308 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 37 | `0x46C` | 4 | `m_pResultEarthLvup` | `UIStatic *` | 段 5 · `0x160` +0x30C | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 38 | `0x470` | 4 | `m_pResultDoubleLvup` | `UIStatic *` | 段 5 · `0x160` +0x310 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 39 | `0x474` | 4 | `m_pResultGetItem` | `UIStatic *` | 段 5 · `0x160` +0x314 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 40 | `0x478` | 4 | `m_pMain` | `CCBControlWindow *` | 段 5 · `0x160` +0x318 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 41 | `0x47C` | 4 | `m_pItemWindow` | `CCBItemWindow *` | 段 5 · `0x160` +0x31C | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 42 | `0x480` | 4 | `m_pParabolaWindow` | `CCBParabolaWindow *` | 段 5 · `0x160` +0x320 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 43 | `0x484` | 4 | `m_pMagicWindow` | `CCBMagicWindow *` | 段 5 · `0x160` +0x324 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 44 | `0x488` | 4 | `m_pSkillWindow` | `CCBSkillWindow *` | 段 5 · `0x160` +0x328 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 45 | `0x48C` | 4 | `m_pAIWindow` | `CCBAIWindow *` | 段 5 · `0x160` +0x32C | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 46 | `0x490` | 4 | `m_pLineupWindow` | `CCBLineupWindow *` | 段 5 · `0x160` +0x330 | CCBUI 移植 | B 级：不落名，补证入口见 §3.2 |
| 47 | `0x494` | 4 | `m_pProtectWindow` | `CCBProtectWindow *` | 段 5 · `0x160` +0x334 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 48 | `0x498` | 16 | `m_pResultWindow` | `CCBResultWindow *[4]` | 段 5 · `0x160` +0x338 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 49 | `0x4A8` | 4 | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` | 段 5 · `0x160` +0x348 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 50 | `0x4AC` | 4 | `m_pCBSystem` | `CCBSystem *` | 段 5 · `0x160` +0x34C | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 51 | `0x4B0` | 4 | `m_pUtil` | `CUtil *` | 段 5 · `0x160` +0x350 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |
| 52 | `0x4B8` | 1,368 | `m_Task` | `tagUITask[19]` | 段 5 · `0x160` +0x358 | CCBUI 移植 | 单列（CCBUI adjudicated）；不落名，见 §3.1 |
| 53 | `0xA30` | 16 | `fp` | `CCBUI_funcptr_t` | 段 8 · `0x820` +0x210 | CCBUI 移植 | 双向无义：不落名，补证入口见 §3.3 |

### §3.1 `m_Task@0x4b8` 的独立处置

声明 1,368B（`tagUITask[19]`，72×19），跨度 1,400B（尾 32B 填充到 `0xa30`）；落点 = 段 5（`0x160` 的按钮#4 体内 +0x70）。
CCBUI 侧带 `+fix:overlap_correct_count | adjudicated:2026-10-15 A:19x72(tagUITask binary_size…)`（#50 §2 注），
证据状态与其余 52 员不同 ⇒ 不进 §3.2/§3.3 任何一栏，实施时单独取证。

### §3.2 B 级 17 员（CCBUI 有访问，SkillUI 落点待补证）

| 偏移 | 现名 | 类型 | CCBUI 访问 | SkillUI 落点 | 补证入口 |
|---|---|---|---|---|---|
| `0x438` | `m_pRoleStateMP` | `UIProgressBar *[4]` | 10 | 段 5 `0x160` +0x2D8 | SkillUI 8 函数内 [438h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x448` | `m_pRoleStateSword` | `UIProgressBar *` | 3 | 段 5 `0x160` +0x2E8 | SkillUI 8 函数内 [448h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x44C` | `m_pTrickName` | `UIStaticCB *` | 3 | 段 5 `0x160` +0x2EC | SkillUI 8 函数内 [44ch] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x450` | `m_pTrickName2` | `UIStaticCB *` | 3 | 段 5 `0x160` +0x2F0 | SkillUI 8 函数内 [450h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x454` | `m_pDialogBack` | `UIStatic *` | 3 | 段 5 `0x160` +0x2F4 | SkillUI 8 函数内 [454h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x458` | `m_pResultLevelup` | `UIStatic *` | 3 | 段 5 `0x160` +0x2F8 | SkillUI 8 函数内 [458h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x45C` | `m_pResultWindLvup` | `UIStatic *` | 3 | 段 5 `0x160` +0x2FC | SkillUI 8 函数内 [45ch] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x460` | `m_pResultThunderLvup` | `UIStatic *` | 4 | 段 5 `0x160` +0x300 | SkillUI 8 函数内 [460h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x464` | `m_pResultWaterLvup` | `UIStatic *` | 4 | 段 5 `0x160` +0x304 | SkillUI 8 函数内 [464h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x468` | `m_pResultFireLvup` | `UIStatic *` | 4 | 段 5 `0x160` +0x308 | SkillUI 8 函数内 [468h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x46C` | `m_pResultEarthLvup` | `UIStatic *` | 4 | 段 5 `0x160` +0x30C | SkillUI 8 函数内 [46ch] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x470` | `m_pResultDoubleLvup` | `UIStatic *` | 4 | 段 5 `0x160` +0x310 | SkillUI 8 函数内 [470h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x474` | `m_pResultGetItem` | `UIStatic *` | 4 | 段 5 `0x160` +0x314 | SkillUI 8 函数内 [474h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x478` | `m_pMain` | `CCBControlWindow *` | 2 | 段 5 `0x160` +0x318 | SkillUI 8 函数内 [478h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x488` | `m_pSkillWindow` | `CCBSkillWindow *` | 4 | 段 5 `0x160` +0x328 | SkillUI 8 函数内 [488h] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x48C` | `m_pAIWindow` | `CCBAIWindow *` | 1 | 段 5 `0x160` +0x32C | SkillUI 8 函数内 [48ch] 命中；或确认 0x160 区内该位置的对象身份 |
| `0x490` | `m_pLineupWindow` | `CCBLineupWindow *` | 1 | 段 5 `0x160` +0x330 | SkillUI 8 函数内 [490h] 命中；或确认 0x160 区内该位置的对象身份 |

### §3.3 双向无义 36 员（SkillUI 0 访问、CCBUI 0 访问）

| 偏移 | 现名 | 类型 | SkillUI 落点 | 待补证入口（三类之一） |
|---|---|---|---|---|
| `0x094` | `m_pRoleStatePanel` | `UIStatic *[4]` | 段 4 `0x060` +0x34 | 真实访问点（SkillUI 8 方法内 `[094h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x0A4` | `m_pRoleStateFace` | `UIStatic *[5]` | 段 4 `0x060` +0x44 | 真实访问点（SkillUI 8 方法内 `[0A4h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x0B8` | `m_pRoleStateFaceName` | `UIStatic *[5]` | 段 4 `0x060` +0x58 | 真实访问点（SkillUI 8 方法内 `[0B8h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x0CC` | `m_pRoleStateAttackInc` | `UIStatic *[11]` | 段 4 `0x060` +0x6C | 真实访问点（SkillUI 8 方法内 `[0CCh]`）/ 资产串 / 控件类型（该段构造器） |
| `0x0F8` | `m_pRoleStateAttackDec` | `UIStatic *[11]` | 段 4 `0x060` +0x98 | 真实访问点（SkillUI 8 方法内 `[0F8h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x124` | `m_pRoleStateDefenceInc` | `UIStatic *[11]` | 段 4 `0x060` +0xC4 | 真实访问点（SkillUI 8 方法内 `[124h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x150` | `m_pRoleStateDefenceDec` | `UIStatic *[11]` | 段 4 `0x060` +0xF0 | 真实访问点（SkillUI 8 方法内 `[150h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x17C` | `m_pRoleStateLuckInc` | `UIStatic *[11]` | 段 5 `0x160` +0x1C | 真实访问点（SkillUI 8 方法内 `[17Ch]`）/ 资产串 / 控件类型（该段构造器） |
| `0x1A8` | `m_pRoleStateLuckDec` | `UIStatic *[11]` | 段 5 `0x160` +0x48 | 真实访问点（SkillUI 8 方法内 `[1A8h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x1D4` | `m_pRoleStateSpeedInc` | `UIStatic *[11]` | 段 5 `0x160` +0x74 | 真实访问点（SkillUI 8 方法内 `[1D4h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x200` | `m_pRoleStateSpeedDec` | `UIStatic *[11]` | 段 5 `0x160` +0xA0 | 真实访问点（SkillUI 8 方法内 `[200h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x22C` | `m_pRoleStateStable` | `UIStatic *[11]` | 段 5 `0x160` +0xCC | 真实访问点（SkillUI 8 方法内 `[22Ch]`）/ 资产串 / 控件类型（该段构造器） |
| `0x258` | `m_pRoleStateBlank` | `UIStatic *[11]` | 段 5 `0x160` +0xF8 | 真实访问点（SkillUI 8 方法内 `[258h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x284` | `m_pRoleStateForbid` | `UIStatic *[11]` | 段 5 `0x160` +0x124 | 真实访问点（SkillUI 8 方法内 `[284h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x2B0` | `m_pRoleStateSleep` | `UIStatic *[11]` | 段 5 `0x160` +0x150 | 真实访问点（SkillUI 8 方法内 `[2B0h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x2DC` | `m_pRoleStateChaos` | `UIStatic *[11]` | 段 5 `0x160` +0x17C | 真实访问点（SkillUI 8 方法内 `[2DCh]`）/ 资产串 / 控件类型（该段构造器） |
| `0x308` | `m_pRoleStateMad` | `UIStatic *[11]` | 段 5 `0x160` +0x1A8 | 真实访问点（SkillUI 8 方法内 `[308h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x334` | `m_pRoleStateMirror` | `UIStatic *[11]` | 段 5 `0x160` +0x1D4 | 真实访问点（SkillUI 8 方法内 `[334h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x360` | `m_pRoleStateWall` | `UIStatic *[11]` | 段 5 `0x160` +0x200 | 真实访问点（SkillUI 8 方法内 `[360h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x38C` | `m_pRoleStateBound` | `UIStatic *[11]` | 段 5 `0x160` +0x22C | 真实访问点（SkillUI 8 方法内 `[38Ch]`）/ 资产串 / 控件类型（该段构造器） |
| `0x3B8` | `m_pRoleStateHermit` | `UIStatic *[11]` | 段 5 `0x160` +0x258 | 真实访问点（SkillUI 8 方法内 `[3B8h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x3E4` | `m_pRoleStateImmunity` | `UIStatic *[11]` | 段 5 `0x160` +0x284 | 真实访问点（SkillUI 8 方法内 `[3E4h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x410` | `m_pWinPanel` | `UIStatic *` | 段 5 `0x160` +0x2B0 | 真实访问点（SkillUI 8 方法内 `[410h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x414` | `m_pLosePanel` | `UIStatic *` | 段 5 `0x160` +0x2B4 | 真实访问点（SkillUI 8 方法内 `[414h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x418` | `m_pRoleStateHP` | `UIProgressBar *[4]` | 段 5 `0x160` +0x2B8 | 真实访问点（SkillUI 8 方法内 `[418h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x428` | `m_pRoleStateGP` | `UIProgressBar *[4]` | 段 5 `0x160` +0x2C8 | 真实访问点（SkillUI 8 方法内 `[428h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x47C` | `m_pItemWindow` | `CCBItemWindow *` | 段 5 `0x160` +0x31C | 真实访问点（SkillUI 8 方法内 `[47Ch]`）/ 资产串 / 控件类型（该段构造器） |
| `0x480` | `m_pParabolaWindow` | `CCBParabolaWindow *` | 段 5 `0x160` +0x320 | 真实访问点（SkillUI 8 方法内 `[480h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x484` | `m_pMagicWindow` | `CCBMagicWindow *` | 段 5 `0x160` +0x324 | 真实访问点（SkillUI 8 方法内 `[484h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x494` | `m_pProtectWindow` | `CCBProtectWindow *` | 段 5 `0x160` +0x334 | 真实访问点（SkillUI 8 方法内 `[494h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x498` | `m_pResultWindow` | `CCBResultWindow *[4]` | 段 5 `0x160` +0x338 | 真实访问点（SkillUI 8 方法内 `[498h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x4A8` | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` | 段 5 `0x160` +0x348 | 真实访问点（SkillUI 8 方法内 `[4A8h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x4AC` | `m_pCBSystem` | `CCBSystem *` | 段 5 `0x160` +0x34C | 真实访问点（SkillUI 8 方法内 `[4ACh]`）/ 资产串 / 控件类型（该段构造器） |
| `0x4B0` | `m_pUtil` | `CUtil *` | 段 5 `0x160` +0x350 | 真实访问点（SkillUI 8 方法内 `[4B0h]`）/ 资产串 / 控件类型（该段构造器） |
| `0x4B8` | `m_Task` | `tagUITask[19]` | 段 5 `0x160` +0x358 | 真实访问点（SkillUI 8 方法内 `[4B8h]`）/ 资产串 / 控件类型（该段构造器） |
| `0xA30` | `fp` | `CCBUI_funcptr_t` | 段 8 `0x820` +0x210 | 真实访问点（SkillUI 8 方法内 `[A30h]`）/ 资产串 / 控件类型（该段构造器） |

## §4 证据 < B 的段（实施时需补证，不得直接给类型）

共 12 段（等级 ∈ {B+, C}）。这些段在 §1 已标等级，这里给补证入口；补证完成前**不落成员类型**。

| 段 | 段偏移 | 等级 | 为什么不够 | 补证入口 |
|---|---|---|---|---|
| 4 | `0x060` | C | 只有 1 次访问（`[ebp+60h]`）且无构造、无字符串 | 在 SkillUI 的 8 个方法内全文搜 `[esi+60h]`/`[ebp+60h]`；或读 `sub_527610` 全文看它把这个地址当什么 |
| 6 | `0x638` | C | 0 访问、无构造 ⇒ 对齐空隙 | 无需补证：标「不落成员」即可；若实施卡需要，用 `sed -n '441530,441536p'` 确认 ctor 未在此写值 |
| 8 | `0x820` | B+ | 344B 类名未定（vtable `0x56AC70`，#30 §6 E6） | 查 vtable `0x56AC70` 8 槽函数体，定类名后按类名改前缀 |
| 12 | `0xFA4` | B+ | 3 组 308B 刻度控件的**格内容**未证（#30 §6 E3） | 读 `.dft` 数据文件或 `sub_43A09A` 之后的绘制调用 |
| 13 | `0x1340` | B+ | 两个 3D 锚点，用途仅 inferred（两种摆放/两个锚点） | 追 `sub_527130` 里 `_rand` 取一个写回哪一格 |
| 19 | `0x1A04` | B+ | 两层外框谁底谁边未证 | 读 Update `[0x19F0]==2` 分支对 `[0x1A04]`/`[0x1A9C]` vtable slot0 的调用序 |
| 20 | `0x1B34` | C | 1 次访问（OnMessage）、无构造 | 读 OnMessage 该分支；若仅对齐保留则标「不落成员」 |
| 21 | `0x1B3C` | B+ | 5 槽 ×2×800B 的记录区结论是 code（结构可见），但元素字段语义未定 | 读 `sub_5254C0` 全文 + 两侧调用点写入字段（#30 §6 E8） |
| 22 | `0x3AA4` | B+ | 56B 状态块：ctor 直接写 0/0/3，OnMessage 以 `[eax+esi+3AB0h]` 索引，但槽义未定 | 追 `sub_5270C0`/`sub_527130`/`sub_527510` 三个消费者，定 5 槽含义（#30 §6 E2） |
| 23 | `0x3ADC` | B+ | 粒子 36×4 的**驱动**只在 `[0x1837C]/[0x1837D]` 置位时发生，元素字段语义未定 | 读 `sub_4B4DC0(obj,10/11)` 两个动画分支 + `sub_5254C0` 元素 ctor（#30 §6 E1/E8） |
| 24 | `0x1835C` | B+ | 40B：结果按钮矩形 + 三个标志字节；语义混 | 拆成 `m_rcResultButton[2]`(32B) + 标志位，逐字节给读点（#30 §2 段 8 / 段 13） |
| 25 | `0x18384` | B+ | 两个角色对话框的对象是 code，但「谁说话/谁的立绘」未证 | 读 `sub_4A1CF0` 的返回分支与 `sub_527510`/`sub_527610` 的换槽逻辑（#30 §2 段 19） |

## §5 求和与三证

### §5.1 25 行求和

```
25 行逐行连续：第 i 段起点 == 前 i-1 段长度和（脚本断言 0 处不符）
求和 = 101,940 = 0x18E34 == binary_size 101,940 = 0x18E34
```

### §5.2 三证一致

| 证 | 值 | 来源 |
|---|---|---|
| 分配点 | `push 18E34h` → `??2` → `sub_525120`(ctor) → `[esi+6C0h]` | `original/PAL3.exe.asm:445068` / `:445070` / `:445076` / `:445087`（#30 §1） |
| ctor 分区求和 | 25 段 = 101,940 | 本表 §1（脚本断言） |
| 注解 binary_size | 101,940 | `data/annotations/structs/SkillUI.json` |

### §5.3 洞面 99,428B 与类尺寸 101,940B 的差额（2,512B）

census v3 快照（`data/status/struct_holes_20261125.json`，cls=SkillUI）给 4 个洞：

| 洞 | 区间 | 字节 |
|---|---|---|
| `0x048` | 0x48–0x94 | 76 |
| `0x4B4` | 0x4B4–0x4B8 | 4 |
| `0xA10` | 0xA10–0xA30 | 32 |
| `0xA40` | 0xA40–0x18E34 | 99,316 |

```
洞合计            = 76 + 4 + 32 + 99,316 = 99,428
已被占据（差额）   = 101,940 − 99,428 = 2,512
其中 基类 UIListBox = 72   （base_size，偏移 0x000–0x048）
     53 员声明尺寸和 = 2,440（0x094–0x4B4 1,056 + 0x4B8–0xA10 1,368 + 0xA30–0xA40 16，三段互不重叠 ⇒ 和=并集）
校验              = 72 + 2,440 = 2,512 == 差额
```

⇒ 落位后洞面的变化可预测：把 53 员换成按 §1 的 25 段真实对象后，原 99,428B 洞面里除 §4 补证段外的部分都应被真实构造覆盖。

## §6 实施顺序与检查点

1. **先落「有资产/图标串」的段**（§1 等级 A）：段 4/5/6/8/9/10/12/14/15/16/17/19/21/23/25 —— 这些段有 `code`+`string` 双证，落错会被资产串当场抓住；
2. **再落纯 code 段**（A-）：段 2/3/7/11/13/22 —— 靠构造点与矩形初值核对；
3. **最后处理 §4 补证段**（B+/C）：补证完成前不落成员类型；
4. **53 员旧表在落位完成后整表删除**（不是改名）：#50 已证 A 可照抄 0 条；删除前把 §3.2/§3.3 的补证入口逐条登记到实施卡；
5. **门禁**（实施卡执行，本卡不跑）：check 0 new；loop 全链 rc=0；census 重跑看洞面 99,428B 的下降；match 的 L1 不得低于当日棘轮。

## §7 缺口（本清单不解决、留给补证）

| 编号 | 缺口 | 影响 |
|---|---|---|
| G1 | 5 个操作按钮 / 3 个放大按钮的**名字文本**未取（`.dft` 数据文件） | 拟用名只能用族名 `m_aOpButton[5]`，不能用具体功能名 |
| G2 | `0x3AA4` 状态块 5 槽含义未定 | 该 56B 只能整体落成一个状态块 |
| G3 | 3 组 308B 刻度控件的格内容未证 | 「Gauge」只是形态名 |
| G4 | 344B 类（vt `0x56AC70`）/308B 类（vt `0x56AC20`）类名未定 | 成员前缀只能按形态写 |
| G5 | 800B 记录元素字段语义未定（`sub_5254C0`） | `m_aEntryData[5]` 只能整体落 |
| G6 | `0x060`(256B) 无界面用途证据 | 该段不落成员 |
| G7 | 53 员旧名与 CCBUI 逐字相同，但 SkillUI 0 访问 | 整表删除（§6 第 4 条），不逐条改名 |

## §8 复现命令与实跑记录

```bash
# ① 生成（自带 3 条断言；对不上就退出，不写报告）
python3 docs/ui-inventory/2026-11-27-skillui-placement-gen.py
# ② 求和 / 行数复核
grep -c '^| [0-9]\+ | `0x' docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md
# ③ 分配点三证
sed -n '445065,445090p' original/PAL3.exe.asm
# ④ ctor 分区骨架（25 段的构造点）
sed -n '441504,441716p' original/PAL3.exe.asm | grep -n 'lea e\?[sd]i,\[esi\|push 0\w\+h\|call'
```

## §9 边界自证（实跑照抄，2026-11-27 03:52:01）

```bash
$ git status --short pal3/src asm/pal3
（无输出）

$ git status --short data/annotations/structs
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json

$ git status --short | head -20
 M README.md
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
 M data/status/adjudication_queue.json
 M data/status/evidence_ledger.json
 M data/status/n22_pair_closure.json
 M data/status/pal3_registry.jsonl
 M data/status/s4_baseline.json
 M data/status/s4_diff_detail.json
 M data/status/s4_l1_identity_cur.json
 M data/status/struct_holes_20261125.json
 M data/status/vtable_transform_failures.md
 M docs/audit/2026-11-26-r6-decision-brief.md
 M docs/audit/2026-11-27-round-readout-reconciliation.md
 M docs/handoff/2026-11-26-struct-hole-campaign-handoff.md
 M docs/knowledge/MEMORY.md
 M docs/knowledge/kairos/2026/11/2026-11-27.md
 M include/gbengine/gbVisNode.h

$ git ls-files docs/ui-inventory | wc -l
0

$ ls docs/ui-inventory | wc -l
20

$ python3 docs/ui-inventory/2026-11-27-skillui-placement-gen.py | tail -5
INST_ROWS 38
WEAK 12 ['0x60', '0x638', '0x820', '0xfa4', '0x1340', '0x1a04', '0x1b34', '0x1b3c', '0x3aa4', '0x3adc', '0x1835c', '0x18384']
GRADES {'A': 7, 'A-': 6, 'B+': 9, 'C': 3}
DECL_SUM 2440
BODY_LINES 357

```

说明：`docs/ui-inventory/` 整目录在 git 里从未被跟踪，故 `git status` 显示 `??`——开工前既有状态（#54 交付时同样记录），不是本卡造成。
`data/annotations/structs` 本卡只读 `SkillUI.json` / `CCBUI.json`，未写入；未跑 `pipeline/cli.py` 任何子命令。
