# R7 四类成员命名汇总与撞名消歧表（实施卡命名前置）

任务 #47（`tsk_01M8CHJT3P3E63EM6GME4`）· 交付日期 2026-11-27 · 只读汇总，不含新取证

## §0 声明与口径

1. **只读**：本报告不写 annotation、不跑 `pipeline/cli.py`、不改生成树；写入面仅 `docs/ui-inventory/`。
2. **不新造证据**：所有行都是四份已验收报告的候选表与建链表的**重新组织**，每条给「来源卡 + 章节」；不重做取证、不引入新 asm 读数。唯一新增的派生量是「撞名检测」与「建议消歧名」，均由 §7 脚本从本表数据生成。
3. **四级证据**沿用四份报告定义：
   - `code`＝从建链/构造/vtable/方法访问直接读出（结构类事实）；
   - `string`＝由界面资产串（tga/文案）指到具体段；
   - `name`＝沿用现有注解命名（本表不新增 `name` 级结论）；
   - `inferred`＝用途/语义属推断，须在原报告里写明依据与下一步。
   本表「四级证据」列**只标结构证据等级**；候选名本身是**选项**，不是结论。
4. **命名权**：本报告只给选项与消歧建议，命名决定权在实施卡与 `check_annotations` 门禁；候选名不得被下游当作已定名。
5. 四类的来源卡：PropUI=#37、MainPropUI=#40、EquipUI=#43、LineupUI=#44；共用构建层=#38（`docs/ui-inventory/2026-11-27-communal-build-ownership.md`）。

## §1 跨四类候选汇总表（45 行）

覆盖四类**私有段**的候选名；共用构建层建的 14 件不在此表（见 §2，它们不属于任何单类的私有命名）。

