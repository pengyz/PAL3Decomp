# R6 UI 语义取证底稿：SkillUI（vtable 0x5706CC / 101,940B）洞区界面盘点

> 任务：#20 `tsk_01M8C53YDCNPQZKQCVXZKW`（owner 知微 / mem_ux，写面 `docs/ui-inventory/`）
> 日期：2026-11-26
> 边界：**只读**。本卡未写 annotation、未跑 pipeline 任何子命令、未改生成树（§9 自证）。

## §0 声明与口径

**声明一（只读）**：本文只读 `data/annotations/`、`asm/pal3/decomp/`、`asm/pal3/pal3_names.json`、`original/PAL3.exe.asm`、`data/status/struct_holes_20261125.json`、`pal3/src/`。未执行 `pipeline/cli.py` 任何子命令，未写 `data/annotations/`、未写 `data/status/`、未改 `pal3/src/` 与 `asm/pal3/`。

**声明二（非命名裁决）**：本文**不裁决类名、成员名、函数名**。文中出现的 `SkillUI`、`InitSkillUI`、`JusticeBookUI`、`InitSkillDisplay` 等均来自注解或 `pal3_names`，是**被检对象的现有标签**，不是本文结论。凡本文与标签冲突处，只列证据与缺口，改名/落位由后续实施卡与裁决卡处理。

**证据四级**（全文每条结论后标）：

| 级 | 含义 | 本文用法 |
|---|---|---|
| `code` | 二进制里可直接读出的形态：分配立即数、vtable 写、`??_L`/`??_M` 参数、成员偏移读写、算术闭包 | 最高；可复现命令见 §8 |
| `string` | 字面量/资源串及其 xref，能直接指认界面域 | 与 code 同级但只指向"哪个界面"，不指向布局 |
| `name` | 注解成员名、`pal3_names` 类名/函数名、PDB 形名 | **只作线索**；本仓已多次实测名字与语义不符（见 §6 E5） |
| `inferred` | 由结构+位置+资源推出的界面用途判断 | 必写"依据"与"下一步取证" |

**统计口径（先声明，再统计）**：
- 触达统计一律用 **`[esi+disp]` 形态**：即把该函数体内形如 `[esi+XXXXh]` 的反汇编内存操作数按 `disp` 分桶。它捕获"this 在 esi"的常规 thiscall 形态；**漏掉** this 在 `ecx/eax` 且用 `lea …,[reg+disp]` 的写法（§3 已按函数手补说明）。
- "洞"的定义沿用 census（`data/status/struct_holes_20261125.json`）：按 VC6 对齐规则（char 1 / short 2 / 其余 4 / double 8）扣除成员间与尾部 pad 后的溢出字节。

## §1 类实例前提核查（结论：**有实例**，与 MagicUI 不同型）

任务要求先核查"有没有实例"，不得默认有。核查结果：**这个 101,940B 的对象在本 exe 里确实被构造出来，且被一个上级对象持有**。六条独立证据：

| # | 证据 | 位置 | 级别 |
|---|---|---|---|
| I1 | 分配立即数：`push 18E34h ; Size` → `call ??2@YAPAXI@Z`，紧接着 `mov ecx,eax` / `call sub_525120` | `original/PAL3.exe.asm:445068`（alloc）、`:445076`（ctor） | `code` |
| I2 | 构造器写 vtable：`mov dword ptr [esi], offset off_5706CC`（`off_5706CC` 定义于 `:539571`，7 槽） | `original/PAL3.exe.asm:441685` | `code` |
| I3 | 工厂把新对象存进上级对象：`mov [esi+6C0h], eax`（紧跟 `call sub_5257B0(ecx=新对象, arg=esi)`） | `original/PAL3.exe.asm:445087`、`:445088` | `code` |
| I4 | 三方持有关系：工厂随后 `mov ecx,[esi+6BCh]`（=先建的 `JusticeBookUI`，56,192B）→ `mov [ecx+31CCh], edx`（edx=本类指针） | `original/PAL3.exe.asm:445092` | `code` |
| I5 | 析构对：`sub_525520`（删除式，vtable slot5）→ `call sub_525540` + `operator delete`；`sub_525540` 序言再写同表 `off_5706CC` | `original/PAL3.exe.asm:441765`（入口）、`:441810`（写表） | `code` |
| I6 | 创建链：`UIGameFrm::_init_44F8D0`（`sub_44F8D0`，jumptable `jpt_44F8F6`）**case 8** → `new(0x6E0)`=`UICoverFrm` → `call sub_527A80`（即 I3/I4 的工厂） | `original/PAL3.exe.asm:123429`（case 8 + `push 6E0h`）、`:123450`（`call sub_527A80`） | `code` |

**与 MagicUI 的差别（供 R5 判断处置方式）**：MagicUI 是"无分配的合成类"（`.text` 无 `0x41424` 立即数、无 ctor、`.rdata` 零函数指针）；本类三条全反：**有分配立即数、有 ctor 写表、有 `.rdata` 表 + 有持有者**。所以本类属于"真类、真实例，但**成员表不可信**"这一型（见 §5），处理方式应与 MagicUI（删类条目）不同。

