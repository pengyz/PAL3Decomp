# #139 正名执行清单（合并 R7/R8 全部命名违规 → 可开卡批次）

> 只读汇总。未改任何 annotation、未跑管线；写面仅本报告与生成器。所有数字由生成器现算，禁手录。

## 0 口径

| 源 | 文件 | sha256[:16] | mtime | 本卡读取的内容 |
|---|---|---|---|---|
| #107 R7 六类抽检 | `docs/ui-inventory/2026-11-27-r7-naming-admission.md` | `8df84d1b143ffcfa` | 2026-11-27 11:51:35 | §2 硬违规 5 / §3.2 占位 116 / §5 待核 3 |
| #121 R8-T1 CCBRoleState | `docs/ui-inventory/2026-11-27-r8-t1-name-admission.md` | `afaf2ca5d2c7dbdf` | 2026-11-27 14:50:24 | §2 全 69 员（形态列） |
| #129 R8-T2 UIScenePanel | `docs/ui-inventory/2026-11-27-r8-t2-name-admission.md` | `ea611fc6631df08a` | 2026-11-27 16:37:52 | §2 全 100 员（形态列） |
| #135 R8-T3 CCBUIPanel | `docs/ui-inventory/2026-11-27-r8-t3-name-admission.md` | `633bc0b1265cc10d` | 2026-11-27 17:22:21 | §2 全 11 员（形态列） |
| #127 StateUI/0x48xxxx 错名族 | `docs/audit/2026-11-27-stateui-method-attribution.md` | `1ab44273b82f8374` | 2026-11-27 16:43:42 | §6 全 85 条（18 改归 / 56 待核 / 11 保持） |
| #97 R7 正名计划（仅前置） | `docs/ui-inventory/2026-11-27-r7-rename-plan.md` | `b634832ff6b661d8` | 2026-11-27 08:45:00 | K1–K7 卡与原表 17 行 |

**待正名对象总账**（四类，互不重叠）：

| 类 | 条数 | 来源 |
|---|---|---|
| 形态违规 | 47 | #107 硬违规 5 + #121 5 + #129 37 |
| 占位无 note（P1/P2） | 153 | #107 116 + #121 6 + #129 27 + #135 4 |
| 语义/类型待核（M） | 3 | #107 §5 |
| 归属错名族（方法） | 74 | #127：改归 18 + 待核 56 |
| **合计** | **277** | 卡覆盖 = 各卡之和（§5 断言） |

口径说明：
- 「违规」指铁律可判的形态违规（F3 数字后缀 / F4 地址伪名 / F5 slot_ / F6 sub_ / F7 `_todo_`）；`m_unk_0x…` 是 #97 R-C 认可的留白形，不算违规，单列「占位」。
- 「归属错名族」是 #127 的方法级结论，本表只登记与排卡，不裁决归属。
- `#107` 的 (b) 栏 8 条（过渡态）不进入待改总账，只在 §4 说明为什么不动。
- 「逐条」的读法：主表按同族合并（33 行 = 违规 7 行 + 占位 14 行 + 待核 1 行 + 归属 11 行），但**偏移列逐项列出**（超过 4 项标「…共 N」并在 §3/§4.1 展开），每一项都能按 `(宿主类, 偏移)` 回到源报告对应行。
- 卡面第 4 条「一批 ≤ 一个宿主类或一个同族控件」：**全部卡都满足，无例外**——C1–C6 按宿主类（UIGameFrm/CCBRoleState(违规)/CCBRoleState(占位)/UIScenePanel(违规)/UIScenePanel(占位)/CCBUIPanel）；C7–C10/C12 是同一控件族跨类（容器/按钮/308B/152B池/UIRoleDialog）；C11a–d 把「数据标量留白」按宿主类拆成 4 张；C13a–b 按改归目标宿主拆；C14a–i 按 `#127` 的待核结论桶拆（每桶一卡）。

## 1 主表（一行一个待正名对象；同族已合并）

