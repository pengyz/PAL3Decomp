# SkillUI 落位后界面侧三方对照（#112）

> 卡：`tsk_01M8DMDYQY6B7JCFQFV5X6`；写面仅 `docs/ui-inventory/`。口径与 `#109`（LineupUI）一致：只读、只报不改名、不评尺寸。
> 本文件由 `docs/ui-inventory/2026-11-27-skillui-landed-crosscheck-gen.py` 生成；所有数字由脚本从三方输入现算并断言，未手填。

## §0 口径、三方输入与判据

| 输入 | 文件 | sha256[:16] | mtime | 提供什么 |
|---|---|---|---|---|
| A 落位后注解 | `data/annotations/structs/SkillUI.json` | `2eb7df4b710d5797` | 2026-11-27 12:21 | 39 成员、binary_size 101940 |
| B 控件级核对表 | `docs/ui-inventory/2026-11-27-skillui-widget-checktable.md`（#99） | `f140f7a204f8eddb` | 2026-11-27 09:04 | §1 25 分区、§2 53 员外来表 |
| C 外来名来源 | `data/annotations/structs/CCBUI.json` | `5237c79e6bd0743d` | 2026-11-22 23:03 | 同偏移名/类型 |

判据：

1. **对不上 / 核对表没有但落了 / 核对表有但没落** 三类按 `#99 §1` 25 分区逐行判——「落位成员起点落在该分区内」算该行已落。
2. **typed 判定**：`#99 §1` 写「必须 typed」的行，落位类型若是 `unsigned char[…]` 字节数组即判**对不上**（长度对但类型没落地）；写「允许保形」的行，字节数组与结构化类型都算**一致**。
3. **53 员逐员**：以偏移是否**等于**成员起点判「已落位」；若偏移落在某成员跨度内部，判「未落位（被覆盖）」——这是两者互斥的直接读法，不涉及命名对错。
4. 名字比较只看「同偏移成员名是否与 CCBUI 同偏移成员名相同」，不做语义裁定。

## §1 三维读数（先看数）

| 维度 | 数 | 说明 |
|---|---|---|
| 落位成员 | 39 | 连续铺满 `0x0–0x18E34`，无越段新增 0 条 |
| #99 §1 分区 | 25 | 长度和 101,940 = binary_size 101940（断言） |
| 其中 typed / 保形 | 12 / 13 | #99 给落位的最小要求 |
| 逐行判定 | 一致 19 / 对不上 5 / 核对表有但没落 1 | 无「核对表没有但落了」 |
| 53 员外来表 | 已落位 0 / 未落位（被覆盖）53 / 未落位（洞面）0 | 原偏移无一条仍是成员起点 |
| 已证控件 | 5 项全在落位表内，其中 typed 3 项、字节数组 2 项 | 见 §4 |

**一句话**：结构侧（偏移/长度/元素个数）与 `#99 §1` 的 25 分区完全对齐、无越段新增；差异只剩**类型层**（本应 typed 的 5 行仍是字节数组）与**旧名层**（53 员外来表整表未落位，旧名与新物理布局互斥）。

## §2 落位成员 × #99 §1 的 25 分区（逐行对照）