另：`cmp ebp, offset off_5706CC` 在 `original/PAL3.exe.asm:442322` 与 `:443524` 出现两次，属运行期"本类指针/类型"比较形态，同样只可能出现在有实例的类上（`code`）。

## §2 界面功能域判定（结论：受审对象是**鉴定（Appraise）子游戏·展厅（Exhibit）操作界面**）

任务给的候选是"技能面板 / 技能树 / 技能书"。取证结论与这三个候选**都不同**：资源串与调用链一致指向 **`SubGame\Appraise\Exhibit` 这套鉴定子游戏界面**。下面是五条来源（前三条为 `code`/`string` 级且互相独立：分别来自本类初始化、本类每帧更新、以及接收本类的数据初始化函数）。

### S1 本类初始化函数自己加载的整套资产（`string`，来自 `sub_5257B0`）

`sub_5257B0`（`original/PAL3.exe.asm:441939–442737`，`pal3_names` 记 `CCBUI::InitSkillUI`；但见 §6 E5 —— 函数体做的事与"技能"无关）依次取用：

| asm 行 | 资源 |
|---|---|
| `442041` | `SubGame\Appraise\Exhibit\ExhibitRemark.tga` |
| `442101` | `UI\GameMainUI\Communal\smt_Line.tga` |
| `442137` / `442144` | `SubGame\Appraise\Do\TimeBarbk.tga` / `TimeBarFo.tga`（倒计时条背景/前景） |
| `442199` | `SubGame\Appraise\Do\DoingBk.tga`（"鉴定中"底板） |
| `442216` / `442227` | `SubGame\Appraise\Do\queue` / `unQueue.tga`（入列/出列） |
| `442288` / `442309` | `SubGame\Appraise\Do\Magnifier` / `unMagnifier.tga`（放大镜开/关） |
| `442333` | `SubGame\Appraise\Do\Result`（鉴定结果） |
| `442383` | `UI\GameMainUI\MUIDialog\Normal\Yes`（确认键） |
| `442475` | `SubGame\Appraise\Do\ExhibitZoom.tga`（展品放大） |
| `442560` | `SubGame\Appraise\Do\Magnifier0.tga` |
| `442652` | `UI\Flex\Note` |

判读（`inferred`，依据=上表）：`queue/unQueue`+`Magnifier/unMagnifier`+`TimeBar`+`Result` 是一套"**限时、放大镜查看、排队放入、出结果**"的操作流；`ExhibitRemark`/`ExhibitZoom` 指"展品说明/展品缩放"。这组合最贴合**鉴定（鉴宝）小游戏**：把待鉴物放入队列 → 限时用放大镜查看 → 得出鉴定结果。

### S2 每帧更新里的数字精灵目录（`string`，来自 `sub_526740` = vtable slot2 Update）

`original/PAL3.exe.asm:443273`：`SubGame\Appraise\Number\`（数字贴图目录；同族串 `SubGame\Appraise\Number\%d.tga` 见于 `:459967`/`:460000`）。倒计时与结果数值都用这套数字图（`inferred`）。

### S3 接收本类的数据初始化函数（`string`，来自 `sub_528650`）

I3/I4 的工厂在 new 出本类后，把 `(JusticeBookUI, 本类)` 传给 `sub_528650`（`original/PAL3.exe.asm:446150–446604`，`pal3_names` 记 `PAL_GDB::InitSkillDisplay`）。该函数加载：

| asm 行 | 资源 |
|---|---|
| `446192` | `SubGame\Appraise\Exhibit\Appraise.dft`（**鉴定数据表**） |
| `446234` | `SubGame\Appraise\Exhibit\ExhibitRemark.tga` |
| `446294` | `SubGame\Appraise\Exhibit\word_type.tga`（文字图集） |
| `446313` | `SubGame\Appraise\Exhibit\ExhibitBk.tga` |
| `446381` / `446383` | `SubGame\Appraise\Exhibit\Data\` + `%s%s.pol`（**展品 3D 模型**） |
| `446439` | `SubGame\Appraise\Exhibit\ExhibitZoom.tga` |
| `446575` | `SubGame\Appraise\Exhibit\Do` |

判读（`inferred`）：`Appraise.dft` 是鉴定用的表格数据，`Data\%s%s.pol` 是按表加载的展品模型 ⇒ 本类是"**展厅里看展品 + 鉴定操作**"的界面。

### S4 上级挂载点（`code`/`name`）

- `code`：本类由 `UIGameFrm` 的模式分派 **case 8** 创建（I6），父容器是 `UICoverFrm`（`0x6E0`=1,760B，`original/PAL3.exe.asm:444851–444891` 写 vtable `off_5706EC`）。
- `name`：`UICoverFrm` 的注解存在（`data/annotations/structs/UICoverFrm.json`，14,952B）。
- ⇒ 本类是"某个游戏模式（mode 8）下的一层覆盖界面里的子面板"，与战斗 HUD 无关。

### S5 与"技能/技能书"标签的冲突（`name`，列缺口）

`pal3_names` 把 `0x5257B0` 记作 `CCBUI::InitSkillUI`、`0x528650` 记作 `PAL_GDB::InitSkillDisplay`、`0x5282E0` 记作 `JusticeBookUI`，注解 `data/annotations/structs/SkillUI.json` 的 `_naming_note` **自己也写明**："类名标签 'SkillUI' 源自语义链假设(ctor2标签'InitSkillUI'+PAL_GDB::InitSkillDisplay 呼应), 非权威"。⇒ 名字层给的是"技能/天书"，字符串层给的是"鉴定/展厅"，**两者不一致**（列 §6 E5，需 IDA UDT + PDB + 调用流三线复核）。

**域判定小结**：按 `string` 证据（3 条独立来源）判为 **`SubGame\Appraise\Exhibit` 鉴定子游戏·展厅操作界面**；"技能面板/技能树/技能书"三候选**均无字符串支撑**，不采信（`code`/`string`）。这是本卡最重要的落位输入：**R5 不应把本类当技能面板落成员**。

## §3 洞区逐段现状（census 为 4 段；任务描述写 3 段）

census 现版（`data/status/struct_holes_20261125.json`）里本类条目原文：

```json
{"cls":"SkillUI","size":101940,"members":53,"bases":1,
 "holes":[["0x48","0x94",76],["0x4b4","0x4b8",4],["0xa10","0xa30",32],["0xa40","0x18e34",99316]],
 "hole_bytes":99428,"total_holes":4,"vptr_slot_exempt":true}
