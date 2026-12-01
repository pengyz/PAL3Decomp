# SkillUI 控件级核对表（#99）

> 用途：#84（SkillUI 落位）开工后**逐行核**——这一行落成什么、允许不允许保形字节数组。
> 与 EquipUI #77 / MainPropUI #79 / LineupUI #81 / #54 rev2 同类；SkillUI 是六类里最后补上的一张。
> 只读：本表不改 annotation、不跑管线；所有数字由 `2026-11-27-skillui-widget-checktable-gen.py` 从既有报告与 asm 现取并断言。

## §0 口径与卡面对照

1. **行=25 分区**（`#56 §1` 的六列清单，#30 的 25 分区口径）。分区求和对上类尺寸 **101,940 = 0x18E34**（脚本断言）。
2. **53 员外来表**取自 `#50 §2`；声明尺寸和 2,440 + 基类 72 = 2,512 = 101,940 − 99,428（洞面），两套口径在 §2 表头并列。
3. **分档**：A=CCBUI 同偏移有真实访问、名字可沿用改名；B=CCBUI 有访问但名字与本类真实结构硬冲突，仅可参考形状；双向无义=两侧 0 访问，禁给名（过渡只用 `m_unk_0x<off>` + name_note）。

**卡面/上游与实测对照（两处数字不符 + 两处口径补充；本表按实测给出，同时列原文，交 PMO 决定是否改卡面、交 #56 修订口径）：**

| # | 卡面/QA 原文 | 实测 | 依据 |
|---|---|---|---|
| 1 | 「`0x1F4C` Yes」 | SkillUI 的 Yes 按钮在 **`0xE4C`**；`0x1F4C` 在 #30/#50/#56/#58/#59 五份报告与 `SkillUI.json` 里 **grep 0 命中**（`0x1F4C` 落在 §1 第 21 行 `0x1B3C`+8,040 的五槽记录区内，不是按钮） | #30 §3.1 L78；`grep -rin 1f4c docs/ui-inventory data/annotations/structs/SkillUI.json` 无输出 |
| 2 | 「`0x820` 三放大镜」 | 对（vtable `0x56AC70`，344B×3，资产 `Do\Magnifier`/`unMagnifier.tga`） | #30 §3.1；#59 E3 |
| 3 | 「`0x1944` Note 文本区」 | 对，但类型是 `UITextArea`（192B），不是通用 260B 文本条 | #30 §3.2；#58 §2.18 |
| 4 | `#56 §1` 第 17 行「`0x1840` 260B 类（ctor `sub_43F7F0`）」 | **不是 260B 类**：对象本身 244B（`push 0F4h`@L430004 → ctor 末笔写 `[esi+0F0h]`@L99610），`0x1934–0x1944` 的 16B 是 `tagRECT`（Init L442647–442650 写 `[1934h]=116h`/`[1938h]=78h`/`[193Ch]=216h`/`[1940h]=1A4h`） | 本卡实读 asm；`0x1840+0xF4=0x1934` 闭合 |

> 第 1 条的判定路径：`0x1F4C` 若真存在应能在 ctor 的 `lea` 或 `??_L` 计数里出现；本卡在 `sub_525120` 全段（asm L441504–441717）扫 `1F4C` 为 0，故按 `0xE4C` 记。

## §1 25 分区控件级核对表（逐行核）

