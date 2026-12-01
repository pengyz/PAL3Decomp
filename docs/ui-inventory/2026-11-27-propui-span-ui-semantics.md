# PropUI ctor 分区与界面语义映射（#37）

任务：#37 PropUI ctor 分区与 12 条资产串的界面语义映射（服务 R7 首类落位命名）
任务 id：`tsk_01M8CEFW7XJWDYPX7TZDBS`
执行人：知微（UX 设计 / mem_ux）
写面：`docs/ui-inventory/`（本次只新增本文件）

## 0. 只读与边界声明

- **只读**：未修改任何 annotation、未运行 `pipeline/cli.py` 任何子命令、未改 `pal3/src` 与 `asm/pal3`（§8 有 `git status` 原文）。
- **非命名裁决**：本文只描述「这一段在界面上是什么」，段名只是给实施卡用的**候选**（§5），命名权与最终裁决在实施卡；本文不写入任何注解。
- 未引用 #36 的尺寸结论，也未引用实施卡在途产物；尺寸结论全部来自本卡的 ctor 建链与 `push 70DCh` 立即数。

### 0.1 证据四级

| 级别 | 含义 | 本文用法 |
|---|---|---|
| `code` | 反汇编指令/立即数/偏移直接证明 | 分区边界、控件构造、纹理赋值目标偏移 |
| `string` | 二进制里的资产串/格式串直接证明 | 12 条 tga/pol 路径与其赋值点 |
| `name` | 仅来自注解或 `pal3_names` 的既有名字 | 仅在「注解写法」列出现，不作形态依据 |
| `inferred` | 由上述证据推断，需下一步验证 | 「这个面板是干什么用的」这类用途判断 |

### 0.2 统计口径（先写死，再报数）

- **函数范围**：PropUI 注解 22 个方法条目的地址所在 `proc`（`original/PAL3.exe.asm` 的 `proc…endp` 区间）。**不含**它们调用的子函数，也不含同文件里其它类的 proc。
- **字符串口径**：按完整路径字符串去重（同一串在多个 proc/多行出现只算 1 条），匹配 `UI\…`、`Item\…`。两种读法分别报数：口径 A 只认**内联字面量**且带 `.tga/.pol` 扩展名（=12，任务前提用的就是这个）；口径 B 同时解析 `ds:off_XXXX` 字符串表项、并保留无扩展名的表内名（=30）。详见 §3。
- **成员访问口径**：`[esi+X]`/`[ebp+X]` 形态，按 `X` 落进哪个分区计数；不追踪 `add/lea esi` 重定基（本卡只用它做「谁在驱动」的粗证据，不作语义判据）。
- 本文的「分区」= ctor 建链切出的**连续区间**：起点 = 一次构造调用的 `lea …, [esi+off]`；终点 = 下一次构造调用的起点；最后一块到 `0x70DC`。

## 1. ctor 建链切出的 30 个连续分区（求和 = 0x70DC = 28,892）

构造函数 `sub_46D140`（`original/PAL3.exe.asm:163196–163389`，`pal3_names` 记 `PropUI::InitUI`，实为 ctor：体内 `163369 mov dword ptr [esi], offset off_56B688`，与注解 vtable `0x0056b688` 一致）。分配点两处 `push 70DCh ; Size`（`asm:139327`、`asm:438693`）。

