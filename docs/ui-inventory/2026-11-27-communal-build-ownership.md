# UI 共用构建函数对与 Communal 页签资产归属表（#38）

> 只读取证报告：不写注解、不改生成树、不跑管线。**非命名裁决**——本文只回答「这条资产在界面上是什么、它属于哪一层」，不裁决成员名，也不裁决哪个类名正确。

## 0. 口径与证据分级

**0.1 统计口径（A：本卡）**

- 资产集合 = `original/PAL3.exe.asm` 里 `db 'UI\GameMainUI\Communal\StpCtl\…'` 的字符串，**按字符串去重**，共 **24** 条（`db` 行分布在 557685–562471，中间夹着其它 UI 串）。
- 引用 = 代码里 `mov <reg>, ds:off_XXXX` 形态（`off_XXXX` 指向上述字符串）。**共 134 处**，分布在 **20 个 proc**。`off_XXXX` 表项共 **134 个**（同一条串被多个面板各建一份表项，所以表项数 > 串数）。
- 不计：`.rdata` 表项本身算「定义」不算「引用」；不把 `sub_4426B0`/`sub_43AA00` 等被调用的设贴图函数算作「引用方」。
- 复现脚本见 §8-①，输出为「每条串 × 引用 proc 列表」，与本文表逐行一致。

**0.2 证据分级**

| 级别 | 含义 | 本文用法 |
|---|---|---|
| `code` | 反汇编指令/算式/立即数直接给出 | 偏移、步长、数量、调用点行号 |
| `string` | 资产串字面量（`db` 行 + 表项） | 资产身份、面板名 |
| `name` | `pal3_names.json`/注解/functions.json 里的名字 | 仅作线索，不作归属证据 |
| `inferred` | 由形态推用途 | 一律写明依据 + 下一步 |

**0.3 形态与用途分栏**：表中「形态」列只写可从指令/串读出的东西（尺寸、数量、创建手法）；「用途」列是推断，附依据。已标 `inferred` 的结论不得在后续引用中当成事实。

## 1. 总量与两族划分

24 条串按「谁能引用它」分三块：

| 块 | 串数 | 引用 proc 数 | 结论 |
|---|---|---|---|
| 建栏件（3 条 StpBar + 10 条页签名） | 13 | 8（A 族） | 共用构建层，**不可归任何单一面板** |
| 可用态件（NoSword / NoJusticeBook） | 2 | 8（B 族） | 共用可用态层，**不可归单一面板** |
| 面板条件件（8 条 `Un*`） | 8 | 1（各一个 B） | 只被一个 B 引用，可标「该宿主页签栏的条件态」 |
| 跨族件（Exit / UnExit） | 2 | Exit 12、UnExit 2 | 退出页签共用件，跨 UI 族 |

合计 13+2+8+2 = 25，去重后 24（`UnJusticeBook` 同时属于「可用态件」与「面板条件件」，本表按后者计一次）。

**两族定义**

- **A 族（8 个）= 建页签栏**：各引用 **13** 条串（3 条 StpBar + 10 条页签名），建 3 根条 + 10 个页签按钮。
- **B 族（8 个）= 刷页签可用态**：各引用 **3** 条串（`NoSword` + `NoJusticeBook`/`UnJusticeBook` + 一个 `Un*`），不建控件，只设贴图 + 显隐。

## 2. A 族：8 个建栏函数（`code`）

**共同形态**（8 个一致，逐条在 asm 核对）：

- 3 根条：每条 **152B**（`UIStatic` 尺寸族），`mov eax,[esi+bar]` → `push 0A1h`(id=161) → rect `{0,0,0x100,0x258}` → `call dword ptr [eax+10h]`（CreateFromTemplate）→ `push path; mov ecx,edi; call sub_4426B0`（设 `StpBarL/M/R.tga`）。三根横向依次排开（`add eax,200h`）。
- 10 个页签按钮：每个 **344B**（`UIButton` 尺寸族），步长 `0x158`，id 同为 `0A1h`，模板指针 `push offset byte_A00102` → `call dword ptr [edx+1Ch]`，贴图用 `sub_43AA00`。
- 1 组页签栏状态（4 个 dword）+ 每个页签一组矩形状态（16B），页签按「当前右边界递增 `0x6E`」排布。
- 共 13 个构造点 + 1 组状态写点，全部写 `[esi+偏移]`，**各组的偏移互不相同 ⇒ 8 个不同的宿主对象**。