| # | 段偏移 | 长度 | 该区控件或数据 | 落位类型要求 | 关联资产 | 证据指针 | 等级 |
|---|---|---|---|---|---|---|---|
| 1 | `0x000` | 72 | UIListBox 基类（vtable 覆写 0x5706CC） | 允许保形字节数组：基类 `UIListBox`（vtable 覆写 `0x5706CC`），不落成员 | 无资产（数据/状态块） | §2:L49 / sub_43DCD0@441525 | A- |
| 2 | `0x048` | 16 | 窗口矩形 4×dword（left/top/right/bottom） | 允许保形字节数组：窗口矩形 4×dword（由 800×600 派生） | 无资产（数据/状态块） | §2:L50 / Init@442003–442017（由 800×600 派生） | A- |
| 3 | `0x058` | 8 | 逻辑尺寸 800×600 | 允许保形字节数组：逻辑尺寸 800×600（`ctor` 直接写两个 dword） | 无资产（数据/状态块） | §2:L51 / ctor@441534/441535 | A- |
| 4 | `0x060` | 256 | — | 允许保形字节数组：文本缓冲 `char[256]`（`sub_5273D0` 里作 `_sprintf` 目标，见 §4 第 6 条） | 无资产（数据/状态块） | §4:L106 | C |
| 5 | `0x160` | 1,240 | UIPushButton[5]（248×5） | **必须 typed**：UIPushButton[5]（5×248B，`??_L`：`push 0F8h`@441531） | `Do\queue`、`Do\unQueue.tga`（名字表 `off_5706AC`） | §2:L52 / ??_L：push 0F8h@441531、call@441536 | A |
| 6 | `0x638` | 32 | — | 允许保形字节数组：32B 空隙（ctor 0 命中、无对象） | 无资产（数据/状态块） | §4:L107 | C |
| 7 | `0x658` | 456 | UIFrameContainer[3]（152×3） | **必须 typed**：UIFrameContainer[3]（3×152B） | `Do\DoingBk.tga`（另 `Do\ExhibitZoom.tga` 落到 `0x6F0`） | §2:L53 / sub_4422E0@441539/441542/441545 | A |
| 8 | `0x820` | 1,032 | 344B 类[3]（ctor sub_43A770，写 vtable 0x56AC70） | **必须 typed**：未注解 344B 类[3]（vtable `0x56AC70`） | `Do\Magnifier`、`Do\unMagnifier.tga`（名字表 `off_5706C0`） | §2:L54 / ??_L：push 158h@441550、call@441553 | B+ |
| 9 | `0xC28` | 52 | 3×16B 矩形记录 + 4 个 0x01 标志字节 | 允许保形字节数组：3×16B 矩形记录 + 4 个 0x01 标志字节（`tagRECT[3]` + 标志） | 无资产（数据/状态块） | §2:L55 / ctor@441694–441709（mov [edx],cx，ecx=0x01010101）；Init 写矩形@442282 | A- |
| 10 | `0xC5C` | 496 | UIPushButton[2]（248×2） | **必须 typed**：UIPushButton[2]（2×248B） | `Do\Result`（两次同图） | §2:L56 / sub_440740@441554/441557 | A |
| 11 | `0xE4C` | 344 | 344B 类（ctor sub_43A770，vtable 0x56AC70） | **必须 typed**：未注解 344B 类（vtable `0x56AC70`；类名见 §3.3 结论） | `MUIDialog\Normal\Yes` | §2:L57 / sub_43A770@441560 | A |
| 12 | `0xFA4` | 924 | 308B 类[3]（ctor sub_439030，写 vtable 0x56AC20，内部再建 5×0x20 子格） | **必须 typed**：UIProgressBar[3]（**真值 308B = 0x134**，见 §4 第 1 条） | `Do\Magnifier0.tga`（落到第三个进度条 `0x120C`）；三根条本身不带图 | §2:L58 / sub_439030@441565/441568/441571 | B+ |
| 13 | `0x1340` | 24 | gbVec3D[2]（两处 3D 坐标） | 允许保形字节数组：gbVec3D[2]（2×12B，浮点下标寻址） | 无资产（数据/状态块） | §2:L59 / ctor lea edi,[esi+1340h]@441573；Init@442456–442468 写 (−220,−80,0) 与 (220,−80,0) | B+ |
| 14 | `0x1358` | 1,216 | UIFrameContainer[8]（152×8） | **必须 typed**：UIFrameContainer[8]（8×152B） | `SubGame\Appraise\Exhibit\ExhibitRemark.tga`（第 1 框）、`smt_Line.tga`（`0x16E8`/`0x1780`） | §2:L60 / sub_4422E0×8 @441583–441604 | A |
| 15 | `0x1818` | 8 | — | 允许保形字节数组：8B 文本缓冲（写入字符 '-' 与 '2'，见 #58 §2.13） | 无资产（数据/状态块） | §4:L108 | A- |
| 16 | `0x1820` | 32 | 标量区（计时/浮层/选中索引） | 允许保形字节数组：标量区 32B（标志字节） | 无资产（数据/状态块） | §2:L61 / ctor@441702–441705；Update@443286/443297；OnMessage@443484 等 | A- |
| 17 | `0x1840` | 260 | UIButton 244B（ctor `sub_43F7F0`，vtable `0x56AD64`）+ 16B `tagRECT` @`0x1934`–`0x1944` | **必须 typed**：UIButton（**244B**，ctor `sub_43F7F0`，vtable `0x56AD64`）+ **16B `tagRECT`**（`left/top/right/bottom` @`0x1934`–`0x1944`；`push 0F4h`@L430004 → `call`@L430012；矩形写 L442647–442650） | `Communal\TimeBarbk.tga` + `TimeBarFo.tga`（时间条底/前景） | §2:L62 / sub_43F7F0@441611；Init@442124–442161；分配 `push 0F4h`@L430004 / `call sub_43F7F0`@L430012；矩形 L442647–442650 | A |
| 18 | `0x1944` | 192 | UITextArea（ctor sub_444F60） | **必须 typed**：UITextArea（192B） | `MUIDialog\Normal\Note`（备注文本区） | §2:L63 / sub_444F60@441614；Init@442654 | A |
| 19 | `0x1A04` | 304 | UIFrameContainer[2]（152×2） | 允许保形字节数组：两层外框（152B×2，第二个 0 命中 → 保形） | 无资产（数据/状态块） | §2:L64 / sub_4422E0@441617/441620 | B+ |
| 20 | `0x1B34` | 8 | — | 允许保形字节数组：8B（0 命中、无构造） | 无资产（数据/状态块） | §4:L109 | C |
| 21 | `0x1B3C` | 8,040 | 800B 记录[5]（每个槽 2×800B；元素 ctor sub_5254C0） | **必须 typed**：5 槽记录（2×800B/槽，步长 `0x648`，元素 ctor `sub_401810`+`sub_5254C0`） | 无资产（数据/状态块） | §2:L65 / sub_401810(edi=0x1B3C, 0x320, 2, sub_5254C0) @441630，×5（步长 0x648） | B+ |
| 22 | `0x3AA4` | 56 | — | 允许保形字节数组：5 槽状态块 56B（结构见 §3.2，字段可 typed） | 无资产（数据/状态块） | §4:L110 | B+ |
| 23 | `0x3ADC` | 84,096 | UIParticle[36]×4（每段 36×584=0x5220，四段首尾相接止 0x1835C） | **必须 typed**：UIParticle[36] × 4 池（36×584B/池） | 无资产（数据/状态块） | §2:L66 / ??_L：push 24h、push 248h @441638/441654/441662/441670 | B+ |
| 24 | `0x1835C` | 40 | — | 允许保形字节数组：2 rect + 2 门控 + 宿主指针 40B | 无资产（数据/状态块） | §4:L111 | B+ |
| 25 | `0x18384` | 2,736 | UIRoleDialog[2]（1368×2） | **必须 typed**：UIRoleDialog[2]（1,368B，vtable `0x56E190`） | 无资产（数据/状态块） | §2:L67 / sub_4A12F0@441679/441682 | B+ |
| — | 合计 | **101,940** | 25 段连续铺满 0x0–0x18E34 | — | — | — | — |

