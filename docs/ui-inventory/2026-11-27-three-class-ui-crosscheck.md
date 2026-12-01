# EquipUI / UIGameFrm / UITitle_JDHY 落位后界面侧三方对照（#123）

生成器：`docs/ui-inventory/2026-11-27-three-class-ui-crosscheck-gen.py`（脚本自己写本文件；本行日期 2026-11-27，不含时刻以保证两遍同 md5）。

## §0 口径

- **三方**：A=注解成员（`data/annotations/structs/<Cls>.json`）；B=落位前核对表（EquipUI→#77 39 段；UIGameFrm→#26 七子对象+四指针；UITitle_JDHY→#25 §5 表）；C=二进制界面语义（由 B 的证据列承载：asm 行号 / 资产串，本脚本回读 asm 核对行号存在）。
- **行 = 成员**（不是段）：所以每类行数恒等于该类成员数，段级结论在「核对段」列给出；段比成员粗的地方在「一致」原因里写明「表为段级粒度」。
- **冲突码**：C0 核对表无覆盖段；C1 成员跨多段；C2 落点不在段起；C3 类型与段期望不符；C4 与「零构造/间隙」矛盾；C5 越过段末。
- **命名形态**沿用 #107/#121 判据（F1 语义名 / F2 `m_unk_0x…` 留白 / F3 数字后缀 / F4 地址式伪名 / F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_`），只报不改。

### §0.1 UITitle_JDHY 的行为列从哪来

#25 的 §5 表只有「类型倾向」，没有可见行为列。为避免把行为写成推断，本脚本按段类型逐行映射（下表即实现规则，可复跑）：

| 段类型关键词 | 期望可见行为（映射后） |
| --- | --- |
| Note_Item | 道具/技能名条列表：36 项逐条显示名称，可滚动/选中（#17 的 36×0xDE8 布局） |
| UIRoleDialog | 确认/提示对话框：弹出后由玩家选 Yes/No（#101 语义） |
| UIFrameContainer | 无独立可见行为：边框/容器，随父面板显示与隐藏 |
| UIPushButton | 按钮（248B）：点击态由基类绘制，本类无方法访问 ⇒ 具体用途待证 |
| 344B | 可点击元素（344B，与 UIButton 同尺寸但 vtable 0x56AC70 未登记）⇒ 点击行为待证 |
| UIParticle | 特效粒子池：由 Init/Update 驱动，无独立界面元素 |
| tagRECT | 矩形数据：只描述位置尺寸，无独立可见行为 |
| 零填充 | 无可见形态：ctor 用 rep stosd 清零，无字段语义 |
| 缓冲区 | 字符串/路径/数值缓冲：不直接可见，供控件取用 |
| 数组 | 成组对象：逐元素显示，元素语义见元素类 |
| 对齐填充 | 无可见形态：对齐/填充字节 |
| 未知 | 待证：该段无构造/无写点，界面行为无法确认 |
| 类尾 | 无可见形态：类末边界 |

### §0.1b 两列的生成口径（避免「同段成员长一样」被误读）

- **期望可见行为**：段级。三份核对表（#77 / #26 / #25）都是按「段」给行为，同一段内的多个成员共享同一行文字；这不是偷懒，而是这三张表的最小分辨率。成员级差异体现在下一列。
- **实际证据**：成员级优先。先取该成员注解条目自述里的行号（`source`/`name_note`/`_rename_evidence` 中 `L\d+`，最多 4 个）并附注解原文前 90 字，再接一段「段级：」证据（核对表给的行号/资产串）。因此同一段内不同成员的行首行号不同。
- **一致或冲突**：只判「注解成员 × 核对段 × 二进制语义」三者是否互相对上，不评布局好坏。

### §0.2 偏移命中必须限定在本类方法体内（否则全库会假命中）

两条注意：①**基址寄存器不一定是 esi**——this 可能落在 ebp、或写成 `[eax+ecx+off]` 的索引形；只扫 `[esi+offh]` 会漏（本卡初版就漏过：EquipUI `0x40FC4` 在 `UpdateDisplay` 里是 `[eax+ecx+40FC4h]`、`0x2F864` 在 `Update` 里是 `[ecx+esi+2F864h]`），所以表中「本类方法内命中」按任意基址寄存器统计，另列一栏 `[esi+off]` 命中数供对照。②`[esi+<off>h]` 这类写法在全库按偏移数字 grep 会撞到别的类。本脚本对每个冲突成员分别统计「全库命中」与「本类方法体（注解 methods 的地址）内命中」：

| 类 | 偏移 | 成员 | 全库命中 | 本类方法内命中（任意基址） | 本类方法内 `[esi+off]` 命中 | 判读 |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| EquipUI | 0x045C | `m_sharedTabBarBlock` | 69 | 2 | 2 | 本类方法体内有命中（行 L223688、L224321）⇒ 语义以这些读写点为准 |
| EquipUI | 0x25C14 | `m_equipEffectState` | 13 | 2 | 2 | 本类方法体内有命中（行 L233803、L233804）⇒ 语义以这些读写点为准 |
| EquipUI | 0x25C94 | `m_equipEffectTail` | 7 | 7 | 4 | 本类方法体内有命中（行 L223863、L233786、L233798）⇒ 语义以这些读写点为准 |
| EquipUI | 0x2F864 | `m_equipSlotRects` | 2 | 1 | 0 | 本类方法体内有命中（行 L234652）⇒ 语义以这些读写点为准 |
| EquipUI | 0x2F8B4 | `m_unk_0x2f8b4` | 0 | 0 | 0 | 全库与本类均无命中 ⇒ 只能按段/构造证据判 |
| EquipUI | 0x2FCCC | `m_equipSentinel` | 12 | 4 | 4 | 本类方法体内有命中（行 L223845、L235214、L235229）⇒ 语义以这些读写点为准 |
| EquipUI | 0x40FC4 | `m_equipParticleRects` | 3 | 1 | 0 | 本类方法体内有命中（行 L233970）⇒ 语义以这些读写点为准 |
| UIGameFrm | 0x016C | `m_CameraCtrlBytes` | 98 | 0 | 0 | 全库有写/读点但全在其他类 ⇒ 本类证据仍以核对表为准 |
| UITitle_JDHY | 0x0060 | `buf` | 715 | 12 | 0 | 本类方法体内有命中（行 L257987、L258017、L258056）⇒ 语义以这些读写点为准 |
| UITitle_JDHY | 0x0658 | `m_unk_0x658` | 22 | 2 | 2 | 本类方法体内有命中（行 L257291、L257580）⇒ 语义以这些读写点为准 |
| UITitle_JDHY | 0x25AF0 | `m_unk_0x25AF0` | 1 | 0 | 0 | 全库有写/读点但全在其他类 ⇒ 本类证据仍以核对表为准 |
| UITitle_JDHY | 0x25B10 | `m_unk_0x25B10` | 3 | 0 | 0 | 全库有写/读点但全在其他类 ⇒ 本类证据仍以核对表为准 |
| UITitle_JDHY | 0x25B70 | `m_unk_0x25B70` | 8 | 6 | 3 | 本类方法体内有命中（行 L257405、L260764、L262083）⇒ 语义以这些读写点为准 |
| UITitle_JDHY | 0x25E9C | `m_unk_0x25E9C` | 9 | 2 | 2 | 本类方法体内有命中（行 L257352、L257521）⇒ 语义以这些读写点为准 |
| UITitle_JDHY | 0x45768 | `m_unk_0x45768` | 3 | 3 | 3 | 本类方法体内有命中（行 L257369、L257917、L257505）⇒ 语义以这些读写点为准 |
| UITitle_JDHY | 0x45A18 | `m_unk_0x45A18` | 1 | 1 | 1 | 本类方法体内有命中（行 L257948）⇒ 语义以这些读写点为准 |
| UITitle_JDHY | 0x45E90 | `m_unk_0x45E90` | 16 | 14 | 10 | 本类方法体内有命中（行 L257392、L259470、L259507）⇒ 语义以这些读写点为准 |
| UITitle_JDHY | 0x45EAC | `m_unk_0x45EAC` | 1 | 1 | 1 | 本类方法体内有命中（行 L261935）⇒ 语义以这些读写点为准 |

## §1 总览

| 类 | 成员 | 行 | 一致 | 冲突 | 核对段 | 段覆盖字节 | 类尺寸 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EquipUI | 55 | 55 | 48 | 7 | 39 | 266260 | 266260 |
| UIGameFrm | 36 | 36 | 35 | 1 | 14 | 28268 | 28268 |
| UITitle_JDHY | 43 | 43 | 33 | 10 | 37 | 290300 | 290488 |

命名形态分布（F1 语义 / F2 留白 / F3 数字后缀 / F4 地址伪名 / F5 slot / F6 sub_ / F7 _todo_）：

