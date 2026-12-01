# LineupUI 落位后界面侧三方对照（注解成员 × #81 核对表 × #104 页签语义）

生成器：`docs/ui-inventory/2026-11-27-lineupui-landed-crosscheck-gen.py`（脚本自己写本文件；所有数字由脚本从三方输入现算，不手抄）。

## §0 口径与边界

- **三方输入**：①`data/annotations/structs/LineupUI.json`（落位后 60 成员，`binary_size`=162,772）；②`#81` 控件级核对表（56 行，Σ162,772=0x27BD4）；③`#104` 九页签语义（9 行，页签偏移/资产串/令牌/page/面板）。
- **对照单位**：`#81` 的一行 = 一个段；段内可以落多个成员（头块 8 个、状态块等）。判**一致**＝段内成员的类型族落在期望族 + 名字符合该行「落位卡应写什么」列；否则判**对不上**并写原因。
- **三类**（卡面要求）：**对不上** / **核对表没有但落了** / **核对表有但没落**。其中「不落成员」的段（基类、对齐填充）若为空，记「一致（不落成员）」，不算缺失。
- **等级**沿用注解 `evidence_level`（A/A-/B/…），本卡不改等级、不改名、不改类型。**不评价布局与尺寸**（卡面第 5 条留给验收侧）。
- 只读：不写 `data/annotations/`、不跑管线、不改生成树。

## §1 输入指纹（行号/段表绑定这一版）

| 文件 | sha256[:16] | mtime | 规模 |
| --- | --- | --- | --- |
| `data/annotations/structs/LineupUI.json` | `0cd110923c9d8cc8` | 2026-11-27 10:47:48 | 60 成员 / binary_size 162,772 |
| `docs/ui-inventory/2026-11-27-lineupui-checklist.md`（#81） | `7b2ee4ef822d36a4` | 2026-11-27 06:30:33 | 56 行 |
| `docs/ui-inventory/2026-11-27-lineup-tabs-ui.md`（#104） | `34cbfba5e61628b9` | 2026-11-27 11:15:21 | 9 页签 |

若这些文件被后续卡改写，重跑生成器即可（行号与数字会跟着数据走）。

## §2 逐行对照（#81 的 56 行 × 落位成员）

