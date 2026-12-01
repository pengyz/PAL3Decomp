# SkillUI 53 条外来员的界面侧用途取证（R6·#27）

- 任务：`tsk_01M8C9AWWJF9Q5AMY9RFJY`（#27，承接 #20，服务将来裁表）
- 日期：2026-11-26 / 2026-11-27
- 作者：知微（UX）
- 写面：仅 `docs/ui-inventory/`

## §0 声明、证据分级、统计口径

### §0.1 只读与范围声明

- **只读**：本卡未修改任何 annotation、未运行 `pipeline/cli.py` 的 apply/export/codegen/loop 任何子命令、未改生成树（`pal3/src`、`asm/pal3`）。自证见 §8。
- **非命名裁决**：本卡**不裁决** SkillUI 这个类名是否成立、不裁决这 53 条成员该不该留在 SkillUI、不给任何成员改名。本卡只回答「这 53 条成员在**界面**上各自是什么、在本类的真实函数里是否被用到」，把裁表需要的界面侧证据摆出来，裁决交给后续的归位/裁表卡。
- 本卡**不重复** #20 的结论（实例存在性、功能域=Appraise/Exhibit、ctor 建链闭包），只在需要处引用其结论并给出文件路径。

### §0.2 证据四级（每个判定都要标级别）

| 级别 | 含义 | 本卡例子 |
|---|---|---|
| `code` | 反汇编/伪码里能直接读出的结构或访问 | `mov [ecx+esi+438h], bl`、`push 5` + `push 0F8h` 的 `??_L` |
| `string` | 二进制里的资产串/文件串 | `SubGame\Appraise\Do\queue`、`Do\unQueue.tga` |
| `name` | 只有名字/注解层面，无二进制访问 | 53 条成员的 `m_pRoleState*` 语义来自移植 |
| `inferred` | 由结构+上下文推断，需写依据与下一步 | 「`0x160` 那排是展厅底部操作按钮」 |

### §0.3 统计口径（本卡的核心方法问题，先说清）

统计「某成员有没有被访问」必须锁定**访问形态**，否则数字会假高：

1. `this` 在本类函数里固定在 `esi`（ctor/dtor/Init 都是 `mov esi, ecx` 之后全程用 `esi`）。
2. 带下标的成员访问形态是 `[<索引寄存器>+esi+<disp>h]`，例如 `mov [ecx+esi+438h], bl`。
3. 因此本卡口径 = **括号内必须出现 `esi`，且以 `+<HEX>h]` 精确结尾**。
4. **`esi` 本身会被重定基**：OnMessage 里有 `add esi,820h`（`asm:443953`、`:443984`）、`add esi,158h`（`:443961`、`:443992`）、`lea esi,[esi+ecx*8+160h]`（`:443640`），Render 里有 `lea esi,[ebp+8CFCh]`（`:443063`）+ `add esi,248h`（`:443086`）。⇒ 文本命中后必须**按当次 `esi` 基址换算**成绝对偏移，否则会把「某个控件的字段」误当成「`this` 的成员」（本卡的 `0x438` 就是这类伪命中，见 §2/§3.3）。

第一版曾用「任何基址寄存器 + 位移」，结果把 `[esi+1488h]`、`[eax+esi+10488h]` 这类**更大位移的后缀**也算成 `0x488` 的访问，造成 `0x488` 被记 33 次（精确 4 次）；若直接对反汇编文本做后缀 grep，则会得到 101 行（含同一行里其它对象的位移）。本报告的所有数字都是修正口径后的结果，复现脚本见 §7。

## §1 53 条外来员逐条判定

「本类访问」列的计数=SkillUI 的 8 个有地址函数（ctor `sub_525120` / 删除式 dtor `sub_525520` / dtor `sub_525540` / Init `sub_5257B0` / Render `sub_526660` / Update `sub_526740` / OnMessage `sub_526A40` / `sub_527510`）内的命中次数。

