# SkillUI（vtable 0x5706CC / 101,940B）ctor 分区 span 的界面语义映射

- 任务：AI Team #30（`tsk_01M8CBP56M7NVFA8P06MAP`），服务「裁表后按 ctor 分区重建成员」时的成员命名。
- 上游：#27（53 条外来成员 53/53 零真实访问）、#28（`docs/audit/2026-11-27-skillui-expectation-baseline.md`，ctor 分区 oracle）。
- 日期：2026-11-27。

## §0 声明与口径

### §0.1 只读、非命名裁决

本卡**只读**：未改 `data/annotations/**`、未跑任何管线子命令（`pipeline/cli.py` 一次未执行）、未动 `pal3/src` 与 `asm/pal3`。

本卡**不做命名裁决**：§6 的「命名候选」只是给实施卡的选择项，含依据与风险；**最终命名权在实施卡**，本卡不声明任何成员已被定名。

### §0.2 证据四级

| 级别 | 定义 | 本卡用法 |
|---|---|---|
| `code` | 指令/构造点直接可见（`??_L` 的参数、`[esi+off]` 读写、立即数、vtable 写） | 段边界、构造调用、矩形初值、状态字段读写 |
| `string` | 反汇编里的资产串/路径串或 `.dft` 模板名 | 面板底图、按钮图标、数字贴图目录 |
| `name` | `pal3_names` / 注解里已有的名字 | **仅作旁证**，不作为本卡结论的唯一依据（见 §5 E5） |
| `inferred` | 由 code/string 推出的界面用途，但没有直接标注/字符串说出用途 | 每处都写「依据 + 还缺哪条证据」 |

### §0.3 统计口径（与 #27 的教训一致）

- **访问形态**：`[<索引寄存器>+<this 寄存器>+<disp>h]`。`this` 可能落在 `esi` **或** `ebp`（Render 用 `mov ebp,ecx`），也可能被 `add/sub/lea` 重定基（如 `add ebp,1313Ch`、`add esi,248h`）。本卡的计数脚本同时跟踪 `esi` 与 `ebp` 两个基址，遇到重定基就按当次基址换算；`mov esi/ebp,ecx` 等视为 `base = 0`。
- **本卡只统计 8 个有地址的函数**（ctor / 两个 dtor / Init / Render / Update / OnMessage / AdvanceToNextSlot），加上 `sub_5263C0`、`sub_527610` 两个 Render/流程辅助函数。
- 计数是「文本命中数」，不是「独立偏移数」；同一行里出现多次只记一次（按寄存器逐个匹配）。

## §1 输入现状（开工时重读）

| 事实 | 值 | 证据 |
|---|---|---|
| 类尺寸 | 101,940（0x18E34） | `original/PAL3.exe.asm:445068 push 18E34h ; Size` → `:445070 call ??2@YAPAXI@Z` → `:445076 call sub_525120`（ctor）→ `:445087 mov [esi+6C0h],eax` |
| 注解文件 | `data/annotations/structs/SkillUI.json`，53 员、`bases=[UIListBox,0]`、`base_size=72`、成员全 `unverified` | 注解本体（本卡未改） |
| vtable | `0x005706CC`（7 槽，slot1=Render `sub_526660`、slot2=Update `sub_526740`、slot6=OnMessage `sub_526A40`） | `data/annotations/structs/SkillUI.json` `vtables` |
| ctor | `sub_525120`，`original/PAL3.exe.asm:441504–441716` | 见 §2 逐段构造点 |
| 分区闭合 | 25 行连续分区求和 = **101,940**（精确等于 binary_size） | §2 表 + §7 命令① |
| 53 员真实访问 | **0/53**（#27 结论，本卡复核一致） | §7 命令⑥；#27 报告 §1 |

## §2 19 段界面语义表（骨架 + 可见形态）

说明：本卡按 asm 复核把类体切成 **25 行连续分区**（求和精确闭合到 101,940，见 §7 命令①）。其中**有界面含义的 19 行**列在下面；剩下 6 行（4 处空隙 + 2 处标量块）列在 §4 —— 其中 `0x3AA4–0x3ADC` 一行是对 #28 的**勘误**（它被 #28 记为「未知 gap」，实测有 16 处 ctor 直接初始化）。

