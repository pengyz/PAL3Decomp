# EquipUI 控件级核对表（39 段 · 落位后逐行核对用）

生成器：`docs/ui-inventory/2026-11-27-equipui-checklist-gen.py`（脚本自己写本文件，不靠 shell 重定向）。

## 这一版是什么（先看这段）

- **行 = oracle 39 段**（`docs/audit/2026-11-27-equipui-expectation-baseline.md` §4），这是落位卡的验收粒度；#43 的 48 段、#51 的 48 行、#54 rev2 的 48 行是同一批对象的更细投影（把 9 个页签与 3 个按钮拆成逐行、把 0x2C2B4 的 152+16 合并），**不是另一套段**。映射见 §5。
- **证据行号一律从 `original/PAL3.exe.asm` 回读**，不照抄上游：本次回读发现 #43 §1 与 #54 rev2 §3 都把 `0x294` 的构造点写成 `asm223682`，实际 `lea` 在 **L223665**（223682 是 `0x32C` 的 `lea`）——已在本表纠正，细节见 §5。
- 三处缺口按 #67 的结论落到行（G1 覆盖段 2 尾 40B + 段 3–13，共 12 行；G2=段 17；G3=段 31），共用层 13+1 件落到段 6–11 并标「本类不得命名」。

## §0 口径

**列定义**：段偏移（长度）｜期望类型或形态（含归属）｜期望可见行为｜关联资产串｜证据指针｜三处缺口｜核对方法。

**为什么 39 行而不是 48 行**：oracle 按「ctor 建链的对象级分段」切——9 个页签合成 1 行（段 9）、3 个按钮合成 1 行（段 34），同时把 `0x2C2B4` 的 152+16 拆成两行（段 21/22），而 #43 恰好相反（页签/按钮逐行、`0x2C2B4` 合并成 168B 行）。核对时按「**段偏移 + asm 行号**」为键，两套粒度可逐行对齐（§5 给映射算式）。

**等级**：本表不引入新证据等级，沿用 #43 的 A/A-/B+；`inferred` 用途在行为列首词标注。

## §1 39 段核对表