| 偏移 | 声明名 / 类型 | 本类访问 | 界面用途判定（若成立属哪个界面） | 级别 |
|---|---|---|---|---|
| 0x094 | `m_pRoleStatePanel` `UIStatic*[4]` | 0 | 战斗结算界面的角色状态面板数组（4 格） | name |
| 0x0a4 | `m_pRoleStateFace` `UIStatic*[5]` | 0 | 同上，5 名角色头像框 | name |
| 0x0b8 | `m_pRoleStateFaceName` `UIStatic*[5]` | 0 | 同上，5 名角色名字文本 | name |
| 0x0cc | `m_pRoleStateAttackInc` `UIStatic*[11]` | 0 | 能力值增减文本（攻击上升），11 格=5 角色+队友位 | name |
| 0x0f8 | `m_pRoleStateAttackDec` `UIStatic*[11]` | 0 | 攻击下降文本 | name |
| 0x124 | `m_pRoleStateDefenceInc` `UIStatic*[11]` | 0 | 防御上升文本 | name |
| 0x150 | `m_pRoleStateDefenceDec` `UIStatic*[11]` | 0 | 防御下降文本 | name |
| 0x17c | `m_pRoleStateLuckInc` `UIStatic*[11]` | 0 | 幸运上升文本 | name |
| 0x1a8 | `m_pRoleStateLuckDec` `UIStatic*[11]` | 0 | 幸运下降文本 | name |
| 0x1d4 | `m_pRoleStateSpeedInc` `UIStatic*[11]` | 0 | 速度上升文本 | name |
| 0x200 | `m_pRoleStateSpeedDec` `UIStatic*[11]` | 0 | 速度下降文本 | name |
| 0x22c | `m_pRoleStateStable` `UIStatic*[11]` | 0 | 状态「稳定」文本 | name |
| 0x258 | `m_pRoleStateBlank` `UIStatic*[11]` | 0 | 状态「封」文本 | name |
| 0x284 | `m_pRoleStateForbid` `UIStatic*[11]` | 0 | 状态「禁」文本 | name |
| 0x2b0 | `m_pRoleStateSleep` `UIStatic*[11]` | 0 | 状态「眠」文本 | name |
| 0x2dc | `m_pRoleStateChaos` `UIStatic*[11]` | 0 | 状态「乱」文本 | name |
| 0x308 | `m_pRoleStateMad` `UIStatic*[11]` | 0 | 状态「狂」文本 | name |
| 0x334 | `m_pRoleStateMirror` `UIStatic*[11]` | 0 | 状态「镜」文本 | name |
| 0x360 | `m_pRoleStateWall` `UIStatic*[11]` | 0 | 状态「壁」文本 | name |
| 0x38c | `m_pRoleStateBound` `UIStatic*[11]` | 0 | 状态「缚」文本 | name |
| 0x3b8 | `m_pRoleStateHermit` `UIStatic*[11]` | 0 | 状态「隐」文本 | name |
| 0x3e4 | `m_pRoleStateImmunity` `UIStatic*[11]` | 0 | 状态「免」文本 | name |
| 0x410 | `m_pWinPanel` `UIStatic*` | 0 | 战斗胜利面板 | name |
| 0x414 | `m_pLosePanel` `UIStatic*` | 0 | 战斗失败面板 | name |
| 0x418 | `m_pRoleStateHP` `UIProgressBar*[4]` | 0 | 4 名角色血条 | name |
| 0x428 | `m_pRoleStateGP` `UIProgressBar*[4]` | 0 | 4 名角色灵力条 | name |
| 0x438 | `m_pRoleStateMP` `UIProgressBar*[4]` | 0（文本命中 2，**均为伪命中**） | 2 条写入实际落在 `this+0xC58+idx`（`esi` 先被 `add esi,820h` 重定基），是 3 条 16B 记录之后的 4 字节标志区，与「血条」无关 | code（伪命中已换算） |
| 0x448 | `m_pRoleStateSword` `UIProgressBar*` | 0 | **该偏移正好=第 4 个 UIPushButton 起点**（§3.3） | code |
| 0x44c | `m_pTrickName` `UIStaticCB*` | 0 | 招式名文本 | name |
| 0x450 | `m_pTrickName2` `UIStaticCB*` | 0 | 招式名文本（第二条） | name |
| 0x454 | `m_pDialogBack` `UIStatic*` | 0 | 对话框背景 | name |
| 0x458 | `m_pResultLevelup` `UIStatic*` | 0 | 「升级」结算文本 | name |
| 0x45c | `m_pResultWindLvup` `UIStatic*` | 0 | 风系升级文本 | name |
| 0x460 | `m_pResultThunderLvup` `UIStatic*` | 0 | 雷系升级文本 | name |
| 0x464 | `m_pResultWaterLvup` `UIStatic*` | 0 | 水系升级文本 | name |
| 0x468 | `m_pResultFireLvup` `UIStatic*` | 0 | 火系升级文本 | name |
| 0x46c | `m_pResultEarthLvup` `UIStatic*` | 0 | 土系升级文本 | name |
| 0x470 | `m_pResultDoubleLvup` `UIStatic*` | 0 | 双倍升级文本 | name |
| 0x474 | `m_pResultGetItem` `UIStatic*` | 0 | 获得道具文本 | name |
| 0x478 | `m_pMain` `CCBControlWindow*` | 0 | 战斗主控制窗 | name |
| 0x47c | `m_pItemWindow` `CCBItemWindow*` | 0 | 物品窗 | name |
| 0x480 | `m_pParabolaWindow` `CCBParabolaWindow*` | 0 | 抛物线（掉落）窗 | name |
| 0x484 | `m_pMagicWindow` `CCBMagicWindow*` | 0 | 法术窗 | name |
| 0x488 | `m_pSkillWindow` `CCBSkillWindow*` | 0 | 技能窗 | name |
| 0x48c | `m_pAIWindow` `CCBAIWindow*` | 0 | AI 窗 | name |
| 0x490 | `m_pLineupWindow` `CCBLineupWindow*` | 0 | 阵型窗 | name |
| 0x494 | `m_pProtectWindow` `CCBProtectWindow*` | 0 | 保护窗 | name |
| 0x498 | `m_pResultWindow` `CCBResultWindow*[4]` | 0 | 结算窗数组（4 个） | name |
| 0x4a8 | `m_pFiveNimbusWindow` `CCBFiveNimbusWindow*` | 0 | 五灵轮窗 | name |
| 0x4ac | `m_pCBSystem` `CCBSystem*` | 0 | 战斗系统对象 | name |
| 0x4b0 | `m_pUtil` `CUtil*` | 0 | 工具对象 | name |
| 0x4b8 | `m_Task` `tagUITask[19]` | 0 | UI 任务队列（19 条） | name |
| 0xa30 | `fp` `CCBUI_funcptr_t` | 0 | 回调函数指针槽 | name |