```

注意：任务描述写"三段洞"，census 实为 **4 段**（另有一段 `0x4b4–0x4b8` 4B）。下面四段都写。

### 3.1 洞1 `0x48–0x94`（76B）—— 窗口矩形 + 窗口尺寸（`code`）

- **声明边界**：前=`UIListBox` 基类（72B=0x48）；后=首成员 `m_pRoleStatePanel UIStatic*[4]@0x94`（**该成员是外来移植，见 §5**）。
- **代码实测**：
  - ctor `sub_525120`：`mov dword ptr [esi+58h], 320h`（800）、`mov [esi+5Ch], 258h`（600）——`original/PAL3.exe.asm:441534`/`:441535`。
  - Init `sub_5257B0`：`[esi+4Ch]=0`、`[esi+48h]=0`、`[esi+50h]=[esi+58h]`、`[esi+54h]=[esi+5Ch]+[esi+4Ch]`，随后把 `{0x48,0x4C,0x50,0x54}` 四个 dword 压栈成一个 RECT 下发——`original/PAL3.exe.asm:442003–442020`。
  - OnMessage `sub_526A40`：`mov dword ptr [esi+50h], 1`——`:443641`（全族唯一一处写 `0x50`；与 Init 的"矩形右边界"用法**不一致**，见 §6 E3）。
- **触达统计（`[esi+disp]` 口径）**：本段合计 14 处——`0x48`:2、`0x4C`:3、`0x50`:3、`0x54`:2、`0x58`:2、`0x5C`:2（ctor 2、Init 11、OnMessage 1）。
- **界面对应（`inferred`，依据=上面的 RECT 压栈 + 800×600）**：`0x48/0x4C/0x50/0x54` 是一个 **clip/显示矩形**（left/top/right/bottom），`0x58/0x5C` 是**窗口逻辑尺寸 800×600**（与 `UIGameFrm::InitUIComponents` 里的 `pRect{0,0,800,600}` 同值，见 `pal3/src/Misc/UIGameFrm.cpp:113-114` 的 `pRect.right=800` / `pRect.bottom=600`）。对应界面：**展厅界面占据 800×600 全屏的显示区**。
- **未覆盖部分**：`0x60–0x94`（52B）在全族函数里 `[esi+disp]` **零命中** ⇒ 写「无证据」；下一步：对该区间做 `lea reg,[esi+…]` 全形态扫描（含 this 在 ecx/eax 的调用）+ IDA UDT readback。

### 3.2 洞2 `0x4b4–0x4b8`（4B）—— 移植遗留的对齐洞（`code`，无界面含义）

- **声明边界**：前=`m_pUtil CUtil*@0x4b0`（4B 指针，止 0x4b4）；后=`m_Task tagUITask[19]@0x4b8`（`tagUITask` 72B，需 8 对齐）。
- **代码实测**：全族 `[esi+0x4b4..0x4b8)` **零命中**。
- **关键旁证**：`data/annotations/structs/CCBUI.json` 的 census 条目里**也有一段一模一样的 `0x4b4–0x4b8` 4B 洞**（见 §5）。⇒ 这 4B 是**成员表移植时一并带过来的对齐洞**，不是本对象真实结构的一部分（`code`）。
- **界面含义**：无（`inferred`，依据=零访问 + 前一成员 4B 指针 + 后一成员 8 对齐）。

### 3.3 洞3 `0xa10–0xa30`（32B）—— 落在真实子对象内部（`code`）

- **声明边界**：前=`m_Task tagUITask[19]@0x4b8` 末端（`0x4b8+19×72=0xa10`，算术闭合）；后=`fp CCBUI_funcptr_t@0xa30`。
- **代码实测**：全族 `[esi+disp]` 在本段 **零命中**；但**真实对象的这一段是有东西的**：ctor 在 `0x820` 起建了 3 个 344B 控件（`0x820/0x978/0xAD0`，`0x820+3×0x158=0xC28`），`0xa10–0xa30` 落在**第二个控件（0x978–0xAD0）的体内**（`code`，见 §4 表）。
- **界面含义**：该 344B 控件的字段（`inferred`）；控件类未注解（vtable `0x56AC70`），⇒ §6 E1。
- **结论**：本段"洞"是**声明错位**造成的假洞——真实对象在此处是一个控件的内部字段，不是空白。

### 3.4 洞4 `0xa40–0x18e34`（99,316B）—— 真实子对象区（`code`）

- **声明边界**：前=`fp@0xa30`（16B，止 0xa40）；后=类尾。
- **代码实测**：这段**不是一块无名缓冲**，而是 ctor 逐个构造的子对象序列，且**算术闭包到类尾**（详见 §4）。触达统计（`[esi+disp]` 口径）：本段合计 **295 处**——ctor 56、Init 79、Update 41、OnMessage 74、`AdvanceToNextSlot`(0x527510) 21、dtor 24。
- **界面对应（分段，`inferred` 依据=控件类型与数量 + §2 的操作流）**：
  - `0x160` `UIPushButton[5]`、`0xC5C/0xD54` 两个 `UIPushButton`、`0x1840` 一个 260B 控件、`0x820` 三个 344B 控件、`0xFA4` 三个 308B 控件 ⇒ **鉴定操作按钮排**（入列/出列/?/确定）。
  - `13×UIFrameContainer`（`0x658/0x6F0/0x788`、`0x1358…0x1780` 八个、`0x1A04/0x1A9C`）⇒ **面板框/展品格框**（与 `ExhibitBk/ExhibitZoom/ExhibitRemark` 三类贴图对应）。
  - `4×UIParticle[36]`（`0x3ADC/0x8CFC/0xDF1C/0x1313C`，共 144 个粒子）= **界面特效池**（元素构造器 `sub_4B4690`：`[0]=100` + `+0x1A4` 内嵌 `UIStatic`，与 `UIParticle` 注解 `0x1A4 _element UIStatic` 吻合）。
  - `5×2` 个 800B 结构（`0x1B3C`，元素构造器 `sub_5254C0`：4 个 `lstrcpyA` 串缓冲 + `+0x264` byte + `+0x284` int[6]）= **鉴定记录/条目表**（该元素类型 `JusticeBookUI` 也建了同样 5×2 组，见 §4 末）。
  - `2×UIRoleDialog`（`0x18384`、`0x188DC`）= **确认/说明对话**（对应 Init 里加载的 `MUIDialog\Normal\Yes`）。

## §4 真实结构：ctor 建链闭包表（`code`，A 级）

`sub_525120`（`original/PAL3.exe.asm:441504–441716`）按序构造，每个子对象的类型用"它自己 `mov dword ptr [esi], offset off_XXXX` 写的 vtable"判定，尺寸用"下一对象起点 − 本对象起点"实测：

| 起始 | 子对象 | vtable → 注解类 | 实测跨度 | 元素 |

|---|---|---|---|---|
| 0x58 / 0x5C | 窗口宽/高 | — | 4+4 | `320h`/`258h` = 800/600 |
| 0x160 | `UIPushButton[5]` | `0x56AD88` → UIPushButton | 5×248=1240 | ctor `sub_440740`，止 0x638 |
| 0x658 | UIFrameContainer | `0x56ADD0` → UIFrameContainer | 152 | `sub_4422E0` |
| 0x6F0 | UIFrameContainer | 同上 | 152 | |
| 0x788 | UIFrameContainer | 同上 | 152 | 止 0x820 |
| 0x820 | 3× 未名控件 | `0x56AC70` → **无注解类** | 3×344=1032 | ctor `sub_43A770`，止 0xC28 |
| 0xC5C | UIPushButton | `0x56AD88` | 248 | 止 0xD54 |
| 0xD54 | UIPushButton | `0x56AD88` | 248 | 止 0xE4C |
| 0xE4C | 未名控件 | `0x56AC70` | 344 | 止 0xFA4 |
| 0xFA4 | 3× 进度条类 | `0x56AC20` → UIProgressBar | 3×308=924 | ctor `sub_439030`，止 0x1340 |
| 0x1340 | `gbVec3D[2]` | 无表 | 2×12 | `??_FgbVec3D` |
| 0x1358,0x13F0,0x1488,0x1520,0x15B8,0x1650,0x16E8,0x1780 | 8× UIFrameContainer | `0x56ADD0` | 8×152=1216 | 止 0x1818 |
| 0x1828/0x182C/0x1830/0x183C | 标量 | — | — | |
| 0x1840 | 260B 控件 | `0x56AD64` → UIButton(注解 344) | 260 | ctor `sub_43F7F0`，止 0x1944 |
| 0x1944 | UITextArea | `0x56AEA4` → UITextArea(192) | 192 | ctor `sub_444F60`，止 0x1A04 |
| 0x1A04 | UIFrameContainer | `0x56ADD0` | 152 | 止 0x1A9C |
| 0x1A9C | UIFrameContainer | `0x56ADD0` | 152 | 止 0x1B34 |
| 0x1B3C | 5×2 个 800B 结构 | 无表 | 5×1608=8040 | `sub_401810(ptr, 320h, 2, sub_5254C0)`，止 0x3AA4 |
| 0x3A9C…0x3ABE | 标量串 | — | — | 含 `dword[esi+3AACh]=3` |
| 0x3ADC | `UIParticle[36]` | 无表（元素 `sub_4B4690`） | 36×584=21,024 | 止 0x8CFC |
| 0x8CFC | `UIParticle[36]` | 同上 | 21,024 | 止 0xDF1C |
| 0xDF1C | `UIParticle[36]` | 同上 | 21,024 | 止 0x1313C |
| 0x1313C | `UIParticle[36]` | 同上 | 21,024 | 止 0x1835C |
| 0x1837C/0x1837D/0x18380 | 标量 | — | — | |
| 0x18384 | UIRoleDialog | `0x56E190` → UIRoleDialog(1,368) | 1368 | ctor `sub_4A12F0`，止 0x188DC |
| 0x188DC | UIRoleDialog | `0x56E190` | 1368 | 止 **0x18E34 = 类尾** |

**闭包核对（两条独立算术，均可复算）**：
1. `0x188DC + 0x558 = 0x18E34`（末对象跨度=1,368）；`0x1313C + 0x36×0x248 = 0x1313C + 0x5220 = 0x1835C`；`0x3ADC + 0x5220×4 = 0x3ADC + 0x14880 = 0x1835C`（四个粒子池首尾相接）。
2. dtor `sub_525540`（`original/PAL3.exe.asm:441791–441935`）以**逆序**逐段拆同一批：`0x188DC`/`0x18384`（`sub_4A1410`=`~UIRoleDialog`）、`0x1313C`/`0xDF1C`/`0x8CFC`/`0x3ADC`（各 `push 24h; push 248h` 的 `??_M`）、`0x1A9C`/`0x1A04`/`0x1780/0x16E8/0x1650/0x15B8/0x1520/0x1488/0x13F0/0x1358`（`sub_442390`，152B）、`0x1944`（`sub_445010`）、`0x1840`（`??1stdiobuf@@UAE@XZ_1`）、`0x120C/0x10D8/0xFA4`（`sub_439130`）、`0xE4C`（`sub_43A810`）、`0xD54/0xC5C`（`??1stdiobuf@@UAE@XZ_2`）、`0x820`（`push 3; push 158h`）、`0x788/0x6F0/0x658`（`sub_442390`）、`0x160`（`push 5; push 0F8h`）。**建与拆逐段一一对应**（`code`）。
   注意 `??1stdiobuf@@UAE@XZ_1/_2` **不是 stdiobuf**：IDA 把三个无名析构器借标到了 CRT 的 `stdiobuf::~stdiobuf` 符号上（同一符号还被当作 `0x160` 数组的 EH dtor 传入）。凡在 asm 里看到 `??1stdiobuf`，按"该地址对象的析构器"读，不要按名字理解（`code`+`name` 陷阱）。

**同型元素旁证（`code`）**：800B 结构 `sub_5254C0` 被 `JusticeBookUI` ctor `sub_5282E0` 以完全相同的参数再用一次（`original/PAL3.exe.asm:445980–445987`：`push offset sub_5254C0; push 2; push 320h; lea edi,[esi+1268h]; call sub_401810; add edi,648h`）⇒ 这个 800B 条目类型是**鉴定界面两个类共用**的记录结构，不是本类私有（对 §2 的域判定是独立旁证）。

## §5 53 个已有成员盘点：**它们是别的类的成员表（移植）**

任务要求挑出"界面语义强的成员"标可信度。先说结论，再给证明：**这 53 条成员里 52 条与 `CCBUI`（`data/annotations/structs/CCBUI.json`，2,632B）逐条同偏移+同名+同类型**，且本类的三小洞与 `CCBUI` 自身的洞表对得上。⇒ 这些名字的**真实宿主是 2,632B 的 CCBUI（战斗界面装配总管），不是本类 101,940B 对象**。

### 5.1 移植证明（三条，互相独立）

| # | 证据 | 数据 |
|---|---|---|
| P1 | 成员集比对：52 条（偏移/名字/类型）**完全相同** | `SkillUI.json` 53 员 vs `CCBUI.json` 59 员 ⇒ 交集 52 全同；SkillUI 独有 1 条 = `fp CCBUI_funcptr_t@0xa30`；CCBUI 独有 7 条 = `0x48 m_pBack`、`0x4c m_pWHFace`、`0x50 m_pWPXFace`、`0x54 m_pWHLove`、`0x58 m_pWPXLove`、`0x5c m_pOk`、`0x68 m_pAttackSequenFace` |
| P2 | 洞表对得上：本类"洞1"恰好=CCBUI 被丢掉的那段前缀（`0x48–0x94`），本类"洞2"=CCBUI 的同址 4B 洞，本类"洞3"=CCBUI 的 `0xa10–0xa48` 被 `fp@0xa30` 截断成 `0xa10–0xa30` | CCBUI census 原文：`holes [["0x60","0x68",8],["0x4b4","0x4b8",4],["0xa10","0xa48",56]]`；SkillUI 原文见 §3 |
| P3 | 结构冲突：ctor 在**被这些成员声明占用的偏移上**建了控件。例：声明 `0xcc m_pRoleStateAttackInc UIStatic*[11]`（止 0xf8）、`0x150 m_pRoleStateDefenceDec UIStatic*[11]`（止 0x17c）；而 ctor 在 `0x160` 建了 `UIPushButton[5]`（5×248B，止 0x638） | `original/PAL3.exe.asm:441529–441536`（`lea eax,[esi+160h]; push 0F8h; push 5`） |

P3 是**决定性**的：一个 248B 的 `UIPushButton` 不可能与"若干 4B 指针数组"共存于同一存储。⇒ 成员表与真实对象互斥，不是"注解不完整"，而是"挂错了类"。

### 5.2 界面语义强的成员（按任务要求列出，但可信度标注为"外来/不适用"）

下表按名字挑出与界面直接相关的条目，**可信度列不是"该条在本类成立"，而是"该条在 CCBUI 里成立、在本类不成立"**：

| 偏移 | 名字 | 类型 | 名字指向的界面物件 | 在本类的可信度 |
|---|---|---|---|---|
| 0x418/0x428/0x438 | `m_pRoleStateHP` / `GP` / `MP` | `UIProgressBar *[4]` | 四主角血/气/神条 | `name`（属 CCBUI；本类 ctor 在 0x820 建的是 344B 未名控件） |
| 0x478 | `m_pMain` | `CCBControlWindow *` | 战斗主控窗 | `name`（同上；本类无 CCB* 子窗所有权证据） |
| 0x484/0x488 | `m_pMagicWindow` / `m_pSkillWindow` | `CCBMagicWindow*` / `CCBSkillWindow*` | 仙术/技能子窗 | `name`（同上；本类无对应创建点） |
| 0x47c/0x480/0x48c/0x490/0x494 | `m_pItemWindow`/`m_pParabolaWindow`/`m_pAIWindow`/`m_pLineupWindow`/`m_pProtectWindow` | `CCB*Window *` | 物品/抛物线/AI/布阵/保护子窗 | `name`（同上） |
| 0x498 | `m_pResultWindow` | `CCBResultWindow *[4]` | 战果窗 | `name`（同上；注意本类 0x14618 在 SaleUI 里才是 `CCBResultWindow[30]`） |
| 0x410/0x414 | `m_pWinPanel`/`m_pLosePanel` | `UIStatic *` | 胜/负面板 | `name`（同上） |
| 0x448 | `m_pRoleStateSword` | `UIProgressBar *` | 剑气/进度 | `name`（同上） |
| 0x44c/0x450 | `m_pTrickName`/`m_pTrickName2` | `UIStaticCB *` | 招式名文本 | `name`（同上） |
| 0x454 | `m_pDialogBack` | `UIStatic *` | 对话底图 | `name`（同上） |
| 0x458–0x474 | `m_pResultLevelup`/`Wind`/`Thunder`/`Water`/`Fire`/`Earth`/`DoubleLvup`/`m_pResultGetItem` | `UIStatic *` | 升级/得物提示 | `name`（同上） |
| 0x4b8 | `m_Task` | `tagUITask[19]` | 19 条任务/提示行 | `name`（几何 19×72=1368 自洽，但属 CCBUI；本类同区间无引用） |
| 0x94–0x3e4 | `m_pRoleState*`（22 条指针数组） | `UIStatic *[4]/[5]/[11]` | 五灵/状态图标与增减值 | `name`（同上） |

**给 R5 的一句话**：这 53 条**不能**作为本类的成员底稿；若 R5 要落本类成员，必须从 §4 的 ctor 链重建（下一张闭合卡 §7-C1）。

## §6 证据缺口（单列）

| ID | 缺口 | 已知 | 下一步取证（具体入口） | 级别 |
|---|---|---|---|---|
| E1 | `vtable 0x56AC70`（344B 控件，本类 4 个：0x820 三连 + 0xE4C）**无注解类** | `off_56AC70` 槽序可读（`original/PAL3.exe.asm:535638` 起，8 槽：`sub_445E70/sub_43AD40/sub_43AB20/sub_43AB00/sub_445B90/sub_43A7F0/sub_445D10/sub_43A870`） | IDA UDT readback + ctor `sub_43A770` 体位移直方图 ⇒ 定尺寸/字段 | `code`+缺口 |
| E2 | `0x1840` 的 260B 控件：vtable `0x56AD64` 注解记 UIButton（344B），但实测跨度 260B | 其 ctor `sub_43F7F0` 体内最大 `[esi+disp]`=0xF0 | IDA UDT readback `0x56AD64` 实尺寸；若确为 UIButton 派生则补派生类 | `code`（矛盾） |
| E3 | `0x50` 二义：Init 当"矩形右边界"，OnMessage 写 1 | `:442009` vs `:443641` | 反编译 OnMessage 上下文判定该赋值对象（是否其实是 `+0x50` 的另一视图） | `code`（待判） |
| E4 | `0xFA4` 三个控件 vtable `0x56AC20` 注解记 UIProgressBar（244B），实测跨度 308B | ctor `sub_439030` 体内最大 `[esi+disp]`=0x130 | IDA UDT readback；确认是"派生类"还是"注解说尺寸错" | `code`（矛盾） |
| E5 | 名字冲突：`InitSkillUI`/`InitSkillDisplay`/`JusticeBookUI` vs 字符串 `SubGame\Appraise\Exhibit` | §2 S1–S5 | ①`git log -p data/annotations/structs/SkillUI.json` 追名字来源；②IDA 里查 `0x528650`/`0x5257B0` 的 PDB 形名是否为同名；③游戏流（哪张地图/剧本触发 mode 8） | `name` |
| E6 | `0x60–0x94`（52B）零访问 | 全族 `[esi+disp]` 零命中 | 全形态扫描（含 `lea reg,[esi+…]`、this 在 ecx/eax）+ IDA UDT | `code`+缺口 |
| E7 | 800B 条目结构（`sub_5254C0`）字段语义未知 | 4 个 `lstrcpyA` 串（+4/+0x24/+0x42/+0x60）、`+0x264` byte、`+0x284` int[6] | IDA UDT；看 `sub_528650` 往这 10 个条目里填什么（`Data\%s%s.pol` 加载目标） | `code` |
| E8 | 5×2 分组语义（为何每组 2 个） | `sub_401810(ptr,0x320,2,ctor)` ×5，步长 0x648 | 读 `sub_5254C0` 的调用者写入点（Init/OnMessage）确认索引用途 | `code` |
| E9 | 成员表移植的**来源路径**（谁把 CCBUI 的 53 条拷到 SkillUI.json） | §5 P1–P3 | `git log -p data/annotations/structs/SkillUI.json`（找"退赔重挂"那次提交） | `code`+缺口 |

## §7 下一张闭合卡（可开卡定义）

> 目标：把本类从"53 条外来成员 + 4 段洞"变成"按 ctor 链闭合的成员表"。只做本类，不碰 CCBUI。

**C1（主卡）按 ctor 链落成员 —— 成功判据**
1. 新成员表覆盖 §4 全部锚点，且 `sizeof` 闭包到 `0x18E34`（脚本 `0x188DC+0x558` 与多段 `??_L` 乘积全部对得上）。
2. `python pipeline/ida/apply_annotations.py --check` 通过，`loop --expect-errors` 不增、`l1` 不降。
3. `pipeline/cli.py status` 的 `SkillUI` 洞字节从 99,428 降到 ≤ 剩余不可证部分，且剩余部分逐条在报告里写明"无证据"。
4. 需要证据：`original/PAL3.exe.asm:441504–441716`（ctor 全链）、`:441791–441935`（dtor 逆序）、`:445068`（分配）、`:441685`/`:441810`（写表）。

**C2（前置）裁掉 53 条外来成员归属 —— 成功判据**
1. `SkillUI.json` 与 `CCBUI.json` 逐条 diff 落盘（52 同/7 缺/1 多）。
2. 由 CCBUI 的拥有者（`CCBUI` ctor `0x5160a0`、alloc `0xA48@0x51269a`）确认这 52 条在其本类里闭合；再决定 SkillUI 侧删除方式（删类 vs 重建）。
3. **不得**直接把名字搬到本类（P3 已证明存储冲突）。

**C3（并行）三个尺寸矛盾的类身份取证 —— 成功判据**
- E1/E2/E4 三个 vtable（`0x56AC70`/`0x56AD64`/`0x56AC20`）各给出：实尺寸、是否派生、slot 名；证据=IDA UDT readback + ctor 体位移直方图。

**C4（并行）800B 条目 + 144 粒子池语义 —— 成功判据**
- 800B：字段表 + 10 个条目各自被谁写入（Init/OnMessage 索引）。
- 粒子池：确认 `UIParticle[36]×4` 是否各自对应一屏（分页）或四种特效类型。

**C5（名层）E5 三线复核 —— 成功判据**
- 给出"本类到底叫 Appraise/Exhibit 界面还是 Skill 界面"的证据包；**不改名**，只出证据包交由裁决卡。

## §8 复现命令（全部实跑，见下注）

```bash
cd /home/peng/workspace/PAL3Decomp

