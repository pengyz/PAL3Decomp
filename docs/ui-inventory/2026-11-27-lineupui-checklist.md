# LineupUI 控件级核对表（56 行 = 48 对象 + 基类/头块 + 未构造/对齐 + 尾块）

生成器：`docs/ui-inventory/2026-11-27-lineupui-checklist-gen.py`（脚本自己写本文件，不靠 shell 重定向）。

## 这一版是什么（先看这段）

- **56 行 = 48 个构造对象 + 基类 72B + 头块 296B + 共用层矩形缓存 128B + 12B 阵列 + 64B 对齐 + 尾块两块（2,432B + 256B）**。48 对象的构成与 #42 §4 一致：27×152B + 11×344B + 2×308B + 6×248B + 2×(128×584B)。求和 **162,772 = 0x27BD4**（生成器断言，逐行首尾相接 0 断点）。
- **两个 128×584 池按 #63 C1 写**：基址 `0x1258` 与 `0x13658`，各 74,752B，`push 80h`（128 个）+ `push 248h`（584B）；注解 `m_btnPar/m_btnPar2` 按 112×584 建的视图作废，差异单列 §2。
- **尾块两块由 `sub_47EC00` 初始化**（`call` 在 L187249）：2,432B 清零缓冲 + 256B 状态块；本类 5 个自有方法前者零访问、后者 19/135 次读写。后者是**被方法读写的状态块**，不是「零驱动区」。
- 证据行号由脚本在 ctor 体 `L187060–187262` 内按 `[esi+偏移h]` 回读，**不照抄上游**；据此纠正 #42/#44 的构造点行号（上游记 `call sub_43DCD0`@187092/187101/187102，实为 **L187098**；`[58h]=320h` 记 187104，实为 **L187102**），见 §5。

## §0 口径

**列**：段偏移（长度）｜期望类型或形态｜期望可见行为｜关联资产｜证据指针｜证据等级｜归属｜落位卡应写什么。

**等级**：A=构造器+行号直证；A-=构造直证但行为仅索引可达；B+=构造直证、语义未证；C=未构造/无访问（只列事实）。

### §0.2 48 对象与 56 行的换算

| 项 | 数量 | 字节 | 说明 |
| --- | ---: | ---: | --- |
| 48 个构造对象 | 48 | 4,104+3,784+616+1,488+149,504 = 159,496 | 27×152 + 11×344 + 2×308 + 6×248 + 2×(128×584) |
| 基类 | 1 | 72 | `sub_43DCD0` → 写 `off_56AD20`（UIListBox） |
| 头块 | 1 | 296 | rect/宽高/`buf[256]`/`m_Is[5]` |
| 共用层矩形缓存 + 阵列 | 2 | 128 + 12 | 128B = A1 写的 32 个 dword（页签矩形缓存）；12B = 8B 组开关 + 4B 组号 |
| 页签状态块（共用层） | 1 | 16 | `0x1118`，A1 写 `[1118h]/[111Ch]/[1120h]/[1124h]` |
| 对齐填充 | 1 | 64 | `0x26764–0x267A4`，唯一真对齐（oracle 曾把 `0x1118`/`0x25A58` 也记为对齐，见 §3.2） |
| 尾块 | 2 | 2,432 + 256 | 均由 `sub_47EC00` 初始化 |
| **合计** | **56 行** | **162,772** | = 0x27BD4 |

## §1 56 行核对表