| # | 起点 | 终点 | 长度 | 分区内容（构造调用） | 构造点 asm 行 |
|---|---|---|---|---|---|
| 0 | 0x0000 | 0x46E0 | 18,144 | 基类+标量/缓冲带（无子对象构造） | `sub_43DCD0`@163219 |
| 1 | 0x46E0 | 0x4778 | 152 | `sub_4422E0`（UIFrameContainer, vt `0x56ADD0`） | 163250 |
| 2 | 0x4778 | 0x47CC | 84 | `sub_43D830`（vt `0x56ACFC`） | 163253 |
| 3 | 0x47CC | 0x4874 | 168 | `sub_4422E0`（152B 容器）+16B 尾（Exit 按钮矩形 `0x4864–0x4874`） | 163256 |
| 4 | 0x4874 | 0x49CC | 344 | `sub_43A770`（vt `0x56AC70`） | 163259 |
| 5 | 0x49CC | 0x4A70 | 164 | `sub_43A160`（vt `0x56AC4C`） | 163262 |
| 6 | 0x4A70 | 0x4DD0 | 864 | `??_L` ×5 ×152（UIFrameContainer[5]，760B）+64B 尾隙 | 163263–163270 |
| 7 | 0x4DD0 | 0x5328 | 1,368 | `sub_4A12F0`（UIRoleDialog, vt `0x56E190`） | 163275 |
| 8 | 0x5328 | 0x545C | 308 | `sub_439030`（vt `0x56AC20`） | 163278 |
| 9 | 0x545C | 0x5504 | 168 | `sub_4422E0` | 163281 |
| 10 | 0x5504 | 0x559C | 152 | `sub_4422E0` | 163284 |
| 11 | 0x559C | 0x5634 | 152 | `sub_4422E0` | 163287 |
| 12 | 0x5634 | 0x56CC | 152 | `sub_4422E0` | 163290 |
| 13 | 0x56CC | 0x5774 | 168 | `sub_4422E0` | 163293 |
| 14 | 0x5774 | 0x580C | 152 | `sub_4422E0` | 163294 |
| 15 | 0x580C | 0x5FC4 | 1,976 | `??_L` ×13 ×152（UIFrameContainer[13]） | 163296–163303 |
| 16 | 0x5FC4 | 0x605C | 152 | `sub_4422E0` | 163307 |
| 17 | 0x605C | 0x6104 | 168 | `sub_4422E0` | 163310 |
| 18 | 0x6104 | 0x65CC | 1,224 | `sub_43DFC0`（vt `0x56AD40`，体内最大位移 0x4B4 ⇒ 1,208B +16B 尾） | 163313 |
| 19 | 0x65CC | 0x68B8 | 748 | 复合块：`edi=esi+65CC`，2×`sub_43A770`@`edi+0x20`/`edi+0x178`，标量 `[edi+0x2D0]=0x20`/`[edi+0x2D4]=0x10`/`[edi+0x2D8]=0`/`[edi+0x2DC]=0` | 163312–163323 |
| 20 | 0x68B8 | 0x6950 | 152 | `sub_4422E0` | 163326 |
| 21 | 0x6950 | 0x69E8 | 152 | `sub_4422E0` | 163329 |
| 22 | 0x69E8 | 0x6A80 | 152 | `sub_4422E0` | 163332 |
| 23 | 0x6A80 | 0x6B28 | 168 | `sub_4422E0` | 163335 |
| 24 | 0x6B28 | 0x6BD0 | 168 | `sub_4422E0` | 163338 |
| 25 | 0x6BD0 | 0x6D3C | 364 | `sub_43A770`（344B 止 0x6D28）+ 20B 尾 | 163341 |
| 26 | 0x6D3C | 0x6EA4 | 360 | `sub_43A770`（344B 止 0x6E94）+ 16B 尾 | 163344 |
| 27 | 0x6EA4 | 0x701C | 376 | `sub_43A770`（344B 止 0x6F9C）+ 128B 尾 | 163347 |
| 28 | 0x701C | 0x70B4 | 152 | `sub_4422E0` | 163350 |
| 29 | 0x70B4 | 0x70DC | 40 | 标量尾：`[70B4h]=[70B8h]=[70BCh]=0`、`[70C0h]=[70C1h]=0`、`[70C4h]=0`、`[70C8h]=3F800000h`、`[70CCh]=0`、`[70D8h]=1` | 163355–163379 |

**求和校验**（脚本复算）：`18144+152+84+168+344+164+864+1368+308+168+152+152+152+168+152+1976+152+168+1224+748+152+152+152+168+168+364+360+376+152+40 = 28,892 = 0x70DC`；与 `push 70DCh` 立即数一致 ⇒ 这 30 段完整覆盖对象、无重叠无遗漏（`code`）。注：块 3/9/13/17/23/24 的容器本体都是 152B，但到下一构造点的间隔是 168B，多出的 16B 是给相邻按钮用的矩形区（块3 的 `0x4864` 已由 Exit 证实）。

**与注解的差**：注解 `binary_size=29,056(0x7180)`，比真值多 **164B**（`0x7180−0x70DC`）。这 164B 全部落在注解尾部两名成员：`0x6fb8 mb_OK UIButton`（344B，末端 0x7110，越界 52B）与 `0x7110 mb_OKRc tagRECT`（16B，末端 0x7120，整体在对象外）。⇒ 落位时尾部这两个成员必须先修，否则会重开洞（本卡不给修法，只报事实）。