# ① 分配立即数（应输出 445068）+ 调用点
grep -n "18E34h" original/PAL3.exe.asm

# ② vtable 写点与表定义（应输出 441685 / 441810 / 539571）
grep -n "off_5706CC" original/PAL3.exe.asm

# ③ ctor 全链（类型判定靠各自的 mov dword ptr [esi],offset off_*）
sed -n '441504,441716p' original/PAL3.exe.asm | grep -nE "lea +(ecx|eax|edx), \[esi\+|mov dword ptr \[esi\], offset|call +\?\?_L"

# ④ dtor 逆序拆（应与 ③ 逐段对应）
sed -n '441791,441935p' original/PAL3.exe.asm | grep -nE "\?\?_M|lea +(ecx|eax|edx), \[esi\+|call +sub_4A1410"

# ⑤ 工厂与持有关系（应输出 445066/445068/445087/445088/445092）
sed -n '445060,445095p' original/PAL3.exe.asm

# ⑥ 模式分派 case 8（应输出 123429 push 6E0h、123450 call sub_527A80）
sed -n '123425,123455p' original/PAL3.exe.asm

# ⑦ 资源串证据（应输出 §2 S1/S2/S3 各行号）
grep -n "Appraise" original/PAL3.exe.asm

# ⑧ census 原文（本类 4 洞 99,428B；CCBUI 3 洞 68B）
python3 -c "import json;d=json.load(open('data/status/struct_holes_20261125.json'));[print(json.dumps(c,ensure_ascii=False)) for c in d['classes'] if c['cls'] in ('SkillUI','CCBUI')]"