| #81 行 | 段（长度） | 期望形态 | 落位成员（名字:类型） | 命名归属（#81 要求） | 判定 | 原因 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `0x0–0x48`（72B） | 基类 UIListBox（72B，vtable `0x56AD20`） | — | 基类（不落私有成员） | **一致（不落成员）** | — |
| 2 | `0x48–0x170`（296B） | 内联头字段（rect 16B / 宽高 8B / i,j 8B / `buf[256]` / `m_Is[5]`） | rc : tagRECT<br>bkWndX : int<br>bkWndY : int<br>i : int<br>j : int<br>buf : char[256]<br>m_IsMsg : unsigned char<br>m_Is : unsigned char[5] | 私有 | **一致** | 名字与核对表建议不同：建议 m_rcWindow/m_szBuf，落位 rc、bkWndX、bkWndY、i、j、buf、m_IsMsg、m_Is |
| 3 | `0x170–0x208`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | m_unk_0x170 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 4 | `0x208–0x2A0`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | m_unk_0x208 : UIFrameContainer | 私有 | **一致** | — |
| 5 | `0x2A0–0x338`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | stp_BarL : UIFrameContainer | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_BarL |
| 6 | `0x338–0x3D0`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | stp_BarM : UIFrameContainer | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_BarM |
| 7 | `0x3D0–0x468`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | stp_BarR : UIFrameContainer | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_BarR |
| 8 | `0x468–0x5C0`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_State : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_State |
| 9 | `0x5C0–0x718`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_Magic : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_Magic |
| 10 | `0x718–0x870`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_Equip : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_Equip |
| 11 | `0x870–0x9C8`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_Prop : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_Prop |
| 12 | `0x9C8–0xB20`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_Sword : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_Sword |
| 13 | `0xB20–0xC78`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_Justice : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_Justice |
| 14 | `0xC78–0xDD0`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_BattleArray : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_BattleArray |
| 15 | `0xDD0–0xF28`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | m_TimeMoney : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：m_TimeMoney |
| 16 | `0xF28–0x1080`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | stp_Exit : unsigned char[344] | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_Exit |
| 17 | `0x1080–0x1118`（152B） | UIFrameContainer（152B） | stp_Effect : UIFrameContainer | 共用层（本类不得命名） | **对不上·共用层命名** | 共用层要求不得命名，落位写了名：stp_Effect |
| 18 | `0x1118–0x1128`（16B） | 16B 页签栏状态块（A1 建栏写、ctor 不写） | — | 共用层（本类不得命名） | **核对表有但没落** | 段内无成员 |
| 19 | `0x1128–0x11C0`（152B） | UIFrameContainer（152B） | m_unk_0x1128 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 20 | `0x11C0–0x1258`（152B） | UIFrameContainer（152B） | m_unk_0x11c0 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 21 | `0x1258–0x13658`（74,752B） | UIParticle[128]（128×584B = 74,752B） | m_btnPar : UIParticle[128] | 私有 | **一致** | 名字与核对表建议不同：建议 m_lineupParPoolA/m_lineupParPoolB，落位 m_btnPar |
| 22 | `0x13658–0x25A58`（74,752B） | UIParticle[128]（128×584B） | m_btnPar2 : UIParticle[128] | 私有 | **一致** | 名字与核对表建议不同：建议 m_lineupParPoolA/m_lineupParPoolB，落位 m_btnPar2 |
| 23 | `0x25A58–0x25AD8`（128B） | 共用层页签矩形缓存（tagRECT 族，A1 逐页签写 x/y/w/h 四个 dword） | — | 共用层（本类不得命名） | **核对表有但没落** | 段内无成员 |
| 24 | `0x25AD8–0x25AE4`（12B） | 8B 组开关数组 + 4B 组号（`_parGroupOn[8]` + `_curParGroup`） | m_aParGroupOn : unsigned char[8]<br>m_nCurParGroup : int | 私有 | **一致** | — |
| 25 | `0x25AE4–0x25C18`（308B） | 308B 类（vtable `0x56AC20`；注解 `UIProgressBar(244B)` 尺寸作废） | m_unk_0x25ae4 : unsigned char[308] | 私有 | **一致** | — |
| 26 | `0x25C18–0x25D4C`（308B） | 308B 类（vtable `0x56AC20`；注解 `UIProgressBar(244B)` 尺寸作废） | m_unk_0x25c18 : unsigned char[308] | 私有 | **一致** | — |
| 27 | `0x25D4C–0x25DE4`（152B） | UIFrameContainer（152B） | m_unk_0x25d4c : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 28 | `0x25DE4–0x25E7C`（152B） | UIFrameContainer（152B） | m_unk_0x25de4 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 29 | `0x25E7C–0x25F14`（152B） | UIFrameContainer（152B） | m_unk_0x25e7c : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 30 | `0x25F14–0x25FAC`（152B） | UIFrameContainer（152B） | m_unk_0x25f14 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 31 | `0x25FAC–0x26044`（152B） | UIFrameContainer（152B） | m_unk_0x25fac : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 32 | `0x26044–0x260DC`（152B） | UIFrameContainer（152B） | m_unk_0x26044 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 33 | `0x260DC–0x26174`（152B） | UIFrameContainer（152B） | m_unk_0x260dc : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 34 | `0x26174–0x2620C`（152B） | UIFrameContainer（152B） | m_unk_0x26174 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 35 | `0x2620C–0x262A4`（152B） | UIFrameContainer（152B） | m_unk_0x2620c : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 36 | `0x262A4–0x2633C`（152B） | UIFrameContainer（152B） | m_unk_0x262a4 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 37 | `0x2633C–0x263D4`（152B） | UIFrameContainer（152B） | m_unk_0x2633c : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 38 | `0x263D4–0x2646C`（152B） | UIFrameContainer（152B） | m_unk_0x263d4 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 39 | `0x2646C–0x26504`（152B） | UIFrameContainer（152B） | m_unk_0x2646c : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 40 | `0x26504–0x2659C`（152B） | UIFrameContainer（152B） | m_unk_0x26504 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 41 | `0x2659C–0x26634`（152B） | UIFrameContainer（152B） | m_unk_0x2659c : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 42 | `0x26634–0x266CC`（152B） | UIFrameContainer（152B） | m_unk_0x26634 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 43 | `0x266CC–0x26764`（152B） | UIFrameContainer（152B） | m_unk_0x266cc : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 44 | `0x26764–0x267A4`（64B） | 64B 对齐填充（未构造、无访问） | — | 无构造（不落成员） | **一致（不落成员）** | — |
| 45 | `0x267A4–0x2683C`（152B） | UIFrameContainer（152B） | m_unk_0x267a4 : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 46 | `0x2683C–0x268D4`（152B） | UIFrameContainer（152B） | m_unk_0x2683c : unsigned char[152] | 私有 | **对不上·类型族** | 类型族不符：期望 FRAME，落位 OTH |
| 47 | `0x268D4–0x26A2C`（344B） | 344B 类（vtable `0x56AC70`） | m_unk_0x268d4 : unsigned char[344] | 私有 | **一致** | — |
| 48 | `0x26A2C–0x26B84`（344B） | 344B 类（vtable `0x56AC70`） | m_unk_0x26a2c : unsigned char[344] | 私有 | **一致** | — |
| 49 | `0x26B84–0x26C7C`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | m_unk_0x26b84 : UIPushButton | 私有 | **一致** | — |
| 50 | `0x26C7C–0x26D74`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | m_unk_0x26c7c : UIPushButton | 私有 | **一致** | — |
| 51 | `0x26D74–0x26E6C`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | m_unk_0x26d74 : UIPushButton | 私有 | **一致** | — |
| 52 | `0x26E6C–0x26F64`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | m_unk_0x26e6c : UIPushButton | 私有 | **一致** | — |
| 53 | `0x26F64–0x2705C`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | m_unk_0x26f64 : UIPushButton | 私有 | **一致** | — |
| 54 | `0x2705C–0x27154`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | m_unk_0x2705c : UIPushButton | 私有 | **一致** | — |
| 55 | `0x27154–0x27AD4`（2,432B） | 2,432B 清零缓冲区（`sub_47EC00`） | m_lineupScratch : unsigned char[2432] | 私有 | **一致** | — |
| 56 | `0x27AD4–0x27BD4`（256B） | 256B 状态块（`sub_47EC00` 初始化） | m_lineupActionState : unsigned char[256] | 私有 | **一致** | — |