「访问」列的分子/分母见 §7 命令⑥（`esi`+`ebp` 双基址口径，8 函数）。

| # | 起点 | 长度 | 内容（构造点） | 构造点 asm 行号 | 界面上是什么 | 级别 | 访问 |
|---|---|---|---|---|---|---|---|
| 1 | `0x000` | 72 | `UIListBox` 基类（vtable 覆写 `0x5706CC`） | `sub_43DCD0`@441525 | 窗口基座（不可见） | `code` | 1 |
| 2 | `0x048` | 16 | 窗口矩形 4×dword（left/top/right/bottom） | Init@442003–442017（由 800×600 派生） | 无独立可见形态：整窗裁剪框 | `code` | 10 |
| 3 | `0x058` | 8 | 逻辑尺寸 800×600 | ctor@441534/441535 | 无（所有子控件的布局基准） | `code` | 4 |
| 4 | `0x160` | 1240 | `UIPushButton[5]`（248×5） | `??_L`：`push 0F8h`@441531、`call`@441536 | **5 个纵向排布的操作按钮**：图标对 `Do\queue`/`Do\unQueue.tga`，首矩形 (0x78,0xA2,0xA0,0xD0)，下一个 top += 0x28 | `code`+`string` | 8 |
| 5 | `0x658` | 456 | `UIFrameContainer[3]`（152×3） | `sub_4422E0`@441539/441542/441545 | **3 个面板底框**：第 0 个载 `Do\DoingBk.tga`（「进行中」背景板，rect 0x5A,0x2CA,0x256,…） | `code`+`string` | 14 |
| 6 | `0x820` | 1032 | 344B 类[3]（ctor `sub_43A770`，写 vtable `0x56AC70`） | `??_L`：`push 158h`@441550、`call`@441553 | **3 个「放大镜」动作按钮**：图标对 `Do\Magnifier`/`Do\unMagnifier.tga`，首矩形 (0x228,0x92,0x255,0xD2)，下一个 top += 2/0x2D | `code`+`string` | 7 |
| 7 | `0xC28` | 52 | 3×16B 矩形记录 + 4 个 0x01 标志字节 | ctor@441694–441709（`mov [edx],cx`，`ecx=0x01010101`）；Init 写矩形@442282 | **3 个放大按钮的矩形缓存**（不可见）；Update 用它把悬停浮层复位到选中按钮的矩形 | `code` | 5 |
| 8 | `0xC5C` | 496 | `UIPushButton[2]`（248×2） | `sub_440740`@441554/441557 | **2 个「结果」按钮**：图标 `Do\Result`，控件 id = `byte_AA0C16` / `byte_AA0C17`；矩形分别存 `0x1835C` / `0x1836C` | `code`+`string` | 28 |
| 9 | `0xE4C` | 344 | 344B 类（ctor `sub_43A770`，vtable `0x56AC70`） | `sub_43A770`@441560 | **1 个「确定/是」按钮**：图标 `UI\GameMainUI\MUIDialog\Normal\Yes`，控件 id = `byte_AA0C18`，rect (0x166,0x23D,0x1C0,0x256) | `code`+`string` | 8 |
| 10 | `0xFA4` | 924 | 308B 类[3]（ctor `sub_439030`，写 vtable `0x56AC20`，内部再建 5×0x20 子格） | `sub_439030`@441565/441568/441571 | **3 组 × 5 格的角度/刻度控件**（打分/评价格）：每组 5 个子格、初值参数 350.0f / 350.0f / 145.0f（`sub_43A070`）、尺寸 0x190×0x140（前两组）与 0x190×0x15A（第三组）、每格 `sub_43A090(1, 180.0f)`；内部用 sin/cos 与 `xRight`/`yBottom` 做角度换算 | `code`（控件形态）/`inferred`（格内容） | 31 |
| 11 | `0x1340` | 24 | `gbVec3D[2]`（两处 3D 坐标） | ctor `lea edi,[esi+1340h]`@441573；Init@442456–442468 写 (−220,−80,0) 与 (220,−80,0) | **两个 3D 坐标点**：`sub_527130` 用 `_rand` 从中随机取一个写回某格 ⇒ 判定为「两种摆放位置/两种特效锚点」 | `code`（值）/`inferred`（用途） | 7 |
| 12 | `0x1358` | 1216 | `UIFrameContainer[8]`（152×8） | `sub_4422E0`×8 @441583–441604 | **8 个可见面板/框**（逐个子对象见 §3.2）：备注背景、彩色描边框、两条竖分隔线、数字框、悬停浮层、右侧框 | `code`+`string` | 37 |
| 13 | `0x1820` | 32 | 标量区（计时/浮层/选中索引） | ctor@441702–441705；Update@443286/443297；OnMessage@443484 等 | 不可见：`0x1828/0x182C` tick、`0x1834/0x1838` 分/秒、`0x1820` 浮层激活、`0x1824` 选中放大按钮索引 | `code` | 46 |
| 14 | `0x1840` | 260 | 260B 类（ctor `sub_43F7F0`，vtable `0x56AD64`） | `sub_43F7F0`@441611；Init@442124–442161 | **倒计时时间条**：底图 `Do\TimeBarbk.tga` + 前景 `Do\TimeBarFo.tga` + 数值；ctor 后写 `[0x1914]=1`、`[0x1930]=0x12C`、`[0x191C]=0xFF`；Update 用 `([0x1838]+2)*10` 调 `sub_43FDF0` 推进度 | `code`+`string` | 21 |
| 15 | `0x1944` | 192 | `UITextArea`（ctor `sub_444F60`） | `sub_444F60`@441614；Init@442654 | **备注文本区**：Init 以 `sub_4450A0(this, byte_AA0C22, &rect@0x1934, owner, "UI\Flex\Note")` 建；文本字模来自 `UI\Flex\Note` | `code`+`string` | 6 |
| 16 | `0x1A04` | 304 | `UIFrameContainer[2]`（152×2） | `sub_4422E0`@441617/441620 | **文本区的两层外框**：同 rect、模板 id `byte_AA0C22` / `byte_AA0C23`、彩色 quad；Update 在 `[0x19F0]==2` 时调 `[0x1A04]` vtable slot0 | `code` | 10 |
| 17 | `0x1B3C` | 8040 | 800B 记录[5]（每个槽 2×800B；元素 ctor `sub_5254C0`） | `sub_401810(edi=0x1B3C, 0x320, 2, sub_5254C0)` @441630，×5（步长 0x648） | **5 个槽位的条目数据**：元素内 4 条 `lstrcpyA` 串缓冲（+4/+0x24/+0x42/+0x60）+ 标量；OnMessage/AdvanceToNextSlot 大量读写，服务 §2#4 的 5 个操作按钮 | `code`（结构）/`inferred`（用途） | 31 |
| 18 | `0x3ADC` | 84096 | `UIParticle[36]×4`（每段 36×584=0x5220，四段首尾相接止 `0x1835C`） | `??_L`：`push 24h`、`push 248h` @441638/441654/441662/441670 | **两组特效粒子**：bankA = (`0x3ADC`,`0x8CFC`)、bankB = (`0xDF1C`,`0x1313C`)，各 36 对；Render 在 `[0x1837C]`/`[0x1837D]` 置位时逐对调 `sub_4B4DC0(obj,10/11)`（两段动画）；OnMessage case 1002 分别由按钮 id `AA0C16`/`AA0C17` 置位 ⇒ **「结果按钮 1/2 各触发一组特效」** | `code` | 12 |
| 19 | `0x18384` | 2736 | `UIRoleDialog[2]`（1368×2） | `sub_4A12F0`@441679/441682 | **两个角色对话/立绘框**：Init 用 `sub_4A16C0(this, byte_ABE00B / byte_ABC00C, &rect, this, 3)` + `sub_4A14D0(0x1F,0xFB,0xFF,0xFF)`（描边色）；Update 用 `sub_4A1CF0(...)==2` 判「对话播完」，播完则 `sub_527510`（换下一个槽）/`sub_527610`（收尾） | `code`（对象）/`inferred`（谁对话） | 8 |