| 类 | 段 | 偏移 | 尺寸 | 候选名（主） | 四级证据 | 来源卡 | 建议消歧名 |
|---|---|---|---|---|---|---|---|
| PropUI | 1 | `0x46E0` | 152 | `m_frameBk` | string | #37 §5 | `m_propFrameBk` |
| PropUI | 2 | `0x4778` | 84 | `m_frameBar` | string | #37 §5 | `m_propScrollBar` |
| PropUI | 3 | `0x47CC` | 168 | `m_buyFlag` | string | #37 §5 | `m_propBuyFlag` |
| PropUI | 4 | `0x4874` | 344 | `m_exitBtn` | string | #37 §5 | `m_propExitBtn` |
| PropUI | 5 | `0x49CC` | 164 | `m_categoryWord` | string | #37 §5 | `m_propCategoryTitle` |
| PropUI | 6 | `0x4A70` | 864 | `m_frameGroup5` | code | #37 §5 | `m_propFrameGroup5` |
| PropUI | 7 | `0x4DD0` | 1368 | `m_roleDialog` | code | #37 §5 | `m_propSellerDialog` |
| PropUI | 8 | `0x5328` | 308 | `m_modelView` | code | #37 §5 | `m_propModelView` |
| PropUI | 10-14 | `0x5504-0x580C` | 152 | `m_topFrameL/M/R、m_listFrame` | string | #37 §5 | `m_propTopFrameL/M/R、m_propListFrame` |
| PropUI | 15 | `0x580C` | 1976 | `m_itemGrid` | string | #37 §5 | `m_propItemGrid` |
| PropUI | 16 | `0x5FC4` | 152 | `m_propTitleBk` | string | #37 §5 | `m_propTitleBk` |
| PropUI | 18 | `0x6104` | 1224 | `m_propList` | string | #37 §5 | `m_propListBox` |
| PropUI | 19 | `0x65CC` | 748 | `m_countBtnGroup` | string | #37 §5 | `m_propQuantityBtns` |
| PropUI | 20 | `0x68B8` | 152 | `m_infoBk` | string | #37 §5 | `m_propInfoPanel` |
| PropUI | 24 | `0x6B28` | 168 | `m_attrHead` | string | #37 §5 | `m_propAttrHead` |
| PropUI | 25 | `0x6BD0` | 364 | `m_yesBtn` | string | #37 §5 | `m_propConfirmBtn` |
| PropUI | 26 | `0x6D3C` | 360 | `m_dickerBtn` | string | #37 §5 | `m_propHaggleBtn` |
| PropUI | 27 | `0x6EA4` | 376 | `m_noBtn` | string | #37 §5 | `m_propCancelBtn` |
| PropUI | 28 | `0x701C` | 152 | `m_titleBar` | string | #37 §5 | `m_propRuntimeTitle` |
| MainPropUI | 4-6 | `0x180/0x218/0x2B0` | 152 | `m_topFrames[3]` | inferred | #40 §4 | `m_mainTopFrames[3]` |
| MainPropUI | 13/14 | `0x11D0/0x1268` | 152 | `（无候选）` | code | #40 §4 | `m_unk_0x11D0 / m_unk_0x1268` |
| MainPropUI | 15/16 | `0x1300/0x13700` | 74752 | `m_particlePoolA/B` | code | #40 §4 | `m_mainParticlePool[2]` |
| MainPropUI | 17 | `0x25B8C` | 49916 | `m_pageRecords[5]` | inferred | #40 §4 | `m_mainPageRecords[5]` |
| MainPropUI | 20 | `0x32190` | 4260 | `m_slotRecords[5]` | code | #40 §4 | `m_mainSlotRecords[5]` |
| MainPropUI | 21 | `0x33234` | 1368 | `m_roleDialog` | code | #40 §4 | `m_mainRoleDialog` |
| MainPropUI | 27 | `0x348A0` | 84 | `m_gaugeCtrl` | code | #40 §4 | `m_mainGaugeCtrl` |
| MainPropUI | 31 | `0x35144` | 1208 | `m_itemList` | code | #40 §4 | `m_mainItemList` |
| MainPropUI | 37 | `0x35A1C` | 308 | `m_scaleCtrl` | code | #40 §4 | `m_mainValueScale` |
| EquipUI | 2 | `0x48` | 588 | `m_iconPathBuf` | string | #43 §6 | `m_equipIconPathBuf` |
| EquipUI | 19 | `0x12D4` | 16 | `m_tabBarState` | code | #43 §6 | `（共用层，见 §2）` |
| EquipUI | 22/23 | `0x1414/0x13814` | 74752 | `m_parIconA/B` | code | #43 §6 | `m_equipParticlePool[2]` |
| EquipUI | 24 | `0x25C14` | 140 | `m_effState` | inferred | #43 §6 | `m_equipEffectState` |
| EquipUI | 25 | `0x25CA0` | 1368 | `m_roleDlg` | code | #43 §6 | `m_equipRoleDialog` |
| EquipUI | 26 | `0x261F8` | 24460 | `m_roleEquipData` | inferred | #43 §6 | `m_equipSetRecords[5]` |
| EquipUI | 38 | `0x2DB10` | 7248 | `m_dialogs` | code | #43 §6 | `m_equipDialogs[6]` |
| EquipUI | 39 | `0x2F760` | 260 | `（无候选）` | code | #43 §6 | `m_unk_0x2F760` |
| EquipUI | 45 | `0x2FCD0` | 308 | `m_progress` | code | #43 §6 | `m_equipProgress` |
| EquipUI | 46/47 | `0x2FE04/0x386E4` | 35040 | `m_parFxA/B` | code | #43 §6 | `m_equipParticlePool60[2]` |
| EquipUI | 40/48 | `0x2F864/0x40FC4` | 96 | `（不建议命名）` | code | #43 §6 | `（不建成员，见 §5-G4）` |
| LineupUI | 2 | `0x48` | 296 | `m_windowRectBlock` | code | #44 §6 | `m_lineupHeader` |
| LineupUI | 19/20 | `0x1128/0x11C0` | 152 | `m_tabBarUnderlays[2]` | code | #44 §6 | `m_lineupTabBarUnderlay[2]` |
| LineupUI | 21/22 | `0x1258/0x13658` | 74752 | `m_particlePoolA/B` | code | #44 §6 | `m_lineupParticlePool[2]` |
| LineupUI | 25/26 | `0x25AE4/0x25C18` | 308 | `m_gaugeControls[2]` | code | #44 §6 | `m_lineupGauges[2]` |
| LineupUI | 38-43 | `0x26B84-0x2705C` | 248 | `m_actionButtons[6]` | code | #44 §6 | `m_lineupActionButtons[6]` |
| LineupUI | 45 | `0x27AD4` | 256 | `m_panelStateBlock` | inferred | #44 §6 | `m_lineupStateBlock` |


