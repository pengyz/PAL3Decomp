# UIGameFrm 子对象 span 界面语义底稿（服务 #31 落位命名）

- 任务：#32（`tsk_01M8CC6FM93TYGXBKYH9J6`），写出人 知微（UX）
- 产出日期：2026-11-27
- 写面：`docs/ui-inventory/`（本文件为唯一新增）
- 上游：#26 oracle《UIGameFrm 预期基准》（`docs/audit/2026-11-26-uigamefrm-expectation-baseline.md`）、#17《UITitle_JDHY 双布局取证》、#18《SaleUI 残留段取证》

## §0 声明、证据分级与统计口径

### §0.1 只读声明

本卡**只做界面侧证据整理**：

- 未修改任何 annotation（`data/annotations/**` 一行未动）；
- 未运行 `pipeline/cli.py` 任何子命令（apply / export / codegen / probe / match 全未跑）；
- 未修改生成树（`pal3/src`、`asm/pal3` 未动）；
- 未写 `data/status/`；
- **不裁决命名、不裁决归属**：本文给的是「这一段在界面上是什么」，成员名候选只作实施卡的选项。

### §0.2 证据四级（本文每条结论都标级）

| 级别 | 含义 | 本文典型来源 |
|---|---|---|
| `code` | 反汇编/反编译直接可读的构造链、字段写入、调用序 | `original/PAL3.exe.asm` 行号 |
| `string` | 代码里直接引用的资产路径、格式串 | `"ui\dlg\selbk.tga"`、`"g_story"` |
| `name` | 已有注解/命名表/类名标签（**不可单独作为事实**） | `data/annotations/structs/*.json`、`asm/pal3/pal3_names.json` |
| `inferred` | 由上述证据合理推出，但二进制不能直接读出的界面用途 | 本文「用途」栏 |

规则：`name` 级不能升级成 `code` 级；标成 `inferred` 的结论在后续引用里不得当作事实（这是我在 #24/#27 复盘里写下的一条纪律）。

### §0.3 统计口径

- 「构造点」= `UIGameFrm::InitUIComponents`（`sub_44F130`，`asm` 行 122358 起）里对该 span 的调用行，以及 `~UIGameFrm`（`sub_44F050`，122299–122348）的对应析构行。
- 「访问」只统计 `this` 指向 `UIGameFrm` 时的 `[<reg>+esi+disp]` 形态，且按 `add/lea esi` 重定基当场换算（#27 的教训：不锁基址会把别人的对象算进来）。
- 全程用 `esi = UIGameFrm*`；Render 等方法 this 在其它寄存器时单列（本文涉及的子对象方法都以 `ecx` 传 this）。
- 「span 长度」以 #26 oracle 的 ctor/dtor 闭合为准，本文复核到指令级。

## §1 输入现状

### §1.1 七段骨架（#26 oracle 给定，本卡复核）

| # | 起点 | 长度 | #26 oracle 给的形态 | 当前注解在这一点写了什么（name 级） | 本卡复核（code 级） |
|---|---|---|---|---|---|---|
| 1 | `0x104` | 96 | UICaption | `m_nInit UIWnd *`（unverified） | ✅ 96B，vtable `0x56AFB0`；**注解名与二进制不符**（见 §2.1、E9） |
| 2 | `0x164` | 76 | RoleCameraCtrl | `m_nSaveSlot int`（unverified） | ✅ 76B，vtable `0x56B120`；**注解名与二进制不符**（见 §2.2、E9） |
| 3 | `0x290` | 1488 (0x5D0) | UIListBoxDialog 复合体 | **未声明**（census 里 `0x290–0x2d8` 72B 是洞） | ⚠️ 不是 72B 的 UIListBox，而是 1488B 复合体（见 §3） |
| 4 | `0x860` | 5×352 = 1760 | 5 元素数组，元素 352B（UIHeadDialog） | **未声明** | ✅ 5 个 352B 头像小窗（见 §2.4） |
| 5 | `0xF40` | 1108 (0x454) | UISceneMap（globals）/ dtor 名 `RoleAtt` | **未声明** | ⚠️ 长度二义：1108（span）vs 1012（globals 类型尺寸），差 96B，见 §2.5、E3 |
| 6 | `0x1394` | 9520 | UITitle | **未声明** | ✅ 9520B，vtable `0x56AFD4`（code） |
| 7 | `0x38D0` | 6×2272 = 13632 | UIEmote[6] | `m_aItemData int`（unverified） | ✅ 6 槽池，vtable `0x56B044`；**注解名与二进制不符**（见 §2.7、E9） |