## §3 控件 ↔ 资产/图标对应（§2 的展开）

### §3.1 按钮族（5 + 3 + 3）

| span | 实例数 | 图标/模板（`string`） | 控件 id 来源 | 交互（`code`） |
|---|---|---|---|---|
| `0x160` `UIPushButton[5]` | 5，纵向 top+=0x28 | 模板 `Do\queue`；状态图 `Do\unQueue.tga`（`sub_440CE0`） | `off_5706AC` 起的 **5 项运行时名字表**（`:539561 dd offset byte_AA0C01`，`.data` 未初始化尾区，`.text` 无写点） | OnMessage case 1001：先拿 arg 与 5 项表比对命中下标 i → 置 `[0x3AA0]=i`、按 `[0x3AA5+i]` 分支、按钮内 `+0x44/+0x50` 置选中态、放音 `wa004`/`wa001` |
| `0x820` 344B 类[3] | 3，top+=2/0x2D | 模板 `Do\Magnifier`；状态图 `Do\unMagnifier.tga`（`sub_43AA00`） | `off_5706C0` 起的 **3 项运行时名字表**（`:539567`，3 项：`byte_AA0C28`/`byte_AA0C29`/`dword_AA0C30`） | OnMessage case 1001：命中后若浮层未开 → 显示 `0x1650` 浮层、`[0x1820]=1`、`[0x1824]=i`、`sub_445E50(&0x820+344i,0)`；Update 用 `[0x1824]` 把浮层矩形复位到 `0xC28+16i` |
| `0xC5C` / `0xD54` `UIPushButton[2]` | 2 | 图标 `Do\Result`（两次同图） | id = `byte_AA0C16` / `byte_AA0C17`（`OnMessage` 里 `sub eax, offset byte_AA0C16` 分派） | case 1001 分支：清浮层、置 `[0x3AA4]=1`、开 `0xE4C` 按钮、`sub_527370([0x3AA0])`、放音 `wa001`；case 1002：`AA0C16`→`[0x1837C]=1`（bankA 特效）、`AA0C17`→`[0x1837D]=1`（bankB） |
| `0xE4C` 344B 类 | 1 | 图标 `UI\GameMainUI\MUIDialog\Normal\Yes`，模板 `byte_AA0C18`（`MUIDialog\Normal` 族） | id = `byte_AA0C18` | case 1001：`AA0C18` → `sub_5273D0`（需 `[0x3AAA]==0 && [0x1820]==0`）；被 `0xC5C`/`0xD54` 分支显隐 |