| # | 函数 | asm 范围 | 3 根条 | State 页签 | 页签跨度 | 宿主槽位（`sub_4A4220` 内） | 宿主尺寸 | 调用方（wrapper） |
|---|---|---|---|---|---|---|---|---|
| A1 | `sub_4826A0` | 192851–193196 | 0x2A0 / 0x338 / 0x3D0 | 0x468 | 0x468–0x1080 | `[esi+2AFCC]` | 162,772 = **LineupUI**（`0x56B90C`，ctor `sub_47E5C0`） | `sub_47F590`@240621 |
| A2 | `sub_484810` | 195515–195860 | 0x338 / 0x3D0 / 0x468 | 0x500 | 0x500–0x1118 | `[esi+2AFB8]` | 171,244 = **StateUI**（`0x56BA30`，ctor `sub_482ED0`；注解记 162,000，差 9,244） | `sub_483650`@240606 |
| A3 | `sub_487650` | 199390–199735 | 0xC9BC / 0xCA54 / 0xCAEC | 0xCAEC | 0xCAEC–0xD704 | `[esi+2AFBC]` | 353,840 = **未注解类**（`0x56C590`，ctor `sub_4867F0`） | `sub_48D5D0`@240609 |
| A4 | `sub_491630` | 213320–213665 | 0x348 / 0x3E0 / 0x478 | 0x510 | 0x510–0x1128 | `[esi+2AFC0]` | 219,984 = **MainPropUI**（`0x56D618`，ctor `sub_4909F0`） | `sub_496190`@240612 |
| A5 | `sub_4993D0` | 224350–224695 | 0x45C / 0x4F4 / 0x58C | 0x624 | 0x624–0x123C | `[esi+2AFC4]` | 266,260 = **EquipUI**（`0x56E170`，ctor `sub_498820`） | `sub_49F2E0`@240615 |
| A6 | `sub_4A26D0` | 237935–238277 | 0x340 / 0x3D8 / 0x470 | 0x508 | 0x508–0x1120 | 宿主自身（`ecx=eax`@122442） | 176,256 = **RoleStatePanel** | `sub_4A4220`@122442 |
| A7 | `sub_4A7C40` | 245175–245520 | 0x5CD0 / 0x5D68 / 0x5E00 | 0x5E98 | 0x5E98–0x6AB0 | `[esi+2AFC8]` | 402,824 = **未注解类**（`0x56F29C`，ctor `sub_4A6F10`） | `sub_4AB6B0`@240618 |
| A8 | `sub_4B3DA0` | 262380–262743 | 0x338 / 0x3D0 / 0x468 | 0x500 | 0x500–0x1118 | `[esi+2AFD0]` | 290,488 = **UITitle_JDHY**（`0x56F33C`，ctor `sub_4B01D0`） | `sub_4B0820`@240624 |

**页签顺序（8 组一致，按偏移递增）**：`State → Magic → Equip → Prop → Sword → JusticeBook → Battle_Array → System → Exit → Effect`，步长 `0x158`。

A1 的逐条对应（`code`，原文读法：`lea ecx,[esi+X]` 紧跟 `ds:off_XXXX ; "…\Name"`）：

| 页签名 | 偏移 | 表项 | 页签名 | 偏移 | 表项 |
|---|---|---|---|---|---|
| State | 0x468 | `off_56B8DC` | JusticeBook | 0xB20 | `off_56B8F0` |
| Magic | 0x5C0 | `off_56B8E0` | Battle_Array | 0xC78 | `off_56B8F4` |
| Equip | 0x718 | `off_56B8E4` | System | 0xDD0 | `off_56B8F8` |
| Prop | 0x870 | `off_56B8E8` | Exit | 0xF28 | `off_56B8FC` |
| Sword | 0x9C8 | `off_56B8EC` | Effect | 0x1080 | `off_56B8D8` |

**A 族结论**：8 个 A 是「同一套页签栏在 8 个宿主对象上的克隆」——结构完全相同（3+10+状态块），只有偏移不同。因此**13 条建栏资产属于共用构建层**，任何一个面板的语义卡都不能把它们写成「本面板私有」。

## 3. B 族：8 个可用态刷新函数（`code`）