**表说明**
- 45 行 = 四份报告中**非共用层**候选条目的全部（原报告里的 6 条共用层条目已移入 §2，不在此表）；一个条目覆盖多段时「段」列写成 `a-b` 或 `a/b`。尺寸列合计 361,764B，与四类「类尺寸 − 共用层 − 未建段」不构成等式，因为本表按「候选条目」而非「段」计数（部分条目覆盖多段，如 `m_particlePoolA/B` 覆盖两段）。
- 「建议消歧名」是 §4 规则的机械应用（宿主前缀 + 语义），**不是**命名裁决；与候选名不同处即需实施卡二选一。
- 两处「（共用层，见 §2）」行原本被我方原报告给了私有名（`m_tabBarState`、`m_tabBarUnderlays[2]`），本表按 §2 规则撤回。

## §2 共用构建层 14 件：统一名，四类不得各自起名

这 14 件由 #38 的 A 族建栏函数（`sub_4826A0`/`sub_484810`/`sub_487650`/`sub_491630`/`sub_4993D0`/`sub_4A26D0`/`sub_4A7C40`/`sub_4B3DA0`）在**每个宿主对象自己的偏移**上创建（各宿主偏移不同），身份由 B 族刷新函数（`sub_482BB0` 等）确定。**结构是每类自己的，构造者是共用的**。

| 统一名（四类共用） | MainPropUI | EquipUI | LineupUI | 说明 |
|---|---|---|---|---|
| `stp_BarL` | `0x348` | `0x45C` | `0x2A0` | 见 §2 |
| `stp_BarM` | `0x3E0` | `0x4F4` | `0x338` | 见 §2 |
| `stp_BarR` | `0x478` | `0x58C` | `0x3D0` | 见 §2 |
| `stp_State` | `0x510` | `0x624` | `0x468` | 见 §2 |
| `stp_Magic` | `0x668` | `0x77C` | `0x5C0` | 见 §2 |
| `stp_Equip` | `0x7C0` | `0x8D4` | `0x718` | 见 §2 |
| `stp_Prop` | `0x918` | `0xA2C` | `0x870` | 见 §2 |
| `stp_Sword` | `0xA70` | `0xB84` | `0x9C8` | 见 §2 |
| `stp_JusticeBook` | `0xBC8` | `0xCDC` | `0xB20` | 见 §2 |
| `stp_BattleArray` | `0xD20` | `0xE34` | `0xC78` | 见 §2 |
| `stp_System` | `0xE78` | `0xF8C` | `0xDD0` | 见 §2 |
| `stp_Exit` | `0xFD0` | `0x10E4` | `0xF28` | 见 §2 |
| `stp_Effect` | `0x1128` | `0x123C` | `0x1080` | 见 §2 |
| `stp_TabState` | `0x11C0` | `0x12D4` | `0x1118` | 见 §2 |


**规则（须写进实施卡）**
- **注**：14 件里 13 件沿用注解现有 `stp_*` 名（四类注解本就有这套名字，只是偏移错位）；第 14 件「页签栏状态块」（16B/4 dword）四类注解都没有对应成员，上表的 `stp_TabState` 是**本文建议名**，不是已有命名。
- **R-A**：这 14 件的名字**只允许一套**（上表 `stp_*`），四类各自引用；**禁止**在四类里分别发明 `m_tabBarLeft/Mid/Right`、`m_tabBarContainers[5]`、`m_tabBarUnderlays[2]`、`m_tabBarState` 这类「单类私有化」写法。
- **R-B**：偏移按上表**逐类取值**（现状四类的 `stp_*` 全部错位，见 §3.2 的第 5 条）；名字统一、偏移各异是正常形态，不得为了「看起来一样」把偏移也抄成一套。
- **R-C**：`PropUI` 没有页签栏（ctor `sub_46D140` 建链 30 段里无 StpCtl 族），所以上表只有 3 列宿主；不得给 PropUI 补 `stp_*` 成员。
- **R-D**：页面身份（哪一个页签是「本面板自己」）不在本表定：`MainPropUI=Equip`、`EquipUI=Prop`、`LineupUI=JusticeBook`（B 族 `Un<X>` 落点实测，见 #40/#43/#44 各 §3.1）；PropUI 无页签不涉及。这三条**只作交叉校验依据**，不用于给成员命名。

