# MainEquipUI 落位 oracle + 六列执行清单（R8 首批第四类）

- 卡号：`tsk_01M8E4JEGM5H7JXWXS1D56`（#132）
- 对象：`MainEquipUI`（`data/annotations/structs/MainEquipUI.json`，mtime 2026-11-27 05:42:25，sha256[:16]=22fd910e02f523d3）
- 只读：不改 annotation、不跑管线；写面 `docs/audit/`

## §0 结论表

| 项 | 读数 | 与注解/上游 | 判定 |
|---|---|---|---|
| 真尺寸 | 209,008 = 0x33070 | 注解 binary_size 209,008 | 一致（三证见 §2） |
| 成员数 | 76 | 注解 known_members 76 | 一致 |
| 洞面 | 40 段 / 10,148B | census 同值；Σ 脚本断言 | 一致（逐段见 §4） |
| bases | UIListBox@0 | 注解写 UIFrameWnd@0 | **不符**（§3，另卡改） |
| vtable | 0x56B820（ctor L179685 写） | 注解 vtables[0]=0x56B820 | 一致 |
| #130 段表 | 39 段 Σ209,008 | 本卡逐项复核 | 尺寸一致；段10 写点口径需修正（§7） |

## §1 对象来源与不重复声明

`docs/audit/2026-11-27-r8-candidate-list.md:82` 原句：

> | `:82` | 4 | `MainEquipUI` 洞段落位 | 40 段/10,148B | 绝对洞面第二（可开类里）；alloc 唯一 | 40 段最多，成本高于 2/3，但价值也最高；适合排在第 2/3 之后 | 段多易漏；需先聚类再逐段落 |

前三类分别是 CCBRoleState（#115/#122）、UIScenePanel（#117/#131）、CCBUIPanel（#124）；本卡对象与它们不同。

## §2 尺寸三证

1. **分配立即数全库唯一**：`original/PAL3.exe.asm:183233 push 33070h ; Size` 在 `sub_47BE20` 内，`grep -c "push    33070h"` = 1。
2. **工厂建链**：`L183235 call ??2` → `L183241 call sub_479300`（ctor，`CODE XREF sub_47BE20+36C`）→ `L183247 mov [esi+78h],eax`（工厂对象字段）。
3. **ctor 建链求和 = 209,008**：`sub_479300`（L179511–L179719）按序：72 基类（L179531 `sub_43DCD0` → 表 0x56AD20）+ 16（0x48–0x58）+ 8（0x58–0x60）+ 8（0x60–0x68）+ 256 buf@0x68 + 4×1,188 记录表@0x168/0x60C/0xAB0/0xF54（到 0x13F8）+ 157,708 未构造跨度@0x13F8 + 60+84 标量/控件@0x27C04 + 5×152 + 164 + 7×152 + 10×152 向量 + 152 + 4×152 向量 + 1,208 + 3×344 + 3×1,368 + 316 + 56 + 60×584 向量@0x2A77C + 20 尾 = 209,008（脚本求和断言）。
4. **写界**：ctor 直写最高 `L179690 [esi+27C38h]`；Init `sub_479890` 写 `L179972 [esi+3306Ch]`（+4=0x33070）；无 ≥0x33070 访问。

## §3 bases 对账

注解 `bases=[UIFrameWnd@0]`；但 ctor 第一条调用是 `L179531 call sub_43DCD0`，该函数 `L96584 mov [esi],off_56AD20`，`UIListBox.json` 自身 vtables[0]=0x56AD20 ⇒ **真 bases = UIListBox@0**。`sub_43BB70`（UIFrameWnd ctor，写 0x56ACB8）未出现在本类 ctor。改 bases 需另开写面卡，本卡只登记。

## §4 洞面逐段（40 段，Σ=10,148B）

脚本断言：`len(holes)==40 and sum(len)==10148`。归类：32×8B 对齐填充 + 96×2 + 896×2 + 1,640 + 112 + 1,216 + 4,940。