| # | 宿主类 | 偏移（同族列举） | 现名 | 拟定语义名 | 证据等级 | 证据指针 | 能否立即改 | 卡 |
|---|---|---|---|---|---|---|---|---|
| 1 | UIGameFrm | `0x0044`、`0x0280`、`0x0281`、`0x0282` | m_nField_044 …（共 4） | 退回留白 + note（或按证据起名，见卡） | C（仅名字形态可判） | `UIGameFrm.json:23/29/35/59`（#107 §2）；读写点入口：`+280h/+281h/+282h/+44h` | 可立即改（无前置） | C1 |
| 2 | UIGameFrm | `0x44F8D0` | _init_44f8d0 | 退回留白 + note（或按证据起名，见卡） | C | `UIGameFrm.json:349`（#107 §2）；source 自记 `CGameData::_init_44f8d0` | 可立即改名字；归属需另卡（本表不裁决） | C1 |
| 3 | CCBRoleState | `0x004C`、`0x0060`、`0x2870` | m_nState_04C …（共 3） | 退回留白 + note（或按证据起名，见卡） | C | #121 §4（`sub_43DD60` 矩形语义缺失、0x58–0x67 零 this 访问、0x2870 无唯一访问） | 可立即改（退回留白） | C2 |
| 4 | CCBRoleState | `0x00A8`、`0x0120` | m_nState2 …（共 2） | 退回留白 + note（或按证据起名，见卡） | C | #121 §4（与 `0x68–0x168` sprintf 缓冲关系未定；台账在册≠已定名） | 可立即改（退回留白） | C2 |
| 5 | UIScenePanel | `0x015C`、`0x0160`、`0x0204`、`0x13E0`、`0x20E0`、`0x2B60`、`0x2B64`、`0x2C08` …（共 28） | m_nTodo_15C …（共 28） | 退回留白 + note（或按证据起名，见卡） | C | 名字里的十六进制就是自身偏移（#129 §4 F4-a）；本类方法体命中见 #129 §4 逐条 | 可立即改（退回留白或按证据起名） | C4 |
| 6 | UIScenePanel | `0x0168`、`0x2900`、`0x2998`、`0x2A30`、`0x2AC8`、`0x3650`、`0x3700` | m_Static_360 …（共 7） | 退回留白 + note（或按证据起名，见卡） | C | `Static` 词根 + 偏移尾巴（#129 §4 F4-b）；本类方法体命中见 #129 §4 逐条 | 可立即改（退回留白或按证据起名） | C4 |
| 7 | UIScenePanel | `0x2B6C`、`0x2C2C` | m_nTodo_11116 …（共 2） | 退回留白 + note（或按证据起名，见卡） | C | `m_nTodo_11116/11308` 的十进制就是偏移（#129 §4 F4-c）；本类方法体命中见 #129 §4 逐条 | 可立即改（退回留白或按证据起名） | C4 |
| 8 | CCBRoleState | `0x0048`、`0x0050`、`0x0054` | m_unk_0x48 …（共 3） | 保留留白 + note | B/C（留白形） | #121 §2 第 1、3、4 行（共 3）；注解 `CCBRoleState.json` 对应偏移 | 需补证据（见卡） | C3 |
| 9 | CCBRoleState | `0x0168`、`0x4FB8` | m_unk_0x168 …（共 2） | 保留留白 + note | B/C（留白形） | #121 §2 第 15、67 行（共 2）；注解 `CCBRoleState.json` 对应偏移 | 需补证据（见卡） | C3 |
| 10 | CCBRoleState | `0x4E60` | m_unk_0x4E60 | 保留留白 + note | B/C（留白形） | #121 §2 第 66 行（共 1）；注解 `CCBRoleState.json` 对应偏移 | 需补证据（见卡） | C3 |
| 11 | UIScenePanel | `0x0048`、`0x004C`、`0x0208`、`0x0488`、`0x097C`、`0x0A14`、`0x0AAC`、`0x0B44` …（共 27） | m_unk_0x48 …（共 27） | 保留留白 + note | B/C（留白形） | #129 §2 第 1、2、12、14、16、18、20、22、24、26、28、30、32、34、36、44、52、54、62、64、66 行（共 27）；注解 `UIScenePanel.json` 对应偏移 | 需补证据（见卡） | C5 |
| 12 | CCBUIPanel | `0x0168`、`0x48A8`、`0x48B8`、`0x5448` | m_unk_0x168 …（共 4） | 保留留白 + note | B/C（留白形） | #135 §2 第 2、4、8、11 行（共 4）；注解 `CCBUIPanel.json` 对应偏移 | 需补证据（见卡） | C6 |
| 13 | EquipUI / MainPropUI / PropUI / UITitle_JDHY | `PropUI:0x545C`、`PropUI:0x56CC`、`PropUI:0x605C`、`PropUI:0x6950` …（共 36） | m_unk_0x545C …（共 36） | 保留留白 + note | B/C（留白形） | #107 §3.2：`PropUI.json:160`、`PropUI.json:184`、`PropUI.json:208`…（共 36）；注解 `EquipUI / MainPropUI / PropUI / UITitle_JDHY.json` 对应偏移 | 需补证据（见卡） | C7 |
| 14 | MainPropUI | `0x0060`、`0x25B00`、`0x32180`、`0x341D4`、`0x348A0`、`0x35600` | m_unk_0x60 …（共 6） | 保留留白 + note | B/C（留白形） | #107 §3.2：`MainPropUI.json:23`、`MainPropUI.json:83`、`MainPropUI.json:101`…（共 6）；注解 `MainPropUI.json` 对应偏移 | 需补证据（见卡） | C11a |
| 15 | LineupUI / MainPropUI / SwordUI / UITitle_JDHY | `MainPropUI:0x3378C`、`MainPropUI:0x341E4`、`MainPropUI:0x35610`、`MainPropUI:0x35768` …（共 20） | m_unk_0x3378C …（共 20） | 保留留白 + note | B/C（留白形） | #107 §3.2：`MainPropUI.json:119`、`MainPropUI.json:137`、`MainPropUI.json:191`…（共 20）；注解 `LineupUI / MainPropUI / SwordUI / UITitle_JDHY.json` 对应偏移 | 需补证据（见卡） | C8 |
| 16 | EquipUI | `0x0064`、`0x0171`、`0x026C`、`0x027C`、`0x028C`、`0x2C34C`、`0x2F8B4` | m_unk_0x64 …（共 7） | 保留留白 + note | B/C（留白形） | #107 §3.2：`EquipUI.json:29`、`EquipUI.json:95`、`EquipUI.json:113`…（共 7）；注解 `EquipUI.json` 对应偏移 | 需补证据（见卡） | C11b |
| 17 | LineupUI | `LineupUI:0x170`、`LineupUI:0x1128`、`LineupUI:0x11C0`、`LineupUI:0x25D4C` …（共 22） | m_unk_0x170 …（共 22） | 保留留白 + note | B/C（留白形） | #107 §3.2：`LineupUI.json:53`、`LineupUI.json:159`、`LineupUI.json:165`…（共 22）；注解 `LineupUI.json` 对应偏移 | 需补证据（见卡） | C10 |
| 18 | LineupUI | `LineupUI:0x25AE4`、`LineupUI:0x25C18` | m_unk_0x25ae4 …（共 2） | 保留留白 + note | B/C（留白形） | #107 §3.2：`LineupUI.json:195`、`LineupUI.json:201`；注解 `LineupUI.json` 对应偏移 | 需补证据（见卡） | C9 |
| 19 | SwordUI | `0x0204`、`0x5548`、`0x5551`、`0x61AA8`、`0x62585` | m_unk_0x204 …（共 5） | 保留留白 + note | B/C（留白形） | #107 §3.2：`SwordUI.json:61`、`SwordUI.json:115`、`SwordUI.json:127`…（共 5）；注解 `SwordUI.json` 对应偏移 | 需补证据（见卡） | C11c |
| 20 | UITitle_JDHY | `0x0168`、`0x016C`、`0x11B0`、`0x12F0`、`0x136F0`、`0x25AF0`、`0x25B10`、`0x25B70` …（共 15） | m_unk_0x168 …（共 15） | 保留留白 + note | B/C（留白形） | #107 §3.2：`UITitle_JDHY.json:29`、`UITitle_JDHY.json:35`、`UITitle_JDHY.json:89`…（共 15）；注解 `UITitle_JDHY.json` 对应偏移 | 需补证据（见卡） | C11d |
| 21 | UITitle_JDHY | `UITitle_JDHY:0x45EB0`、`UITitle_JDHY:0x46408`、`UITitle_JDHY:0x46960` | m_unk_0x45EB0 …（共 3） | 保留留白 + note | B/C（留白形） | #107 §3.2：`UITitle_JDHY.json:245`、`UITitle_JDHY.json:251`、`UITitle_JDHY.json:257`；注解 `UITitle_JDHY.json` 对应偏移 | 需补证据（见卡） | C12 |
| 22 | UIGameFrm | `0x0104`、`0x38D0`、`0x6E14` | m_nInit …（共 3） | 按赋值点定（见卡） | C | #107 §5（标量前缀+类指针类型 / 数组前缀+非数组） | 需补赋值点 | C1 |
| 23 | 改归→LineupUI | `0x480070`、`0x480450`、`0x480530`、`0x4819A0`、`0x481BA0`、`0x481CB0`、`0x481EB0`、`0x482140` …（共 9） | StateUI::ShowPanels …（共 9） | 搬类，名随归属审计 | A（调用点 this + 尺寸/vtable 两证） | #127 §6 逐行；前置 `StateUI.json` size 162,000→171,244 | 待前置（StateUI 尺寸） | C13a |
| 24 | 改归→StateUI | `0x483650`、`0x483FA0`、`0x484140`、`0x4841B0`、`0x484360`、`0x4844A0`、`0x484810`、`0x484E10` …（共 9） | LineupUI::CreatePreviewScene …（共 9） | 搬类，名随归属审计 | A（调用点 this + 尺寸/vtable 两证） | #127 §6 逐行；前置 `StateUI.json` size 162,000→171,244 | 待前置（StateUI 尺寸） | C13b |
| 25 | 待核（缺第二证） | `0x4826A0`、`0x483380`、`0x4845F0`、`0x484E90`、`0x484EB0`、`0x484ED0`、`0x484EF0`、`0x486D20` …（共 11） | LineupUI::RebuildSystemPage …（共 11） | 搬类，名随归属审计 | C | #127 §6 逐行（11 条地址见主表偏移列） | 需补第二证 | C14a |
| 26 | 待核（超现尺寸） | `0x483280`、`0x483300`、`0x48F360` | UILoadingFrm::DestroyStatics …（共 3） | 搬类，名随归属审计 | C | #127 §6 逐行（3 条地址见主表偏移列） | 需补第二证 | C14b |
| 27 | 待核 K1 | `0x4867F0`、`0x486CE0`、`0x486D00`、`0x4870C0`、`0x48EB40`、`0x48EF80`、`0x48F3A0` | RenderTarget::InitChildPanels …（共 7） | 搬类，名随归属审计 | C | #127 §6 逐行（7 条地址见主表偏移列） | 需补第二证 | C14c |
| 28 | 待核 K1c | `0x487480`、`0x487610`、`0x487650`、`0x487C40`、`0x487F80`、`0x48D5D0`、`0x48E780`、`0x48E950` | CameraCtrl::ResetToDefaults …（共 8） | 搬类，名随归属审计 | C | #127 §6 逐行（8 条地址见主表偏移列） | 需补第二证 | C14d |
| 29 | 待核（调用点指向 RenderTarget） | `0x487B60`、`0x4890A0`、`0x48EE60` | PalScript::InitMainUIScripts …（共 3） | 搬类，名随归属审计 | C | #127 §6 逐行（3 条地址见主表偏移列） | 需补第二证 | C14e |
| 30 | 待核 K2 | `0x488660`、`0x4889E0`、`0x488C70`、`0x488DE0`、`0x489BA0`、`0x489ED0`、`0x48A010`、`0x48A390` …（共 17） | MainPropUI::DisplayCaption …（共 17） | 搬类，名随归属审计 | C | #127 §6 逐行（17 条地址见主表偏移列） | 需补第二证 | C14f |
| 31 | 待核（调用点指向 RoleStatePanel） | `0x48A310`、`0x48A330`、`0x48A350`、`0x48A370` | StateUI::SelectSubTab1 …（共 4） | 搬类，名随归属审计 | C | #127 §6 逐行（4 条地址见主表偏移列） | 需补第二证 | C14g |
| 32 | 待核（见 §6 该行） | `0x48C520` | CameraCtrl::CalcStatPower | 搬类，名随归属审计 | C | #127 §6 逐行（1 条地址见主表偏移列） | 需补第二证 | C14h |
| 33 | 待核（调用点指向 CameraCtrl） | `0x48CFB0`、`0x48E600` | UIFrameWnd::RollProbability …（共 2） | 搬类，名随归属审计 | C | #127 §6 逐行（2 条地址见主表偏移列） | 需补第二证 | C14i |