**结论（一句话）**：53 条外来员在本类的全部 8 个有地址函数里，**真实成员访问 = 0 条**。唯一的两条文本命中（`0x438`，`asm:443955`/`:443986`）经 `esi` 重定基换算后落在 `this+0xC58+idx`，是另一块 4 字节标志区（§0.3 第 4 条、§3.3）。也就是说：**这批成员在 SkillUI 这个类里没有任何界面侧使用证据**，它们的语义全部只来自「名字被从 CCBUI 搬过来」。

**读表约定**：表中「本类访问=0」即该员的判定为「**无界面用途证据（本类）**」，其取证入口统一在 §5-E6（要坐实「界面不使用」需先有 Appraise/Exhibit 的控件↔成员映射）；「界面用途判定」列写的是**在它的原界面（战斗结算）里**的名字层含义，级别记为 `name`，不得当成本类的 `code` 证据。

## §2 抽样双读：同偏移在 SkillUI vs CCBUI

抽 7 条做对照（SkillUI 侧取全部 8 个函数，CCBUI 侧取 `0x516000–0x51A000` 区间内的 28 个方法，口径同 §0.3）。

| 偏移 | SkillUI 访问 | CCBUI 访问 | CCBUI 侧指令原文（节选） | 判读 |
|---|---|---|---|---|
| 0x438 `m_pRoleStateMP` | 0（文本命中 2 条，均为伪命中） | 10（`sub_5177B0:421367` `mov [esi+438h], eax`、`:421427/421442/421444` `mov ecx,[esi+438h]`） | 真正把它当指针用 | SkillUI 的 2 条文本命中是 `add esi,820h` 之后写的 `this+0xC58+idx`（`asm:443952–443955`、`:443983–443986`），不是本成员；CCBUI 的 10 次才是真成员 |
| 0x488 `m_pSkillWindow` | 0 | 4（`sub_5160A0:419294` `mov [esi+488h], eax`；`sub_5181E0:422315`、`sub_518B30:423250/423267` 读） | ctor 里写、Update/OnMessage 里读 | CCBUI 有完整生命期（建→用），SkillUI 0 次 |
| 0x470 `m_pResultDoubleLvup` | 0 | 2（`sub_5181E0:422414`、`sub_5183C0:422563` 读） | 只在结算时读 | 同上 |
| 0x478 `m_pMain` | 0 | 1（`sub_5181E0:422454` `lea ebx,[esi+478h]`） | 取地址传下游 | 同上 |
| 0x48c `m_pAIWindow` | 0 | 1（`sub_5181E0:422317` 写） | 构造时赋值 | 同上 |
| 0x490 `m_pLineupWindow` | 0 | 1（`sub_5181E0:422469` `lea edi,[esi+490h]`） | 取地址传下游 | 同上 |
| 0x44c `m_pTrickName` | 0 | 2（`sub_517DF0:422126` `lea edi,[esi+44Ch]`、`sub_5181E0:422366` 读） | 取地址+读 | 同上 |