| # | 段偏移（长度） | 期望类型或形态 | 期望可见行为 | 关联资产 | 证据指针 | 证据等级 | 归属 | 落位卡应写什么 |
| ---: | --- | --- | --- | --- | --- | ---: | --- | --- |
| 1 | `0x0000–0x0048`（72B） | 基类 UIListBox（72B，vtable `0x56AD20`） | 窗口基类：窗口矩形/显隐/消息分发（本类不写） | 无资产 | L187098 `call sub_43DCD0`；`sub_43DCD0` 体内 L96584 `mov dword ptr [esi], offset off_56AD20`（#63 C2） | A | 基类（不落私有成员） | 基类（不落成员） |
| 2 | `0x0048–0x0170`（296B） | 内联头字段（rect 16B / 宽高 8B / i,j 8B / `buf[256]` / `m_Is[5]`） | 窗口头：`[58h]=320h`、`[5Ch]=258h`（800×600）、`buf` 拼接 `Item\%s\%s.pol/.tga`；`Update` 1 / `OnMessage` 10 | 无资产（拼接串模板在共用层） | L187102 `[esi+58h]=320h`；L187103 `[esi+5Ch]=258h`；L187104 起 `[esi+168h]` 等头字段 | A | 私有 | `m_rcWindow` + `m_szBuf`（头块整体可拆） |
| 3 | `0x0170–0x0208`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | 152B 容器 #1（顶部信息框槽位；本类私有） | 无资产 | L187100 `lea ..,[esi+170h]`；ctor 1 / dtor 1 | A | 私有 | `m_unk_0x170`（留白；正名入口见证据列） |
| 4 | `0x0208–0x02A0`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | 152B 容器 #2（顶部信息框槽位；本类私有） | 无资产 | L187108 `lea ..,[esi+208h]`；ctor 1 / dtor 1 | A | 私有 | `m_unk_0x208`（留白；正名入口见证据列） |
| 5 | `0x02A0–0x0338`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | `StpBarL` 槽位（A1 `sub_4826A0` 建、装 `Communal\StpCtl\StpBar*.tga`） | `StpCtl\StpBarL.tga`（由 A1 装，不在本类） | L187111 `lea ..,[esi+2A0h]`；A1 体内 `lea edi,[esi+2A0h]`；ctor 1 / dtor 1 | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 6 | `0x0338–0x03D0`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | `StpBarM` 槽位（A1 `sub_4826A0` 建、装 `Communal\StpCtl\StpBar*.tga`） | `StpCtl\StpBarM.tga`（由 A1 装，不在本类） | L187114 `lea ..,[esi+338h]`；A1 体内 `lea edi,[esi+338h]`；ctor 1 / dtor 1 | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 7 | `0x03D0–0x0468`（152B） | UIFrameContainer（152B，vtable `0x56ADD0`） | `StpBarR` 槽位（A1 `sub_4826A0` 建、装 `Communal\StpCtl\StpBar*.tga`） | `StpCtl\StpBarR.tga`（由 A1 装，不在本类） | L187117 `lea ..,[esi+3D0h]`；A1 体内 `lea edi,[esi+3D0h]`；ctor 1 / dtor 1 | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 8 | `0x0468–0x05C0`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #1 = `State`（A1 `sub_4826A0` 以 `StpCtl\State` 创建、B1 `sub_482BB0` 刷态；常态显示） | `UI\GameMainUI\Communal\StpCtl\State`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | L187120 `lea ..,[esi+468h]`（ctor）；A1 体内 `lea ecx,[esi+468h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "State"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 9 | `0x05C0–0x0718`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #2 = `Magic`（A1 `sub_4826A0` 以 `StpCtl\Magic` 创建、B1 `sub_482BB0` 刷态；常态显示） | `UI\GameMainUI\Communal\StpCtl\Magic`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | L187123 `lea ..,[esi+5C0h]`（ctor）；A1 体内 `lea ecx,[esi+5C0h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "Magic"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 10 | `0x0718–0x0870`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #3 = `Equip`（A1 `sub_4826A0` 以 `StpCtl\Equip` 创建、B1 `sub_482BB0` 刷态；常态显示） | `UI\GameMainUI\Communal\StpCtl\Equip`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | L187126 `lea ..,[esi+718h]`（ctor）；A1 体内 `lea ecx,[esi+718h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "Equip"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 11 | `0x0870–0x09C8`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #4 = `Prop`（A1 `sub_4826A0` 以 `StpCtl\Prop` 创建、B1 `sub_482BB0` 刷态；常态显示） | `UI\GameMainUI\Communal\StpCtl\Prop`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | L187129 `lea ..,[esi+870h]`（ctor）；A1 体内 `lea ecx,[esi+870h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "Prop"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 12 | `0x09C8–0x0B20`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #5 = `Sword`（A1 `sub_4826A0` 以 `StpCtl\Sword` 创建、B1 `sub_482BB0` 刷态；Sword/JusticeBook 受 `byte_DE5F92/93` 条件显示） | `UI\GameMainUI\Communal\StpCtl\Sword`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | L187132 `lea ..,[esi+9C8h]`（ctor）；A1 体内 `lea ecx,[esi+9C8h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "Sword"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 13 | `0x0B20–0x0C78`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #6 = `JusticeBook`（A1 `sub_4826A0` 以 `StpCtl\JusticeBook` 创建、B1 `sub_482BB0` 刷态；Sword/JusticeBook 受 `byte_DE5F92/93` 条件显示） | `UI\GameMainUI\Communal\StpCtl\JusticeBook`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | LNone `lea ..,[esi+B20h]`（ctor）；A1 体内 `lea ecx,[esi+B20h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "JusticeBook"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 14 | `0x0C78–0x0DD0`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #7 = `Battle（Battle_Array 页签）`（A1 `sub_4826A0` 以 `StpCtl\Battle` 创建、B1 `sub_482BB0` 刷态；常态显示） | `UI\GameMainUI\Communal\StpCtl\Battle`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | LNone `lea ..,[esi+C78h]`（ctor）；A1 体内 `lea ecx,[esi+C78h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "Battle"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 15 | `0x0DD0–0x0F28`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #8 = `System`（A1 `sub_4826A0` 以 `StpCtl\System` 创建、B1 `sub_482BB0` 刷态；常态显示） | `UI\GameMainUI\Communal\StpCtl\System`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | LNone `lea ..,[esi+DD0h]`（ctor）；A1 体内 `lea ecx,[esi+DD0h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "System"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 16 | `0x0F28–0x1080`（344B） | 344B 类（vtable `0x56AC70`；≠ `UIButton` 0x56AD64） | 页签按钮 #9 = `Exit`（A1 `sub_4826A0` 以 `StpCtl\Exit` 创建、B1 `sub_482BB0` 刷态；常态显示） | `UI\GameMainUI\Communal\StpCtl\Exit`（A1 建时装）；态图由 B1 换（`NoSword`/`NoJusticeBook`/`UnJusticeBook`） | LNone `lea ..,[esi+F28h]`（ctor）；A1 体内 `lea ecx,[esi+F28h]` + `call dword ptr [edx+1Ch]` + `off_56B8xx "Exit"` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 17 | `0x1080–0x1118`（152B） | UIFrameContainer（152B） | Effect 页签（第 10 个页签，152B 而非 344B；A1 建栏） | 无资产（`stp_Effect` 由共用层命名） | L187147 `lea ..,[esi+1080h]` | A | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 18 | `0x1118–0x1128`（16B） | 16B 页签栏状态块（A1 建栏写、ctor 不写） | 页签栏状态 4 dword；随建栏刷新 | 无资产 | ctor 无该偏移 lea；由 A1 `sub_4826A0` 写（#38） | A- | 共用层（本类不得命名） | （共用层，本类不得命名） |
| 19 | `0x1128–0x11C0`（152B） | UIFrameContainer（152B） | 152B 容器（`Update` 经索引寻址） | 无资产 | L187150 `lea ..,[esi+1128h]` | A | 私有 | `m_unk_0x1128`（留白；正名入口见证据列） |
| 20 | `0x11C0–0x1258`（152B） | UIFrameContainer（152B） | 152B 容器（`Update` 经索引寻址） | 无资产 | L187153 `lea ..,[esi+11C0h]` | A | 私有 | `m_unk_0x11C0`（留白；正名入口见证据列） |
| 21 | `0x1258–0x13658`（74,752B） | UIParticle[128]（128×584B = 74,752B） | 粒子池 A：`Render` 按 `[组×16+序号]×584` 取元素（`shl eax,4`→`lea edx,[eax+ecx*8]`→`lea ecx,[esi+edx*8+1258h]`，L188501/L188511 两处），`cmp edi,10h` ⇒ 8 组×16；由 `[25AE0h]` 组号与 `[25AD8h+组]` 开关门控 | 无资产 | L187159 `push 80h`（128 个）、L187160 `lea eax,[esi+1258h]`、L187161 `push 248h`（584B）；Render L188501/L188511 `lea ecx,[esi+edx*8+1258h]` | A | 私有 | `m_lineupParPoolA` / `m_lineupParPoolB`（R-A 前缀；两池语义差异见 §4 G1） |
| 22 | `0x13658–0x25A58`（74,752B） | UIParticle[128]（128×584B） | 粒子池 B：同上，第二片（`0x13658` 起，止 `0x25A58`）；Render L188520/L188530 取元素 | 无资产 | L187166 `push 80h`、L187167 `lea ecx,[esi+13658h]`、L187168 `push 248h`；Render L188520/L188530 `lea ecx,[esi+edx*8+13658h]` | A | 私有 | `m_lineupParPoolA` / `m_lineupParPoolB`（R-A 前缀；两池语义差异见 §4 G1） |
| 23 | `0x25A58–0x25AD8`（128B） | 共用层页签矩形缓存（tagRECT 族，A1 逐页签写 x/y/w/h 四个 dword） | 页签按钮矩形缓存：A1 `sub_4826A0` 在创建每个页签后写 `[25A58h]` 起 4 个 dword（示例：`State` 页签 L192939 创建 → L192942/L192945 等写其 x/y/w/h） | 无资产 | A1 体内 **L192942 `mov [esi+25A5Ch], ecx` … L193185 `mov [esi+25AD4h], ecx`**（每个页签在 L192939 `call dword ptr [edx+1Ch]` 创建后写 x/y/w/h 四个 dword，共 32 个）；ctor 不写、本类方法 0 访问 | A | 共用层（本类不得命名） | （共用层页签矩形缓存，本类不得命名） |
| 24 | `0x25AD8–0x25AE4`（12B） | 8B 组开关数组 + 4B 组号（`_parGroupOn[8]` + `_curParGroup`） | 粒子分组开关：`Render` 读 `[esi+eax+25AD8h]`（5 处）、`OnMessage` 写 32 处；`[25AE0h]` 为当前组号 | 无资产 | L187241 `lea eax,[esi+25AD8h]`；L187248 `mov [esi+25AE0h], ebx`；`Render` 索引 188488–188501 | A | 私有 | `m_aParGroupOn[8]` + `m_nCurParGroup`（#63 C1） |
| 25 | `0x25AE4–0x25C18`（308B） | 308B 类（vtable `0x56AC20`；注解 `UIProgressBar(244B)` 尺寸作废） | 308B 数值/刻度控件 #1（`Update` 3/2 处、OnMessage 22/0 处） | 无资产 | L187172 `lea ..,[esi+25AE4h]` | A | 私有 | `m_unk_0x25AE4`（留白；正名入口见证据列） |
| 26 | `0x25C18–0x25D4C`（308B） | 308B 类（vtable `0x56AC20`；注解 `UIProgressBar(244B)` 尺寸作废） | 308B 数值/刻度控件 #2（`Update` 3/2 处、OnMessage 22/0 处） | 无资产 | L187175 `lea ..,[esi+25C18h]` | A | 私有 | `m_unk_0x25C18`（留白；正名入口见证据列） |
| 27 | `0x25D4C–0x25DE4`（152B） | UIFrameContainer（152B） | 152B 容器（`Update` 2 处） | 无资产 | L187178 `lea ..,[esi+25D4Ch]` | A | 私有 | `m_unk_0x25D4C`（留白；正名入口见证据列） |
| 28 | `0x25DE4–0x25E7C`（152B） | UIFrameContainer（152B） | 152B 容器（`Update` 2 处） | 无资产 | L187181 `lea ..,[esi+25DE4h]` | A | 私有 | `m_unk_0x25DE4`（留白；正名入口见证据列） |
| 29 | `0x25E7C–0x25F14`（152B） | UIFrameContainer（152B） | 152B 容器（`Update` 2 处） | 无资产 | L187184 `lea ..,[esi+25E7Ch]` | A | 私有 | `m_unk_0x25E7C`（留白；正名入口见证据列） |
| 30 | `0x25F14–0x25FAC`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 1 件；`Update` 经索引寻址） | 无资产 | 组起点 L187190 `lea ..,[esi+25F14h]` + 0x98×0 | A | 私有 | `m_unk_0x25F14`（留白；正名入口见证据列） |
| 31 | `0x25FAC–0x26044`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 2 件；`Update` 经索引寻址） | 无资产 | 组起点 L187190 `lea ..,[esi+25F14h]` + 0x98×1 | A | 私有 | `m_unk_0x25FAC`（留白；正名入口见证据列） |
| 32 | `0x26044–0x260DC`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 3 件；`Update` 经索引寻址） | 无资产 | 组起点 L187190 `lea ..,[esi+25F14h]` + 0x98×2 | A | 私有 | `m_unk_0x26044`（留白；正名入口见证据列） |
| 33 | `0x260DC–0x26174`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 4 件；`Update` 经索引寻址） | 无资产 | 组起点 L187190 `lea ..,[esi+25F14h]` + 0x98×3 | A | 私有 | `m_unk_0x260DC`（留白；正名入口见证据列） |
| 34 | `0x26174–0x2620C`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 5 件；`Update` 经索引寻址） | 无资产 | 组起点 L187190 `lea ..,[esi+25F14h]` + 0x98×4 | A | 私有 | `m_unk_0x26174`（留白；正名入口见证据列） |
| 35 | `0x2620C–0x262A4`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 1 件；`Update` 经索引寻址） | 无资产 | 组起点 L187198 `lea ..,[esi+2620Ch]` + 0x98×0 | A | 私有 | `m_unk_0x2620C`（留白；正名入口见证据列） |
| 36 | `0x262A4–0x2633C`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 2 件；`Update` 经索引寻址） | 无资产 | 组起点 L187198 `lea ..,[esi+2620Ch]` + 0x98×1 | A | 私有 | `m_unk_0x262A4`（留白；正名入口见证据列） |
| 37 | `0x2633C–0x263D4`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 3 件；`Update` 经索引寻址） | 无资产 | 组起点 L187198 `lea ..,[esi+2620Ch]` + 0x98×2 | A | 私有 | `m_unk_0x2633C`（留白；正名入口见证据列） |
| 38 | `0x263D4–0x2646C`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 4 件；`Update` 经索引寻址） | 无资产 | 组起点 L187198 `lea ..,[esi+2620Ch]` + 0x98×3 | A | 私有 | `m_unk_0x263D4`（留白；正名入口见证据列） |
| 39 | `0x2646C–0x26504`（152B） | UIFrameContainer（152B） | 152B 容器（5×152 组的第 5 件；`Update` 经索引寻址） | 无资产 | 组起点 L187198 `lea ..,[esi+2620Ch]` + 0x98×4 | A | 私有 | `m_unk_0x2646C`（留白；正名入口见证据列） |
| 40 | `0x26504–0x2659C`（152B） | UIFrameContainer（152B） | 152B 容器（4×152 组的第 1 件；`Update` 经索引寻址） | 无资产 | 组起点 L187206 `lea ..,[esi+26504h]` + 0x98×0 | A | 私有 | `m_unk_0x26504`（留白；正名入口见证据列） |
| 41 | `0x2659C–0x26634`（152B） | UIFrameContainer（152B） | 152B 容器（4×152 组的第 2 件；`Update` 经索引寻址） | 无资产 | 组起点 L187206 `lea ..,[esi+26504h]` + 0x98×1 | A | 私有 | `m_unk_0x2659C`（留白；正名入口见证据列） |
| 42 | `0x26634–0x266CC`（152B） | UIFrameContainer（152B） | 152B 容器（4×152 组的第 3 件；`Update` 经索引寻址） | 无资产 | 组起点 L187206 `lea ..,[esi+26504h]` + 0x98×2 | A | 私有 | `m_unk_0x26634`（留白；正名入口见证据列） |
| 43 | `0x266CC–0x26764`（152B） | UIFrameContainer（152B） | 152B 容器（4×152 组的第 4 件；`Update` 经索引寻址） | 无资产 | 组起点 L187206 `lea ..,[esi+26504h]` + 0x98×3 | A | 私有 | `m_unk_0x266CC`（留白；正名入口见证据列） |
| 44 | `0x26764–0x267A4`（64B） | 64B 对齐填充（未构造、无访问） | 编译器对齐填充，ctor 不写 | 无资产 | ctor 无该偏移 lea；无任何方法访问 | C | 无构造（不落成员） | —（不落成员） |
| 45 | `0x267A4–0x2683C`（152B） | UIFrameContainer（152B） | 152B 容器（`Update` 2 处） | 无资产 | L187211 `lea ..,[esi+267A4h]` | A | 私有 | `m_unk_0x267A4`（留白；正名入口见证据列） |
| 46 | `0x2683C–0x268D4`（152B） | UIFrameContainer（152B） | 152B 容器（`Update` 2 处） | 无资产 | L187214 `lea ..,[esi+2683Ch]` | A | 私有 | `m_unk_0x2683C`（留白；正名入口见证据列） |
| 47 | `0x268D4–0x26A2C`（344B） | 344B 类（vtable `0x56AC70`） | 344B 控件（页签栏之外的第三个/第四个；`OnMessage` 3/1 处） | 无资产 | L187217 `lea ..,[esi+268D4h]` | A | 私有 | `m_unk_0x268D4`（留白；正名入口见证据列） |
| 48 | `0x26A2C–0x26B84`（344B） | 344B 类（vtable `0x56AC70`） | 344B 控件（页签栏之外的第三个/第四个；`OnMessage` 3/1 处） | 无资产 | L187220 `lea ..,[esi+26A2Ch]` | A | 私有 | `m_unk_0x26A2C`（留白；正名入口见证据列） |
| 49 | `0x26B84–0x26C7C`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | 248B 按钮 #1（`OnMessage` 26/28 次/个：点击态写入 `+0x44/+0x50`） | 无资产 | L187224 起 `??_L`，第 1 件 = +0xF8×0 | A | 私有 | `m_unk_0x26B84`（留白；正名入口见证据列） |
| 50 | `0x26C7C–0x26D74`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | 248B 按钮 #2（`OnMessage` 26/28 次/个：点击态写入 `+0x44/+0x50`） | 无资产 | L187224 起 `??_L`，第 2 件 = +0xF8×1 | A | 私有 | `m_unk_0x26C7C`（留白；正名入口见证据列） |
| 51 | `0x26D74–0x26E6C`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | 248B 按钮 #3（`OnMessage` 26/28 次/个：点击态写入 `+0x44/+0x50`） | 无资产 | L187224 起 `??_L`，第 3 件 = +0xF8×2 | A | 私有 | `m_unk_0x26D74`（留白；正名入口见证据列） |
| 52 | `0x26E6C–0x26F64`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | 248B 按钮 #4（`OnMessage` 26/28 次/个：点击态写入 `+0x44/+0x50`） | 无资产 | L187224 起 `??_L`，第 4 件 = +0xF8×3 | A | 私有 | `m_unk_0x26E6C`（留白；正名入口见证据列） |
| 53 | `0x26F64–0x2705C`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | 248B 按钮 #5（`OnMessage` 26/28 次/个：点击态写入 `+0x44/+0x50`） | 无资产 | L187224 起 `??_L`，第 5 件 = +0xF8×4 | A | 私有 | `m_unk_0x26F64`（留白；正名入口见证据列） |
| 54 | `0x2705C–0x27154`（248B） | 248B 按钮（`sub_440740`，UIPushButton 族） | 248B 按钮 #6（`OnMessage` 26/28 次/个：点击态写入 `+0x44/+0x50`） | 无资产 | L187224 起 `??_L`，第 6 件 = +0xF8×5 | A | 私有 | `m_unk_0x2705C`（留白；正名入口见证据列） |
| 55 | `0x27154–0x27AD4`（2,432B） | 2,432B 清零缓冲区（`sub_47EC00`） | ctor 末尾 `call sub_47EC00`（L187249）整段清零（`rep stosd 0x258`），本类 5 个自有方法零访问 | 无资产 | L187249 `call sub_47EC00`；其体 L187470 `lea edi,[edx+2715Ch]` + L187473 `rep stosd`(ecx=6) + L187474 `mov ecx,258h` + L187475 `lea edi,[edx+27174h]` + L187476 `rep stosd`(2,400B) | B+ | 私有 | `m_lineupScratch`（2,432B 清零缓冲；零访问，可留白） |
| 56 | `0x27AD4–0x27BD4`（256B） | 256B 状态块（`sub_47EC00` 初始化） | 状态块：`sub_47EC00` 写 `27AD4/27AD8/27ADC/27AE0`、`27BA4` 起 6 dword、`27BBC/27BBD`、`27BC0=-1`、`27BC4`、`27BC8–27BCC`、`27BD0`；`Update` 19 / `OnMessage` 135 处 | 无资产 | L187249 `call sub_47EC00`；其体 L187477–187497（`[27AD4h]`/`[27AD8h]`/`[27ADCh]`/`[27AE0h]`、`[27BBCh]/[27BBDh]`、`[27BC0h]=-1`、`[27BC4h]`、`27BA4h` 起 6 dword、`[27BC8h..27BCCh]`、`[27BD0h]`；副作用 `gbColorQuad::ColorQuadFmt=1` L187492） | B+ | 私有 | `m_lineupActionState`（256B 状态块；字段语义见 §4 G2） |

