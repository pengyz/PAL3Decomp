# SwordUI 界面语义盘点（#70）

> **一句话结论**：SwordUI 是「持剑/武器展示窗」——一个把角色手持武器做 3D 展示 + 列表化装备/熔炼（提纯）操作的复合窗口；
> 402,824B 由 ctor `sub_4A6F10` 内联构造 78 段（脚本切分，求和见 §1），七槽里 Render 铺 `flare.tga` 光效、Update 每帧调 `RenderSword` 转剑、
> OnMessage 是 1000–1018 的 19 分支，其中 1000 刷新页面/灵石数、1001 五行按钮点选、1007 设置受控角色、1008 转给六个对话框。
> 归属、注解改动、落位判定不在本卡范围（归 #69/#60）。

## §0 口径与只读声明

- **分区来源**：`sub_4A6F10`（asm L244740–245139）里每个构造点起一段，段长=下一构造点−本构造点，首段 0x0–首个构造点，尾段补到 402,824（0x62588）。
- **行号口径**：`original/PAL3.exe.asm` 的**文件行号**，不是 VA；本报告所有行号由生成器从 asm 求得并回指校验（断言见 §7）。
- **四级标注**：`指令`（asm 指令直接证明）/`资产串`（资源路径与控件关联）/`名字`（注解或 `pal3_names` 里的名字，仅作线索）/`推断`（由上述合成，不升级）。
- **不做的事**：不裁决类名归属、不改 `data/annotations/`、不跑 `pipeline/cli.py`。
- **注解与真值的已知差异**：`SwordUI.json` 记 388,952B（PAL3A PDB 旧值），真 ctor 建 402,824B；134 个成员全部 `unverified`。本报告只把注解当线索。

## §1 ctor 分区表（脚本切分，求和 = 402824）

