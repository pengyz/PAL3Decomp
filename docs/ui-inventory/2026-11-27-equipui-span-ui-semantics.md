# EquipUI ctor 分区与界面语义映射（R7 第 3 类落位命名依据）

> 任务 #43 / `tsk_01M8CGDVWPJGN3EFM3BXP3`。基线=2026-11-27 02:0x 仓库状态。

## §0 声明与口径

**只读声明**：本卡只做界面侧证据盘点。未写 `data/annotations/`、未跑 `pipeline/cli.py`、未改 `pal3/src` 或 `asm/pal3`。全部产出只有本文件。

**非命名裁决声明**：§6 的候选名只是选项，命名权在实施卡；本卡不给任何成员定名。

**证据四级**（逐条标注）：`code`=指令/偏移/构造点直证；`string`=资产串/文案串直证；`name`=沿用现有注解或 `pal3_names` 的名字（不作证据）；`inferred`=由形态与调用关系推断，附依据与下一步。

**统计口径**：

- `this` 只按 `esi` 计（本类 16 个方法体均为 `mov esi,ecx` 形态）。
- 访问计数只统计本类自有方法：ctor / Render / Update / OnMessage / HandleInput / UpdateDisplay / InitParticleEffects / SetGroupVisible / NavigateSlots / FindNextSlot / FindPrevSlot / UpdateSlot / ResetProgressList / `~EquipUI`×2。**不含**共用构建层（A5 `sub_4993D0` 与其 wrapper `sub_49F2E0`、B5 `sub_4998E0`）与被判为跨宿主的四个地址（§7 G1/G2）。
- 分区口径：以 ctor `sub_498820`（`original/PAL3.exe.asm:223644–223882`）的构造点切连续区间；元素尺寸取各自构造器实测（`max [esi+disp]`+vtable 写点）。**48 行求和 = 266,260 = 0x41014**，与 `push 41014h`@asm240530 一致。

## §1 48 段分区总表