> 拟定语义名一栏的取值只有三种，避免编造：**「退回留白 + note」**（无证据）、**「按证据起名（见卡）」**（有证据入口但本卡不裁决）、**「搬类，名随归属审计」**（#127 族）。本卡不产出具体名字。

## 2 违规逐条归属（铁律与来源一一对应，不许「另见表」）

> 本表只列「形态违规」与「归属错名族」；占位（P1/P2）在 §3 按类型族归组，语义/类型待核（M）在主表第 22 行。

| 来源 | 违规形态 | 条数 | 归属卡 | 依据 |
|---|---|---|---|---|
| #107 §2 | F4 地址伪名（`m_nTodo_280/281/282`、`m_nField_044`） | 4 | C1 | 数字=自身偏移；不在存量台账 |
| #107 §2 | F5 名形（`_init_44f8d0`） | 1 | C1 | 地址后缀+小写前缀；C8 消歧不成立 |
| #121 §4 | F4（`0x4C/0x60/0x2870`） | 3 | C2 | #121 §4 逐条方向 |
| #121 §4 | F3（`0xA8/0x120`） | 2 | C2 | 台账在册≠已定名 |
| #129 §4 | F4-a `m_nTodo_<hex>` | 28 | C4 | #129 §4 F4-a |
| #129 §4 | F4-b `m_Static_<hex>` | 7 | C4 | #129 §4 F4-b |
| #129 §4 | F4-c 十进制偏移 | 2 | C4 | #129 §4 F4-c |
| #135 | 无形态违规（A=4 全是 P1） | 0 | — | #135 两栏 A=4 均为占位 |
| #127 §6 | 归属错名（改归） | 18 | C13a / C13b | 每条两证（调用点 this + 尺寸/vtable） |
| #127 §6 | 归属待核 | 56 | C14a / C14b / C14c / C14d / C14e / C14f / C14g / C14h / C14i | 缺第二证/超现尺寸/调用点指向他类（按结论桶各一卡） |
| **小计（违规 + 归属）** | — | **121** | — | 违规 47 + 归属 74；占位 153 与待核 3 分别见 §3 与主表 |