| # | 偏移 | 长度 | 前成员 | 后成员 | 归类 | 等级 |
|---|---|---|---|---|---|---|
| 1 | `0x218` | 8 | `m_Frame@0x180` | `m_TimeMoney@0x220` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 2 | `0x2B8` | 8 | `m_TimeMoney@0x220` | `m_TopFrame@0x2c0` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 3 | `0x358` | 8 | `m_TopFrame@0x2c0` | `m_TopFrameZB@0x360` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 4 | `0x3F8` | 8 | `m_TopFrameZB@0x360` | `m_ScrollHB@0x400` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 5 | `0x498` | 8 | `m_ScrollHB@0x400` | `m_OutFrameT@0x4a0` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 6 | `0x538` | 8 | `m_OutFrameT@0x4a0` | `m_OutFrameR@0x540` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 7 | `0x5D8` | 8 | `m_OutFrameR@0x540` | `m_OutFrameL@0x5e0` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 8 | `0x678` | 8 | `m_OutFrameL@0x5e0` | `m_OutFrameB@0x680` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 9 | `0x718` | 8 | `m_OutFrameB@0x680` | `stp_BarL@0x720` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 10 | `0x7B8` | 8 | `stp_BarL@0x720` | `stp_BarM@0x7c0` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 11 | `0x8AC` | 8 | `stp_BarR@0x814` | `stp_State@0x8b4` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 12 | `0x140C` | 8 | `stp_Effect@0x1374` | `stp_Rect@0x1414` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 13 | `0x14BC` | 8 | `m_GameTime@0x1424` | `m_GameMoney@0x14c4` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 14 | `0x155C` | 8 | `m_GameMoney@0x14c4` | `m_DlgEx@0x1564` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 15 | `0x1A6C` | 96 | `m_DlgEx@0x1564` | `m_btnPar@0x1acc` | 块间填充（MUIDialog 尾 → 下一数组） | C |
| 16 | `0x11A4C` | 896 | `m_btnPar@0x1acc` | `m_btnPar2@0x11dcc` | 数组 stride 填充（112 元素 × 8B = 896B） | C |
| 17 | `0x21D4C` | 896 | `m_btnPar2@0x11dcc` | `m_btnParRc@0x220cc` | 数组 stride 填充（112 元素 × 8B = 896B） | C |
| 18 | `0x2D854` | 1640 | `me_Role@0x22148` | `m_WeaponName@0x2debc` | 数组尾到下一 STATIC 的填充 | C |
| 19 | `0x2DF54` | 8 | `m_WeaponName@0x2debc` | `m_ClothName@0x2df5c` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 20 | `0x2DFF4` | 8 | `m_ClothName@0x2df5c` | `m_ShoesName@0x2dffc` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 21 | `0x2E094` | 8 | `m_ShoesName@0x2dffc` | `m_HatName@0x2e09c` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 22 | `0x2E134` | 8 | `m_HatName@0x2e09c` | `m_Adorn1Name@0x2e13c` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 23 | `0x2E1D4` | 8 | `m_Adorn1Name@0x2e13c` | `m_Adorn2Name@0x2e1dc` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 24 | `0x2E274` | 8 | `m_Adorn2Name@0x2e1dc` | `m_RemarkBk@0x2e27c` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 25 | `0x2E314` | 8 | `m_RemarkBk@0x2e27c` | `m_Remark@0x2e31c` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 26 | `0x2E3B4` | 8 | `m_Remark@0x2e31c` | `m_RemarkVal@0x2e3bc` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 27 | `0x2E454` | 8 | `m_RemarkVal@0x2e3bc` | `m_typeWord@0x2e45c` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 28 | `0x2E4F4` | 8 | `m_typeWord@0x2e45c` | `m_remarkRc@0x2e4fc` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 29 | `0x2FAB8` | 96 | `m_Dlg@0x2f5b0` | `m_Ctrlbtn@0x2fb18` | 块间填充（MUIDialog 尾 → 下一数组） | C |
| 30 | `0x30268` | 8 | `m_ClothIcon@0x301d0` | `m_HatIcon@0x30270` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 31 | `0x30308` | 8 | `m_HatIcon@0x30270` | `m_ShoesIcon@0x30310` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 32 | `0x303A8` | 8 | `m_ShoesIcon@0x30310` | `m_WeaponIcon@0x303b0` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 33 | `0x30448` | 8 | `m_WeaponIcon@0x303b0` | `m_AdornIcon1@0x30450` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 34 | `0x304E8` | 8 | `m_AdornIcon1@0x30450` | `m_AdornIcon2@0x304f0` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 35 | `0x30588` | 8 | `m_AdornIcon2@0x304f0` | `m_SelRc@0x30590` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 36 | `0x30D48` | 8 | `m_ListFrame@0x30cb0` | `m_ListGrid@0x30d50` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 37 | `0x315A0` | 112 | `m_ListGrid@0x30d50` | `m_title@0x31610` | 对象数组 stride 填充（14×8B） | C |
| 38 | `0x316A8` | 8 | `m_title@0x31610` | `ml_Equiplist@0x316b0` | 对齐填充（152B 对象按 16B 向上对齐，间隔 0xA0） | C |
| 39 | `0x316F8` | 1216 | `ml_Equiplist@0x316b0` | `last_index@0x31bb8` | 列表控件尾到下一标量的填充 | C |
| 40 | `0x31D24` | 4940 | `mb_SortDefault@0x31bcc` | `（尾）` | 尾部未建模区（末成员之后） | C |