| # | 起点 | 终点 | 长度 | 构造 asm 行 | 构造器 | 内容（尺寸×数量） | 归属 | 可见形态 | 用途/证据 | 级别 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0x00000 | 0x00048 | 72 | 223660 | sub_43DCD0 | UIListBox 基类 72B | 私有 | 无可见形态 | 基类对象（vtable 0x56E170 由子类覆写） | code |
| 2 | 0x00048 | 0x00294 | 588 | 223669–223681 | 内联写 | rect(0x58)=800×600、buf(0x50)[256]、flags 0x26C/0x274/0x279/0x27C/0x280/0x284/0x288/0x28D…0x290 | 私有 | 窗口尺寸 + 文件名/文本缓冲 | `Item\%s\%s.pol/.tga` 路径拼接（`lea e??,[esi+68h]`）落此段 | code |
| 3 | 0x00294 | 0x0032c | 152 | 223682 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 4 | 0x0032c | 0x003c4 | 152 | 223685 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 5 | 0x003c4 | 0x0045c | 152 | 223688 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 6 | 0x0045c | 0x004f4 | 152 | 223691 | sub_4422E0 | StpBarL（真身：152B 容器） | 共用层(A5) | 页签栏左侧装饰条 | 共用页签栏背景条 | string |
| 7 | 0x004f4 | 0x0058c | 152 | 223694 | sub_4422E0 | StpBarM | 共用层(A5) | 页签栏中段装饰条 | 同上 | string |
| 8 | 0x0058c | 0x00624 | 152 | 223697 | sub_4422E0 | StpBarR | 共用层(A5) | 页签栏右侧装饰条 | 同上 | string |
| 9 | 0x00624 | 0x0077c | 344 | 223700 | sub_43A770 | State 页签 344B | 共用层(A5) | 页签按钮 | 主界面页签：状态 | string |
| 10 | 0x0077c | 0x008d4 | 344 | 223703 | sub_43A770 | Magic 页签 | 共用层(A5) | 页签按钮 | 主界面页签：法术 | string |
| 11 | 0x008d4 | 0x00a2c | 344 | 223706 | sub_43A770 | Equip 页签 | 共用层(A5) | 页签按钮 | 主界面页签：装备 | string |
| 12 | 0x00a2c | 0x00b84 | 344 | 223709 | sub_43A770 | Prop 页签 | 共用层(A5) | 页签按钮 | 主界面页签：道具（本类身份页签） | string |
| 13 | 0x00b84 | 0x00cdc | 344 | 223712 | sub_43A770 | Sword 页签 | 共用层(A5) | 页签按钮 | 主界面页签：剑（受 byte_DE5F92 控） | string |
| 14 | 0x00cdc | 0x00e34 | 344 | 223715 | sub_43A770 | JusticeBook 页签 | 共用层(A5) | 页签按钮 | 主界面页签：鉴定簿（受 byte_DE5F93 控） | string |
| 15 | 0x00e34 | 0x00f8c | 344 | 223718 | sub_43A770 | Battle_Array 页签 | 共用层(A5) | 页签按钮 | 主界面页签：战斗阵型 | string |
| 16 | 0x00f8c | 0x010e4 | 344 | 223721 | sub_43A770 | System 页签 | 共用层(A5) | 页签按钮 | 主界面页签：系统 | string |
| 17 | 0x010e4 | 0x0123c | 344 | 223724 | sub_43A770 | Exit 页签 | 共用层(A5) | 页签按钮 | 主界面页签：离开 | string |
| 18 | 0x0123c | 0x012d4 | 152 | 223727 | sub_4422E0 | Effect 页签（152B，非 344） | 共用层(A5) | 页签按钮（窄元素） | 主界面页签：特效 | string |
| 19 | 0x012d4 | 0x012e4 | 16 | 224421（A5 写） | 无独立 ctor | 16B 页签栏状态（4 dword） | 共用层(A5) | 无可见形态 | 页签栏状态块 | code |
| 20 | 0x012e4 | 0x0137c | 152 | 223730 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据（Update 触达 1 次） | 无界面用途证据 | code |
| 21 | 0x0137c | 0x01414 | 152 | 223733 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据（Update 触达 1 次） | 无界面用途证据 | code |
| 22 | 0x01414 | 0x13814 | 74752 | 223736 | ??_L 128×0x248 | UIParticle[128] = 128×584B | 私有 | 粒子池 | InitParticleEffects / UpdateDisplay 起特效（`Par_Effect\spark.tga`） | code |
| 23 | 0x13814 | 0x25c14 | 74752 | 223744 | ??_L 128×0x248 | UIParticle[128] = 128×584B | 私有 | 粒子池（第二组） | 仅 ctor/dtor 访问 | code |
| 24 | 0x25c14 | 0x25ca0 | 140 | 223863 | 内联（`lea ecx,[esi+25C94h]` 清 2 dword） | 140B 特效/渲染状态区 | 私有 | 无可见形态 | OnMessage 33 处、Render 5 处、InitParticleEffects 3 处 | code |
| 25 | 0x25ca0 | 0x261f8 | 1368 | 223749 | sub_4A12F0 | UIRoleDialog 1,368B | 私有 | 3D 角色/物品展示对话框 | NavigateSlots 触达（换预览对象） | code |
| 26 | 0x261f8 | 0x2c184 | 24460 | 223755 | ??_L 5×0x131C | 5×4,892B 记录 | 私有 | 无可见形态（数据块） | OnMessage 5 处；字段语义未证 | code |
| 27 | 0x2c184 | 0x2c21c | 152 | 223760 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 28 | 0x2c21c | 0x2c2b4 | 152 | 223763 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据（OnMessage 1 次） | 无界面用途证据 | code |
| 29 | 0x2c2b4 | 0x2c35c | 168 | 223766 | sub_4422E0 | 152B + 16B 尾 | 私有 | 无证据（OnMessage 1 次） | 无界面用途证据 | code |
| 30 | 0x2c35c | 0x2c3f4 | 152 | 223769 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 31 | 0x2c3f4 | 0x2c48c | 152 | 223772 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 32 | 0x2c48c | 0x2cc9c | 2064 | 223778 | ??_L 6×0x158 | 6×344B 控件（ctor 未写 vtable） | 私有 | 无证据 | 无界面用途证据（仅 ctor/dtor） | code |
| 33 | 0x2cc9c | 0x2d26c | 1488 | 223786 | ??_L 6×0xF8 | 6×UIPushButton 248B | 私有 | 按钮组（6 个） | 无本类方法访问 → 无界面用途证据 | code |
| 34 | 0x2d26c | 0x2d304 | 152 | 223791 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 35 | 0x2d304 | 0x2d358 | 84 | 223794 | sub_43D830 | 84B 控件（写 vtable 0x56ACFC） | 私有 | 无证据 | 注解把 0x56ACFC 记作 UI3DCtrl(308B)，与 84B 不符 → 缺口 G6 | code |
| 36 | 0x2d358 | 0x2d3f0 | 152 | 223797 | sub_4422E0 | UIFrameContainer 152B | 私有 | 无证据 | 无界面用途证据 | code |
| 37 | 0x2d3f0 | 0x2db10 | 1824 | 223803 | ??_L 12×0x98 | 12×UIFrameContainer 152B | 私有 | 12 个并列小框 | 无本类方法访问 → 无界面用途证据 | code |
| 38 | 0x2db10 | 0x2f760 | 7248 | 223808–223823 | 6×sub_43DFC0 | 6×UIDialog（1208B，vtable 0x56AD40） | 私有 | 6 个对话框 | OnMessage 6 处（开关/取值） | code |
| 39 | 0x2f760 | 0x2f864 | 260 | 223829 | ??_L 5×0x34 | 5×52B 记录（tagPlayerSet[5]） | 私有 | 无可见形态 | 无本类方法访问 → 无界面用途证据 | code |
| 40 | 0x2f864 | 0x2f8c4 | 96 | — | 无构造 | 96B 未建 | 私有 | 无 | 缺口 G4：ctor 未构造、方法未访问 | — |
| 41 | 0x2f8c4 | 0x2fa1c | 344 | 223834 | sub_43A770 | 344B 控件 | 私有 | 按钮/页签 | 无本类方法访问 → 无界面用途证据 | code |
| 42 | 0x2fa1c | 0x2fb74 | 344 | 223837 | sub_43A770 | 344B 控件 | 私有 | 按钮/页签 | 同上 | code |
| 43 | 0x2fb74 | 0x2fccc | 344 | 223840 | sub_43A770 | 344B 控件 | 私有 | 按钮/页签 | 同上 | code |
| 44 | 0x2fccc | 0x2fcd0 | 4 | 223843 | 内联 `mov [esi+2FCCCh],-1` | 4B 哨兵/索引 | 私有 | 无可见形态 | OnMessage 3 处 | code |
| 45 | 0x2fcd0 | 0x2fe04 | 308 | 223850 | sub_439030 | 308B 进度/刻度类（vtable 0x56AC20） | 私有 | 进度/刻度条 | OnMessage 7 处 | code |
| 46 | 0x2fe04 | 0x386e4 | 35040 | 223859 | ??_L 60×0x248 | UIParticle[60] = 60×584B | 私有 | 粒子池 | HandleInput 34 处、ResetProgressList 5 处 | code |
| 47 | 0x386e4 | 0x40fc4 | 35040 | 223863 | ??_L 60×0x248 | UIParticle[60] = 60×584B | 私有 | 粒子池 | Render 1 处 | code |
| 48 | 0x40fc4 | 0x41014 | 80 | — | 无构造 | 80B 尾块 | 私有 | 无 | 缺口 G4：ctor 零写、方法零访问（census 最后一段洞） | — |