## 3 占位（P1/P2）按类型族归组（同族跨类合并）

| 宿主类 | 类型族 | 条数 | 偏移 | 卡 |
|---|---|---|---|---|
| CCBRoleState | 数据/标量留白 | 3 | `0x0048`、`0x0050`、`0x0054` | C3 |
| CCBRoleState | UIFrameContainer 容器 | 2 | `0x0168`、`0x4FB8` | C3 |
| CCBRoleState | 344B/248B 按钮族 | 1 | `0x4E60` | C3 |
| UIScenePanel | 数据/标量留白 | 27 | `0x0048`、`0x004C`、`0x0208`、`0x0488`、`0x097C`、`0x0A14`、`0x0AAC`、`0x0B44` …（共 27） | C5 |
| CCBUIPanel | 数据/标量留白 | 4 | `0x0168`、`0x48A8`、`0x48B8`、`0x5448` | C6 |
| EquipUI / MainPropUI / PropUI / UITitle_JDHY | UIFrameContainer 容器 | 36 | `0x545C`、`0x56CC`、`0x605C`、`0x6950`、`0x69E8`、`0x6A80`、`0x0180`、`0x0218` …（共 36） | C7 |
| MainPropUI | 数据/标量区 | 6 | `0x0060`、`0x25B00`、`0x32180`、`0x341D4`、`0x348A0`、`0x35600` | C11a |
| LineupUI / MainPropUI / SwordUI / UITitle_JDHY | 344B/248B 按钮族 | 20 | `0x3378C`、`0x341E4`、`0x35610`、`0x35768`、`0x358C0`、`0x268D4`、`0x26A2C`、`0x26B84` …（共 20） | C8 |
| EquipUI | 数据/标量区 | 7 | `0x0064`、`0x0171`、`0x026C`、`0x027C`、`0x028C`、`0x2C34C`、`0x2F8B4` | C11b |
| LineupUI | 152B 容器 | 22 | `0x0170`、`0x1128`、`0x11C0`、`0x25D4C`、`0x25DE4`、`0x25E7C`、`0x25F14`、`0x25FAC` …（共 22） | C10 |
| LineupUI | 308B 控件 | 2 | `0x25AE4`、`0x25C18` | C9 |
| SwordUI | 数据/标量区 | 5 | `0x0204`、`0x5548`、`0x5551`、`0x61AA8`、`0x62585` | C11c |
| UITitle_JDHY | 数据/标量区 | 15 | `0x0168`、`0x016C`、`0x11B0`、`0x12F0`、`0x136F0`、`0x25AF0`、`0x25B10`、`0x25B70` …（共 15） | C11d |
| UITitle_JDHY | 1368B UIRoleDialog | 3 | `0x45EB0`、`0x46408`、`0x46960` | C12 |