| # | 段偏移（长度） | 期望类型或形态（归属） | 期望可见行为 | 关联资产串 | 证据指针 | 三处缺口 | 核对方法 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `0x0000–0x0048`（72B） | 基类 UIListBox；**基类（非私有段）** | 无可见形态：基类对象（vtable 0x56E170 由子类覆写）；常显 | 无资产 | L223663 `call sub_43DCD0`（基类 ctor，写 UIListBox 表） | — | 读 L223663 `call sub_43DCD0`：核对基类子对象 72B、且 ctor 首调写的是 `UIListBox` 表（#63 C2） |
| 2 | `0x0048–0x0294`（588B） | 标量/缓冲区；**私有** | 窗口尺寸 + 物品图标/模型路径缓冲：`Item\%s%s.pol`/`.tga` 在此拼接（8 处 `lea e?,[esi+68h]`）；常显 | `Item\%s%s.pol`、`Item\%s%s.tga` | L223667 `mov dword ptr [esi+58h], 320h`；L223668 `... 258h`；L223669 起 `[esi+68h]…[esi+290h]` 头块标量写（L223669–L223680） | G1 | 读 L223667/L223668：`[esi+58h]=320h`、`[esi+5Ch]=258h` ⇒ 宽高不在 0x48/0x4C（#63 C5）；再核 `0x50` 起 256B 缓冲与 `0x68` 拼接点 |
| 3 | `0x0294–0x032C`（152B） | UIFrameContainer @294；**私有** | 无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显 | 无资产 | L223665 `lea     ecx, [esi+294h] ; void *` | G1 | 读 L223665…L223681：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 4 | `0x032C–0x03C4`（152B） | UIFrameContainer @32C；**私有** | 无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显 | 无资产 | L223682 `lea     ecx, [esi+32Ch] ; void *` | G1 | 读 L223682…L223684：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 5 | `0x03C4–0x045C`（152B） | UIFrameContainer @3C4；**私有** | 无界面用途证据（私有容器，仅 ctor/dtor 访问）；常显 | 无资产 | L223685 `lea     ecx, [esi+3C4h] ; void *` | G1 | 读 L223685…L223687：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 6 | `0x045C–0x04F4`（152B） | UIFrameContainer @45C；**共用层·StpBarL（块内 +0x000）** | 页签栏左端装饰条（共用层 StpBarL）；常显 | 无资产 | L223688 `lea     ecx, [esi+45Ch] ; void *` | G1 | 读 L223688…L223690：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 7 | `0x04F4–0x058C`（152B） | UIFrameContainer @4F4；**共用层·StpBarM（块内 +0x098）** | 页签栏中段装饰条（共用层 StpBarM）；常显 | 无资产 | L223691 `lea     ecx, [esi+4F4h] ; void *` | G1 | 读 L223691…L223693：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 8 | `0x058C–0x0624`（152B） | UIFrameContainer @58C；**共用层·StpBarR（块内 +0x130）** | 页签栏右端装饰条（共用层 StpBarR）；常显 | 无资产 | L223694 `lea     ecx, [esi+58Ch] ; void *` | G1 | 读 L223694…L223696：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 9 | `0x0624–0x123C`（3,096B） | UIButton ×9；**共用层（9 个页签，逐件偏移见 §3）** | 9 个页签按钮：State/Magic/Equip/Prop/Sword/JusticeBook/Battle_Array/System/Exit；Sword 受 `byte_DE5F92`、JusticeBook 受 `byte_DE5F93` 条件显示；常显（其余） | 无资产（换态图由 B4/B5 写） | L223697 `lea     ecx, [esi+624h] ; void *` | G1 | 读 L223697…L223699：`lea` → `call sub_43A770`；核对类型/尺寸是否与调用构造器一致 |
| 10 | `0x123C–0x12D4`（152B） | UIFrameContainer @123C；**共用层·Effect 窄元素（块内 +0xDE0）** | 窄页签元素：Effect（152B，非 344）；常显 | 无资产 | L223724 `lea     ecx, [esi+123Ch] ; void *` | G1 | 读 L223724…L223726：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 11 | `0x12D4–0x12E4`（16B） | 对齐间隙；**共用层·页签栏状态块（块内 +0xE78）** | 无可见形态：页签栏状态块（4 dword，A5 写）；常显 | 无资产 | L224421 `lea     edi, [esi+12D4h]`（A5 `sub_4993D0`，非本类 ctor） | G1 | 读 L224421（A5 `sub_4993D0`）：4 dword 页签栏状态；核对整块 `m_sharedTabBarBlock` 的块内 +0xE78，不得落成独立控件 |
| 12 | `0x12E4–0x137C`（152B） | UIFrameContainer @12E4；**私有** | 无证据（Update 触达 1 次；私有容器）；常显 | 无资产 | L223727 `lea     ecx, [esi+12E4h] ; void *` | G1 | 读 L223727…L223729：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 13 | `0x137C–0x1414`（152B） | UIFrameContainer @137C；**私有** | 无证据（Update 触达 1 次；私有容器）；常显 | 无资产 | L223730 `lea     ecx, [esi+137Ch] ; void *` | G1 | 读 L223730…L223732：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 14 | `0x1414–0x13814`（74,752B） | UIParticle ×128（A）；**私有** | 粒子池 A（128×584B）：InitParticleEffects/UpdateDisplay 起火花特效；常显 | `UI\GameMainUI\Par_Effect\spark.tga` | L223736 `lea     eax, [esi+1414h]` | — | 读 L223736：该偏移必须是本段起点；核对长度与元素尺寸 |
| 15 | `0x13814–0x25C14`（74,752B） | UIParticle ×128（B）；**私有** | 粒子池 B（128×584B）：仅 ctor/dtor 访问；常显 | 无资产 | L223744 `lea     ecx, [esi+13814h]` | — | 读 L223744：该偏移必须是本段起点；核对长度与元素尺寸 |
| 16 | `0x25C14–0x25CA0`（140B） | 对齐间隙；**私有** | 无可见形态：特效/渲染状态区（OnMessage 33 处、Render 5 处）；常显 | 无资产 | 无直接引用；下一对象 `L223749`（`lea     ecx, [esi+25CA0h]`）夹出区间 | — | 该段在 ctor 无写点：核对手段为「前后对象边界」+ census 洞读数，不得按控件命名 |
| 17 | `0x25CA0–0x261F8`（1,368B） | UIRoleDialog；**私有** | 3D 角色/物品预览对话框：NavigateSlots 换预览对象；常显 | 无资产 | L223749 `lea     ecx, [esi+25CA0h]` | G2 | 读 L223749…L223751：`lea` → `call sub_4A12F0`；核对类型/尺寸是否与调用构造器一致 |
| 18 | `0x261F8–0x2C184`（24,460B） | 记录 ×5（0x131C）；**私有** | 无可见形态：5×4,892B 记录块（OnMessage 5 处；字段语义未证）；常显 | 无资产 | L223755 `lea     edx, [esi+261F8h]` | — | 读 L223755：该偏移必须是本段起点；核对长度与元素尺寸 |
| 19 | `0x2C184–0x2C21C`（152B） | UIFrameContainer @2C184；**私有** | 无界面用途证据（私有容器）；常显 | 无资产 | L223760 `lea     ecx, [esi+2C184h] ; void *` | — | 读 L223760…L223762：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 20 | `0x2C21C–0x2C2B4`（152B） | UIFrameContainer @2C21C；**私有** | 无证据（OnMessage 1 次；私有容器）；常显 | 无资产 | L223763 `lea     ecx, [esi+2C21Ch] ; void *` | — | 读 L223763…L223765：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 21 | `0x2C2B4–0x2C34C`（152B） | UIFrameContainer @2C2B4；**私有** | 无证据（OnMessage 1 次；私有容器）；常显 | 无资产 | L223766 `lea     ecx, [esi+2C2B4h] ; void *` | — | 读 L223766…L223768：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 22 | `0x2C34C–0x2C35C`（16B） | 对齐间隙；**无构造/间隙** | 无可见形态：16B 对齐间隙（无构造）；常显 | 无资产 | 无直接引用；下一对象 `L223769`（`lea     ecx, [esi+2C35Ch] ; void *`）夹出区间 | — | 该段在 ctor 无写点：核对手段为「前后对象边界」+ census 洞读数，不得按控件命名 |
| 23 | `0x2C35C–0x2C3F4`（152B） | UIFrameContainer @2C35C；**私有** | 无界面用途证据（私有容器）；常显 | 无资产 | L223769 `lea     ecx, [esi+2C35Ch] ; void *` | — | 读 L223769…L223771：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 24 | `0x2C3F4–0x2C48C`（152B） | UIFrameContainer @2C3F4；**私有** | 无界面用途证据（私有容器）；常显 | 无资产 | L223772 `lea     ecx, [esi+2C3F4h] ; void *` | — | 读 L223772…L223774：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 25 | `0x2C48C–0x2CC9C`（2,064B） | UIButton ×6；**私有** | 无界面用途证据（6×344B 控件，ctor 未写 vtable、无方法访问）；常显 | 无资产 | L223778 `lea     eax, [esi+2C48Ch]` | — | 读 L223778：该偏移必须是本段起点；核对长度与元素尺寸 |
| 26 | `0x2CC9C–0x2D26C`（1,488B） | UIPushButton ×6；**私有** | 6 个按钮（UIPushButton 248B）；无本类方法访问 → 无界面用途证据；常显 | 无资产 | L223786 `lea     ecx, [esi+2CC9Ch]` | — | 读 L223786：该偏移必须是本段起点；核对长度与元素尺寸 |
| 27 | `0x2D26C–0x2D304`（152B） | UIFrameContainer @2D26C；**私有** | 无界面用途证据（私有容器）；常显 | 无资产 | L223791 `lea     ecx, [esi+2D26Ch] ; void *` | — | 读 L223791…L223793：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 28 | `0x2D304–0x2D358`（84B） | UIFlexBar（84B）；**私有** | 84B 控件（vtable 0x56ACFC）：注解记 UI3DCtrl(308B) 与 84B 不符 → 待裁（#63 C7 同族）；常显 | 无资产 | L223794 `lea     ecx, [esi+2D304h]` | — | 读 L223794…L223796：`lea` → `call sub_43D830`；核对类型/尺寸是否与调用构造器一致 |
| 29 | `0x2D358–0x2D3F0`（152B） | UIFrameContainer @2D358；**私有** | 无界面用途证据（私有容器）；常显 | 无资产 | L223797 `lea     ecx, [esi+2D358h] ; void *` | — | 读 L223797…L223799：`lea` → `call sub_4422E0`；核对类型/尺寸是否与调用构造器一致 |
| 30 | `0x2D3F0–0x2DB10`（1,824B） | UIFrameContainer ×12；**私有** | 12 个并列小框（UIFrameContainer 152B ×12）：无本类方法访问 → 用途待证；常显 | 无资产 | L223803 `lea     edx, [esi+2D3F0h]` | — | 读 L223803：该偏移必须是本段起点；核对长度与元素尺寸 |
| 31 | `0x2DB10–0x2F760`（7,248B） | cls_43dfc0 ×6（1208B）；**私有** | 6 个子对话框（1,208B，vtable 0x56AD40）：OnMessage 6 处开关/取值；常显 | 无资产 | L223808 `lea     ecx, [esi+2DB10h]` | G3 | 读 L223808…L223810：`lea` → `call sub_43DFC0`；核对类型/尺寸是否与调用构造器一致 |
| 32 | `0x2F760–0x2F864`（260B） | tagPlayerSet ×5（52B）；**私有** | 无可见形态：5×52B 记录（tagPlayerSet[5]）；无本类方法访问；常显 | 无资产 | L223829 `lea     eax, [esi+2F760h]` | — | 读 L223829：该偏移必须是本段起点；核对长度与元素尺寸 |
| 33 | `0x2F864–0x2F8C4`（96B） | 对齐间隙；**无构造/间隙** | 无构造：96B 未建（ctor 零写、方法零访问）；常显 | 无资产 | 无直接引用；下一对象 `L223834`（`lea     ecx, [esi+2F8C4h] ; void *`）夹出区间 | — | 该段在 ctor 无写点：核对手段为「前后对象边界」+ census 洞读数，不得按控件命名 |
| 34 | `0x2F8C4–0x2FCCC`（1,032B） | UIButton ×3；**私有** | 按钮/页签（344B ×3）：无本类方法访问 → 用途待证；常显 | 无资产 | L223834 `lea     ecx, [esi+2F8C4h] ; void *` | — | 读 L223834…L223836：`lea` → `call sub_43A770`；核对类型/尺寸是否与调用构造器一致 |
| 35 | `0x2FCCC–0x2FCD0`（4B） | 对齐间隙；**无构造/间隙** | 无可见形态：4B 哨兵/索引（`mov [esi+2FCCCh],-1`；OnMessage 3 处）；常显 | 无资产 | L223845 `mov     dword ptr [esi+2FCCCh], 0FFFFFFFFh` | — | 读 L223845：本段起点是**写点**而非构造（`mov     dword ptr [esi+2FCCCh], 0FFFFFFFFh`）；核对写入的值/边界，段本身无构造器 |
| 36 | `0x2FCD0–0x2FE04`（308B） | UI3DCtrl（308B）；**私有** | 进度/刻度条（308B，vtable 0x56AC20；注解记 UIProgressBar 244B 与实测 308B 冲突，见 #59 E7）；常显 | 无资产 | L223843 `lea     ecx, [esi+2FCD0h]` | — | 读 L223843…L223846：`lea` → `call sub_439030`；核对类型/尺寸是否与调用构造器一致 |
| 37 | `0x2FE04–0x386E4`（35,040B） | UIParticle ×60（A）；**私有** | 粒子池（60×584B）：HandleInput 34 处、ResetProgressList 5 处 → 输入命中反馈特效（用途 inferred）；常显 | 无资产 | L223850 `lea     ecx, [esi+2FE04h]` | — | 读 L223850：该偏移必须是本段起点；核对长度与元素尺寸 |
| 38 | `0x386E4–0x40FC4`（35,040B） | UIParticle ×60（B）；**私有** | 粒子池（60×584B）：Render 1 处；常显 | 无资产 | L223859 `lea     edx, [esi+386E4h]` | — | 读 L223859：该偏移必须是本段起点；核对长度与元素尺寸 |
| 39 | `0x40FC4–0x41014`（80B） | 尾部未用 80B；**无构造/间隙** | 无构造：80B 尾块（ctor 零写、方法零访问；census 末段洞）；常显 | 无资产 | ctor 无写点（末段，无后继对象可夹逼）；类尾 `0x41014` 由 `binary_size` 与 oracle §4 闭合式定 | — | 该段在 ctor 无写点：核对手段为「前后对象边界」+ census 洞读数，不得按控件命名 |