**闭合**：56 行求和 **162,772 = 0x27BD4**（生成器断言）；逐行首尾相接 0 断点；末行止 `0x27BD4`。

## §2 两个 128×584 池：按 #63 C1 写，注解 112×584 视图作废

| 项 | #63 C1（本表采用） | 注解旧视图 | 差异 |
| --- | --- | --- | --- |
| 基址 | `0x1258` / `0x13658` | `m_btnPar@0x197c` / `m_btnPar2@0x11c7c` | 两个偏移都落在**第一个池内部**（`0x197C−0x1258=0x724`，÷584 余 0x38；`0x11C7C` 余 0x1E0），不是元素边界 |
| 元素数 | 128（`push 80h`） | 16×7 = 112 | 旧视图少 16 个/片 |
| 元素尺寸 | 584B（`push 248h`，`UIParticle`） | 584B | 一致 |
| 总长 | 各 74,752B，两片相接 `0x1258→0x13658→0x25A58` | 112×584 = 65,408B | 每片少 9,344B |
| 索引式 | 组×16+序号，元素步进 ×584（`shl eax,4`、`lea [esi+edx*8+1258h]`、`cmp edi,10h`） | 无 | 旧视图没有索引证据 |

## §3 尾块与对齐字节

### §3.1 尾块：由 ctor 末尾 `sub_47EC00` 初始化（缓冲不被自有方法驱动，状态块被 `Update`/`OnMessage` 读写）