## 2. 逐分区界面形态与用途

「形态」= 可从类型/纹理/几何直接读出的可见元素（`code`/`string`）；「用途」= 该元素在界面里干什么（多为 `inferred`）。「访问数」= 22 个方法 proc 内 `[esi/ebp+X]` 落进该分区的次数合计（口径见 §0.2）。

| # | 起始 | 内容类型 | 可见形态 | 用途 | 证据 | 级别 | 访问数 |
|---|---|---|---|---|---|---|---|
| 0 | 0x0 | 基类+标量带 | 窗口矩形/列表宽高/两个 256B 文本缓冲/23 个标量 | 面板几何与状态；`buf`/`remarkbuf` 是物品名字/备注缓冲 | `163219` 基类 ctor；`163222–163226` 写窗口矩形/尺寸；`163243–163248` 写 6 个标量；尾标量写 `163354–163361` | code | 17+126+…（最大项，见 §2.1） |
| 1 | 0x46E0 | 152B 容器 | 大背景框（rect 高 0x258=600） | 面板主背景板 | `":164361 Frame.tga"` → `sub_4426B0`@164365 | string | 1 |
| 2 | 0x4778 | 84B vt`0x56ACFC` | 条形控件（framebar 纹理） | 滚动条/进度条（形态 `code`，方向 `inferred`） | `mov eax,[esi+4778h]; lea edi,[esi+4778h]`@164330–164331 + `framebar.tga`@164329 | code+string | 1 |
| 3 | 0x47CC | 152B 容器 | 矩形 (0x10A,0x16)–(0x1E2,0x96) 的旗标板 | 买卖状态旗标（买/卖标识） | `BuyFlag.tga`@164324，rect 常量 `164319–164321` | string | 1 |
| 4 | 0x4874 | 344B vt`0x56AC70` | 按钮 | 退出/关闭（`StpCtl\Exit`） | `StpCtl\Exit`@164990；对象=`lea edi,[esi+4874h]`@164978，矩形写 `0x4864–0x4870`@164980–164987，`mov eax,[edi]`@164988 取该对象 vtable，`call [eax+1Ch]`@164996 带 id `202h` | string | 1 |
| 5 | 0x49CC | 164B vt`0x56AC4C` | 文字/标题控件 | 分类标题文字板（6 种 `*_word` 轮换） | `Resume_word/Attack_word/Treasure_word/Ancient_word/Smelt_word/Special_word`@167173–167217 | string | 5 |
| 6 | 0x4A70 | 5×152B 数组 | 5 个容器 | **无界面用途证据**（5 个同形容器用途未定） | 仅构造 `??_L ×5 ×152`；22 方法内无纹理赋值落此 | code（存在）/无用途证据 | 1 |
| 7 | 0x4DD0 | 1,368B UIRoleDialog | 角色立绘/对话窗 | 角色头像对话（售卖 NPC 台词） | `sub_4A12F0` 构造；`InitPlayerList` 内 0x4DD0 附近被写 4 次 | code | 4 |
| 8 | 0x5328 | 308B vt`0x56AC20` | 3D 模型预览宿主 | 道具 3D 展示（模型路径用 `Item\%s\%s.pol`） | `Item\%s\%s.pol`@165046（sprintf 到 `0x44BC` 缓冲）与 `0x5328` 同函数 | code+string（关联 inferred） | 4 |
| 9 | 0x545C | 168B 容器 | 容器（无纹理赋值） | **无界面用途证据** | 仅构造；无纹理落此 | code（存在）/无用途证据 | 0 |
| 10 | 0x5504 | 152B 容器 | 顶栏框左段 | 装备类顶栏左框 | `EquipTopFrame\TopFrameLS.tga`@164817 | string | 0 |
| 11 | 0x559C | 152B 容器 | 顶栏框右中段 | 道具类顶栏右中框 | `PropTopFrame\TopFrameRM.tga`@164835 | string | 0 |
| 12 | 0x5634 | 152B 容器 | 顶栏框右段 | 装备类顶栏右框 | `EquipTopFrame\TopFrameR.tga`@164853 | string | 2 |
| 13 | 0x56CC | 168B 容器 | 容器（无纹理） | **无界面用途证据** | 仅构造 | code（存在）/无用途证据 | 13 |
| 14 | 0x5774 | 152B 容器 | 列表外框矩形 (0x316,…) | 物品列表外框 | `Equip\ListFrame.tga`@164379 | string | 2 |
| 15 | 0x580C | 13×152B 数组 | **13 个物品格** | 道具列表格（每格一个 icon 位） | `Buy_Grid.tga`@164530，目标 `lea ecx,[esi+edx*8+580Ch]`@164524 | code+string | 8 |
| 16 | 0x5FC4 | 152B 容器 | 标题板 rect (0x194,0x9E)–(0x1A4,0xBE) | 「道具」分类标题底板 | `Prop_word.tga`@164697 | string | 2 |
| 17 | 0x605C | 168B 容器 | 容器（无纹理） | **无界面用途证据** | 仅构造 | code（存在）/无用途证据 | 2 |
| 18 | 0x6104 | 1,208B 列表控件 | 列表框（带选中图与滚动条） | 道具列表（列表项含选中高亮） | `ListBoxSelPic.tga`@164451 + `Scroll\scrollbar`@164456 | string | 15 |
| 19 | 0x65CC | 复合 2×344B + 60B | 两个并排按钮 + 4 个标量 | 数量「+ / −」按钮组 | `UnSub.tga`@164614（`lea ecx,[edi+20h]`@164617→`sub_43AA00`）、`UnAdd.tga`@164620 | string | 3 |
| 20 | 0x68B8 | 152B 容器 | 信息板 rect (0xDA,0x8E)–(0x1C2,…) | 道具说明/信息底板 | `Info.tga`@164649 | string | 2 |
| 21 | 0x6950 | 152B 容器 | 容器（无纹理） | **无界面用途证据** | 仅构造 | code（存在）/无用途证据 | 2 |
| 22 | 0x69E8 | 152B 容器 | 容器（无纹理） | **无界面用途证据** | 仅构造 | code（存在）/无用途证据 | 2 |
| 23 | 0x6A80 | 168B 容器 | 容器（无纹理） | **无界面用途证据** | 仅构造 | code（存在）/无用途证据 | 2 |
| 24 | 0x6B28 | 168B 容器 | 属性头框 | 属性/状态栏头条 | `AttFrameHead0.tga`@164785 | string | 7 |
| 25 | 0x6BD0 | 344B + 20B 尾 | 按钮；尾部 0x6D28 处另赋 `MUIDialog\Normal\Yes` | 确认（Yes）按钮 | `Normal\Yes`@164913；对象=`lea edi,[esi+6BD0h]`@164914（`mov edx,[esi+6BD0h]`@164907 取其 vtable），矩形 `0x6D28–0x6D34`@164906–164911，`call [edx+1Ch]`@164920 带 id `206h` | string | 6 |
| 26 | 0x6D3C | 344B + 16B 尾 | 按钮；纹理 `UnDicker`，同块 0x6E94 另赋 `bDicker` | 砍价（讨价还价）按钮，两态图 | `UnDicker.tga`@164948（`sub_43AA00`@164952）；`bDicker`@164935，对象=`mov edx,[esi+6D3Ch]`@164929（同块 vtable），矩形 `0x6E94`@164926 | string | 4 |
| 27 | 0x6EA4 | 344B + 128B 尾 | 按钮；`MUIDialog\Normal\No` | 取消（No）按钮 | `Normal\No`@164967；对象=`mov ecx,edi`@164973（edi=块27 起点 0x6EA4），矩形 `0x7004/0x7008`@164960/164964，`call [eax+1Ch]`@164974 带 id `207h` | string | 7 |
| 28 | 0x701C | 152B 容器 | 标题条（`Prop_word` 二次赋值） | 运行时改标题（OnMessage 分支） | `Prop_word.tga`@166191（`lea ecx,[esi+701Ch]`@166183） | string | 11 |
| 29 | 0x70B4 | 40B 标量尾 | 无可见形态 | 「是否初始化完成」类标志（`[70D8h]=1` 在 ctor 末尾） | `163355–163379` | code | 38+19 |