判读一致：**同一批名字在原类（CCBUI）里有真实访问链，在 SkillUI 里没有**。这不是「名字对不对」的问题，而是「这批成员不属于这个类」的问题——正是裁表要处理的情形。

## §3 `0x160` 的 5 个 UIPushButton：是什么、绑了什么资产

### §3.1 结构（`code`）

- ctor `sub_525120` 用 `??_L` 建 5 个 `UIPushButton`：`asm:441528 push 5`、`asm:441529 lea eax,[esi+160h]`、`asm:441531 push 0F8h`（元素 248B）、`asm:441536 call ??_L`。
- 起点序列（步长 `0xF8`）：`0x160 / 0x258 / 0x350 / 0x448 / 0x540`，末端 `0x540+0xF8=0x638`；`0x638–0x658` 在 ctor 里没有写入（20B 未初始化间隙），`0x658` 起是第 1 个 UIFrameContainer（`sub_4422E0`）。

### §3.2 Init 里怎么绑资产（`code`+`string`）

Init `sub_5257B0` 在 `asm:442205–442238` 起一个循环：

- `asm:442205–442208` 设矩形初值 `[var_70]=0x78`、`[var_6C]=0xA2`、`[var_68]=0xA0`、`[var_64]=0xD0` ⇒ 首格 `left=0x78, top=0xA2, right=0xA0, bottom=0xD0`（40×46 像素）。
- `asm:442209 mov ebp, offset off_5706AC`（5 项表的头）、`asm:442210 lea edi,[esi+160h]`（第 1 个按钮）。
- 循环体（`loc_525B37`，`asm:442212` 起）：
  - `asm:442216 mov eax, ds:off_570680` = **`SubGame\Appraise\Do\queue`**
  - `asm:442220 mov eax,[ebp+0]`（本轮表项）→ 作为第 1 个栈参
  - `asm:442225 call dword ptr [edx+1Ch]`（虚槽 7：建控件）
  - `asm:442227 mov eax, ds:off_570684` = **`SubGame\Appraise\Do\unQueue.tga`** → `asm:442233 call sub_440CE0`（给该按钮设第二张图）
  - `asm:442236 add eax,28h` + `asm:442237 add edi,0F8h`：矩形右移 40px、按钮指针 +248B
  - `asm:442238 cmp ebp, offset off_5706C0`：表尾判断