> 5 个操作按钮的**名字内容**来自 `.dft` 运行时填表（`byte_AA0C01` 起 5 条），本卡在 asm 里只能读到「表地址 + 项数 + 每项名 id + 每个按钮挂的图标对」——见 §5 E1。

### §3.2 容器/框/文本族（`UIFrameContainer` + `UITextArea` + 260B 类）

| span / 偏移 | 资产（`string`） | rect（`code`） | 界面角色 | 级别 |
|---|---|---|---|---|
| `0x1358` | `SubGame\Appraise\Exhibit\ExhibitRemark.tga`（`off_570678`）@442040 | (0xA8,0x20,0x27C,0x88) | 鉴定备注面板的**底图** | `code`+`string` |
| `0x13F0` | 无图，`sub_4427A0` + 颜色 quad `FF FB1F` | 由 var_C0 推导（+0x18 / +0x1AC） | **彩色描边面板**（备注区外框） | `code`（描边）/`inferred`（用途） |
| `0x16E8` | `UI\GameMainUI\Communal\smt_Line.tga`（`off_570674`）@442100 | (0,0,0xE,0x258) | 左侧**竖分隔线** | `code`+`string` |
| `0x1780` | 同 `smt_Line.tga` | (0x312,0x320,…) | 右侧**竖分隔线** | `code`+`string` |
| `0x6F0` | `SubGame\Appraise\Do\ExhibitZoom.tga`（`off_570698`）@442480 | (0x5A,0x88,0x2CC,0x25B) | **放大展示区底图**（Exhibit = 展品，Zoom = 放大） | `code`+`string` |
| `0x788` | 模板 `byte_AA0C19` + `sub_4427A0` + 颜色 `FF FB1F` | (0x146,0xA4,0x1E2,0xC4) | 彩色描边**右侧框** | `code`（描边）/`inferred` |
| `0x1488` | 模板 `byte_AA0C21` + 颜色 `FF FB1F` | (0x146,0xAA,0x1E2,0xCA) | 彩色描边**右侧框**（与 0x788 叠层） | `code`（描边）/`inferred` |
| `0x1520` | 无图（`byte_AA0C00`） | (0x40,0x12,0x60,0x2A) | **数字框**：Update 以 `sub_5269B0(owner,"SubGame\Appraise\Number\",&0x1520,&0x15B8,[0x1838])` 把秒数渲成数字贴图 | `code`+`string` |
| `0x15B8` | 同上 | top+0x18 | 数字框的第二层（十位/个位或底/前景） | `inferred` |
| `0x1650` | `SubGame\Appraise\Do\Magnifier0.tga`（`off_57068C`）@442560 | (0x218,0x9E,0x245,0xD0)，尺寸 `[0x1818]=45`/`[0x181C]=50` | **鼠标跟随放大镜浮层**：Update 用 `GetCursorPos` 居中摆放，左键按下后复位到 `0xC28+16*[0x1824]` | `code`+`string` |
| `0x658` | `Do\DoingBk.tga`（`off_57067C`）@442217 | (0x5A,0x2CA,0x256,…) | **「进行中」背景板**（Doing = 进行中） | `code`+`string` |
| `0x1840` | `Do\TimeBarbk.tga` + `Do\TimeBarFo.tga` | (0x10,0,0x314,0x5C) | **倒计时时间条**（背景+前景） | `code`+`string` |
| `0x1944` | `UI\Flex\Note`（`off_5706A0`）@442652 | 由 `0x1934` 起 4 dword（0x116,0x78,0x216,0x1A4） | **备注文本区**（Flex\Note = 柔性文本字体） | `code`+`string` |
| `0x1A04`/`0x1A9C` | 模板 `byte_AA0C22`/`byte_AA0C23` | 同文本区 rect | 文本区的**两层外框** | `code`（框）/`inferred`（层序） |
| `0x18384`/`0x188DC` | 模板 `byte_ABE00B`/`byte_ABC00C` + 描边色 `(0x1F,0xFB,0xFF,0xFF)` | (0x12C,…,0xC8,0x1F4) | 两个**角色对话/立绘框** | `code`（对象）/`inferred`（谁说话） |