| 偏移 | 长度 | 形态 | 初始化证据 | 访问（5 个自有方法） |
| --- | ---: | --- | --- | --- |
| `0x27154` | 2,432B | 清零缓冲区 | L187249 `call sub_47EC00`；其体 L187470–187476：`lea edi,[edx+2715Ch]`、`rep stosd`(ecx=6)、`mov ecx,258h`、`lea edi,[edx+27174h]`、`rep stosd`（2,400B） | 0 |
| `0x27AD4` | 256B | 状态块 | 同一次 `call`；其体 L187477–187497 逐字段写（`[27AD4h]/[27AD8h]/[27ADCh]/[27AE0h]`、`[27BC0h]=-1`、`27BA4h` 起 6 dword、`[27BC8h..27BCCh]`、`[27BD0h]`）＋副作用 `gbColorQuad::ColorQuadFmt=1`(L187492) | `Update` 19 / `OnMessage` 135 |

**间接构造口径 `[edx+Xh]` 的扫法**（#44 结论，必须照此扫，否则会误判成「零驱动」）：

1. `sub_47EC00` 体首行 `mov edx, ecx`——`this` 被搬到 **edx**；
2. 所以按 `[esi+Xh]` 统计时，尾块在 ctor 与 `sub_47EC00` 里都是 0 命中；
3. 正确做法：对 `sub_47EC00` 体用「`this` 在 edx」口径重扫（`[edx+Xh]`），得出逐字段写点；
4. 状态块 `0x27AD4` 另有 `Update`/`OnMessage` 的 `[esi+Xh]` 读写（19/135 次），说明它**是被运行的**，不是死区；
5. 2,432B 缓冲在该口径下也只有「repsd 清零」没有逐字段读写 ⇒ 它是 scratch/预留。