> 说明：上表第 4 列是 #26 的**形态描述**（不是已落地的注解成员名）；第 5 列是**当前 `UIGameFrm.json` 63 员里真实存在的东西**——七段里有三段（`0x290`/`0x860`/`0xF40`/`0x1394`）根本没声明，三段（`0x104`/`0x164`/`0x38D0`）写了与二进制不符的名字。这两类都是 #31 落位时要处理的输入现状，本卡只如实记录、不改。

- 析构逆序（code，`sub_44F050`）：`??_M(0x38D0,0x8E0,6,sub_44E5E0)`@122312–122318 → `sub_44ACE0`(+0x1394)@122319–122321 → `sub_450EB0`(+0xF40)@122322–122324 → `??_M(0x860,0x160,5,sub_450390)`@122325–122331 → `sub_451900`(+0x290)@122332–122334 → `sub_450AD0`(+0x164)@122335–122337 → `sub_44A7F0`(+0x104)@122338–122340 → `ios_base::~ios_base`@122343。与构造顺序严格互为逆序，七段边界由此闭合。

其余非本卡范围（引用 #26，不改）：`0x1B0` 224B 无写点、`0x38C4` 12B 对齐、`0x6E10`/`0x6E14`/`0x6E18` 三个外来指针、类尾 80B（`0x6E1C` 之后，无证据）。

### §1.2 实例前提（先查实例，避免重复 MagicUI 的教训）

- 类尺寸 28,268(0x6E6C) **没有** `operator new` 立即数可对：全 `asm` 搜 `6E6Ch`/`28,268` 无分配点，UDT 存在循环引用 ⇒ 尺寸只能证 `≥0x6E1C`（#26 结论，本卡复核一致）。
- 但实例本身是硬的：`g_gamefrm = 0x00DB9FD0`（`globals.json` 记 type `UIGameFrm`、category `anchor_object`），`asm` 里 `mov ecx, offset dword_DB9FD0` 大量出现（首处 asm:6426），且七个子对象由 `sub_44F130` 在其上逐一构造 ⇒ **与 MagicUI（合成类、无实例）不同型**。
- 因此本卡只讨论「这些子对象在界面上是什么」，不讨论「UIGameFrm 自身是不是一个窗口」（#31 的裁决范围）。

## §2 七段逐段：构造点 / 形态 / 用途

> 表格列：**形态**只写二进制能读出的（画什么、几个、多大、用什么资产、被谁驱动）；**用途**是界面解释（inferred）。

### §2.1 `0x104` UICaption（96B）——`caption\*.tga` 贴图逐行揭示层