求和校验：`sum(终点−起点) = 266260 = 0x41014`。其中 `0x2f864–0x2f8c4`（96B）与 `0x40fc4–0x41014`（80B）是 ctor 完全不写的两块（§7 G4）。

## §2 共用构建层（不可命名、不算本类私有）

依据 #38（`docs/ui-inventory/2026-11-27-communal-build-ownership.md`）的归属表，EquipUI 在 5 面板工厂里占 `[2AFC4]`，对应 A5/B5 这一对。本卡实测复核（`code`）：

- 宿主链：`asm:240615 mov ecx,[esi+2AFC4h]; push esi; call sub_49F2E0`（wrapper `233201–233728`，`max [esi+disp]=0x2FD1C`）→ `sub_49F2E0+245` 调 `sub_4993D0`（A5 建栏 `224350–224695`）。
- A5 建栏：`lea edi,[esi+45Ch]`→`ds:off_56D648`(StpBarL)、`[esi+4F4h]`→`off_56D64C`(StpBarM)、`[esi+58Ch]`→`off_56D650`(StpBarR)；`lea edi,[esi+12D4h]`（状态块）；页签 `[esi+624h]`←`off_56D674`(State)、`[esi+77Ch]`←`off_56D678`(Magic)、`[esi+8D4h]`←`off_56D67C`(Equip)、`[esi+A2Ch]`←`off_56D680`(Prop)、`[esi+B84h]`←`off_56D684`(Sword)、`[esi+CDCh]`←`off_56D688`(JusticeBook)、`[esi+E34h]`←`off_56D68C`(Battle_Array)、`[esi+F8Ch]`←`off_56D690`(System)、`[esi+10E4h]`←`off_56D694`(Exit)、`[esi+123Ch]`←`off_56D658`(Effect)。
- B5 刷态（`sub_4998E0` `224703–224780`，由本类 `OnMessage`=`sub_4A0370` 调用）：`byte_DE5F92` 真→`[esi+B84h]` 显示、假→`NoSword.tga`(`off_56D69C`) 于 `[esi+B84h]`；`byte_DE5F93` 假→`NoJusticeBook.tga`(`off_56D6A0`) 于 `[esi+CDCh]`、真→`UnJusticeBook`；`UnProp.tga`(`off_56D698`) 于 `[esi+A2Ch]` ⇒ **EquipUI 的身份页签=Prop（道具）**，其余页签统一 `sub_445E50(ctl,1)` 显示。