| # | 分区 | 长度 | 落位成员（偏移:类型 名字） | #99 要求 | 判定 | 说明 |
|---|---|---|---|---|---|---|
| 1 | `0x000` | 72 | — | 允许保形字节数组：基类 `UIListBox`（vtable 覆写 `0x5706CC`），不落成员 | 核对表有但没落 | 分区内没有成员（应为基类/洞/保形段） |
| 2 | `0x048` | 16 | `0x48`: `tagRECT` m_rcWindow | 允许保形字节数组：窗口矩形 4×dword（由 800×600 派生） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 3 | `0x058` | 8 | `0x58`: `int` m_nWidth<br>`0x5c`: `int` m_nHeight | 允许保形字节数组：逻辑尺寸 800×600（`ctor` 直接写两个 dword） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 4 | `0x060` | 256 | `0x60`: `char[256]` m_szEntryNameBuf | 允许保形字节数组：文本缓冲 `char[256]`（`sub_5273D0` 里作 `_sprintf` 目标，见 §4 第 6 条） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 5 | `0x160` | 1240 | `0x160`: `UIPushButton[5]` m_aOpButton | **必须 typed**：UIPushButton[5]（5×248B，`??_L`：`push 0F8h`@441531） | 一致 | typed「UIPushButton[5]」已落 |
| 6 | `0x638` | 32 | `0x638`: `unsigned char[32]` m_unk_0x638 | 允许保形字节数组：32B 空隙（ctor 0 命中、无对象） | 一致 | 允许保形，落位为字节数组 |
| 7 | `0x658` | 456 | `0x658`: `UIFrameContainer[3]` m_aDoingPanel | **必须 typed**：UIFrameContainer[3]（3×152B） | 一致 | typed「UIFrameContainer[3]」已落 |
| 8 | `0x820` | 1032 | `0x820`: `unsigned char[3][344]` m_aZoomButton | **必须 typed**：未注解 344B 类[3]（vtable `0x56AC70`） | 对不上 | 要求 typed「结构化类型」，落位是 unsigned char[3][344] |
| 9 | `0xC28` | 52 | `0xc28`: `unsigned char[52]` m_aZoomRect | 允许保形字节数组：3×16B 矩形记录 + 4 个 0x01 标志字节（`tagRECT[3]` + 标志） | 一致 | 允许保形，落位为字节数组 |
| 10 | `0xC5C` | 496 | `0xc5c`: `UIPushButton[2]` m_aResultButton | **必须 typed**：UIPushButton[2]（2×248B） | 一致 | typed「UIPushButton[2]」已落 |
| 11 | `0xE4C` | 344 | `0xe4c`: `unsigned char[344]` m_btnConfirm | **必须 typed**：未注解 344B 类（vtable `0x56AC70`；类名见 §3.3 结论） | 对不上 | 要求 typed「结构化类型」，落位是 unsigned char[344] |
| 12 | `0xFA4` | 924 | `0xfa4`: `unsigned char[3][308]` m_aGauge | **必须 typed**：UIProgressBar[3]（**真值 308B = 0x134**，见 §4 第 1 条） | 对不上 | 要求 typed「UIProgressBar[3]」，落位是 unsigned char[3][308] |
| 13 | `0x1340` | 24 | `0x1340`: `gbVec3D[2]` m_aEffectPos | 允许保形字节数组：gbVec3D[2]（2×12B，浮点下标寻址） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 14 | `0x1358` | 1216 | `0x1358`: `UIFrameContainer[8]` m_aRemarkPanel | **必须 typed**：UIFrameContainer[8]（8×152B） | 一致 | typed「UIFrameContainer[8]」已落 |
| 15 | `0x1818` | 8 | `0x1818`: `int[2]` m_animConst | 允许保形字节数组：8B 文本缓冲（写入字符 '-' 与 '2'，见 #58 §2.13） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 16 | `0x1820` | 32 | `0x1820`: `int[8]` m_animState | 允许保形字节数组：标量区 32B（标志字节） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 17 | `0x1840` | 260 | `0x1840`: `unsigned char[244]` m_timeBar<br>`0x1934`: `tagRECT` m_rcCountdown | **必须 typed**：UIButton（**244B**，ctor `sub_43F7F0`，vtable `0x56AD64`）+ **16B `tagRECT`**（`left/top/right/bottom` @`0x1934`–`0x1944`；`push 0F4h`@L430004 → `call`@L430012；矩形写 L442647–442650） | 对不上 | 要求 typed「UIButton」，落位是 unsigned char[244] |
| 18 | `0x1944` | 192 | `0x1944`: `UITextArea` m_remarkText | **必须 typed**：UITextArea（192B） | 一致 | typed「UITextArea」已落 |
| 19 | `0x1A04` | 304 | `0x1a04`: `UIFrameContainer[2]` m_aRemarkFrame | 允许保形字节数组：两层外框（152B×2，第二个 0 命中 → 保形） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 20 | `0x1B34` | 8 | `0x1b34`: `unsigned char[8]` m_unk_0x1b34 | 允许保形字节数组：8B（0 命中、无构造） | 一致 | 允许保形，落位为字节数组 |
| 21 | `0x1B3C` | 8040 | `0x1b3c`: `unsigned char[5][1608]` m_aEntrySlots | **必须 typed**：5 槽记录（2×800B/槽，步长 `0x648`，元素 ctor `sub_401810`+`sub_5254C0`） | 对不上 | 要求 typed「结构化类型」，落位是 unsigned char[5][1608] |
| 22 | `0x3AA4` | 56 | `0x3aa4`: `unsigned char[8]` m_aSlotStateBytes<br>`0x3aac`: `int` m_nSlotInitialMode<br>`0x3ab0`: `unsigned char[5]` m_aSlotFlags<br>`0x3ab5`: `unsigned char[3]` m_unk_0x3ab5<br>`0x3ab8`: `int` m_nSlotMode<br>`0x3abc`: `unsigned char` m_unk_0x3ABC<br>`0x3abd`: `unsigned char` m_unk_0x3ABD<br>`0x3abe`: `unsigned char` m_unk_0x3ABE<br>`0x3abf`: `unsigned char` m_unk_0x3abf<br>`0x3ac0`: `int` m_unk_0x3AC0<br>`0x3ac4`: `int` m_unk_0x3AC4<br>`0x3ac8`: `int` m_unk_0x3AC8<br>`0x3acc`: `unsigned char[16]` m_unk_0x3acc | 允许保形字节数组：5 槽状态块 56B（结构见 §3.2，字段可 typed） | 一致 | 允许保形，落位给了结构化类型（更细） |
| 23 | `0x3ADC` | 84096 | `0x3adc`: `UIParticle[144]` m_aResultPar | **必须 typed**：UIParticle[36] × 4 池（36×584B/池） | 一致 | typed「结构化类型」已落 |
| 24 | `0x1835C` | 40 | `0x1835c`: `tagRECT[2]` m_aResultRects<br>`0x1837c`: `int[2]` m_unk_0x1837c | 允许保形字节数组：2 rect + 2 门控 + 宿主指针 40B | 一致 | 允许保形，落位给了结构化类型（更细） |
| 25 | `0x18384` | 2736 | `0x18384`: `UIRoleDialog[2]` m_dlgRole | **必须 typed**：UIRoleDialog[2]（1,368B，vtable `0x56E190`） | 一致 | typed「UIRoleDialog[2]」已落 |