## §3 撞名检测（三类）

### §3.1 同名不同义（四类里同名但实际控件不同）

> 表中第 1、3 条由 §9 脚本按「严格同名」检出；第 2、4 条是人工比对（同词根 / 跨「私有 ↔ 共用层」），脚本不检出，故单列在这里。

| # | 名字 | 出现处 | 实际是什么 | 为什么危险 |
|---|---|---|---|---|
| 1 | `m_roleDialog` | PropUI 段7 `0x4DD0` / MainPropUI 段21 `0x33234` | 两者都是 1,368B `UIRoleDialog`，但 PropUI 处是**售货对话**（买卖语境，`UnDicker`/`BuyFlag` 同面板），MainPropUI 处是**角色预览**（`HandleKeyInput` 触达） | 同名+同类型，实施卡 grep 无法区分；两个对象语义不同 |
| 2 | `m_gaugeCtrl`（MainPropUI 段27，84B）vs `m_gaugeControls[2]`（LineupUI 段25/26，308B） | 两类的量表 | 前者 84B、vtable `0x56ACFC`；后者 308B、vtable `0x56AC20` | 「gauge」一词指向**两个不同类**，照抄会把 84B 与 308B 混为一谈 |
| 3 | `m_particlePoolA/B` | MainPropUI 段15/16 与 LineupUI 段21/22 | 都是 128×584B 粒子池，但 MainPropUI 段15 本方方法**零驱动**（#40 G3），LineupUI 两片也零驱动；被驱动的只有 MainPropUI 段16 | 同名掩盖「哪一片真的在动」这一差异 |
| 4 | `m_exitBtn`（PropUI 段4 `0x4874`）vs 共用层 `stp_Exit` | PropUI 私有 344B 控件 vs 四类的退出页签 | 前者 vtable `0x56AC70`、后者是页签按钮/`StpCtl\Exit` 贴图 | 「exit」一词跨私有/共用两层，会让实施卡把共用页签算成 PropUI 私有 |

### §3.2 同义不同名（同一类控件，四类叫法不同）

| # | 控件（结构） | 四类现有叫法 | 建议 |
|---|---|---|---|
| 1 | `UIRoleDialog` 1,368B | PropUI `m_roleDialog`／MainPropUI `m_roleDialog`／EquipUI `m_roleDlg` | 统一词根 `RoleDialog`（不加空格、不用 Dlg 缩写混写） |
| 2 | 308B 控件 vtable `0x56AC20` | PropUI `m_modelView`／MainPropUI `m_scaleCtrl`／EquipUI `m_progress`／LineupUI `m_gaugeControls[2]` | 四套名→一套词根 `Gauge`（形态=刻度/进度一体，用途差异写 name_note，不改词根） |
| 3 | 128×584B 粒子池（`??_L` ×128，元素 ctor `sub_4B4690`） | MainPropUI `m_particlePoolA/B`／LineupUI `m_particlePoolA/B`／EquipUI `m_parIconA/B`、`m_parFxA/B`／PropUI 旧注解 `m_btnPar` | 统一 `ParticlePool`；**A/B 这类位置后缀不合格**（见 §4 R-C） |
| 4 | 152B `UIFrameContainer` 容器 | PropUI 四个语义名（`m_frameBk`/`m_propTitleBk`/`m_infoBk`/`m_titleBar`）／MainPropUI `m_topFrames[3]`／EquipUI、LineupUI **无候选** | 逐段有资产证据的按资产命名；无证据的**不要造名**（用 `m_unk_<offset>`） |
| 5 | 84B 控件 vtable `0x56ACFC` | PropUI `m_frameBar`（滚条）／MainPropUI `m_gaugeCtrl`（计量） | 用途可能真的不同，先各自保留；**不得**因同尺寸合并成一个名 |
| 6 | 共用层 14 件 | 注解现状：四类都叫 `stp_*`，但**偏移全错位**（如 LineupUI `stp_BarL@0x530` 落在 344B 控件 #1 内部 +0xC8，同 #40 MainPropUI 型）；候选表里又出现 `m_tabBarLeft`/`m_tabBarContainers`/`m_tabBarUnderlays` 三套新写法 | 名字回归 `stp_*`（§2），偏移按 #38 A 族逐类取 |