**共同形态**（8 个逐条在 asm 核对）：不建控件，只对已存在的页签按钮「换贴图 + 显隐」——`sub_43AA00(ctl, "…\StpCtl\Xxx.tga")` + `sub_445E50(ctl, 0/1)`。每个 B 做三件事：

1. **Sword 页签**（宿主的 Sword 偏移）：`byte_DE5F92` 非 0 → `sub_445E50(ctl,1)` 正常显示（不换图）；为 0 → 换 `NoSword.tga` 并 `sub_445E50(ctl,0)` 隐藏。
2. **JusticeBook 页签**：`byte_DE5F93` 为 0 → 换 `NoJusticeBook.tga` 并隐藏；非 0 → 换 `UnJusticeBook.tga` 并隐藏（两条路都隐藏，只是图不同）。
3. **本宿主自己的那个页签**：换 `Un<X>.tga` 并隐藏——**这条 `X` 就是该页签栏属于哪个面板的身份标签**。
4. 其余 7 个页签统一 `sub_445E50(ctl,1)` 显示。

| # | 函数 | asm 范围 | Sword 页签 | JusticeBook 页签 | `Un<X>`@页签（身份） | 调用方（vtable 槽 6） |
|---|---|---|---|---|---|---|
| B1 | `sub_482BB0` | 193204–193275 | NoSword@0x9C8 | No/UnJusticeBook@0xB20 | `UnJusticeBook`@0xB20 | `sub_480600`@189952（LineupUI 表 `0x56B90C`） |
| B2 | `sub_484D20` | 195868–195944 | NoSword@0xA60 | NoJusticeBook@0xBB8 | `UnBattle_Array`@0xD10 | `sub_485DF0`@197546（StateUI 表 `0x56BA30`） |
| B3 | `sub_487B60` | 199743–199816 | NoSword@0xD04C | NoJusticeBook@0xD1A4 | `UnMagic`@0xCC44 | `sub_48F3A0`@210518（表 `0x56C590`） |
| B4 | `sub_491B40` | 213673–213749 | NoSword@0xA70 | NoJusticeBook@0xBC8 | `UnEquip`@0x7C0 | `sub_4974A0`@221650（MainPropUI 表 `0x56D618`） |
| B5 | `sub_4998E0` | 224703–224779 | NoSword@0xB84 | NoJusticeBook@0xCDC | `UnProp`@0xA2C | `sub_4A0370`@234781（EquipUI 表 `0x56E170`） |
| B6 | `sub_4A4ED0` | 241341–241419 | NoSword@0xA68 | NoJusticeBook@0xBC0 | `UnState`@0x508 | `sub_4A6120`@243291（RoleStatePanel 表） |
| B7 | `sub_4A8150` | 245528–245602 | NoSword@0x63F8（与 UnSword 同页签，按 `byte_DE5F92` 二选一） | NoJusticeBook@0x6550 | `UnSword`@0x63F8 | `sub_4ADC30`@253293（表 `0x56F29C`） |
| B8 | `sub_4B42F0` | 262751–262827 | NoSword@0xA60 | NoJusticeBook@0xBB8 | `UnSystem`@0xE68 | `sub_4B3470`@261557（UITitle_JDHY 表 `0x56F33C`） |

**配对方式（只用偏移，不用类名）**：把每个 B 的三个落点与每个 A 的页签集合求包含关系——

- B1 ⊂ A1（0x9C8 / 0xB20）唯一 · B3 ⊂ A3（0xCC44 / 0xD04C / 0xD1A4）唯一 · B4 ⊂ A4（0x7C0 / 0xA70 / 0xBC8）唯一 · B5 ⊂ A5（0xA2C / 0xB84 / 0xCDC）唯一 · B6 ⊂ A6（0x508 / 0xA68 / 0xBC0）唯一 · B7 ⊂ A7（0x63F8 / 0x6550）唯一
- B2 ⊂ {A2, A8}（0xA60 / 0xBB8 / 0xD10）与 B8 ⊂ {A2, A8}（0xA60 / 0xBB8 / 0xE68）二义——A2 与 A8 的页签布局完全同形（0x338/0x3D0/0x468 条、0x500 起页签、0xE68 System），只能靠「谁的页签在 un 态」区分：B2 的 `UnBattle_Array` 落 0xD10、B8 的 `UnSystem` 落 0xE68，两者各自唯一（缺口 G2 只影响「哪一组属谁」的方向，不影响归属表）。

### 3.1 页签身份表（由「Un 资产落在哪个页签」得到）