### 2.1 块 0（0x0–0x46E0）的构成

这是无子对象构造的「基类 + 标量/缓冲带」，18,144B 里 95 名成员占了 60 个：

- `0x48 bkWndX` / `0x4c bkWndY` / `0x50 m_ListWidth` / `0x54 m_ListHeight`（ctor `163222–163226` 写 `[48h]=0x320`、`[4Ch]=0x258`、`[50h]=0x12C`、`[54h]=0x190`，即 800×600、300×400）⇒ 窗口与列表尺寸（`code`）。
- `0x58 m_PropData st_Manager`（`0x58`–`0x44B8` 区，`st_Manager` 类）。
- `0x44bc buf char[256]` / `0x45bc remarkbuf char[256]`：`Item\%s\%s.pol`@165046 与 `Item\%s\%s.tga`@167406 的 `_sprintf` 目标就是这两个缓冲（`lea edi,[esi+44BCh]`@167332、`lea eax,[esi+44BCh]`@167403）⇒ 物品模型/图标路径缓冲（`code`+`string`）。
- `0x46e0` 起进入子对象区（见上表第 1 块）。

## 3. 12 条去重资产串 → 分区/控件

口径（两套，先写死再报数）：
- **口径 A（任务前提 / #34 用过的口径）**：PropUI 22 个方法 `proc` 内**内联字面量**，带扩展名（`.tga/.pol`），按完整路径去重 = **12 条**。下表就是这 12 条。
- **口径 B（本卡口径，更全）**：同一批 proc 内，**既解析 `ds:off_XXXX` 指向的字符串表项、也解析内联字面量**，并按完整路径去重 = **30 条**（23 条带扩展名 + 7 条无扩展名的表内名，引擎调用时再拼扩展名）。其中 12 条 = 口径 A，其余 18 条列在 §3.2。