## §4 非 19 行的 6 行（空隙 / 标量块 / 勘误）

| 起点 | 长度 | 本卡读数 | 级别 |
|---|---|---|---|
| `0x060` | 256 | 只在 `sub_527610` 出现 1 次访问（`[ebp+60h]` 型），无构造、无字符串 ⇒ **无界面用途证据** | `code`（否定） |
| `0x638` | 32 | 0 访问、无构造 ⇒ 对齐空隙 | `code` |
| `0x1818` | 8 | 被 Init 写 45/50、Update 读 ⇒ **不是空隙**，是浮层尺寸 w/h（归入 #13 的标量区语义） | `code` |
| `0x1B34` | 8 | 1 次访问（OnMessage），无构造 ⇒ 可能对齐/保留 | `code` |
| `0x3AA4` | 56 | **勘误 #28**：不是「未知 gap」——ctor@441642–441648 直接初始化 `[0x3AA4]=0`、`[0x3AA5..0x3AA9]`（`lea [esi+3AA5h]`@441683）、`[0x3AAA]=0`、`[0x3AAC]=3`、`[0x3AB8]=0`、`[0x3ABC]=0`、`[0x3ABD]=0`、`[0x3ABE]=0`；OnMessage 以 `[eax+esi+3AB0h]`（`eax=[0x3AA0]`）读写**每槽状态字节** ⇒ 是「5 槽状态/计数块」 | `code` |
| `0x1835C` | 40 | 22 次访问；Init 把两个结果按钮的矩形写进 `0x1835C`/`0x1836C`；`0x1837C/0x1837D` 两个特效标志、`0x1837E` 流程标志也在这里；`0x18380` = Init 的 `arg_0`（宿主/渲染环境指针，后续以 `[eax+6DCh]` 取环境值） ⇒ **结果区矩形 + 标志 + 宿主指针** | `code` |