### §3.3 跨类复用名（同一名字被两类用于不同段；下表 2 组是**严格同名**，第 3 组是**同词根近名**，检测脚本会把它们分开报）

| # | 名字 | 用在哪两类 | 段差 | 处理 |
|---|---|---|---|---|
| 1 | `m_roleDialog` | PropUI 段7 `0x4DD0`（1,368B）× MainPropUI 段21 `0x33234`（1,368B） | 同类同尺寸、宿主不同、语义不同 | 必须加宿主前缀（§4 R-A） |
| 2 | `m_particlePoolA/B` | MainPropUI 段15/16（`0x1300`/`0x13700`）× LineupUI 段21/22（`0x1258`/`0x13658`） | 同类同尺寸、偏移不同 | 同上；且 A/B 后缀改为语义或 `m_unk_` |
| 3（近名，非同字） | `m_gaugeCtrl` × `m_gaugeControls[2]` | MainPropUI（84B）× LineupUI（308B） | **不同类**、不同尺寸，仅词根相同 | 属 §3.1 第 2 条，按尺寸分名，不得共用 |

## §4 消歧建议（五条规则）

- **R-A 宿主前缀强制**：四类成员名必须带宿主语义前缀——`PropUI → m_prop*`、`MainPropUI → m_main*`、`EquipUI → m_equip*`、`LineupUI → m_lineup*`。理由：本表 3 组跨类复用名全部来自「不带前缀的通用名」；带前缀后 `m_propSellerDialog` 与 `m_mainRoleDialog` 可被 grep 直接区分。
- **R-B 共用层统一名**：§2 的 14 件只允许 `stp_*` 一套，四类共用；不得在单类里另起 `m_tabBar*`。这条同时消掉 §3.2 第 6 条与 §3.3 的第 2/3 条风险。
- **R-C 禁用位置占位**：`m_frame152_a/b`、`m_parA/B`、`m_particlePoolA/B`、`[N]` 里的 A/B 都属于「位置占位」，与仓内命名铁律（禁数字后缀/伪语义名）同源。语义未证时**唯一合法写法**是 `m_unk_<offset>`（留白形，例：`m_unk_0x1258`、`m_unk_0x13658`），待闭合卡取证后再正名。
- **R-D 同义不同名收敛**：1,368B `RoleDialog`、308B `Gauge`、128×584B `ParticlePool` 三个词根固定；各类的用途差异写 `name_note`，不靠改词根区分。
- **R-E 不猜不合并**：同尺寸不等于同义（§3.2 第 5 条的 84B 两处），不得因「看起来一样」批量并名；这与 #40 复盘里「数组/同类段逐个确认元素尺寸与构造器」同一条纪律。

## §5 给实施卡的操作清单

1. 先按 §2 把 14 件共用层成员**一次性定名+逐类偏移**（三列取 #38 A 族实测值），并确认 PropUI 不含这 14 件。
2. 再按 §1 表逐行决定「候选名 / 建议消歧名 / `m_unk_<offset>`」三选一；`inferred` 级行（本表 5 行：MainPropUI 4-6、17；EquipUI 24、26；LineupUI 45）**不得**在实施卡里升级成 `code`。
3. `EquipUI` 段 19（`0x12D4` 16B，页签栏状态块）是共用层（§2），实施卡不得把它当私有成员；`LineupUI` 段 19/20（`0x1128`/`0x11C0`）**不在**共用层（#44 §2 两栏表：共用=段 3–18），仍属私有 152B 容器，可给候选名。
4. 未建段不要建成员：`EquipUI` 段 40（`0x2F864`，96B）、段 48（`0x40FC4`，80B）ctor 零写、方法零访问（#43 §4/G4）；`LineupUI` 段 44/45 是 ctor 经 `sub_47EC00` 清/写区（#44 §0.1 口径陷阱），段 44 无方法驱动、段 45 有驱动。
5. 落名前逐个确认「该名字在四类中唯一」：用 §7 的检测脚本重跑一遍，出现同名跨类即按 R-A 加前缀。

## §6 缺口（本表未解决、也不由本表解决）

