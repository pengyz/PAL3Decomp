# MainPropUI ctor 分区与界面语义映射（#40）

> 只读取证：不写注解、不改生成树、不跑管线。**非命名裁决**——本文只回答「这一段在界面上是什么、属于哪一层」，命名决定权在 R7 落位卡与 check 门禁。
> 不引用 #39 oracle：本卡所有数字由 `original/PAL3.exe.asm` 与 `data/annotations/structs/MainPropUI.json` 直接得出；共用层判定引用的是已验收的本卡 #38 报告。

## 0. 口径与证据分级

**0.1 统计口径**

- 分区依据 = ctor `sub_4909F0`（asm 212569–212831）的建链：每个 `lea e(reg),[esi+OFFh]` + 紧随的构造 `call`（或 `??_L` 数组）起一段，段尾 = 下一构造点；ctor 未覆盖的字节单列为「未建块」。
- 尺寸：嵌套 ctor 的 `body max [esi+disp]` / 注解 `binary_size`；数组取 `??_L` 的 `push <count>`、`push <elemSize>` 立即数。
- 访问计数：该类 methods 体内 `[esi+disp]`（`esi`=this）落进该段的次数，仅 esi 口径；`[reg+esi+disp]`（索引寻址）与 `imul` 后取址不计（见 G5）。
- 共用层判定引自 #38 `docs/ui-inventory/2026-11-27-communal-build-ownership.md` §2/§3：本类页签栏 = A4（建栏 `sub_491630`）+ B4（刷态 `sub_491B40`）。

**0.2 证据分级**

| 级别 | 含义 | 本文用法 |
|---|---|---|
| `code` | 反汇编/立即数直接给出 | 偏移、尺寸、数量、构造行号 |
| `string` | 资产串字面量 | 控件身份（页签/标题/图标） |
| `name` | 注解/pal3_names 的名字 | 只作线索，不作归属证据 |
| `inferred` | 由形态推用途 | 均写依据与下一步 |

**0.3 形态与用途分栏**：形态列只写能从指令读出的事实；用途列是推断。已标 `inferred` 的结论不得在后续引用里升级为事实。

## 1. 建链：37 段连续闭合 = 219,984 = 0x35B50

ctor `sub_4909F0` 首行 `call sub_43DCD0`(asm 212594，写基类 vtable `0x56AD20`)；`mov dword ptr [esi], offset off_56D618`(asm 212813) 写本类表；最后一段 `sub_439030`(308B)@0x35A1C 止 **0x35B50**。`push 35B50h` 全库唯一（asm 240512）。