| # | 起点–终点 | 长度 | 构造器 | 界面形态（证据级） | 实例 | 界面行为 / 证据 |
|---:|---|---:|---|---|---|---|
| 1 | 0x0–0x16C | 364 | `sub_43DCD0` | UIFrameWnd 基类（72B）+窗口头（矩形/尺寸/标量，共 364B）（A） | 1 | 段长 364 = 构造标称 72 +292 B 未归类（待证）；asm L244763 |
| 2 | 0x16C–0x224 | 184 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | 段长 184 = 构造标称 152 +32 B 未归类（待证）；asm L244766 |
| 3 | 0x224–0x5544 | 21280 | `ARRAY` | FightSkill[28]（760B 元素，武学表）（B） | 28 | 28×0x2F8 步进（ctor 循环 add ebp,2F8h）；asm L244772 |
| 4 | 0x5544–0x5BA0 | 1628 | `POD` | 武学表尾状态/标量区（0x5544–0x5BA0：`[5544h]` 计数/标志、`[555Ch]`=180.0f 等）（B） | 1 | asm L244772 |
| 5 | 0x5BA0–0x5C38 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244805 |
| 6 | 0x5C38–0x5CD0 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244816 |
| 7 | 0x5CD0–0x5D68 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244819 |
| 8 | 0x5D68–0x5E00 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244822 |
| 9 | 0x5E00–0x5E98 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244825 |
| 10 | 0x5E98–0x5FF0 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244828 |
| 11 | 0x5FF0–0x6148 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244831 |
| 12 | 0x6148–0x62A0 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244834 |
| 13 | 0x62A0–0x63F8 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244837 |
| 14 | 0x63F8–0x6550 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244840 |
| 15 | 0x6550–0x66A8 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244843 |
| 16 | 0x66A8–0x6800 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244846 |
| 17 | 0x6800–0x6958 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244849 |
| 18 | 0x6958–0x6AB0 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244852 |
| 19 | 0x6AB0–0x6B58 | 168 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | 段长 168 = 构造标称 152 +16 B 未归类（待证）；asm L244855 |
| 20 | 0x6B58–0x6BF0 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244858 |
| 21 | 0x6BF0–0x6C88 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244861 |
| 22 | 0x6C88–0x19088 | 74752 | `??_L` | UIParticle[128]（584B 元素）（A-） | 128 | 池：128×584=74752B；asm L244869 |
| 23 | 0x19088–0x2B508 | 74880 | `??_L` | UIParticle[128]（584B 元素）（A-） | 128 | 池：128×584=74752B；asm L244875 |
| 24 | 0x2B508–0x2B514 | 12 | `POD` | POD/内联循环（非控件构造）（B） | 1 | asm L245107 |
| 25 | 0x2B514–0x2B5AC | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244880 |
| 26 | 0x2B5AC–0x2B644 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244883 |
| 27 | 0x2B644–0x2B6DC | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244886 |
| 28 | 0x2B6DC–0x2B774 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244889 |
| 29 | 0x2B774–0x2B8A8 | 308 | `sub_439030` | UIProgressBar（注解 244B / 实测 308B，#59 E7）（A-） | 1 | asm L244892 |
| 30 | 0x2B8A8–0x2B9DC | 308 | `sub_439030` | UIProgressBar（注解 244B / 实测 308B，#59 E7）（A-） | 1 | asm L244895 |
| 31 | 0x2B9DC–0x2BA74 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244898 |
| 32 | 0x2BA74–0x2BB0C | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244901 |
| 33 | 0x2BB0C–0x2BBA4 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244904 |
| 34 | 0x2BBA4–0x2BD34 | 400 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | 段长 400 = 构造标称 344 +56 B 未归类（待证）；asm L244907 |
| 35 | 0x2BD34–0x2C3EC | 1720 | `??_L` | 未注解 344B 类[5]（344B 元素）（A-） | 5 | 池：5×344=1720B；asm L244913 |
| 36 | 0x2C3EC–0x2C6E4 | 760 | `??_L` | UIFrameContainer[5]（152B 元素）（A-） | 5 | 池：5×152=760B；asm L244921 |
| 37 | 0x2C6E4–0x2CD9C | 1720 | `??_L` | 未注解 344B 类[5]（344B 元素）（A-） | 5 | 池：5×344=1720B；asm L244929 |
| 38 | 0x2CD9C–0x2D094 | 760 | `??_L` | UIFrameContainer[5]（152B 元素）（A-） | 5 | 池：5×152=760B；asm L244938 |
| 39 | 0x2D094–0x2D390 | 764 | `??_L` | UIFrameContainer[5]（152B 元素）（A-） | 5 | 池：5×152=760B；asm L244945 |
| 40 | 0x2D390–0x2D4E8 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244950 |
| 41 | 0x2D4E8–0x45438 | 98128 | `??_L` | UIParticle[168]（584B 元素）（A-） | 168 | 池：168×584=98112B；asm L244957 |
| 42 | 0x45438–0x5D378 | 98112 | `??_L` | UIParticle[168]（584B 元素）（A-） | 168 | 池：168×584=98112B；asm L244965 |
| 43 | 0x5D378–0x5D4D0 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L244970 |
| 44 | 0x5D4D0–0x5D718 | 584 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | 段长 584 = 构造标称 344 +240 B 未归类（待证）；asm L244973 |
| 45 | 0x5D718–0x5D944 | 556 | `sub_4A6730` | PurgeEffect（428B，特效对象）（B） | 1 | 段长 556 = 构造标称 428 +128 B 未归类（待证）；asm L244976 |
| 46 | 0x5D944–0x5D998 | 84 | `sub_43D830` | UIFlexBar 形（84B）/注解记 UI3DCtrl（308B）——冲突待裁（C） | 1 | asm L244985 |
| 47 | 0x5D998–0x5D9EC | 84 | `sub_43D830` | UIFlexBar 形（84B）/注解记 UI3DCtrl（308B）——冲突待裁（C） | 1 | asm L244988 |
| 48 | 0x5D9EC–0x5E0A4 | 1720 | `??_L` | 未注解 344B 类[5]（344B 元素）（A-） | 5 | 池：5×344=1720B；asm L244994 |
| 49 | 0x5E0A4–0x5E13C | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L244999 |
| 50 | 0x5E13C–0x5E1D4 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245002 |
| 51 | 0x5E1D4–0x5E228 | 84 | `sub_43D830` | UIFlexBar 形（84B）/注解记 UI3DCtrl（308B）——冲突待裁（C） | 1 | asm L245005 |
| 52 | 0x5E228–0x5E2C0 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245008 |
| 53 | 0x5E2C0–0x5E358 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245011 |
| 54 | 0x5E358–0x5E3F0 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245014 |
| 55 | 0x5E3F0–0x5E488 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245017 |
| 56 | 0x5E488–0x5E520 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245020 |
| 57 | 0x5E520–0x5EC40 | 1824 | `??_L` | UIFrameContainer[12]（152B 元素）（A-） | 12 | 池：12×152=1824B；asm L245026 |
| 58 | 0x5EC40–0x5F360 | 1824 | `??_L` | UIFrameContainer[12]（152B 元素）（A-） | 12 | 池：12×152=1824B；asm L245034 |
| 59 | 0x5F360–0x5F818 | 1208 | `sub_43DFC0` | 未注解 1,208B 类（vtable 0x56AD40，#67 G3）（A-） | 1 | asm L245039 |
| 60 | 0x5F818–0x5FCD0 | 1208 | `sub_43DFC0` | 未注解 1,208B 类（vtable 0x56AD40，#67 G3）（A-） | 1 | asm L245042 |
| 61 | 0x5FCD0–0x60188 | 1208 | `sub_43DFC0` | 未注解 1,208B 类（vtable 0x56AD40，#67 G3）（A-） | 1 | asm L245045 |
| 62 | 0x60188–0x60640 | 1208 | `sub_43DFC0` | 未注解 1,208B 类（vtable 0x56AD40，#67 G3）（A-） | 1 | asm L245048 |
| 63 | 0x60640–0x60AF8 | 1208 | `sub_43DFC0` | 未注解 1,208B 类（vtable 0x56AD40，#67 G3）（A-） | 1 | asm L245051 |
| 64 | 0x60AF8–0x60FC0 | 1224 | `sub_43DFC0` | 未注解 1,208B 类（vtable 0x56AD40，#67 G3）（A-） | 1 | 段长 1224 = 构造标称 1208 +16 B 未归类（待证）；asm L245054 |
| 65 | 0x60FC0–0x61058 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245057 |
| 66 | 0x61058–0x610F0 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245060 |
| 67 | 0x610F0–0x61198 | 168 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | 段长 168 = 构造标称 152 +16 B 未归类（待证）；asm L245063 |
| 68 | 0x61198–0x61230 | 152 | `sub_4422E0` | UIFrameContainer（152B）（A-） | 1 | asm L245066 |
| 69 | 0x61230–0x61294 | 100 | `sub_43D830` | UIFlexBar 形（84B）/注解记 UI3DCtrl（308B）——冲突待裁（C） | 1 | 段长 100 = 构造标称 84 +16 B 未归类（待证）；asm L245069 |
| 70 | 0x61294–0x613EC | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L245072 |
| 71 | 0x613EC–0x61544 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L245075 |
| 72 | 0x61544–0x6169C | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L245078 |
| 73 | 0x6169C–0x617F4 | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L245081 |
| 74 | 0x617F4–0x6194C | 344 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | asm L245084 |
| 75 | 0x6194C–0x61AA8 | 348 | `sub_43A770` | 未注解 344B 类（vtable 0x56AC70，2D 图文按钮）（A-） | 1 | 段长 348 = 构造标称 344 +4 B 未归类（待证）；asm L245087 |
| 76 | 0x61AA8–0x61AD0 | 40 | `sub_40CC60` | Inventory（40B，数据对象）（B） | 1 | asm L245090 |
| 77 | 0x61AD0–0x62028 | 1368 | `sub_4A12F0` | UIRoleDialog（1,368B）（A-） | 1 | asm L245094 |
| 78 | 0x62028–0x62588 | 1376 | `sub_4A12F0` | UIRoleDialog（1,368B）（A-） | 1 | 段长 1376 = 构造标称 1368 +8 B 未归类（待证）；asm L245097 |