**求和**：39 行 Σ = **266,260B = 0x41014** = 类尾 `0x41014`；逐段首尾相接（生成器断言，0 处断点）。

### §1.1 缺口与共用层的行索引

- **G1（`0x26C–0x1414`，4,520B）**：段 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13（段 2 只算尾部 40B，`0x26C–0x294`）。
- **G2（`UIRoleDialog@0x25CA0`，1,368B）**：段 17。
- **G3（`6×cls_43dfc0@0x2DB10`，7,248B）**：段 31。
- **共用层（本类不得命名）**：段 6, 7, 8, 9, 10, 11，共 13+1 件（3 StpBar + 9 页签 + Effect + 页签栏状态），回落 §3。

## §2 三处缺口（按 #67 结论落到行）

### 2.1 G1：`0x26C–0x1414` 整段（4,520B，覆盖段 2 尾 40B + 段 3–13）

- **为什么当初漏**：注解在 `0x178 m_EquipData st_Manager`（244B，`0x178+244=0x26C`）之后直接跳到 `0x1414 m_par`，把 ctor 后半段整段跳过。
- **应当落成（#67 §4.3 的落法）**：`m_unk_0x26C`（40B）+ 5×152 私有容器（760B）+ `m_sharedTabBarBlock`（3,720B）= **4,520B**，闭合。若实施卡坚持要 588B 的 `m_header` 一行（方案 B），必须把 `0x48/0x4C/0x50/0x150…0x178` 等 7+ 个已声明成员搬进 inline struct，代价见 #67 §4；本表只给核对口径，不替实施卡做这个取舍。
- **核对要点**：`0x58`/`0x5C` 必须写 `320h`/`258h`（800×600），注解 `bkWndX/Y@0x48/0x4C` 无写点（#63 C5）；`0x12D4` 的 16B 属共用层状态块，不是独立控件。