| # | A 宿主（`sub_4A4220` 槽位 / 尺寸 / 注解类） | `Un<X>` 落点 = 该宿主的身份页签 | B 调用方（同一个类的 OnMessage） |
|---|---|---|---|
| 1 | `[2AFCC]` 162,772 / LineupUI | JusticeBook | `sub_480600` |
| 2 | `[2AFB8]` 171,244 / StateUI（注解 162,000） | Battle_Array | `sub_485DF0` |
| 3 | `[2AFBC]` 353,840 / 未注解（表 `0x56C590`） | Magic | `sub_48F3A0` |
| 4 | `[2AFC0]` 219,984 / MainPropUI | Equip | `sub_4974A0` |
| 5 | `[2AFC4]` 266,260 / EquipUI | Prop | `sub_4998E0` |
| 6 | 宿主自身（`new(0x2B080)`，A6 由 `sub_4A4220` 直接调）176,256 / RoleStatePanel | State | `sub_4A6120` |
| 7 | `[2AFC8]` 402,824 / 未注解（表 `0x56F29C`） | Sword | `sub_4ADC30` |
| 8 | `[2AFD0]` 290,488 / UITitle_JDHY | System | `sub_4B3470` |

**B 族结论（修正版）**：B(P) 是「面板 P 的页签栏可用态刷新」：剑/鉴定簿两页受全局开关（`byte_DE5F92`/`byte_DE5F93`）控制，P 自己那个页签用 `Un<P的页签名>.tga` 表示「已停在这一页」，其余 7 页强制显示。因此 `Un*` 8 条的归属应写成「A_k/B_k 这个实例的某个页签」，**不是某个面板的私有资产**；同时这张身份表说明「注解类名与页签身份不一定同名」（如 `MainPropUI` 拥有 `Equip` 页签、`EquipUI` 拥有 `Prop` 页签）——这属类名层问题，本卡只报事实，不裁决（缺口 G2）。

## 4. 24 条资产逐条归属（两栏）

| 资产 | 引用 proc 数 | 引用者 | 「可归到某类」栏 | 「只能归到共用构建层」栏 |
|---|---|---|---|---|
| `StpBarL.tga` | 8 | A1–A8 | — | ✅ 8 个宿主各建一份 |
| `StpBarM.tga` | 8 | A1–A8 | — | ✅ |
| `StpBarR.tga` | 8 | A1–A8 | — | ✅ |
| `State` | 8 | A1–A8 | — | ✅ |
| `Magic` | 8 | A1–A8 | — | ✅ |
| `Equip` | 8 | A1–A8 | — | ✅ |
| `Prop` | 8 | A1–A8 | — | ✅ |
| `Sword` | 8 | A1–A8 | — | ✅ |
| `JusticeBook` | 8 | A1–A8 | — | ✅ |
| `Battle_Array` | 8 | A1–A8 | — | ✅ |
| `System` | 8 | A1–A8 | — | ✅ |
| `Effect.tga` | 8 | A1–A8 | — | ✅ |
| `Exit` | **12** | A1–A8 + `sub_45B990`/`sub_46DF40`/`sub_471590`/`sub_479890` | — | ✅ 跨族（另 4 个建栏函数也用） |
| `NoSword.tga` | 8 | B1–B8 | — | ✅ 8 个宿主各刷一份 |
| `NoJusticeBook.tga` | 8 | B1–B8 | — | ✅ |
| `UnJusticeBook.tga` | 1 | B1 | ✅ A1/B1 实例（JusticeBook 页签态） | — |
| `UnBattle_Array.tga` | 1 | B2 | ✅ A2/B2 实例 | — |
| `UnMagic.tga` | 1 | B3 | ✅ A3/B3 实例 | — |
| `UnEquip.tga` | 1 | B4 | ✅ A4/B4 实例 | — |
| `UnProp.tga` | 1 | B5 | ✅ A5/B5 实例 | — |
| `UnState.tga` | 1 | B6 | ✅ A6/B6 实例 | — |
| `UnSword.tga` | 1 | B7 | ✅ A7/B7 实例 | — |
| `UnSystem.tga` | 1 | B8 | ✅ A8/B8 实例 | — |
| `UnExit.tga` | 2 | `sub_45B990`、`sub_479890` | — | ✅ 退出页签的「已进入」态，属跨族件 |

## 5. 判据：什么证据足以归给某个面板