### §3.2 对齐字节

| 偏移区间 | 长度 | 性质 | 本表处置 |
| --- | ---: | --- | --- |
| `0x1118–0x1128` | 16B | 页签状态块（A1 写）；oracle 记为对齐 | 见 §1 第 18 行（A1 写、按 A- 保留为共用层状态块） |
| `0x25A58–0x25AE4` | 140B | oracle 记为对齐；实测 **128B = A1 写的页签矩形缓存（32 dword）+ 12B 阵列** | 拆两行（第 23/24 行）；140B 仍单列在此表，但不是填充 |
| `0x26764–0x267A4` | 64B | 对齐填充 | 见 §1 第 44 行（不算成员） |
| **合计（oracle 口径）** | **220B** | 16 + 140 + 64 | 本表按证据把 140B 拆成 128+12，字节数不变 |

## §4 共用构建层与 bases（按 #63 落）

**共用层（本类不得命名）**：3×`StpBar` 槽（`0x2A0/0x338/0x3D0`）、9 个页签（`0x468`…`0xF28`）、Effect 页签（`0x1080`）、页签状态块（`0x1118`）、页签矩形缓存（`0x25A58`，32 dword）——共 15 件，由 A1 `sub_4826A0` 建（页签以 `Communal\StpCtl\<Name>` 建、随后写该页签的 x/y/w/h 到缓存）、B1 `sub_482BB0` 刷态；`StpCtl\*` 资产不在本类。