⇒ 两栏结论：**共用层** = 段 6–8（StpBar×3）+ 段 9–18（10 个页签）+ 段 19（页签栏状态）；其余 34 段属本类私有（48−14；含段 1 基类、段 2 头块）。

## §3 私有段的界面形态与证据

### 3.1 有直证的四组

1. **图标路径缓冲（段 2，`0x48–0x294`）**：`HandleInput` 与 `OnMessage` 里 8 处 `Item\%s\%s.pol`/`.tga` 紧邻 `lea e??,[esi+68h]`（`asm:218221/218387/218554/218728/218895/219062/219402/219144/219471/235908/235977`）⇒ 该段是**物品图标/模型路径缓冲**（`code`+`string`）。
2. **粒子池（段 22、23、46、47）**：`UIParticle[128]`×2 + `UIParticle[60]`×2（元素 584B）。`InitParticleEffects`(`233775–233937`) 与 `UpdateDisplay`(`233945–234141`) 均加载 `UI\GameMainUI\Par_Effect\spark.tga`（`asm:233818`、`asm:234013`）；`HandleInput` 对 `0x2FE04` 段命中 34 次、`ResetProgressList` 5 次 ⇒ **选中/切换装备时的火花特效**（`string`+`code`，用途 inferred）。
3. **3D 预览对话框（段 25，`0x25ca0` UIRoleDialog 1,368B）**：`NavigateSlots` 触达一次；UIRoleDialog 自带角色/相机字段（#17 已证为 3D 角色展示控件）⇒ **装备预览窗**（`code`，用途 inferred）。
4. **6 个对话框（段 38，`0x2db10` 6×1208B）**：构造器 `sub_43DFC0` 写 vtable `0x56AD40`（UIDialog 家族，1208B），`OnMessage` 6 处引用 ⇒ **6 个子对话框容器**（无标题串，用途 inferred）。

### 3.2 状态/数据段