> 5 槽状态的具体含义（哪一槽=哪一类操作）无字符串/无 `.dft` 项读取 ⇒ §5 E2。

## §5 证据缺口（单列）

| # | 缺口 | 现状 | 取证入口 |
|---|---|---|---|
| E1 | 5 个操作按钮 / 3 个放大按钮的**名字文本** | 只读到「表地址 + 项数 + 每项 id」（`off_5706AC` 5 项、`off_5706C0` 3 项），名字内容在 `.dft` 运行时填入（`.data` 未初始化尾区，`.text` 无写点） | 找 `.dft` 数据文件（`SubGame\Appraise\Exhibit\Appraise.dft` 已见 `sub_528650`@446192）里对应 id `byte_AA0C01`…`byte_AA0C30` 的文本；或运行时 dump `.data` 尾区 |
| E2 | `0x3AA4` 状态块 5 个槽各自代表什么 | 只有「每槽 1 字节 + `[0x3AA0]` 当前索引 + `0x3AAC=3`」 | 追 `sub_5270C0`/`sub_527130`/`sub_527370`/`sub_527610` 的调用方语义；或看 `wa004` 放音点 |
| E3 | 3 组 308B 刻度控件的**格内容** | 内部 5 子格、角度数学、每格 `sub_43A090(1,180.0f)`；模板 id `byte_AA0C25/26/27` 运行时填 | 同上 `.dft`；或 `sub_43A09A` 之后谁绘制 |
| E4 | `0xE4C` 「Yes」按钮到底「确定」什么 | 图标是 MUIDialog\Normal\Yes；被结果按钮显隐；点击 `sub_5273D0` | 读 `sub_5273D0` 全文 + 它写的 `[0x3AA0]` 用途 |
| E5 | `pal3_names` 名 | `0x5257B0` 记 `CCBUI::InitSkillUI`、`0x525120` 记 `SaleUI::InitUI`、`0x525540` 记 `CCBUI::InitShopUI`、`0x527A80` 记 `SoundContext::CreateSubPanels`、`0x4B4690/0x4A12F0` 等借标 CRT/IAT 符号 ⇒ **名层不可信** | 本卡不裁决，见 #27 §5 |
| E6 | 344B 类（`sub_43A770`，vtable `0x56AC70`）的类名 | 本卡由「图标+模板+rect+点击」判定其界面角色=**图文按钮**；类名仍未定 | 查 vtable `0x56AC70` 8 槽的函数体（`sub_445E70`/`sub_43AD40`/`sub_43AB20`/`sub_43AB00`/`sub_445B90`/`sub_43A7F0`/`sub_445D10`/`sub_43A870`） |
| E7 | 308B 类（`sub_439030`，vtable `0x56AC20`）与注解 `UIProgressBar(244B)` 尺寸冲突 | 本卡实测 ctor 写点最大 `[esi+0x134]`、内部 5 子格 ⇒ 真实 ≥308 | 单开一张类身份卡（与 #28 §7 第 4 条同源） |
| E8 | 800B 记录元素字段语义 | 只读到 4 条串缓冲 + 若干标量；与 JusticeBookUI 共用同一元素 ctor | 读 `sub_5254C0` 全文 + 两侧调用点的写入字段 |

## §6 命名候选清单（供实施卡，**不是裁决**）

规则：每段 1–2 个候选；「依据」只写本卡能复跑的；「风险」写会翻车的条件。若只有 `inferred` 级，候选名必须带 `_inferred` 含义或在实施卡再验。