## §3 三类清单

### §3.1 对不上（35 行 = 类型族 22 + 共用层命名 13）

#### §3.1.1 类型族不符（22 行）：长度与形态对得上，只有类型没落地

这些段 #81 明确要求 `UIFrameContainer`（152B，vtable `0x56ADD0`），落位成员的长度、个数、偏移全对，但类型写成了 `unsigned char[152]`——是**类型债**（与 #95 同型），不是布局错。

| #81 行 | 段 | 落位成员 | 落位类型 |
| ---: | --- | --- | --- |
| 3 | `0x170–0x208` | m_unk_0x170 | unsigned char[152] |
| 19 | `0x1128–0x11C0` | m_unk_0x1128 | unsigned char[152] |
| 20 | `0x11C0–0x1258` | m_unk_0x11c0 | unsigned char[152] |
| 27 | `0x25D4C–0x25DE4` | m_unk_0x25d4c | unsigned char[152] |
| 28 | `0x25DE4–0x25E7C` | m_unk_0x25de4 | unsigned char[152] |
| 29 | `0x25E7C–0x25F14` | m_unk_0x25e7c | unsigned char[152] |
| 30 | `0x25F14–0x25FAC` | m_unk_0x25f14 | unsigned char[152] |
| 31 | `0x25FAC–0x26044` | m_unk_0x25fac | unsigned char[152] |
| 32 | `0x26044–0x260DC` | m_unk_0x26044 | unsigned char[152] |
| 33 | `0x260DC–0x26174` | m_unk_0x260dc | unsigned char[152] |
| 34 | `0x26174–0x2620C` | m_unk_0x26174 | unsigned char[152] |
| 35 | `0x2620C–0x262A4` | m_unk_0x2620c | unsigned char[152] |
| 36 | `0x262A4–0x2633C` | m_unk_0x262a4 | unsigned char[152] |
| 37 | `0x2633C–0x263D4` | m_unk_0x2633c | unsigned char[152] |
| 38 | `0x263D4–0x2646C` | m_unk_0x263d4 | unsigned char[152] |
| 39 | `0x2646C–0x26504` | m_unk_0x2646c | unsigned char[152] |
| 40 | `0x26504–0x2659C` | m_unk_0x26504 | unsigned char[152] |
| 41 | `0x2659C–0x26634` | m_unk_0x2659c | unsigned char[152] |
| 42 | `0x26634–0x266CC` | m_unk_0x26634 | unsigned char[152] |
| 43 | `0x266CC–0x26764` | m_unk_0x266cc | unsigned char[152] |
| 45 | `0x267A4–0x2683C` | m_unk_0x267a4 | unsigned char[152] |
| 46 | `0x2683C–0x268D4` | m_unk_0x2683c | unsigned char[152] |