| # | 起点–终点 | 长度 | 构造点 asm | 构造器 | 形态（code） | 用途（inferred/—） |
|---|---|---|---|---|---|---|
| 1 | 0x00000–0x00048 | 72 | — | 基类 `sub_43DCD0`@212594 | 基类子对象（vptr + 基类字段） | — |
| 2 | 0x00048–0x00168 | 288 | — | 内联写（窗口矩形 + 串缓冲区） | `tagRECT` 4 dword @0x48；0x58–0x158 两个 256B 串区；0x158–0x168 尾标量 | 窗口矩形与文本缓冲（`Update` 13 / `OnMessage` 24 / `DisplayCaption` 4 / `ShowSubPanels` 2） |
| 3 | 0x00168–0x00180 | 24 | 212596–212604 | 内联字节/双字写 | 6 个标志字节 + 1 dword | 选中/页面标志（`OnMessage` 26 / `HandleKeyInput` 7 / ctor 11） |
| 4 | 0x00180–0x00218 | 152 | 212595 | `sub_4422E0` | 152B `UIFrameContainer` 族 | 顶部信息框（`DisplayCaption` 2） |
| 5 | 0x00218–0x002b0 | 152 | 212606 | `sub_4422E0` | 同上 | 顶部信息框（`DisplayCaption` 2） |
| 6 | 0x002b0–0x00348 | 152 | 212609 | `sub_4422E0` | 同上 | 顶部信息框（`ShowSubPanels` 2 / `DisplayCaption` 2） |
| 7 | 0x00348–0x003e0 | 152 | 212612 | `sub_4422E0` | 同上 | **共用层：页签栏左条 `StpBarL.tga`** |
| 8 | 0x003e0–0x00478 | 152 | 212615 | `sub_4422E0` | 同上 | **共用层：页签栏中条 `StpBarM.tga`** |
| 9 | 0x00478–0x00510 | 152 | 212618 | `sub_4422E0` | 同上 | **共用层：页签栏右条 `StpBarR.tga`** |
| 10 | 0x00510–0x01128 | 3,096 | 212621/624/627/630/633/636/639/642/645（9 处，`0x510…0xFD0`，步长 344） | `sub_43A770` ×9 | 344B `UIButton` 族 ×9 | **共用层：9 个页签按钮**（State/Magic/Equip/Prop/Sword/JusticeBook/Battle_Array/System/Exit） |
| 11 | 0x01128–0x011c0 | 152 | 212648 | `sub_4422E0` | 152B `UIStatic` 族（A4 用 `dword ptr [edx+10h]` CreateFromTemplate 复用它） | **共用层：第 10 个页签（Effect）**；注解 `stp_Effect` 亦记 `UIStatic` ⇒ 两个来源一致 |
| 12 | 0x011c0–0x011d0 | 16 | ctor 未建 | A4 建栏写（`mov [esi+25B34h]`/`[esi+11C4h]` 等，asm 213439–213450） | 4 个页签栏状态 dword | 页签栏状态块（#38 A4 记 `0x11C0`） |
| 13 | 0x011d0–0x01268 | 152 | 212651 | `sub_4422E0` | 152B 容器 | 无界面用途证据（`Update` 1） |
| 14 | 0x01268–0x01300 | 152 | 212654 | `sub_4422E0` | 152B 容器 | 无界面用途证据（`Update` 1） |
| 15 | 0x01300–0x13700 | 74,752 | 212660 | `??_L` `sub_4B4690`，`push 248h`/`push 80h` | 128×584B（=74,752）`UIParticle` 族 | 粒子/按钮特效池 A；本类方法零驱动（G3） |
| 16 | 0x13700–0x25b8c | 74,892 | 212668 | `??_L` 同上 | 128×584B + 尾 140B | 粒子/按钮特效池 B（`Render` 5 / `OnMessage` 32 ⇒ 本类动画驱动） |
| 17 | 0x25b8c–0x31e88 | 49,916 | 212676 | `??_L` `sub_490E90`，`5`/`0x26FC` | 5×10,108B（=50,540，实占 49,916 ⇒ 首元素含 624B 前置？见 §2.2） | 5 个页面记录（`ShowSubPanels` 14） |
| 18 | 0x31e88–0x32180 | 760 | 212681/684/687/690/693 | `sub_4422E0` ×5 | 5×152B 容器 | 无界面用途证据（仅 ctor） |
| 19 | 0x32180–0x32190 | 16 | ctor 未建 | 来源未定（G7） | — | 未建块 |
| 20 | 0x32190–0x33234 | 4,260 | 212696 | 内联 5 次循环（stride 0x354=852） | 5 条 852B 记录：3 dword 头 + 4 串（+6/+0x200/+0x21E/+0x252）+ 12 dword | 槽记录（4 个字符串/条）；用途 inferred（G2） |
| 21 | 0x33234–0x3378c | 1,368 | 212739 | `sub_4A12F0` | `UIRoleDialog` 1,368B（vtable `0x56E190`） | 角色对话框（`HandleKeyInput` 1） |
| 22 | 0x3378c–0x33e44 | 1,720 | 212744 | `??_L` `5`/`0x158` | 5×344B | 无界面用途证据（仅 ctor/dtor） |
| 23 | 0x33e44–0x341d4 | 912 | 212749/752/755/758/761/764 | `sub_4422E0` ×6 | 6×152B 容器 | 无界面用途证据（仅 ctor） |
| 24 | 0x341d4–0x341e4 | 16 | ctor 未建 | 来源未定（G7） | — | 未建块 |
| 25 | 0x341e4–0x3489c | 1,720 | 212770 | `??_L` `5`/`0x158` | 5×344B | 无界面用途证据（`DisplayCaption` 经索引寻址触达，G5） |
| 26 | 0x3489c–0x348a0 | 4 | 212772–212775 | ctor 写 dword（`[esi+3489Ch]=-1`） | 1 dword | 计量控件初值 |
| 27 | 0x348a0–0x348f4 | 84 | 212776 | `sub_43D830` | 84B 控件（vtable `0x56ACFC`） | 计量/进度类小控件（inferred） |
| 28 | 0x348f4–0x3498c | 152 | 212780 | `sub_4422E0` | 152B 容器 | 无界面用途证据（仅 ctor） |
| 29 | 0x3498c–0x350ac | 1,824 | 212786 | `??_L` `12`/`0x98` | 12×152B | 无界面用途证据（仅 ctor） |
| 30 | 0x350ac–0x35144 | 152 | 212791 | `sub_4422E0` | 152B 容器 | 无界面用途证据（仅 ctor） |
| 31 | 0x35144–0x355fc | 1,208 | 212794 | `sub_43DFC0` | 1,208B 列表控件 | 条目列表（`OnMessage` 8） |
| 32 | 0x355fc–0x35610 | 20 | 212795–212796 | ctor 写 `[esi+355FCh]=-1`（`edi/0FFFFFFFFh`）；余 16B 未建 | 1 dword(-1) + 未建 16B | 列表控件索引初值 |
| 33 | 0x35610–0x35768 | 344 | 212797 | `sub_43A770` | 344B | 无界面用途证据（仅 ctor/dtor） |
| 34 | 0x35768–0x358c0 | 344 | 212801 | `sub_43A770` | 344B | 同上 |
| 35 | 0x358c0–0x35a18 | 344 | 212804 | `sub_43A770` | 344B | 同上 |
| 36 | 0x35a18–0x35a1c | 4 | 212806 | ctor 写 `[esi+35A18h]=-1` | 1 dword（-1） | 刻度控件索引初值 |
| 37 | 0x35a1c–0x35b50 | 308 | 212807 | `sub_439030` | 308B 控件（vtable `0x56AC20`） | 数值/刻度控件（`OnMessage` 15） |

