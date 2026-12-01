# LineupUI 九个 StpCtl 页签的界面用途核验（#104，供 #83 引用）

> 生成器：`docs/ui-inventory/2026-11-27-lineup-tabs-ui-gen.py`（脚本自己写本文件，跑两遍 byte 相同）。
> 数据源：`original/PAL3.exe.asm`（建栏 `sub_4826A0` / 消息 1001 `sub_480600` / 页切换 `sub_4A5010` / 主框架工厂 `sub_4A4220`）+ `asm/pal3/ida_structs.json`（vtable→类名、类尺寸）。
> 本文只做界面用途核验与证据登记：**不改任何注解、不裁决归属**；命名表态见 §5。

## §0 口径与等级

| 口径项 | 定义 | 本报告取法 |
|---|---|---|
| 页签识别 | 建栏函数里「`lea e?x,[esi+Xh]` + `ds:off_56B8xx`（`StpCtl\<名>`）+ `push offset byte_A00xxx`」三元组 | 按出现顺序归并：新串覆盖串、新 `lea`（限九个页签偏移）覆盖偏移，遇令牌即登记；`lea` 可能用不同寄存器，故不限 ecx |
| 令牌→页号 | 消息 1001 分支 `jpt_480750` 原始 8 项跳表；每例取 `call sub_4A5010` 前一条 `push <page>` | 直接读表不信注释；`push edi` 按入口 `mov edi,3` 取 3；`0xA00110` 走单独的 `loc_48088E`；`def_480750` 判 default（不切页） |
| 页号→可见面板 | 页切换 `sub_4A5010` 的 `jpt_4A5026` 11 项，**表内序号即页号**；每例对 self 与七个 `[frame+2AFxxh]` 发 msg1000 | 逐例扫 `push 0/push 1/push 3E8h` 三元组；遇 `jmp loc_` 越界续读（最多 3 跳，page6 的激活就在跳转目标里） |
| 槽→类 | 工厂 `sub_4A4220` 的 `push <Size>h` + `call <ctor>` 与紧随的 `mov [esi+2AFxxh],eax` 配对；类名由 ctor 写的 vtable 回查注解 | ctor 的 vtable 只认严格形 `mov dword ptr [esi], offset off_56xxxx`（函数体内其它 `off_` 是字符串表，会误抓）；回查用 `vtables[0].addr` |

等级：**A**＝asm 直读且两源互证（串指针 + 调用点/写点）；**A-**＝asm 直读单点；**B**＝注解/上游报告转述；**推断**＝由界面语义推得，不作为命名依据。

## §1 九个页签逐行

`page` 列是**主框架页号**（`sub_4A5010` 的参数，全局导航枚举，不是本类私有）；「可见对象」列是该页被激活的面板槽位与类。