**bases**：ctor 首调 `sub_43DCD0`（L187098），其体内 L96584 `mov dword ptr [esi], offset off_56AD20` ⇒ **UIListBox@0（72B）**；注解 `bases=[UIFrameWnd@0]` 与 `vtables[0].base=UIWnd` 三处口径不一（#63 C2 同型），按 UIListBox 落，尺寸不变。

## §5 与上游在案数字的对账

| 口径 | 行/对象数 | 求和 | 与本表关系 |
| --- | ---: | ---: | --- |
| #44 §1（45 段） | 45 | 162,772 | 把 `5×152`/`5×152`/`4×152` 三组合并 |
| #42 §4（48 对象） | 48 对象 | 159,496 | 本表逐对象展开 |
| 注解 `binary_size` | — | 162,772 | 与 `push 27BD4h`（L240566）一致 |

**行号纠正**：#44 §1 与 #42 §4 的构造点行号整体偏 2–6 行（`call sub_43DCD0` 记 187092/187101、`[58h]=320h` 记 187104，实为 **L187098 / L187102**）；两池 `lea`（187160/187167）与 `call sub_47EC00`（187249）记录正确。本表全部由脚本回读。

## §6 撞名检查

- 本表拟用名与 #47 中其他三类的候选名交集：**0 条**（0 命中）
- 词根：#47 R-D 固定 `ParticlePool` ⇒ 两池用 `m_lineupParPoolA/B`（A/B 用于区分**首池/次池**，不是位置占位；两池语义差异见 §7 G1）；R-A 前缀 `m_lineup*`；R-C 其余仍留白。