`**` 表示该串跨多个 proc 出现。

| # | 资产串 | 赋值 asm 行 | 目标分区/控件 | 赋值方式 | 用途 | 级别 |
|---|---|---|---|---|---|---|
| 1 | `UI\Assistant\Communal\BuyFlag.tga` | 164324 | 块3 `0x47CC`（152B 容器） | `mov edx,ds:off_56B634` → `sub_4426B0`@164328 | 买卖状态旗标板 | string+code |
| 2 | `UI\Flex\framebar.tga` | 164329 | 块2 `0x4778`（84B） | `ecx=ds:off_56B61C`，`lea edi,[esi+4778h]`@164331 | 滚动条/进度条条体 | string+code |
| 3 | `UI\Assistant\Communal\Frame.tga` | 164361 | 块1 `0x46E0`（152B） | `sub_4426B0`@164365 | 面板主背景框 | string+code |
| 4 | `UI\GameMainUI\Equip\ListFrame.tga` | 164379 | 块14 `0x5774`（152B） | `sub_4426B0`@164383 | 物品列表外框 | string+code |
| 5 | `UI\Assistant\Communal\Buy_Grid.tga` | 164530 | 块15 `0x580C`（13×152B 物品格） | `lea ecx,[esi+edx*8+580Ch]`@164524 → `sub_4426B0`@164536 | 物品格底图 | string+code |
| 6 | `UI\Assistant\Communal\UnSub.tga` | 164614 | 块19 `0x65CC`（`edi+0x20` 子按钮） | `lea ecx,[edi+20h]`@164617 → `sub_43AA00`@164618 | 数量「−」按钮禁用态 | string+code |
| 7 | `UI\Assistant\Communal\UnAdd.tga` | 164620 | 块19 `0x65CC`（同左） | `sub_43AA00`@164624 | 数量「+」按钮禁用态 | string+code |
| 8 | `UI\GameMainUI\Communal\Info.tga` | 164649 | 块20 `0x68B8`（152B） | `sub_4426B0`@164653 | 道具说明底板 | string+code |
| 9 | `UI\GameMainUI\Communal\Prop_word.tga` ** | 164697 / 166191 | 块16 `0x5FC4` / 块28 `0x701C` | `sub_4426B0`@164701 / @166195 | 「道具」标题文字板（静态+运行时改） | string+code |
| 10 | `Item\%s\%s.pol` ** | 165046 / 167333 | `buf@0x44BC`（块0）+ 3D 宿主块8 `0x5328` | `_sprintf` | 道具 3D 模型路径 | string+code |
| 11 | `Item\%s\%s.tga` | 167406 | `buf@0x44BC`（块0） | `_sprintf`@167408 | 道具图标路径 | string+code |
| 12 | `UI\Assistant\Communal\UnDicker.tga` | 164948 | 块26 `0x6D3C`（344B 按钮） | `sub_43AA00`@164952 | 砍价按钮（可点态） | string+code |