### §2.1 对不上的行（类型层）

| 分区 | 落位 | 要求 | 差在哪 |
|---|---|---|---|
| `0x820`+1032 | `unsigned char[3][344]` m_aZoomButton | 结构化类型 | 344B 类（vtable `0x56AC70`）在注解库里没有任何类登记，类名挂 #97 K1；落位按 #99 §3.3「不造类」保留字节数组 |
| `0xE4C`+344 | `unsigned char[344]` m_btnConfirm | 结构化类型 | 同上（344B 类未登记，K1 挂账）——名字已说明是按钮，缺的只是类型 |
| `0xFA4`+924 | `unsigned char[3][308]` m_aGauge | UIProgressBar[3] | 308B 类的真值尺寸刚在 #59 E7 定为 308（注解 `UIProgressBar` 的 244 是把字段偏移当尺寸），且 E3 判「禁写 UIProgressBar」⇒ 落位改字节数组是正确的保守选择，类型等 K4 |
| `0x1840`+260 | `unsigned char[244]` m_timeBar、`tagRECT` m_rcCountdown | UIButton | 对象 244B（`push 0F4h`@L430004）本可 typed `UIButton`，但 `UIButton.json` 自身尺寸冲突未定（#83 已记为外部债）⇒ 落位暂用 `unsigned char[244]` |
| `0x1B3C`+8040 | `unsigned char[5][1608]` m_aEntrySlots | 结构化类型 | 每槽 2×800B 元素类未登记（#59 E8），落位把「5×（2×800B+8B 尾）」压成 `unsigned char[5][1608]`，等元素类落位后拆 `[5][2]` |

### §2.2 核对表有但没落的分区

| 分区 | 长度 | #99 要求 | 为什么没落成员 |
|---|---|---|---|
| `0x000` | 72 | 允许保形字节数组：基类 `UIListBox`（vtable 覆写 `0x5706CC`），不落成员 | 分区内没有成员（应为基类/洞/保形段） |

> 这 1 个分区是 `#99` 判「允许保形/基类」的段（本类只剩基类 `0x000` 72B，洞面已被 #84 铺满）；落位不写成员是**符合** #99 的，不算缺失。

### §2.3 核对表没有但落了的（越段新增）