## §5 六列执行清单

（`段偏移 / 长度 / 类型 / 拟用名 / 证据等级 / 证据指针`；等级 <B 一律不给类型与名字，实施时需补证。40 行与 §4 同序。）

| # | 段偏移 | 长度 | 类型 | 拟用名 | 等级 | 证据指针 |
|---|---|---|---|---|---|---|
| 1 | `0x218` | 8 | — | — | C | 邻成员 m_Frame@0x180 / m_TimeMoney@0x220；本段无本类直接写点 |
| 2 | `0x2B8` | 8 | — | — | C | 邻成员 m_TimeMoney@0x220 / m_TopFrame@0x2c0；本段无本类直接写点 |
| 3 | `0x358` | 8 | — | — | C | 邻成员 m_TopFrame@0x2c0 / m_TopFrameZB@0x360；本段无本类直接写点 |
| 4 | `0x3F8` | 8 | — | — | C | 邻成员 m_TopFrameZB@0x360 / m_ScrollHB@0x400；本段无本类直接写点 |
| 5 | `0x498` | 8 | — | — | C | 邻成员 m_ScrollHB@0x400 / m_OutFrameT@0x4a0；本段无本类直接写点 |
| 6 | `0x538` | 8 | — | — | C | 邻成员 m_OutFrameT@0x4a0 / m_OutFrameR@0x540；本段无本类直接写点 |
| 7 | `0x5D8` | 8 | — | — | C | 邻成员 m_OutFrameR@0x540 / m_OutFrameL@0x5e0；本段无本类直接写点 |
| 8 | `0x678` | 8 | — | — | C | 邻成员 m_OutFrameL@0x5e0 / m_OutFrameB@0x680；本段无本类直接写点 |
| 9 | `0x718` | 8 | — | — | C | 邻成员 m_OutFrameB@0x680 / stp_BarL@0x720；本段无本类直接写点 |
| 10 | `0x7B8` | 8 | — | — | C | 邻成员 stp_BarL@0x720 / stp_BarM@0x7c0；本段无本类直接写点 |
| 11 | `0x8AC` | 8 | — | — | C | 邻成员 stp_BarR@0x814 / stp_State@0x8b4；本段无本类直接写点 |
| 12 | `0x140C` | 8 | — | — | C | 邻成员 stp_Effect@0x1374 / stp_Rect@0x1414；本段无本类直接写点 |
| 13 | `0x14BC` | 8 | — | — | C | 邻成员 m_GameTime@0x1424 / m_GameMoney@0x14c4；本段无本类直接写点 |
| 14 | `0x155C` | 8 | — | — | C | 邻成员 m_GameMoney@0x14c4 / m_DlgEx@0x1564；本段无本类直接写点 |
| 15 | `0x1A6C` | 96 | — | — | C | 前成员 m_DlgEx@0x1564；后成员 m_btnPar@0x1acc |
| 16 | `0x11A4C` | 896 | — | — | C | 前数组尾=本段起；后数组 m_btnPar2@0x11dcc；112×8=896 |
| 17 | `0x21D4C` | 896 | — | — | C | 前数组尾=本段起；后数组 m_btnParRc@0x220cc；112×8=896 |
| 18 | `0x2D854` | 1640 | — | — | C | 前数组 me_Role@0x22148 尾=本段起；后 m_WeaponName@0x2debc |
| 19 | `0x2DF54` | 8 | — | — | C | 邻成员 m_WeaponName@0x2debc / m_ClothName@0x2df5c；本段无本类直接写点 |
| 20 | `0x2DFF4` | 8 | — | — | C | 邻成员 m_ClothName@0x2df5c / m_ShoesName@0x2dffc；本段无本类直接写点 |
| 21 | `0x2E094` | 8 | — | — | C | 邻成员 m_ShoesName@0x2dffc / m_HatName@0x2e09c；本段无本类直接写点 |
| 22 | `0x2E134` | 8 | — | — | C | 邻成员 m_HatName@0x2e09c / m_Adorn1Name@0x2e13c；本段无本类直接写点 |
| 23 | `0x2E1D4` | 8 | — | — | C | 邻成员 m_Adorn1Name@0x2e13c / m_Adorn2Name@0x2e1dc；本段无本类直接写点 |
| 24 | `0x2E274` | 8 | — | — | C | 邻成员 m_Adorn2Name@0x2e1dc / m_RemarkBk@0x2e27c；本段无本类直接写点 |
| 25 | `0x2E314` | 8 | — | — | C | 邻成员 m_RemarkBk@0x2e27c / m_Remark@0x2e31c；本段无本类直接写点 |
| 26 | `0x2E3B4` | 8 | — | — | C | 邻成员 m_Remark@0x2e31c / m_RemarkVal@0x2e3bc；本段无本类直接写点 |
| 27 | `0x2E454` | 8 | — | — | C | 邻成员 m_RemarkVal@0x2e3bc / m_typeWord@0x2e45c；本段无本类直接写点 |
| 28 | `0x2E4F4` | 8 | — | — | C | 邻成员 m_typeWord@0x2e45c / m_remarkRc@0x2e4fc；本段无本类直接写点 |
| 29 | `0x2FAB8` | 96 | — | — | C | 前成员 m_Dlg@0x2f5b0；后成员 m_Ctrlbtn@0x2fb18 |
| 30 | `0x30268` | 8 | — | — | C | 邻成员 m_ClothIcon@0x301d0 / m_HatIcon@0x30270；本段无本类直接写点 |
| 31 | `0x30308` | 8 | — | — | C | 邻成员 m_HatIcon@0x30270 / m_ShoesIcon@0x30310；本段无本类直接写点 |
| 32 | `0x303A8` | 8 | — | — | C | 邻成员 m_ShoesIcon@0x30310 / m_WeaponIcon@0x303b0；本段无本类直接写点 |
| 33 | `0x30448` | 8 | — | — | C | 邻成员 m_WeaponIcon@0x303b0 / m_AdornIcon1@0x30450；本段无本类直接写点 |
| 34 | `0x304E8` | 8 | — | — | C | 邻成员 m_AdornIcon1@0x30450 / m_AdornIcon2@0x304f0；本段无本类直接写点 |
| 35 | `0x30588` | 8 | — | — | C | 邻成员 m_AdornIcon2@0x304f0 / m_SelRc@0x30590；本段无本类直接写点 |
| 36 | `0x30D48` | 8 | — | — | C | 邻成员 m_ListFrame@0x30cb0 / m_ListGrid@0x30d50；本段无本类直接写点 |
| 37 | `0x315A0` | 112 | — | — | C | 前数组 m_ListGrid@0x30d50；14×8=112 |
| 38 | `0x316A8` | 8 | — | — | C | 邻成员 m_title@0x31610 / ml_Equiplist@0x316b0；本段无本类直接写点 |
| 39 | `0x316F8` | 1216 | — | — | C | 前 ml_Equiplist@0x316b0（UIListBox72）→ 后 last_index@0x31bb8 |
| 40 | `0x31D24` | 4940 | — | — | C | 末成员 mb_SortDefault@0x31bcc+344=0x31d24；尾部无直接构造证据 |