### 2.2 G2：`UIRoleDialog@0x25CA0`（1,368B，段 17）

- **尺寸三条独立证据**：① ctor `sub_4A12F0` 最高写 `mov [esi+550h], al`（L236332）；② EquipUI 内实例步长 `0x261F8−0x25CA0=0x558`；③ SkillUI 用同一 ctor 两实例 `0x188DC−0x18384=0x558`。
- **核对要点**：注解该区是洞（`0x25C14–0x261F8` 1,508B 洞 = 140B 特效状态 + 1,368B 本对象），落位后洞应只剩 140B（段 16）。

### 2.3 G3：`6×cls_43dfc0@0x2DB10`（7,248B，段 31）

- **元素尺寸两点证据**：① ctor `sub_43DFC0` 最高写 `mov [esi+4B4h], edi`（L97019，dword ⇒ 到 0x4B8=1,208）；② 六次调用步长 `0x4B8`（L223808/223811/223814/223817/223820/223823），末实例 `0x2F2A8+0x4B8=0x2F760`。
- **类名未证**：ctor 写 vtable `0x56AD40`（8 槽），与 `UIListBox`(0x56AD20,7 槽)、`UIButton`(0x56AD64) 都不同表；`pal3_names` 把 `0x0043DFC0` 记作 `UIListBox::UpdateKeyCtrl`，与 ctor 形态（无参、先调基类再写表）矛盾 ⇒ 只作线索。
- **落位形态（不上编造名）**：`m_dialogs[6]` + 类型「未归属具名类（vtable 0x56AD40，1,208B）」；实施前须先为该表建条目定名（另开归属卡）。**禁 `void*`、禁 `unsigned char[7248]`**。