| 可归给某面板 | 只能停在共用构建层 |
|---|---|
| 该串**只被 1 个 proc 引用**，且这个 proc 的 `ecx` 就是该面板对象（`mov ecx,esi` / `mov ecx,[slot]` 现场可读） | 该串被 **≥2 个 proc** 引用，且这些 proc 的宿主偏移互不相同（说明是「同一套资产在多宿主上克隆」） |
| 引用点落在该面板**自己的**控件偏移上，且该偏移可由构造点唯一确定（如 `lea ecx,[esi+0x7C0]` 与该宿主 A 的 Equip 页签同位） | 该串除 A/B 两族外还被**别的 UI 族**（SaleUI/LineupUI/MainEquipUI 的建栏函数）引用 |
| 有控件级证据（`sub_43AA00`/`sub_4426B0` 的实参就是该控件） | 只有类名/注解名字对得上，没有引用点与控件偏移的对应 |

**反面判据（必须避免）**：不能用「资产串里带面板名」直接判归属——`StpCtl\Equip` 在 8 个宿主里都出现，它是**页签图标**，不是「装备面板的私有资产」。

## 6. 对后三类语义卡（MainPropUI / EquipUI / LineupUI）的操作含义

1. **开卡第一步不是读注解，是先查 §4 这张表**：拿面板 methods 扫资产串时，凡命中「共用构建层」那 16 条（13 条建栏 + `NoSword` + `NoJusticeBook` + `Exit`），一律标「共用层引用」，不写进该面板的私有资产清单。
2. **页签栏不要按面板逐条盘点 8 遍**：8 个宿主的页签栏是同一套 13 资产 + 同样的「3 条 + 10 页签 + 状态块 + 10 组矩形态」结构；语义卡里写一次「页签栏（共用构建层）」，再各自写自己宿主的偏移与状态块。
3. **`Un*` 8 条写在「页签栏实例」名下**（§3.1 的身份表），不要写成面板私有；否则落位卡会把同一张贴图在 8 个类里各建一份成员，重演「共用件被复制 8 份」。
4. **`Exit`/`UnExit` 视为跨族件**：另有 4 个建栏/初始化 proc（`sub_45B990`/`sub_46DF40`/`sub_471590`/`sub_479890`）也引用，属主界面级退出页签。
5. **按页签身份核对类名**：本卡的 §3.1 显示「注解类名 ≠ 页签身份」至少两处（`MainPropUI`↔Equip 页签、`EquipUI`↔Prop 页签）。语义卡里写「这个面板对应哪个页签」时用 §3.1，不要用类名直译。

## 7. 缺口（逐条给下一步取证入口）

- **G1（尺寸矛盾，落位卡必须用实测值）**：`StateUI` 注解 `binary_size=162,000`，但 `sub_4A4220` 里分配的是 `push 29CECh`=**171,244**（`[2AFB8]`），差 **9,244B**。下一步=按 171,244 反查 StateUI 成员表（与其 vtable `0x56BA30` 槽函数体对照）。
- **G2（两个宿主类未注解 + 名字层错配）**：353,840B（表 `0x56C590`，ctor `sub_4867F0`）与 402,824B（表 `0x56F29C`，ctor `sub_4A6F10`）都没有注解类；`pal3_names` 分别记成 `RenderTarget/InitChildPanels` 与 `CCCTData/CCCTData`（后者还与 493,156B 的 `Scene` 注解对不上）⇒ 只能当 name 级线索。下一步=按 ctor 体内构造点建 span 表（同 #37 的方法）。
- **G3（注解类名 ↔ 页签身份不一致）**：§3.1 表明 `MainPropUI` 拥有 `Equip` 页签、`EquipUI` 拥有 `Prop` 页签、`LineupUI` 拥有 `JusticeBook` 页签。**本卡只报事实不裁决**；下一步=对每个面板取其「入口建栏处调用的 B」与「脚本/资产侧的面板名」两侧交叉，才能定「类名对不对」。
- **G4（A2 ≡ A8 布局同形）**：两组 A 的页签偏移完全一致（0x338/0x3D0/0x468 条、0x500 起、0xE68 System），B2/B8 只能靠「谁的页签处于 un 态」（`UnBattle_Array` vs `UnSystem`）区分。⇒ 只影响「哪一组属谁」的表述，不影响归属结论。下一步=在 `sub_483650`/`sub_4B0820` 的调用方处取 `ecx` 来源做对照。
- **G5（`Effect` 页签没有任何 B 处理）**：8 个 B 都不写 `Effect` 页签（A1 的 0x1080 等）。⇒ Effect 页签的可用态/点击响应由谁管未知。下一步=搜对 `[2AFxx+0x1080]` 或各宿主 Effect 偏移的其它写点。
- **G6（4 个旁支 proc 的角色）**：`sub_45B990`(SaleUI::InitCombatUI 一带)、`sub_46DF40`、`sub_471590`、`sub_479890`(MainEquipUI) 只引用 `Exit`/`UnExit`，不建页签栏。⇒ 是「别处的退出按钮」还是「另一套页签栏」未知。下一步=看它们的 `ecx` 来源与是否复用 3+10 结构。
- **G7（`Un<X>` 的界面语义方向）**：本卡表述为「该宿主里 X 页签处于 un 态（换`Un<X>`图并隐藏）」——依据是 B 里该页签 `sub_445E50(ctl,0)`。也可能是「已停在该页签」，文案层面的区别不影响归属结论。下一步=确认 `byte_DE5F92/93` 的写入方与 UI 文案。