#### §3.1.2 共用层命名越界（13 行）：#81 写「本类不得命名」，落位仍逐件命名

| #81 行 | 段 | 落位名 | 说明 |
| ---: | --- | --- | --- |
| 5 | `0x2A0–0x338` | stp_BarL | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 6 | `0x338–0x3D0` | stp_BarM | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 7 | `0x3D0–0x468` | stp_BarR | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 8 | `0x468–0x5C0` | stp_State | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 9 | `0x5C0–0x718` | stp_Magic | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 10 | `0x718–0x870` | stp_Equip | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 11 | `0x870–0x9C8` | stp_Prop | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 12 | `0x9C8–0xB20` | stp_Sword | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 13 | `0xB20–0xC78` | stp_Justice | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 14 | `0xC78–0xDD0` | stp_BattleArray | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 15 | `0xDD0–0xF28` | m_TimeMoney | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 16 | `0xF28–0x1080` | stp_Exit | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |
| 17 | `0x1080–0x1118` | stp_Effect | 共用层（A1 `sub_4826A0` 建 / B1 `sub_482BB0` 刷态），#81 §4 要求本类不命名 |

这不是「名字写错」，是**共用层命名策略未定**（详见 §5-3）：同一套 `stp_*` 名在 8 个宿主重复出现（#104 §5.1 实测 8 宿主 × 9 令牌 = 72 行建栏表）。本卡只登记，不裁决。

### §3.2 核对表没有但落了（0 条）

（无：落位成员全部落在 #81 的 56 个段内，没有越段新增。）

### §3.3 核对表有但没落（2 条段）

| #81 行 | 段 | 期望形态 | #81 要求的落位写法 |
| ---: | --- | --- | --- |
| 18 | `0x1118–0x1128`（16B） | 16B 页签栏状态块（A1 建栏写、ctor 不写） | （共用层，本类不得命名） |
| 23 | `0x25A58–0x25AD8`（128B） | 共用层页签矩形缓存（tagRECT 族，A1 逐页签写 x/y/w/h 四个 dword） | （共用层页签矩形缓存，本类不得命名） |

**洞面（脚本现算）**：落位成员之外的空隙共 **210B / 4 段**：

| 洞 | 长度 | 对应 #81 段 |
| --- | ---: | --- |
| `0x16E–0x170` | 2B | #2 |
| `0x1118–0x1128` | 16B | #18 |
| `0x25A58–0x25AD8` | 128B | #23 |
| `0x26764–0x267A4` | 64B | #44 |

### §3.4 洞面口径校准：本卡 210B vs 卡面 282B（差 72B = 基类段）

| 口径 | 组成 | 合计 |
| --- | --- | ---: |
| 本卡（成员间隙） | 2B（`0x16E` 头块尾对齐）+ 16B（`0x1118` 状态块）+ 128B（`0x25A58` 矩形缓存）+ 64B（`0x26764` 对齐） | **210B** |
| 卡面 / #83 验收读数 | 同上 + 72B 基类区 `0x0–0x48` | **282B** |

差 72B 恰好是 `bases=UIListBox@0` 的基类段。两种口径都成立：census 把「没有成员描述的基类区」也算作洞；本卡按 #81 第 1 行「基类不落成员」不计。**换算关系 210 + 72 = 282**，两个数字不矛盾，报数时应带口径。

## §4 九个 StpCtl 页签：#104 语义 × 落位偏移