**实施边界**：这 40 段全部标 C，不落私有成员。理由是它们由对象/数组的 16B 对齐或数组 stride 产生，落 `char[N]` 只会把“语义未证”包装成“已建模”。要消洞，需先补每段所属对象/数组的构造点（见 §6），再决定是否按 `pad[N]` 显式建模。

## §6 共用构建层（不得当本类私有命名）

| 类/表 | 尺寸 | 证据 |
|---|---|---|
| UIStatic（表 0x56ADD0，ctor `sub_4422E0`） | 152（数组按 0xA0 对齐） | ctor 写字段到 +0x94；`sub_4422E0` L104024–L104065 |
| UIParticle（表待核，ctor 待核） | 584（数组按 0x250 对齐） | 注解 42 员；`m_btnPar[16][7]` 步长 0x250 |
| UIListBox（表 0x56AD20，ctor `sub_43DCD0`） | 72 | 本类基类；`ml_Equiplist@0x316b0` |
| MUIDialog | 1,288 | `m_DlgEx@0x1564`、`m_Dlg@0x2f5b0` |
| UIButton（表 0x56AD64，ctor `sub_43A770`） | 344 | ctor L179637/179641/179645、L179658 向量 |
| UIRoleDialog（ctor `sub_4A12F0`） | 1,368 | ctor L179647/179651/179655 |
| UITextListPanel（ctor `sub_43DFC0`） | 1,208 | ctor L179633 |
| me_RoleState | 9,372 | `me_Role[5]@0x22148`，尾=0x2d854 |
| RoleAtt | 852 | `m_role[5]@0x2e50c`，尾=0x2f5b0 |