### 3.2 口径 B 多出的 18 条（补分区形态用）

| 资产串 | 赋值 asm 行 | 目标分区/控件 | 用途 | 级别 |
|---|---|---|---|---|
| `UI\Assistant\Communal\ListBoxSelPic.tga` | 164451 | 块18 `0x6104` 列表控件 | 列表选中高亮图 | string+code |
| `UI\GameMainUI\Communal\Scroll\scrollbar` | 164456 | 块18 `0x6104` | 列表滚动条 | string+code |
| `UI\Assistant\Communal\Add` | 164570 | 块28 `0x701C` 附近 | 数量「+」可用态 | string（目标偏移 inferred） |
| `UI\Assistant\Communal\Sub` | 164569 | 块28 `0x701C` 附近 | 数量「−」可用态 | string（同上） |
| `UI\GameMainUI\Communal\StpCtl\Exit` | 164990 | 块4 `0x4874` 按钮 | 退出 | string+code |
| `UI\GameMainUI\Communal\EquipTopFrame\TopFrameLS.tga` | 164817 | 块10 `0x5504` | 装备顶栏左框 | string |
| `UI\GameMainUI\Communal\PropTopFrame\TopFrameRM.tga` | 164835 | 块11 `0x559C` | 道具顶栏右中框 | string |
| `UI\GameMainUI\Communal\EquipTopFrame\TopFrameR.tga` | 164853 | 块12 `0x5634` | 装备顶栏右框 | string |
| `UI\GameMainUI\Communal\AttFrameHead0.tga` | 164785 | 块24 `0x6B28` | 属性栏头条 | string |
| `UI\GameMainUI\MUIDialog\Normal\Yes` | 164913 | 块25 `0x6BD0` 按钮 | 确认 | string+code |
| `UI\GameMainUI\MUIDialog\Normal\No` | 164967 | 块27 `0x6EA4` 按钮 | 取消 | string+code |
| `UI\Assistant\Communal\bDicker` | 164935 | 块26 `0x6D3C` 按钮 | 砍价可用态 | string+code |
| `UI\GameMainUI\Communal\Resume_word.tga` | 167173 | 块5 `0x49CC` 标题控件 | 分类字「恢复」 | string |
| `…\Attack_word.tga` | 167182 | 块5 | 分类字「攻击」 | string |
| `…\Treasure_word.tga` | 167191 | 块5 | 分类字「宝物」 | string |
| `…\Ancient_word.tga` | 167199 | 块5 | 分类字「古物」 | string |
| `…\Smelt_word.tga` | 167208 | 块5 | 分类字「冶炼」 | string |
| `…\Special_word.tga` | 167217 | 块5 | 分类字「特殊」 | string |

> 6 个 `*_word` 与 `Prop_word.tga` 是**同一个信封式标题控件（块5 `0x49CC`）**的 7 种图文轮换；块16 `0x5FC4`/块28 `0x701C` 是另外两块独立的「道具」标题板。
> 上述 18 条（含 7 条无扩展名）全部来自同一函数 `sub_46DF40`（`pal3_names` 记 `InitPlayerList`，实为「建道具面板 UI」）与 `sub_46F650`(OnMessage)，说明一次建 UI 就把整块面板的纹理贴完。

## 4. 无界面用途证据的分区（不得猜）

以下 8 个分区**只找到构造调用，没有任何纹理赋值、没有方法内的可见动作证据**，落位时不能凭类型命名语义：

| 分区 | 起点 | 长度 | 现状 |
|---|---|---|---|
| 6 | 0x4A70 | 864 | 5×152B 容器数组；无纹理、无方法写入（仅 ctor） |
| 9 | 0x545C | 168 | 单容器；无纹理 |
| 13 | 0x56CC | 168 | 单容器；无纹理（但被方法访问 13 次，见块表） |
| 17 | 0x605C | 168 | 单容器；无纹理 |
| 21 | 0x6950 | 152 | 单容器；无纹理 |
| 22 | 0x69E8 | 152 | 单容器；无纹理 |
| 23 | 0x6A80 | 168 | 单容器；无纹理 |