| #104 | 偏移 | 资产串 | 令牌 | page | 该页激活的面板 | 落位成员（名字:类型） | 偏移/语义一致 |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `0x468` | `UI\GameMainUI\Communal\StpCtl\State` | `0xA00102` | 0 | 主框架自身（`[esi]`） | `stp_State` : unsigned char[344] | ✓ 偏移一致 |
| 2 | `0x870` | `UI\GameMainUI\Communal\StpCtl\Prop` | `0xA00105` | 1 | `+2AFC4h` = EquipUI（sub_498820，266,260B，vt `0x56E170`） | `stp_Prop` : unsigned char[344] | ✓ 偏移一致 |
| 3 | `0x718` | `UI\GameMainUI\Communal\StpCtl\Equip` | `0xA00104` | 2 | `+2AFC0h` = MainPropUI（sub_4909F0，219,984B，vt `0x56D618`） | `stp_Equip` : unsigned char[344] | ✓ 偏移一致 |
| 4 | `0x5C0` | `UI\GameMainUI\Communal\StpCtl\Magic` | `0xA00103` | 3 | `+2AFBCh` = RenderTarget（sub_4867F0，353,840B，vt `0x56C590`） | `stp_Magic` : unsigned char[344] | ✓ 偏移一致 |
| 5 | `0xC78` | `UI\GameMainUI\Communal\StpCtl\Battle_Array` | `0xA00108` | 4 | `+2AFB8h` = StateUI（sub_482ED0，171,244B，vt `0x56BA30`） | `stp_BattleArray` : unsigned char[344] | ✓ 偏移一致 |
| 6 | `0x9C8` | `UI\GameMainUI\Communal\StpCtl\Sword` | `0xA00106` | 5 | `+2AFC8h` = SwordUI（sub_4A6F10，402,824B，vt `0x56F29C`） | `stp_Sword` : unsigned char[344] | ✓ 偏移一致 |
| 7 | `0xB20` | `UI\GameMainUI\Communal\StpCtl\JusticeBook` | `0xA00107` | — | （无面板被激活） | `stp_Justice` : unsigned char[344] | ✓ 偏移一致 |
| 8 | `0xF28` | `UI\GameMainUI\Communal\StpCtl\Exit` | `0xA00110` | 9 | （无面板被激活） | `stp_Exit` : unsigned char[344] | ✓ 偏移一致 |
| 9 | `0xDD0` | `UI\GameMainUI\Communal\StpCtl\System` | `0xA00109` | 7 | `+2AFD0h` = UITitle_JDHY（sub_4B01D0，290,488B，vt `0x56F33C`） | `m_TimeMoney` : unsigned char[344] | ✓ 偏移一致（命名待议）；名字 `m_TimeMoney` 与 System 页语义矛盾（见 §5-1） |

**结论**：九个页签的落位偏移与 #104 的九个界面用途**逐个对上**（`0x468/0x5C0/0x718/0x870/0x9C8/0xB20/0xC78/0xDD0/0xF28` 全等），资产串也一致（`Battle_Array`/`JusticeBook`/`System` 取的是 .rdata 全串）。唯一命名问题是 `0xDD0`（见 §5）。

另：`0x1080` 的 Effect 页签按 #104 §1.1 是 152B `UIFrameContainer`（槽 4 路径 + `StpCtl\Effect.tga`，无令牌），落位写 `stp_Effect : UIFrameContainer`，形状一致。

## §5 名字 × 界面用途：矛盾与待议（只报不改名）

### §5-1 `0xDD0 m_TimeMoney`：名字暗示时间/金钱，界面用途是 System 系统页

- 资产串 `UI\GameMainUI\Communal\StpCtl\System`、令牌 `0xA00109`、page 7 → 激活 `+2AFD0h` UITitle_JDHY（290,488B 标题/系统卡）——三证见 #104 §1 第 9 行与 §2 槽位表。
- `0xDD0` 在本类方法内只有 5 次访问（ctor L187141、dtor L187406、A1 `sub_4826A0` L193150/L193152、B1 `sub_482BB0` L193268；#104 §6），没有任何时间/金钱读取或显示逻辑；同类里 `m_Time/m_Money` 属 StateUI（`+0x21A90/+0x21B28`），不是这里。
- ⇒ 名字与用途矛盾。落位 note 已写「资产串 System」，但成员名沿用旧语料 `m_TimeMoney`；建议正名卡按 `stp_System`（与其余八个页签同族）或 `m_pSystemTab`，本卡不裁决。

### §5-2 `0x1258 m_btnPar` / `0x13658 m_btnPar2`：名字带 `btn`，实体是粒子池

- 两段各 128×584B（`push 80h` + `push 248h`），`UIParticle[128]`；`Render` 按 `[组×16+序号]×584` 取元素（`shl eax,4` + `lea [esi+edx*8+1258h]`，L188501/L188511 与 L188520/L188530），受 `[25AD8h+组]`/`[25AE0h]` 门控（#81 §1 第 21/22 行、§2）。
- ⇒ 不是按钮，是粒子池；`btn` 词根误导。`#81` 拟 `m_lineupParPoolA/B`（#47 R-D 固定词根 `ParticlePool`），落位未采用。