## §7 自检与缺口

| 断言 | 期望 | 实跑 |
| --- | --- | --- |
| 行数 | 56 | 56 |
| 求和 | 162,772 | 162,772 |
| 逐行相接 | 0 断点 | 0 断点（循环内断言） |
| 两池基址 | 0x1258 / 0x13658 | 0x1258 / 0x13658 |
| 尾块引用 sub_47EC00 | 两行 | 两行 |
| 正文固定行号回指 | 16 条 | 16 条命中 |
| 撞名 | 0 | 0 |
| 共用层行数 | 15 | 15 |
| `StpCtl\<名>` 资产存在（9 页签 + 3 StpBar + Effect） | 13 名 | 13 名（脚本对 asm 串表断言） |
| 页签矩形缓存写点 | 32 dword（L192942…L193185） | 32 dword |

**缺口**：G1 两池的语义分工未证（两池都在 `Render` 里按 `[组][序号]×584` 取元素、同受 `[25AD8h+组]` 与 `[25AE0h]` 门控；A/B 谁是前景/背景或两种特效，需逐元素取证）；G2 状态块 256B 的字段语义（19/135 次读写位置已知，字段名未证）；G3 308B 类与注解 `UIProgressBar(244B)` 的尺寸冲突（#81 同型，#77 已给真值 308）；G4 `bases` 三处口径不一（本表按 UIListBox）。

## §8 复现与只读自证

```bash
cd /home/peng/workspace/PAL3Decomp
python3 docs/ui-inventory/2026-11-27-lineupui-checklist-gen.py   # 直接写报告
sed -n '/## §1 56 行核对表/,/\*\*闭合\*\*/p' docs/ui-inventory/2026-11-27-lineupui-checklist.md | grep -c '^| [0-9]'   # -> 56
```

**只读自证（生成时实跑 `git status` 并照抄）**：

```
(pal3/src asm/pal3 无输出)
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/Scene.json
 M data/annotations/structs/SwordUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
?? docs/ui-inventory/

未运行 pipeline/cli.py 任何子命令。
```