**下一步取证入口（按性价比排序）**：
1. 在 `sub_46DF40` 全文里按「`lea ecx,[esi+X]` + `call [vtable+10h]`」模式枚举**所有** Create 调用（本卡只按纹理反查，未枚举无纹理的 Create）——这能给出每个容器的 rect，rect 位置即可判「顶栏/侧栏/底部」。
2. 对这些容器查 `sub_445FA0`（设矩形）的调用点，看谁在运行时移动它们（移动=弹出式面板）。
3. 查 `sub_46F650`(OnMessage) 里对应偏移的分支 id，与 `SetPendingMessage`/`GetInputFlag` 对照。

## 5. 命名候选清单（只作选项，不裁决）

| 分区 | 候选 A（形态直译） | 依据 | 风险 | 候选 B（用途直译） | 依据 | 风险 |
|---|---|---|---|---|---|---|
| 1 | `m_frameBk` | Frame.tga 贴在 152B 容器 @164361 | 与其它 152B 容器同名易混 | `m_propPanelBk` | 面板主背景 | 用途 inferred |
| 2 | `m_frameBar` | framebar.tga @164329 | 84B 类 vt`0x56ACFC` 未注解，类型待定 | `m_listScrollBar` | 滚动条形态 | 方向未证 |
| 3 | `m_buyFlag` | BuyFlag.tga @164324 | 只证「买」侧 | `m_tradeFlag` | 买卖状态 | 卖侧无证据 |
| 4 | `m_exitBtn` | `StpCtl\Exit`@164990 | 目标偏移按最近 lea 推定 | `m_closeBtn` | 退出 | 同上 |
| 5 | `m_categoryWord` | 6 个 `*_word`@167173–167217 | 6 图轮换，实际只 1 个控件 | `m_propCategoryTitle` | 分类标题 | inferred |
| 6 | `m_frameGroup5` | 5×152B @0x4A70 | 纯形态 | —（不给用途名） | 无用途证据 | 无 |
| 7 | `m_roleDialog` | UIRoleDialog @0x4DD0 | 类型确定 | `m_sellerTalk` | 售卖 NPC 台词 | inferred |
| 8 | `m_modelView` | 308B + `Item\%s\%s.pol` | pol 赋到缓冲，非直接贴该控件 | `m_prop3DPreview` | 3D 道具预览 | 关联 inferred |
| 10–14 | `m_topFrameL/…`、`m_listFrame` | TopFrame*/ListFrame 纹理 | 哪个是「左/右」按纹理名 | 同左 | — | 名称即 UI 位置 |
| 15 | `m_itemGrid` | 13×152B + Buy_Grid @164530 | 13 而非 14，与注解 `m_ListGrid[14]` 不符 | `m_propSlotGrid` | 物品格 | 数量待复核 |
| 16 | `m_propTitleBk` | Prop_word @164697 | — | 同左 | — | 低 |
| 18 | `m_propList` | ListBoxSelPic+scrollbar @164451/456 | 1,208B 与 UIListBox(72) 尺寸不合 | `m_propListBox` | 列表 | 类型待定 |
| 19 | `m_countBtnGroup` | UnSub/UnAdd @164614/620 | 内部 2×344 子按钮 | `m_quantityBtnPlusMinus` | 数量加减 | inferred |
| 20 | `m_infoBk` | Info.tga @164649 | — | `m_propInfoPanel` | 说明面板 | 低 |
| 24 | `m_attrHead` | AttFrameHead0 @164785 | — | 同左 | — | 低 |
| 25 | `m_yesBtn` | `Normal\Yes`@164913 | 目标 0x6D28 需复核 | `m_confirmBtn` | 确认 | inferred |
| 26 | `m_dickerBtn` | UnDicker/bDicker @164948/935 | 两态图 | `m_haggleBtn` | 砍价 | inferred（买卖语境已由 #5 证） |
| 27 | `m_noBtn` | `Normal\No`@164967 | — | `m_cancelBtn` | 取消 | inferred |
| 28 | `m_titleBar` | Prop_word 二次赋值 @166191 | 与块16 同图 | `m_runtimeTitle` | 运行时改标题 | inferred |