- 下一轮（`asm:442281 lea edi,[esi+820h]`、`asm:442282 lea ebx,[esi+0C28h]`、表头改 `off_5706C0`）用同一套形态建 **3 个 344B 控件**（`0x820/0x978/0xAD0`），图标对换成 `asm:442288 Do\Magnifier` / `asm:442309 Do\unMagnifier.tga`（`string`）。

⇒ 界面读法（`inferred`，依据=位置+矩形+图标对）：`0x160` 那排是**展厅界面底部一排 5 个横排操作按钮**，常态/按下各有专用图（`queue`/`unQueue`）；`0x820` 那 3 个是**鉴定动作按钮**（放大镜常态/按下）。这与 #20 的功能域判定（Appraise/Exhibit 鉴定·展厅）方向一致。

### §3.3 关键：表项与外来员偏移的重叠（`code`，裁表的直接理由）

5 项表 `off_5706AC`（`.rdata`，`asm:539561` 起 5 个 `dd`，止 `off_5706C0@asm:539567`）的目标准字是 `byte_AA0C01`…`byte_AA0C05`（5 个相邻字节地址，落在 `.data` 的未初始化尾部 ⇒ **运行时才填内容的缓冲**）。3 项表 `off_5706C0` 的目标准字是 `byte_AA0C28`、`byte_AA0C29`、`dword_AA0C30`。

同一批表项在 OnMessage 里被当**标识**比对：`asm:443470–443480`（case 1001）`mov ecx, offset off_5706AC` → `cmp edx,[ecx]` → `add ecx,4` → `cmp ecx, offset off_5706C0`。说明这 5 项是「5 个按钮各自的标识/名字」，与按钮一一对应。

而外来员偏移恰好压在这批按钮上：

| 外来员偏移 | 真实对象 | 关系 |
|---|---|---|
| `0x150` `m_pRoleStateDefenceDec` | `UIStatic*[11]` = 44B，span `0x150–0x17C` | **跨过第 1 个 UIPushButton 起点 `0x160`**（0x160–0x638 整团） | 声明本身跨进按钮数组首元素 |
| `0x258` `m_pRoleStateBlank` | 第 2 个 UIPushButton 起点（`0x160+0xF8`） | **完全重合** |
| `0x448` `m_pRoleStateSword` | 第 4 个 UIPushButton 起点（`0x160+3×0xF8`） | **完全重合** |
| `0x438` `m_pRoleStateMP` | **不在按钮里**：`esi` 被 `add esi,820h` 重定基后，写入落在 `this+0xC58+idx` | 该处是 3 条 16B 记录（`0xC28+16i`）之后的 4 字节标志区，`idx` 来自 `[this+0x1824]`（取值 3，`asm:443954`） |

**`0x438` 两条命中的换算链（`code`）**：

- `asm:443952 mov ecx,[esi+1824h]` → `asm:443953 add esi,820h` → `asm:443955 mov [ecx+esi+438h], bl`；
- `asm:443983 mov eax,[esi+1824h]` → `asm:443984 add esi,820h` → `asm:443986 mov [eax+esi+438h], bl`；
- 实际地址 = `[this+0x1824] + (this+0x820) + 0x438` = **`this+0xC58+idx`**，不是 `this+0x438`；
- 索引来源与同族结构：`asm:443324 mov eax,[esi+1824h]; shl eax,4; lea ecx,[eax+esi+0C28h]`（3 条 16B 记录 = `0xC28+16i`，作为矩形指针传给 `sub_445FA0`），`asm:443503 mov [esi+1824h], edi`（`edi=3`，见 `asm:443954 mov edi,3`）；
- 这 4 字节在 ctor 里被初始化：`asm:441694 lea edx,[esi+0C58h]` + `asm:441707 mov [edx],cx`（`ecx=0x01010101`）+ `asm:441709 mov [edx+2],cl` ⇒ **`0xC58–0xC5C` 是 4 个 0x01 的标志字节**，随后 `0xC5C` 才是第 6 个 `UIPushButton`（ctor `asm:441553 lea ecx,[esi+0C5Ch]`）。