**求和**：78 段，Σ = **402824** = 402,824（0x62588）。

## §2 七槽行为 ↔ 界面语义

vtable `off_56F29C`（asm L537911，ctor 末尾 L245101 写入本类表）：

| 槽 | 函数 | 界面语义 | 证据 | 级 |
|---:|---|---|---|---|
| 0 | `sub_445E70` | 页/索引切换通知器：写 [this+0x38]=arg，再以 0x3E8(1000) 调本类 OnMessage | 指令 | A |
| 1 | `sub_4AD140` | Render：载 UI\GameMainUI\Par_Effect\flare.tga | 资产串+指令 | A |
| 2 | `sub_4AD540` | Update：调 RenderSword（sub_4AAD90），用常量 220/460/500 | 指令 | A |
| 3 | `sub_43DE40` | 释放 [this+0x44] 的 gbRefObject 并清子控件（sub_445C10） | 指令 | A- |
| 4 | `sub_445B90` | 与 UIPushButton/UI3DCtrl/UIRoleDialog 等类同槽（基类 UIWnd 槽） | 名字 | C |
| 5 | `sub_4A7670` | scalar deleting destructor（~ios_base + 条件 operator delete） | 指令 | A |
| 6 | `sub_4ADC30` | OnMessage 大分发器：switch 19 case（1000–1018） | 指令 | A |

**七槽读法**：用户看到的「窗口打开→每帧转剑→点按钮→弹对话框」正好对应槽 1（Render 铺光效）、槽 2（Update 调 RenderSword）、槽 6（OnMessage 分发），槽 0 是页/索引变更的广播器（发消息 1000），槽 3 是关闭时释放场景引用与子控件，槽 5 是删除析构。槽 4 与基类同槽，语义待证。

## §3 OnMessage 的 1000–1018（19 分支）

入口 `sub_4ADC30`（asm L253248–255327）：`lea eax,[arg0-3E8h]` + `cmp eax,12h` + 二级表 `byte_4AF208`（asm L255341）⇒ switch 19 case。