| # | 页签偏移 | 资产串（建栏行） | 令牌 | 消息1001 例（行） | page | 该页被激活的面板（槽=类/尺寸/vt） | 同页显隐集合（✅激活 / ✗隐藏，逐槽列类） | 门控 | 等级 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x468` | `UI\GameMainUI\Communal\StpCtl\State`（L192932） | `0xA00102` | loc_480757(L190038) | 0 | 主框架自身（`[esi]`） | ✅主框架自身；✗StateUI；✗RenderTarget；✗MainPropUI；✗EquipUI；✗SwordUI；✗LineupUI；·UITitle_JDHY | — | A |
| 2 | `0x870` | `UI\GameMainUI\Communal\StpCtl\Prop`（L192961） | `0xA00105` | loc_4807DC(L190092) | 1 | `+2AFC4h` = EquipUI（sub_498820，266,260B，vt `0x56E170`） | ✗主框架自身；✗StateUI；✗RenderTarget；✗MainPropUI；✅EquipUI；✗SwordUI；✗LineupUI；·UITitle_JDHY | — | A |
| 3 | `0x718` | `UI\GameMainUI\Communal\StpCtl\Equip`（L192989） | `0xA00104` | loc_4807AF(L190074) | 2 | `+2AFC0h` = MainPropUI（sub_4909F0，219,984B，vt `0x56D618`） | ✗主框架自身；✗StateUI；✗RenderTarget；✅MainPropUI；✗EquipUI；✗SwordUI；✗LineupUI；·UITitle_JDHY | — | A |
| 4 | `0x5c0` | `UI\GameMainUI\Communal\StpCtl\Magic`（L193015） | `0xA00103` | loc_480783(L190056) | 3 | `+2AFBCh` = RenderTarget（sub_4867F0，353,840B，vt `0x56C590`） | ✗主框架自身；✗StateUI；✅RenderTarget；✗MainPropUI；✗EquipUI；✗SwordUI；✗LineupUI；·UITitle_JDHY | — | A |
| 5 | `0xc78` | `UI\GameMainUI\Communal\StpCtl\Battle_Array`（L193042） | `0xA00108` | loc_480835(L190128) | 4 | `+2AFB8h` = StateUI（sub_482ED0，171,244B，vt `0x56BA30`） | ✗主框架自身；✅StateUI；✗RenderTarget；✗MainPropUI；✗EquipUI；✗SwordUI；✗LineupUI；✗UITitle_JDHY | — | A |
| 6 | `0x9c8` | `UI\GameMainUI\Communal\StpCtl\Sword`（L193069） | `0xA00106` | loc_480808(L190110) | 5 | `+2AFC8h` = SwordUI（sub_4A6F10，402,824B，vt `0x56F29C`） | ✗主框架自身；✗StateUI；✗RenderTarget；✗MainPropUI；✗EquipUI；✅SwordUI；✗LineupUI；·UITitle_JDHY | `byte_DE5F92` | A |
| 7 | `0xb20` | `UI\GameMainUI\Communal\StpCtl\JusticeBook`（L193117） | `0xA00107` | def_480750(L191153) | — | （无面板被激活） | 点该页签不调 `sub_4A5010`（落 `def_480750`），主框架各槽状态不变 | — | A |
| 8 | `0xf28` | `UI\GameMainUI\Communal\StpCtl\Exit`（L193139） | `0xA00110` | loc_48088E(L190163) | 9 | （无面板被激活） | ✗主框架自身；✗StateUI；✗RenderTarget；✗MainPropUI；✗EquipUI；✗SwordUI；✗LineupUI；✗UITitle_JDHY | — | A |
| 9 | `0xdd0` | `UI\GameMainUI\Communal\StpCtl\System`（L193158） | `0xA00109` | loc_480862(L190146) | 7 | `+2AFD0h` = UITitle_JDHY（sub_4B01D0，290,488B，vt `0x56F33C`） | ✗主框架自身；✗StateUI；✗RenderTarget；✗MainPropUI；✗EquipUI；✗SwordUI；✗LineupUI；✅UITitle_JDHY | — | A |

读法（三句话）：

1. **九页签 = 九个全局页跳转**。玩家在编队界面点页签 → OnMessage 消息 1001 收到该页签令牌 → `sub_4A5010(page)` 让主框架隐藏全部子面板、只激活一页。
2. **页签栏本身不随页切换消失**：它是本类 ctor/建栏函数建的（`0x468…0xF28`），切页只动主框架的面板槽。
3. **JusticeBook 例外**：它的令牌 `0xA00107` 在跳表里命中 `def_480750`（8 例不含 10486023），即点它**不切主框架页**，走另一条开窗路径（本卡只登记，不追）。

4. **「切页时显示的控件集合」= 上表「同页显隐集合」列**：七个面板槽 + 主框架自身逐槽给出 ✅激活 / ✗隐藏，明细见 §1.2 矩阵。再往里（面板类内部的页与控件）按各类自己的报告读（EquipUI/MainPropUI 见 #37/#40、LineupUI 见 #81、SwordUI 见 #70/#72、UITitle_JDHY 见 #17），本卡不重复展开。

### §1.1 为什么第十个成员 `0x1080`（Effect）不在上表

`0x1080` 不是按钮式页签：建栏函数里它是 `lea ebx,[esi+1080h]`（L193097）+ `call dword ptr [edx+10h]`（槽 4）+ `sub_4426B0` 直接挂串 `UI\GameMainUI\Communal\StpCtl\Effec`（L193109），**没有令牌、也没有消息 1001 分支**，因此不产生页切换。它在 #83 里是 152B 的 `UIFrameContainer`，与九个 344B 页签不同族。

### §1.2 页 × 槽 显隐矩阵（11 页，逐槽 ✅/—）

列＝主框架自身与七个面板槽；行＝`sub_4A5010` 的 11 个页号。✅ = 对该窗口发 msg 1000 且 wParam=1（激活显示）；— = wParam=0（隐藏并释放）；`·` = **该页根本没对这一槽发消息**（保持进入本页前的原状，不要读成「显示」）。