- 段 24、44（`0x25c14–0x25ca0` 140B、`0x2fccc` 4B）：`OnMessage`/`Render`/`InitParticleEffects` 密集读写 ⇒ **特效播放状态**（`code`，形态 inferred）。
- 段 26（`0x261f8` 5×4,892B）：`OnMessage` 5 处引用；元素构造器 `sub_498E60`/`sub_498C90` 只做 POD 初始化（无 vtable 写）⇒ **5 组记录块**；4,892B×5 与「5 名角色的装备数据」规模相当但**无字段证据**（缺口 G5）。
- 段 45（`0x2fcd0` 308B，vtable `0x56AC20`）：`OnMessage` 7 处 ⇒ 形态=进度/刻度条（`name` 层：注解把该 vtable 记作 UIProgressBar 且尺寸 244B 不符 → G6）。
- 段 46（`0x2fe04` 60×584B）：`HandleInput` 34 处 ⇒ 与输入命中反馈相关的特效池（inferred）。

## §4 无界面用途证据的段与取证入口

下列段在 16 个本类方法里只有 ctor/dtor 访问（`code` 否定），写「无界面用途证据」，并给下一步入口：

| 段 | 区间 | 下一步入口 |
|---|---|---|
| 3–5 | 0x294/0x32C/0x3C4 | 在 `sub_49F2E0`/`sub_4993D0` 之外找对这 3 个 152B 容器的 `CreateFromTemplate`/`sub_4426B0` 设贴图点 |
| 20、21 | 0x12e4、0x137c | 追 `Update`(`234464–234692`) 对这两个地址的 1 次写，确认是页签边界还是滚动位置 |
| 27–31 | 0x2c184…0x2c48c | 在 `OnMessage` 定位对 `0x2C21C` 的那 1 次访问，看它参与哪个分支 |
| 32、33 | 0x2c48c（6×344）、0x2cc9c（6×248） | ctor 未写 vtable、无方法访问；入口=`sub_492BB0`(ShowSubPanels)、`sub_49F9B0`(SetGroupVisible) 找显隐控制 |
| 34–37 | 0x2d26c/0x2d304/0x2d358/0x2d3f0 | 12×152 与 3 个单控件可能是列表格；入口=`Update` 中对 `0x2D3F0` 的循环 |
| 39 | 0x2f760（5×52） | `tagPlayerSet[5]` 只在 ctor 建；入口=找 `m_Player` 读点（`grep` 本类方法内无命中） |
| 41–43 | 0x2f8c4/0x2fa1c/0x2fb74 | 3×344 无方法访问；入口=查 `OnMessage` 动作分支是否按索引访问 |
| 40、48 | 0x2f864(96B)、0x40fc4(80B) | ctor 完全未写、方法未访问 ⇒ 对齐/预留；列 G4，不建议在落位卡命名 |

## §5 与现有注解（23 员）的错位

| 注解成员 | 注解类型 | 与实测的关系 | 结论 |
|---|---|---|---|
| `0x48 bkWndX`/`0x4c bkWndY` | int | ctor 写的是 `0x58=0x320`、`0x5c=0x258`（800×600） | **偏移错**：0x48/0x4c 无写点 |
| `0x50 buf char[256]` | char[256] | 段 2 内，`Item\%s\%s` 拼接基址在 `0x68` | 名/偏移基本对，落位应写「路径缓冲段」 |
| `0x150…0x174`（11 条标量） | int/uchar/float | ctor 在该区只写 `0x68=0`，`0x150–0x178` **零写点** | 全部 unverified 且无双证 ⇒ 不得沿用 |
| `0x178 m_EquipData st_Manager` | struct | ctor 未构造（无 `st_Manager` ctor 调用点） | 同上 |
| `0x1414/0x13814 m_par/m_par2 UIParticle[128]` | 数组 | ctor `??_L` 128×0x248 精确对上 | **一致**（可作落位基准） |
| `0x261f8 m_unk_0x261f8 uchar[24460]` | 字节数组 | 实为 5×4,892B（元素 ctor `sub_498E60`） | 应升为「5×4892B 记录」（语义待 G5） |
| `0x2c48c m_unk_0x2c48c uchar[2064]` | 字节数组 | 实为 6×344B 控件（ctor 未写 vtable） | 同上，升为 6×344 |
| `0x2cc9c m_Pushbtn UIPushButton[6]` | 数组 | ctor `??_L` 6×0xF8=`sub_440740` 对上 | **一致** |
| `0x2d3f0 m_Frames UIFrameContainer[12]` | 数组 | ctor `??_L` 12×0x98 对上 | **一致** |
| `0x2f760 m_Player tagPlayerSet[5]` | 数组 | ctor `??_L` 5×0x34 对上（52B） | **一致** |
| `0x2fe04/0x386e4 m_par3/m_par4 UIParticle[60]` | 数组 | ctor 60×0x248 ×2 对上 | **一致** |