**闭合校验**：37 行长度求和 = **219,984 = 0x35B50**（脚本 §6-②）；末段 `0x35A1C+308=0x35B50` 精确。

## 2. 每段界面形态与证据

### 2.1 已闭环形态（string 或 code 直证）

- **页签栏（段 7–12）= 共用构建层**：`sub_491630`（#38 A4）依次 `lea edi,[esi+348h]`(213339)/`[esi+3E0h]`(213359)/`[esi+478h]`(213373) 贴 `StpBarL/M/R.tga`，`lea edi,[esi+11C0h]`(213391) 写状态块，再 `lea ecx,[esi+510h]`(213402)…`lea ebx,[esi+1128h]`(213440) 共 10 个页签（`0x510 State / 0x668 Magic / 0x7C0 Equip / 0x918 Prop / 0xA70 Sword / 0xBC8 JusticeBook / 0xD20 Battle_Array / 0xE78 System / 0xFD0 Exit / 0x1128 Effect`），每个页签用 `push 0A1h`(id=161) + `dword ptr [edx+10h]`(CreateFromTemplate) + `ds:off_56C5xx` 页签名贴图。⇒ **这 13 个控件不是本类私有成员**，落位时只能记「页签栏实例（共用构建层）」。
- **页签可用态 = `ShowPage`（`sub_491B40`，#38 B4）**：asm 213687 `…\StpCtl\NoSword.tga`、213708 `…\NoJusticeBook.tga`、213720 `…\StpCtl\UnEquip.tga` ⇒ 本面板的身份页签是 **Equip**（落点 `+0x7C0`，与页签 `0x7C0` 同位，见 §2.2）。
- **子分页标题（段 6 附近）**：`ShowSubPanels`（`sub_492BB0`）asm 215104 `wq_word.tga`、215120 `Equip_word.tga`、215136 `tb_word.tga`、215152 `jb_word.tga`、215168 `Adorn_word.tga` ⇒ 5 个子分页标题图（武器/装备/宝物/鉴定簿/饰品），并各自显隐对应子面板。
- **条目图标**：`OnMessage` asm 222153 `Item\%s\%s.pol`、222921 `Item\%s\%s.tga` ⇒ 条目 3D/2D 图标加载。
- **段 21 角色对话框**：`sub_4A12F0` 写 vtable `0x56E190`，与 `UIRoleDialog`(1,368B) 一致；`HandleKeyInput` 命中 1 次。

### 2.2 两处需要拆开的形状（code）

- **段 10/11 混排**：9 个页签是 344B（`sub_43A770`），第 10 个（Effect，`0x1128`）是 **152B**（`sub_4422E0`，`UIStatic` 族），A4 用同一个 `[edx+10h]` 模板接口复用它。落位时不能把 10 个页签写成同型数组。
- **段 17 的 5×10,108B 记录**：`0x26FC`=9,980B/元素，5×9,980=49,900B，但段长 49,916B（多 16B）；`0x25B8C+5×0x26FC=0x31E84`，与下一构造点 `0x31E88` 差 4B ⇒ 首尾各有一小段额外字节，需在落位时逐元素核对（G7）。
- **段 2 的 288B**：`0x48` 起是窗口矩形（4 dword），随后两段 256B 串缓冲（按 `OnMessage` 的逐字节 `[esi+...]` 访问分布推断），`0x48+16=0x58`，两串占 `0x58–0x158`，尾 16B（`0x158–0x168`）为标量。