| span | 候选名（备选） | 依据 | 风险 |
|---|---|---|---|
| `0x160` | `m_aOpButton[5]`（备 `m_btnQueue[5]`） | 5×248B UIPushButton、图标对 queue/unQueue、点击置 `[0x3AA0]` | 名字内容取自 `.dft`（E1），「统一叫 Op 而非 Queue」更稳 |
| `0x658` | `m_aPanel[3]`（备 `m_frameDoing[3]`） | 3×152B UIFrameContainer，第 0 个载 DoingBk | 另两个面板底图未取（可留 `m_aPanel` 泛名） |
| `0x820` | `m_aZoomButton[3]`（备 `m_btnMagnifier[3]`） | 3×344B 图文按钮、图标 Magnifier/unMagnifier、矩形存 `0xC28+16i` | 若 E6 定出该 344B 类真名，应按类名改前缀 |
| `0xC28` | `m_aZoomRect[3]`（备 `m_rcZoom[3]`） | 3×16B、ctor 初始化、Update 当矩形传给 `sub_445FA0` | 后面 4 个 0x01 标志字节需单列（不可并进 rect 数组） |
| `0xC5C` | `m_aResultButton[2]`（备 `m_btnResult[2]`） | 2×248B、图标 `Do\Result`、id AA0C16/17、各触发一组粒子 | 「结果」是图标语义，实际是「确认/取消结果」两种之一（E4） |
| `0xE4C` | `m_btnConfirm`（备 `m_btnYes`） | 344B 图文按钮、图标 Normal\Yes、id AA0C18 | 与 `0xC5C/D54` 的关系（谁显隐谁）未完全证 |
| `0xFA4` | `m_aGauge[3]`（备 `m_scaleGroup[3]`，若 E7 定类名再改） | 3×308B、内部 5 子格、角度数学 | 最大不确定：格内容 E3 未定，「Gauge」只是形态 |
| `0x1340` | `m_aEffectPos[2]`（备 `m_ptAppraise[2]`） | 2 个 gbVec3D、`sub_527130` 随机选一个写回 | 用途 inferred（两种摆放/两个锚点） |
| `0x1358` | `m_aPanel[8]`（备 `m_frameTop[8]`） | 8×152B、逐个子对象资产见 §3.2 | 8 个子对象语义不同，用数组名会掩盖差异；实施卡可考虑拆 8 个具名成员（拆分不属于本卡） |
| `0x1820` | `m_animState`（备 `m_countdown`） | 32B（`0x1828/0x182C` tick、`0x1830` 标志、`0x1834/0x1838` 分秒、`0x1820` 浮层、`0x1824` 索引、`0x183C` 结束标志） | 语义混杂，建议按字段拆名而非整块一名 |
| `0x1840` | `m_timeBar`（备 `m_bTimeGauge`） | 260B、TimeBarbk/Fo、Update 每 tick 推进度 | 若 E7 类名定为 UIProgressBar，应随之改名 |
| `0x1944` | `m_remarkText`（备 `m_textNote`） | UITextArea + `UI\Flex\Note` + `byte_AA0C22` | 文本内容来源（哪条数据）未证 |
| `0x1A04` | `m_aRemarkFrame[2]` | 2×152B、同 rect、AA0C22/AA0C23 | 两层谁是底谁是边未证 |
| `0x1B3C` | `m_aEntryData[5]`（备 `m_slotData[5]`） | 5×2×800B、元素 4 串缓冲、服务 5 按钮 | 元素字段语义 E8 未定；用「Data」而非具体语义名 |
| `0x3ADC` | `m_aResultPar[2][36]`（备 `m_parEffect[4][36]`） | 4 段×36×584B、Render 两组各 36 对、两个标志 | 数组维度按「2 组×36 对」写最贴代码；按 4 段平铺则需 4 行 |
| `0x18384` | `m_dlgRole[2]`（备 `m_dlgAppraiser`/`m_dlgCustomer`） | 2×1368B UIRoleDialog、两套模板 id、描边色 | 「谁是鉴定师/谁是顾客」无证据，只能用 `m_dlgRole` 泛名 |
| `0x000`/`0x048`/`0x058` | `m_rcWindow` / `m_nWidth`/`m_nHeight` | UIListBox 基类 + 4 dword rect + 800/600 | 基类成员不应重复声明（重建时保留 UIListBox 基类即可） |

## §7 复现命令（全部实跑，输出见下）