- 构造：`sub_44F130` 里 `lea edi,[esi+104h]` + rect `{0, 0x32, 0x2F8, 0x258}` + 虚槽 `[edx+0x10]`(Create) @asm 122567–122579，随后 `call [edx]`(Show) @122583（code）。
- 构造器 `sub_44A790`（115839）：双 vptr（主 `0x56AFB0`、次 `0x56AFA4`@+0x44），`[+0x54]=1`（行高初值）（code）。
- 绘制 `sub_44A870`（115953，vtable slot1）：判 `[+0x38]`（数据就绪）/`[+0x4C]`（m_tex）/`[+0x50]`（m_numline>0）后，`for(i=0;i<m_curline;i++) sub_44AA20(i, 0xFF)` 逐行整亮绘制，再把 `m_curline` 那一行按 `m_linetime/flt_56AFA0*flt_56A638` 换算的 alpha 画一遍（code）。
- 推进 `sub_44A820`（115909，vtable slot2）：每帧 `m_linetime += arg0`；超过 `flt_56AFA0` 就 `m_curline++`、`m_linetime=0`（code）。
- 文本/纹理设置入口 `sub_44A970`（116074–116130）：`[+0x54]=0x2A`(42 行高)、`[+0x50]=arg_4`(行数)、按 `arg_0` 取纹理 `gbTexture::LoadTexture` 存 `[+0x4C]`、清 `m_curline/m_linetime`、按纹理 `[+0x1C]`（高度）调整 `[+0x1C]`，末尾 `call [eax]`(Show)（code）。
- **业务入口已找到（code+string）**：脚本 opcode `sub_437B20`（proc 86495，`DATA XREF sub_4329B0+A31`）取 2 个脚本参数——第 1 参字符串经 `sprintf("caption\\%s.tga")`@86513 拼成贴图名、第 2 参整数当行数，`this = offset dword_DBA0D4`@86522 调 `sub_44A970`。而 `dword_DBA0D4 = 0x00DB9FD0 + 0x104 = g_gamefrm+0x104` ⇒ **就是本段的 UICaption**，脚本可以直接往这里塞一张 `caption\<名字>.tga` 并指定行数。
- **形态（code）**：一块 760×550（rect y 50–600）的区域，显示**一张 `caption\*.tga` 贴图的第 0..N 行**，行高 42（`sub_44A970` 里写死 `0x2A`），逐行揭示、当前行按 `m_linetime` 淡入。
- **用途（inferred，证据已较强）**：剧情过场插图/字幕图——脚本用「图片名 + 行数」驱动，图从 `caption\` 目录取，按行自上而下展开。依据：`caption\%s.tga` 格式串 + 脚本双参 + 行高/行数 + 覆盖主视区；残余缺口：`dword_DBA118`（同一 opcode 尾部的第二个全局）是什么，见 E1。

### §2.2 `0x164` RoleCameraCtrl（76B）——3D 预览取景框 + 说明文本

- 构造：`sub_44F130` 里 `lea ecx,[esi+164h]` + `call sub_450B30` @asm 122549–122550（code）。
- `sub_450B30`（125081 起）：`UIWnd::Create`@125109，用 `"ui\flex\note"` → `sub_4450A0`（UITextArea）建在 `+0x48`@125110/125117，再 `sub_445FA0`/`sub_445910`/`sub_445860`（code/string）。
- 注解成员（name）：`m_pTextArea UITextArea*@0x48`，方法 `SetTargetDistance/InitViewSlots/SetViewPosition/ComputeViewVector`。
- **形态（code）**：一个带 UITextArea 的取景/相机控制对象，方法名是「目标距离/视点槽/视点位置/视线向量」。
- **用途（inferred）**：角色或物品的 3D 预览框（可拉近/旋转），右侧或下方配说明文字。依据：`"ui\flex\note"`（与 §3 的选择框说明文本同一套件）+ 相机方法族；下一步取证：`SetViewPosition` 的调用者（哪个界面切进去看角色）⇒ 缺口 E2。

### §2.3 `0x290` 1488B 复合体——带列头与说明文本的选择列表对话框

见 §3 专章（它是本卡最需要解释的一段）。

### §2.4 `0x860` UIHeadDialog[5]（5×352B）——五个角色头像/姓名小窗

- 构造：`sub_44F130` 里 `lea edi,[esi+860h]` + 循环：`sub_4503D0(id 0x3EA, w=180, h=50, 0, "ui\dlg\headbk.tga")` @asm 122512–122521，再 `sub_450550(ebp)`（写入角色）+ `call [edx]`（Create），`add ebp,2200h`、`add edi,160h`、`cmp ebp, offset dword_C10960` ⇒ 5 次（code/string）。
- `sub_4503D0`（124247）：`[+0x54]=w(180)`、`[+0x58]=h(50)`、`[+0x5C]=TextureLib 取 "ui\dlg\headbk.tga"` 后 `LoadTexture`（code）。
- `sub_450550`（124424）：只 `mov [ecx+50h], arg0` ⇒ 写入 `m_role`（code）。
- 注解逐字段吻合（name）：`m_role@0x50`、`m_width@0x54`、`m_height@0x58`、`m_bktex@0x5c`、`m_text char[256]@0x60`、`baseclass2 PalScriptWaitObj@0x48`。
- 绑定源：`dword_C05F60` 步长 `0x2200`、止 `dword_C10960`（5 项）；`0x2200` 与另一处 `sub_40C230` 遍历角色对象用的步长一致（code）。
- **形态（code）**：5 个 180×50 的小窗，背景统一 `headbk.tga`，每个绑定一个角色对象并带 256B 文本缓冲。
- **用途（inferred）**：主界面队伍成员条（头像 + 姓名/状态台词）。依据：5 个固定槽 + 角色对象绑定 + 小窗尺寸 + 主框架持有；下一步取证：`m_text` 的写入者（是否被 PalScript 写角色台词）⇒ 缺口 E4。

### §2.5 `0xF40` UISceneMap（1108B，注解 1012B）——场景地图/罗盘面板

- 构造：`sub_44F130` 里 `lea edi,[esi+0F40h]` + `sub_450F90(id 0x3E9(1001), rect, "ui\dlg\bigbk.tga", 0)` @asm 122496–122506，`call [eax]`（code/string）。
- `sub_450F90`（125569 起）：`"ui\flex\dlg"`→`sub_4450A0` 建于 `+0x50`@125596、`+0x1B4`、`sub_446010`；`"ui\scene\page"`→`sub_43A4C0`@125665 + `sub_43A4B0` + `sub_4517A0`（code/string）。
- 注解成员（name）：`m_probe UIButton@0x44`、`m_base UIStatic@0x19c`、`m_compass UIStaticEX@0x234`、`m_mapbk UIStaticFlex@0x2ec`、`m_icons UITextureArray@0x3ac`、`m_state int@0x3f0`；方法 `LoadCompass/CheckCompassDir/GetSceneInfo/SetCurrentMapID/ShowPage`。
- 实际调用：`dword_DBAF10`（=g_gamefrm+0xF40）在 asm:39262–39271 先 `sub_451200("%s_3" 拼出的页名)` 再 Show、再 `call [eax+8]`（code）；另有 asm:39591、83566 等处（未全部展开）。
- 析构 `sub_450EB0`（125489–125547）：`[esi]=0x56B14C`（主 vptr）、`[esi+0x48]=0x56B140`（次 vptr，3 槽表，writer 是 `UISceneMap::Init`），然后按序拆内部子对象 `+0x350`（`??1stdiobuf@@UAE@XZ_1`，**借标，实为该地址对象的析构器**）、`+0x2B8`（`sub_442390`=UIFrameContainer）、`+0x250`（`sub_453030`）、`+0x1B4`（`sub_4433C0`）、`+0x110`（`sub_43A1F0`）、`+0x50`（`sub_445010`=UITextArea），最后基类 `sub_43BBB0`（code）。
- 这就是 1108 vs 1012 的来历：这一段是**带 6 个内部子对象的复合面板**（`+0x50/+0x110/+0x1B4/+0x250/+0x2B8/+0x350`），而 globals 的 `UISceneMap`(1012) 只覆盖其中一部分 ⇒ 差 96B 不是对齐误差，是类型边界画错（E3）。
- **形态（code）**：大地图底图 `bigbk.tga` + 场景页 `ui\scene\page` + 罗盘/指示针 + 图标数组 + 翻页。
- **用途（inferred）**：世界/场景地图面板，按场景名切页并显示当前位置/方向。依据：页名字符串 `"%s_3"` + 罗盘成员 + `ui\scene\page` 资产 + `bigbk` 全屏底板；下一步：`SetCurrentMapID` 的参数来源（哪个脚本/入口）⇒ 缺口 E5。

### §2.6 `0x1394` UITitle（9520B）——标题卡（文本 + 立绘 + 旗标 + 按钮）

- 构造：`sub_44F130` 里 `lea ecx,[esi+1394h]` + `call sub_44ADE0` @asm 122552–122553（code）。
- `sub_44ADE0`（InitRoles，116472）：建三面旗 `"UI\Assistant\Deal\FlagT.tga"`@116514、`FlagM.tga`@116533、`FlagB.tga`@116554；三个原始按钮 `"SubGame\HockShop\Control\rawbtn"`→`sub_43AFA0` @+0x374/+0x4CC/+0x624@116563/116583/116603；4 组 `UIRoleDialog`（`sub_4A16C0`+`sub_4A14D0`）@+0x77C/+0xCEc/+0x1244/+0x179C（code/string）。
- 文本入口：脚本回调 `sub_4369C0`（`DATA XREF sub_4329B0+C72`）取 4 个脚本参数（`sub_434C00`），把字符串（`+4`）与三个整数传给 `sub_44B630`（code）。
- `sub_44B630`（117189）：串拷进 `+0x1CFC`、三个 int 存 `+0x2510/+0x2514/+0x2518`、`call [edx+0x18]` 带 `(0x3E8=1000, 1, 0)`、`sub_44B470`（起特效）、置 `+0x2528=1`（code）。
- `sub_44B0F0`（Update，116720）：用 `"\n          %s%d%s"`@116762 与 `"g_story"`@116901 格式化（code/string）。
- **形态（code）**：一张标题卡 —— 1 段文本 + 3 个整数 + 4 个 UIRoleDialog 立绘 + 3 面旗标 + 3 个原始按钮 + 特效计时。
- **用途（inferred，两候选并列，不裁决）**：
  1. 剧情/事件标题卡：`g_story` 表 + `"\n %s%d%s"`（类型 + 编号 + 文本）+ 立绘，像章节/事件开场。
  2. 交易/当铺标题卡：`UI\Assistant\Deal\Flag*` + `SubGame\HockShop\Control\rawbtn` 都是交易/当铺模块资产。
  - 两者冲突点：类名标签 `UITitle`（name 级）与资产族（string 级）不一致 ⇒ 缺口 E6，交给归属裁决卡，不在本卡结论里选边。
  - 旁证（`name` 级，但可作方向）：`globals.json` 里 `0x00dbb364 g_CCBEditorInst`（type `CCBEditor`、9624B）的 `source` 自己写着「窗口切片定谳20261120: 该地址=g_gamefrm 内部子对象窗口(布局锚点表精确互证: +0x1394=UITitle段(CCBEditor型=另一切片误型))」⇒ 连全局表都承认这一段的 `CCBEditor` 类型是误型；本卡的 `code` 级证据（dtor 写 `0x56AFD4`、9520B 闭合、InitRoles 资产）与之一致。
  - 另注：`g_CCBEditorInst` 记 `binary_size 9624`，与 9520 差 104B；两数不能同时为真 ⇒ 一并交给 E6。

### §2.7 `0x38D0` UIEmote[6]（6×2272B）——六槽角色动作/表情动画池

- 构造：`sub_44F130` 里 `lea edi,[esi+38D0h]` + `mov ebp,6` 循环 `sub_44E660(edi, esi)` @asm 122483–122489，`add edi,8E0h`（code）。
- `sub_44E660`（InitItems，121553）：只 `UIWnd::Create`@121619 + `sub_445FA0`（设矩形），**无资产**（code）。
- 池分配器 `sub_44FF20`（123705–123733）：扫 `[ecx+3908h]`（=0x38D0+0x38）步长 `0x8E0`、最多 6 次，取第一个 `[slot+0x38]==0` 的空槽返回 `0x38D0+idx*0x8E0`（code）。
- 注解成员（name）：`m_ani UIAnimateCtrl[13]@0x50`、`m_sub48@0x48`、`m_role@0x8a4`、`m_loopcount@0x8a8`、`m_nLoop int[13]@0x8ac`，bases `scScriptInstance` + `GameObject`。
- **形态（code）**：6 个 2272B 槽，槽内 13 个动画控件 + 角色指针 + 循环计数；有空槽就被脚本占走。
- **用途（inferred）**：角色动作/表情播放池（同一时刻最多 6 个并发动作/表情）。依据：槽空判定 + 13 路动画 + 绑定角色 + 脚本基类；下一步：`m_ani` 的播放调用者（`sub_44E980` 一类）⇒ 缺口 E7。

## §3 `0x290` 复合体专章（1488B）

### §3.1 内部布局（code + name，两侧吻合）

| 相对偏移 | 内容 | 证据 |
|---|---|---|
| `+0x00` | 主 vptr `0x56B178` | `sub_451900`：`mov [esi], offset off_56B178`（126548） |
| `+0x48` | 次 vptr `0x56B16C`（同时是三层虚基的折叠点 `0x56A9C0`） | `lea edi,[esi+48h]`+`mov [edi],offset off_56B16C`（126547/126549）；末尾 `mov [eax], offset off_56A9C0` |
| `+0x58` | 列表子对象（1208B，UIListBox 尺寸） | `lea ecx,[esi+58h]`+`call sub_43E120`（126553–126555）；构造侧同名调用 `sub_43E560/43F690/43E330/43F640` |
| `+0x510` | UITextArea（192B，`ui\flex\note`） | `lea ecx,[esi+510h]`+`call sub_445010`（126550–126552）；构造侧 `sub_4450A0`@126610 |
| 尾部 | `0x5D0` 闭合到 `0x860` | `0x290+0x5D0=0x860`（code）；dtor 最后 `call sub_43BBB0`（UIFrameWnd 基析构） |

- 构造 `sub_451980`（126579 起）：`UIWnd::Create`@126601；`"ui\flex\note"`→`sub_4450A0`(UITextArea) @126602/126610 建于 `+0x510`；`lea edi,[esi+58h]` 列表：`sub_43E560("_seldlg")`（设列头）@126639、`sub_43F690`（设条目数据）、`sub_446010`、`sub_43E330("ui\scene\SelPic.tga")`（选中图）@126670、`sub_43F640`（code/string）。
- 创建参数：`id 0x3F3`(1011)、rect `{0,0,414,125}`、底图 `"ui\dlg\selbk.tga"`@122533、owner=UIGameFrm（code/string）。

### §3.2 界面解释（本卡要回答的「道具栏/技能栏/对话记录？」）

- 结论：**都不是**。它是**通用「选择列表」对话框**：一个带列头（`_seldlg` 家族命名）、条目数据、选中图（`SelPic.tga`）与说明文本（`ui\flex\note`）的列表窗，尺寸 414×125（小窗，不是道具栏/技能栏那种整屏网格）。
- 实际被谁用：`dword_DBA260`（=g_gamefrm+0x290）在 `sub_426EB0` 里 asm:61006–61046 的用法是——`sub_451AD0`（清空列表）→ 4 次 `sub_451AF0(sub_430570(dword_8ACD30, "throw0"/"throw1"/"throw10"/"throw100"))`（加 4 个条目）→ `call [edx]`（Show），随后 `mov byte ptr [esi+50h], 2`（code/string）。
- 条目内容 `throw0/throw1/throw10/throw100` 是从 `dword_8ACD30`（脚本/文本表）里取出的条目名 ⇒ **用途候选：投掷/数量选择（选项 0/1/10/100）**（inferred）。
- 另有 asm:84311–84331 处使用（未展开原文，列缺口 E8）。
- 为什么它不是「道具栏/技能栏」：道具/技能面板在本工程里是 `MainPropUI`/`MainEquipUI` 一类的独立大类（各有 20 万字节级的自有结构），而这一段只有 1488B，装不下网格 + 滚动 + 分页；且它的资产全是「选择框」套件（selbk/SelPic/列头/说明文本）。

## §4 UITitle 与 #17 的 Note_Item：形态与用途

- `UITitle`（9520B，`0x1394`）形态见 §2.6：标题卡（文本 + 3 整数 + 4 立绘 + 3 旗标 + 3 按钮 + 特效）。
- **与 #17 的 `Note_Item[36]` 的关系**：#17 证的是**另一个类** `UITitle_JDHY`（尺寸 290,488、`Note_Item[36]@0x262C8`、由 `EquipUI::Init` 建），**不是** UIGameFrm 的 `UITitle`（9520B、`0x1394`、由 `sub_44ADE0` 建）。两者仅名字前缀相同，**不能互证**（这一点必须写清，否则实施卡会把 JDHY 的 Note_Item 搬进来）。
  - 证据：`UITitle_JDHY` 分配 `push 46EB8h`@asm240584、ctor `sub_4B01D0`（#17/#25）；`UITitle` 9520B 由 `sub_44F130` 在 `+0x1394` 上就地构造（asm122553）。
- `Note_Item` 形态（#17）：3560B 一条，含 RECT + 按钮 + 4 组 UIStatic 阵列 + 时间/金钱/等级字段 ⇒ 备注/账目条目卡（inferred）。本卡不重复取证，只提醒：它属于 JDHY 卡，不属于本卡的七段。

## §5 命名候选清单（只作选项，命名权在 #31）

| # | span | 候选 A（形态直译） | 候选 B（用途直译） | 依据 | 风险 |
|---|---|---|---|---|---|
| 1 | `0x104` 96B | `m_captionLayer` | `m_caption` | `caption\*.tga` + 行数由脚本 opcode 传入（code/string） | 残余：`dword_DBA118` 未解（E1） |
| 2 | `0x164` 76B | `m_viewCamera` | `m_rolePreview` | 相机方法族 + UITextArea（code） | 「角色」还是「物品」预览未定（E2） |
| 3 | `0x290` 1488B | `m_selectDialog` | `m_chooseListDlg` | selbk + SelPic + 列头 + throw0/1/10/100（code/string） | 是通用选择框，具体场景随调用方变（E8） |
| 4 | `0x860` 352B×5 | `m_headSlots` | `m_partyHeads` | headbk + 180×50 + 5 槽 + 角色绑定（code/string） | 是否队伍条 vs 其他 5 对象未定（E4） |
| 5 | `0xF40` 1108B | `m_sceneMapPanel` | `m_worldMap` | bigbk + page + 罗盘成员 + `"%s_3"` + 6 个内部子对象（code/string） | 1108 是含子对象的复合面板、1012 是 globals 类型尺寸（E3） |
| 6 | `0x1394` 9520B | `m_titleCard` | `m_dealTitleCard` | g_story 格式串 vs Deal/HockShop 资产（code/string 冲突） | 与 #17 的 UITitle_JDHY 同名不同类（E6） |
| 7 | `0x38D0` 2272B×6 | `m_emotePool` | `m_actionSlots` | 6 槽 + 空槽分配 + 13 动画（code） | 动作 vs 表情未定（E7） |

命名注意：不要用带数字后缀的占位名；不要把 `0x290` 叫 `UIListBox`（它不是）。

## §6 证据缺口（单列，逐条带取证入口）

| 编号 | 缺口 | 取证入口 |
|---|---|---|
| E1（基本闭合） | UICaption 的贴图/行数来源=脚本 opcode `sub_437B20`（`caption\\%s.tga` + 行数，`this=g_gamefrm+0x104`）。同一 opcode 尾部还 `and eax, offset dword_DBA118` 后 `call sub_434C40`；`dword_DBA118 = 0x00DB9FD0+0x148 = g_gamefrm+0x148`（census 里 `0x108–0x148` 是洞，该字段未命名）——地址已定位，语义（疑似脚本等待对象）待定 | `dword_DBA118` 的其它引用 + `sub_434C40` 的形参语义 |
| E2 | RoleCameraCtrl 用来预览什么（角色/物品） | `SetViewPosition`/`SetTargetDistance` 的调用者 |
| E3 | `0xF40` 长度 1108 vs 注解 UISceneMap 1012 vs globals 记 1012 | `sub_450F90` 的写界上界 + `~UISceneMap` 与 dtor `sub_450EB0` 的清理范围 |
| E4 | UIHeadDialog 的 5 个对象来自哪个数组（`dword_C05F60` 步长 0x2200） | 该全局的类型/写点；`m_text@0x60` 的写入者 |
| E5 | UISceneMap 的 `SetCurrentMapID` 参数来源 | 搜 `sub_451200` 的调用点（现有 39262/39591/83566 三处） |
| E6 | UITitle 到底是剧情标题卡还是交易/当铺标题卡 | 追 `g_story` 表的使用方 + `byte_AA0C??` 一类脚本参数；或看 `sub_44B0F0` 里 4 个 UIRoleDialog 是否只放「说话人」立绘 |
| E7 | UIEmote 槽里 13 个 `m_ani` 播放什么 | `sub_44E980` 及 `m_ani` 的 AddTrack/Load 调用 |
| E8 | `dword_DBA260` 在 asm:84311 的第二处用法 | 展开 84300–84340 上下文 |
| E9 | 当前注解在 `0x104`/`0x164`/`0x38D0` 三处写了与二进制不符的名字（`m_nInit UIWnd*`/`m_nSaveSlot int`/`m_aItemData int`，而实际是 UICaption/RoleCameraCtrl/UIEmote[6]） | 直接比对 `data/annotations/structs/UIGameFrm.json` 与 §2.1/§2.2/§2.7 的 vtable 与尺寸；修复归 #31，本卡不动 |

## §7 复现命令（逐条实跑过）

```bash
# ① 七段构造点（InitUIComponents 主体）
sed -n '122358,122600p' original/PAL3.exe.asm | grep -nE "call +sub_|push +(offset|[0-9A-F]+h)|lea +(eax|ecx|edi|edx), \[esi"