另有 20 段（`0x294…0x137c` 的私有容器、`0x2db10` 的 6 个 UIDialog、`0x2f8c4…0x2fcd0` 等）在注解里**完全没有成员**——这就是 census 7 段洞（15,960B）的主体。

## §6 命名候选（只作选项，不裁决）

| 段 | 候选 A（形态直译） | 候选 B（用途直译） | 依据 | 风险 |
|---|---|---|---|---|
| 2 | `m_iconPathBuf` | `m_itemIconBuf` | `Item\%s\%s` 拼接基址 0x68 | 缓冲区实际自 0x50 起 256B，0x68 只是拼接写点 |
| 6–8 | `m_tabBarLeft/Mid/Right` | —（共用层不建议命名） | A5 的 3 条 StpBar | 属共用层，命名会算成私有 |
| 9–18 | `m_tabState…m_tabEffect` | —（共用层不建议命名） | A5 的 10 个页签 | 同上 |
| 19 | `m_tabBarState` | `m_tabEnableFlags` | A5 写 4 dword | 字段含义未证 |
| 24 | `m_effState` | `m_renderState` | OnMessage/Render 密集 | 140B 内含 2 dword 清零点，边界再核 |
| 22、23 | `m_parIconA`/`m_parIconB` | `m_parSelectFx`/`m_parHoverFx` | 两组 128 粒子，仅一组被驱动 | 哪组对应选中未证 |
| 25 | `m_roleDlg` | `m_previewDlg` | UIRoleDialog+NavigateSlots | 用途 inferred |
| 26 | `m_roleEquipData` | `m_equipSets` | 5×4,892B | 语义未证（G5） |
| 38 | `m_dialogs` | `m_subDlgs` | 6×UIDialog，OnMessage 6 处 | 无标题串 |
| 45 | `m_progress` | `m_rateBar` | 308B+OnMessage 7 处 | vtable 与注解尺寸冲突（G6） |
| 46、47 | `m_parFxA`/`m_parFxB` | `m_parGridFx`/`m_parScrollFx` | 60 粒子×2 | 用途未证 |
| 39 | —（无候选） | — | 5×52 记录无方法访问 | 语义未证，先不命名 |
| 40、48 | —（不建议命名） | — | ctor 零写 | 会把未建区固化成事实 |

## §7 缺口清单