**0 条**：每个落位成员的起点都落在 §1 的某个分区内，无一条越过 25 分区的边界（脚本对 39 个起点逐个求所属分区，必须恰好命中 1 个）。

## §3 53 员外来表逐员核对（卡面②）

### §3.0 先对一层：53 员表 × CCBUI 现注解（源头是否一致）

53 员表的「现名/现类型」是 `#50` 从 CCBUI 抄来的，这里回读 `CCBUI.json` 现版本逐条比：

| 偏移 | 表中名/类型 | CCBUI 现注解 | 判读 |
|---|---|---|---|
| `0xA30` | `fp` / `CCBUI_funcptr_t` | **不存在该偏移** | 这一条不是外借名，是本类自有旧名（`#99 §2` 已记 CCBUI 侧「—」） |

> 结论：53 员里 **52 条**能在 CCBUI 找到同偏移同名同型，**1 条**（`0xa30 fp`）CCBUI 侧根本没有 ⇒ 外来表实为「52 个外借名 + 1 个本类自有旧名」。这一条与落位无关，但说明卡面②的「与 CCBUI 同偏移是否一致」在源头就已经是 52/53。

口径：`已落位`=该偏移仍是成员起点；`被覆盖`=该偏移落在某落位成员跨度内部（说明旧成员若存在会与新成员重叠，两者互斥）。