# ⑨ 成员移植比对（应输出 交集52/全同52；SkillUI独有1=0xa30 fp；CCBUI独有7）
python3 - <<'EOF'
import json
def m(p):
    j=json.load(open(p));km=j['known_members'];it=km.items() if isinstance(km,dict) else [(None,x) for x in km]
    o={}
    for k,v in it:
        r=v.get('offset',k); s=str(r)
        o[int(s,16) if s.lower().startswith('0x') else int(s)]=(v.get('name'),v.get('type'))
    return o
a=m('data/annotations/structs/CCBUI.json'); b=m('data/annotations/structs/SkillUI.json')
print(len(set(a)&set(b)), sum(1 for o in set(a)&set(b) if a[o]==b[o]))
print('only SkillUI',[(hex(o),b[o]) for o in sorted(set(b)-set(a))])
print('n only CCBUI',len(set(a)-set(b)))
EOF

# ⑩ 洞区触达统计（[esi+disp] 口径：应输出 hole1=14 / hole2=0 / hole3=0 / hole4=295）
python3 - <<'EOF'
import re
L=open('original/PAL3.exe.asm',encoding='utf-8',errors='replace').read().split('\n')
P={}
for i,l in enumerate(L):
    m=re.match(r'^(sub_[0-9A-Fa-f]+)\s+proc',l)
    if m:P.setdefault(m.group(1),[i,None])
    m2=re.match(r'^(sub_[0-9A-Fa-f]+)\s+endp',l)
    if m2 and m2.group(1) in P and P[m2.group(1)][1] is None:P[m2.group(1)][1]=i