| 编号 | 缺口 | 证据/入口 |
|---|---|---|
| G1 | 注解把 `InitEquipUI@0x4AB6B0` 记成本类方法；实测 `sub_4AB6B0`（250268–251559）`max [esi+disp]=0x10`，唯一调用点 `asm:240618 mov ecx,[esi+2AFC8h]`（=402,824B 宿主，A7 wrapper），体内 25 条 **Sword** 资产（`SwordRemark.tga`@250513、`SwordFrame.tga`@250573、`Sword_Feng.tga`@250591、`Longjingshi.tga`@250653、`wulingControl`@250698、`WuLingBtn\*`@250713–251246、`Positive`@251256、`Lunar`@251280、`Sword.pol`@251299、`ljs.pol`@251327、`J131Src/J131Dst`@251346/251349） | 归属应归 A7 宿主；下一步=单独裁 |
| G2 | 另四个方法地址落在别的宿主构建段：`ShowPage@0x484D20`（#38 B2=StateUI 刷态）、`SelectTab0@0x484E70`、`SetSubTab@0x48A2F0`、`SelectBigMapTab0@0x4945C0` | 只记录不下结论；判据=调用点 `this` 与 vtable 槽 |
| G3 | 注解 23 员里 11 条标量（`0x150–0x174`）+`0x178` 在本类零写点 | ctor 与 16 方法全文无 `[esi+15Xh]` 写 |
| G4 | 两段未建区：`0x2f864–0x2f8c4`（96B）、`0x40fc4–0x41014`（80B） | ctor 无构造、16 方法零访问；对齐/预留最可能 |
| G5 | 5×4,892B 记录（`0x261f8`）字段语义未证 | 元素 ctor `sub_498E60`（224027–224131，`max [esi+disp]=0x1274`）只做 POD；下一步=读 `OnMessage` 5 处 |
| G6 | 两处类/尺寸冲突：`0x2d304` 84B 控件写 vtable `0x56ACFC`（注解 UI3DCtrl=308B）；`0x2fcd0` 308B 写 `0x56AC20`（注解 UIProgressBar=244B） | 构造器实测 max disp+vtable 写点；下一步=IDA UDT readback 两表 |
| G7 | 共用层 Effect 页签是 152B（非 344B），与另 9 个不同类 | `asm:223727 lea ecx,[esi+123Ch]; call sub_4422E0`；A5 也对该地址 `lea ebx,[esi+123Ch]` 设 Effect 贴图 |
| G8 | `0x48/0x4c bkWndX/Y` 与 ctor 写的 `0x58/0x5c`（800×600）错位 | 见 §5 |

## §8 复现命令与实跑记录

```bash
# ① 尺寸双源
grep -n "41014h           ; Size" original/PAL3.exe.asm   # → 240530
# ② ctor 建链（25 个 lea + 12 个 ??_L + 16 处块内 mov）
sed -n '223644,223882p' original/PAL3.exe.asm | grep -nE "lea +e[a-z]+, *\[esi\+[0-9A-F]+h\]|push +[0-9A-F]+h|call +sub_|call +\?\?_L|mov +\[esi\+[0-9A-F]+h\]"
# ③ 48 段求和（与本文件 §1 表同口径）
python3 -c "print(sum([0x48,0x24c]+[0x98]*6+[0x158]*9+[0x98,0x10]+[0x98]*2+[0x12400]*2+[0x8c,0x558,0x5f8c]+[0x98,0xa8]+[0x98]*3+[0x810,0x5d0,0x98,0x54,0x98,0x720,0x1c50,0x104,0x60]+[0x158]*3+[0x4,0x134]+[0x88e0]*2+[0x50]))"   # → 266260
# ④ 共用层与跨宿主
sed -n '240605,240626p' original/PAL3.exe.asm             # 7 个 wrapper 调用
sed -n '224350,224695p' original/PAL3.exe.asm | grep -nE "lea +e[a-z]+, *\[esi\+[0-9A-F]+h\]|ds:off_56D6"
sed -n '224703,224780p' original/PAL3.exe.asm | grep -nE "\[esi\+[0-9A-F]+h\]|byte_DE5F9|ds:off_56D69"
grep -n "call    sub_4AB6B0" original/PAL3.exe.asm         # → 240618 一处
```

实跑记录：①`240530`；②构造点 25 个 `lea` + 12 个 `??_L` + 16 处块内 `mov`，与 §1 表逐条对齐；③`266260`；④wrapper 7 行、A5 的 13 条 `ds:off_`（3 StpBar + 10 页签）、B5 的 3 条 `ds:off_56D69x`、`sub_4AB6B0` 唯一调用点 240618。

## §9 边界自证

```
git status --short pal3/src                 # → 0 行
git status --short asm/pal3                 # → 0 行
git status --short data/annotations/structs # → 并发卡改动（#31/#23 等），非本卡
git status --short docs/ui-inventory        # → ?? 本文件（本卡唯一新增）
```

未跑 `pipeline/cli.py` 任何子命令；未引用 #41 oracle（未打开、未读入）；只引用 #38 已验收报告作归属对照。