| # | 偏移 | CCBUI 同偏移名 | CCBUI 类型 | 落位后 | 落位成员（含跨度） | 落位成员 asm 依据 | 判读 |
|---|---|---|---|---|---|---|---|
| 1 | `0x094` | `m_pRoleStatePanel` | `UIStatic *[4]` | 未落位（被 0x60 覆盖 +52） | `0x60`–`0x160` `char[256]` m_szEntryNameBuf | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] sub_5273D0 内 L444391–444398：lea edi,[esi+60h]+call _spr | 旧名与落位成员互斥 |
| 2 | `0x0A4` | `m_pRoleStateFace` | `UIStatic *[5]` | 未落位（被 0x60 覆盖 +68） | `0x60`–`0x160` `char[256]` m_szEntryNameBuf | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] sub_5273D0 内 L444391–444398：lea edi,[esi+60h]+call _spr | 旧名与落位成员互斥 |
| 3 | `0x0B8` | `m_pRoleStateFaceName` | `UIStatic *[5]` | 未落位（被 0x60 覆盖 +88） | `0x60`–`0x160` `char[256]` m_szEntryNameBuf | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] sub_5273D0 内 L444391–444398：lea edi,[esi+60h]+call _spr | 旧名与落位成员互斥 |
| 4 | `0x0CC` | `m_pRoleStateAttackInc` | `UIStatic *[11]` | 未落位（被 0x60 覆盖 +108） | `0x60`–`0x160` `char[256]` m_szEntryNameBuf | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] sub_5273D0 内 L444391–444398：lea edi,[esi+60h]+call _spr | 旧名与落位成员互斥 |
| 5 | `0x0F8` | `m_pRoleStateAttackDec` | `UIStatic *[11]` | 未落位（被 0x60 覆盖 +152） | `0x60`–`0x160` `char[256]` m_szEntryNameBuf | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] sub_5273D0 内 L444391–444398：lea edi,[esi+60h]+call _spr | 旧名与落位成员互斥 |
| 6 | `0x124` | `m_pRoleStateDefenceInc` | `UIStatic *[11]` | 未落位（被 0x60 覆盖 +196） | `0x60`–`0x160` `char[256]` m_szEntryNameBuf | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] sub_5273D0 内 L444391–444398：lea edi,[esi+60h]+call _spr | 旧名与落位成员互斥 |
| 7 | `0x150` | `m_pRoleStateDefenceDec` | `UIStatic *[11]` | 未落位（被 0x60 覆盖 +240） | `0x60`–`0x160` `char[256]` m_szEntryNameBuf | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] sub_5273D0 内 L444391–444398：lea edi,[esi+60h]+call _spr | 旧名与落位成员互斥 |
| 8 | `0x17C` | `m_pRoleStateLuckInc` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +28） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 9 | `0x1A8` | `m_pRoleStateLuckDec` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +72） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 10 | `0x1D4` | `m_pRoleStateSpeedInc` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +116） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 11 | `0x200` | `m_pRoleStateSpeedDec` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +160） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 12 | `0x22C` | `m_pRoleStateStable` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +204） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 13 | `0x258` | `m_pRoleStateBlank` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +248） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 14 | `0x284` | `m_pRoleStateForbid` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +292） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 15 | `0x2B0` | `m_pRoleStateSleep` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +336） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 16 | `0x2DC` | `m_pRoleStateChaos` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +380） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 17 | `0x308` | `m_pRoleStateMad` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +424） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 18 | `0x334` | `m_pRoleStateMirror` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +468） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 19 | `0x360` | `m_pRoleStateWall` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +512） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 20 | `0x38C` | `m_pRoleStateBound` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +556） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 21 | `0x3B8` | `m_pRoleStateHermit` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +600） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 22 | `0x3E4` | `m_pRoleStateImmunity` | `UIStatic *[11]` | 未落位（被 0x160 覆盖 +644） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 23 | `0x410` | `m_pWinPanel` | `UIStatic *` | 未落位（被 0x160 覆盖 +688） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 24 | `0x414` | `m_pLosePanel` | `UIStatic *` | 未落位（被 0x160 覆盖 +692） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 25 | `0x418` | `m_pRoleStateHP` | `UIProgressBar *[4]` | 未落位（被 0x160 覆盖 +696） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 26 | `0x428` | `m_pRoleStateGP` | `UIProgressBar *[4]` | 未落位（被 0x160 覆盖 +712） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 27 | `0x438` | `m_pRoleStateMP` | `UIProgressBar *[4]` | 未落位（被 0x160 覆盖 +728） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 28 | `0x448` | `m_pRoleStateSword` | `UIProgressBar *` | 未落位（被 0x160 覆盖 +744） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 29 | `0x44C` | `m_pTrickName` | `UIStaticCB *` | 未落位（被 0x160 覆盖 +748） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 30 | `0x450` | `m_pTrickName2` | `UIStaticCB *` | 未落位（被 0x160 覆盖 +752） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 31 | `0x454` | `m_pDialogBack` | `UIStatic *` | 未落位（被 0x160 覆盖 +756） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 32 | `0x458` | `m_pResultLevelup` | `UIStatic *` | 未落位（被 0x160 覆盖 +760） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 33 | `0x45C` | `m_pResultWindLvup` | `UIStatic *` | 未落位（被 0x160 覆盖 +764） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 34 | `0x460` | `m_pResultThunderLvup` | `UIStatic *` | 未落位（被 0x160 覆盖 +768） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 35 | `0x464` | `m_pResultWaterLvup` | `UIStatic *` | 未落位（被 0x160 覆盖 +772） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 36 | `0x468` | `m_pResultFireLvup` | `UIStatic *` | 未落位（被 0x160 覆盖 +776） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 37 | `0x46C` | `m_pResultEarthLvup` | `UIStatic *` | 未落位（被 0x160 覆盖 +780） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 38 | `0x470` | `m_pResultDoubleLvup` | `UIStatic *` | 未落位（被 0x160 覆盖 +784） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 39 | `0x474` | `m_pResultGetItem` | `UIStatic *` | 未落位（被 0x160 覆盖 +788） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 40 | `0x478` | `m_pMain` | `CCBControlWindow *` | 未落位（被 0x160 覆盖 +792） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 41 | `0x47C` | `m_pItemWindow` | `CCBItemWindow *` | 未落位（被 0x160 覆盖 +796） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 42 | `0x480` | `m_pParabolaWindow` | `CCBParabolaWindow *` | 未落位（被 0x160 覆盖 +800） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 43 | `0x484` | `m_pMagicWindow` | `CCBMagicWindow *` | 未落位（被 0x160 覆盖 +804） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 44 | `0x488` | `m_pSkillWindow` | `CCBSkillWindow *` | 未落位（被 0x160 覆盖 +808） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 45 | `0x48C` | `m_pAIWindow` | `CCBAIWindow *` | 未落位（被 0x160 覆盖 +812） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 46 | `0x490` | `m_pLineupWindow` | `CCBLineupWindow *` | 未落位（被 0x160 覆盖 +816） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 47 | `0x494` | `m_pProtectWindow` | `CCBProtectWindow *` | 未落位（被 0x160 覆盖 +820） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 48 | `0x498` | `m_pResultWindow` | `CCBResultWindow *[4]` | 未落位（被 0x160 覆盖 +824） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 49 | `0x4A8` | `m_pFiveNimbusWindow` | `CCBFiveNimbusWindow *` | 未落位（被 0x160 覆盖 +840） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 50 | `0x4AC` | `m_pCBSystem` | `CCBSystem *` | 未落位（被 0x160 覆盖 +844） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 51 | `0x4B0` | `m_pUtil` | `CUtil *` | 未落位（被 0x160 覆盖 +848） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 52 | `0x4B8` | `m_Task` | `tagUITask[19]` | 未落位（被 0x160 覆盖 +856） | `0x160`–`0x638` `UIPushButton[5]` m_aOpButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x160,0xF8,5)：push 0F8h@441531、call@441536；5×248（# | 旧名与落位成员互斥 |
| 53 | `0xA30` | `—` | `—` | 未落位（被 0x820 覆盖 +528） | `0x820`–`0xC28` `unsigned char[3][344]` m_aZoomButton | [#84 按 #56 §1 25 分区 / #59 E1–E8 / #99 §2 修正 / #101 身份] ??_L(0x820,0x158,3)：push 158h@441550、call@441553；sub_43 | 旧名与落位成员互斥 |

### §3.1 结论：0/53 落位，旧名与新物理布局互斥

1. **0 条外来员在落位表里保住了自己的偏移**——`#84` 按 `#56 §1` 的 25 分区重建 39 员，旧 53 员整表移出（spec 记为「全部位于 ctor 子对象内或被真布局覆盖」）。
2. **53 条的偏移落在落位成员的跨度内部**：这批旧名描述的「`UIStatic *[4]`/`UIProgressBar *[4]` 之类指针数组」与落位成员是**同一段内存的另一种解释**，不可能并存。按覆盖它的成员归组：

| 覆盖者（落位成员） | 吞掉的旧员数 | 旧员偏移区间 | 形态冲突 |
|---|---|---|---|
| `0x60` `char[256]` m_szEntryNameBuf（0x60→0x160） | 7 | `0x094`–`0x150` | 旧「UIStatic *[4]」vs 新「char[256]」 |
| `0x160` `UIPushButton[5]` m_aOpButton（0x160→0x638） | 45 | `0x17C`–`0x4B8` | 旧「UIStatic *[11]」vs 新「UIPushButton[5]」 |
| `0x820` `unsigned char[3][344]` m_aZoomButton（0x820→0xC28） | 1 | `0xA30`–`0xA30` | 旧「—」vs 新「unsigned char[3][344]」 |

3. **0 条落在洞面**：本类 0 条（`#84` 已把 99,428B 洞面全部铺满），故 §2.2「核对表有但没落」只剩基类 `0x000`。
4. 因此卡面②问的「注解里的名字与 CCBUI 同偏移是否一致」——**没有任何一条能比**：SkillUI 落位后这些偏移已无独立成员，名字层面的比较对象不存在。能比的是「旧名 ↔ 覆盖它的新成员」的语义是否相容，见 §5。

## §4 已证控件落位后是否仍能对上界面（卡面③）

| 控件 | 界面用途 | 落位成员 | 落位类型 | 证据 | 判定 |
|---|---|---|---|---|---|
| `0x160` | 五按钮（操作按钮队列） | `0x160` m_aOpButton | `UIPushButton[5]` | 等级 A | 对上（typed） |
| `0x658` | UIFrameContainer[3]（Doing 面板） | `0x658` m_aDoingPanel | `UIFrameContainer[3]` | 等级 A | 对上（typed） |
| `0x820` | 三放大镜按钮 | `0x820` m_aZoomButton | `unsigned char[3][344]` | 等级 A | 形状对上，类型为字节数组 |
| `0xC5C` | 两结果按钮 | `0xc5c` m_aResultButton | `UIPushButton[2]` | 等级 A | 对上（typed） |
| `0x1B3C` | 五槽条目区（2×800B/槽） | `0x1b3c` m_aEntrySlots | `unsigned char[5][1608]` | 等级 B+ | 形状对上，类型为字节数组 |

说明：五项都还是成员起点、跨度与 `#99 §3` 一致，**界面对应关系没有因为落位而丢失**；仍是字节数组的 2 项（`0x820`、`0x1B3C`）原因是 344B 类与 5 槽记录的类名未登记，与 §2.1 同一笔类型债；typed 的 3 项里 `0x160`/`0xC5C` 是 `UIPushButton[N]`（248B/个）、`0x658` 是 `UIFrameContainer[3]`（152B/个）。

## §5 只报不改名：名字与界面的矛盾、类型债、语义弱项（卡面④）

### §5.1 名字与界面用途可能不符（只报）

| 偏移 | 现名 | 界面事实 | 矛盾点 | 建议去向 |
|---|---|---|---|---|
| `0x820` | `m_aZoomButton` | 三放大镜按钮（`Do\Magnifier`/`Do\unMagnifier.tga`，344B 类、表 `0x56AC70`） | 名字说按钮、类型是 `unsigned char[3][344]`——**类型没跟上名字**（不是名字错） | 等 #97 K1 给 344B 类定名后改类型，名字可沿用 |
| `0xe4c` | `m_btnConfirm` | 确认按钮（`MUIDialog\Normal\Yes`；#59 E4：确认当前队列条目） | 同上：名字已说明是按钮，类型仍是 344B 字节数组 | 同上（K1） |
| `0x1b3c` | `m_aEntrySlots` | 五槽条目区，每槽 2×800B、步长 `0x648` | 名字是「五槽」，类型 `unsigned char[5][1608]` 把「每槽两个 800B 对象」压平 | 等 800B 元素类（#59 E8）落位后拆 `[5][2]` |
| `0x3adc` | `m_aResultPar` | 4 段各 36×584 粒子池 | 名字看不出「4 段」，类型 `UIParticle[144]` 正确 | 可不改；若要读得懂可加 note |
| `0x1840` | `m_timeBar` | 时间条（`Communal\TimeBarbk.tga`/`TimeBarFo.tga`），对象 244B + 16B 矩形 | 名字只覆盖对象，`m_rcCountdown` 单列—已分开，无矛盾 | 保持 |

### §5.2 语义仍弱 + 下一步取证通道

| 偏移/成员 | 弱在哪 | 下一步（扫哪个函数/哪条资产串/什么判据） |
|---|---|---|
| `0x638` | 32B 未知区（C 级，ctor 0 命中、无对象） | 扫 Update/OnMessage 对 [esi+638h] 的读写；若仍 0 命中则保持 m_unk |
| `0x1b34` | 8B 活数组（步长 [esi+ecx*8+1B34h]），形态未定 | 找循环上界与写入宽度，判 char[8] 还是 int[2] |
| `0x3ab5/0x3abf/0x3acc` | 状态块内 20B 未采（3+1+16） | 按 #59 E2 字段表逐字节核：先看 m_nSlotMode 分支里对 3AB5h–3AB7h 的写点 |
| `0x1837c` | 两 dword（复核未覆盖） | 看 1835C 结果布局里这两个字段被谁读，是否 tagRECT 的第二段 |
| `0x3aa4` | 状态块首 8B（busy/done[5]/gate） | 已 A-；若要正名，按 #58 §2 的 5 槽 busy/done 逐位核 |

## §6 断言（脚本内，任一不满足即非零退出）

1. `#99 §1` = 25 行，长度和 = 101,940 = `SkillUI.binary_size` 101940。
2. 落位成员 = 39 条，且每个成员起点**恰好**落在一个分区内（无跨界、无遗漏）。
3. `#99 §2` = 53 行，分档 A15 / B2 / 双向无义36。
4. 五个已证控件在落位表里都能找到成员（0 缺失）。
5. 每个落位成员都能算出名字与类型（无空值）。

## §7 边界与只读自证

- 本卡**只读**：不改 `data/annotations/**`、不跑 apply/export/check/loop/match，不改任何名字或类型；写面仅本文件与生成器。
- 只报不改名：§5.1 的「名字与类型不匹配」只登记去向（#97 K1/K4、#59 E8），不在本卡动注解。
- 不评价布局与尺寸：`#84` 的尺寸定谳不在本卡范围；本卡只引用 `binary_size` 与分区长度和做覆盖校验。
- 行号/指纹绑定本文件生成时的磁盘版本；若三方输入被并发卡改写，重跑生成器即可（表会自动跟随）。