H=[(0x48,0x94),(0x4b4,0x4b8),(0xa10,0xa30),(0xa40,0x18e34)]
for p in ['sub_525120','sub_5257B0','sub_526660','sub_526740','sub_526A40','sub_527510','sub_525540']:
    s,e=P[p]; c=[0]*4
    for i in range(s,e+1):
        for m in re.finditer(r'\[esi\+([0-9A-F]+)h\]',L[i]):
            o=int(m.group(1),16)
            for k,(a,b) in enumerate(H):
                if a<=o<b: c[k]+=1;break
    print(p,c)
EOF
```

**实跑记录（2026-11-26，本会话）**：①`445068`；②`441685`/`441810`/`539571`；③④⑤⑥见 §4/§1 引用的行号；⑦`442041`…`446575` 共 30 余行；⑧输出 §3 的 SkillUI 条目与 CCBUI 条目原文；⑨`52 52` / `only SkillUI [('0xa30',('fp','CCBUI_funcptr_t'))]` / `n only CCBUI 7`；⑩`sub_525120 [2,0,0,56]`、`sub_5257B0 [11,0,0,79]`、`sub_526660 [0,0,0,0]`、`sub_526740 [0,0,0,41]`、`sub_526A40 [1,0,0,74]`、`sub_527510 [0,0,0,21]`、`sub_525540 [0,0,0,24]`（合计 14/0/0/295）。

## §9 边界自证

`git status --short data/annotations/` 实跑输出（2026-11-26T22:51）：

```
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/ScreenEffectMgr.json
 M data/annotations/structs/UIFrameContainer.json
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
```

四条**都不是本卡**写的，按 mtime 归到并发卡：`RoleStatePanel.json` 与 `UIFrameContainer.json` = `2026-11-26T20:52:54`（#9 SaleUI 重建的 loop 写面），`ScreenEffectMgr.json` = `2026-11-26T21:56:11`（#15 ScreenEffectMgr 落位），`gbBinkVideo_retired_20261125.json` 为无时间戳新增归档（非本卡产物；本卡从未写 `archive/`）。本卡自己的文件 mtime = `2026-11-26T22:51:42`。

- 未写 annotation：本卡全程只读（上述 4 条均可按 mtime 与写面归属排除）。
- 未跑管线：本卡未执行 `pipeline/cli.py`（status/loop/match/probe 均未跑）；未 `apply`、未 `export`、未 `codegen`。
- 未改生成树：`git status --short pal3/src asm/pal3` **输出为空**（实跑）。
- 本卡唯一新增文件：`docs/ui-inventory/2026-11-26-skillui-ui-inventory.md`（336 行 / 32K；`docs/ui-inventory/` 未纳入版本控制的既有状态沿用前两卡）。