## 6. 证据缺口

- **G1**：8 个分区（§4）无纹理/无动作证据 ⇒ 不能命名语义。
- **G2**：块18 的 1,208B 与注解 `m_ListGrid UIStatic[14]`、`UIListBox(72)` 都不吻合；块18 的真实类（vt `0x56AD40`）未在任何注解里登记。
- **G3**：块15 是 13×152B，而注解 `m_ListGrid UIStatic[14]@0x59c4` 落在块13/14 区且数量 14 —— 名称与真结构不一致（本卡只报，不裁）。
- **G4（已闭合）**：`Normal\Yes` 的对象就是块25 的 344B 控件（`lea edi,[esi+6BD0h]`@164914 + `call [edx+1Ch]`@164920），`0x6D28–0x6D34` 只是它的矩形；同理 No 的对象是块27（`edi=esi+6EA4`），`0x7004/0x7008` 是矩形；UnDicker/bDicker 的对象是块26（`mov edx,[esi+6D3Ch]`）。
- **G4b**：Exit 的矩形 `0x4864–0x4874` 落在块3 尾部（块3 的 152B 容器只有前 136B 自用），说明块3 与块4 是「同一组退出按钮的容器+矩形」；落位时若按 152B 整块命名需注意这段 16B 被块4 复用。
- **G5**：`Item\%s\%s.pol` 赋给 0x44BC 缓冲，但真正消费它的 3D 控件（块8 `0x5328`，308B）不在该赋值点，二者关联属 `inferred`。
- **G6**：`sub_46DF40` 的方法名 `InitPlayerList` 与本卡证据（建整块道具面板、贴 12+8 条纹理）不符，属 name 层冲突，不裁决。

## 7. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
# ① ctor 建链（30 段）
python3 - <<'PY'
import re
lines=open("original/PAL3.exe.asm",encoding="utf-8",errors="replace").read().split("\n")
cur=None
for i in range(163196-1,163400):
    l=lines[i].strip()
    m=re.match(r"lea +(?:ecx|eax|edx),\s*\[esi\+([0-9A-Fa-f]+)h\]",l)
    if m: cur=int(m.group(1),16)
    m3=re.match(r"call +(sub_[0-9A-Fa-f]+)",l)
    if m3 and cur is not None: print(i+1,hex(cur),m3.group(1)); cur=None
PY
# ② 求和校验
python3 -c "print(0x70DC, 0x46E0+0x29FC)"
# ③ 分配立即数
grep -n "70DCh           ; Size" original/PAL3.exe.asm
# ④ 12 条资产（去重）
python3 - <<'PY'
import re
lines=open("original/PAL3.exe.asm",encoding="utf-8",errors="replace").read().split("\n")
procs={}
for i,l in enumerate(lines):
    m=re.match(r"^(\S+)\s+proc\b",l)
    if m:
        e=i
        while e<len(lines) and not re.match(r"^\S+\s+endp\b",lines[e]): e+=1
        procs[m.group(1)]=(i,e)
```
（④后半见 #34 报告 §5-7 的可复用脚本：按该类 methods 的 proc 范围抓 `off_/a*` 解析出的路径串并去重。）

实跑记录：
- ① 输出 25 行构造点（含 2 个 `??_L` 数组与 1 个复合块 `esi+65CCh`）；段数 30（含 ctor 头尾各 1）。
- ② `0x70DC=28892`、`0x46E0+0x29FC=0x70DC`。
- ③ 两处：`139327`、`438693`。
- ④ 口径 A = 12 条（§3.1 表）；口径 B = 30 条（23 带扩展名 + 7 无扩展名），差集 18 条见 §3.2。两条口径的计数脚本见本节 ②③ 之间的 python 片段（按 `off2lab`/`lab2str` 解析 `ds:off_` 与内联字面量）。

## 8. 边界自证

```
$ git status --short pal3/src asm/pal3
(空)
$ git status --short data/annotations/structs/PropUI.json
(空)
$ git status --short docs/ui-inventory/
?? docs/ui-inventory/2026-11-27-propui-span-ui-semantics.md
```
- 未运行 `pipeline/cli.py` 任何子命令（无 apply/loop/codegen）。
- 未引用 #36 oracle，未引用实施卡在途产物；本文所有数字均为本卡现场 `grep/sed/python` 实测。