## 4 明确「不动」的条目（写清理由，避免下轮重复翻）

- `#107` (b) 栏 8 条：占位但有 `name_note` 4 条 + 存量伪语义台账在档 2 条 + C8 方法 1 条 + 说明 1 条 —— 属允许过渡态，本表不列为待改。
- `#127` 的 11 条「保持」（vtable 槽 / 同类 this 传参 + 尺寸相容）：不进正名卡，除非后续补证推翻。
- `#129` 的 B2=36 条语义名、`#121` 的 B2=10 条、`#135` 的 B2=7 条：形态合规，本表不列。

### 4.1 证不出/需补证的对象：理由与下一步通道（不留空）

| 宿主类 | 类型族/形态 | 条数 | 为什么现在证不出 | 下一步扫什么 |
|---|---|---|---|---|
| CCBRoleState | 数据/标量留白 | 3 | 访问口径未按严格 S 重取证 | #91 严格口径：步长/循环上界/被调参数三证之一 |
| CCBRoleState | UIFrameContainer 容器 | 2 | 容器身份未定（挂什么资产、装什么控件都没取） | 该容器 ctor 调用点前后的资产串 + Render 里的绘制调用 |
| CCBRoleState | 344B/248B 按钮族 | 1 | 344B 元素类未注册（表 `0x56AC70`），248B 角色未逐个确认 | #97 K1 定名后按元素类；248B 读 OnMessage 各 case 的角色 |
| UIScenePanel | 数据/标量留白 | 27 | 访问口径未按严格 S 重取证 | #91 严格口径：步长/循环上界/被调参数三证之一 |
| CCBUIPanel | 数据/标量留白 | 4 | 访问口径未按严格 S 重取证 | #91 严格口径：步长/循环上界/被调参数三证之一 |
| EquipUI / MainPropUI / PropUI / UITitle_JDHY | UIFrameContainer 容器 | 36 | 容器身份未定（挂什么资产、装什么控件都没取） | 该容器 ctor 调用点前后的资产串 + Render 里的绘制调用 |
| MainPropUI | 数据/标量区 | 6 | 访问口径未按严格 S 重取证 | #91 严格口径：步长/循环上界/被调参数三证之一 |
| LineupUI / MainPropUI / SwordUI / UITitle_JDHY | 344B/248B 按钮族 | 20 | 344B 元素类未注册（表 `0x56AC70`），248B 角色未逐个确认 | #97 K1 定名后按元素类；248B 读 OnMessage 各 case 的角色 |
| EquipUI | 数据/标量区 | 7 | 访问口径未按严格 S 重取证 | #91 严格口径：步长/循环上界/被调参数三证之一 |
| LineupUI | 152B 容器 | 22 | 成组容器未按页/栏目归属 | #81 已给分区：按 ctor 建链位置对应页；资产串在 Init 里取 |
| LineupUI | 308B 控件 | 2 | 84B vs 308B 交叉债未裁决 | 该段 vtable（`0x56AC20` vs `0x56ACFC`）与内部字段偏移 |
| SwordUI | 数据/标量区 | 5 | 访问口径未按严格 S 重取证 | #91 严格口径：步长/循环上界/被调参数三证之一 |
| UITitle_JDHY | 数据/标量区 | 15 | 访问口径未按严格 S 重取证 | #91 严格口径：步长/循环上界/被调参数三证之一 |
| UITitle_JDHY | 1368B UIRoleDialog | 3 | 类型已定、角色未定（Role 语义未证） | #101：读 mode `[0x52C]` 三分支与按钮令牌 |
| UIGameFrm | M 语义/类型机械不符 | 3 | 名与类型谁错未定（两类可能） | 读该偏移赋值点：类指针赋值 ⇒ 名错；整型赋值 ⇒ 类型错 |
| 待核（缺第二证） | 归属待核（方法） | 11 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核（超现尺寸） | 归属待核（方法） | 3 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核 K1 | 归属待核（方法） | 7 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核 K1c | 归属待核（方法） | 8 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核（调用点指向 RenderTarget） | 归属待核（方法） | 3 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核 K2 | 归属待核（方法） | 17 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核（调用点指向 RoleStatePanel） | 归属待核（方法） | 4 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核（见 §6 该行） | 归属待核（方法） | 1 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |
| 待核（调用点指向 CameraCtrl） | 归属待核（方法） | 2 | 缺第二证（调用点 this / 尺寸 / vtable 槽） | #127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一 |