| 消息 | 跳转点（行号） | 本类做了什么 | 对应用户操作（推断） | 级 |
|---:|---|---|---|---|
| 1000 | `loc_4ADC61`（L253276） | 页面初始化/刷新：清 8 页数组（edi 0..7 调 sub_4ACC10）、sub_4A8150/sub_4AC8B0，以事件 1908h 取数值写 [this+0x168] 并入 "%s %d" 缓冲 [this+0x68]，再 sub_4427C0 刷新文本控件 [this+0x16C] | 打开/切页：重置分页与按钮态，并刷新灵石数值文本 | A |
| 1001 | `loc_4ADEF0`（L253465） | 按 5 组 id 表（off_56F1CC/1E0/1A4/1B8/208，每组 5 个，指向运行时填的 byte_A005xx）逐个比对 arg4；命中且 [this+0x2D38C]==0 时先把 [this+0x5D9EC] 起 5 个按钮置不可用、调 sub_4A9ED0(索引)、播 wa001，再只启亮命中项 | 点选五行/属性按钮：切换选中态、载入对应剑/数据、播点击音 wa001 | A |
| 1002 | `loc_4AEA40`（L254537） | 同一批 5×5 组 id 比对；命中且 [this+0x62584]!=0 时用 dword_56F22C[eax*4]<<8 + byte_DC333C 取资源名 | 悬停/按下按钮时取该按钮对应的图标资源（用于预览或按钮贴图切换） | B |
| 1003 | `loc_4AEE35`（L254954） | 同一批 id 比对；[this+0x62584]!=0 时用 dword_56F21C<<8 + byte_DC333C；否则返回 1 | 按钮相关查询：按 id 取资源名，未激活时直接返回 | B |
| 1007 | `loc_4AF01E`（L255139） | [this+0x5554] = arg8（注解 m_CtrlRole） | 外部设置当前受控角色（谁在看这把剑） | A |
| 1008 | `loc_4AF03D`（L255152） | arg4 落在 0x0A00529 起 12 个 id（switch 12）内时，走 6 个 1,208B 对话框（首例 [this+0x5F360] 上 sub_43F560） | 对话框内部消息：确认/取消/翻页等（本类转给对话框对象处理） | A- |
| 1014 | `loc_4AE99B`（L254458） | [this+0x62584]!=0 且 arg4==byte_A00539（或 +7）时，用 dword_56F220<<8 + byte_DC333C 取资源 | 对话框按钮点击（按 id 区分两个按钮） | B |
| 1015 | `loc_4AE9E2`（L254489） | [this+0x62584]!=0 且 arg4==byte_A00539（或 +7） | 对话框按钮点击的另一个分支 | B |
| 1017 | `loc_4AE943`（L254427） | arg4==byte_A00539 时 [this+0x2BD30]=1 | 置「对话框打开/模态」标志（紧邻 0x2BD34 五按钮块之前） | B |
| 1018 | `loc_4AE96E`（L254442） | arg4==byte_A00539 时 [this+0x2BD30]=0 | 清「对话框打开/模态」标志 | B |
| 1004 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1005 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1006 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1009 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1010 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1011 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1012 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1013 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |
| 1016 | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |

**1000 与槽 0 的关系**：槽 0 `sub_445E70` 写页索引后即以 1000 回调本类 OnMessage ⇒ 「开窗/切页」不是外部调用，而是槽 0 广播、OnMessage 接收后刷新。

### §3.1 音效落点（`wa001/wa002/wa003/wa004`）

| 消息 | 跳转点 | 该 case 区域内的音效播放行 |
|---:|---|---|
| 1001 | `loc_4ADEF0`(L253465) | `wa001`@L253496、`wa004`@L253541、`wa003`@L253579、`wa003`@L253611、`wa004`@L253632、`wa004`@L253657、`wa004`@L253676、`wa003`@L253726、`wa003`@L253758、`wa004`@L253777、`wa004`@L253802、`wa004`@L253824、`wa001`@L253852、`wa001`@L253859、`wa004`@L253882、`wa001`@L253897、`wa004`@L253920、`wa001`@L253935、`wa004`@L253958、`wa001`@L253973、`wa004`@L253996、`wa001`@L254011、`wa004`@L254034、`wa001`@L254049、`wa004`@L254072、`wa001`@L254087、`wa004`@L254109、`wa001`@L254124、`wa003`@L254169、`wa003`@L254195、`wa001`@L254201、`wa001`@L254249、`wa004`@L254267、`wa004`@L254284、`wa001`@L254328、`wa004`@L254347、`wa001`@L254393 |
| 1008 | `loc_4AF03D`(L255152) | `wa004`@L255171、`wa004`@L255191、`wa004`@L255204、`wa004`@L255223、`wa004`@L255242、`wa002`@L255269、`wa002`@L255303 |

读法：音效是按「本 case 区域」就近落点统计的（区域=本 case 标签→下一个 case 标签），不是全局匹配；`wa002` 出现在 1008 区域（L255269/255303），`wa003` 同时出现在 RenderSword（L248446/248480/249356，剑身切换音）。

## §4 资产串 → 控件 → 界面行为