| 类 | F1 | F2 | F3 | F4 | F5 | F6 | F7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EquipUI | 36 | 19 | 0 | 0 | 0 | 0 | 0 |
| UIGameFrm | 32 | 0 | 0 | 4 | 0 | 0 | 0 |
| UITitle_JDHY | 12 | 31 | 0 | 0 | 0 | 0 | 0 |

## §2 EquipUI（55 行 = 55 成员）

| # | 偏移 | 注解成员名 : 类型 | 期望可见行为 | 实际证据（asm 行 / 资产串） | 核对段 | 命名形态 | 一致或冲突 |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | 0x0048 | `rc` : `tagRECT` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解 L233245（复核 P1-1：L233245–233266（sub_49F2E0，工厂 [2AFC4] 调用）写 left@0x48=0/top@0x4C=0/right@0x50=800/bo…）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 2 | 0x0058 | `m_equipWndWidth` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解 L223667（ctor L223667 `mov dword ptr [esi+58h], 320h`（800））｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 3 | 0x005C | `m_equipWndHeight` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解 L223668（ctor L223668 `mov dword ptr [esi+5Ch], 258h`（600））｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 4 | 0x0060 | `m_nCurPage` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解 L234645/L234826/L226221（复核 P1-2：L234645 `eax=[esi+60h]` 作页索引（×0x131C 记录/×16 RECT），L234826 OnMessage 写，L226221/2262…）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 5 | 0x0064 | `m_unk_0x64` : `unsigned char[4]` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（页索引 dword 后 4B 无访问（复核 P1-2 指出的未用余量））｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F2 留白 | 一致 |
| 6 | 0x0068 | `m_equipItemPathBuf` : `char[232]` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（8 处 `lea e?,[esi+68h]` 作为 `Item\%s%s.pol/.tga` 拼接缓冲（#77 段2 行为列）；长度按到 0x150 边界）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 7 | 0x0150 | `m_SelNum` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation | 零访问分型20261120: EquipUI 子对象基座锚/写入通道候选(弱名访问-子对象判别定律)）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 8 | 0x0154 | `m_ListNum` : `int *` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation | 零访问分型20261120: EquipUI 子对象基座锚/写入通道候选(弱名访问-子对象判别定律)）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 9 | 0x0158 | `m_x` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation | 零访问分型20261120: EquipUI 子对象基座锚/写入通道候选(弱名访问-子对象判别定律)）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 10 | 0x015C | `m_y` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation | 零访问分型20261120: EquipUI 子对象基座锚/写入通道候选(弱名访问-子对象判别定律)）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 11 | 0x0160 | `m_Sum` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation | 零访问分型20261120: EquipUI 子对象基座锚/写入通道候选(弱名访问-子对象判别定律)）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 12 | 0x0164 | `i` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation | 零访问分型20261120: EquipUI 子对象基座锚/写入通道候选(弱名访问-子对象判别定律)）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 13 | 0x0168 | `j` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 14 | 0x016C | `k` : `int` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 15 | 0x0170 | `_isCreatable` : `unsigned char` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 16 | 0x0171 | `m_unk_0x171` : `unsigned char[3]` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（ctor 无写点；0x174 前对齐）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F2 留白 | 一致 |
| 17 | 0x0174 | `_flashSpeed` : `float` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 18 | 0x0178 | `m_EquipData` : `st_Manager` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（annotation）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F1 语义名 | 一致 |
| 19 | 0x026C | `m_unk_0x26c` : `unsigned char[16]` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（ctor 写 `[esi+26Ch..274h]`（bl/dword）+ `[270h]`，结构未证按字节留白）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F2 留白 | 一致 |
| 20 | 0x027C | `m_unk_0x27c` : `int[4]` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（ctor `[27Ch/280h/284h/288h]` 四个 dword 清 0）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F2 留白 | 一致 |
| 21 | 0x028C | `m_unk_0x28c` : `unsigned char[8]` | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | 注解无行号（ctor 写 `[28Dh/28Eh/28Fh]` 与 `[290h]`）｜段级：L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | 标量/缓冲区；**私有** | F2 留白 | 一致 |
| 22 | 0x0294 | `m_unk_0x294` : `UIFrameContainer` | 无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显 | 注解 L223665（#41 §4 段3；ctor L223665 `lea [esi+294h]`+sub_4422E0）｜段级：L223665 `lea     ecx, [esi+294h] ; void *` | UIFrameContainer @294；**私有** | F2 留白 | 一致 |
| 23 | 0x032C | `m_unk_0x32c` : `UIFrameContainer` | 无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显 | 注解 L223682（#41 §4 段4；L223682+sub_4422E0）｜段级：L223682 `lea     ecx, [esi+32Ch] ; void *` | UIFrameContainer @32C；**私有** | F2 留白 | 一致 |
| 24 | 0x03C4 | `m_unk_0x3c4` : `UIFrameContainer` | 无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显 | 注解 L223685（#41 §4 段5；L223685+sub_4422E0）｜段级：L223685 `lea     ecx, [esi+3C4h] ; void *` | UIFrameContainer @3C4；**私有** | F2 留白 | 一致 |
| 25 | 0x045C | `m_sharedTabBarBlock` : `unsigned char[3720]` | 页签栏左端装饰条（共用层 StpBarL）；常显 | 注解无行号（共用层整块 0x45C–0x12E4（#77 §3：3 StpBar+9 页签+Effect+16B 状态），本类不得命名子件；A5 sub_4993D0 以宿主为 this 写入）｜段级：L223688 `lea     ecx, [esi+45Ch] ; void *` | UIFrameContainer @45C；**共用层·StpBarL（块内 +0x000）** | F1 语义名 | 冲突（C1：成员数组覆盖 6 个核对段（粒度：应逐段/逐元素）） |
| 26 | 0x12E4 | `m_unk_0x12e4` : `UIFrameContainer` | 无证据（Update 触达 1 次；私有容器）；常显 | 注解 L223727（#41 §4 段12；L223727+sub_4422E0）｜段级：L223727 `lea     ecx, [esi+12E4h] ; void *` | UIFrameContainer @12E4；**私有** | F2 留白 | 一致 |
| 27 | 0x137C | `m_unk_0x137c` : `UIFrameContainer` | 无证据（Update 触达 1 次；私有容器）；常显 | 注解 L223730（#41 §4 段13；L223730+sub_4422E0）｜段级：L223730 `lea     ecx, [esi+137Ch] ; void *` | UIFrameContainer @137C；**私有** | F2 留白 | 一致 |
| 28 | 0x1414 | `m_par` : `UIParticle[128]` | 粒子池 A（128×584B）：InitParticleEffects/UpdateDisplay 起火花特效；常显 | 注解 L223736（保留既有名；ctor L223736 `lea [esi+1414h]`+??_L(248h,80h)）｜段级：L223736 `lea     eax, [esi+1414h]` | UIParticle ×128（A）；**私有** | F1 语义名 | 一致 |
| 29 | 0x13814 | `m_par2` : `UIParticle[128]` | 粒子池 B（128×584B）：仅 ctor/dtor 访问；常显 | 注解 L223744（保留既有名；ctor L223744）｜段级：L223744 `lea     ecx, [esi+13814h]` | UIParticle ×128（B）；**私有** | F1 语义名 | 一致 |
| 30 | 0x25C14 | `m_equipEffectState` : `unsigned char[128]` | 无可见形态：特效/渲染状态区（OnMessage 33 处、Render 5 处）；常显 | 注解无行号（0x25C14–0x25C94：ctor 无写点，OnMessage 33 处/Render 5 处访问（#77 段16 行为列））｜段级：无直接引用；下一对象 `L223749`（`lea     ecx, [esi+25CA0h]`）夹出区间 | 对齐间隙；**私有** | F1 语义名 | 冲突（C6：核对表把该段标为间隙却同时记了方法访问（表内自相矛盾）） |
| 31 | 0x25C94 | `m_equipEffectTail` : `int[3]` | 无可见形态：特效/渲染状态区（OnMessage 33 处、Render 5 处）；常显 | 注解无行号（ctor 尾部 `lea ecx,[esi+25C94h]` + `mov [ecx]/[ecx+4]` 清 0 + `mov [esi+25C9Ch],ebx`）｜段级：无直接引用；下一对象 `L223749`（`lea     ecx, [esi+25CA0h]`）夹出区间 | 对齐间隙；**私有** | F1 语义名 | 冲突（C6：核对表把该段标为间隙却同时记了方法访问（表内自相矛盾）） |
| 32 | 0x25CA0 | `m_equipRoleDialog` : `UIRoleDialog` | 3D 角色/物品预览对话框：NavigateSlots 换预览对象；常显 | 注解 L223749（#41 §4 段17 / #67 G2；ctor L223749+sub_4A12F0；尺寸三证见 #77 §2.2）｜段级：L223749 `lea     ecx, [esi+25CA0h]` | UIRoleDialog；**私有** | F1 语义名 | 一致 |
| 33 | 0x261F8 | `m_equipRecords` : `unsigned char[5][4892]` | 无可见形态：5×4,892B 记录块（OnMessage 5 处；字段语义未证）；常显 | 注解无行号（#41 §4 段18：`??_L(261F8,131Ch,5,sub_498C90,sub_498E60)` ⇒ 5×0x131C 记录；元素字段未证，按记录数组留白（禁单块 uc…）｜段级：L223755 `lea     edx, [esi+261F8h]` | 记录 ×5（0x131C）；**私有** | F1 语义名 | 一致 |
| 34 | 0x2C184 | `m_unk_0x2c184` : `UIFrameContainer` | 无界面用途证据（私有容器）；常显 | 注解 L223760（#41 §4 段19；L223760）｜段级：L223760 `lea     ecx, [esi+2C184h] ; void *` | UIFrameContainer @2C184；**私有** | F2 留白 | 一致 |
| 35 | 0x2C21C | `m_unk_0x2c21c` : `UIFrameContainer` | 无证据（OnMessage 1 次；私有容器）；常显 | 注解 L223763（#41 §4 段20；L223763）｜段级：L223763 `lea     ecx, [esi+2C21Ch] ; void *` | UIFrameContainer @2C21C；**私有** | F2 留白 | 一致 |
| 36 | 0x2C2B4 | `m_unk_0x2c2b4` : `UIFrameContainer` | 无证据（OnMessage 1 次；私有容器）；常显 | 注解 L223766（#41 §4 段21；L223766）｜段级：L223766 `lea     ecx, [esi+2C2B4h] ; void *` | UIFrameContainer @2C2B4；**私有** | F2 留白 | 一致 |
| 37 | 0x2C34C | `m_unk_0x2c34c` : `unsigned char[16]` | 无可见形态：16B 对齐间隙（无构造）；常显 | 注解无行号（对齐间隙 16B（#41 §4 段22），无构造；给显式成员以消洞）｜段级：无直接引用；下一对象 `L223769`（`lea     ecx, [esi+2C35Ch] ; void *`）夹出区间 | 对齐间隙；**无构造/间隙** | F2 留白 | 一致 |
| 38 | 0x2C35C | `m_unk_0x2c35c` : `UIFrameContainer` | 无界面用途证据（私有容器）；常显 | 注解 L223769（#41 §4 段23；L223769）｜段级：L223769 `lea     ecx, [esi+2C35Ch] ; void *` | UIFrameContainer @2C35C；**私有** | F2 留白 | 一致 |
| 39 | 0x2C3F4 | `m_unk_0x2c3f4` : `UIFrameContainer` | 无界面用途证据（私有容器）；常显 | 注解 L223772（#41 §4 段24；L223772）｜段级：L223772 `lea     ecx, [esi+2C3F4h] ; void *` | UIFrameContainer @2C3F4；**私有** | F2 留白 | 一致 |
| 40 | 0x2C48C | `m_equipPageButtons` : `unsigned char[6][344]` | 无界面用途证据（6×344B 控件，ctor 未写 vtable、无方法访问）；常显 | 注解无行号（#41 §4 段25 / #63 C7：`??_L(2C48C,158h,6,sub_43A770,sub_43A810)` ⇒ 6×344 元素数组；元素表 0x56AC70 与…）｜段级：L223778 `lea     eax, [esi+2C48Ch]` | UIButton ×6；**私有** | F1 语义名 | 一致 |
| 41 | 0x2CC9C | `m_Pushbtn` : `UIPushButton[6]` | 6 个按钮（UIPushButton 248B）；无本类方法访问 → 无界面用途证据；常显 | 注解无行号（保留既有名；#41 §4 段26）｜段级：L223786 `lea     ecx, [esi+2CC9Ch]` | UIPushButton ×6；**私有** | F1 语义名 | 一致 |
| 42 | 0x2D26C | `m_unk_0x2d26c` : `UIFrameContainer` | 无界面用途证据（私有容器）；常显 | 注解 L223791（#41 §4 段27；L223791）｜段级：L223791 `lea     ecx, [esi+2D26Ch] ; void *` | UIFrameContainer @2D26C；**私有** | F2 留白 | 一致 |
| 43 | 0x2D304 | `m_equipFlexBar` : `UIFlexBar` | 84B 控件（vtable 0x56ACFC）：注解记 UI3DCtrl(308B) 与 84B 不符 → 待裁（#63 C7 同族）；常显 | 注解 L223794（#41 §4 段28；L223794+sub_43D830（84B）；类名 UIFlexBar 为几何名，语义未证（报告 §已知债））｜段级：L223794 `lea     ecx, [esi+2D304h]` | UIFlexBar（84B）；**私有** | F1 语义名 | 一致 |
| 44 | 0x2D358 | `m_unk_0x2d358` : `UIFrameContainer` | 无界面用途证据（私有容器）；常显 | 注解 L223797（#41 §4 段29；L223797）｜段级：L223797 `lea     ecx, [esi+2D358h] ; void *` | UIFrameContainer @2D358；**私有** | F2 留白 | 一致 |
| 45 | 0x2D3F0 | `m_Frames` : `UIFrameContainer[12]` | 12 个并列小框（UIFrameContainer 152B ×12）：无本类方法访问 → 用途待证；常显 | 注解无行号（保留既有名；#41 §4 段30）｜段级：L223803 `lea     edx, [esi+2D3F0h]` | UIFrameContainer ×12；**私有** | F1 语义名 | 一致 |
| 46 | 0x2DB10 | `m_equipDialogs` : `unsigned char[6][1208]` | 6 个子对话框（1,208B，vtable 0x56AD40）：OnMessage 6 处开关/取值；常显 | 注解无行号（#41 §4 段31 / #67 G3：6×1208B（ctor sub_43DFC0 ×6，步长0x4B8）；元素类未登记（vtable 0x56AD40），按记录数组留白，禁单…）｜段级：L223808 `lea     ecx, [esi+2DB10h]` | cls_43dfc0 ×6（1208B）；**私有** | F1 语义名 | 一致 |
| 47 | 0x2F760 | `m_Player` : `tagPlayerSet[5]` | 无可见形态：5×52B 记录（tagPlayerSet[5]）；无本类方法访问；常显 | 注解无行号（保留既有名；#41 §4 段32）｜段级：L223829 `lea     eax, [esi+2F760h]` | tagPlayerSet ×5（52B）；**私有** | F1 语义名 | 一致 |
| 48 | 0x2F864 | `m_equipSlotRects` : `tagRECT[5]` | 无构造：96B 未建（ctor 零写、方法零访问）；常显（本卡实测：本类方法体内有访问 L234652，见 §0.2/§5） | 注解 L225994/L234652（复核 P1-4：L225994–226002 写 left/top/right/bottom（idx 0..4），L234652–234665 以 [esi+60h] 页索引读 ⇒…）｜段级：无直接引用；下一对象 `L223834`（`lea     ecx, [esi+2F8C4h] ; void *`）夹出区间 | 对齐间隙；**无构造/间隙** | F1 语义名 | 冲突（C4：核对表称该段无构造/间隙，注解却声明了语义成员；本类方法体内命中行 L234652） |
| 49 | 0x2F8B4 | `m_unk_0x2f8b4` : `unsigned char[16]` | 无构造：96B 未建（ctor 零写、方法零访问）；常显 | 注解无行号（0x2F8B4–0x2F8C4：上列 5 个 RECT 未用的 16B 余量（复核 P1-4））｜段级：无直接引用；下一对象 `L223834`（`lea     ecx, [esi+2F8C4h] ; void *`）夹出区间 | 对齐间隙；**无构造/间隙** | F2 留白 | 冲突（C4：核对表称该段无构造/间隙，注解却声明了语义成员；本类方法体内无命中） |
| 50 | 0x2F8C4 | `m_equipActionButtons` : `unsigned char[3][344]` | 按钮/页签（344B ×3）：无本类方法访问 → 用途待证；常显 | 注解无行号（#41 §4 段34：三次 sub_43A770（表 0x56AC70 未注解族）⇒ 3×344 元素数组，不造类）｜段级：L223834 `lea     ecx, [esi+2F8C4h] ; void *` | UIButton ×3；**私有** | F1 语义名 | 一致 |
| 51 | 0x2FCCC | `m_equipSentinel` : `int` | 无可见形态：4B 哨兵/索引（`mov [esi+2FCCCh],-1`；OnMessage 3 处）；常显 | 注解无行号（ctor `mov dword ptr [esi+2FCCCh], 0FFFFFFFFh`（-1 哨兵/索引））｜段级：L223845 `mov     dword ptr [esi+2FCCCh], 0FFFFFFFFh` | 对齐间隙；**无构造/间隙** | F1 语义名 | 冲突（C6：核对表把该段标为间隙却同时记了方法访问（表内自相矛盾）） |
| 52 | 0x2FCD0 | `m_equipGauge` : `UI3DCtrl` | 进度/刻度条（308B，vtable 0x56AC20；注解记 UIProgressBar 244B 与实测 308B 冲突，见 #59 E7）；常显 | 注解 L223843（#41 §4 段36；L223843+sub_439030；类名 UI3DCtrl（vtable 0x56AC20））｜段级：L223843 `lea     ecx, [esi+2FCD0h]` | UI3DCtrl（308B）；**私有** | F1 语义名 | 一致 |
| 53 | 0x2FE04 | `m_par3` : `UIParticle[60]` | 粒子池（60×584B）：HandleInput 34 处、ResetProgressList 5 处 → 输入命中反馈特效（用途 inferred）；常显 | 注解无行号（保留既有名；#41 §4 段37）｜段级：L223850 `lea     ecx, [esi+2FE04h]` | UIParticle ×60（A）；**私有** | F1 语义名 | 一致 |
| 54 | 0x386E4 | `m_par4` : `UIParticle[60]` | 粒子池（60×584B）：Render 1 处；常显 | 注解无行号（保留既有名；#41 §4 段38）｜段级：L223859 `lea     edx, [esi+386E4h]` | UIParticle ×60（B）；**私有** | F1 语义名 | 一致 |
| 55 | 0x40FC4 | `m_equipParticleRects` : `tagRECT[5]` | 无构造：80B 尾块（ctor 零写、方法零访问；census 末段洞）；常显（本卡实测：本类方法体内有访问 L233970，见 §0.2/§5） | 注解 L225875/L233970（复核 P1-3：L225875–225881 写 left/top/right/bottom（idx 0..4），L233970–233983 按四边求中心 spawn 粒子；ct…）｜段级：ctor 无写点（末段，无后继对象可夹逼）；类尾 `0x41014` 由 `binary_size` 与 oracle §4 闭合式定 | 尾部未用 80B；**无构造/间隙** | F1 语义名 | 冲突（C4：核对表称该段无构造/间隙，注解却声明了语义成员；本类方法体内命中行 L233970） |