读法：

- **必须 typed** 的 12 行 = 已证控件/对象，落位时必须给出类型或 `[count]`，不许写成 `uchar[N]`（见 §5）。
- **允许保形**的 13 行 = 基类/矩形/尺寸/文本缓冲/空隙/状态块，允许字节数组但必须在 `name_note` 写留白理由。
- `0x3AA4` 状态块与 `0x1835C` 结果布局两行虽在「允许保形」里，但字段语义已到 B 级（§3.2），落位时建议 typed + 逐字段注释。

## §2 53 员外来表（逐员核）

表头口径：`跨度`=相邻成员偏移差；`声明`=由类型推出的尺寸；本表 53 行声明和 **2,440**，+基类 72 = 2,512；剩余 99,428B 是洞面（=101,940−2,512）。

| # | 偏移 | 跨度 | 声明 | 现名 | 现类型 | CCBUI 同偏移名 | CCBUI 同偏移类型 | 分档 | CCBUI 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x0094` | 16 | 16 | `m_pRoleStatePanel` | `UIStatic *[4]` | `m_pRoleStatePanel` | `UIStatic *[4]` | 双向无义（禁给名） | 0 |
| 2 | `0x00a4` | 20 | 20 | `m_pRoleStateFace` | `UIStatic *[5]` | `m_pRoleStateFace` | `UIStatic *[5]` | 双向无义（禁给名） | 0 |
| 3 | `0x00b8` | 20 | 20 | `m_pRoleStateFaceName` | `UIStatic *[5]` | `m_pRoleStateFaceName` | `UIStatic *[5]` | 双向无义（禁给名） | 0 |
| 4 | `0x00cc` | 44 | 44 | `m_pRoleStateAttackInc` | `UIStatic *[11]` | `m_pRoleStateAttackInc` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 5 | `0x00f8` | 44 | 44 | `m_pRoleStateAttackDec` | `UIStatic *[11]` | `m_pRoleStateAttackDec` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 6 | `0x0124` | 44 | 44 | `m_pRoleStateDefenceInc` | `UIStatic *[11]` | `m_pRoleStateDefenceInc` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 7 | `0x0150` | 44 | 44 | `m_pRoleStateDefenceDec` | `UIStatic *[11]` | `m_pRoleStateDefenceDec` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 8 | `0x017c` | 44 | 44 | `m_pRoleStateLuckInc` | `UIStatic *[11]` | `m_pRoleStateLuckInc` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 9 | `0x01a8` | 44 | 44 | `m_pRoleStateLuckDec` | `UIStatic *[11]` | `m_pRoleStateLuckDec` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 10 | `0x01d4` | 44 | 44 | `m_pRoleStateSpeedInc` | `UIStatic *[11]` | `m_pRoleStateSpeedInc` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 11 | `0x0200` | 44 | 44 | `m_pRoleStateSpeedDec` | `UIStatic *[11]` | `m_pRoleStateSpeedDec` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 12 | `0x022c` | 44 | 44 | `m_pRoleStateStable` | `UIStatic *[11]` | `m_pRoleStateStable` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 13 | `0x0258` | 44 | 44 | `m_pRoleStateBlank` | `UIStatic *[11]` | `m_pRoleStateBlank` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 14 | `0x0284` | 44 | 44 | `m_pRoleStateForbid` | `UIStatic *[11]` | `m_pRoleStateForbid` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 15 | `0x02b0` | 44 | 44 | `m_pRoleStateSleep` | `UIStatic *[11]` | `m_pRoleStateSleep` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 16 | `0x02dc` | 44 | 44 | `m_pRoleStateChaos` | `UIStatic *[11]` | `m_pRoleStateChaos` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 17 | `0x0308` | 44 | 44 | `m_pRoleStateMad` | `UIStatic *[11]` | `m_pRoleStateMad` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 18 | `0x0334` | 44 | 44 | `m_pRoleStateMirror` | `UIStatic *[11]` | `m_pRoleStateMirror` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 19 | `0x0360` | 44 | 44 | `m_pRoleStateWall` | `UIStatic *[11]` | `m_pRoleStateWall` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 20 | `0x038c` | 44 | 44 | `m_pRoleStateBound` | `UIStatic *[11]` | `m_pRoleStateBound` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 21 | `0x03b8` | 44 | 44 | `m_pRoleStateHermit` | `UIStatic *[11]` | `m_pRoleStateHermit` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 22 | `0x03e4` | 44 | 44 | `m_pRoleStateImmunity` | `UIStatic *[11]` | `m_pRoleStateImmunity` | `UIStatic *[11]` | 双向无义（禁给名） | 0 |
| 23 | `0x0410` | 4 | 4 | `m_pWinPanel` | `UIStatic *` | `m_pWinPanel` | `UIStatic *` | 双向无义（禁给名） | 0 |
| 24 | `0x0414` | 4 | 4 | `m_pLosePanel` | `UIStatic *` | `m_pLosePanel` | `UIStatic *` | 双向无义（禁给名） | 0 |
| 25 | `0x0418` | 16 | 16 | `m_pRoleStateHP` | `UIProgressBar *[4]` | `m_pRoleStateHP` | `UIProgressBar *[4]` | 双向无义（禁给名） | 0 |
| 26 | `0x0428` | 16 | 16 | `m_pRoleStateGP` | `UIProgressBar *[4]` | `m_pRoleStateGP` | `UIProgressBar *[4]` | 双向无义（禁给名） | 0 |
| 27 | `0x0438` | 16 | 16 | `m_pRoleStateMP` | `UIProgressBar *[4]` | `m_pRoleStateMP` | `UIProgressBar *[4]` | B（仅同形，不可照抄） | 10 |
| 28 | `0x0448` | 4 | 4 | `m_pRoleStateSword` | `UIProgressBar *` | `m_pRoleStateSword` | `UIProgressBar *` | B（仅同形，不可照抄） | 3 |
| 29 | `0x044c` | 4 | 4 | `m_pTrickName` | `UIStaticCB *` | `m_pTrickName` | `UIStaticCB *` | A（CCBUI 同义，可改名沿用） | 3 |
| 30 | `0x0450` | 4 | 4 | `m_pTrickName2` | `UIStaticCB *` | `m_pTrickName2` | `UIStaticCB *` | A（CCBUI 同义，可改名沿用） | 3 |
| 31 | `0x0454` | 4 | 4 | `m_pDialogBack` | `UIStatic *` | `m_pDialogBack` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 3 |
| 32 | `0x0458` | 4 | 4 | `m_pResultLevelup` | `UIStatic *` | `m_pResultLevelup` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 3 |
| 33 | `0x045c` | 4 | 4 | `m_pResultWindLvup` | `UIStatic *` | `m_pResultWindLvup` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 3 |
| 34 | `0x0460` | 4 | 4 | `m_pResultThunderLvup` | `UIStatic *` | `m_pResultThunderLvup` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 4 |
| 35 | `0x0464` | 4 | 4 | `m_pResultWaterLvup` | `UIStatic *` | `m_pResultWaterLvup` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 4 |
| 36 | `0x0468` | 4 | 4 | `m_pResultFireLvup` | `UIStatic *` | `m_pResultFireLvup` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 4 |
| 37 | `0x046c` | 4 | 4 | `m_pResultEarthLvup` | `UIStatic *` | `m_pResultEarthLvup` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 4 |
| 38 | `0x0470` | 4 | 4 | `m_pResultDoubleLvup` | `UIStatic *` | `m_pResultDoubleLvup` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 4 |
| 39 | `0x0474` | 4 | 4 | `m_pResultGetItem` | `UIStatic *` | `m_pResultGetItem` | `UIStatic *` | A（CCBUI 同义，可改名沿用） | 4 |
| 40 | `0x0478` | 4 | 4 | `m_pMain` | `CCBControlWindow *` | `m_pMain` | `CCBControlWindow *` | A（CCBUI 同义，可改名沿用） | 2 |
| 41 | `0x047c` | 4 | 4 | `m_pItemWindow` | `CCBItemWindow *` | `m_pItemWindow` | `CCBItemWindow *` | 双向无义（禁给名） | 0 |
| 42 | `0x0480` | 4 | 4 | `m_pParabolaWindow` | `CCBParabolaWindow *` | `m_pParabolaWindow` | `CCBParabolaWindow *` | 双向无义（禁给名） | 0 |
| 43 | `0x0484` | 4 | 4 | `m_pMagicWindow` | `CCBMagicWindow *` | `m_pMagicWindow` | `CCBMagicWindow *` | 双向无义（禁给名） | 0 |
| 44 | `0x0488` | 4 | 4 | `m_pSkillWindow` | `CCBSkillWindow *` | `m_pSkillWindow` | `CCBSkillWindow *` | A（CCBUI 同义，可改名沿用） | 4 |
| 45 | `0x048c` | 4 | 4 | `m_pAIWindow` | `CCBAIWindow *` | `m_pAIWindow` | `CCBAIWindow *` | A（CCBUI 同义，可改名沿用） | 1 |
| 46 | `0x0490` | 4 | 4 | `m_pLineupWindow` | `CCBLineupWindow *` | `m_pLineupWindow` | `CCBLineupWindow *` | A（CCBUI 同义，可改名沿用） | 1 |
| 47 | `0x0494` | 4 | 4 | `m_pProtectWindow` | `CCBProtectWindow *` | `m_pProtectWindow` | `CCBProtectWindow *` | 双向无义（禁给名） | 0 |
| 48 | `0x0498` | 16 | 16 | `m_pResultWindow` | `CCBResultWindow *[4]` | `m_pResultWindow` | `CCBResultWindow *[4]` | 双向无义（禁给名） | 0 |
| 49 | `0x04a8` | 4 | 4 | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` | 双向无义（禁给名） | 0 |
| 50 | `0x04ac` | 4 | 4 | `m_pCBSystem` | `CCBSystem *` | `m_pCBSystem` | `CCBSystem *` | 双向无义（禁给名） | 0 |
| 51 | `0x04b0` | 8 | 4 | `m_pUtil` | `CUtil *` | `m_pUtil` | `CUtil *` | 双向无义（禁给名） | 0 |
| 52 | `0x04b8` | 1,400 | 1,368 | `m_Task` | `tagUITask[19]` | `m_Task` | `tagUITask[19]` | 双向无义（禁给名） | 0 |
| 53 | `0x0a30` | 99,332 | 16\* | `fp` | `CCBUI_funcptr_t` | `—` | `—` | 双向无义（禁给名） | 0 |

分档合计：**A 15 / B 2 / 双向无义 36 = 53**（脚本断言）。

\* 末员 `fp@0x0a30` 的声明列在 #50 里是「—」（CCBUI 无此偏移）；本表按本类注解类型 `CCBUI_funcptr_t` 的 binary_size=16 计入，故声明和 = 2,424 + 16 = 2440。

**B 档两条的理由**（本类真实结构里这两条的名字装不下）：

- `0x0438 m_pRoleStateMP UIProgressBar *[4]`：`0x0438` 落在**第 3 个 UIPushButton 体内**（`0x350–0x448`，区内 `+0xE8`），不是进度条起点（#50 §3.3）。
- `0x0448 m_pRoleStateSword UIProgressBar *`：声明 4B **正好是第 4 个按钮的起点**（同名不同源，见 #50 §3.3）。

**A 档的使用边界**：A 档只说明「CCBUI 里这个名字在该偏移被真实访问过」，**不说明 SkillUI 里这一格也是那个东西**——本类 53 员真实访问 0/53（#27/#58），落位写 A 档名时须在 `name_note` 注明「借 CCBUI 名，本类无访问证据」。

## §3 已证控件逐项（卡面③，不得合并成「杂项」）

| 段偏移 | 控件 | 形态 | 资产 | 依据 |
|---|---|---|---|---|
| `0x160` | 五个操作按钮 | UIPushButton[5]（5×248B） | `off_5706AC` 名字表 + 队列/取消队列图标 | #30 §3.1；#59 E1 |
| `0x658` | 三块容器框 | UIFrameContainer[3]（3×152B） | `Do\DoingBk.tga` 等 | #30 §3.2；#58 §2.7 |
| `0x820` | 三个放大镜按钮 | 未注解 344B 类[3]（vtable `0x56AC70`） | `Do\Magnifier` / `unMagnifier.tga` | #30 §3.1；#59 E3 |
| `0xC5C` | 两个结果按钮 | UIPushButton[2]（2×248B） | `Do\Result` | #30 §3.1；#58 §2.10 |
| `0xE4C` | 「确定」按钮（Yes） | 未注解 344B 类（vtable `0x56AC70`） | `MUIDialog\Normal\Yes` | #30 §3.1；#59 E4 |
| `0x1944` | 备注文本区 | UITextArea（192B） | `MUIDialog\Normal\Note` | #30 §3.2；#58 §2.18 |
| `0x1B3C` | 五槽条目记录 | 5 槽 × 2 × 800B（步长 `0x648`） | 无资产（数据） | #58 §2.21；#59 E8 |
| `0x3ADC` | 粒子池 | UIParticle[36] × 4（36×584B） | 无资产（特效） | #30 §3.1；#58 §2.23 |
| `0x18384` | 两个角色对话框 | UIRoleDialog[2]（1,368B） | 无资产（数据驱动立绘） | #30 §3.1；#58 §2.25 |
| `0x3AA4` | 5 槽状态块 | 56B 状态机（见 §3.2 字段表） | 无资产（状态） | #58 §5；#59 E2 |

§3.1 十项与 §1 的对应：前九项各对应 §1 的一行（`0x160`/`0x658`/`0x820`/`0xC5C`/`0xE4C`/`0x1944`/`0x1B3C`/`0x3ADC`/`0x18384`），第十项 `0x3AA4` 是 §1 第 22 行。

§3.2 `0x3AA4` 状态块字段表（#58 §5 / #59 E2，A-）：

| 块内偏移 | 类型 | 含义 | 证据 |
|---|---|---|---|
| +0x00 | dword | 当前槽索引（`AdvanceToNextSlot` 用它乘 248 选按钮） | #59 E2；asm L444364 |
| +0x04 | byte | busy（OnMessage 置 1、AdvanceToNextSlot 清） | #59 E2；L443661 |
| +0x05+idx | byte | 每槽「已执行」 | #59 E2；L444476 |
| +0x06 | byte | 门控（Yes 前须为 0） | #59 E2 |
| +0x08 | dword | 常量 3（初值） | #59 E2；L441644 |
| +0x0C+idx | byte | 每槽「已确认」 | #59 E2；L444365/L444371 |
| +0x14 | dword | 模式（0/1 比对） | #59 E2；L444362 |
| +0x18/19/1A | byte×3 | 标志（含「已放音」`+0x1A`） | #59 E2；L444407/L444442 |

§3.3 344B 类（`0x820`/`0xE4C`）的类名立场：vtable `0x56AC70`，**不是** `UIButton`（`0x56AD64`），判据见 §4 第 6 条；类名留给归属卡（#97 K1），本表只写「未注解 344B 类」。

## §4 对 #59 六处纠正的显式引用（不得回退旧口径）

| # | 旧口径（#30/#28） | #59 定论 | 本表影响的行 | 证据 |
|---|---|---|---|---|
| 1 | 308B 类按注解 `UIProgressBar` 244B | **真值 308 = 0x134**（ctor 末笔 `[esi+130h]` dword；三实例步长 0x134；`0x120C+308=0x1340` 接下一段） | §1 第 12 行 `0xFA4` 长度 924=3×308 | #59 E7（L88886 / L441563/566/569） |
| 2 | `.dft` 由 SkillUI 每实例装载 | `.dft` 属 **56,192B 管理器**（`??2(0DB80h)`@L445047→`sub_528650`@L445067），SkillUI 只拿父指针 | §1 第 11 行 `0xE4C` 附近、§4 第 6 条同源 | #59 E1（L445047–445092） |
| 3 | `0x3AA4` 5 槽含义未定 | 字段表见 §3.2（索引/busy/已执行/门控/常量/已确认/模式/标志） | §1 第 22 行 | #59 E2 |
| 4 | `0xE4C`「Yes」用途未定 | **确认当前队列条目**（写 `[3AB0h+idx]`、拼文本到 `0x18AA4`/`0x1854C`、新条目走 `sub_528D30`+`wa034`） | §1 第 11 行 | #59 E4（L444352–444453） |
| 5 | 名层可作线索（`pal3_names`） | 三例冲突（`0x5257B0`→`CCBUI::InitSkillUI`、`0x525540`→`CCBUI::InitShopUI` 实为析构、`0x527A80`→`SoundContext::CreateSubPanels`），**名层不采用** | 全表 | #59 E5 |
| 6 | 344B 类 = `UIButton` | **≠ UIButton**：`0x56AC70` 八槽 vs `UIButton` `0x56AD64` 七槽（Render `sub_43AD40` vs `sub_43FF70`），且 ctor 多 68B 贴图数组子对象 + 128B 标题区 | §1 第 8/11 行、§3.3 | #59 E6 |

> 另有一条不在 #59 六处内但同样会回退的旧口径：`0x060` 曾被 #30 §4 记「256B 否定/无证据」，#58 §2.13 已改判为**文本缓冲**（`sub_5273D0` 用 `[esi+60h]` 作 `_sprintf` 目标再写给 `0x18AA4`）。本表 §1 第 4 行按 #58。

## §5 落位时按本表逐行核：typed 与保形的分界

**规则（可机械判）**：

1. §1 标记「必须 typed」的 12 行，落位后必须能在源码里看到具体类型或 `[count]`；若只能写 `uchar[N]`，视为未完成，须在卡里写明卡点。
2. 标记「允许保形」的 13 行，必须满足两条之一才允许字节数组：(a) 该段无对象构造（ctor 0 命中，如 `0x638`/`0x1B34`）；(b) 该段是标量/矩形/文本缓冲（非 UI 对象，如 `0x048`/`0x058`/`0x060`）。
3. `0x3AA4`/`0x1835C` 两行建议 typed 但字段语义只到 B 级：允许先落状态块结构 + 逐字段注释，禁止只写一个 `uchar[56]` 了事。
4. **§1 第 17 行（`0x1840`）必须拆两段理解**：244B `UIButton` + 紧跟的 16B `tagRECT`；落位时若只建一个 260B 成员，会把矩形四 dword 吞进按钮体内（本条按 QA 返工意见补，行仍 1 行、总长仍 260）。
5. 53 员里 A 档 15 条可借名，但 name_note 必须写「借 CCBUI 名、本类 0 访问」；B 档 2 条只能用形状描述；双向无义 36 条保持 `m_unk_0x<off>` + name_note，禁数字后缀。
6. 共用构建层：本类 ctor 对 #38 的 8 个 A 族/8 个 B 族 `call` **命中 0**（#69 §6 同法核过 SwordUI），故本表 25 行里没有共用层段；若落位时发现某段其实是共用层产物，按 #63 C8 三判据处置。

**逐行核的动作清单（给 #84 执行者）**：

1. 打开 §1，逐行确认「落位后的成员类型」与「落位类型要求」列相符；不符即列进返工清单。
2. 打开 §2，逐员确认 name_note 里的借名/留白标注是否与分档一致。
3. 打开 §4，确认没有把六处旧口径写回去（尤其 308B 与 244B、344B 与 UIButton）。
4. 落完跑 `python pipeline/cli.py check` 与 `loop` 四段，与本卡 §6 的基线对。

## §6 与 #84 对齐

- #84 的目标尺寸是 **101,940 = 0x18E34**；本表 §1 求和即该值（断言），#84 落位后 `census` 洞面应从 99,428 下降而不应改变类尺寸。
- #56 的六列清单与本表 §1 同源（同为 25 行），差别是本表把「必须 typed / 允许保形」显式化，并补了资产列。
- #58 的 12 个弱段在本表 §1 的等级列保留原等级（B+/C），未升级。
- 缺 member：`0xE4C` 与 `0x820` 是同一个未注解 344B 类（vtable `0x56AC70`）；正名在 #97 K1，落位可先按 §3.3 写「未注解类（0x56AC70，344B）」。
- **本卡是快照对账**：§2 的现名/现类型列取自 `#50` 的文字快照，不是从 `SkillUI.json` 现读。核对时若注解已变，以 §1「落位类型要求」列为准，并把差异记进返工清单。
- **注解侧变化只登记**：`data/annotations/structs/` 下 10 个 json 处于 `M` 状态（#82/#83 等落位卡写入），与 SkillUI 无关的类也在其中；本卡只读、未改任何 json。