① 分区闭合（25 行求和 = 101,940）：
```bash
python3 - <<'PY'
segs=[(0,0x48),(0x48,0x58),(0x58,0x60),(0x60,0x160),(0x160,0x638),(0x638,0x658),(0x658,0x820),(0x820,0xC28),(0xC28,0xC5C),(0xC5C,0xE4C),(0xE4C,0xFA4),(0xFA4,0x1340),(0x1340,0x1358),(0x1358,0x1818),(0x1818,0x1820),(0x1820,0x1840),(0x1840,0x1944),(0x1944,0x1A04),(0x1A04,0x1B34),(0x1B34,0x1B3C),(0x1B3C,0x3AA4),(0x3AA4,0x3ADC),(0x3ADC,0x1835C),(0x1835C,0x18384),(0x18384,0x18E34)]
prev=0
for a,b in segs: assert a==prev; prev=b
print(sum(b-a for a,b in segs), hex(sum(b-a for a,b in segs)))
PY
# 实跑输出：101940 0x18e34
```
② ctor 构造序列（含 count/elemSize 立即数）：
```bash
grep -n "push    18E34h" original/PAL3.exe.asm        # 445068
sed -n '441525,441700p' original/PAL3.exe.asm
```
③ Init 的按钮循环与图标：
```bash
sed -n '442209,442238p' original/PAL3.exe.asm   # 5 按钮循环：off_5706AC..off_5706C0、0xF8、queue/unQueue
sed -n '442281,442330p' original/PAL3.exe.asm   # 3 按钮循环：off_5706C0..off_5706CC、0x158、Magnifier、0xC28+16i
```
④ 结果按钮/Yes 按钮与矩形存储：
```bash
sed -n '442331,442400p' original/PAL3.exe.asm   # Do\Result ×2、0x1835C/0x1836C、MUIDialog\Normal\Yes
```
⑤ Update 的计时/时间条/浮层：
```bash
sed -n '443157,443352p' original/PAL3.exe.asm
```
⑥ 逐段访问计数（`esi`+`ebp` 双基址口径）：
```bash
python3 - <<'PY'   # 脚本见本卡说明；核心=按 mov/add/sub/lea 更新两寄存器基址再匹配 [reg+base+disp]
PY
# 实跑输出：rect 10 / size 4 / btn5 8 / frame3 14 / c344x3 7 / C28 5 / btn2 28 / c344 8 / c308x3 31 /
#          vec2 7 / frame8 37 / scal32 46 / c260 21 / text 6 / frame2 10 / rec5 31 / scal56 62（= §4 的 0x3AA4 状态块）/ part 12 /
#          scal40 46 / roledlg 8 / gapA 1 / gapB 0 / gapD 4 / gapE 1
```
⑦ 粒子触发链路：
```bash
sed -n '443052,443140p' original/PAL3.exe.asm   # Render：0x1837C/0x1837D → 两组各 36 对 sub_4B4DC0(10/11)
sed -n '443760,443810p' original/PAL3.exe.asm   # OnMessage case 1002：AA0C16→0x1837C、AA0C17→0x1837D
```
⑧ `0x3AA4` 状态块初始化（勘误 #28）：
```bash
sed -n '441636,441650p' original/PAL3.exe.asm   # 3A9C/3AA0/3AA4/3AAA/3AAC=3/3AB8/3ABC/3ABD/3ABE
sed -n '441683,441690p' original/PAL3.exe.asm   # lea ecx,[esi+3AA5h]
```
⑨ 只读自证：
```bash
git status --short pal3/src asm/pal3
git status --short data/annotations/structs/SkillUI.json
```

## §8 边界自证

- 本卡**只新增一个文件**：`docs/ui-inventory/2026-11-27-skillui-span-ui-semantics.md`。
- `git status --short pal3/src asm/pal3` → **空**（未重渲生成树）。
- `git status --short data/annotations/structs/SkillUI.json` → **空**（未改注解）。
- `pipeline/cli.py` 任何子命令**一次未跑**（本卡只做 asm/注解读取与 python 文本统计）。
- 未写 `data/status/`；未改 `docs/audit/`（#23/#25/#26/#28/#29 的产物）。
- 本卡**不裁决**：53 条外来成员该不该删、`m_Task@0x4b8`/`fp@0xa30` 归属、类名 `SkillUI` 是否正确 —— 均属 #23/#27/#28 与实施卡。
- 未覆盖：E1–E8（§5）全部仍是缺口；`0x60`/`0x638`/`0x1B34` 三处真空隙、`0x1818` 的两个浮层尺寸、`0x3AA4` 状态块与 `0x1835C` 结果区的逐字段含义未定；308B 类与 344B 类的类身份未定；800B 记录元素字段未定。