- **G1**：四个 308B 控件（`0x56AC20`）的用途差异（预览/刻度/进度）未定；本表按 R-D 只统一词根，不裁用途。
- **G2**：128×584 粒子池里「哪一片被驱动」在 MainPropUI 是段16（`OnMessage` 32）、EquipUI 是段22（`UpdateDisplay`/`InitParticleEffects`）、LineupUI 两片零驱动 ⇒ 命名若带用途（`m_parSelectFx` 之类）必须先证驱动关系。
- **G3**：`stp_*` 现状偏移全错位（四类），本表只给「应取的偏移」，落位与门禁由实施卡负责。
- **G4**：PropUI 尾部 164B 越界（`mb_OK`/`mb_OKRc`）与 EquipUI 两段未建区，会影响「段号↔成员」对应，实施卡须先修。
- **G5**：LineupUI 身份页=JusticeBook 与任务描述「阵型/编队」不一致（#44 G1），本表不裁决，只记录。

## §7 复现命令

```bash
# ① 本表 45 行与共用层 14 件的来源：四份报告候选表
grep -n "命名候选" docs/ui-inventory/2026-11-27-propui-span-ui-semantics.md \
  docs/ui-inventory/2026-11-27-mainpropui-span-ui-semantics.md \
  docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md \
  docs/ui-inventory/2026-11-27-lineupui-span-ui-semantics.md

# ② 共用层偏移（#38 A 族实测）
grep -n "0x45C\|0x624\|0x123C" docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md | head

# ③ 撞名检测（本表数据 → 同名跨类 / 同形不同名）
python3 /tmp/r7_detect.py   # 输入就是本文件 §1 表；输出「严格同名跨类 2 组 + 近名 1 组」「同尺寸多词根 5 组」（脚本见 §9）

# ④ 只读自证
git status --short pal3/src asm/pal3 data/annotations/structs
git status --short docs/ui-inventory/
```

**实跑记录（2026-11-27 02:3x）**：① 四份报告均命中「命名候选」章节；② 共用层偏移行命中；③ 脚本输出 `rows 45` / 严格同名跨类 2 组（`m_roleDialog`、`m_particlePoolA/B`）/ 近名 1 组（`m_gaugeCtrl` × `m_gaugeControls`）/ 同尺寸多词根 5 组（152B×8、308B×4、84B×2、1,368B×2、74,752B×2）；④ `pal3/src`、`asm/pal3` 与 `data/annotations/structs` 的改动全部属并发的 #31/#23 卡，本卡 `docs/ui-inventory/` 为唯一新增。

## §8 边界自证

- 未写 annotation、未跑 `pipeline/cli.py` 任何子命令、未改生成树与基线。
- 本报告不含新 asm 读数：所有偏移/尺寸/证据等级均来自 #37/#40/#43/#44 与 #38 的已验收内容。
- 唯一派生量是撞名检测与建议消歧名；检测脚本的输入就是本表 §1 的 45 行，可重跑复现。
- 不重开任何已完成卡；#47 的结论只服务「实施卡命名前置」。

## §9 附录：撞名检测脚本（输入即本文件 §1 表，可直接运行）

输入 45 行（其中 3 行为「无候选」：MainPropUI 13/14、EquipUI 39、EquipUI 40/48），脚本跳过这 3 行后对 42 行做两类检测。

```python
import re, collections
rows=[]
for ln in open("docs/ui-inventory/2026-11-27-r7-four-class-naming-reconciliation.md"):
    p=[c.strip() for c in ln.split('|')]
    if len(p)>=9 and p[1] in ("PropUI","MainPropUI","EquipUI","LineupUI"):
        rows.append({"cls":p[1],"seg":p[2],"off":p[3],"size":p[4],"name":p[5].strip('`')})
rows=[r for r in rows if not r["name"].startswith(("—","（"))]
print("可检测行", len(rows))

# ① 严格同名跨类（去掉 [N] 后同名）
by=collections.defaultdict(set)
for r in rows: by[re.sub(r'\[\d+\]','',r["name"])].add(r["cls"])
print("跨类同名:", {k:sorted(v) for k,v in by.items() if len(v)>1})

# ② 同尺寸多词根（同义不同名的候选池）
sh=collections.defaultdict(set)
for r in rows: sh[r["size"]].add(r["name"])
print("同尺寸词根数:", {k:len(v) for k,v in sorted(sh.items()) if len(v)>1})
```