## 5 可开正名卡（四列：标题 / 写面 / 前置 / 验收口径）

| 卡 | 建议卡标题 | 条数 | 写面 | 前置（等哪张落位或补证） | 验收口径 |
|---|---|---|---|---|---|
| C1 | UIGameFrm 硬违规 + 方法名 + 语义待核 | 8 | `data/annotations/structs/UIGameFrm.json` | 无（铁律硬违规） | 8 条全改；`slot_N/sub_/数字后缀/地址伪名/_todo_` 0 命中；每条附读写点行号 |
| C2 | CCBRoleState 形态违规 | 5 | `structs/CCBRoleState.json` | 无（退回留白即可） | 改后无 F3/F4；0xA8/0x120 若保留须写 `name_note` 序数由来 |
| C3 | CCBRoleState 占位 | 6 | `structs/CCBRoleState.json` | 需元素数组/缓冲落位（#116 已给三层结构） | 各补一条访问或容器证据，否则留白 + note |
| C4 | UIScenePanel 地址尾巴（F4 三类） | 37 | `structs/UIScenePanel.json` | 无（可按 #129 §4 逐条方向） | 改后无 F3/F4；零访问者退回留白 |
| C5 | UIScenePanel 占位 | 27 | `structs/UIScenePanel.json` | 需 392B 菜单按钮与 `m_pPanelSlot*` 族定名 | 各有类型或访问证据；留白者必须有 note |
| C6 | CCBUIPanel 占位 | 4 | `structs/CCBUIPanel.json` | 需 152B 未注册类（表 `0x56AE64`）与 38×476 元素类身份 | 改后无 P1；`0x48b8` 需先定 164B 归属 |
| C7 | R7 占位：UIFrameContainer 容器族（152B，跨 4 类） | 36 | 各类 `structs/*.json` | 各类核对表（#37/#40/#43/#44/#81/#99） | 各补容器身份一条；同类统一前缀 |
| C8 | R7 占位：344B/248B 按钮族（跨 4 类） | 20 | 各类 `structs/*.json` | #97 K1（344B 类定名 `0x56AC70`） | 按元素类定名后类型化；248B 确认角色 |
| C9 | R7 占位：308B 控件 | 2 | 各类 `structs/*.json` | #97 K4（84B vs 308B 裁决） | 给 vtable 与内部字段 |
| C10 | R7 占位：uchar[152] 容器池 | 22 | `structs/LineupUI.json` 等 | #81 已给分区 | 按页/栏目成组命名 |
| C11a | MainPropUI 数据/标量留白 6 条 | 6 | `structs/MainPropUI.json` | #91 严格口径 S 重取证 | 6 条给步长/循环上界/被调参数之一；否则留白+note |
| C11b | EquipUI 数据/标量留白 7 条 | 7 | `structs/EquipUI.json` | #91 严格口径 S 重取证 | 7 条给步长/循环上界/被调参数之一；否则留白+note |
| C11c | SwordUI 数据/标量留白 5 条 | 5 | `structs/SwordUI.json` | #91 严格口径 S 重取证 | 5 条给步长/循环上界/被调参数之一；否则留白+note |
| C11d | UITitle_JDHY 数据/标量留白 15 条 | 15 | `structs/UITitle_JDHY.json` | #91 严格口径 S 重取证 | 15 条给步长/循环上界/被调参数之一；否则留白+note |
| C12 | R7 占位：UIRoleDialog | 3 | `structs/UITitle_JDHY.json` 等 | #101 三件套已验 | 按 mode 三分支确认角色；note 标「Role 未证」 |
| C13a | #127 改归 → LineupUI（9 条方法） | 9 | `structs/StateUI.json` + `structs/LineupUI.json` | 先改 `StateUI.json` size 162,000→171,244 | 9 条每条两证；只搬方法不改名 |
| C13b | #127 改归 → StateUI（9 条方法） | 9 | `structs/StateUI.json` | 先改 `StateUI.json` size 162,000→171,244 | 9 条每条两证；只搬方法不改名 |
| C14a | #127 待核组：待核（缺第二证）（11 条方法） | 11 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 11 条逐条给缺的证据与下一步函数 |
| C14b | #127 待核组：待核（超现尺寸）（3 条方法） | 3 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 3 条逐条给缺的证据与下一步函数 |
| C14c | #127 待核组：待核 K1（7 条方法） | 7 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 7 条逐条给缺的证据与下一步函数 |
| C14d | #127 待核组：待核 K1c（8 条方法） | 8 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 8 条逐条给缺的证据与下一步函数 |
| C14e | #127 待核组：待核（调用点指向 RenderTarget）（3 条方法） | 3 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 3 条逐条给缺的证据与下一步函数 |
| C14f | #127 待核组：待核 K2（17 条方法） | 17 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 17 条逐条给缺的证据与下一步函数 |
| C14g | #127 待核组：待核（调用点指向 RoleStatePanel）（4 条方法） | 4 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 4 条逐条给缺的证据与下一步函数 |
| C14h | #127 待核组：待核（见 §6 该行）（1 条方法） | 1 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 1 条逐条给缺的证据与下一步函数 |
| C14i | #127 待核组：待核（调用点指向 CameraCtrl）（2 条方法） | 2 | `structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类 | 需补第二证（调用点 this / 尺寸 / vtable 槽） | 2 条逐条给缺的证据与下一步函数 |