| 资产串 | asm 行 | 所属函数 | 落到分区 | 界面语义 | 级 |
|---|---:|---|---|---|---|
| `UI\\GameMainUI\\Communal\\Frame_Line.tg` | L250375 | `sub_4AB6B0` | #6 `0x5C38` | 分隔线 | 资产串 |
| `UI\\GameMainUI\\Communal\\TimeMoney.tga` | L250396 | `sub_4AB6B0` | #21 `0x6BF0` | 游戏时间/金钱条 | 资产串 |
| `UI\\GameMainUI\\Sword\\SwordRemark.tga` | L250513 | `sub_4AB6B0` | #32 `0x2BA74` | 剑说明底图 | 资产串 |
| `UI\\GameMainUI\\Sword\\SwordFrame.tga` | L250573 | `sub_4AB6B0` | #26 `0x2B5AC` | 剑展示框 | 资产串 |
| `UI\\GameMainUI\\Sword\\Sword_Feng.tga` | L250591 | `sub_4AB6B0` | 未定位（无固定成员写法） | 五行剑·风 剑身贴图 | 资产串 |
| `UI\\GameMainUI\\Sword\\Longjingshi.tga` | L250653 | `sub_4AB6B0` | 未定位（无固定成员写法） | 龙晶石（强化材料）图标 | 资产串 |
| `UI\\GameMainUI\\Sword\\yjfx` | L250659 | `sub_4AB6B0` | #34 `0x2BBA4` | 剑特效资源目录 | 资产串 |
| `UI\\GameMainUI\\Sword\\wulingControl.tg` | L250698 | `sub_4AB6B0` | #37 `0x2C6E4` | 灵石数值控件贴图 | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\shui_` | L250713 | `sub_4AB6B0` | #37 `0x2C6E4` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\shui_` | L250731 | `sub_4AB6B0` | #38 `0x2CD9C` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\shui_` | L250758 | `sub_4AB6B0` | #35 `0x2BD34` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\shui_` | L250778 | `sub_4AB6B0` | #36 `0x2C3EC` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\huo_l` | L250797 | `sub_4AB6B0` | #37 `0x2C6E4` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\huo_l` | L250817 | `sub_4AB6B0` | #38 `0x2CD9C` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\huo_P` | L250844 | `sub_4AB6B0` | #35 `0x2BD34` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\huo_P` | L250864 | `sub_4AB6B0` | #36 `0x2C3EC` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\lei_l` | L250881 | `sub_4AB6B0` | #37 `0x2C6E4` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\lei_l` | L250903 | `sub_4AB6B0` | #38 `0x2CD9C` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\lei_P` | L250930 | `sub_4AB6B0` | #35 `0x2BD34` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\lei_P` | L250950 | `sub_4AB6B0` | #36 `0x2C3EC` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\feng_` | L250968 | `sub_4AB6B0` | #37 `0x2C6E4` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\feng_` | L250989 | `sub_4AB6B0` | #38 `0x2CD9C` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\feng_` | L251016 | `sub_4AB6B0` | #35 `0x2BD34` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\feng_` | L251037 | `sub_4AB6B0` | #36 `0x2C3EC` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\tu_lu` | L251054 | `sub_4AB6B0` | #37 `0x2C6E4` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\tu_lu` | L251075 | `sub_4AB6B0` | #38 `0x2CD9C` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\tu_Po` | L251102 | `sub_4AB6B0` | #35 `0x2BD34` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\tu_Po` | L251122 | `sub_4AB6B0` | #36 `0x2C3EC` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\shui_` | L251145 | `sub_4AB6B0` | 未定位（无固定成员写法） | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\huo_p` | L251169 | `sub_4AB6B0` | #39 `0x2D094` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\lei_p` | L251193 | `sub_4AB6B0` | #39 `0x2D094` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\feng_` | L251222 | `sub_4AB6B0` | #39 `0x2D094` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\WuLingBtn\\tu_pe` | L251246 | `sub_4AB6B0` | #39 `0x2D094` | 五行灵石按钮（5 组状态图） | 资产串 |
| `UI\\GameMainUI\\Sword\\Positive` | L251256 | `sub_4AB6B0` | #43 `0x5D378` | 阳/正属性按钮 | 资产串 |
| `UI\\GameMainUI\\Sword\\Lunar` | L251280 | `sub_4AB6B0` | #44 `0x5D4D0` | 阴/月属性按钮 | 资产串 |
| `UI\\GameMainUI\\SWORD\\Data\\Sword.pol` | L251299 | `sub_4AB6B0` | #29 `0x2B774` | 剑模型 | 资产串 |
| `UI\\GameMainUI\\SWORD\\Data\\ljs.pol` | L251327 | `sub_4AB6B0` | #30 `0x2B8A8` | 灵石模型 | 资产串 |
| `UI\\GameMainUI\\Sword\\Data\\J131Src.tg` | L251346 | `sub_4AB6B0` | #45 `0x5D718` | 剑图标资源 | 资产串 |
| `UI\\GameMainUI\\Sword\\Data\\J131Dst.tg` | L251349 | `sub_4AB6B0` | #45 `0x5D718` | 剑图标资源 | 资产串 |
| `UI\\GameMainUI\\Sword\\Sword_Shui.tga` | L249420 | `sub_4AAD90` | #26 `0x2B5AC` | 五行剑·水 剑身贴图 | 资产串 |
| `UI\\GameMainUI\\Sword\\Sword_Huo.tga` | L249454 | `sub_4AAD90` | #26 `0x2B5AC` | 五行剑·火 剑身贴图 | 资产串 |
| `UI\\GameMainUI\\Sword\\Sword_Lei.tga` | L249486 | `sub_4AAD90` | #26 `0x2B5AC` | 五行剑·雷 剑身贴图 | 资产串 |
| `UI\\GameMainUI\\Sword\\Sword_Feng.tga` | L249520 | `sub_4AAD90` | #26 `0x2B5AC` | 五行剑·风 剑身贴图 | 资产串 |
| `UI\\GameMainUI\\Sword\\Sword_Tu.tga` | L249554 | `sub_4AAD90` | #26 `0x2B5AC` | 五行剑·土 剑身贴图 | 资产串 |
| `UI\\GameMainUI\\Equip\\ListFrame.tga` | L246150 | `sub_4A8770` | 未定位（无固定成员写法） | 列表外框 | 资产串 |
| `UI\\Flex\\Bar.tga` | L246224 | `sub_4A8770` | #51 `0x5E1D4` | （按文件名推定的资源） | 资产串 |
| `UI\\assistant\\Communal\\ListBoxSelPic.` | L246281 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Communal\\Scroll\\scrol` | L246288 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\assistant\\Communal\\ListBoxSelPic.` | L246362 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Communal\\Scroll\\scrol` | L246369 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\assistant\\Communal\\ListBoxSelPic.` | L246443 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Communal\\Scroll\\scrol` | L246450 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\assistant\\Communal\\ListBoxSelPic.` | L246524 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Communal\\Scroll\\scrol` | L246531 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\assistant\\Communal\\ListBoxSelPic.` | L246605 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Communal\\Scroll\\scrol` | L246612 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Sword\\List_Grid.tga` | L246694 | `sub_4A8770` | 未定位（无固定成员写法） | 装备列表格线 | 资产串 |
| `UI\\GameMainUI\\Equip\\Weapon` | L246721 | `sub_4A8770` | #48 `0x5D9EC` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Weapon2.tga` | L246734 | `sub_4A8770` | #48 `0x5D9EC` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Cloth` | L246744 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Cloth2.tga` | L246763 | `sub_4A8770` | #48 `0x5D9EC` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Hat` | L246773 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Hat2.tga` | L246792 | `sub_4A8770` | #48 `0x5D9EC` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Shoes` | L246802 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Shoes2.tga` | L246821 | `sub_4A8770` | #48 `0x5D9EC` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Adorn` | L246831 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\Adorn2.tga` | L246850 | `sub_4A8770` | #48 `0x5D9EC` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Equip\\ListFrame.tga` | L246880 | `sub_4A8770` | #56 `0x5E488` | 列表外框 | 资产串 |
| `UI\\GameMainUI\\Sword\\PurgeTitle.tga` | L246960 | `sub_4A8770` | #54 `0x5E358` | 熔炼（提纯）页标题 | 资产串 |
| `UI\\assistant\\Communal\\ListBoxSelPic.` | L247006 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Communal\\Scroll\\scrol` | L247013 | `sub_4A8770` | 未定位（无固定成员写法） | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Sword\\List_Grid.tga` | L247095 | `sub_4A8770` | 未定位（无固定成员写法） | 装备列表格线 | 资产串 |
| `UI\\GameMainUI\\Communal\\SortPrice` | L247112 | `sub_4A8770` | #72 `0x61544` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Sword\\SortGu` | L247133 | `sub_4A8770` | #73 `0x6169C` | 按估值排序按钮 | 资产串 |
| `UI\\GameMainUI\\Communal\\SortPrice` | L247155 | `sub_4A8770` | #74 `0x617F4` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Sword\\SortGu` | L247177 | `sub_4A8770` | 未定位（无固定成员写法） | 按估值排序按钮 | 资产串 |
| `UI\\Flex\\SmallBar.tga` | L247198 | `sub_4A8770` | #46 `0x5D944` | 小弹性条 | 资产串 |
| `UI\\Flex\\BigBar.tga` | L247221 | `sub_4A8770` | #47 `0x5D998` | 大弹性条 | 资产串 |
| `UI\\GameMainUI\\Sword\\EquipFlag.tga` | L247257 | `sub_4A8770` | 未定位（无固定成员写法） | 装备页标记 | 资产串 |
| `UI\\GameMainUI\\Sword\\PurgeFlag.tga` | L247280 | `sub_4A8770` | 未定位（无固定成员写法） | 熔炼页标记 | 资产串 |
| `UI\\GameMainUI\\MUIDialog\\Normal\\Yes` | L247296 | `sub_4A8770` | #70 `0x61294` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\MUIDialog\\Normal\\No` | L247317 | `sub_4A8770` | #71 `0x613EC` | （按文件名推定的资源） | 资产串 |
| `UI\\GameMainUI\\Par_Effect\\flare.tga` | L252465 | `sub_4AD140` | 未定位（无固定成员写法） | 剑光/粒子光效 | 资产串 |