⇒ 注解把「按钮数组的元素起点」和「按钮体内字段」当成了独立指针成员。这是「这批成员应当裁掉」最直观的界面侧证据（本卡只给证据，不裁决）。

## §4 与 #20 / #18 的衔接

- #20（`docs/ui-inventory/2026-11-26-skillui-ui-inventory.md`）已证：本类有实例、功能域=Appraise/Exhibit、ctor 建链闭包到 `0x18E34`、53 条成员是 CCBUI 移植。本卡在**成员使用面**上补完：移植过来的成员在本类**没有任何访问**，所以它们既不可能是「本类真实布局的注释」，也不可能是「留给后续填的类型」——它们只是名字。
- #18（`docs/ui-inventory/2026-11-26-saleui-residual-ui.md`）的教训在本卡复用：统计前先定 `this` 口径。本卡第一版就是踩了同类坑（后缀匹配假阳性 33→4），已写进 §0.3。

## §5 证据缺口（单列）

| 编号 | 缺口 | 现有证据 | 下一步取证入口 |
|---|---|---|---|
| E1 | 5 项表（`off_5706AC`…`off_5706C0`）与 3 项表（`off_5706C0` 起）的**具体名字内容** | 只知道是 5 个/3 个「标识/名字」缓冲（`byte_AA0C01` 起，`.data` 未初始化区） | 找运行时写入点：`.text` 内无对 `0xAA0C0x` 的写；应查 `SubGame\Appraise\Exhibit\*.dft` 的加载器（`asm:446192` 起 `InitSkillDisplay` 里 `Appraise.dft`）是否把名字填进该区 |
| E2 | `this+0xC58` 的 4 字节标志区、`0xC28+16i`（i<3）的 3 条 16B 记录各是什么 | 标志区：ctor 写入 `0x01010101`（`asm:441694/441707/441709`），OnMessage 在 `asm:443955/443986` 用 `[this+0x1824]`（=3）作索引按字节改写；记录区：`asm:443324 shl eax,4; lea ecx,[eax+esi+0C28h]` 把 16B 记录当矩形指针传给 `sub_445FA0`，随后 `0xC5C` 是第 6 个 `UIPushButton` | ①对 `0xC28` 记录按 `tagRECT` 验形（4 dword = left/top/right/bottom）；②找 `0xC58+idx` 的**读点**（判断这 4 个标志谁消费、与 3 条记录怎么对应）；③3 条记录 + 4 标志共 52B（`0xC28–0xC5C`）在注解里无成员 |
| E3 | `0x160` 5 个按钮的**文案/功能**（鉴定里具体哪 5 个动作：开始/放弃/换位/…） | 只有图标对 `queue`/`unQueue` 与横排位置 | 查 `SubGame\Appraise\Do\` 下其它资产（`DoingBk`/`Result`/`TimeBarbk`/`TimeBarFo`/`ExhibitZoom`/`Magnifier0`）与各按钮区的绑定代码 |
| E4 | `0x820` 3 个 344B 控件是什么类别 | `code`=3×344、图标 `Magnifier`/`unMagnifier`；`inferred`=放大镜动作按钮 | 该控件 vtable `0x56AC70` 尚无注解类（#20 E1）⇒ 先定类身份 |
| E5 | `m_Task tagUITask[19]` 在界面上的消费方 | 本类 0 访问 | 查 `tagUITask` 的全局消费函数（`pal3_names` 里任务队列相关） |
| E6 | 53 条成员「在 Appraise/Exhibit 界面上对应哪个可见控件」 | 只有名字（来自 CCBUI） | 本卡判定为**无界面用途证据**；若要坐实「界面不使用这些控件」，需给 Appraise/Exhibit 的控件清单（资产串已够，但缺控件↔成员映射） |

## §6 将来裁表的判断顺序（建议，供裁决卡使用）

1. **先看对象重叠**（本卡 §3.3）：外来员偏移若落在真实控件数组的元素起点/体内，直接判「名字错位」，无需再找访问。
2. **再看本类访问**（本卡 §1）：本类 8 个有地址函数里 0 次 ⇒ 「无本类使用证据」。
3. **再看原类访问**（本卡 §2）：同偏移在原类（CCBUI）里访问链完整 ⇒ 名字本身有意义，只是归属错。
4. **最后才谈语义**：以上三步都没有相反证据时，成员语义只能标 `name`，不得升 `code`。

即：**归属（重叠/访问）优先于语义（名字）**。这与项目「名字不作为归属证据」的既有纪律一致。

## §7 复现命令

```bash
# ① 本类 53 员 + 8 个方法的地址
python3 -c "import json;d=json.load(open('data/annotations/structs/SkillUI.json'));print(d['binary_size'],len(d['known_members']),len(d['methods']));print(sorted(int(k,16) for k in d['known_members'])[:3])"