### 2.3 无界面用途证据的段（只写形态，不猜用途）

段 13/14、18、22、23、25、28、29、30、33、34、35 —— 在 6 个主要方法里零命中，只有 ctor（及 dtor）触碰。

- 结论只能到「被构造、被析构、无本类方法驱动」。
- 下一步取证入口：①查这些子对象 vtable 的 `DATA XREF`（`off_56ADD0`/`off_56AC70` 等）；②在 `CUtil`/`RoleStatePanel`/`UISceneFrm` 里找 `mov ecx,offset dword_DB…` 的槽位使用；③对 152B 容器搜 `SetTexture`/`SetRect` 且 this 不在 esi 的调用点。

### 2.4 与注解的错位（name 级，不作证据）

| 注解成员 | 注解类型@偏移 | ctor 实测 | 差异 |
|---|---|---|---|
| `stp_BarL/M/R` | `UIStatic`/`UIFlexBar`/`UIStatic` @0x798/0x838/0x88c | 0x348/0x3E0/0x478（各 152B） | 偏移整体错位 |
| `stp_State…stp_Exit` | `UIButton` @0x92c…0x1294（9 个） | 0x510…0xFD0（9×344） | 偏移错位；数量一致 |
| `stp_Effect` | `UIStatic` @0x13ec | 0x1128（152B） | 偏移错位；**类型与 ctor 一致** |
| `m_btnPar`/`m_btnPar2` | `UIParticle[16][7]` @0x1b44/0x11e44 | 0x1300/0x13700，各 128×584 | 数量 112 vs 128，stride 也不符 |
| `m_Role` | `p_RoleState[5]` @0x22728 | 0x25B8C，5×0x26FC | 偏移与元素尺寸均不符 |
| `m_Dlg` | `MUIDialog` @0x221c0 | 0x33234 的 1,368B `UIRoleDialog` | 类型家族冲突（1,288 vs 1,368） |

## 3. 共用构建层 vs 本类私有（两栏清单）

### 3.1 只能归共用构建层（不得命名成私有成员）

| 段 | 偏移/长度 | 依据 |
|---|---|---|
| 页签栏 3 根条 | 0x348/0x3E0/0x478，各 152B | `sub_491630` 贴 `StpBarL/M/R.tga` |
| 9 个页签按钮 | 0x510…0xFD0，各 344B | 同上，9 条页签名 |
| 第 10 个页签（Effect） | 0x1128，152B | 同上；类型 `UIStatic` 与注解一致 |
| 页签栏状态 | 0x11C0–0x11D0（16B） | A4 建栏直写（asm 213436–213450） |
| 页签可用态 | 无自有存储（改上述控件） | `sub_491B40`（#38 B4） |

### 3.2 可归本类私有（有形态证据，命名权在落位卡）

段 4–6（3×152 顶部框）、段 13/14（2×152）、段 15/16（128×584 粒子池 ×2）、段 17（5×10,108B 页面记录）、段 20（5×852 槽记录）、段 21（1,368B 角色对话框）、段 27（84B 计量控件）、段 31（1,208B 列表）、段 37（308B 刻度控件）。

## 4. 命名候选清单（只作选项，不裁决）

| 段 | 候选 A（形态直译） | 候选 B（用途直译） | 依据 | 风险 |
|---|---|---|---|---|
| 4–6 | `m_topFrames[3]` | `m_captionFrames[3]` | 3×152、`DisplayCaption` | B 属推断 |
| 7–12 | *(共用层，不建议命名)* | — | `StpCtl` 资产与 10 页签 | 命名即私有化 |
| 13/14 | `m_frame152_a/b` | — | 仅 ctor | 无用途证据 |
| 15/16 | `m_particlePoolA/B` | `m_btnFxParticles[128]` | 128×584、`sub_4B4690` | 「按钮特效」属推断 |
| 17 | `m_pageRecords[5]` | `m_subPageData[5]` | 5×9,980、`ShowSubPanels` | 元素内部未拆 |
| 20 | `m_slotRecords[5]` | `m_entrySlots[5]` | 5×852、4 串 | 用途未证 |
| 21 | `m_roleDialog` | `m_rolePreviewDlg` | `sub_4A12F0`、1,368B | 用途未证 |
| 27 | `m_gaugeCtrl` | `m_progressBar` | 84B、`0x56ACFC` | 形态未拆 |
| 31 | `m_itemList` | `m_entryListBox` | 1,208B、`OnMessage` 8 | 与 17 段职责待定 |
| 37 | `m_scaleCtrl` | `m_valueScale` | 308B、`OnMessage` 15 | 同上 |

