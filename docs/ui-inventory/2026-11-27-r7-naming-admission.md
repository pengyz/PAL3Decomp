# R7 已落位六类命名准入抽检（#107）

> 本卡只查**落地后的注解名**是否过命名铁律（`#97` 给的是计划，这里查结果）。
> 只读：不改 annotation、不跑管线；写面仅 `docs/ui-inventory/`。本文件由同名 `-gen.py` 生成，数字与行号全部来自扫描。

## §0 口径

**抽检面**：`data/annotations/structs/<Cls>.json` 的 `known_members` + `methods`；
另一路 `data/annotations/functions.json`（243 条全局函数）也扫过——其中仅 2 条与这七类相关（`0x004a5760 LoadGameFrmRenderTarget`、`0x004a8230 ClampToRange`，均非类方法、名字不含禁用形态），故本报告的函数面命中数记为 0。

**判据（脚本实现，非人工目测）**：

| 代码 | 形态 | 出处 |
|---|---|---|
| V1 | 位置序号占位名 `slot_<n>`（命名铁律全禁） | CLAUDE.md 命名铁律 / #97 §4 自查表 |
| V2 | 函数地址当名字 `sub_<hex>`（命名铁律全禁） | CLAUDE.md 命名铁律 / #97 §4 自查表 |
| V3 | 下划线 todo 式占位 `_todo_`（命名铁律全禁） | CLAUDE.md 命名铁律 / #97 §4 自查表 |
| V4 | `variable_<n>` 形（卡面明确列入） | CLAUDE.md 命名铁律 / #97 §4 自查表 |
| V5 | 地址式伪名：名尾 `_<hex/十进制>`（命名铁律禁伪语义；C8 方法消歧形不在此列） | CLAUDE.md 命名铁律 / #97 §4 自查表 |
| P | `m_unk_0x<off>` 留白形（**不是违规**，是 #97 R-C 认可的真留白写法） | #97 §1 第 1/9/15 行 |
| M | 语义与类型机械不符（标量前缀+类指针类型 / 数组前缀+非数组类型）——只做**待核**，不判违规 | 本卡新增，见 §5 |

**分档**：

- **(a) 占位且无 `name_note`**：注解里仍是占位名，且没有任何证据链说明为什么占位 ⇒ 准入未完成，需正名卡。
- **(b) 允许过渡态**：占位/伪语义名但有 `name_note` 证据链，**或**在存量伪语义台账 `data/annotations/archive/pseudo_semantic_names_20261118.json` 在档（CLAUDE.md 存量过渡条款：合法过渡、禁新增），**或**方法名属 C8 同名双址消歧形（`X_<addr>`，后缀=自身地址低 4 位）。

**白名单（不算违规）**：

- `m_unk_0x<off>`（真留白写法，按 (a)/(b) 单独分档，不进 §2 硬违规）。
- 真实序数语义名：`m_par2/m_par3/m_par4`、`m_SwordIdx2`、`m_ljsNum` 之类——数字是语义的一部分，不是装饰后缀。
- 方法名 C8 消歧形：后缀等于自身函数地址低 4 位（脚本逐条核，仅当成立才豁免）。
- 数组维度写在 `type` 里（`unsigned char[5][344]`）——`name` 本身不含数字，不计 V5。

**行号取法**：脚本按 `"<offset>": {` 精确匹配定位并在断言里回读该行确认含该 offset；不手抄。
行号绑定**扫描时磁盘版本**——§1 表已记每个文件的 sha256[:16] 与 mtime；该文件若被并发卡改写，行号会漂，重跑生成器即可（脚本自带定位+回读断言）。

**不评价**：布局、尺寸、成员类型是否正确、归属是否合理——那属验收侧口径（本卡 §5 的 M 项也只是"名字与类型的机械矛盾"，不是尺寸裁决）。

## §1 逐类抽检范围与命中数