## §3 共用构建层（本类不得命名，段 6–11）

**判据（#63 C8 换掉旧判据后）**：① 这些偏移由 A5 `sub_4993D0` 写，A5 不是本类方法；② A5 由 wrapper `sub_49F2E0` 以宿主为 this 调用（asm L240613/L240615）；③ 同一套控件在三个宿主偏移各异（MainPropUI `0x348/0x3E0/0x478`、EquipUI `0x45C/0x4F4/0x58C`、LineupUI `0x2A0/0x338/0x3D0`）⇒ 同一控件的三份实例，不能落成任一类私有成员。

| 段 | 偏移 | 长度 | 共用件 | 块内偏移 | 换态资产（B5 `sub_4998E0`） |
| ---: | --- | ---: | --- | --- | --- |
| 6 | `0x045C` | 152B | StpBarL | +0x000 | —（装饰条/状态块） |
| 7 | `0x04F4` | 152B | StpBarM | +0x098 | —（装饰条/状态块） |
| 8 | `0x058C` | 152B | StpBarR | +0x130 | —（装饰条/状态块） |
| 9 | `0x0624` | 344B | State 页签 | +0x1C8 | `UnState`（B6） |
| 9 | `0x077C` | 344B | Magic 页签 | +0x320 | `UnMagic`（B3） |
| 9 | `0x08D4` | 344B | Equip 页签 | +0x478 | `UnEquip`（B4） |
| 9 | `0x0A2C` | 344B | Prop 页签（身份页） | +0x5D0 | `UnProp`（B5） |
| 9 | `0x0B84` | 344B | Sword 页签 | +0x728 | `NoSword.tga`/`UnSword.tga`（B1/B7） |
| 9 | `0x0CDC` | 344B | JusticeBook 页签 | +0x880 | `NoJusticeBook.tga`/`UnJusticeBook.tga`（B1） |
| 9 | `0x0E34` | 344B | Battle_Array 页签 | +0x9D8 | `UnBattle_Array`（B2） |
| 9 | `0x0F8C` | 344B | System 页签 | +0xB30 | `UnSystem`（B8） |
| 9 | `0x10E4` | 344B | Exit 页签 | +0xC88 | —（装饰条/状态块） |
| 10 | `0x123C` | 152B | Effect 窄元素 | +0xDE0 | —（装饰条/状态块） |
| 11 | `0x12D4` | 16B | 页签栏状态块 | +0xE78 | —（装饰条/状态块） |