# ② 口径修正的对照：粗暴后缀匹配会把 0x488 记成 33 次（同一行会命中 1488h/10488h 等更大位移）
grep -c "488h\]" original/PAL3.exe.asm           # 101 行（含非本偏移）
# 精确口径（this=esi、尾匹配）在 CCBUI 侧的 0x488 只有 4 次：见 §2 表

# ③ 本类命中（文本 2 条，均为伪命中：esi 已被 add 0x820h 重定基 → 实际 = this+0xC58+idx）
grep -n "\[ecx+esi+438h\]\|\[eax+esi+438h\]" original/PAL3.exe.asm
# 换算链（前后各看一行即可看到 add esi,820h）
sed -n '443950,443956p;443981,443987p' original/PAL3.exe.asm
# 4 字节标志的 ctor 初始化 + 0xC5C 的第 6 个按钮
sed -n '441692,441712p;441551,441556p' original/PAL3.exe.asm

# ④ 5 个按钮的 ctor 与 Init 循环
sed -n '441526,441537p;442205,442240p' original/PAL3.exe.asm

# ⑤ 三排按钮的图标对
sed -n '442214,442235p;442286,442312p' original/PAL3.exe.asm

# ⑥ 5 项表 / 3 项表的 .rdata 内容 + OnMessage 的标识比对
sed -n '539559,539572p;443469,443482p' original/PAL3.exe.asm
```

实跑记录（2026-11-27）：

- ③ 输出恰为 `443955`、`443986` 两行（`mov [ecx+esi+438h], bl` / `mov [eax+esi+438h], bl`）；`sed` 前后文显示各自前面紧跟 `add esi, 820h`，故两行实际写的是 `this+0xC58+idx`；第三段输出含 `lea edx,[esi+0C58h]`、`mov [edx],cx`、`mov [edx+2],cl` 与 `lea ecx,[esi+0C5Ch]`。
- ④ 输出含 `push 5` / `lea eax,[esi+160h]` / `push 0F8h` / `call ??_L`，以及 `lea edi,[esi+160h]`、`mov ebp, offset off_5706AC`、`cmp ebp, offset off_5706C0`。
- ⑤ 输出含 `SubGame\Appraise\Do\queue`、`unQueue.tga`、`Magnifier`、`unMagnifier.tga`。
- ⑥ 输出含 `off_5706AC dd offset byte_AA0C01` 起的 5 项、`off_5706C0 dd offset byte_AA0C28` 起的 3 项，以及 `cmp edx,[ecx]` 的比对循环。

## §8 边界自证

```
$ git status --short pal3/src asm/pal3 | wc -l
0
$ git status --short data/annotations/structs/SkillUI.json | wc -l
0
$ git status --short docs/ui-inventory/
?? docs/ui-inventory/
```

- 本卡唯一新增文件 = 本报告；`docs/ui-inventory/` 目录此前已由 #5 建立，仍为未跟踪状态。
- 未运行 `pipeline/cli.py` 任何子命令；未改动任何 annotation / 生成源码 / 反汇编产物。
- 报告本身的行数等易变元数据不在正文硬编码，避免提交后失真。