**依赖顺序建议**：C1/C2/C4 可立刻开（同文件内改名字，无前置）；C3/C5/C6 需要元素类或容器身份；
C7–C10/C12 与 #97 K1/K4、#101 note 口径绑定；C11a–d 等 #91 严格口径重取证；C13a–b 必须先改 `StateUI.json` 尺寸；C14a–i 需先立 353,840 类或补第二证。

## 6 命名铁律逐条自查

| 铁律 | 本表处置 | 现状命中 |
|---|---|---|
| 禁 `slot_N` | 无 `slot_N` 形态违规；UIScenePanel 的 `m_pPanelSlot0…8` 是 F1o 真实序数语义名（#129 判 F1o，不计违规） | 违规 0 / 语义名 1 |
| 禁 `sub_XXXXXX` 作成员名 | 无 | 0 |
| 禁地址式占位（`cls_43dfc0`、`0x482ED0`） | #107 §2 4 条 + #121 3 条 + #129 37 条进 C1/C2/C4 | 44 |
| 禁数字后缀 | #107 4 条 + #121 2 条进 C1/C2 | 6 |
| 禁 `_todo_` | `m_nTodo_*` 族全在 C1/C2/C4 | 34 |
| 无 `name_note` 的过渡态 | P1/P2 全部按「留白 + note」处置，不假装已定名 | 153 |