| page | 主框架自身 `[esi]` | `+2AFB8h` StateUI | `+2AFBCh` RenderTarget | `+2AFC0h` MainPropUI | `+2AFC4h` EquipUI | `+2AFC8h` SwordUI | `+2AFCCh` LineupUI | `+2AFD0h` UITitle_JDHY | 门控 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | ✅ | — | — | — | — | — | — | · | — |
| 1 | — | — | — | — | ✅ | — | — | · | — |
| 2 | — | — | — | ✅ | — | — | — | · | — |
| 3 | — | — | ✅ | — | — | — | — | · | — |
| 4 | — | ✅ | — | — | — | — | — | — | — |
| 5 | — | — | — | — | — | ✅ | — | · | `byte_DE5F92` |
| 6 | — | — | — | — | — | — | ✅ | · | `byte_DE5F93` |
| 7 | — | — | — | — | — | — | — | ✅ | — |
| 8 | — | — | — | — | — | — | — | — | — |
| 9 | — | — | — | — | — | — | — | — | — |
| 10 | · | · | · | · | · | · | · | · | — |

## §2 主框架七个面板槽 ↔ 注解类（槽位表）

| 槽 | 注解类 | 分配尺寸（工厂行） | ctor | ctor 写的 vtable（行） | 注解 binary_size | 尺寸一致 |
|---|---|---|---|---|---|---|
| `+0x2AFB8h` | StateUI | 171,244B（L240476） | `sub_482ED0` | `0x56BA30`（L193688） | 162,000B | ✗ 差 +9244 |
| `+0x2AFBCh` | RenderTarget | 353,840B（L240494） | `sub_4867F0` | `0x56C590`（L198761） | 200B | ✗ 差 +353640 |
| `+0x2AFC0h` | MainPropUI | 219,984B（L240512） | `sub_4909F0` | `0x56D618`（L212813） | 219,984B | ✓ |
| `+0x2AFC4h` | EquipUI | 266,260B（L240530） | `sub_498820` | `0x56E170`（L223865） | 266,260B | ✓ |
| `+0x2AFC8h` | SwordUI | 402,824B（L240548） | `sub_4A6F10` | `0x56F29C`（L245101） | 402,824B | ✓ |
| `+0x2AFCCh` | LineupUI | 162,772B（L240566） | `sub_47E5C0` | `0x56B90C`（L187243） | 162,772B | ✓ |
| `+0x2AFD0h` | UITitle_JDHY | 290,488B（L240584） | `sub_4B01D0` | `0x56F33C`（L257407） | 290,488B | ✓ |

> 槽位顺序 ≠ 页号顺序，也 ≠ 类名字母序：页号是游戏自己的导航编号，必须逐例读跳表。

> **配对口径（易错点）**：工厂里 `mov [esi+2AFxxh], eax` 落在**下一个** `push <Size>h` 之后，所以这条 store 保存的是**上一个** ctor 的返回值。本表的配对是按「`call <ctor>` → 其后首条 `mov [esi+2AFxxh], eax`」取的，不是按相邻的 `push` 取。独立复算：`sub_482ED0` 唯一 vt 写点 L193688=`0x56BA30`、`sub_4867F0` L198761=`0x56C590`、`sub_4909F0` L212813=`0x56D618`、`sub_498820` L223865=`0x56E170`、`sub_4A6F10` L245101=`0x56F29C`、`sub_47E5C0` L187243=`0x56B90C`、`sub_4B01D0` L257407=`0x56F33C`（按 `proc near`…`endp` 边界归属函数体，与工厂槽位一一闭合）。

## §3 页号全表（11 例，含本类不用的 4 例）