**读法**：Sword 目录下 `Sword_Shui/Huo/Lei/Feng/Tu.tga` 是五行剑的贴图，在 `RenderSword`（`sub_4AAD90`）里按元素索引取用；
`SwordRemark/SwordFrame/Longjingshi/wulingControl` 与 `WuLingBtn\*` 在 `InitSwordUI`（`sub_4AB6B0`）里装载，分别铺说明底图/边框/灵石/五行按钮。
`Battle` 类资产（`List_Grid/PurgeTitle/SortGu/EquipFlag/PurgeFlag`）在列表与熔炼页。

## §5 与 493,156B 宿主（g_SceneBuf / Scene）的关系

- SwordUI 由场景 UI 构建器 `sub_4A4220`（asm L240192，调用方 `sub_44F130`@L122442）创建：`push 62588h`（L240548）→ `call sub_4A6F10`（L240558）→ 存 `[esi+2AFC8h]`（L240568）。
- 同一构建器按固定顺序建四类面板并各存一槽：MainPropUI→`+2AFC0h`、EquipUI→`+2AFC4h`、SwordUI→`+2AFC8h`、LineupUI→`+2AFCCh`（store 行 L240532 / 240550 / 240568 / 240586；每槽存的是**上一个**已构造对象，见 asm 顺序）。
- 宿主就是 **Scene**：`g_SceneBuf`（`byte_C21FE8`）是 Scene 数组基址，体在 asm **L52926–L52931**：`mov esi, offset byte_C21FE8` / 循环 `call sub_41F8C0` / `add esi, 78664h` / `cmp esi, offset byte_D8B314` ⇒ 元素步长 0x78664=**493,156B**、3 个元素；`data/annotations/structs/Scene.json` 记 `??_L(g_SceneBuf,3,0x78664,ctor=本函数,dtor=Close)`。SwordUI 的 402,824B 是 Scene 里 `[+2AFC8h]` 槽指向的对象，不是 Scene 本身。
- **从哪进入**：不是从某个子面板钻进去，而是场景 UI 层一次性建好、按需显示/激活；「打开」表现为槽 0 广播 1000 → OnMessage 刷新页面（§3）。