**落位建议**：整块 `m_sharedTabBarBlock`（`0x45C`–`0x12E4`，3,720B），与 #61 对 MainPropUI 的处理同形；块内逐件偏移如上表。**不得**在 EquipUI 里另起 `stp_*` 名字。

## §4 撞名检查

- 本表拟用名集合（取自 #43 §6 候选，22 个）与 #47 中**其他三类**（PropUI/MainPropUI/LineupUI）的候选名交集：**0 条**（0 命中）
- 说明：初次比对把 #47 里 **EquipUI 自己的 7 行**也算进来（`m_iconPathBuf`/`m_effState`/`m_roleDlg`/`m_roleEquipData`/`m_dialogs`/`m_tabBarState`/`m_progress`），那 7 条本就源自 #43 §6，属同源重名不是撞名；按「本类行不算」重算后为 0。
- **词根维度**（#47 R-D：1,368B `RoleDialog`、308B `Gauge`、128×584B `ParticlePool` 三个词根固定）：#43 §6 的 `m_roleDlg` 是 `RoleDialog` 缩写形 ⇒ 落位用全词根 `m_equipRoleDialog`；段 36（308B）用 `m_equipGauge`；两池用 `m_equipParticlePoolA/B` **不合法**（R-C 禁 A/B 位置占位）⇒ 语义未证前用 `m_unk_0x1414`/`m_unk_0x13814`。
- **前缀维度**（#47 R-A）：本类私有成员一律 `m_equip*`；共用层（段 6–11）不得带前缀（R-B）。
- 类型名层面：本表出现的 `UIFrameContainer`/UIButton/UIPushButton/UIParticle/UI3DCtrl/UIRoleDialog/UIFlexBar 都是既有类型，**不新造类名**；G3 的 1,208B 类名未证，按 §2.3 用「未归属具名类（vtable 0x56AD40）」占位，不写 `cls_43dfc0` 当最终名。
- 共用层按 #47 **R-B**：只允许一套 `stp_*`，且在共用层文档命名，不在本表起名。