| page | case 标签 | 被激活（✅） | 被隐藏（—） | 未触碰（·） | 门控 | 说明 |
|---|---|---|---|---|---|
| 0 | `loc_4A502D` | self | `+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI | `+2AFD0h` UITitle_JDHY | — | **本类页签：State(`0xA00102`)** |
| 1 | `loc_4A5210` | `+2AFC4h` EquipUI | self；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI | `+2AFD0h` UITitle_JDHY | — | **本类页签：Prop(`0xA00105`)** |
| 2 | `loc_4A5175` | `+2AFC0h` MainPropUI | self；`+2AFBCh` RenderTarget；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI | `+2AFD0h` UITitle_JDHY | — | **本类页签：Equip(`0xA00104`)** |
| 3 | `loc_4A50DA` | `+2AFBCh` RenderTarget | self；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI | `+2AFD0h` UITitle_JDHY | — | **本类页签：Magic(`0xA00103`)** |
| 4 | `loc_4A5401` | `+2AFB8h` StateUI | self；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFCCh` LineupUI；`+2AFD0h` UITitle_JDHY | （无） | — | **本类页签：Battle_Array(`0xA00108`)** |
| 5 | `loc_4A52AB` | `+2AFC8h` SwordUI | self；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI | `+2AFD0h` UITitle_JDHY | `byte_DE5F92` | **本类页签：Sword(`0xA00106`)** |
| 6 | `loc_4A5353` | `+2AFCCh` LineupUI | self；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI | `+2AFD0h` UITitle_JDHY | `byte_DE5F93` | 本类不用（其它宿主类用它） |
| 7 | `loc_4A54C1` | `+2AFD0h` UITitle_JDHY | self；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI | （无） | — | **本类页签：System(`0xA00109`)** |
| 8 | `loc_4A5581` | （无） | self；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI；`+2AFD0h` UITitle_JDHY | （无） | — | 本类不用（其它宿主类用它） |
| 9 | `loc_4A5641` | （无） | self；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFB8h` StateUI；`+2AFCCh` LineupUI；`+2AFD0h` UITitle_JDHY | （无） | — | **本类页签：Exit(`0xA00110`)** |
| 10 | `loc_4A5724` | （无） | （无） | self；`+2AFB8h` StateUI；`+2AFBCh` RenderTarget；`+2AFC0h` MainPropUI；`+2AFC4h` EquipUI；`+2AFC8h` SwordUI；`+2AFCCh` LineupUI；`+2AFD0h` UITitle_JDHY | — | 本类不用（其它宿主类用它） |

> `page 0` 只激活主框架自身（七个面板全隐藏）——即「回到主界面/角色状态总览，无子面板」。
> `page 6` 被 `byte_DE5F93`（侠客行解锁位）门控，激活的是**编队界面自身**（`+2AFCCh` = LineupUI）；本类页签不产生 page 6，它是其它宿主（如侠客行界面）返回编队时用的页。
> `page 5`（Sword 页签）被 `byte_DE5F92` 门控：该位为假时停在原页、不显示 `SwordUI`（剑界面未解锁）；`page 6` 同理受 `byte_DE5F93` 门控。
> `page 9` 隐藏全部（含主框架自身）并复位 `[2AFD9h]`/`byte_5CEFA9`，即**退出主界面**。

## §4 面板类的界面语义线索（自动抽取，供核名参考）

只列被本类页签激活的类；串取自该类 vtable 中 Render/OnMessage 槽的函数体（`; "…"` 注释），**不是**命名结论。

| 类 | 槽函数 | 体内资产串（首条） | asm 行 |
|---|---|---|---|
| EquipUI | OnMessage `sub_4A0370` | `UI\GameMainUI\Communal\Resume_word.tga` | L226565 |
| EquipUI | OnMessage `sub_4A0370` | `UI\GameMainUI\Communal\Treasure_word.tga` | L226605 |
| MainPropUI | OnMessage `sub_4974A0` | `UI\GameMainUI\Communal\wq_word.tga` | L215104 |
| MainPropUI | OnMessage `sub_4974A0` | `UI\GameMainUI\Communal\Equip_word.tga` | L215120 |
| RenderTarget | ValidateDevice `sub_48EF80` | `UI\GameMainUI\Magic\Skill_Grid.tga` | L203401 |
| RenderTarget | ValidateDevice `sub_48EF80` | `UI\GameMainUI\Magic\Magic_Grid.tga` | L203501 |
| RenderTarget | OnRender `sub_48F3A0` | `UI\GameMainUI\Magic\Skill_Grid.tga` | L203401 |
| RenderTarget | OnRender `sub_48F3A0` | `UI\GameMainUI\Magic\Magic_Grid.tga` | L203501 |
| SwordUI | Update `sub_4AD540` | `UI\GameMainUI\Sword\Sword_Shui.tga` | L249420 |
| SwordUI | Update `sub_4AD540` | `UI\GameMainUI\Sword\Sword_Huo.tga` | L249454 |
| SwordUI | OnMessage `sub_4ADC30` | `UI\GameMainUI\Sword\Sword_Shui.tga` | L251606 |
| SwordUI | OnMessage `sub_4ADC30` | `UI\GameMainUI\Sword\Sword_Huo.tga` | L251636 |
| UITitle_JDHY | Update `sub_4B3100` | `UI\GameMainUI\System\jt.tga` | L260674 |
| UITitle_JDHY | Update `sub_4B3100` | `UI\GameMainUI\System\jtdk.tga` | L260680 |
| UITitle_JDHY | OnMessage `sub_4B3470` | `UI\GameMainUI\System\jt.tga` | L260062 |
| UITitle_JDHY | OnMessage `sub_4B3470` | `UI\GameMainUI\System\jtdk.tga` | L260072 |

### §4.1 页签名 ↔ 激活类的资产语义一致性（机械判定）

判定规则：页签资产串名（`StpCtl\<名>`）的英文词元出现在该类**类专属**资产串里 ⇒ 一致；类专属串取不到 ⇒ 证不出；取到但与页签名不搭 ⇒ 记为交叉（只登记，命名交 #97/#83）。

| 页签 | page | 激活类（注解名） | 该类类专属资产串（首两条） | 判定 |
|---|---|---|---|---|
| Prop | 1 | EquipUI | `UI\GameMainUI\Communal\Resume_word.tga`；`UI\GameMainUI\Communal\Treasure_word.tga` | **交叉**（页签名不出现在该类资产里） |
| Equip | 2 | MainPropUI | `UI\GameMainUI\Communal\wq_word.tga`；`UI\GameMainUI\Communal\Equip_word.tga` | 一致 |
| Magic | 3 | RenderTarget | `UI\GameMainUI\Magic\Skill_Grid.tga`；`UI\GameMainUI\Magic\Magic_Grid.tga` | 一致 |
| Battle_Array | 4 | StateUI | — | 证不出（该类槽体及其被调函数无类专属资产串） |
| Sword | 5 | SwordUI | `UI\GameMainUI\Sword\Sword_Shui.tga`；`UI\GameMainUI\Sword\Sword_Huo.tga` | 一致 |
| System | 7 | UITitle_JDHY | `UI\GameMainUI\System\jt.tga`；`UI\GameMainUI\System\jtdk.tga` | 一致 |

> 交叉项的含义：**页签开的是哪一类**是 asm 直读（A 级），「类叫什么」是注解现状。两者不一致时只说明注解名与页签语义脱钩，本文不改名、不下归属结论。

### §4.2 登记项：两个注解类名与页签语义疑似互换（不裁决）

- 注解类 **EquipUI**（槽 `2AFC4`，266,260B）由 **Prop 页签**（page 1）打开，类专属资产串是 `UI\GameMainUI\Communal\Resume_word.tga`、`UI\GameMainUI\Communal\Treasure_word.tga`。
- 注解类 **MainPropUI**（槽 `2AFC0`，219,984B）由 **Equip 页签**（page 2）打开，类专属资产串是 `UI\GameMainUI\Communal\wq_word.tga`、`UI\GameMainUI\Communal\Equip_word.tga`。

> 上两条合起来读：带 `Equip_word`/`wq_word`（武器、装备）资产的类是注解 `MainPropUI`（219,984B），带 `Resume_word`/`Treasure_word`（存档、宝物）资产的类是注解 `EquipUI`（266,260B）。页签语义与类名的对应关系存在错位**迹象**，但类名归属要以 ctor/vtable/成员证据另行裁决（本卡只读，不动命名）。

## §5 与 #83 四条命名冲突的表态

| # | 冲突 | 表态 | 依据（可复跑） |
|---|---|---|---|
| 1 | `0xB20`：`stp_TaskBook`（旧语料名）vs `stp_Justice` | **内容同意 `Justice`，形式反对逐件命名** | 资产串 `…\StpCtl\JusticeBook`（L193117）、令牌 `0xA00107`（L193123）、B1 刷新函数按 `byte_DE5F93` 在 `NoJusticeBook.tga`/`UnJusticeBook.tga` 间切换（`sub_482BB0` L193230）；`TaskBook` 在 asm 侧零命中。但该页签属**共用层**（8 组建栏/刷新函数跨类共用），按 #47 R-B 本类只应留整块与偏移，不应逐个起 `stp_*` 名 |
| 2 | `0xDD0`：`m_TimeMoney`（旧语料名）vs `stp_System` | **同意 `System`，反对 `m_TimeMoney`** | 资产串 `…\StpCtl\System`（L193158）+ 令牌 `0xA00109` → page 7 → 激活 `UITitle_JDHY`（290,488B）；`0xDD0` 在 LineupUI 全部方法里只有 5 次访问（全在 ctor/dtor/建栏/刷新），**没有任何时间/金钱显示逻辑**，`TimeMoney` 无界面证据 |
| 3 | 九个页签是否该由 LineupUI 命名 | **反对本类命名，同意用途结论** | 见 §5.1 直证：同一套九个令牌（`0xA00102..0xA00110`）在 **8** 个宿主的建栏函数里各出现一次，串实体也是每宿主一份，页签偏移随宿主平移（本类 `0x468` 起，另有 `0x500` 起、`0x510` 起、`0x624` 起、`0xCAECh` 起、`0x5E98h` 起…）⇒ 建栏代码按宿主复制、语义属共用层；命名应在共用层统一一套，本类留整块 + 偏移 |
| 4 | 344B 元素类型：`unsigned char[344]` vs `UIPushButton` | **同意 `unsigned char[344]`，反对 `UIPushButton`** | 页签元素 ctor `sub_43A770` 写 vtable `0x56AC70`（注解库无类登记该表）；`UIPushButton` 248B/表 `0x56AD88`、`UIButton` 344B/表 `0x56AD64` ⇒ 尺寸与表都不同族，不能套 |

### §5.1 跨宿主重复建栏实测（支撑第 3 条表态）

扫描全文所有 `push offset byte_A00102..A00110`（九个页签令牌），取所在函数与最近的 `lea e?x,[esi+Xh]`：

| 宿主函数 | 令牌 | 页签偏移 | 资产串指针 | asm 行 |
|---|---|---|---|---|
| `sub_4826A0` | `0xA00102` | `+0x468h` | `off_56B8DC` | L192938 |
| `sub_4826A0` | `0xA00105` | `+0x870h` | `off_56B8E8` | L192966 |
| `sub_4826A0` | `0xA00104` | `+0x718h` | `off_56B8E4` | L192994 |
| `sub_4826A0` | `0xA00103` | `+0x5C0h` | `off_56B8E0` | L193021 |
| `sub_4826A0` | `0xA00108` | `+0xC78h` | `off_56B8F4` | L193048 |
| `sub_4826A0` | `0xA00106` | `+0x9C8h` | `off_56B8EC` | L193075 |
| `sub_4826A0` | `0xA00107` | `+0xB20h` | `off_56B8F0` | L193123 |
| `sub_4826A0` | `0xA00110` | `+0xF28h` | `off_56B8FC` | L193146 |
| `sub_4826A0` | `0xA00109` | `+0xDD0h` | `off_56B8F8` | L193163 |
| `sub_484810` | `0xA00102` | `+0x500h` | `off_56B944` | L195602 |
| `sub_484810` | `0xA00105` | `+0x908h` | `off_56B950` | L195630 |
| `sub_484810` | `0xA00104` | `+0x7B0h` | `off_56B94C` | L195658 |
| `sub_484810` | `0xA00103` | `+0x658h` | `off_56B948` | L195685 |
| `sub_484810` | `0xA00108` | `+0xD10h` | `off_56B95C` | L195733 |
| `sub_484810` | `0xA00106` | `+0xA60h` | `off_56B954` | L195760 |
| `sub_484810` | `0xA00107` | `+0xBB8h` | `off_56B958` | L195787 |
| `sub_484810` | `0xA00110` | `+0xFC0h` | `off_56B964` | L195810 |
| `sub_484810` | `0xA00109` | `+0xE68h` | `off_56B960` | L195827 |
| `sub_487650` | `0xA00102` | `+0xCAECh` | `off_56BA7C` | L199477 |
| `sub_487650` | `0xA00105` | `+0xCEF4h` | `off_56BA88` | L199505 |
| `sub_487650` | `0xA00104` | `+0xCD9Ch` | `off_56BA84` | L199533 |
| `sub_487650` | `0xA00103` | `+0xCC44h` | `off_56BA80` | L199581 |
| `sub_487650` | `0xA00108` | `+0xD2FCh` | `off_56BA94` | L199608 |
| `sub_487650` | `0xA00106` | `+0xD04Ch` | `off_56BA8C` | L199635 |
| `sub_487650` | `0xA00107` | `+0xD1A4h` | `off_56BA90` | L199662 |
| `sub_487650` | `0xA00110` | `+0xD5ACh` | `off_56BA9C` | L199685 |
| `sub_487650` | `0xA00109` | `+0xD454h` | `off_56BA98` | L199702 |
| `sub_491630` | `0xA00102` | `+0x510h` | `off_56C5F0` | L213407 |
| `sub_491630` | `0xA00105` | `+0x918h` | `off_56C5FC` | L213435 |
| `sub_491630` | `0xA00104` | `+0x7C0h` | `off_56C5F8` | L213484 |
| `sub_491630` | `0xA00103` | `+0x668h` | `off_56C5F4` | L213511 |
| `sub_491630` | `0xA00108` | `+0xD20h` | `off_56C608` | L213538 |
| `sub_491630` | `0xA00106` | `+0xA70h` | `off_56C600` | L213565 |
| `sub_491630` | `0xA00107` | `+0xBC8h` | `off_56C604` | L213592 |
| `sub_491630` | `0xA00110` | `+0xFD0h` | `off_56C610` | L213615 |
| `sub_491630` | `0xA00109` | `+0xE78h` | `off_56C60C` | L213632 |
| `sub_4993D0` | `0xA00102` | `+0x624h` | `off_56D674` | L224437 |
| `sub_4993D0` | `0xA00105` | `+0xA2Ch` | `off_56D680` | L224486 |
| `sub_4993D0` | `0xA00104` | `+0x8D4h` | `off_56D67C` | L224514 |
| `sub_4993D0` | `0xA00103` | `+0x77Ch` | `off_56D678` | L224541 |
| `sub_4993D0` | `0xA00108` | `+0xE34h` | `off_56D68C` | L224568 |
| `sub_4993D0` | `0xA00106` | `+0xB84h` | `off_56D684` | L224595 |
| `sub_4993D0` | `0xA00107` | `+0xCDCh` | `off_56D688` | L224622 |
| `sub_4993D0` | `0xA00110` | `+0x10E4h` | `off_56D694` | L224645 |
| `sub_4993D0` | `0xA00109` | `+0xF8Ch` | `off_56D690` | L224662 |
| `sub_4A26D0` | `0xA00102` | `+0x508h` | `off_56E1C8` | L238040 |
| `sub_4A26D0` | `0xA00105` | `+0x910h` | `off_56E1D4` | L238068 |
| `sub_4A26D0` | `0xA00104` | `+0x7B8h` | `off_56E1D0` | L238096 |
| `sub_4A26D0` | `0xA00103` | `+0x660h` | `off_56E1CC` | L238123 |
| `sub_4A26D0` | `0xA00108` | `+0xD18h` | `off_56E1E0` | L238150 |
| `sub_4A26D0` | `0xA00106` | `+0xA68h` | `off_56E1D8` | L238177 |
| `sub_4A26D0` | `0xA00107` | `+0xBC0h` | `off_56E1DC` | L238204 |
| `sub_4A26D0` | `0xA00110` | `+0xFC8h` | `off_56E1E8` | L238227 |
| `sub_4A26D0` | `0xA00109` | `+0xE70h` | `off_56E1E4` | L238244 |
| `sub_4A7C40` | `0xA00102` | `+0x5E98h` | `off_56F08C` | L245262 |
| `sub_4A7C40` | `0xA00105` | `+0x62A0h` | `off_56F098` | L245290 |
| `sub_4A7C40` | `0xA00104` | `+0x6148h` | `off_56F094` | L245318 |
| `sub_4A7C40` | `0xA00103` | `+0x5FF0h` | `off_56F090` | L245345 |
| `sub_4A7C40` | `0xA00108` | `+0x66A8h` | `off_56F0A4` | L245372 |
| `sub_4A7C40` | `0xA00106` | `+0x63F8h` | `off_56F09C` | L245420 |
| `sub_4A7C40` | `0xA00107` | `+0x6550h` | `off_56F0A0` | L245447 |
| `sub_4A7C40` | `0xA00110` | `+0x6958h` | `off_56F0AC` | L245470 |
| `sub_4A7C40` | `0xA00109` | `+0x6800h` | `off_56F0A8` | L245487 |
| `sub_4B3DA0` | `0xA00102` | `+0x500h` | `off_56F2E0` | L262471 |
| `sub_4B3DA0` | `0xA00105` | `+0x908h` | `off_56F2EC` | L262499 |
| `sub_4B3DA0` | `0xA00104` | `+0x7B0h` | `off_56F2E8` | L262527 |
| `sub_4B3DA0` | `0xA00103` | `+0x658h` | `off_56F2E4` | L262555 |
| `sub_4B3DA0` | `0xA00108` | `+0xD10h` | `off_56F2F8` | L262582 |
| `sub_4B3DA0` | `0xA00106` | `+0xA60h` | `off_56F2F0` | L262609 |
| `sub_4B3DA0` | `0xA00107` | `+0xBB8h` | `off_56F2F4` | L262636 |
| `sub_4B3DA0` | `0xA00109` | `+0xE68h` | `off_56F2FC` | L262684 |
| `sub_4B3DA0` | `0xA00110` | `+0xFC0h` | `off_56F300` | L262736 |

> 同一套令牌与同名页签串在 8 个不同函数里重复出现，且页签偏移随宿主不同 ⇒ 「建栏代码按宿主复制、命名语义属共用层」有直证；因此第 3 条表态（本类不逐个命名）以本表为依据，不再引用未在本卡复跑的偏移。

## §6 单独核：`0xDD0`（System 页签）是不是系统/设置页

**是（A 级：资产串 + 令牌 + 页目标三证一致），但不是「设置」页，是「系统菜单/标题菜单」页。**

- 资产串 `UI\GameMainUI\Communal\StpCtl\System`（L193158），令牌 `0xA00109`，消息 1001 命中 page 7。
- page 7 激活 `+0x2AFD0h` = `UITitle_JDHY`（290,488B，vt `0x56F33C`，ctor `sub_4B01D0`）——即标题/系统菜单界面（36 槽列表，见 #17）。
- `0xDD0` 段内**没有**任何金钱/时间资产：`m_TimeMoney`/`m_GameTime`/`m_GameMoney` 这些名字只出现在**旧语料名**里（`asm/pal3/pal3_names.json` 层），LineupUI 类内 0 引用 ⇒ 旧名不可信。

## §7 单独核：`stp_TaskBook` 与 `StpCtl\Justi…` 的对应关系

**判定：`0xB20` 对应 `StpCtl\JusticeBook`，`TaskBook` 无二进制证据（证不出）。**

- 全串实体（`.rdata`）：`UI\GameMainUI\Communal\StpCtl\` + `JusticeBook`（`off_56B8F0`，L193117）；asm 里不存在 `StpCtl\TaskBook` 这类字符串。
- 建栏函数把 `off_56B8F0` 与 `lea ecx,[esi+0B20h]`、令牌 `0xA00107` 绑在同一窗口内。
- 刷新函数 `sub_482BB0` 在 `0xB20` 处按 `byte_DE5F93` 换 `NoJusticeBook.tga`/`UnJusticeBook.tga` ⇒ 该页签的图形语义确实是「侠客行」。
- 结论措辞：`TaskBook` 是旧语料名残留（可能来自另一版/另一类），**不能**作为 `0xB20` 的名字；要写就写共用层统一名，本类不单独命名（§5 第 3 条）。

## §8 断言（生成器内置，任一不符即非零退出）

- 页签 9 行、偏移/资产串/令牌三套各自唯一；偏移集合 = {0x468, 0x5c0, 0x718, 0x870, 0x9c8, 0xb20, 0xc78, 0xdd0, 0xf28}；
- 页切换 11 例、每例最多 1 个面板被激活；工厂 7 槽与 7 次分配一一配对，每槽 ctor 写的表都能回查到注解类；
- 尺寸一致性：分配尺寸 vs 注解 `binary_size` 的分歧集合 == 已知欠账集合（当前 2 处：StateUI +9244B、RenderTarget +353640B）；
- 每个页签都有「资产串指针 + 令牌/页号」两证；JusticeBook 必须落 default。

## §9 边界与只读自证

- **只读卡**：本文与生成器都在 `docs/ui-inventory/`；未改 `pal3/src`、`asm/pal3`、`data/annotations`。
- **不裁决归属**：§4 的串只作语义线索，不作为命名依据；§5 的四条命名表态属建议，命名卡由 #97/#83 负责人落地。
- **未覆盖（每条写清缺什么证据、下一步取哪条）**：
  1. `sub_4A5010` 的 `page 8/10` 语义：本类九个页签都不产生这两个页号。缺的证据＝「哪条调用链把 8/10 传给 `sub_4A5010`」——下一步在 `original/PAL3.exe.asm` 全文搜 `push    8`/`push    0Ah` 后紧跟 `call    sub_4A5010` 的站点（以及 `mov ecx,[<frame>+16Ch]` 的同一窗口），命中即得宿主与触发条件；判据＝调用点有页号常量 + 该宿主有对应页签令牌。
  2. JusticeBook 页签的另一条开窗路径：已知令牌 `0xA00107` 落 `def_480750`、不调 `sub_4A5010`。缺的证据＝`def_480750` 之后本类还做了什么（是否 `call` 到别的窗口/脚本）。下一步读 `original/PAL3.exe.asm` 的 `def_480750` 标签块（`sub_480600` 内、`loc_4808xx` 段）到 `retn 0Ch` 的完整指令，逐个跟 `call sub_`；判据＝出现 JusticeBook 类（vt `0x56BA30` 之外的新窗口）或 `UI\GameMainUI\JusticeBook\*` 类资产串。
  3. 面板类内部页（如 EquipUI 的 6 个内部页）：本卡只到「页签→面板」。缺的证据＝各面板类自己的页切换函数与页表。下一步按各类报告里的切页函数读（EquipUI 见 #43 的 `sub_49AEA0`、MainPropUI 见 #40、SwordUI 见 #70 的槽 6 `OnMessage` 19 分支、UITitle_JDHY 见 #17）；判据＝该函数体内有 `[类+页索引]` 写点 + 每 case 的资产串或控件偏移。