## §7 复现与断言

```bash
python3 docs/ui-inventory/2026-11-27-skillui-widget-checktable-gen.py
```

脚本内断言（不符即退出、不写文件）：

| 断言 | 期望 |
|---|---|
| §1 分区行数 | 25 |
| §1 长度求和 | 101,940 |
| §2 成员行数 | 53 |
| §2 声明尺寸和 | 2,440 |
| §2 分档计数 | A 15 / B 2 / 双向无义 36 |
| 每张表列数与表头一致 | 0 处不符 |

## §8 边界自证（生成时实跑）

```
`git status --short pal3/src asm/pal3` → （无输出）
`git status --short data/annotations/structs` → M data/annotations/structs/CCCTData.json /  M data/annotations/structs/EquipUI.json /  M data/annotations/structs/MainPropUI.json /  M data/annotations/structs/PropUI.json /  M data/annotations/structs/RoleStatePanel.json /  M data/annotations/structs/SaleUI.json /  M data/annotations/structs/Scene.json /  M data/annotations/structs/SwordUI.json /  M data/annotations/structs/UIGameFrm.json /  M data/annotations/structs/UITitle_JDHY.json
structs 关键文件 mtime：CCBUI.json=11-22 23:03, EquipUI.json=11-27 07:54, LineupUI.json=11-26 00:59, MainPropUI.json=11-27 05:42, PropUI.json=11-27 04:02, SkillUI.json=11-26 10:37, SwordUI.json=11-27 08:42, UIGameFrm.json=11-27 02:18
晚于本卡开工 08:57 的：无（属并发落位卡写入；本卡只读）
`git ls-files docs/ui-inventory | wc -l` → 0（整目录未纳入 git）
未跑 `pipeline/cli.py` 任何子命令；未改 `data/annotations/`、`pal3/src`、`asm/pal3`。
```