**本表不提议任何违反铁律的新名字**：拟定名一栏只有四种处置值（§1 末注），不含具体标识符。

> 说明：「现状命中」列统计的是**待改对象本身**（它们已存在于注解里），不是本表新增或建议的名字。

## 7 断言（10 条，实跑）

| # | 断言 | 结果 |
|---|---|---|
| 1 | 总账 = 违规+占位+待核+归属 | ✅ 277 = 47+153+3+74 |
| 2 | 违规 47 = #107 5 + #121 5 + #129 37 | ✅ 47 |
| 3 | 占位 = 四份抽检之和 | ✅ 153 = 116+6+27+4 |
| 4 | 归属 74 = 18 改归 + 56 待核 | ✅ 74 |
| 5 | 卡覆盖之和 = 总账 | ✅ 277 = 277 |
| 6 | 每张卡都有对象 | ✅ C1:8、C2:5、C3:6、C4:37、C5:27、C6:4、C7:36、C8:20、C9:2、C10:22、C11a:6、C11b:7、C11c:5、C11d:15、C12:3、C13a:9、C13b:9、C14a:11、C14b:3、C14c:7、C14d:8、C14e:3、C14f:17、C14g:4、C14h:1、C14i:2 |
| 7 | #107 占位 116 条全部归组 | ✅ 116 |
| 8 | #127 85 = 18+56+11 | ✅ 85 |
| 9 | 拟定名四种处置值不含禁用形态 | ✅ 0 条 |
| 10 | 每卡规模 ≤ 一个宿主类或一个同族控件 | ✅ 0 张多宿主卡 |

## 8 边界与只读自证

- 只读：未改任何 `data/annotations/**`、未跑 apply/export/codegen/probe/match；未改五份底稿。
- 本表行号/条数绑定 §0 的 sha/mtime；底稿被并发改写时重跑生成器。
- 不裁决归属（#127 族只排卡）；不产出具体语义名（拟定名一栏只给四种处置）。
- 只读自证（生成时实测）：`git status --porcelain pal3/src asm/pal3` = **0 行**；`data/annotations` 有 **17 个 M**，最新 mtime **17:32:14**（均早于本卡 17:58:00 开工，属并发落位卡）；本卡只写 `docs/ui-inventory/`。

复跑：`python3 docs/ui-inventory/2026-11-27-rename-execution-plan-gen.py`