## §3 UIGameFrm（36 行 = 36 成员）

| # | 偏移 | 注解成员名 : 类型 | 期望可见行为 | 实际证据（asm 行 / 资产串） | 核对段 | 命名形态 | 一致或冲突 |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | 0x0044 | `m_nField_044` : `int` | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | 注解无行号（binary:gap_r2）｜段级：vtable 0x56B094 7 槽；decomp memset 0x44..0x6A 与 0xDC..0x102 | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | F4 地址式伪名 | 一致 |
| 2 | 0x0048 | `m_nDataCRC` : `int` | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | 注解无行号（globals_merge）｜段级：vtable 0x56B094 7 槽；decomp memset 0x44..0x6A 与 0xDC..0x102 | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | F1 语义名 | 一致 |
| 3 | 0x00DC | `g_pSceneTransitionEnd` : `unchar *` | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | 注解无行号（region-audit: interior extern @0xDBA0AC）｜段级：vtable 0x56B094 7 槽；decomp memset 0x44..0x6A 与 0xDC..0x102 | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | F1 语义名 | 一致 |
| 4 | 0x00F4 | `m_pStartScene` : `UIScene *` | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | 注解无行号（binary:gap_r2）｜段级：vtable 0x56B094 7 槽；decomp memset 0x44..0x6A 与 0xDC..0x102 | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | F1 语义名 | 一致 |
| 5 | 0x0100 | `m_nStartPos` : `short` | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | 注解无行号（binary:raw_batch）｜段级：vtable 0x56B094 7 槽；decomp memset 0x44..0x6A 与 0xDC..0x102 | UIGameFrm 自身（UIWnd 基 + 0x44..0x102 区） | F1 语义名 | 一致 |
| 6 | 0x0104 | `m_nInit` : `UIWnd *` | UICaption | 注解无行号（[R6-T2 20261127] ctor0x44F3C1 lea 0x104；dtor0x44F0FA lea 0x104 + call 0x44A7F0（写 vtable 0x…）｜段级：dtor 0x44A7F0 写 0x56AFB0、+0x44→0x56AFA4、adjustor 0x56A9C0；注解 size 96 | UICaption | F1 语义名 | 一致 |
| 7 | 0x0108 | `m_CaptionBytes` : `unsigned char[92]` | UICaption | 注解无行号（[R6-T2 20261127] UICaption 96B span（0x104–0x164）余量，无逐字段语义 ⇒ 字节占位。）｜段级：dtor 0x44A7F0 写 0x56AFB0、+0x44→0x56AFA4、adjustor 0x56A9C0；注解 size 96 | UICaption | F1 语义名 | 一致 |
| 8 | 0x0164 | `m_nSaveSlot` : `int` | RoleCameraCtrl | 注解无行号（[R6-T2 20261127] ctor0x44F37A lea 0x164 + 0x44F380 call 0x450B30；dtor0x44F0EA lea 0x164 + …）｜段级：dtor 0x450AD0 写 0x56B120；注解 size 76 | RoleCameraCtrl | F1 语义名 | 一致 |
| 9 | 0x0168 | `m_nSceneTransFlag` : `int` | RoleCameraCtrl | 注解无行号（[R6-T2 20261127] 同 RoleCameraCtrl span；语料 m_nSceneTransFlag 引用 1 处 ⇒ 保留名。）｜段级：dtor 0x450AD0 写 0x56B120；注解 size 76 | RoleCameraCtrl | F1 语义名 | 一致 |
| 10 | 0x016C | `m_CameraCtrlBytes` : `unsigned char[256]` | RoleCameraCtrl | 注解无行号（[R6-T2 20261127] RoleCameraCtrl 实为 264B（UIFrameWnd72 + UITextArea192@+0x48，dtor0x450AD0 `l…）｜段级：dtor 0x450AD0 写 0x56B120；注解 size 76 | RoleCameraCtrl | F1 语义名 | 冲突（C5：成员伸过段末 0x1B0） |
| 11 | 0x0270 | `m_nPlayerMoney` : `int` | **未知** | 注解无行号（binary:3x abs refs, store/load eax(dword)）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 12 | 0x0274 | `m_nMoneyAdd` : `int` | **未知** | 注解无行号（binary:gamedata_gap）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 13 | 0x0278 | `m_nMoneySub` : `int` | **未知** | 注解无行号（binary:gamedata_gap）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 14 | 0x027C | `m_nStorePriceMod` : `int` | **未知** | 注解无行号（binary:gamedata_gap）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 15 | 0x0280 | `m_nTodo_280` : `unsigned char` | **未知** | 注解无行号（binary:5x abs refs, byte access (0x280) | [批4 诚实化 2026-10-16] A偏移形：m_bFlag280⇒m_nTodo_280（…）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F4 地址式伪名 | 一致 |
| 16 | 0x0281 | `m_nTodo_281` : `unsigned char` | **未知** | 注解无行号（binary:6x abs refs, byte access (0x281) | [批4 诚实化 2026-10-16] A偏移形：m_bFlag281⇒m_nTodo_281（…）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F4 地址式伪名 | 一致 |
| 17 | 0x0282 | `m_nTodo_282` : `unsigned char` | **未知** | 注解无行号（binary:6x abs refs, byte access (0x282) | [批4 诚实化 2026-10-16] A偏移形：m_bFlag282⇒m_nTodo_282（…）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F4 地址式伪名 | 一致 |
| 18 | 0x0284 | `m_nReputation` : `int` | **未知** | 注解无行号（binary:gamedata_gap）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 19 | 0x0288 | `m_nSceneLoadParam` : `int` | **未知** | 注解无行号（binary:gamedata_gap+manual_ida_load）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 20 | 0x028C | `m_bSceneLoaded` : `char` | **未知** | 注解无行号（manual_fix:shrink_to_gap | ida_xref）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 21 | 0x028D | `m_bSceneActive` : `unsigned char` | **未知** | 注解无行号（binary:gamedata_gap | ida_xref）｜段级：0x1B0–0x290 无 ctor/dtor/写点；decomp 只在 0x44..0x102 与 0xDC..0x102 清零 | **未知** | F1 语义名 | 一致 |
| 22 | 0x0290 | `m_bAnimLoop` : `int` | **UIListBoxDialog 复合体**（暂用 g_UIListBoxDlg 全局名） | 注解无行号（[R6-T2 20261127] 0x290 复合体 1488B（dtor0x451900 写 0x56B178/+0x48 0x56B16C；lea 0x510→0x445010…）｜段级：dtor 0x451900：`[esi]=0x56B178`、`[esi+48h]=0x56B16C`、`lea ecx,[esi+510h]→0x445010`、`lea ecx,[esi+58h]→0x43E120`、`0x43BBB0`(UIFrameWnd dtor)；见 §2.1 | **UIListBoxDialog 复合体**（暂用 g_UIListBoxDlg 全局名） | F1 语义名 | 一致 |
| 23 | 0x0294 | `m_nUIColorMode` : `int` | **UIListBoxDialog 复合体**（暂用 g_UIListBoxDlg 全局名） | 注解无行号（[R6-T2 20261127] 同复合体；语料 m_nUIColorMode 引用 1 处 ⇒ 名保留（类型未证）。）｜段级：dtor 0x451900：`[esi]=0x56B178`、`[esi+48h]=0x56B16C`、`lea ecx,[esi+510h]→0x445010`、`lea ecx,[esi+58h]→0x43E120`、`0x43BBB0`(UIFrameWnd dtor)；见 §2.1 | **UIListBoxDialog 复合体**（暂用 g_UIListBoxDlg 全局名） | F1 语义名 | 一致 |
| 24 | 0x0298 | `m_ListBoxDialogBytes` : `unsigned char[1480]` | **UIListBoxDialog 复合体**（暂用 g_UIListBoxDlg 全局名） | 注解无行号（[R6-T2 20261127] 复合体 1488B span（0x290–0x860）余量，无逐字段语义 ⇒ 字节占位。）｜段级：dtor 0x451900：`[esi]=0x56B178`、`[esi+48h]=0x56B16C`、`lea ecx,[esi+510h]→0x445010`、`lea ecx,[esi+58h]→0x43E120`、`0x43BBB0`(UIFrameWnd dtor)；见 §2.1 | **UIListBoxDialog 复合体**（暂用 g_UIListBoxDlg 全局名） | F1 语义名 | 一致 |
| 25 | 0x0860 | `m_aDialogItems` : `unsigned char[5][352]` | **5 元素数组，元素 352B** | 注解无行号（[R6-T2 20261127] ctor0x44F2FA lea 0x860 + call 0x4503D0；dtor0x44F0D5 ??_M(0x860,0x160,5,0x…）｜段级：dtor `??_M(0x860,0x160,5,0x450390)`；ctor `??_M(0x860,0x160,5,0x450390)`；逐元素 0x4503D0(Create)/0x450550(Show) | **5 元素数组，元素 352B** | F1 语义名 | 一致 |
| 26 | 0x0F40 | `m_SceneMap` : `unsigned char[1108]` | UISceneMap（globals）／dtor 名 RoleAtt | 注解无行号（[R6-T2 20261127] ctor0x44F2CD lea 0xf40 + call 0x450F90；dtor0x44F0B8 lea 0xf40 + call 0x45…）｜段级：dtor 0x450EB0 写 0x56B14C + 0x56B140@+0x48；真表 0x56B140 3 槽，writer `UISceneMap::Init`；globals 切片 g_UISceneMapDlg 声明 UISceneMap 1012 | UISceneMap（globals）／dtor 名 RoleAtt | F1 语义名 | 一致 |
| 27 | 0x1394 | `m_pDialog` : `char *` | UITitle | 注解无行号（[R6-T2 20261127] ctor0x44F386 lea 0x1394；dtor0x44F0A8 lea 0x1394 + call 0x44ACE0（写 vtable …）｜段级：dtor 0x44ACE0 写 0x56AFD4；ctor/InitRoles 0x44ADE0；注解 size 9520 | UITitle | F1 语义名 | 一致 |
| 28 | 0x1398 | `m_TitleBytes` : `unsigned char[9516]` | UITitle | 注解无行号（[R6-T2 20261127] UITitle 9520B span（0x1394–0x38C4）余量，无逐字段语义 ⇒ 字节占位。）｜段级：dtor 0x44ACE0 写 0x56AFD4；ctor/InitRoles 0x44ADE0；注解 size 9520 | UITitle | F1 语义名 | 一致 |
| 29 | 0x38C4 | `m_pSceneObjRef` : `SceneObj *` | 对齐填充 | 注解无行号（binary:Render+manual_ida_load）｜段级：UITitle 止 0x38C4，下一数组止点 0x38D0 | 对齐填充 | F1 语义名 | 一致 |
| 30 | 0x38C8 | `m_nPrevSceneState` : `int` | 对齐填充 | 注解无行号（binary:Render+manual_ida_load）｜段级：UITitle 止 0x38C4，下一数组止点 0x38D0 | 对齐填充 | F1 语义名 | 一致 |
| 31 | 0x38CC | `m_nSceneTransition` : `int` | 对齐填充 | 注解无行号（gap_fill:ida_decomp_access+manual_ida_load）｜段级：UITitle 止 0x38C4，下一数组止点 0x38D0 | 对齐填充 | F1 语义名 | 一致 |
| 32 | 0x38D0 | `m_aItemData` : `int` | UIEmote[6] | 注解无行号（[R6-T2 20261127] ctor0x44F29A lea 0x38d0；dtor0x44F098 ??_M(0x38D0,0x8E0,6,0x44E5E0) ⇒ UIEm…）｜段级：dtor `??_M(0x38D0,0x8E0,6,0x44E5E0)`；InitItems 0x44E660 ×6；vtable 0x56B044；注解 UIEmote size 2272 | UIEmote[6] | F1 语义名 | 一致 |
| 33 | 0x38D4 | `m_aEmotesBytes` : `unsigned char[13628]` | UIEmote[6] | 注解无行号（[R6-T2 20261127] UIEmote[6] 13632B span（0x38D0–0x6E10，含 0x38C4–0x38D0 之后 12B 对齐 pad）余量，无逐字…）｜段级：dtor `??_M(0x38D0,0x8E0,6,0x44E5E0)`；InitItems 0x44E660 ×6；vtable 0x56B044；注解 UIEmote size 2272 | UIEmote[6] | F1 语义名 | 一致 |
| 34 | 0x6E10 | `m_pGameObj` : `unsigned char *` | `m_pGameObj`：指向 2864B 对象（表 0x56B1BC） | 注解无行号（[R6-T2 20261127] ctor0x44F19F push 0xB30 → 0x44F1BB call 0x452580 → 0x44F1CA mov [esi+0x6e…）｜段级：Init `new(0xB30)`→ctor 0x452580→store [esi+6E10] | `m_pGameObj`：指向 2864B 对象（表 0x56B1BC） | F1 语义名 | 一致 |
| 35 | 0x6E14 | `m_nMode` : `RoleStatePanel *` | `m_pRoleStatePanel`：RoleStatePanel*（176256） | 注解无行号（[R6-T2 20261127] ctor0x44F1D5 push 0x2B080 → 0x44F1F1 call 0x4A1E40 → 0x44F200 mov [esi+0x…）｜段级：census `176256 ?InitUI@RoleStatePanel@@QAEHXZ store=esi+0x6E14 site=0x44f1da` | `m_pRoleStatePanel`：RoleStatePanel*（176256） | F1 语义名 | 一致 |
| 36 | 0x6E18 | `m_pGameObjB` : `UITitle_YXXX *` | `m_pTitleYXXX`：UITitle_YXXX*（3832） | 注解无行号（[R6-T2 20261127] ctor0x44F264 push 0xEF8 → 0x44F280 call 0x47DCA0 → 0x44F28F mov [esi+0x6e…）｜段级：Init `new(0xEF8)`→ctor 0x47DCA0→store [esi+6E18] | `m_pTitleYXXX`：UITitle_YXXX*（3832） | F1 语义名 | 一致 |

## §4 UITitle_JDHY（43 行 = 43 成员）

| # | 偏移 | 注解成员名 : 类型 | 期望可见行为 | 实际证据（asm 行 / 资产串） | 核对段 | 命名形态 | 一致或冲突 |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | 0x0048 | `rc` : `tagRECT` | 矩形数据：只描述位置尺寸，无独立可见行为 | 注解无行号（语料对 rc 引用 14 次（N13a 契约）；旧注解同偏移同型；0x48-0x58 恰为 ctor 之后的 16B 空档，尺寸自洽（边界证据 B，语义沿用语料名））｜段级：现注解，无 asm 写点 | tagRECT | F1 语义名 | 一致 |
| 2 | 0x0058 | `m_nWidth` : `int` | 字符串/路径/数值缓冲：不直接可见，供控件取用 | 注解无行号（ctor 0x4B0200 movl $0x320(800),0x58(%esi)；全库 17 个 UI ctor 同形（0x4593F5/0x4795D1/0x47E5EF/0x…）｜段级：ctor `[58]=320h, [5C]=258h` | 缓冲区；首 8B 被写成 800/600 | F1 语义名 | 一致 |
| 3 | 0x005C | `m_nHeight` : `int` | 字符串/路径/数值缓冲：不直接可见，供控件取用 | 注解无行号（ctor 0x4B0207 movl $0x258(600),0x5c(%esi)；与 0x58 成对）｜段级：ctor `[58]=320h, [5C]=258h` | 缓冲区；首 8B 被写成 800/600 | F1 语义名 | 一致 |
| 4 | 0x0060 | `buf` : `char[256]` | 字符串/路径/数值缓冲：不直接可见，供控件取用 | 注解无行号（语料对 buf 引用 33 次（N13a 契约）；真实布局里 0x60-0x168 为 264B 无访问块，256B 可落于此（0x60+0x100=0x160）；旧注解在 0x5…）｜段级：ctor `[58]=320h, [5C]=258h` | 缓冲区；首 8B 被写成 800/600 | F1 语义名 | 冲突（C5：成员伸过段末 0x158） |
| 5 | 0x0168 | `m_unk_0x168` : `unsigned char` | 待证：该段无构造/无写点，界面行为无法确认 | 注解无行号（ctor 0x4B020E mov %bl(0),0x168(%esi)；语义未取，按字节占位）｜段级：ctor 写点 | 未知小结构（0x168 byte=0、0x16C dword=0） | F2 留白 | 一致 |
| 6 | 0x016C | `m_unk_0x16c` : `int` | 待证：该段无构造/无写点，界面行为无法确认 | 注解无行号（ctor 0x4B0214 mov %ebx(0),0x16c(%esi)；dword 访问，语义未取）｜段级：ctor 写点 | 未知小结构（0x168 byte=0、0x16C dword=0） | F2 留白 | 一致 |
| 7 | 0x0170 | `m_OutFrameT` : `UIFrameContainer` | 无独立可见行为：边框/容器，随父面板显示与隐藏 | 注解无行号（ctor 0x4B01F6 lea 0x170(%esi),%ecx; call 0x4422E0（=UIFrameContainer ctor，写 vtable 0x56ADD0…）｜段级：ctor 257266 / dtor 257601 | UIFrameContainer（vtable 0x56ADD0，size152） | F1 语义名 | 一致 |
| 8 | 0x0208 | `m_OutFrameR` : `UIFrameContainer` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B021F lea 0x208(%esi),%ecx; call 0x4422E0（=UIFrameContainer ctor，写 vtable 0x56ADD0…）｜段级：257273 / 257598 | 同上 | F1 语义名 | 一致 |
| 9 | 0x02A0 | `m_OutFrameL` : `UIFrameContainer` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B022F lea 0x2a0(%esi),%ecx; call 0x4422E0（=UIFrameContainer ctor，写 vtable 0x56ADD0…）｜段级：257276 / 257595 | 同上 | F1 语义名 | 一致 |
| 10 | 0x0338 | `m_OutFrameB` : `UIFrameContainer` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B023F lea 0x338(%esi),%ecx; call 0x4422E0（=UIFrameContainer ctor，写 vtable 0x56ADD0…）｜段级：257279 / 257592 | 同上 | F1 语义名 | 一致 |
| 11 | 0x03D0 | `m_background` : `UIFrameContainer` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B024F lea 0x3d0(%esi),%ecx; call 0x4422E0（=UIFrameContainer ctor，写 vtable 0x56ADD0…）｜段级：257282 / 257589 | 同上 | F1 语义名 | 一致 |
| 12 | 0x0468 | `m_unk_0x468` : `UIFrameContainer` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B025F lea 0x468(%esi),%ecx; call 0x4422E0（=UIFrameContainer ctor，写 vtable 0x56ADD0…）｜段级：257285 / 257586 | 同上 | F2 留白 | 一致 |
| 13 | 0x0500 | `m_exit` : `unsigned char[344]` | 可点击元素（344B，与 UIButton 同尺寸但 vtable 0x56AC70 未登记）⇒ 点击行为待证 | 注解无行号（语料 m_exit 引用 1 次（N13a 契约）；旧注解 UIButton@0x478 与 ctor 布局不符（该处无 ctor 调用），迁移到 0x500 首个 344B 对象…）｜段级：ctor 257288–257312 / dtor 257559–257583 | 344B 尺寸族（与 UIButton 同尺寸；ctor sub_43A770 写 vtable 0x56AC70，该 vtable 在注解里**无类登记**） | F1 语义名 | 一致 |
| 14 | 0x0658 | `m_unk_0x658` : `unsigned char[8][344]` | 可点击元素（344B，与 UIButton 同尺寸但 vtable 0x56AC70 未登记）⇒ 点击行为待证 | 注解无行号（ctor 0x4B0276..0x4B02EF 余八次 lea 0x658+0x158*k; call 0x43A770（vtable 0x56AC70 未登记）；8*344=0x…）｜段级：ctor 257288–257312 / dtor 257559–257583 | 344B 尺寸族（与 UIButton 同尺寸；ctor sub_43A770 写 vtable 0x56AC70，该 vtable 在注解里**无类登记**） | F2 留白 | 冲突（C1：成员数组覆盖 2 个核对段（粒度：应逐段/逐元素）） |
| 15 | 0x1118 | `m_unk_0x1118` : `UIFrameContainer` | 无独立可见行为：边框/容器，随父面板显示与隐藏 | 注解无行号（ctor 0x4B02FF lea 0x1118(%esi),%ecx; call 0x4422E0（UIFrameContainer, vtable 0x56ADD0）；语义未取）｜段级：257315 / 257556，下一对象 0x11C0 | 未定（UIFrameContainer/UIButton 之间尺寸） | F2 留白 | 一致 |
| 16 | 0x11B0 | `m_unk_0x11B0` : `int[4]` | 无独立可见行为：边框/容器，随父面板显示与隐藏 | 注解无行号（本类方法 0x4B3E7A lea 0x11b0(%esi),%edi；0x4B3E80 mov %ebx,0x11b4 / 0x4B3E8C movl $0x94,0x11b8 …）｜段级：257315 / 257556，下一对象 0x11C0 | 未定（UIFrameContainer/UIButton 之间尺寸） | F2 留白 | 一致 |
| 17 | 0x11C0 | `m_unk_0x11C0` : `UIFrameContainer` | 无独立可见行为：边框/容器，随父面板显示与隐藏 | 注解无行号（ctor 0x4B030F lea 0x11c0(%esi),%ecx; call 0x4422E0（UIFrameContainer, vtable 0x56ADD0）；语义未取）｜段级：257318 | UIFrameContainer 尺寸 | F2 留白 | 一致 |
| 18 | 0x1258 | `m_unk_0x1258` : `UIFrameContainer` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B031F lea 0x1258(%esi),%ecx; call 0x4422E0（UIFrameContainer, vtable 0x56ADD0）；语义未取）｜段级：257322 | 同上 | F2 留白 | 一致 |
| 19 | 0x12F0 | `m_unk_0x12F0` : `unsigned char[128][584]` | 成组对象：逐元素显示，元素语义见元素类 | 注解无行号（ctor 0x4B032F-0x4B034F 压 ??_L 向量构造：push $0x4B47E0(dtor)/$0x4B4690(ctor)/$0x80(count)/$0x24…）｜段级：ctor 257326–257331 | 数组（元素 584B） | F2 留白 | 一致 |
| 20 | 0x136F0 | `m_unk_0x136F0` : `unsigned char[128][584]` | 成组对象：逐元素显示，元素语义见元素类 | 注解无行号（ctor 0x4B0354-0x4B0374 压 ??_L 向量构造：push $0x4B47E0(dtor)/$0x4B4690(ctor)/$0x80(count)/$0x24…）｜段级：ctor 257334–257339 | 数组（元素 584B，止 0x25AF0） | F2 留白 | 一致 |
| 21 | 0x25AF0 | `m_unk_0x25AF0` : `int[8]` | — | —（核对表此处缺口） | （核对表无此段：表内缺口） | F2 留白 | 冲突（C0：核对表无覆盖段） |
| 22 | 0x25B10 | `m_unk_0x25B10` : `int[6][4]` | — | —（核对表此处缺口） | （核对表无此段：表内缺口） | F2 留白 | 冲突（C0：核对表无覆盖段） |
| 23 | 0x25B70 | `m_unk_0x25B70` : `unsigned char[12]` | — | —（核对表此处缺口） | （核对表无此段：表内缺口） | F2 留白 | 冲突（C0：核对表无覆盖段） |
| 24 | 0x25B7C | `m_unk_0x25B7C` : `UIFrameContainer` | 无独立可见行为：边框/容器，随父面板显示与隐藏 | 注解无行号（ctor 0x4B0379 lea 0x25b7c(%esi),%ecx; call 0x4422E0（UIFrameContainer, vtable 0x56ADD0）；语义未…）｜段级：257340 | UIFrameContainer 尺寸 | F2 留白 | 一致 |
| 25 | 0x25C14 | `m_unk_0x25C14` : `UIFrameContainer` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B0389 lea 0x25c14(%esi),%ecx; call 0x4422E0（UIFrameContainer, vtable 0x56ADD0）；语义未…）｜段级：257343 | 同上 | F2 留白 | 一致 |
| 26 | 0x25CAC | `m_unk_0x25CAC` : `UIPushButton` | 按钮（248B）：点击态由基类绘制，本类无方法访问 ⇒ 具体用途待证 | 注解无行号（ctor 0x4B0399 lea 0x25cac(%esi),%ecx; call 0x440740（写 vtable 0x56AD88=UIPushButton，248B）；语…）｜段级：257346 | UIPushButton 尺寸（248B） | F2 留白 | 一致 |
| 27 | 0x25DA4 | `m_unk_0x25DA4` : `UIPushButton` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B03A9 lea 0x25da4(%esi),%ecx; call 0x440740（写 vtable 0x56AD88=UIPushButton，248B）；语…）｜段级：257349 | 同上 | F2 留白 | 一致 |
| 28 | 0x25E9C | `m_unk_0x25E9C` : `unsigned char[3][344]` | 可点击元素（344B，与 UIButton 同尺寸但 vtable 0x56AC70 未登记）⇒ 点击行为待证 | 注解无行号（ctor 0x4B03B9..0x4B03E4 三次 lea 0x25E9C+0x158*k; call 0x43A770（vtable 0x56AC70 未登记）；3*344=0…）｜段级：257352–257358 | 344B 尺寸族（同上 vtable 0x56AC70） | F2 留白 | 冲突（C1：成员数组覆盖 3 个核对段（粒度：应逐段/逐元素）） |
| 29 | 0x262A4 | `m_isItemShow` : `unsigned char[36]` | 无可见形态：ctor 用 rep stosd 清零，无字段语义 | 注解无行号（ctor 0x4B04E5 lea 0x262A4,%edi + 0x4B0501 rep stos 9 dwords = 36B 清零；方法按项写 0/1（0x4B18F9 写0…）｜段级：257405–257414 | 零填充（`rep stosd` 9 dword） | F1 语义名 | 一致 |
| 30 | 0x262C8 | `m_NoteItem` : `Note_Item[36]` | 道具/技能名条列表：36 项逐条显示名称，可滚动/选中（#17 的 36×0xDE8 布局） | 注解无行号（ctor 0x4B03E9-0x4B0406 向量构造：push $0x454AA0(dtor)/$0x4549A0(ctor)/$0x24(36)/$0xDE8(3560B)/p…）｜段级：257363–257368 / 257509–257514 | Note_Item（3560B） | F1 语义名 | 一致 |
| 31 | 0x45768 | `m_unk_0x45768` : `unsigned char[2][344]` | 可点击元素（344B，与 UIButton 同尺寸但 vtable 0x56AC70 未登记）⇒ 点击行为待证 | 注解无行号（ctor 0x4B040B/0x4B041B lea 0x45768/0x458C0; call 0x43A770（vtable 0x56AC70 未登记）；2*344=0x2B0…）｜段级：257369 | 344B 尺寸族（同上 vtable 0x56AC70） | F2 留白 | 冲突（C1：成员数组覆盖 2 个核对段（粒度：应逐段/逐元素）） |
| 32 | 0x45A18 | `m_unk_0x45A18` : `int[4]` | — | —（核对表此处缺口） | （核对表无此段：表内缺口） | F2 留白 | 冲突（C0：核对表无覆盖段） |
| 33 | 0x45A28 | `m_unk_0x45A28` : `unsigned char[272]` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B042B lea 0x45A28; call 0x43BCE0（vtable 0x56ACD8=UIScene）；0x43BCE0 本体最高写 0x10C ⇒ 尺…）｜段级：257375–257381 | 未定小对象 | F2 留白 | 一致 |
| 34 | 0x45B38 | `m_unk_0x45B38` : `int[2]` | 待证：核对表未给出行为描述 | 注解无行号（0x4B1593 mov %edi,0x45b38 / 0x4B1599 movl $1,0x45b3c；后续 0x4B1EBA/1ECE/1EF3、0x4B1FCC-1FFF、0…）｜段级：257375–257381 | 未定小对象 | F2 留白 | 一致 |
| 35 | 0x45B40 | `m_unk_0x45B40` : `unsigned char[272]` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B043B lea 0x45b40(%esi),%ecx; call 0x43BCE0（vtable 0x56ACD8=UIScene）；步进 0x110=272B…）｜段级：257375–257381 | 未定小对象 | F2 留白 | 一致 |
| 36 | 0x45C50 | `m_unk_0x45C50` : `unsigned char[272]` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B044B lea 0x45c50(%esi),%ecx; call 0x43BCE0（vtable 0x56ACD8=UIScene）；步进 0x110=272B…）｜段级：257375–257381 | 未定小对象 | F2 留白 | 一致 |
| 37 | 0x45D60 | `m_unk_0x45D60` : `UIFrameContainer` | 无独立可见行为：边框/容器，随父面板显示与隐藏 | 注解无行号（ctor 0x4B045B lea 0x45d60(%esi),%ecx; call 0x4422E0（UIFrameContainer, vtable 0x56ADD0）；语义未…）｜段级：257384/257387 | UIFrameContainer 尺寸 | F2 留白 | 一致 |
| 38 | 0x45DF8 | `m_unk_0x45DF8` : `UIFrameContainer` | 无独立可见行为：边框/容器，随父面板显示与隐藏 | 注解无行号（ctor 0x4B046B lea 0x45df8(%esi),%ecx; call 0x4422E0（UIFrameContainer, vtable 0x56ADD0）；语义未…）｜段级：257384/257387 | UIFrameContainer 尺寸 | F2 留白 | 一致 |
| 39 | 0x45E90 | `m_unk_0x45E90` : `int[7]` | — | —（核对表此处缺口） | （核对表无此段：表内缺口） | F2 留白 | 冲突（C0：核对表无覆盖段） |
| 40 | 0x45EAC | `m_unk_0x45EAC` : `unsigned char` | — | —（核对表此处缺口） | （核对表无此段：表内缺口） | F2 留白 | 冲突（C0：核对表无覆盖段） |
| 41 | 0x45EB0 | `m_unk_0x45EB0` : `UIRoleDialog` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B047B lea 0x45eb0(%esi),%ecx; call 0x4A12F0（UIRoleDialog ctor，写 vtable 0x56E190，13…）｜段级：257390/257399/257402；末端=0x46EB8 | 1368B 对象（ctor sub_4A12F0） | F2 留白 | 一致 |
| 42 | 0x46408 | `m_unk_0x46408` : `UIRoleDialog` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B04B7 lea 0x46408(%esi),%ecx; call 0x4A12F0（UIRoleDialog ctor，写 vtable 0x56E190，13…）｜段级：257390/257399/257402；末端=0x46EB8 | 1368B 对象（ctor sub_4A12F0） | F2 留白 | 一致 |
| 43 | 0x46960 | `m_unk_0x46960` : `UIRoleDialog` | 待证：核对表未给出行为描述 | 注解无行号（ctor 0x4B04C7 lea 0x46960(%esi),%ecx; call 0x4A12F0（UIRoleDialog ctor，写 vtable 0x56E190，13…）｜段级：257390/257399/257402；末端=0x46EB8 | 1368B 对象（ctor sub_4A12F0） | F2 留白 | 一致 |

## §5 冲突逐条点名（只报不改）

| 类 | 偏移 | 成员 | 冲突码 | 冲突内容 | 最小修正方向 |
| --- | ---: | --- | --- | --- | --- |
| EquipUI | 0x045C | `m_sharedTabBarBlock` | C1 | 成员数组覆盖 6 个核对段（粒度：应逐段/逐元素） | 拆回共用层 14 件（3×StpBar + 10 页签 + 1 页签状态块），本类只留符号位；对应 #38 A2/B4/B5 |
| EquipUI | 0x25C14 | `m_equipEffectState` | C6 | 核对表把该段标为间隙却同时记了方法访问（表内自相矛盾） | 该段表内自相矛盾（标间隙但记 OnMessage 33 处/Render 5 处）：先改核对表段名，再决定 128B 状态区是否留成员 |
| EquipUI | 0x25C94 | `m_equipEffectTail` | C6 | 核对表把该段标为间隙却同时记了方法访问（表内自相矛盾） | 改核对表：该段标为「间隙」却记了方法访问，应改成分状态区并给字段证据（不建议据此删成员） |
| EquipUI | 0x2F864 | `m_equipSlotRects` | C4 | 核对表称该段无构造/间隙，注解却声明了语义成员；本类方法体内命中行 L234652 | 本类方法体内确有访问（L234652）：应先改核对表段名（现称「无构造」）为「槽矩形/粒子矩形（Update 期访问）」，而不是把成员退回留白 |
| EquipUI | 0x2F8B4 | `m_unk_0x2f8b4` | C4 | 核对表称该段无构造/间隙，注解却声明了语义成员；本类方法体内无命中 | 该段表称「无构造 96B」，注解却用 tagRECT[5]+uchar[16] 填满：回 asm 复核写点后二选一（改表 / 退回留白） |
| EquipUI | 0x2FCCC | `m_equipSentinel` | C6 | 核对表把该段标为间隙却同时记了方法访问（表内自相矛盾） | 改核对表：该段标为「间隙」却记了方法访问，应改成分状态区并给字段证据（不建议据此删成员） |
| EquipUI | 0x40FC4 | `m_equipParticleRects` | C4 | 核对表称该段无构造/间隙，注解却声明了语义成员；本类方法体内命中行 L233970 | 本类方法体内确有访问（L233970）：应先改核对表段名（现称「无构造」）为「槽矩形/粒子矩形（Update 期访问）」，而不是把成员退回留白 |
| UIGameFrm | 0x016C | `m_CameraCtrlBytes` | C5 | 成员伸过段末 0x1B0 | 越段：缩成员长度到段末，或把超出的部分单列并给证据 |
| UITitle_JDHY | 0x0060 | `buf` | C5 | 成员伸过段末 0x158 | 按 0x58 段长 0x100 应为 248B（`char[248]`）；若确需 256B 则把核对表 0x58 段改成 0x108 并给证据 |
| UITitle_JDHY | 0x0658 | `m_unk_0x658` | C1 | 成员数组覆盖 2 个核对段（粒度：应逐段/逐元素） | 拆成逐段成员：一个成员只覆盖一个核对段；共用层块位按 #47 R-B 只留一套 |
| UITitle_JDHY | 0x25AF0 | `m_unk_0x25AF0` | C0 | 核对表无覆盖段 | 补核对表：把该段写进对照表并给 asm 证或标「待证」；否则视为落位越界 |
| UITitle_JDHY | 0x25B10 | `m_unk_0x25B10` | C0 | 核对表无覆盖段 | 补核对表：把该段写进对照表并给 asm 证或标「待证」；否则视为落位越界 |
| UITitle_JDHY | 0x25B70 | `m_unk_0x25B70` | C0 | 核对表无覆盖段 | 补核对表：把该段写进对照表并给 asm 证或标「待证」；否则视为落位越界 |
| UITitle_JDHY | 0x25E9C | `m_unk_0x25E9C` | C1 | 成员数组覆盖 3 个核对段（粒度：应逐段/逐元素） | 拆成逐段成员：一个成员只覆盖一个核对段；共用层块位按 #47 R-B 只留一套 |
| UITitle_JDHY | 0x45768 | `m_unk_0x45768` | C1 | 成员数组覆盖 2 个核对段（粒度：应逐段/逐元素） | 拆成逐段成员：一个成员只覆盖一个核对段；共用层块位按 #47 R-B 只留一套 |
| UITitle_JDHY | 0x45A18 | `m_unk_0x45A18` | C0 | 核对表无覆盖段 | 补核对表：把该段写进对照表并给 asm 证或标「待证」；否则视为落位越界 |
| UITitle_JDHY | 0x45E90 | `m_unk_0x45E90` | C0 | 核对表无覆盖段 | 核对表此处是 0x45DF8 段末到 0x45EB0 之间的 32B 缺口：补段或退回留白 |
| UITitle_JDHY | 0x45EAC | `m_unk_0x45EAC` | C0 | 核对表无覆盖段 | 同上（32B 缺口内的末字节）：补段或退回留白 |

合计冲突 18 条（脚本断言 = §1 三类冲突数之和）。

## §6 与 #107 / #121 命名抽检的对齐

本节只处理「同一成员被两个结论拉扯」的情形，指明以哪条证据为准：

| 类 | 偏移 | 成员 | 两种说法 | 以哪条为准 |
| --- | ---: | --- | --- | --- |
| UIGameFrm | 0x0280 | `m_nTodo_280` | #107 §2 判 F4/V5 地址式伪名；#26 §表 把 0x1B0–0x290 记为「未知（无写点）」 | 以 **本类方法体内的写点**为准：#26 已核无写点，本卡 §0.2 复核全库 5 处 `[esi+280h]` 全在 `sub_412400`/`sub_4150C0`/`sub_415xxx` 等他类方法内、本类 0 命中 ⇒ 退回 `m_unk_0x280` 留白，不按语义名保留 |
| UIGameFrm | 0x0281 | `m_nTodo_281` | 同上 | 同上 |
| UIGameFrm | 0x0282 | `m_nTodo_282` | 同上 | 同上 |
| UIGameFrm | 0x0044 | `m_nField_044` | #107 §2 判 V5；#26 记 0x44 起是 ctor memset 区（0x44..0x6A） | 以 **ctor memset 行**为准：`memset` 只能证明「被清零」，不能证明字段语义 ⇒ 保留占位并补写点 |
| EquipUI | 0x0048 | `rc : tagRECT` | #77 记 0x48–0x294 为「标量/缓冲区」；本类注解写 `tagRECT`（source 指 L233245–233266） | 以 **工厂写点**为准：`sub_49F2E0` 在 `original/PAL3.exe.asm:233246–233254` 写 `[esi+4Ch]=0`、`[esi+50h]=[58h]`(800)、`[esi+54h]=[5Ch]`(600)，`lea edi,[esi+48h]` 后把 4 dword 拷栈再 `call sub_43DD60`@233266 ⇒ 0x48–0x57 是 (0,0,800,600) 的 RECT，宽高并非存在 0x48；#63 C5 说的是「宽高字段在 0x58/0x5C」与 RECT 右/下不矛盾，段级粒度不冲突 |

## §7 三类结论一句话

| 类 | 结论 |
| --- | --- |
| EquipUI | 还有 7 处冲突待处理（C1×1、C4×3、C6×3）：不是可视为闭合；其余 48 行一致 |
| UIGameFrm | 还有 1 处冲突待处理（C5×1）：不是可视为闭合；其余 35 行一致 |
| UITitle_JDHY | 还有 10 处冲突待处理（C0×6、C1×3、C5×1）：不是可视为闭合；其余 33 行一致 |

## §8 断言表（21 条）

| # | 断言 | 结果 | 实测 |
| ---: | --- | --- | --- |
| 1 | EquipUI 行数=成员数 | PASS | 55/55 |
| 2 | EquipUI 一致+冲突=成员数 | PASS | 48+7 |
| 3 | EquipUI 命名形态合计=成员数 | PASS | 55 |
| 4 | EquipUI 每行都有证据指针或明确标 C0 | PASS | 缺 0 |
| 5 | UIGameFrm 行数=成员数 | PASS | 36/36 |
| 6 | UIGameFrm 一致+冲突=成员数 | PASS | 35+1 |
| 7 | UIGameFrm 命名形态合计=成员数 | PASS | 36 |
| 8 | UIGameFrm 每行都有证据指针或明确标 C0 | PASS | 缺 0 |
| 9 | UITitle_JDHY 行数=成员数 | PASS | 43/43 |
| 10 | UITitle_JDHY 一致+冲突=成员数 | PASS | 33+10 |
| 11 | UITitle_JDHY 命名形态合计=成员数 | PASS | 43 |
| 12 | UITitle_JDHY 每行都有证据指针或明确标 C0 | PASS | 缺 0 |
| 13 | EquipUI 核对表 39 段求和=266,260 | PASS | 39 段 / 266260 B |
| 14 | UIGameFrm 核对段连续覆盖 0..size | PASS | 14 |
| 15 | EquipUI 核对段有序且不重叠 | PASS | 39 段 |
| 16 | UIGameFrm 核对段有序且不重叠 | PASS | 14 段 |
| 17 | UITitle_JDHY 核对段有序且不重叠 | PASS | 37 段 |
| 18 | UITitle_JDHY 各段不越类末 | PASS | 290488 |
| 19 | 三类 size 与分配面积一致 | PASS | 266260/28268/290488 |
| 20 | 三类成员总数 = 55/36/43 之和 | PASS | 55/36/43 |
| 21 | 每类至少 1 条冲突被我识别（本卡本意是找问题） | PASS | {'EquipUI': 7, 'UIGameFrm': 1, 'UITitle_JDHY': 10} |

## §9 边界与只读自证

- 只读：只写 `docs/ui-inventory/`；不裁决归属、不改注解、不改命名（冲突给方向，落地另开卡）。
- 数字均由脚本现算；行号绑定扫描时磁盘版本（见 §10 输入指纹）。
- 本卡不评论布局正确性，只对「注解成员 × 核对表 × 二进制语义」三方是否互相对上负责。

## §10 输入指纹

| 文件 | sha256[:16] | mtime |
| --- | --- | --- |
| `data/annotations/structs/EquipUI.json` | `dfc293553a6cda6b` | 2026-11-27 07:54 |
| `data/annotations/structs/UIGameFrm.json` | `d9a6fd61d296b8f0` | 2026-11-27 02:18 |
| `data/annotations/structs/UITitle_JDHY.json` | `239e616eca24a264` | 2026-11-27 00:21 |
| `docs/ui-inventory/2026-11-27-equipui-checklist.md` | `ee6e80398147a8c8` | 2026-11-27 06:09 |
| `docs/audit/2026-11-26-uigamefrm-expectation-baseline.md` | `c1347e832649ca5d` | 2026-11-27 00:02 |
| `docs/audit/2026-11-26-uititle-jdhy-expectation-baseline.md` | `fd52bd59fed0f6b4` | 2026-11-26 23:39 |