## §5 与上游在案数字的对账

| 口径 | 行数 / 段数 | 求和 | 与本表关系 |
| --- | ---: | ---: | --- |
| oracle（本表基准） | 39 段 | 266,260 | 本表逐行同源 |
| #43 ctor 分区 | 48 段 | 266,260 | 把段 9 拆 9 行、段 34 拆 3 行、段 21/22 的 152+16 拆开 ⇒ 39+8+2−1=48 |
| #51 执行清单 | 48 行 | 266,260 | 同 #43 粒度（字段级更细） |
| #54 rev2 §3 | 48 行 | 266,260 | 同 #43 粒度；**有 2 处行号需纠正**（见下） |

**行号纠正（本表回读 asm 后发现两处）**：#43 §1 第 3 行与 #54 rev2 §3 段 3 都把 `0x294` 的构造点写成 `asm223682`，实际 `lea ecx,[esi+294h]` 在 **L223665**（`L223682` 是 `0x32C` 的 `lea`）；#43 第 2 行给 `223669–223681`，起头短了 2 行（真值从 L223667 `[esi+58h]=320h` 开始，`call sub_4422E0` 在 L223681 收尾）。机制是 ctor 里 `lea` 与 `call` 之间还夹着 `mov byte ptr [esp+..], n` 之类的写，容易把「下一个对象的 lea」当成「本对象的构造点」。**本表 39 行的证据行号全部由脚本在 ctor 体 L223644–223890 内按 `[esi+偏移h]` 正则回读**，不照抄上游；#67 §4.3 的 L223665 是对的。


## §6 自检（生成时实跑）

| 断言 | 期望 | 实跑 |
| --- | --- | --- |
| 行数 | 39 | 39 |
| 求和 | 266,260 | 266,260 |
| 末段止点 | 0x41014 | 0x41014 |
| 逐段首尾相接 | 0 断点 | 0 断点（循环内断言） |
| 共用层行 | 6,7,8,9,10,11 | 6,7,8,9,10,11 |
| 缺口行 G2/G3 | 17 / 31 | [17] / [31] |
| 证据行存在且非空 | 全部 | 全部（逐行校验） |
| 空列 | 0 | 0 |
| 与 #47 撞名 | 0 | 0 |
| 正文固定行号回指 | 7 条 | 7 条命中（逐条校验指令片段） |
| 两次生成一致 | 逐字节相同 | 相同（`cmp` 实跑，DETERMINISTIC） |

## §7 复现与只读自证

```bash
cd /home/peng/workspace/PAL3Decomp
python3 docs/ui-inventory/2026-11-27-equipui-checklist-gen.py   # 直接写报告，不靠 shell 重定向
grep -c '^| [0-9]' docs/ui-inventory/2026-11-27-equipui-checklist.md   # -> 39
```

**只读自证（生成时实跑 `git status` 并照抄）**：

```
(pal3/src asm/pal3 无输出)
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
?? docs/ui-inventory/

未运行 pipeline/cli.py 任何子命令。
```

上述 `data/annotations/structs` 的改动来自并发卡（#61 MainPropUI / #52 PropUI 等），**本卡未写任何注解文件**；各文件 mtime 均已核早于本卡开工（06:03）：

| 文件 | mtime |
| --- | --- |
| `MainPropUI.json` | 2026-11-27 05:42:25 |
| `PropUI.json` | 2026-11-27 04:02:18 |
| `SaleUI.json` | 2026-11-27 03:21:55 |
| `UIGameFrm.json` | 2026-11-27 02:18:13 |
| `UITitle_JDHY.json` | 2026-11-27 00:21:56 |