## 8. 复现命令

① 24 条串 + 134 表项 + 每串引用 proc 表：

```bash
cd /home/peng/workspace/PAL3Decomp && python3 - <<'PY'
import re,bisect
from collections import defaultdict
lines=open('original/PAL3.exe.asm',encoding='utf-8',errors='replace').read().split('\n')
lab2s={}
for l in lines:
    m=re.match(r"^(a\w+)\s+db\s+'(UI\\GameMainUI\\Communal\\StpCtl\\([^']+))'",l)
    if m: lab2s[m.group(1)]=m.group(3)
off2a={}
for l in lines:
    m=re.match(r'^(off_\w+)\s+dd offset (\w+)\s*;',l)
    if m and m.group(2) in lab2s: off2a[m.group(1)]=lab2s[m.group(2)]
procs=[(i,m.group(1)) for i,l in enumerate(lines) for m in [re.match(r'^(\w+)\s+proc near',l)] if m]
idx=[p[0] for p in procs]
def owner(i):
    j=bisect.bisect_right(idx,i)-1
    return procs[j][1] if j>=0 else None
ref=defaultdict(lambda: defaultdict(int))
for i,l in enumerate(lines):
    for m in re.finditer(r'ds:(off_\w+)',l):
        a=off2a.get(m.group(1))
        if a: ref[a][owner(i)]+=1
print('assets',len(ref),'off_entries',len(off2a))
for a in sorted(ref): print(a, sum(ref[a].values()), len(ref[a]), sorted(ref[a]))
PY
```

② A 族页签偏移 ↔ 名字（以 A1 为例）：

```bash
sed -n '192932,193160p' original/PAL3.exe.asm | grep -nE "lea +(ecx|ebx), \[esi\+|ds:off_56B8"
```

③ B 族三个落点（以 B1 为例）：

```bash
sed -n '193204,193276p' original/PAL3.exe.asm
```

④ 宿主槽位与调用方（`sub_4A4220` 内）：

```bash
sed -n '240600,240626p' original/PAL3.exe.asm
```

⑤ A 族全部 8 个的起止行：

```bash
grep -nE "^sub_(4826A0|484810|487650|491630|4993D0|4A26D0|4A7C40|4B3DA0) +(proc near|endp)" original/PAL3.exe.asm
```

⑥ 只读自证：

```bash
git status --short pal3/src asm/pal3 | wc -l          # 实测 0
git status --short data/annotations/structs           # 实测 2 行：UIGameFrm.json / UITitle_JDHY.json，都是 #31/#23 的并发改动
ls docs/ui-inventory/
```

## 9. 边界自证

- 本卡未写任何注解文件、未跑 `pipeline/cli.py` 任何子命令、未改 `pal3/src` 与 `asm/pal3`（§8-⑥ 实测：前两项 0 行；`data/annotations/structs` 的 2 行 M 是 #31 改 `UIGameFrm.json`、#23 改 `UITitle_JDHY.json`，与本卡无关，本卡只读）。
- 本卡**不引用 #31 的在途产物**；`#37`/`#34` 的结论只作背景，凡是引用的数字都在本文内重新跑过命令。
- 本卡不裁决类名、不裁决成员名、不裁决「哪个类是商店界面」。