## §6 命名候选（只给候选 + 独立证据，不裁决归属）

### §6.1 有候选：注解在同偏移已有成员名（名字级，可沿用但不升级）

| 分区 | 形状（构造器） | 注解同偏移成员 | 类型 | 级 |
|---:|---|---|---|---|
| #2 `0x16C` | 文本/图片框 | `m_ljsNumber` | `UIStatic` | 名字 |
| #5 `0x5BA0` | 文本/图片框 | `GuVal` | `int` | 名字 |

### §6.2 无候选：注解没有同偏移成员（只写形状 + 构造器 + 证据，名字留待证）

| 形状（构造器） | 段数 | 涉及分区 | 段长 vs 构造标称 | 注解临近成员（仅线索） | 级 |
|---|---:|---|---|---|---|
| 文本/图片框（`sub_4422E0`，标称 152B） | 23 | #6、#7、#8、#9、#20、#21… | = 标称 152B | `m_TimeMoney` @0x5C48（+16） | 待证 |
| 图文按钮（`sub_43A770`，标称 344B） | 16 | #10、#11、#12、#13、#14、#15… | = 标称 344B | 无 | 待证 |
| 文本/图片框（`sub_4422E0`，标称 152B） | 2 | #19、#67 | 168B = 标称 152 +16 未归类（待证） | 无 | 待证 |
| 进度条（`sub_439030`，标称 308B） | 2 | #29、#30 | = 标称 308B | 无 | 待证 |
| 图文按钮（`sub_43A770`，标称 344B） | 1 | #34 | 400B = 标称 344 +56 未归类（待证） | 无 | 待证 |
| 图文按钮（`sub_43A770`，标称 344B） | 1 | #44 | 584B = 标称 344 +240 未归类（待证） | 无 | 待证 |
| 特效对象（`sub_4A6730`，标称 428B） | 1 | #45 | 556B = 标称 428 +128 未归类（待证） | 无 | 待证 |
| 条/滑条（形待裁）（`sub_43D830`，标称 84B） | 3 | #46、#47、#51 | = 标称 84B | `m_StrRc` @0x5D940（-4） | 待证 |
| 列表对话框（`sub_43DFC0`，标称 1208B） | 5 | #59、#60、#61、#62、#63 | = 标称 1208B | 无 | 待证 |
| 列表对话框（`sub_43DFC0`，标称 1208B） | 1 | #64 | 1224B = 标称 1208 +16 未归类（待证） | 无 | 待证 |
| 条/滑条（形待裁）（`sub_43D830`，标称 84B） | 1 | #69 | 100B = 标称 84 +16 未归类（待证） | 无 | 待证 |
| 图文按钮（`sub_43A770`，标称 344B） | 1 | #75 | 348B = 标称 344 +4 未归类（待证） | 无 | 待证 |
| 背包数据（`sub_40CC60`，标称 40B） | 1 | #76 | = 标称 40B | 无 | 待证 |
| 角色对话框（`sub_4A12F0`，标称 1368B） | 1 | #77 | = 标称 1368B | 无 | 待证 |
| 角色对话框（`sub_4A12F0`，标称 1368B） | 1 | #78 | 1376B = 标称 1368 +8 未归类（待证） | 无 | 待证 |