## 5. 缺口

- **G1 页签栏偏移整体错位**：注解 `stp_*` 在 0x798–0x13EC，ctor 实测 0x348–0x1128。落位须以 ctor 为准；错位来源待查（`git log -p data/annotations/structs/MainPropUI.json`）。
- **G2 两个方法越界（跨宿主）**：`call sub_487650` 全库唯一 @asm 208152（位于 `sub_48D5D0` 内 = #38 的 A3 wrapper，`this` 是 `[2AFBC]` 的 353,840B 对象）；`sub_489ED0` 的 `max [esi+disp]=0x3C514`(247,060) > 0x35B50。⇒ 注解把 `CreateCoverTemplate@0x487650`、`InitNPCs@0x489ED0` 记为本类方法不成立，本卡不改归属，仅记录。
- **G3 段 15 粒子池零驱动**：建了 128×584B 但本类方法一次不碰（唯一触碰者是 G2 的外部方法）。是「初始化、由别处驱动」还是「形状误判」需查 `sub_4B4DC0` 的调用方。
- **G4 `UnEquip` 落点**：`sub_491B40` 把 UnEquip 贴到 `+0x7C0`，与 A4 的 Equip 页签 `0x7C0` 同位 ⇒ 「身份页签=Equip」成立；但 B4 里还有 NoSword/NoJusticeBook 两个固定页签，三者顺序与显隐条件需逐行落表（本卡只报事实）。
- **G5 索引寻址未计入统计**：`DisplayCaption` 用 `imul eax,131Ch` 定位 5 个页面记录后按 `[edi+…]` 读写，0x131C×5 会越过 0x35B50 ⇒ 该方法可能作用在更大宿主上；本卡按缺口记录，不下归属结论。
- **G6 基类三方口径不一**：ctor 首调 `sub_43DCD0` 写 `0x56AD20`（UIListBox 表）；注解 `bases=[UIFrameWnd@0]`；vtable 记录 `base=UIBigMap`。三处互斥，本卡不改。
- **G7 五个未建块、三处 ctor 标量头与两处元素尺寸零头**：`0x11C0–0x11D0`（16B，A4 写）、`0x32180–0x32190`（16B）、`0x341D4–0x341E4`（16B）、`0x355FC–0x35610` 中余下 16B、`0x35A18–0x35A1C`（4B，ctor 写 -1）、`0x3489C–0x348A0`（4B，ctor 写 -1）、ctor 末尾 `lea ecx,[esi+25B80h]` + `[esi]=off_56D618` 的 12B 标量头（0x25B80–0x25B8C）；另段 15/16 的 128×584 = 74,752/74,892 差 140B、段 17 的 5×9,980 = 49,900 与段长 49,916 差 16B。落位时这些零头要么并入相邻对象、要么单列标量，不能凭空造结构。

## 6. 复现命令