| 类 | 注解文件 | binary_size | 成员 | 方法 | V1–V5 硬违规（成员） | (a) 占位无 note | (b) 占位有 note | 台账在档 | M 待核 | 文件 sha256[:16] | mtime |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PropUI | `data/annotations/structs/PropUI.json` | 28892 | 50 | 21 | 0 | 6 | 3 | 0 | 0 | `631686cde864b8d3` | 2026-11-27 04:02:18 |
| MainPropUI | `data/annotations/structs/MainPropUI.json` | 219984 | 36 | 18 | 0 | 21 | 0 | 0 | 0 | `6c6429e7030fb93e` | 2026-11-27 05:42:25 |
| EquipUI | `data/annotations/structs/EquipUI.json` | 266260 | 55 | 18 | 0 | 19 | 0 | 0 | 0 | `dfc293553a6cda6b` | 2026-11-27 07:54:58 |
| LineupUI | `data/annotations/structs/LineupUI.json` | 162772 | 60 | 36 | 0 | 32 | 1 | 0 | 0 | `0cd110923c9d8cc8` | 2026-11-27 10:47:48 |
| SwordUI | `data/annotations/structs/SwordUI.json` | 402824 | 106 | 7 | 0 | 7 | 0 | 0 | 0 | `4c672013bc114d2f` | 2026-11-27 08:42:46 |
| UITitle_JDHY | `data/annotations/structs/UITitle_JDHY.json` | 290488 | 43 | 23 | 0 | 31 | 0 | 1 | 0 | `239e616eca24a264` | 2026-11-27 00:21:56 |
| UIGameFrm | `data/annotations/structs/UIGameFrm.json` | 28268 | 36 | 11 | 4 | 0 | 0 | 1 | 3 | `d9a6fd61d296b8f0` | 2026-11-27 02:18:13 |
| **合计** | 7 个文件 | — | **386** | **134** | **4** | **116** | **4** | **2** | **3** | — | — |

### 1.1 规则 × 类 命中矩阵（含 0 命中，作为扫描面证据；V1–V5 行为**成员+方法**合计）

| 规则 | PropUI | MainPropUI | EquipUI | LineupUI | SwordUI | UITitle_JDHY | UIGameFrm | 合计 |
|---|---|---|---|---|---|---|---|---|
| V1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| V2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| V3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| V4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| V5 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | **5** |
| P | 9 | 21 | 19 | 33 | 7 | 31 | 0 | **120** |
| M | 0 | 0 | 0 | 0 | 0 | 0 | 3 | **3** |

方法面：134 个方法名命中 V1–V5 共 1 条（`_init_44f8d0`，见 §2 末行）；C8 消歧形 1 条（`OnMessage_7bb0`，见 §4.3）。

## §2 V1–V5 硬违规（5 条：成员 4 + 方法 1，全部在 UIGameFrm）