# ② 七段析构点（~UIGameFrm 逆序）
sed -n '122299,122355p' original/PAL3.exe.asm | grep -nE "call +sub_|\?\?_M"

# ③ 0x290 复合体构造与 dtor
grep -n "^sub_451980\|^sub_451900" original/PAL3.exe.asm

# ④ UICaption 构造/绘制/推进
sed -n '115839,116010p' original/PAL3.exe.asm

# ⑤ UICaption 的脚本入口（caption\%s.tga + 行数）
sed -n '86495,86530p' original/PAL3.exe.asm

# ⑤b UITitle 文本入口与格式化
sed -n '117180,117230p' original/PAL3.exe.asm
sed -n '116740,116790p' original/PAL3.exe.asm

# ⑥ 资产串行号
grep -n "aUiDlgBigbkTga\|aUiDlgHeadbkTga\|aUiDlgSelbkTga\|aSeldlg\|aUiSceneSelpicT" original/PAL3.exe.asm

# ⑦ UIEmote 空槽分配器
sed -n '123705,123733p' original/PAL3.exe.asm

# ⑧ 0x290 的实际使用（throw0/1/10/100）
sed -n '61000,61050p' original/PAL3.exe.asm

# ⑨ 只读自证
git status --short pal3/src asm/pal3 | wc -l            # 期望 0
git status --short data/annotations                      # 逐条按 mtime 归因（见 §8）
git status --short data/annotations/structs/UIGameFrm.json   # 期望空（本卡未碰、#31 也尚未写）
```

实跑结果记录：
- ① 命中 `call sub_445B90`@122393、`push 0B30h`@122403、`call sub_452580`@122411、`mov [esi+6E10h]`@122421、`push 2B080h`@122423、`call sub_4A1E40`@122431、`mov [esi+6E14h]`@122441、`call sub_4A4220`@122442、`push 0EF8h`@122463、`call sub_47DCA0`@122471、`mov [esi+6E18h]`@122481、`lea edi,[esi+38D0h]`@122483、`call sub_44E660`@122489、`bigbk`@122496、`lea edi,[esi+0F40h]`@122498、`push 3E9h`@122503、`call sub_450F90`@122506、`lea edi,[esi+860h]`@122512、`headbk`@122515、`push 3EAh`@122519、`call sub_4503D0`@122521、`call sub_450550`@122524、`selbk`@122533、`lea edi,[esi+290h]`@122535、`push 3F3h`@122538、`call sub_451980`@122544、`lea ecx,[esi+164h]`@122549、`call sub_450B30`@122550、`lea ecx,[esi+1394h]`@122552、`call sub_44ADE0`@122553、`lea edi,[esi+104h]`@122567。
- ③ `sub_451980`@126579、`sub_451900`@126527；`+0x510` UITextArea、`+0x58` UIListBox(1208)、`_seldlg`@126639、`SelPic.tga`@126670。
- ⑧ `throw1`@61009、`throw10`@61016、`throw100`@61023、`throw0`@61030（均 `sub_430570(dword_8ACD30, …)` 取条目后 `sub_451AF0`）。
- ⑨ `pal3/src` 与 `asm/pal3` 均为 0 行；`data/annotations` 有 14 个并发卡的 M（逐条归因见 §8），其中 `structs/UIGameFrm.json` 不在列表里、mtime 仍是 21:20:36（早于本卡开工）⇒ 本卡与 #31 都未写它。

## §8 边界自证

- 本卡只写了本文件（`docs/ui-inventory/` 下未跟踪文件）；未新增其它文件。
- `git status --short pal3/src asm/pal3` → **0 行**（生成树未动）。
- `git status --short data/annotations` → **14 个 M**，全部是并发卡的写入，逐条按 mtime 归因（本卡一个都没碰）：
  - `20:52:54`：`structs/RoleStatePanel.json`、`structs/UIFrameContainer.json`（#9 SaleUI 重建那轮的 loop 产物）
  - `23:36:29`：`functions.json`、`structs/CEffGroupNode.json`、`structs/PAL3VisNode.json`、`structs/RenderTarget.json`、`structs/ScreenEffect.json`、`structs/ScreenEffectNode.json`、`structs/UI3DModelNode.json`、`structs/UIRoleDialog.json`（同一批落盘，非本卡）
  - `23:40:32`：`structs/ScreenEffectMgr.json`、`structs/ScreenEffectRingNode.json`（#15 ScreenEffectMgr 落位）
  - `00:21:56`：`structs/UITitle_JDHY.json`（#23 玄策的 JDHY 落位卡）
  - `18:35:54`：`archive/gbBinkVideo_retired_20261125.json`（早于本卡，历史归档）
- **`structs/UIGameFrm.json` 不在上述列表**：`git status` 无输出，mtime `21:20:36`，早于本卡开工 ⇒ 本卡未写，#31 也尚未写（#31 的落位产物不在本卡的引用范围里）。
- 未引用 #31 的在途产物（`data/annotations/structs/UIGameFrm.json` 的修改由 #31 负责，本卡只读 `#26` 的 oracle 与本卡自己的 asm 读）。
- 未跑管线命令；未改 `data/status/`（其中若有变动属并发卡的普查重生成，与本卡无关）。
- 本卡结论只用于 #31 的命名选项，不含归属裁决、不含成员名落地。