## §7 与 #130 界面语义底稿的冲突（逐条点名）

1. **§2 段10「0x13F8–0x27C04 无写点」需收窄**：ctor 在 `L179684 lea edi,[esi+27BA0h]` + `L179695 rep stosd` + `stosw` + `stosb` 写了 **0x27BA0–0x27C03（99B）**；这 99B 落在段10 尾部（位于 `me_Role[5]` 的元素区内），不是“无写点”。准确表述应为「0x13F8–0x27BA0 无本类 ctor 写点；0x27BA0–0x27C04 有 ctor 清零」。
2. **bases**：#130 已记录注解 UIFrameWnd 与实测 UIListBox 不符；本卡用 ctor L179531 + 表 0x56AD20 再确认，结论同 #130。
3. **尺寸与洞面**：#130 的 39 段 Σ209,008 与 census 40 段 Σ10,148 均与本卡复算一致，无冲突。
4. **段10 归属**：本卡不判 `m_btnPar/m_btnPar2` 的元素构造点，维持 #130 的 C 级与“交专门卡”；本卡只补“99B 有 ctor 写点”这一条。

## §8 检查点（≥5）

1. 对象确为 #113 第四位 MainEquipUI，引原句与行号，且与前三类不同。
2. `push 33070h` 全库 1 次，工厂 `sub_47BE20` → `sub_479300` → `[esi+78h]` 链完整。
3. ctor 段长求和 = 209,008，写界 = 0x3306C+4。
4. 洞面 40 段 Σ10,148，脚本断言；每段有前后成员/证据指针。
5. 六列清单 40 行；全部 C，未给类型/名字；共用层单列。
6. #130 冲突逐条：段10 的 99B 写点、bases、尺寸/洞面。
7. 只读自证：仅本报告 `??`；未改 annotation、未跑管线。

## §9 只读自证 / 复现

```
git status --short -- docs/audit/2026-11-27-r8-batch1-oracle-4.md data/annotations/structs/MainEquipUI.json
grep -c "push    33070h" original/PAL3.exe.asm   # 1
python3 docs/audit/2026-11-27-r8-batch1-oracle-4-gen.py  # 断言 76员/40段/10148B/209008B/段和
# 生成器 md5 5115b82090a33933501e8db74bb331fe
```

## §10 未决

- 32×8B 与 96/896/1,640/112/1,216 填充段的构造点未逐一定位（C 级）。
- 尾部 4,940B（0x31d24–0x33070）无构造证据，待专门卡。
- `m_btnPar/m_btnPar2` 的元素类型/构造点未证（#130 已挂）。
- bases 改 UIListBox 需另卡。