- 有候选 2 个（全是「注解同偏移成员名」，属**名字级**证据，只能作线索；注解 134 员全部 `unverified`）。
- 无候选按「形状 + 元素尺寸」归组列出，不逐段重复行；名字留「待证」，等 #69 落位卡与归属卡处理。
- 禁数字后缀；`m_unk_0xNNN` 只在确实要占位时用，本表不预填。

## §7 复现命令与自检

```bash
# 生成器（读 asm + 注解，写本报告；不改注解、不跑管线）
python3 docs/ui-inventory/2026-11-27-swordui-ui-semantics-gen.py
# 分区求和
python3 -c "import json;d=json.load(open('data/annotations/structs/SwordUI.json'));print(d['binary_size'])"
```

生成器内置断言（不满足即退出、不写稿），本机实跑值：

1. ctor 分区逐段连续，Σ 段长 == 402,824（本机实跑：78 段，Σ=402824）；
2. 每段长度 > 0，且相邻段首尾相接；
3. vtable `off_56F29C` 恰 7 槽；
4. OnMessage 分支表恰 19 case（10 个显式 + 9 个 default）；
5. 本报告所有 asm 行号由生成器在 `original/PAL3.exe.asm` 里定位**现行求得**（`find_proc` + 正则窗口，命中 0 次或多次即断言失败），不手写。

| 断言 | 期望 | 本机实跑 |
|---|---|---|
| ctor 分区段数 | — | 78 |
| Σ 段长 | 402,824（0x62588） | 402824 |
| 相邻段空隙 | 全 0 | 0 处非 0 |
| vtable 槽数 | 7 | 7 |
| OnMessage case | 19（1000–1018） | 19 |
| 资产串 | — | 83（未定位 26） |
| 表格列数一致 | 0 处不符 | 见下方命令 |

列数与确定性检查（落盘后逐表执行）：

```bash
python3 - <<"PY"
import re
p = "docs/ui-inventory/2026-11-27-swordui-ui-semantics.md"
blocks, cur = [], []
for line in open(p, encoding="utf-8"):
    if line.startswith("|"):
        cur.append(line.rstrip())
    elif cur:
        blocks.append(cur); cur = []
if cur: blocks.append(cur)
bad = [b for b in blocks if len({x.count("|") for x in b}) > 1]
print("tables", len(blocks), "col_mismatch", len(bad))
PY
```

## §8 未决与下一步

1. **槽 4 `sub_445B90`**：不是独立 proc 起点，与 UIWnd 各子类同槽；语义待证（需从调用点或 IDB 类型读）。
2. **344B 类（`sub_43A770`，vtable 0x56AC70）**：SwordUI 里共 19 个实例（`0x5E98`、`0x5FF0`、`0x6148`、`0x62A0`、`0x63F8`、`0x6550`、`0x66A8`、`0x6800`、`0x6958`、`0x2BBA4`、`0x2D390`、`0x5D378`、`0x5D4D0`、`0x61294`、`0x613EC`、`0x61544`、`0x6169C`、`0x617F4`、`0x6194C`），类名未注解；与 #67 G3 的「1,208B 列表对话框」是同一批待命名物。
3. **1,208B 类（`sub_43DFC0`，vtable 0x56AD40）**：本类 6 个（0x5F360…0x60AF8），OnMessage 1008 按 `arg4-0x0A00529` switch 12 选例派发（首例 `[5F360]`）；六例是否为六个互斥列表页，须与 #69 对齐。
4. **84B 条类（`sub_43D830`，vtable 0x56ACFC）**：注解把 0x56ACFC 记在 `UI3DCtrl`（308B）名下，但该 ctor 写 `+0x44/+0x48=32`（tile 宽高）且段长 84B，与 `UIFlexBar` 形状一致 ⇒ 形状/表名冲突，交归属卡裁决，本卡不裁。
5. **注释 vs ctor 的偏移差**：`m_WSkill FightSkill[28]` 注解 0x22C，ctor 实际从 0x224 起（步长 0x2F8，28 项），差 8B；`m_btnPar[16][7]`=112 元素，ctor 实际 128×584 两池（0x6C88/0x19088，各 74,752B）——与 #63 C1 同类问题，落位时按 ctor 实数。

## §9 边界自证

```
$ git status --short pal3/src asm/pal3
（无输出）
$ git status --short data/annotations/structs
M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
$ git status --short | head
M README.md
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
 M data/status/adjudication_queue.json
 M data/status/bases_adjudications.json
 M data/status/evidence_ledger.json
 M data/status/n22_pair_closure.json
 M data/status/pal3_registry.jsonl
 M data/status/s4_baseline.json
```

- 本卡未运行 `pipeline/cli.py` 任何子命令。
- `docs/ui-inventory/` 此前整目录未跟踪（`git ls-files docs/ui-inventory` = 0），故新增文件表现为 `?? docs/ui-inventory/`。
- 生成器：`docs/ui-inventory/2026-11-27-swordui-ui-semantics-gen.py`（本文件即其输出）。