### §5-3 15 件共用层控件被逐件命名（`stp_BarL/M/R` + 九页签 + `stp_Effect`）

- `#81 §4` 写「共用层（本类不得命名）：3×StpBar 槽、9 个页签、Effect 页签、页签状态块、页签矩形缓存 —— 共 15 件，由 A1 `sub_4826A0` 建、B1 `sub_482BB0` 刷态」。
- 落位把其中 13 件写了名：12 个 `stp_*`（`stp_BarL/stp_BarM/stp_BarR/stp_State/stp_Magic/stp_Equip/stp_Prop/stp_Sword/stp_Justice/stp_BattleArray/stp_Exit/stp_Effect`）+ `m_TimeMoney`；余下 2 件（`0x1118` 状态块、`0x25A58` 矩形缓存）没落成员（见 §3.3）。
- 这属于 #104 §5 第③条已表态过的分歧：我反对「本类逐件命名」，但承认同一套 `stp_*` 名在各宿主重复出现（#104 §5.1 实测 8 宿主 × 9 令牌 = 72 行建栏表）。⇒ 不是「名字错」，是**共用层命名策略未定**；建议由命名卡统一（R-B：共用层只留一套 `stp_*`，各宿主引用而不各自发明前缀）。本卡只登记。

### §5-4 方法名 `Rebuild*` 与 #104 建栏实测不符（越界登记，不动）

- 注解把 `0x4826a0` 记为 `RebuildSystemPage`、`0x482bb0` 记 `ShowPage`，另把 **5 个异宿主建栏函数**记成本类方法：`0x484810 RebuildNavPage`、`0x491630 RebuildExitPage`、`0x4993d0 RebuildCaptionPage`、`0x4a26d0 RebuildFontPage`、`0x4b3da0 RebuildMainPage`。
- #104 §5.1 实测：共有 8 个宿主建栏函数（8 × 9 令牌 = 72 行），`sub_4826A0` 的页签基址是 `0x468` 起＝本类；上面那 5 个分别落在别的宿主基址上（`sub_484810` `0x500` 起、`sub_491630` `0x510` 起、`sub_4993d0` `0x624` 起、`sub_4a26d0` `0x508` 起、`sub_4b3da0` `0x5E98h` 起），串实体也各自一份。`sub_4826A0` 因而是**本类的九页签建栏函数**，不是「System 页单页重建」；`sub_482BB0` 是刷态函数（`#38` 的 B1），不是通用 `ShowPage`。
- ⇒ 名字与实测用途不符；且这 8 个函数同时出现在别的类的候选里（跨类共用）。属方法级命名/归属问题，超出本卡「成员对照」范围，登记给方法正名卡，不在本卡改名。

### §5-5 头块名字过泛（`rc/bkWndX/bkWndY/i/j/buf`）

- `#81` 第 2 行建议 `m_rcWindow` + `m_szBuf`（头块整体可拆）；落位把 296B 拆成 8 个成员：`rc:tagRECT`、`bkWndX`、`bkWndY`、`i`、`j`、`buf:char[256]`、`m_IsMsg`、`m_Is[5]`。
- 形态对得上（16+8+8+256+1+5=294B，尾 2B 属对齐），但 `i/j/buf/rc` 这类名字不带类前缀、`bkWndX/bkWndY` 是「窗口备份」推断（`[58h]=320h/[5Ch]=258h` 是 800×600 尺寸，不是坐标对）。语义仍弱，列入 §6。

## §6 「有证据但语义仍弱」清单与下一步取证通道