```bash
# ① 类尺寸与分配立即数唯一性
python3 -c "import json;d=json.load(open('data/annotations/structs/MainPropUI.json'));print(d['binary_size'],hex(d['binary_size']),len(d['known_members']))"
grep -c "35B50h" original/PAL3.exe.asm          # 期望 1（asm:240512）

# ② ctor 建链（偏移 + 紧随构造 call）
python3 - <<'PY'
import re
L=open('original/PAL3.exe.asm',encoding='utf-8',errors='replace').read().split('\n')
prev=None
for i in range(212569,212832):
    m=re.search(r'lea +e[a-z]+, *\[esi\+([0-9A-F]+)h\]',L[i])
    if not m: continue
    off=int(m.group(1),16); call='-'
    for j in range(i,min(i+9,212833)):
        c=re.search(r'call +(\?\?_L|sub_[0-9A-F]+)',L[j])
        if c: call=c.group(1); break
    if prev is not None: print(f'{hex(prev):>9} len {off-prev:>7}  {i+1} {hex(off)} {call}')
    prev=off
print('last',hex(prev),'tail',0x35B50-prev)
PY

# ③ 逐段访问计数（esi 口径；段表见 §1）
python3 - <<'PY'
import re
L=open('original/PAL3.exe.asm',encoding='utf-8',errors='replace').read().split('\n')
rng={'Render':(221056,221114),'Update':(221326,221558),'OnMessage':(221603,223514),'ShowPage':(213672,213749),'ShowSubPanels':(214994,215194),'HandleKeyInput':(221198,221317),'DisplayCaption':(200621,200880),'ctor':(212569,212831)}
segs=[(0x48,0x168),(0x168,0x180),(0x180,0x218),(0x218,0x2b0),(0x2b0,0x348),(0x348,0x3e0),(0x3e0,0x478),(0x478,0x510),(0x510,0x1128),(0x1128,0x11c0),(0x11c0,0x11d0),(0x11d0,0x1268),(0x1268,0x1300),(0x1300,0x13700),(0x13700,0x25b8c),(0x25b8c,0x31e88),(0x31e88,0x32180),(0x32190,0x33234),(0x33234,0x3378c),(0x3378c,0x33e44),(0x33e44,0x341d4),(0x341e4,0x3489c),(0x348a0,0x348f4),(0x348f4,0x3498c),(0x3498c,0x350ac),(0x350ac,0x35144),(0x35144,0x355fc),(0x35610,0x35768),(0x35768,0x358c0),(0x358c0,0x35a18),(0x35a1c,0x35b50)]
for s,e in segs:
    per={}
    for n,(a,b) in rng.items():
        c=sum(1 for i in range(a,b) for m in re.finditer(r'\[esi\+([0-9A-F]+)h\]',L[i]) if s<=int(m.group(1),16)<e)
        if c: per[n]=c
    print(f'{hex(s):>9}-{hex(e):>9} {e-s:>6}',per)
PY

# ④ 共用层与跨宿主证据
grep -n "call    sub_487650" original/PAL3.exe.asm      # 唯一位于 208152
sed -n '213685,213722p' original/PAL3.exe.asm           # NoSword / NoJusticeBook / UnEquip
sed -n '213336,213445p' original/PAL3.exe.asm           # A4 的 3 条 + 状态块 + 10 页签 lea
sed -n '215100,215172p' original/PAL3.exe.asm           # 5 个 *_word.tga
sed -n '222150,222156p;222918,222924p' original/PAL3.exe.asm  # Item\%s\%s

# ⑤ 方法越界（外宿主判定）
python3 - <<'PY'
import re
L=open('original/PAL3.exe.asm',encoding='utf-8',errors='replace').read().split('\n')
for n,(a,b) in {'InitNPCs':(202788,202932),'CreateCoverTemplate':(199389,199734),'OnMessage':(221603,223514)}.items():
    mx=max((int(m.group(1),16) for i in range(a,b) for m in re.finditer(r'\[esi\+([0-9A-F]+)h\]',L[i])), default=0)
    print(n,hex(mx),'>0x35b50' if mx>0x35b50 else 'ok')
PY
```

**实跑记录**：①`219984 0x35b50 80`，`35B50h` 计数 1。②输出与 §1 表的构造点逐行一致（末段 `0x35A1C sub_439030`）。③访问计数：`0x48–0x168` Update13/OnMessage24/ShowSubPanels2/DisplayCaption4/ctor2；`0x168–0x180` OnMessage26/HandleKeyInput7/Update1/ctor11；`0x510–0x1128` ShowPage11/ShowSubPanels4/DisplayCaption3/ctor9；`0x1300` 仅 ctor1；`0x13700` Render5/OnMessage32；`0x25B8C` ShowSubPanels14；`0x32190` 仅 ctor1；`0x33234` HandleKeyInput1；`0x35144` OnMessage8；`0x35A1C` OnMessage15；其余段仅 ctor。④`call sub_487650` 唯一命中 208152。⑤`InitNPCs 0x3c514 >0x35b50`、`CreateCoverTemplate 0x323c8 ok`、`OnMessage 0x35a74 ok`。

## 7. 边界自证

- 未写 annotation（`git status --short data/annotations/structs/MainPropUI.json` 为空）；未改生成树；未跑 `pipeline/cli.py` 任何子命令。
- 本卡唯一新增文件 = 本报告；`docs/ui-inventory/` 未跟踪。同期 `data/annotations/structs/` 的 M 属其它并发卡，按 mtime 归因。
- 未引用 #39 oracle 与任何实施卡在途产物；共用层判定引用 #38 已验收报告。