| 类 | 偏移/地址 | 现名 | 类型 | 违反 | 行号 | source 摘录 |
|---|---|---|---|---|---|---|
| UIGameFrm | `0x44` | `m_nField_044` | `int` | V5 | `UIGameFrm.json:59` | binary:gap_r2 |
| UIGameFrm | `0x280` | `m_nTodo_280` | `unsigned char` | V5 | `UIGameFrm.json:23` | binary:5x abs refs, byte access (0x280) / [批4 诚实化 2026-10-16 |
| UIGameFrm | `0x281` | `m_nTodo_281` | `unsigned char` | V5 | `UIGameFrm.json:29` | binary:6x abs refs, byte access (0x281) / [批4 诚实化 2026-10-16 |
| UIGameFrm | `0x282` | `m_nTodo_282` | `unsigned char` | V5 | `UIGameFrm.json:35` | binary:6x abs refs, byte access (0x282) / [批4 诚实化 2026-10-16 |
| UIGameFrm | `0x0044f8d0`（方法） | `_init_44f8d0` | —（方法无 type 字段） | V5 | `UIGameFrm.json:349` | [函数归属判定 2026-10-17·主攻点 2 续] IDB 类限定名 CGameData::_init_44f8d0 |

要点：

- `m_nTodo_280/281/282` 与 `m_nField_044` 都是**地址重复型伪名**——名字里的数字就是自己的偏移，语义=0，与 `_todo_` 同效。
- `_init_44f8d0`（UIGameFrm 方法）：地址后缀重复自身地址，且本类只有这一个 `_init` 基名 ⇒ **不成立 C8 消歧**，判 V5；同时首字母小写下划线前缀也不符方法名风格（同类 `Init` 在 PropUI/EquipUI 都有）。
- `_init_44f8d0` 的 source 自记「IDB 类限定名 `CGameData::_init_44f8d0`」——名字与归属都可能待核；本卡只判名字形态（V5），归属交由归属卡，不在此裁决。
- 这 4 条成员**不在**存量伪语义台账里（台账 `UIGameFrm` 只登记 `m_pGameObjB`、`m_fTimerC`），所以不适用过渡条款 ⇒ 需正名卡。
- 这 4 条的邻居是真实语义名（`m_nPlayerMoney/m_nMoneyAdd/m_nMoneySub/m_nStorePriceMod` 在 `0x270`–`0x27c`，`0x280`–`0x282` 三个字节紧跟其后；`0x44` 是头区）⇒ 证据入口清楚：读 UIGameFrm 里对 `+280h/+281h/+282h/+44h` 的读写点。

## §3 (a) 占位且无 name_note（116 条）

这 116 条是 `m_unk_0x<off>` 留白形**且没有任何 note**：不是铁律违规（#97 R-C 允许该写法），
但按卡面定义属"注解里仍是占位、准入未完成"。先按类给出量，再给全表。

### 3.1 按类型族归组（同类条目先归组，避免 116 张卡）

| 类 | 类型族 | 条数 | 偏移 |
|---|---|---|---|
| PropUI | UIFrameContainer 容器 | 6 | `0x545c`、`0x56cc`、`0x605c`、`0x6950`、`0x69e8`、`0x6a80` |
| MainPropUI | UIFrameContainer 容器 | 10 | `0x180`、`0x218`、`0x2b0`、`0x11d0`、`0x1268`、`0x31e88`、`0x33e44`、`0x348f4`、`0x3498c`、`0x350ac` |
| MainPropUI | 数据/标量区 | 6 | `0x60`、`0x25b00`、`0x32180`、`0x341d4`、`0x348a0`、`0x35600` |
| MainPropUI | 344B 元素族 | 5 | `0x3378c`、`0x341e4`、`0x35610`、`0x35768`、`0x358c0` |
| EquipUI | UIFrameContainer 容器 | 12 | `0x294`、`0x32c`、`0x3c4`、`0x12e4`、`0x137c`、`0x2c184`、`0x2c21c`、`0x2c2b4`、`0x2c35c`、`0x2c3f4`、`0x2d26c`、`0x2d358` |
| EquipUI | 数据/标量区 | 7 | `0x64`、`0x171`、`0x26c`、`0x27c`、`0x28c`、`0x2c34c`、`0x2f8b4` |
| LineupUI | 152B 容器 | 22 | `0x170`、`0x1128`、`0x11c0`、`0x25d4c`、`0x25de4`、`0x25e7c`、`0x25f14`、`0x25fac`、`0x26044`、`0x260dc`、`0x26174`、`0x2620c`、`0x262a4`、`0x2633c`、`0x263d4`、`0x2646c`、`0x26504`、`0x2659c`、`0x26634`、`0x266cc`、`0x267a4`、`0x2683c` |
| LineupUI | 248B UIPushButton | 6 | `0x26b84`、`0x26c7c`、`0x26d74`、`0x26e6c`、`0x26f64`、`0x2705c` |
| LineupUI | 308B 控件 | 2 | `0x25ae4`、`0x25c18` |
| LineupUI | 344B 元素族 | 2 | `0x268d4`、`0x26a2c` |
| SwordUI | 数据/标量区 | 5 | `0x204`、`0x5548`、`0x5551`、`0x61aa8`、`0x62585` |
| SwordUI | 344B 元素族 | 2 | `0x6800`、`0x6958` |
| UITitle_JDHY | 数据/标量区 | 15 | `0x168`、`0x16c`、`0x11b0`、`0x12f0`、`0x136f0`、`0x25af0`、`0x25b10`、`0x25b70`、`0x45a18`、`0x45a28`、`0x45b38`、`0x45b40`、`0x45c50`、`0x45e90`、`0x45eac` |
| UITitle_JDHY | UIFrameContainer 容器 | 8 | `0x468`、`0x1118`、`0x11c0`、`0x1258`、`0x25b7c`、`0x25c14`、`0x45d60`、`0x45df8` |
| UITitle_JDHY | 344B 元素族 | 3 | `0x658`、`0x25e9c`、`0x45768` |
| UITitle_JDHY | 1368B UIRoleDialog | 3 | `0x45eb0`、`0x46408`、`0x46960` |
| UITitle_JDHY | 248B UIPushButton | 2 | `0x25cac`、`0x25da4` |

### 3.2 全表（116 条）

| # | 类 | 偏移 | 现名 | 类型 | 行号 |
|---|---|---|---|---|---|
| 1 | PropUI | `0x545c` | `m_unk_0x545C` | `UIFrameContainer` | `PropUI.json:160` |
| 2 | PropUI | `0x56cc` | `m_unk_0x56CC` | `UIFrameContainer` | `PropUI.json:184` |
| 3 | PropUI | `0x605c` | `m_unk_0x605C` | `UIFrameContainer` | `PropUI.json:208` |
| 4 | PropUI | `0x6950` | `m_unk_0x6950` | `UIFrameContainer` | `PropUI.json:253` |
| 5 | PropUI | `0x69e8` | `m_unk_0x69E8` | `UIFrameContainer` | `PropUI.json:259` |
| 6 | PropUI | `0x6a80` | `m_unk_0x6A80` | `UIFrameContainer` | `PropUI.json:265` |
| 7 | MainPropUI | `0x60` | `m_unk_0x60` | `unsigned char[264]` | `MainPropUI.json:23` |
| 8 | MainPropUI | `0x180` | `m_unk_0x180` | `UIFrameContainer` | `MainPropUI.json:35` |
| 9 | MainPropUI | `0x218` | `m_unk_0x218` | `UIFrameContainer` | `MainPropUI.json:41` |
| 10 | MainPropUI | `0x2b0` | `m_unk_0x2B0` | `UIFrameContainer` | `MainPropUI.json:47` |
| 11 | MainPropUI | `0x11d0` | `m_unk_0x11D0` | `UIFrameContainer` | `MainPropUI.json:59` |
| 12 | MainPropUI | `0x1268` | `m_unk_0x1268` | `UIFrameContainer` | `MainPropUI.json:65` |
| 13 | MainPropUI | `0x25b00` | `m_unk_0x25B00` | `unsigned char[140]` | `MainPropUI.json:83` |
| 14 | MainPropUI | `0x31e88` | `m_unk_0x31E88` | `UIFrameContainer[5]` | `MainPropUI.json:95` |
| 15 | MainPropUI | `0x32180` | `m_unk_0x32180` | `unsigned char[16]` | `MainPropUI.json:101` |
| 16 | MainPropUI | `0x3378c` | `m_unk_0x3378C` | `UIButton[5]` | `MainPropUI.json:119` |
| 17 | MainPropUI | `0x33e44` | `m_unk_0x33E44` | `UIFrameContainer[6]` | `MainPropUI.json:125` |
| 18 | MainPropUI | `0x341d4` | `m_unk_0x341D4` | `unsigned char[16]` | `MainPropUI.json:131` |
| 19 | MainPropUI | `0x341e4` | `m_unk_0x341E4` | `UIButton[5]` | `MainPropUI.json:137` |
| 20 | MainPropUI | `0x348a0` | `m_unk_0x348A0` | `unsigned char[84]` | `MainPropUI.json:149` |
| 21 | MainPropUI | `0x348f4` | `m_unk_0x348F4` | `UIFrameContainer` | `MainPropUI.json:155` |
| 22 | MainPropUI | `0x3498c` | `m_unk_0x3498C` | `UIFrameContainer[12]` | `MainPropUI.json:161` |
| 23 | MainPropUI | `0x350ac` | `m_unk_0x350AC` | `UIFrameContainer` | `MainPropUI.json:167` |
| 24 | MainPropUI | `0x35600` | `m_unk_0x35600` | `unsigned char[16]` | `MainPropUI.json:185` |
| 25 | MainPropUI | `0x35610` | `m_unk_0x35610` | `UIButton` | `MainPropUI.json:191` |
| 26 | MainPropUI | `0x35768` | `m_unk_0x35768` | `UIButton` | `MainPropUI.json:197` |
| 27 | MainPropUI | `0x358c0` | `m_unk_0x358C0` | `UIButton` | `MainPropUI.json:203` |
| 28 | EquipUI | `0x64` | `m_unk_0x64` | `unsigned char[4]` | `EquipUI.json:29` |
| 29 | EquipUI | `0x171` | `m_unk_0x171` | `unsigned char[3]` | `EquipUI.json:95` |
| 30 | EquipUI | `0x26c` | `m_unk_0x26c` | `unsigned char[16]` | `EquipUI.json:113` |
| 31 | EquipUI | `0x27c` | `m_unk_0x27c` | `int[4]` | `EquipUI.json:119` |
| 32 | EquipUI | `0x28c` | `m_unk_0x28c` | `unsigned char[8]` | `EquipUI.json:125` |
| 33 | EquipUI | `0x294` | `m_unk_0x294` | `UIFrameContainer` | `EquipUI.json:131` |
| 34 | EquipUI | `0x32c` | `m_unk_0x32c` | `UIFrameContainer` | `EquipUI.json:137` |
| 35 | EquipUI | `0x3c4` | `m_unk_0x3c4` | `UIFrameContainer` | `EquipUI.json:143` |
| 36 | EquipUI | `0x12e4` | `m_unk_0x12e4` | `UIFrameContainer` | `EquipUI.json:155` |
| 37 | EquipUI | `0x137c` | `m_unk_0x137c` | `UIFrameContainer` | `EquipUI.json:161` |
| 38 | EquipUI | `0x2c184` | `m_unk_0x2c184` | `UIFrameContainer` | `EquipUI.json:203` |
| 39 | EquipUI | `0x2c21c` | `m_unk_0x2c21c` | `UIFrameContainer` | `EquipUI.json:209` |
| 40 | EquipUI | `0x2c2b4` | `m_unk_0x2c2b4` | `UIFrameContainer` | `EquipUI.json:215` |
| 41 | EquipUI | `0x2c34c` | `m_unk_0x2c34c` | `unsigned char[16]` | `EquipUI.json:221` |
| 42 | EquipUI | `0x2c35c` | `m_unk_0x2c35c` | `UIFrameContainer` | `EquipUI.json:227` |
| 43 | EquipUI | `0x2c3f4` | `m_unk_0x2c3f4` | `UIFrameContainer` | `EquipUI.json:233` |
| 44 | EquipUI | `0x2d26c` | `m_unk_0x2d26c` | `UIFrameContainer` | `EquipUI.json:251` |
| 45 | EquipUI | `0x2d358` | `m_unk_0x2d358` | `UIFrameContainer` | `EquipUI.json:264` |
| 46 | EquipUI | `0x2f8b4` | `m_unk_0x2f8b4` | `unsigned char[16]` | `EquipUI.json:294` |
| 47 | LineupUI | `0x170` | `m_unk_0x170` | `unsigned char[152]` | `LineupUI.json:53` |
| 48 | LineupUI | `0x1128` | `m_unk_0x1128` | `unsigned char[152]` | `LineupUI.json:159` |
| 49 | LineupUI | `0x11c0` | `m_unk_0x11c0` | `unsigned char[152]` | `LineupUI.json:165` |
| 50 | LineupUI | `0x25ae4` | `m_unk_0x25ae4` | `unsigned char[308]` | `LineupUI.json:195` |
| 51 | LineupUI | `0x25c18` | `m_unk_0x25c18` | `unsigned char[308]` | `LineupUI.json:201` |
| 52 | LineupUI | `0x25d4c` | `m_unk_0x25d4c` | `unsigned char[152]` | `LineupUI.json:207` |
| 53 | LineupUI | `0x25de4` | `m_unk_0x25de4` | `unsigned char[152]` | `LineupUI.json:213` |
| 54 | LineupUI | `0x25e7c` | `m_unk_0x25e7c` | `unsigned char[152]` | `LineupUI.json:219` |
| 55 | LineupUI | `0x25f14` | `m_unk_0x25f14` | `unsigned char[152]` | `LineupUI.json:225` |
| 56 | LineupUI | `0x25fac` | `m_unk_0x25fac` | `unsigned char[152]` | `LineupUI.json:231` |
| 57 | LineupUI | `0x26044` | `m_unk_0x26044` | `unsigned char[152]` | `LineupUI.json:237` |
| 58 | LineupUI | `0x260dc` | `m_unk_0x260dc` | `unsigned char[152]` | `LineupUI.json:243` |
| 59 | LineupUI | `0x26174` | `m_unk_0x26174` | `unsigned char[152]` | `LineupUI.json:249` |
| 60 | LineupUI | `0x2620c` | `m_unk_0x2620c` | `unsigned char[152]` | `LineupUI.json:255` |
| 61 | LineupUI | `0x262a4` | `m_unk_0x262a4` | `unsigned char[152]` | `LineupUI.json:261` |
| 62 | LineupUI | `0x2633c` | `m_unk_0x2633c` | `unsigned char[152]` | `LineupUI.json:267` |
| 63 | LineupUI | `0x263d4` | `m_unk_0x263d4` | `unsigned char[152]` | `LineupUI.json:273` |
| 64 | LineupUI | `0x2646c` | `m_unk_0x2646c` | `unsigned char[152]` | `LineupUI.json:279` |
| 65 | LineupUI | `0x26504` | `m_unk_0x26504` | `unsigned char[152]` | `LineupUI.json:285` |
| 66 | LineupUI | `0x2659c` | `m_unk_0x2659c` | `unsigned char[152]` | `LineupUI.json:291` |
| 67 | LineupUI | `0x26634` | `m_unk_0x26634` | `unsigned char[152]` | `LineupUI.json:297` |
| 68 | LineupUI | `0x266cc` | `m_unk_0x266cc` | `unsigned char[152]` | `LineupUI.json:303` |
| 69 | LineupUI | `0x267a4` | `m_unk_0x267a4` | `unsigned char[152]` | `LineupUI.json:309` |
| 70 | LineupUI | `0x2683c` | `m_unk_0x2683c` | `unsigned char[152]` | `LineupUI.json:315` |
| 71 | LineupUI | `0x268d4` | `m_unk_0x268d4` | `unsigned char[344]` | `LineupUI.json:321` |
| 72 | LineupUI | `0x26a2c` | `m_unk_0x26a2c` | `unsigned char[344]` | `LineupUI.json:327` |
| 73 | LineupUI | `0x26b84` | `m_unk_0x26b84` | `UIPushButton` | `LineupUI.json:333` |
| 74 | LineupUI | `0x26c7c` | `m_unk_0x26c7c` | `UIPushButton` | `LineupUI.json:339` |
| 75 | LineupUI | `0x26d74` | `m_unk_0x26d74` | `UIPushButton` | `LineupUI.json:345` |
| 76 | LineupUI | `0x26e6c` | `m_unk_0x26e6c` | `UIPushButton` | `LineupUI.json:351` |
| 77 | LineupUI | `0x26f64` | `m_unk_0x26f64` | `UIPushButton` | `LineupUI.json:357` |
| 78 | LineupUI | `0x2705c` | `m_unk_0x2705c` | `UIPushButton` | `LineupUI.json:363` |
| 79 | SwordUI | `0x204` | `m_unk_0x204` | `int[2]` | `SwordUI.json:61` |
| 80 | SwordUI | `0x5548` | `m_unk_0x5548` | `unsigned char[8]` | `SwordUI.json:115` |
| 81 | SwordUI | `0x5551` | `m_unk_0x5551` | `unsigned char[3]` | `SwordUI.json:127` |
| 82 | SwordUI | `0x6800` | `m_unk_0x6800` | `unsigned char[344]` | `SwordUI.json:247` |
| 83 | SwordUI | `0x6958` | `m_unk_0x6958` | `unsigned char[344]` | `SwordUI.json:253` |
| 84 | SwordUI | `0x61aa8` | `m_unk_0x61AA8` | `unsigned char[40]` | `SwordUI.json:619` |
| 85 | SwordUI | `0x62585` | `m_unk_0x62585` | `unsigned char[3]` | `SwordUI.json:649` |
| 86 | UITitle_JDHY | `0x168` | `m_unk_0x168` | `unsigned char` | `UITitle_JDHY.json:29` |
| 87 | UITitle_JDHY | `0x16c` | `m_unk_0x16c` | `int` | `UITitle_JDHY.json:35` |
| 88 | UITitle_JDHY | `0x468` | `m_unk_0x468` | `UIFrameContainer` | `UITitle_JDHY.json:71` |
| 89 | UITitle_JDHY | `0x658` | `m_unk_0x658` | `unsigned char[8][344]` | `UITitle_JDHY.json:83` |
| 90 | UITitle_JDHY | `0x1118` | `m_unk_0x1118` | `UIFrameContainer` | `UITitle_JDHY.json:95` |
| 91 | UITitle_JDHY | `0x11b0` | `m_unk_0x11B0` | `int[4]` | `UITitle_JDHY.json:89` |
| 92 | UITitle_JDHY | `0x11c0` | `m_unk_0x11C0` | `UIFrameContainer` | `UITitle_JDHY.json:101` |
| 93 | UITitle_JDHY | `0x1258` | `m_unk_0x1258` | `UIFrameContainer` | `UITitle_JDHY.json:107` |
| 94 | UITitle_JDHY | `0x12f0` | `m_unk_0x12F0` | `unsigned char[128][584]` | `UITitle_JDHY.json:113` |
| 95 | UITitle_JDHY | `0x136f0` | `m_unk_0x136F0` | `unsigned char[128][584]` | `UITitle_JDHY.json:119` |
| 96 | UITitle_JDHY | `0x25af0` | `m_unk_0x25AF0` | `int[8]` | `UITitle_JDHY.json:125` |
| 97 | UITitle_JDHY | `0x25b10` | `m_unk_0x25B10` | `int[6][4]` | `UITitle_JDHY.json:131` |
| 98 | UITitle_JDHY | `0x25b70` | `m_unk_0x25B70` | `unsigned char[12]` | `UITitle_JDHY.json:137` |
| 99 | UITitle_JDHY | `0x25b7c` | `m_unk_0x25B7C` | `UIFrameContainer` | `UITitle_JDHY.json:143` |
| 100 | UITitle_JDHY | `0x25c14` | `m_unk_0x25C14` | `UIFrameContainer` | `UITitle_JDHY.json:149` |
| 101 | UITitle_JDHY | `0x25cac` | `m_unk_0x25CAC` | `UIPushButton` | `UITitle_JDHY.json:155` |
| 102 | UITitle_JDHY | `0x25da4` | `m_unk_0x25DA4` | `UIPushButton` | `UITitle_JDHY.json:161` |
| 103 | UITitle_JDHY | `0x25e9c` | `m_unk_0x25E9C` | `unsigned char[3][344]` | `UITitle_JDHY.json:167` |
| 104 | UITitle_JDHY | `0x45768` | `m_unk_0x45768` | `unsigned char[2][344]` | `UITitle_JDHY.json:185` |
| 105 | UITitle_JDHY | `0x45a18` | `m_unk_0x45A18` | `int[4]` | `UITitle_JDHY.json:191` |
| 106 | UITitle_JDHY | `0x45a28` | `m_unk_0x45A28` | `unsigned char[272]` | `UITitle_JDHY.json:197` |
| 107 | UITitle_JDHY | `0x45b38` | `m_unk_0x45B38` | `int[2]` | `UITitle_JDHY.json:233` |
| 108 | UITitle_JDHY | `0x45b40` | `m_unk_0x45B40` | `unsigned char[272]` | `UITitle_JDHY.json:203` |
| 109 | UITitle_JDHY | `0x45c50` | `m_unk_0x45C50` | `unsigned char[272]` | `UITitle_JDHY.json:209` |
| 110 | UITitle_JDHY | `0x45d60` | `m_unk_0x45D60` | `UIFrameContainer` | `UITitle_JDHY.json:215` |
| 111 | UITitle_JDHY | `0x45df8` | `m_unk_0x45DF8` | `UIFrameContainer` | `UITitle_JDHY.json:221` |
| 112 | UITitle_JDHY | `0x45e90` | `m_unk_0x45E90` | `int[7]` | `UITitle_JDHY.json:227` |
| 113 | UITitle_JDHY | `0x45eac` | `m_unk_0x45EAC` | `unsigned char` | `UITitle_JDHY.json:239` |
| 114 | UITitle_JDHY | `0x45eb0` | `m_unk_0x45EB0` | `UIRoleDialog` | `UITitle_JDHY.json:245` |
| 115 | UITitle_JDHY | `0x46408` | `m_unk_0x46408` | `UIRoleDialog` | `UITitle_JDHY.json:251` |
| 116 | UITitle_JDHY | `0x46960` | `m_unk_0x46960` | `UIRoleDialog` | `UITitle_JDHY.json:257` |

## §4 (b) 允许过渡态（8 条：4 占位有 note + 2 台账在档 + 1 C8 方法 + 1 方法名同形不豁免说明）

### 4.1 占位但有 name_note（4 条）

| 类 | 偏移 | 现名 | 类型 | 行号 | name_note 摘录 |
|---|---|---|---|---|---|
| PropUI | `0x4a70` | `m_unk_0x4A70` | `UIFrameContainer[5]` | `PropUI.json:140` | 5 个容器仅 span 有证，用途未证；命名按规则留白 |
| PropUI | `0x65cc` | `m_unk_0x65CC` | `int[8]` | `PropUI.json:221` | 数量按钮组头部（用途 inferred），成员级待补证 |
| PropUI | `0x70b4` | `m_unk_0x70B4` | `unsigned char[28]` | `PropUI.json:301` | 尾标量区（状态/时间 inferred），成员级待补证 |
| LineupUI | `0x208` | `m_unk_0x208` | `UIFrameContainer` | `LineupUI.json:59` | 旧注解语料名 m_TimeMoney 已按 #81/#42 归到 0xDD0（资产串 StpCtl\System）；本 0x208 是 ctor 独立构造的 152B 容器（sub_4422E0），保留留白名 |

### 4.2 存量伪语义台账在档（2 条，CLAUDE.md 过渡条款）

| 类 | 偏移 | 现名 | 类型 | 行号 | 台账形态 |
|---|---|---|---|---|---|
| UITitle_JDHY | `0x338` | `m_OutFrameB` | `UIFrameContainer` | `UITitle_JDHY.json:59` | HOLLOW 词/字母后缀族，登记于 `pseudo_semantic_names_20261118.json` → 合法过渡、禁新增 |
| UIGameFrm | `0x6e18` | `m_pGameObjB` | `UITitle_YXXX *` | `UIGameFrm.json:53` | HOLLOW 词/字母后缀族，登记于 `pseudo_semantic_names_20261118.json` → 合法过渡、禁新增 |

### 4.3 方法名 C8 消歧形（1 条）

| 类 | 地址 | 现名 | 行号 | 豁免依据 |
|---|---|---|---|---|
| LineupUI | `0x00477bb0` | `OnMessage_7bb0` | `LineupUI.json:418` | 后缀 `7bb0` == 函数地址低 4 位（C8 同名双址消歧形） |

注意：C8 只豁免**真消歧**——后缀等于自身地址低 4 位**且**同类存在 ≥2 个同基名方法。`_init_44f8d0` 虽有地址后缀但同类只有它一个 `_init`，故不豁免、按 §2 判 V5；成员名重复自身偏移（`m_nTodo_280`）同样不属 C8。

## §5 语义/类型机械不符（3 条，待核不判违规）

| 类 | 偏移 | 现名 | 类型 | 行号 | 矛盾形态 |
|---|---|---|---|---|---|
| UIGameFrm | `0x104` | `m_nInit` | `UIWnd *` | `UIGameFrm.json:185` | 标量前缀 + 类指针类型 |
| UIGameFrm | `0x38d0` | `m_aItemData` | `int` | `UIGameFrm.json:209` | 数组前缀 + 非数组类型 |
| UIGameFrm | `0x6e14` | `m_nMode` | `RoleStatePanel *` | `UIGameFrm.json:47` | 标量前缀 + 类指针类型 |

这 3 条是**名字与类型的机械矛盾**，不是尺寸裁决：`m_nMode` 的类型是 `RoleStatePanel *`（不是整型模式量）、
`m_nInit` 是 `UIWnd *`、`m_aItemData` 是标量 `int`（不是数组）。可能是"名对类型错"也可能是"类型对名错"，
本卡只登记，交后续正名卡或类型卡一并取证（读赋值点即可判方向）。

## §6 可直接开正名卡的清单

分组原则：同一类型族/同一证据入口合并成一张卡；每条给写面、前置依赖、需补证据。**不在本卡执行**。

| 卡 | 范围 | 条数 | 写面 | 前置依赖 | 需补的证据 |
|---|---|---|---|---|---|
| N1 | UIGameFrm 地址重复伪名 `m_nTodo_280/281/282`、`m_nField_044`（§2） | 4 | `data/annotations/structs/UIGameFrm.json` | 无（铁律硬违规，优先级最高） | 读 `+280h/+281h/+282h/+44h` 的读写点（`sub_44f130` 子对象链、`Update`/`OnMessage`），按写入形态命名；证不出则改 `m_unk_0x<off>`+note |
| N2 | UIFrameContainer 占位容器（跨多类） | 36 | 各类 `structs/*.json` | 各类核对表（#37/#40/#43/#44/#81/#99）已给 ctor 位置 | 每段补一条界面身份证据：该容器挂什么资产串/装什么控件/在 Render 里画什么；同类容器统一命名前缀 |
| N3 | 344B/248B 按钮族占位 | 20 | 各类 `structs/*.json` | **#97 K1**（344B 类名定名 `0x56AC70`）与 248B `UIPushButton` 已注解 | 344B 段需 K1 定谳后才能把占位换成类型化元素；248B 段需每段确认是否为页签/按钮角色 |
| N4 | 308B 控件占位 | 2 | 各类 `structs/*.json` | **#97 K4**（84B vs 308B 交叉债裁决） | 该段 vtable（`0x56AC20` vs `0x56ACFC`）与内部字段偏移 |
| N5 | 152B 容器池（LineupUI 17 段为主） | 22 | `structs/LineupUI.json` 等 | #81 已给 25/56 段分区 | 每段在 ctor 里的建链位置 + 对应页/栏目；成组命名 |
| N6 | 数据/标量留白区（尾块、记录区、标志位） | 33 | 各类 `structs/*.json` | #91 访问口径重取证（严格口径 S） | 步长/循环上界/被调参数三证之一；无则维持 `m_unk_0x` 并补 note |
| N7 | UIRoleDialog 占位（类型已定、名未定） | 3 | `structs/UITitle_JDHY.json` 等 | **#101** 已验三件套（1,368B/表 `0x56E190`），`name_note` 要求标「Role 语义未证」 | 逐个确认是提示框/确认框角色（mode `[0x52C]` 三分支） |
| N8 | 语义/类型待核 3 条（§5） | 3 | `structs/UIGameFrm.json` | 无 | 读赋值点判"名错/类型错"方向；与 N1 同文件可并卡 |
| N9 | UIGameFrm 方法 `_init_44f8d0` 正名（§2 方法行） | 1 | `structs/UIGameFrm.json`（methods 段） | 无 | ①读方法体判用途；②核 source 记的「IDB 类限定名 `CGameData::_init_44f8d0`」——若归属属实，正名与移类同卡做（本卡不裁决归属）；③同文件 `InitUIComponents` 已有语义名，避免撞名 |

**依赖顺序**：N1 与 N8 可立刻做（同文件、证据入口独立）；N2/N5 可并行批量；N3 等 K1、N4 等 K4、N7 等 #101 的 note 口径；
N6 必须等 #91 重取证的严格口径结果。

**合计覆盖**：成员硬违规 4 + 方法硬违规 1 + 36 + 20 + 2 + 22 + 33 + 3 + 3 = 124，等于 (a)116 + V4 + 方法1 + M3（(b) 的 8 条不重复计）。

## §7 断言与复现

生成器内断言（任一不满足即 exit 1）：

- 7 个类全部扫到；成员总数 386、方法总数 134（与逐类求和一致）。
- 成员 V1–V5 硬违规 = 4；方法硬违规 = 1；占位 (a)=116 / (b)=4；台账在档 = 2；M = 3；C8 = 1。
- 每条命中的行号 > 0，且回读该行确认含该 offset（防行号漂移）。
- `(a) + (b) = 全部占位条数`。

复现：

```
python3 docs/ui-inventory/2026-11-27-r7-naming-admission-gen.py
md5sum docs/ui-inventory/2026-11-27-r7-naming-admission.md   # 连跑两次应相同
```

## §8 边界与只读自证

- 本卡**不改任何 annotation**、不改 functions/globals、不跑 `pipeline/cli.py`、不写 `data/status/`。
- 写面仅 `docs/ui-inventory/`：本报告 + 生成器。
- 不评价布局与尺寸；§5 的 M 项只登记名字与类型的机械矛盾，不判尺寸真值。
- 行号是 JSON 文件行号（`data/annotations/structs/<Cls>.json:<line>`），不是 asm 行号；
  要给 asm 证据指针的，走 §6 每卡的"需补证据"列。