| 偏移/段 | 现名/类型 | 现有证据 | 弱在哪 | 下一步取证通道（函数/资产串） |
| --- | --- | --- | --- | --- |
| `0x48`–`0x170`（头块） | `rc/bkWndX/bkWndY/i/j/buf/m_IsMsg/m_Is` | ctor L187102–L187104 写 + `Update`/`OnMessage` | `i/j/buf` 泛名；`bkWndX/Y` 与 800×600 尺寸写点混读 | 读 `Update`（L1878xx 起）与 `OnMessage` 对 `[esi+60h/64h/68h/168h/169h]` 的用点；看 `buf` 是否只作 `Item\%s\%s.pol` 拼接缓冲 |
| `0x170`/`0x208` | `m_unk_0x170`（A）/`m_unk_0x208`（**B**） | ctor `lea` L187100/L187108，152B 容器 | 装什么控件未知；`0x208` 等级只有 B（落位未给 A） | 扫 `B1 sub_482BB0` 与 `Render/Update` 对这两个容器 `+0x48`（`m_bfocus`）的写入；找容器内 `UIFrame*` 资产串 |
| 17×152B（`0x25D4C`…`0x266CC` 等） | `m_unk_0x…`（A） | ctor 逐个 `lea`；`Update` 经索引寻址 | 组语义（5+5+4 三组）与用途未证 | 读 `Update`（L1884xx 起）里 `[esi+25F14h+idx*98h]` 的循环上界与目标字段；看这三组是否对应 3×StpBar 下的子栏 |
| `0x25AE4`/`0x25C18`（308B×2） | `m_unk_…`（A） | ctor `lea`；`Update` 3/2、`OnMessage` 22/0 | 控件身份（308B 类表 `0x56AC20`）与显示内容 | 读该表 7 槽方法体（`Render/Update/OnMessage`）里的资产串与 `[+0x..]` 字段；核 `OnMessage` 22 处是否为数值增减 |
| `0x268D4`/`0x26A2C`（344B×2） | `m_unk_…`（A） | ctor L187217/L187220；`OnMessage` 3/1 | 两个非页签 344B 控件是按钮还是别的 | 扫 `OnMessage` 对这两段 `+0x44/+0x50` 的写点（按钮态特征）；对比页签 344B（表 `0x56AC70`）是否同表 |
| 6×248B（`0x26B84`…`0x2705C`） | `m_unk_…`（A） | `??_L` 6×`push 0F8h`；`OnMessage` 26/28 | 是哪个功能的六个按钮 | 读 `OnMessage` 各 case 对 `0x26B84+0xF8*i` 的写点与相邻串（`wa0xx` 音效/`StpCtl` 之外的资产）；看是否与 `0x268D4` 两个 344B 成组 |
| `0x27154`（2,432B） | `m_lineupScratch`（B+） | `sub_47EC00` 全段清零、5 个自有方法 0 访问 | 「草稿区」是推断 | 全库搜 `[esi+27154h]` 之外的写法（`lea`/传参）；若无，维持留白并把名字降为 `m_unk_0x27154`（交正名卡） |
| `0x27AD4`（256B） | `m_lineupActionState`（B+） | `sub_47EC00` 逐字段写；`Update` 19/`OnMessage` 135 | 字段语义（`27BC0=-1` 等）未证 | 按 `#81 §3.1` 的 `[edx+Xh]` 口径逐字段统计读写；再看 `27BA4` 起 6 dword 是否是 6 个按钮的槽位索引 |

## §7 自检与断言（脚本内）

| 断言 | 期望 | 实跑 |
| --- | --- | --- |
| 落位成员数 | 60 | 60 |
| #81 行数 | 56 | 56 |
| #81 求和 | 162,772 | 162,772 |
| 落位成员全部落在 #81 段内 | 越段新增 0 | 0 |
| 洞面合计 | 282B | 210B |
| 九页签行数 | 9 | 9 |
| 九页签偏移全部有落位成员 | 9 | 9 |

## §8 只读自证与复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 docs/ui-inventory/2026-11-27-lineupui-landed-crosscheck-gen.py   # 直接写本报告
git status --porcelain pal3/src asm/pal3 data/annotations   # 应为空/仅并发卡改动
```

**声明**：本卡只读；不改名、不改类型、不写注解、不跑管线、不改生成树。写面仅 `docs/ui-inventory/`（本报告 + 生成器）。

## §9 结论（一句话）

落位后的 60 个成员与 #81 的 56 行**结构上全部对得上**（偏移/长度/元素个数无一处错、无越段新增、类型族无一处写错类）；界面侧真正的缺口是 **2 个段没落成员**（`0x1118` 16B 页签状态块、`0x25A58` 128B 页签矩形缓存，合 144B，属共用层）+ 1 段本不该落（`0x26764` 64B 对齐，未落，正确）；成员间隙 210B，加基类段 72B 即卡面 282B。需要人裁的是**命名**：`m_TimeMoney`（System 页）、`m_btnPar/btnPar2`（粒子池）、13 件共用层被逐件命名、8 个 `Rebuild*` 方法名与 #104 建栏实测不符；另有 22 个 152B 段类型仍是字节数组（类型债，不影响布局）。
